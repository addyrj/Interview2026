# Interview Classics Q&A

## Important scenario Q&A

**Q. How do you present a SQL Server tuning result?**

**A.** State the user impact, show before-and-after execution plans and logical reads, and confirm the change holds under typical concurrent load.

## [Q172. WHERE vs HAVING](../../sqlserver-practice/12-interview-classics/172-where-vs-having.md)

**Q.**

Using an Orders table, return customers whose total of SHIPPED orders is above 200. Explain when a condition goes in WHERE and when in HAVING, and show why filtering in HAVING what belongs in WHERE is a performance smell.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Orders (
    OrderId    INT PRIMARY KEY,
    CustomerId INT,
    Status     VARCHAR(20),
    Amount     DECIMAL(10,2)
);

INSERT INTO Orders VALUES
  (1, 101, 'Shipped',   500),
  (2, 101, 'Cancelled', 200),
  (3, 102, 'Shipped',   150),
  (4, 102, 'Shipped',   900),
  (5, 103, 'Pending',   300),
  (6, 103, 'Shipped',    50),
  (7, 104, 'Cancelled', 700),
  (8, 101, 'Shipped',   100);

-- ============================================
-- SOLUTION: row filter in WHERE, group filter in HAVING
-- ============================================

SELECT CustomerId, SUM(Amount) AS Total, COUNT(*) AS Cnt
FROM Orders
WHERE Status = 'Shipped'          -- row-level: runs BEFORE grouping
GROUP BY CustomerId
HAVING SUM(Amount) > 200          -- group-level: needs the aggregate
ORDER BY CustomerId;

-- EXPECTED OUTPUT (derived from equivalent query on SQLite; not executed on SQL Server):
-- CustomerId | Total | Cnt
-- 101        | 600   | 2
-- 102        | 1050  | 2
-- (103 has only 50 shipped -> filtered by HAVING; 104 has no shipped rows -> filtered by WHERE)

-- ============================================
-- HAVING without WHERE: group-level condition on ALL rows
-- ============================================

SELECT CustomerId, SUM(Amount) AS Total
FROM Orders
GROUP BY CustomerId
HAVING COUNT(*) >= 2
ORDER BY CustomerId;

-- EXPECTED OUTPUT (SQLite-derived; not executed on SQL Server):
-- CustomerId | Total
-- 101        | 800
-- 102        | 1050
-- 103        | 350
```

WHERE runs early and shrinks the data before the expensive GROUP BY, and can use indexes on Status. HAVING can only evaluate after the aggregate exists, so it is the only place for `SUM(...) > 200`. In T-SQL you cannot reference the alias `Total` in HAVING, repeat the expression.
हिंदी: WHERE पहले rows घटाता है (index use हो सकता है)। Aggregate condition सिर्फ HAVING में। T-SQL में HAVING में alias नहीं चलता।

## [Q173. Clustered vs Non-Clustered Index — Explain with a Phone Book](../../sqlserver-practice/12-interview-classics/173-clustered-vs-nonclustered-phone-book.md)

**Q.**

Explain clustered vs non-clustered indexes to a non-technical person using a phone book, then show the T-SQL: create a table, a clustered and a non-clustered index, and a query that needs a key lookup.

**A.**

```sql
-- ============================================
-- PHONE BOOK ANALOGY
-- ============================================
-- Clustered index   = the printed phone book itself, sorted by LAST NAME.
--                     The entries (rows) ARE the pages. You can only sort the book one way.
-- Non-clustered idx = the index at the back "by phone number -> page number".
--                     Sorted differently, holds only the number + where to find the entry.
--                     Find by number: look up index, then flip to the page (= key lookup).
-- Covering index    = the back index also lists the name, so you never flip to the page.

-- ============================================
-- SETUP  (verified by sqlglot tsql parse; not executed on SQL Server)
-- ============================================

CREATE TABLE dbo.Customers (
    CustomerId INT           NOT NULL,
    LastName   NVARCHAR(50)  NOT NULL,
    FirstName  NVARCHAR(50)  NOT NULL,
    Phone      VARCHAR(20)   NOT NULL,
    City       NVARCHAR(50)  NULL,
    CONSTRAINT PK_Customers PRIMARY KEY CLUSTERED (CustomerId)   -- clustered = the data
);

INSERT INTO dbo.Customers (CustomerId, LastName, FirstName, Phone, City) VALUES
  (1, N'Sharma', N'Asha',  '9810000001', N'Delhi'),
  (2, N'Iyer',   N'Ravi',  '9810000002', N'Chennai'),
  (3, N'Khan',   N'Meera', '9810000003', N'Pune');

-- Non-clustered index on Phone: leaf = (Phone, CustomerId)
CREATE NONCLUSTERED INDEX IX_Customers_Phone ON dbo.Customers (Phone);

-- ============================================
-- QUERIES
-- ============================================

-- 1) Seek on non-clustered, then KEY LOOKUP into clustered for LastName, City
SELECT LastName, City FROM dbo.Customers WHERE Phone = '9810000002';

-- 2) Covering index removes the lookup
CREATE NONCLUSTERED INDEX IX_Customers_Phone_Cover
    ON dbo.Customers (Phone) INCLUDE (LastName, City);
SELECT LastName, City FROM dbo.Customers WHERE Phone = '9810000002';

-- EXPECTED OUTPUT (hand-checked on 3 rows; not executed on SQL Server):
-- LastName | City
-- Iyer     | Chennai
-- Plan shape (per Microsoft docs, not captured here): query 1 = Index Seek + Key Lookup;
-- query 2 = Index Seek only.
```

```text
Facts to state in the interview
- Only ONE clustered index per table (rows can be stored in one order); many non-clustered (limit 999 on modern versions).
- A table without a clustered index is a heap.
- PRIMARY KEY creates a CLUSTERED index by default, but you can choose NONCLUSTERED PK.
- Every non-clustered index carries the clustering key, so a WIDE clustering key bloats all indexes.
- Ideal clustering key: narrow, unique, static, ever-increasing (INT IDENTITY). Random GUIDs cause page splits.
```

The clustered index defines physical (logical-ordered) storage so range scans on its key are cheap. Non-clustered indexes trade extra storage and write cost for fast alternate lookups, and each non-covered hit costs a key lookup per row. INCLUDE columns make the index covering without widening the key.
हिंदी: Clustered = data की storage order। Non-clustered = alternate रास्ता + lookup cost। INCLUDE से lookup खत्म।

## [Q174. DELETE vs TRUNCATE vs DROP](../../sqlserver-practice/12-interview-classics/174-delete-vs-truncate-vs-drop.md)

**Q.**

Compare DELETE, TRUNCATE and DROP for an Orders table: logging, rollback, identity reset, WHERE support, triggers, foreign key behaviour, and permissions. Show each statement and a rollback demo.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Orders (
    OrderId    INT IDENTITY(1,1) PRIMARY KEY,
    CustomerId INT,
    Status     VARCHAR(20),
    Amount     DECIMAL(10,2)
);

INSERT INTO Orders (CustomerId, Status, Amount) VALUES
  (101, 'Shipped',   500),
  (101, 'Cancelled', 200),
  (102, 'Shipped',   150),
  (102, 'Shipped',   900),
  (103, 'Pending',   300),
  (103, 'Shipped',    50),
  (104, 'Cancelled', 700),
  (101, 'Shipped',   100);

-- ============================================
-- DELETE: selective, logged per row, fires triggers, identity NOT reset
-- ============================================

DELETE FROM Orders WHERE Status = 'Cancelled';
SELECT @@ROWCOUNT AS RowsDeleted;           -- immediately after the DELETE it would show 2
SELECT COUNT(*) AS Remaining FROM Orders;

-- EXPECTED OUTPUT (row counts derived from equivalent DELETE on SQLite; not executed on SQL Server).
-- Note: the SELECT @@ROWCOUNT above runs after the DELETE, so run them in that order.
-- RowsDeleted = 2
-- Remaining   = 6

-- ============================================
-- TRUNCATE: whole table, minimal logging, resets IDENTITY, no WHERE, no triggers
-- ============================================

BEGIN TRANSACTION;
    TRUNCATE TABLE Orders;
    SELECT COUNT(*) AS InsideTran FROM Orders;   -- 0
ROLLBACK TRANSACTION;                            -- TRUNCATE is transactional in SQL Server
SELECT COUNT(*) AS AfterRollback FROM Orders;    -- 6 (data is back)
-- Rollback behaviour per Microsoft docs (not executed here); MySQL would NOT roll this back.

TRUNCATE TABLE Orders;                           -- now for real
INSERT INTO Orders (CustomerId, Status, Amount) VALUES (105, 'Pending', 10);
SELECT OrderId FROM Orders;                      -- 1  (IDENTITY reseeded to its seed value)
-- After DELETE (not TRUNCATE) the next IDENTITY value would continue, not restart.

-- ============================================
-- DROP: object removed: data, indexes, constraints, permissions
-- ============================================

DROP TABLE Orders;
DROP TABLE IF EXISTS Orders;                     -- IF EXISTS: SQL Server 2016+
```

```text
Comparison (per Microsoft docs; not executed here)
                 DELETE            TRUNCATE                     DROP
Type             DML               DDL                          DDL
WHERE            yes               no                           n/a
Logging          every row         page deallocations (minimal) metadata
Rollback         yes               yes (inside a transaction)   yes (inside a transaction)
Identity         keeps counter     resets to seed               table gone
Triggers         DELETE triggers   do not fire                  n/a
FK referenced    allowed (checks)  BLOCKED if table is referenced by an FK (even if child empty)
Permission       DELETE            ALTER on table               ALTER on schema / CONTROL
Locks            row/page/table    schema-modify (Sch-M) table  Sch-M
```

DELETE has to find, lock, log and fire triggers per row, which is why it is slow on millions of rows but flexible. TRUNCATE deallocates data pages instead, so it is fast and resets IDENTITY, but it needs table-level ALTER rights and refuses when foreign keys reference the table. DROP changes metadata, so everything attached to the table vanishes.
हिंदी: DELETE row-by-row (धीमा, flexible)। TRUNCATE pages deallocate (तेज़, FK होने पर block)। DROP पूरी object हटाता है।

## [Q175. UNION vs UNION ALL](../../sqlserver-practice/12-interview-classics/175-union-vs-union-all.md)

**Q.**

You have customer lists from two years. Combine them into one result. What is the difference between `UNION` and `UNION ALL`, which is faster, and when is `UNION` the wrong choice?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Customers2023 (Email VARCHAR(100) NOT NULL, Name VARCHAR(50) NOT NULL);
CREATE TABLE dbo.Customers2024 (Email VARCHAR(100) NOT NULL, Name VARCHAR(50) NOT NULL);

INSERT INTO dbo.Customers2023 (Email, Name) VALUES
  ('asha@shop.in',  'Asha'),
  ('ravi@shop.in',  'Ravi'),
  ('meena@shop.in', 'Meena');

INSERT INTO dbo.Customers2024 (Email, Name) VALUES
  ('ravi@shop.in',  'Ravi'),
  ('meena@shop.in', 'Meena'),
  ('karan@shop.in', 'Karan'),
  ('karan@shop.in', 'Karan');   -- duplicate INSIDE the 2024 table itself

-- ============================================
-- UNION : distinct rows across both inputs
-- ============================================
SELECT Email, Name FROM dbo.Customers2023
UNION
SELECT Email, Name FROM dbo.Customers2024
ORDER BY Email;

-- Result derived from equivalent query on SQLite 3 (same semantics); not executed on SQL Server
-- Email          | Name
-- asha@shop.in   | Asha
-- karan@shop.in  | Karan     <- the in-table duplicate is removed too
-- meena@shop.in  | Meena
-- ravi@shop.in   | Ravi

-- ============================================
-- UNION ALL : every row, no distinct step
-- ============================================
SELECT Email, Name FROM dbo.Customers2023
UNION ALL
SELECT Email, Name FROM dbo.Customers2024
ORDER BY Email;

-- Email          | Name
-- asha@shop.in   | Asha
-- karan@shop.in  | Karan
-- karan@shop.in  | Karan
-- meena@shop.in  | Meena
-- meena@shop.in  | Meena
-- ravi@shop.in   | Ravi
-- ravi@shop.in   | Ravi      (7 rows in total)

-- Set operators that compare rows the same way:
SELECT Email FROM dbo.Customers2023 INTERSECT SELECT Email FROM dbo.Customers2024;
-- meena@shop.in, ravi@shop.in
SELECT Email FROM dbo.Customers2023 EXCEPT SELECT Email FROM dbo.Customers2024;
-- asha@shop.in
```

UNION compares whole rows, so it must sort or hash all rows to find duplicates, and that costs CPU, memory and possibly tempdb spills. UNION ALL streams rows straight through. Duplicate detection also treats two NULLs as equal, and in SQL Server the comparison follows the column collation.
हिंदी: UNION को पूरी row compare करनी पड़ती है, इसलिए sort/hash लगता है। UNION ALL सीधा stream। Duplicates ना हों तो ALL use करो।

## [Q176. Primary Key vs Unique Key vs Foreign Key](../../sqlserver-practice/12-interview-classics/176-primary-key-vs-unique-key-vs-foreign-key.md)

**Q.**

Explain the difference between primary key, unique key and foreign key with a Customers/Orders example. Include NULL behaviour, clustered index behaviour, and what happens on violations.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Customers (
  CustomerId INT IDENTITY(1,1) NOT NULL,
  Email      VARCHAR(100) NULL,
  Phone      VARCHAR(20)  NULL,
  CONSTRAINT PK_Customers PRIMARY KEY CLUSTERED (CustomerId),   -- identity of the row
  CONSTRAINT UQ_Customers_Email UNIQUE NONCLUSTERED (Email)     -- business rule
);

CREATE TABLE dbo.Orders (
  OrderId    INT IDENTITY(1,1) NOT NULL,
  CustomerId INT NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL,
  CONSTRAINT PK_Orders PRIMARY KEY CLUSTERED (OrderId),
  CONSTRAINT FK_Orders_Customers FOREIGN KEY (CustomerId)
      REFERENCES dbo.Customers (CustomerId)
);
CREATE INDEX IX_Orders_CustomerId ON dbo.Orders (CustomerId);   -- SQL Server does NOT auto-index FKs

SET IDENTITY_INSERT dbo.Customers ON;
INSERT INTO dbo.Customers (CustomerId, Email, Phone) VALUES
  (1, 'asha@shop.in', '999'),
  (2, 'ravi@shop.in', NULL);
SET IDENTITY_INSERT dbo.Customers OFF;

-- ============================================
-- VIOLATIONS (each statement fails; messages follow the pattern in the docs)
-- ============================================
SET IDENTITY_INSERT dbo.Customers ON;   -- explicit id needed to demonstrate a duplicate PK
INSERT INTO dbo.Customers (CustomerId, Email) VALUES (1, 'x@shop.in');
SET IDENTITY_INSERT dbo.Customers OFF;
-- duplicate PK  -> error 2627 (violation of PRIMARY KEY constraint)
INSERT INTO dbo.Customers (Email) VALUES ('asha@shop.in');
-- duplicate email -> error 2627 (violation of UNIQUE KEY constraint 'UQ_Customers_Email')
INSERT INTO dbo.Orders (CustomerId, Amount) VALUES (99, 10);
-- no such customer -> error 547 (INSERT conflicted with the FOREIGN KEY constraint)

-- Result of the three failing statements checked on SQLite 3 (equivalent schema):
--   duplicate PK      -> rejected
--   duplicate email   -> rejected
--   orphan order      -> rejected (FOREIGN KEY constraint failed)
-- Error numbers 2627 and 547 are from Microsoft docs; not executed on SQL Server.

-- NULL behaviour (UNIQUE):
INSERT INTO dbo.Customers (Email, Phone) VALUES (NULL, '1');   -- first NULL: OK
INSERT INTO dbo.Customers (Email, Phone) VALUES (NULL, '2');   -- second NULL: FAILS in SQL Server (2627)
-- SQLite/MySQL/PostgreSQL accept both rows (verified on SQLite 3). SQL Server's rule is per Microsoft docs;
-- not executed on SQL Server. Workaround: a FILTERED unique index:
CREATE UNIQUE INDEX UX_Customers_Email_NotNull ON dbo.Customers (Email) WHERE Email IS NOT NULL;
-- (use this INSTEAD of the UNIQUE constraint above if many NULL emails must be allowed)
```

PK and UNIQUE are both enforced by a unique index; the PK additionally forbids NULL and by default becomes the clustered index, deciding physical row order. The FK check makes SQL Server look up the parent key on insert/update of the child, and the referenced side must be a PK or UNIQUE. SQL Server treats NULLs as equal inside a unique index, hence only one NULL.
हिंदी: PK और UNIQUE दोनों के पीछे unique index होता है। FK parent में lookup करता है। SQL Server unique index में NULL को equal मानता है, इसलिए सिर्फ एक NULL।

## [Q177. What Is a Deadlock and How Do You Fix One](../../sqlserver-practice/12-interview-classics/177-what-is-a-deadlock-and-how-do-you-fix-one.md)

**Q.**

Two API requests each update the same two accounts in opposite order, and one of them fails with "Transaction was deadlocked ... chosen as the deadlock victim". Explain what a deadlock is, how SQL Server resolves it, how you find the cause, and how you fix and handle it in code.

**A.**

```sql
-- ============================================
-- NOT EXECUTED ON SQL SERVER: deadlocks need two concurrent sessions, and no SQL Server
-- instance exists in the authoring environment. Behaviour per Microsoft docs; syntax parsed with sqlglot.
-- ============================================
CREATE TABLE dbo.Accounts (
  AccountId INT PRIMARY KEY,
  Balance   DECIMAL(12,2) NOT NULL
);
INSERT INTO dbo.Accounts VALUES (1, 1000.00), (2, 1000.00);

-- ---------- SESSION A ----------          -- ---------- SESSION B ----------
-- BEGIN TRAN;                              -- BEGIN TRAN;
-- UPDATE dbo.Accounts                      -- UPDATE dbo.Accounts
--    SET Balance = Balance - 10            --    SET Balance = Balance - 20
--  WHERE AccountId = 1;   -- X lock on 1   --  WHERE AccountId = 2;   -- X lock on 2
-- UPDATE dbo.Accounts                      -- UPDATE dbo.Accounts
--    SET Balance = Balance + 10            --    SET Balance = Balance + 20
--  WHERE AccountId = 2;   -- waits for B   --  WHERE AccountId = 1;   -- waits for A  => cycle
-- One session gets error 1205 and is rolled back; the other completes.

-- ============================================
-- FIX 1: same lock order everywhere (always lowest AccountId first)
-- ============================================
CREATE PROCEDURE dbo.usp_Transfer
  @FromId INT, @ToId INT, @Amount DECIMAL(12,2)
AS
BEGIN
  SET NOCOUNT ON;
  SET XACT_ABORT ON;
  BEGIN TRAN;
    -- touch rows in a deterministic order (lowest id first), independent of transfer direction
    DECLARE @Lo INT = CASE WHEN @FromId < @ToId THEN @FromId ELSE @ToId END;
    DECLARE @Hi INT = CASE WHEN @FromId < @ToId THEN @ToId ELSE @FromId END;

    UPDATE dbo.Accounts SET Balance = Balance WHERE AccountId = @Lo;   -- lock lower id first
    UPDATE dbo.Accounts SET Balance = Balance WHERE AccountId = @Hi;   -- then the higher id

    UPDATE dbo.Accounts SET Balance = Balance - @Amount WHERE AccountId = @FromId;
    UPDATE dbo.Accounts SET Balance = Balance + @Amount WHERE AccountId = @ToId;
  COMMIT;
END;
GO

-- ============================================
-- FIND THE CAUSE
-- ============================================
-- The built-in system_health Extended Events session records deadlock graphs (xml_deadlock_report).
-- The graph XML lists the victim, each process' statement, and the locked resources
-- (key / page / object). Open the XML as a graph in SSMS. Trace flag 1222 writes the same to the error log.
-- Read the graph, find the two statements, check their lock order and the indexes they use.
```

```javascript
// Node.js: treat 1205 as retryable (the whole transaction must be re-run from BEGIN)
async function runTransferWithRetry(pool, from, to, amt, tries = 3) {
  for (let i = 1; ; i++) {
    try {
      return await pool.request()
        .input('FromId', sql.Int, from).input('ToId', sql.Int, to)
        .input('Amount', sql.Decimal(12, 2), amt)
        .execute('dbo.usp_Transfer');
    } catch (e) {
      if (e.number !== 1205 || i >= tries) throw e;
      await new Promise(r => setTimeout(r, 50 * i + Math.random() * 50)); // jittered backoff
    }
  }
}
```

A cycle needs opposite lock order. Acquiring locks in one consistent order removes the cycle, and short transactions plus supporting indexes shrink how long and how many locks are held. Retrying the victim is safe because SQL Server rolled the whole transaction back.
हिंदी: Lock order एक जैसा = cycle नहीं बनता। Transaction छोटी + सही index = कम locks। Victim को retry करो।

## [Q178. Stored Procedure vs Function](../../sqlserver-practice/12-interview-classics/178-stored-procedure-vs-function.md)

**Q.**

What is the difference between a stored procedure and a user-defined function in SQL Server? When do you pick which, and why can a scalar function make a query slow?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.OrderLines (
  OrderId   INT NOT NULL,
  LineNo    INT NOT NULL,
  Qty       INT NOT NULL,
  UnitPrice DECIMAL(10,2) NOT NULL,
  PRIMARY KEY (OrderId, LineNo)
);
INSERT INTO dbo.OrderLines VALUES
  (1, 1, 2, 250.00), (1, 2, 1, 100.00),
  (2, 1, 3,  50.00),
  (3, 1, 1, 900.00), (3, 2, 2,  25.00);
GO

-- ============================================
-- PROCEDURE: does work, returns a result set + OUTPUT parameter
-- ============================================
CREATE PROCEDURE dbo.usp_GetOrderSummary
  @OrderId INT,
  @Total   DECIMAL(12,2) OUTPUT
AS
BEGIN
  SET NOCOUNT ON;
  SELECT @Total = SUM(Qty * UnitPrice) FROM dbo.OrderLines WHERE OrderId = @OrderId;
  SELECT LineNo, Qty, UnitPrice, Qty * UnitPrice AS LineTotal
  FROM dbo.OrderLines WHERE OrderId = @OrderId ORDER BY LineNo;
END;
GO

-- ============================================
-- INLINE TABLE-VALUED FUNCTION: composable, used in FROM / APPLY
-- ============================================
CREATE FUNCTION dbo.fn_OrderTotals ()
RETURNS TABLE
AS
RETURN (
  SELECT OrderId, SUM(Qty * UnitPrice) AS Total
  FROM dbo.OrderLines
  GROUP BY OrderId
);
GO

-- SCALAR FUNCTION: returns one value (see the performance warning below)
CREATE FUNCTION dbo.fn_LineTotal (@Qty INT, @UnitPrice DECIMAL(10,2))
RETURNS DECIMAL(12,2)
AS
BEGIN
  RETURN @Qty * @UnitPrice;
END;
GO

-- ============================================
-- USAGE
-- ============================================
DECLARE @T DECIMAL(12,2);
EXEC dbo.usp_GetOrderSummary @OrderId = 1, @Total = @T OUTPUT;
SELECT @T AS Total;

SELECT o.OrderId, o.Total FROM dbo.fn_OrderTotals() AS o WHERE o.Total > 300 ORDER BY o.OrderId;

-- Result derived by hand-checked arithmetic and an equivalent query on SQLite 3; not executed on SQL Server
-- usp_GetOrderSummary(1): Total = 600.00 ; lines: (1, 2, 250.00, 500.00), (2, 1, 100.00, 100.00)
-- fn_OrderTotals() with Total > 300:
-- OrderId | Total
-- 1       | 600.00
-- 3       | 950.00      (order 2 = 150.00 is filtered out)
```

```javascript
// Node.js (mssql): procedure vs function call styles
const r = await pool.request().input('OrderId', sql.Int, 1)
  .output('Total', sql.Decimal(12, 2)).execute('dbo.usp_GetOrderSummary');   // r.recordset, r.output.Total
const t = await pool.request().query('SELECT OrderId, Total FROM dbo.fn_OrderTotals() WHERE Total > 300');
```

A function must be deterministic enough to sit inside a SELECT, so SQL Server forbids side effects (no INSERT/UPDATE on real tables, no transactions, no TRY/CATCH). Inline table-valued functions are expanded into the calling query like a parameterized view, so the optimizer sees through them. Procedures get their own cached plan and are the right place for transactions and orchestration.
हिंदी: Function में side-effect मना है, इसलिए query में बैठ सकता है। Inline TVF optimizer को दिखता है। Procedure = orchestration + transaction।

## [Q179. CTE vs Temp Table vs Table Variable](../../sqlserver-practice/12-interview-classics/179-cte-vs-temp-table-vs-table-variable.md)

**Q.**

You need the paid-spend per customer and then several follow-up steps on that result. When do you use a CTE, a `#temp` table, or a `@table` variable in SQL Server, and what are the real differences in storage, statistics, scope and performance?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Orders (
  OrderId    INT PRIMARY KEY,
  CustomerId INT NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL,
  Status     VARCHAR(20) NOT NULL
);
INSERT INTO dbo.Orders VALUES
  (1, 1, 500, 'Paid'), (2, 1, 700, 'Paid'), (3, 2, 300, 'Paid'),
  (4, 2, 200, 'Cancelled'), (5, 3, 900, 'Paid'), (6, 3, 100, 'Paid'), (7, 1, 50, 'Paid');

-- ============================================
-- 1) CTE : one statement, readable, no storage
-- ============================================
WITH Spend AS (
  SELECT CustomerId, SUM(Amount) AS Total, COUNT(*) AS Cnt
  FROM dbo.Orders WHERE Status = 'Paid' GROUP BY CustomerId
)
SELECT CustomerId, Total, Cnt FROM Spend WHERE Total >= 1000 ORDER BY CustomerId;

-- Result derived from equivalent query on SQLite 3; not executed on SQL Server
-- CustomerId | Total  | Cnt
-- 1          | 1250.00| 3
-- 3          | 1000.00| 2

-- ============================================
-- 2) #TEMP TABLE : reuse across statements, can index, has statistics
-- ============================================
SELECT CustomerId, SUM(Amount) AS Total
INTO #Spend
FROM dbo.Orders WHERE Status = 'Paid' GROUP BY CustomerId;

CREATE CLUSTERED INDEX IX_Spend ON #Spend (CustomerId);

SELECT CustomerId, Total FROM #Spend ORDER BY CustomerId;
-- CustomerId | Total
-- 1          | 1250.00
-- 2          | 300.00
-- 3          | 1000.00
-- (same aggregate, checked on SQLite 3)

DROP TABLE #Spend;

-- ============================================
-- 3) TABLE VARIABLE : tiny sets, batch scope, survives ROLLBACK of the outer transaction
-- ============================================
DECLARE @Spend TABLE (CustomerId INT PRIMARY KEY, Total DECIMAL(12,2));
INSERT INTO @Spend
SELECT CustomerId, SUM(Amount) FROM dbo.Orders WHERE Status = 'Paid' GROUP BY CustomerId;
SELECT COUNT(*) AS Customers FROM @Spend;      -- 3
```

```sql
-- Quick comparison (per Microsoft docs and widely documented behaviour)
-- Feature            | CTE              | #temp table        | @table variable
-- Stored             | no               | tempdb             | tempdb
-- Statistics         | n/a (base tables)| yes, auto-updated  | no column stats (deferred compilation helps on 2019+, compat 150)
-- Indexes            | n/a              | any                | only PK/UNIQUE inline (and inline index syntax on 2014+)
-- Scope              | one statement    | session (child procs can see it) | batch / procedure
-- Rolled back by tx  | n/a              | yes                | no
-- Reuse in same batch| re-evaluated     | read many times    | read many times
```

A CTE is inlined into the outer query, so the optimizer plans everything together and each reference may re-run the logic. A temp table is a real object with statistics, so later joins get good estimates and indexes help. Table variables skip statistics and recompilation, which is cheap for a few rows and harmful for thousands.
हिंदी: CTE inline होता है, हर reference पर दोबारा चल सकता है। #temp में statistics, इसलिए बड़े data पर बेहतर plan। @table छोटे data के लिए।

## [Q180. How Do You Optimize a Slow Query](../../sqlserver-practice/12-interview-classics/180-how-do-you-optimize-a-slow-query.md)

**Q.**

"This payments report took 2 seconds last month and takes 40 seconds now." Walk through how you diagnose and fix a slow query in SQL Server, with a concrete before/after.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Payments (
  PaymentId  INT IDENTITY(1,1) PRIMARY KEY,
  CustomerId INT NOT NULL,
  PaidOn     DATE NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL
);
INSERT INTO dbo.Payments (CustomerId, PaidOn, Amount) VALUES
  (1, '2024-01-31', 10), (1, '2024-02-01', 20), (2, '2024-02-15', 30),
  (2, '2024-02-29', 40), (3, '2024-03-01', 50);

-- ============================================
-- STEP 1: MEASURE (numbers, not feelings)
-- ============================================
SET STATISTICS IO ON;
SET STATISTICS TIME ON;
-- Also capture the ACTUAL execution plan in SSMS / Azure Data Studio (Ctrl+M).

-- ============================================
-- STEP 2: SLOW VERSION - function on the column makes the predicate non-SARGable
-- ============================================
SELECT PaymentId, PaidOn
FROM dbo.Payments
WHERE YEAR(PaidOn) = 2024 AND MONTH(PaidOn) = 2;
-- The function is evaluated per row: an index on PaidOn cannot be used for a seek -> scan.

-- ============================================
-- STEP 3: FIX - half-open date range on the bare column + supporting index
-- ============================================
CREATE INDEX IX_Payments_PaidOn ON dbo.Payments (PaidOn) INCLUDE (CustomerId, Amount);

SELECT PaymentId, PaidOn
FROM dbo.Payments
WHERE PaidOn >= '2024-02-01' AND PaidOn < '2024-03-01'
ORDER BY PaymentId;

-- Both queries return the same rows (checked on SQLite 3 with equivalent data; not executed on SQL Server)
-- PaymentId | PaidOn
-- 2         | 2024-02-01
-- 3         | 2024-02-15
-- 4         | 2024-02-29
-- Plan/IO improvement (scan -> seek, fewer logical reads) is expected per docs but is NOT shown here:
-- no SQL Server instance was available, so no plan or read counts are claimed.

-- ============================================
-- STEP 4: CHECKLIST when the query is still slow
-- ============================================
-- 1. Scan vs seek, key lookups on many rows  -> covering index / INCLUDE (Q103)
-- 2. Estimated vs actual rows far apart      -> UPDATE STATISTICS, parameter sniffing (Q109, Q181)
-- 3. Implicit conversion (NVARCHAR vs VARCHAR param) -> match types (Q143)
-- 4. Sort/hash spill warnings                -> better index order, more memory grant fit
-- 5. SELECT * / too many columns             -> select only what you need (Q144)
-- 6. Waiting, not working (blocking)         -> sys.dm_exec_requests, wait stats (Q123, Q148)
-- 7. Chatty app (N+1 queries)                -> batch/join in one round trip (Q152)
-- 8. Last: scale up hardware or tier
```

An index is sorted by the column value; once the column is wrapped in a function the engine cannot navigate the sort order and must compute the function for every row. A range on the bare column lets it seek straight to the month. Measuring logical reads before and after shows whether the fix actually helped.
हिंदी: Column पर function = index बेकार, पूरा scan। Bare column पर range = seek। Logical reads से सच पता चलता है।

## [Q181. What Is Parameter Sniffing](../../sqlserver-practice/12-interview-classics/181-what-is-parameter-sniffing.md)

**Q.**

`usp_GetOrdersByStatus @Status` runs in 5 ms for 'Pending' but crawls for 'Shipped', and sometimes the reverse after a restart. What is parameter sniffing, why does it happen, and what are your fixes?

**A.**

```sql
-- ============================================
-- SETUP (skewed data: 99.9 percent Shipped, 0.1 percent Pending)
-- ============================================
CREATE TABLE dbo.Orders (
  OrderId INT IDENTITY(1,1) PRIMARY KEY,
  Status  VARCHAR(20)  NOT NULL,
  Notes   VARCHAR(200) NULL
);
CREATE INDEX IX_Orders_Status ON dbo.Orders (Status);

-- Simplified load: 9990 Shipped + 10 Pending
INSERT INTO dbo.Orders (Status)
SELECT TOP (9990) 'Shipped' FROM sys.all_objects a CROSS JOIN sys.all_objects b;
INSERT INTO dbo.Orders (Status)
SELECT TOP (10) 'Pending' FROM sys.all_objects;

SELECT Status, COUNT(*) AS Cnt FROM dbo.Orders GROUP BY Status ORDER BY Cnt DESC;
-- Result derived from equivalent counts on SQLite 3; not executed on SQL Server
-- Status  | Cnt
-- Shipped | 9990
-- Pending | 10
GO

CREATE PROCEDURE dbo.usp_GetOrdersByStatus @Status VARCHAR(20)
AS
BEGIN
  SET NOCOUNT ON;
  SELECT OrderId, Status, Notes FROM dbo.Orders WHERE Status = @Status;
END;
GO

-- ============================================
-- THE PROBLEM (behaviour per Microsoft docs; plans are not reproduced here)
-- ============================================
EXEC dbo.usp_GetOrdersByStatus @Status = 'Pending';   -- compiled first: index seek + key lookups looks best for 10 rows
EXEC dbo.usp_GetOrdersByStatus @Status = 'Shipped';   -- reuses that plan: ~9990 key lookups instead of one scan

-- ============================================
-- DIAGNOSE: compare the plan's "Parameter Compiled Value" with "Runtime Value"
-- in the actual execution plan properties; check Query Store for multiple plans / regressions (Q113).
-- ============================================

-- ============================================
-- FIXES (pick by situation)
-- ============================================
-- 1) Recompile every time: always right, costs CPU per call. Good for rare / report procedures.
ALTER PROCEDURE dbo.usp_GetOrdersByStatus @Status VARCHAR(20)
AS
BEGIN
  SET NOCOUNT ON;
  SELECT OrderId, Status, Notes FROM dbo.Orders WHERE Status = @Status OPTION (RECOMPILE);
END;
GO

-- 2) Average plan instead of a sniffed one:
--    ... OPTION (OPTIMIZE FOR UNKNOWN)     -- uses density statistics, no specific value
-- 3) Plan for a typical value:
--    ... OPTION (OPTIMIZE FOR (@Status = 'Shipped'))
-- 4) Split logic: a "rare value" branch and a "common value" branch calling different sub-procedures.
-- 5) Query Store hints (Azure SQL / SQL Server 2022) to add hints without changing code.
-- 6) SQL Server 2022 (compat level 160): Parameter Sensitive Plan optimization can keep multiple
--    plans for one query automatically for some patterns. Do not assume it fixes every case.
```

```javascript
// Node.js: parameterized calls are required anyway (also stops SQL injection) and they use plan caching
const res = await pool.request()
  .input('Status', sql.VarChar(20), 'Pending')    // match the column type: avoids implicit conversion
  .execute('dbo.usp_GetOrdersByStatus');
```

Plan caching saves compile time, but the cached plan carries assumptions from the first value's row estimate. With skewed data those assumptions fail for other values: a seek plus lookups is great for 10 rows and awful for 9,990. OPTION (RECOMPILE) or OPTIMIZE FOR change which values the optimizer is allowed to rely on.
हिंदी: Plan cache compile time बचाता है, पर पहली value की assumptions साथ ले आता है। Skew में वही problem है।

## [Q182. Explain ACID and Isolation Levels](../../sqlserver-practice/12-interview-classics/182-explain-acid-and-isolation-levels.md)

**Q.**

Explain ACID with a money-transfer example, then explain SQL Server's isolation levels, which anomalies each prevents, and which one you would choose for an Express API.

**A.**

```sql
-- ============================================
-- NOT EXECUTED ON SQL SERVER: isolation anomalies need two concurrent sessions and no SQL Server
-- instance exists in the authoring environment. Behaviour per Microsoft docs; syntax parsed with sqlglot.
-- ============================================
CREATE TABLE dbo.Accounts (
  AccountId INT PRIMARY KEY,
  Balance   DECIMAL(12,2) NOT NULL CONSTRAINT CK_Balance_NonNegative CHECK (Balance >= 0)
);
INSERT INTO dbo.Accounts VALUES (1, 1000.00), (2, 500.00);

-- ATOMICITY + CONSISTENCY + DURABILITY in one transaction
SET XACT_ABORT ON;            -- any runtime error aborts and rolls back the whole transaction
BEGIN TRANSACTION;
  UPDATE dbo.Accounts SET Balance = Balance - 200 WHERE AccountId = 1;
  UPDATE dbo.Accounts SET Balance = Balance + 200 WHERE AccountId = 2;
COMMIT TRANSACTION;           -- durable once the log record is hardened to disk
-- Hand-checked result: balances become 800.00 and 700.00 (total stays 1500.00)
-- A transfer of 5000 would violate CK_Balance_NonNegative -> error, XACT_ABORT rolls back -> 1000 / 500 remain.

-- ============================================
-- ISOLATION LEVELS (set per session / transaction)
-- ============================================
SET TRANSACTION ISOLATION LEVEL READ COMMITTED;     -- default (on-prem). Azure SQL DB: RCSI row versioning.
-- Others: READ UNCOMMITTED | REPEATABLE READ | SNAPSHOT | SERIALIZABLE

-- Check what your database uses:
SELECT name, is_read_committed_snapshot_on, snapshot_isolation_state_desc
FROM sys.databases WHERE name = DB_NAME();

-- Enabling row-versioning options (needs a quiet moment or WITH ROLLBACK IMMEDIATE):
ALTER DATABASE ShopDb SET READ_COMMITTED_SNAPSHOT ON WITH ROLLBACK IMMEDIATE;
ALTER DATABASE ShopDb SET ALLOW_SNAPSHOT_ISOLATION ON;
```

```sql
-- Anomalies prevented (per Microsoft documentation)
-- Level                | Dirty read | Non-repeatable read | Phantom   | Mechanism
-- READ UNCOMMITTED     | possible   | possible            | possible  | no shared locks (NOLOCK)
-- READ COMMITTED       | prevented  | possible            | possible  | shared locks released right after the read (or row versions with RCSI)
-- REPEATABLE READ      | prevented  | prevented           | possible  | shared locks held to end of transaction
-- SNAPSHOT             | prevented  | prevented           | prevented | row versions; update conflicts raise an error
-- SERIALIZABLE         | prevented  | prevented           | prevented | range locks held to end of transaction
```

```javascript
// Node.js (mssql): isolation level per transaction
const tx = new sql.Transaction(pool);
await tx.begin(sql.ISOLATION_LEVEL.READ_COMMITTED);   // or REPEATABLE_READ, SERIALIZABLE, SNAPSHOT
try {
  await new sql.Request(tx).query('UPDATE dbo.Accounts SET Balance = Balance - 200 WHERE AccountId = 1');
  await new sql.Request(tx).query('UPDATE dbo.Accounts SET Balance = Balance + 200 WHERE AccountId = 2');
  await tx.commit();
} catch (e) { await tx.rollback(); throw e; }
```

The transaction log is written before data pages (write-ahead logging), which gives atomic rollback and crash-safe durability; constraints supply consistency. Isolation uses either locks (readers block writers at higher levels) or row versions in tempdb/version store (readers do not block). Higher isolation holds more locks for longer, so deadlocks and blocking rise.
हिंदी: Write-ahead log से rollback और durability मिलती है। Isolation = locks या row versions। ऊँचा level = ज़्यादा blocking।

## [Q183. NOLOCK — Good or Bad?](../../sqlserver-practice/12-interview-classics/183-nolock-good-or-bad.md)

**Q.**

A reporting query on `Orders` is blocked by a long-running UPDATE, so a teammate adds `WITH (NOLOCK)` everywhere. Explain what NOLOCK really does, what anomalies it allows, and what you would use instead.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Orders (
  OrderId    INT IDENTITY(1,1) PRIMARY KEY,
  CustomerId INT NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL,
  Status     VARCHAR(20) NOT NULL
);
INSERT INTO dbo.Orders (CustomerId, Amount, Status) VALUES
  (1, 100.00, 'Paid'), (2, 250.00, 'Paid'), (3, 75.00, 'Pending');
GO

-- ============================================
-- DEMO: dirty read (two sessions)
-- ============================================
-- SESSION 1
BEGIN TRANSACTION;
UPDATE dbo.Orders SET Amount = 999999.00 WHERE OrderId = 1;   -- not committed yet

-- SESSION 2 (default READ COMMITTED): waits for Session 1's exclusive lock (blocked)
SELECT SUM(Amount) FROM dbo.Orders;

-- SESSION 2 with NOLOCK: returns immediately, but sees 999999.00 (dirty read)
SELECT SUM(Amount) FROM dbo.Orders WITH (NOLOCK);

-- SESSION 1
ROLLBACK;   -- the 999999.00 value never officially existed, yet the report showed it

-- Expected behaviour (per Microsoft docs; not executed on SQL Server):
--   NOLOCK query -> SUM = 1000324.00 (999999 + 250 + 75) while Session 1 is open
--   After ROLLBACK, true SUM = 425.00

-- ============================================
-- BETTER FIX: row versioning (readers don't block writers)
-- ============================================
ALTER DATABASE CURRENT SET READ_COMMITTED_SNAPSHOT ON WITH ROLLBACK IMMEDIATE;
-- Now the plain SELECT reads the last committed version -> no blocking, no dirty reads
SELECT SUM(Amount) FROM dbo.Orders;     -- 425.00 even while Session 1 is open
```

Result values above are hand-computed (100+250+75 = 425; 999999+250+75 = 1000324). Not executed on SQL Server; behaviour per Microsoft docs.

READ COMMITTED takes short shared locks, so it waits behind an uncommitted writer's exclusive lock. NOLOCK skips the shared lock, so there is nothing to wait for, but it also skips the guarantee that data is committed. RCSI keeps old row versions in tempdb (Azure SQL: in the database's version store) so readers get a consistent committed snapshot without blocking.
हिंदी: NOLOCK lock छोड़ देता है तो wait नहीं होता, पर committed होने की guarantee भी चली जाती है। RCSI पुराने version पढ़ता है, इसलिए safe है।

## [Q184. SQL Server vs MySQL vs PostgreSQL](../../sqlserver-practice/12-interview-classics/184-sql-server-vs-mysql-vs-postgresql.md)

**Q.**

You know MySQL/PostgreSQL and are moving to a SQL Server + Azure SQL project. Show how the same everyday tasks differ in T-SQL, and explain the architectural differences an interviewer expects.

Table used: `Employees(EmployeeId, Name, Dept, Salary)` and `Orders(OrderId, CustomerId, Amount)`.

**A.**

```sql
-- ============================================
-- SETUP (T-SQL)
-- ============================================
CREATE TABLE dbo.Employees (
  EmployeeId INT IDENTITY(1,1) PRIMARY KEY,   -- MySQL: AUTO_INCREMENT | PgSQL: GENERATED ... AS IDENTITY / SERIAL
  Name       NVARCHAR(100) NOT NULL,
  Dept       VARCHAR(50)   NOT NULL,
  Salary     DECIMAL(10,2) NOT NULL
);
INSERT INTO dbo.Employees (Name, Dept, Salary) VALUES
  (N'Alice', 'Engineering', 120000), (N'Bob', 'Sales', 90000), (N'Carol', 'Sales', 75000);
GO

-- 1) Limit rows
SELECT TOP (2) Name, Salary FROM dbo.Employees ORDER BY Salary DESC;          -- MySQL/PgSQL: ... LIMIT 2
SELECT Name FROM dbo.Employees ORDER BY Salary DESC
  OFFSET 1 ROWS FETCH NEXT 1 ROWS ONLY;                                      -- ORDER BY is mandatory; MySQL/PgSQL: LIMIT 1 OFFSET 1

-- 2) String concat, current time, null default
SELECT Name + ' (' + Dept + ')' AS Label,        -- MySQL: CONCAT() | PgSQL: ||   (CONCAT() works in T-SQL too)
       GETDATE()                AS Now_,          -- MySQL: NOW() | PgSQL: now()
       ISNULL(NULL, 'n/a')      AS Fallback       -- MySQL: IFNULL | PgSQL: COALESCE
FROM dbo.Employees;

-- 3) Upsert
-- T-SQL: MERGE (has known gotchas) or UPDATE-then-INSERT inside a transaction
-- MySQL: INSERT ... ON DUPLICATE KEY UPDATE | PgSQL: INSERT ... ON CONFLICT DO UPDATE

-- 4) Return the inserted row
INSERT INTO dbo.Employees (Name, Dept, Salary)
OUTPUT inserted.EmployeeId, inserted.Name
VALUES (N'Dan', 'Sales', 60000);                                              -- PgSQL: RETURNING | MySQL 8: no equivalent (LAST_INSERT_ID)

-- 5) Procedural code: T-SQL stored procedure
CREATE PROCEDURE dbo.usp_GetEmployeesByDept @Dept VARCHAR(50)
AS
BEGIN
  SET NOCOUNT ON;
  SELECT EmployeeId, Name, Salary FROM dbo.Employees WHERE Dept = @Dept;
END;
GO
EXEC dbo.usp_GetEmployeesByDept @Dept = 'Sales';

-- EXPECTED (query 1, TOP 2 by Salary DESC):
-- Name  | Salary
-- Alice | 120000.00
-- Bob   | 90000.00
-- Syntax comparison is documentation-level; not executed on SQL Server.
-- Result hand-checked from the 3 inserted rows (top 2 salaries).
```

| Area | SQL Server | MySQL (InnoDB) | PostgreSQL |
|---|---|---|---|
| Concurrency default | Locking (READ COMMITTED); RCSI optional (ON in Azure SQL DB) | MVCC, REPEATABLE READ default | MVCC, READ COMMITTED default |
| Procedural language | T-SQL | SQL/PSM | PL/pgSQL + many others |
| Plans/tuning | Plan cache, Query Store, rich DMVs | EXPLAIN / EXPLAIN ANALYZE | EXPLAIN ANALYZE |
| Clustered index | Table is the clustered index (if defined) | PK is always clustered | Heap + indexes (CLUSTER is one-off) |
| JSON | JSON functions on NVARCHAR (native json type only in newer versions) | native JSON | jsonb with GIN indexes |
| Cloud | Azure SQL DB / MI / VM | RDS, Cloud SQL | RDS, Azure Flexible Server, etc. |

Check the native `json` type availability against your target version in Microsoft docs.

Most differences are dialect (TOP vs LIMIT, `+` vs `||`) plus engine defaults (locking vs MVCC). Learn the dialect once, then think about isolation, plan caching and tempdb, because those cause the production problems. In SQL Server a stored procedure is the normal API for application code; in PostgreSQL/MySQL apps more often send parameterized SQL.
हिंदी: Dialect सीखना आसान है, असली फर्क isolation और engine behaviour का है। SQL Server में stored procedure आम तौर पर app की API होती है।

## [Q185. Normalization vs Denormalization](../../sqlserver-practice/12-interview-classics/185-normalization-vs-denormalization.md)

**Q.**

An `OrdersFlat` table stores customer name, city and product name on every order row. Normalize it to 3NF, then show one case where you would deliberately denormalize for read performance (an order total stored on the order).

**A.**

```sql
-- ============================================
-- SETUP: the un-normalized table
-- ============================================
CREATE TABLE dbo.OrdersFlat (
  OrderId      INT PRIMARY KEY,
  CustomerName VARCHAR(100),
  City         VARCHAR(50),
  ProductName  VARCHAR(100),
  UnitPrice    DECIMAL(10,2),
  Qty          INT
);
INSERT INTO dbo.OrdersFlat VALUES
  (1, 'Asha',  'Pune',   'Keyboard', 50.00, 2),
  (2, 'Asha',  'Pune',   'Mouse',    20.00, 1),
  (3, 'Bala',  'Delhi',  'Keyboard', 50.00, 1);
GO
-- Anomaly: if Asha moves to Mumbai you must update many rows; miss one and data disagrees.

-- ============================================
-- 3NF design
-- ============================================
CREATE TABLE dbo.Customers (
  CustomerId INT IDENTITY(1,1) PRIMARY KEY,
  Name       VARCHAR(100) NOT NULL,
  City       VARCHAR(50)  NOT NULL
);
CREATE TABLE dbo.Products (
  ProductId  INT IDENTITY(1,1) PRIMARY KEY,
  Name       VARCHAR(100) NOT NULL UNIQUE,
  UnitPrice  DECIMAL(10,2) NOT NULL
);
CREATE TABLE dbo.Orders (
  OrderId    INT PRIMARY KEY,
  CustomerId INT NOT NULL REFERENCES dbo.Customers(CustomerId),
  OrderTotal DECIMAL(12,2) NULL            -- deliberate denormalization (see below)
);
CREATE TABLE dbo.OrderItems (
  OrderId    INT NOT NULL REFERENCES dbo.Orders(OrderId),
  ProductId  INT NOT NULL REFERENCES dbo.Products(ProductId),
  Qty        INT NOT NULL,
  UnitPrice  DECIMAL(10,2) NOT NULL,       -- price AT TIME OF SALE (a snapshot, not redundancy)
  PRIMARY KEY (OrderId, ProductId)
);
GO

-- Denormalized read: total without joining/aggregating OrderItems each time
SELECT OrderId, OrderTotal FROM dbo.Orders WHERE CustomerId = 1;

-- Keep it correct: recompute on write (or use an indexed view / trigger)
UPDATE o SET OrderTotal = x.Total
FROM dbo.Orders o
JOIN (SELECT OrderId, SUM(Qty * UnitPrice) AS Total FROM dbo.OrderItems GROUP BY OrderId) x
  ON x.OrderId = o.OrderId;

-- EXPECTED: OrderTotal for order 1 (2 x 50.00) = 100.00 ; order 2 (1 x 20.00) = 20.00 ; order 3 = 50.00
-- Arithmetic hand-checked; the UPDATE ... FROM syntax is T-SQL and was only parse-checked, not executed on SQL Server.
-- MySQL/PgSQL: UPDATE ... JOIN (MySQL) / UPDATE ... FROM (PgSQL) differ in syntax.
```

Customer city depends only on the customer, product price on the product, so each moves to its own table keyed by that entity (3NF: non-key columns depend on the key, the whole key, nothing but the key). OrderItems keeps the sale-time price, which is history, not duplication. OrderTotal is a conscious copy that trades write cost for fast reads.
हिंदी: City customer पर depend करती है, इसलिए Customers table में। Sale-time price history है। OrderTotal जानबूझकर duplicate है।

## [Q186. Design a Schema for an E-Commerce Order System (SQL Server)](../../sqlserver-practice/12-interview-classics/186-design-ecommerce-order-schema-sql-server.md)

**Q.**

Design tables for customers, products, orders, order items and payments. Requirements: money is exact, an order has many items, price at purchase time is preserved, status values are controlled, stock cannot go negative, and the common query "latest 20 orders of a customer" is fast.

**A.**

```sql
-- ============================================
-- SCHEMA
-- ============================================
CREATE TABLE dbo.Customers (
  CustomerId INT IDENTITY(1,1) CONSTRAINT PK_Customers PRIMARY KEY,
  Email      NVARCHAR(256) NOT NULL CONSTRAINT UQ_Customers_Email UNIQUE,
  FullName   NVARCHAR(200) NOT NULL,
  CreatedAt  DATETIME2(3)  NOT NULL CONSTRAINT DF_Customers_CreatedAt DEFAULT SYSUTCDATETIME()
);

CREATE TABLE dbo.Products (
  ProductId  INT IDENTITY(1,1) CONSTRAINT PK_Products PRIMARY KEY,
  Sku        VARCHAR(40)   NOT NULL CONSTRAINT UQ_Products_Sku UNIQUE,
  Name       NVARCHAR(200) NOT NULL,
  Price      DECIMAL(10,2) NOT NULL CONSTRAINT CK_Products_Price CHECK (Price >= 0),
  StockQty   INT           NOT NULL CONSTRAINT CK_Products_Stock CHECK (StockQty >= 0),
  RowVer     ROWVERSION                      -- optimistic concurrency token
);

CREATE TABLE dbo.Orders (
  OrderId     BIGINT IDENTITY(1,1) CONSTRAINT PK_Orders PRIMARY KEY,
  CustomerId  INT NOT NULL CONSTRAINT FK_Orders_Customers REFERENCES dbo.Customers(CustomerId),
  Status      VARCHAR(20) NOT NULL CONSTRAINT DF_Orders_Status DEFAULT 'Pending'
              CONSTRAINT CK_Orders_Status CHECK (Status IN ('Pending','Paid','Shipped','Cancelled','Refunded')),
  OrderTotal  DECIMAL(12,2) NOT NULL CONSTRAINT DF_Orders_Total DEFAULT 0,
  CreatedAt   DATETIME2(3) NOT NULL CONSTRAINT DF_Orders_CreatedAt DEFAULT SYSUTCDATETIME()
);

CREATE TABLE dbo.OrderItems (
  OrderId    BIGINT NOT NULL CONSTRAINT FK_OrderItems_Orders REFERENCES dbo.Orders(OrderId) ON DELETE CASCADE,
  LineNo     INT    NOT NULL,
  ProductId  INT    NOT NULL CONSTRAINT FK_OrderItems_Products REFERENCES dbo.Products(ProductId),
  Qty        INT    NOT NULL CONSTRAINT CK_OrderItems_Qty CHECK (Qty > 0),
  UnitPrice  DECIMAL(10,2) NOT NULL,               -- price snapshot at purchase time
  LineTotal  AS (Qty * UnitPrice) PERSISTED,        -- computed column
  CONSTRAINT PK_OrderItems PRIMARY KEY (OrderId, LineNo)
);

CREATE TABLE dbo.Payments (
  PaymentId  BIGINT IDENTITY(1,1) CONSTRAINT PK_Payments PRIMARY KEY,
  OrderId    BIGINT NOT NULL CONSTRAINT FK_Payments_Orders REFERENCES dbo.Orders(OrderId),
  Amount     DECIMAL(12,2) NOT NULL CONSTRAINT CK_Payments_Amount CHECK (Amount > 0),
  Method     VARCHAR(20) NOT NULL,
  PaidAt     DATETIME2(3) NOT NULL CONSTRAINT DF_Payments_PaidAt DEFAULT SYSUTCDATETIME()
);
GO

-- ============================================
-- INDEXES for the real queries
-- ============================================
-- SQL Server does NOT auto-index foreign keys (MySQL InnoDB does; PostgreSQL does not).
CREATE INDEX IX_Orders_Customer_Created ON dbo.Orders (CustomerId, CreatedAt DESC) INCLUDE (Status, OrderTotal);
CREATE INDEX IX_OrderItems_Product      ON dbo.OrderItems (ProductId);
CREATE INDEX IX_Payments_Order          ON dbo.Payments (OrderId);
GO

-- Latest 20 orders of a customer -> index seek on (CustomerId), already ordered, covering
SELECT TOP (20) OrderId, Status, OrderTotal, CreatedAt
FROM dbo.Orders
WHERE CustomerId = 42
ORDER BY CreatedAt DESC;

-- EXPECTED: no rows on an empty schema. DDL/queries parse-checked with sqlglot (tsql); not executed on SQL Server.
-- Plan shape (index seek, no sort) is the expected design intent per Microsoft docs, not captured plan output.
```

DECIMAL avoids float rounding; CHECK/FK constraints put business rules in the database where every client obeys them; the UnitPrice snapshot keeps history correct when product prices change. The composite index (CustomerId, CreatedAt DESC) with INCLUDE serves the hot query with a seek and no sort.
हिंदी: Constraints DB level पर rules enforce करते हैं। UnitPrice snapshot history safe रखता है। (CustomerId, CreatedAt) index से query seek पर चलती है।

## [Q187. Second Highest Salary](../../sqlserver-practice/12-interview-classics/187-second-highest-salary.md)

**Q.**

From `Employees`, return the second highest distinct salary (NULL if it does not exist). Then return the second highest per department, with ties.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Employees (
  EmployeeId INT PRIMARY KEY,
  Name       VARCHAR(100),
  Dept       VARCHAR(50),
  Salary     DECIMAL(10,2)
);
INSERT INTO dbo.Employees VALUES
  (1,'Alice','Engineering',120000),(2,'Bob','Engineering',95000),(3,'Carol','Engineering',95000),
  (4,'Dave','Sales',90000),(5,'Eve','Sales',75000),
  (6,'Frank','Marketing',75000),(7,'Grace','Marketing',60000);
GO

-- 1) Subquery: MAX below the MAX (returns NULL automatically if no 2nd value)
SELECT MAX(Salary) AS SecondHighest
FROM dbo.Employees
WHERE Salary < (SELECT MAX(Salary) FROM dbo.Employees);

-- EXPECTED: SecondHighest = 95000.00

-- 2) DENSE_RANK
SELECT DISTINCT Salary AS SecondHighest
FROM (SELECT Salary, DENSE_RANK() OVER (ORDER BY Salary DESC) AS dr FROM dbo.Employees) t
WHERE dr = 2;

-- EXPECTED: 95000.00 (one row; zero rows if only one distinct salary)

-- 3) Per department, ties included
SELECT Dept, Name, Salary
FROM (SELECT Dept, Name, Salary,
             DENSE_RANK() OVER (PARTITION BY Dept ORDER BY Salary DESC) AS dr
      FROM dbo.Employees) t
WHERE dr = 2
ORDER BY Dept, Name;

-- EXPECTED:
-- Dept        | Name  | Salary
-- Engineering | Bob   | 95000.00
-- Engineering | Carol | 95000.00
-- Marketing   | Grace | 60000.00
-- Sales       | Eve   | 75000.00

-- Results derived from equivalent queries on SQLite (same data, same window syntax);
-- salary shown as 95000 there, DECIMAL(10,2) displays 95000.00. Not executed on SQL Server.
```

The subquery removes the top salary, so the remaining MAX is the second distinct value; an aggregate over zero rows returns NULL, which satisfies "NULL if missing". DENSE_RANK gives equal salaries the same rank without gaps, so rank 2 is always the second distinct value.
हिंदी: Top हटाकर बचे हुए में MAX = दूसरा। DENSE_RANK में ties को same rank मिलता है, gap नहीं।

## [Q188. Find Duplicate Rows](../../sqlserver-practice/12-interview-classics/188-find-duplicate-rows.md)

**Q.**

The Customers table has duplicate sign-ups (same email, sometimes different casing). (1) List the duplicated emails with counts. (2) Show every row that is a duplicate. (3) Delete the duplicates, keeping the lowest CustomerId, safely and inside a transaction.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Customers (
    CustomerId INT IDENTITY(1,1) PRIMARY KEY,
    FullName   NVARCHAR(100) NOT NULL,
    Email      NVARCHAR(255) NOT NULL,
    CreatedAt  DATE NOT NULL
);

INSERT INTO Customers (FullName, Email, CreatedAt) VALUES
 (N'Asha Rao',    N'asha@shop.com',   '2024-01-05'),
 (N'Asha R',      N'ASHA@shop.com',   '2024-02-11'),  -- same email, different case
 (N'Asha Rao',    N'asha@shop.com',   '2024-03-02'),
 (N'Vikram Sen',  N'vikram@shop.com', '2024-01-20'),
 (N'Meera Nair',  N'meera@shop.com',  '2024-02-01'),
 (N'Meera N',     N'meera@shop.com',  '2024-04-09'),
 (N'Rohit Jain',  N'rohit@shop.com',  '2024-03-15');
GO

-- ============================================
-- STEP 1: WHICH EMAILS ARE DUPLICATED?
-- ============================================
SELECT LOWER(Email) AS Email, COUNT(*) AS Occurrences
FROM Customers
GROUP BY LOWER(Email)
HAVING COUNT(*) > 1
ORDER BY Occurrences DESC, Email;

-- Output (result derived from equivalent query on SQLite; not executed on SQL Server):
-- Email          | Occurrences
-- asha@shop.com  | 3
-- meera@shop.com | 2

-- ============================================
-- STEP 2: SHOW THE EXTRA ROWS (everything except the survivor)
-- ============================================
SELECT CustomerId, Email, rn
FROM (
    SELECT CustomerId, Email,
           ROW_NUMBER() OVER (PARTITION BY LOWER(Email) ORDER BY CustomerId) AS rn
    FROM Customers
) t
WHERE rn > 1
ORDER BY CustomerId;

-- Output (SQLite equivalent):
-- CustomerId | Email          | rn
-- 2          | ASHA@shop.com  | 2
-- 3          | asha@shop.com  | 3
-- 6          | meera@shop.com | 2

-- ============================================
-- STEP 3: DELETE THEM SAFELY (T-SQL: DELETE through a CTE)
-- ============================================
BEGIN TRAN;

WITH Numbered AS (
    SELECT ROW_NUMBER() OVER (PARTITION BY LOWER(Email) ORDER BY CustomerId) AS rn
    FROM Customers
)
DELETE FROM Numbered WHERE rn > 1;

SELECT @@ROWCOUNT AS RowsDeleted;   -- expect 3 (checked via the same delete logic on SQLite)

-- Review, then COMMIT; (or ROLLBACK; if the count looks wrong)
COMMIT;

-- Remaining rows: CustomerId 1, 4, 5, 7

-- Prevent it from happening again:
CREATE UNIQUE INDEX UX_Customers_Email ON Customers (Email);
-- Note: default SQL Server collation is case-insensitive, so ASHA@ and asha@ collide here.
```

ROW_NUMBER restarts per email, so rn = 1 is the survivor and every rn > 1 is a duplicate. SQL Server lets DELETE target a CTE, which deletes the underlying base-table rows — no self-join or NOT IN needed. Wrapping it in a transaction with @@ROWCOUNT lets you verify before COMMIT.
हिंदी: rn = 1 बचता है, rn > 1 delete होता है। CTE पर DELETE चलाने से base table की rows हटती हैं। COMMIT से पहले @@ROWCOUNT check करो।

## [Q189. Write a Procedure to Transfer Money Safely](../../sqlserver-practice/12-interview-classics/189-write-a-procedure-to-transfer-money-safely.md)

**Q.**

Write usp_TransferFunds(@FromAccountId, @ToAccountId, @Amount) that moves money between accounts. It must be atomic, never overdraw, avoid deadlocks when two transfers run in opposite directions, write a ledger row, and surface errors to the caller (and to Node.js).

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Accounts (
    AccountId INT PRIMARY KEY,
    Holder    NVARCHAR(100) NOT NULL,
    Balance   DECIMAL(12,2) NOT NULL CONSTRAINT CK_Accounts_Balance CHECK (Balance >= 0)
);

CREATE TABLE TransferLedger (
    TransferId    BIGINT IDENTITY(1,1) PRIMARY KEY,
    FromAccountId INT NOT NULL REFERENCES Accounts(AccountId),
    ToAccountId   INT NOT NULL REFERENCES Accounts(AccountId),
    Amount        DECIMAL(12,2) NOT NULL CHECK (Amount > 0),
    CreatedAt     DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME()
);

INSERT INTO Accounts VALUES (1, N'Asha Rao', 1000.00), (2, N'Vikram Sen', 500.00);
GO

-- ============================================
-- PROCEDURE
-- ============================================
CREATE OR ALTER PROCEDURE dbo.usp_TransferFunds     -- CREATE OR ALTER: SQL Server 2016 SP1+
    @FromAccountId INT,
    @ToAccountId   INT,
    @Amount        DECIMAL(12,2)
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;                 -- any runtime error dooms + rolls back the transaction

    IF @Amount IS NULL OR @Amount <= 0 THROW 50001, 'Amount must be positive.', 1;
    IF @FromAccountId = @ToAccountId   THROW 50002, 'Cannot transfer to the same account.', 1;

    BEGIN TRY
        BEGIN TRAN;

        -- Lock BOTH rows in a fixed order (lowest id first) -> opposite transfers cannot deadlock
        DECLARE @First INT  = CASE WHEN @FromAccountId < @ToAccountId THEN @FromAccountId ELSE @ToAccountId END;
        DECLARE @Second INT = CASE WHEN @FromAccountId < @ToAccountId THEN @ToAccountId ELSE @FromAccountId END;
        DECLARE @Locked INT;

        SELECT @Locked = AccountId FROM Accounts WITH (UPDLOCK, ROWLOCK) WHERE AccountId = @First;
        IF @@ROWCOUNT = 0 THROW 50003, 'Account not found.', 1;
        SELECT @Locked = AccountId FROM Accounts WITH (UPDLOCK, ROWLOCK) WHERE AccountId = @Second;
        IF @@ROWCOUNT = 0 THROW 50003, 'Account not found.', 1;

        -- Check balance AFTER locking (otherwise another session can spend it in between)
        DECLARE @Balance DECIMAL(12,2);
        SELECT @Balance = Balance FROM Accounts WHERE AccountId = @FromAccountId;
        IF @Balance < @Amount
            THROW 50004, 'Insufficient funds.', 1;

        UPDATE Accounts SET Balance = Balance - @Amount WHERE AccountId = @FromAccountId;
        UPDATE Accounts SET Balance = Balance + @Amount WHERE AccountId = @ToAccountId;

        INSERT INTO TransferLedger (FromAccountId, ToAccountId, Amount)
        VALUES (@FromAccountId, @ToAccountId, @Amount);

        COMMIT;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK;
        THROW;                         -- re-raise original error to the caller
    END CATCH
END;
GO

-- ============================================
-- EXEC EXAMPLES
-- ============================================
EXEC dbo.usp_TransferFunds @FromAccountId = 1, @ToAccountId = 2, @Amount = 250.00;
SELECT AccountId, Balance FROM Accounts ORDER BY AccountId;

-- Expected (hand-checked arithmetic; NOT executed on SQL Server - behaviour per Microsoft docs):
-- AccountId | Balance
-- 1         | 750.00
-- 2         | 750.00
-- and one TransferLedger row (1 -> 2, 250.00). Total money stays 1500.00.

EXEC dbo.usp_TransferFunds 1, 2, 9999.00;
-- Raises our custom error 50004 'Insufficient funds.'; balances unchanged (rolled back).
```

```js
// Node.js (mssql): proc errors arrive as exceptions
const result = await pool.request()
  .input('FromAccountId', sql.Int, 1)
  .input('ToAccountId',   sql.Int, 2)
  .input('Amount',        sql.Decimal(12, 2), 250.00)
  .execute('dbo.usp_TransferFunds');
// catch (err) { err.number === 50004 -> 409 "Insufficient funds" ; deadlock victim -> retry }
```

One transaction makes debit, credit and ledger all-or-nothing; XACT_ABORT guarantees rollback even on errors TRY/CATCH might miss. UPDLOCK on both rows (consistently ordered) stops two sessions from reading the same balance, and the CHECK constraint is a last line of defence against negative balances.
हिंदी: एक transaction = सब या कुछ नहीं। UPDLOCK से दो sessions एक ही balance नहीं पढ़ पाते। CHECK constraint आख़िरी सुरक्षा है।

## [Q190. Pagination in SQL Server](../../sqlserver-practice/12-interview-classics/190-pagination-in-sql-server.md)

**Q.**

An Orders API needs paginated results (newest first), page size 4, with a total count for the UI. Show OFFSET/FETCH, explain why deep pages get slow, and show keyset (seek) pagination as the scalable alternative.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Orders (
    OrderId    INT IDENTITY(1,1) PRIMARY KEY,
    CustomerId INT NOT NULL,
    OrderDate  DATE NOT NULL,
    Total      DECIMAL(10,2) NOT NULL
);

-- 12 orders: OrderId 1..12, OrderDate = 2024-01-01 + (OrderId / 2) days, Total = OrderId * 10
-- (two orders per day on most days, so the date alone is NOT unique)
INSERT INTO Orders (CustomerId, OrderDate, Total) VALUES
 (2,'2024-01-01',10),(3,'2024-01-02',20),(4,'2024-01-02',30),(1,'2024-01-03',40),
 (2,'2024-01-03',50),(3,'2024-01-04',60),(4,'2024-01-04',70),(1,'2024-01-05',80),
 (2,'2024-01-05',90),(3,'2024-01-06',100),(4,'2024-01-06',110),(1,'2024-01-07',120);
GO

-- Supporting index for the sort:
CREATE INDEX IX_Orders_OrderDate_OrderId ON Orders (OrderDate DESC, OrderId DESC);
GO

-- ============================================
-- 1) OFFSET / FETCH  (page 2, size 4)
-- ============================================
DECLARE @Page INT = 2, @Size INT = 4;

SELECT OrderId, OrderDate, Total
FROM Orders
ORDER BY OrderDate DESC, OrderId DESC          -- OrderId = unique tiebreaker
OFFSET (@Page - 1) * @Size ROWS
FETCH NEXT @Size ROWS ONLY;

-- Output (equivalent LIMIT 4 OFFSET 4 on SQLite; not executed on SQL Server):
-- OrderId | OrderDate  | Total
-- 8       | 2024-01-05 | 80
-- 7       | 2024-01-04 | 70
-- 6       | 2024-01-04 | 60
-- 5       | 2024-01-03 | 50

-- ============================================
-- 2) TOTAL COUNT for the pager (one round trip)
-- ============================================
SELECT OrderId, OrderDate, Total,
       COUNT(*) OVER () AS TotalRows           -- 12 on every row
FROM Orders
ORDER BY OrderDate DESC, OrderId DESC
OFFSET 4 ROWS FETCH NEXT 4 ROWS ONLY;
-- TotalRows = 12 -> 3 pages of 4

-- ============================================
-- 3) KEYSET PAGINATION (next page after the last row seen: 2024-01-05, OrderId 9)
-- ============================================
DECLARE @LastDate DATE = '2024-01-05', @LastId INT = 9;

SELECT TOP (4) OrderId, OrderDate, Total
FROM Orders
WHERE OrderDate < @LastDate
   OR (OrderDate = @LastDate AND OrderId < @LastId)
ORDER BY OrderDate DESC, OrderId DESC;

-- Output (hand-checked against the full sorted list 12,11,10,9,8,7,6,5,...):
-- 8, 7, 6, 5  -> same rows as OFFSET page 2, but an index seek instead of skipping 4 rows
```

OFFSET/FETCH is the standard ANSI form (SQL Server 2012+) and is simple, but page N costs O(N x size) because skipped rows are still produced. Keyset turns the skip into a WHERE on the sort key, which the (OrderDate, OrderId) index seeks directly. The unique OrderId tiebreaker stops rows from repeating or vanishing between pages.
हिंदी: OFFSET में skip की गई rows भी process होती हैं। Keyset में WHERE से seek होता है। Unique tiebreaker (OrderId) के बिना pages में rows repeat या गायब हो सकती हैं।

## [Q191. How Would You Migrate 100M Rows with Zero Downtime](../../sqlserver-practice/12-interview-classics/191-how-would-you-migrate-100m-rows-with-zero-downtime.md)

**Q.**

Orders (100M rows) must move to a new table with a changed schema (e.g. Total widened, new Status column, clustered on a new key) while the application keeps reading and writing. Describe the approach and show the T-SQL for the batched backfill and the cutover.

**A.**

```sql
-- Not executed on SQL Server; behaviour per Microsoft docs. Table sizes below are tiny placeholders.

-- ============================================
-- 1) EXPAND: new table + capture ongoing changes
-- ============================================
CREATE TABLE dbo.Orders_New (
    OrderId    BIGINT        NOT NULL PRIMARY KEY,
    CustomerId INT           NOT NULL,
    OrderDate  DATE          NOT NULL,
    Total      DECIMAL(14,2) NOT NULL,
    Status     VARCHAR(20)   NOT NULL DEFAULT 'completed'
);
GO

CREATE OR ALTER TRIGGER dbo.trg_Orders_Sync ON dbo.Orders
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;
    DELETE n FROM dbo.Orders_New n JOIN deleted d ON d.OrderId = n.OrderId;   -- covers delete + update
    INSERT INTO dbo.Orders_New (OrderId, CustomerId, OrderDate, Total)
    SELECT OrderId, CustomerId, OrderDate, Total FROM inserted;
END;
GO

-- ============================================
-- 2) BACKFILL in small keyed batches (short locks, small log, resumable)
-- ============================================
DECLARE @From BIGINT = 0, @Batch INT = 50000, @MaxId BIGINT, @Rows INT = 1;

SELECT @MaxId = MAX(OrderId) FROM dbo.Orders;

WHILE @From < @MaxId
BEGIN
    INSERT INTO dbo.Orders_New (OrderId, CustomerId, OrderDate, Total)
    SELECT o.OrderId, o.CustomerId, o.OrderDate, o.Total
    FROM dbo.Orders o
    WHERE o.OrderId > @From AND o.OrderId <= @From + @Batch
      AND NOT EXISTS (SELECT 1 FROM dbo.Orders_New n WHERE n.OrderId = o.OrderId);  -- idempotent vs trigger

    SET @From = @From + @Batch;
    WAITFOR DELAY '00:00:00.200';      -- breathe: let log backups / replicas / users catch up
END;
GO

-- ============================================
-- 3) VERIFY before cutover
-- ============================================
SELECT (SELECT COUNT_BIG(*) FROM dbo.Orders)     AS OldRows,
       (SELECT COUNT_BIG(*) FROM dbo.Orders_New) AS NewRows;     -- must match (after traffic pause/lag = 0)
-- Optionally compare SUM(Total) and CHECKSUM_AGG(CHECKSUM(*)) per key range.

-- ============================================
-- 4) CUTOVER: metadata-only, seconds long
-- ============================================
BEGIN TRAN;
    DROP TRIGGER dbo.trg_Orders_Sync;
    EXEC sp_rename 'dbo.Orders',     'Orders_Old';
    EXEC sp_rename 'dbo.Orders_New', 'Orders';
COMMIT;
-- Keep Orders_Old for the rollback window, drop it later (CONTRACT step).
```

```js
// Node.js: deploy order that keeps zero downtime
// 1) deploy app that tolerates BOTH schemas (new column nullable/defaulted)
// 2) run migration (Flyway/dbmate) steps 1-3
// 3) cutover in a quiet minute; 4) deploy cleanup release; 5) drop old table days later
```

Each batch is a short transaction, so locks are brief, the log can truncate between batches, and the job can be stopped and resumed by key. The trigger keeps new writes flowing into the new table, and sp_rename is metadata-only so the final switch takes seconds, not hours.
हिंदी: छोटे batches = छोटे locks और छोटा log। Trigger नए changes sync रखता है। sp_rename सिर्फ metadata बदलता है, इसलिए cutover सेकंडों में होता है।
