# Indexes Q&A

## Start here for a five-year interview

**Q. How do you diagnose a slow MySQL query after a release?**

**A.** Separate database time from application and queue time. Inspect EXPLAIN and use EXPLAIN ANALYZE on an appropriate staging read. Compare access paths, estimates, actual rows, sorting and elapsed time. Check writes and latency after an index change. [MySQL EXPLAIN](https://dev.mysql.com/doc/refman/8.4/en/explain.html)

**Q. How would you index a tenant-scoped list sorted by creation time?**

**A.** For equality on tenant and status followed by a creation-time sort, test a composite index beginning with the equality fields followed by ordered fields and a stable tie-breaker. Verify using realistic selectivity and write load.

## Important scenario Q&A

**Q. A compound index helps equality filtering but not an ordered range query. What do you compare?**

**A.** Inspect the plan, predicates and index order against the requested sort. Measure reads and sort work before adding or replacing an index.

## [Q081. B-Tree Index — How Does It Work?](../../sql-practice/05-indexes/081-btree-index-how-it-works.md)

**Q.**

Explain how a B-Tree index works internally. How does MySQL InnoDB differ from PostgreSQL in index structure? When does an index help, and when is a full table scan chosen instead?

**A.**

```
// ============================================
// B-TREE STRUCTURE (conceptual)
// ============================================

Table: employees (id INT PK, name VARCHAR, salary INT, dept_id INT)
CREATE INDEX idx_salary ON employees(salary);

B-Tree for salary index:
                    [50000]                     ← root node (splits range)
                   /       \
          [30000]            [70000]            ← internal nodes
          /     \            /     \
    [20000]  [40000]   [60000]  [80000]         ← leaf nodes
       ↓        ↓        ↓        ↓
  Row ptrs   Row ptrs  Row ptrs  Row ptrs       ← points to actual row

Leaf nodes are DOUBLY LINKED:
[20000] ←→ [30000] ←→ [40000] ←→ [50000] ←→ [60000] ←→ [70000] ←→ [80000]
→ Enables RANGE SCANS efficiently!
  SELECT * WHERE salary BETWEEN 30000 AND 60000 → traverse from [30000] to [60000]

Height of tree:
  1M rows → B-Tree height ≈ 3-4 levels
  Each node holds ~100-200 keys (page size 16KB / key+pointer size)
  1 disk read per level → 3-4 disk reads to find any value
  vs Full scan: 1M rows → potentially 1M disk reads!

// ============================================
// MySQL InnoDB — CLUSTERED INDEX (Primary Key)
// ============================================

InnoDB PRIMARY KEY structure:
Leaf nodes contain:
  ┌────────────────────────────────────────────────────────┐
  │ PK value (id) │ ALL other columns (name, salary, dept) │  ← ACTUAL ROW DATA!
  └────────────────────────────────────────────────────────┘
→ This is a CLUSTERED INDEX — the row IS the index leaf!
→ Physical row order on disk ≈ primary key order
→ PRIMARY KEY lookup = reach leaf = done (no extra pointer)

InnoDB SECONDARY INDEX (idx_salary) structure:
Leaf nodes contain:
  ┌────────────────────────────────────────────────────────┐
  │ indexed column (salary) │ PRIMARY KEY value (id)       │
  └────────────────────────────────────────────────────────┘
→ Secondary index stores PK, not row pointer
→ Lookup: find salary in secondary index → get id → look up id in PRIMARY KEY tree
→ This second lookup is called "DOUBLE LOOKUP" or "KEY LOOKUP" (bookmark lookup)

// ============================================
// PostgreSQL — HEAP TABLE (All indexes non-clustered)
// ============================================

PgSQL heap table:
  - Rows stored in heap pages (no inherent order)
  - ALL indexes (including "PRIMARY KEY") are separate B-Tree files
  - Index leaf nodes store: indexed_value + heap tuple id (TID = page+offset)
  - Lookup: find value in index → TID → fetch row from heap page
  - Same cost for all index types (no "clustered" advantage)

PgSQL CLUSTER command (one-time):
  CLUSTER employees USING idx_salary;
  → Physically reorders heap to match index order
  → NOT automatic — table unsorted again after new inserts

// ============================================
// WHEN INDEX IS USED vs FULL TABLE SCAN
// ============================================

-- Optimizer uses index when:
-- 1. Selective query (few rows) — index useful if selectivity < ~5-15% of table

SELECT * FROM employees WHERE id = 5;           -- ALWAYS uses PK index
SELECT * FROM employees WHERE salary = 90000;   -- uses idx_salary (few matches)
SELECT * FROM employees WHERE salary BETWEEN 80000 AND 100000;  -- range scan

-- Optimizer SKIPS index (full scan) when:
-- 2. Low cardinality — too many matching rows (e.g., status IN ('active','inactive'))

SELECT * FROM employees WHERE dept_id = 1;
-- If dept_id=1 is 60% of rows → full scan is cheaper!
-- Optimizer estimates: 60% of rows × row size vs index overhead → full scan wins

-- 3. Function on indexed column (function prevents index use!)
SELECT * FROM employees WHERE UPPER(name) = 'ALICE';   -- ❌ no index on UPPER(name)
SELECT * FROM employees WHERE YEAR(created_at) = 2024; -- ❌ kills index!

-- ✅ Fix: rewrite to avoid function on column:
SELECT * FROM employees WHERE created_at >= '2024-01-01' AND created_at < '2025-01-01';

-- 4. Leading wildcard in LIKE:
SELECT * FROM employees WHERE name LIKE '%Alice%';  -- ❌ full scan (% at start)
SELECT * FROM employees WHERE name LIKE 'Alice%';   -- ✅ uses index (fixed prefix)

-- 5. Implicit type conversion:
SELECT * FROM employees WHERE id = '5';  -- id is INT, '5' is string → ❌ may skip index (MySQL)
-- ✅ Always match data types

-- 6. Small table (< ~1000 rows) → optimizer picks full scan anyway

// ============================================
// COMPOSITE INDEX — COLUMN ORDER MATTERS
// ============================================

CREATE INDEX idx_dept_salary ON employees(dept_id, salary);
-- This index is sorted by: dept_id FIRST, then salary within each dept

-- Uses index:
SELECT * FROM employees WHERE dept_id = 1;               -- ✅ leftmost prefix
SELECT * FROM employees WHERE dept_id = 1 AND salary > 80000; -- ✅ both columns
SELECT * FROM employees WHERE dept_id = 1 ORDER BY salary;    -- ✅ avoids sort

-- Does NOT use index:
SELECT * FROM employees WHERE salary > 80000;            -- ❌ missing leftmost (dept_id)
-- Can't skip to salary in the index without knowing dept_id!

-- RULE: Leftmost prefix rule
-- Composite index (a, b, c) → usable for queries on: a | a,b | a,b,c | a,c*
-- NOT for: b | c | b,c (missing leftmost column a)
-- *a,c is trickier — optimizer uses a part, filters c in memory
```

B-Tree keeps keys sorted at all levels — finding any value is O(log N) because the tree height is logarithmic in the number of rows. The linked leaf nodes allow efficient range scans without returning to the root. MySQL's clustered primary key means a primary key lookup reads the actual data in one tree traversal; secondary indexes require a second traversal to the clustered index.
हिंदी: B-Tree sorted tree है, हर lookup O(log N) है। MySQL PK lookup = एक tree traversal में actual data। Secondary index में PK milega फिर second lookup।

## [Q082. Clustered vs Non-Clustered Index (MySQL InnoDB)](../../sql-practice/05-indexes/082-clustered-vs-non-clustered-index-mysql-innodb.md)

**Q.**

In MySQL InnoDB, what is a clustered index and how does it differ from a secondary (non-clustered) index? Why does a lookup through a secondary index sometimes need a "double lookup", and how does that change PostgreSQL's design?

**A.**

```sql
-- ============================================
-- SETUP (run this first) - MySQL 8.0+
-- ============================================

SET SESSION cte_max_recursion_depth = 10000;   -- default 1000 is too low for 5000 rows

CREATE TABLE customers (
  customer_id BIGINT PRIMARY KEY,            -- CLUSTERED index (table is stored in this order)
  email       VARCHAR(100) NOT NULL,
  full_name   VARCHAR(100),
  city        VARCHAR(50),
  created_at  DATETIME,
  INDEX idx_email (email),                   -- secondary index: leaf = (email, customer_id)
  INDEX idx_city  (city)                     -- secondary index: leaf = (city,  customer_id)
) ENGINE=InnoDB;

INSERT INTO customers
SELECT n, CONCAT('user', n, '@example.com'), CONCAT('Customer ', n),
       ELT(1 + n % 4, 'Delhi', 'Pune', 'Mumbai', 'Jaipur'), NOW()
FROM (WITH RECURSIVE s AS (SELECT 1 AS n UNION ALL SELECT n + 1 FROM s WHERE n < 5000)
      SELECT n FROM s) x;

ANALYZE TABLE customers;

-- ============================================
-- SOLUTION: see which tree each query walks
-- ============================================

-- 1) PK lookup: one B+Tree descent, leaf already contains the whole row
EXPLAIN SELECT * FROM customers WHERE customer_id = 42;

-- 2) Secondary lookup with SELECT *: idx_email -> get customer_id -> PK tree -> row
EXPLAIN SELECT * FROM customers WHERE email = 'user42@example.com';

-- 3) Secondary lookup selecting only (email, PK): covered, never touches the PK tree
EXPLAIN SELECT customer_id, email FROM customers WHERE email = 'user42@example.com';

-- 4) PK is "free" in every secondary index, so this is covered too
EXPLAIN SELECT customer_id FROM customers WHERE city = 'Pune';

-- ============================================
-- EXPECTED OUTPUT (verified on MySQL 9.1; key columns of EXPLAIN)
-- ============================================

-- Query | type  | key       | key_len | rows | Extra
-- 1     | const | PRIMARY   | 8       | 1    | NULL
-- 2     | ref   | idx_email | 402     | 1    | NULL          <- must go back to clustered index
-- 3     | ref   | idx_email | 402     | 1    | Using index   <- covering, no PK lookup
-- 4     | ref   | idx_city  | 203     | 1250 | Using index   <- PK implicitly stored in idx_city

-- key_len 402 = 100 chars * 4 bytes (utf8mb4) + 2 length bytes.
-- Index pages (MySQL 9.1, 5000 rows; numbers will vary by version/settings):
--   PRIMARY  size 26 pages (25 leaf)   <- the whole table lives here
--   idx_email size 17 pages
--   idx_city  size 10 pages
-- Rows (n_leaf_pages) come from: SELECT index_name, stat_name, stat_value
--   FROM mysql.innodb_index_stats WHERE table_name = 'customers';
```

The clustered index IS the table, so PK lookups and PK range scans are the cheapest reads. Secondary indexes point to the row via the PK value (not a physical address), so a wide or random PK (UUID v4) bloats every secondary index and causes page splits.
हिंदी: Clustered index = table खुद; secondary index PK value से row ढूंढता है, इसलिए बड़ी या random PK सारे indexes को भारी कर देती है।

## [Q083. Composite Index - Does Column Order Matter?](../../sql-practice/05-indexes/083-composite-index-column-order.md)

**Q.**

You have an index on `(customer_id, status, order_date)`. Which of these queries can use it, how much of it, and how should you choose the column order for a new composite index?

**A.**

```sql
-- ============================================
-- SETUP (run this first) - MySQL 8.0+
-- ============================================

SET SESSION cte_max_recursion_depth = 100000;

CREATE TABLE orders (
  order_id    BIGINT PRIMARY KEY,
  customer_id INT NOT NULL,
  status      VARCHAR(20) NOT NULL,
  order_date  DATE NOT NULL,
  amount      DECIMAL(10,2),
  INDEX idx_cust_status_date (customer_id, status, order_date)
);

INSERT INTO orders
SELECT n, 1 + n % 500,
       ELT(1 + n % 3, 'pending', 'shipped', 'delivered'),
       DATE_ADD('2024-01-01', INTERVAL n % 365 DAY), n % 1000
FROM (WITH RECURSIVE s AS (SELECT 1 AS n UNION ALL SELECT n + 1 FROM s WHERE n < 20000)
      SELECT n FROM s) x;

ANALYZE TABLE orders;

-- PostgreSQL setup instead: same table, then
--   INSERT INTO orders SELECT n, 1+n%500, (ARRAY['pending','shipped','delivered'])[1+n%3],
--          DATE '2024-01-01' + (n % 365), n % 1000 FROM generate_series(1,20000) n;
--   CREATE INDEX idx_cust_status_date ON orders (customer_id, status, order_date);  ANALYZE orders;

-- ============================================
-- SOLUTION: try each predicate with EXPLAIN
-- ============================================

-- Q1: all three columns (equality, equality, range)         -> full index used
EXPLAIN SELECT * FROM orders WHERE customer_id = 42 AND status = 'shipped' AND order_date >= '2024-06-01';
-- Q2: leftmost column only                                  -> prefix used
EXPLAIN SELECT * FROM orders WHERE customer_id = 42;
-- Q3: skips the middle column                               -> only customer_id narrows the seek
EXPLAIN SELECT * FROM orders WHERE customer_id = 42 AND order_date >= '2024-06-01';
-- Q4: leftmost column missing                               -> index not usable
EXPLAIN SELECT * FROM orders WHERE status = 'shipped' AND order_date >= '2024-06-01';
-- Q5: only the last column                                  -> index not usable
EXPLAIN SELECT * FROM orders WHERE order_date >= '2024-06-01';
-- Q6: range on status, equality after it                    -> order_date can't narrow the seek
EXPLAIN SELECT * FROM orders WHERE customer_id = 42 AND status > 'a' AND order_date = '2024-06-01';
-- Q7/Q8: ORDER BY satisfied by index order (no filesort)
EXPLAIN SELECT * FROM orders WHERE customer_id = 42 ORDER BY status, order_date;
EXPLAIN SELECT * FROM orders WHERE customer_id = 42 AND status = 'shipped' ORDER BY order_date;

-- ============================================
-- EXPECTED OUTPUT (verified on MySQL 9.1, 20,000 rows; rows are estimates)
-- ============================================

-- Q  | type  | key                  | key_len | rows  | Extra
-- Q1 | range | idx_cust_status_date | 89      | 9     | Using index condition
-- Q2 | ref   | idx_cust_status_date | 4       | 40    | NULL
-- Q3 | ref   | idx_cust_status_date | 4       | 40    | Using index condition  (key_len 4 = only customer_id seeks)
-- Q4 | ALL   | NULL                 | NULL    | 20160 | Using where
-- Q5 | ALL   | NULL                 | NULL    | 20160 | Using where
-- Q6 | range | idx_cust_status_date | 86      | 40    | Using index condition  (order_date only filtered)
-- Q7 | ref   | idx_cust_status_date | 4       | 40    | NULL                   (no "Using filesort")
-- Q8 | ref   | idx_cust_status_date | 86      | 13    | NULL                   (no "Using filesort")

-- PostgreSQL (PGlite) for Q1, Q4, Q3:
--   Q1: Bitmap Index Scan on idx_cust_status_date, Index Cond: all 3 predicates
--   Q4: Seq Scan on orders (Filter: order_date..., status...)   <- leading column missing
--   Q3: Bitmap Index Scan, Index Cond: (customer_id = 42) AND (order_date >= ...)
--       (PgSQL can evaluate non-prefix columns inside the index, but it still has to scan the
--        whole customer_id=42 range of the index - cheaper than heap but not a tight seek)
```

Entries are ordered by (customer_id, status, order_date); without a fixed customer_id the matching status/date entries are scattered across the whole tree, so there is no contiguous range to seek. After the first range predicate the later columns are only filters, not seek keys.
हिंदी: Index (customer_id, status, order_date) के क्रम में sorted है; पहला column न हो तो matching entries पूरे tree में बिखरे होते हैं।

## [Q084. Covering Index — What It Is and How to Use It](../../sql-practice/05-indexes/084-covering-index.md)

**Q.**

What is a covering index? How does it differ from a regular index? Show before/after EXPLAIN output and when to add vs avoid one.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE orders (
  id         BIGINT PRIMARY KEY AUTO_INCREMENT,
  user_id    INT NOT NULL,
  status     VARCHAR(20) NOT NULL,
  amount     DECIMAL(10,2),
  created_at DATETIME NOT NULL
);

-- Insert sample data (imagine 1M rows)

-- ============================================
-- PROBLEM: REGULAR INDEX (still touches table)
-- ============================================

-- Regular index on user_id only:
CREATE INDEX idx_user ON orders(user_id);

-- Query: how much did user 42 spend?
SELECT user_id, status, SUM(amount)
FROM orders
WHERE user_id = 42
GROUP BY user_id, status;

-- EXPLAIN output (MySQL):
-- type: ref | key: idx_user | rows: 250 | Extra: Using index condition
-- "Using index condition" means: index used for WHERE, but must fetch rows for status + amount
-- Each of 250 matching rows requires a lookup back to the clustered index (double lookup!)

-- EXPLAIN ANALYZE (PgSQL):
-- Index Scan using idx_user on orders (rows=250)
-- → "Index Scan" (not "Index Only Scan") = table heap must be consulted

-- ============================================
-- SOLUTION: COVERING INDEX
-- ============================================

-- Drop the narrow index, create a covering one:
DROP INDEX idx_user ON orders;

-- MySQL: include all columns needed by the query
CREATE INDEX idx_user_covering ON orders(user_id, status, amount);
--  ↑ user_id: WHERE filter (leftmost)
--  ↑ status:  needed in SELECT + GROUP BY
--  ↑ amount:  needed in SUM(amount)

-- PgSQL: same composite index, OR use INCLUDE (PG11+):
CREATE INDEX idx_user_covering ON orders(user_id, status) INCLUDE (amount);
--  INCLUDE adds amount to leaf nodes without making it a sort key
--  Useful when amount is only in SELECT but not in WHERE/ORDER BY

-- Now EXPLAIN (MySQL):
-- type: ref | key: idx_user_covering | rows: 250 | Extra: Using index ← !!!
-- "Using index" = query answered ENTIRELY from index — no table access!

-- PgSQL:
-- Index Only Scan using idx_user_covering on orders (rows=250)
-- Heap Fetches: 0  ← no table access needed!

-- Why faster?
-- Without covering index: 250 index lookups + 250 heap/clustered-index lookups = 500 I/O
-- With covering index:    250 index lookups only = 250 I/O
-- At scale (1M rows, 1000 users each): 50% fewer I/O operations!

-- ============================================
-- MYSQL InnoDB: AUTOMATIC SECONDARY INDEX COVERAGE
-- ============================================

-- InnoDB secondary indexes already include the primary key automatically:
CREATE INDEX idx_status ON orders(status);
-- Leaf node: [status | id]  ← id included automatically!

-- Query using both status AND id:
SELECT id FROM orders WHERE status = 'pending' ORDER BY id;
-- EXPLAIN Extra: "Using index" ← covering! (status + id both in index leaf)

-- Query using status + any other column (not PK):
SELECT id, amount FROM orders WHERE status = 'pending';
-- EXPLAIN Extra: "Using index condition" ← NOT covering (amount not in index)
-- Must fetch row from clustered index for amount

-- ============================================
-- PgSQL: INCLUDE CLAUSE (PG11+)
-- ============================================

-- INCLUDE adds columns to leaf nodes only (not to internal B-tree nodes):
-- Benefits: smaller index (fewer levels), columns not usable for filtering/sorting
-- but available for SELECT without heap access

CREATE INDEX idx_user_status ON orders(user_id, status) INCLUDE (amount, created_at);

-- Queries that benefit:
SELECT user_id, status, amount, created_at FROM orders WHERE user_id = 42;
-- → Index Only Scan (all 4 columns in leaf!) 

-- Queries that don't use INCLUDE for filtering:
SELECT * FROM orders WHERE amount > 100 AND user_id = 42;
-- amount is in INCLUDE but NOT in the indexed key → can't filter on it via index
-- Use WHERE user_id = 42 (index key) → THEN filter amount from INCLUDE

-- ============================================
-- WHEN TO ADD A COVERING INDEX
-- ============================================

/*
Good candidates:
  ✅ High-frequency read queries (reports, dashboards, APIs)
  ✅ Query selects a small, fixed set of columns
  ✅ WHERE + SELECT columns together are < 5-10 columns
  ✅ Table is large and full scans are costly
  ✅ The query runs thousands of times per minute

When NOT to add:
  ❌ Write-heavy tables (every INSERT/UPDATE/DELETE maintains the covering index)
  ❌ Query selects SELECT * (can't cover all columns)
  ❌ Table is small (< 10K rows) — full scan is fine
  ❌ Columns are large (TEXT, BLOB) — huge index size, worse cache efficiency
  ❌ Columns in SELECT change frequently — maintenance overhead
*/

-- ============================================
-- IDENTIFY QUERIES NEEDING COVERING INDEX
-- ============================================

-- MySQL: Find queries with "Using index condition" or "Using filesort":
EXPLAIN SELECT user_id, status, SUM(amount)
FROM orders
WHERE user_id = 42
GROUP BY status;
-- If Extra: "Using index condition; Using temporary; Using filesort" → needs covering index!

-- PgSQL: Find "Heap Fetches > 0" in Index Only Scan:
EXPLAIN (ANALYZE, BUFFERS) SELECT user_id, status, SUM(amount)
FROM orders WHERE user_id = 42 GROUP BY status;
-- "Heap Fetches: 5000" → not fully covered → add missing columns to index

-- Check index usage (PgSQL):
SELECT indexrelname, idx_scan, idx_tup_read, idx_tup_fetch
FROM pg_stat_user_indexes
WHERE relname = 'orders'
ORDER BY idx_scan DESC;
-- idx_tup_fetch >> 0: fetching rows beyond index (not covering)
-- idx_tup_fetch = 0: pure index-only access (fully covering)
```

A covering index stores all needed column values in the index's leaf nodes — when MySQL or PgSQL finds a matching key, it has all the data needed for SELECT and GROUP BY right there in the index page, with no need to jump to the actual table. This eliminates the "double lookup" in InnoDB (secondary index → clustered index) and the heap fetch in PgSQL. The trade-off is larger index size and slower writes.
हिंदी: Covering index leaf nodes में सभी required columns होते हैं। Table access नहीं = double lookup नहीं। Trade-off: बड़ा index, slower writes।

## [Q085. Index on NULL Values - Does It Work?](../../sql-practice/05-indexes/085-index-on-null-values.md)

**Q.**

Are NULL values stored in an index? Can `WHERE col IS NULL` / `IS NOT NULL` use an index in MySQL and PostgreSQL? How do UNIQUE indexes treat multiple NULLs, and when is a plain index on a mostly-NULL column a waste?

**A.**

```sql
-- ============================================
-- SETUP (run this first) - MySQL 8.0+
-- ============================================

SET SESSION cte_max_recursion_depth = 100000;

CREATE TABLE users (
  user_id    BIGINT PRIMARY KEY,
  email      VARCHAR(100) NOT NULL,
  phone      VARCHAR(20)  NULL,           -- only 1% of users have a phone
  deleted_at DATETIME     NULL,           -- soft delete: 2% deleted, 98% NULL
  INDEX idx_deleted_at (deleted_at),
  UNIQUE KEY uq_phone (phone)             -- UNIQUE still permits many NULLs
);

INSERT INTO users
SELECT n, CONCAT('u', n, '@x.com'),
       IF(n % 100 = 0, CONCAT('9', LPAD(n, 9, '0')), NULL),
       IF(n % 50  = 0, NOW(), NULL)
FROM (WITH RECURSIVE s AS (SELECT 1 AS n UNION ALL SELECT n + 1 FROM s WHERE n < 20000)
      SELECT n FROM s) x;
ANALYZE TABLE users;

-- PostgreSQL setup instead:
--   CREATE TABLE users (user_id BIGINT PRIMARY KEY, email VARCHAR(100) NOT NULL,
--                       phone VARCHAR(20), deleted_at TIMESTAMP);
--   INSERT INTO users SELECT n, 'u'||n||'@x.com',
--          CASE WHEN n%100=0 THEN '9'||lpad(n::text,9,'0') END,
--          CASE WHEN n%50=0  THEN now() END FROM generate_series(1,20000) n;
--   CREATE UNIQUE INDEX uq_phone ON users(phone);
--   CREATE INDEX idx_deleted_partial ON users(user_id) WHERE deleted_at IS NOT NULL;  -- partial (Q090)

-- ============================================
-- SOLUTION
-- ============================================

SELECT COUNT(*) AS total, COUNT(phone) AS with_phone FROM users;   -- COUNT(col) skips NULLs

EXPLAIN SELECT * FROM users WHERE phone IS NULL;                    -- A
EXPLAIN SELECT * FROM users WHERE phone IS NOT NULL;                -- B
EXPLAIN SELECT * FROM users WHERE phone = '9000000100';             -- C
EXPLAIN SELECT * FROM users WHERE deleted_at IS NOT NULL;           -- D
EXPLAIN SELECT * FROM users WHERE phone = '9000000100' OR phone IS NULL;  -- E

-- UNIQUE with NULLs, and the three-valued logic traps
INSERT INTO users (user_id, email, phone) VALUES (30001,'a@x.com',NULL), (30002,'b@x.com',NULL);  -- OK
SELECT COUNT(*) FROM users WHERE phone = NULL;                      -- F: always 0
SELECT COUNT(*) FROM users WHERE phone <> '9000000100';             -- G: NULL rows excluded

-- ============================================
-- EXPECTED OUTPUT (verified on MySQL 9.1, 20,000 rows; rows = optimizer estimate)
-- ============================================

-- total | with_phone
-- 20000 | 200
--
-- Q | type        | key            | rows  | note
-- A | ref         | uq_phone       | 10199 | IS NULL uses the index (estimate is rough; ~19,800 real)
-- B | range       | uq_phone       | 200   | index range over non-NULL entries
-- C | const       | uq_phone       | 1     |
-- D | range       | idx_deleted_at | 400   |
-- E | ref_or_null | uq_phone       | 10200 | MySQL's special access type for "= x OR IS NULL"
--
-- F -> 0   (col = NULL is never true)        G -> 199 (the 2 new NULL rows and all old NULLs are excluded)
-- Inserting two NULL phones into the UNIQUE column succeeded.

-- PostgreSQL 18 (PGlite) results, same data:
--   phone IS NULL      -> Seq Scan (rows=19800: matches 99% of the table, index not worth it)
--   phone IS NOT NULL  -> Index Scan using uq_phone, Index Cond: (phone IS NOT NULL)
--   deleted_at IS NOT NULL (partial index) -> Index Scan / Index Only Scan using idx_deleted_partial
-- With RARE NULLs (1 in 1000 rows, PgSQL and MySQL both): WHERE manager_id IS NULL
--   -> Index Scan using idx_mgr, Index Cond: (manager_id IS NULL), rows=20
```

NULLs are ordinary index entries (sorted first or last), so IS NULL is a normal range lookup; whether it is used depends only on selectivity, exactly like any other value. UNIQUE treats NULLs as distinct values, so any number of NULLs can coexist.
हिंदी: NULL भी index entry है, इसलिए IS NULL index चला सकता है; use होगा या नहीं ये selectivity पर निर्भर है।

## [Q086. Reading EXPLAIN — MySQL vs PostgreSQL EXPLAIN ANALYZE](../../sql-practice/05-indexes/086-explain-output.md)

**Q.**

How do you read EXPLAIN output in MySQL and EXPLAIN ANALYZE in PostgreSQL? What are the critical columns and values to watch for? Show a slow query diagnosis and fix.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE orders (
  id         BIGINT PRIMARY KEY AUTO_INCREMENT,
  user_id    INT NOT NULL,
  status     VARCHAR(20),
  amount     DECIMAL(10,2),
  created_at DATETIME NOT NULL
);

CREATE INDEX idx_user ON orders(user_id);
-- Insert 1M sample rows (imagine)

-- ============================================
-- MYSQL EXPLAIN — KEY COLUMNS
-- ============================================

EXPLAIN SELECT o.id, o.amount, o.status
FROM orders o
WHERE o.user_id = 42
  AND o.status = 'pending'
ORDER BY o.created_at DESC
LIMIT 10;

-- Sample output:
-- +----+-------------+-------+------+----------+----------+---------+------+------+-----------------------------+
-- | id | select_type | table | type | key      | key_len  | ref     | rows | filt | Extra                       |
-- +----+-------------+-------+------+----------+----------+---------+------+------+-----------------------------+
-- |  1 | SIMPLE      | o     | ref  | idx_user | 4        | const   | 5000 |  10  | Using index condition; ...  |
-- +----+-------------+-------+------+----------+----------+---------+------+------+-----------------------------+

-- ============================================
-- MYSQL EXPLAIN COLUMN BREAKDOWN
-- ============================================

/*
Column: type (ACCESS METHOD — most important!)
───────────────────────────────────────────────
Best → Worst:
  const     → PK or unique index equality (fastest, returns 1 row max)
  eq_ref    → unique index join (one row per outer row — great for JOINs)
  ref       → non-unique index equality (WHERE indexed_col = value)
  range     → index range scan (WHERE id BETWEEN 1 AND 100)
  index     → full index scan (reads entire index — better than ALL)
  ALL       → full table scan (WORST — reads every row in the table)

  ALL on a 1M row table = read 1,000,000 rows every time the query runs!
  ref/range on same table = read ~100-1000 rows via index

Column: key
───────────
  Shows which index was chosen.
  NULL = no index used → query is doing a full table scan!
  "idx_user" = the idx_user index was used.
  Check: is this the best index, or did optimizer pick wrong?

Column: rows
────────────
  Estimated rows MySQL will examine. Lower = better.
  5000 rows examined to return 10 = inefficient.
  10 rows examined to return 10 = perfect.
  Estimate based on statistics — can be wrong! Use ANALYZE TABLE to update stats.

Column: filtered
────────────────
  % of rows that will pass the WHERE condition AFTER index lookup.
  10% filtered = 5000 rows examined × 10% = 500 rows actually returned.
  100% = all rows pass filter (no extra filtering after index).
  Low filtered % = expensive post-index filtering.

Column: Extra (CRITICAL FLAGS)
──────────────────────────────
  "Using index"          → COVERING INDEX! No table access needed. 🟢 BEST
  "Using index condition"→ Index used for WHERE but table access still needed. 🟡 OK
  "Using where"          → WHERE applied after index/scan (post-filter). 🟡 OK
  "Using filesort"       → ORDER BY can't use index — sorts in memory/disk. 🔴 BAD on large sets
  "Using temporary"      → Temp table created for GROUP BY/ORDER BY. 🔴 BAD
  "Using join buffer"    → JOIN without index on joining column. 🔴 BAD

  The worst combination: "Using temporary; Using filesort" on a large table!
*/

-- ============================================
-- MYSQL EXPLAIN FORMAT=JSON (more detail)
-- ============================================

EXPLAIN FORMAT=JSON SELECT * FROM orders WHERE user_id = 42\G
-- Shows:
-- "cost_info": {"query_cost": "502.50"}
-- "rows_examined_per_scan": 5000
-- "access_type": "ref"
-- "used_key_parts": ["user_id"]
-- "filtered": "10.00"

-- ============================================
-- POSTGRESQL EXPLAIN ANALYZE
-- ============================================

EXPLAIN (ANALYZE, BUFFERS, FORMAT TEXT)
SELECT id, amount, status
FROM orders
WHERE user_id = 42
  AND status = 'pending'
ORDER BY created_at DESC
LIMIT 10;

-- Sample output:
-- Limit  (cost=44.72..44.74 rows=10 width=36) (actual time=8.432..8.441 rows=10 loops=1)
--   ->  Sort  (cost=44.72..44.77 rows=20 width=36) (actual time=8.430..8.434 rows=10 loops=1)
--         Sort Key: created_at DESC
--         Sort Method: top-N heapsort  Memory: 26kB
--         ->  Index Scan using idx_user on orders  (cost=0.43..44.30 rows=20 width=36)
--                                                  (actual time=0.061..8.380 rows=200 loops=1)
--               Index Cond: (user_id = 42)
--               Filter: ((status)::text = 'pending'::text)
--               Rows Removed by Filter: 4800
-- Planning Time: 0.3 ms
-- Execution Time: 8.5 ms
-- Buffers: shared hit=215 read=38

-- ============================================
-- POSTGRESQL EXPLAIN COLUMN BREAKDOWN
-- ============================================

/*
Format: NodeType (cost=start..total rows=est width=bytes)
                  (actual time=start..end rows=actual loops=N)

cost=0.43..44.30
  start cost (0.43): cost before first row output (startup)
  total cost (44.30): cost to return ALL rows from this node
  Units: abstract cost units (not milliseconds!)
  Lower total cost = optimizer prefers this plan

rows=20 vs actual rows=200
  rows=20: optimizer ESTIMATED 20 rows
  actual rows=200: query ACTUALLY returned 200 rows
  BIG MISMATCH → statistics are stale → run ANALYZE orders;

actual time=0.061..8.380
  0.061ms: time to return first row
  8.380ms: total time for this node

loops=1
  Node executed 1 time. In nested loop joins: inner node shows loops=N
  actual time is PER LOOP. Total = time × loops.

Node types to watch:
  "Seq Scan"         → Full table scan → add index 🔴
  "Index Scan"       → Using index but still fetches heap rows 🟡
  "Index Only Scan"  → Covering index! No heap access 🟢 BEST
  "Bitmap Heap Scan" → Multiple index ranges combined → can be good 🟡
  "Hash Join"        → Hash-based join (good for large tables)
  "Nested Loop"      → Row-by-row join (good for small result sets)
  "Sort"             → Explicit sort (look for "Sort Method: external merge" = disk sort!) 🔴

Buffers (with BUFFERS option):
  shared hit=215  → pages served from shared_buffers (memory) ← good
  shared read=38  → pages read from disk ← each disk read is slow!
  High shared read → table not in cache → may need work_mem or vacuum

Rows Removed by Filter: 4800
  ← 4800 rows fetched from index but filtered out by `status = 'pending'`
  ← Need index on (user_id, status) to push filter into index!
*/

-- ============================================
-- DIAGNOSIS AND FIX WORKFLOW
-- ============================================

-- STEP 1: Find the slow query
-- MySQL: slow_query_log = ON, long_query_time = 1
-- PgSQL: log_min_duration_statement = 1000  (log queries > 1 second)
-- Both: pg_stat_statements / performance_schema

-- STEP 2: Run EXPLAIN ANALYZE and identify bottleneck
EXPLAIN ANALYZE SELECT id, amount, status
FROM orders WHERE user_id = 42 AND status = 'pending' ORDER BY created_at DESC LIMIT 10;

-- Signs of problem in PgSQL:
-- "Rows Removed by Filter: 4800"  → filter not in index, add to composite index
-- "Sort Method: external merge"   → sort spilling to disk, increase work_mem or add index
-- "Seq Scan on large table"       → missing index entirely
-- "actual rows >> estimated rows" → stale statistics, run ANALYZE table

-- STEP 3: Apply fix

-- Problem: filter on status applied AFTER index lookup (4800 rows wasted)
-- Fix: composite index pushing status into the index:
CREATE INDEX idx_user_status ON orders(user_id, status);

-- After fix:
-- Index Scan using idx_user_status on orders
--   Index Cond: (user_id = 42 AND status = 'pending')
--   Rows Removed by Filter: 0  ← status filter now IN the index!
-- Execution Time: 0.3ms (down from 8.5ms!)

-- Problem: ORDER BY created_at causing sort node
-- Fix: add created_at to index:
DROP INDEX idx_user_status;
CREATE INDEX idx_user_status_created ON orders(user_id, status, created_at DESC);
-- Now ORDER BY created_at DESC already in index → no Sort node!

-- STEP 4: Update statistics if estimates are off
-- MySQL:
ANALYZE TABLE orders;  -- updates index statistics
-- PgSQL:
ANALYZE orders;  -- or runs automatically via autovacuum

-- ============================================
-- MYSQL EXPLAIN FORMAT TIPS
-- ============================================

-- Visual tree format (MySQL 8.0+):
EXPLAIN FORMAT=TREE SELECT * FROM orders WHERE user_id = 42\G
-- More readable, shows actual execution tree

-- See actual execution (MySQL 8.0.18+):
EXPLAIN ANALYZE SELECT * FROM orders WHERE user_id = 42;
-- MySQL added EXPLAIN ANALYZE in 8.0.18!
-- Same as PgSQL — shows actual rows and timing

-- Check all running queries' plans (PgSQL):
SELECT pid, query, state FROM pg_stat_activity WHERE state = 'active';
-- Get plan of running query:
SELECT * FROM pg_stat_plans;  -- requires extension
```

EXPLAIN shows the optimizer's cost-based execution plan before running — use it to check if an index is used and how many rows are estimated. EXPLAIN ANALYZE runs the query and reveals actual rows vs estimates, showing stale statistics or wrong index choices. The most actionable signals are: `type=ALL` (MySQL) / `Seq Scan` (PgSQL) on large tables, `Using filesort`, and large "Rows Removed by Filter" counts.
हिंदी: EXPLAIN plan दिखाता है (estimate), EXPLAIN ANALYZE actual execution दिखाता है। type=ALL और Rows Removed by Filter देखो — यही bottlenecks हैं।

## [Q087. EXPLAIN ANALYZE (PgSQL) vs EXPLAIN (MySQL)](../../sql-practice/05-indexes/087-explain-analyze-pgsql-vs-explain-mysql.md)

**Q.**

What is the difference between plain `EXPLAIN` and `EXPLAIN ANALYZE`? Compare how PostgreSQL and MySQL expose estimated vs actual rows, timing and I/O, and what the danger of `EXPLAIN ANALYZE` is.

**A.**

```sql
-- ============================================
-- SETUP (run this first) - MySQL 8.0.18+
-- ============================================

SET SESSION cte_max_recursion_depth = 100000;

CREATE TABLE orders (
  order_id    BIGINT PRIMARY KEY,
  customer_id INT NOT NULL,
  status      VARCHAR(20) NOT NULL,
  amount      DECIMAL(10,2),
  INDEX idx_customer (customer_id)
);

INSERT INTO orders
SELECT n, 1 + n % 500, ELT(1 + n % 3, 'pending', 'shipped', 'delivered'), n % 1000
FROM (WITH RECURSIVE s AS (SELECT 1 AS n UNION ALL SELECT n + 1 FROM s WHERE n < 20000)
      SELECT n FROM s) x;
ANALYZE TABLE orders;

-- PostgreSQL setup instead:
--   CREATE TABLE orders (order_id BIGINT PRIMARY KEY, customer_id INT NOT NULL, status VARCHAR(20) NOT NULL, amount NUMERIC(10,2));
--   INSERT INTO orders SELECT n, 1+n%500, (ARRAY['pending','shipped','delivered'])[1+n%3], n%1000 FROM generate_series(1,20000) n;
--   CREATE INDEX idx_customer ON orders(customer_id);  ANALYZE orders;

-- ============================================
-- SOLUTION - MySQL
-- ============================================

EXPLAIN SELECT * FROM orders WHERE customer_id = 42 AND status = 'shipped';           -- tabular, estimates
EXPLAIN FORMAT=TREE SELECT * FROM orders WHERE customer_id = 42 AND status = 'shipped';  -- tree, estimates
EXPLAIN ANALYZE SELECT * FROM orders WHERE customer_id = 42 AND status = 'shipped';   -- executes + actuals
EXPLAIN FORMAT=JSON SELECT * FROM orders WHERE customer_id = 42 AND status = 'shipped';  -- costs in JSON

-- ============================================
-- SOLUTION - PostgreSQL
-- ============================================

EXPLAIN SELECT * FROM orders WHERE customer_id = 42 AND status = 'shipped';
EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM orders WHERE customer_id = 42 AND status = 'shipped';

-- ============================================
-- EXPECTED OUTPUT (verified: MySQL 9.1, PostgreSQL 18 via PGlite; timings vary per run)
-- ============================================

-- MySQL EXPLAIN (tabular):
-- id | select_type | table  | type | possible_keys | key          | key_len | ref   | rows | filtered | Extra
-- 1  | SIMPLE      | orders | ref  | idx_customer  | idx_customer | 4       | const | 40   | 10.00    | Using where
--
-- MySQL EXPLAIN ANALYZE:
-- -> Filter: (orders.`status` = 'shipped')  (cost=10.4 rows=4) (actual time=0.0573..0.062 rows=13 loops=1)
--     -> Index lookup on orders using idx_customer (customer_id = 42)  (cost=10.4 rows=40) (actual time=0.0549..0.0578 rows=40 loops=1)
--    Estimated 4 rows after the filter, actually 13 (MySQL assumes filtered=10%); index scan returned 40 as estimated.
--
-- PostgreSQL EXPLAIN (ANALYZE, BUFFERS):
-- Bitmap Heap Scan on orders (cost=4.59..95.93 rows=13 width=24) (actual time=0.063..0.097 rows=13.00 loops=1)
--   Recheck Cond: (customer_id = 42)
--   Filter: ((status)::text = 'shipped'::text)
--   Rows Removed by Filter: 27
--   Heap Blocks: exact=40
--   Buffers: shared hit=40 read=2
--   -> Bitmap Index Scan on idx_customer (cost=0.00..4.59 rows=40 width=0) (actual time=0.043..0.043 rows=40.00 loops=1)
--        Index Cond: (customer_id = 42)
-- Planning Time: 0.048 ms
-- Execution Time: 0.229 ms
-- (PG 18 prints rows=13.00 with decimals and an "Index Searches" line; older versions print rows=13)
```

Comparing `rows=` estimate to `actual rows` exposes stale statistics or skewed data (the usual root cause of a bad plan). PostgreSQL's BUFFERS adds shared hit/read pages (cache vs disk); MySQL's ANALYZE shows per-node actual time and loops but no buffer counts.
हिंदी: Estimated rows और actual rows की तुलना से bad statistics पकड़ में आती हैं; PgSQL BUFFERS से disk/cache reads भी दिखते हैं।

## [Q088. When Does MySQL NOT Use an Index?](../../sql-practice/05-indexes/088-when-does-mysql-not-use-an-index.md)

**Q.**

You created an index but EXPLAIN shows `type: ALL` (full table scan). List the classic reasons MySQL ignores an index and show how to rewrite each query so the index IS used.

**A.**

```sql
-- ============================================
-- SETUP (run this first) - MySQL 8.0+
-- ============================================

SET SESSION cte_max_recursion_depth = 100000;

CREATE TABLE users (
  user_id    BIGINT PRIMARY KEY,
  email      VARCHAR(100) NOT NULL,
  phone      VARCHAR(15)  NOT NULL,           -- stored as STRING
  status     VARCHAR(10)  NOT NULL,
  created_at DATETIME     NOT NULL,
  country    VARCHAR(2)   NOT NULL,
  bio        VARCHAR(50),                      -- NOT indexed
  INDEX idx_email (email), INDEX idx_phone (phone), INDEX idx_created (created_at),
  INDEX idx_status (status), INDEX idx_country (country)
);

INSERT INTO users
SELECT n, CONCAT('user', n, '@example.com'), CONCAT('9', LPAD(n, 9, '0')),
       IF(n % 20 = 0, 'inactive', 'active'), DATE_ADD('2023-01-01', INTERVAL n MINUTE),
       ELT(1 + n % 3, 'IN', 'US', 'UK'), NULL
FROM (WITH RECURSIVE s AS (SELECT 1 AS n UNION ALL SELECT n + 1 FROM s WHERE n < 20000)
      SELECT n FROM s) x;
ANALYZE TABLE users;

-- ============================================
-- SOLUTION: bad query  ->  fixed query
-- ============================================

-- 1) Function on the column
EXPLAIN SELECT * FROM users WHERE UPPER(email) = 'USER42@EXAMPLE.COM';          -- BAD  (ALL)
EXPLAIN SELECT * FROM users WHERE DATE(created_at) = '2023-01-05';               -- BAD  (ALL)
EXPLAIN SELECT * FROM users WHERE created_at >= '2023-01-05' AND created_at < '2023-01-06';  -- GOOD (range)
-- (email is case-insensitive under the default collation, so plain  email = '...'  already matches)

-- 2) Leading wildcard
EXPLAIN SELECT * FROM users WHERE email LIKE '%42@example.com';                  -- BAD  (ALL)
EXPLAIN SELECT * FROM users WHERE email LIKE 'user42%';                          -- GOOD (range)

-- 3) Implicit type conversion (string column compared with a NUMBER)
EXPLAIN SELECT * FROM users WHERE phone = 9000000042;                            -- BAD  (ALL)
EXPLAIN SELECT * FROM users WHERE phone = '9000000042';                          -- GOOD (ref)

-- 4) Arithmetic on the column
EXPLAIN SELECT * FROM users WHERE user_id + 1 = 43;                              -- BAD  (ALL)
EXPLAIN SELECT * FROM users WHERE user_id = 42;                                  -- GOOD

-- 5) OR with an un-indexed column vs OR with indexed columns
EXPLAIN SELECT * FROM users WHERE email = 'user42@example.com' OR bio = 'x';     -- BAD  (ALL)
EXPLAIN SELECT * FROM users WHERE email = 'user42@example.com' OR phone = '9000000043';  -- index_merge

-- 6) Low selectivity (optimizer chooses scan on purpose)
EXPLAIN SELECT * FROM users WHERE status <> 'inactive';                          -- ALL: matches 95%

-- ============================================
-- EXPECTED OUTPUT (verified on MySQL 9.1, 20,000 rows; "rows" are estimates)
-- ============================================

-- Query                                   | type        | key                  | rows
-- UPPER(email) = ...                      | ALL         | NULL                 | 20160
-- DATE(created_at) = ...                  | ALL         | NULL                 | 20160
-- created_at >= .. AND < ..               | range       | idx_created          | 1440
-- email LIKE '%42@example.com'            | ALL         | NULL                 | 20160
-- email LIKE 'user42%'                    | range       | idx_email            | 111
-- phone = 9000000042  (number)            | ALL         | NULL                 | 20160
-- phone = '9000000042' (string)           | ref         | idx_phone            | 1
-- user_id + 1 = 43                        | ALL         | NULL                 | 20160
-- email = .. OR bio = 'x'                 | ALL         | NULL                 | 20160
-- email = .. OR phone = ..                | index_merge | idx_email,idx_phone  | 2
-- status <> 'inactive'                    | ALL         | NULL                 | 20160
-- status <> 'active' (5% of rows)         | range       | idx_status           | 1001
--
-- Surprise (verified): country = 'IN' (33% of rows) and status = 'active' (95%!) STILL used the index
-- (rows=6666 / 10080 estimates) - MySQL has no histogram by default and index dives are optimistic,
-- while status <> 'inactive' flipped to ALL. Don't predict, run EXPLAIN.
```

B-Tree order is on the raw column value, so any transformation (function, cast, arithmetic, leading `%`) breaks the ordering and forces per-row evaluation. Rewrite the predicate so the column stands alone and the constant side does the conversion.
हिंदी: B-Tree raw value पर sorted होता है, इसलिए column पर function या cast लगाने से ordering बेकार हो जाती है; constant वाली तरफ convert करो।

## [Q089. Index on Expression / Functional Index (PgSQL)](../../sql-practice/05-indexes/089-index-on-expression-functional-index.md)

**Q.**

`WHERE LOWER(email) = '...'` does a full table scan even though `email` is indexed. How do you make it fast in PostgreSQL with an expression (functional) index? What are the rules and the MySQL equivalent?

**A.**

```sql
-- ============================================
-- SETUP (run this first) - PostgreSQL
-- ============================================

CREATE TABLE users (
  user_id    BIGINT PRIMARY KEY,
  email      VARCHAR(100) NOT NULL,
  full_name  VARCHAR(100),
  created_at TIMESTAMP NOT NULL
);

INSERT INTO users
SELECT n,
       CASE WHEN n % 2 = 0 THEN 'User' || n || '@Example.com'      -- mixed-case emails
            ELSE 'user' || n || '@example.com' END,
       'Name ' || n,
       TIMESTAMP '2024-01-01' + n * INTERVAL '10 minute'
FROM generate_series(1, 20000) n;
ANALYZE users;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: without the index, the function forces a Seq Scan
EXPLAIN SELECT * FROM users WHERE LOWER(email) = 'user42@example.com';

-- Step 2: create the expression index (note the extra parentheses are optional for a plain function call)
CREATE INDEX idx_users_lower_email ON users (LOWER(email));
ANALYZE users;

-- Step 3: same query now uses it
EXPLAIN SELECT * FROM users WHERE LOWER(email) = 'user42@example.com';

-- Step 4: it only helps queries with the SAME expression
EXPLAIN SELECT * FROM users WHERE email = 'user42@example.com';

-- Step 5: date bucket index, and a case-insensitive UNIQUE rule
CREATE INDEX idx_users_day ON users (DATE(created_at));       -- created_at is TIMESTAMP (no tz)
ANALYZE users;
EXPLAIN SELECT count(*) FROM users WHERE DATE(created_at) = '2024-02-01';
CREATE UNIQUE INDEX uq_users_lower_email ON users (LOWER(email));   -- no 'A@x.com' vs 'a@x.com' duplicates

-- ============================================
-- EXPECTED OUTPUT (verified on PostgreSQL 18 via PGlite; costs vary)
-- ============================================

-- Step 1: Seq Scan on users (cost=0.00..517.00 rows=100 width=55)
--           Filter: (lower((email)::text) = 'user42@example.com'::text)
-- Step 3: Index Scan using idx_users_lower_email on users (cost=0.29..8.30 rows=1 width=55)
--           Index Cond: (lower((email)::text) = 'user42@example.com'::text)
-- Result row: 42 | User42@Example.com            (matched despite different case)
-- Step 4: Seq Scan on users ... Filter: ((email)::text = 'user42@example.com'::text)  <- plain email = ... no index
-- Step 5: Index Scan using idx_users_day (rows=144), Index Cond: (date(created_at) = '2024-02-01'::date)
-- UNIQUE expression index created without error.
```

The planner can use an index only when the query expression matches the indexed expression, since the tree is ordered by the computed value. The function must be IMMUTABLE (same input, same output forever) because the stored values are never recomputed at query time.
हिंदी: Planner तभी index चुनता है जब query का expression index वाले expression से match करे; function IMMUTABLE हो ताकि stored value कभी न बदले।

## [Q090. Partial Index (PgSQL) - What and When](../../sql-practice/05-indexes/090-partial-index-pgsql.md)

**Q.**

What is a partial index in PostgreSQL, when should you use it (hot subset of rows, soft deletes, conditional uniqueness), and how do you get similar behaviour in MySQL, which has no partial indexes?

**A.**

```sql
-- ============================================
-- SETUP (run this first) - PostgreSQL
-- ============================================

CREATE TABLE orders (
  order_id    BIGINT PRIMARY KEY,
  customer_id INT NOT NULL,
  status      VARCHAR(20) NOT NULL,
  created_at  TIMESTAMP NOT NULL,
  amount      NUMERIC(10,2)
);

-- 50,000 orders, only 1% are still 'pending'
INSERT INTO orders
SELECT n, 1 + n % 2000,
       CASE WHEN n % 100 = 0 THEN 'pending' ELSE 'completed' END,
       TIMESTAMP '2024-01-01' + n * INTERVAL '1 minute', n % 500
FROM generate_series(1, 50000) n;

-- ============================================
-- SOLUTION
-- ============================================

-- Full index vs partial index on the hot subset
CREATE INDEX idx_orders_status_full ON orders (status, created_at);
CREATE INDEX idx_orders_pending     ON orders (created_at) WHERE status = 'pending';
ANALYZE orders;

-- Compare sizes
SELECT indexname, pg_size_pretty(pg_relation_size(indexname::regclass)) AS size
FROM pg_indexes WHERE tablename = 'orders' ORDER BY indexname;

-- Query matching the predicate -> partial index
EXPLAIN SELECT order_id, created_at FROM orders
WHERE status = 'pending' AND created_at > '2024-02-01' ORDER BY created_at;

-- Query for the other status -> cannot use the partial index
EXPLAIN SELECT order_id FROM orders WHERE status = 'completed' AND created_at > '2024-02-01';

-- Conditional uniqueness: email unique only among NON-deleted accounts
CREATE TABLE accounts (account_id BIGINT PRIMARY KEY, email VARCHAR(100) NOT NULL, deleted_at TIMESTAMP);
CREATE UNIQUE INDEX uq_active_email ON accounts (email) WHERE deleted_at IS NULL;
INSERT INTO accounts VALUES (1, 'a@x.com', NULL), (2, 'b@x.com', NULL);
UPDATE accounts SET deleted_at = now() WHERE account_id = 1;       -- soft delete
INSERT INTO accounts VALUES (3, 'a@x.com', NULL);                   -- allowed: old a@x.com is deleted
INSERT INTO accounts VALUES (4, 'a@x.com', NULL);                   -- fails: active duplicate

-- ============================================
-- EXPECTED OUTPUT (verified on PostgreSQL 18 via PGlite; sizes approximate)
-- ============================================

-- indexname              | size
-- idx_orders_pending     | 32 kB        <- ~1% of rows
-- idx_orders_status_full | 2000 kB      <- ~60x bigger
-- orders_pkey            | 1112 kB
--
-- pending query:   Index Scan using idx_orders_pending on orders (rows=54)
--                    Index Cond: (created_at > '2024-02-01 00:00:00')       <- 'pending' is implied by the index
-- completed query: Bitmap Heap Scan ... Bitmap Index Scan on idx_orders_status_full  (partial index unusable)
--
-- accounts after the three inserts:
-- account_id | email   | active
-- 1          | a@x.com | false
-- 2          | b@x.com | true
-- 3          | a@x.com | true
-- 4th insert: ERROR duplicate key value violates unique constraint "uq_active_email"
```

Only rows matching the predicate get index entries, so the index is small, stays in cache and rows leaving the predicate stop costing writes. The planner proves "query WHERE implies index WHERE" at plan time, so the predicate must be compatible with the query's constant conditions.
हिंदी: सिर्फ matching rows index में जाते हैं, इसलिए index छोटा और cache में रहता है; planner सिद्ध करता है कि query की WHERE index की WHERE को imply करती है।

## [Q091. Full-Text Index - MySQL vs PgSQL](../../sql-practice/05-indexes/091-full-text-index-mysql-vs-pgsql.md)

**Q.**

`WHERE body LIKE '%search%'` is a full scan. How do you build full-text search with an index in MySQL (FULLTEXT / MATCH AGAINST) and in PostgreSQL (tsvector + GIN)? Compare ranking, stemming and query syntax.

**A.**

```sql
-- ============================================
-- SETUP - MySQL 8.0+ (InnoDB FULLTEXT)
-- ============================================

CREATE TABLE articles (
  article_id INT PRIMARY KEY AUTO_INCREMENT,
  title      VARCHAR(200) NOT NULL,
  body       TEXT NOT NULL,
  FULLTEXT KEY ft_title_body (title, body)
) ENGINE=InnoDB;

INSERT INTO articles (title, body) VALUES
 ('Indexing basics in MySQL', 'A B-Tree index speeds up lookups. Full text indexes help with word search.'),
 ('PostgreSQL vacuum explained', 'Vacuum removes dead tuples and reduces table bloat in PostgreSQL.'),
 ('Optimizing slow queries', 'Use EXPLAIN to see whether an index is used for the query.'),
 ('Scaling databases with replication', 'Replication copies data to replicas for read scaling.'),
 ('Full text search tutorial', 'Search engines rank documents by relevance using full text indexes.');

-- ============================================
-- SOLUTION - MySQL
-- ============================================

-- Natural language mode: ranked by relevance
SELECT article_id, title, ROUND(MATCH(title, body) AGAINST ('index search'), 4) AS score
FROM articles
WHERE MATCH(title, body) AGAINST ('index search' IN NATURAL LANGUAGE MODE)
ORDER BY score DESC;

-- Boolean mode: + must, - must not, * prefix, "phrase"
SELECT article_id, title FROM articles WHERE MATCH(title, body) AGAINST ('+index -replication' IN BOOLEAN MODE);
SELECT article_id, title FROM articles WHERE MATCH(title, body) AGAINST ('optim*'              IN BOOLEAN MODE);
SELECT article_id, title FROM articles WHERE MATCH(title, body) AGAINST ('"full text"'         IN BOOLEAN MODE);

-- ============================================
-- SETUP + SOLUTION - PostgreSQL
-- ============================================

CREATE TABLE articles (
  article_id INT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
  title      VARCHAR(200) NOT NULL,
  body       TEXT NOT NULL,
  search_vec tsvector GENERATED ALWAYS AS (                 -- PG 12+ stored generated column
      setweight(to_tsvector('english', title), 'A') ||      -- title matches rank higher
      setweight(to_tsvector('english', body),  'B')) STORED
);
CREATE INDEX idx_articles_fts ON articles USING GIN (search_vec);
-- (same 5 INSERT rows as above)

SELECT article_id, title,
       ROUND(ts_rank(search_vec, plainto_tsquery('english', 'index search'))::numeric, 4) AS score
FROM articles
WHERE search_vec @@ plainto_tsquery('english', 'index search')
ORDER BY score DESC;

SELECT article_id, title FROM articles WHERE search_vec @@ plainto_tsquery('english', 'index');
SELECT article_id, title FROM articles WHERE search_vec @@ to_tsquery('english', 'index & !replication');
SELECT article_id, title FROM articles WHERE search_vec @@ to_tsquery('english', 'optim:*');
SELECT article_id, title FROM articles WHERE search_vec @@ websearch_to_tsquery('english', '"full text" -replication');

-- ============================================
-- EXPECTED OUTPUT (verified: MySQL 9.1 and PostgreSQL 18 via PGlite)
-- ============================================

-- MySQL natural language 'index search':
-- article_id | title                     | score
-- 1          | Indexing basics in MySQL  | 0.3167      <- ties can come back in either order
-- 5          | Full text search tutorial | 0.3167
-- 3          | Optimizing slow queries   | 0.1584
-- MySQL '+index -replication' -> ids 1, 3  |  'optim*' -> id 3  |  '"full text"' -> ids 5, 1
--
-- PostgreSQL ts_rank 'index search':
-- 1 | Indexing basics in MySQL  | 0.4894
-- 5 | Full text search tutorial | 0.3558
-- PG plainto_tsquery('index') -> ids 1, 3, 5      <- id 5 found: "indexes" stemmed to "index"
-- PG 'index & !replication' -> ids 1, 3, 5 | 'optim:*' -> id 3 | websearch '"full text" -replication' -> ids 1, 5
-- to_tsvector('english','The indexes are being optimized') = 'index':2 'optim':5   (stop words removed, stemmed)
--
-- Plan with SET enable_seqscan = off (tiny table): Bitmap Index Scan on idx_articles_fts
--   Index Cond: (search_vec @@ '''index'''::tsquery)
-- MySQL EXPLAIN: type=fulltext, key=ft_title_body, Extra: Using where; Ft_hints: sorted
```

Both build an inverted index (token -> row ids) so a word lookup is an index probe, and the engine scores relevance (MySQL natural-language mode, PostgreSQL ts_rank). PostgreSQL applies a language dictionary (stemming, stop words) so "indexes" matches "index"; MySQL InnoDB does not stem, so id 5 was missed by 'index'.
हिंदी: दोनों inverted index बनाते हैं; PostgreSQL stemming करता है (indexes = index), MySQL नहीं करता।

## [Q092. Hash Index - When Better Than B-Tree?](../../sql-practice/05-indexes/092-hash-index-vs-btree.md)

**Q.**

When is a hash index better than a B-Tree? What are its limits, is it crash-safe in PostgreSQL, and does MySQL InnoDB let you create one?

**A.**

```sql
-- ============================================
-- SETUP (run this first) - PostgreSQL
-- ============================================

CREATE TABLE page_visits (
  visit_id   BIGINT PRIMARY KEY,
  url        TEXT NOT NULL,                 -- long values (~150 chars)
  visited_at TIMESTAMP NOT NULL
);

INSERT INTO page_visits
SELECT n,
       'https://shop.example.com/products/category/' || (n % 300) || '/item/' || n
         || '?utm_source=newsletter&utm_campaign=spring_sale_2024&ref=' || md5(n::text),
       TIMESTAMP '2024-01-01' + n * INTERVAL '1 second'
FROM generate_series(1, 50000) n;

-- ============================================
-- SOLUTION - PostgreSQL
-- ============================================

CREATE INDEX idx_url_btree ON page_visits USING btree (url);
CREATE INDEX idx_url_hash  ON page_visits USING hash  (url);     -- WAL-logged and crash-safe since PG 10
ANALYZE page_visits;

-- Size comparison
SELECT indexname, pg_size_pretty(pg_relation_size(indexname::regclass)) AS size
FROM pg_indexes WHERE tablename = 'page_visits' ORDER BY indexname;

-- Drop the B-Tree to see what the hash index can and cannot do
DROP INDEX idx_url_btree;
EXPLAIN SELECT * FROM page_visits WHERE url = (SELECT url FROM page_visits WHERE visit_id = 777);   -- equality
EXPLAIN SELECT * FROM page_visits WHERE url LIKE 'https://shop.example.com/products/category/7/%';  -- prefix
EXPLAIN SELECT * FROM page_visits WHERE url > 'https://shop.example.com/products/category/299';     -- range
EXPLAIN SELECT * FROM page_visits ORDER BY url LIMIT 5;                                             -- sort

-- ============================================
-- EXPECTED OUTPUT (verified on PostgreSQL 18 via PGlite; sizes approximate)
-- ============================================

-- indexname        | size
-- idx_url_btree    | 9376 kB       <- stores the full key (~150 bytes) in every entry
-- idx_url_hash     | 2064 kB       <- stores only a 4-byte hash code (+ tid): ~4.5x smaller
-- page_visits_pkey | 1112 kB
--
-- equality: Index Scan using idx_url_hash on page_visits  (Index Cond: (url = (InitPlan 1).col1))
-- prefix LIKE: Seq Scan on page_visits  (Filter: url ~~ '.../7/%')
-- range:       Seq Scan on page_visits  (Filter: url > '...')
-- ORDER BY:    Sort -> Seq Scan  (hash indexes keep no order)
```

A hash index stores a fixed-size hash code per key, so size does not grow with key length and an equality probe goes straight to a bucket; the hash destroys ordering, so range/sort/prefix cannot use it. The hash may collide, so rows are rechecked against the real value.
हिंदी: Hash index में key की जगह fixed-size hash रहता है, इसलिए लंबे keys पर छोटा; पर ordering नहीं बचती, तो range और sort नहीं चलते।

## [Q093. Index Bloat in PgSQL - VACUUM](../../sql-practice/05-indexes/093-index-bloat-pgsql-vacuum.md)

**Q.**

Why do PostgreSQL tables and indexes bloat after many UPDATE/DELETEs? What do `VACUUM`, `VACUUM FULL` and `REINDEX` each do, which ones return disk space to the OS, and how do you fix index bloat on a live system?

**A.**

```sql
-- ============================================
-- SETUP (run this first) - PostgreSQL
-- ============================================

CREATE TABLE accounts (
  account_id INT PRIMARY KEY,
  balance    NUMERIC(12,2) NOT NULL,
  last_login TIMESTAMP NOT NULL DEFAULT now(),
  note       TEXT
);
INSERT INTO accounts SELECT n, 1000, now(), 'x' FROM generate_series(1, 50000) n;
CREATE INDEX idx_accounts_last_login ON accounts (last_login, account_id);
CREATE INDEX idx_accounts_balance    ON accounts (balance);
ANALYZE accounts;

-- Helper query reused below
SELECT pg_size_pretty(pg_relation_size('accounts'))                AS table_size,
       pg_size_pretty(pg_relation_size('idx_accounts_balance'))    AS idx_balance,
       pg_size_pretty(pg_relation_size('idx_accounts_last_login')) AS idx_last_login;

-- ============================================
-- SOLUTION: watch bloat grow, then fix it
-- ============================================

-- Two full-table updates that change INDEXED columns (so HOT updates are impossible)
UPDATE accounts SET balance = balance + 1, last_login = now() + (account_id % 1000) * interval '1 second';
UPDATE accounts SET balance = balance + 1, last_login = now() + (account_id % 1000 + 5000) * interval '1 second';
-- (size query)  -> bloated

VACUUM accounts;                      -- plain VACUUM: frees dead tuples for reuse, does NOT shrink files
-- (size query)  -> same sizes

UPDATE accounts SET balance = balance + 1, last_login = now() + (account_id % 1000 + 9000) * interval '1 second';
-- (size query)  -> table did NOT grow (space reused); indexes DID grow again

REINDEX TABLE accounts;               -- rebuild all indexes compactly (PG 12+: REINDEX ... CONCURRENTLY)
-- (size query)  -> indexes back to original size, table still big

VACUUM FULL accounts;                 -- rewrite table + indexes; takes ACCESS EXCLUSIVE lock
-- (size query)  -> table back to original size

-- ============================================
-- EXPECTED OUTPUT (verified on PostgreSQL 18 via PGlite; sizes approximate)
-- ============================================

-- stage                       | table_size | idx_balance | idx_last_login
-- initial                     | 2944 kB    | 1112 kB     | 1552 kB
-- after 2 full-table updates  | 8824 kB    | 3192 kB     | 5584 kB     <- ~3x table, 3-3.6x indexes
-- after VACUUM                | 8824 kB    | 3192 kB     | 5584 kB     <- nothing shrinks
-- after 3rd update            | 8824 kB    | 5160 kB     | 7512 kB     <- table reused dead space; indexes kept growing
-- after REINDEX               | 8824 kB    | 1112 kB     | 1552 kB     <- indexes compact; table still bloated
-- after VACUUM FULL           | 2944 kB    | 1112 kB     | 1552 kB     <- everything compact
--
-- Not shown by PGlite: pg_stat_user_tables.n_dead_tup stayed 0 and the pgstattuple/pgstatindex extension is
-- unavailable ("extension pgstattuple is not available"), so use size comparison here; on a real server see below.
```

Each UPDATE leaves a dead heap tuple and a dead index entry; VACUUM reclaims dead tuples into the free-space map for later inserts, but B-Tree pages that become sparse are rarely returned to the OS. REINDEX rebuilds the tree densely; VACUUM FULL rewrites the whole table.
हिंदी: हर UPDATE dead tuple और dead index entry छोड़ता है; VACUUM उन्हें reuse के लिए free करता है, REINDEX / VACUUM FULL ही file को सिकोड़ते हैं।

## [Q094. Invisible Index (MySQL 8+)](../../sql-practice/05-indexes/094-invisible-index-mysql-8.md)

**Q.**

How can you test whether an index is safe to drop without actually dropping it? Explain MySQL 8 invisible indexes, how to toggle and test them, and what PostgreSQL offers instead.

**A.**

```sql
-- ============================================
-- SETUP (run this first) - MySQL 8.0+
-- ============================================

SET SESSION cte_max_recursion_depth = 100000;

CREATE TABLE orders (
  order_id    BIGINT PRIMARY KEY,
  customer_id INT NOT NULL,
  status      VARCHAR(20) NOT NULL,
  amount      DECIMAL(10,2),
  INDEX idx_customer (customer_id),
  INDEX idx_status   (status)
);

INSERT INTO orders
SELECT n, 1 + n % 500, ELT(1 + n % 3, 'pending', 'shipped', 'delivered'), n % 1000
FROM (WITH RECURSIVE s AS (SELECT 1 AS n UNION ALL SELECT n + 1 FROM s WHERE n < 20000)
      SELECT n FROM s) x;
ANALYZE TABLE orders;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: baseline - optimizer uses the index
EXPLAIN SELECT * FROM orders WHERE customer_id = 42;

-- Step 2: hide it (instant, metadata only; writes still maintain it)
ALTER TABLE orders ALTER INDEX idx_customer INVISIBLE;
SELECT index_name, is_visible FROM information_schema.statistics
WHERE table_name = 'orders' AND index_name LIKE 'idx%';

-- Step 3: same query without the index
EXPLAIN SELECT * FROM orders WHERE customer_id = 42;

-- Step 4: session-level override to test with hidden indexes
SET SESSION optimizer_switch = 'use_invisible_indexes=on';
EXPLAIN SELECT * FROM orders WHERE customer_id = 42;
SET SESSION optimizer_switch = 'use_invisible_indexes=off';

-- Step 5: roll back instantly if queries got slower (or DROP INDEX if nothing complained)
ALTER TABLE orders ALTER INDEX idx_customer VISIBLE;

-- Create a new index hidden first, enable once validated:
CREATE INDEX idx_amount ON orders (amount) INVISIBLE;

-- ============================================
-- EXPECTED OUTPUT (verified on MySQL 9.1)
-- ============================================

-- Step 1: type=ref  key=idx_customer rows=40
-- Step 2: index_name   | is_visible
--         idx_customer | NO
--         idx_status   | YES
-- Step 3: type=ALL  key=NULL rows=19653      <- full table scan; hint: the app would now be slow
-- Step 4: type=ref  key=idx_customer rows=40 <- optimizer_switch makes it usable again (this session only)
-- Step 5: EXPLAIN again -> type=ref key=idx_customer
-- SHOW CREATE TABLE shows:  KEY `idx_amount` (`amount`) /*!80000 INVISIBLE */
```

The index stays in the storage engine and is updated on every write, but the optimizer excludes it from plan choices, so dropping and recreating a big index (hours on a large table) is replaced by a metadata flip. Side effects of keeping it: write overhead and disk space remain until you really drop it.
हिंदी: Index मौजूद रहता है और अपडेट होता है, पर optimizer उसे नहीं चुनता; इसलिए drop की जगह सिर्फ metadata बदलकर सुरक्षित test होता है।

## [Q095. Index Hint — FORCE INDEX, USE INDEX](../../sql-practice/05-indexes/095-index-hint-force-index-use-index.md)

**Q.**

The optimizer picks an index you think is wrong for a query on `orders`. How do you override it with `USE INDEX`, `FORCE INDEX`, `IGNORE INDEX`? When is that justified, and what is the PostgreSQL equivalent?

**A.**

```sql
-- ============================================
-- SETUP (run this first) — verified on MySQL 9.1.0
-- ============================================

CREATE TABLE orders (
  id          INT PRIMARY KEY AUTO_INCREMENT,
  customer_id INT NOT NULL,
  status      VARCHAR(20) NOT NULL,
  amount      DECIMAL(10,2) NOT NULL,
  created_at  DATETIME NOT NULL,
  KEY idx_status   (status),
  KEY idx_created  (created_at),
  KEY idx_customer (customer_id)
) ENGINE=InnoDB;

SET SESSION cte_max_recursion_depth = 20000;
INSERT INTO orders (customer_id, status, amount, created_at)
WITH RECURSIVE n AS (SELECT 1 AS i UNION ALL SELECT i+1 FROM n WHERE i < 20000)
SELECT i % 500 + 1,
       CASE WHEN i % 100 < 70 THEN 'delivered' WHEN i % 100 < 95 THEN 'shipped' ELSE 'pending' END,
       10 + (i % 90),
       TIMESTAMP('2024-01-01') + INTERVAL i MINUTE
FROM n;
ANALYZE TABLE orders;   -- refresh statistics so EXPLAIN is stable

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: baseline — let the optimizer choose
EXPLAIN SELECT * FROM orders
WHERE status = 'delivered' AND created_at >= '2024-01-05' AND created_at < '2024-01-06';

-- Step 2: FORCE INDEX on the (worse) status index
EXPLAIN SELECT * FROM orders FORCE INDEX (idx_status)
WHERE status = 'delivered' AND created_at >= '2024-01-05' AND created_at < '2024-01-06';

-- Step 3: USE INDEX / IGNORE INDEX
EXPLAIN SELECT * FROM orders USE INDEX (idx_created)
WHERE status = 'delivered' AND created_at >= '2024-01-05' AND created_at < '2024-01-06';
EXPLAIN SELECT * FROM orders IGNORE INDEX (idx_created)
WHERE status = 'delivered' AND created_at >= '2024-01-05' AND created_at < '2024-01-06';

-- Step 4: scope a hint to one clause only (JOIN / ORDER BY / GROUP BY)
EXPLAIN SELECT * FROM orders FORCE INDEX FOR ORDER BY (idx_created)
WHERE status = 'pending' ORDER BY created_at LIMIT 5;

-- ============================================
-- EXPECTED OUTPUT (real, MySQL 9.1.0; rows are optimizer estimates)
-- ============================================

-- Step 1 (baseline):
-- type  | possible_keys           | key         | rows | filtered | Extra
-- range | idx_status,idx_created  | idx_created | 1440 | 50.00    | Using index condition; Using where
--
-- Step 2 (FORCE INDEX idx_status): optimizer obeys, reads many more rows
-- ref   | idx_status              | idx_status  | 6672 | 11.11    | Using where
--
-- Step 3a (USE INDEX idx_created):
-- range | idx_created             | idx_created | 1440 | 33.33    | Using index condition; Using where
-- Step 3b (IGNORE INDEX idx_created): falls back to the weaker index
-- ref   | idx_status              | idx_status  | 10008| 11.11    | Using where
--
-- Step 4: key = idx_created, type = index, rows = 100 (same plan the optimizer chose on its own)
-- Naming a nonexistent index:
-- ERROR 1176 (42000): Key 'idx_nope' doesn't exist in table 'orders'
```

USE INDEX narrows the candidate list but the optimizer may still scan; FORCE INDEX makes a table scan "infinitely costly" so the named index wins whenever it is usable. In Step 2 the forced plan reads ~4.6x more rows than the default - proof that hints can make things worse when data shifts.
हिंदी: FORCE INDEX optimizer को मजबूर करता है, पर data बदलने पर वही hint query को धीमा भी कर सकता है।

## [Q096. Multi-Column Index vs Multiple Single-Column Indexes](../../sql-practice/05-indexes/096-multi-column-index-vs-multiple-single-column-indexes.md)

**Q.**

A query filters `customer_id = ? AND status = ?` and sorts by `created_at DESC`. You have three single-column indexes. Is one composite index better? Show how the plan changes in MySQL and PostgreSQL.

**A.**

```sql
-- ============================================
-- SETUP (MySQL 8.0+/9.x) — verified on MySQL 9.1.0
-- ============================================

CREATE TABLE orders (
  id          INT PRIMARY KEY AUTO_INCREMENT,
  customer_id INT NOT NULL,
  status      VARCHAR(20) NOT NULL,
  created_at  DATETIME NOT NULL,
  amount      DECIMAL(10,2) NOT NULL,
  KEY idx_customer (customer_id),
  KEY idx_status   (status),
  KEY idx_created  (created_at)
);
SET SESSION cte_max_recursion_depth = 50000;
INSERT INTO orders (customer_id, status, created_at, amount)
WITH RECURSIVE n AS (SELECT 1 i UNION ALL SELECT i+1 FROM n WHERE i < 50000)
SELECT i % 200 + 1, ELT((i DIV 7) % 4 + 1, 'delivered','shipped','pending','cancelled'),
       TIMESTAMP('2024-01-01') + INTERVAL i MINUTE, 10 + (i % 90)
FROM n;
ANALYZE TABLE orders;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: with only single-column indexes
EXPLAIN SELECT * FROM orders WHERE customer_id = 42 AND status = 'shipped' AND created_at >= '2024-01-01';
EXPLAIN SELECT * FROM orders WHERE customer_id = 42 AND status = 'shipped' ORDER BY created_at DESC LIMIT 5;

-- Step 2: add ONE composite index (equality columns first, range/sort column last)
ALTER TABLE orders ADD KEY idx_cust_status_created (customer_id, status, created_at);
ANALYZE TABLE orders;

-- Step 3: same queries again
EXPLAIN SELECT * FROM orders WHERE customer_id = 42 AND status = 'shipped' AND created_at >= '2024-01-01';
EXPLAIN SELECT * FROM orders WHERE customer_id = 42 AND status = 'shipped' ORDER BY created_at DESC LIMIT 5;

-- ============================================
-- EXPECTED OUTPUT (real MySQL 9.1.0)
-- ============================================

-- Step 1 query A: type=ref, key=idx_customer, rows=250, Extra: Using where
--   (status + created_at filtered row by row AFTER the index lookup)
-- Step 1 query B: type=ref, key=idx_customer, rows=250, Extra: Using where; Using filesort
-- Step 3 query A: type=range, key=idx_cust_status_created, key_len=91, rows=71, Extra: Using index condition
-- Step 3 query B: type=ref, key=idx_cust_status_created, key_len=86 (customer_id+status),
--                 rows=71, Extra: Backward index scan   <- no filesort, LIMIT 5 stops early
-- Leading column missing: WHERE status='shipped' AND created_at>='2024-03-01'
--   -> composite NOT used; optimizer picks idx_created (type=range, rows=1)
```

```sql
-- ============================================
-- POSTGRESQL (verified on PGlite = PostgreSQL 18.6)
-- ============================================
CREATE TABLE orders (id SERIAL PRIMARY KEY, customer_id INT NOT NULL, status TEXT NOT NULL,
                     created_at TIMESTAMP NOT NULL, amount NUMERIC(10,2) NOT NULL);
INSERT INTO orders (customer_id,status,created_at,amount)
SELECT i%200+1, (ARRAY['delivered','shipped','pending','cancelled'])[(i/7)%4+1],
       TIMESTAMP '2024-01-01' + i*INTERVAL '1 minute', 10+(i%90)
FROM generate_series(1,50000) i;
CREATE INDEX idx_customer ON orders(customer_id);
CREATE INDEX idx_status   ON orders(status);
CREATE INDEX idx_created  ON orders(created_at);
ANALYZE orders;

EXPLAIN SELECT * FROM orders WHERE customer_id=42 AND status='shipped' AND created_at>='2024-01-01';
-- Bitmap Heap Scan -> BitmapAnd( Bitmap Index Scan idx_customer, Bitmap Index Scan idx_status ); Filter: created_at
EXPLAIN SELECT * FROM orders WHERE customer_id=42 AND status='shipped' ORDER BY created_at DESC LIMIT 5;
-- Limit -> Index Scan Backward using idx_created ... Filter: (customer_id=42 AND status='shipped')
--   (walks the time index and filters: can be terrible when matches are rare)

CREATE INDEX idx_cust_status_created ON orders(customer_id, status, created_at);
ANALYZE orders;
EXPLAIN SELECT * FROM orders WHERE customer_id=42 AND status='shipped' ORDER BY created_at DESC LIMIT 5;
-- Limit (cost 0.41..19.54) -> Index Scan Backward using idx_cust_status_created
--   Index Cond: (customer_id = 42 AND status = 'shipped')    <- cost fell ~8x vs 157.71
```

A B-tree on (a,b,c) is sorted by a, then b within a, then c within b - equality on a and b leaves rows already ordered by c, so ORDER BY needs no sort and LIMIT stops early. Separate indexes each answer one predicate, so rows must be intersected (PG) or re-filtered (MySQL).
हिंदी: Composite index में rows (a,b,c) क्रम में sorted रहते हैं, इसलिए filter के बाद sort की ज़रूरत नहीं पड़ती।

## [Q097. Find Unused Indexes](../../sql-practice/05-indexes/097-find-unused-indexes.md)

**Q.**

A write-heavy `users` table has 5 indexes. How do you find which are never used (so they can be dropped) in MySQL and in PostgreSQL? What traps exist before you actually drop anything?

**A.**

```sql
-- ============================================
-- SETUP — MySQL (verified on MySQL 9.1.0)
-- ============================================

CREATE TABLE users (
  id         INT PRIMARY KEY AUTO_INCREMENT,
  email      VARCHAR(100) NOT NULL,
  country    CHAR(2) NOT NULL,
  created_at DATETIME NOT NULL,
  UNIQUE KEY uq_email (email),
  KEY idx_country (country),
  KEY idx_created (created_at),
  KEY idx_country_created (country, created_at)
);
INSERT INTO users (email, country, created_at) VALUES
  ('a@x.com','IN','2024-01-01'), ('b@x.com','US','2024-01-02'), ('c@x.com','IN','2024-01-03');

-- some workload
SELECT * FROM users WHERE email = 'a@x.com';
SELECT * FROM users WHERE country = 'IN' AND created_at > '2024-01-01';

-- ============================================
-- SOLUTION — MySQL
-- ============================================

-- Step 1: raw usage counters per index
SELECT index_name, count_read
FROM performance_schema.table_io_waits_summary_by_index_usage
WHERE object_schema = 'd97' AND object_name = 'users' ORDER BY index_name;   -- use your schema name

-- Step 2: ready-made view (excludes PRIMARY and UNIQUE indexes)
SELECT * FROM sys.schema_unused_indexes WHERE object_schema = 'd97';

-- Step 3: also find redundant (prefix-duplicate) indexes
SELECT table_name, redundant_index_name, dominant_index_name, sql_drop_index
FROM sys.schema_redundant_indexes WHERE table_schema = 'd97';

-- ============================================
-- EXPECTED OUTPUT (real, MySQL 9.1.0)
-- ============================================
-- Step 1:
-- index_name          | count_read
-- idx_country         | 2          <- optimizer chose it for the 2nd query (tiny table)
-- idx_country_created | 0
-- idx_created         | 0
-- PRIMARY             | 0
-- uq_email            | 1
-- Step 2:
-- d97 | users | idx_created
-- d97 | users | idx_country_created
-- Step 3:
-- redundant: idx_country   dominant: idx_country_created
-- sql_drop_index: ALTER TABLE `d97`.`users` DROP INDEX `idx_country`
-- NOTE: the "unused" list and the "redundant" list disagree - proof you must judge, not just trust a view.
```

```sql
-- ============================================
-- POSTGRESQL (verified on PGlite = PostgreSQL 18.6)
-- ============================================
CREATE TABLE users (id SERIAL PRIMARY KEY, email TEXT NOT NULL UNIQUE, country CHAR(2) NOT NULL, created_at TIMESTAMP NOT NULL);
CREATE INDEX idx_country ON users(country);
CREATE INDEX idx_created ON users(created_at);
CREATE INDEX idx_country_created ON users(country, created_at);
INSERT INTO users (email,country,created_at)
SELECT 'u'||i||'@x.com', (ARRAY['IN','US','UK','DE','SG'])[i%5+1], TIMESTAMP '2024-01-01'+i*INTERVAL '1 minute'
FROM generate_series(1,20000) i;
ANALYZE users;
SELECT * FROM users WHERE email = 'u5@x.com';
SELECT * FROM users WHERE country='IN' AND created_at > '2024-01-10';
SELECT * FROM users WHERE country='IN' AND created_at > '2024-01-10';

-- unused, non-unique, non-PK indexes, biggest first
SELECT s.indexrelname, s.idx_scan, pg_size_pretty(pg_relation_size(s.indexrelid)) AS size
FROM pg_stat_user_indexes s JOIN pg_index i ON i.indexrelid = s.indexrelid
WHERE s.relname = 'users' AND s.idx_scan = 0 AND NOT i.indisunique AND NOT i.indisprimary
ORDER BY pg_relation_size(s.indexrelid) DESC;

-- Output (after stats flush):
-- idx_created | 0 | 456 kB
-- idx_country | 0 | 176 kB
-- (idx_country_created idx_scan = 2, users_email_key idx_scan = 1)
```

Every index lookup increments a per-index counter; idx_scan/count_read of zero over a long window means no query needs it. Excluding unique/PK indexes matters because they enforce constraints even if never read.
हिंदी: Counter शून्य यानी index पढ़ा ही नहीं गया; पर UNIQUE/PK constraints के लिए होते हैं, उन्हें कभी मत हटाओ।

## [Q098. Index Cardinality — Low vs High Cardinality Impact](../../sql-practice/05-indexes/098-index-cardinality-low-vs-high-cardinality-impact.md)

**Q.**

What is index cardinality? Is an index on `is_active` (2 values) or `country` (5 values) useful compared to one on `email` (unique)? Show how to measure it and what the optimizer does in MySQL and PostgreSQL.

**A.**

```sql
-- ============================================
-- SETUP — MySQL (verified on MySQL 9.1.0)
-- ============================================

CREATE TABLE users (
  id        INT PRIMARY KEY AUTO_INCREMENT,
  email     VARCHAR(100) NOT NULL,
  is_active TINYINT NOT NULL,          -- 99% = 1, 1% = 0
  country   CHAR(2) NOT NULL,          -- 5 values
  KEY idx_active  (is_active),
  KEY idx_country (country),
  UNIQUE KEY uq_email (email)
);
SET SESSION cte_max_recursion_depth = 50000;
INSERT INTO users (email, is_active, country)
WITH RECURSIVE n AS (SELECT 1 i UNION ALL SELECT i+1 FROM n WHERE i < 50000)
SELECT CONCAT('user', i, '@mail.com'), IF(i % 100 = 0, 0, 1),
       ELT(i % 5 + 1, 'IN','US','UK','DE','SG')
FROM n;
ANALYZE TABLE users;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: what MySQL believes (estimated cardinality per index)
SELECT index_name, column_name, cardinality
FROM information_schema.statistics WHERE table_schema = DATABASE() AND table_name = 'users';

-- Step 2: exact distinct counts and selectivity
SELECT COUNT(*) total, COUNT(DISTINCT is_active) d_active, COUNT(DISTINCT country) d_country,
       COUNT(DISTINCT email) d_email FROM users;

-- Step 3: plans for each predicate
EXPLAIN SELECT * FROM users WHERE is_active = 1;           -- 99% of table
EXPLAIN SELECT * FROM users WHERE is_active = 0;           -- 1% of table
EXPLAIN SELECT * FROM users WHERE country = 'IN';          -- 20%
EXPLAIN SELECT * FROM users WHERE email = 'user777@mail.com';

-- Step 4: does the index actually help the 99% case? Compare real run time
EXPLAIN ANALYZE SELECT * FROM users WHERE is_active = 1;
EXPLAIN ANALYZE SELECT * FROM users IGNORE INDEX (idx_active) WHERE is_active = 1;

-- ============================================
-- EXPECTED OUTPUT (real, MySQL 9.1.0; cardinality is a sampled estimate)
-- ============================================
-- Step 1:  idx_active=2 | idx_country=4 | PRIMARY=50190 | uq_email=49212   (true values 2/5/50000/50000)
-- Step 2:  total=50000 | d_active=2 | d_country=5 | d_email=50000
-- Step 3:
--   is_active=1 -> type=ref key=idx_active rows=25095 (estimate = table/2; truth is 49500)
--   is_active=0 -> type=ref key=idx_active rows=500
--   country='IN'-> type=ref key=idx_country rows=10000, Extra: Using index condition
--   email=...   -> type=const key=uq_email rows=1
-- Step 4 (milliseconds vary by machine):
--   with idx_active : Index lookup ... actual time=0.199..30   rows=49500
--   IGNORE INDEX    : Table scan    ... actual time=0.0469..11.3 rows=49500   <- scan WON
```

```sql
-- ============================================
-- POSTGRESQL (verified on PGlite = PostgreSQL 18.6)
-- ============================================
CREATE TABLE users (id SERIAL PRIMARY KEY, email TEXT NOT NULL UNIQUE, is_active BOOLEAN NOT NULL, country CHAR(2) NOT NULL);
INSERT INTO users (email,is_active,country)
SELECT 'user'||i||'@mail.com', (i%100<>0), (ARRAY['IN','US','UK','DE','SG'])[i%5+1] FROM generate_series(1,50000) i;
CREATE INDEX idx_active ON users(is_active);
CREATE INDEX idx_country ON users(country);
ANALYZE users;

SELECT attname, n_distinct, most_common_vals, most_common_freqs FROM pg_stats
WHERE tablename='users' AND attname IN ('is_active','country','email');
-- email     | -1 (= unique)  | NULL
-- is_active | 2              | {t,f} | 0.98983335,0.0101666665      <- PG knows the skew (MCV list)
-- country   | 5              | {UK,SG,IN,US,DE} | ~0.20 each

EXPLAIN SELECT * FROM users WHERE is_active;        -- Seq Scan (rows=49492)   <- common value: scan
EXPLAIN SELECT * FROM users WHERE NOT is_active;    -- Index Scan using idx_active (rows=508) <- rare value: index
EXPLAIN SELECT * FROM users WHERE country='IN';     -- Bitmap Heap Scan via idx_country (rows=9983)

-- Partial index = the right tool for the rare value (see Q090)
CREATE INDEX idx_inactive_only ON users(id) WHERE NOT is_active;
EXPLAIN SELECT id FROM users WHERE NOT is_active;   -- Index Only Scan using idx_inactive_only
```

An index lookup costs random I/O per matching row; once a predicate matches more than a few percent of rows, sequential scanning wins. PostgreSQL's histogram/MCV statistics make that choice per value; MySQL (without histograms) only knows average rows-per-key, so it happily uses a poor index for the 99% value.
हिंदी: ज़्यादातर rows match हों तो index बेकार है; PostgreSQL value-wise skew जानता है, MySQL औसत पर चलता है।

## [Q099. LIKE '%pattern' — Why No Index?](../../sql-practice/05-indexes/099-like-pattern-why-no-index.md)

**Q.**

`WHERE email LIKE 'user777%'` is fast but `WHERE email LIKE '%777@yahoo.com'` scans the whole table. Why, and what are the fixes in MySQL and PostgreSQL?

**A.**

```sql
-- ============================================
-- SETUP — MySQL (verified on MySQL 9.1.0)
-- ============================================

CREATE TABLE customers (
  id        INT PRIMARY KEY AUTO_INCREMENT,
  email     VARCHAR(100) NOT NULL,
  full_name VARCHAR(60)  NOT NULL,
  KEY idx_email (email)
);
SET SESSION cte_max_recursion_depth = 50000;
INSERT INTO customers (email, full_name)
WITH RECURSIVE n AS (SELECT 1 i UNION ALL SELECT i+1 FROM n WHERE i < 50000)
SELECT CONCAT('user', i, '@', ELT(i % 4 + 1, 'gmail.com','yahoo.com','outlook.com','corp.io')),
       CONCAT('Name ', i)
FROM n;
ANALYZE TABLE customers;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: prefix search -> index range scan
EXPLAIN SELECT * FROM customers WHERE email LIKE 'user777%';

-- Step 2: suffix search -> full scan
EXPLAIN SELECT * FROM customers WHERE email LIKE '%777@yahoo.com';
EXPLAIN ANALYZE SELECT * FROM customers WHERE email LIKE '%777@yahoo.com';

-- Step 3: fix = stored generated column holding REVERSE(email) + index, then search by reversed prefix
ALTER TABLE customers
  ADD COLUMN email_rev VARCHAR(100) AS (REVERSE(email)) STORED,
  ADD KEY idx_email_rev (email_rev);
ANALYZE TABLE customers;
EXPLAIN SELECT * FROM customers WHERE email_rev LIKE CONCAT(REVERSE('777@yahoo.com'), '%');

-- Step 4: wrapping the column in REVERSE() directly does NOT use the plain index
EXPLAIN SELECT * FROM customers WHERE REVERSE(email) LIKE 'moc.oohay@777%';

-- ============================================
-- EXPECTED OUTPUT (real, MySQL 9.1.0)
-- ============================================
-- Step 1: type=range, key=idx_email, rows=11, Extra: Using index condition
-- Step 2: type=ALL,   key=NULL,      rows=50230, filtered=11.11, Extra: Using where
--         EXPLAIN ANALYZE: Table scan on customers ... rows=50000 -> Filter -> rows=50 (~33 ms)
-- Step 3: type=range, key=idx_email_rev, rows=50, Extra: Using index condition   (50 matching rows)
-- Step 4: type=ALL, key=NULL, rows=50044    <- function on column = no index
```

```sql
-- ============================================
-- POSTGRESQL (verified on PGlite = PostgreSQL 18.6, pg_trgm loaded)
-- ============================================
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE TABLE customers (id SERIAL PRIMARY KEY, email TEXT NOT NULL, full_name TEXT NOT NULL);
INSERT INTO customers (email, full_name)
SELECT 'user'||i||'@'||(ARRAY['gmail.com','yahoo.com','outlook.com','corp.io'])[i%4+1], 'Name '||i
FROM generate_series(1,50000) i;
CREATE INDEX idx_email ON customers(email);
ANALYZE customers;

EXPLAIN SELECT * FROM customers WHERE email LIKE 'user777%';
-- Index Scan using idx_email (worked on PGlite, whose default collation is binary/C - not independently confirmed;
--   with a non-C collation (en_US.UTF-8) a plain btree CANNOT serve LIKE -> create text_pattern_ops index)
CREATE INDEX idx_email_pattern ON customers(email text_pattern_ops);
EXPLAIN SELECT * FROM customers WHERE email LIKE '%777@yahoo.com';
-- Seq Scan on customers  Filter: (email ~~ '%777@yahoo.com')

-- Fix A: expression index on reverse()
CREATE INDEX idx_email_rev ON customers (reverse(email) text_pattern_ops);
EXPLAIN SELECT * FROM customers WHERE reverse(email) LIKE reverse('777@yahoo.com') || '%';
-- Index Scan using idx_email_rev   -> returns 50 rows

-- Fix B (best, handles %anything% and ILIKE): trigram GIN
CREATE INDEX idx_email_trgm ON customers USING gin (email gin_trgm_ops);
EXPLAIN SELECT * FROM customers WHERE email ILIKE '%ser77%';
-- Bitmap Heap Scan -> Bitmap Index Scan on idx_email_trgm
```

Reversing turns "ends with X" into "starts with reverse(X)", which is a prefix range again; trigrams index every 3-character chunk so any substring becomes an index lookup plus recheck. Both trade extra index size and write cost for read speed.
हिंदी: Suffix को reverse करके prefix बना दो, या PostgreSQL में trigram index लगाओ; दोनों में extra storage लगता है।

## [Q100. Prefix Index — MySQL Solution for Long VARCHAR](../../sql-practice/05-indexes/100-prefix-index-mysql-solution-for-long-varchar.md)

**Q.**

`page_visits.url` is a long `VARCHAR(500)`. A full index is huge (and VARCHAR(5000) won't index at all). How do you index only the first N characters in MySQL, how do you choose N, and what are the limits? What does PostgreSQL do instead?

**A.**

```sql
-- ============================================
-- SETUP — MySQL (verified on MySQL 9.1.0)
-- ============================================

CREATE TABLE page_visits (
  id         BIGINT PRIMARY KEY AUTO_INCREMENT,
  url        VARCHAR(500) NOT NULL,
  visited_at DATETIME NOT NULL
) ENGINE=InnoDB;

SET SESSION cte_max_recursion_depth = 30000;
INSERT INTO page_visits (url, visited_at)
WITH RECURSIVE n AS (SELECT 1 i UNION ALL SELECT i+1 FROM n WHERE i < 30000)
SELECT CONCAT('https://www.example-store.com/catalog/',
              ELT(i % 6 + 1, 'shoes','shirts','bags','watches','hats','belts'), '/item-', i),
       NOW() - INTERVAL i MINUTE
FROM n;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: measure selectivity for candidate prefix lengths (1.0 = unique)
SELECT COUNT(DISTINCT url)/COUNT(*)          AS full_sel,
       COUNT(DISTINCT LEFT(url,20))/COUNT(*) AS p20,
       COUNT(DISTINCT LEFT(url,50))/COUNT(*) AS p50,
       COUNT(DISTINCT LEFT(url,58))/COUNT(*) AS p58,
       COUNT(DISTINCT LEFT(url,60))/COUNT(*) AS p60
FROM page_visits;

-- Step 2: a too-short prefix (50) is a trap: URLs share a long common start
ALTER TABLE page_visits ADD KEY idx_url_prefix (url(50));
ANALYZE TABLE page_visits;
SELECT index_name, sub_part, cardinality FROM information_schema.statistics
WHERE table_schema = DATABASE() AND table_name = 'page_visits';

-- Step 3: rebuild with a prefix that is selective
ALTER TABLE page_visits DROP KEY idx_url_prefix, ADD KEY idx_url_prefix (url(60));
ANALYZE TABLE page_visits;

-- Step 4: what it can and cannot do
EXPLAIN SELECT * FROM page_visits WHERE url = 'https://www.example-store.com/catalog/bags/item-8';
EXPLAIN SELECT id, url FROM page_visits WHERE url LIKE 'https://www.example-store.com/catalog/bags/item-99%';
EXPLAIN SELECT url FROM page_visits ORDER BY url LIMIT 5;

-- ============================================
-- EXPECTED OUTPUT (real, MySQL 9.1.0)
-- ============================================
-- Step 1: full_sel=1.0000 | p20=0.0000 | p50=0.0068 | p58=1.0000 | p60=1.0000
-- Step 2: idx_url_prefix sub_part=50 cardinality=238   (of 30,000 rows: terrible - ~126 rows per key)
--         after Step 3: sub_part=60 cardinality=29283   (= PRIMARY's, i.e. effectively unique)
-- Step 4a (=)    : type=ref,   key=idx_url_prefix, key_len=242, rows=1,  Extra: Using where
-- Step 4b (LIKE) : type=range, key=idx_url_prefix, key_len=242, rows=19, Extra: Using where
-- Step 4c (ORDER BY url): type=ALL, key=NULL, rows=29283, Extra: Using filesort   <- prefix can't sort
-- Limit check: CREATE TABLE t (u VARCHAR(5000), KEY k (u));
--   ERROR 1071: Specified key was too long; max key length is 3072 bytes
```

```sql
-- ============================================
-- POSTGRESQL (verified on PGlite = PostgreSQL 18.6): no prefix syntax; use expression or hash/hash-of-value
-- ============================================
CREATE TABLE page_visits (id BIGSERIAL PRIMARY KEY, url TEXT NOT NULL, visited_at TIMESTAMP NOT NULL);
-- (insert like above using generate_series)
CREATE INDEX idx_url_hash ON page_visits USING hash (url);               -- stores 4-byte hash, equality only
CREATE INDEX idx_url_md5  ON page_visits (md5(url));                     -- btree on fixed 32 chars
CREATE INDEX idx_url_left ON page_visits (left(url, 60) text_pattern_ops);  -- true prefix, query must use left(url,60)
-- Sizes at 30,000 rows:  hash 2064 kB | md5 1752 kB | left-60 2320 kB
-- WHERE url = '...'  -> Index Scan using idx_url_hash
-- WHERE left(url,60) LIKE '...item-99%' -> Index Scan using idx_url_left
-- PostgreSQL btree row limit is ~2704 bytes (about 1/3 page) - longer values fail to index.
```

The index entry holds just the prefix, so more entries fit per page (smaller, cache-friendly), and MySQL re-checks the full value in the row (Extra: Using where). It only works if the prefix discriminates; 50 chars here collapsed 30,000 URLs into ~238 distinct keys.
हिंदी: Prefix छोटा हो तो index छोटा होता है, पर बहुत छोटा prefix ज़्यादातर rows को एक जैसा बना देता है और index बेकार हो जाता है।
