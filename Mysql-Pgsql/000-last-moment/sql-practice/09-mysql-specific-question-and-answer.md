# Mysql Specific Q&A

## Important scenario Q&A

**Q. A MySQL query uses an index until the caller sends a different data type. Where do you look?**

**A.** Inspect parameter type, column type, casts and collations in the real plan. Bind values as intended and rerun representative queries.

## [Q162. InnoDB Buffer Pool — What Is It](../../sql-practice/09-mysql-specific/162-innodb-buffer-pool-what-is-it.md)

**Q.**

What is the InnoDB buffer pool, how big should it be, and how do you check whether it is large enough (hit ratio, free pages, dirty pages)?

**A.**

```sql
-- ============================================
-- SETUP: nothing to create - inspect the running server (MySQL 9.1.0, default config)
-- ============================================

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: configured size and instances
SELECT @@innodb_buffer_pool_size / 1024 / 1024 AS mb,
       @@innodb_buffer_pool_instances          AS instances;

-- Step 2: page counters (16KB pages)
SHOW GLOBAL STATUS LIKE 'Innodb_buffer_pool_pages_%';

-- Step 3: hit ratio = 1 - (disk reads / logical read requests)
SHOW GLOBAL STATUS LIKE 'Innodb_buffer_pool_read%';

-- Step 4: resize ONLINE (no restart since 5.7.5); done in chunks
-- SET GLOBAL innodb_buffer_pool_size = 8 * 1024 * 1024 * 1024;     -- not run here

-- ============================================
-- EXPECTED OUTPUT (real run on a tiny idle server; numbers will differ on yours)
-- ============================================
-- mb       | instances
-- 128.0000 | 1                       <- default 128MB: far too small for production
--
-- Innodb_buffer_pool_pages_data    | 1096
-- Innodb_buffer_pool_pages_dirty   | 11
-- Innodb_buffer_pool_pages_free    | 7095
-- Innodb_buffer_pool_pages_total   | 8192      <- 8192 x 16KB = 128MB
--
-- Innodb_buffer_pool_read_requests | 38581     <- logical reads (served from pool or disk)
-- Innodb_buffer_pool_reads         | 847       <- had to go to disk
-- hit ratio = 1 - 847/38581 = ~97.8%
```

`read_requests` counts page lookups, `reads` counts those that missed the pool and hit disk; the ratio shows how well the working set fits in RAM. Dirty pages are written back by background flushing, with the redo log guaranteeing durability.
हिंदी: read_requests में से जो disk तक गए वो reads हैं; ratio कम हो तो pool छोटा है।

## [Q163. InnoDB Redo Log vs Undo Log](../../sql-practice/09-mysql-specific/163-innodb-redo-log-vs-undo-log.md)

**Q.**

What is the difference between the InnoDB redo log and undo log, which guarantees which ACID property, and how do you inspect them? How do they differ from the binary log?

**A.**

```sql
-- ============================================
-- SETUP (MySQL 9.1.0 verified)
-- ============================================

CREATE TABLE orders (id INT PRIMARY KEY, status VARCHAR(20));
INSERT INTO orders VALUES (1,'paid'),(2,'paid'),(3,'new');

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: UNDO in action - rollback restores the old version
START TRANSACTION;
UPDATE orders SET status = 'x' WHERE id <= 3;   -- old values saved in undo, new pages in buffer pool + redo
SELECT status FROM orders WHERE id = 1;         -- 'x' (own change)
ROLLBACK;                                       -- undo applied
SELECT status FROM orders WHERE id = 1;         -- 'paid' again

-- Step 2: inspect settings
SELECT @@innodb_redo_log_capacity, @@innodb_log_buffer_size, @@innodb_flush_log_at_trx_commit;
SHOW VARIABLES LIKE 'innodb_undo%';
SHOW GLOBAL STATUS LIKE 'Innodb_redo_log%';

-- ============================================
-- EXPECTED OUTPUT (real run)
-- ============================================
-- Step 1:  x   then   paid
-- Step 2:
--   innodb_redo_log_capacity = 104857600 (100MB; 8.0.30+ replaces innodb_log_file_size/files_in_group)
--   innodb_log_buffer_size   = 67108864
--   innodb_flush_log_at_trx_commit = 1     <- fsync redo at every commit = full durability
--   innodb_undo_tablespaces = 2 (innodb_undo_001, innodb_undo_002) | innodb_undo_log_truncate = ON
--   Innodb_redo_log_current_lsn 21078178 | checkpoint_lsn 21016406 | physical_size 3276800
```

On commit only the (sequential, cheap) redo log must be flushed; dirty pages are written lazily and replayed from redo after a crash. Undo keeps prior versions so readers get consistent snapshots without blocking writers, and purge threads remove undo once no transaction needs it.
हिंदी: Commit पर सिर्फ redo flush होता है; undo पुराने versions रखता है ताकि rollback और MVCC चले।

## [Q164. Binary Log — What, Format, Use Cases](../../sql-practice/09-mysql-specific/164-binary-log-what-format-use-cases.md)

**Q.**

What is the MySQL binary log, what are STATEMENT / ROW / MIXED formats, and what is it used for? How do you inspect it?

**A.**

```sql
-- ============================================
-- SETUP (MySQL 9.1.0 verified)
-- ============================================

CREATE TABLE wallet (id INT PRIMARY KEY, bal DECIMAL(10,2));
INSERT INTO wallet VALUES (1,100),(2,200);
UPDATE wallet SET bal = bal - 10 WHERE id = 1;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: configuration
SHOW VARIABLES LIKE 'log_bin';            -- ON (default ON since 8.0)
SHOW VARIABLES LIKE 'binlog_format';      -- ROW
SHOW VARIABLES LIKE 'binlog_row_image';   -- FULL (before+after of every column)
SHOW VARIABLES LIKE 'gtid_mode';          -- OFF by default; ON in most replicated production setups

-- Step 2: files and current position
SHOW BINARY LOGS;
SHOW BINARY LOG STATUS;                   -- 8.4+ ; older: SHOW MASTER STATUS (removed in 8.4)

-- Step 3: events
SHOW BINLOG EVENTS IN 'binlog.000001' LIMIT 10;

-- Step 4 (shell, not SQL): decode ROW events as pseudo-SQL
--   mysqlbinlog --base64-output=DECODE-ROWS -vv binlog.000001      (not run here)

-- ============================================
-- EXPECTED OUTPUT (real run, abridged)
-- ============================================
-- log_bin ON | binlog_format ROW | binlog_row_image FULL | gtid_mode OFF
-- Log_name      | File_size | Encrypted
-- binlog.000001 | 7388      | No
-- Event_type     | Info
-- Format_desc    | Server ver: 9.1.0, Binlog ver: 4
-- Anonymous_Gtid | SET @@SESSION.GTID_NEXT= 'ANONYMOUS'
-- Query          | use `t1`; CREATE TABLE ... /* xid=12 */     <- DDL is logged as a statement
-- Query          | BEGIN
-- Table_map      | table_id: 105 (t1.users_svc)
-- Write_rows     | table_id: 105 flags: STMT_END_F             <- ROW format: rows, not SQL text
-- Xid            | COMMIT /* xid=14 */
```

Every committed transaction is appended to the binlog (after InnoDB prepare, before InnoDB commit - two-phase commit), so replicas replay it in order and point-in-time recovery replays it on top of a backup. ROW is deterministic; STATEMENT is smaller but unsafe for NOW()/UUID()/LIMIT without ORDER BY.
हिंदी: हर commit binlog में जाता है; replica इसे replay करता है और backup के ऊपर PITR भी इसी से होता है।

## [Q165. AUTO_INCREMENT Gaps — Why They Happen](../../sql-practice/09-mysql-specific/165-auto-increment-gaps-why-they-happen.md)

**Q.**

After a few inserts, the `id` column shows 1, 2, 4, 6, 8, 9... Why does MySQL leave gaps in AUTO_INCREMENT values, and can you rely on ids being gap-free?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE tickets (
  id    INT AUTO_INCREMENT PRIMARY KEY,
  code  VARCHAR(20) UNIQUE,
  title VARCHAR(50)
) ENGINE=InnoDB;

-- ============================================
-- SOLUTION
-- ============================================

INSERT INTO tickets (code, title) VALUES ('T-1','a'),('T-2','b');      -- ids 1,2
INSERT INTO tickets (code, title) VALUES ('T-1','dup');                -- fails: duplicate key, but id 3 was already taken
-- ERROR 1062 (23000): Duplicate entry 'T-1' for key 'tickets.code'
INSERT INTO tickets (code, title) VALUES ('T-3','c');                  -- gets id 4

START TRANSACTION;
INSERT INTO tickets (code, title) VALUES ('T-4','d');                  -- takes id 5
ROLLBACK;                                                              -- row gone, id 5 is NOT reused
INSERT INTO tickets (code, title) VALUES ('T-5','e');                  -- id 6

INSERT IGNORE INTO tickets (code, title) VALUES ('T-5','dup2');        -- ignored duplicate, burns id 7
INSERT INTO tickets (code, title) VALUES ('T-6','f');                  -- id 8
INSERT INTO tickets (code, title) VALUES ('T-7','g'),('T-8','h'),('T-9','i');   -- ids 9,10,11

SELECT id, code FROM tickets ORDER BY id;
-- Result (real output):
-- id | code
-- 1  | T-1
-- 2  | T-2
-- 4  | T-3      <- 3 lost to the duplicate-key error
-- 6  | T-5      <- 5 lost to the rollback
-- 8  | T-6      <- 7 lost to INSERT IGNORE
-- 9  | T-7
-- 10 | T-8
-- 11 | T-9

-- Bulk INSERT ... SELECT pre-allocates in batches of 1, 2, 4, ... (lock mode 2 = "interleaved")
CREATE TABLE b (id INT AUTO_INCREMENT PRIMARY KEY, n INT);
INSERT INTO b (n) VALUES (1),(2),(3),(4),(5);        -- ids 1..5
INSERT INTO b (n) SELECT n FROM b;                   -- 5 rows, but 1+2+4 = 7 ids reserved
INSERT INTO b (n) VALUES (99);
SELECT id, n FROM b ORDER BY id;
-- ids: 1,2,3,4,5,6,7,8,9,10 and then 13 for n=99   <- ids 11 and 12 were reserved but unused

-- Running out of ids is also a failure mode: TINYINT UNSIGNED max = 255
CREATE TABLE tiny (id TINYINT UNSIGNED AUTO_INCREMENT PRIMARY KEY);
INSERT INTO tiny VALUES (254),(NULL);    -- 254, 255
INSERT INTO tiny VALUES (NULL);
-- ERROR 1062 (23000): Duplicate entry '255' for key 'tiny.PRIMARY'
```

The auto-inc counter is incremented under a short lock and kept outside the transaction so concurrent inserts never wait for each other's commit; this means a value cannot be returned after a rollback or error. In lock mode 2 (default in 8.0+) bulk inserts may also reserve extra values.
हिंदी: Counter transaction के बाहर बढ़ता है ताकि concurrency बनी रहे — इसलिए rollback/error पर value वापस नहीं होती।

## [Q166. AUTO_INCREMENT Reset — Gotcha](../../sql-practice/09-mysql-specific/166-auto-increment-reset-gotcha.md)

**Q.**

You delete rows from a table and want ids to start again from 1. What do `DELETE`, `TRUNCATE` and `ALTER TABLE ... AUTO_INCREMENT = n` actually do to the counter, and why does the ALTER sometimes seem to be ignored?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE a (id INT AUTO_INCREMENT PRIMARY KEY, v INT);
INSERT INTO a (v) VALUES (1),(2),(3);          -- ids 1,2,3

SELECT AUTO_INCREMENT FROM information_schema.TABLES
WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'a';
-- AUTO_INCREMENT = 4   (the NEXT value to be handed out; information_schema may cache this, see note below)

-- ============================================
-- SOLUTION
-- ============================================

-- Case 1: DELETE of the latest row does not reuse its id (MySQL 8.0+ persists the counter)
DELETE FROM a WHERE id = 3;
INSERT INTO a (v) VALUES (4);
SELECT * FROM a;
-- id | v
-- 1  | 1
-- 2  | 2
-- 4  | 4        <- 3 is not reused
-- (MySQL 5.7 and earlier: after a server RESTART the counter was recomputed as MAX(id)+1 and id 3 WAS reused;
--  8.0 stores the counter in the redo log. Not restart-tested here.)

-- Case 2: empty the table with DELETE, then set the counter back
DELETE FROM a;
ALTER TABLE a AUTO_INCREMENT = 1;               -- allowed because the table is empty (MAX(id)+1 = 1)
INSERT INTO a (v) VALUES (5);
SELECT * FROM a;
-- id | v
-- 1  | 5

-- Case 3: the gotcha — ALTER to a value lower than MAX(id)+1 is ignored
INSERT INTO a (id, v) VALUES (100, 6);          -- manual id
INSERT INTO a (v) VALUES (7);                   -- 101
ALTER TABLE a AUTO_INCREMENT = 50;              -- no error, no warning... but no effect (max is 101)
INSERT INTO a (v) VALUES (8);                   -- 102, not 50
SELECT * FROM a ORDER BY id;
-- id  | v
-- 1   | 5
-- 100 | 6
-- 101 | 7
-- 102 | 8

-- Case 4: TRUNCATE resets to 1 (drops and recreates the table; DDL, cannot roll back, fails if FKs reference it)
TRUNCATE TABLE a;
INSERT INTO a (v) VALUES (9);
SELECT * FROM a;
-- id | v
-- 1  | 9
```

The counter is a table-level property, separate from the rows. DELETE removes rows only; TRUNCATE rebuilds the table, so the counter restarts; ALTER sets it but InnoDB enforces counter > current max to avoid duplicate keys, so a too-small value is raised silently.
हिंदी: Counter rows से अलग property है; TRUNCATE table दोबारा बनाता है इसलिए reset; ALTER छोटा value दे तो InnoDB उसे MAX+1 कर देता है।

## [Q167. MySQL ENUM — Internal Storage + Pitfalls](../../sql-practice/09-mysql-specific/167-mysql-enum-internal-storage-and-pitfalls.md)

**Q.**

How does MySQL store an ENUM column internally, how does sorting work, what happens on invalid values, and why do many teams avoid ENUM in favour of a lookup table?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE support_tickets (
  id     INT AUTO_INCREMENT PRIMARY KEY,
  status ENUM('open','in_progress','resolved','closed') NOT NULL DEFAULT 'open'
);

INSERT INTO support_tickets (status) VALUES
  ('open'),('closed'),('resolved'),('in_progress'),('open');

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: see the hidden integer index (+0 casts to the number)
SELECT id, status, status + 0 AS enum_index FROM support_tickets ORDER BY id;
-- id | status      | enum_index
-- 1  | open        | 1
-- 2  | closed      | 4
-- 3  | resolved    | 3
-- 4  | in_progress | 2
-- 5  | open        | 1

-- Step 2: ORDER BY uses the index = definition order (a feature when order is meaningful!)
SELECT id, status FROM support_tickets ORDER BY status, id;
-- 1 open | 5 open | 4 in_progress | 3 resolved | 2 closed

-- Alphabetical needs a cast:
SELECT id, status FROM support_tickets ORDER BY CAST(status AS CHAR), id;
-- 2 closed | 4 in_progress | 1 open | 5 open | 3 resolved

-- Step 3: invalid value
INSERT INTO support_tickets (status) VALUES ('reopened');
-- strict mode (default): ERROR 1265 (01000): Data truncated for column 'status' at row 1

-- Step 4: the numeric trap — a number is treated as an INDEX, not a string
INSERT INTO support_tickets (status) VALUES (2);      -- stores 'in_progress' (index 2)!
SELECT id, status FROM support_tickets WHERE status = 2;      -- matches by index
SELECT id FROM support_tickets WHERE status = '2';            -- compares with the string '2' -> no rows
INSERT INTO support_tickets (status) VALUES (0);
-- ERROR 1265: Data truncated  (index 0 is the special "error" value '' — only reachable with non-strict sql_mode)

-- Step 5: non-strict sql_mode silently stores the empty-string error value
SET SESSION sql_mode = '';
INSERT INTO support_tickets (status) VALUES ('reopened');     -- stored as '' with index 0, just a warning
SELECT id, status, status + 0 AS idx FROM support_tickets ORDER BY id DESC LIMIT 1;
-- status = '' | idx = 0
SET SESSION sql_mode = DEFAULT;

-- Step 6: how the definition is recorded
SELECT COLUMN_TYPE FROM information_schema.COLUMNS
WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'support_tickets' AND COLUMN_NAME = 'status';
-- enum('open','in_progress','resolved','closed')
```

The table definition holds the string list and each row stores only the position (1..N, 0 = invalid), which is why the column is tiny and sorts by definition order. Anything that touches the list (add, reorder, rename) rewrites metadata or data, and numeric literals are interpreted as positions.
हिंदी: Rows में सिर्फ position रहती है, strings table definition में; इसलिए छोटा storage, लेकिन list बदलना और number literals risky हैं।

## [Q168. MySQL JSON Data Type — Real Usage](../../sql-practice/09-mysql-specific/168-mysql-json-data-type-real-usage.md)

**Q.**

Store semi-structured event payloads in a MySQL JSON column. Show: extracting values (`->` vs `->>`), filtering, searching arrays, updating a path, exploding an array with JSON_TABLE, and indexing a JSON field. What type pitfalls bite in production?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE user_events (
  id         INT AUTO_INCREMENT PRIMARY KEY,
  user_id    INT NOT NULL,
  event_type VARCHAR(30) NOT NULL,
  payload    JSON NOT NULL
);

INSERT INTO user_events (user_id, event_type, payload) VALUES
 (1,'checkout','{"cart_total": 1499.50, "coupon": "NEW10", "items": [{"sku":"A1","qty":2},{"sku":"B7","qty":1}], "device": {"os":"android","app_ver":"5.2"}}'),
 (2,'checkout','{"cart_total": 320.00, "coupon": null, "items": [{"sku":"C3","qty":1}], "device": {"os":"ios","app_ver":"5.1"}}'),
 (3,'login',   '{"device": {"os":"android","app_ver":"5.2"}, "ip":"10.0.0.7"}'),
 (1,'checkout','{"cart_total": 80.00, "items": [{"sku":"A1","qty":1}], "device": {"os":"web"}}');

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: -> returns JSON, ->> returns text; JSON null vs missing key vs SQL NULL
SELECT id, payload->'$.coupon' AS coupon_json, payload->>'$.coupon' AS coupon_text FROM user_events ORDER BY id;
-- id | coupon_json | coupon_text
-- 1  | "NEW10"     | NEW10
-- 2  | null        | null        <- JSON null (a 4-char string with ->>)
-- 3  | NULL        | NULL        <- key missing = SQL NULL
-- 4  | NULL        | NULL

-- Step 2: comparison type pitfall
SELECT id FROM user_events WHERE payload->>'$.cart_total' > 1000;     -- numeric compare   -> 1
SELECT id FROM user_events WHERE payload->>'$.cart_total' > '1000';   -- STRING compare    -> 1, 2, 4  (WRONG!)
SELECT id FROM user_events WHERE CAST(payload->>'$.cart_total' AS DECIMAL(10,2)) > 1000;   -- explicit -> 1

-- Step 3: search inside arrays
SELECT id FROM user_events WHERE JSON_CONTAINS(payload->'$.items', '{"sku":"A1"}') ORDER BY id;   -- 1, 4
SELECT id FROM user_events WHERE 'B7' MEMBER OF (payload->'$.items[*].sku');                       -- 1
SELECT id, JSON_LENGTH(payload,'$.items') AS item_kinds FROM user_events WHERE event_type='checkout';
-- 1 -> 2 | 2 -> 1 | 4 -> 1

-- Step 4: partial updates (do not rewrite the whole document in the app)
UPDATE user_events SET payload = JSON_SET(payload, '$.coupon', 'VIP20', '$.device.app_ver', '5.3') WHERE id = 2;
UPDATE user_events SET payload = JSON_REMOVE(payload, '$.ip') WHERE id = 3;
SELECT payload FROM user_events WHERE id = 3;
-- {"device": {"os": "android", "app_ver": "5.2"}}
-- Note: MySQL normalizes key order (shorter keys first), so the stored text differs from what you inserted.

-- Step 5: turn an array into rows
SELECT jt.sku, SUM(jt.qty) AS total_qty
FROM user_events e,
     JSON_TABLE(e.payload, '$.items[*]' COLUMNS (sku VARCHAR(10) PATH '$.sku', qty INT PATH '$.qty')) jt
GROUP BY jt.sku ORDER BY jt.sku;
-- sku | total_qty
-- A1  | 3
-- B7  | 1
-- C3  | 1

-- Step 6: indexing — generated column (works in 5.7+) and functional index (8.0.13+)
ALTER TABLE user_events
  ADD COLUMN os VARCHAR(20) GENERATED ALWAYS AS (payload->>'$.device.os') VIRTUAL,
  ADD INDEX idx_os (os);
EXPLAIN SELECT id FROM user_events WHERE os = 'android';
-- type=ref | key=idx_os | key_len=83 | Extra=Using index

ALTER TABLE user_events ADD INDEX idx_total ((CAST(payload->>'$.cart_total' AS DECIMAL(10,2))));   -- functional index
ALTER TABLE user_events ADD INDEX idx_skus  ((CAST(payload->'$.items[*].sku' AS CHAR(10) ARRAY))); -- multi-valued index for MEMBER OF / JSON_CONTAINS

-- Step 7: invalid JSON is rejected on write
INSERT INTO user_events (user_id,event_type,payload) VALUES (9,'x','{bad json}');
-- ERROR 3140 (22032): Invalid JSON text: "Missing a name for object member." ...
```

JSON is parsed once on write into a binary form, so path lookups are fast and invalid documents never get stored. Indexes work only on values extracted via a generated column / functional index (or a multi-valued index for arrays), because the document itself has no natural ordering.
हिंदी: JSON write पर parse होकर binary में जाता है; index सिर्फ extracted value (generated column / functional / multi-valued) पर बनता है।

## [Q169. MySQL GROUP BY Mode — ONLY_FULL_GROUP_BY](../../sql-practice/09-mysql-specific/169-mysql-group-by-mode-only-full-group-by.md)

**Q.**

Why does `SELECT dept_id, name, MAX(salary) FROM employees GROUP BY dept_id` fail with error 1055, what did old MySQL do instead, and what are the correct ways to get "the employee with the max salary per department"?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE employees (id INT PRIMARY KEY, name VARCHAR(50), dept_id INT, salary DECIMAL(10,2));
INSERT INTO employees VALUES
  (1,'Alice',10,90000),(2,'Bob',10,70000),
  (3,'Carol',20,80000),(4,'Dave',20,95000),(5,'Eve',30,60000);

CREATE TABLE depts (id INT PRIMARY KEY, name VARCHAR(50));
INSERT INTO depts VALUES (10,'Eng'),(20,'Sales'),(30,'HR');

-- ============================================
-- SOLUTION
-- ============================================

SELECT @@SESSION.sql_mode;
-- ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION

-- Step 1: the failing query
SELECT dept_id, name, MAX(salary) FROM employees GROUP BY dept_id;
-- ERROR 1055 (42000): Expression #2 of SELECT list is not in GROUP BY clause and contains
-- nonaggregated column 't.employees.name' which is not functionally dependent on columns in GROUP BY clause;
-- this is incompatible with sql_mode=only_full_group_by

-- Step 2: what the mode protected you from (turn it off for this session only)
SET SESSION sql_mode = (SELECT REPLACE(@@sql_mode, 'ONLY_FULL_GROUP_BY', ''));
SELECT dept_id, name, MAX(salary) AS max_sal FROM employees GROUP BY dept_id ORDER BY dept_id;
-- dept_id | name  | max_sal
-- 10      | Alice | 90000.00
-- 20      | Carol | 95000.00   <- WRONG: Carol earns 80000; 95000 is Dave's salary
-- 30      | Eve   | 60000.00
SET SESSION sql_mode = DEFAULT;

-- Step 3: correct fix A — join to the aggregate
SELECT e.dept_id, e.name, e.salary
FROM employees e
JOIN (SELECT dept_id, MAX(salary) AS max_sal FROM employees GROUP BY dept_id) m
  ON m.dept_id = e.dept_id AND m.max_sal = e.salary
ORDER BY e.dept_id;
-- 10 Alice 90000.00 | 20 Dave 95000.00 | 30 Eve 60000.00      (ties would return several rows)

-- Step 4: correct fix B — window function (MySQL 8.0+)
SELECT dept_id, name, salary
FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS rn FROM employees) t
WHERE rn = 1 ORDER BY dept_id;
-- same 3 rows

-- Step 5: when you truly don't care which value — say so explicitly
SELECT dept_id, ANY_VALUE(name) AS some_name, MAX(salary) AS max_sal
FROM employees GROUP BY dept_id ORDER BY dept_id;
-- (name is arbitrary: here Alice/Carol/Eve)

-- Step 6: functional dependency is allowed — grouping by the PK lets you select other columns of that table
SELECT d.id, d.name, COUNT(e.id) AS headcount
FROM depts d LEFT JOIN employees e ON e.dept_id = d.id
GROUP BY d.id ORDER BY d.id;                -- OK: d.name depends on d.id
-- 10 Eng 2 | 20 Sales 2 | 30 HR 1

SELECT d.id, d.name, COUNT(e.id) AS headcount
FROM depts d LEFT JOIN employees e ON e.dept_id = d.id GROUP BY d.name;
-- ERROR 1055: d.id is not functionally dependent on d.name (name is not unique)
```

For each group there is one output row, so each selected column needs exactly one value per group: either a grouping column, an aggregate, or something fully determined by the grouping columns (e.g. other columns of a table when you group by its PK). If not, MySQL can't know which row's value you meant.
हिंदी: हर group की एक ही output row बनती है, इसलिए हर column का एक निश्चित value होना चाहिए — grouping column, aggregate, या उस पर निर्भर column।

## [Q170. MySQL EXPLAIN — key_len, ref, Extra](../../sql-practice/09-mysql-specific/170-mysql-explain-key-len-ref-extra.md)

**Q.**

Read an EXPLAIN plan: use `key_len` to tell how many columns of a composite index are really used, `ref` to see what each index lookup is compared to, and `Extra` (Using index, Using where, Using filesort, Using temporary) to spot problems.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

SET SESSION cte_max_recursion_depth = 5000;     -- needed to generate 3000 rows with a recursive CTE

CREATE TABLE customers (
  id INT PRIMARY KEY, email VARCHAR(100) NOT NULL, city VARCHAR(50),
  UNIQUE KEY uq_email (email)
);
CREATE TABLE orders (
  id          INT PRIMARY KEY AUTO_INCREMENT,
  customer_id INT NOT NULL,
  status      VARCHAR(20) NOT NULL,
  note        VARCHAR(50) NULL,
  created_at  DATETIME NOT NULL,
  KEY idx_cust_status_created (customer_id, status, created_at),
  KEY idx_note (note)
) ENGINE=InnoDB;                                -- utf8mb4: 4 bytes per character

INSERT INTO customers
SELECT n, CONCAT('user',n,'@shop.com'), ELT(1+n%3,'Pune','Delhi','Mumbai')
FROM (WITH RECURSIVE s(n) AS (SELECT 1 UNION ALL SELECT n+1 FROM s WHERE n<200) SELECT n FROM s) x;

INSERT INTO orders (customer_id,status,note,created_at)
SELECT 1+n%200, ELT(1+n%3,'paid','pending','shipped'), IF(n%5=0,NULL,'x'), DATE_ADD('2024-01-01', INTERVAL n HOUR)
FROM (WITH RECURSIVE s(n) AS (SELECT 1 UNION ALL SELECT n+1 FROM s WHERE n<3000) SELECT n FROM s) x;

ANALYZE TABLE customers, orders;

-- ============================================
-- SOLUTION  (columns shown: type | key | key_len | ref | rows | Extra)
-- ============================================

-- key_len arithmetic:  customer_id INT NOT NULL = 4
--                      status VARCHAR(20) NOT NULL utf8mb4 = 20*4 + 2 (length bytes) = 82
--                      created_at DATETIME NOT NULL = 5
--                      nullable column adds +1

-- Q1: first column only
EXPLAIN SELECT id FROM orders WHERE customer_id = 7;
-- ref | idx_cust_status_created | 4  | const       | 15 | Using index

-- Q2: first two columns -> key_len 4 + 82 = 86, ref has two consts
EXPLAIN SELECT id FROM orders WHERE customer_id = 7 AND status = 'paid';
-- ref | idx_cust_status_created | 86 | const,const | 5  | Using index

-- Q3: range on the 3rd column -> uses all three (4+82+5 = 91), type becomes range
EXPLAIN SELECT id FROM orders WHERE customer_id = 7 AND status = 'paid' AND created_at >= '2024-03-01';
-- range | idx_cust_status_created | 91 | NULL | 2 | Using where; Using index

-- Q4: skipping the middle column -> key_len stays 4: created_at is only a filter, not a seek
EXPLAIN SELECT id FROM orders WHERE customer_id = 7 AND created_at >= '2024-03-01';
-- ref | idx_cust_status_created | 4 | const | 15 | Using where; Using index   (filtered 33.33%)

-- Q5: SELECT * is not covered (needs note) -> must fetch rows; and ORDER BY id forces a sort
EXPLAIN SELECT * FROM orders WHERE customer_id = 7 ORDER BY id DESC;
-- ref | idx_cust_status_created | 4 | const | 15 | Using filesort

-- Q6: leading column missing -> index unusable, full scan + sort
EXPLAIN SELECT * FROM orders WHERE status = 'paid' ORDER BY created_at;
-- ALL | NULL | NULL | NULL | 3000 | Using where; Using filesort     (filtered 10.00)

-- Q7: unique key lookup -> best case "const"
EXPLAIN SELECT * FROM customers WHERE email = 'user5@shop.com';
-- const | uq_email | 402 | const | 1 | NULL        (100*4 + 2 = 402)

-- Q8: leading wildcard LIKE -> no index
EXPLAIN SELECT * FROM customers WHERE email LIKE '%5@shop.com';
-- ALL | NULL | NULL | NULL | 200 | Using where

-- Q9: nullable column -> key_len = 50*4 + 2 + 1 = 203
EXPLAIN SELECT id FROM orders WHERE note IS NULL;
-- ref | idx_note | 203 | const | 600 | Using where; Using index

-- Q10: GROUP BY on a non-prefix column -> temporary table
EXPLAIN SELECT status, COUNT(*) FROM orders GROUP BY status;
-- index | idx_cust_status_created | 91 | NULL | 3000 | Using index; Using temporary

-- Q11: join - ref shows the driving column (output of a join run on this data)
EXPLAIN SELECT o.id, c.email FROM orders o JOIN customers c ON c.id = o.customer_id
WHERE o.status = 'paid' AND o.customer_id < 5;
-- c: range PRIMARY  4  NULL         4 | Using where
-- o: ref   idx_cust_status_created 86 t.c.id,const 5 | Using index

-- Q12: actual vs estimated rows
EXPLAIN ANALYZE SELECT id FROM orders WHERE customer_id = 7 AND status = 'paid';
-- -> Covering index lookup on orders using idx_cust_status_created (customer_id = 7, status = 'paid')
--    (cost=0.761 rows=5) (actual time=0.00429..0.0055 rows=5 loops=1)       (timings vary per run)
```

The optimizer reports the index bytes used per lookup, so dividing key_len into column sizes tells you how far into a composite index the seek goes; later columns after a gap or a range are only filtered. `Using index` means the index alone answered the query, while filesort/temporary mean extra sorting or grouping work.
हिंदी: key_len को columns के size में तोड़कर देखो कितना index इस्तेमाल हुआ; "Using index" = covering, filesort/temporary = extra काम।

## [Q171. MySQL 8.0 Window Functions](../../sql-practice/09-mysql-specific/171-mysql-8-window-functions.md)

**Q.**

MySQL 5.7 had no window functions. What does 8.0 give us? Using a `sales` table, show per-region ranking (ROW_NUMBER / RANK / DENSE_RANK), a running total, month-over-month delta with LAG, a 2-row moving average, NTILE, and a named WINDOW clause. What are the restrictions?

**A.**

```sql
-- ============================================
-- SETUP (verified on MySQL 9.1.0; same on 8.0)
-- ============================================

CREATE TABLE sales (
  id        INT PRIMARY KEY,
  region    VARCHAR(20),
  rep       VARCHAR(30),
  sale_date DATE,
  amount    DECIMAL(10,2)
);

INSERT INTO sales VALUES
(1,'North','Asha', '2024-01-05',1000),(2,'North','Ravi', '2024-01-12',1500),
(3,'North','Asha', '2024-02-03',1500),(4,'South','Meera','2024-01-20', 800),
(5,'South','Kabir','2024-02-11',1200),(6,'South','Meera','2024-03-02', 950),
(7,'North','Ravi', '2024-03-15',2000);

-- ============================================
-- 1) Ranking functions + NAMED WINDOW (MySQL 8.0 supports WINDOW clause)
-- ============================================

SELECT id, region, amount,
       ROW_NUMBER() OVER w AS rn,      -- 1,2,3,4 (no ties)
       RANK()       OVER w AS rnk,     -- ties share rank, gap after
       DENSE_RANK() OVER w AS drnk     -- ties share rank, no gap
FROM sales
WINDOW w AS (PARTITION BY region ORDER BY amount DESC)
ORDER BY region, rn;

-- Result:
-- id | region | amount  | rn | rnk | drnk
-- 7  | North  | 2000.00 | 1  | 1   | 1
-- 2  | North  | 1500.00 | 2  | 2   | 2
-- 3  | North  | 1500.00 | 3  | 2   | 2     <- tie: rank 2, next is 4
-- 1  | North  | 1000.00 | 4  | 4   | 3
-- 5  | South  | 1200.00 | 1  | 1   | 1
-- 6  | South  |  950.00 | 2  | 2   | 2
-- 4  | South  |  800.00 | 3  | 3   | 3
-- (rn for the tied 2/3 rows is arbitrary unless you add a tiebreaker)

-- ============================================
-- 2) Running total + LAG (previous row) + delta
-- ============================================

SELECT id, sale_date, amount,
       SUM(amount) OVER (ORDER BY sale_date, id)        AS running_total,
       LAG(amount) OVER (ORDER BY sale_date, id)        AS prev_amt,
       amount - LAG(amount, 1, 0) OVER (ORDER BY sale_date, id) AS delta  -- 3rd arg = default
FROM sales ORDER BY sale_date, id;

-- Result:
-- id | sale_date  | amount  | running_total | prev_amt | delta
-- 1  | 2024-01-05 | 1000.00 | 1000.00       | NULL     | 1000.00
-- 2  | 2024-01-12 | 1500.00 | 2500.00       | 1000.00  | 500.00
-- 4  | 2024-01-20 |  800.00 | 3300.00       | 1500.00  | -700.00
-- 3  | 2024-02-03 | 1500.00 | 4800.00       |  800.00  | 700.00
-- 5  | 2024-02-11 | 1200.00 | 6000.00       | 1500.00  | -300.00
-- 6  | 2024-03-02 |  950.00 | 6950.00       | 1200.00  | -250.00
-- 7  | 2024-03-15 | 2000.00 | 8950.00       |  950.00  | 1050.00

-- ============================================
-- 3) Moving average with an explicit frame
-- ============================================

SELECT id, region, amount,
       ROUND(AVG(amount) OVER (
         PARTITION BY region ORDER BY sale_date, id
         ROWS BETWEEN 1 PRECEDING AND CURRENT ROW), 2) AS mov_avg2
FROM sales ORDER BY region, sale_date;

-- Result:
-- id | region | amount  | mov_avg2
-- 1  | North  | 1000.00 | 1000.00
-- 2  | North  | 1500.00 | 1250.00
-- 3  | North  | 1500.00 | 1500.00
-- 7  | North  | 2000.00 | 1750.00
-- 4  | South  |  800.00 |  800.00
-- 5  | South  | 1200.00 | 1000.00
-- 6  | South  |  950.00 | 1075.00

-- ============================================
-- 4) NTILE — split into 2 buckets
-- ============================================

SELECT id, amount, NTILE(2) OVER (ORDER BY amount DESC, id) AS half
FROM sales ORDER BY half, id;

-- Result: half=1 -> ids 2,3,5,7 (the 4 biggest amounts); half=2 -> ids 1,4,6
-- (7 rows / 2 buckets: first bucket gets the extra row)
```

The window is evaluated after WHERE/GROUP BY/HAVING and before the final ORDER BY, so each row keeps its identity but sees its partition. PARTITION BY = groups, ORDER BY inside OVER = sequence, frame (ROWS/RANGE) = which neighbours count. Without a frame, an ORDER BY aggregate defaults to RANGE UNBOUNDED PRECEDING TO CURRENT ROW (peers included).
हिंदी: PARTITION BY = group, ORDER BY = क्रम, frame = कौन सी rows गिननी हैं।

## [Q172. MySQL 8.0 CTEs (WITH and WITH RECURSIVE)](../../sql-practice/09-mysql-specific/172-mysql-8-ctes.md)

**Q.**

Show non-recursive and recursive CTEs in MySQL 8.0: (a) reuse a monthly-totals CTE, (b) walk an employee hierarchy with a level and path, (c) generate a number series. What stops an infinite recursion? How do MySQL and PostgreSQL CTEs differ?

**A.**

```sql
-- ============================================
-- SETUP (verified on MySQL 9.1.0)
-- ============================================

CREATE TABLE sales (id INT PRIMARY KEY, region VARCHAR(20), sale_date DATE, amount DECIMAL(10,2));
INSERT INTO sales VALUES
(1,'North','2024-01-05',1000),(2,'North','2024-01-12',1500),(3,'North','2024-02-03',1500),
(4,'South','2024-01-20', 800),(5,'South','2024-02-11',1200),(6,'South','2024-03-02', 950),
(7,'North','2024-03-15',2000);

CREATE TABLE emp (id INT PRIMARY KEY, name VARCHAR(30), manager_id INT);
INSERT INTO emp VALUES (1,'Priya (CEO)',NULL),(2,'Rahul',1),(3,'Sneha',1),
                       (4,'Amit',2),(5,'Neha',2),(6,'Vikram',4);

-- ============================================
-- (a) Non-recursive CTEs: months above the average month
-- ============================================

WITH monthly AS (
  SELECT DATE_FORMAT(sale_date,'%Y-%m') AS ym, SUM(amount) AS tot
  FROM sales GROUP BY ym
),
avg_all AS (SELECT AVG(tot) AS a FROM monthly)     -- 2nd CTE can use the 1st
SELECT m.ym, m.tot, ROUND(a.a,2) AS avg_tot
FROM monthly m, avg_all a
WHERE m.tot > a.a;

-- Result:
-- ym      | tot     | avg_tot
-- 2024-01 | 3300.00 | 2983.33

-- ============================================
-- (b) Recursive CTE: org chart with level + path
-- ============================================

WITH RECURSIVE org AS (
  SELECT id, name, manager_id, 0 AS lvl,
         CAST(name AS CHAR(200)) AS path           -- cast so column is wide enough for later rows
  FROM emp WHERE manager_id IS NULL                -- anchor: the root
  UNION ALL
  SELECT e.id, e.name, e.manager_id, o.lvl + 1,
         CONCAT(o.path, ' > ', e.name)
  FROM emp e JOIN org o ON e.manager_id = o.id     -- recursive member
)
SELECT * FROM org ORDER BY path;

-- Result:
-- id | name        | manager_id | lvl | path
-- 1  | Priya (CEO) | NULL       | 0   | Priya (CEO)
-- 2  | Rahul       | 1          | 1   | Priya (CEO) > Rahul
-- 4  | Amit        | 2          | 2   | Priya (CEO) > Rahul > Amit
-- 6  | Vikram      | 4          | 3   | Priya (CEO) > Rahul > Amit > Vikram
-- 5  | Neha        | 2          | 2   | Priya (CEO) > Rahul > Neha
-- 3  | Sneha       | 1          | 1   | Priya (CEO) > Sneha

-- ============================================
-- (c) Number series (MySQL has no generate_series)
-- ============================================

WITH RECURSIVE nums AS (SELECT 1 AS n UNION ALL SELECT n + 1 FROM nums WHERE n < 5)
SELECT * FROM nums;
-- Result: n = 1,2,3,4,5

-- ============================================
-- Runaway recursion guard
-- ============================================

SHOW VARIABLES LIKE 'cte_max_recursion_depth';   -- 1000 by default
SET SESSION cte_max_recursion_depth = 10;
WITH RECURSIVE r AS (SELECT 1 AS n UNION ALL SELECT n + 1 FROM r) SELECT COUNT(*) FROM r;
-- ERROR 3636 (HY000): Recursive query aborted after 11 iterations.
--   Try increasing @@cte_max_recursion_depth to a larger value.
-- NOTE: for 5000 rows via recursion you must raise it (e.g. 10000) — also verified.
```

The anchor runs once; the recursive member then runs repeatedly on the rows produced by the previous iteration until it returns nothing. MySQL aborts when iterations exceed `cte_max_recursion_depth` (default 1000) — a safety net against cycles.
हिंदी: Anchor एक बार चलता है, फिर recursive हिस्सा तब तक जब तक नई row न मिले; depth limit से infinite loop रुकता है।

## [Q173. MySQL 8.0 Invisible Indexes](../../sql-practice/09-mysql-specific/173-mysql-8-invisible-indexes.md)

**Q.**

You suspect an index on `customers(city)` is unused and want to drop it, but dropping and rebuilding a big index is risky. How do invisible indexes let you test the removal safely? How do you verify it, and what are the limits?

**A.**

```sql
-- ============================================
-- SETUP (verified on MySQL 9.1.0)
-- ============================================

CREATE TABLE customers (
  id         INT PRIMARY KEY,
  email      VARCHAR(100),
  city       VARCHAR(50),
  created_at DATETIME
);

-- 5000 rows via recursive CTE (default depth limit is 1000, so raise it)
SET SESSION cte_max_recursion_depth = 10000;
INSERT INTO customers
WITH RECURSIVE n AS (SELECT 1 AS i UNION ALL SELECT i + 1 FROM n WHERE i < 5000)
SELECT i, CONCAT('u', i, '@x.com'), CONCAT('city', i % 50), NOW() FROM n;

CREATE INDEX idx_city ON customers(city);
ANALYZE TABLE customers;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: hide the index from the optimizer
ALTER TABLE customers ALTER INDEX idx_city INVISIBLE;

-- Step 2: check the plan -> full table scan now
EXPLAIN SELECT * FROM customers WHERE city = 'city7';
-- id | select_type | table     | type | possible_keys | key  | rows | filtered | Extra
-- 1  | SIMPLE      | customers | ALL  | NULL          | NULL | 5000 | 2.00     | Using where

-- Step 3: this one session can still "see" it (default is use_invisible_indexes=off)
SET SESSION optimizer_switch = 'use_invisible_indexes=on';
EXPLAIN SELECT * FROM customers WHERE city = 'city7';
-- 1  | SIMPLE      | customers | ref  | idx_city      | idx_city | rows 100 | 100.00 | NULL
SET SESSION optimizer_switch = 'use_invisible_indexes=off';

-- Step 4a: queries regressed? bring it back instantly
ALTER TABLE customers ALTER INDEX idx_city VISIBLE;
-- Step 4b: no regression after a full business cycle? then really drop it
-- DROP INDEX idx_city ON customers;

-- Inspect state
SELECT index_name, is_visible
FROM information_schema.statistics
WHERE table_schema = DATABASE() AND table_name = 'customers';
-- (with idx_city INVISIBLE; the Visible column of SHOW INDEX shows YES/NO as well)
-- INDEX_NAME | IS_VISIBLE
-- idx_city   | NO
-- PRIMARY    | YES

-- Create an index hidden from day one (test a NEW index without affecting plans):
CREATE INDEX idx_email ON customers(email) INVISIBLE;
```

Visibility is just a flag in the data dictionary the optimizer checks; the B-tree is still updated on INSERT/UPDATE/DELETE so it is current when re-enabled. Toggling is a metadata-only change, unlike DROP + CREATE which rebuilds.
हिंदी: Visibility सिर्फ एक flag है, इसलिए ON/OFF तुरंत होता है, rebuild नहीं लगता।

## [Q174. MySQL Replication — Async vs Semi-Sync](../../sql-practice/09-mysql-specific/174-mysql-replication-async-vs-semi-sync.md)

**Q.**

Explain the difference between asynchronous and semi-synchronous replication in MySQL. When does a commit return to the client in each mode? How do you enable semi-sync, what happens if the replica disappears, and what data-loss guarantee do you actually get?

**A.**

```sql
-- ============================================
-- NOTE: what was actually run
-- ============================================
-- Verified on a SINGLE MySQL 9.1.0 server (no replica attached): plugin install,
-- variables, status counters and the timeout fallback below are real output.
-- A real source+replica pair (CHANGE REPLICATION SOURCE TO ..., START REPLICA)
-- was NOT run here; those commands are standard syntax but unverified.

-- ============================================
-- SETUP (run on SOURCE, then on each REPLICA)
-- ============================================

-- Source:
INSTALL PLUGIN rpl_semi_sync_source SONAME 'semisync_source.so';
SET GLOBAL rpl_semi_sync_source_enabled = 1;
SET GLOBAL rpl_semi_sync_source_timeout = 1000;          -- ms to wait for an ACK

-- Replica (names differ before 8.0.26: rpl_semi_sync_master / _slave):
INSTALL PLUGIN rpl_semi_sync_replica SONAME 'semisync_replica.so';
SET GLOBAL rpl_semi_sync_replica_enabled = 1;
STOP REPLICA IO_THREAD; START REPLICA IO_THREAD;          -- re-handshake so semi-sync is negotiated

-- Persist in my.cnf, otherwise it is lost on restart:
--   plugin-load-add = semisync_source.so
--   rpl_semi_sync_source_enabled = 1

-- ============================================
-- SOLUTION: inspect semi-sync state
-- ============================================

SHOW VARIABLES LIKE 'rpl_semi_sync_source%';

-- Result (real output, MySQL 9.1.0):
-- rpl_semi_sync_source_enabled                | ON
-- rpl_semi_sync_source_timeout                | 1000
-- rpl_semi_sync_source_trace_level            | 32
-- rpl_semi_sync_source_wait_for_replica_count | 1
-- rpl_semi_sync_source_wait_no_replica        | ON
-- rpl_semi_sync_source_wait_point             | AFTER_SYNC     <- lossless mode (default since 5.7)

SHOW STATUS LIKE 'Rpl_semi_sync_source_status';
SHOW STATUS LIKE 'Rpl_semi_sync_source_clients';
-- Rpl_semi_sync_source_status  | ON   <- ON = semi-sync active, OFF = degraded to async
-- Rpl_semi_sync_source_clients | 0    <- number of semi-sync replicas connected (0 here: none attached)

-- ============================================
-- WHAT HAPPENS WHEN NO REPLICA ACKs (timed on the test server)
-- ============================================

-- Commit #1 with semi-sync ON and zero replicas: blocked ~1008 ms (= the 1000 ms timeout)
-- Commit #2 immediately after: ~1 ms, because the source already fell back to async
INSERT INTO g VALUES (3);   -- 11:16:40.341 -> 11:16:41.349  (waited for timeout)
INSERT INTO g VALUES (4);   -- 11:16:41.349 -> 11:16:41.350  (no wait)

SHOW STATUS LIKE 'Rpl_semi_sync_source_status';   -- OFF  (auto-degraded)
SHOW STATUS LIKE 'Rpl_semi_sync_source_no_tx';    -- 2    (commits NOT acknowledged by a replica)

-- Semi-sync re-enables itself automatically once a replica catches up and ACKs again.

-- ============================================
-- ASYNC vs SEMI-SYNC at a glance
-- ============================================
-- Mode       Client gets OK when...                    Data-loss window on source crash
-- Async      binlog written + flushed on source         Replica may be missing recent commits
-- Semi-sync  >=1 replica has RECEIVED the event         Near zero (replica has it in relay log)
-- Group Repl majority of members certified the txn      None for committed txns (needs quorum)
```

With `AFTER_SYNC` the source waits for the replica ACK before the storage engine commits, so no other session can see a row that a replica might not have; a crash cannot expose a "phantom" commit. The ACK only means the event reached the replica's relay log, not that it is applied, so replica lag is still possible. If no ACK arrives within `rpl_semi_sync_source_timeout`, the source silently degrades to async.
हिंदी: AFTER_SYNC में replica का relay-log ACK आने के बाद ही commit visible होता है; timeout पर यह चुपचाप async बन जाता है।

## [Q175. MySQL GTID Replication](../../sql-practice/09-mysql-specific/175-mysql-gtid-replication.md)

**Q.**

What is a GTID in MySQL replication? How is it different from file+position replication, how do you enable it online without downtime, and how do you skip a bad transaction on a replica?

**A.**

```sql
-- ============================================
-- NOTE: what was actually run
-- ============================================
-- The online enable steps and the local GTID counters below were run on a single
-- MySQL 9.1.0 server. CHANGE REPLICATION SOURCE / START REPLICA need a second
-- server and were NOT run (marked "not run").

-- ============================================
-- SETUP: enable GTID online (no restart), on every server, in this order
-- ============================================

SET GLOBAL enforce_gtid_consistency = WARN;      -- step 1: watch the error log for unsafe statements
SET GLOBAL enforce_gtid_consistency = ON;        -- step 2: reject statements that cannot be GTID-logged
SET GLOBAL gtid_mode = OFF_PERMISSIVE;           -- step 3..5: must move ONE step at a time
SET GLOBAL gtid_mode = ON_PERMISSIVE;
-- (wait until all replicas/servers accept GTID, anonymous txns drained)
SET GLOBAL gtid_mode = ON;

-- Persist in my.cnf: gtid_mode=ON, enforce_gtid_consistency=ON, log_bin, server_id=<unique>
-- (jumping straight between OFF and ON fails with ERROR 1788; each step is a separate statement - verified.)

SELECT @@gtid_mode;
-- Result (real):
-- @@gtid_mode
-- ON

-- ============================================
-- SOLUTION: see GTIDs being assigned
-- ============================================

CREATE TABLE g (i INT);
INSERT INTO g VALUES (1);
INSERT INTO g VALUES (2);

SELECT @@global.gtid_executed, @@server_uuid\G
-- Result (real, uuid differs on every server):
-- @@global.gtid_executed: ba64da22-dc00-11f1-8364-eea87e7f028a:1-3
--           @@server_uuid: ba64da22-dc00-11f1-8364-eea87e7f028a
-- 3 statements (CREATE + 2 INSERT) = 3 GTIDs: 1,2,3 (each autocommit statement is its own txn)

CREATE TABLE g2 AS SELECT 1 x;       -- allowed under ON in 8.0.21+ (atomic DDL, row-based)
SHOW BINARY LOG STATUS;              -- 8.2+. On 8.0 / 5.7: SHOW MASTER STATUS
-- File          | Position | Executed_Gtid_Set
-- binlog.000004 | 1276     | ba64da22-dc00-11f1-8364-eea87e7f028a:1-4   <- now 1-4

-- ============================================
-- POINT A REPLICA AT THE SOURCE (not run - needs 2 servers)
-- ============================================

CHANGE REPLICATION SOURCE TO
  SOURCE_HOST = 'db-primary.internal',
  SOURCE_USER = 'repl',
  SOURCE_PASSWORD = '********',
  SOURCE_AUTO_POSITION = 1;          -- no file / pos needed - this is the GTID benefit
START REPLICA;
SHOW REPLICA STATUS\G                -- Retrieved_Gtid_Set vs Executed_Gtid_Set shows lag

-- ============================================
-- SKIP ONE BAD TRANSACTION ON A REPLICA (not run)
-- ============================================
-- SQL thread stopped with error on GTID 3E11FA47-...:23
STOP REPLICA;
SET GTID_NEXT = '3E11FA47-71CA-11E1-9E33-C80AA9429562:23';
BEGIN; COMMIT;                       -- empty transaction "consumes" that GTID
SET GTID_NEXT = 'AUTOMATIC';
START REPLICA;

-- file+position equivalent was: SET GLOBAL sql_replica_skip_counter = 1;  (documented as incompatible with GTID auto-position; not run)
```

Each replica stores `gtid_executed`; on connect it sends that set and the source streams only transactions not in it, so duplicates and gaps are detected automatically. An empty transaction under the same GTID marks it as executed, which is how a poison transaction is skipped safely. File+position needs you to compute the exact offset by hand after every failover.
हिंदी: Replica अपना executed GTID set भेजता है, source सिर्फ़ बाकी transactions भेजता है; bad transaction को empty txn से skip किया जाता है।

## [Q176. Galera Cluster — How It Works](../../sql-practice/09-mysql-specific/176-galera-cluster-how-it-works.md)

**Q.**

How does Galera Cluster provide multi-primary MySQL? Explain certification-based (virtually synchronous) replication, what a "certification failure" is, how quorum and split-brain are handled, and how it differs from normal async replication.

**A.**

```sql
-- ============================================
-- NOT RUN: Galera needs the wsrep provider (galera library) and 3 nodes.
-- The stock MySQL 9.1 server used for verification has no wsrep support.
-- Everything below is standard configuration / status, flagged as unverified.
-- ============================================

-- ============================================
-- SETUP: minimal my.cnf on each of 3 nodes (unverified)
-- ============================================
-- [mysqld]
-- binlog_format            = ROW          -- Galera requires row-based
-- default_storage_engine   = InnoDB       -- MyISAM is NOT replicated (experimental only)
-- innodb_autoinc_lock_mode = 2            -- interleaved; needed for multi-writer
-- wsrep_on                 = ON
-- wsrep_provider           = /usr/lib/galera/libgalera_smm.so
-- wsrep_cluster_name       = shop_cluster
-- wsrep_cluster_address    = gcomm://10.0.0.1,10.0.0.2,10.0.0.3
-- wsrep_node_address       = 10.0.0.1
-- wsrep_sst_method         = mariabackup  -- or rsync / xtrabackup-v2 (PXC)

-- Bootstrap first node ONLY (never on a restart of an existing cluster blindly):
--   galera_new_cluster          (MariaDB)
--   systemctl start mysql@bootstrap   (PXC)

-- ============================================
-- SOLUTION: inspect cluster health (unverified output shape)
-- ============================================

SHOW STATUS LIKE 'wsrep_cluster_size';          -- 3
SHOW STATUS LIKE 'wsrep_cluster_status';        -- Primary   (anything else = non-primary partition, refuses writes)
SHOW STATUS LIKE 'wsrep_local_state_comment';   -- Synced    (Donor/Desynced, Joiner, Joined also exist)
SHOW STATUS LIKE 'wsrep_ready';                 -- ON
SHOW STATUS LIKE 'wsrep_flow_control_paused';   -- 0.0 ideal; ->1.0 means slowest node is throttling the whole cluster
SHOW STATUS LIKE 'wsrep_local_cert_failures';   -- counts certification conflicts
SHOW STATUS LIKE 'wsrep_local_bf_aborts';       -- local txns aborted by replicated "brute-force" writes

-- ============================================
-- CERTIFICATION CONFLICT EXAMPLE (two nodes update the same row)
-- ============================================

-- Node A:                                   Node B:
-- BEGIN;                                    BEGIN;
-- UPDATE stock SET qty = qty - 1            UPDATE stock SET qty = qty - 1
--   WHERE sku = 'A100';                       WHERE sku = 'A100';
-- COMMIT;  -- broadcast first, wins         COMMIT;  -- certification fails on B
--                                           -- ERROR 1213 (40001): Deadlock found when trying
--                                           --   to get lock; try restarting transaction
-- Optimistic locking: no cross-node locks while the txn runs. Conflict is found only at COMMIT.
-- Application MUST retry on 1213 / 40001.

-- ============================================
-- Quorum rules
-- ============================================
-- Nodes  | tolerates failure of | note
-- 3      | 1 node               | recommended minimum
-- 2      | 0 nodes              | one dies -> survivor loses quorum -> use garbd arbitrator as 3rd vote
-- 4      | 1 node               | 2/2 split = no quorum, so prefer odd counts
-- Minority partition becomes non-Primary and rejects reads/writes (prevents split-brain).
```

Certification is deterministic: every node checks the incoming write-set against write-sets committed since its snapshot, so all nodes reach the same commit/abort decision without a 2-phase-commit round trip. State transfer for a new/rejoining node uses IST (incremental, gcache) or full SST (donor copy). Quorum (>50% of weighted votes) is what prevents two halves both accepting writes.
हिंदी: Certification हर node पर deterministic है इसलिए सब एक ही फैसला लेते हैं; quorum (>50%) split-brain रोकता है।

## [Q177. MySQL Partitioning — RANGE Example](../../sql-practice/09-mysql-specific/177-mysql-partitioning-range-example.md)

**Q.**

Partition an `orders` table by year using RANGE partitioning. Show partition pruning in EXPLAIN, how to drop old data instantly, how to add a new year, and the restrictions (primary key rule, no foreign keys).

**A.**

```sql
-- ============================================
-- SETUP (verified on MySQL 9.1.0)
-- ============================================

CREATE TABLE orders_part (
  id          BIGINT NOT NULL AUTO_INCREMENT,
  customer_id INT NOT NULL,
  amount      DECIMAL(10,2) NOT NULL,
  created_at  DATE NOT NULL,
  PRIMARY KEY (id, created_at)          -- partition column MUST be part of every unique key
) PARTITION BY RANGE (YEAR(created_at)) (
  PARTITION p2022 VALUES LESS THAN (2023),
  PARTITION p2023 VALUES LESS THAN (2024),
  PARTITION p2024 VALUES LESS THAN (2025),
  PARTITION pmax  VALUES LESS THAN MAXVALUE   -- catch-all so inserts never fail
);

INSERT INTO orders_part (customer_id, amount, created_at) VALUES
 (1,100.00,'2022-03-10'),(2,250.50,'2022-11-02'),(1,75.00,'2023-01-15'),
 (3,310.00,'2023-06-30'),(2,40.00,'2023-12-31'),(4,500.00,'2024-02-14'),
 (1,60.00,'2024-08-08'),(5,900.00,'2025-01-05');

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: where did the rows land?
SELECT PARTITION_NAME, PARTITION_DESCRIPTION, TABLE_ROWS
FROM information_schema.PARTITIONS
WHERE TABLE_SCHEMA = 't' AND TABLE_NAME = 'orders_part'
ORDER BY PARTITION_ORDINAL_POSITION;

-- Result (real; TABLE_ROWS is an estimate):
-- PARTITION_NAME | PARTITION_DESCRIPTION | TABLE_ROWS
-- p2022          | 2023                  | 2
-- p2023          | 2024                  | 3
-- p2024          | 2025                  | 2
-- pmax           | MAXVALUE              | 1

-- Step 2: pruning with a plain range on the column
EXPLAIN SELECT * FROM orders_part
WHERE created_at >= '2023-01-01' AND created_at < '2024-01-01'\G
-- partitions: p2023     <- only ONE partition touched
-- type: ALL, rows: 3    <- full scan INSIDE that partition (no secondary index yet)

-- Step 3: the same logic written with the function
EXPLAIN SELECT * FROM orders_part WHERE YEAR(created_at) = 2023\G
-- partitions: p2022,p2023,p2024,pmax   <- NO pruning on MySQL 9.1.0 (observed)
-- Always filter on the raw column with a range, not YEAR(col) = x.

-- Step 4: retire a whole year instantly (metadata + file drop, no row-by-row delete)
ALTER TABLE orders_part DROP PARTITION p2022;
SELECT COUNT(*) FROM orders_part;
-- COUNT(*) = 6   (the 2 rows from 2022 are gone)

-- Step 5: carve a new year out of the catch-all partition
ALTER TABLE orders_part REORGANIZE PARTITION pmax INTO (
  PARTITION p2025 VALUES LESS THAN (2026),
  PARTITION pmax  VALUES LESS THAN MAXVALUE
);
SELECT PARTITION_NAME, TABLE_ROWS FROM information_schema.PARTITIONS
WHERE TABLE_SCHEMA='t' AND TABLE_NAME='orders_part' ORDER BY PARTITION_ORDINAL_POSITION;
-- p2023 | p2024 | p2025 | pmax   <- new layout (TABLE_ROWS showed 0 right after reorganize:
--                                    stale stats; run ANALYZE TABLE to refresh. Data itself was intact.)

-- ============================================
-- RESTRICTION: PK must include the partition column
-- ============================================
CREATE TABLE bad (id INT PRIMARY KEY, d DATE)
PARTITION BY RANGE (YEAR(d)) (PARTITION p0 VALUES LESS THAN (2030));
-- ERROR 1503 (HY000): A PRIMARY KEY must include all columns in the table's partitioning function
```

Each partition is its own InnoDB tablespace segment, so dropping or truncating one is a cheap file operation and queries with a range on the partition expression read only the matching partitions. The PK-must-contain-the-partition-key rule exists because uniqueness is enforced per partition, not globally. Partitioning helps data lifecycle and scans; it does not make every query faster.
हिंदी: हर partition अलग segment है, इसलिए DROP सस्ता है; uniqueness per-partition चेक होती है, इसलिए PK में partition column ज़रूरी है।

## [Q178. MySQL Slow Query Log Analysis](../../sql-practice/09-mysql-specific/178-mysql-slow-query-log-analysis.md)

**Q.**

How do you enable the MySQL slow query log, what does an entry contain, and how do you find the worst queries using `mysqldumpslow` and `performance_schema`? What is the right `long_query_time`, and what is the gotcha when you change it at runtime?

**A.**

```sql
-- ============================================
-- SETUP (verified on MySQL 9.1.0)
-- ============================================

SET GLOBAL slow_query_log_file = '/var/log/mysql/slow.log';
SET GLOBAL slow_query_log = ON;
SET GLOBAL long_query_time = 0.05;            -- seconds, fractions allowed. Production: 0.5-1s, tune down
SET GLOBAL log_queries_not_using_indexes = OFF; -- ON is noisy (logs tiny-table scans)
-- also useful: min_examined_row_limit, log_slow_extra=ON (8.0.14+, more fields), log_slow_admin_statements

CREATE TABLE big (id INT AUTO_INCREMENT PRIMARY KEY, user_id INT, payload VARCHAR(50));
SET SESSION cte_max_recursion_depth = 10000;  -- default 1000, my fill CTE needed more
INSERT INTO big (user_id, payload)
  WITH RECURSIVE n AS (SELECT 1 i UNION ALL SELECT i+1 FROM n WHERE i < 5000)
  SELECT i % 500, 'x' FROM n;
INSERT INTO big (user_id, payload) SELECT user_id, payload FROM big;   -- doubled 3 times -> 40,000 rows
INSERT INTO big (user_id, payload) SELECT user_id, payload FROM big;
INSERT INTO big (user_id, payload) SELECT user_id, payload FROM big;
SELECT SLEEP(0.2);                            -- deliberately slow statement

-- ============================================
-- SOLUTION: read the log entry
-- ============================================
-- Real slow.log entry (timestamps trimmed):
-- # Time: 2026-11-09T05:45:56.160963Z
-- # User@Host: root[root] @ localhost []  Id:    11
-- # Query_time: 0.205322  Lock_time: 0.000000 Rows_sent: 1  Rows_examined: 1
-- SELECT SLEEP(0.2);
--
-- # Query_time: 0.056246  Lock_time: 0.000001 Rows_sent: 0  Rows_examined: 20000
-- INSERT INTO big (user_id,payload) SELECT user_id,payload FROM big;
--
-- Key signal: Rows_examined >> Rows_sent  = missing/poor index (here: examined 20000, sent 0).

-- Aggregate with the bundled Perl script (shell, real output):
--   mysqldumpslow -s t -t 5 slow.log        (-s t = sort by total time, -t 5 = top 5)
-- Count: 1  Time=0.21s (0s)  Lock=0.00s (0s)  Rows=1.0 (1), root[root]@localhost
--   SELECT SLEEP(N.N)
-- Count: 1  Time=0.06s (0s)  Lock=0.00s (0s)  Rows=0.0 (0), root[root]@localhost
--   INSERT INTO big (user_id,payload) SELECT user_id,payload FROM big
-- (literals are normalised to N / 'S' so identical shapes group together)
-- My run printed "Died at ... line 163" after the report on 9.1.0 (script trips on the header lines);
-- the grouped output above was still produced. pt-query-digest (Percona) is the sturdier tool.

-- ============================================
-- No file needed: performance_schema digest (real output)
-- ============================================
SELECT DIGEST_TEXT, COUNT_STAR,
       ROUND(SUM_TIMER_WAIT/1e9,1) AS total_ms,
       SUM_ROWS_EXAMINED, SUM_NO_INDEX_USED
FROM performance_schema.events_statements_summary_by_digest
WHERE SCHEMA_NAME = 't'
ORDER BY SUM_TIMER_WAIT DESC LIMIT 3;
-- DIGEST_TEXT                                       | COUNT_STAR | total_ms | SUM_ROWS_EXAMINED | SUM_NO_INDEX_USED
-- SELECT `SLEEP` (?)                                | 1          | 205.4    | 1                 | 0
-- INSERT INTO `big` (...) SELECT ... FROM `big`     | 3          | 108.5    | 35000             | 3
-- INSERT INTO `big` (...) WITH RECURSIVE ...        | 2          | 20.7     | 5000              | 2
```

The log is written after execution, so it captures real elapsed time, lock time and rows examined per statement; grouping by normalised text shows which query shape costs the most in total (1000 x 0.3s beats one 5s report). The digest table keeps the same aggregates in memory without log I/O.
हिंदी: Log execution के बाद लिखा जाता है, इसलिए असली time और rows examined मिलते हैं; normalised query से group करके total cost दिखती है।

## [Q179. mysqldump vs xtrabackup](../../sql-practice/09-mysql-specific/179-mysqldump-vs-xtrabackup.md)

**Q.**

Compare logical backups (`mysqldump`) with physical hot backups (Percona XtraBackup). When do you use each, how do you get a consistent snapshot and a point-in-time-recovery position, and how do restore times compare?

**A.**

```sql
-- ============================================
-- NOTE: what was run
-- ============================================
-- mysqldump was run for real (MySQL 9.1.0 client/server); output lines below are real.
-- XtraBackup is NOT installed here: its commands are standard usage, NOT run.

-- ============================================
-- SETUP: a tiny table to dump
-- ============================================
CREATE TABLE g (i INT);
INSERT INTO g VALUES (1),(2),(3),(4);

-- ============================================
-- SOLUTION 1: mysqldump (logical)  - shell commands
-- ============================================
--   mysqldump -uroot --single-transaction --source-data=2 --routines --triggers --events \
--             --set-gtid-purged=OFF t g > t_g.sql
--
-- --single-transaction  : consistent snapshot via REPEATABLE READ, no table locks (InnoDB only)
-- --source-data=2       : writes the binlog coordinates as a COMMENT (8.2+; older: --master-data=2)
-- --set-gtid-purged=OFF : omit GTID_PURGED when you are not seeding a replica

-- Real excerpt of the dump:
-- -- CHANGE REPLICATION SOURCE TO SOURCE_LOG_FILE='binlog.000004', SOURCE_LOG_POS=1808;
-- DROP TABLE IF EXISTS `g`;
-- CREATE TABLE `g` (`i` int DEFAULT NULL) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 ...;
-- LOCK TABLES `g` WRITE;
-- INSERT INTO `g` VALUES (1),(2),(3),(4);
-- UNLOCK TABLES;

-- Restore (single-threaded replay of every INSERT):
--   mysql -uroot t < t_g.sql

-- Point-in-time recovery = dump + binlogs after the recorded position:
--   mysqlbinlog --start-position=1808 binlog.000004 binlog.000005 | mysql -uroot

-- Real side-effect I observed: with GTID_MODE=ON a PARTIAL dump prints
--   "Warning: A partial dump from a server that has GTIDs will by default include
--    the GTIDs of all transactions ..."  and emits
--   SET @@GLOBAL.GTID_PURGED=/*!80000 '+'*/ 'ba64da22-...:1-6';
-- Restoring that on a non-replica can block later replication setup -> use --set-gtid-purged=OFF.

-- ============================================
-- SOLUTION 2: XtraBackup (physical)  - NOT run
-- ============================================
--   xtrabackup --backup --user=backup --password=*** --target-dir=/backups/full_2026-11-09
--   xtrabackup --prepare --target-dir=/backups/full_2026-11-09      # apply redo log -> crash-consistent -> consistent
--
-- Incremental (needs a base):
--   xtrabackup --backup --target-dir=/backups/inc1 --incremental-basedir=/backups/full_2026-11-09
--   xtrabackup --prepare --apply-log-only --target-dir=/backups/full_2026-11-09
--   xtrabackup --prepare --target-dir=/backups/full_2026-11-09 --incremental-dir=/backups/inc1
--
-- Restore: stop mysqld, empty datadir, then
--   xtrabackup --copy-back --target-dir=/backups/full_2026-11-09
--   chown -R mysql:mysql /var/lib/mysql && systemctl start mysql
-- Binlog position for PITR / new replica: file xtrabackup_binlog_info inside the backup dir.
-- (MySQL 8.4+/9.x needs the matching XtraBackup 8.4 / "Percona XtraBackup 9.x" release.)

-- ============================================
-- Comparison
-- ============================================
-- Aspect            | mysqldump                | XtraBackup
-- Type              | logical (SQL)            | physical (files)
-- Locks             | none w/ single-trans (InnoDB) | none for InnoDB (brief for non-InnoDB / metadata)
-- Backup speed      | slow, CPU bound          | disk-speed
-- Restore speed     | slow (replays INSERTs, rebuilds indexes) | fast (copy files)
-- Portability       | cross-version, cross-engine, partial tables | same major family, whole instance
-- Incremental       | no                       | yes
-- Good size         | < ~50-100 GB             | hundreds of GB - TB
```

`--single-transaction` opens one consistent read view so rows are read as of one instant without blocking writers; XtraBackup instead copies pages while tailing the redo log, then `--prepare` replays that log so the copy matches a single point in time. Recording binlog position (or GTID set) with either lets you roll forward to any moment.
हिंदी: single-transaction एक consistent snapshot देता है; XtraBackup pages copy करके redo log replay करता है, binlog position से PITR होता है।

## [Q180. MySQL Connection Handling — max_connections](../../sql-practice/09-mysql-specific/180-mysql-connection-handling-max-connections.md)

**Q.**

How does MySQL handle client connections? What happens when `max_connections` is reached (error 1040), what is the extra SUPER connection, how do you monitor usage, and why is "just raise max_connections" usually the wrong fix?

**A.**

```sql
-- ============================================
-- SETUP + current settings (real defaults, MySQL 9.1.0)
-- ============================================
SHOW GLOBAL VARIABLES LIKE 'max_connections';        -- 151
SHOW GLOBAL VARIABLES LIKE 'max_user_connections';   -- 0 (unlimited per account)
SHOW GLOBAL VARIABLES LIKE 'wait_timeout';           -- 28800 (8 h idle before server closes it)
SHOW GLOBAL VARIABLES LIKE 'thread_handling';        -- one-thread-per-connection
SHOW GLOBAL VARIABLES LIKE 'thread_cache_size';      -- 9 (auto-sized default)

-- ============================================
-- SOLUTION: reproduce error 1040 safely
-- ============================================
CREATE USER 'app'@'%' IDENTIFIED BY 'pw';
SET GLOBAL max_connections = 2;                      -- tiny on purpose

-- From the shell, three sessions as 'app' each running SELECT SLEEP(6):
--   mysql -uapp -ppw -e "select sleep(6)" &   (x3)
-- Real result: sessions 1 and 2 ran; session 3 failed immediately with
--   ERROR 1040 (08004): Too many connections

SELECT COUNT(*) FROM information_schema.processlist;   -- 4  (2 app sessions + my root session + event_scheduler thread)
SHOW GLOBAL STATUS LIKE 'Connection_errors_max_connections';  -- 1   <- the rejected attempt
SHOW GLOBAL STATUS LIKE 'Max_used_connections';               -- 3   <- limit 2 + 1 extra admin connection

-- Note: the server allows max_connections + 1 so a privileged account (CONNECTION_ADMIN / SUPER)
-- can still log in and diagnose. Never give application users that privilege.

SET GLOBAL max_connections = 151;                    -- restore

-- ============================================
-- MONITORING queries
-- ============================================
SHOW GLOBAL STATUS WHERE Variable_name IN
 ('Threads_connected','Threads_running','Max_used_connections','Aborted_connects',
  'Connection_errors_max_connections','Connections');
-- Real values on the idle test box:
-- Aborted_connects 0 | Connection_errors_max_connections 0 | Connections 13
-- Max_used_connections 1 | Threads_connected 1 | Threads_running 2

-- Headroom check: how close have we been to the ceiling?
SELECT ROUND(100 * (SELECT VARIABLE_VALUE FROM performance_schema.global_status
                    WHERE VARIABLE_NAME = 'Max_used_connections') / @@max_connections, 1) AS pct_used_peak;
-- Result (real, after restoring max_connections=151): 2.0 shown as 2   (peak 3 of 151 connections)

-- Who is hogging connections?
SELECT user, host, COUNT(*) AS conns, SUM(command = 'Sleep') AS idle
FROM information_schema.processlist
GROUP BY user, host ORDER BY conns DESC;
-- Result (real, idle box): root@localhost 1 conn / 0 idle ; event_scheduler@localhost 1 conn / 0 idle
```

Threads_connected counts open sessions while Threads_running counts those executing; a big gap means mostly idle pooled connections, a Threads_running spike means contention. The limit protects memory: each session can allocate sort/join/read buffers, so 5000 connections x tens of MB can OOM the box.
हिंदी: Threads_connected = खुले sessions, Threads_running = चल रहे queries; हर connection memory खाता है, इसलिए limit memory की रक्षा करती है।
