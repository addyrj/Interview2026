# Ddl Datatypes Q&A

## Important scenario Q&A

**Q. Changing a column type causes long blocking in release. How do you reduce risk?**

**A.** Measure lock and rewrite impact on representative data, use compatible phased migration if needed and prepare recovery criteria.

## [Q021. Data Types — INT, BIGINT, DECIMAL, MONEY, FLOAT](../../sqlserver-practice/02-ddl-datatypes/021-data-types-int-bigint-decimal-money-float.md)

**Q.**

Choose data types for a Payments table: the key, a transaction amount, an exchange rate and a score. Show why `FLOAT` is wrong for money, why `MONEY` has a rounding trap, what integer division does, and the numeric ranges you must remember.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Payments (
  PaymentId    BIGINT        IDENTITY(1,1) PRIMARY KEY,   -- high-volume table: BIGINT key
  OrderId      INT           NOT NULL,
  Amount       DECIMAL(12,2) NOT NULL,                    -- exact, 2 decimal places
  ExchangeRate DECIMAL(9,6)  NOT NULL,                    -- rates need more scale
  RiskScore    FLOAT         NULL                         -- approximate is fine for scores/measurements
);

INSERT INTO Payments (OrderId, Amount, ExchangeRate, RiskScore) VALUES
  (1, 1999.99, 83.123456, 0.7312),
  (2,   49.50, 83.123456, NULL);
GO

-- ============================================
-- SOLUTION: the classic traps
-- ============================================

-- 1) FLOAT cannot represent 0.1 exactly; DECIMAL can
DECLARE @f FLOAT = 0.0, @d DECIMAL(10,2) = 0.0, @i INT = 0;
WHILE @i < 10
BEGIN
    SET @f += 0.1;
    SET @d += 0.1;
    SET @i += 1;
END
SELECT CASE WHEN @f = 1.0 THEN 'equal' ELSE 'NOT equal' END AS FloatCheck,
       CASE WHEN @d = 1.0 THEN 'equal' ELSE 'NOT equal' END AS DecimalCheck;

-- Output:
-- FloatCheck | DecimalCheck
-- NOT equal  | equal
-- (Ten additions of 0.1 as an IEEE double give 0.9999999999999999 in Python/SQLite; SQL Server
--  FLOAT is the same 8-byte IEEE type. DECIMAL sum 1.00 is exact. Not executed on SQL Server.)

-- 2) Integer division truncates
SELECT 7 / 2 AS IntDiv, 7 / 2.0 AS DecDiv, 7 % 2 AS Remainder;
-- Output:
-- IntDiv | DecDiv   | Remainder
-- 3      | 3.500000 | 1
-- (3 and 1 are standard; the 3.500000 scale follows SQL Server's decimal division rules per docs,
--  Python Decimal gave 3.5 - not executed on SQL Server.)

-- 3) MONEY rounds intermediate results to 4 decimals
DECLARE @m MONEY = 100;
SELECT @m / 3 * 3 AS MoneyResult;
-- Output:
-- MoneyResult
-- 99.9999
-- (99.9999 reproduced with Python Decimal: 100/3 rounded to 4 places = 33.3333, times 3. Not executed
--  on SQL Server; a DECIMAL with enough scale keeps more digits, but the exact result scale is per
--  SQL Server's precision rules and not shown here.)

-- 4) Overflow: INT max is 2,147,483,647
SELECT CAST(2147483647 AS BIGINT) + 1 AS BigintOk;     -- 2147483648
-- SELECT 2147483647 + 1;   -- raises "Arithmetic overflow error converting expression to data type int."
```

FLOAT stores a binary fraction, so most decimal fractions are approximations and `=` comparisons fail after arithmetic. DECIMAL stores digits exactly and keeps the scale you define. MONEY is really a scaled BIGINT with 4 decimals, so `/3*3` loses the last fraction, and mixed MONEY/DECIMAL arithmetic is another classic surprise.
हिंदी: FLOAT binary fraction है इसलिए = fail हो सकता है। DECIMAL exact digits रखता है। MONEY 4 decimals पर round करके 99.9999 जैसा result देता है।

## [Q022. VARCHAR vs NVARCHAR vs VARCHAR(MAX)](../../sqlserver-practice/02-ddl-datatypes/022-varchar-vs-nvarchar-vs-varchar-max.md)

**Q.**

A Customers table stores names (some in Hindi), emails and long notes. Which of VARCHAR, NVARCHAR and VARCHAR(MAX) do you use, what is the storage cost, what does the `N'...'` prefix do, and what are the `LEN` vs `DATALENGTH` and silent-truncation traps?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Customers (
  CustomerId INT IDENTITY(1,1) PRIMARY KEY,
  Name       NVARCHAR(100)  NOT NULL,   -- people names: Unicode
  Email      VARCHAR(255)   NOT NULL,   -- ASCII by spec: half the storage
  Notes      NVARCHAR(MAX)  NULL        -- free text
);

INSERT INTO Customers (Name, Email, Notes) VALUES
  (N'Aditya',  'aditya@example.com', NULL),
  (N'नमस्ते', 'namaste@example.com', N'VIP customer');
GO

-- ============================================
-- SOLUTION: storage and length behaviour
-- ============================================

SELECT
    LEN(Name)        AS Chars,
    DATALENGTH(Name) AS Bytes
FROM Customers
ORDER BY CustomerId;

-- Output:
-- Chars | Bytes
-- 6     | 12
-- 6     | 12
-- ("Aditya" has 6 letters; the Devanagari word is 6 UTF-16 code units. Both are NVARCHAR so 2 bytes
--  each. Counts confirmed with Python len() and UTF-16 encoding; not executed on SQL Server.)

-- Same text in VARCHAR is 1 byte per char for ASCII
SELECT DATALENGTH('Aditya') AS VarcharBytes, DATALENGTH(N'Aditya') AS NvarcharBytes;
-- Output:
-- VarcharBytes | NvarcharBytes
-- 6            | 12

-- LEN ignores trailing spaces, DATALENGTH does not
SELECT LEN('ab  ') AS LenResult, DATALENGTH('ab  ') AS BytesResult;
-- Output:
-- LenResult | BytesResult
-- 2         | 4

-- Without the N prefix the literal is converted to the database code page FIRST
SELECT 'नमस्ते' AS WithoutN, N'नमस्ते' AS WithN;
-- On a Latin1 (non-UTF-8) collation WithoutN shows ??????; WithN shows the Hindi text.
-- (Per Microsoft docs; depends on collation; not executed.)
```

NVARCHAR(100) means 100 UTF-16 code units (200 bytes); VARCHAR(100) means 100 bytes in the column's code page. Literals without `N` are VARCHAR, so non-Latin characters are lost before they reach the column. `LEN` counts characters excluding trailing spaces, `DATALENGTH` counts bytes.
हिंदी: N prefix के बिना literal पहले code page में बदलता है और Hindi '?' बन जाती है। LEN = characters (trailing space छोड़कर), DATALENGTH = bytes।

## [Q023. DATE, DATETIME, DATETIME2, DATETIMEOFFSET](../../sqlserver-practice/02-ddl-datatypes/023-date-datetime-datetime2-datetimeoffset.md)

**Q.**

Which date/time type should a new table use for order timestamps? Show the DATETIME rounding quirk, the `BETWEEN` end-of-day trap, and how DATETIMEOFFSET handles time zones, with the size and precision of each type.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Orders (
  OrderId   INT PRIMARY KEY,
  CreatedAt DATETIME2(3) NOT NULL,          -- millisecond precision, 7 bytes
  ShipDate  DATE         NULL,              -- date only
  PaidAt    DATETIMEOFFSET(0) NULL          -- keeps the offset the client used
);

INSERT INTO Orders (OrderId, CreatedAt) VALUES
  (1, '2024-01-01 09:00:00.000'),
  (2, '2024-01-01 23:59:59.500'),
  (3, '2024-01-02 00:00:00.000'),
  (4, '2024-01-02 10:30:00.000');
GO

-- ============================================
-- SOLUTION: all orders of 1 Jan 2024 - use a half-open range
-- ============================================

SELECT OrderId, CreatedAt
FROM Orders
WHERE CreatedAt >= '2024-01-01' AND CreatedAt < '2024-01-02'
ORDER BY OrderId;

-- Output:
-- OrderId | CreatedAt
-- 1       | 2024-01-01 09:00:00.000
-- 2       | 2024-01-01 23:59:59.500

-- Result derived from the equivalent range predicate on SQLite 3.49 (text timestamps); not executed
-- on SQL Server.

-- The tempting but WRONG version loses order 2:
SELECT OrderId FROM Orders
WHERE CreatedAt BETWEEN '2024-01-01' AND '2024-01-01 23:59:59';
-- Output (equivalent query on SQLite):
-- OrderId
-- 1

-- DATETIME rounds to .000 / .003 / .007 increments:
SELECT CAST('2024-01-01 23:59:59.999' AS DATETIME)    AS AsDatetime,
       CAST('2024-01-01 23:59:59.999' AS DATETIME2(3)) AS AsDatetime2;
-- Output per Microsoft docs (not executed here, no equivalent engine):
-- AsDatetime              | AsDatetime2
-- 2024-01-02 00:00:00.000 | 2024-01-01 23:59:59.999

-- Time zones with DATETIMEOFFSET
SELECT SWITCHOFFSET(CAST('2024-03-10 10:00:00 +05:30' AS DATETIMEOFFSET(0)), '+00:00') AS UtcValue;
-- Output per Microsoft docs (not executed): 2024-03-10 04:30:00 +00:00
```

A half-open range (`>= start AND < next day`) catches every instant regardless of precision and keeps the predicate SARGable. `BETWEEN ... 23:59:59` misses fractional seconds, and with DATETIME the end value `23:59:59.999` itself rounds up to the next day. DATETIMEOFFSET stores the instant plus offset, so converting to UTC is lossless.
हिंदी: Half-open range (>= start AND < next day) हमेशा सही रहती है। BETWEEN ... 23:59:59 fractional seconds खो देता है; DATETIME का .999 अगले दिन में round हो जाता है।

## [Q024. UNIQUEIDENTIFIER (GUID) vs INT Keys](../../sqlserver-practice/02-ddl-datatypes/024-uniqueidentifier-guid-vs-int-keys.md)

**Q.**

Should the Customers primary key be `INT IDENTITY` or `UNIQUEIDENTIFIER`? Explain NEWID() vs NEWSEQUENTIALID(), page splits on a clustered GUID key, the extra index size, and a design that gets the best of both (INT clustered key plus a GUID public id).

**A.**

```sql
-- ============================================
-- SETUP: INT clustered key + GUID as a public (external) identifier
-- ============================================

CREATE TABLE Customers (
  CustomerId INT IDENTITY(1,1) NOT NULL,
  PublicId   UNIQUEIDENTIFIER NOT NULL
             CONSTRAINT DF_Customers_PublicId DEFAULT NEWSEQUENTIALID(),
  Name       NVARCHAR(100) NOT NULL,
  CONSTRAINT PK_Customers PRIMARY KEY CLUSTERED (CustomerId),
  CONSTRAINT UQ_Customers_PublicId UNIQUE NONCLUSTERED (PublicId)
);

INSERT INTO Customers (PublicId, Name) VALUES
  ('6F9619FF-8B86-D011-B42D-00C04FC964FF', N'Asha'),
  ('0E984725-C51C-4BF4-9960-E1C80E27ABA0', N'Ravi');
GO

-- ============================================
-- SOLUTION: look up by the public GUID, join internally on INT
-- ============================================

SELECT CustomerId, Name
FROM Customers
WHERE PublicId = '0E984725-C51C-4BF4-9960-E1C80E27ABA0';

-- Output:
-- CustomerId | Name
-- 2          | Ravi

-- Result derived from an equivalent lookup on SQLite 3.49 (GUID stored as text); not executed on SQL
-- Server. Fragmentation/size claims are per Microsoft docs, not measured here.

-- Generating values (outputs are random, so none shown)
SELECT NEWID() AS RandomGuid;                 -- random, usable anywhere (also in the app)
-- NEWSEQUENTIALID() is allowed ONLY in a DEFAULT constraint, not in a SELECT or the application.

-- Sizes
SELECT DATALENGTH(CAST(1 AS INT)) AS IntBytes, DATALENGTH(NEWID()) AS GuidBytes;
-- Output per Microsoft docs: IntBytes = 4, GuidBytes = 16 (not executed on SQL Server)
```

The clustered key is copied into every non-clustered index, so a 16-byte key makes every index larger than a 4-byte one, and random GUIDs insert into random pages (page splits, low page density). Keeping the clustered key narrow, ever-increasing and unique (INT IDENTITY) while exposing a GUID externally prevents enumeration of ids (`/customers/1`, `/customers/2`) without paying the clustering cost.
हिंदी: Clustered key हर non-clustered index में copy होती है, इसलिए narrow रखो। GUID को unique non-clustered column बनाकर बाहर expose करो ताकि id guess न हो।

## [Q025. CREATE TABLE with Constraints](../../sqlserver-practice/02-ddl-datatypes/025-create-table-with-constraints.md)

**Q.**

Create Departments and Employees tables with a primary key, identity, foreign key, unique email, a CHECK on salary and a DEFAULT hire date. Name every constraint explicitly. Show which inserts fail.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Departments (
  DepartmentId INT           NOT NULL,
  Name         NVARCHAR(100) NOT NULL,
  CONSTRAINT PK_Departments      PRIMARY KEY (DepartmentId),
  CONSTRAINT UQ_Departments_Name UNIQUE (Name)
);

CREATE TABLE Employees (
  EmployeeId   INT IDENTITY(1,1) NOT NULL,
  Email        VARCHAR(255)  NOT NULL,
  Salary       DECIMAL(10,2) NOT NULL,
  DepartmentId INT           NOT NULL,
  HireDate     DATE          NOT NULL
               CONSTRAINT DF_Employees_HireDate DEFAULT (CAST(GETDATE() AS DATE)),
  CONSTRAINT PK_Employees       PRIMARY KEY (EmployeeId),
  CONSTRAINT UQ_Employees_Email UNIQUE (Email),
  CONSTRAINT CK_Employees_Salary CHECK (Salary > 0),
  CONSTRAINT FK_Employees_Departments
      FOREIGN KEY (DepartmentId) REFERENCES Departments (DepartmentId)
);

INSERT INTO Departments (DepartmentId, Name) VALUES (1, N'Engineering'), (2, N'Sales');
GO

-- ============================================
-- SOLUTION: valid and invalid inserts
-- ============================================

INSERT INTO Employees (Email, Salary, DepartmentId) VALUES ('asha@corp.com', 90000, 1);

SELECT EmployeeId, Email, Salary, DepartmentId FROM Employees;

-- Output:
-- EmployeeId | Email         | Salary   | DepartmentId
-- 1          | asha@corp.com | 90000.00 | 1
-- (HireDate defaults to today's date, so it is omitted from this output.)

-- Each of these fails:
INSERT INTO Employees (Email, Salary, DepartmentId) VALUES ('asha@corp.com', 1, 1);   -- duplicate email
INSERT INTO Employees (Email, Salary, DepartmentId) VALUES ('b@corp.com', -1, 1);     -- CHECK violated
INSERT INTO Employees (Email, Salary, DepartmentId) VALUES ('c@corp.com', 10, 9);     -- no department 9

-- Expected: unique violation (error 2627), CHECK violation (547), FOREIGN KEY violation (547); the
-- messages name the constraint, e.g. "...conflicted with the CHECK constraint "CK_Employees_Salary"".
-- Valid row and all three rejections verified on SQLite 3.49 (messages there differ); error numbers
-- and message text per Microsoft docs; not executed on SQL Server.
```

The engine checks each constraint on every INSERT/UPDATE and rolls back the statement on violation. Named constraints give readable errors (`CK_Employees_Salary`) and let `ALTER TABLE ... DROP CONSTRAINT` target them directly. A PRIMARY KEY creates a clustered index by default, and UNIQUE creates a nonclustered unique index.
हिंदी: हर INSERT/UPDATE पर constraints check होते हैं और violation पर statement rollback। नाम देने से error और बाद का ALTER आसान। PRIMARY KEY default में clustered index बनाता है।

## [Q026. PRIMARY KEY, UNIQUE and FOREIGN KEY (Cascade)](../../sqlserver-practice/02-ddl-datatypes/026-primary-key-unique-and-foreign-key-cascade.md)

**Q.**

Model Customers, Orders and Payments with ON DELETE CASCADE and ON DELETE SET NULL. What happens when a customer is deleted? How does SQL Server treat NULLs in a UNIQUE constraint (and how do you allow many NULLs)? What is the "multiple cascade paths" restriction?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Customers (
  CustomerId INT           NOT NULL CONSTRAINT PK_Customers PRIMARY KEY,
  Name       NVARCHAR(100) NOT NULL
);

CREATE TABLE Orders (
  OrderId    INT NOT NULL CONSTRAINT PK_Orders PRIMARY KEY,
  CustomerId INT NOT NULL,
  CONSTRAINT FK_Orders_Customers FOREIGN KEY (CustomerId)
      REFERENCES Customers (CustomerId) ON DELETE CASCADE
);

CREATE TABLE Payments (
  PaymentId INT NOT NULL CONSTRAINT PK_Payments PRIMARY KEY,
  OrderId   INT NULL,                                   -- must be NULLable for SET NULL
  CONSTRAINT FK_Payments_Orders FOREIGN KEY (OrderId)
      REFERENCES Orders (OrderId) ON DELETE SET NULL
);

CREATE TABLE Tickets (
  TicketId   INT NOT NULL CONSTRAINT PK_Tickets PRIMARY KEY,
  CustomerId INT NULL,
  CONSTRAINT FK_Tickets_Customers FOREIGN KEY (CustomerId)
      REFERENCES Customers (CustomerId) ON DELETE SET NULL
);

INSERT INTO Customers VALUES (1, N'Asha'), (2, N'Ravi');
INSERT INTO Orders    VALUES (10, 1), (11, 1), (12, 2);
INSERT INTO Tickets   VALUES (1, 1), (2, 2);
INSERT INTO Payments  VALUES (100, 10), (101, 12);
GO

-- ============================================
-- SOLUTION
-- ============================================

DELETE FROM Customers WHERE CustomerId = 1;

SELECT OrderId, CustomerId FROM Orders;
-- OrderId | CustomerId
-- 12      | 2                  <- orders 10 and 11 cascaded away

SELECT TicketId, CustomerId FROM Tickets;
-- TicketId | CustomerId
-- 1        | NULL               <- SET NULL
-- 2        | 2

SELECT PaymentId, OrderId FROM Payments;
-- PaymentId | OrderId
-- 100       | NULL               <- order 10 vanished, payment kept with NULL
-- 101       | 12

-- Inserting an order for a missing customer fails:
INSERT INTO Orders VALUES (13, 99);   -- FOREIGN KEY violation (error 547 per Microsoft docs)

-- Results derived by running the equivalent schema with PRAGMA foreign_keys=ON on SQLite 3.49;
-- not executed on SQL Server. (Cascade chains are allowed in SQL Server as long as no table can
-- be reached by two different cascade paths.)
```

Deleting the parent triggers the referential action on children inside the same statement: CASCADE deletes them (and their own cascading children), SET NULL nulls the referencing column. NO ACTION rejects the delete when children exist. SQL Server refuses to create a foreign key that would produce multiple cascade paths or cycles, so you use NO ACTION plus a procedure or trigger there.
हिंदी: Parent delete होते ही child पर action चलता है: CASCADE = child भी delete, SET NULL = column NULL। Multiple cascade paths/cycles वाला FK SQL Server बनने नहीं देता।

## [Q027. CHECK and DEFAULT Constraints](../../sqlserver-practice/02-ddl-datatypes/027-check-and-default-constraints.md)

**Q.**

Add business rules to a Products table: price is not negative, discount is between 0 and 100, status defaults to `Active`, stock defaults to 0. What does a CHECK do with NULL? What happens with `WITH NOCHECK` and why is the constraint then "not trusted"?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Products (
  ProductId INT           NOT NULL CONSTRAINT PK_Products PRIMARY KEY,
  Price     DECIMAL(10,2) NOT NULL CONSTRAINT CK_Products_Price CHECK (Price >= 0),
  Discount  DECIMAL(5,2)  NULL     CONSTRAINT CK_Products_Discount CHECK (Discount BETWEEN 0 AND 100),
  Status    VARCHAR(10)   NOT NULL CONSTRAINT DF_Products_Status DEFAULT ('Active'),
  Stock     INT           NOT NULL CONSTRAINT DF_Products_Stock  DEFAULT (0),
  CreatedAt DATETIME2(0)  NOT NULL CONSTRAINT DF_Products_CreatedAt DEFAULT (SYSUTCDATETIME())
);

INSERT INTO Products (ProductId, Price)           VALUES (1, 99.50);
INSERT INTO Products (ProductId, Price, Discount) VALUES (2, 50.00, NULL);  -- NULL passes the CHECK
GO

-- ============================================
-- SOLUTION
-- ============================================

SELECT ProductId, Price, Discount, Status, Stock FROM Products ORDER BY ProductId;

-- Output:
-- ProductId | Price | Discount | Status | Stock
-- 1         | 99.50 | NULL     | Active | 0
-- 2         | 50.00 | NULL     | Active | 0

-- These are rejected by the CHECK constraints:
INSERT INTO Products (ProductId, Price)           VALUES (3, -5);      -- CK_Products_Price
INSERT INTO Products (ProductId, Price, Discount) VALUES (4, 10, 150); -- CK_Products_Discount
-- Expected: error 547 "The INSERT statement conflicted with the CHECK constraint ..." (per docs)

-- Results (accepted rows with defaults, NULL passing the check, two CHECK failures) derived from the
-- equivalent schema on SQLite 3.49; error text and number per Microsoft docs; CreatedAt is omitted
-- because SYSUTCDATETIME() has no SQLite equivalent; not executed on SQL Server.

-- Explicit NULL does NOT trigger the DEFAULT:
-- INSERT INTO Products (ProductId, Price, Status) VALUES (5, 1, NULL);   -- fails: Status is NOT NULL
-- Use DEFAULT keyword instead:
INSERT INTO Products (ProductId, Price, Status) VALUES (5, 1, DEFAULT);   -- Status = 'Active'
```

A CHECK predicate evaluates to TRUE, FALSE or UNKNOWN; only FALSE blocks the write, so a nullable `Discount` bypasses the rule when NULL (add `NOT NULL` or `AND Discount IS NOT NULL` if that is not intended). A DEFAULT is a column-level fallback used when the column is missing from the insert list; it never overrides an explicit NULL.
हिंदी: CHECK = TRUE/FALSE/UNKNOWN में सिर्फ FALSE reject। Nullable column पर rule NULL से bypass हो जाता है। DEFAULT तभी जब column omit हो।

## [Q028. ALTER TABLE — Add/Drop Columns Safely](../../sqlserver-practice/02-ddl-datatypes/028-alter-table-add-drop-columns-safely.md)

**Q.**

On a live Employees table with millions of rows, add a NOT NULL `IsActive` flag with a default, add a nullable `Notes` column, and drop the old `Phone` column. What can lock the table, what is metadata-only, and what must you remove before a column can be dropped?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE Employees (
  EmployeeId INT           NOT NULL CONSTRAINT PK_Employees PRIMARY KEY,
  Name       NVARCHAR(100) NOT NULL,
  Phone      VARCHAR(20)   NULL
);

INSERT INTO Employees (EmployeeId, Name, Phone) VALUES
  (1, N'Asha', '111'),
  (2, N'Ravi', '222');
GO

-- ============================================
-- SOLUTION
-- ============================================

-- 1) Add NOT NULL column with a NAMED default so existing rows get 1
ALTER TABLE Employees
  ADD IsActive BIT NOT NULL CONSTRAINT DF_Employees_IsActive DEFAULT (1);

-- 2) Add nullable column
ALTER TABLE Employees ADD Notes NVARCHAR(500) NULL;

SELECT EmployeeId, Name, Phone, IsActive, Notes FROM Employees ORDER BY EmployeeId;

-- Output:
-- EmployeeId | Name | Phone | IsActive | Notes
-- 1          | Asha | 111   | 1        | NULL
-- 2          | Ravi | 222   | 1        | NULL

-- 3) Drop a column (2016+: IF EXISTS makes scripts re-runnable)
ALTER TABLE Employees DROP COLUMN IF EXISTS Phone;

SELECT EmployeeId, Name, IsActive, Notes FROM Employees ORDER BY EmployeeId;

-- Output:
-- EmployeeId | Name | IsActive | Notes
-- 1          | Asha | 1        | NULL
-- 2          | Ravi | 1        | NULL

-- Outputs derived from the equivalent ALTER TABLE ADD/DROP COLUMN on SQLite 3.49 (it shows BIT as
-- 1); locking and metadata-only behaviour are per Microsoft docs and were not executed on SQL Server.
```

Because the default is a runtime constant, SQL Server records it in metadata and returns it for old rows without touching every page, so the ALTER is near-instant and the schema lock is brief. DROP COLUMN is also logical first: space is reclaimed later by an index rebuild. A named default lets you remove it cleanly (`DROP CONSTRAINT DF_Employees_IsActive`) before dropping the column.
हिंदी: Constant DEFAULT metadata में रखा जाता है, पुरानी rows छूती नहीं, इसलिए ALTER तेज़। DROP COLUMN भी पहले logical होता है; space rebuild पर मिलता है।

## [Q029. Computed Columns and Persisted Columns](../../sqlserver-practice/02-ddl-datatypes/029-computed-and-persisted-columns.md)

**Q.**

An `OrderLines` table stores Qty and UnitPrice. Add a `LineTotal` column that is always `Qty * UnitPrice` without the app ever writing it. Then: (a) make it PERSISTED, (b) index it, (c) add `FullName` on Employees. What are the rules for PERSISTED and indexing?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE OrderLines (
    LineId     INT IDENTITY(1,1) PRIMARY KEY,
    Product    VARCHAR(50)   NOT NULL,
    Qty        INT           NOT NULL,
    UnitPrice  DECIMAL(10,2) NOT NULL,
    LineTotal  AS (Qty * UnitPrice) PERSISTED      -- stored, maintained by engine
);

INSERT INTO OrderLines (Product, Qty, UnitPrice) VALUES
  ('Keyboard', 3,  25.00),
  ('Monitor',  2, 199.99),
  ('Mouse',    5,  12.50);

CREATE TABLE Employees (
    EmpId     INT IDENTITY(1,1) PRIMARY KEY,
    FirstName NVARCHAR(50) NOT NULL,
    LastName  NVARCHAR(50) NOT NULL,
    FullName  AS (FirstName + N' ' + LastName)     -- not persisted: computed at read time
);

INSERT INTO Employees (FirstName, LastName) VALUES (N'Asha', N'Verma'), (N'Rohan', N'Mehta');

-- ============================================
-- SOLUTION: query, filter and index the computed column
-- ============================================
SELECT LineId, Product, Qty, UnitPrice, LineTotal FROM OrderLines ORDER BY LineId;

-- Index on the persisted column (supports WHERE LineTotal > x without recomputing)
CREATE INDEX IX_OrderLines_LineTotal ON OrderLines (LineTotal);

SELECT Product, LineTotal FROM OrderLines WHERE LineTotal > 70 ORDER BY LineId;

-- Add a computed column to an existing table (metadata-only for non-persisted)
ALTER TABLE OrderLines ADD LineTotalWithTax AS (Qty * UnitPrice * 1.18);

-- Inspect which columns are computed / persisted
SELECT name, definition, is_persisted FROM sys.computed_columns WHERE object_id = OBJECT_ID('OrderLines');

-- ============================================
-- EXPECTED OUTPUT (result derived from equivalent query on SQLite generated columns;
-- not executed on SQL Server. Display formatting such as 75.00 may differ in SSMS.)
-- ============================================
-- LineId | Product  | Qty | UnitPrice | LineTotal
-- 1      | Keyboard | 3   | 25.00     | 75.00
-- 2      | Monitor  | 2   | 199.99    | 399.98
-- 3      | Mouse    | 5   | 12.50     | 62.50
--
-- Product  | LineTotal   (WHERE LineTotal > 70)
-- Keyboard | 75.00
-- Monitor  | 399.98
--
-- Employees.FullName -> 'Asha Verma', 'Rohan Mehta'
```

The engine evaluates the expression per row; PERSISTED stores the result so reads and indexes cost nothing extra, at the price of a little write overhead and disk. An index on a computed column needs the expression to be deterministic and precise (no GETDATE(), no float-imprecise results unless PERSISTED).
हिंदी: Expression हर row पर चलता है। Deterministic (GETDATE जैसा नहीं) होना चाहिए तभी index बनेगा। Computed column में सीधे INSERT/UPDATE नहीं कर सकते।

## [Q030. Temporal Tables (System-Versioned)](../../sqlserver-practice/02-ddl-datatypes/030-temporal-tables-system-versioned.md)

**Q.**

Keep a full history of every price change on a `Products` table without writing audit triggers. Show how to create a system-versioned temporal table, query the table "as of" a past time, see all versions of a row, and turn versioning off to alter or drop it.

**A.**

```sql
-- NOT EXECUTED ON SQL SERVER: no SQL Server and no equivalent engine here.
-- Behaviour per Microsoft docs. Period timestamps are set by the engine (UTC),
-- so exact timestamps below are placeholders, not real output.

-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Products (
    ProductId  INT           NOT NULL PRIMARY KEY CLUSTERED,
    Name       NVARCHAR(100) NOT NULL,
    Price      DECIMAL(10,2) NOT NULL,
    ValidFrom  DATETIME2 GENERATED ALWAYS AS ROW START HIDDEN NOT NULL,
    ValidTo    DATETIME2 GENERATED ALWAYS AS ROW END   HIDDEN NOT NULL,
    PERIOD FOR SYSTEM_TIME (ValidFrom, ValidTo)
)
WITH (SYSTEM_VERSIONING = ON (HISTORY_TABLE = dbo.ProductsHistory));

INSERT INTO dbo.Products (ProductId, Name, Price) VALUES (1, N'Keyboard', 25.00);

UPDATE dbo.Products SET Price = 30.00 WHERE ProductId = 1;   -- old row (25.00) goes to history
UPDATE dbo.Products SET Price = 35.00 WHERE ProductId = 1;   -- old row (30.00) goes to history

-- ============================================
-- SOLUTION
-- ============================================

-- 1) Current data only (period columns hidden, so SELECT * does not show them)
SELECT ProductId, Name, Price FROM dbo.Products;

-- 2) Time travel: what was the price at a given moment? (times are UTC)
SELECT ProductId, Name, Price
FROM dbo.Products FOR SYSTEM_TIME AS OF '2025-01-15T10:00:00';

-- 3) Every version of one row, oldest first
SELECT ProductId, Price, ValidFrom, ValidTo
FROM dbo.Products FOR SYSTEM_TIME ALL
WHERE ProductId = 1
ORDER BY ValidFrom;

-- 4) To change schema / drop: turn versioning off first
ALTER TABLE dbo.Products SET (SYSTEM_VERSIONING = OFF);
-- ... ALTER / DROP ...
DROP TABLE dbo.Products;
DROP TABLE dbo.ProductsHistory;

-- ============================================
-- EXPECTED OUTPUT (by design, per docs; timestamps omitted on purpose)
-- ============================================
-- Query 1:  1 | Keyboard | 35.00
-- Query 3:  3 rows for ProductId 1 with Price 25.00, 30.00, 35.00 in that order;
--           the first two have ValidTo = the next row's ValidFrom,
--           the current row has ValidTo = 9999-12-31 23:59:59.9999999.
```

The engine writes the old row version to the history table in the same transaction as the change, stamping the period with the transaction's start time in UTC. Reads with FOR SYSTEM_TIME union current and history rows transparently. History is append-only and cannot be edited while versioning is ON.
हिंदी: Engine खुद period columns भरता है और history एक ही transaction में लिखता है। Versioning ON होने पर history table edit नहीं हो सकती।

## [Q031. JSON in SQL Server — OPENJSON, FOR JSON, JSON_VALUE](../../sqlserver-practice/02-ddl-datatypes/031-json-openjson-for-json-json-value.md)

**Q.**

An API sends a JSON array of orders (each with an items array). (a) Shred it into rows with OPENJSON, (b) pull a single scalar with JSON_VALUE, (c) expand the nested items, (d) return query results as JSON with FOR JSON PATH. SQL Server has no JSON data type (before 2025), so what is the storage type?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
DECLARE @json NVARCHAR(MAX) = N'[
  {"orderId":1,"customer":"Asha", "total":250.5, "items":["pen","book"]},
  {"orderId":2,"customer":"Rohan","total":99,    "items":["mouse"]},
  {"orderId":3,"customer":"Meera","total":410.25,"items":[]}
]';

-- ============================================
-- SOLUTION
-- ============================================

-- (a) Shred into typed columns
SELECT orderId, customer, total
FROM OPENJSON(@json)
WITH (
    orderId  INT            '$.orderId',
    customer NVARCHAR(50)   '$.customer',
    total    DECIMAL(10,2)  '$.total'
)
ORDER BY orderId;

-- (b) One scalar value (returns NVARCHAR(4000); lax mode gives NULL if path missing)
SELECT JSON_VALUE(@json, '$[0].customer') AS FirstCustomer;

-- (c) Nested array: CROSS APPLY a second OPENJSON
SELECT o.orderId, i.[value] AS item
FROM OPENJSON(@json)
     WITH (orderId INT '$.orderId', items NVARCHAR(MAX) '$.items' AS JSON) AS o
CROSS APPLY OPENJSON(o.items) AS i
ORDER BY o.orderId;

-- (d) Rows to JSON
CREATE TABLE Customers (CustomerId INT PRIMARY KEY, Name NVARCHAR(50));
INSERT INTO Customers VALUES (1, N'Asha'), (2, N'Rohan');
SELECT CustomerId, Name FROM Customers FOR JSON PATH;

-- Validate before parsing untrusted input
SELECT ISJSON(@json) AS IsValid;

-- ============================================
-- EXPECTED OUTPUT (result derived from equivalent query on SQLite json_each/json_extract;
-- not executed on SQL Server)
-- ============================================
-- (a) orderId | customer | total
--     1       | Asha     | 250.50      (SQL Server shows DECIMAL(10,2) scale)
--     2       | Rohan    | 99.00
--     3       | Meera    | 410.25
-- (b) Asha
-- (c) 1 | pen
--     1 | book
--     2 | mouse          (order 3 has an empty array -> no row; use OUTER APPLY to keep it)
-- (d) [{"CustomerId":1,"Name":"Asha"},{"CustomerId":2,"Name":"Rohan"}]
-- (e) ISJSON -> 1
```

OPENJSON is a table-valued function: with a WITH clause it maps paths to typed columns, without it returns key/value/type. AS JSON keeps a nested array as text so a second OPENJSON can expand it. FOR JSON PATH serializes the result set; column aliases with dots create nested objects.
हिंदी: WITH clause से column types तय होते हैं। Nested array के लिए `AS JSON` + दूसरा OPENJSON। FOR JSON PATH से query का result JSON बन जाता है।

## [Q032. XML Basics — FOR XML and nodes()](../../sqlserver-practice/02-ddl-datatypes/032-xml-basics-for-xml-and-nodes.md)

**Q.**

(a) Return the Orders and their lines as XML with FOR XML PATH. (b) Parse an incoming XML variable into rows using the xml type methods `nodes()` and `value()`. (c) Use the classic FOR XML PATH('') trick for comma-separated lists and say what replaced it.

**A.**

```sql
-- NOT EXECUTED ON SQL SERVER: no equivalent engine for xml type methods here.
-- Output below is hand-checked from the small data; behaviour per Microsoft docs.

-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Customers (CustomerId INT PRIMARY KEY, Name NVARCHAR(50));
INSERT INTO Customers VALUES (1, N'Asha'), (2, N'Rohan');

-- ============================================
-- SOLUTION
-- ============================================

-- (a) Result set to XML
SELECT CustomerId AS '@id', Name AS 'Name'
FROM Customers
ORDER BY CustomerId
FOR XML PATH('Customer'), ROOT('Customers');

-- (b) Shred XML into rows
DECLARE @x XML = N'
<Orders>
  <Order id="101" customer="Asha"><Amount>250.00</Amount></Order>
  <Order id="102" customer="Rohan"><Amount>99.50</Amount></Order>
</Orders>';

SELECT
    o.n.value('@id',       'INT')           AS OrderId,
    o.n.value('@customer', 'NVARCHAR(50)')  AS Customer,
    o.n.value('(Amount)[1]','DECIMAL(10,2)') AS Amount
FROM @x.nodes('/Orders/Order') AS o(n);

-- (c) Classic string aggregation (pre-2017). Note: STUFF removes the leading comma.
SELECT STUFF((
    SELECT ',' + Name FROM Customers ORDER BY CustomerId
    FOR XML PATH(''), TYPE).value('.', 'NVARCHAR(MAX)'), 1, 1, '') AS Names;
-- Modern replacement (SQL Server 2017+):
SELECT STRING_AGG(Name, ',') WITHIN GROUP (ORDER BY CustomerId) AS Names FROM Customers;

-- ============================================
-- EXPECTED OUTPUT (hand-checked; not executed)
-- ============================================
-- (a) <Customers><Customer id="1"><Name>Asha</Name></Customer><Customer id="2"><Name>Rohan</Name></Customer></Customers>
-- (b) OrderId | Customer | Amount
--     101     | Asha     | 250.00
--     102     | Rohan    | 99.50
-- (c) Asha,Rohan
```

In PATH mode a column alias starting with `@` becomes an attribute and others become child elements; ROOT adds a wrapper element. `nodes()` returns a rowset of XML fragments and `value()` must be told a single node via `[1]` and a SQL type. FOR XML PATH('') with no element name concatenates values, and TYPE keeps special characters from being entity-escaped.
हिंदी: `@` वाला alias attribute बनता है। `value()` में `[1]` ज़रूरी है क्योंकि वो एक ही value लौटाता है। PATH('') से strings जुड़ती हैं।

## [Q033. Sparse Columns, rowversion and timestamp](../../sqlserver-practice/02-ddl-datatypes/033-sparse-columns-rowversion-timestamp.md)

**Q.**

(a) A `Products` table has 200 optional attributes that are NULL for most rows. How can SQL Server store NULLs for free? (b) What is `rowversion`, how does it relate to the `timestamp` data type, and how do you use it to detect lost updates?

**A.**

```sql
-- NOT EXECUTED ON SQL SERVER: no equivalent engine. rowversion values are
-- engine-generated and non-deterministic, so none are shown. Behaviour per docs.

-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Products (
    ProductId  INT IDENTITY(1,1) PRIMARY KEY,
    Name       NVARCHAR(100) NOT NULL,
    Price      DECIMAL(10,2) NOT NULL,
    Color      NVARCHAR(30)  SPARSE NULL,     -- mostly NULL attributes
    WeightKg   DECIMAL(6,2)  SPARSE NULL,
    VoltageV   INT           SPARSE NULL,
    RowVer     ROWVERSION                      -- auto-maintained, one per table
);

INSERT INTO Products (Name, Price, Color) VALUES (N'Keyboard', 25.00, N'Black');
INSERT INTO Products (Name, Price)        VALUES (N'Mouse', 12.50);

-- ============================================
-- SOLUTION (a): sparse + column set (optional)
-- ============================================
-- A column set returns all sparse columns as one XML column
-- (declared at CREATE TABLE time): AllAttrs XML COLUMN_SET FOR ALL_SPARSE_COLUMNS

-- ============================================
-- SOLUTION (b): optimistic concurrency with rowversion
-- ============================================
DECLARE @ver BINARY(8);
SELECT @ver = RowVer FROM Products WHERE ProductId = 1;      -- read and remember

-- ... user edits ... then update only if nobody changed the row meanwhile
UPDATE Products
SET Price = 27.00
WHERE ProductId = 1 AND RowVer = @ver;

IF @@ROWCOUNT = 0
    PRINT 'Conflict: row was modified by someone else';    -- reload and retry

-- ============================================
-- EXPECTED OUTPUT (per Microsoft docs; not executed)
-- ============================================
-- If the row is unchanged since read: 1 row affected, no PRINT.
-- If another session updated it first: 0 rows affected, 'Conflict: ...' printed.
-- RowVer is a BINARY(8) such as 0x00000000000007D1 (value differs per database/run).
```

Every write bumps the database-wide rowversion counter and stamps the row, so equality with the value you read proves nothing changed in between. The WHERE clause makes the check and the update one atomic statement; @@ROWCOUNT = 0 signals the lost-update case. Sparse columns skip storage for NULL but add about 4 bytes per non-NULL value, so use them only when roughly 60-90%+ are NULL (see Microsoft's per-type thresholds).
हिंदी: Row पढ़ते समय का version और update के समय का version मिलाओ। मेल न खाए तो किसी और ने बदल दिया (0 rows)। Sparse तभी जब ज़्यादातर NULL हों।

## [Q034. Partitioned Tables Basics](../../sqlserver-practice/02-ddl-datatypes/034-partitioned-tables-basics.md)

**Q.**

Partition a large `Orders` table by year of `OrderDate` so old data can be archived by switching a partition out instead of running a huge DELETE. Show the partition function, scheme, table, how to find which partition a row lands in, and the SWITCH idea.

**A.**

```sql
-- NOT EXECUTED ON SQL SERVER: no equivalent engine for partition DDL here.
-- The partition-number results were verified with an equivalent CASE expression on SQLite
-- (RANGE RIGHT semantics). Everything else follows Microsoft docs.

-- ============================================
-- SETUP
-- ============================================
-- 1) Boundaries. RANGE RIGHT: each boundary value belongs to the partition on its RIGHT,
--    so '2024-01-01' starts partition 2.
CREATE PARTITION FUNCTION pf_OrderYear (DATE)
AS RANGE RIGHT FOR VALUES ('2024-01-01', '2025-01-01');

-- 2) Map partitions to filegroups (all to PRIMARY here for simplicity; 3 partitions need 3 entries or ALL TO)
CREATE PARTITION SCHEME ps_OrderYear
AS PARTITION pf_OrderYear ALL TO ([PRIMARY]);

-- 3) Table on the scheme. The partitioning column must be part of the clustered key
--    (and any unique index) to keep those indexes aligned.
CREATE TABLE dbo.Orders (
    OrderId    BIGINT        NOT NULL,
    OrderDate  DATE          NOT NULL,
    CustomerId INT           NOT NULL,
    Amount     DECIMAL(10,2) NOT NULL,
    CONSTRAINT PK_Orders PRIMARY KEY CLUSTERED (OrderDate, OrderId)
) ON ps_OrderYear (OrderDate);

INSERT INTO dbo.Orders (OrderId, OrderDate, CustomerId, Amount) VALUES
  (1, '2023-06-15', 10, 100.00),
  (2, '2024-01-01', 11, 200.00),
  (3, '2024-12-31', 12, 300.00),
  (4, '2025-03-01', 13, 400.00);

-- ============================================
-- SOLUTION: where did each row land?
-- ============================================
SELECT OrderId, OrderDate, $PARTITION.pf_OrderYear(OrderDate) AS PartitionNo
FROM dbo.Orders
ORDER BY OrderId;

-- Rows per partition (catalog view)
SELECT partition_number, rows
FROM sys.partitions
WHERE object_id = OBJECT_ID('dbo.Orders') AND index_id = 1;

-- Archive: switch partition 1 into an identical, empty table on the same filegroup (metadata only)
-- ALTER TABLE dbo.Orders SWITCH PARTITION 1 TO dbo.Orders_Archive;

-- ============================================
-- EXPECTED OUTPUT (partition numbers derived from CASE equivalent on SQLite; not executed on SQL Server)
-- ============================================
-- OrderId | OrderDate  | PartitionNo
-- 1       | 2023-06-15 | 1
-- 2       | 2024-01-01 | 2     (RANGE RIGHT: boundary belongs to the right partition)
-- 3       | 2024-12-31 | 2
-- 4       | 2025-03-01 | 3
```

N boundary values create N+1 partitions; RANGE RIGHT puts each boundary in the partition to its right, RANGE LEFT to its left. A WHERE on OrderDate lets the optimizer eliminate partitions it does not need. SWITCH reassigns metadata pages instead of copying rows, so archiving millions of rows takes about as long as a catalog change (target must be empty, identical structure, same filegroup, with a matching CHECK constraint).
हिंदी: N boundaries = N+1 partitions। RANGE RIGHT में boundary value दाहिने partition में जाती है। SWITCH सिर्फ metadata बदलता है, इसलिए बहुत तेज़।

## [Q035. Normalization in Practice (1NF–3NF)](../../sqlserver-practice/02-ddl-datatypes/035-normalization-in-practice-1nf-3nf.md)

**Q.**

A flat `OrderSheet` table repeats product and category data and stores comma-separated tags. Normalize it to 3NF: explain each violation (1NF, 2NF, 3NF) and give the final schema with foreign keys plus the query that rebuilds the original view.

**A.**

```sql
-- ============================================
-- BEFORE: one wide, denormalized table
-- ============================================
CREATE TABLE OrderSheet (
    OrderId       INT,
    ProductId     INT,
    ProductName   VARCHAR(50),     -- depends only on ProductId   (2NF violation)
    CategoryId    INT,
    CategoryName  VARCHAR(50),     -- depends on CategoryId        (3NF violation)
    Qty           INT,
    Tags          VARCHAR(200),    -- 'gift,fragile'               (1NF violation)
    PRIMARY KEY (OrderId, ProductId)
);

-- ============================================
-- AFTER: 3NF
-- ============================================
CREATE TABLE Categories (
    CategoryId   INT PRIMARY KEY,
    CategoryName VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE Products (
    ProductId   INT PRIMARY KEY,
    Name        VARCHAR(50) NOT NULL,
    CategoryId  INT NOT NULL REFERENCES Categories(CategoryId)
);

CREATE TABLE OrderItems (
    OrderId   INT NOT NULL,
    ProductId INT NOT NULL REFERENCES Products(ProductId),
    Qty       INT NOT NULL CHECK (Qty > 0),
    PRIMARY KEY (OrderId, ProductId)
);

CREATE TABLE OrderTags (            -- 1NF fix: one row per tag
    OrderId INT         NOT NULL,
    Tag     VARCHAR(30) NOT NULL,
    PRIMARY KEY (OrderId, Tag)
);

INSERT INTO Categories VALUES (1, 'Electronics'), (2, 'Stationery');
INSERT INTO Products   VALUES (1, 'Keyboard', 1), (2, 'Mouse', 1), (3, 'Pen', 2);

-- Rebuild the "flat" report with joins
SELECT p.Name, c.CategoryName
FROM Products p
JOIN Categories c ON c.CategoryId = p.CategoryId
ORDER BY p.ProductId;

-- ============================================
-- EXPECTED OUTPUT (result derived from equivalent query on SQLite; not executed on SQL Server)
-- ============================================
-- Name     | CategoryName
-- Keyboard | Electronics
-- Mouse    | Electronics
-- Pen      | Stationery
```

Each fact is stored once: a category name changes in one row, not in every order line, so update/insert/delete anomalies disappear. The composite key (OrderId, ProductId) in OrderItems keeps only columns that depend on both. Foreign keys make the database enforce the relationships the flat sheet only implied.
हिंदी: हर fact एक ही जगह रहता है, इसलिए update anomaly नहीं होती। Foreign key से database खुद relationship enforce करता है।
