# Functions Views Triggers Q&A

## Important scenario Q&A

**Q. A trigger passes single-row tests but corrupts bulk updates. What assumption broke?**

**A.** Triggers handle statements that can affect many rows. Work set-wise over inserted and deleted data and test batches with mixed values.

## [Q088. Scalar User-Defined Functions and Their Performance Cost](../../sqlserver-practice/06-functions-views-triggers/088-scalar-user-defined-functions-and-their-performance-cost.md)

**Q.**

Your team wrapped the net-amount formula (Amount - Discount) in a scalar UDF and a report over 20 million orders became slow. Why, and how do you fix it?

Table: Orders(OrderId, CustomerId, OrderDate, Amount, Discount).

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Orders (
  OrderId    INT PRIMARY KEY,
  CustomerId INT NOT NULL,
  OrderDate  DATE NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL,
  Discount   DECIMAL(10,2) NOT NULL
);

INSERT INTO dbo.Orders VALUES
  (1, 1, '2024-01-05', 500, 50),
  (2, 1, '2024-02-10', 300,  0),
  (3, 1, '2024-03-15', 700, 70),
  (4, 2, '2024-01-20', 200,  0),
  (5, 2, '2024-02-25', 900, 90);
GO

-- ============================================
-- SOLUTION
-- ============================================

-- The slow pattern
CREATE FUNCTION dbo.fn_NetAmount (@Amount DECIMAL(10,2), @Discount DECIMAL(10,2))
RETURNS DECIMAL(10,2)
AS
BEGIN
  RETURN @Amount - @Discount;
END;
GO

SELECT OrderId, dbo.fn_NetAmount(Amount, Discount) AS NetAmount
FROM dbo.Orders
ORDER BY OrderId;

-- Fix 1: same logic inline (or a persisted computed column)
SELECT OrderId, Amount - Discount AS NetAmount FROM dbo.Orders ORDER BY OrderId;

ALTER TABLE dbo.Orders ADD NetAmount AS (Amount - Discount) PERSISTED;

-- EXPECTED OUTPUT (identical rows for UDF and inline; derived from the inline expression
-- on SQLite; the timing difference is NOT shown because it was not measured on SQL Server):
-- OrderId | NetAmount
-- 1       | 450.00
-- 2       | 300.00
-- 3       | 630.00
-- 4       | 200.00
-- 5       | 810.00

-- Check whether SQL Server 2019+ can inline your UDF:
SELECT OBJECT_NAME(object_id) AS FunctionName, is_inlineable
FROM sys.sql_modules
WHERE object_id = OBJECT_ID('dbo.fn_NetAmount');
-- Not executed on SQL Server; is_inlineable is available from SQL Server 2019 per Microsoft docs.
```

Without inlining, the UDF body is a separate invocation per row and the optimizer treats it as a black box, so it cannot parallelise or estimate cardinality well. An inline expression or computed column is part of the plan itself. Inlining (2019+) rewrites eligible UDFs into the query but has restrictions (for example, time-sensitive functions and some constructs block it).
हिंदी: Inline expression plan का हिस्सा बनता है, इसलिए parallelism और अच्छे estimates मिलते हैं। UDF per-row black box है।

## [Q089. Inline Table-Valued Functions](../../sqlserver-practice/06-functions-views-triggers/089-inline-table-valued-functions.md)

**Q.**

Create a parameterised "view" that returns a customer's orders above a minimum amount, then use it to get the 2 most recent qualifying orders for every customer, including customers who have none.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Customers (CustomerId INT PRIMARY KEY, Name NVARCHAR(100) NOT NULL);
CREATE TABLE dbo.Orders (
  OrderId INT PRIMARY KEY, CustomerId INT NOT NULL,
  OrderDate DATE NOT NULL, Amount DECIMAL(10,2) NOT NULL
);

INSERT INTO dbo.Customers VALUES (1, N'Asha Rao'), (2, N'Vikram Shah'), (3, N'Meera Iyer');
INSERT INTO dbo.Orders VALUES
  (1, 1, '2024-01-05', 500), (2, 1, '2024-02-10', 300), (3, 1, '2024-03-15', 700),
  (4, 2, '2024-01-20', 200), (5, 2, '2024-02-25', 900);
GO

-- ============================================
-- SOLUTION
-- ============================================

CREATE OR ALTER FUNCTION dbo.itvf_CustomerOrders (@CustomerId INT, @MinAmount DECIMAL(10,2), @TopN INT)
RETURNS TABLE
AS
RETURN
(
  SELECT TOP (@TopN) OrderId, OrderDate, Amount
  FROM dbo.Orders
  WHERE CustomerId = @CustomerId AND Amount >= @MinAmount
  ORDER BY OrderDate DESC
);
GO

-- Two most recent orders >= 200 per customer (customers without orders are dropped):
SELECT c.Name, t.OrderId, t.Amount
FROM dbo.Customers c
CROSS APPLY dbo.itvf_CustomerOrders(c.CustomerId, 200, 2) t
ORDER BY c.Name, t.OrderDate DESC;

-- EXPECTED OUTPUT (result derived from an equivalent ROW_NUMBER() join on SQLite, since SQLite
-- has no APPLY; not executed on SQL Server):
-- Name        | OrderId | Amount
-- Asha Rao    | 3       | 700.00
-- Asha Rao    | 2       | 300.00
-- Vikram Shah | 5       | 900.00
-- Vikram Shah | 4       | 200.00

-- Keep customers with no qualifying orders:
SELECT c.Name, t.OrderId
FROM dbo.Customers c
OUTER APPLY dbo.itvf_CustomerOrders(c.CustomerId, 200, 2) t
WHERE c.CustomerId = 3;

-- EXPECTED OUTPUT (LEFT JOIN equivalent on SQLite):
-- Name       | OrderId
-- Meera Iyer | NULL
```

The function body is a single SELECT, so the optimizer treats it like a parameterised view and merges it into the outer plan (no per-row function call). APPLY evaluates the right side for each left row, which allows TOP N per group and correlated parameters. OUTER APPLY keeps left rows with no match, like LEFT JOIN.
हिंदी: Body सिर्फ़ एक SELECT, इसलिए plan में merge हो जाती है। CROSS APPLY = INNER जैसा, OUTER APPLY = LEFT जैसा।

## [Q090. Multi-Statement Table-Valued Functions](../../sqlserver-practice/06-functions-views-triggers/090-multi-statement-table-valued-functions.md)

**Q.**

Write a multi-statement TVF that returns a customer's order count and net total, with a "Tier" label computed by procedural logic. Then explain why it can hurt performance and when an inline TVF is better.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Orders (
  OrderId INT PRIMARY KEY, CustomerId INT NOT NULL,
  OrderDate DATE NOT NULL, Amount DECIMAL(10,2) NOT NULL, Discount DECIMAL(10,2) NOT NULL
);

INSERT INTO dbo.Orders VALUES
  (1, 1, '2024-01-05', 500, 50), (2, 1, '2024-02-10', 300,  0), (3, 1, '2024-03-15', 700, 70),
  (4, 2, '2024-01-20', 200,  0), (5, 2, '2024-02-25', 900, 90);
GO

-- ============================================
-- SOLUTION
-- ============================================

CREATE OR ALTER FUNCTION dbo.mstvf_CustomerSummary (@CustomerId INT)
RETURNS @Result TABLE
(
  CustomerId  INT,
  OrderCount  INT,
  NetTotal    DECIMAL(12,2),
  Tier        VARCHAR(10)
)
AS
BEGIN
  INSERT INTO @Result (CustomerId, OrderCount, NetTotal)
  SELECT CustomerId, COUNT(*), SUM(Amount - Discount)
  FROM dbo.Orders
  WHERE CustomerId = @CustomerId
  GROUP BY CustomerId;

  UPDATE @Result
  SET Tier = CASE WHEN NetTotal >= 1000 THEN 'GOLD' ELSE 'SILVER' END;

  RETURN;
END;
GO

SELECT CustomerId, OrderCount, NetTotal, Tier FROM dbo.mstvf_CustomerSummary(1);

-- EXPECTED OUTPUT (aggregate part derived from equivalent GROUP BY on SQLite: 3 orders, 1380;
-- Tier applies the CASE rule NetTotal >= 1000 -> GOLD; function not executed on SQL Server):
-- CustomerId | OrderCount | NetTotal | Tier
-- 1          | 3          | 1380.00  | GOLD
```

The function builds the result in a table variable using ordinary statements (INSERT, UPDATE, IF, loops), so any logic is possible. The cost is that the table variable and function boundary hide the real row count from the optimizer, which can pick poor join strategies when the result is large.
हिंदी: Table variable में कोई भी logic चल सकता है, पर optimizer को असली row count नहीं पता, इसलिए बड़े results पर plan खराब हो सकता है।

## [Q091. Views — Benefits and Limitations](../../sqlserver-practice/06-functions-views-triggers/091-views-benefits-and-limitations.md)

**Q.**

Create a reporting view summarising non-cancelled orders per customer. List what views are good for, and the limitations (ORDER BY, parameters, SELECT *, performance myths) an interviewer expects you to know.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Orders (
  OrderId INT PRIMARY KEY, CustomerId INT NOT NULL,
  Status VARCHAR(20) NOT NULL, Amount DECIMAL(10,2) NOT NULL
);

INSERT INTO dbo.Orders VALUES
  (1, 1, 'Shipped',   100), (2, 1, 'Shipped',   250), (3, 2, 'Pending',  80),
  (4, 2, 'Shipped',   120), (5, 3, 'Cancelled',  60), (6, 1, 'Pending',  40);
GO

-- ============================================
-- SOLUTION
-- ============================================

CREATE OR ALTER VIEW dbo.vOrderSummary
WITH SCHEMABINDING                    -- blocks changes to underlying columns that would break the view
AS
SELECT CustomerId,
       COUNT(*)    AS OrderCount,
       SUM(Amount) AS TotalAmount
FROM dbo.Orders                       -- SCHEMABINDING needs two-part names, no SELECT *
WHERE Status <> 'Cancelled'
GROUP BY CustomerId;
GO

SELECT CustomerId, OrderCount, TotalAmount FROM dbo.vOrderSummary ORDER BY CustomerId;
SELECT CustomerId, OrderCount, TotalAmount FROM dbo.vOrderSummary WHERE TotalAmount > 200;

-- EXPECTED OUTPUT (result derived from the same view on SQLite; not executed on SQL Server):
-- CustomerId | OrderCount | TotalAmount
-- 1          | 3          | 390.00
-- 2          | 2          | 200.00
--
-- CustomerId | OrderCount | TotalAmount
-- 1          | 3          | 390.00

-- Security use: grant access to the view only, not the base table
-- GRANT SELECT ON dbo.vOrderSummary TO reporting_role;   -- DENY on dbo.Orders stays in place
```

Limitations to state:
- No parameters (use an inline TVF); ORDER BY is invalid in a view unless TOP/OFFSET is used, and even then the outer query decides the order.
- `SELECT *` is expanded at creation: new base columns do not appear until `sp_refreshview`/ALTER.
- Nested views hide complexity, producing huge plans; a plain view stores no data and gives no speed-up by itself.
- Writes through a view are limited (Q093).

The optimizer merges the view definition into the calling query, so the filter on TotalAmount is optimised together with the underlying table access. SCHEMABINDING prevents a column drop or type change from silently breaking the view. Permissions on the view let you expose a safe subset.
हिंदी: View का definition outer query में merge होता है। SCHEMABINDING से base table के columns accidentally नहीं टूटते। Security के लिए सिर्फ़ view पर permission दो।

## [Q092. Indexed (Materialized) Views](../../sqlserver-practice/06-functions-views-triggers/092-indexed-materialized-views.md)

**Q.**

A dashboard query sums Amount per product category over 50 million OrderLines and takes seconds. How can you make the aggregate instant without changing the application query, and what are the costs and rules?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.OrderLines (
  LineId   INT PRIMARY KEY,
  Category VARCHAR(30)   NOT NULL,
  Quantity INT           NOT NULL,
  Amount   DECIMAL(10,2) NOT NULL
);

INSERT INTO dbo.OrderLines VALUES
  (1, 'Electronics', 1, 1200), (2, 'Electronics', 2, 1600), (3, 'Home', 1, 35),
  (4, 'Home', 3, 450), (5, 'Electronics', 1, 150);
GO

-- ============================================
-- SOLUTION
-- ============================================

SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

CREATE VIEW dbo.vSalesByCategory
WITH SCHEMABINDING
AS
SELECT Category,
       COUNT_BIG(*)  AS LineCount,      -- mandatory with GROUP BY
       SUM(Amount)   AS TotalAmount,    -- Amount is NOT NULL
       SUM(Quantity) AS TotalQty
FROM dbo.OrderLines
GROUP BY Category;
GO

CREATE UNIQUE CLUSTERED INDEX UCX_vSalesByCategory ON dbo.vSalesByCategory (Category);
GO

-- Enterprise/Developer edition: the optimizer may use the view automatically for the base query.
-- Standard edition (and to be sure): reference the view with NOEXPAND.
SELECT Category, LineCount, TotalAmount, TotalQty
FROM dbo.vSalesByCategory WITH (NOEXPAND)
ORDER BY Category;

-- EXPECTED OUTPUT (result derived from the equivalent GROUP BY on SQLite; materialisation,
-- NOEXPAND and automatic matching are not executed on SQL Server; behaviour per Microsoft docs):
-- Category    | LineCount | TotalAmount | TotalQty
-- Electronics | 3         | 2950.00     | 4
-- Home        | 2         | 485.00      | 4
```

The clustered index physically stores the aggregated result, and SQL Server updates it inside the same transaction as each INSERT/UPDATE/DELETE on OrderLines. COUNT_BIG(*) lets the engine maintain groups incrementally (it knows when a group disappears). Reads become a tiny seek/scan instead of an aggregate over millions of rows.
हिंदी: Clustered index aggregate को physically store करता है, base table के हर change पर साथ में update। COUNT_BIG(*) से group maintain होता है।

## [Q093. Updatable Views and WITH CHECK OPTION](../../sqlserver-practice/06-functions-views-triggers/093-updatable-views-and-with-check-option.md)

**Q.**

Create a view `vSalesEmployees` showing only Sales employees. Can you INSERT/UPDATE through it? What happens if an update moves a row out of the view's filter, and how does WITH CHECK OPTION change that?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Employees (
  EmployeeId INT PRIMARY KEY,
  Name       NVARCHAR(100) NOT NULL,
  Department VARCHAR(20)   NOT NULL,
  Salary     DECIMAL(10,2) NOT NULL
);

INSERT INTO dbo.Employees VALUES
  (1, N'Ravi', 'Sales', 50000),
  (2, N'Neha', 'Sales', 55000),
  (3, N'Arun', 'HR',    45000);
GO

-- ============================================
-- SOLUTION
-- ============================================

CREATE OR ALTER VIEW dbo.vSalesEmployees
AS
SELECT EmployeeId, Name, Department, Salary
FROM dbo.Employees
WHERE Department = 'Sales'
WITH CHECK OPTION;
GO

-- Allowed: row stays inside the filter
UPDATE dbo.vSalesEmployees SET Salary = 60000 WHERE EmployeeId = 1;

-- Rejected by CHECK OPTION: the new row would no longer satisfy Department = 'Sales'
UPDATE dbo.vSalesEmployees SET Department = 'HR' WHERE EmployeeId = 2;   -- raises an error, nothing changes

-- Rejected too: INSERT of a non-Sales row via the view
INSERT INTO dbo.vSalesEmployees (EmployeeId, Name, Department, Salary) VALUES (4, N'Zoya', 'HR', 40000);

-- The same moves directly on the BASE table are allowed (CHECK OPTION guards only the view):
UPDATE dbo.Employees SET Department = 'HR' WHERE EmployeeId = 2;
SELECT EmployeeId, Name, Department FROM dbo.vSalesEmployees ORDER BY EmployeeId;

-- EXPECTED OUTPUT (last query only; derived from equivalent statements on SQLite, which has
-- no WITH CHECK OPTION, so the two rejections are NOT executed here and the exact error text
-- is not shown; behaviour per Microsoft docs):
-- EmployeeId | Name | Department
-- 1          | Ravi | Sales
```

A view over one table maps each view row to exactly one base row, so DML can be translated. WITH CHECK OPTION re-evaluates the view's WHERE on the modified row and fails the statement if it no longer qualifies. It does not stop direct changes to the base table.
हिंदी: View की हर row base की एक row से map होती है इसलिए DML चलता है। CHECK OPTION modified row पर WHERE दोबारा जाँचता है। Base table पर direct update नहीं रोकता।

## [Q094. AFTER Triggers](../../sqlserver-practice/06-functions-views-triggers/094-after-triggers.md)

**Q.**

Whenever an order's Status changes, record the old and new status in OrderStatusHistory. The trigger must work correctly when one UPDATE changes many rows.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Orders (
  OrderId    INT IDENTITY(1,1) PRIMARY KEY,
  CustomerId INT NOT NULL,
  Status     VARCHAR(20) NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL
);

CREATE TABLE dbo.OrderStatusHistory (
  HistoryId INT IDENTITY(1,1) PRIMARY KEY,
  OrderId   INT NOT NULL,
  OldStatus VARCHAR(20) NOT NULL,
  NewStatus VARCHAR(20) NOT NULL,
  ChangedAt DATETIME2(0) NOT NULL DEFAULT SYSUTCDATETIME()
);

INSERT INTO dbo.Orders (CustomerId, Status, Amount) VALUES
  (10, 'Pending', 100), (10, 'Pending', 200), (11, 'Shipped', 300);
GO

-- ============================================
-- SOLUTION
-- ============================================

CREATE OR ALTER TRIGGER dbo.trg_Orders_StatusChange
ON dbo.Orders
AFTER UPDATE
AS
BEGIN
  SET NOCOUNT ON;
  IF NOT UPDATE(Status) RETURN;          -- cheap exit when the column was not in the SET list

  INSERT INTO dbo.OrderStatusHistory (OrderId, OldStatus, NewStatus)
  SELECT i.OrderId, d.Status, i.Status
  FROM inserted i
  JOIN deleted  d ON d.OrderId = i.OrderId
  WHERE d.Status <> i.Status;            -- only real changes
END;
GO

UPDATE dbo.Orders SET Status = 'Shipped' WHERE Status = 'Pending';   -- 2 rows, ONE trigger run
UPDATE dbo.Orders SET Status = 'Shipped' WHERE OrderId = 3;          -- no change -> no history row

SELECT HistoryId, OrderId, OldStatus, NewStatus FROM dbo.OrderStatusHistory;

-- EXPECTED OUTPUT (derived from an equivalent row-level AFTER UPDATE trigger on SQLite; in SQL
-- Server the trigger runs once with both rows in inserted/deleted, result is the same;
-- not executed on SQL Server):
-- HistoryId | OrderId | OldStatus | NewStatus
-- 1         | 1       | Pending   | Shipped
-- 2         | 2       | Pending   | Shipped
```

The trigger joins `inserted` (new values) with `deleted` (old values) on the key, so one INSERT...SELECT handles any number of rows. The WHERE filter skips rows whose status did not change. Because it runs inside the original transaction, a ROLLBACK also undoes the history rows.
हिंदी: `inserted` (नए values) और `deleted` (पुराने values) को key पर join करो। एक INSERT...SELECT कितनी भी rows संभाल लेता है। Rollback पर history भी रद्द।

## [Q095. INSTEAD OF Triggers](../../sqlserver-practice/06-functions-views-triggers/095-instead-of-triggers.md)

**Q.**

Make `DELETE FROM Customers` perform a soft delete instead of removing rows, and show how an INSTEAD OF trigger can make a complex view updatable.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Customers (
  CustomerId INT PRIMARY KEY,
  Name       NVARCHAR(100) NOT NULL,
  IsDeleted  BIT NOT NULL DEFAULT 0
);

INSERT INTO dbo.Customers (CustomerId, Name) VALUES
  (1, N'Asha Rao'), (2, N'Vikram Shah'), (3, N'Meera Iyer');
GO

-- ============================================
-- SOLUTION
-- ============================================

CREATE OR ALTER TRIGGER dbo.trg_Customers_SoftDelete
ON dbo.Customers
INSTEAD OF DELETE
AS
BEGIN
  SET NOCOUNT ON;

  UPDATE c
  SET c.IsDeleted = 1
  FROM dbo.Customers c
  JOIN deleted d ON d.CustomerId = c.CustomerId;   -- set-based: handles many rows
END;
GO

DELETE FROM dbo.Customers WHERE CustomerId IN (1, 2);

SELECT CustomerId, Name, IsDeleted FROM dbo.Customers ORDER BY CustomerId;

-- EXPECTED OUTPUT (derived from an equivalent INSTEAD OF DELETE trigger on a view in SQLite,
-- since SQLite allows INSTEAD OF only on views; the table-level trigger is not executed on
-- SQL Server; behaviour per Microsoft docs):
-- CustomerId | Name        | IsDeleted
-- 1          | Asha Rao    | 1
-- 2          | Vikram Shah | 1
-- 3          | Meera Iyer  | 0
```

The trigger fires before any change; since the DELETE is replaced, constraints and the physical delete are bypassed and only the UPDATE runs. `deleted` holds the rows the statement targeted, so the join processes all of them at once. Only one INSTEAD OF trigger per action per table is allowed.
हिंदी: Trigger पहले चलता है और DELETE की जगह ले लेता है। `deleted` में target rows होती हैं। एक table पर हर action के लिए एक ही INSTEAD OF trigger।

## [Q096. inserted and deleted Tables](../../sqlserver-practice/06-functions-views-triggers/096-inserted-and-deleted-tables.md)

**Q.**

What do the `inserted` and `deleted` tables contain for INSERT, UPDATE and DELETE statements? Show how to detect which operation fired a trigger and compare old vs new salary for a multi-row UPDATE.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Employees (
  EmployeeId INT PRIMARY KEY,
  Name       NVARCHAR(100) NOT NULL,
  Salary     DECIMAL(10,2) NOT NULL
);

CREATE TABLE dbo.SalaryChangeLog (
  LogId      INT IDENTITY(1,1) PRIMARY KEY,
  EmployeeId INT NOT NULL,
  Operation  VARCHAR(10) NOT NULL,
  OldSalary  DECIMAL(10,2) NULL,
  NewSalary  DECIMAL(10,2) NULL
);
GO

-- ============================================
-- SOLUTION
-- ============================================

CREATE OR ALTER TRIGGER dbo.trg_Employees_Log
ON dbo.Employees
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
  SET NOCOUNT ON;

  -- FULL JOIN pairs old and new images; unmatched side = INSERT or DELETE
  INSERT INTO dbo.SalaryChangeLog (EmployeeId, Operation, OldSalary, NewSalary)
  SELECT COALESCE(i.EmployeeId, d.EmployeeId),
         CASE WHEN d.EmployeeId IS NULL THEN 'INSERT'
              WHEN i.EmployeeId IS NULL THEN 'DELETE'
              ELSE 'UPDATE' END,
         d.Salary,
         i.Salary
  FROM inserted i
  FULL OUTER JOIN deleted d ON d.EmployeeId = i.EmployeeId
  WHERE d.EmployeeId IS NULL OR i.EmployeeId IS NULL OR d.Salary <> i.Salary;
END;
GO

INSERT INTO dbo.Employees VALUES (1, N'Ravi', 50000), (2, N'Neha', 55000);
UPDATE dbo.Employees SET Salary = Salary + 5000 WHERE EmployeeId IN (1, 2);
DELETE FROM dbo.Employees WHERE EmployeeId = 1;

SELECT LogId, EmployeeId, Operation, OldSalary, NewSalary FROM dbo.SalaryChangeLog ORDER BY LogId;

-- EXPECTED OUTPUT (same sequence reproduced with three row-level triggers on SQLite using
-- OLD/NEW; the single FULL JOIN trigger is not executed on SQL Server; in SQL Server the two
-- UPDATE rows come from ONE trigger run. LogId order within one statement is not guaranteed):
-- LogId | EmployeeId | Operation | OldSalary | NewSalary
-- 1     | 1          | INSERT    | NULL      | 50000.00
-- 2     | 2          | INSERT    | NULL      | 55000.00
-- 3     | 1          | UPDATE    | 50000.00  | 55000.00
-- 4     | 2          | UPDATE    | 55000.00  | 60000.00
-- 5     | 1          | DELETE    | 55000.00  | NULL
```

Joining the two pseudo-tables on the primary key gives old and new values side by side for every row. A row missing on one side tells you the operation, so one trigger covers all three DML types. They are scoped to the trigger and live only for the duration of the statement.
हिंदी: Primary key पर join करो तो old और new values साथ मिलती हैं। कोई side missing हो तो operation पता चल जाता है। ये tables सिर्फ़ trigger के अंदर और statement तक ही होती हैं।

## [Q097. Audit Trigger Pattern](../../sqlserver-practice/06-functions-views-triggers/097-audit-trigger-pattern.md)

**Q.**

Audit every INSERT, UPDATE and DELETE on Employees: who changed what, when, and the old and new row as JSON. It must be correct for multi-row statements and must not log updates that changed nothing.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Employees (
  EmployeeId INT PRIMARY KEY,
  Name       NVARCHAR(100) NOT NULL,
  Salary     DECIMAL(10,2) NOT NULL
);

CREATE TABLE dbo.EmployeeAudit (
  AuditId    BIGINT IDENTITY(1,1) PRIMARY KEY,
  EmployeeId INT NOT NULL,
  Action     VARCHAR(10) NOT NULL,
  OldValues  NVARCHAR(MAX) NULL,
  NewValues  NVARCHAR(MAX) NULL,
  ChangedBy  NVARCHAR(128) NOT NULL DEFAULT SUSER_SNAME(),
  ChangedAt  DATETIME2(3) NOT NULL DEFAULT SYSUTCDATETIME()
);
GO

-- ============================================
-- SOLUTION
-- ============================================

CREATE OR ALTER TRIGGER dbo.trg_Employees_Audit
ON dbo.Employees
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
  SET NOCOUNT ON;
  IF NOT EXISTS (SELECT 1 FROM inserted) AND NOT EXISTS (SELECT 1 FROM deleted) RETURN;

  DECLARE @user NVARCHAR(128) = COALESCE(CONVERT(NVARCHAR(128), SESSION_CONTEXT(N'AppUser')), SUSER_SNAME());

  INSERT INTO dbo.EmployeeAudit (EmployeeId, Action, OldValues, NewValues, ChangedBy)
  SELECT COALESCE(i.EmployeeId, d.EmployeeId),
         CASE WHEN d.EmployeeId IS NULL THEN 'INSERT'
              WHEN i.EmployeeId IS NULL THEN 'DELETE' ELSE 'UPDATE' END,
         (SELECT d.Name, d.Salary FOR JSON PATH, WITHOUT_ARRAY_WRAPPER),
         (SELECT i.Name, i.Salary FOR JSON PATH, WITHOUT_ARRAY_WRAPPER),
         @user
  FROM inserted i
  FULL OUTER JOIN deleted d ON d.EmployeeId = i.EmployeeId
  WHERE d.EmployeeId IS NULL OR i.EmployeeId IS NULL           -- insert / delete
     OR d.Name <> i.Name OR d.Salary <> i.Salary;              -- real update only
END;
GO

EXEC sys.sp_set_session_context @key = N'AppUser', @value = N'priya@corp.com';

INSERT INTO dbo.Employees VALUES (1, N'Ravi', 50000), (2, N'Neha', 55000);
UPDATE dbo.Employees SET Salary = Salary + 5000 WHERE EmployeeId IN (1, 2);
DELETE FROM dbo.Employees WHERE EmployeeId = 1;

SELECT AuditId, EmployeeId, Action, OldValues, NewValues FROM dbo.EmployeeAudit ORDER BY AuditId;

-- EXPECTED OUTPUT (action/salary sequence derived from equivalent row-level triggers on SQLite;
-- the JSON text, FOR JSON PATH, SESSION_CONTEXT and the FULL JOIN trigger are not executed on
-- SQL Server, so the OldValues/NewValues columns are shown only as the salary pair):
-- AuditId | EmployeeId | Action | Old Salary | New Salary
-- 1       | 1          | INSERT | NULL       | 50000
-- 2       | 2          | INSERT | NULL       | 55000
-- 3       | 1          | UPDATE | 50000      | 55000
-- 4       | 2          | UPDATE | 55000      | 60000
-- 5       | 1          | DELETE | 55000      | NULL
```

Needs SQL Server 2016+ for `FOR JSON` and `SESSION_CONTEXT`.

The FULL JOIN of `inserted` and `deleted` yields old and new images in one set, whatever the DML type or row count. The WHERE keeps inserts, deletes and updates where a tracked column changed. SESSION_CONTEXT lets the app pass the real user, since a pooled connection always shows the same login.
हिंदी: FULL JOIN से हर DML और हर row का old/new एक साथ। Connection pool में login एक ही रहता है, इसलिए असली user SESSION_CONTEXT से भेजो।

## [Q098. Triggers — When NOT to Use Them](../../sqlserver-practice/06-functions-views-triggers/098-triggers-when-not-to-use-them.md)

**Q.**

A colleague proposes a trigger on Orders that updates Customers.TotalSpent, sends email via a linked server and recalculates inventory. Explain why this is risky, give the trigger-free alternatives, and show a correct set-based version if a trigger is truly needed.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Customers (CustomerId INT PRIMARY KEY, Name NVARCHAR(100) NOT NULL, TotalSpent DECIMAL(12,2) NOT NULL DEFAULT 0);
CREATE TABLE dbo.Orders (OrderId INT IDENTITY(1,1) PRIMARY KEY, CustomerId INT NOT NULL, Amount DECIMAL(10,2) NOT NULL);

INSERT INTO dbo.Customers (CustomerId, Name) VALUES (1, N'Asha Rao'), (2, N'Vikram Shah');
GO

-- ============================================
-- SOLUTION
-- ============================================

-- ❌ The risky version (row-assumptions, side effects)
-- CREATE TRIGGER dbo.trg_Bad ON dbo.Orders AFTER INSERT AS
-- BEGIN
--   DECLARE @c INT, @a DECIMAL(10,2);
--   SELECT @c = CustomerId, @a = Amount FROM inserted;     -- one row only!
--   UPDATE dbo.Customers SET TotalSpent += @a WHERE CustomerId = @c;
--   EXEC msdb.dbo.sp_send_dbmail ...;                       -- external call inside the transaction
-- END;

-- ✅ If a trigger is justified: tiny, set-based, no external side effects
CREATE OR ALTER TRIGGER dbo.trg_Orders_UpdateTotal
ON dbo.Orders
AFTER INSERT
AS
BEGIN
  SET NOCOUNT ON;

  UPDATE c
  SET c.TotalSpent = c.TotalSpent + s.Total
  FROM dbo.Customers c
  JOIN (SELECT CustomerId, SUM(Amount) AS Total FROM inserted GROUP BY CustomerId) s
    ON s.CustomerId = c.CustomerId;
END;
GO

INSERT INTO dbo.Orders (CustomerId, Amount) VALUES (1, 100), (1, 250), (2, 80);

SELECT CustomerId, Name, TotalSpent FROM dbo.Customers ORDER BY CustomerId;

-- EXPECTED OUTPUT (hand-checked: customer 1 = 100 + 250, customer 2 = 80; the trigger is not
-- executed on SQL Server; behaviour per Microsoft docs):
-- CustomerId | Name        | TotalSpent
-- 1          | Asha Rao    | 350.00
-- 2          | Vikram Shah | 80.00
```

Use something else when:
- Business rule across rows: a CHECK/FOREIGN KEY/UNIQUE constraint or filtered unique index.
- Derived value: computed column (Q029) or an indexed view instead of maintaining TotalSpent by hand.
- Audit/history: temporal tables (Q030) or OUTPUT.
- Workflow, email, queues: write to an outbox table in the same transaction and let a worker send it.
- Multi-step business logic: a stored procedure the application calls explicitly.

The set-based trigger aggregates `inserted` per customer so multi-row inserts are handled correctly, and it touches only local tables. Side effects such as email or linked-server calls are removed because they extend the transaction, can fail the original INSERT and cannot be rolled back. Better still, replace the trigger with a view or computed total.
हिंदी: Set-based trigger multi-row सही संभालता है। Email/linked server जैसी बाहरी calls हटाओ वरना original INSERT fail हो सकता है। बेहतर: trigger की जगह view/computed value।

## [Q099. Synonyms and Sequences](../../sqlserver-practice/06-functions-views-triggers/099-synonyms-and-sequences.md)

**Q.**

Your app reads `Customers` that is being moved from the `dbo` schema to a new `crm` schema (and later to another database). Keep old code working without editing every query, using a SYNONYM. Also, generate order numbers (1000, 1001, ...) shared by two tables using a SEQUENCE, and explain how a sequence differs from IDENTITY.

**A.**

```sql
-- Not executed on SQL Server (no instance available); behaviour per Microsoft docs.
-- ============================================
-- SETUP
-- ============================================
CREATE SCHEMA crm;
GO
CREATE TABLE crm.Customers (
  CustomerId INT          NOT NULL PRIMARY KEY,
  Name       VARCHAR(100) NOT NULL
);
INSERT INTO crm.Customers (CustomerId, Name) VALUES (1, 'Asha'), (2, 'Bilal');
GO

-- ============================================
-- SOLUTION 1: SYNONYM keeps legacy name dbo.Customers alive
-- ============================================
CREATE SYNONYM dbo.Customers FOR crm.Customers;
GO

SELECT CustomerId, Name FROM dbo.Customers;   -- old code, unchanged

-- Output:
-- CustomerId | Name
-- 1          | Asha
-- 2          | Bilal

-- Later, point it elsewhere WITHOUT touching callers (drop + create; ALTER SYNONYM does not exist):
DROP SYNONYM dbo.Customers;
CREATE SYNONYM dbo.Customers FOR ArchiveDb.crm.Customers;  -- cross-database
GO

-- ============================================
-- SOLUTION 2: SEQUENCE shared by two tables
-- ============================================
CREATE SEQUENCE dbo.OrderNumberSeq
  AS INT
  START WITH 1000
  INCREMENT BY 1
  NO CYCLE
  CACHE 50;                                   -- cached in memory; gaps possible after restart
GO

CREATE TABLE dbo.OnlineOrders (
  OrderNo INT NOT NULL DEFAULT (NEXT VALUE FOR dbo.OrderNumberSeq) PRIMARY KEY,
  Item    VARCHAR(50) NOT NULL
);
CREATE TABLE dbo.StoreOrders (
  OrderNo INT NOT NULL DEFAULT (NEXT VALUE FOR dbo.OrderNumberSeq) PRIMARY KEY,
  Item    VARCHAR(50) NOT NULL
);

INSERT INTO dbo.OnlineOrders (Item) VALUES ('Keyboard');
INSERT INTO dbo.StoreOrders  (Item) VALUES ('Mouse');
INSERT INTO dbo.OnlineOrders (Item) VALUES ('Monitor');

SELECT OrderNo, Item FROM dbo.OnlineOrders ORDER BY OrderNo;
SELECT OrderNo, Item FROM dbo.StoreOrders  ORDER BY OrderNo;

-- Output (single session, fresh sequence):
-- OnlineOrders: 1000 Keyboard | 1002 Monitor
-- StoreOrders : 1001 Mouse
-- (numbers never repeat across both tables)

-- Get the number BEFORE inserting (impossible with IDENTITY):
DECLARE @n INT = NEXT VALUE FOR dbo.OrderNumberSeq;   -- 1003
```

A synonym is resolved at name-binding time, so callers keep using `dbo.Customers` while the real object moves; it stores no data and no permissions of the target. A sequence is its own object, so the DEFAULT on each table asks the same counter for the next value. Values are not rolled back on transaction rollback, so gaps are normal.
हिंदी: Synonym सिर्फ pointer है, data नहीं रखता। Sequence एक shared counter है; rollback होने पर भी number वापस नहीं आता, इसलिए gaps normal हैं।

## [Q100. Cursors vs Set-Based Thinking](../../sqlserver-practice/06-functions-views-triggers/100-cursors-vs-set-based-thinking.md)

**Q.**

Assign a loyalty `Tier` to every customer: Gold if total order amount >= 1000, Silver if >= 500, else Bronze. First write it with a CURSOR (row-by-row), then rewrite it as one set-based UPDATE. Explain why the second is preferred and when a cursor is still acceptable.

**A.**

```sql
-- Not executed on SQL Server (no instance available). Expected output derived from an
-- equivalent UPDATE ... CASE query on SQLite; not executed on SQL Server.
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Customers (
  CustomerId INT PRIMARY KEY,
  Name       VARCHAR(50) NOT NULL,
  Tier       VARCHAR(10) NOT NULL DEFAULT 'Bronze'
);
CREATE TABLE Orders (
  OrderId    INT PRIMARY KEY,
  CustomerId INT NOT NULL REFERENCES Customers(CustomerId),
  Amount     DECIMAL(10,2) NOT NULL
);
INSERT INTO Customers (CustomerId, Name) VALUES (1,'Asha'),(2,'Bilal'),(3,'Chen'),(4,'Divya'),(5,'Emeka');
INSERT INTO Orders VALUES (1,1,600),(2,1,500),(3,2,300),(4,2,250),(5,3,100),(6,4,1200),(7,4,50);
GO

-- ============================================
-- SOLUTION A: CURSOR (works, but slow at scale)
-- ============================================
DECLARE @id INT, @total DECIMAL(12,2);
DECLARE cur CURSOR LOCAL FAST_FORWARD FOR
  SELECT c.CustomerId, ISNULL(SUM(o.Amount), 0)
  FROM Customers c LEFT JOIN Orders o ON o.CustomerId = c.CustomerId
  GROUP BY c.CustomerId;
OPEN cur;
FETCH NEXT FROM cur INTO @id, @total;
WHILE @@FETCH_STATUS = 0
BEGIN
  UPDATE Customers
  SET Tier = CASE WHEN @total >= 1000 THEN 'Gold' WHEN @total >= 500 THEN 'Silver' ELSE 'Bronze' END
  WHERE CustomerId = @id;                      -- one UPDATE per customer
  FETCH NEXT FROM cur INTO @id, @total;
END
CLOSE cur;
DEALLOCATE cur;
GO

-- ============================================
-- SOLUTION B: SET-BASED (one statement)
-- ============================================
UPDATE c
SET c.Tier = CASE WHEN t.Total >= 1000 THEN 'Gold'
                  WHEN t.Total >= 500  THEN 'Silver'
                  ELSE 'Bronze' END
FROM Customers c
LEFT JOIN (SELECT CustomerId, SUM(Amount) AS Total FROM Orders GROUP BY CustomerId) t
       ON t.CustomerId = c.CustomerId;

SELECT CustomerId, Name, Tier FROM Customers ORDER BY CustomerId;

-- Output (same for A and B):
-- CustomerId | Name   | Tier
-- 1          | Asha   | Gold      (1100)
-- 2          | Bilal  | Silver    (550)
-- 3          | Chen   | Bronze    (100)
-- 4          | Divya  | Gold      (1250)
-- 5          | Emeka  | Bronze    (no orders)
```

The set-based UPDATE computes all totals in one aggregate pass and updates matching rows in one operation, one plan and one log batch instead of N statements and N round trips inside the loop. The LEFT JOIN keeps customers without orders (Emeka) so they still get the default tier. The cursor gives the same answer but costs per-row CPU, locks and log writes.
हिंदी: Set-based में एक plan, एक pass। Cursor में हर row पर अलग UPDATE। LEFT JOIN से बिना orders वाले customers भी आ जाते हैं।

## [Q101. User-Defined Table Types](../../sqlserver-practice/06-functions-views-triggers/101-user-defined-table-types.md)

**Q.**

Create an order with many line items in ONE round trip. Define a user-defined table type `dbo.OrderLineType (ProductId, Qty)`, a stored procedure that accepts it as a parameter, and show how Node.js (`mssql`) passes an array of lines.

**A.**

```sql
-- Not executed on SQL Server (no instance available). Expected output derived from an
-- equivalent join/sum on SQLite; TVP behaviour per Microsoft docs.
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Products (ProductId INT PRIMARY KEY, Name VARCHAR(50) NOT NULL, Price DECIMAL(10,2) NOT NULL);
INSERT INTO Products VALUES (10,'Keyboard',50.00),(20,'Mouse',20.00),(30,'Monitor',200.00);

CREATE TABLE Orders (OrderId INT IDENTITY(1,1) PRIMARY KEY, CustomerId INT NOT NULL, CreatedAt DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME());
CREATE TABLE OrderLines (
  OrderId INT NOT NULL REFERENCES Orders(OrderId),
  ProductId INT NOT NULL REFERENCES Products(ProductId),
  Qty INT NOT NULL CHECK (Qty > 0),
  UnitPrice DECIMAL(10,2) NOT NULL,
  PRIMARY KEY (OrderId, ProductId)
);
GO

-- ============================================
-- 1) The table type
-- ============================================
CREATE TYPE dbo.OrderLineType AS TABLE (
  ProductId INT NOT NULL PRIMARY KEY,   -- PK rejects duplicate products in the payload
  Qty       INT NOT NULL CHECK (Qty > 0)
);
GO

-- ============================================
-- 2) Procedure taking the TVP
-- ============================================
CREATE PROCEDURE dbo.usp_CreateOrder
  @CustomerId INT,
  @Lines      dbo.OrderLineType READONLY,     -- READONLY is mandatory
  @OrderId    INT OUTPUT
AS
BEGIN
  SET NOCOUNT ON;
  SET XACT_ABORT ON;
  BEGIN TRAN;
    INSERT INTO Orders (CustomerId) VALUES (@CustomerId);
    SET @OrderId = SCOPE_IDENTITY();

    INSERT INTO OrderLines (OrderId, ProductId, Qty, UnitPrice)
    SELECT @OrderId, l.ProductId, l.Qty, p.Price
    FROM @Lines l
    JOIN Products p ON p.ProductId = l.ProductId;
  COMMIT;
END
GO

-- ============================================
-- 3) Call it from T-SQL
-- ============================================
DECLARE @Lines dbo.OrderLineType, @NewId INT;
INSERT INTO @Lines (ProductId, Qty) VALUES (10,2),(30,1),(20,3);
EXEC dbo.usp_CreateOrder @CustomerId = 1, @Lines = @Lines, @OrderId = @NewId OUTPUT;

SELECT l.ProductId, p.Name, l.Qty, l.UnitPrice * l.Qty AS LineTotal
FROM OrderLines l JOIN Products p ON p.ProductId = l.ProductId
WHERE l.OrderId = @NewId ORDER BY l.ProductId;

-- Output:
-- ProductId | Name     | Qty | LineTotal
-- 10        | Keyboard | 2   | 100.00
-- 20        | Mouse    | 3   | 60.00
-- 30        | Monitor  | 1   | 200.00
-- (order total = 360.00)
```

```js
// Node.js (mssql package) - rows go as ONE parameter
const sql = require('mssql');
const tvp = new sql.Table('dbo.OrderLineType');   // must match the type name
tvp.columns.add('ProductId', sql.Int);
tvp.columns.add('Qty', sql.Int);
[[10, 2], [30, 1], [20, 3]].forEach(r => tvp.rows.add(...r));

const result = await pool.request()
  .input('CustomerId', sql.Int, 1)
  .input('Lines', tvp)                              // TVP
  .output('OrderId', sql.Int)
  .execute('dbo.usp_CreateOrder');
console.log(result.output.OrderId);
```

The whole list arrives as a typed, indexed rowset, so the INSERT...SELECT joins it to Products in one set-based statement instead of N procedure calls. The PRIMARY KEY on the type rejects duplicate products early, and the transaction makes header + lines atomic.
हिंदी: पूरा array एक typed table के रूप में जाता है, इसलिए एक ही set-based INSERT चलता है। Type की PK duplicate lines रोकती है।
