# Interview Classics Q&A

## Important scenario Q&A

**Q. An interviewer asks you to delete duplicate records. What do you verify before deleting?**

**A.** Define the survivor and uniqueness key, preview the affected set, use a controlled transaction or batch and add a constraint that prevents recurrence.

## [Q221. DELETE vs TRUNCATE vs DROP](../../sql-practice/12-interview-classics/221-delete-truncate-drop.md)

**Q.**

What is the difference between DELETE, TRUNCATE, and DROP? When would you use each? What happens with foreign keys, triggers, and transactions for each?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE orders (
  id        INT PRIMARY KEY AUTO_INCREMENT,
  user_id   INT NOT NULL,
  amount    DECIMAL(10,2),
  status    VARCHAR(20),
  created_at DATETIME DEFAULT NOW()
);

INSERT INTO orders (user_id, amount, status) VALUES
  (1, 100.00, 'pending'),
  (2, 200.00, 'completed'),
  (3, 150.00, 'pending'),
  (4, 300.00, 'cancelled');

-- ============================================
-- DELETE — Remove specific rows
-- ============================================

-- DML (Data Manipulation Language)
-- Rows removed one by one (each deletion logged in transaction log)
-- WHERE clause supported → partial delete
-- Triggers FIRE on each row
-- Can be ROLLED BACK (within a transaction)
-- Slower on large tables (row-by-row)
-- AUTO_INCREMENT counter NOT reset

BEGIN;
  DELETE FROM orders WHERE status = 'cancelled';
  -- Only status='cancelled' row removed
  -- ROLLBACK possible here!
ROLLBACK;  -- or COMMIT;

-- With JOIN (MySQL syntax):
DELETE o FROM orders o
JOIN users u ON o.user_id = u.id
WHERE u.is_banned = 1;

-- PgSQL syntax:
DELETE FROM orders o
USING users u
WHERE o.user_id = u.id
AND u.is_banned = true;

-- DELETE with RETURNING (PgSQL only — returns deleted rows):
DELETE FROM orders WHERE status = 'cancelled'
RETURNING id, user_id, amount;
-- Returns: the rows that were deleted (useful!)

-- ============================================
-- TRUNCATE — Remove ALL rows fast
-- ============================================

-- DDL (Data Definition Language)
-- Deallocates data pages — much faster than DELETE for large tables
-- NO WHERE clause — ALL rows removed
-- Triggers DO NOT FIRE (except TRUNCATE triggers in PgSQL)
-- AUTO_INCREMENT / SEQUENCE reset to 1
-- In MySQL: auto-commits even inside a transaction (implicit commit!)
-- In PgSQL: CAN be rolled back (transactional DDL!)
-- Resets table statistics

TRUNCATE TABLE orders;
-- All rows gone, AUTO_INCREMENT reset to 1

-- MySQL: TRUNCATE cannot be rolled back easily (auto-commit)
-- PgSQL: TRUNCATE IS transactional
BEGIN;
  TRUNCATE orders;
  ROLLBACK;  -- In PgSQL: this WORKS, rows restored!
             -- In MySQL: TRUNCATE commits immediately — ROLLBACK has no effect!

-- TRUNCATE with foreign key constraint:
-- MySQL: ERROR if other tables reference orders with FK
-- Must disable FK checks first:
SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE orders;
SET FOREIGN_KEY_CHECKS = 1;

-- PgSQL: TRUNCATE ... CASCADE
TRUNCATE orders CASCADE;  -- also truncates dependent tables

-- ============================================
-- DROP — Remove the entire table
-- ============================================

-- DDL
-- Removes table structure + all data + all indexes + all triggers
-- Cannot be rolled back (in MySQL — DDL auto-commits)
-- PgSQL: CAN be rolled back (transactional DDL)
-- Removes all associated permissions/grants

DROP TABLE orders;
-- Table is gone! Structure, data, indexes, triggers — everything.

DROP TABLE IF EXISTS orders;  -- no error if doesn't exist

DROP TABLE orders CASCADE;    -- PgSQL: also drops dependent views, FKs
DROP TABLE orders RESTRICT;   -- PgSQL: error if anything depends on it (default)

-- ============================================
-- COMPARISON TABLE
-- ============================================

/*
Feature                  | DELETE        | TRUNCATE        | DROP
─────────────────────────┼───────────────┼─────────────────┼──────────────────
Type                     | DML           | DDL             | DDL
Remove rows?             | Selective     | ALL rows        | ALL + structure
Remove structure?        | No            | No              | YES
WHERE clause?            | YES           | No              | No
Rollbackable?            | YES           | PgSQL YES       | PgSQL YES
                         |               | MySQL NO        | MySQL NO
Triggers fire?           | YES           | NO (MySQL)      | No
                         |               | TRUNCATE trigger| (table gone)
                         |               | in PgSQL        |
Auto-increment reset?    | No            | YES             | N/A (gone)
Speed on large table     | Slow (row/row)| Very fast       | Fast
FK constraint check?     | YES           | YES (MySQL)     | YES (unless CASCADE)
Transaction safe?        | YES           | PgSQL only      | PgSQL only
Logs?                    | Full row log  | Minimal         | Minimal
Recover data?            | ROLLBACK      | Hard (MySQL)    | Very hard
When to use?             | Specific rows | Clear all + keep| Remove table entirely
                         |               | structure       |
*/
```

DELETE logs every row deletion for MVCC and triggers — it's fully transactional but slower. TRUNCATE works at the page/extent level (marks data pages as free) — much faster but at the cost of triggers and rollback safety in MySQL. DROP removes the table's metadata from the catalog — once committed, the table definition is gone.
हिंदी: DELETE row-by-row log करता है (slow लेकिन rollback possible)। TRUNCATE pages deallocate करता है (fast, MySQL में rollback नहीं)। DROP पूरा table metadata हटाता है।

## [Q222. WHERE vs HAVING — When to Use](../../sql-practice/12-interview-classics/222-where-vs-having-when-to-use.md)

**Q.**

What is the difference between WHERE and HAVING? Using a `sales_orders` table, find customers whose total spend on **completed** orders is above 400. Show what changes if you put the condition in the wrong clause.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE sales_orders (
  id          INT PRIMARY KEY,
  customer_id INT NOT NULL,
  region      VARCHAR(20) NOT NULL,
  status      VARCHAR(20) NOT NULL,
  amount      DECIMAL(10,2) NOT NULL
);

INSERT INTO sales_orders VALUES
  (1, 101, 'North', 'completed', 500.00),
  (2, 101, 'North', 'completed', 700.00),
  (3, 101, 'North', 'cancelled', 900.00),
  (4, 102, 'South', 'completed', 200.00),
  (5, 102, 'South', 'completed', 150.00),
  (6, 103, 'North', 'completed', 1200.00),
  (7, 103, 'South', 'cancelled', 300.00),
  (8, 104, 'South', 'completed', 50.00);

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: WHERE removes cancelled rows first (row-level, before grouping)
-- Step 2: GROUP BY collapses to one row per customer
-- Step 3: HAVING keeps only groups whose SUM is above 400

SELECT customer_id,
       SUM(amount) AS total_spent,
       COUNT(*)    AS completed_orders
FROM sales_orders
WHERE status = 'completed'          -- row filter (no aggregate allowed here)
GROUP BY customer_id
HAVING SUM(amount) > 400            -- group filter (aggregate allowed)
ORDER BY customer_id;

-- ============================================
-- EXPECTED OUTPUT (verified on MySQL 9.1 and PostgreSQL via PGlite)
-- ============================================

-- Result:
-- customer_id | total_spent | completed_orders
-- ------------+-------------+-----------------
-- 101         | 1200.00     | 2
-- 103         | 1200.00     | 1

-- ============================================
-- WHAT IF WE ONLY USE HAVING (cancelled rows leak into the SUM)?
-- ============================================

SELECT customer_id, SUM(amount) AS total_spent
FROM sales_orders
GROUP BY customer_id
HAVING SUM(amount) > 400
ORDER BY customer_id;

-- Result (different answer!):
-- customer_id | total_spent
-- ------------+------------
-- 101         | 2100.00     -- includes the 900 cancelled order
-- 103         | 1500.00     -- includes the 300 cancelled order

-- ============================================
-- HAVING ON A GROUPING COLUMN (legal but wasteful)
-- ============================================

SELECT region, COUNT(*) AS n
FROM sales_orders
GROUP BY region
HAVING region = 'North';     -- works, but WHERE region='North' filters earlier = less work

-- Result:
-- region | n
-- -------+---
-- North  | 4

-- ============================================
-- MySQL vs PostgreSQL DIFFERENCE: alias in HAVING
-- ============================================

-- MySQL allows the SELECT alias in HAVING:
SELECT customer_id, SUM(amount) AS total_spent
FROM sales_orders
GROUP BY customer_id
HAVING total_spent > 400;
-- Works in MySQL (verified): 101 -> 2100.00, 103 -> 1500.00

-- PostgreSQL rejects it:
--   ERROR: column "total_spent" does not exist
-- Portable form: HAVING SUM(amount) > 400
```

WHERE runs before GROUP BY so the aggregate does not exist yet — that is why `WHERE SUM(amount) > 400` fails (MySQL: "Invalid use of group function", PgSQL: "aggregate functions are not allowed in WHERE"). Filtering rows with WHERE first also shrinks the data the GROUP BY must process, and it can use indexes.
हिंदी: WHERE पहले चलता है, तब SUM बना ही नहीं होता; इसलिए aggregate condition HAVING में जाती है।

## [Q223. How Does a B-Tree Index Work?](../../sql-practice/12-interview-classics/223-how-does-a-b-tree-index-work.md)

**Q.**

Explain how a B-Tree (B+Tree) index works internally. Why is lookup O(log n), why does column order in a composite index matter, and which predicates can or cannot use it? Prove it with real plans on 100,000 rows.

**A.**

```sql
-- ============================================
-- SETUP — MySQL 9.1 (100,000 rows, composite index)
-- ============================================

CREATE TABLE members (
  id         INT AUTO_INCREMENT PRIMARY KEY,
  last_name  VARCHAR(30) NOT NULL,
  first_name VARCHAR(30) NOT NULL,
  city       VARCHAR(30) NOT NULL,
  joined     DATE NOT NULL
);

SET SESSION cte_max_recursion_depth = 100000;

INSERT INTO members (last_name, first_name, city, joined)
WITH RECURSIVE seq AS (SELECT 1 AS n UNION ALL SELECT n+1 FROM seq WHERE n < 100000)
SELECT CONCAT('Surname', LPAD((n*37) % 20000, 5, '0')),          -- ~20,000 distinct surnames
       CONCAT('First', n % 500),
       ELT(n % 5 + 1, 'Delhi','Pune','Mumbai','Goa','Agra'),
       DATE('2020-01-01') + INTERVAL (n % 1500) DAY
FROM seq;

CREATE INDEX idx_name ON members (last_name, first_name);        -- composite B-Tree
ANALYZE TABLE members;

-- ============================================
-- SOLUTION — what the tree can and cannot do
-- ============================================

-- 1) Equality on the leftmost column: tree descent -> OK
EXPLAIN FORMAT=TREE SELECT id FROM members WHERE last_name = 'Surname00037';
-- -> Covering index lookup on members using idx_name (last_name = 'Surname00037')  (rows=5)

-- 2) Equality on both columns -> OK (uses both parts)
EXPLAIN FORMAT=TREE SELECT id FROM members WHERE last_name = 'Surname00037' AND first_name = 'First1';
-- -> Covering index lookup ... (last_name = 'Surname00037', first_name = 'First1')

-- 3) Only the SECOND column -> leftmost-prefix rule broken, no seek possible
EXPLAIN FORMAT=TREE SELECT id FROM members WHERE first_name = 'First1';
-- -> Filter: first_name = 'First1'
--      -> Covering index scan on members using idx_name   (rows=99963)  <- reads whole index

-- 4) Prefix LIKE -> range scan on the sorted leaves -> OK
EXPLAIN FORMAT=TREE SELECT id FROM members WHERE last_name LIKE 'Surname0003%';
-- -> Covering index range scan using idx_name over ('Surname0003' <= last_name <= ...) (rows=50)

-- 5) Leading wildcard -> cannot seek (sorted order is useless) -> full index scan
EXPLAIN FORMAT=TREE SELECT id FROM members WHERE last_name LIKE '%0037';
-- -> Filter: last_name like '%0037' -> Covering index scan (rows=99963)

-- 6) ORDER BY matching the index -> no sort, stops after LIMIT
EXPLAIN FORMAT=TREE SELECT last_name, first_name FROM members ORDER BY last_name, first_name LIMIT 3;
-- -> Limit: 3 row(s) -> Covering index scan on members using idx_name  (cost=0.0027 rows=3)

-- 7) Range on first column + equality on second: range stops further index narrowing
EXPLAIN FORMAT=TREE SELECT id FROM members WHERE last_name > 'Surname19990' AND first_name = 'First1';
-- -> Filter: first_name='First1' and last_name > ...
--      -> Covering index range scan over ('Surname19990' < last_name)  (rows=45)

-- 8) Size of the tree (InnoDB persistent stats)
SELECT index_name, stat_name, stat_value
FROM mysql.innodb_index_stats
WHERE database_name = DATABASE() AND table_name = 'members' AND stat_name IN ('n_leaf_pages','size')
ORDER BY index_name, stat_name;
-- Result:
-- index_name | stat_name    | stat_value
-- -----------+--------------+-----------
-- PRIMARY    | n_leaf_pages | 348      <- the table itself (clustered index)
-- PRIMARY    | size         | 353
-- idx_name   | n_leaf_pages | 193      <- 100,000 entries fit in ~193 pages of 16 KB
-- idx_name   | size         | 225

-- ============================================
-- POSTGRESQL — look inside the tree (PGlite with the pageinspect extension)
-- ============================================
-- (same table/data created with generate_series, same CREATE INDEX idx_name)

SELECT root, level FROM bt_metap('idx_name');
-- Result: root=3, level=1          <- level 1 = ONE branch level above leaves: root page + leaves

SELECT type, count(*) FROM (
  SELECT (bt_page_stats('idx_name', g)).type
  FROM generate_series(1, (pg_relation_size('idx_name')/8192)::int - 1) g
) t GROUP BY type;
-- Result: l (leaf) = 186 pages, r (root) = 1 page
-- => a lookup reads root -> one leaf = 2 index pages (+1 heap page) for 100,000 rows.

-- PostgreSQL plans for the same predicates:
--   last_name='..' AND first_name='..'  -> Index Scan using idx_name
--   first_name = 'First1' only          -> Bitmap Index Scan on idx_name (scans whole index; PG can do this, slowly)
--   last_name LIKE 'Surname0003%'       -> Index Cond: >= 'Surname0003' AND < 'Surname0004'
--   last_name LIKE '%0037'              -> Seq Scan
--   ORDER BY last_name, first_name LIMIT 3 -> Index Only Scan using idx_name
-- NOTE: prefix LIKE with a non-C collation in PostgreSQL needs the index built with text_pattern_ops.
```

Entries are kept sorted inside leaf pages, and each branch page holds hundreds of keys, so the tree is very wide and very shallow: height = log_fanout(n), about 2-3 for millions of rows. A composite index is sorted by column 1, then column 2, so only a leftmost prefix (plus one range) can be located by descent.
हिंदी: Index phone-book जैसा sorted है: पहले last_name, फिर first_name; सिर्फ left से शुरू होने वाले prefix पर seek हो सकता है।

## [Q224. What Happens When You Add an Index to a Running Table?](../../sql-practice/12-interview-classics/224-what-happens-when-you-add-index-to-a-running-table.md)

**Q.**

You must add an index to a 300,000-row (think: 300 million) production table that is serving traffic. What happens during the build in MySQL and PostgreSQL, which locks are taken, and how do you do it safely?

**A.**

```sql
-- ============================================
-- SETUP — MySQL 9.1 (300,000 rows)
-- ============================================

CREATE TABLE payments (
  id         INT AUTO_INCREMENT PRIMARY KEY,
  account_id INT NOT NULL,
  amount     DECIMAL(10,2) NOT NULL,
  created_at DATETIME NOT NULL,
  memo       VARCHAR(100)
) ENGINE=InnoDB;

SET SESSION cte_max_recursion_depth = 300000;

INSERT INTO payments (account_id, amount, created_at, memo)
WITH RECURSIVE seq AS (SELECT 1 AS n UNION ALL SELECT n+1 FROM seq WHERE n < 300000)
SELECT n % 1000, n % 500, NOW(), CONCAT('m', n) FROM seq;

-- ============================================
-- SOLUTION — MySQL: ask explicitly for online DDL
-- ============================================

-- Step 1: state the algorithm and lock you require; MySQL errors out instead of silently locking
ALTER TABLE payments
  ADD INDEX idx_acct_created (account_id, created_at),
  ALGORITHM=INPLACE, LOCK=NONE;
-- Result: succeeded (about 0.2 s for 300k rows on this machine; scales with table size)

-- Step 2: what is NOT online (MySQL 9.1, verified error messages)
ALTER TABLE payments ADD FULLTEXT INDEX ft_memo (memo), ALGORITHM=INPLACE, LOCK=NONE;
-- ERROR 1846 (0A000): LOCK=NONE is not supported. Reason: Fulltext index creation requires a lock. Try LOCK=SHARED.

ALTER TABLE payments ADD INDEX idx_x (amount), ALGORITHM=COPY, LOCK=NONE;
-- ERROR 1846 (0A000): LOCK=NONE is not supported. Reason: COPY algorithm requires a lock. Try LOCK=SHARED.

ALTER TABLE payments ADD INDEX idx_c (created_at), ALGORITHM=INSTANT;
-- ERROR 1845 (0A000): ALGORITHM=INSTANT is not supported for this operation. Try ALGORITHM=COPY/INPLACE.
-- (INSTANT works for e.g. ADD COLUMN, not for building an index.)

-- Step 3: the metadata-lock trap (reproduced with two sessions)
-- Session A:  BEGIN; SELECT COUNT(*) FROM payments; SELECT SLEEP(6);   -- long open transaction
-- Session B:  ALTER TABLE payments ADD INDEX idx_memo (memo(20)), ALGORITHM=INPLACE, LOCK=NONE;
-- Session C:  SELECT id, state FROM information_schema.processlist WHERE info LIKE 'ALTER%';
-- Result:
-- id | state
-- ---+--------------------------------
-- 77 | Waiting for table metadata lock       <- ALTER is queued behind session A
-- While B waits, NEW queries on payments queue behind B too -> an apparent outage.
-- Once A commits, B runs and the index appears.

-- ============================================
-- POSTGRESQL (verified on PGlite)
-- ============================================

-- Plain CREATE INDEX takes SHARE lock: SELECT works, INSERT/UPDATE/DELETE wait until the build ends.
-- Safe way for live tables:
CREATE INDEX CONCURRENTLY idx_acct_created ON payments (account_id, created_at);

SELECT indexrelid::regclass AS idx, indisvalid
FROM pg_index WHERE indrelid = 'payments'::regclass ORDER BY 1;
-- Result:
-- idx              | indisvalid
-- -----------------+-----------
-- payments_pkey    | true
-- idx_acct_created | true

-- Failure mode: a build that fails leaves an INVALID index behind
CREATE UNIQUE INDEX CONCURRENTLY uq_acct ON payments (account_id);   -- account_id has duplicates
-- ERROR: could not create unique index "uq_acct"
SELECT indexrelid::regclass AS idx, indisvalid
FROM pg_index WHERE indrelid = 'payments'::regclass ORDER BY 1;
-- Result: payments_pkey true | idx_acct_created true | uq_acct FALSE   <- invalid, still maintained, costs writes
DROP INDEX CONCURRENTLY uq_acct;                                       -- clean up, then retry

-- Restriction: not allowed inside a transaction block (so most migration tools need a "no transaction" flag)
BEGIN;
CREATE INDEX CONCURRENTLY idx_in_tx ON payments (memo);
-- ERROR: CREATE INDEX CONCURRENTLY cannot run inside a transaction block
ROLLBACK;
```

Online builds read the table while recording concurrent changes (InnoDB row log / PostgreSQL second snapshot pass) and merge them at the end, so writers are not blocked for the long scan — only for short lock hand-offs. Any long-running transaction can still stall the brief lock phase, which then queues every later query.
हिंदी: Build के दौरान बदलाव log होते रहते हैं और अंत में merge होते हैं; लंबी transaction metadata lock अटका सकती है।

## [Q225. ACID Properties — Real Example for Each](../../sql-practice/12-interview-classics/225-acid-real-examples.md)

**Q.**

Explain the four ACID properties with a concrete real-world banking/e-commerce example for each. What happens when each property is violated? Show the SQL to demonstrate.

**A.**

```sql
-- ============================================
-- SETUP — Bank account table
-- ============================================

CREATE TABLE accounts (
  id         INT PRIMARY KEY AUTO_INCREMENT,
  user_id    INT NOT NULL,
  name       VARCHAR(100) NOT NULL,
  balance    DECIMAL(12,2) NOT NULL DEFAULT 0.00,
  CHECK (balance >= 0)    -- ← enforces Consistency!
);

INSERT INTO accounts (user_id, name, balance) VALUES
  (1, 'Alice', 1000.00),
  (2, 'Bob',    500.00);

-- ============================================
-- A — ATOMICITY: ALL or NOTHING
-- ============================================
-- A transaction either completes fully or has zero effect.
-- No partial state.

-- Violation scenario (without atomicity):
--   Step 1: Debit Alice $200 ✅ (done)
--   App crashes here!
--   Step 2: Credit Bob $200  ❌ (never runs)
--   → Alice lost $200, Bob never received it. Money disappeared! ☠️

-- WITH atomicity (correct):
BEGIN;

  UPDATE accounts
  SET balance = balance - 200.00
  WHERE id = 1 AND balance >= 200.00;   -- debit Alice

  -- If app crashes HERE, transaction hasn't committed
  -- MySQL will ROLLBACK when connection drops (incomplete txn)

  UPDATE accounts
  SET balance = balance + 200.00
  WHERE id = 2;                          -- credit Bob

COMMIT;  -- BOTH changes happen only when COMMIT succeeds
-- If ANY error between BEGIN and COMMIT → ROLLBACK → no partial state

-- Node.js / Sequelize example (atomicity in code):
/*
await sequelize.transaction(async (t) => {
  await Account.decrement('balance', { by: 200, where: { id: 1 }, transaction: t });
  await Account.increment('balance', { by: 200, where: { id: 2 }, transaction: t });
  // If either throws → automatic rollback
});
*/

-- ============================================
-- C — CONSISTENCY: RULES ALWAYS SATISFIED
-- ============================================
-- Database never enters an invalid state.
-- Constraints, triggers, and business rules enforced.

-- Without consistency:
--   Alice has $100, tries to transfer $200
--   → balance becomes -$100 (violated CHECK constraint!)

-- WITH consistency (CHECK constraint prevents this):
BEGIN;
  UPDATE accounts
  SET balance = balance - 500.00
  WHERE id = 2;  -- Bob has $500, deduct $500+1 = -$1 → violates CHECK!

  -- PgSQL: CHECK constraint fires → ERROR: new row violates check constraint
  -- MySQL: also raises error if CHECK is enforced (MySQL 8.0.16+)
ROLLBACK;  -- Rolls back automatically on constraint violation

-- Application-level consistency check:
BEGIN;
  -- First verify sufficient balance:
  SELECT balance FROM accounts WHERE id = 2 FOR UPDATE;  -- lock the row
  -- Application checks: if balance < transfer_amount → ROLLBACK

  -- Then deduct:
  UPDATE accounts
  SET balance = balance - 200.00
  WHERE id = 2 AND balance >= 200.00;  -- double-check in SQL too

  -- Verify rows affected = 1 (not 0):
  -- If 0 rows affected → balance was insufficient → ROLLBACK in app
COMMIT;

-- ============================================
-- I — ISOLATION: CONCURRENT TXNS DON'T INTERFERE
-- ============================================
-- Concurrent transactions behave as if they ran sequentially.
-- Without isolation: dirty reads, non-repeatable reads, phantom reads.

-- ISOLATION LEVEL EXAMPLES:

-- 1. READ UNCOMMITTED (weakest) — DIRTY READ possible:
-- Transaction A: UPDATE accounts SET balance=9999 WHERE id=1;  (not yet committed)
-- Transaction B: SELECT balance FROM accounts WHERE id=1;
--   → Reads 9999! (dirty read — A might ROLLBACK!)
--   → Transaction B got an uncommitted value = unreliable

-- 2. READ COMMITTED (default in PgSQL):
-- Transaction A: BEGIN; UPDATE... (not committed)
-- Transaction B: SELECT → sees OLD value (no dirty read)
-- Transaction A: COMMIT
-- Transaction B: SELECT AGAIN → sees NEW value
--   → Non-repeatable read! Same query, different result within same txn.

-- 3. REPEATABLE READ (default in MySQL InnoDB):
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;
BEGIN;
  -- Transaction sees a SNAPSHOT of data as of transaction start
  SELECT balance FROM accounts WHERE id = 1;  -- → 1000
  -- Even if another transaction commits UPDATE during this txn:
  SELECT balance FROM accounts WHERE id = 1;  -- → 1000 (same snapshot!)
COMMIT;

-- 4. SERIALIZABLE (strictest):
SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;
-- Transactions run as if serial — no anomalies but lowest concurrency

-- Isolation level in PgSQL:
SET TRANSACTION ISOLATION LEVEL READ COMMITTED;  -- per transaction
-- OR globally: SET default_transaction_isolation = 'read committed';

-- ============================================
-- D — DURABILITY: COMMITTED DATA SURVIVES CRASH
-- ============================================
-- Once COMMIT succeeds, data is permanent — even if server crashes immediately after.

-- How it works (WAL — Write-Ahead Log):
-- 1. Transaction writes to WAL (redo log) on disk FIRST
-- 2. COMMIT flushes WAL to disk (fsync)
-- 3. Only then: COMMIT returns success to application
-- 4. If server crashes: on restart, WAL is replayed → committed data recovered

-- Demonstration (you can't "show" this in SQL but concept):
BEGIN;
  UPDATE accounts SET balance = 2000.00 WHERE id = 1;
COMMIT;
-- ← Server crashes HERE, power cut
-- On restart: WAL shows the committed UPDATE
-- → MySQL InnoDB redo log replays it → Alice's balance = 2000 ✅

-- MySQL durability config (critical!):
-- innodb_flush_log_at_trx_commit = 1 (default, full durability)
--   = 0 → flush every second (risk: 1s data loss on crash)
--   = 2 → write to OS cache on commit (risk: loss on OS crash)
-- sync_binlog = 1 (sync binary log on each commit — replication durability)

-- PgSQL durability:
-- synchronous_commit = on (default, full durability)
--   = off → async commit (performance boost, ~10ms window of data loss risk)
--   = remote_write → for synchronous replication

-- ============================================
-- FULL TRANSFER WITH ALL ACID PROPERTIES
-- ============================================

-- Production-grade money transfer:
DELIMITER //  -- MySQL stored procedure
CREATE PROCEDURE transfer_money(
  IN from_account INT,
  IN to_account   INT,
  IN amount       DECIMAL(12,2)
)
BEGIN
  DECLARE EXIT HANDLER FOR SQLEXCEPTION   -- catch any error
  BEGIN
    ROLLBACK;                              -- A: atomic rollback
    RESIGNAL;                             -- re-throw error
  END;

  START TRANSACTION;

    -- Lock both rows (prevents concurrent transfers from same account):
    SELECT id, balance FROM accounts
    WHERE id IN (from_account, to_account)
    ORDER BY id                           -- always lock in same order → prevent deadlock
    FOR UPDATE;

    -- Check balance (C: consistency check):
    IF (SELECT balance FROM accounts WHERE id = from_account) < amount THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Insufficient balance';
    END IF;

    -- Debit (A: part 1):
    UPDATE accounts SET balance = balance - amount WHERE id = from_account;

    -- Credit (A: part 2):
    UPDATE accounts SET balance = balance + amount WHERE id = to_account;

  COMMIT;  -- D: WAL flushed, durable now
END //
DELIMITER ;

CALL transfer_money(1, 2, 200.00);

-- After: Alice = 800.00, Bob = 700.00
-- SELECT * FROM accounts;
-- id | name  | balance
-- ---+-------+--------
--  1 | Alice | 800.00
--  2 | Bob   | 700.00
```

Atomicity uses BEGIN/COMMIT/ROLLBACK to treat multiple operations as one unit. Consistency relies on CHECK constraints and application logic to keep data valid. Isolation and Durability are handled by the database engine — InnoDB uses MVCC for isolation and WAL (redo log) for durability.
हिंदी: BEGIN/COMMIT = Atomicity। CHECK constraints = Consistency। MVCC = Isolation। WAL (redo log) = Durability।

## [Q226. What is MVCC and Why Does PgSQL Use It?](../../sql-practice/12-interview-classics/226-what-is-mvcc-and-why-does-pgsql-use-it.md)

**Q.**

What is MVCC (Multi-Version Concurrency Control)? Why do PostgreSQL and InnoDB use it, how do they store old versions differently, and what is the cost (bloat, VACUUM)? Demonstrate snapshot reads and non-blocking readers.

**A.**

```sql
-- ============================================
-- SETUP (MySQL 9.1 and PostgreSQL)
-- ============================================

CREATE TABLE accounts (
  id      INT PRIMARY KEY,
  owner   VARCHAR(30) NOT NULL,
  balance DECIMAL(10,2) NOT NULL         -- PostgreSQL: NUMERIC(10,2)
);                                       -- MySQL: add ENGINE=InnoDB (default; MyISAM has no MVCC)

INSERT INTO accounts VALUES (1, 'Alice', 1000.00), (2, 'Bob', 500.00);

-- ============================================
-- SOLUTION 1 — MySQL: snapshot read (two sessions, timed with SLEEP; all output real)
-- ============================================

-- Default isolation: SELECT @@transaction_isolation;  ->  REPEATABLE-READ

-- Session A:
START TRANSACTION;
SELECT balance FROM accounts WHERE id = 1;     -- 1000.00   (snapshot taken at this first read)

-- Session B (meanwhile, autocommit):
UPDATE accounts SET balance = balance - 300 WHERE id = 1;
SELECT balance FROM accounts WHERE id = 1;     -- 700.00    (B sees its own committed change)

-- Session A (still in the same transaction):
SELECT balance FROM accounts WHERE id = 1;     -- 1000.00   <- STILL the old version (undo log)
COMMIT;
SELECT balance FROM accounts WHERE id = 1;     -- 700.00    <- new transaction, new snapshot

-- Same test with READ COMMITTED in session A:
SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED;
-- first read 1000.00, B updates to 700.00, second read in same txn = 700.00  (snapshot per statement)

-- Readers do not wait for writers:
-- Session W: START TRANSACTION; UPDATE accounts SET balance = balance + 1 WHERE id = 2;   (row locked, uncommitted)
-- Session R: SELECT balance FROM accounts WHERE id = 2;
-- Result: 500.00 returned immediately (old committed version from undo), no lock wait.

-- Old versions live in undo; SHOW ENGINE INNODB STATUS shows "History list length" = number of
-- undo records not yet purged (a long-open transaction makes it grow).

-- ============================================
-- SOLUTION 2 — PostgreSQL: the versions are visible in the table (PGlite + pageinspect)
-- ============================================

SELECT ctid, xmin, xmax, id, balance FROM accounts ORDER BY id;
-- Result:
-- ctid  | xmin | xmax | id | balance
-- (0,1) | 754  | 0    | 1  | 1000.00      <- xmin = txid that created the version
-- (0,2) | 754  | 0    | 2  | 500.00

UPDATE accounts SET balance = balance - 300 WHERE id = 1;

SELECT ctid, xmin, xmax, id, balance FROM accounts ORDER BY id;
-- Result:
-- (0,3) | 755 | 0 | 1 | 700.00            <- NEW physical tuple at slot 3
-- (0,2) | 754 | 0 | 2 | 500.00

SELECT lp, t_xmin, t_xmax, t_ctid FROM heap_page_items(get_raw_page('accounts', 0)) ORDER BY lp;
-- Result: the OLD version is still physically in the page
-- lp | t_xmin | t_xmax | t_ctid
-- 1  | 754    | 755    | (0,3)      <- dead to new snapshots: deleted (xmax) by txn 755, points to new version
-- 2  | 754    | 0      | (0,2)
-- 3  | 755    | 0      | (0,3)      <- live version

VACUUM accounts;
SELECT lp, lp_flags, t_xmin FROM heap_page_items(get_raw_page('accounts', 0)) ORDER BY lp;
-- Result: slot 1 is reclaimed (lp_flags=2: redirect to slot 3, tuple body gone); slots 2,3 normal.
-- (txids 754/755 and exact slots vary per run; the pattern is what matters)

-- The cost of "update = insert new version": table growth until VACUUM can reuse space
CREATE TABLE bloat (id INT PRIMARY KEY, v INT);
INSERT INTO bloat SELECT g, 0 FROM generate_series(1, 10000) g;
SELECT pg_relation_size('bloat');      -- 368640 bytes
UPDATE bloat SET v = v + 1;
SELECT pg_relation_size('bloat');      -- 729088  (doubled: 10,000 dead + 10,000 live versions)
VACUUM bloat;
SELECT pg_relation_size('bloat');      -- 729088  (VACUUM does NOT shrink the file; it marks space reusable)
UPDATE bloat SET v = v + 1;
SELECT pg_relation_size('bloat');      -- 729088  (second update reused the freed space, no further growth)
-- Shrink the file only with VACUUM FULL / pg_repack (takes heavy locks).
```

Each row version carries visibility info (PostgreSQL xmin/xmax; InnoDB hidden trx id + roll pointer to undo), and a snapshot decides which version a transaction may see. That removes read locks entirely, trading them for extra storage and background cleanup.
हिंदी: हर version पर transaction id लगी होती है; snapshot तय करता है कौन-सा version दिखे, और cleanup VACUUM या purge करता है।

## [Q227. Deadlock — How to Detect and Prevent](../../sql-practice/12-interview-classics/227-deadlock-how-to-detect-and-prevent.md)

**Q.**

What is a deadlock? Reproduce one with two money-transfer transactions that update the same two rows in opposite order, show how the database detects it, and explain how to prevent it and handle it in the application.

**A.**

```sql
-- ============================================
-- SETUP (MySQL 9.1 InnoDB; PostgreSQL: use NUMERIC and drop ENGINE)
-- ============================================

CREATE TABLE wallets (
  id      INT PRIMARY KEY,
  owner   VARCHAR(30) NOT NULL,
  balance DECIMAL(10,2) NOT NULL
) ENGINE=InnoDB;

INSERT INTO wallets VALUES (1, 'Alice', 1000), (2, 'Bob', 1000);

-- ============================================
-- SOLUTION 1 — reproduce the deadlock (two sessions; real MySQL 9.1 run, timed with SLEEP)
-- ============================================

-- Session A (Alice -> Bob 100):                      -- Session B (Bob -> Alice 50), started 0.5 s later:
START TRANSACTION;                                     START TRANSACTION;
UPDATE wallets SET balance = balance - 100 WHERE id=1; -- A locks row 1
                                                       UPDATE wallets SET balance = balance - 50 WHERE id=2;  -- B locks row 2
UPDATE wallets SET balance = balance + 100 WHERE id=2; -- A waits for row 2 (held by B)
                                                       UPDATE wallets SET balance = balance + 50 WHERE id=1;  -- B waits for row 1 -> CYCLE
-- Result (observed):
--   Session A: succeeds, COMMIT ok
--   Session B: ERROR 1213 (40001): Deadlock found when trying to get lock; try restarting transaction
-- Final table (only A's transfer survived; B was rolled back):
-- id | owner | balance
-- 1  | Alice | 900.00
-- 2  | Bob   | 1100.00
-- (Which session is the victim is chosen by the engine: InnoDB prefers the transaction that changed fewer rows.)

-- ============================================
-- SOLUTION 2 — detect / diagnose
-- ============================================

-- MySQL: last deadlock with both statements, held and waited locks
SHOW ENGINE INNODB STATUS\G
-- Section "LATEST DETECTED DEADLOCK" (excerpt from the run above):
--   *** (1) TRANSACTION: ... UPDATE wallets SET balance=balance+100 WHERE id=2
--   *** (1) HOLDS THE LOCK(S): RECORD LOCKS ... index PRIMARY of table `t227`.`wallets` lock_mode X locks rec but not gap
--   *** (1) WAITING FOR THIS LOCK TO BE GRANTED: ... (row id=2)
--   *** (2) TRANSACTION: ... UPDATE wallets SET balance=balance+50 WHERE id=1
--   *** (2) HOLDS ... row id=2 ; WAITING FOR ... row id=1
--   *** WE ROLL BACK TRANSACTION (2)
-- Log every deadlock to the error log (not just the latest):
SET GLOBAL innodb_print_all_deadlocks = ON;
-- Related settings seen: innodb_deadlock_detect = 1 (ON), innodb_lock_wait_timeout = 50 seconds
-- (a plain lock WAIT, not a cycle, errors with 1205 after the timeout)

-- PostgreSQL (same two sessions; NOT RUN here - PGlite has a single connection):
--   ERROR:  deadlock detected
--   DETAIL: Process 123 waits for ShareLock on transaction 456; blocked by process 789.
--           Process 789 waits for ShareLock on transaction 123; blocked by process 123.
--   HINT:   See server log for query details.
-- PostgreSQL checks only after deadlock_timeout (default 1s), then aborts one session.
-- Config: log_lock_waits = on;  deadlock_timeout = '1s';
-- Live view: SELECT * FROM pg_locks WHERE NOT granted;  /  pg_blocking_pids(pid)

-- ============================================
-- SOLUTION 3 — prevent: lock rows in a fixed order (same two sessions, verified)
-- ============================================

START TRANSACTION;
SELECT id FROM wallets WHERE id IN (1, 2) ORDER BY id FOR UPDATE;   -- always lowest id first
UPDATE wallets SET balance = balance - 100 WHERE id = 1;
UPDATE wallets SET balance = balance + 100 WHERE id = 2;
COMMIT;
-- Run as both A (100 from Alice) and B (50 from Bob), overlapping in time:
-- Result: both commit, NO error. B simply waited for A. Final: Alice 950.00, Bob 1050.00 (both transfers applied).
-- Works in PostgreSQL identically (SELECT ... ORDER BY id FOR UPDATE).
```

A deadlock needs a circular wait; if every transaction acquires locks in the same global order (e.g. ascending id), a cycle is impossible and the second transaction just waits. Detection is automatic (wait-for graph in InnoDB, timeout-triggered check in PostgreSQL), so the application's job is to retry.
हिंदी: Lock का order सबके लिए same हो तो cycle बन ही नहीं सकती; फिर भी deadlock आए तो transaction retry करो।

## [Q228. N+1 Query Problem — What and Fix](../../sql-practice/12-interview-classics/228-n-plus-1-query-problem-what-and-fix.md)

**Q.**

What is the N+1 query problem? Show how it appears when listing authors with their books, how to detect it, and the SQL-level fixes (JOIN, IN batch, JSON aggregation).

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE authors (
  id   INT PRIMARY KEY,
  name VARCHAR(50) NOT NULL
);

CREATE TABLE books (
  id        INT PRIMARY KEY,
  author_id INT NOT NULL,
  title     VARCHAR(100) NOT NULL
);

CREATE INDEX idx_books_author ON books (author_id);   -- FK column index: required for fast child lookups

INSERT INTO authors VALUES (1,'Orwell'),(2,'Austen'),(3,'Tolkien'),(4,'Rowling');

INSERT INTO books VALUES
  (1, 1, '1984'),
  (2, 1, 'Animal Farm'),
  (3, 2, 'Emma'),
  (4, 2, 'Persuasion'),
  (5, 2, 'Pride and Prejudice'),
  (6, 3, 'The Hobbit'),
  (7, 4, 'Philosopher''s Stone');

-- ============================================
-- THE PROBLEM — what the app/ORM actually sends
-- ============================================

-- Query 1 (the "1"): fetch all parents
SELECT id, name FROM authors ORDER BY id;               -- 4 rows

-- Queries 2..5 (the "N" = 4): one per author, issued in an application loop
SELECT title FROM books WHERE author_id = 1 ORDER BY id;   -- Orwell: 1984, Animal Farm
SELECT title FROM books WHERE author_id = 2 ORDER BY id;   -- Austen: Emma, Persuasion, Pride and Prejudice
SELECT title FROM books WHERE author_id = 3 ORDER BY id;   -- Tolkien: The Hobbit
SELECT title FROM books WHERE author_id = 4 ORDER BY id;   -- Rowling: Philosopher's Stone

-- Measured on MySQL 9.1 (FLUSH STATUS, then run the 5 queries, SHOW SESSION STATUS LIKE 'Com_select'):
-- Com_select = 5     (1 + N where N = 4).  With 10,000 authors it would be 10,001 round trips.

-- ============================================
-- FIX 1: ONE JOIN (1 query)
-- ============================================

SELECT a.id AS author_id, a.name, b.title
FROM authors a
LEFT JOIN books b ON b.author_id = a.id      -- LEFT keeps authors that have no books
ORDER BY a.id, b.id;

-- Measured: Com_select = 1
-- Result:
-- author_id | name    | title
-- ----------+---------+--------------------
-- 1         | Orwell  | 1984
-- 1         | Orwell  | Animal Farm
-- 2         | Austen  | Emma
-- 2         | Austen  | Persuasion
-- 2         | Austen  | Pride and Prejudice
-- 3         | Tolkien | The Hobbit
-- 4         | Rowling | Philosopher's Stone
-- (parent columns repeat per child: fine for small fan-out, wasteful for wide parents)

-- ============================================
-- FIX 2: BATCH WITH IN (2 queries total — what ORM "eager/prefetch" does)
-- ============================================

SELECT id, name FROM authors ORDER BY id;                         -- query 1
SELECT id, author_id, title FROM books
WHERE author_id IN (1, 2, 3, 4)                                   -- query 2: ids collected from query 1
ORDER BY author_id, id;
-- Result: all 7 books in one round trip; the app groups them by author_id in memory.
-- Cap the IN list (e.g. 500-1000 ids per batch) for very large pages.

-- ============================================
-- FIX 3: AGGREGATE CHILDREN INTO ONE ROW PER PARENT
-- ============================================

-- MySQL:
SELECT a.name, JSON_ARRAYAGG(b.title) AS titles
FROM authors a
JOIN books b ON b.author_id = a.id
GROUP BY a.id, a.name
ORDER BY a.id;

-- Result (MySQL 9.1; array order inside each group is not guaranteed by JSON_ARRAYAGG):
-- name    | titles
-- --------+----------------------------------------------
-- Orwell  | ["1984", "Animal Farm"]
-- Austen  | ["Emma", "Persuasion", "Pride and Prejudice"]
-- Tolkien | ["The Hobbit"]
-- Rowling | ["Philosopher's Stone"]

-- PostgreSQL (verified on PGlite; ORDER BY inside the aggregate makes the order deterministic):
SELECT a.name, json_agg(b.title ORDER BY b.id) AS titles
FROM authors a
JOIN books b ON b.author_id = a.id
GROUP BY a.id, a.name
ORDER BY a.id;
-- Result: same four rows, e.g. Austen -> ["Emma","Persuasion","Pride and Prejudice"]
```

Each query has fixed overhead (network round trip, parsing, planning, connection checkout), so 1 + N small queries cost far more than 1 or 2 set-based queries even when every query is index-fast. Set-based SQL lets the database do the matching in one pass.
हिंदी: हर query का network और parse overhead होता है; set-based एक query सैकड़ों छोटी queries से बहुत तेज़ है।

## [Q229. How Would You Optimize a Slow Query?](../../sql-practice/12-interview-classics/229-how-would-you-optimize-a-slow-query.md)

**Q.**

A query on a 100,000-row `orders` table is slow. Walk through your method: how you measure it, read the plan, and fix it. Show a before/after with EXPLAIN, including the "function on indexed column" trap.

**A.**

```sql
-- ============================================
-- SETUP — MySQL 9.1 (needs 8.0+ for recursive CTE)
-- ============================================

CREATE TABLE orders (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  customer_id INT NOT NULL,
  status      VARCHAR(20) NOT NULL,
  amount      DECIMAL(10,2) NOT NULL,
  created_at  DATETIME NOT NULL,
  notes       VARCHAR(200)
) ENGINE=InnoDB;

SET SESSION cte_max_recursion_depth = 100000;

INSERT INTO orders (customer_id, status, amount, created_at, notes)
WITH RECURSIVE seq AS (SELECT 1 AS n UNION ALL SELECT n+1 FROM seq WHERE n < 100000)
SELECT (n * 7919) % 5000 + 1,                                   -- ~5000 customers
       ELT((n * 31) % 7 % 4 + 1, 'completed','pending','cancelled','refunded'),
       ROUND(10 + (n % 997) * 0.5, 2),
       TIMESTAMP('2024-01-01') + INTERVAL (n % 365) DAY + INTERVAL (n % 86400) SECOND,
       CONCAT('note-', n)
FROM seq;

ANALYZE TABLE orders;     -- refresh statistics so the optimizer sees real row counts

-- Data check: 100,000 rows; customer 42 has 5 'completed' orders.

-- ============================================
-- SOLUTION — the workflow
-- ============================================

-- Step 1: reproduce + look at the plan of the slow query
EXPLAIN ANALYZE
SELECT * FROM orders
WHERE customer_id = 42 AND status = 'completed'
ORDER BY created_at DESC LIMIT 10;

-- BEFORE (MySQL 9.1):
-- -> Limit: 10 row(s)           (actual time=24.3..24.3 rows=5)
--    -> Sort: created_at DESC, limit input to 10 row(s) per chunk
--       -> Filter: (status='completed' and customer_id=42)
--          -> Table scan on orders  (rows=100000 read to return 5)     <- full scan + filesort
-- (plain EXPLAIN shows type=ALL, key=NULL, rows~99750, Extra: Using where; Using filesort)

-- Step 2: composite index = equality columns first, then the ORDER BY column
CREATE INDEX idx_cust_status_created ON orders (customer_id, status, created_at);

EXPLAIN ANALYZE
SELECT * FROM orders
WHERE customer_id = 42 AND status = 'completed'
ORDER BY created_at DESC LIMIT 10;

-- AFTER:
-- -> Limit: 10 row(s)           (actual time=0.015..0.026 rows=5)
--    -> Index lookup on orders using idx_cust_status_created
--       (customer_id = 42, status = 'completed') (reverse)          <- no scan, no sort
-- ~24 ms -> ~0.03 ms (timings vary per machine; the shape of the plan is what matters).

-- Step 3: the non-sargable trap — a function on the indexed column
CREATE INDEX idx_created ON orders (created_at);

EXPLAIN FORMAT=TREE SELECT id FROM orders WHERE DATE(created_at) = '2024-03-15';
-- -> Filter: (cast(orders.created_at as date) = '2024-03-15')
--    -> Covering index scan on orders using idx_created  (rows=99750)     <- scans the WHOLE index

EXPLAIN FORMAT=TREE SELECT id FROM orders
WHERE created_at >= '2024-03-15' AND created_at < '2024-03-16';          -- sargable rewrite
-- -> Covering index range scan on orders using idx_created
--    over ('2024-03-15 00:00:00' <= created_at < '2024-03-16 00:00:00')  (rows=274)

-- Step 4: leading wildcard cannot use a B-Tree
EXPLAIN FORMAT=TREE SELECT id FROM orders WHERE notes LIKE '%note-77%';
-- -> Table scan on orders  (rows=99750)    -> use FULLTEXT / pg_trgm for contains-search

-- ============================================
-- POSTGRESQL (verified on PGlite, same data via generate_series)
-- ============================================

EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF)
SELECT * FROM orders WHERE customer_id = 42 AND status = 'completed'
ORDER BY created_at DESC LIMIT 10;
-- BEFORE: Seq Scan on orders, Rows Removed by Filter: 99995, Buffers: shared hit=962, Execution ~8 ms
CREATE INDEX idx_cust_status_created ON orders (customer_id, status, created_at);
-- AFTER:  Bitmap Index Scan on idx_cust_status_created -> Bitmap Heap Scan, Buffers: hit=5 read=3,
--         Execution ~0.06 ms   (a small Sort remains; it sorts only the 5 matching rows)

EXPLAIN (COSTS OFF) SELECT id FROM orders WHERE created_at::date = '2024-03-15';
-- Seq Scan on orders  (Filter: (created_at)::date = ...)    <- index idx_created NOT used
EXPLAIN (COSTS OFF) SELECT id FROM orders
WHERE created_at >= '2024-03-15' AND created_at < '2024-03-16';
-- Bitmap Index Scan on idx_created                          <- sargable range uses the index
-- PG alternative: expression index  CREATE INDEX ON orders ((created_at::date));
```

The B-Tree index on (customer_id, status, created_at) jumps straight to the matching range and returns rows already sorted, so there is no scan and no filesort. Wrapping the column in a function hides it from the index, so the predicate must be rewritten as a range on the raw column.
हिंदी: Index सीधे matching rows तक पहुँचाता है और sort भी बचाता है; column पर function लगाने से index बेकार हो जाता है।

## [Q230. InnoDB vs MyISAM — When to Choose](../../sql-practice/12-interview-classics/230-innodb-vs-myisam-when-to-choose.md)

**Q.**

What are the differences between the InnoDB and MyISAM storage engines? Which one should you choose today, and is there any case left for MyISAM? Prove the key differences (transactions, foreign keys, locking) on a real server.

**A.**

```sql
-- ============================================
-- SETUP (MySQL 9.1; MyISAM still exists for user tables)
-- ============================================

CREATE TABLE audit_log_myisam (id INT AUTO_INCREMENT PRIMARY KEY, msg VARCHAR(50)) ENGINE=MyISAM;
CREATE TABLE audit_log_innodb (id INT AUTO_INCREMENT PRIMARY KEY, msg VARCHAR(50)) ENGINE=InnoDB;

SELECT table_name, engine
FROM information_schema.tables
WHERE table_schema = DATABASE() ORDER BY table_name;
-- Result:
-- table_name       | engine
-- -----------------+-------
-- audit_log_innodb | InnoDB
-- audit_log_myisam | MyISAM

SELECT @@default_storage_engine;      -- InnoDB

-- ============================================
-- TEST 1 — transactions / ROLLBACK
-- ============================================

START TRANSACTION;
INSERT INTO audit_log_myisam (msg) VALUES ('m1');
INSERT INTO audit_log_innodb (msg) VALUES ('i1');
ROLLBACK;

SELECT 'myisam' AS tbl, COUNT(*) AS cnt FROM audit_log_myisam
UNION ALL
SELECT 'innodb', COUNT(*) FROM audit_log_innodb;
-- Result:
-- tbl    | cnt
-- -------+----
-- myisam | 1      <- ROLLBACK did nothing: row is permanently there
-- innodb | 0      <- properly rolled back

-- ============================================
-- TEST 2 — foreign keys
-- ============================================

CREATE TABLE parent_i (id INT PRIMARY KEY) ENGINE=InnoDB;
CREATE TABLE child_i (id INT PRIMARY KEY, pid INT, FOREIGN KEY (pid) REFERENCES parent_i(id)) ENGINE=InnoDB;
INSERT INTO child_i VALUES (1, 99);
-- ERROR 1452 (23000): Cannot add or update a child row: a foreign key constraint fails

CREATE TABLE parent_m (id INT PRIMARY KEY) ENGINE=MyISAM;
CREATE TABLE child_m (id INT PRIMARY KEY, pid INT, FOREIGN KEY (pid) REFERENCES parent_m(id)) ENGINE=MyISAM;
INSERT INTO child_m VALUES (1, 99);
SELECT * FROM child_m;
-- Result: (1, 99) inserted. The FOREIGN KEY clause is parsed but silently IGNORED
-- (SHOW CREATE TABLE child_m shows only KEY `pid`, no CONSTRAINT).

-- ============================================
-- TEST 3 — locking granularity (two sessions)
-- ============================================

CREATE TABLE lk_myisam (id INT PRIMARY KEY, msg VARCHAR(20)) ENGINE=MyISAM;
CREATE TABLE lk_innodb (id INT PRIMARY KEY, msg VARCHAR(20)) ENGINE=InnoDB;
INSERT INTO lk_myisam VALUES (1,'a'),(2,'b');
INSERT INTO lk_innodb VALUES (1,'a'),(2,'b');

-- Session A (a slow read, holds the table lock for the statement; ~4 s total):
SELECT SLEEP(2) FROM lk_myisam;
-- Session B, 0.5 s later: update a DIFFERENT row
UPDATE lk_myisam SET msg = 'x' WHERE id = 2;
-- Measured: B waited 3.5 s  (table-level lock: writer blocked by a reader)

-- Same experiment on InnoDB:
SELECT SLEEP(2) FROM lk_innodb;               -- Session A
UPDATE lk_innodb SET msg = 'x' WHERE id = 2;  -- Session B
-- Measured: B waited 0.0 s  (row-level locking + MVCC, readers do not block writers)

-- (MyISAM allows concurrent INSERT at the end of the file when there are no holes,
--  which is why a plain INSERT did not wait in our first attempt; UPDATE/DELETE do.)

-- ============================================
-- MIGRATE
-- ============================================

ALTER TABLE audit_log_myisam ENGINE=InnoDB;     -- rebuilds the table (blocking; use gh-ost/pt-osc for large tables)
SELECT engine FROM information_schema.tables
WHERE table_schema = DATABASE() AND table_name = 'audit_log_myisam';
-- Result: InnoDB
-- Even MySQL's own system tables are InnoDB now: mysql.user, mysql.db -> InnoDB (verified)
```

InnoDB writes a redo log and undo log, so it can commit atomically, roll back, and recover after a crash; MyISAM writes straight to its data file with only a table lock. That is why InnoDB gives ACID and high write concurrency, while MyISAM can corrupt on crash and serializes writers.
हिंदी: InnoDB redo/undo log रखता है इसलिए commit-rollback और crash recovery मिलती है; MyISAM सीधे file में लिखता है, crash में corrupt हो सकता है।

## [Q231. PRIMARY KEY vs UNIQUE KEY](../../sql-practice/12-interview-classics/231-primary-key-vs-unique-key.md)

**Q.**

What is the difference between a PRIMARY KEY and a UNIQUE KEY? Can a table have several of each, can they hold NULL, and how does each engine treat NULLs and case in unique columns?

**A.**

```sql
-- ============================================
-- SETUP (MySQL version; PostgreSQL version is in Alternative section)
-- ============================================

CREATE TABLE app_users (
  id    INT AUTO_INCREMENT PRIMARY KEY,   -- one PK per table, NOT NULL implied
  email VARCHAR(255) NULL,
  phone VARCHAR(20)  NULL,
  UNIQUE KEY uq_email (email),            -- UNIQUE can be added many times
  UNIQUE KEY uq_phone (phone)
);

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: normal rows
INSERT INTO app_users (email, phone) VALUES ('a@x.com', '111');
-- Step 2: NULLs in UNIQUE columns are allowed, and repeated NULLs do not conflict
INSERT INTO app_users (email, phone) VALUES (NULL, '222');
INSERT INTO app_users (email, phone) VALUES (NULL, NULL);
INSERT INTO app_users (email, phone) VALUES (NULL, NULL);

SELECT * FROM app_users;

-- Result:
-- id | email   | phone
-- ---+---------+------
-- 1  | a@x.com | 111
-- 2  | NULL    | 222
-- 3  | NULL    | NULL
-- 4  | NULL    | NULL      <- two rows with NULL email: fine (NULL != NULL)

-- Step 3: duplicates are rejected
INSERT INTO app_users (email, phone) VALUES ('a@x.com', '333');
-- MySQL 9.1: ERROR 1062 (23000): Duplicate entry 'a@x.com' for key 'app_users.uq_email'

INSERT INTO app_users (id, email) VALUES (1, 'z@x.com');
-- MySQL 9.1: ERROR 1062 (23000): Duplicate entry '1' for key 'app_users.PRIMARY'

-- Step 4: PK cannot be NULL, and only one PK exists
CREATE TABLE bad_pk (id INT NULL PRIMARY KEY);
-- MySQL: ERROR 1171: All parts of a PRIMARY KEY must be NOT NULL; if you need NULL in a key, use UNIQUE instead
CREATE TABLE two_pk (a INT PRIMARY KEY, b INT PRIMARY KEY);
-- MySQL: ERROR 1068: Multiple primary key defined
-- (a composite PK is fine: PRIMARY KEY (a, b))

-- Step 5: see the indexes
SELECT INDEX_NAME, NON_UNIQUE, COLUMN_NAME
FROM information_schema.statistics
WHERE table_schema = DATABASE() AND table_name = 'app_users';

-- Result:
-- INDEX_NAME | NON_UNIQUE | COLUMN_NAME
-- -----------+------------+------------
-- PRIMARY    | 0          | id
-- uq_email   | 0          | email
-- uq_phone   | 0          | phone

-- ============================================
-- CASE SENSITIVITY (MySQL vs PostgreSQL)
-- ============================================
CREATE TABLE ci (id INT PRIMARY KEY, email VARCHAR(50) UNIQUE);
INSERT INTO ci VALUES (1, 'Bob@x.com');
INSERT INTO ci VALUES (2, 'bob@x.com');
-- MySQL (default utf8mb4 case-insensitive collation): ERROR 1062 Duplicate entry 'bob@x.com'
-- PostgreSQL: both rows are inserted (default comparison is case-sensitive)
-- PG fix for case-insensitive uniqueness: CREATE UNIQUE INDEX ON ci (lower(email));
```

A PRIMARY KEY is a UNIQUE constraint plus NOT NULL plus the designated row identifier (referenced by foreign keys, the InnoDB clustered index). UNIQUE only builds a unique secondary index, and SQL treats NULL as "unknown", so two NULLs are not considered equal.
हिंदी: NULL = unknown, इसलिए दो NULL आपस में equal नहीं माने जाते और UNIQUE में कई NULL चल जाते हैं।

## [Q232. VARCHAR(255) vs TEXT — Which to Choose?](../../sql-practice/12-interview-classics/232-varchar-255-vs-text-which-to-choose.md)

**Q.**

When should you use VARCHAR(255) and when TEXT? Is 255 a magic number? Compare the behaviour in MySQL (InnoDB) and PostgreSQL: indexing, defaults, row-size limits, overflow handling, and performance.

**A.**

```sql
-- ============================================
-- SETUP — MySQL 9.1 (every result below was run)
-- ============================================

CREATE TABLE articles (
  id    INT PRIMARY KEY,
  title VARCHAR(10) NOT NULL,   -- small bounded value
  body  TEXT                    -- unbounded content
);

-- ============================================
-- SOLUTION — behaviour tests
-- ============================================

-- 1) Length enforcement
INSERT INTO articles VALUES (1, 'Short', 'x');                       -- OK
INSERT INTO articles VALUES (2, 'This title is far too long', 'x');
-- MySQL strict mode (default): ERROR 1406 (22001): Data too long for column 'title' at row 1

SET SESSION sql_mode = '';       -- non-strict (legacy) mode
INSERT INTO articles VALUES (3, 'This title is far too long', 'x');
SELECT id, title FROM articles;
-- Result: id=1 'Short' ; id=3 'This title'   <- SILENTLY TRUNCATED (only a warning)

-- 2) Indexing
CREATE INDEX idx_body ON articles (body);
-- ERROR 1170 (42000): BLOB/TEXT column 'body' used in key specification without a key length
CREATE INDEX idx_body ON articles (body(20));    -- prefix index works

-- 3) Default value
CREATE TABLE d (id INT, b TEXT DEFAULT 'x');
-- ERROR 1101 (42000): BLOB, TEXT, GEOMETRY or JSON column 'b' can't have a default value
CREATE TABLE d2 (id INT, b TEXT DEFAULT ('x'));  -- expression default works in 8.0.13+
-- Result: INSERT (id) VALUES (1) -> b = 'x'

-- 4) Row size limit: all VARCHARs share ~65,535 bytes per row
CREATE TABLE wide (id INT, a VARCHAR(16000), b VARCHAR(16000));   -- utf8mb4 = 4 bytes/char
-- ERROR 1118 (42000): Row size too large. The maximum row size ... is 65535 ...
-- TEXT columns count only ~9-12 bytes each toward that limit.

-- 5) Index key length limit (InnoDB 3072 bytes, utf8mb4 = 4 bytes per char)
CREATE TABLE ix (id INT, a VARCHAR(1000), KEY(a));
-- ERROR 1071 (42000): Specified key was too long; max key length is 3072 bytes

-- 6) Characters vs bytes
SELECT CHAR_LENGTH('héllo') AS chars, LENGTH('héllo') AS bytes;
-- Result: chars=5, bytes=6   (n in VARCHAR(n) counts CHARACTERS)

-- ============================================
-- POSTGRESQL (verified on PGlite)
-- ============================================

CREATE TABLE articles (
  id    INT PRIMARY KEY,
  title VARCHAR(10) NOT NULL,
  slug  TEXT NOT NULL,
  body  TEXT
);
INSERT INTO articles VALUES (2, 'This title is far too long', 'x', 'x');
-- ERROR: value too long for type character varying(10)   (always an error, never truncates)

CREATE INDEX idx_body ON articles (body);        -- OK: TEXT indexes without prefix (limit ~2.7KB per entry for btree)

ALTER TABLE articles ADD CONSTRAINT slug_len CHECK (char_length(slug) <= 50);
INSERT INTO articles VALUES (4, 'ok', repeat('a', 51), 'x');
-- ERROR: new row for relation "articles" violates check constraint "slug_len"

SELECT pg_column_size('abc'::varchar(10)) AS v, pg_column_size('abc'::text) AS t;
-- Result: v=7, t=7        <- identical storage

CREATE TABLE big (b TEXT);
INSERT INTO big VALUES (repeat('x', 1000000));
SELECT length(b), pg_column_size(b) FROM big;
-- Result: 1000000 | 11452     <- 1 MB value auto-compressed (TOAST) to ~11 KB

CREATE TABLE d (b TEXT DEFAULT 'x');             -- plain default on TEXT is fine in PG
```

In MySQL the choice changes physical layout and limits (inline vs off-page, index prefix, row size, default), so VARCHAR for bounded/indexed fields and TEXT for bodies. In PostgreSQL both types use the same varlena storage with TOAST, so the length limit is only a constraint — and 255 is a legacy 1-byte-length-prefix boundary from old MySQL, not a real optimum.
हिंदी: MySQL में layout बदलता है, इसलिए सोच-समझकर चुनो; PostgreSQL में दोनों same हैं और 255 सिर्फ पुरानी आदत है।

## [Q233. How Does Replication Work?](../../sql-practice/12-interview-classics/233-how-does-replication-work.md)

**Q.**

Explain how replication works in MySQL and in PostgreSQL: what is shipped (binlog vs WAL), how the replica applies it, sync vs async, replication lag, and what you must watch in production. Show the log that replication is built from.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE ledger (id INT PRIMARY KEY, note VARCHAR(20));

-- ============================================
-- PART 1 — MySQL: look at the replication source (RUN on MySQL 9.1 single server; binlog is ON by default)
-- ============================================

SELECT @@log_bin, @@binlog_format, @@server_id, @@gtid_mode, @@binlog_row_image;
-- Result:
-- log_bin | binlog_format | server_id | gtid_mode | binlog_row_image
-- 1       | ROW           | 1         | OFF       | FULL
-- (ROW = ship the changed row images, the safe default; STATEMENT replays SQL text and can diverge)

INSERT INTO ledger VALUES (1, 'hello');
UPDATE ledger SET note = 'world' WHERE id = 1;

SHOW BINARY LOG STATUS;                  -- 9.x name (8.0: SHOW MASTER STATUS)
-- Result: File = binlog.000001, Position = 19957913 (position grows with every write; yours will differ)

SHOW BINLOG EVENTS IN 'binlog.000001' FROM 19957389;
-- Result (what a replica receives):
-- Pos      | Event_type | Info
-- 19957389 | Query      | BEGIN
-- 19957464 | Table_map  | table_id: 155 (t233.ledger)
-- 19957524 | Write_rows | table_id: 155 flags: STMT_END_F        <- the INSERT
-- 19957570 | Xid        | COMMIT /* xid=695 */
-- ...        Query BEGIN, Table_map, Update_rows, Xid COMMIT      <- the UPDATE

-- Decoded row event (mysqlbinlog --base64-output=decode-rows -v):
-- ### UPDATE `t233`.`ledger`
-- ###   WHERE @1=1 @2='hello'        <- before image
-- ###   SET   @1=1 @2='world'        <- after image

-- ============================================
-- PART 2 — MySQL replica setup (commands only; NOT RUN: needs a second server)
-- ============================================

-- primary my.cnf:   server_id=1  log_bin=binlog  gtid_mode=ON  enforce_gtid_consistency=ON
-- replica my.cnf:   server_id=2  relay_log=relay-bin  read_only=ON  super_read_only=ON  gtid_mode=ON  enforce_gtid_consistency=ON

-- On primary:
CREATE USER 'repl'@'%' IDENTIFIED BY '********';
GRANT REPLICATION SLAVE ON *.* TO 'repl'@'%';

-- On replica (MySQL 8.0.23+ syntax):
CHANGE REPLICATION SOURCE TO
  SOURCE_HOST='10.0.0.11', SOURCE_USER='repl', SOURCE_PASSWORD='********',
  SOURCE_AUTO_POSITION=1;                -- GTID based, no file/position bookkeeping
START REPLICA;
SHOW REPLICA STATUS\G
-- Watch: Replica_IO_Running=Yes, Replica_SQL_Running=Yes, Seconds_Behind_Source, Last_Error
-- Flow: primary binlog -> [IO thread] -> relay log on replica -> [SQL/applier threads] -> data
-- (On our single test server SHOW REPLICA STATUS returns an empty set - it is not a replica.)

-- ============================================
-- PART 3 — PostgreSQL (physical streaming replication; NOT RUN: PGlite is one embedded instance)
-- ============================================

-- What PGlite does confirm: WAL position advances with each write
SHOW wal_level;                           -- replica
SELECT pg_current_wal_lsn();              -- e.g. 0/171D788 (before INSERT)
INSERT INTO ledger VALUES (1, 'hello');
SELECT pg_current_wal_lsn();              -- e.g. 0/171D898 (advanced: the change is in WAL)
CREATE PUBLICATION pub_ledger FOR TABLE ledger;   -- logical replication object is created fine
-- But logical slots fail: ERROR: logical decoding requires "wal_level" >= "logical"

-- primary postgresql.conf:   wal_level=replica (logical for logical repl)  max_wal_senders=10  hot_standby=on
-- primary pg_hba.conf:       host replication repl 10.0.0.0/24 scram-sha-256
-- standby bootstrap:         pg_basebackup -h primary -U repl -D /var/lib/postgresql/data -R -X stream
--                            (-R writes standby.signal + primary_conninfo)
-- Monitoring on primary:
SELECT client_addr, state, sent_lsn, replay_lsn, replay_lag FROM pg_stat_replication;
-- On standby:  SELECT pg_is_in_recovery();  SELECT now() - pg_last_xact_replay_timestamp() AS lag;
-- Synchronous: synchronous_standby_names = 'FIRST 1 (replica1, replica2)'; synchronous_commit = on|remote_apply
-- Logical (per table, cross-version, selective):
--   primary: CREATE PUBLICATION p FOR TABLE ledger;    subscriber: CREATE SUBSCRIPTION s CONNECTION '...' PUBLICATION p;
```

Both engines already write a durable ordered log for crash recovery; replication just ships that same log to another server and replays it in order. Physical (WAL) replicas are byte-identical copies; MySQL's logical row events allow different versions/engines but replay is slower when single-threaded.
हिंदी: Crash recovery वाला log ही replica को भेजा जाता है, इसलिए replica उसी क्रम में बदलाव दोहराकर primary जैसा बन जाता है।

## [Q234. What is Connection Pooling and Why Needed?](../../sql-practice/12-interview-classics/234-what-is-connection-pooling-and-why-needed.md)

**Q.**

What is connection pooling and why do production systems need it? Measure the cost of opening a connection per query, show what happens when `max_connections` is exhausted, and explain PgBouncer / ProxySQL / app-side pools and their pooling modes.

**A.**

```sql
-- ============================================
-- SETUP — MySQL 9.1 (measurements below are real, from a local socket connection)
-- ============================================

SELECT @@max_connections, @@thread_cache_size, @@wait_timeout;
-- Result: 151 | 9 | 28800      (defaults)

-- ============================================
-- TEST 1 — cost of a new connection per query (200 x "SELECT 1")
-- ============================================
-- Method A: shell loop starting the mysql client 200 times (connect + auth + query + close each time)
-- Method B: ONE connection sending 200 "SELECT 1;" statements (what a pool gives you)

-- Result:
-- new connection per query : 2.10 s total  = 10.50 ms per query
-- one reused connection    : 0.022 s total =  0.11 ms per query      (~95x faster)
-- (includes client process start-up, so the ratio is exaggerated; over a network with TLS the
--  handshake alone costs several ms, and PostgreSQL adds a backend process fork per connection)

-- ============================================
-- TEST 2 — exhausting max_connections
-- ============================================

-- As admin:
SET GLOBAL max_connections = 5;           -- lowered only for the experiment
-- Open 5 sessions as a normal user that each run SELECT SLEEP(3), then try a 6th:
-- Result for the 6th client:
-- ERROR 1040 (08004): Too many connections

SHOW GLOBAL STATUS WHERE Variable_name IN ('Threads_connected', 'Connection_errors_max_connections');
-- Result:
-- Variable_name                     | Value
-- Connection_errors_max_connections | 1      <- counter of refused connections
-- Threads_connected                 | 6      <- 5 users + 1 admin (admin gets one reserved slot)

SET GLOBAL max_connections = 151;         -- restore
-- Note: a user with CONNECTION_ADMIN/SUPER can still log in when the limit is hit (that reserved slot).

-- ============================================
-- SOLUTION — pool sizing and configuration (illustrative; the pool tools themselves were NOT run)
-- ============================================

-- Rule of thumb for the DB side: active connections ~ (CPU cores * 2) + effective spindles
-- -> usually 10-50 per primary. 200 app pods x pool 20 = 4000 connections = disaster;
-- budget: (pods x pool_size) <= max_connections minus admin/replication headroom.

-- Application-side pool (HikariCP / SQLAlchemy / node-pg):
--   maximumPoolSize=20, minimumIdle=5, connectionTimeout=3000ms, maxLifetime < wait_timeout (e.g. 25 min),
--   leakDetectionThreshold=30000ms, validate with isValid()/SELECT 1
--   Python:  create_engine(url, pool_size=10, max_overflow=5, pool_pre_ping=True, pool_recycle=1500)

-- PostgreSQL: external pooler PgBouncer (pgbouncer.ini)
--   [databases]  appdb = host=10.0.0.5 port=5432 dbname=appdb
--   [pgbouncer]  pool_mode = transaction      ; session | transaction | statement
--                max_client_conn = 2000       ; many app clients ...
--                default_pool_size = 20       ; ... share 20 server connections per db/user
--   transaction mode caveats: no session state across transactions -> avoid SET, advisory locks,
--   LISTEN/NOTIFY, WITH HOLD cursors; prepared statements need PgBouncer >= 1.21 protocol support.

-- MySQL: ProxySQL (multiplexing) or MySQL Router; or just keep app pools small + thread_cache_size sized
-- Monitor:
SELECT COUNT(*) AS conns, SUM(command = 'Sleep') AS idle FROM information_schema.processlist;   -- MySQL
-- PostgreSQL: SELECT state, count(*) FROM pg_stat_activity GROUP BY state;
```

Opening a connection costs TCP + TLS handshake, authentication, and a server-side process/thread with its own memory; pooling pays this once and reuses it. A capped pool also acts as a back-pressure valve: extra requests queue in the app instead of overloading the database with hundreds of simultaneous queries.
हिंदी: Connect का खर्च एक बार लगता है और pool की सीमा DB को ज़्यादा concurrent load से बचाती है।

## [Q235. INNER JOIN vs LEFT JOIN — Output Difference](../../sql-practice/12-interview-classics/235-inner-join-vs-left-join-output-difference.md)

**Q.**

Given `customers` (4 rows) and `orders` (4 rows, one with NULL customer_id), what rows do INNER JOIN and LEFT JOIN return? Then explain the classic trap: LEFT JOIN + a WHERE filter on the right table, versus the same filter in the ON clause.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE customers (
  id   INT PRIMARY KEY,
  name VARCHAR(50) NOT NULL
);

CREATE TABLE orders (
  id          INT PRIMARY KEY,
  customer_id INT,                       -- nullable on purpose (guest checkout)
  amount      DECIMAL(10,2) NOT NULL,
  status      VARCHAR(20) NOT NULL
);

INSERT INTO customers VALUES (1,'Alice'),(2,'Bob'),(3,'Carol'),(4,'Dave');

INSERT INTO orders VALUES
  (10, 1, 100.00, 'paid'),
  (11, 1, 250.00, 'refunded'),
  (12, 2,  80.00, 'paid'),
  (13, NULL, 999.00, 'paid');            -- guest order, matches no customer

-- ============================================
-- SOLUTION
-- ============================================

-- 1) INNER JOIN: only customers that HAVE orders
SELECT c.name, o.id AS order_id, o.amount
FROM customers c
INNER JOIN orders o ON o.customer_id = c.id
ORDER BY c.id, o.id;

-- Result (3 rows):
-- name  | order_id | amount
-- ------+----------+-------
-- Alice | 10       | 100.00
-- Alice | 11       | 250.00
-- Bob   | 12       | 80.00

-- 2) LEFT JOIN: all customers, NULLs where no order
SELECT c.name, o.id AS order_id, o.amount
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
ORDER BY c.id, o.id;

-- Result (5 rows):
-- name  | order_id | amount
-- ------+----------+-------
-- Alice | 10       | 100.00
-- Alice | 11       | 250.00
-- Bob   | 12       | 80.00
-- Carol | NULL     | NULL
-- Dave  | NULL     | NULL

-- 3) Anti-join: customers with NO orders
SELECT c.name
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
WHERE o.id IS NULL;                     -- NULL-check on a NOT NULL right column = "no match"

-- Result:
-- name
-- -----
-- Carol
-- Dave

-- 4) Row counts side by side
SELECT 'inner' AS join_type, COUNT(*) AS n FROM customers c INNER JOIN orders o ON o.customer_id = c.id
UNION ALL
SELECT 'left',  COUNT(*) FROM customers c LEFT  JOIN orders o ON o.customer_id = c.id
UNION ALL
SELECT 'right', COUNT(*) FROM customers c RIGHT JOIN orders o ON o.customer_id = c.id;

-- Result:
-- join_type | n
-- ----------+---
-- inner     | 3
-- left      | 5     -- 3 matches + Carol + Dave
-- right     | 4     -- 3 matches + guest order 13 (NULL name)

-- Verified: identical output on MySQL 9.1 and PostgreSQL (PGlite).
-- Without ORDER BY the row order is not guaranteed by either engine.
```

The join condition decides matching; the join TYPE decides what happens to non-matching rows (dropped for INNER, kept with NULLs for LEFT). WHERE runs after the join, so `WHERE o.status='paid'` removes the NULL-padded rows too and the LEFT JOIN degrades to an INNER JOIN.
हिंदी: Join type तय करता है unmatched rows का क्या होगा; WHERE बाद में चलता है और NULL वाली rows हटा देता है।

## [Q236. What Are Window Functions? Give Example](../../sql-practice/12-interview-classics/236-what-are-window-functions-example.md)

**Q.**

What is a window function, and how is it different from GROUP BY? Show: per-department average next to each employee, ranking within a department, a running total, previous-row comparison (LAG) and a moving average.

**A.**

```sql
-- ============================================
-- SETUP (run this first) — same on MySQL 8+ and PostgreSQL
-- ============================================

CREATE TABLE employees (
  id        INT PRIMARY KEY,
  name      VARCHAR(100),
  dept      VARCHAR(50),
  salary    DECIMAL(10,2),
  hire_date DATE
);

INSERT INTO employees VALUES
  (1, 'Alice', 'Engineering', 120000, '2020-01-15'),
  (2, 'Bob',   'Engineering',  95000, '2021-03-20'),
  (3, 'Carol', 'Engineering',  95000, '2019-07-01'),  -- tied with Bob
  (4, 'Dave',  'Sales',        90000, '2020-02-28'),
  (5, 'Eve',   'Sales',        75000, '2021-08-15'),
  (6, 'Frank', 'Sales',        60000, '2022-04-10');

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: GROUP BY collapses rows -> one row per dept (employee detail is lost)
SELECT dept, COUNT(*) AS emp_count, ROUND(AVG(salary), 2) AS avg_salary
FROM employees GROUP BY dept ORDER BY dept;

-- Result:
-- dept        | emp_count | avg_salary
-- Engineering | 3         | 103333.33
-- Sales       | 3         | 75000.00

-- Step 2: window AVG keeps all 6 rows AND shows the dept average beside each
SELECT name, dept, salary,
       ROUND(AVG(salary) OVER (PARTITION BY dept), 2)          AS dept_avg,
       ROUND(salary - AVG(salary) OVER (PARTITION BY dept), 2) AS diff_from_avg
FROM employees ORDER BY dept, id;

-- Result:
-- name  | dept        | salary    | dept_avg  | diff_from_avg
-- Alice | Engineering | 120000.00 | 103333.33 | 16666.67
-- Bob   | Engineering |  95000.00 | 103333.33 | -8333.33
-- Carol | Engineering |  95000.00 | 103333.33 | -8333.33
-- Dave  | Sales       |  90000.00 |  75000.00 | 15000.00
-- Eve   | Sales       |  75000.00 |  75000.00 |     0.00
-- Frank | Sales       |  60000.00 |  75000.00 | -15000.00

-- Step 3: ranking functions (named window w reused 3 times)
SELECT name, dept, salary,
       ROW_NUMBER() OVER w AS row_num,
       RANK()       OVER w AS rnk,
       DENSE_RANK() OVER w AS dense_rnk
FROM employees
WINDOW w AS (PARTITION BY dept ORDER BY salary DESC)
ORDER BY dept, salary DESC, id;

-- Result (Bob/Carol tie: row_num differs, rank stays 2):
-- name  | dept        | salary    | row_num | rnk | dense_rnk
-- Alice | Engineering | 120000.00 | 1       | 1   | 1
-- Bob   | Engineering |  95000.00 | 2       | 2   | 2
-- Carol | Engineering |  95000.00 | 3       | 2   | 2
-- Dave  | Sales       |  90000.00 | 1       | 1   | 1
-- Eve   | Sales       |  75000.00 | 2       | 2   | 2
-- Frank | Sales       |  60000.00 | 3       | 3   | 3

-- Step 4: running total (ORDER BY inside OVER makes it cumulative)
SELECT name, hire_date, salary,
       SUM(salary) OVER (ORDER BY hire_date, id) AS running_payroll
FROM employees ORDER BY hire_date, id;

-- Result:
-- name  | hire_date  | salary    | running_payroll
-- Carol | 2019-07-01 |  95000.00 |  95000.00
-- Alice | 2020-01-15 | 120000.00 | 215000.00
-- Dave  | 2020-02-28 |  90000.00 | 305000.00
-- Bob   | 2021-03-20 |  95000.00 | 400000.00
-- Eve   | 2021-08-15 |  75000.00 | 475000.00
-- Frank | 2022-04-10 |  60000.00 | 535000.00

-- Step 5: LAG = value from the previous row in window order
SELECT name, hire_date, salary,
       LAG(salary) OVER (ORDER BY hire_date, id)          AS prev_hire_salary,
       salary - LAG(salary) OVER (ORDER BY hire_date, id) AS salary_change
FROM employees ORDER BY hire_date, id;

-- Result:
-- name  | hire_date  | salary    | prev_hire_salary | salary_change
-- Carol | 2019-07-01 |  95000.00 | NULL             | NULL
-- Alice | 2020-01-15 | 120000.00 |  95000.00        |  25000.00
-- Dave  | 2020-02-28 |  90000.00 | 120000.00        | -30000.00
-- Bob   | 2021-03-20 |  95000.00 |  90000.00        |   5000.00
-- Eve   | 2021-08-15 |  75000.00 |  95000.00        | -20000.00
-- Frank | 2022-04-10 |  60000.00 |  75000.00        | -15000.00

-- Step 6: explicit frame = moving average of current + 1 previous row
SELECT name, hire_date, salary,
       ROUND(AVG(salary) OVER (ORDER BY hire_date, id
             ROWS BETWEEN 1 PRECEDING AND CURRENT ROW), 2) AS moving_avg_2
FROM employees ORDER BY hire_date, id;

-- Result: Carol 95000.00 | Alice 107500.00 | Dave 105000.00 | Bob 92500.00 | Eve 85000.00 | Frank 67500.00

-- Verified: all queries above ran on MySQL 9.1.0 and PostgreSQL (PGlite) with identical numbers.
-- Note: PostgreSQL returns hire_date as a date; the values shown are the same.
```

OVER defines the window per row: PARTITION BY splits into groups, ORDER BY sets the sequence, and the frame (ROWS BETWEEN) limits which rows feed the aggregate. Without ORDER BY the aggregate covers the whole partition; with ORDER BY the default frame is "start of partition up to current row" (running total).
हिंदी: PARTITION BY = group, ORDER BY = क्रम, frame = कौन सी rows गिननी हैं; row हर बार बची रहती है।

## [Q237. What Is a Covering Index?](../../sql-practice/12-interview-classics/237-what-is-a-covering-index.md)

**Q.**

What is a covering index? Show how a query is answered from the index alone (no table lookup), how to prove it with EXPLAIN, and how adding one extra selected column breaks it.

**A.**

```sql
-- ============================================
-- SETUP — MySQL 8.0+ (20,000 rows)
-- ============================================

SET SESSION cte_max_recursion_depth = 30000;   -- default 1000 would abort the generator below

CREATE TABLE orders (
  id         INT PRIMARY KEY AUTO_INCREMENT,
  user_id    INT NOT NULL,
  status     VARCHAR(20) NOT NULL,
  amount     DECIMAL(10,2) NOT NULL,
  note       VARCHAR(200),
  created_at DATETIME NOT NULL
);

INSERT INTO orders (user_id, status, amount, note, created_at)
WITH RECURSIVE n AS (SELECT 1 AS i UNION ALL SELECT i+1 FROM n WHERE i < 20000)
SELECT i % 500 + 1,
       ELT(i % 3 + 1, 'completed', 'pending', 'refunded'),
       (i % 97) + 0.50,
       CONCAT('note ', i),
       '2024-01-01' + INTERVAL i MINUTE
FROM n;

-- ============================================
-- SOLUTION (MySQL)
-- ============================================

-- Step 1: index only on user_id -> must visit the table for status and amount
CREATE INDEX idx_user ON orders (user_id);
ANALYZE TABLE orders;
EXPLAIN SELECT user_id, status, SUM(amount) FROM orders
WHERE user_id = 42 GROUP BY user_id, status;
-- key: idx_user | rows: 40 | Extra: Using temporary        (index + row lookups)

-- Step 2: covering index = filter column first, then the columns only read
CREATE INDEX idx_user_status_amount ON orders (user_id, status, amount);
ANALYZE TABLE orders;
EXPLAIN SELECT user_id, status, SUM(amount) FROM orders
WHERE user_id = 42 GROUP BY user_id, status;
-- key: idx_user_status_amount | rows: 40 | Extra: Using index   <- covered, no table access

-- Step 3: add a column that is NOT in the index -> no longer covered
EXPLAIN SELECT user_id, status, SUM(amount), MAX(note) FROM orders
WHERE user_id = 42 GROUP BY user_id, status;
-- key: idx_user_status_amount | Extra: NULL                  <- must fetch `note` from the row

SELECT user_id, status, SUM(amount) AS total FROM orders
WHERE user_id = 42 GROUP BY user_id, status ORDER BY status;

-- ============================================
-- SOLUTION (PostgreSQL) — INCLUDE keeps payload columns out of the sort key
-- ============================================
-- (use SERIAL / NUMERIC / generate_series for the table + data; see Alternative)
CREATE INDEX idx_user_status_amount ON orders (user_id, status) INCLUDE (amount);
VACUUM ANALYZE orders;   -- needed so the visibility map lets Index Only Scan skip the heap

EXPLAIN (COSTS OFF) SELECT user_id, status, SUM(amount) FROM orders
WHERE user_id = 42 GROUP BY user_id, status;
-- GroupAggregate
--   Group Key: status
--   ->  Index Only Scan using idx_user_status_amount on orders
--         Index Cond: (user_id = 42)

EXPLAIN (COSTS OFF) SELECT user_id, status, SUM(amount), MAX(note) FROM orders
WHERE user_id = 42 GROUP BY user_id, status;
-- HashAggregate
--   Group Key: status
--   ->  Bitmap Heap Scan on orders              <- note forces heap access
--         Recheck Cond: (user_id = 42)
--         ->  Bitmap Index Scan on idx_user_status_amount

-- ============================================
-- EXPECTED OUTPUT (identical on both)
-- ============================================
-- user_id | status    | total
-- 42      | completed | 656.50
-- 42      | pending   | 655.50
-- 42      | refunded  | 699.00
```

The B-tree leaf entries already hold user_id, status and amount, so the engine reads them straight from the index. Column order matters: equality filter columns first, then GROUP BY/ORDER BY columns, then payload columns. PostgreSQL additionally needs a recent VACUUM so the visibility map says pages are all-visible.
हिंदी: Index के leaf में ही सारा data है, इसलिए table read नहीं होता; query में एक भी बाहर की column आई तो covering टूट जाती है।

## [Q238. Difference Between MySQL and PostgreSQL (Top 5)](../../sql-practice/12-interview-classics/238-difference-between-mysql-and-postgresql-top-5.md)

**Q.**

List the top 5 practical differences between MySQL (InnoDB) and PostgreSQL, and prove the ones you can with a small runnable demo.

**A.**

```sql
-- ============================================
-- THE TOP 5 (interview answer)
-- ============================================
-- 1. Storage + MVCC: InnoDB clustered PK, undo log for old versions (no VACUUM).
--    PostgreSQL heap tables, old row versions stay in the table until VACUUM; PK lookup = index + heap.
-- 2. Transactional DDL: PostgreSQL can ROLLBACK CREATE/ALTER TABLE. MySQL DDL implicitly commits.
-- 3. SQL features: PG has RETURNING, DISTINCT ON, FILTER, partial/expression indexes, arrays, jsonb+GIN,
--    ILIKE, range types, many extensions (PostGIS, pg_trgm). MySQL 8 has CTEs/windows/JSON but fewer index kinds.
-- 4. Strictness/semantics: PG integer division, case-sensitive LIKE, "double quotes" = identifiers.
--    MySQL 7/2 = 3.5, LIKE case-insensitive by collation, "double quotes" = string literals by default.
-- 5. Replication/ops: MySQL = binlog replication, mature (Group Replication, Vitess).
--    PG = WAL streaming/logical replication, needs autovacuum tuning and connection pooling (PgBouncer).

-- ============================================
-- SETUP (run in both; only the AUTO id keyword differs)
-- ============================================
-- MySQL:
CREATE TABLE customers (id INT PRIMARY KEY AUTO_INCREMENT, email VARCHAR(100), city VARCHAR(50));
-- PostgreSQL:
-- CREATE TABLE customers (id SERIAL PRIMARY KEY, email VARCHAR(100), city VARCHAR(50));

INSERT INTO customers (email, city) VALUES ('Asha@Example.com', 'Pune'), ('ravi@example.com', 'Delhi');

-- ============================================
-- DEMO 1: transactional DDL
-- ============================================
START TRANSACTION;   -- PostgreSQL: BEGIN;
CREATE TABLE audit_tmp (id INT);
ROLLBACK;

-- MySQL:      SHOW TABLES LIKE 'audit_tmp';  -> audit_tmp  (STILL EXISTS: DDL auto-committed)
-- PostgreSQL: SELECT to_regclass('audit_tmp'); -> NULL      (rolled back cleanly)

-- ============================================
-- DEMO 2: case sensitivity of LIKE
-- ============================================
SELECT id FROM customers WHERE email LIKE 'asha%';
-- MySQL:      1   (case-insensitive collation)
-- PostgreSQL: no rows; use ILIKE 'asha%' -> 1

-- ============================================
-- DEMO 3: integer division
-- ============================================
SELECT 7 / 2 AS div_result;
-- MySQL:      3.5000     (use 7 DIV 2 for 3)
-- PostgreSQL: 3          (use 7 / 2.0 for 3.5000000000000000)

-- ============================================
-- DEMO 4: RETURNING and DISTINCT ON
-- ============================================
-- PostgreSQL:
INSERT INTO customers (email, city) VALUES ('new@example.com', 'Goa') RETURNING id;   -- 3
SELECT DISTINCT ON (city) city, email FROM customers ORDER BY city;
-- city  | email
-- Delhi | ravi@example.com
-- Goa   | new@example.com
-- Pune  | Asha@Example.com

-- MySQL: both are syntax errors (ERROR 1064 near 'RETURNING id' / near 'ON (city)').
INSERT INTO customers (email, city) VALUES ('new@example.com', 'Goa');
SELECT LAST_INSERT_ID() AS new_id;   -- 3

-- ============================================
-- DEMO 5: identifier quoting
-- ============================================
SELECT `email` FROM customers WHERE city = 'Pune';   -- MySQL OK; PostgreSQL: syntax error at backtick
SELECT "email" FROM customers WHERE city = 'Pune';
-- PostgreSQL: Asha@Example.com
-- MySQL:      returns the literal string 'email' (not the column!) unless sql_mode has ANSI_QUOTES

-- Verified: MySQL 9.1.0 (real server) and PostgreSQL via PGlite. Outputs above are the observed ones.
```

The demos expose the root causes: PostgreSQL's catalog changes are transactional and its parser follows the SQL standard more strictly, while MySQL favours convenience (implicit commits, case-insensitive collations, decimal division). Storage design (clustered PK vs heap + VACUUM) drives most performance and ops differences.
हिंदी: MySQL = सुविधा और speed, PostgreSQL = standard SQL, transactional DDL और ज़्यादा features।

## [Q239. Find Duplicate Rows — Multiple Approaches](../../sql-practice/12-interview-classics/239-find-duplicates.md)

**Q.**

Find all duplicate emails in a users table. Then: find and DELETE duplicates keeping only the row with the lowest id. Show 3 approaches.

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

INSERT INTO users (name, email) VALUES
  ('Alice',  'alice@example.com'),
  ('Alice2', 'alice@example.com'),  -- duplicate email!
  ('Alice3', 'alice@example.com'),  -- third duplicate!
  ('Bob',    'bob@example.com'),
  ('Carol',  'carol@example.com'),
  ('Carol2', 'carol@example.com');  -- duplicate!

-- ============================================
-- STEP 1: FIND DUPLICATES
-- ============================================

-- Which emails are duplicated?
SELECT email, COUNT(*) AS occurrences
FROM users
GROUP BY email
HAVING COUNT(*) > 1
ORDER BY occurrences DESC;

-- Output:
-- email             | occurrences
-- alice@example.com | 3
-- carol@example.com | 2

-- Get ALL rows that have a duplicate email:
SELECT *
FROM users
WHERE email IN (
  SELECT email FROM users GROUP BY email HAVING COUNT(*) > 1
)
ORDER BY email, id;

-- Output:
-- id | name   | email
--  1 | Alice  | alice@example.com
--  2 | Alice2 | alice@example.com
--  3 | Alice3 | alice@example.com
--  5 | Carol  | carol@example.com
--  6 | Carol2 | carol@example.com

-- ============================================
-- STEP 2: FIND DUPLICATES — WHICH ID TO KEEP
-- ============================================

-- Show min(id) to keep per duplicate group:
SELECT email, MIN(id) AS keep_id, COUNT(*) AS count
FROM users
GROUP BY email
HAVING COUNT(*) > 1;

-- Output:
-- email             | keep_id | count
-- alice@example.com | 1       | 3      ← keep id=1, delete 2 and 3
-- carol@example.com | 5       | 2      ← keep id=5, delete 6

-- ============================================
-- APPROACH 1: DELETE WITH SUBQUERY (MySQL-safe)
-- ============================================

-- MySQL can't: DELETE FROM t WHERE id NOT IN (SELECT ... FROM t)
-- Must wrap in another subquery to avoid "can't specify target table" error:

DELETE FROM users
WHERE id NOT IN (
  SELECT id FROM (                       -- ← double subquery (MySQL workaround!)
    SELECT MIN(id) AS id
    FROM users
    GROUP BY email
  ) keep_ids
);

-- What this does:
-- Inner query: SELECT MIN(id) FROM users GROUP BY email → {1, 4, 5} (one id per email to keep)
-- Middle wrapper: makes it a derived table (MySQL needs this)
-- Outer DELETE: delete any user whose id is NOT in the keep list
-- After: only ids 1, 4, 5 remain

-- PostgreSQL version (simpler — no double-subquery needed):
DELETE FROM users
WHERE id NOT IN (
  SELECT MIN(id) FROM users GROUP BY email
);

-- ============================================
-- APPROACH 2: DELETE WITH SELF-JOIN (works everywhere)
-- ============================================

-- Keep the row with MIN(id) per email, delete rows with higher id:
DELETE u1
FROM users u1
JOIN users u2
  ON u1.email = u2.email      -- same email
  AND u1.id > u2.id;          -- u1 has higher id than u2 (so u1 is a duplicate)
-- MySQL DELETE with JOIN syntax
-- Deletes Alice2 (id=2 > id=1) and Alice3 (id=3 > id=1) etc.

-- PostgreSQL equivalent with USING:
DELETE FROM users u1
USING users u2
WHERE u1.email = u2.email
  AND u1.id > u2.id;

-- ============================================
-- APPROACH 3: ROW_NUMBER + CTE (most readable)
-- ============================================

-- PgSQL:
WITH duplicates AS (
  SELECT id,
    ROW_NUMBER() OVER (PARTITION BY email ORDER BY id ASC) AS rn
  FROM users
)
DELETE FROM users
WHERE id IN (
  SELECT id FROM duplicates WHERE rn > 1  -- rn=1 is the keeper (lowest id), delete rn>1
);

-- Output: Deletes ids 2, 3, 6 — keeps 1, 4, 5

-- MySQL (8.0+ with window functions):
WITH to_delete AS (
  SELECT id FROM (
    SELECT id,
      ROW_NUMBER() OVER (PARTITION BY email ORDER BY id) AS rn
    FROM users
  ) ranked
  WHERE rn > 1
)
DELETE FROM users WHERE id IN (SELECT id FROM to_delete);
-- MySQL: can't DELETE from a table referenced in CTE directly
-- The extra nesting makes it a derived table → MySQL allows it

-- ============================================
-- FIND DUPLICATE ROWS (ALL COLUMNS MUST MATCH)
-- ============================================

-- Exact duplicate rows where ALL columns (except id) are the same:
SELECT name, email, COUNT(*) AS cnt
FROM users
GROUP BY name, email
HAVING COUNT(*) > 1;

-- Or using window function to find exact duplicates:
SELECT *
FROM (
  SELECT *,
    COUNT(*) OVER (PARTITION BY name, email) AS dup_count
  FROM users
) x
WHERE dup_count > 1;

-- ============================================
-- PREVENT FUTURE DUPLICATES WITH UNIQUE CONSTRAINT
-- ============================================

-- After cleanup, add a unique constraint to prevent re-occurrence:
ALTER TABLE users ADD UNIQUE INDEX idx_unique_email (email);

-- PgSQL:
ALTER TABLE users ADD CONSTRAINT users_email_unique UNIQUE (email);

-- Now: INSERT of duplicate email → ERROR: Duplicate entry / unique constraint violation
-- Or use UPSERT to handle gracefully:
-- MySQL:
INSERT INTO users (name, email) VALUES ('Bob2', 'bob@example.com')
ON DUPLICATE KEY UPDATE name = VALUES(name);

-- PgSQL:
INSERT INTO users (name, email) VALUES ('Bob2', 'bob@example.com')
ON CONFLICT (email) DO UPDATE SET name = EXCLUDED.name;

-- ============================================
-- FIND DUPLICATES ACROSS MULTIPLE COLUMNS
-- ============================================

-- Employees with same name AND department (but different id):
SELECT name, dept, COUNT(*) AS cnt
FROM employees
GROUP BY name, dept
HAVING COUNT(*) > 1;

-- Get all rows including duplicates:
SELECT e1.*
FROM employees e1
JOIN (
  SELECT name, dept FROM employees GROUP BY name, dept HAVING COUNT(*) > 1
) dups ON e1.name = dups.name AND e1.dept = dups.dept
ORDER BY e1.name, e1.dept, e1.id;
```

`GROUP BY + HAVING COUNT(*) > 1` identifies which values have duplicates by collapsing rows and counting. `MIN(id) GROUP BY email` finds the one row to keep per group. The self-join approach `u1.id > u2.id` works by deleting any row where another row with the same email has a lower id — the MIN-id row will never be deleted.
हिंदी: GROUP BY + HAVING = duplicates find करो। MIN(id) = keeper। Self-join u1.id > u2.id = higher id wale rows delete करो।

## [Q240. Consecutive Dates — Find Gaps and Streaks](../../sql-practice/12-interview-classics/240-consecutive-dates.md)

**Q.**

Given a table of user login dates, find: (1) users with a 7+ day login streak, (2) all gaps where a user missed at least one day, (3) the longest streak per user.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE user_logins (
  user_id    INT,
  login_date DATE,
  PRIMARY KEY (user_id, login_date)  -- unique per user per day
);

INSERT INTO user_logins VALUES
  -- User 1: streak Jan 1-3, gap, streak Jan 5-11 (7 days!)
  (1, '2024-01-01'), (1, '2024-01-02'), (1, '2024-01-03'),
  (1, '2024-01-05'), (1, '2024-01-06'), (1, '2024-01-07'),
  (1, '2024-01-08'), (1, '2024-01-09'), (1, '2024-01-10'),
  (1, '2024-01-11'),
  -- User 2: only 4-day streak
  (2, '2024-01-01'), (2, '2024-01-02'), (2, '2024-01-03'), (2, '2024-01-04'),
  -- User 3: many small streaks
  (3, '2024-01-01'), (3, '2024-01-03'), (3, '2024-01-05'), (3, '2024-01-07');

-- ============================================
-- PART 1: FIND ALL STREAKS (Gap and Island)
-- ============================================

-- The trick: for consecutive dates, (date - ROW_NUMBER) = constant
-- Because each date increases by 1 AND each row_number increases by 1 → difference constant

WITH streaks AS (
  SELECT
    user_id,
    login_date,
    -- MySQL: DATE_SUB(login_date, INTERVAL ROW_NUMBER() OVER (...) DAY)
    login_date - (ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date) || ' days')::interval AS grp
    -- PgSQL: subtract interval to get grp date
  FROM user_logins
)
SELECT
  user_id,
  MIN(login_date) AS streak_start,
  MAX(login_date) AS streak_end,
  COUNT(*) AS streak_length,
  (MAX(login_date) - MIN(login_date) + 1) AS days_span
FROM streaks
GROUP BY user_id, grp
ORDER BY user_id, streak_start;

-- Output:
-- user_id | streak_start | streak_end  | streak_length
-- 1       | 2024-01-01   | 2024-01-03  | 3
-- 1       | 2024-01-05   | 2024-01-11  | 7   ← 7-day streak!
-- 2       | 2024-01-01   | 2024-01-04  | 4
-- 3       | 2024-01-01   | 2024-01-01  | 1
-- 3       | 2024-01-03   | 2024-01-03  | 1
-- (each isolated day = streak of 1)

-- MySQL version:
WITH streaks AS (
  SELECT
    user_id,
    login_date,
    DATE_SUB(login_date, INTERVAL ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date) DAY) AS grp
  FROM user_logins
)
SELECT
  user_id,
  MIN(login_date) AS streak_start,
  MAX(login_date) AS streak_end,
  COUNT(*) AS streak_length
FROM streaks
GROUP BY user_id, grp
ORDER BY user_id, streak_start;

-- ============================================
-- PART 2: USERS WITH A 7+ DAY STREAK
-- ============================================

WITH streaks AS (
  SELECT
    user_id,
    DATE_SUB(login_date, INTERVAL ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date) DAY) AS grp
  FROM user_logins
),
streak_lengths AS (
  SELECT user_id, MIN(login_date) AS start, MAX(login_date) AS end, COUNT(*) AS len
  FROM streaks GROUP BY user_id, grp
)
SELECT DISTINCT user_id, start AS streak_start, end AS streak_end, len AS streak_days
FROM streak_lengths
WHERE len >= 7
ORDER BY user_id, streak_start;

-- Output:
-- user_id | streak_start | streak_end  | streak_days
-- 1       | 2024-01-05   | 2024-01-11  | 7

-- ============================================
-- PART 3: LONGEST STREAK PER USER
-- ============================================

WITH streaks AS (
  SELECT
    user_id,
    DATE_SUB(login_date, INTERVAL ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date) DAY) AS grp
  FROM user_logins
),
streak_lengths AS (
  SELECT user_id, COUNT(*) AS len, MIN(login_date) AS start, MAX(login_date) AS end
  FROM streaks GROUP BY user_id, grp
),
max_streaks AS (
  SELECT user_id, MAX(len) AS max_streak
  FROM streak_lengths GROUP BY user_id
)
SELECT sl.user_id, sl.len AS longest_streak, sl.start, sl.end
FROM streak_lengths sl
JOIN max_streaks ms ON sl.user_id = ms.user_id AND sl.len = ms.max_streak
ORDER BY sl.user_id;

-- Output:
-- user_id | longest_streak | start       | end
-- 1       | 7              | 2024-01-05  | 2024-01-11
-- 2       | 4              | 2024-01-01  | 2024-01-04
-- 3       | 1              | 2024-01-01  | 2024-01-01   (any of the isolated days)

-- ============================================
-- PART 4: FIND ALL GAPS (missed days)
-- ============================================

-- A gap exists when the difference between consecutive logins > 1 day:
WITH consecutive AS (
  SELECT
    user_id,
    login_date,
    LAG(login_date) OVER (PARTITION BY user_id ORDER BY login_date) AS prev_login,
    -- MySQL: DATEDIFF(login_date, LAG(login_date) OVER (...)) AS gap_days
    (login_date - LAG(login_date) OVER (PARTITION BY user_id ORDER BY login_date)) AS gap_days
    -- PgSQL: interval subtraction (result is integer for DATE type in PgSQL)
  FROM user_logins
)
SELECT
  user_id,
  prev_login AS last_login,
  login_date AS returned_on,
  gap_days - 1 AS days_missed  -- gap_days - 1 = actual days skipped
FROM consecutive
WHERE gap_days > 1
ORDER BY user_id, returned_on;

-- Output:
-- user_id | last_login  | returned_on | days_missed
-- 1       | 2024-01-03  | 2024-01-05  | 1    ← missed Jan 4
-- 3       | 2024-01-01  | 2024-01-03  | 1    ← missed Jan 2
-- 3       | 2024-01-03  | 2024-01-05  | 1    ← missed Jan 4
-- 3       | 2024-01-05  | 2024-01-07  | 1    ← missed Jan 6

-- MySQL version (DATEDIFF instead of interval subtraction):
WITH consecutive AS (
  SELECT
    user_id,
    login_date,
    LAG(login_date) OVER (PARTITION BY user_id ORDER BY login_date) AS prev_login,
    DATEDIFF(login_date, LAG(login_date) OVER (PARTITION BY user_id ORDER BY login_date)) AS gap_days
  FROM user_logins
)
SELECT user_id, prev_login, login_date AS returned_on, gap_days - 1 AS days_missed
FROM consecutive WHERE gap_days > 1;

-- ============================================
-- BONUS: USERS ACTIVE EVERY DAY IN A DATE RANGE
-- ============================================

-- Users who logged in every single day in January 2024:
SELECT user_id
FROM user_logins
WHERE login_date BETWEEN '2024-01-01' AND '2024-01-31'
GROUP BY user_id
HAVING COUNT(DISTINCT login_date) = 31;  -- 31 = days in January
-- Must have exactly 31 distinct login dates (one per day)

-- More flexible (use DATEDIFF to compute the range):
HAVING COUNT(DISTINCT login_date) = DATEDIFF('2024-01-31', '2024-01-01') + 1;
-- PgSQL: HAVING COUNT(DISTINCT login_date) = ('2024-01-31'::date - '2024-01-01'::date + 1)

-- ============================================
-- BONUS: RUNNING STREAK AS OF TODAY
-- ============================================

-- Current streak = days from today backward where there's no gap:
WITH recent AS (
  SELECT user_id, login_date,
    ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date DESC) AS rn,
    -- Date should be today - (rn - 1) for a continuous streak:
    CURRENT_DATE - (ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date DESC) - 1) AS expected_date
  FROM user_logins
  WHERE login_date <= CURRENT_DATE
)
SELECT user_id, COUNT(*) AS current_streak
FROM recent
WHERE login_date = expected_date  -- only count rows in the unbroken streak from today
GROUP BY user_id
ORDER BY current_streak DESC;
-- Streak breaks as soon as login_date != expected_date (gap detected)
```

The gap-and-island trick exploits the fact that consecutive calendar dates increase by exactly 1 per row. When you subtract an incrementing row number from consecutive dates, the result stays constant — the same constant = the same streak (island). The moment a gap appears, the date jumps by more than 1 while row_number jumps by exactly 1, so the constant changes and a new island begins.
हिंदी: Consecutive dates में date और row_number दोनों 1 से बढ़ते हैं → difference constant। Gap = date 2 बढ़ी, row_number 1 बढ़ा → constant change = new island।

## [Q241. What Is Sharding and When to Use It?](../../sql-practice/12-interview-classics/241-what-is-sharding-and-when-to-use-it.md)

**Q.**

What is sharding, how are rows routed to shards, what breaks when you add a shard, and when should you NOT shard? Demonstrate routing and single-node hash partitioning.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE users (user_id INT PRIMARY KEY, email VARCHAR(100));
INSERT INTO users VALUES
  (1,'a@x.com'),(2,'b@x.com'),(3,'c@x.com'),(4,'d@x.com'),(5,'e@x.com'),
  (6,'f@x.com'),(7,'g@x.com'),(8,'h@x.com'),(9,'i@x.com'),(10,'j@x.com');

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: modulo routing - the application (or proxy like Vitess/Citus) computes the shard
SELECT user_id, user_id % 4 AS shard_id,
       CONCAT('orders_db_', user_id % 4) AS target_db      -- PostgreSQL: 'orders_db_' || (user_id % 4)
FROM users ORDER BY user_id;

-- Result (same on MySQL 9.1 and PostgreSQL):
-- user_id | shard_id | target_db
-- 1       | 1        | orders_db_1
-- 2       | 2        | orders_db_2
-- 3       | 3        | orders_db_3
-- 4       | 0        | orders_db_0
-- 5       | 1        | orders_db_1
-- 6       | 2        | orders_db_2
-- 7       | 3        | orders_db_3
-- 8       | 0        | orders_db_0
-- 9       | 1        | orders_db_1
-- 10      | 2        | orders_db_2

-- Step 2: why naive modulo hurts - changing 4 shards to 5 relocates most rows
SELECT COUNT(*) AS users_that_must_move FROM users WHERE user_id % 4 <> user_id % 5;
-- Result: 7 (of 10 rows must move). Use consistent hashing / a lookup (directory) table / many
-- virtual shards (e.g. 1024 logical shards mapped to a few servers) to avoid this.

-- Step 3: single-node HASH partitioning (NOT sharding: one server, but same idea + pruning)
-- MySQL:
CREATE TABLE orders (
  order_id BIGINT NOT NULL,
  user_id  INT NOT NULL,
  amount   DECIMAL(10,2),
  PRIMARY KEY (order_id, user_id)          -- partition key must be part of every unique key
) PARTITION BY HASH (user_id) PARTITIONS 4;

INSERT INTO orders VALUES (1,1,10),(2,2,20),(3,3,30),(4,4,40),(5,5,50),(6,6,60),(7,8,80),(8,8,90);

SELECT PARTITION_NAME, TABLE_ROWS FROM information_schema.PARTITIONS
WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'orders' ORDER BY PARTITION_ORDINAL_POSITION;
-- p0 | 3     (user 4, 8, 8)
-- p1 | 2     (user 1, 5)
-- p2 | 2     (user 2, 6)
-- p3 | 1     (user 3)
-- (TABLE_ROWS is an InnoDB estimate; it was exact on this tiny table)

EXPLAIN SELECT * FROM orders WHERE user_id = 8;
-- partitions: p0  <- partition pruning: only 1 of 4 partitions is read

-- PostgreSQL equivalent (declarative hash partitioning):
-- CREATE TABLE orders (order_id BIGINT NOT NULL, user_id INT NOT NULL, amount NUMERIC(10,2),
--                      PRIMARY KEY (order_id, user_id)) PARTITION BY HASH (user_id);
-- CREATE TABLE orders_p0 PARTITION OF orders FOR VALUES WITH (MODULUS 4, REMAINDER 0);  -- repeat p1..p3
-- SELECT tableoid::regclass AS partition_name, COUNT(*) FROM orders GROUP BY tableoid;
-- Observed on PGlite: orders_p0=1, orders_p1=4, orders_p2=1, orders_p3=2
--   (PostgreSQL uses its own hash function, not user_id % 4, so distribution differs from MySQL)
-- EXPLAIN (COSTS OFF) ... WHERE user_id = 8 -> "Seq Scan on orders_p1 orders" (only one partition touched)

-- NOT RUN (needs several servers): real cross-server sharding, Vitess/Citus/ProxySQL setup,
-- cross-shard joins/transactions (2PC), online resharding.
```

A deterministic function of the shard key picks the target, so each query touching one key hits one shard and writes scale out linearly. Cross-shard joins, unique constraints, transactions and resharding become hard, which is the price paid.
हिंदी: Shard key से तय होता है कि row किस server पर जाएगी; cross-shard join और resharding महँगे हैं।

## [Q242. How Does SELECT FOR UPDATE Work?](../../sql-practice/12-interview-classics/242-how-does-select-for-update-work.md)

**Q.**

How does SELECT ... FOR UPDATE work? Show a safe money transfer, what a second session sees (block, NOWAIT, SKIP LOCKED), and the job-queue pattern.

**A.**

```sql
-- ============================================
-- SETUP (MySQL; PostgreSQL: SERIAL instead of AUTO_INCREMENT, NUMERIC instead of DECIMAL)
-- ============================================

CREATE TABLE accounts (id INT PRIMARY KEY, owner VARCHAR(50), balance DECIMAL(10,2));
INSERT INTO accounts VALUES (1,'Asha',1000.00),(2,'Ravi',500.00);

CREATE TABLE jobs (id INT PRIMARY KEY AUTO_INCREMENT, payload VARCHAR(50), status VARCHAR(20));
INSERT INTO jobs (payload,status) VALUES ('send-email-1','queued'),('send-email-2','queued'),('send-email-3','queued');

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: SESSION A - lock the row, then read-modify-write safely
START TRANSACTION;                                    -- PostgreSQL: BEGIN;
SELECT id, balance FROM accounts WHERE id = 1 FOR UPDATE;   -- row 1 locked until COMMIT
-- ... app checks balance >= 100 ...
UPDATE accounts SET balance = balance - 100 WHERE id = 1;
COMMIT;

-- Step 2: SESSION B, started while A still holds the lock on id=1 (observed on MySQL 9.1, two clients):
SET SESSION innodb_lock_wait_timeout = 2;
START TRANSACTION;
SELECT id, balance FROM accounts WHERE id = 2 FOR UPDATE;               -- other row: instant
-- id | balance
-- 2  | 500.00

SELECT id, balance FROM accounts WHERE id = 1 FOR UPDATE NOWAIT;
-- ERROR 3572 (HY000): Statement aborted because lock(s) could not be acquired immediately and NOWAIT is set.

SELECT id, balance FROM accounts WHERE id = 1 FOR UPDATE SKIP LOCKED;   -- empty set, locked row skipped

SELECT id, balance FROM accounts WHERE id = 1 FOR UPDATE;               -- plain: waits...
-- ERROR 1205 (HY000): Lock wait timeout exceeded; try restarting transaction
-- (without the timeout it would just block until A commits, then return the NEW balance 900.00)
ROLLBACK;

-- Final state after A committed:  id=1 balance 900.00 | id=2 balance 500.00

-- Step 3: queue pattern - 2 workers never take the same job (observed, MySQL 9.1)
-- Worker 1:
START TRANSACTION;
SELECT id FROM jobs WHERE status = 'queued' ORDER BY id LIMIT 1 FOR UPDATE;   -- gets job 1
UPDATE jobs SET status = 'running' WHERE id = 1;
-- Worker 2 (while worker 1 is still open):
START TRANSACTION;
SELECT id, payload FROM jobs WHERE status = 'queued' ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED;
-- id | payload
-- 2  | send-email-2          <- skipped locked job 1, took job 2, no waiting

-- PostgreSQL atomic claim in one statement (RETURNING; run on PGlite, single connection, so
-- the concurrent behaviour itself was NOT verified there, only the syntax and result):
UPDATE jobs SET status = 'running'
WHERE id = (SELECT id FROM jobs WHERE status = 'queued' ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED)
RETURNING id, payload, status;
-- id | payload      | status
-- 1  | send-email-1 | running

-- PostgreSQL lock strengths: FOR UPDATE | FOR NO KEY UPDATE | FOR SHARE | FOR KEY SHARE
-- (FOR NO KEY UPDATE does not block FK checks from child inserts; use it when you don't change keys.)
```

The lock is held by the transaction, so any competing FOR UPDATE/UPDATE/DELETE on those rows queues behind it; after the first commits, the waiter re-reads the fresh value, which kills the lost-update race. SKIP LOCKED turns the table into a concurrent work queue.
हिंदी: Lock transaction के अंत तक रहता है, इसलिए दूसरा session पुराना balance पढ़कर overwrite नहीं कर सकता।

## [Q243. What Is a Materialized View?](../../sql-practice/12-interview-classics/243-what-is-a-materialized-view.md)

**Q.**

What is a materialized view, how does it differ from a normal view, and how do you refresh it? MySQL has no CREATE MATERIALIZED VIEW - show the emulation.

**A.**

```sql
-- ============================================
-- SETUP (PostgreSQL; MySQL uses DECIMAL instead of NUMERIC)
-- ============================================

CREATE TABLE orders (id INT PRIMARY KEY, product_id INT, amount NUMERIC(10,2), order_date DATE);
INSERT INTO orders VALUES
  (1,10,100,'2024-03-01'),(2,10,150,'2024-03-01'),(3,20,80,'2024-03-02'),
  (4,10,50,'2024-03-02'),(5,20,120,'2024-03-02');

-- ============================================
-- SOLUTION — PostgreSQL (ran on PGlite)
-- ============================================

-- Step 1: create and populate (runs the query once)
CREATE MATERIALIZED VIEW mv_daily_sales AS
SELECT order_date, COUNT(*) AS order_count, SUM(amount) AS revenue
FROM orders GROUP BY order_date;

-- Step 2: unique index = required for REFRESH ... CONCURRENTLY, also speeds lookups
CREATE UNIQUE INDEX idx_mv_daily_sales_date ON mv_daily_sales (order_date);

SELECT * FROM mv_daily_sales ORDER BY order_date;
-- order_date | order_count | revenue
-- 2024-03-01 | 2           | 250.00
-- 2024-03-02 | 3           | 250.00

-- Step 3: base table changes - the view is now STALE
INSERT INTO orders VALUES (6,20,300,'2024-03-02'),(7,10,40,'2024-03-03');
SELECT * FROM mv_daily_sales ORDER BY order_date;
-- (unchanged) 03-01: 2/250.00 | 03-02: 3/250.00 -> still old data, 03-03 missing

-- Step 4: refresh (locks readers while rebuilding)
REFRESH MATERIALIZED VIEW mv_daily_sales;
SELECT * FROM mv_daily_sales ORDER BY order_date;
-- 2024-03-01 | 2 | 250.00
-- 2024-03-02 | 4 | 550.00
-- 2024-03-03 | 1 |  40.00

-- Step 5: refresh without blocking readers (needs the unique index)
INSERT INTO orders VALUES (8,10,60,'2024-03-03');
REFRESH MATERIALIZED VIEW CONCURRENTLY mv_daily_sales;
-- 2024-03-03 | 2 | 100.00

-- WITH NO DATA creates it empty; selecting fails until the first refresh:
CREATE MATERIALIZED VIEW mv_empty AS SELECT * FROM orders WHERE amount > 1000 WITH NO DATA;
SELECT * FROM mv_empty;
-- ERROR: materialized view "mv_empty" has not been populated

-- ============================================
-- SOLUTION — MySQL emulation (ran on MySQL 9.1.0)
-- ============================================

CREATE TABLE mv_daily_sales (
  order_date   DATE PRIMARY KEY,
  order_count  INT NOT NULL,
  revenue      DECIMAL(12,2) NOT NULL,
  refreshed_at DATETIME NOT NULL
);

INSERT INTO mv_daily_sales
SELECT order_date, COUNT(*), SUM(amount), NOW() FROM orders GROUP BY order_date;

-- After the same extra inserts, the table is stale: 03-02 still shows 3 / 250.00, 03-03 missing.

DELIMITER //
CREATE PROCEDURE refresh_mv_daily_sales()
BEGIN
  INSERT INTO mv_daily_sales (order_date, order_count, revenue, refreshed_at)
  SELECT order_date, COUNT(*), SUM(amount), NOW() FROM orders GROUP BY order_date
  ON DUPLICATE KEY UPDATE order_count = VALUES(order_count), revenue = VALUES(revenue),
                          refreshed_at = VALUES(refreshed_at);   -- upsert = readers never see an empty table
END//
DELIMITER ;

CALL refresh_mv_daily_sales();
-- order_date | order_count | revenue
-- 2024-03-01 | 2           | 250.00
-- 2024-03-02 | 4           | 550.00
-- 2024-03-03 | 1           | 40.00

-- Schedule it (event scheduler must be ON: SET GLOBAL event_scheduler = ON; creation succeeded, firing not tested):
CREATE EVENT ev_refresh_mv_daily_sales ON SCHEDULE EVERY 15 MINUTE DO CALL refresh_mv_daily_sales();

-- CREATE MATERIALIZED VIEW in MySQL -> ERROR 1064 syntax error (confirmed).
```

The aggregate is computed once and stored like a table, so reads are an index lookup instead of a scan of millions of rows. The cost is staleness and refresh work: a full REFRESH recomputes everything, CONCURRENTLY diffs against the old copy so readers keep working.
हिंदी: Result एक बार compute होकर table की तरह store होता है; refresh तक data stale रहता है।

## [Q244. JSON vs Relational — When to Choose](../../sql-practice/12-interview-classics/244-json-vs-relational-when-to-choose.md)

**Q.**

When should you store data in a JSON column versus normal relational columns? Show querying, indexing and updating JSON on both databases, and what you lose.

**A.**

```sql
-- ============================================
-- SETUP — MySQL 8.0+ (PostgreSQL: SERIAL, NUMERIC, JSONB; see Alternative)
-- ============================================

CREATE TABLE products (
  id    INT PRIMARY KEY AUTO_INCREMENT,
  name  VARCHAR(100) NOT NULL,          -- core, always present, relational
  price DECIMAL(10,2) NOT NULL,
  attrs JSON                            -- flexible, differs per product type
);

INSERT INTO products (name, price, attrs) VALUES
  ('Phone X',    29999, '{"brand":"Acme","ram_gb":8,"colors":["black","blue"]}'),
  ('Laptop Pro', 79999, '{"brand":"Zen","ram_gb":16,"gpu":"RTX","colors":["silver"]}'),
  ('T-Shirt',      499, '{"size":"M","fabric":"cotton","colors":["red","blue"]}');

-- ============================================
-- SOLUTION (MySQL)
-- ============================================

-- Step 1: extract values (->> returns unquoted text; missing key = NULL)
SELECT name, attrs->>'$.brand' AS brand, attrs->>'$.ram_gb' AS ram FROM products ORDER BY id;
-- name       | brand | ram
-- Phone X    | Acme  | 8
-- Laptop Pro | Zen   | 16
-- T-Shirt    | NULL  | NULL

-- Step 2: filter
SELECT name FROM products WHERE JSON_EXTRACT(attrs, '$.ram_gb') >= 16;     -- Laptop Pro
SELECT name FROM products WHERE JSON_CONTAINS(attrs->'$.colors', '"blue"'); -- Phone X, T-Shirt

-- Step 3: JSON cannot be indexed directly -> index a generated column
ALTER TABLE products
  ADD COLUMN brand VARCHAR(50) GENERATED ALWAYS AS (attrs->>'$.brand') STORED,
  ADD INDEX idx_brand (brand);

EXPLAIN SELECT name FROM products WHERE brand = 'Zen';
-- type: ref | key: idx_brand | rows: 1

-- Step 4: partial update
UPDATE products SET attrs = JSON_SET(attrs, '$.ram_gb', 12) WHERE name = 'Phone X';
-- {"brand": "Acme", "colors": ["black", "blue"], "ram_gb": 12}   (MySQL normalises key order)

-- Step 5: validity is checked, shape is not
INSERT INTO products (name, price, attrs) VALUES ('Broken', 1, '{"brand":');
-- ERROR 3140 (22032): Invalid JSON text: "Invalid value." at position 9 in value for column 'products.attrs'.

-- ============================================
-- SOLUTION (PostgreSQL jsonb) — ran on PGlite
-- ============================================
-- CREATE TABLE products (id SERIAL PRIMARY KEY, name VARCHAR(100) NOT NULL,
--                        price NUMERIC(10,2) NOT NULL, attrs JSONB);   -- same 3 INSERT rows

SELECT name, attrs->>'brand' AS brand, attrs->>'ram_gb' AS ram FROM products ORDER BY id;   -- same result as MySQL
SELECT name FROM products WHERE (attrs->>'ram_gb')::int >= 16;     -- Laptop Pro (cast needed: ->> is text)
SELECT name FROM products WHERE attrs->'colors' ? 'blue';          -- Phone X, T-Shirt
SELECT name FROM products WHERE attrs @> '{"brand":"Zen"}';        -- Laptop Pro (containment)

CREATE INDEX idx_products_attrs ON products USING GIN (attrs);          -- indexes ALL keys/values
CREATE INDEX idx_products_brand ON products ((attrs->>'brand'));        -- expression index for one key

-- Plans (enable_seqscan=off, tiny table, to show index eligibility):
-- @> query:        Bitmap Heap Scan -> Bitmap Index Scan on idx_products_attrs
-- ->> = 'Zen':     Index Scan using idx_products_brand

UPDATE products SET attrs = jsonb_set(attrs, '{ram_gb}', '12') WHERE name = 'Phone X';
-- {"brand":"Acme","colors":["black","blue"],"ram_gb":12}

INSERT INTO products (name, price, attrs) VALUES ('Broken', 1, '{"brand":');
-- ERROR: invalid input syntax for type json
```

Relational columns give types, constraints, foreign keys, statistics and cheap joins; JSON gives schema flexibility with path functions and (generated-column or GIN) indexes. Index only the JSON keys you filter on, otherwise every query is a full scan that parses documents.
हिंदी: Columns = constraints, joins, indexes आसान; JSON = flexible schema, पर filter के लिए index खुद बनाना पड़ता है।

## [Q245. How Would You Migrate 100M Rows With Zero Downtime?](../../sql-practice/12-interview-classics/245-migrate-100m-rows-with-zero-downtime.md)

**Q.**

You must add and backfill a new column (and later a unique constraint) on a 100M-row users table without downtime. Describe the expand / backfill / contract strategy and show it working on a small table.

**A.**

```sql
-- ============================================
-- SETUP (MySQL 8; 1,000 rows stand in for 100M)
-- ============================================

SET SESSION cte_max_recursion_depth = 5000;
CREATE TABLE users (
  id    BIGINT PRIMARY KEY AUTO_INCREMENT,
  email VARCHAR(100) NOT NULL
);
INSERT INTO users (email)
WITH RECURSIVE n AS (SELECT 1 i UNION ALL SELECT i+1 FROM n WHERE i < 1000)
SELECT CONCAT('User', i, '@Example.COM') FROM n;

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1 EXPAND: add a nullable column (metadata-only / instant, no table rewrite)
ALTER TABLE users ADD COLUMN email_normalized VARCHAR(100) NULL, ALGORITHM=INSTANT;

-- Step 2 DUAL-WRITE: new/updated rows are populated automatically (or do this in app code)
DELIMITER //
CREATE TRIGGER trg_users_bi BEFORE INSERT ON users FOR EACH ROW SET NEW.email_normalized = LOWER(NEW.email)//
CREATE TRIGGER trg_users_bu BEFORE UPDATE ON users FOR EACH ROW SET NEW.email_normalized = LOWER(NEW.email)//
DELIMITER ;

INSERT INTO users (email) VALUES ('NewSignup@Example.COM');   -- id 1001, filled by the trigger

-- Step 3 BACKFILL: keyset batches by primary-key range, each its own short transaction.
-- In production: 5,000-10,000 rows per batch, sleep between batches, watch replica lag.
UPDATE users SET email_normalized = LOWER(email) WHERE id >    0 AND id <=  400 AND email_normalized IS NULL;
SELECT ROW_COUNT() AS rows_updated;   -- 400
UPDATE users SET email_normalized = LOWER(email) WHERE id >  400 AND id <=  800 AND email_normalized IS NULL;
SELECT ROW_COUNT() AS rows_updated;   -- 400
UPDATE users SET email_normalized = LOWER(email) WHERE id >  800 AND id <= 1200 AND email_normalized IS NULL;
SELECT ROW_COUNT() AS rows_updated;   -- 200 (row 1001 already filled by trigger)

-- Step 4 VERIFY before enforcing anything
SELECT COUNT(*) AS total_rows, SUM(email_normalized IS NULL) AS still_null FROM users;
-- total_rows | still_null
-- 1001       | 0
SELECT COUNT(*) AS mismatches FROM users WHERE email_normalized <> LOWER(email);
-- mismatches
-- 0

-- Step 5 CONTRACT: enforce, index, remove temporary machinery
ALTER TABLE users MODIFY email_normalized VARCHAR(100) NOT NULL;   -- online DDL, may rebuild: use gh-ost/pt-osc at 100M
ALTER TABLE users ADD UNIQUE INDEX uq_users_email_norm (email_normalized);
DROP TRIGGER trg_users_bi;
DROP TRIGGER trg_users_bu;

SELECT id, email, email_normalized FROM users WHERE id IN (1, 1001);
-- id  | email             | email_normalized
-- 1   | User1@Example.COM | user1@example.com
-- (id 1001 returns NewSignup@Example.COM / newsignup@example.com on PostgreSQL's run; same logic)

-- ============================================
-- PostgreSQL version (ran on PGlite) - differences only
-- ============================================
ALTER TABLE users ADD COLUMN email_normalized VARCHAR(100);        -- nullable, no default = instant
CREATE FUNCTION fn_users_normalize() RETURNS trigger AS $$
BEGIN NEW.email_normalized := LOWER(NEW.email); RETURN NEW; END; $$ LANGUAGE plpgsql;
CREATE TRIGGER trg_users_normalize BEFORE INSERT OR UPDATE ON users
FOR EACH ROW EXECUTE FUNCTION fn_users_normalize();

-- batch with SKIP LOCKED so it never fights live traffic; reports rows updated
WITH batch AS (SELECT id FROM users WHERE id > 0 AND id <= 400 AND email_normalized IS NULL
               ORDER BY id FOR UPDATE SKIP LOCKED),
     upd AS (UPDATE users u SET email_normalized = LOWER(u.email) FROM batch WHERE u.id = batch.id RETURNING 1)
SELECT COUNT(*) AS rows_updated FROM upd;                          -- 400
SELECT COUNT(*) AS total_rows, COUNT(*) FILTER (WHERE email_normalized IS NULL) AS still_null FROM users;
-- 1001 | 600   (trigger already filled the new signup)
-- after the 2 remaining batches: 1001 | 0  and mismatches = 0

-- PostgreSQL non-blocking NOT NULL: validate a CHECK without a long lock, then promote it
ALTER TABLE users ADD CONSTRAINT chk_email_norm_nn CHECK (email_normalized IS NOT NULL) NOT VALID;
ALTER TABLE users VALIDATE CONSTRAINT chk_email_norm_nn;           -- scans without blocking writes
ALTER TABLE users ALTER COLUMN email_normalized SET NOT NULL;      -- fast: PG 12+ uses the validated CHECK
-- At 100M rows build the index with: CREATE UNIQUE INDEX CONCURRENTLY uq_users_email_norm ON users (email_normalized);
-- (CONCURRENTLY cannot run inside a transaction; the plain CREATE UNIQUE INDEX was what ran on PGlite.)

-- NOT RUN (cannot be reproduced here): gh-ost / pt-online-schema-change / pg_repack on 100M rows, replica lag
-- monitoring, CDC (Debezium) based table-to-table copy, and the final cut-over of reads/writes.
```

Each step is small, online and backward compatible, so the old app version keeps working at every point and any step can be rolled back. Batched keyset updates hold locks for milliseconds, keep undo/WAL and replica lag bounded, and the trigger guarantees no row is missed during the backfill.
हिंदी: हर step छोटा और reversible है; batches से lock कम रहता है और trigger से कोई row नहीं छूटती।
