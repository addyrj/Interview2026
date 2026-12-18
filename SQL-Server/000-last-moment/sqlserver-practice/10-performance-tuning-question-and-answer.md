# Performance Tuning Q&A

## Start here for a five-year interview

**Q. A stored procedure becomes slow after a release. How do you investigate?**

**A.** Verify that SQL time accounts for the regression. Use Query Store to compare plan history and runtime statistics for the same statement. Check blocking and the actual execution plan with representative parameters. Make the smallest supported change and compare duration, logical reads and write cost. [Microsoft Query Store guidance](https://learn.microsoft.com/sql/relational-databases/performance/monitoring-performance-by-using-the-query-store)

**Q. What suggests that a stored procedure has a parameter-sensitive plan?**

**A.** A reused plan performs well for selective values but poorly for common ones. Compare actual and estimated row counts and runtime variation for different parameters. Check statistics, indexes and supported parameter-sensitive plan options before choosing a targeted mitigation.

## Important scenario Q&A

**Q. A query is fast for most tenants but slow for one large tenant. What do you check?**

**A.** Compare actual versus estimated rows and plan shape for distinct parameter values. Use history and representative load to validate a targeted change.

**Q. Query Store shows a new plan and worse duration, but only during busy hours. Is the plan the cause?**

**A.** Compare waits, row counts, parameters and resource pressure in matched windows. Change one factor and confirm with the same representative workload before drawing the conclusion.

## [Q142. Finding Slow Queries — DMVs and Query Store](../../sqlserver-practice/10-performance-tuning/142-finding-slow-queries-dmvs-query-store.md)

**Q.**

Production API is "slow since yesterday". Find the top 10 queries by total CPU and by average duration, see their text, and use Query Store to compare yesterday's plan with today's.

**A.**

```sql
-- ============================================
-- SETUP (not executed on SQL Server; behaviour per Microsoft docs)
-- Query Store is ON by default for new databases from SQL Server 2022 and Azure SQL
-- ============================================
ALTER DATABASE ShopDB SET QUERY_STORE = ON;
ALTER DATABASE ShopDB SET QUERY_STORE (OPERATION_MODE = READ_WRITE, QUERY_CAPTURE_MODE = AUTO);

-- ============================================
-- 1) DMV: top 10 by total CPU (plan cache; times are in microseconds)
-- ============================================
SELECT TOP 10
    qs.total_worker_time / 1000.0           AS total_cpu_ms,
    qs.execution_count,
    qs.total_elapsed_time / qs.execution_count / 1000.0 AS avg_duration_ms,
    qs.total_logical_reads / qs.execution_count AS avg_reads,
    SUBSTRING(st.text, (qs.statement_start_offset / 2) + 1,
        ((CASE qs.statement_end_offset WHEN -1 THEN DATALENGTH(st.text)
          ELSE qs.statement_end_offset END - qs.statement_start_offset) / 2) + 1) AS statement_text
FROM sys.dm_exec_query_stats AS qs
CROSS APPLY sys.dm_exec_sql_text(qs.sql_handle) AS st
ORDER BY qs.total_worker_time DESC;

-- ============================================
-- 2) Query Store: slowest by average duration in the last 24h
-- ============================================
SELECT TOP 10
    q.query_id,
    qt.query_sql_text,
    SUM(rs.count_executions)                       AS executions,
    SUM(rs.avg_duration * rs.count_executions) / SUM(rs.count_executions) / 1000.0 AS avg_duration_ms
FROM sys.query_store_query q
JOIN sys.query_store_query_text qt    ON qt.query_text_id = q.query_text_id
JOIN sys.query_store_plan p           ON p.query_id = q.query_id
JOIN sys.query_store_runtime_stats rs ON rs.plan_id = p.plan_id
JOIN sys.query_store_runtime_stats_interval i ON i.runtime_stats_interval_id = rs.runtime_stats_interval_id
WHERE i.start_time > DATEADD(HOUR, -24, SYSUTCDATETIME())
GROUP BY q.query_id, qt.query_sql_text
ORDER BY avg_duration_ms DESC;

-- 3) Queries with more than one plan = plan regression suspects
SELECT query_id, COUNT(DISTINCT plan_id) AS plan_count
FROM sys.query_store_plan
GROUP BY query_id
HAVING COUNT(DISTINCT plan_id) > 1;

-- 4) Force the good plan (after verifying in Query Store reports)
EXEC sp_query_store_force_plan @query_id = 48, @plan_id = 49;

-- EXPECTED OUTPUT: shape only, values depend on your workload (nothing invented here):
--   total_cpu_ms | execution_count | avg_duration_ms | avg_reads | statement_text
```

The DMV shows what is hot right now with cheap setup; Query Store adds time and plan history, so "was fast yesterday" becomes provable. Always rank by total cost (avg x executions), not only by the single slowest call, because a 20 ms query run 5 million times beats a 10 s report.
हिंदी: Total cost = avg x executions। 20ms वाली query लाखों बार चले तो वही असली problem है।

## [Q143. Avoiding Implicit Conversions](../../sqlserver-practice/10-performance-tuning/143-avoiding-implicit-conversions.md)

**Q.**

`Customers.Phone` is `VARCHAR(15)` with an index. The Node.js API sends the phone as an NVARCHAR parameter and a query compares `Phone = 5551234` (INT). Both are slow. Why, and how do you fix it?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Customers (
  CustomerId INT IDENTITY(1,1) PRIMARY KEY,
  Name       NVARCHAR(100) NOT NULL,
  Phone      VARCHAR(15)   NOT NULL
);
CREATE INDEX IX_Customers_Phone ON Customers(Phone) INCLUDE (Name);

INSERT INTO Customers (Name, Phone) VALUES
  (N'Aarav', '5551234'), (N'Diya', '5559876'), (N'Kabir', '5550001');

-- ============================================
-- BAD: INT literal vs VARCHAR column -> VARCHAR column converted to INT (precedence)
-- ============================================
SELECT CustomerId, Name FROM Customers WHERE Phone = 5551234;
-- plan: CONVERT_IMPLICIT(int, Phone) -> index SCAN; also fails if any row holds 'N/A'

-- BAD: NVARCHAR parameter vs VARCHAR column (default for JS strings in mssql)
DECLARE @p NVARCHAR(15) = N'5551234';
SELECT CustomerId, Name FROM Customers WHERE Phone = @p;
-- With SQL collations the column is converted -> scan. With Windows collations
-- the seek can still happen but with a residual convert; do not rely on it.

-- ============================================
-- GOOD: match the column type exactly
-- ============================================
DECLARE @p2 VARCHAR(15) = '5551234';
SELECT CustomerId, Name FROM Customers WHERE Phone = @p2;

-- Find implicit conversions in cached plans (look for plan warnings)
SELECT TOP 10 st.text, qp.query_plan
FROM sys.dm_exec_cached_plans cp
CROSS APPLY sys.dm_exec_query_plan(cp.plan_handle) qp
CROSS APPLY sys.dm_exec_sql_text(cp.plan_handle) st
WHERE CAST(qp.query_plan AS NVARCHAR(MAX)) LIKE N'%PlanAffectingConvert%';

-- EXPECTED OUTPUT of the GOOD query (derived from equivalent query on SQLite;
-- seek vs scan itself not executed on SQL Server):
-- CustomerId | Name
-- 1          | Aarav
```

With identical types the optimizer can compare index keys directly and seek. Any function or conversion applied to the column makes the predicate non-SARGable; converting the parameter side is free because it happens once.
हिंदी: Conversion column पर नहीं, parameter पर होना चाहिए। Column पर function = scan।

## [Q144. Avoid SELECT * and Wide Scans](../../sqlserver-practice/10-performance-tuning/144-avoid-select-star-and-wide-scans.md)

**Q.**

An endpoint lists a customer's pending orders but runs `SELECT * FROM Orders WHERE CustomerId = @id`. The table has a 4000-char `Notes` column. Why is it slow, and what is the fix?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Orders (
  OrderId    INT PRIMARY KEY,
  CustomerId INT NOT NULL,
  Status     VARCHAR(20) NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL,
  OrderDate  DATE NOT NULL,
  Notes      NVARCHAR(4000) NULL
);

INSERT INTO Orders (OrderId, CustomerId, Status, Amount, OrderDate) VALUES
  (1,1,'Pending',10,'2024-01-01'), (2,1,'Pending',20,'2024-01-02'),
  (3,2,'Shipped',30,'2024-01-03'), (4,1,'Pending',40,'2024-01-04'),
  (5,3,'Pending',50,'2024-01-05'), (6,1,'Pending',60,'2024-01-06'),
  (7,2,'Shipped',70,'2024-01-07'), (8,1,'Pending',80,'2024-01-08'),
  (9,4,'Pending',90,'2024-01-09'), (10,1,'Pending',100,'2024-01-10');

-- ============================================
-- BAD
-- ============================================
SELECT * FROM Orders WHERE CustomerId = 1 AND Status = 'Pending';
-- needs clustered index lookup for every row to fetch Notes etc.

-- ============================================
-- GOOD: narrow column list + covering index
-- ============================================
CREATE INDEX IX_Orders_Customer_Status
  ON Orders (CustomerId, Status)
  INCLUDE (Amount, OrderDate);

SELECT OrderId, Amount, OrderDate
FROM Orders
WHERE CustomerId = 1 AND Status = 'Pending'
ORDER BY OrderDate DESC;

-- EXPECTED OUTPUT (result derived from equivalent query on SQLite; not executed on SQL Server):
-- OrderId | Amount | OrderDate
-- 10      | 100.00 | 2024-01-10
-- 8       | 80.00  | 2024-01-08
-- 6       | 60.00  | 2024-01-06
-- 4       | 40.00  | 2024-01-04
-- 2       | 20.00  | 2024-01-02
-- (OrderId is the clustered key, so it is carried in every nonclustered index)
```

The index holds CustomerId, Status (seek keys), Amount and OrderDate (INCLUDEd), plus the clustered key, so no key lookup is needed. Fewer pages are read and no large NVARCHAR column is sent over the wire.
हिंदी: Covering index = सारे columns index में ही मिल जाते हैं, table तक जाना नहीं पड़ता।

## [Q145. Batching Large Updates and Deletes](../../sqlserver-practice/10-performance-tuning/145-batching-large-updates-and-deletes.md)

**Q.**

Delete 50 million old `Orders` rows with Status = 'Pending'. One big DELETE blocks everyone and balloons the log. Write a batched delete loop and explain the lock escalation and log reasons.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Orders (
  OrderId    INT PRIMARY KEY,
  CustomerId INT NOT NULL,
  Status     VARCHAR(20) NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL,
  OrderDate  DATE NOT NULL
);

INSERT INTO Orders VALUES
  (1,1,'Pending',10,'2024-01-01'), (2,1,'Pending',20,'2024-01-02'),
  (3,2,'Shipped',30,'2024-01-03'), (4,1,'Pending',40,'2024-01-04'),
  (5,3,'Pending',50,'2024-01-05'), (6,1,'Pending',60,'2024-01-06'),
  (7,2,'Shipped',70,'2024-01-07'), (8,1,'Pending',80,'2024-01-08'),
  (9,4,'Pending',90,'2024-01-09'), (10,1,'Pending',100,'2024-01-10');

-- ============================================
-- BATCHED DELETE (batch size 3 only for the demo; use 1000-5000 in production)
-- ============================================
DECLARE @BatchSize INT = 3;
DECLARE @Rows INT = 1;

WHILE @Rows > 0
BEGIN
    DELETE TOP (@BatchSize)
    FROM Orders
    WHERE Status = 'Pending';

    SET @Rows = @@ROWCOUNT;          -- capture immediately

    PRINT CONCAT('Deleted: ', @Rows);
    WAITFOR DELAY '00:00:00.100';    -- breathing room for other sessions / log backups
END;

-- EXPECTED OUTPUT (batch sizes derived from equivalent loop on SQLite; not executed on SQL Server):
-- Deleted: 3
-- Deleted: 3
-- Deleted: 2
-- Deleted: 0
-- Remaining rows: OrderId 3 and 7 (both 'Shipped')
```

Each DELETE TOP (n) is its own auto-commit transaction, so locks are released and log space becomes reusable after the next log backup (FULL) or checkpoint (SIMPLE). The loop ends when a batch affects 0 rows.
हिंदी: हर batch अलग transaction है -> lock जल्दी छूटता है, log reuse हो पाता है। 0 rows पर loop रुकता है।

## [Q146. Table Variables vs Temp Tables for Performance](../../sqlserver-practice/10-performance-tuning/146-table-variables-vs-temp-tables-for-performance.md)

**Q.**

A procedure stages 200,000 pending-order rows, then joins them to other tables. With `@t` it is slow, with `#t` it is fast. Why? When is a table variable still the right choice?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Orders (
  OrderId    INT PRIMARY KEY,
  CustomerId INT NOT NULL,
  Status     VARCHAR(20) NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL
);

INSERT INTO Orders VALUES
  (1,1,'Pending',10), (2,1,'Pending',20), (3,2,'Shipped',30), (4,1,'Pending',40),
  (5,3,'Pending',50), (6,1,'Pending',60), (7,2,'Shipped',70), (8,1,'Pending',80),
  (9,4,'Pending',90), (10,1,'Pending',100);

-- ============================================
-- Temp table: statistics + optional indexes
-- ============================================
CREATE TABLE #Pending (OrderId INT PRIMARY KEY, CustomerId INT NOT NULL, Amount DECIMAL(10,2));

INSERT INTO #Pending (OrderId, CustomerId, Amount)
SELECT OrderId, CustomerId, Amount FROM Orders WHERE Status = 'Pending';

CREATE INDEX IX_Pending_Customer ON #Pending (CustomerId);   -- allowed after creation

SELECT CustomerId, COUNT(*) AS PendingCount, SUM(Amount) AS PendingTotal
FROM #Pending
GROUP BY CustomerId
ORDER BY CustomerId;

-- EXPECTED OUTPUT (result derived from equivalent query on SQLite; not executed on SQL Server):
-- CustomerId | PendingCount | PendingTotal
-- 1          | 6            | 310.00
-- 3          | 1            | 50.00
-- 4          | 1            | 90.00

DROP TABLE #Pending;

-- ============================================
-- Table variable: fine for small sets (<~100 rows), no stats, no ALTER, no rollback of data
-- ============================================
DECLARE @Pending TABLE (OrderId INT PRIMARY KEY, CustomerId INT NOT NULL, Amount DECIMAL(10,2));
INSERT INTO @Pending SELECT OrderId, CustomerId, Amount FROM Orders WHERE Status = 'Pending';
SELECT COUNT(*) AS Cnt FROM @Pending;
-- Cnt = 8 (hand-checked: 8 Pending rows in the setup)
```

With statistics the optimizer picks hash/merge joins and proper memory grants for big sets; without them it may choose nested loops that execute 200,000 times. Temp tables can also be indexed after creation and participate in parallel plans more reliably.
हिंदी: Stats नहीं तो optimizer को row count का सही अंदाज़ा नहीं -> खराब join plan।

## [Q147. Pagination Performance — OFFSET vs Keyset](../../sqlserver-practice/10-performance-tuning/147-pagination-performance-offset-vs-keyset.md)

**Q.**

`/orders?page=50000` takes seconds while page 1 is instant. Explain why, and rewrite using keyset (seek) pagination.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Orders (
  OrderId    INT PRIMARY KEY,
  CustomerId INT NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL,
  OrderDate  DATE NOT NULL
);

INSERT INTO Orders VALUES
  (1,1,10,'2024-01-01'), (2,1,20,'2024-01-02'), (3,2,30,'2024-01-03'),
  (4,1,40,'2024-01-04'), (5,3,50,'2024-01-05'), (6,1,60,'2024-01-06'),
  (7,2,70,'2024-01-07'), (8,1,80,'2024-01-08'), (9,4,90,'2024-01-09'),
  (10,1,100,'2024-01-10');

-- ============================================
-- OFFSET / FETCH (page 2, size 3): reads 6 rows, returns 3
-- ============================================
SELECT OrderId, Amount
FROM Orders
ORDER BY OrderId
OFFSET 3 ROWS FETCH NEXT 3 ROWS ONLY;

-- EXPECTED OUTPUT (derived from equivalent LIMIT/OFFSET on SQLite; not executed on SQL Server):
-- OrderId | Amount
-- 4       | 40.00
-- 5       | 50.00
-- 6       | 60.00

-- ============================================
-- KEYSET: client sends the last OrderId it saw (6) -> seek, not skip
-- ============================================
DECLARE @LastId INT = 6;

SELECT TOP (3) OrderId, Amount
FROM Orders
WHERE OrderId > @LastId
ORDER BY OrderId;

-- EXPECTED OUTPUT (SQLite equivalent; not executed on SQL Server):
-- OrderId | Amount
-- 7       | 70.00
-- 8       | 80.00
-- 9       | 90.00

-- Sorting by a non-unique column (OrderDate, tie-break by OrderId): row-value compare
-- is not supported in T-SQL, so expand it by hand:
DECLARE @LastDate DATE = '2024-01-06', @LastKey INT = 6;
SELECT TOP (3) OrderId, OrderDate
FROM Orders
WHERE OrderDate > @LastDate
   OR (OrderDate = @LastDate AND OrderId > @LastKey)
ORDER BY OrderDate, OrderId;
-- supporting index: CREATE INDEX IX_Orders_Date_Id ON Orders (OrderDate, OrderId);
```

The seek predicate on the index key jumps directly to the start position and reads only the page, so page 50,000 costs the same as page 1. OFFSET cost is O(offset + page size) on every request.
हिंदी: Keyset = index seek, cost स्थिर। OFFSET = जितना बड़ा offset उतना धीमा।

## [Q148. Wait Stats Basics](../../sqlserver-practice/10-performance-tuning/148-wait-stats-basics.md)

**Q.**

The server feels slow but CPU is only 30%. How do you use wait statistics to find what sessions are waiting for, and what do the common wait types mean?

**A.**

```sql
-- ============================================
-- Top waits since restart (not executed on SQL Server; behaviour per Microsoft docs)
-- Filter out benign background waits - the list below is a SMALL sample, not complete.
-- ============================================
SELECT TOP 10
    wait_type,
    wait_time_ms / 1000.0                       AS wait_s,
    (wait_time_ms - signal_wait_time_ms) / 1000.0 AS resource_wait_s,
    signal_wait_time_ms / 1000.0                AS signal_wait_s,   -- time waiting for CPU after resource was ready
    waiting_tasks_count,
    100.0 * wait_time_ms / SUM(wait_time_ms) OVER () AS pct
FROM sys.dm_os_wait_stats
WHERE wait_type NOT IN (N'SLEEP_TASK', N'LAZYWRITER_SLEEP', N'XE_TIMER_EVENT',
                        N'REQUEST_FOR_DEADLOCK_SEARCH', N'SQLTRACE_BUFFER_FLUSH',
                        N'BROKER_TO_FLUSH', N'CHECKPOINT_QUEUE', N'WAITFOR')
  AND wait_time_ms > 0
ORDER BY wait_time_ms DESC;

-- Live view: what is each active request waiting on right now
SELECT session_id, status, wait_type, wait_time, blocking_session_id
FROM sys.dm_exec_requests
WHERE session_id > 50;

-- Azure SQL Database: use sys.dm_db_wait_stats (database scope)
-- Reset counters only on a test box:  DBCC SQLPERF (N'sys.dm_os_wait_stats', CLEAR);

-- Commonly seen waits (meaning per Microsoft docs):
--   PAGEIOLATCH_SH / _EX   reading data pages from disk -> slow storage, missing index, low memory
--   WRITELOG               commit waiting for log flush -> log disk latency, too many tiny commits
--   LCK_M_*                blocking on locks -> long transactions, missing index, isolation level
--   CXPACKET / CXCONSUMER  parallelism (not always a problem by itself)
--   SOS_SCHEDULER_YIELD    CPU pressure
--   RESOURCE_SEMAPHORE     queries waiting for memory grant
--   ASYNC_NETWORK_IO       client slow to consume rows (app reading row by row / SELECT *)

-- EXPECTED OUTPUT: shape only; values depend on workload (nothing invented here):
--   wait_type | wait_s | resource_wait_s | signal_wait_s | waiting_tasks_count | pct
```

Waits convert "slow" into a category, so you tune the right layer instead of guessing. High signal_wait relative to total means CPU pressure; high resource wait means the resource itself.
हिंदी: Signal wait ज़्यादा = CPU की कमी। Resource wait ज़्यादा = disk/lock/memory problem।

## [Q149. tempdb Contention](../../sqlserver-practice/10-performance-tuning/149-tempdb-contention.md)

**Q.**

Under load many sessions wait with PAGELATCH_UP/EX on tempdb allocation pages. What causes it, how do you confirm it, and what are the fixes?

**A.**

```sql
-- ============================================
-- 1) Confirm: waiting tasks on tempdb pages (database_id 2)
--    (not executed on SQL Server; behaviour per Microsoft docs)
-- ============================================
SELECT session_id, wait_type, wait_duration_ms, resource_description
FROM sys.dm_os_waiting_tasks
WHERE wait_type LIKE N'PAGELATCH%'
  AND resource_description LIKE N'2:%';
-- resource_description is dbid:fileid:pageid. Page 1 = PFS, 2 = GAM, 3 = SGAM
-- (and +8088 multiples for PFS) are the classic allocation hot spots.

-- 2) Who uses tempdb space
SELECT session_id,
       user_objects_alloc_page_count,
       internal_objects_alloc_page_count
FROM sys.dm_db_session_space_usage
ORDER BY user_objects_alloc_page_count + internal_objects_alloc_page_count DESC;

-- 3) Fixes
-- a) Several equally sized tempdb data files (start: 1 per logical core up to 8, then tune)
ALTER DATABASE tempdb ADD FILE
  (NAME = N'tempdev2', FILENAME = N'T:\tempdb\tempdev2.ndf', SIZE = 8GB, FILEGROWTH = 0);
-- b) Pre-size files equally; avoid autogrow storms (SQL Server 2016+ has uniform growth by default)
-- c) SQL Server 2019+: memory-optimized tempdb metadata
ALTER SERVER CONFIGURATION SET MEMORY_OPTIMIZED TEMPDB_METADATA = ON;   -- needs restart
-- d) Reduce churn: fewer #temp create/drop per call, cached temp tables in procs

-- EXPECTED OUTPUT: shape only (not executed; nothing invented):
--   session_id | wait_type    | wait_duration_ms | resource_description
```

More equally sized files spread allocations (proportional fill), so fewer sessions fight over the same PFS/GAM/SGAM pages. Memory-optimized metadata removes latch contention on system tables used by temp object DDL.
हिंदी: ज़्यादा बराबर साइज़ की files = allocation बँट जाता है। Temp object बनाना-हटाना कम करो।

## [Q150. Partitioning for Performance](../../sqlserver-practice/10-performance-tuning/150-partitioning-for-performance.md)

**Q.**

`Orders` holds 5 years of data (hundreds of millions of rows). Monthly purges are slow and reports on the current month scan too much. Show partitioning by year, partition elimination, and sliding-window purge.

**A.**

```sql
-- ============================================
-- SETUP (partitioning is available in all editions since SQL Server 2016 SP1)
-- ============================================
CREATE PARTITION FUNCTION pfOrderYear (DATE)
  AS RANGE RIGHT FOR VALUES ('2023-01-01', '2024-01-01', '2025-01-01');
-- RANGE RIGHT: boundary value belongs to the partition on its right
-- partition 1: < 2023-01-01 | 2: 2023 | 3: 2024 | 4: >= 2025-01-01

CREATE PARTITION SCHEME psOrderYear
  AS PARTITION pfOrderYear ALL TO ([PRIMARY]);

CREATE TABLE Orders (
  OrderId    BIGINT        NOT NULL,
  CustomerId INT           NOT NULL,
  OrderDate  DATE          NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL,
  CONSTRAINT PK_Orders PRIMARY KEY CLUSTERED (OrderDate, OrderId)   -- partition key must be in the key
) ON psOrderYear (OrderDate);

INSERT INTO Orders VALUES
  (1, 1, '2022-12-31', 10), (2, 1, '2023-01-01', 20),
  (3, 2, '2023-06-15', 30), (4, 2, '2024-02-01', 40), (5, 3, '2025-03-01', 50);

-- Which partition does each row land in?
SELECT OrderId, OrderDate, $PARTITION.pfOrderYear(OrderDate) AS PartitionNo
FROM Orders
ORDER BY OrderId;

-- EXPECTED OUTPUT (hand-checked from the RANGE RIGHT boundaries; not executed on SQL Server):
-- OrderId | OrderDate  | PartitionNo
-- 1       | 2022-12-31 | 1
-- 2       | 2023-01-01 | 2     <- boundary value goes RIGHT
-- 3       | 2023-06-15 | 2
-- 4       | 2024-02-01 | 3
-- 5       | 2025-03-01 | 4

-- Partition elimination: predicate on the key lets the engine touch partition 3 only
SELECT SUM(Amount) FROM Orders
WHERE OrderDate >= '2024-01-01' AND OrderDate < '2025-01-01';

-- Sliding window purge: switch the old partition out (metadata only), then drop it
-- (target table must have identical structure, indexes and a CHECK/ON same filegroup)
ALTER TABLE Orders SWITCH PARTITION 1 TO Orders_Archive;
-- SQL Server 2016+: TRUNCATE TABLE Orders WITH (PARTITIONS (1));
```

SWITCH and partition-level TRUNCATE change metadata instead of logging every row, so purging 100M rows takes seconds. Predicates on the partition column let the optimizer skip partitions entirely.
हिंदी: Partition switch = सिर्फ़ metadata बदलना, इसलिए करोड़ों rows सेकंडों में हटते हैं।

## [Q151. Parameter Sniffing Deep-Dive](../../sqlserver-practice/10-performance-tuning/151-parameter-sniffing-deep-dive.md)

**Q.**

`GetOrdersByCustomer @CustomerId` is fast for most customers but times out after a restart. The first call was for a customer with 6 orders out of 10... (imagine 5 million for a big B2B customer). Explain sniffing and list the fixes with trade-offs.

**A.**

```sql
-- ============================================
-- SETUP (skewed data: customer 1 is "big")
-- ============================================
CREATE TABLE Orders (
  OrderId    INT PRIMARY KEY,
  CustomerId INT NOT NULL,
  Status     VARCHAR(20) NOT NULL,
  Amount     DECIMAL(10,2) NOT NULL
);
CREATE INDEX IX_Orders_Customer ON Orders (CustomerId);

INSERT INTO Orders VALUES
  (1,1,'Pending',10), (2,1,'Pending',20), (3,2,'Shipped',30), (4,1,'Pending',40),
  (5,3,'Pending',50), (6,1,'Pending',60), (7,2,'Shipped',70), (8,1,'Pending',80),
  (9,4,'Pending',90), (10,1,'Pending',100);
GO

-- Distribution (what the histogram sees)
SELECT CustomerId, COUNT(*) AS Orders
FROM Orders GROUP BY CustomerId ORDER BY CustomerId;
-- EXPECTED OUTPUT (SQLite equivalent; not executed on SQL Server):
-- CustomerId | Orders
-- 1          | 6      <- skew: "big" customer
-- 2          | 2
-- 3          | 1
-- 4          | 1
GO

CREATE PROCEDURE dbo.GetOrdersByCustomer @CustomerId INT
AS
BEGIN
    SET NOCOUNT ON;
    SELECT OrderId, Status, Amount
    FROM dbo.Orders
    WHERE CustomerId = @CustomerId;
END;
GO

EXEC dbo.GetOrdersByCustomer @CustomerId = 3;   -- plan compiled for 1 row: seek + lookup, cached
EXEC dbo.GetOrdersByCustomer @CustomerId = 1;   -- reuses that plan for the big customer (bad at scale)
GO

-- ============================================
-- FIXES (pick by situation)
-- ============================================
-- 1) OPTION (RECOMPILE): new plan every call, uses the real value. Costs CPU on hot paths.
-- 2) OPTION (OPTIMIZE FOR (@CustomerId UNKNOWN)): average-density plan, stable, mediocre for extremes.
-- 3) OPTION (OPTIMIZE FOR (@CustomerId = 1)): plan for a chosen representative value.
-- 4) Split logic: IF big customer -> proc A, else proc B (explicit plans).
-- 5) Query Store forced plan / hints (Q113); Azure SQL: automatic plan correction.
-- 6) SQL Server 2022: Parameter Sensitive Plan optimization (compat level 160) builds multiple plans automatically.
-- 7) Update statistics / fix indexes first: sniffing is often a symptom, not the disease.
CREATE PROCEDURE dbo.GetOrdersByCustomerRC @CustomerId INT
AS
BEGIN
    SET NOCOUNT ON;
    SELECT OrderId, Status, Amount
    FROM dbo.Orders
    WHERE CustomerId = @CustomerId
    OPTION (RECOMPILE);
END;
GO
```

Sniffing is a feature: compiled plans are reused to save CPU. It only hurts when parameter values have very different row counts; hints either remove the reuse (RECOMPILE) or pin a more generic plan (OPTIMIZE FOR UNKNOWN).
हिंदी: Sniffing अपने आप में बुरा नहीं, skewed data में problem बनता है। RECOMPILE / OPTIMIZE FOR से control करो।

## [Q152. N+1 Problem from the Application](../../sqlserver-practice/10-performance-tuning/152-n-plus-1-problem-from-the-application.md)

**Q.**

An Express endpoint loads 100 customers, then loops and runs one `SELECT ... WHERE CustomerId = @id` per customer (101 queries). Show the set-based fix: one JOIN, or two queries with `IN`/JSON.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE Customers (CustomerId INT PRIMARY KEY, Name NVARCHAR(100) NOT NULL);
CREATE TABLE Orders (
  OrderId INT PRIMARY KEY, CustomerId INT NOT NULL, Amount DECIMAL(10,2) NOT NULL,
  CONSTRAINT FK_Orders_Customers FOREIGN KEY (CustomerId) REFERENCES Customers(CustomerId)
);
CREATE INDEX IX_Orders_Customer ON Orders (CustomerId) INCLUDE (Amount);

INSERT INTO Customers VALUES (1,N'Aarav'), (2,N'Diya'), (3,N'Kabir');
INSERT INTO Orders VALUES (1,1,10), (2,1,20), (3,2,30), (4,3,40), (5,1,60);

-- ============================================
-- N+1 (what the loop sends: 1 + 3 queries here)
-- ============================================
SELECT CustomerId, Name FROM Customers;
SELECT OrderId, Amount FROM Orders WHERE CustomerId = 1;
SELECT OrderId, Amount FROM Orders WHERE CustomerId = 2;
SELECT OrderId, Amount FROM Orders WHERE CustomerId = 3;

-- ============================================
-- FIX 1: one JOIN (group rows in JS)
-- ============================================
SELECT c.CustomerId, c.Name, o.OrderId, o.Amount
FROM Customers c
LEFT JOIN Orders o ON o.CustomerId = c.CustomerId
ORDER BY c.CustomerId, o.OrderId;

-- EXPECTED OUTPUT (SQLite equivalent; not executed on SQL Server):
-- CustomerId | Name  | OrderId | Amount
-- 1          | Aarav | 1       | 10.00
-- 1          | Aarav | 2       | 20.00
-- 1          | Aarav | 5       | 60.00
-- 2          | Diya  | 3       | 30.00
-- 3          | Kabir | 4       | 40.00

-- FIX 2: server-side aggregation, one JSON document per customer (SQL Server 2016+)
SELECT c.CustomerId, c.Name,
       (SELECT o.OrderId, o.Amount FROM Orders o
        WHERE o.CustomerId = c.CustomerId FOR JSON PATH) AS OrdersJson
FROM Customers c;
```

```js
// Node.js mssql: one round trip instead of N+1
const result = await pool.request().query(`
  SELECT c.CustomerId, c.Name, o.OrderId, o.Amount
  FROM dbo.Customers c LEFT JOIN dbo.Orders o ON o.CustomerId = c.CustomerId`);
const byCustomer = new Map();
for (const r of result.recordset) { /* push r into byCustomer.get(r.CustomerId) */ }
```

A single round trip lets the optimizer use one hash/merge join with the FK index instead of N separate seeks plus N network latencies. For 100 customers at 2 ms latency that is ~200 ms of pure waiting removed (illustrative arithmetic, not a benchmark).
हिंदी: एक query = एक round trip। Loop में query = हर बार network latency।

## [Q153. Connection Pooling with Node.js](../../sqlserver-practice/10-performance-tuning/153-connection-pooling-with-nodejs.md)

**Q.**

Under load the API logs `Timeout: Request failed to complete` and SQL Server shows thousands of sessions. Show a correct shared-pool setup and explain pool sizing and leak patterns.

**A.**

```js
// db.js - single shared pool (module cache makes it a singleton)
const sql = require('mssql');

const config = {
  server: process.env.DB_SERVER,            // e.g. myserver.database.windows.net
  database: process.env.DB_NAME,
  user: process.env.DB_USER,
  password: process.env.DB_PASSWORD,
  options: { encrypt: true, trustServerCertificate: false },
  pool: {
    max: 20,                  // per process; default is 10
    min: 2,
    idleTimeoutMillis: 30000
  },
  connectionTimeout: 15000,   // establishing a connection
  requestTimeout: 30000       // per query
};

const poolPromise = new sql.ConnectionPool(config)
  .connect()
  .then(pool => {
    pool.on('error', err => console.error('pool error', err));
    return pool;
  });

module.exports = { sql, poolPromise };

// usage in a route
// const { sql, poolPromise } = require('./db');
// const pool = await poolPromise;
// const r = await pool.request().input('id', sql.Int, req.params.id)
//                      .query('SELECT OrderId, Amount FROM dbo.Orders WHERE CustomerId = @id');
```

```sql
-- Server side: how many sessions does each app/host hold? (not executed on SQL Server)
SELECT program_name, host_name, COUNT(*) AS sessions
FROM sys.dm_exec_sessions
WHERE is_user_process = 1
GROUP BY program_name, host_name
ORDER BY sessions DESC;
-- EXPECTED OUTPUT: shape only; values depend on your deployment (nothing invented)
-- program_name | host_name | sessions
```

Sizing rule of thumb (arithmetic, not a benchmark): 8 pods x max 20 = 160 possible connections. Check this against the tier's worker/session limits in Azure docs.

A pool amortises login cost and caps concurrency, so bursts queue in Node (visible, tunable) rather than flooding SQL Server. Requests borrow a connection, run, and return it; only `max` queries execute at once per process.
हिंदी: Pool concurrency सीमित करता है। Burst आए तो queue Node में लगती है, database पर नहीं।

## [Q154. Compression — Row and Page](../../sqlserver-practice/10-performance-tuning/154-compression-row-and-page.md)

**Q.**

A 500 GB `OrderEvents` table is I/O-bound and memory-starved. Estimate and apply ROW or PAGE compression, and explain the trade-offs.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE OrderEvents (
  EventId    BIGINT IDENTITY(1,1) PRIMARY KEY,
  OrderId    INT           NOT NULL,
  EventType  VARCHAR(30)   NOT NULL,
  Payload    NVARCHAR(500) NULL,
  CreatedAt  DATETIME2     NOT NULL DEFAULT SYSUTCDATETIME()
);

-- ============================================
-- 1) Estimate first (not executed on SQL Server; behaviour per Microsoft docs)
-- ============================================
EXEC sp_estimate_data_compression_savings
     @schema_name = 'dbo', @object_name = 'OrderEvents',
     @index_id = NULL, @partition_number = NULL, @data_compression = 'PAGE';
-- returns size_with_current_compression_setting(KB) and size_with_requested_compression_setting(KB)

-- 2) Apply (rebuild; offline unless ONLINE = ON - Enterprise/Azure; takes locks and log space)
ALTER TABLE dbo.OrderEvents REBUILD WITH (DATA_COMPRESSION = PAGE, ONLINE = ON);
ALTER INDEX ALL ON dbo.OrderEvents REBUILD WITH (DATA_COMPRESSION = ROW);

-- 3) Check current setting
SELECT OBJECT_NAME(p.object_id) AS table_name, p.index_id, p.data_compression_desc
FROM sys.partitions p
WHERE p.object_id = OBJECT_ID(N'dbo.OrderEvents');

-- EXPECTED OUTPUT (shape; not executed on SQL Server, ratios depend on your data):
-- table_name  | index_id | data_compression_desc
-- OrderEvents | 1        | PAGE
```

Fewer pages mean fewer reads and a larger effective buffer pool; the cost is CPU on read/write to compress and decompress. Low-cardinality, repetitive, read-mostly data benefits most; already-compact or random data (GUIDs, encrypted blobs) benefits little.
हिंदी: कम pages = कम IO। Repetitive read-heavy data में फ़ायदा ज़्यादा, random data में कम।

## [Q155. In-Memory OLTP Concepts](../../sqlserver-practice/10-performance-tuning/155-in-memory-oltp-concepts.md)

**Q.**

A `SessionState` table has heavy concurrent inserts/updates and suffers latch/lock contention. Explain In-Memory OLTP (memory-optimized tables), show how to create one, and say when you would NOT use it.

**A.** NOTE: not executed on SQL Server; behaviour per Microsoft docs. No equivalent engine exists here, so no result sets are shown.

```sql
-- ============================================
-- SETUP (one-time, on-prem / VM; needs a MEMORY_OPTIMIZED_DATA filegroup)
-- ============================================
ALTER DATABASE ShopDb ADD FILEGROUP ShopDb_mod CONTAINS MEMORY_OPTIMIZED_DATA;
ALTER DATABASE ShopDb ADD FILE (NAME = 'ShopDb_mod1', FILENAME = 'D:\Data\ShopDb_mod1')
  TO FILEGROUP ShopDb_mod;
GO
-- (Azure SQL Database: no filegroup step; feature is tier-dependent -> verify your tier in docs)

-- ============================================
-- MEMORY-OPTIMIZED TABLE
-- ============================================
CREATE TABLE dbo.SessionState (
  SessionId   INT IDENTITY(1,1) NOT NULL
              PRIMARY KEY NONCLUSTERED HASH WITH (BUCKET_COUNT = 1048576),
  UserId      INT           NOT NULL,
  Payload     NVARCHAR(2000) NULL,
  LastTouched DATETIME2     NOT NULL
)
WITH (MEMORY_OPTIMIZED = ON, DURABILITY = SCHEMA_AND_DATA);
GO

-- ============================================
-- NATIVELY COMPILED PROCEDURE
-- ============================================
CREATE PROCEDURE dbo.usp_TouchSession @SessionId INT
WITH NATIVE_COMPILATION, SCHEMABINDING
AS
BEGIN ATOMIC WITH (TRANSACTION ISOLATION LEVEL = SNAPSHOT, LANGUAGE = N'us_english')
  UPDATE dbo.SessionState SET LastTouched = SYSUTCDATETIME() WHERE SessionId = @SessionId;
END;
GO

-- Interpreted T-SQL can query it normally:
SELECT TOP (10) SessionId, UserId FROM dbo.SessionState ORDER BY LastTouched DESC;

-- Memory use check (DMV; columns per docs, verify on your build):
-- SELECT * FROM sys.dm_db_xtp_table_memory_stats;
```

Rows are versioned instead of locked, so writers do not block readers and there are no page latches; indexes are never logged, only data. Hash index = point lookups (BUCKET_COUNT near the expected distinct key count), range (NONCLUSTERED) index = scans/ORDER BY.
हिंदी: Locks की जगह row versions → readers/writers block नहीं होते। Hash index = equality lookup; range index = range scan। BUCKET_COUNT गलत हुआ तो chains लंबी होंगी।

## [Q156. Monitoring and Baselines](../../sqlserver-practice/10-performance-tuning/156-monitoring-and-baselines.md)

**Q.**

"The database is slow" — compared to what? Design a lightweight baseline: store periodic metric samples, then write a query that flags a current value that deviates more than 3 standard deviations from its history.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.MetricSample (
  SampleId    INT PRIMARY KEY,
  CapturedAt  DATETIME2     NOT NULL,
  MetricName  VARCHAR(50)   NOT NULL,
  MetricValue DECIMAL(18,2) NOT NULL
);

INSERT INTO dbo.MetricSample VALUES
 (1,'2026-11-01 10:00','BatchRequestsPerSec',100),(2,'2026-11-02 10:00','BatchRequestsPerSec',110),
 (3,'2026-11-03 10:00','BatchRequestsPerSec',95), (4,'2026-11-04 10:00','BatchRequestsPerSec',105),
 (5,'2026-11-05 10:00','BatchRequestsPerSec',120),(6,'2026-11-06 10:00','BatchRequestsPerSec',100),
 (7,'2026-11-07 10:00','BatchRequestsPerSec',90), (8,'2026-11-08 10:00','BatchRequestsPerSec',190),
 (9,'2026-11-01 10:00','PageLifeExpectancy',3000),(10,'2026-11-02 10:00','PageLifeExpectancy',3100),
 (11,'2026-11-03 10:00','PageLifeExpectancy',2900),(12,'2026-11-04 10:00','PageLifeExpectancy',3050),
 (13,'2026-11-05 10:00','PageLifeExpectancy',3000),(14,'2026-11-06 10:00','PageLifeExpectancy',2950),
 (15,'2026-11-07 10:00','PageLifeExpectancy',3000),(16,'2026-11-08 10:00','PageLifeExpectancy',1200);

-- ============================================
-- SOLUTION: latest value vs baseline of all earlier samples
-- ============================================
WITH latest AS (
  SELECT MetricName, MAX(CapturedAt) AS LatestAt
  FROM dbo.MetricSample GROUP BY MetricName
),
base AS (
  SELECT s.MetricName, AVG(s.MetricValue) AS AvgVal, STDEV(s.MetricValue) AS StdVal
  FROM dbo.MetricSample s
  JOIN latest l ON l.MetricName = s.MetricName AND s.CapturedAt < l.LatestAt
  GROUP BY s.MetricName
)
SELECT b.MetricName,
       CAST(b.AvgVal AS DECIMAL(10,2)) AS AvgVal,
       CAST(b.StdVal AS DECIMAL(10,2)) AS StdVal,
       c.MetricValue AS CurrentVal,
       CAST((c.MetricValue - b.AvgVal) / b.StdVal AS DECIMAL(10,2)) AS ZScore,
       CASE WHEN ABS((c.MetricValue - b.AvgVal) / b.StdVal) > 3 THEN 'ALERT' ELSE 'OK' END AS Status
FROM base b
JOIN latest l ON l.MetricName = b.MetricName
JOIN dbo.MetricSample c ON c.MetricName = l.MetricName AND c.CapturedAt = l.LatestAt
ORDER BY b.MetricName;

-- Collector sketch (counter names exist in sys.dm_os_performance_counters; verify on your instance):
-- INSERT INTO dbo.MetricSample ... SELECT ... FROM sys.dm_os_performance_counters WHERE counter_name = 'Page life expectancy';

/* EXPECTED OUTPUT (result derived from equivalent query on MySQL 9.1 with STDDEV_SAMP; not executed on SQL Server)
MetricName           AvgVal   StdVal  CurrentVal  ZScore  Status
BatchRequestsPerSec  102.86   9.94    190.00      8.77    ALERT
PageLifeExpectancy   3000.00  64.55   1200.00     -27.89  ALERT
*/
```

The CTE finds each metric's newest sample, the baseline aggregates only earlier samples (so the spike does not pollute its own average), and the z-score says how many std-devs away it is. STDEV is the sample deviation; STDEVP is population.
हिंदी: Latest को baseline से अलग रखा ताकि spike अपना ही average न बिगाड़े। Z-score = कितने std-dev दूर। STDEV = sample, STDEVP = population।
