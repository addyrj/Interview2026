# Query Optimization Q&A

## Important scenario Q&A

**Q. A fast query becomes slow after a large data import. What's your first comparison?**

**A.** Compare plans, cardinality estimates, actual rows and data skew before and after. Refresh statistics only when evidence supports it and verify on representative inputs.

## [Q101. EXPLAIN Plan Reading — Key Columns](../../sql-practice/06-query-optimization/101-explain-plan-reading-key-columns.md)

**Q.**

You get an EXPLAIN for a two-table join. Which columns/nodes do you read first to decide if the plan is healthy, in MySQL and in PostgreSQL?

**A.**

```sql
-- ============================================
-- SETUP — MySQL (verified on MySQL 9.1.0)
-- ============================================

CREATE TABLE customers (
  id   INT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(60) NOT NULL,
  city VARCHAR(30) NOT NULL,
  KEY idx_city (city)
);
CREATE TABLE orders (
  id          INT PRIMARY KEY AUTO_INCREMENT,
  customer_id INT NOT NULL,
  status      VARCHAR(20) NOT NULL,
  amount      DECIMAL(10,2) NOT NULL,
  created_at  DATETIME NOT NULL,
  KEY idx_customer (customer_id)
);
SET SESSION cte_max_recursion_depth = 50000;
INSERT INTO customers (name, city)
WITH RECURSIVE n AS (SELECT 1 i UNION ALL SELECT i+1 FROM n WHERE i < 2000)
SELECT CONCAT('Customer ', i), ELT(i % 5 + 1, 'Pune','Delhi','Mumbai','Bengaluru','Chennai') FROM n;
INSERT INTO orders (customer_id, status, amount, created_at)
WITH RECURSIVE n AS (SELECT 1 i UNION ALL SELECT i+1 FROM n WHERE i < 50000)
SELECT i % 2000 + 1, ELT(i % 4 + 1, 'delivered','shipped','pending','cancelled'),
       10 + (i % 490), TIMESTAMP('2024-01-01') + INTERVAL i MINUTE FROM n;
ANALYZE TABLE customers, orders;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: tabular plan
EXPLAIN SELECT c.name, o.amount
FROM customers c JOIN orders o ON o.customer_id = c.id
WHERE c.city = 'Pune' AND o.status = 'shipped';

-- Step 2: tree plan (shows join order + filters) and Step 3: real timings
EXPLAIN FORMAT=TREE SELECT c.name, o.amount
FROM customers c JOIN orders o ON o.customer_id = c.id WHERE c.city = 'Pune' AND o.status = 'shipped';
EXPLAIN ANALYZE SELECT c.name, o.amount
FROM customers c JOIN orders o ON o.customer_id = c.id WHERE c.city = 'Pune' AND o.status = 'shipped';

-- ============================================
-- EXPECTED OUTPUT (real, MySQL 9.1.0)
-- ============================================
-- Step 1:
-- id | table | type | possible_keys    | key          | key_len | ref       | rows | filtered | Extra
-- 1  | c     | ref  | PRIMARY,idx_city | idx_city     | 122     | const     | 400  | 100.00   | NULL
-- 1  | o     | ref  | idx_customer     | idx_customer | 4       | d101.c.id | 25   | 10.00    | Using where
--   Read top to bottom = join order: customers (driving) -> orders (nested loop, 400 index lookups)
--   key_len 122 = VARCHAR(30) utf8mb4 (30*4+2); filtered 10% = guess for status='shipped'
-- Step 3 (EXPLAIN ANALYZE):
-- -> Nested loop inner join (cost=3587 rows=1012) (actual time=0.115..8.22 rows=2500 loops=1)
--    -> Index lookup on c using idx_city (city='Pune') (rows=400) (actual rows=400 loops=1)
--    -> Filter: (o.status='shipped') (rows=2.53) (actual rows=6.25 loops=400)
--       -> Index lookup on o using idx_customer (customer_id=c.id) (rows=25.3) (actual rows=25 loops=400)
-- Optimizer estimated 1012 result rows, reality was 2500 -> filtered guess was off by ~2.5x.
```

```sql
-- ============================================
-- POSTGRESQL (verified on PGlite = PostgreSQL 18.6)
-- ============================================
-- same tables created with SERIAL / TEXT / generate_series, then:
EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
SELECT c.name, o.amount FROM customers c JOIN orders o ON o.customer_id = c.id
WHERE c.city = 'Pune' AND o.status = 'shipped';
-- Hash Join (cost=31.38..1056.70 rows=2458) (actual rows=2500.00 loops=1)
--   Hash Cond: (o.customer_id = c.id)
--   -> Seq Scan on orders o (rows=12288) (actual rows=12500.00)   Rows Removed by Filter: 37500
--   -> Hash  (Buckets: 1024  Batches: 1  Memory Usage: 22kB)
--       -> Bitmap Heap Scan on customers c -> Bitmap Index Scan on idx_city (actual rows=400)
-- Buffers: shared hit=384      Execution Time: ~6 ms (machine dependent)
-- PostgreSQL chose Hash Join + Seq Scan on orders (25% of rows match status) - a different, equally valid plan.
```

Plans are trees: the driving table and join order come first, and the biggest red flags are full scans on large tables, huge `rows` multipliers, and estimates far from actuals. `ANALYZE` variants execute the query so you compare estimated vs actual rows - the root cause of most bad plans.
हिंदी: Plan एक tree है; बड़े table पर full scan और estimate-बनाम-actual rows का बड़ा अंतर ही असली लाल झंडे हैं।

## [Q102. Full Table Scan — When + How to Fix](../../sql-practice/06-query-optimization/102-full-table-scan-when-and-how-to-fix.md)

**Q.**

EXPLAIN shows `type=ALL` (MySQL) or `Seq Scan` (PostgreSQL). When is a full table scan fine, when is it a problem, and what are the standard fixes?

**A.**

```sql
-- ============================================
-- SETUP — MySQL (verified on MySQL 9.1.0)
-- ============================================

CREATE TABLE orders (
  id          INT PRIMARY KEY AUTO_INCREMENT,
  customer_id INT NOT NULL,
  status      VARCHAR(20) NOT NULL,
  amount      DECIMAL(10,2) NOT NULL,
  created_at  DATETIME NOT NULL
);
SET SESSION cte_max_recursion_depth = 100000;
INSERT INTO orders (customer_id, status, amount, created_at)
WITH RECURSIVE n AS (SELECT 1 i UNION ALL SELECT i+1 FROM n WHERE i < 100000)
SELECT i % 5000 + 1, ELT(i % 4 + 1, 'delivered','shipped','pending','cancelled'),
       10 + (i % 490), TIMESTAMP('2024-01-01') + INTERVAL i MINUTE FROM n;
ANALYZE TABLE orders;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: selective predicate, no index -> scan everything for 20 rows
EXPLAIN ANALYZE SELECT * FROM orders WHERE customer_id = 1234;

-- Step 2: add the index
ALTER TABLE orders ADD KEY idx_customer (customer_id);
ANALYZE TABLE orders;
EXPLAIN ANALYZE SELECT * FROM orders WHERE customer_id = 1234;

-- Step 3: cases where an index EXISTS but the scan remains
ALTER TABLE orders ADD KEY idx_status (status), ADD KEY idx_created (created_at);
ANALYZE TABLE orders;
EXPLAIN SELECT * FROM orders WHERE customer_id + 0 = 1234;               -- (a) expression on column
EXPLAIN SELECT * FROM orders WHERE status <> 'delivered';                -- (b) matches most rows
EXPLAIN SELECT * FROM orders WHERE status = 0;                           -- (c) implicit type conversion
EXPLAIN SELECT * FROM orders WHERE DATE(created_at) = '2024-03-01';      -- (d) function on column
-- Fix for (d): range predicate
EXPLAIN SELECT * FROM orders WHERE created_at >= '2024-03-01' AND created_at < '2024-03-02';

-- ============================================
-- EXPECTED OUTPUT (real, MySQL 9.1.0)
-- ============================================
-- Step 1: Filter (customer_id=1234) -> Table scan on orders rows=100000 (actual ~16.6 ms)  returned 20 rows
-- Step 2: Index lookup on orders using idx_customer (customer_id=1234) rows=20 (actual ~0.03 ms)
-- Step 3a: type=ALL, key=NULL, rows=99900, Extra: Using where
-- Step 3b: type=ALL, possible_keys=idx_status, key=NULL, rows=99900, filtered=98.41
-- Step 3c: type=ALL, possible_keys=idx_status, key=NULL (string column compared to number)
-- Step 3d: type=ALL, key=NULL, rows=99900
-- Fix(d) : type=range, key=idx_created, rows=1440, Extra: Using index condition
```

```sql
-- ============================================
-- POSTGRESQL (verified on PGlite = PostgreSQL 18.6)
-- ============================================
CREATE TABLE orders (id SERIAL PRIMARY KEY, customer_id INT NOT NULL, status TEXT NOT NULL,
                     amount NUMERIC(10,2) NOT NULL, created_at TIMESTAMP NOT NULL);
INSERT INTO orders (customer_id,status,amount,created_at)
SELECT i%5000+1, (ARRAY['delivered','shipped','pending','cancelled'])[i%4+1], 10+(i%490),
       TIMESTAMP '2024-01-01'+i*INTERVAL '1 minute' FROM generate_series(1,100000) i;
ANALYZE orders;
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT * FROM orders WHERE customer_id = 1234;
-- Seq Scan  Filter: (customer_id = 1234)  Rows Removed by Filter: 99980  Buffers: shared hit=736
CREATE INDEX idx_customer ON orders(customer_id);  ANALYZE orders;
-- -> Bitmap Heap Scan + Bitmap Index Scan on idx_customer, actual rows=20, Heap Blocks: exact=20

EXPLAIN SELECT * FROM orders WHERE created_at::date = '2024-03-01';   -- Seq Scan (cast on column)
CREATE INDEX idx_created_date ON orders ((created_at::date));          -- PG fix: expression index
-- -> Index Scan using idx_created_date          (or use the range predicate with idx_created)
EXPLAIN SELECT * FROM orders WHERE customer_id <> 1234;               -- Seq Scan (99,980 of 100,000 rows)
-- WHERE customer_id::text = '1234' (cast on the column) -> Seq Scan; even with enable_seqscan=off the plan
--   stays a Seq Scan marked "Disabled: true", because no index can serve it. (PostgreSQL errors on int = 'text' columns
--   with a mismatched literal type instead of silently converting every row - not run here.)
```

A lookup via B-tree costs O(log n) + matching rows, a scan costs O(n); the optimizer picks the scan only if it estimates a large fraction of rows or finds no usable access path. Making the predicate sargable (column alone on one side, comparable type on the other) is what re-enables the index.
हिंदी: Sargable predicate (column अकेला, function/cast के बिना) ही index को use होने देता है।

## [Q103. Using filesort — When + How to Fix](../../sql-practice/06-query-optimization/103-using-filesort-when-and-how-to-fix.md)

**Q.**

EXPLAIN shows `Using filesort` on `WHERE customer_id = ? ORDER BY created_at DESC LIMIT 10`. What does it mean, when is it acceptable, and how do you remove it? What is the PostgreSQL equivalent?

**A.**

```sql
-- ============================================
-- SETUP — MySQL (verified on MySQL 9.1.0)
-- ============================================

CREATE TABLE orders (
  id          INT PRIMARY KEY AUTO_INCREMENT,
  customer_id INT NOT NULL,
  status      VARCHAR(20) NOT NULL,
  amount      DECIMAL(10,2) NOT NULL,
  created_at  DATETIME NOT NULL,
  KEY idx_customer (customer_id)
);
SET SESSION cte_max_recursion_depth = 100000;
INSERT INTO orders (customer_id, status, amount, created_at)
WITH RECURSIVE n AS (SELECT 1 i UNION ALL SELECT i+1 FROM n WHERE i < 100000)
SELECT i % 500 + 1, ELT(i % 4 + 1, 'delivered','shipped','pending','cancelled'),
       10 + (i % 490), TIMESTAMP('2024-01-01') + INTERVAL i MINUTE FROM n;
ANALYZE TABLE orders;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: filter uses idx_customer, but ORDER BY created_at needs a sort
EXPLAIN SELECT * FROM orders WHERE customer_id = 42 ORDER BY created_at DESC LIMIT 10;
EXPLAIN ANALYZE SELECT * FROM orders WHERE customer_id = 42 ORDER BY created_at DESC LIMIT 10;

-- Step 2: sorting the whole table (nothing to filter on) - unavoidable without an index on amount
EXPLAIN SELECT * FROM orders ORDER BY amount DESC LIMIT 10;

-- Step 3: the fix - composite index (equality column, then sort column)
ALTER TABLE orders ADD KEY idx_cust_created (customer_id, created_at);
ANALYZE TABLE orders;
EXPLAIN SELECT * FROM orders WHERE customer_id = 42 ORDER BY created_at DESC LIMIT 10;
EXPLAIN ANALYZE SELECT * FROM orders WHERE customer_id = 42 ORDER BY created_at DESC LIMIT 10;

-- Step 4: cases that bring the filesort back
EXPLAIN SELECT * FROM orders WHERE customer_id = 42 ORDER BY created_at DESC, amount ASC LIMIT 10;  -- mixed order
EXPLAIN SELECT * FROM orders WHERE customer_id > 490 ORDER BY created_at DESC LIMIT 10;              -- range on 1st col

-- ============================================
-- EXPECTED OUTPUT (real, MySQL 9.1.0)
-- ============================================
-- Step 1: type=ref, key=idx_customer, rows=200, Extra: Using filesort
--   ANALYZE: Limit 10 -> Sort: created_at DESC, limit input to 10 row(s) per chunk
--            (actual time 0.303 ms) -> Index lookup rows=200 (all 200 rows fetched, then sorted)
-- Step 2: type=ALL, rows=99900, Extra: Using filesort   (top-10 heap sort over 100k rows)
-- Step 3: type=ref, key=idx_cust_created, rows=200, Extra: Backward index scan   <- filesort gone
--   ANALYZE: Limit 10 -> Index lookup ... (reverse) actual time 0.0588..0.0602 rows=10 (reads only 10 rows)
-- Step 4a: key=idx_customer, Extra: Using filesort   (DESC + ASC mix not satisfied by an ASC,ASC index)
-- Step 4b: type=range, key=idx_customer, Extra: Using index condition; Using filesort
```

```sql
-- ============================================
-- POSTGRESQL (verified on PGlite = PostgreSQL 18.6)
-- ============================================
-- Same orders table via generate_series, index idx_customer(customer_id):
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT * FROM orders WHERE customer_id=42 ORDER BY created_at DESC LIMIT 10;
-- Limit -> Sort (Sort Key: created_at DESC; Sort Method: top-N heapsort Memory: 18kB)
--          -> Bitmap Heap Scan (rows=200) -> Bitmap Index Scan on idx_customer
CREATE INDEX idx_cust_created ON orders(customer_id, created_at);  ANALYZE orders;
-- -> Limit -> Index Scan Backward using idx_cust_created (actual rows=10)    no Sort node

EXPLAIN (COSTS OFF) SELECT * FROM orders WHERE customer_id=42 ORDER BY created_at DESC, amount ASC LIMIT 10;
-- Limit -> Incremental Sort (Presorted Key: created_at) -> Index Scan Backward   <- PG sorts only small groups

SET work_mem = '64kB';
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT * FROM orders ORDER BY amount DESC, id;
-- Sort Method: external merge  Disk: 4184kB     <- when the sort doesn't fit in work_mem it spills to disk
```

B-tree entries are already ordered by (customer_id, created_at), so after seeking customer 42 the engine just walks the index backward and stops after LIMIT rows. Without it, every matching row is read, sorted in a buffer (spilling to disk if too large), then trimmed.
हिंदी: Index पहले से sorted होता है, इसलिए उसे पीछे से पढ़कर LIMIT पर रुक जाओ; sort की ज़रूरत ही नहीं पड़ती।

## [Q104. Using temporary — When + How to Fix](../../sql-practice/06-query-optimization/104-using-temporary-when-and-how-to-fix.md)

**Q.**

`EXPLAIN` shows `Using temporary` for `GROUP BY` / `DISTINCT` queries. Why does MySQL build a temporary table, how do you avoid it, and how does PostgreSQL handle the same queries?

**A.**

```sql
-- ============================================
-- SETUP — MySQL (verified on MySQL 9.1.0)
-- ============================================

CREATE TABLE orders (
  id          INT PRIMARY KEY AUTO_INCREMENT,
  customer_id INT NOT NULL,
  status      VARCHAR(20) NOT NULL,
  amount      DECIMAL(10,2) NOT NULL,
  created_at  DATETIME NOT NULL
);
SET SESSION cte_max_recursion_depth = 100000;
INSERT INTO orders (customer_id, status, amount, created_at)
WITH RECURSIVE n AS (SELECT 1 i UNION ALL SELECT i+1 FROM n WHERE i < 100000)
SELECT i % 500 + 1, ELT(i % 4 + 1, 'delivered','shipped','pending','cancelled'),
       10 + (i % 490), TIMESTAMP('2024-01-01') + INTERVAL i MINUTE FROM n;
ANALYZE TABLE orders;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: no index on the grouping column
EXPLAIN SELECT customer_id, COUNT(*), SUM(amount) FROM orders GROUP BY customer_id;
EXPLAIN SELECT DISTINCT status FROM orders;
EXPLAIN ANALYZE SELECT customer_id, SUM(amount) s FROM orders GROUP BY customer_id;

-- Step 2: index on (grouping column, aggregated column) -> ordered, covering
ALTER TABLE orders ADD KEY idx_customer_amount (customer_id, amount);
ANALYZE TABLE orders;
EXPLAIN SELECT customer_id, COUNT(*), SUM(amount) FROM orders GROUP BY customer_id;
EXPLAIN ANALYZE SELECT customer_id, SUM(amount) s FROM orders GROUP BY customer_id;

-- Step 3: DISTINCT / low-cardinality group column -> loose index scan
ALTER TABLE orders ADD KEY idx_status (status);
ANALYZE TABLE orders;
EXPLAIN SELECT DISTINCT status FROM orders;

-- Step 4: temp table still needed when ordering by the aggregate
EXPLAIN SELECT customer_id, SUM(amount) s FROM orders GROUP BY customer_id ORDER BY s DESC LIMIT 5;

-- ============================================
-- EXPECTED OUTPUT (real, MySQL 9.1.0)
-- ============================================
-- Step 1a: type=ALL, rows=99900, Extra: Using temporary
-- Step 1b: type=ALL, rows=99900, Extra: Using temporary
-- Step 1c ANALYZE: Table scan on <temporary> rows=500 <- Aggregate using temporary table (30.4 ms)
--                  <- Table scan on orders rows=100000
-- Step 2 : type=index, key=idx_customer_amount, rows=99900, Extra: Using index
--          ANALYZE: Group aggregate: sum(amount) (15.9 ms) <- Covering index scan ... rows=100000
-- Step 3 : type=range, key=idx_status, rows=4, Extra: Using index for group-by     <- loose index scan
-- Step 4 : Extra: Using index; Using temporary; Using filesort    <- ORDER BY an aggregate cannot use an index
```

```sql
-- ============================================
-- POSTGRESQL (verified on PGlite = PostgreSQL 18.6)
-- ============================================
-- Same table via generate_series:
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT customer_id, COUNT(*), SUM(amount) FROM orders GROUP BY customer_id;
-- HashAggregate  Group Key: customer_id  Batches: 1  Memory Usage: 189kB  -> Seq Scan  (no temp table concept)
SET enable_hashagg = off;
-- GroupAggregate -> Sort (Sort Key: customer_id) -> Seq Scan
CREATE INDEX idx_customer_amount ON orders(customer_id) INCLUDE (amount);  ANALYZE orders;  VACUUM orders;
-- GroupAggregate -> Index Only Scan using idx_customer_amount     (sorted input, no Sort node)
RESET enable_hashagg;
-- with hashagg back on, PostgreSQL still preferred HashAggregate + Seq Scan: for 500 groups it is cheaper.
```

Grouping needs equal keys adjacent; an index on the grouping column delivers that for free so MySQL aggregates on the fly (and covering columns avoid table lookups). The 4-value DISTINCT becomes a "loose index scan" that hops between distinct keys instead of reading 100k rows.
हिंदी: Index में same keys पास-पास होते हैं, इसलिए GROUP BY बिना temp table के चल जाता है।

## [Q105. Index Merge — What Is It](../../sql-practice/06-query-optimization/105-index-merge-what-is-it.md)

**Q.**

EXPLAIN shows `type=index_merge` with `Using union(...)` or `Using intersect(...)`. What does it mean, when does the optimizer choose it, and is it a sign of a missing composite index?

**A.**

```sql
-- ============================================
-- SETUP — MySQL (verified on MySQL 9.1.0)
-- ============================================

CREATE TABLE tickets (
  id          INT PRIMARY KEY AUTO_INCREMENT,
  assignee_id INT NOT NULL,
  reporter_id INT NOT NULL,
  priority    TINYINT NOT NULL,
  title       VARCHAR(80) NOT NULL,
  KEY idx_assignee (assignee_id),
  KEY idx_reporter (reporter_id),
  KEY idx_priority (priority)
);
SET SESSION cte_max_recursion_depth = 100000;
INSERT INTO tickets (assignee_id, reporter_id, priority, title)
WITH RECURSIVE n AS (SELECT 1 i UNION ALL SELECT i+1 FROM n WHERE i < 100000)
SELECT (i*7) % 1000 + 1, (i*13) % 1500 + 1, i % 5, CONCAT('Ticket ', i) FROM n;
ANALYZE TABLE tickets;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: OR across two indexed columns -> index_merge union
EXPLAIN SELECT * FROM tickets WHERE assignee_id = 7 OR reporter_id = 9;

-- Step 2: AND of two selective predicates -> index_merge intersection
EXPLAIN SELECT * FROM tickets WHERE assignee_id = 7 AND reporter_id = 91;

-- Step 3: what if the optimizer could not merge? (turn it off for this session to compare)
SET SESSION optimizer_switch = 'index_merge=off';
EXPLAIN ANALYZE SELECT * FROM tickets WHERE assignee_id = 7 OR reporter_id = 9;
SET SESSION optimizer_switch = 'index_merge=on';
EXPLAIN ANALYZE SELECT * FROM tickets WHERE assignee_id = 7 OR reporter_id = 9;

-- Step 4: better plans - composite index for AND, UNION for OR
ALTER TABLE tickets ADD KEY idx_a_r (assignee_id, reporter_id);
ANALYZE TABLE tickets;
EXPLAIN SELECT * FROM tickets WHERE assignee_id = 7 AND reporter_id = 91;
EXPLAIN SELECT * FROM tickets WHERE assignee_id = 7 UNION SELECT * FROM tickets WHERE reporter_id = 9;

-- ============================================
-- EXPECTED OUTPUT (real, MySQL 9.1.0)
-- ============================================
-- Step 1: type=index_merge, key=idx_assignee,idx_reporter, rows=167,
--         Extra: Using union(idx_assignee,idx_reporter); Using where
-- Step 2: type=index_merge, key=idx_reporter,idx_assignee, rows=1,
--         Extra: Using intersect(idx_reporter,idx_assignee); Using where
-- Step 3 (merge off): type=ALL, rows=100147   -> actual time 18.7 ms, scanned 100000 rows for 167 results
--         (merge on):  Deduplicate rows sorted by row ID  -> actual time 0.338 ms
--         (index_merge union is ~55x faster than the scan here; timings machine dependent)
-- Step 4a: type=ref, key=idx_a_r, key_len=8, ref=const,const, rows=1, Extra: NULL
-- Step 4b: id1 PRIMARY ref idx_assignee rows=100 | id2 UNION ref idx_reporter rows=67 | UNION RESULT: Using temporary
-- Also seen: assignee_id BETWEEN 7 AND 30 AND priority=2 -> optimizer skipped merge (type=range, idx_assignee only)
```

```sql
-- ============================================
-- POSTGRESQL (verified on PGlite = PostgreSQL 18.6)
-- ============================================
CREATE TABLE tickets (id SERIAL PRIMARY KEY, assignee_id INT NOT NULL, reporter_id INT NOT NULL,
                      priority SMALLINT NOT NULL, title TEXT NOT NULL);
INSERT INTO tickets (assignee_id, reporter_id, priority, title)
SELECT (i*7)%1000+1, (i*13)%1500+1, i%5, 'Ticket '||i FROM generate_series(1,100000) i;
CREATE INDEX idx_assignee ON tickets(assignee_id);  CREATE INDEX idx_reporter ON tickets(reporter_id);  ANALYZE tickets;

EXPLAIN (COSTS OFF) SELECT * FROM tickets WHERE assignee_id=7 OR reporter_id=9;
-- Bitmap Heap Scan  Recheck Cond: ((assignee_id = 7) OR (reporter_id = 9))
--   -> BitmapOr -> Bitmap Index Scan on idx_assignee, Bitmap Index Scan on idx_reporter
EXPLAIN (COSTS OFF) SELECT * FROM tickets WHERE assignee_id=7 AND reporter_id=91;
-- Bitmap Heap Scan -> BitmapAnd( idx_reporter, idx_assignee )
SET enable_bitmapscan = off;   -- PG: without bitmaps -> Seq Scan (OR can't use a plain index scan)
CREATE INDEX idx_a_r ON tickets(assignee_id, reporter_id);  ANALYZE tickets;
-- AND query -> Index Scan using idx_a_r  Index Cond: ((assignee_id = 7) AND (reporter_id = 91))
```

Each index returns a sorted list of primary keys; union deduplicates them, intersection keeps common ones, and then rows are fetched once (MySQL sort-merges the PKs, PG builds an in-memory bitmap of heap pages). It beats a scan when every predicate is selective.
हिंदी: हर index primary keys की सूची देता है; OR में उन्हें जोड़ा जाता है, AND में common रखा जाता है, फिर rows एक बार पढ़ी जाती हैं।

## [Q106. Optimize COUNT(*) on a Large Table](../../sql-practice/06-query-optimization/106-optimize-count-star-on-large-table.md)

**Q.**

`SELECT COUNT(*) FROM events` is slow on a 300M-row table. Why (MVCC), and what are the options: exact vs approximate counts, counter tables, covering indexes?

**A.**

```sql
-- ============================================
-- SETUP — MySQL (verified on MySQL 9.1.0, 300,000 rows)
-- ============================================

CREATE TABLE events (
  id         BIGINT PRIMARY KEY AUTO_INCREMENT,
  user_id    INT NOT NULL,
  event_type VARCHAR(20) NOT NULL,
  payload    VARCHAR(200) NOT NULL,
  created_at DATETIME NOT NULL,
  KEY idx_user (user_id)
);
SET SESSION cte_max_recursion_depth = 300000;
INSERT INTO events (user_id, event_type, payload, created_at)
WITH RECURSIVE n AS (SELECT 1 i UNION ALL SELECT i+1 FROM n WHERE i < 300000)
SELECT i % 10000 + 1, ELT(i % 3 + 1, 'click','view','purchase'), REPEAT('x',150),
       TIMESTAMP('2024-01-01') + INTERVAL i SECOND FROM n;
ANALYZE TABLE events;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: exact count - how does MySQL do it?
EXPLAIN SELECT COUNT(*) FROM events;
EXPLAIN ANALYZE SELECT COUNT(*) FROM events;

-- Step 2: filtered count with no index -> scan; with an index -> covering index count
EXPLAIN SELECT COUNT(*) FROM events WHERE event_type = 'purchase';
ALTER TABLE events ADD KEY idx_type (event_type);
ANALYZE TABLE events;
EXPLAIN SELECT COUNT(*) FROM events WHERE event_type = 'purchase';

-- Step 3: approximate (instant) count
SELECT table_rows FROM information_schema.tables WHERE table_schema = DATABASE() AND table_name = 'events';
SELECT COUNT(*) FROM events;      -- exact, for comparison

-- Step 4: exact + instant = maintained counter (trigger shown; use app-level/Redis counters at high write rates)
CREATE TABLE row_counters (table_name VARCHAR(64) PRIMARY KEY, row_count BIGINT NOT NULL);
INSERT INTO row_counters SELECT 'events', COUNT(*) FROM events;
CREATE TRIGGER trg_events_ai AFTER INSERT ON events FOR EACH ROW
  UPDATE row_counters SET row_count = row_count + 1 WHERE table_name = 'events';
CREATE TRIGGER trg_events_ad AFTER DELETE ON events FOR EACH ROW
  UPDATE row_counters SET row_count = row_count - 1 WHERE table_name = 'events';
INSERT INTO events (user_id, event_type, payload, created_at) VALUES (1, 'click', 'p', NOW());
DELETE FROM events WHERE id IN (1, 2);
SELECT row_count FROM row_counters WHERE table_name = 'events';
SELECT COUNT(*) FROM events;

-- ============================================
-- EXPECTED OUTPUT (real, MySQL 9.1.0)
-- ============================================
-- Step 1: type=index, key=idx_user (smallest secondary index), rows=296219, Extra: Using index
--         ANALYZE: "Count rows in events (actual time=19.3 ms)"   <- MySQL 9.1 reports a dedicated "Count rows" node
-- Step 2: before index: type=ALL, Using where, rows=296219 | after: type=ref, key=idx_type, Using index
-- Step 3: table_rows = 296219 (estimate)  vs  COUNT(*) = 300000 (exact)
-- Step 4: row_count = 299999  and  COUNT(*) = 299999   (+1 insert, -2 deletes)
-- Also: COUNT(1) = same plan as COUNT(*) (Using index); COUNT(payload) -> type=ALL (must check NULLs in a non-indexed column)
```

```sql
-- ============================================
-- POSTGRESQL (verified on PGlite = PostgreSQL 18.6)
-- ============================================
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT COUNT(*) FROM events;
-- Aggregate -> Seq Scan on events (actual rows=300000)       <- before VACUUM
VACUUM events;            -- builds the visibility map
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT COUNT(*) FROM events;
-- Aggregate -> Index Only Scan using idx_user  Heap Fetches: 0   <- visibility map makes it index-only

SELECT reltuples::bigint AS estimate FROM pg_class WHERE relname = 'events';   -- 300000 (after ANALYZE/autovacuum)
-- Large tables: planner estimate of a filtered count (not run here):
--   EXPLAIN (FORMAT JSON) SELECT 1 FROM events WHERE user_id = 77;   -> read "Plan Rows"
-- Counter table + trigger (plpgsql) verified: after +1 insert, -2 deletes -> counter 299999 = COUNT(*) 299999
-- Caveat: a single counter row serializes concurrent writers (row lock hot spot).
```

COUNT(*) only needs row presence, so the engine reads the narrowest index (fewer pages) instead of the clustered table; statistics (`table_rows`, `reltuples`) give an O(1) estimate; a counter turns the count into a point lookup at the price of extra write work.
हिंदी: सबसे छोटा index scan करो, अनुमान चाहिए तो statistics लो, और exact + तेज़ चाहिए तो counter table maintain करो।

## [Q107. Optimize Pagination on a Large Table](../../sql-practice/06-query-optimization/107-optimize-pagination-on-large-table.md)

**Q.**

`LIMIT 20 OFFSET 250000` gets slower the deeper the page. Why, and how do you paginate a 300k+ row `products` table efficiently? Cover keyset (seek) pagination, the deferred-join trick, and a MySQL pitfall with row-value comparisons.

**A.**

```sql
-- ============================================
-- SETUP — MySQL (verified on MySQL 9.1.0, 300,000 rows)
-- ============================================

CREATE TABLE products (
  id          INT PRIMARY KEY AUTO_INCREMENT,
  name        VARCHAR(80) NOT NULL,
  category_id INT NOT NULL,
  price       DECIMAL(10,2) NOT NULL,
  description VARCHAR(300) NOT NULL,
  created_at  DATETIME NOT NULL,
  KEY idx_created_id (created_at, id)       -- sort key + unique tiebreaker
);
SET SESSION cte_max_recursion_depth = 300000;
INSERT INTO products (name, category_id, price, description, created_at)
WITH RECURSIVE n AS (SELECT 1 i UNION ALL SELECT i+1 FROM n WHERE i < 300000)
SELECT CONCAT('Product ', i), i % 50 + 1, 5 + (i % 995), REPEAT('d',200),
       TIMESTAMP('2023-01-01') + INTERVAL i MINUTE FROM n;
ANALYZE TABLE products;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: OFFSET pagination - page 1 vs page 12,501
EXPLAIN ANALYZE SELECT id, name, price FROM products ORDER BY created_at DESC, id DESC LIMIT 20 OFFSET 0;
EXPLAIN ANALYZE SELECT id, name, price FROM products ORDER BY created_at DESC, id DESC LIMIT 20 OFFSET 250000;

-- Step 2: the cursor = last row of the previous page
SELECT id, created_at FROM products ORDER BY created_at DESC, id DESC LIMIT 3 OFFSET 250019;
--   49981 | 2023-02-04 17:01:00 (last row of page) -> next page starts AFTER (2023-02-04 17:01:00, 49981)

-- Step 3a: keyset with a ROW VALUE comparison - looks right, but MySQL scans!
EXPLAIN ANALYZE SELECT id, name, price FROM products
WHERE (created_at, id) < ('2023-02-04 17:01:00', 49981)
ORDER BY created_at DESC, id DESC LIMIT 20;

-- Step 3b: same logic, expanded - MySQL can range-scan this
EXPLAIN ANALYZE SELECT id, name, price FROM products
WHERE created_at < '2023-02-04 17:01:00' OR (created_at = '2023-02-04 17:01:00' AND id < 49981)
ORDER BY created_at DESC, id DESC LIMIT 20;

-- Step 3c: also fine, even better for the range bound
SELECT id, name, price FROM products
WHERE created_at <= '2023-02-04 17:01:00' AND (created_at < '2023-02-04 17:01:00' OR id < 49981)
ORDER BY created_at DESC, id DESC LIMIT 3;

-- Step 4: deferred join - keeps OFFSET but reads only the narrow index, then fetches 20 full rows
EXPLAIN ANALYZE SELECT p.id, p.name, p.price
FROM products p
JOIN (SELECT id FROM products ORDER BY created_at DESC, id DESC LIMIT 20 OFFSET 250000) x ON x.id = p.id
ORDER BY p.created_at DESC, p.id DESC;

-- ============================================
-- EXPECTED OUTPUT (real, MySQL 9.1.0; timings vary by machine)
-- ============================================
-- Step 1 OFFSET 0     : Index scan on products using idx_created_id (reverse) rows=20,  actual 0.04 ms
-- Step 1 OFFSET 250000: Limit/Offset 20/250000 <- Sort (limit input to 250020 rows) <- Table scan rows=300000
--                       actual ~162 ms   (the optimizer chose scan+sort, not the index)
-- Step 3a (row value) : Filter (created_at,id) < (...) over "Index scan ... (reverse)" read 250,040 rows, ~218 ms
-- Step 3b (expanded)  : Index range scan over (created_at < ...) OR (created_at = ... AND id < 49981) (reverse)
--                       actual 0.101..0.103 ms rows=20
-- Step 3c             : 49980 | Product 49980 | 235.00  /  49979 | Product 49979 | 234.00  /  49978 | Product 49978 | 233.00
-- Step 4 (deferred)   : Covering index scan ... rows=250020 then 20 PK lookups, actual ~52 ms  (3x faster than Step 1, still O(offset))
```

```sql
-- ============================================
-- POSTGRESQL (verified on PGlite = PostgreSQL 18.6)
-- ============================================
-- OFFSET: Limit -> Index Scan Backward using idx_created_id (actual rows=250020)   <- walks 250k entries
-- Keyset with row value - PostgreSQL handles it natively as an index condition:
SELECT id, name, price FROM products
WHERE (created_at, id) < ('2023-02-04 17:01:00', 49981)
ORDER BY created_at DESC, id DESC LIMIT 20;
-- Limit -> Index Scan Backward using idx_created_id (actual rows=20)
--   Index Cond: (ROW(created_at, id) < ROW('2023-02-04 17:01:00', 49981))      <- no filter, real seek
-- first rows: 49980 | Product 49980 | 235.00 ; 49979 | 234.00 ; 49978 | 233.00   (identical to MySQL)
```

The keyset predicate turns "skip N rows" into a B-tree seek to the last-seen key followed by 20 reads, independent of page depth; (created_at, id) makes the order total so no rows are skipped or repeated. MySQL's optimizer only applies the seek when the condition is written in expanded boolean form.
हिंदी: Keyset में गहराई मायने नहीं रखती क्योंकि सीधे आखिरी key पर seek होता है; MySQL में row-value की जगह expanded OR/AND लिखो।

## [Q108. N+1 Query Problem — Detection and Fix](../../sql-practice/06-query-optimization/108-n-plus-1-problem.md)

**Q.**

What is the N+1 query problem? How do you detect it? Show the fix in raw SQL and in an ORM (Sequelize / Prisma). What is the JOIN + aggregate pattern?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE users (
  id    INT PRIMARY KEY AUTO_INCREMENT,
  name  VARCHAR(100),
  email VARCHAR(255)
);

CREATE TABLE orders (
  id         INT PRIMARY KEY AUTO_INCREMENT,
  user_id    INT NOT NULL,
  amount     DECIMAL(10,2),
  status     VARCHAR(20),
  created_at DATETIME,
  FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX idx_orders_user ON orders(user_id);

-- ============================================
-- THE N+1 PROBLEM (Raw SQL version)
-- ============================================

-- ❌ BAD CODE PATTERN (what naive code does):

-- Step 1: 1 query to get all users
SELECT id, name, email FROM users LIMIT 100;
-- Returns 100 users (N = 100)

-- Step 2: For EACH user in the loop, run a separate query:
SELECT COUNT(*), SUM(amount) FROM orders WHERE user_id = 1;
SELECT COUNT(*), SUM(amount) FROM orders WHERE user_id = 2;
SELECT COUNT(*), SUM(amount) FROM orders WHERE user_id = 3;
-- ... 100 more queries ...
SELECT COUNT(*), SUM(amount) FROM orders WHERE user_id = 100;

-- Total: 1 + 100 = 101 queries
-- At N=10000 users → 10,001 queries!
-- Each query: network round-trip + DB parse + index lookup = ~5-10ms
-- Total: 10,000 × 10ms = 100 seconds! 🔥

-- ============================================
-- FIX 1: JOIN + AGGREGATE (1 query instead of N+1)
-- ============================================

-- ✅ GOOD: Single query with LEFT JOIN + GROUP BY
SELECT
  u.id,
  u.name,
  u.email,
  COUNT(o.id)     AS order_count,
  COALESCE(SUM(o.amount), 0) AS total_spent,
  MAX(o.created_at) AS last_order_date
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
GROUP BY u.id, u.name, u.email
LIMIT 100;

-- EXPLAIN: 1 query, idx_orders_user used for JOIN
-- Total: 1 query, ~10ms vs 1000+ queries × 10ms = 10+ seconds
-- LEFT JOIN ensures users with no orders are included (order_count = 0)

-- Why COUNT(o.id) instead of COUNT(*)?
-- COUNT(*) counts all rows including NULLs (when user has no orders, LEFT JOIN returns NULL row)
-- COUNT(o.id) counts only non-NULL ids → correctly returns 0 for users with no orders

-- ============================================
-- FIX 2: IN-CLAUSE BATCH LOAD
-- ============================================

-- When you can't use a JOIN (e.g., data from different services):
-- Step 1: load users (1 query)
SELECT id, name FROM users LIMIT 100;
-- Get ids: [1, 2, 3, ..., 100]

-- Step 2: load ALL related orders in ONE query (not 100 separate queries)
SELECT user_id, COUNT(*) AS order_count, SUM(amount) AS total
FROM orders
WHERE user_id IN (1, 2, 3, ..., 100)  -- all ids from step 1
GROUP BY user_id;

-- Step 3: In application code — merge by user_id:
-- ordersByUser = Map<userId, {count, total}>
-- users.forEach(u => u.orderSummary = ordersByUser.get(u.id))

-- Total: 2 queries instead of 101! ✅

-- ============================================
-- FIX 3: SUBQUERY IN SELECT (simple but can be slow)
-- ============================================

SELECT
  u.id,
  u.name,
  (SELECT COUNT(*) FROM orders WHERE user_id = u.id) AS order_count,
  (SELECT SUM(amount) FROM orders WHERE user_id = u.id) AS total_spent
FROM users u
LIMIT 100;

-- Correlated subquery: runs once per user = still N+1 queries internally!
-- Optimizer may or may not optimize this to a single scan
-- Better than application-level N+1 (one DB round-trip) but still O(N)
-- Use only for small N or when JOIN is too complex

-- ============================================
-- ORM PATTERNS — SEQUELIZE (NODE.JS)
-- ============================================

/*
// ❌ N+1 in Sequelize:
const users = await User.findAll({ limit: 100 });
for (const user of users) {
  const orders = await Order.findAll({ where: { userId: user.id } });
  // ← 1 query per user = N+1!
  user.dataValues.orders = orders;
}

// ✅ Fix: Eager loading with include
const users = await User.findAll({
  limit: 100,
  include: [{
    model: Order,
    attributes: ['id', 'amount', 'status'],
    required: false  // LEFT JOIN (include users with no orders)
  }]
});
// Sequelize generates: SELECT users.*, orders.* FROM users LEFT JOIN orders ON ...
// 1 query! ✅

// ✅ Fix: include with separate batch query (for large child datasets)
const users = await User.findAll({
  limit: 100,
  include: [{
    model: Order,
    separate: true,  // ← generates: SELECT * FROM orders WHERE user_id IN (...)
    attributes: ['id', 'amount']
  }]
});
// 2 queries: 1 for users, 1 batched for all orders ✅
// Use separate:true when N children per parent is large (avoids huge JOIN result)
*/

-- ============================================
-- ORM PATTERNS — PRISMA (NODE.JS)
-- ============================================

/*
// ❌ N+1 in Prisma:
const users = await prisma.user.findMany({ take: 100 });
for (const user of users) {
  const count = await prisma.order.count({ where: { userId: user.id } });
  // ← 1 query per user!
}

// ✅ Fix: include (eager loading)
const users = await prisma.user.findMany({
  take: 100,
  include: {
    orders: {
      select: { id: true, amount: true, status: true }
    }
  }
});
// Prisma generates: 2 queries (SELECT users THEN SELECT orders WHERE user_id IN (...))
// Prisma always uses the "batch" strategy for relations — avoids huge JOINs ✅

// ✅ Fix: Use _count for just the count (even more efficient)
const users = await prisma.user.findMany({
  take: 100,
  include: {
    _count: { select: { orders: true } }  // ← one extra COUNT query
  }
});
// users[0]._count.orders = 5
*/

-- ============================================
-- DETECTING N+1 IN PRODUCTION
-- ============================================

-- MySQL: Enable slow query log + general query log temporarily
-- Set: general_log = ON, general_log_file = '/tmp/mysql-general.log'
-- Look for patterns: same query with different parameter values repeated N times:
-- SELECT * FROM orders WHERE user_id = 1
-- SELECT * FROM orders WHERE user_id = 2
-- (repeating 100 times = N+1!)

-- PgSQL: pg_stat_statements — find queries with high call count:
SELECT query, calls, mean_exec_time, total_exec_time
FROM pg_stat_statements
WHERE query LIKE '%orders%'
ORDER BY calls DESC
LIMIT 10;
-- If "SELECT ... WHERE user_id = $1" called 100,000 times = N+1 pattern!

-- Application level: APM tools (DataDog, New Relic, Sentry Performance)
-- Show "N+1 detected: 100 identical queries differing only by parameter"
-- Identify the source code location

-- ============================================
-- WHEN TO USE EACH FIX
-- ============================================

/*
Scenario                                  → Fix
──────────────────────────────────────────────────────
Simple parent + child aggregation          → JOIN + GROUP BY (1 query)
Parent + children (flat list, not aggregate) → ORM eager load / batch IN query
Different services (can't JOIN)            → Batch load with IN clause
Small N (< 10 parents)                     → N+1 is OK (10 queries is fine)
Complex per-row calculation                → CTE + window function
Real-time dashboard aggregation            → Materialized view + refresh
*/
```

N+1 happens because code iterates parent records and issues a new query per record — each query has overhead from network round-trips, connection pool acquisition, and query parsing. The JOIN + GROUP BY fix collapses N queries into one, letting the database engine apply indexes once across all data. The batch IN query fix is the right choice when JOINs aren't possible — two round-trips instead of N+1.
हिंदी: N+1 में प्रत्येक record के लिए separate query = N×overhead। JOIN+GROUP BY = 1 query में सब। Batch IN = 2 queries।

## [Q109. Slow Query Diagnosis — Step-by-Step Workflow](../../sql-practice/06-query-optimization/109-slow-query-diagnosis.md)

**Q.**

A production query suddenly becomes slow. Walk through your complete diagnosis and fix workflow. How do you find slow queries, read the execution plan, apply fixes, and verify improvement?

**A.**

```sql
-- ============================================
-- STEP 1: FIND THE SLOW QUERY
-- ============================================

-- MYSQL: Enable slow query log
-- In my.cnf or SET globally:
SET GLOBAL slow_query_log = 'ON';
SET GLOBAL long_query_time = 1;          -- log queries > 1 second
SET GLOBAL log_queries_not_using_indexes = 'ON';  -- also log no-index queries
SET GLOBAL slow_query_log_file = '/var/log/mysql/slow.log';

-- Analyze slow log with mysqldumpslow:
-- mysqldumpslow -s t -t 10 /var/log/mysql/slow.log
-- -s t = sort by total time, -t 10 = top 10 queries

-- MySQL performance_schema:
SELECT DIGEST_TEXT AS query,
  COUNT_STAR AS executions,
  ROUND(AVG_TIMER_WAIT / 1e12, 3) AS avg_seconds,
  ROUND(SUM_TIMER_WAIT / 1e12, 3) AS total_seconds
FROM performance_schema.events_statements_summary_by_digest
ORDER BY SUM_TIMER_WAIT DESC
LIMIT 10;

-- POSTGRESQL: pg_stat_statements (most powerful):
-- Enable in postgresql.conf:
-- shared_preload_libraries = 'pg_stat_statements'
-- pg_stat_statements.track = all

CREATE EXTENSION IF NOT EXISTS pg_stat_statements;

SELECT
  LEFT(query, 100) AS query_preview,
  calls,
  ROUND(mean_exec_time::numeric, 2) AS avg_ms,
  ROUND(total_exec_time::numeric / 1000, 2) AS total_seconds,
  ROUND((100 * total_exec_time / SUM(total_exec_time) OVER ())::numeric, 2) AS pct_total_time,
  rows / NULLIF(calls, 0) AS avg_rows
FROM pg_stat_statements
ORDER BY total_exec_time DESC
LIMIT 20;

-- Look for: high avg_ms (slow per call), OR high total_seconds (called many times × moderate time)
-- Reset statistics after fixes: SELECT pg_stat_statements_reset();

-- ============================================
-- STEP 2: REPRODUCE AND EXPLAIN ANALYZE
-- ============================================

-- The slow query (example):
SELECT u.id, u.name, u.email, COUNT(o.id) AS order_count
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
WHERE u.created_at > '2024-01-01'
  AND o.status = 'completed'
GROUP BY u.id, u.name, u.email
ORDER BY order_count DESC
LIMIT 20;

-- Run EXPLAIN ANALYZE:
-- PgSQL:
EXPLAIN (ANALYZE, BUFFERS, FORMAT TEXT)
SELECT u.id, u.name, u.email, COUNT(o.id) AS order_count
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
WHERE u.created_at > '2024-01-01'
  AND o.status = 'completed'
GROUP BY u.id, u.name, u.email
ORDER BY order_count DESC
LIMIT 20;

-- Sample SLOW output:
-- Limit  (cost=82943..82943 rows=20) (actual time=3842..3843 rows=20 loops=1)
--   ->  Sort  (cost=82943..83043) (actual time=3842..3842 rows=20 loops=1)
--         Sort Key: (count(o.id)) DESC
--         Sort Method: top-N heapsort  Memory: 27kB
--         ->  HashAggregate  (cost=82443..82543) (actual time=3801..3830 rows=45000)
--               ->  Hash Right Join  (cost=18000..82343)
--                     (actual time=500..3756 rows=180000 loops=1)
--                     Hash Cond: (o.user_id = u.id)
--                     Buffers: shared hit=234 read=5823  ← 5823 DISK READS!
--                     ->  Seq Scan on orders           ← FULL SCAN (no index used!)
--                           Filter: ((status)::text = 'completed'::text)
--                           Rows Removed by Filter: 820000  ← 820K rows scanned, 180K kept
--                     ->  Hash  (cost=14000..14000 rows=50000)
--                           ->  Seq Scan on users
--                                 Filter: (created_at > '2024-01-01')
--                                 Rows Removed by Filter: 10000
-- Execution Time: 3843ms  ← 3.8 SECONDS!

-- ============================================
-- STEP 3: IDENTIFY BOTTLENECK
-- ============================================

/*
Reading the plan (bottom-up — innermost nodes first):

NODE 1 — Seq Scan on orders (PROBLEM #1):
  Filter: status = 'completed'
  Rows Removed by Filter: 820,000  ← scans ALL orders, discards 82%!
  Buffers: read=5823 ← disk reads (not in cache)
  FIX: index on orders(status) or composite index

NODE 2 — Seq Scan on users:
  Filter: created_at > '2024-01-01'
  Rows Removed by Filter: 10,000
  FIX: index on users(created_at)

NODE 3 — HashAggregate:
  rows=45000 estimate but actual rows might vary
  Check: are GROUP BY columns indexed? Not an issue here — aggregation is necessary

NODE 4 — Sort (top-N heapsort):
  Sort Key: count(o.id) DESC
  This is ORDER BY on an aggregated value — hard to index
  But with LIMIT 20, heapsort is efficient for top-N → OK

Key metrics:
  ← Execution time: 3843ms = BAD (target < 100ms)
  ← shared read = 5823: too many disk reads (data not cached)
  ← Rows Removed by Filter: 820,000 → index needed!
*/

-- ============================================
-- STEP 4: APPLY FIXES
-- ============================================

-- FIX 1: Add indexes (PgSQL — CONCURRENTLY for zero downtime):
CREATE INDEX CONCURRENTLY idx_orders_status ON orders(status);
CREATE INDEX CONCURRENTLY idx_users_created ON users(created_at);

-- Better: composite index pushing status + user_id into one lookup:
CREATE INDEX CONCURRENTLY idx_orders_status_user ON orders(status, user_id);
-- Now: WHERE status = 'completed' + JOIN on user_id = both in one index!

-- MySQL:
CREATE INDEX idx_orders_status_user ON orders(status, user_id);
CREATE INDEX idx_users_created ON users(created_at);

-- FIX 2: Update statistics (in case estimates are wrong):
-- PgSQL:
ANALYZE users;
ANALYZE orders;
-- MySQL:
ANALYZE TABLE users, orders;

-- FIX 3: Query rewrite — the LEFT JOIN with WHERE on right table is effectively INNER JOIN:
-- WHERE o.status = 'completed' filters out NULL rows from LEFT JOIN → equivalent to INNER JOIN
-- Make it explicit (helps optimizer):
SELECT u.id, u.name, u.email, COUNT(o.id) AS order_count
FROM users u
INNER JOIN orders o ON u.id = o.user_id AND o.status = 'completed'  -- JOIN condition!
WHERE u.created_at > '2024-01-01'
GROUP BY u.id, u.name, u.email
ORDER BY order_count DESC
LIMIT 20;
-- Moving o.status = 'completed' to ON clause (not WHERE) is semantically cleaner for INNER JOIN

-- ============================================
-- STEP 5: VERIFY IMPROVEMENT
-- ============================================

-- Run EXPLAIN ANALYZE again after indexes:
EXPLAIN (ANALYZE, BUFFERS, FORMAT TEXT)
SELECT u.id, u.name, u.email, COUNT(o.id) AS order_count
FROM users u
INNER JOIN orders o ON u.id = o.user_id AND o.status = 'completed'
WHERE u.created_at > '2024-01-01'
GROUP BY u.id, u.name, u.email
ORDER BY order_count DESC
LIMIT 20;

-- Expected FAST output:
-- Limit  (cost=1234..1235 rows=20) (actual time=45..45 rows=20 loops=1)
--   ->  Sort  (actual time=45..45 rows=20 loops=1)
--         ->  HashAggregate (actual time=40..44 rows=12000 loops=1)
--               ->  Hash Join (actual time=2..35 rows=180000 loops=1)
--                     ->  Index Scan using idx_orders_status_user on orders
--                           Index Cond: (status = 'completed')
--                           Buffers: shared hit=1823 read=0  ← ALL FROM CACHE!
--                     ->  Bitmap Heap Scan on users
--                           Bitmap Index Scan on idx_users_created
-- Execution Time: 45ms  ← from 3843ms to 45ms! (85× improvement)

-- ============================================
-- COMMON BOTTLENECK PATTERNS & FIXES
-- ============================================

/*
PATTERN                 | SYMPTOM IN EXPLAIN              | FIX
────────────────────────┼─────────────────────────────────┼──────────────────────────
Missing index           | Seq Scan on large table         | CREATE INDEX CONCURRENTLY
Post-index filter       | Rows Removed by Filter: large # | Add filter col to composite index
No covering index       | "Index Scan" (not Index Only)   | Add missing cols to index
Filesort / disk sort    | Sort Method: external merge     | Index on ORDER BY columns
                        | Memory: 0kB (spill to disk)     | Or: increase work_mem
Stale statistics        | rows estimate >> actual rows    | ANALYZE table
Wrong join order        | Small table on wrong side       | SET enable_hashjoin=off to debug
                        |                                 | Or: SET join_collapse_limit
Correlated subquery     | "SubPlan" in explain            | Rewrite as JOIN or window fn
N+1 pattern             | Same query called N times       | Batch with IN or JOIN
Missing FK index (PgSQL)| Seq Scan on child for DELETE    | Index on FK column (PgSQL!)
                        | (PgSQL doesn't auto-index FKs!) |
Large result set        | High rows count on all nodes    | Add more specific WHERE clauses
                        |                                 | Paginate, add LIMIT
*/

-- ============================================
-- MYSQL-SPECIFIC DIAGNOSTIC TOOLS
-- ============================================

-- Show currently running queries (find what's blocking):
SHOW PROCESSLIST;
-- Or: SELECT * FROM information_schema.PROCESSLIST WHERE TIME > 5;

-- Show index usage:
SELECT TABLE_NAME, INDEX_NAME, SEQ_IN_INDEX, COLUMN_NAME, CARDINALITY
FROM information_schema.STATISTICS
WHERE TABLE_SCHEMA = 'mydb' AND TABLE_NAME = 'orders'
ORDER BY TABLE_NAME, INDEX_NAME, SEQ_IN_INDEX;

-- Show unused indexes:
SELECT * FROM sys.schema_unused_indexes
WHERE object_schema = 'mydb';

-- Show redundant indexes:
SELECT * FROM sys.schema_redundant_indexes WHERE table_schema = 'mydb';

-- ============================================
-- POSTGRESQL-SPECIFIC DIAGNOSTIC TOOLS
-- ============================================

-- Find tables with stale statistics:
SELECT schemaname, tablename, n_live_tup, n_dead_tup,
  last_analyze, last_autoanalyze
FROM pg_stat_user_tables
WHERE n_dead_tup > 10000
ORDER BY n_dead_tup DESC;

-- Find missing indexes (tables with lots of sequential scans):
SELECT relname AS table, seq_scan, idx_scan,
  ROUND(100.0 * idx_scan / NULLIF(seq_scan + idx_scan, 0), 2) AS idx_pct
FROM pg_stat_user_tables
WHERE seq_scan > 1000
ORDER BY seq_scan DESC
LIMIT 20;
-- Tables with high seq_scan and low idx_pct are good candidates for new indexes

-- Check index bloat:
SELECT indexname, pg_size_pretty(pg_relation_size(indexname::regclass)) AS size
FROM pg_indexes WHERE tablename = 'orders'
ORDER BY pg_relation_size(indexname::regclass) DESC;

-- Active queries with wait events (blocking?):
SELECT pid, state, wait_event_type, wait_event,
  NOW() - query_start AS duration, query
FROM pg_stat_activity
WHERE state != 'idle'
ORDER BY duration DESC;
```

The workflow is: observe (slow log / pg_stat_statements) → understand (EXPLAIN ANALYZE, reading bottom-up) → hypothesize (index missing, stale stats, N+1) → fix (index, rewrite, ANALYZE) → verify (re-run EXPLAIN, compare times). The most impactful fixes are usually adding a composite index that covers both the WHERE filter and JOIN key, converting correlated subqueries to JOINs, and keeping statistics fresh.
हिंदी: Observe → understand → hypothesize → fix → verify। Most impactful fix = composite index (WHERE + JOIN key दोनों)। Correlated subquery → JOIN। Statistics fresh रखो।

## [Q110. Query Rewrite: Correlated Subquery → Window Function](../../sql-practice/06-query-optimization/110-query-rewrite-correlated-subquery-to-window-function.md)

**Q.**

Find employees paid more than their department's average salary. The obvious correlated subquery re-runs an aggregate for every employee. Rewrite it with a window function and compare plans and timings in MySQL and PostgreSQL.

**A.**

```sql
-- ============================================
-- SETUP — MySQL (verified on MySQL 9.1.0)
-- ============================================

CREATE TABLE employees (
  id      INT PRIMARY KEY AUTO_INCREMENT,
  name    VARCHAR(40) NOT NULL,
  dept_id INT NOT NULL,
  salary  DECIMAL(10,2) NOT NULL,
  KEY idx_dept (dept_id)
);
SET SESSION cte_max_recursion_depth = 30000;
INSERT INTO employees (name, dept_id, salary)
WITH RECURSIVE n AS (SELECT 1 i UNION ALL SELECT i+1 FROM n WHERE i < 30000)
SELECT CONCAT('Emp ', i), i % 300 + 1, 30000 + (i * 7919) % 90000 FROM n;   -- 300 depts x 100 employees
ANALYZE TABLE employees;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: SLOW - correlated subquery in WHERE (runs 30,000 times)
SELECT e.id, e.dept_id, e.salary
FROM employees e
WHERE e.salary > (SELECT AVG(x.salary) FROM employees x WHERE x.dept_id = e.dept_id);

-- Step 2: FAST - window function computes the average once per partition
SELECT id, dept_id, salary
FROM (
  SELECT id, dept_id, salary,
         AVG(salary) OVER (PARTITION BY dept_id) AS dept_avg    -- one pass, sorted by dept_id
  FROM employees
) t
WHERE salary > dept_avg;

-- Step 3: prove both return the same rows, then compare plans
SELECT COUNT(*) FROM employees e WHERE e.salary > (SELECT AVG(x.salary) FROM employees x WHERE x.dept_id = e.dept_id);
SELECT COUNT(*) FROM (SELECT salary, AVG(salary) OVER (PARTITION BY dept_id) AS dept_avg FROM employees) t WHERE salary > dept_avg;
EXPLAIN ANALYZE SELECT e.id, e.dept_id, e.salary FROM employees e
WHERE e.salary > (SELECT AVG(x.salary) FROM employees x WHERE x.dept_id = e.dept_id);
EXPLAIN ANALYZE SELECT id, dept_id, salary FROM (
  SELECT id, dept_id, salary, AVG(salary) OVER (PARTITION BY dept_id) AS dept_avg FROM employees) t
WHERE salary > dept_avg;

-- ============================================
-- EXPECTED OUTPUT (real, MySQL 9.1.0)
-- ============================================
-- Step 3 counts: 14998 and 14998   (identical)
-- Step 1 plan: Filter (e.salary > (select #2)) actual time=0.559..1942 ms rows=14998
--                -> Table scan on e (30000 rows)
--                -> Select #2 (subquery in condition; dependent) Aggregate avg(x.salary) loops=30000
--                     -> Index lookup on x using idx_dept (dept_id = e.dept_id) rows=100 loops=30000
-- Step 2 plan: Filter (t.salary > t.dept_avg) actual time=29.1..32.4 ms rows=14998
--                -> Materialize -> Window aggregate with buffering: avg(salary) OVER (PARTITION BY dept_id)
--                   -> Sort: dept_id -> Table scan on employees
--   ~1942 ms vs ~32 ms  (about 60x faster; absolute times are machine dependent)
```

```sql
-- ============================================
-- POSTGRESQL (verified on PGlite = PostgreSQL 18.6; same data via generate_series)
-- ============================================
-- Correlated version: Seq Scan on employees  Filter: (salary > (SubPlan 1))
--   SubPlan 1: Aggregate loops=30000 -> Bitmap Heap Scan on employees x (rows=100, loops=30000) -> idx_dept
--   Rows Removed by Filter: 15002;  Heap Blocks: exact=3000000  (3 million page visits!)
-- Window version:   Subquery Scan on t  Filter: (t.salary > t.dept_avg)
--   -> WindowAgg  Window: w1 AS (PARTITION BY dept_id)  Storage: Memory 20kB
--      -> Index Scan using idx_dept on employees (actual rows=30000)   (already ordered by dept_id: no Sort)
-- Both return 14998 rows. PostgreSQL also does NOT decorrelate this subquery automatically.
```

The window plan reads the table once, sorts/partitions by dept_id, and streams the running aggregate - O(n log n) vs O(n x group size) index lookups for the subquery. Because a window function cannot appear in WHERE, the outer query (derived table/CTE) applies the filter.
हिंदी: Window plan table को एक बार पढ़ता है; WHERE में window function नहीं चलता, इसलिए बाहर वाली query में filter करो।

## [Q111. MySQL Slow Query Log Setup](../../sql-practice/06-query-optimization/111-mysql-slow-query-log-setup.md)

**Q.**

Production API is slow at peak hours and nobody knows which queries are responsible. How do you enable the MySQL slow query log, decide what counts as "slow", read it, and find the top offenders without restarting the server?

**A.**

```sql
-- Verified on MySQL 9.1.0 (same variables exist in 5.7 / 8.0)

-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE DATABASE IF NOT EXISTS shop;
USE shop;

CREATE TABLE orders (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  customer_id INT,
  amount      DECIMAL(10,2),
  created_at  DATETIME
);

INSERT INTO orders (customer_id, amount, created_at) VALUES
  (1, 10.00, '2024-01-01'),
  (2, 20.00, '2024-01-02'),
  (3, 30.00, '2024-01-03');

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: inspect current settings (defaults: OFF, 10 sec, FILE)
SHOW VARIABLES WHERE Variable_name IN
  ('slow_query_log','long_query_time','log_output',
   'log_queries_not_using_indexes','slow_query_log_file');

-- Step 2: enable at runtime (no restart). Needs SUPER / SYSTEM_VARIABLES_ADMIN.
SET GLOBAL slow_query_log   = 'ON';
SET GLOBAL long_query_time  = 0.2;     -- seconds, fractions allowed
SET GLOBAL log_output       = 'TABLE'; -- 'FILE' (default) or 'TABLE' or 'FILE,TABLE'
SET GLOBAL log_queries_not_using_indexes = 'ON';  -- noisy! use with min_examined_row_limit
SET GLOBAL min_examined_row_limit = 0;

-- Step 3: generate a slow query and an unindexed query
SELECT SLEEP(0.5);                              -- slow: 0.5s > 0.2s
SELECT * FROM orders WHERE customer_id = 2;     -- fast but full scan (no index)

-- Step 4: read the log (TABLE output)
SELECT start_time, query_time, rows_examined, rows_sent,
       CONVERT(sql_text USING utf8mb4) AS sql_text
FROM mysql.slow_log
ORDER BY query_time DESC;

-- Step 5: make it permanent in my.cnf
-- [mysqld]
-- slow_query_log      = 1
-- slow_query_log_file = /var/log/mysql/slow.log
-- long_query_time     = 0.5
-- log_slow_extra      = ON      -- 8.0.14+: adds Bytes_sent, Tmp_tables, etc. (FILE only)

-- Step 6: summarise a FILE log from the shell (ships with MySQL)
-- mysqldumpslow -s t -t 10 /var/log/mysql/slow.log   -- top 10 by total time
-- (also: pt-query-digest from Percona Toolkit for much better reports)

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- Defaults (SHOW VARIABLES), real output:
-- log_output                    | FILE
-- log_queries_not_using_indexes | OFF
-- long_query_time               | 10.000000
-- slow_query_log                | OFF
--
-- After the SET GLOBALs, a NEW connection ran SELECT SLEEP(0.5). mysql.slow_log:
-- query_time      | rows_examined | sql_text
-- 00:00:00.503295 | 1             | SELECT SLEEP(0.5)
--
-- The unindexed SELECT (log_queries_not_using_indexes=ON) was logged too:
-- 00:00:00.000192 | 3 | SELECT * FROM orders WHERE customer_id = 2
-- (rows_examined 3, rows_sent 1 -> full scan). Timings vary per run.
--
-- FILE output looks like (real):
-- # Time: 2026-11-06T05:16:39.513585Z
-- # User@Host: root[root] @ localhost []  Id:    11
-- # Query_time: 0.405076  Lock_time: 0.000000 Rows_sent: 1  Rows_examined: 1
-- SET timestamp=1793942199;
-- SELECT SLEEP(0.4);
```

The server compares each statement's execution time to `long_query_time` after it finishes and appends a record if it exceeded it. `SET GLOBAL long_query_time` only applies to NEW connections, because each session copies the value at connect time. Logging to TABLE is convenient for ad-hoc SQL; FILE is cheaper and works with mysqldumpslow / pt-query-digest.
हिंदी: `SET GLOBAL long_query_time` सिर्फ़ नए connections पर लागू होता है, पुराने session में पुरानी value रहती है।

## [Q112. PgSQL pg_stat_statements](../../sql-practice/06-query-optimization/112-pgsql-pg-stat-statements.md)

**Q.**

How do you find the most expensive queries in PostgreSQL across thousands of different parameter values? Enable `pg_stat_statements`, explain what it normalizes, and write the queries to rank by total time, mean time and calls.

**A.**

```sql
-- Verified on PGlite (PostgreSQL 18.6 compiled to WASM) with its pg_stat_statements contrib module.
-- On a real server you first need (restart required):
--   postgresql.conf:  shared_preload_libraries = 'pg_stat_statements'
--                     pg_stat_statements.track = all     -- top (default) | all | none
--                     compute_query_id = on              -- auto since PG14

-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE EXTENSION IF NOT EXISTS pg_stat_statements;

CREATE TABLE orders (
  id          SERIAL PRIMARY KEY,
  customer_id INT,
  amount      NUMERIC(10,2),
  status      TEXT
);

INSERT INTO orders (customer_id, amount, status)
SELECT g % 100, g, 'paid' FROM generate_series(1, 5000) g;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: run a workload (two different constants, one query shape)
SELECT * FROM orders WHERE customer_id = 5;
SELECT * FROM orders WHERE customer_id = 7;
SELECT count(*), sum(amount) FROM orders WHERE status = 'paid';

-- Step 2: top queries by TOTAL time (what actually costs you the most)
SELECT calls,
       rows,
       round(total_exec_time::numeric, 2) AS total_ms,
       round(mean_exec_time::numeric, 2)  AS mean_ms,
       round((100 * total_exec_time / sum(total_exec_time) OVER ())::numeric, 1) AS pct_of_total,
       query
FROM pg_stat_statements
WHERE query NOT LIKE '%pg_stat_statements%'
ORDER BY total_exec_time DESC
LIMIT 10;

-- Step 3: other useful cuts
--   ORDER BY mean_exec_time DESC   -> consistently slow queries
--   ORDER BY calls DESC            -> chatty queries (N+1 suspects)
--   ORDER BY shared_blks_read DESC -> I/O heavy (cache misses)
--   ORDER BY stddev_exec_time DESC -> unstable latency

-- Step 4: reset after a deploy so numbers reflect the new code
SELECT pg_stat_statements_reset();

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- Real output, filtered to our table (times omitted, they vary per run):
-- calls | rows | query
-- 2     | 100  | SELECT * FROM orders WHERE customer_id = $1
-- 1     | 5000 | INSERT INTO orders(customer_id, amount, status) SELECT g%$1, g, $2 FROM generate_series($3,$4) g
-- 1     | 0    | CREATE TABLE orders (id serial primary key, customer_id int, amount numeric(10,2), status text)
-- 1     | 1    | SELECT count(*), sum(amount) FROM orders WHERE status=$1
--
-- Note: customer_id = 5 and customer_id = 7 collapsed into ONE row (calls = 2, rows = 50 + 50).
-- After pg_stat_statements_reset(): SELECT count(*) FROM pg_stat_statements -> 1 (only the count query itself).
```

Every executed statement is hashed to a `queryid` after constants are stripped, so 10,000 lookups with different IDs become one row you can rank. Ranking by `total_exec_time` surfaces the biggest cost to the system, which is usually a medium-speed query called millions of times, not the one 30-second report.
हिंदी: Constants हटाकर एक ही query shape की एक row बनती है, इसलिए `total_exec_time` से असली भारी query मिलती है।

## [Q113. Query Plan Caching — PgSQL Prepared Statements](../../sql-practice/06-query-optimization/113-query-plan-caching-pgsql-prepared-statements.md)

**Q.**

How do PostgreSQL prepared statements cache query plans? Explain custom vs generic plans, when a generic plan hurts on skewed data, and how `plan_cache_mode` controls it. Why does the same query sometimes get slower after the 6th execution?

**A.**

```sql
-- Verified on PGlite (PostgreSQL 18.6). Costs are planner estimates, stable for this data.

-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE orders (
  id          SERIAL PRIMARY KEY,
  customer_id INT,
  status      TEXT,
  amount      NUMERIC(10,2)
);

-- Skewed: 20 'refunded' rows vs 19,980 'paid' rows
INSERT INTO orders (customer_id, status, amount)
SELECT g % 500, CASE WHEN g <= 20 THEN 'refunded' ELSE 'paid' END, g
FROM generate_series(1, 20000) g;

CREATE INDEX idx_orders_status ON orders (status);
ANALYZE orders;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: prepare once (parse + rewrite are cached for the session)
PREPARE orders_by_status (text) AS
  SELECT count(*) FROM orders WHERE status = $1;

-- Step 2: executions 1-5 always get CUSTOM plans
EXPLAIN EXECUTE orders_by_status('refunded');   -- run it 6 times
EXPLAIN EXECUTE orders_by_status('paid');

-- Step 3: force the generic plan to see what the cache would use
SET plan_cache_mode = force_generic_plan;
EXPLAIN EXECUTE orders_by_status('refunded');
EXPLAIN EXECUTE orders_by_status('paid');
SET plan_cache_mode = auto;                     -- default

-- Step 4: inspect and clean up
SELECT name, generic_plans, custom_plans FROM pg_prepared_statements;
DEALLOCATE orders_by_status;

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- 'refunded' x6 (custom plan, planner knows ~20 rows):
-- Aggregate  (cost=9.55..9.56 rows=1 width=8)
--   ->  Index Only Scan using idx_orders_status on orders  (cost=0.29..9.50 rows=20 width=0)
--         Index Cond: (status = 'refunded'::text)
--
-- 'paid' (custom plan, planner knows ~19,980 rows -> seq scan):
-- Aggregate  (cost=427.95..427.96 rows=1 width=8)
--   ->  Seq Scan on orders  (cost=0.00..378.00 rows=19980 width=0)
--         Filter: (status = 'paid'::text)
--
-- force_generic_plan (SAME plan for both values, value unknown -> $1, rows guessed 10000):
-- Aggregate  (cost=312.61..312.62 rows=1 width=8)
--   ->  Index Only Scan using idx_orders_status on orders  (cost=0.29..287.61 rows=10000 width=0)
--         Index Cond: (status = $1)
--
-- pg_prepared_statements after the above (EXPLAIN EXECUTE counts as an execution):
-- name             | generic_plans | custom_plans
-- orders_by_status | 2             | 7
-- (Exact counts depend on how many EXECUTEs you ran.)
```

A custom plan can use the parameter against column statistics (`'refunded'` is rare, `'paid'` is common), a generic plan cannot, so it guesses an average. After 5 custom executions, Postgres compares the generic plan's cost to the average custom cost and caches the generic plan only if it is not clearly worse; on skewed data this estimate can be wrong.
हिंदी: Generic plan को parameter की value पता नहीं होती, इसलिए अंदाज़ा लगाता है; skewed data में यही गलत plan का कारण बनता है।

## [Q114. Statistics / ANALYZE — When to Run](../../sql-practice/06-query-optimization/114-statistics-analyze-when-to-run.md)

**Q.**

The optimizer picks a bad plan right after a big data load. Explain what table statistics are, what `ANALYZE` does in PostgreSQL and MySQL, when you must run it manually, and how to confirm it fixed the estimate.

**A.**

```sql
-- ============================================
-- SETUP (PostgreSQL; verified on PGlite 18.6)
-- ============================================

CREATE TABLE events (
  id      SERIAL PRIMARY KEY,
  user_id INT,
  kind    TEXT
);
CREATE INDEX idx_events_kind ON events (kind);
ANALYZE events;                     -- stats captured while the table is EMPTY

-- Bulk load: 50,000 clicks + 50 purchases (stats are now stale)
INSERT INTO events (user_id, kind) SELECT g, 'click'    FROM generate_series(1, 50000) g;
INSERT INTO events (user_id, kind) SELECT g, 'purchase' FROM generate_series(1, 50)    g;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: what does the planner believe?
SELECT reltuples::bigint AS est_rows, relpages FROM pg_class WHERE relname = 'events';
EXPLAIN SELECT * FROM events WHERE kind = 'purchase';

-- Step 2: refresh statistics
ANALYZE events;

-- Step 3: check again
SELECT reltuples::bigint AS est_rows, relpages FROM pg_class WHERE relname = 'events';
EXPLAIN SELECT * FROM events WHERE kind = 'purchase';

-- Step 4: look at what ANALYZE collected
SELECT attname, n_distinct, most_common_vals::text, most_common_freqs::text
FROM pg_stats WHERE tablename = 'events' AND attname = 'kind';

-- Step 5: skewed column? collect more detail (default target is 100)
ALTER TABLE events ALTER COLUMN kind SET STATISTICS 500;
ANALYZE events;

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- Before ANALYZE (stale: planner thinks table is empty):
-- est_rows | relpages
-- 0        | 0
-- Bitmap Heap Scan on events  (cost=5.55..253.84 rows=163 width=40)    <- guessed 163 rows
--   ->  Bitmap Index Scan on idx_events_kind  (cost=0.00..5.51 rows=163 width=0)
--
-- After ANALYZE:
-- est_rows | relpages
-- 50050    | 271
-- Index Scan using idx_events_kind on events  (cost=0.29..9.20 rows=52 width=14)   <- ~52 (real: 50)
--
-- pg_stats:
-- kind | n_distinct 2 | {click,purchase} | {0.9989667,0.0010333334}
-- (sampled values, may differ slightly on a real server)
--
-- Defaults: default_statistics_target = 100, autovacuum_analyze_scale_factor = 0.1,
--           autovacuum_analyze_threshold = 50
```

`ANALYZE` samples the table and stores row count, distinct counts, most-common values and histograms; the planner turns these into selectivity. Autovacuum re-analyzes when about 10% of rows (+50) changed, which is too slow right after a bulk load or a big delete, so you run it yourself.
हिंदी: `ANALYZE` table का sample लेकर stats बदल देता है; bulk load के तुरंत बाद autovacuum का इंतज़ार मत करो, खुद चलाओ।

## [Q115. Table Bloat — VACUUM ANALYZE (PgSQL)](../../sql-practice/06-query-optimization/115-table-bloat-vacuum-analyze-pgsql.md)

**Q.**

A `sessions` table in PostgreSQL has 50,000 rows, you delete 80% of them, and the table file does not shrink. Why? Show the difference between `VACUUM`, `VACUUM ANALYZE` and `VACUUM FULL`, and how to detect bloat.

**A.**

```sql
-- Verified on PGlite (PostgreSQL 18.6). Sizes are for this exact data; page layout may differ by version.

-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE sessions (
  id        SERIAL PRIMARY KEY,
  user_id   INT,
  payload   TEXT,
  last_seen TIMESTAMPTZ DEFAULT now()
);

INSERT INTO sessions (user_id, payload)
SELECT g, repeat('x', 100) FROM generate_series(1, 50000) g;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: baseline size
SELECT pg_size_pretty(pg_relation_size('sessions')) AS heap;

-- Step 2: delete 80% (ids 1..40000). Rows are dead, pages are still allocated.
DELETE FROM sessions WHERE id <= 40000;
SELECT pg_size_pretty(pg_relation_size('sessions')) AS heap_after_delete, count(*) AS live_rows
FROM sessions;

-- Step 3: plain VACUUM + refresh planner stats in one pass
VACUUM (ANALYZE) sessions;
SELECT pg_size_pretty(pg_relation_size('sessions')) AS heap_after_vacuum;

-- Step 4: freed space is REUSED by new inserts (file does not grow)
INSERT INTO sessions (user_id, payload) SELECT g, repeat('y', 100) FROM generate_series(1, 30000) g;
SELECT pg_size_pretty(pg_relation_size('sessions')) AS heap_after_reinsert;

-- Step 5: shrink for real (rewrite; blocks reads AND writes while it runs)
DELETE FROM sessions WHERE id <= 70000;
VACUUM FULL sessions;
SELECT pg_size_pretty(pg_relation_size('sessions')) AS heap_after_vacuum_full, count(*) FROM sessions;

-- Step 6: detect bloat on a real server
SELECT relname, n_live_tup, n_dead_tup,
       round(100.0 * n_dead_tup / NULLIF(n_live_tup + n_dead_tup, 0), 1) AS dead_pct,
       last_autovacuum
FROM pg_stat_user_tables
ORDER BY n_dead_tup DESC LIMIT 10;
-- (PGlite did not populate n_dead_tup - it showed 0 - so that query is NOT verified here.)

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- heap                  7280 kB
-- heap_after_delete     7280 kB | live_rows 10000      <- no shrink
-- heap_after_vacuum     7280 kB                        <- still no shrink: live rows sit at the end of the file
-- heap_after_reinsert   7280 kB                        <- 30,000 new rows reused dead space
-- heap_after_vacuum_full 1456 kB | count 10000         <- file rewritten
--
-- Autovacuum defaults (real SHOW): autovacuum_vacuum_scale_factor = 0.2, autovacuum_vacuum_threshold = 50
```

Postgres never overwrites rows in place: UPDATE writes a new version and DELETE only marks the old one dead, so old versions pile up until VACUUM reclaims them. Plain VACUUM can only truncate EMPTY pages at the END of the file, so deleting early rows frees space for reuse but not for the OS; VACUUM FULL builds a new compact file.
हिंदी: Postgres rows को in-place नहीं बदलता, पुराने versions dead बनकर जमा होते हैं; VACUUM उन्हें reuse लायक बनाता है, FULL file compact करता है।

## [Q116. Connection Pooling — PgBouncer, Why Needed](../../sql-practice/06-query-optimization/116-connection-pooling-pgbouncer-why-needed.md)

**Q.**

Your 40 app pods each open 20 connections to PostgreSQL (`max_connections = 100`) and the database falls over with "too many clients" even though CPU is idle. Why does PostgreSQL need a connection pooler like PgBouncer, which pool mode should you choose, and what breaks in transaction mode?

**A.**

```sql
-- NOT RUN: PgBouncer is a separate daemon; there is no server in this sandbox.
-- Only the SHOW/SELECT checks marked "verified" were executed (PGlite 18.6 / MySQL 9.1.0).

-- ============================================
-- SETUP (run this first) - measure what you have
-- ============================================

SHOW max_connections;                                   -- verified: 100 (PGlite default)
SELECT count(*) FROM pg_stat_activity;                  -- verified: 1 (PGlite = single connection)

-- On a real server, see who is wasting slots:
SELECT state, count(*)
FROM pg_stat_activity
WHERE backend_type = 'client backend'
GROUP BY state
ORDER BY count(*) DESC;
-- typical bad picture: 'idle' = 380, 'active' = 6

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: install PgBouncer between app and DB; app points to port 6432.
-- /etc/pgbouncer/pgbouncer.ini  (config, not run)
-- [databases]
-- shopdb = host=10.0.1.10 port=5432 dbname=shopdb
--
-- [pgbouncer]
-- listen_addr         = 0.0.0.0
-- listen_port         = 6432
-- auth_type           = scram-sha-256
-- auth_file           = /etc/pgbouncer/userlist.txt
-- pool_mode           = transaction     ; session | transaction | statement
-- max_client_conn     = 2000            ; app side can be huge
-- default_pool_size   = 20              ; REAL connections per db/user pair
-- reserve_pool_size   = 5
-- server_idle_timeout = 600
-- max_prepared_statements = 100         ; PgBouncer 1.21+: lets prepared statements work in transaction mode

-- Step 2: app connection string
--   postgresql://app_user:***@pgbouncer-host:6432/shopdb

-- Step 3: observe the pool (connect to the special 'pgbouncer' db)
-- psql -p 6432 pgbouncer -c "SHOW POOLS;"
-- psql -p 6432 pgbouncer -c "SHOW STATS;"

-- Step 4: size the pool: connections ~ (CPU cores x 2) + effective spindles (rule of thumb)
-- 8-core DB -> default_pool_size 16-30 is usually plenty.

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- SHOW POOLS (illustrative shape, NOT real output):
-- database | user     | cl_active | cl_waiting | sv_active | sv_idle | pool_mode
-- shopdb   | app_user | 18        | 0          | 18        | 2       | transaction
-- 800 app connections share 20 real ones; cl_waiting > 0 for long = pool too small.
```

Most application connections are idle most of the time; in transaction mode PgBouncer hands a server connection to a client only for the duration of one transaction, then returns it to the pool. Fewer backend processes means less memory, less context switching and lower lock-table / snapshot overhead.
हिंदी: Transaction mode में server connection सिर्फ़ transaction के दौरान client को मिलता है, फिर pool में वापस; इससे memory और process overhead घटता है।

## [Q117. Avoid SELECT * — Real Impact](../../sql-practice/06-query-optimization/117-avoid-select-star-real-impact.md)

**Q.**

Everyone says "never use SELECT *". Prove why: show how it changes the execution plan (covering index vs table lookups), row width, network payload and resilience to schema changes on a `products` table with a large `description` column.

**A.**

```sql
-- Verified: PostgreSQL on PGlite 18.6 and MySQL 9.1.0 (20,000 rows, EXPLAIN only; timings vary).

-- ============================================
-- SETUP (PostgreSQL)
-- ============================================

CREATE TABLE products (
  id          SERIAL PRIMARY KEY,
  sku         VARCHAR(20),
  name        VARCHAR(100),
  category_id INT,
  price       NUMERIC(10,2),
  description TEXT                      -- ~1.7 KB per row
);

INSERT INTO products (sku, name, category_id, price, description)
SELECT 'SKU' || g, 'Product ' || g, g % 50, (g % 1000) + 0.99, repeat('long description ', 100)
FROM generate_series(1, 20000) g;

CREATE INDEX idx_products_cat_price ON products (category_id, price);
VACUUM ANALYZE products;                -- needed for index-only scans (visibility map)

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: SELECT * -> must visit the table for every matching row
EXPLAIN SELECT * FROM products WHERE category_id = 7 AND price < 100;

-- Step 2: only needed columns -> answered from the index alone
EXPLAIN SELECT category_id, price FROM products WHERE category_id = 7 AND price < 100;

-- Step 3: measure row width and table size
SELECT pg_size_pretty(pg_relation_size('products')) AS heap_size,
       avg(pg_column_size(p.*))::int AS avg_row_bytes_star,
       avg(pg_column_size(p.id) + pg_column_size(p.name) + pg_column_size(p.price))::int AS avg_bytes_3cols
FROM products p;

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- Step 1 (PostgreSQL, real):
-- Bitmap Heap Scan on products  (cost=4.70..154.56 rows=40 width=1739)
--   ->  Bitmap Index Scan on idx_products_cat_price  (cost=0.00..4.69 rows=40 width=0)
-- Step 2 (PostgreSQL, real):
-- Index Only Scan using idx_products_cat_price on products  (cost=0.29..5.09 rows=40 width=10)
--
-- heap_size 39 MB | avg_row_bytes_star 1768 | avg_bytes_3cols 24
-- width: 1739 bytes/row vs 10 bytes/row; cost 154.56 vs 5.09
--
-- MySQL 9.1.0 EXPLAIN (real), index idx_cat_price(category_id, price):
-- SELECT *                          -> type=range key=idx_cat_price rows=40 Extra: Using index condition
-- SELECT category_id, price         -> type=range key=idx_cat_price rows=40 Extra: Using where; Using index   (covering)
-- SELECT id, category_id, price     -> same, Using index (InnoDB secondary indexes include the PK)
```

Both plans use the same index to find the 40 rows, but only the narrow query avoids the extra random lookup into the 39 MB table for each row. Fewer bytes also means smaller sort/hash memory, less network traffic and fewer cache evictions.
हिंदी: दोनों query index से 40 rows ढूँढती हैं, पर narrow query को table में वापस जाना नहीं पड़ता; इसलिए I/O और network दोनों बचते हैं।

## [Q118. OR vs UNION in WHERE Clause](../../sql-practice/06-query-optimization/118-or-vs-union-in-where-clause.md)

**Q.**

Find a customer by `email` OR by `phone`. Compare `WHERE a = ? OR b = ?` with `UNION`/`UNION ALL`: when does the optimizer use both indexes, when does OR fall back to a full table scan, and how do you rewrite it?

**A.**

```sql
-- Verified: PostgreSQL on PGlite 18.6 and MySQL 9.1.0, 50,000 rows.

-- ============================================
-- SETUP (PostgreSQL)  -- MySQL: AUTO_INCREMENT instead of SERIAL, see Alternative
-- ============================================

CREATE TABLE customers (
  id    SERIAL PRIMARY KEY,
  email VARCHAR(100),
  phone VARCHAR(20),
  city  VARCHAR(50)
);

INSERT INTO customers (email, phone, city)
SELECT 'user' || g || '@example.com', '9' || lpad(g::text, 9, '0'), 'city' || (g % 100)
FROM generate_series(1, 50000) g;

CREATE INDEX idx_customers_email ON customers (email);
CREATE INDEX idx_customers_phone ON customers (phone);
ANALYZE customers;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: OR with two indexed columns
SELECT id, email, phone FROM customers
WHERE email = 'user42@example.com' OR phone = '9000000777'
ORDER BY id;

-- Step 2: UNION rewrite (de-duplicates, so a row matching both appears once)
SELECT id, email FROM customers WHERE email = 'user42@example.com'
UNION
SELECT id, email FROM customers WHERE phone = '9000000777'
ORDER BY id;

-- Step 3: when OR breaks - one branch is not indexed (city has no index)
EXPLAIN SELECT id FROM customers WHERE email = 'user42@example.com' OR city = 'city7';

-- Step 4: UNION ALL when branches cannot overlap (cheaper, no de-dup sort)
-- SELECT ... WHERE status = 'open' UNION ALL SELECT ... WHERE status = 'pending';

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- Step 1 result (both strategies return the same 2 rows):
-- id  | email                | phone
-- 42  | user42@example.com   | 9000000042
-- 777 | user777@example.com  | 9000000777
--
-- PostgreSQL plan for OR (real): Bitmap Heap Scan -> BitmapOr
--   -> Bitmap Index Scan on idx_customers_email
--   -> Bitmap Index Scan on idx_customers_phone         (cost 8.72..16.36)
-- PostgreSQL plan for UNION (real): Unique -> Sort -> Append of 2 Index Scans   (cost ~16.76)
-- Both are fast here: the optimizer handled OR well, UNION was not needed.
--
-- Step 3 (real): Seq Scan on customers (cost=0.00..1218.00 rows=493 width=4)
--   Filter: (email = 'user42@example.com') OR (city = 'city7')    <- one bad branch kills the index
```

For OR the planner builds one bitmap per branch from the matching index and ORs them together, which only works if every branch has an index. UNION runs each SELECT independently so each can pick its own best plan, at the cost of an extra sort/hash to remove duplicates.
हिंदी: OR में हर branch का index चाहिए; UNION हर SELECT को अलग plan देता है पर duplicates हटाने का थोड़ा extra काम करता है।

## [Q119. Function on Indexed Column Kills Index](../../sql-practice/06-query-optimization/119-function-on-indexed-column-kills-index.md)

**Q.**

`WHERE DATE(created_at) = '2024-02-10'` on a table with an index on `created_at` is slow. Why is the index ignored, how do you rewrite it as a range, and what do you do when you genuinely need `LOWER(email)` or another expression (functional index / generated column)?

**A.**

```sql
-- Verified: PostgreSQL on PGlite 18.6 and MySQL 9.1.0, 100,000 rows.

-- ============================================
-- SETUP (PostgreSQL)
-- ============================================

CREATE TABLE orders (
  id             SERIAL PRIMARY KEY,
  customer_email VARCHAR(100),
  created_at     TIMESTAMP,
  amount         NUMERIC(10,2)
);

INSERT INTO orders (customer_email, created_at, amount)
SELECT 'User' || g || '@Example.com',
       timestamp '2024-01-01' + (g || ' minutes')::interval,
       g % 500
FROM generate_series(1, 100000) g;

CREATE INDEX idx_orders_created_at ON orders (created_at);
CREATE INDEX idx_orders_email      ON orders (customer_email);
ANALYZE orders;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: function on the column -> index unusable
EXPLAIN SELECT count(*) FROM orders WHERE DATE(created_at) = '2024-02-10';

-- Step 2: sargable range rewrite (half-open interval: >= start, < next day)
EXPLAIN SELECT count(*) FROM orders
WHERE created_at >= '2024-02-10' AND created_at < '2024-02-11';

-- Step 3: both return the same answer
SELECT count(*) FROM orders WHERE DATE(created_at) = '2024-02-10';
SELECT count(*) FROM orders WHERE created_at >= '2024-02-10' AND created_at < '2024-02-11';

-- Step 4: when the function is unavoidable, index the expression (PostgreSQL)
EXPLAIN SELECT id FROM orders WHERE lower(customer_email) = 'user500@example.com';   -- Seq Scan
CREATE INDEX idx_orders_email_lower ON orders (lower(customer_email));
ANALYZE orders;
EXPLAIN SELECT id FROM orders WHERE lower(customer_email) = 'user500@example.com';   -- Index Scan

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- Step 1 (real):
-- Aggregate (cost=2435.25..2435.26 rows=1 width=8)
--   ->  Seq Scan on orders  (cost=0.00..2434.00 rows=500 width=0)
--         Filter: (date(created_at) = '2024-02-10'::date)
-- Step 2 (real):
-- Aggregate (cost=72.22..72.23 rows=1 width=8)
--   ->  Index Only Scan using idx_orders_created_at on orders  (cost=0.29..68.45 rows=1508 width=0)
-- Step 3: count = 1440 and 1440
-- Step 4 (real): Seq Scan (cost 2434.00) -> Index Scan using idx_orders_email_lower (cost 0.42..8.44)
-- Note the row estimate for Step 1 (500) is a blind default guess: the planner cannot use column stats through a function.
```

`created_at >= X AND created_at < Y` is a contiguous range in the sorted index, so the engine seeks to X and reads until Y. `DATE(created_at) = ...` makes the engine evaluate the function on all 100,000 rows. An expression index stores the already-computed `lower(email)` values, so the lookup is a normal B-tree seek.
हिंदी: Range condition index में सीधे seek करती है, जबकि function हर row पर चलता है; expression index पहले से computed value store करके यह समस्या हल करता है।

## [Q120. Batching Bulk Inserts — Why and How](../../sql-practice/06-query-optimization/120-batching-bulk-inserts-why-and-how.md)

**Q.**

An analytics service inserts 3,000 page-view rows one `INSERT` at a time and takes ages. Show why single-row autocommit inserts are slow, and compare: one transaction, multi-row `VALUES`, and the bulk loaders (`LOAD DATA` / `COPY`). What batch size is sensible?

**A.**

```sql
-- Timings verified on MySQL 9.1.0 (local socket, 3,000 rows, macOS laptop SSD, via mysql client).
-- PostgreSQL syntax verified on PGlite 18.6 (functional check only; its timing is NOT meaningful - single in-process WASM).

-- ============================================
-- SETUP (MySQL)
-- ============================================

CREATE TABLE page_views (
  id        BIGINT AUTO_INCREMENT PRIMARY KEY,
  user_id   INT,
  url       VARCHAR(200),
  viewed_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ============================================
-- SOLUTION
-- ============================================

-- A) Worst: 3,000 separate autocommit statements
INSERT INTO page_views (user_id, url) VALUES (0, '/p/0');
INSERT INTO page_views (user_id, url) VALUES (1, '/p/1');
-- ... x 3000

-- B) Same statements inside ONE transaction (one commit)
START TRANSACTION;
INSERT INTO page_views (user_id, url) VALUES (0, '/p/0');
INSERT INTO page_views (user_id, url) VALUES (1, '/p/1');
-- ... x 3000
COMMIT;

-- C) Multi-row VALUES, 1000 rows per statement (3 statements, autocommit)
INSERT INTO page_views (user_id, url) VALUES
  (0, '/p/0'), (1, '/p/1'), (2, '/p/2');   -- ... up to ~1000 tuples
-- Keep each statement below max_allowed_packet (67108864 here) and ~1-5k rows.

-- D) Bulk loaders
-- MySQL:      LOAD DATA LOCAL INFILE '/data/views.csv' INTO TABLE page_views
--             FIELDS TERMINATED BY ',' (user_id, url);      (needs local_infile=1; not run)
-- PostgreSQL: COPY page_views (user_id, url) FROM STDIN WITH (FORMAT csv);   (not run)

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- Real wall-clock, mysql client piping a file, row count 3000 each time:
-- A) 3000 autocommit INSERTs    : 0.27 s
-- B) one transaction            : 0.08 s   (~3x faster)
-- C) 3 x multi-row 1000 tuples  : 0.02 s   (~13x faster)
-- Settings: autocommit=1, innodb_flush_log_at_trx_commit=1 (fsync per commit; macOS fsync is
-- cheap, on cloud disks or over a network the gap is usually far larger).
-- Timings vary by machine; the ORDER A > B > C is the point.
```

With `innodb_flush_log_at_trx_commit=1` every commit forces the redo log to disk, and each statement also costs a client-server round trip and a parse. Batching amortizes those fixed costs across many rows; multi-row `VALUES` also lets the engine build index pages in bigger steps.
हिंदी: Fixed cost (commit, round trip, parse) बहुत सारी rows में बँट जाता है, इसलिए batching तेज़ है।
