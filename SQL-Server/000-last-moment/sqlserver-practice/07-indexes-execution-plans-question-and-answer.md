# Indexes Execution Plans Q&A

## Important scenario Q&A

**Q. An index seek is still slow. What else can the plan show?**

**A.** Inspect actual rows, lookups, residual filters and repeated executions. Measure reads and compare a representative distribution before changing indexes.

## [Q102. Clustered vs Non-Clustered Index](../../sqlserver-practice/07-indexes-execution-plans/102-clustered-vs-non-clustered-index.md)

**Q.**

Explain the difference between a clustered and a non-clustered index on an `Orders` table. Create both, show how to list them, and explain what a table without a clustered index (a heap) is and why `CustomerId` lookups still need a non-clustered index.

**A.**

```sql
-- Not executed on SQL Server (no instance available); behaviour per Microsoft docs.
-- Catalog view output below is what you should expect, kept minimal.
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Orders (
  OrderId    INT           NOT NULL,
  CustomerId INT           NOT NULL,
  OrderDate  DATE          NOT NULL,
  Status     VARCHAR(20)   NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL,
  CONSTRAINT PK_Orders PRIMARY KEY CLUSTERED (OrderId)   -- PK defaults to CLUSTERED
);

INSERT INTO dbo.Orders VALUES
  (1,101,'2024-01-05','Shipped',120.00),
  (2,101,'2024-02-11','Shipped', 80.00),
  (3,102,'2024-02-15','Pending', 45.50),
  (4,103,'2024-03-02','Shipped',300.00);
GO

-- ============================================
-- NON-CLUSTERED index for lookups by customer
-- ============================================
CREATE NONCLUSTERED INDEX IX_Orders_CustomerId ON dbo.Orders (CustomerId);
GO

-- ============================================
-- List the indexes on the table
-- ============================================
SELECT i.name, i.type_desc, i.is_primary_key
FROM sys.indexes i
WHERE i.object_id = OBJECT_ID('dbo.Orders')
ORDER BY i.index_id;

-- Output:
-- name                 | type_desc    | is_primary_key
-- PK_Orders            | CLUSTERED    | 1
-- IX_Orders_CustomerId | NONCLUSTERED | 0

-- Query that uses the non-clustered index (key lookup for Status/Amount comes from the clustered index):
SELECT OrderId, CustomerId, Status, Amount FROM dbo.Orders WHERE CustomerId = 101;

-- Output (result derived by hand from the sample rows; not executed on SQL Server):
-- OrderId | CustomerId | Status  | Amount
-- 1       | 101        | Shipped | 120.00
-- 2       | 101        | Shipped | 80.00

-- ============================================
-- Heap: table with NO clustered index
-- ============================================
CREATE TABLE dbo.AuditLog (LogId INT NOT NULL, Msg VARCHAR(200));   -- heap; sys.indexes shows type_desc = HEAP
```

Because the clustered key defines physical (logical-chain) order, range queries on `OrderId` read adjacent pages and no second structure is needed. A non-clustered index on `CustomerId` stores `(CustomerId, OrderId)` pairs, so it finds matches fast and then does a key lookup into the clustered index for any extra columns. Every non-clustered index silently carries the clustering key, so a wide clustering key bloats all of them.
हिंदी: Clustered key हर non-clustered index में copy होती है, इसलिए छोटी, unique, बढ़ती हुई key चुनो। Extra columns चाहिए तो key lookup होता है।

## [Q103. Covering Index and INCLUDE Columns](../../sqlserver-practice/07-indexes-execution-plans/103-covering-index-and-include-columns.md)

**Q.**

A dashboard runs `SELECT OrderDate, Amount FROM Orders WHERE CustomerId = @c ORDER BY OrderDate` thousands of times a minute. A non-clustered index on `CustomerId` still does key lookups for every row. Create a covering index using `INCLUDE`, and explain key columns vs included columns.

**A.**

```sql
-- Not executed on SQL Server (no instance available). Query result derived from an equivalent
-- query on SQLite; index/plan behaviour per Microsoft docs.
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Orders (
  OrderId    INT PRIMARY KEY,
  CustomerId INT NOT NULL,
  OrderDate  DATE NOT NULL,
  Status     VARCHAR(20) NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL
);
INSERT INTO dbo.Orders VALUES
  (1,101,'2024-01-05','Shipped',120.00),
  (2,101,'2024-02-11','Shipped', 80.00),
  (3,102,'2024-02-15','Pending', 45.50),
  (4,103,'2024-03-02','Shipped',300.00),
  (5,101,'2024-03-20','Pending', 60.00),
  (6,102,'2024-03-25','Cancelled',15.00),
  (7,103,'2024-04-01','Pending', 99.00);
GO

-- BEFORE: seek on CustomerId, then one key lookup per row for OrderDate/Amount
CREATE NONCLUSTERED INDEX IX_Orders_Customer ON dbo.Orders (CustomerId);
GO

-- AFTER: key = (CustomerId, OrderDate) gives seek + sorted output; INCLUDE adds Amount
CREATE NONCLUSTERED INDEX IX_Orders_Customer_Date_Inc
  ON dbo.Orders (CustomerId, OrderDate)
  INCLUDE (Amount);
GO

DROP INDEX IX_Orders_Customer ON dbo.Orders;   -- redundant: left-prefix of the new index
GO

SELECT OrderDate, Amount
FROM dbo.Orders
WHERE CustomerId = 101
ORDER BY OrderDate;

-- Output:
-- OrderDate  | Amount
-- 2024-01-05 | 120.00
-- 2024-02-11 | 80.00
-- 2024-03-20 | 60.00
-- (the plan should show an Index Seek on IX_Orders_Customer_Date_Inc and NO Key Lookup,
--  and no Sort operator because the index is already ordered by OrderDate within a customer)
```

The leaf level of the new index already holds CustomerId, OrderDate (the keys) and Amount (included), plus the clustering key, so the query is answered from one structure. Because OrderDate is the second key column, rows for one customer are already sorted and the ORDER BY needs no Sort step. Including Amount instead of keying it keeps the B-tree upper levels small.
हिंदी: Leaf में सब कुछ मौजूद है, इसलिए key lookup नहीं। OrderDate दूसरी key है तो ORDER BY के लिए sort भी नहीं लगता।

## [Q104. Composite Index Column Order](../../sqlserver-practice/07-indexes-execution-plans/104-composite-index-column-order.md)

**Q.**

You have an index on `Orders (CustomerId, OrderDate)`. Which of these queries can seek on it: filter by CustomerId; filter by CustomerId and a date range; filter by OrderDate only? How should you choose the column order for a new composite index?

**A.**

```sql
-- Not executed on SQL Server (no instance available). Result sets derived from equivalent
-- queries on SQLite; seek/scan behaviour per Microsoft docs.
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Orders (
  OrderId    INT PRIMARY KEY,
  CustomerId INT NOT NULL,
  OrderDate  DATE NOT NULL,
  Status     VARCHAR(20) NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL
);
INSERT INTO dbo.Orders VALUES
  (1,101,'2024-01-05','Shipped',120.00),
  (2,101,'2024-02-11','Shipped', 80.00),
  (3,102,'2024-02-15','Pending', 45.50),
  (4,103,'2024-03-02','Shipped',300.00),
  (5,101,'2024-03-20','Pending', 60.00),
  (6,102,'2024-03-25','Cancelled',15.00),
  (7,103,'2024-04-01','Pending', 99.00);
GO
CREATE NONCLUSTERED INDEX IX_Orders_Cust_Date ON dbo.Orders (CustomerId, OrderDate) INCLUDE (Amount);
GO

-- Q1: leading column only -> can SEEK
SELECT OrderId, Amount FROM dbo.Orders WHERE CustomerId = 102 ORDER BY OrderId;
-- OrderId | Amount
-- 3       | 45.50
-- 6       | 15.00

-- Q2: equality on 1st + range on 2nd -> best case: one seek, a contiguous slice
SELECT OrderId, Amount FROM dbo.Orders
WHERE CustomerId = 102 AND OrderDate >= '2024-03-01'
ORDER BY OrderId;
-- OrderId | Amount
-- 6       | 15.00

-- Q3: ONLY the 2nd column -> cannot seek on this index (dates are scattered across every customer);
--     the optimizer scans the index (or table). Same rows, different cost:
SELECT OrderId, Amount FROM dbo.Orders
WHERE OrderDate >= '2024-03-01' AND OrderDate < '2024-04-01'
ORDER BY OrderId;
-- OrderId | Amount
-- 4       | 300.00
-- 5       | 60.00
-- 6       | 15.00

-- If Q3 is also hot, add a second index led by the date:
CREATE NONCLUSTERED INDEX IX_Orders_Date ON dbo.Orders (OrderDate) INCLUDE (CustomerId, Amount);
```

Inside the B-tree, entries are ordered by (CustomerId, OrderDate), so a given customer plus a date range maps to one contiguous run that a single seek can find. Filtering only on OrderDate would have to probe every customer's section, which is a scan. Equality first, range last keeps the seek predicate usable on both columns.
हिंदी: Index (CustomerId, OrderDate) का मतलब है पहले customer, फिर उसके अंदर date। सिर्फ date से ढूँढोगे तो हर customer के हिस्से में देखना पड़ेगा (scan)।

## [Q105. Filtered Indexes](../../sqlserver-practice/07-indexes-execution-plans/105-filtered-indexes.md)

**Q.**

Only 5% of `Orders` are `Pending` but the fulfilment screen queries them constantly. Create a filtered index for pending orders, enforce "one active subscription per customer" with a filtered UNIQUE index, and explain when the optimizer cannot use a filtered index (parameters!).

**A.**

```sql
-- Not executed on SQL Server (no instance available). Result sets derived from equivalent
-- queries on SQLite; index selection behaviour per Microsoft docs.
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Orders (
  OrderId    INT PRIMARY KEY,
  CustomerId INT NOT NULL,
  OrderDate  DATE NOT NULL,
  Status     VARCHAR(20) NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL
);
INSERT INTO dbo.Orders VALUES
  (1,101,'2024-01-05','Shipped',120.00),
  (2,101,'2024-02-11','Shipped', 80.00),
  (3,102,'2024-02-15','Pending', 45.50),
  (4,103,'2024-03-02','Shipped',300.00),
  (5,101,'2024-03-20','Pending', 60.00),
  (6,102,'2024-03-25','Cancelled',15.00),
  (7,103,'2024-04-01','Pending', 99.00);
GO

-- ============================================
-- 1) Filtered index: pending orders only
-- ============================================
CREATE NONCLUSTERED INDEX IX_Orders_Pending
  ON dbo.Orders (CustomerId, OrderDate)
  INCLUDE (Amount)
  WHERE Status = 'Pending';
GO

SELECT OrderId, CustomerId, Amount
FROM dbo.Orders
WHERE Status = 'Pending'           -- literal matches the index filter
ORDER BY OrderId;

-- Output:
-- OrderId | CustomerId | Amount
-- 3       | 102        | 45.50
-- 5       | 101        | 60.00
-- 7       | 103        | 99.00
-- (3 of 7 rows are in the index here; in a real table with ~5% pending the index is ~5% of the size)

-- ============================================
-- 2) Filtered UNIQUE index: one active subscription per customer
-- ============================================
CREATE TABLE dbo.Subscriptions (
  SubId INT PRIMARY KEY, CustomerId INT NOT NULL, IsActive BIT NOT NULL
);
CREATE UNIQUE NONCLUSTERED INDEX UX_Subscriptions_OneActive
  ON dbo.Subscriptions (CustomerId) WHERE IsActive = 1;

INSERT INTO dbo.Subscriptions VALUES (1, 101, 1);
INSERT INTO dbo.Subscriptions VALUES (2, 101, 0);   -- OK: inactive rows are outside the index
INSERT INTO dbo.Subscriptions VALUES (3, 101, 1);   -- FAILS: duplicate active row for customer 101 (unique index violation)
-- Many inactive rows per customer are fine; only ONE active row each. (MySQL has no such feature.)
```

Rows with `Status <> 'Pending'` are never inserted into the index, so it stays tiny and writes on shipped orders do not touch it. The unique filtered index enforces uniqueness only among rows matching `IsActive = 1`, giving a "unique where" constraint that a plain UNIQUE cannot express.
हिंदी: Filter से बाहर की rows index में जाती ही नहीं, इसलिए यह छोटी रहती है। Filtered UNIQUE से "सिर्फ active rows में unique" वाला rule लग जाता है।

## [Q106. Columnstore Indexes](../../sqlserver-practice/07-indexes-execution-plans/106-columnstore-indexes.md)

**Q.**

A reporting query sums `Amount` by month across 200 million `Sales` rows. A rowstore B-tree is slow. Explain columnstore, create a clustered columnstore index (CCI), add a non-clustered columnstore index (NCCI) on an OLTP table for analytics, and say when NOT to use it.

**A.**

```sql
-- Not executed on SQL Server (no instance available); columnstore has no equivalent engine here.
-- No timings or plan output are shown on purpose; behaviour per Microsoft docs.
-- Expected aggregate result below was derived by hand from the sample rows.
-- ============================================
-- SETUP: fact table
-- ============================================
CREATE TABLE dbo.Sales (
  SaleId     BIGINT        NOT NULL,
  SaleDate   DATE          NOT NULL,
  ProductId  INT           NOT NULL,
  Quantity   INT           NOT NULL,
  Amount     DECIMAL(12,2) NOT NULL
);
INSERT INTO dbo.Sales VALUES
  (1,'2024-01-10',10,2,100.00),
  (2,'2024-01-22',20,1, 20.00),
  (3,'2024-02-03',10,1, 50.00),
  (4,'2024-02-14',30,1,200.00),
  (5,'2024-02-28',20,5,100.00);
GO

-- ============================================
-- 1) Clustered columnstore: the table itself becomes columnar (DW / fact tables)
-- ============================================
CREATE CLUSTERED COLUMNSTORE INDEX CCI_Sales ON dbo.Sales;
GO

SELECT YEAR(SaleDate) AS Yr, MONTH(SaleDate) AS Mo, SUM(Amount) AS Revenue, SUM(Quantity) AS Units
FROM dbo.Sales
GROUP BY YEAR(SaleDate), MONTH(SaleDate)
ORDER BY Yr, Mo;

-- Output (hand-computed from the 5 sample rows):
-- Yr   | Mo | Revenue | Units
-- 2024 | 1  | 120.00  | 3
-- 2024 | 2  | 350.00  | 7

-- ============================================
-- 2) Non-clustered columnstore on an OLTP rowstore table (real-time analytics)
-- ============================================
CREATE TABLE dbo.Orders (
  OrderId INT PRIMARY KEY CLUSTERED, CustomerId INT NOT NULL, OrderDate DATE NOT NULL, Amount DECIMAL(10,2) NOT NULL
);
CREATE NONCLUSTERED COLUMNSTORE INDEX NCCI_Orders_Analytics
  ON dbo.Orders (OrderDate, CustomerId, Amount);   -- only the columns analytics needs
GO

-- Inspect rowgroups (state_desc e.g. OPEN delta store / COMPRESSED):
SELECT object_id, partition_number, state_desc, total_rows, deleted_rows
FROM sys.dm_db_column_store_row_group_physical_stats
WHERE object_id = OBJECT_ID('dbo.Sales');
-- Values depend on your data volume; not shown here.
```

A SUM over one column reads only that column's compressed segments and processes rows in batches of about 900 instead of one at a time. Segment metadata (min/max) lets the engine skip whole rowgroups (segment elimination), especially when data is loaded in date order. Row-level updates are expensive because deletes are marked in a bitmap and inserts land in a delta store first.
हिंदी: सिर्फ ज़रूरी column पढ़ी जाती है और compress होने से I/O कम होता है। Rowgroup skip (segment elimination) से और बचत होती है।

## [Q107. Reading an Execution Plan (Scan vs Seek, Key Lookup)](../../sqlserver-practice/07-indexes-execution-plans/107-reading-an-execution-plan-scan-vs-seek-key-lookup.md)

**Q.**

How do you capture and read an execution plan in SQL Server? Explain Index Scan vs Index Seek vs Key Lookup, what the thick arrows and the warning icons mean, and what the difference is between an estimated and an actual plan.

**A.**

```sql
-- Not executed on SQL Server (no instance available). No plan XML or operator costs are shown:
-- they depend on your data/version. Operator names below are from Microsoft docs.
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Orders (
  OrderId INT PRIMARY KEY CLUSTERED, CustomerId INT NOT NULL, OrderDate DATE NOT NULL,
  Status VARCHAR(20) NOT NULL, Amount DECIMAL(10,2) NOT NULL
);
CREATE NONCLUSTERED INDEX IX_Orders_Customer ON dbo.Orders (CustomerId);
GO

-- ============================================
-- HOW TO CAPTURE
-- ============================================
-- SSMS / Azure Data Studio: Ctrl+L = ESTIMATED plan (query is not run)
--                           Ctrl+M then run = ACTUAL plan (includes actual rows, executions, memory grants)

SET STATISTICS XML ON;     -- returns the actual plan as XML for the next statements
SELECT OrderId, CustomerId, Amount FROM dbo.Orders WHERE CustomerId = 101;
SET STATISTICS XML OFF;

-- ============================================
-- WHAT YOU EXPECT TO SEE for the query above (operator names only)
-- ============================================
-- SELECT
--   +-- Nested Loops (Inner Join)
--         +-- Index Seek (NonClustered)  IX_Orders_Customer   -- finds CustomerId = 101 via the B-tree
--         +-- Key Lookup (Clustered)     PK_Orders            -- fetches Amount (not in the index) once per matching row
--
-- Fix when the lookup count is high: widen the index with INCLUDE (Amount)  -> seek only (see Q103)

-- Table-wide predicate with no usable index:
SELECT OrderId FROM dbo.Orders WHERE Status = 'Pending';
-- Expected: Clustered Index Scan (reads every row/page; fine for small tables or very non-selective filters)

-- ============================================
-- CHEAT SHEET
-- ============================================
-- Seek  = B-tree navigation to a start point + range; good when the predicate is selective and SARGable
-- Scan  = read the whole index/table; not "bad" per se - bad when you needed few rows
-- Key Lookup = per-row jump into the clustered index; cost multiplies with row count (random reads)
-- Thick arrow = many rows flowing; check where the estimate was wrong
-- Yellow warning triangle = e.g. missing statistics, implicit conversion, spill to tempdb, no join predicate
-- Sort / Hash Match spills = memory grant too low (often a cardinality estimate problem)
```

Each operator reports estimated vs actual rows and executions, so you can spot the first operator where the estimate diverges from reality. A seek plus many key lookups can cost more than a scan once the row count passes a tipping point, which is why the optimizer sometimes ignores your index. Fixing the root cause (statistics, SARGability, covering columns) beats forcing a hint.
हिंदी: पहला operator ढूँढो जहाँ estimated और actual rows बहुत अलग हों, वहीं असली समस्या है। Seek हमेशा अच्छा और scan हमेशा बुरा नहीं होता।

## [Q108. SET STATISTICS IO and TIME](../../sqlserver-practice/07-indexes-execution-plans/108-set-statistics-io-and-time.md)

**Q.**

You added an index and the query "feels faster". How do you prove it with numbers? Use `SET STATISTICS IO ON` and `SET STATISTICS TIME ON`, explain logical vs physical reads, scan count, CPU time vs elapsed time, and why logical reads are the stable metric for comparing two versions of a query.

**A.**

```sql
-- Not executed on SQL Server (no instance available). Message FORMAT below is from Microsoft docs;
-- every number is a placeholder (N) because real values depend on your data, cache and version.
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Orders (
  OrderId INT PRIMARY KEY CLUSTERED, CustomerId INT NOT NULL, OrderDate DATE NOT NULL,
  Status VARCHAR(20) NOT NULL, Amount DECIMAL(10,2) NOT NULL
);
GO

-- ============================================
-- MEASURE
-- ============================================
SET STATISTICS IO ON;
SET STATISTICS TIME ON;

SELECT SUM(Amount) FROM dbo.Orders WHERE CustomerId = 101;     -- no index on CustomerId yet -> scan

-- Messages tab (format only; N = your numbers):
-- Table 'Orders'. Scan count 1, logical reads N, physical reads 0, page server reads 0,
--   read-ahead reads 0, ... lob logical reads 0, ...
--  SQL Server Execution Times:
--    CPU time = N ms,  elapsed time = N ms.

CREATE NONCLUSTERED INDEX IX_Orders_Customer ON dbo.Orders (CustomerId) INCLUDE (Amount);

SELECT SUM(Amount) FROM dbo.Orders WHERE CustomerId = 101;     -- same query, new plan
-- Expect: logical reads drop to a handful of pages for a selective CustomerId (verify on your data).

SET STATISTICS IO OFF;
SET STATISTICS TIME OFF;

-- ============================================
-- FAIR A/B TEST on a dev server only (never on production):
-- ============================================
CHECKPOINT;
DBCC DROPCLEANBUFFERS;   -- cold cache -> physical reads show up
-- Run the query twice: first run = cold (physical reads), second = warm. Compare logical reads, which stay the same.

-- Reading the numbers:
--   scan count     = how many times an index/heap was scanned or seeked (a nested-loop inner side can show large counts)
--   logical reads  = pages from buffer pool  -> primary tuning metric
--   physical reads = pages from disk
--   CPU time       = work done (sum across threads when parallel; can exceed elapsed)
--   elapsed time   = wall clock
```

The same plan on the same data touches the same number of pages, so logical reads let you compare "before vs after" without noise from caching or other sessions. CPU vs elapsed shows whether you waited (blocking, I/O) or computed. Together they tell you if an index actually reduced work, not just luck.
हिंदी: Same plan = same logical reads, इसलिए before/after की fair तुलना होती है। CPU और elapsed का फर्क बताता है कि query wait कर रही थी या काम।

## [Q109. Statistics and Cardinality Estimation](../../sqlserver-practice/07-indexes-execution-plans/109-statistics-and-cardinality-estimation.md)

**Q.**

`Orders.Status` is heavily skewed: 970 `Shipped` and only 30 `Cancelled` rows. Explain what statistics are, how the optimizer estimates rows for `WHERE Status = 'Cancelled'`, how to view and update them, and what auto-update thresholds mean for large tables.

**A.**

```sql
-- Not executed on SQL Server (no instance available). The GROUP BY counts were derived from the
-- same data on SQLite; DBCC output layout is per Microsoft docs and no histogram numbers are invented.
-- ============================================
-- SETUP (1000 rows: 970 Shipped, 30 Cancelled)
-- ============================================
CREATE TABLE dbo.Orders (
  OrderId INT PRIMARY KEY, Status VARCHAR(20) NOT NULL, Amount DECIMAL(10,2) NOT NULL DEFAULT 10
);
-- (loaded e.g. with a numbers/tally CTE: every 100th, 101st, 102nd... id is 'Cancelled', rest 'Shipped')
CREATE NONCLUSTERED INDEX IX_Orders_Status ON dbo.Orders (Status);   -- creates statistics on Status automatically
GO

SELECT Status, COUNT(*) AS Cnt FROM dbo.Orders GROUP BY Status ORDER BY Status;
-- Output:
-- Status    | Cnt
-- Cancelled | 30
-- Shipped   | 970

-- ============================================
-- LOOK AT THE STATISTICS
-- ============================================
DBCC SHOW_STATISTICS ('dbo.Orders', 'IX_Orders_Status');
-- Three result sets: header (Updated date, Rows, Rows Sampled, Steps),
-- density vector (All density per key prefix), histogram (RANGE_HI_KEY, EQ_ROWS, RANGE_ROWS, ...).
-- For a skewed value like 'Cancelled' the histogram step should hold an EQ_ROWS close to 30 -> optimizer estimates ~30 rows
-- => Index Seek + lookups; for 'Shipped' (~970 of 1000) it estimates most of the table => Scan.

-- When were stats last updated, and how many rows changed since?
SELECT s.name, sp.last_updated, sp.rows, sp.rows_sampled, sp.modification_counter
FROM sys.stats s
CROSS APPLY sys.dm_db_stats_properties(s.object_id, s.stats_id) sp
WHERE s.object_id = OBJECT_ID('dbo.Orders');

-- ============================================
-- UPDATE
-- ============================================
UPDATE STATISTICS dbo.Orders IX_Orders_Status WITH FULLSCAN;   -- exact histogram; expensive on big tables
UPDATE STATISTICS dbo.Orders;                                   -- default sampling
EXEC sys.sp_updatestats;                                        -- whole database (only stale ones)

-- Database options (defaults ON): AUTO_CREATE_STATISTICS, AUTO_UPDATE_STATISTICS (+ _ASYNC optional)
-- Auto-update triggers after a threshold of modifications; on older compat levels it is ~20% of rows (+500),
-- on SQL Server 2016+ with compat level 130+ it uses a smaller, dynamic threshold for big tables (per docs).
```

The histogram records how many rows have each value, so the optimizer knows `'Cancelled'` is rare (seek) and `'Shipped'` is common (scan). Without current stats it falls back to density/guess estimates, so one wrong estimate propagates up the plan into wrong joins and undersized memory grants. Keeping stats fresh keeps the estimates, and thus the plan, honest.
हिंदी: Histogram बताता है कौन सी value कितनी बार है। Stats पुरानी हों तो अंदाज़ा ग़लत और plan भी ग़लत हो जाता है।

## [Q110. SARGable Predicates](../../sqlserver-practice/07-indexes-execution-plans/110-sargable-predicates.md)

**Q.**

These queries all return March 2024 orders, but only one can seek on an index over `OrderDate`. Identify which and rewrite the non-SARGable ones: `WHERE YEAR(OrderDate) = 2024 AND MONTH(OrderDate) = 3`, `WHERE CONVERT(VARCHAR(10), OrderDate, 120) LIKE '2024-03%'`, `WHERE DATEADD(DAY, 7, OrderDate) > GETDATE()`, and `WHERE Name LIKE '%son'`.

**A.**

```sql
-- Not executed on SQL Server (no instance available). Result rows derived from the equivalent
-- range query on SQLite; seek vs scan behaviour per Microsoft docs.
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Orders (
  OrderId INT PRIMARY KEY, CustomerId INT NOT NULL, OrderDate DATE NOT NULL,
  Status VARCHAR(20) NOT NULL, Amount DECIMAL(10,2) NOT NULL
);
INSERT INTO dbo.Orders VALUES
  (1,101,'2024-01-05','Shipped',120.00),
  (2,101,'2024-02-11','Shipped', 80.00),
  (3,102,'2024-02-15','Pending', 45.50),
  (4,103,'2024-03-02','Shipped',300.00),
  (5,101,'2024-03-20','Pending', 60.00),
  (6,102,'2024-03-25','Cancelled',15.00),
  (7,103,'2024-04-01','Pending', 99.00);
CREATE NONCLUSTERED INDEX IX_Orders_Date ON dbo.Orders (OrderDate) INCLUDE (Amount);
GO

-- ❌ NON-SARGABLE: function wraps the column -> must evaluate for every row (index scan)
SELECT OrderId, Amount FROM dbo.Orders
WHERE YEAR(OrderDate) = 2024 AND MONTH(OrderDate) = 3;

-- ✅ SARGABLE: half-open range, column untouched -> index seek
SELECT OrderId, Amount
FROM dbo.Orders
WHERE OrderDate >= '2024-03-01' AND OrderDate < '2024-04-01'
ORDER BY OrderId;

-- Output (same rows as the YEAR/MONTH version):
-- OrderId | Amount
-- 4       | 300.00
-- 5       | 60.00
-- 6       | 15.00

-- ❌ DATEADD on the column            ->  ✅ move the math to the constant side
-- WHERE DATEADD(DAY, 7, OrderDate) > GETDATE()
-- WHERE OrderDate > DATEADD(DAY, -7, GETDATE())

-- ❌ CONVERT(VARCHAR(10), OrderDate, 120) LIKE '2024-03%'  ->  ✅ the range above
-- ❌ Name LIKE '%son'   (leading wildcard: cannot seek)    ->  ✅ Name LIKE 'Ran%'   (prefix is seekable)
--    For suffix search: persisted computed column on REVERSE(Name) + index, or Full-Text Search.
-- ❌ Amount * 1.1 > 100  ->  ✅ Amount > 100 / 1.1

-- Using DATETIME2/DATETIME columns? Same idea: use [start, next_start) ranges, never BETWEEN '...' AND '...23:59:59'.
```

An index is sorted by the raw column value, so a range on the raw value maps to one contiguous slice. `YEAR(OrderDate) = 2024` hides that ordering, so SQL Server must compute the function for each row. The half-open range `>= start AND < next_start` is precise for DATE, DATETIME and DATETIME2 alike.
हिंदी: Index raw value पर sorted है, function के result पर नहीं। इसलिए range predicate seek करता है, function वाला scan।

## [Q111. Index Fragmentation - REORGANIZE vs REBUILD](../../sqlserver-practice/07-indexes-execution-plans/111-index-fragmentation-reorganize-vs-rebuild.md)

**Q.**

Find fragmented indexes in a database, decide between `REORGANIZE` and `REBUILD` using the usual guideline (about 5-30% vs more than 30%), explain ONLINE rebuilds, `FILLFACTOR`, and whether fragmentation still matters on SSDs and in Azure SQL.

**A.**

```sql
-- Not executed on SQL Server (no instance available); no DMV numbers are shown because they
-- depend on your data. Syntax and thresholds per Microsoft docs.
-- ============================================
-- 1) FIND FRAGMENTATION
-- ============================================
SELECT OBJECT_SCHEMA_NAME(ips.object_id) AS SchemaName,
       OBJECT_NAME(ips.object_id)        AS TableName,
       i.name                            AS IndexName,
       ips.avg_fragmentation_in_percent,
       ips.page_count
FROM sys.dm_db_index_physical_stats(DB_ID(), NULL, NULL, NULL, 'LIMITED') ips
JOIN sys.indexes i ON i.object_id = ips.object_id AND i.index_id = ips.index_id
WHERE ips.index_id > 0              -- skip heaps
  AND ips.page_count >= 1000        -- ignore tiny indexes (fragmentation is meaningless there)
ORDER BY ips.avg_fragmentation_in_percent DESC;

-- ============================================
-- 2) FIX
-- ============================================
-- Rule of thumb from docs: ~5% to 30% -> REORGANIZE ; > 30% -> REBUILD
ALTER INDEX IX_Orders_Customer ON dbo.Orders REORGANIZE;
UPDATE STATISTICS dbo.Orders IX_Orders_Customer;      -- REORGANIZE does not update stats

ALTER INDEX IX_Orders_Customer ON dbo.Orders
  REBUILD WITH (ONLINE = ON, FILLFACTOR = 90, SORT_IN_TEMPDB = ON);
-- ONLINE = ON needs Enterprise edition (and Azure SQL); otherwise the index is locked during rebuild.
-- RESUMABLE = ON is available for online rebuilds on newer versions (2017+; verify for your target).

ALTER INDEX ALL ON dbo.Orders REBUILD;                -- every index on the table

-- ============================================
-- 3) FILLFACTOR: leave free space on leaf pages for future inserts into the middle of the index.
--    Lower fillfactor = fewer page splits but larger index. Use it only for indexes that really fragment fast
--    (random-key inserts); append-only (IDENTITY) keys do not need it.
-- ============================================
```

The DMV measures how out-of-order the leaf level is; REORGANIZE swaps and compacts pages using minimal locks, so it suits light fragmentation, while REBUILD allocates fresh contiguous pages and refreshes statistics, so it suits heavy fragmentation. Filtering by page_count avoids pointless work on small indexes.
हिंदी: कम fragmentation पर REORGANIZE (हल्का), ज़्यादा पर REBUILD। छोटे indexes (1000 pages से कम) को छोड़ दो।

## [Q112. Missing Index DMVs](../../sqlserver-practice/07-indexes-execution-plans/112-missing-index-dmvs.md)

**Q.**

SQL Server records indexes the optimizer wished it had. Write a query over the missing-index DMVs that ranks suggestions by estimated benefit, explain why you must NOT blindly create every suggestion, and show how to find unused indexes with `sys.dm_db_index_usage_stats` before adding new ones.

**A.**

```sql
-- Not executed on SQL Server (no instance available); the DMV content depends entirely on your workload,
-- so no sample output is shown. Column names are from Microsoft docs. Needs VIEW SERVER STATE
-- (VIEW DATABASE STATE on Azure SQL Database).
-- ============================================
-- 1) Ranked missing-index suggestions
-- ============================================
SELECT TOP (20)
       DB_NAME(mid.database_id)                                  AS DatabaseName,
       OBJECT_NAME(mid.object_id, mid.database_id)               AS TableName,
       migs.user_seeks,
       migs.avg_total_user_cost,
       migs.avg_user_impact,                                     -- % improvement the optimizer estimates
       migs.avg_total_user_cost * migs.avg_user_impact * (migs.user_seeks + migs.user_scans) AS Score,
       mid.equality_columns,
       mid.inequality_columns,
       mid.included_columns
FROM sys.dm_db_missing_index_group_stats migs
JOIN sys.dm_db_missing_index_groups     mig ON mig.index_group_handle = migs.group_handle
JOIN sys.dm_db_missing_index_details    mid ON mid.index_handle       = mig.index_handle
WHERE mid.database_id = DB_ID()
ORDER BY Score DESC;

-- How to read a row (illustrative, NOT real output):
--   equality_columns = [CustomerId]   inequality_columns = [OrderDate]   included_columns = [Amount]
--   -> candidate:  CREATE INDEX IX_Orders_Cust_Date ON dbo.Orders (CustomerId, OrderDate) INCLUDE (Amount);
--   (equality columns first, then inequality; the DMV lists columns in table order, NOT recommended key order)

-- ============================================
-- 2) Before creating: is an existing index almost the same? is anything unused?
-- ============================================
SELECT OBJECT_NAME(i.object_id) AS TableName, i.name AS IndexName,
       ISNULL(s.user_seeks,0) AS user_seeks, ISNULL(s.user_scans,0) AS user_scans,
       ISNULL(s.user_lookups,0) AS user_lookups, ISNULL(s.user_updates,0) AS user_updates
FROM sys.indexes i
LEFT JOIN sys.dm_db_index_usage_stats s
       ON s.object_id = i.object_id AND s.index_id = i.index_id AND s.database_id = DB_ID()
WHERE OBJECTPROPERTY(i.object_id, 'IsUserTable') = 1 AND i.type_desc = 'NONCLUSTERED'
ORDER BY ISNULL(s.user_seeks,0) + ISNULL(s.user_scans,0) + ISNULL(s.user_lookups,0), s.user_updates DESC;
-- Indexes with zero reads but many updates are drop candidates (after a full business cycle of data, not 1 hour after restart).
```

The three DMVs are joined by handles: details (which columns), groups (which suggestions belong together) and group_stats (how often and how costly). Multiplying cost, impact and use count gives a rough priority score. The second query balances read benefit against the write cost of maintaining indexes that nobody reads.
हिंदी: तीन DMVs handles से जुड़ती हैं। Score से priority मिलती है, और unused index query से ज़रूरत से ज़्यादा indexes पकड़ में आते हैं।

## [Q113. Query Store Basics](../../sqlserver-practice/07-indexes-execution-plans/113-query-store-basics.md)

**Q.**

Production got slow after last night's deployment. How do you use Query Store to find the regressed query, compare its old and new plans, and force the good plan? Enable it and write the query that lists the top 5 queries by average duration.

**A.** NOTE: not executed on SQL Server; behaviour per Microsoft docs. There is no equivalent engine here, so no result sets are shown (numbers would be invented).

```sql
-- ============================================
-- SETUP: enable Query Store (ON by default for new DBs in SQL 2022 and Azure SQL)
-- ============================================

ALTER DATABASE ShopDb SET QUERY_STORE = ON;

ALTER DATABASE ShopDb SET QUERY_STORE (
  OPERATION_MODE = READ_WRITE,
  QUERY_CAPTURE_MODE = AUTO,          -- ignore trivial one-off queries
  MAX_STORAGE_SIZE_MB = 1024,
  INTERVAL_LENGTH_MINUTES = 60,
  CLEANUP_POLICY = (STALE_QUERY_THRESHOLD_DAYS = 30)
);

-- Check the state (actual_state_desc should be READ_WRITE)
SELECT actual_state_desc, desired_state_desc, current_storage_size_mb
FROM sys.database_query_store_options;

-- ============================================
-- SOLUTION: top 5 queries by average duration in the last 24 hours
-- ============================================

SELECT TOP 5
    q.query_id,
    qt.query_sql_text,
    COUNT(DISTINCT p.plan_id)                      AS plan_count,   -- >1 = plan changed
    SUM(rs.count_executions)                       AS executions,
    SUM(rs.avg_duration * rs.count_executions)
        / NULLIF(SUM(rs.count_executions), 0)      AS weighted_avg_duration_us  -- microseconds
FROM sys.query_store_query_text AS qt
JOIN sys.query_store_query AS q          ON q.query_text_id = qt.query_text_id
JOIN sys.query_store_plan AS p           ON p.query_id = q.query_id
JOIN sys.query_store_runtime_stats AS rs ON rs.plan_id = p.plan_id
JOIN sys.query_store_runtime_stats_interval AS i
                                         ON i.runtime_stats_interval_id = rs.runtime_stats_interval_id
WHERE i.start_time > DATEADD(HOUR, -24, SYSDATETIMEOFFSET())
GROUP BY q.query_id, qt.query_sql_text
ORDER BY weighted_avg_duration_us DESC;

-- ============================================
-- FIND A REGRESSION: queries with more than one plan
-- ============================================

SELECT q.query_id, p.plan_id, p.last_execution_time
FROM sys.query_store_query AS q
JOIN sys.query_store_plan AS p ON p.query_id = q.query_id
WHERE q.query_id IN (
    SELECT query_id FROM sys.query_store_plan GROUP BY query_id HAVING COUNT(*) > 1
)
ORDER BY q.query_id, p.plan_id;

-- ============================================
-- FORCE the good plan (ids come from the queries above / SSMS "Regressed Queries" report)
-- ============================================

EXEC sys.sp_query_store_force_plan @query_id = 42, @plan_id = 17;

-- Undo when the underlying issue is really fixed:
EXEC sys.sp_query_store_unforce_plan @query_id = 42, @plan_id = 17;
```

Query Store writes to internal tables inside the user database, so data survives restart, failover and plan-cache flush (unlike sys.dm_exec_query_stats). Runtime stats are aggregated per interval, so you compare "before deploy" and "after deploy" windows. Forcing a plan tells the optimizer to reuse that plan shape for the query, which is a quick mitigation without touching code.
हिंदी: Data database के अंदर save होता है, restart के बाद भी रहता है। Interval-wise stats से before/after compare करो। Force plan = जल्दी fix, code बदले बिना।

## [Q114. Parameter Sniffing and Fixes](../../sqlserver-practice/07-indexes-execution-plans/114-parameter-sniffing-and-fixes.md)

**Q.**

`EXEC GetOrdersByCustomer @CustomerId = 2` is fast, but after a plan recompile caused by a call with `@CustomerId = 1` (a customer with a huge number of orders) the same procedure is slow for everyone. Explain why and show 4 fixes.

**A.**

```sql
-- ============================================
-- SETUP (skewed data: customer 1 has most orders)
-- ============================================

CREATE TABLE dbo.Orders (
    OrderId     INT IDENTITY(1,1) PRIMARY KEY,
    CustomerId  INT           NOT NULL,
    Status      VARCHAR(20)   NOT NULL,
    Amount      DECIMAL(10,2) NOT NULL
);
CREATE INDEX IX_Orders_CustomerId ON dbo.Orders (CustomerId);
GO

-- Small demo data (11 rows). In real life think 5 million rows for customer 1.
INSERT INTO dbo.Orders (CustomerId, Status, Amount) VALUES
  (1,'Shipped',10),(1,'Shipped',10),(1,'Shipped',10),(1,'Shipped',10),(1,'Shipped',10),
  (1,'Shipped',10),(1,'Shipped',10),(1,'Shipped',10),(1,'Shipped',10),
  (2,'Shipped',10),(3,'Pending',10);

-- Show the skew
SELECT CustomerId, COUNT(*) AS cnt FROM dbo.Orders GROUP BY CustomerId ORDER BY CustomerId;
-- Result derived from equivalent query on SQLite; not executed on SQL Server:
-- CustomerId | cnt
-- 1          | 9
-- 2          | 1
-- 3          | 1
GO

CREATE PROCEDURE dbo.GetOrdersByCustomer
    @CustomerId INT
AS
BEGIN
    SET NOCOUNT ON;
    SELECT OrderId, Status, Amount
    FROM dbo.Orders
    WHERE CustomerId = @CustomerId;
END;
GO

-- ============================================
-- THE PROBLEM (behaviour per Microsoft docs; plans not shown)
-- ============================================
-- 1) Plan cache empty, EXEC ... @CustomerId = 1   -> optimizer sees "many rows" -> scan plan cached
-- 2) EXEC ... @CustomerId = 2                     -> reuses the scan plan (wasteful for 1 row)
-- The reverse also happens: seek + key lookup plan cached for a rare value, then used for the big customer
-- (millions of lookups).

-- ============================================
-- FIX 1: OPTION (RECOMPILE) — new plan per call (best for rare, heavy, skewed queries)
-- ============================================

ALTER PROCEDURE dbo.GetOrdersByCustomer
    @CustomerId INT
AS
BEGIN
    SET NOCOUNT ON;
    SELECT OrderId, Status, Amount
    FROM dbo.Orders
    WHERE CustomerId = @CustomerId
    OPTION (RECOMPILE);          -- costs CPU on every call; avoid on very hot procs
END;
GO

-- ============================================
-- FIX 2: OPTIMIZE FOR UNKNOWN — plan from average density, not the sniffed value
-- ============================================

ALTER PROCEDURE dbo.GetOrdersByCustomer
    @CustomerId INT
AS
BEGIN
    SET NOCOUNT ON;
    SELECT OrderId, Status, Amount
    FROM dbo.Orders
    WHERE CustomerId = @CustomerId
    OPTION (OPTIMIZE FOR (@CustomerId UNKNOWN));   -- stable but "average" plan
END;
GO

-- ============================================
-- FIX 3: OPTIMIZE FOR a typical value
-- ============================================

ALTER PROCEDURE dbo.GetOrdersByCustomer
    @CustomerId INT
AS
BEGIN
    SET NOCOUNT ON;
    SELECT OrderId, Status, Amount
    FROM dbo.Orders
    WHERE CustomerId = @CustomerId
    OPTION (OPTIMIZE FOR (@CustomerId = 2));       -- plan tuned for the common small case
END;
GO

-- ============================================
-- FIX 4: branch to separate procedures/statements for big vs small
-- ============================================

ALTER PROCEDURE dbo.GetOrdersByCustomer
    @CustomerId INT
AS
BEGIN
    SET NOCOUNT ON;
    IF @CustomerId IN (SELECT CustomerId FROM dbo.BigCustomers)   -- tiny lookup table
        EXEC dbo.GetOrdersByCustomer_Big @CustomerId = @CustomerId;
    ELSE
        EXEC dbo.GetOrdersByCustomer_Small @CustomerId = @CustomerId;
END;
GO
-- Each child proc gets its own cached plan.
-- Other options: Query Store forced plan (Q113), plan guides, or the PSP optimization in SQL Server 2022
-- (compat level 160) which can keep multiple plans for one parameterized statement.
```

RECOMPILE makes every execution compile with the real value, so no stale plan is reused. OPTIMIZE FOR UNKNOWN uses average statistics so the plan is "medium" for everyone. Splitting into branches gives each shape its own cached plan.
हिंदी: RECOMPILE = हर call पर नया plan। OPTIMIZE FOR UNKNOWN = average वाला plan। Branching = हर shape का अपना plan।

## [Q115. Index Hints and Query Hints (When to Avoid)](../../sqlserver-practice/07-indexes-execution-plans/115-index-hints-and-query-hints-when-to-avoid.md)

**Q.**

What table hints and query hints exist (`WITH (INDEX(...))`, `FORCESEEK`, `OPTION (HASH JOIN)`, `MAXDOP`, `RECOMPILE`), when are they legitimate, and why are they risky as a permanent fix?

**A.** NOTE: not executed on SQL Server; behaviour per Microsoft docs. Hints change plans, not results, so output is the same rows; no plan output is shown.

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Orders (
    OrderId     INT IDENTITY(1,1) PRIMARY KEY,
    CustomerId  INT           NOT NULL,
    OrderDate   DATE          NOT NULL,
    Amount      DECIMAL(10,2) NOT NULL
);
CREATE INDEX IX_Orders_CustomerId ON dbo.Orders (CustomerId);
CREATE INDEX IX_Orders_OrderDate  ON dbo.Orders (OrderDate);
GO

-- ============================================
-- TABLE HINTS (per table, inside WITH)
-- ============================================

-- Force a specific index
SELECT OrderId, Amount
FROM dbo.Orders WITH (INDEX (IX_Orders_OrderDate))
WHERE OrderDate >= '2025-01-01';

-- Force a seek (fails with an error if a seek is impossible, e.g. non-SARGable predicate)
SELECT OrderId, Amount
FROM dbo.Orders WITH (FORCESEEK)
WHERE CustomerId = 42;

-- ============================================
-- QUERY HINTS (whole statement, inside OPTION)
-- ============================================

-- Join algorithm
SELECT o.OrderId, c.CustomerName
FROM dbo.Orders AS o
JOIN dbo.Customers AS c ON c.CustomerId = o.CustomerId
OPTION (HASH JOIN);

-- Limit parallelism for one heavy report so it does not starve OLTP
SELECT CustomerId, SUM(Amount) AS Total
FROM dbo.Orders
GROUP BY CustomerId
OPTION (MAXDOP 2);

-- Fresh plan for this execution (see Q114)
SELECT OrderId FROM dbo.Orders WHERE CustomerId = @CustomerId OPTION (RECOMPILE);

-- Fix the join order exactly as written
SELECT o.OrderId, c.CustomerName
FROM dbo.Customers AS c
JOIN dbo.Orders AS o ON o.CustomerId = c.CustomerId
OPTION (FORCE ORDER);

-- ============================================
-- LEGITIMATE USES
-- ============================================
-- * Emergency mitigation during an incident, with a ticket to remove it
-- * A known optimizer limitation you have proven (compare plans + STATISTICS IO, Q108)
-- * MAXDOP / RECOMPILE / OPTIMIZE FOR: workload-shaping hints, much less brittle than index hints
-- Better first: update statistics, fix a non-SARGable predicate (Q110), add a covering index (Q103),
-- or use Query Store plan forcing (Q113), which does not change the SQL text.
```

The optimizer is cost-based and usually right because it sees statistics; a hint replaces its judgement with yours. That is fine when you have proof, but the hint stays after the data changes. Plan forcing in Query Store or fixing the root cause (stats, SARGability, indexing) is safer.
हिंदी: Optimizer statistics देखकर decide करता है, hint उसकी जगह तुम्हारा फैसला डालता है। Data बदलने पर hint पुराना पड़ जाता है। पहले root cause ठीक करो।

## [Q116. Deadlock Graphs and Index Fixes](../../sqlserver-practice/07-indexes-execution-plans/116-deadlock-graphs-and-index-fixes.md)

**Q.**

You see error 1205 (deadlock victim) on `UPDATE Orders ... WHERE CustomerId = @id`. How do you capture the deadlock graph and how can a missing index cause or worsen the deadlock?

**A.** NOTE: not executed on SQL Server; behaviour per Microsoft docs. No graph XML is shown because it cannot be generated here.

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Orders (
    OrderId     INT IDENTITY(1,1) PRIMARY KEY,
    CustomerId  INT           NOT NULL,
    Status      VARCHAR(20)   NOT NULL,
    Amount      DECIMAL(10,2) NOT NULL
);

CREATE TABLE dbo.OrderItems (
    ItemId   INT IDENTITY(1,1) PRIMARY KEY,
    OrderId  INT NOT NULL,
    Sku      VARCHAR(30) NOT NULL,
    Qty      INT NOT NULL
);
GO

-- ============================================
-- STEP 1: CAPTURE THE GRAPH
-- ============================================

-- Option A: the built-in system_health Extended Events session already records xml_deadlock_report
SELECT CAST(xet.target_data AS XML) AS target_xml
FROM sys.dm_xe_session_targets AS xet
JOIN sys.dm_xe_sessions AS xe ON xe.address = xet.event_session_address
WHERE xe.name = 'system_health' AND xet.target_name = 'ring_buffer';
-- Open the xml_deadlock_report event; save the <deadlock> XML as .xdl and open in SSMS to see the graph.

-- Option B (older, instance-wide): trace flag 1222 writes the report to the error log
DBCC TRACEON (1222, -1);

-- Azure SQL Database: use the portal / Extended Events (database-scoped session); trace flags are not available.

-- ============================================
-- STEP 2: READ IT
-- ============================================
-- <victim-list>          which process was killed (error 1205)
-- <process-list>         the statements (inputbuf) and isolation level of each session
-- <resource-list>        keylock / pagelock / ridlock objects, lock modes (X, U, S), owners and waiters
-- Look for: a RID/PAGE lock (heap or scan), or two sessions taking the same objects in opposite order.

-- ============================================
-- STEP 3: FIX WITH AN INDEX
-- ============================================

-- Without an index on CustomerId this statement scans the table and takes locks on rows it only inspects:
UPDATE dbo.Orders SET Status = 'Archived' WHERE CustomerId = 42;

CREATE INDEX IX_Orders_CustomerId ON dbo.Orders (CustomerId);
-- Now it seeks only the matching rows: smaller lock footprint, shorter lock duration, fewer cycles.

-- A foreign-key lookup without an index has the same effect:
CREATE INDEX IX_OrderItems_OrderId ON dbo.OrderItems (OrderId);
-- (SQL Server does not auto-index foreign key columns.)
```

Locks are taken on every row the engine reads while searching, not only the rows it changes, so scans lock more and for longer. An index seek touches few keys, so two sessions are much less likely to hold what the other needs. The graph tells you which statement and which index to fix.
हिंदी: जितने rows पढ़े जाते हैं उतने पर lock लगता है। Index से कम rows touch होते हैं, इसलिए cycle बनने की संभावना घटती है। Graph से statement और index पता चलता है।
