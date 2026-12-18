# Transactions Acid Q&A

## Important scenario Q&A

**Q. A payment workflow reads the same balance twice and gets different results. How do you reason about isolation?**

**A.** Define the invariant first, compare the database's isolation semantics and choose an appropriate locking or atomic update strategy. Reproduce with two sessions.

## [Q121. Transaction Isolation Levels — All 4 with Real Examples](../../sql-practice/07-transactions-acid/121-isolation-levels.md)

**Q.**

Explain all 4 isolation levels with concrete examples of dirty reads, non-repeatable reads, and phantom reads. What are the defaults for MySQL and PostgreSQL? When do you change isolation levels in production?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE accounts (
  id      INT PRIMARY KEY,
  name    VARCHAR(50),
  balance DECIMAL(10,2)
);

INSERT INTO accounts VALUES (1, 'Alice', 1000.00), (2, 'Bob', 500.00);

-- ============================================
-- THE 3 READ ANOMALIES (What isolation levels prevent)
-- ============================================

/*
1. DIRTY READ
   → Reading uncommitted data from another transaction
   → "Dirty" because the other transaction might ROLLBACK!

   Timeline:
   T1: UPDATE accounts SET balance = 9999 WHERE id = 1;  -- not committed yet
   T2: SELECT balance FROM accounts WHERE id = 1;        -- reads 9999! (dirty)
   T1: ROLLBACK;  -- 9999 was never real!
   T2 acted on data that never existed.

2. NON-REPEATABLE READ
   → Same query in same transaction returns different values (committed change by another tx)

   Timeline:
   T1: SELECT balance FROM accounts WHERE id = 1;  -- reads 1000
       ... (doing some logic) ...
   T2: UPDATE accounts SET balance = 500 WHERE id = 1; COMMIT;
   T1: SELECT balance FROM accounts WHERE id = 1;  -- reads 500! (changed)
   T1 sees different result for same query within same transaction.

3. PHANTOM READ
   → Same range query returns different ROWS (not different values — new rows appeared)

   Timeline:
   T1: SELECT COUNT(*) FROM accounts;  -- returns 2
       ... (doing some logic) ...
   T2: INSERT INTO accounts VALUES (3, 'Charlie', 200); COMMIT;
   T1: SELECT COUNT(*) FROM accounts;  -- returns 3! (new row appeared = "phantom")
   T1 sees a row that wasn't there at transaction start.
*/

-- ============================================
-- LEVEL 1: READ UNCOMMITTED (weakest)
-- ============================================

-- MySQL:
SET SESSION TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;
-- PgSQL: PostgreSQL doesn't actually allow dirty reads even in READ UNCOMMITTED
-- (it falls back to READ COMMITTED behavior — PgSQL doc explicitly says this)

/*
Prevents: nothing
Allows:   ✅ Dirty reads, non-repeatable reads, phantom reads

Use case:
  - Analytics approximations where absolute accuracy isn't critical
  - "What's the rough total revenue right now?" — close enough
  - Almost NEVER used in production

Example of dirty read:
  Session A: BEGIN; UPDATE accounts SET balance = 5000 WHERE id = 1;
  Session B: (READ UNCOMMITTED) SELECT balance FROM accounts WHERE id = 1;
  -- Session B sees 5000! (uncommitted)
  Session A: ROLLBACK;  -- 5000 never existed
*/

-- ============================================
-- LEVEL 2: READ COMMITTED
-- ============================================

-- MySQL:
SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED;
-- PgSQL default! No need to set.

/*
Prevents: ✅ Dirty reads (only reads committed data)
Allows:   Non-repeatable reads, phantom reads

Each statement sees a fresh snapshot of committed data.
Query in same transaction can return different values if another tx commits between queries.

Example of non-repeatable read:
  Session A: BEGIN;
    SELECT balance FROM accounts WHERE id = 1;  -- returns 1000
  Session B: UPDATE accounts SET balance = 800 WHERE id = 1; COMMIT;
  Session A:
    SELECT balance FROM accounts WHERE id = 1;  -- returns 800 now!
    -- Same transaction, same query, different result!
  Session A: COMMIT;

Use case:
  - Default for most OLTP applications (PgSQL default)
  - Acceptable when transactions are short (a few statements)
  - Reporting queries that are OK with seeing live committed data
*/

-- ============================================
-- LEVEL 3: REPEATABLE READ
-- ============================================

-- MySQL default!
SET SESSION TRANSACTION ISOLATION LEVEL REPEATABLE READ;
-- PgSQL:
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;

/*
Prevents: ✅ Dirty reads, ✅ non-repeatable reads
Allows:   Phantom reads (theoretically — MySQL InnoDB actually prevents these too!)

Once a transaction starts, it sees a CONSISTENT SNAPSHOT of the database.
All reads within the transaction see the data as it was at transaction start.

Example showing non-repeatable read IS PREVENTED:
  Session A: BEGIN;
    SELECT balance FROM accounts WHERE id = 1;  -- returns 1000
  Session B: UPDATE accounts SET balance = 800 WHERE id = 1; COMMIT;
  Session A:
    SELECT balance FROM accounts WHERE id = 1;  -- STILL returns 1000! (snapshot!)
  Session A: COMMIT;
  -- After Session A commits, future reads would see 800.

MySQL InnoDB REPEATABLE READ quirk:
  - Prevents phantom reads for CONSISTENT (non-locking) reads via MVCC snapshot
  - BUT: SELECT FOR UPDATE and locking reads CAN still see new rows (phantoms!)

PgSQL REPEATABLE READ:
  - Full snapshot isolation — phantoms prevented for all reads
  - Transaction gets snapshot at first statement
  - Serialization failure possible: "ERROR: could not serialize access"
  → Application must retry transaction on serialization failure

Use case:
  - Financial calculations where consistency across multiple reads matters
  - Report generation (all rows from same "point in time")
  - MySQL default for exactly this reason
*/

-- ============================================
-- LEVEL 4: SERIALIZABLE (strongest)
-- ============================================

SET SESSION TRANSACTION ISOLATION LEVEL SERIALIZABLE;

/*
Prevents: ✅ Dirty reads, ✅ non-repeatable reads, ✅ phantom reads
Guarantees: transactions execute as if they ran serially (one after another)

Most restrictive → lowest concurrency. Uses predicate locks (PgSQL) or
gap locks (MySQL InnoDB) to prevent even phantom reads.

PgSQL: Serializable Snapshot Isolation (SSI) — detects conflicts optimistically
  → may abort transactions with: ERROR 40001 (serialization failure)
  → Application MUST retry on 40001!

MySQL InnoDB: uses gap locks and next-key locks
  → More deadlocks possible
  → Less starvation (different mechanism than PgSQL's SSI)

Example preventing phantom read:
  Session A: (SERIALIZABLE)
    SELECT COUNT(*) FROM accounts;  -- returns 2
  Session B: INSERT INTO accounts VALUES (3, 'Charlie', 200); COMMIT;
  Session A:
    SELECT COUNT(*) FROM accounts;  -- STILL returns 2! (no phantom)
  Session A: COMMIT;

Use case:
  - Critical financial operations (double-spend prevention)
  - Inventory systems (prevent overselling)
  - Audit trail systems
  - Any "check-then-act" pattern requiring serializability
*/

-- ============================================
-- COMPARISON TABLE
-- ============================================

/*
Level             | Dirty | Non-rep | Phantom | MySQL  | PgSQL
──────────────────┼───────┼─────────┼─────────┼────────┼──────────
READ UNCOMMITTED  |  ✅   |   ✅    |   ✅    | Allows | Falls back to RC
READ COMMITTED    |  ❌   |   ✅    |   ✅    |        | DEFAULT
REPEATABLE READ   |  ❌   |   ❌    |  ❌*   | DEFAULT|
SERIALIZABLE      |  ❌   |   ❌    |   ❌    |        |

* MySQL InnoDB prevents phantoms for non-locking reads via MVCC.
  PgSQL: fully prevents phantoms in REPEATABLE READ.

✅ = anomaly CAN occur | ❌ = anomaly prevented
*/

-- ============================================
-- SETTING ISOLATION LEVEL — SCOPE
-- ============================================

-- MySQL: Per session (affects all transactions in this connection):
SET SESSION TRANSACTION ISOLATION LEVEL REPEATABLE READ;
-- or per next transaction only:
SET TRANSACTION ISOLATION LEVEL READ COMMITTED;  -- next transaction only

-- PgSQL: Per transaction:
BEGIN;
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;
-- ... queries ...
COMMIT;

-- PgSQL: Per session:
SET SESSION CHARACTERISTICS AS TRANSACTION ISOLATION LEVEL SERIALIZABLE;

-- PgSQL: Per database default:
ALTER DATABASE myapp SET default_transaction_isolation TO 'read committed';

-- ============================================
-- WHEN TO CHANGE ISOLATION LEVEL IN PRODUCTION
-- ============================================

/*
READ COMMITTED (weaker than default on MySQL):
  Use when: reporting queries on MySQL that don't need REPEATABLE READ
  Benefit: avoids long-held read snapshots (reduces undo log growth in MySQL)
  Code: SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED;
  Scenario: analytics dashboard queries that don't update data

REPEATABLE READ (PgSQL — stronger than default):
  Use when: report generation that reads multiple tables and needs consistency
  Code: BEGIN; SET TRANSACTION ISOLATION LEVEL REPEATABLE READ; ...

SERIALIZABLE:
  Use when: critical financial transactions (bank transfers, inventory updates)
  Must handle: serialization failures (error 40001 / ER_LOCK_DEADLOCK)
  Pattern:
*/

-- Node.js: retry on serialization failure:
/*
async function serializableTransfer(fromId, toId, amount, maxRetries = 3) {
  for (let attempt = 0; attempt < maxRetries; attempt++) {
    try {
      await db.transaction(async (trx) => {
        await trx.raw('SET TRANSACTION ISOLATION LEVEL SERIALIZABLE');
        const [from] = await trx('accounts').where('id', fromId).forUpdate();
        if (from.balance < amount) throw new Error('Insufficient funds');
        await trx('accounts').where('id', fromId).decrement('balance', amount);
        await trx('accounts').where('id', toId).increment('balance', amount);
      });
      return;
    } catch (err) {
      const isSerializationFailure =
        err.code === '40001' ||           // PgSQL serialization failure
        err.code === 'ER_LOCK_DEADLOCK';  // MySQL deadlock
      if (isSerializationFailure && attempt < maxRetries - 1) {
        await new Promise(r => setTimeout(r, Math.pow(2, attempt) * 50));
        continue;
      }
      throw err;
    }
  }
}
*/

-- ============================================
-- MVCC: HOW REPEATABLE READ WORKS INTERNALLY
-- ============================================

/*
PostgreSQL MVCC (Multi-Version Concurrency Control):
  - Each row has xmin (created by transaction ID) and xmax (deleted by transaction ID)
  - At transaction start: record the current transaction ID as the "snapshot horizon"
  - Only read rows where: xmin <= snapshot_id AND (xmax = 0 OR xmax > snapshot_id)
  - Reads see rows "before" transaction started — concurrent writes don't affect you
  - Write conflicts: detected by checking if your target row was modified after your snapshot
  - On conflict in SERIALIZABLE: abort with error 40001 → application retries

MySQL InnoDB MVCC:
  - Uses undo log: stores old versions of rows
  - Read view created at transaction start (REPEATABLE READ) or each statement (READ COMMITTED)
  - Consistent read follows row header to undo log to find the version visible to this view
*/
```

Each isolation level adds more "guardrails": READ COMMITTED sees only committed data (no dirty reads); REPEATABLE READ creates a snapshot at transaction start so the same query returns the same data; SERIALIZABLE ensures the entire execution is equivalent to some serial order. MVCC enables high concurrency — readers don't block writers and vice versa at all levels except SERIALIZABLE under heavy write conflict.
हिंदी: READ COMMITTED = dirty reads नहीं। REPEATABLE READ = snapshot at start, same query same result। SERIALIZABLE = serial execution guarantee। MVCC = readers writers को block नहीं करते।

## [Q122. READ UNCOMMITTED — Dirty Read Example](../../sql-practice/07-transactions-acid/122-read-uncommitted-dirty-read-example.md)

**Q.**

Demonstrate a dirty read with two sessions: Session B debits an account but has not committed (and later rolls back), while Session A at READ UNCOMMITTED reads the debited balance. What does PostgreSQL do with the same setting?

**A.**

```sql
-- Verified on MySQL 9.1.0 with TWO real client sessions (A and B started in parallel, timed with SLEEP).
-- PostgreSQL: only the syntax/semantics of the setting were checked on PGlite (single connection),
-- so the two-session PostgreSQL behaviour below is from documentation, NOT run.

-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE accounts (
  id      INT PRIMARY KEY,
  holder  VARCHAR(50),
  balance DECIMAL(10,2)
) ENGINE=InnoDB;

INSERT INTO accounts VALUES (1, 'Asha', 1000.00), (2, 'Ravi', 500.00);

-- ============================================
-- SOLUTION
-- ============================================

-- ---- Session B (writer) ----                    -- ---- Session A (reader) ----
-- t0: START TRANSACTION;
--     UPDATE accounts SET balance = balance - 900 WHERE id = 1;     -- NOT committed
--                                                  -- t1:
--                                                  SET SESSION TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;
--                                                  START TRANSACTION;
--                                                  SELECT balance FROM accounts WHERE id = 1;   -- DIRTY READ
-- t2: ROLLBACK;
--                                                  -- t3:
--                                                  SELECT balance FROM accounts WHERE id = 1;   -- back to normal
--                                                  COMMIT;

-- Exact scripts that were run (A sleeps 1s, reads, sleeps 2s, reads; B updates, sleeps 2s, rolls back):
SET SESSION TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;   -- must be set BEFORE START TRANSACTION
START TRANSACTION;
SELECT 'A reads (B uncommitted)' AS step, balance FROM accounts WHERE id = 1;

-- Check the current level:
SELECT @@transaction_isolation;      -- MySQL 8.0+ (older: @@tx_isolation)

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- A reads (B uncommitted) | 100.00      <- dirty: 1000 - 900, B had NOT committed
-- A reads (B rolled back) | 1000.00     <- the 100.00 never officially existed
-- Server default (real): @@transaction_isolation = REPEATABLE-READ
--
-- PostgreSQL (verified on PGlite): BEGIN ISOLATION LEVEL READ UNCOMMITTED; SHOW transaction_isolation;
-- -> read uncommitted     (accepted, but it behaves exactly like READ COMMITTED: dirty reads impossible)
```

InnoDB at READ UNCOMMITTED reads the latest row version in the page without checking whether its transaction has committed, so B's in-flight UPDATE is visible. PostgreSQL's MVCC always filters by commit status, so it maps READ UNCOMMITTED up to READ COMMITTED.
हिंदी: MySQL latest row version बिना commit check किए पढ़ता है; PostgreSQL MVCC में dirty read संभव ही नहीं, वहाँ यह level READ COMMITTED जैसा चलता है।

## [Q123. READ COMMITTED — Non-Repeatable Read](../../sql-practice/07-transactions-acid/123-read-committed-non-repeatable-read.md)

**Q.**

Show a non-repeatable read: within one transaction the same `SELECT` returns different values because another transaction committed in between. Compare READ COMMITTED with REPEATABLE READ and explain the default level of each database.

**A.**

```sql
-- Verified on MySQL 9.1.0 with two real parallel client sessions (SLEEP used for ordering).
-- PostgreSQL: statements/syntax checked on PGlite, but PGlite has ONE connection, so the two-session
-- result for PostgreSQL is documented behaviour and was NOT run.

-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE accounts (
  id      INT PRIMARY KEY,
  holder  VARCHAR(50),
  balance DECIMAL(10,2)
) ENGINE=InnoDB;

INSERT INTO accounts VALUES (1, 'Asha', 1000.00), (2, 'Ravi', 500.00);

-- ============================================
-- SOLUTION
-- ============================================

-- Timeline (A = reader, B = writer)
--   A: SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED;
--   A: START TRANSACTION;
--   A: SELECT balance FROM accounts WHERE id = 1;          -- read #1  -> 1000.00
--   B: START TRANSACTION;
--   B: UPDATE accounts SET balance = balance - 300 WHERE id = 1;
--   B: COMMIT;
--   A: SELECT balance FROM accounts WHERE id = 1;          -- read #2  -> different!
--   A: COMMIT;

-- Session A script (run in the first terminal; Session B runs its part ~1 sec later):
SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED;     -- PostgreSQL: BEGIN ISOLATION LEVEL READ COMMITTED;
START TRANSACTION;
SELECT 'A read 1' AS step, balance FROM accounts WHERE id = 1;
SELECT SLEEP(2);                                            -- window for B to commit
SELECT 'A read 2' AS step, balance FROM accounts WHERE id = 1;
COMMIT;
SELECT 'A after commit' AS step, balance FROM accounts WHERE id = 1;

-- Session B script:
START TRANSACTION;
UPDATE accounts SET balance = balance - 300 WHERE id = 1;
COMMIT;

-- Repeat with: SET SESSION TRANSACTION ISOLATION LEVEL REPEATABLE READ;  for the comparison.

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- READ COMMITTED (real):                 -- REPEATABLE READ (real):
-- A read 1       | 1000.00               -- A read 1       | 1000.00
-- A read 2       |  700.00   <- changed  -- A read 2       | 1000.00   <- same snapshot
-- A after commit |  700.00               -- A after commit |  700.00   <- new transaction sees it
```

READ COMMITTED builds a new read view for each statement, so B's committed change becomes visible to A's second SELECT. REPEATABLE READ builds the read view once (at A's first consistent read) and reuses it until A commits.
हिंदी: READ COMMITTED हर statement पर नया read view बनाता है, REPEATABLE READ पूरी transaction में पहला view ही रखता है।

## [Q124. REPEATABLE READ — Phantom Read](../../sql-practice/07-transactions-acid/124-repeatable-read-phantom-read.md)

**Q.**

What is a phantom read? Show that MySQL REPEATABLE READ hides phantoms for plain SELECTs but exposes them to locking reads and UPDATEs, that READ COMMITTED shows them immediately, and how gap locks prevent them. What does PostgreSQL do?

**A.**

```sql
-- Verified on MySQL 9.1.0 with two real parallel sessions (A reader, B inserter, SLEEP ordering).
-- PostgreSQL two-session behaviour NOT run (PGlite = one connection); described from docs.

-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE bookings (
  id      INT AUTO_INCREMENT PRIMARY KEY,
  room_id INT,
  guest   VARCHAR(50),
  nights  INT,
  status  VARCHAR(10) DEFAULT 'NEW',
  INDEX idx_room (room_id)
) ENGINE=InnoDB;

INSERT INTO bookings (room_id, guest, nights) VALUES
  (1, 'Asha', 2), (1, 'Ravi', 3), (2, 'Meera', 1);

-- ============================================
-- SOLUTION
-- ============================================

-- Experiment 1: phantom visibility (A = reader, B inserts a room-1 booking and commits)
--   A: SET SESSION TRANSACTION ISOLATION LEVEL REPEATABLE READ;  (or READ COMMITTED)
--   A: START TRANSACTION;
--   A: SELECT COUNT(*) FROM bookings WHERE room_id = 1;             -- #1
--   B: INSERT INTO bookings (room_id, guest, nights) VALUES (1, 'Kabir', 4);  -- autocommit
--   A: SELECT COUNT(*) FROM bookings WHERE room_id = 1;             -- #2 plain (snapshot) read
--   A: UPDATE bookings SET status = 'SEEN' WHERE room_id = 1;       -- current read: touches the phantom
--   A: SELECT COUNT(*) FROM bookings WHERE room_id = 1;             -- #3
--   A: COMMIT;

-- Experiment 2: stop the phantom with a locking read (gap/next-key lock)
--   A: (REPEATABLE READ) START TRANSACTION;
--   A: SELECT COUNT(*) FROM bookings WHERE room_id = 1 FOR UPDATE;  -- locks the index range + gaps
--   B: INSERT INTO bookings (room_id, guest, nights) VALUES (1, 'Kabir', 4);   -- BLOCKS until A commits
--   A: (holds 2 sec) COMMIT;                                         -- B's insert proceeds now

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- Experiment 1, REPEATABLE READ (real):      -- Experiment 1, READ COMMITTED (real):
-- A count #1                    | 2          -- A count #1                    | 2
-- A count #2 (plain read)       | 2          -- A count #2 (plain read)       | 3   <- phantom
-- A rows changed by UPDATE      | 3  <- !    -- A rows changed by UPDATE      | 3
-- A count #3 (after own UPDATE) | 3  <- !    -- A count #3                    | 3
-- A rows SEEN: Asha,Ravi,Kabir               -- A rows SEEN: Asha,Ravi,Kabir
-- Plain reads stayed at 2, but UPDATE modified 3 rows: a "hidden" phantom pulled into the snapshot.
--
-- Experiment 2 (real): B's INSERT waited ~2 s (until A committed) under REPEATABLE READ,
--                      and ~0 s under READ COMMITTED (no gap locks there).
```

InnoDB plain SELECTs read from the transaction's snapshot, so B's committed row stays invisible; but UPDATE and `FOR UPDATE` read the latest committed data ("current read"), so the phantom shows up and gets modified. Locking reads at REPEATABLE READ take next-key locks that cover the gaps, which makes B's INSERT wait.
हिंदी: Plain SELECT snapshot से पढ़ता है इसलिए phantom नहीं दिखता, पर UPDATE/FOR UPDATE latest data पर चलते हैं; gap lock से B का INSERT रुक जाता है।

## [Q125. SERIALIZABLE — Performance Cost](../../sql-practice/07-transactions-acid/125-serializable-performance-cost.md)

**Q.**

SERIALIZABLE gives the strongest guarantee. Show what it costs: (1) in MySQL plain reads start taking shared locks and block writers, (2) it can deadlock on the classic "doctors on call" write-skew pattern that REPEATABLE READ silently lets through, (3) how PostgreSQL's SSI differs (no read locks, but serialization failures to retry).

**A.**

```sql
-- MySQL 9.1.0: both experiments run with two real parallel sessions (real output below).
-- PostgreSQL: SIReadLock tracking verified on PGlite 18.6 in a single session;
-- the actual "could not serialize access" error needs two sessions and was NOT reproduced.

-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE doctors (
  id      INT PRIMARY KEY,
  name    VARCHAR(50),
  on_call TINYINT                      -- PostgreSQL: BOOLEAN
) ENGINE=InnoDB;

INSERT INTO doctors VALUES (1, 'Dr. Mehta', 1), (2, 'Dr. Iyer', 1);

-- Business rule: at least ONE doctor must stay on call.

-- ============================================
-- SOLUTION
-- ============================================

-- Experiment 1: does a reader block a writer?
--   A: SET SESSION TRANSACTION ISOLATION LEVEL <level>;  START TRANSACTION;
--   A: SELECT COUNT(*) FROM doctors WHERE on_call = 1;   -- then holds the txn open ~2 s
--   B: (0.5 s later) UPDATE doctors SET name = 'Dr. Mehta' WHERE id = 1;  -- measure the wait

-- Experiment 2: write skew. Each transaction checks the rule, then removes ITSELF.
--   T1 and T2 (same script, $who = 1 or 2), started together:
SET SESSION TRANSACTION ISOLATION LEVEL SERIALIZABLE;      -- repeat with REPEATABLE READ
START TRANSACTION;
SELECT COUNT(*) FROM doctors WHERE on_call = 1;            -- both see 2 -> "safe to leave"
SELECT SLEEP(1);
UPDATE doctors SET on_call = 0 WHERE id = $who;
COMMIT;

-- ============================================
-- EXPECTED OUTPUT
-- ============================================

-- Experiment 1 (real, MySQL 9.1.0; A holds the transaction ~2 s, B starts at ~0.5 s):
--   REPEATABLE READ : B update waited ~0 s   (readers do not block writers)
--   SERIALIZABLE    : B update waited ~1 s   (blocked until A committed, ~1.5 s expected; rounded)
--
-- Experiment 2 (real):
--   REPEATABLE READ : T1 sees 2, T2 sees 2, both finish. Final: id 1 -> 0, id 2 -> 0
--                     NOBODY on call: invariant broken (write skew).
--   SERIALIZABLE    : T1 sees 2 and finishes, T2 sees 2 then
--                     ERROR 1213 (40001): Deadlock found when trying to get lock; try restarting transaction
--                     Final: id 1 -> 0, id 2 -> 1   invariant kept, but one transaction was rolled back.
--
-- PostgreSQL SSI (verified in one session): after BEGIN ISOLATION LEVEL SERIALIZABLE; SELECT count(*) FROM doctors WHERE on_call;
--   pg_locks shows:  locktype=relation | mode=SIReadLock | rel=doctors
--   With two sessions the loser gets: ERROR: could not serialize access due to read/write dependencies
--   among transactions (SQLSTATE 40001)  -- documented, not run here.
```

In MySQL, shared locks taken by the SELECT make T1 and T2 each hold S locks on the rows and then wait for an X lock the other blocks, so InnoDB's deadlock detector kills one. REPEATABLE READ has no read locks, so both check the same snapshot and both succeed, which is why serializable is "safe" but costs waits, deadlocks and retries.
हिंदी: दोनों transactions ने S lock लिया और फिर X lock चाहा, इसलिए deadlock में एक मरती है; REPEATABLE READ में lock नहीं, इसलिए दोनों सफल और rule टूट जाता है।

## [Q126. Default Isolation Level — MySQL vs PgSQL](../../sql-practice/07-transactions-acid/126-default-isolation-level-mysql-vs-pgsql.md)

**Q.**

What is the default transaction isolation level in MySQL (InnoDB) and in PostgreSQL? Show how to check it, change it, and demonstrate the practical difference with a non-repeatable read on an `accounts` table.

**A.**

```sql
-- ============================================
-- SETUP (run this first) — works in MySQL and PostgreSQL
-- ============================================

CREATE TABLE accounts (
  id      INT PRIMARY KEY,
  owner   VARCHAR(50),
  balance DECIMAL(10,2)
);

INSERT INTO accounts VALUES (1, 'Alice', 1000), (2, 'Bob', 500);

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: check the current default
-- MySQL 8.0+ (older 5.7 used @@tx_isolation):
SELECT @@transaction_isolation;      -- global default is also @@global.transaction_isolation
-- PostgreSQL:
SHOW default_transaction_isolation;  -- or SHOW transaction_isolation inside a txn

-- Result:
-- MySQL      -> REPEATABLE-READ      (real output, MySQL 9.1)
-- PostgreSQL -> read committed       (real output, PGlite = PostgreSQL 18)

-- Step 2: change it — ONLY before the first statement of the transaction
-- MySQL (applies to the NEXT transaction of this session):
SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED;
-- PostgreSQL (inside the transaction, before any query):
--   BEGIN ISOLATION LEVEL REPEATABLE READ;      -- verified: SHOW transaction_isolation -> repeatable read

-- Step 3: demo with TWO sessions (A and B), default levels
-- Session A: START TRANSACTION;  SELECT balance FROM accounts WHERE id = 1;   -- 1000.00
-- Session B: UPDATE accounts SET balance = 900 WHERE id = 1;  COMMIT;
-- Session A: SELECT balance FROM accounts WHERE id = 1;
--
-- ============================================
-- EXPECTED OUTPUT
-- ============================================
-- MySQL default (REPEATABLE READ), second read in A:   1000.00   <- same snapshot (verified)
-- MySQL after SET ... READ COMMITTED, second read in A: new value (900.00 -> 800.00 in my run) (verified)
-- PostgreSQL default (READ COMMITTED), second read in A: 900.00  <- sees B's commit
--   (PG two-session demo NOT run here: PGlite is a single connection. Behaviour is documented PG semantics.)
-- Isolation level names accepted by both: READ UNCOMMITTED, READ COMMITTED, REPEATABLE READ, SERIALIZABLE
-- (PG treats READ UNCOMMITTED as READ COMMITTED — there are no dirty reads in PG)
```

InnoDB takes its read snapshot at the first consistent read of the transaction and reuses it; PostgreSQL takes a fresh snapshot for every statement at READ COMMITTED. PG's REPEATABLE READ is snapshot isolation and also prevents phantoms; MySQL's uses gap locks only for locking reads.
हिंदी: InnoDB पूरे transaction के लिए एक snapshot रखता है, PostgreSQL हर statement पर नया snapshot लेता है।

## [Q127. Optimistic vs Pessimistic Locking](../../sql-practice/07-transactions-acid/127-optimistic-vs-pessimistic-locking.md)

**Q.**

Two users edit the same product's stock at the same time. Show how to prevent a lost update with (1) pessimistic locking (`SELECT ... FOR UPDATE`) and (2) optimistic locking (a `version` column). When do you pick which?

**A.**

```sql
-- ============================================
-- SETUP (run this first) — MySQL and PostgreSQL
-- ============================================

CREATE TABLE products (
  id      INT PRIMARY KEY,
  name    VARCHAR(50),
  stock   INT,
  version INT NOT NULL DEFAULT 1      -- used only by the optimistic approach
);

INSERT INTO products VALUES (1, 'Keyboard', 10, 1);

-- ============================================
-- SOLUTION 1: PESSIMISTIC (row lock)
-- ============================================

START TRANSACTION;                    -- PostgreSQL: BEGIN;
-- Step 1: lock the row; a second session running this waits until we COMMIT
SELECT stock FROM products WHERE id = 1 FOR UPDATE;
-- Step 2: app checks stock >= 1, then decrements safely
UPDATE products SET stock = stock - 1 WHERE id = 1;
COMMIT;

-- ============================================
-- SOLUTION 2: OPTIMISTIC (version check)
-- ============================================

-- Step 1: read without locking; app remembers version = 1
SELECT stock, version FROM products WHERE id = 1;

-- Step 2: write only if nobody changed the row since we read it
UPDATE products
SET stock = 9, version = version + 1
WHERE id = 1 AND version = 1;         -- <- the whole trick
-- Step 3: check affected rows; 0 means we lost the race -> re-read and retry
--   MySQL: SELECT ROW_COUNT();  (drivers expose affectedRows)
--   PG:    command tag "UPDATE 0" (drivers expose rowCount)

-- Second writer with the stale version:
UPDATE products
SET stock = 8, version = version + 1
WHERE id = 1 AND version = 1;         -- matches nothing now

-- ============================================
-- EXPECTED OUTPUT (real MySQL 9.1 run)
-- ============================================
-- First optimistic UPDATE  -> rows_affected = 1
-- Stale optimistic UPDATE  -> rows_affected = 0   <- conflict detected, app must retry
-- SELECT * FROM products:
-- id | name     | stock | version
-- 1  | Keyboard | 9     | 2
-- (Numbers are from running the optimistic block alone, starting at stock=10, version=1.
--  The FOR UPDATE wait itself needs two sessions — see Q128 for a two-session run.)
```

`FOR UPDATE` makes the database serialize writers on that row, which is safe but holds locks while the app thinks. The version check turns the UPDATE itself into a compare-and-swap, so no lock is held between read and write.
हिंदी: FOR UPDATE row को block रखता है; version column UPDATE को compare-and-swap बना देता है।

## [Q128. SELECT FOR UPDATE vs SELECT FOR SHARE](../../sql-practice/07-transactions-acid/128-select-for-update-vs-select-for-share.md)

**Q.**

What is the difference between `SELECT ... FOR UPDATE` and `SELECT ... FOR SHARE`? Show which combinations block each other, and what `NOWAIT` and `SKIP LOCKED` do.

**A.**

```sql
-- ============================================
-- SETUP (run this first) — MySQL and PostgreSQL
-- ============================================

CREATE TABLE accounts (
  id      INT PRIMARY KEY,
  owner   VARCHAR(50),
  balance DECIMAL(10,2)
);

INSERT INTO accounts VALUES (1, 'Alice', 1000), (2, 'Bob', 500);

-- ============================================
-- SOLUTION
-- ============================================

-- Session A (holds a SHARED lock on Bob's row):
START TRANSACTION;                                        -- PG: BEGIN;
SELECT id FROM accounts WHERE id = 2 FOR SHARE;

-- Session B while A is still open:
SELECT id FROM accounts WHERE id = 2 FOR SHARE NOWAIT;    -- OK: shared + shared is compatible
SELECT id FROM accounts WHERE id = 2 FOR UPDATE NOWAIT;   -- FAILS: exclusive vs shared conflict
SELECT id FROM accounts FOR UPDATE SKIP LOCKED;           -- skips row 2, returns only row 1
SELECT id, balance FROM accounts WHERE id = 2;            -- plain SELECT never blocks (MVCC)

-- Then swap: A takes FOR UPDATE, B tries FOR SHARE NOWAIT -> also fails.

-- ============================================
-- EXPECTED OUTPUT (real MySQL 9.1, two sessions)
-- ============================================
-- B: FOR SHARE NOWAIT      -> id=2 returned
-- B: FOR UPDATE NOWAIT     -> ERROR 3572 (HY000): Statement aborted because lock(s) could not be
--                              acquired immediately and NOWAIT is set.
-- B: FOR UPDATE SKIP LOCKED-> id=1 only
-- B: plain SELECT          -> id=2, balance=500.00
-- A=FOR UPDATE, B=FOR SHARE NOWAIT -> ERROR 3572 as well
--
-- PostgreSQL: same behaviour documented; error is SQLSTATE 55P03 "could not obtain lock on row".
-- PGlite is single-connection, so only the SYNTAX was run there (all four variants parse and return rows).

-- ============================================
-- COMPATIBILITY MATRIX (row locks)
-- ============================================
--                 held: SHARE   held: UPDATE
-- request SHARE      OK            WAIT
-- request UPDATE    WAIT           WAIT
```

Row locks follow the classic shared/exclusive compatibility matrix. FOR SHARE protects "I read it, nobody may change it until I finish" (e.g. checking a parent row exists); FOR UPDATE protects "I will change it". NOWAIT fails fast, SKIP LOCKED ignores locked rows.
हिंदी: Shared+Shared चलता है, Exclusive किसी के साथ नहीं; NOWAIT तुरंत error देता है, SKIP LOCKED locked rows छोड़ देता है।

## [Q129. Deadlock — Classic Example + Detection + Fix](../../sql-practice/07-transactions-acid/129-deadlock-example.md)

**Q.**

Show a classic deadlock scenario with SQL. How does the database detect and resolve it? How do you prevent deadlocks in application code? Show three prevention strategies.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE accounts (
  id      INT PRIMARY KEY,
  name    VARCHAR(50),
  balance DECIMAL(10,2)
);

INSERT INTO accounts VALUES (1, 'Alice', 1000.00), (2, 'Bob', 500.00);

-- ============================================
-- CLASSIC DEADLOCK SCENARIO
-- (Two sessions running simultaneously)
-- ============================================

/*
Timeline of events:

TIME | TRANSACTION A (Alice → Bob)       | TRANSACTION B (Bob → Alice)
─────┼────────────────────────────────────┼────────────────────────────────
t=1  | BEGIN;                             |
t=2  |                                    | BEGIN;
t=3  | SELECT * FROM accounts             |
     | WHERE id = 1 FOR UPDATE;           |
     | ← Acquires ROW LOCK on id=1 ✅    |
t=4  |                                    | SELECT * FROM accounts
     |                                    | WHERE id = 2 FOR UPDATE;
     |                                    | ← Acquires ROW LOCK on id=2 ✅
t=5  | UPDATE accounts                    |
     | SET balance = balance - 200        |
     | WHERE id = 2;                      |
     | ← WAITING for lock on id=2 ⏳     |
     | (held by Transaction B)            |
t=6  |                                    | UPDATE accounts
     |                                    | SET balance = balance - 100
     |                                    | WHERE id = 1;
     |                                    | ← WAITING for lock on id=1 ⏳
     |                                    | (held by Transaction A)
t=7  | ← DEADLOCK DETECTED!              | ← DEADLOCK DETECTED!
     | DB picks "victim" (usually         |
     | transaction with less undo)        |
     | → Transaction A gets ERROR:        |
     |   "Deadlock found, try again"      |
     | → Transaction A ROLLED BACK       |
t=8  |                                    | Lock on id=1 released
     |                                    | UPDATE succeeds ✅
     |                                    | COMMIT ✅

CIRCULAR WAIT (the deadlock):
  TxA has lock(id=1) → waits for lock(id=2)
  TxB has lock(id=2) → waits for lock(id=1)
  → Neither can proceed!

MySQL error:
  ERROR 1213 (40001): Deadlock found when trying to get lock;
  try restarting transaction

PgSQL error:
  ERROR: deadlock detected
  DETAIL: Process 12345 waits for ShareLock on transaction 67890
*/

-- ============================================
-- SOLUTION 1: ALWAYS LOCK IN SAME ORDER
-- (Most effective prevention!)
-- ============================================

-- Both transactions always lock in ascending id order:
-- Transaction A (Transfer 1→2):
BEGIN;
  SELECT * FROM accounts
  WHERE id IN (1, 2)
  ORDER BY id ASC           -- ← always lock id=1 first, then id=2
  FOR UPDATE;
  UPDATE accounts SET balance = balance - 200 WHERE id = 1;
  UPDATE accounts SET balance = balance + 200 WHERE id = 2;
COMMIT;

-- Transaction B (Transfer 2→1):
BEGIN;
  SELECT * FROM accounts
  WHERE id IN (1, 2)
  ORDER BY id ASC           -- ← SAME ORDER: id=1 first, then id=2
  FOR UPDATE;
  UPDATE accounts SET balance = balance - 100 WHERE id = 2;
  UPDATE accounts SET balance = balance + 100 WHERE id = 1;
COMMIT;

-- Both transactions try id=1 first → one waits → no circular dependency!
-- TxA gets id=1 lock → TxB waits for id=1 → TxA gets id=2 → TxA commits
-- → TxB gets id=1 → TxB gets id=2 → TxB commits

-- ============================================
-- SOLUTION 2: RETRY ON DEADLOCK (Application Layer)
-- ============================================

-- Node.js with exponential backoff on deadlock error:
/*
async function transferWithRetry(fromId, toId, amount, maxRetries = 3) {
  for (let attempt = 1; attempt <= maxRetries; attempt++) {
    try {
      await db.transaction(async (trx) => {
        // Lock in consistent order:
        const [first, second] = [fromId, toId].sort((a, b) => a - b);
        await trx('accounts')
          .whereIn('id', [first, second])
          .orderBy('id', 'asc')
          .forUpdate();

        await trx('accounts')
          .where('id', fromId)
          .decrement('balance', amount);
        await trx('accounts')
          .where('id', toId)
          .increment('balance', amount);
      });
      return; // success
    } catch (err) {
      const isDeadlock = err.code === 'ER_LOCK_DEADLOCK' // MySQL
        || err.code === '40P01'; // PgSQL deadlock code
      if (isDeadlock && attempt < maxRetries) {
        const delay = Math.pow(2, attempt) * 100 + Math.random() * 100; // exp backoff + jitter
        console.log(`Deadlock attempt ${attempt}, retrying in ${delay}ms`);
        await sleep(delay);
        continue;
      }
      throw err;
    }
  }
}
*/

-- ============================================
-- SOLUTION 3: REDUCE LOCK SCOPE + DURATION
-- ============================================

-- ❌ Long transaction → high deadlock probability:
BEGIN;
  -- Process some other business logic (100ms)...
  SELECT * FROM accounts WHERE id = 1 FOR UPDATE;  -- holds lock for 100ms!
  -- ... more operations (200ms)...
  UPDATE accounts SET balance = balance - 100 WHERE id = 1;
COMMIT;

-- ✅ Lock late, release early:
BEGIN;
  -- Do all READ operations first (no locks):
  SELECT balance FROM accounts WHERE id = 1;
  -- Validate business logic...
  -- Calculate amount...

  -- Lock only when ready to write:
  SELECT * FROM accounts WHERE id = 1 FOR UPDATE;   -- ← lock grabbed JUST before update
  UPDATE accounts SET balance = balance - 100 WHERE id = 1;
COMMIT;
-- Lock held for milliseconds instead of seconds!

-- ============================================
-- SOLUTION 4: SELECT FOR UPDATE SKIP LOCKED
-- ============================================

-- Avoid waiting for locked rows entirely:
BEGIN;
  SELECT id FROM tasks
  WHERE status = 'pending'
  LIMIT 1
  FOR UPDATE SKIP LOCKED;  -- if row is locked, skip it, get next available!
  -- ← No deadlock possible — never waits for a locked row!
COMMIT;

-- ============================================
-- DETECTING DEADLOCKS IN MYSQL
-- ============================================

-- Show last deadlock details:
SHOW ENGINE INNODB STATUS\G
-- Look for "LATEST DETECTED DEADLOCK" section
-- Shows: which transactions, which locks, which was rolled back

-- Enable deadlock logging:
-- innodb_print_all_deadlocks = ON  (MySQL 5.6+)
-- Logs all deadlocks to error log

-- ============================================
-- DETECTING DEADLOCKS IN PGSQL
-- ============================================

-- PgSQL logs deadlocks automatically:
-- log_lock_waits = on   → log when waiting for lock > deadlock_timeout
-- deadlock_timeout = 1s → time before deadlock detection kicks in

-- See current lock waits:
SELECT
  blocked.pid AS blocked_pid,
  blocking.pid AS blocking_pid,
  blocked_activity.query AS blocked_query,
  blocking_activity.query AS blocking_query
FROM pg_stat_activity blocked_activity
JOIN pg_locks blocked ON blocked.pid = blocked_activity.pid AND NOT blocked.granted
JOIN pg_locks blocking ON blocking.transactionid = blocked.transactionid AND blocking.granted
JOIN pg_stat_activity blocking_activity ON blocking_activity.pid = blocking.pid;
```

Deadlocks happen when multiple transactions acquire locks in different orders — creating a circular wait. The database uses a wait-for graph to detect cycles and kills one transaction. The fundamental prevention is ensuring all code acquires locks in the same global order — no circular dependency can form.
हिंदी: Deadlock circular lock wait से होता है। DB wait-for graph से detect करता है। Prevention = हमेशा same order में locks acquire करो।

## [Q130. Gap Lock in MySQL InnoDB — What Is It](../../sql-practice/07-transactions-acid/130-gap-lock-in-mysql-innodb.md)

**Q.**

What is a gap lock in InnoDB? Given seats with ids 10, 20, 30, show that `SELECT ... WHERE id BETWEEN 11 AND 19 FOR UPDATE` blocks an insert of id 15 even though no row exists there. How do you see the lock, and how do you avoid it?

**A.**

```sql
-- ============================================
-- SETUP (run this first) — MySQL, default REPEATABLE READ
-- ============================================

CREATE TABLE seats (
  id    INT PRIMARY KEY,
  label VARCHAR(10)
);

INSERT INTO seats VALUES (10, 'A'), (20, 'B'), (30, 'C');

-- ============================================
-- SOLUTION
-- ============================================

-- Session A: lock a range that contains NO rows
START TRANSACTION;
SELECT * FROM seats WHERE id BETWEEN 11 AND 19 FOR UPDATE;   -- 0 rows returned, but gap (10,20) is locked

-- Inspect the locks (MySQL 8.0+):
SELECT index_name, lock_type, lock_mode, lock_data
FROM performance_schema.data_locks
WHERE object_name = 'seats';

-- Session B (while A is open; I set innodb_lock_wait_timeout=2 to fail quickly):
INSERT INTO seats VALUES (15, 'X');          -- BLOCKS -> ERROR 1205 after timeout
INSERT INTO seats VALUES (25, 'Y');          -- OK (gap 20-30 is not locked)
UPDATE seats SET label = 'Z' WHERE id = 20;  -- OK (the record 20 itself is not locked, only the gap before it)
INSERT INTO seats VALUES (35, 'Y2');         -- OK

-- ============================================
-- EXPECTED OUTPUT (real MySQL 9.1)
-- ============================================
-- data_locks:
-- index_name | lock_type | lock_mode | lock_data
-- NULL       | TABLE     | IX        | NULL
-- PRIMARY    | RECORD    | X,GAP     | 20          <- gap just BEFORE record 20, i.e. (10,20)
--
-- B insert 15 : ERROR 1205 (HY000): Lock wait timeout exceeded; try restarting transaction
-- B insert 25 : OK
-- B update 20 : OK
-- B insert 35 : OK
```

For a range scan with no matching rows, InnoDB locks the gap before the next existing record (20), so inserts into (10,20) wait. Gap locks do not conflict with each other; they only block inserts into the gap.
हिंदी: Range में row नहीं मिला तो InnoDB अगले record (20) से पहले की gap lock कर देता है — उस range में insert रुक जाता है।

## [Q131. Next-Key Lock in MySQL — Example](../../sql-practice/07-transactions-acid/131-next-key-lock-in-mysql-example.md)

**Q.**

What is a next-key lock? For a `tickets` table with a NON-unique index on `priority`, show exactly which records and gaps are locked by `SELECT ... WHERE priority = 20 FOR UPDATE`, and which inserts/updates from another session are blocked.

**A.**

```sql
-- ============================================
-- SETUP (run this first) — MySQL, REPEATABLE READ
-- ============================================

CREATE TABLE tickets (
  id       INT PRIMARY KEY,
  priority INT,
  title    VARCHAR(30),
  INDEX idx_priority (priority)          -- NON-unique secondary index
);

INSERT INTO tickets VALUES
  (1, 10, 't1'),
  (2, 20, 't2'),
  (3, 20, 't3'),     -- two rows share priority 20
  (4, 30, 't4');

-- ============================================
-- SOLUTION
-- ============================================

-- Session A:
START TRANSACTION;
SELECT * FROM tickets WHERE priority = 20 FOR UPDATE;

SELECT index_name, lock_type, lock_mode, lock_data
FROM performance_schema.data_locks
WHERE object_name = 'tickets'
ORDER BY index_name, lock_data;

-- Session B (innodb_lock_wait_timeout=1 so it fails fast):
INSERT INTO tickets VALUES (9, 15, 'n');   -- priority 15: inside gap (10..20)  -> BLOCKED
INSERT INTO tickets VALUES (9, 20, 'n');   -- priority 20: between (20,3) and (30,4) -> BLOCKED
INSERT INTO tickets VALUES (9, 25, 'n');   -- priority 25: same gap -> BLOCKED
INSERT INTO tickets VALUES (9, 35, 'n');   -- after the last locked gap -> OK
INSERT INTO tickets VALUES (9, 30, 'n');   -- sorts AFTER (30,4) -> OK
UPDATE tickets SET title = 'z' WHERE id = 4;   -- row (30,4) is only GAP-locked, not record-locked -> OK
UPDATE tickets SET title = 'z' WHERE id = 2;   -- record lock on id 2 -> BLOCKED

-- ============================================
-- EXPECTED OUTPUT (real MySQL 9.1)
-- ============================================
-- index_name   | lock_type | lock_mode     | lock_data
-- NULL         | TABLE     | IX            | NULL
-- idx_priority | RECORD    | X             | 20, 2     <- next-key: record (20,2) + gap before it (10..20)
-- idx_priority | RECORD    | X             | 20, 3     <- next-key: record (20,3) + gap between the two 20s
-- idx_priority | RECORD    | X,GAP         | 30, 4     <- gap only: (20,3)..(30,4)
-- PRIMARY      | RECORD    | X,REC_NOT_GAP | 2         <- matching clustered rows are record-locked
-- PRIMARY      | RECORD    | X,REC_NOT_GAP | 3
--
-- B results: ERROR 1205 (timeout) for priority 15, 20, 25 and for UPDATE id=2;
--            OK for priority 35, priority 30 and UPDATE id=4.
```

In a non-unique index, entries are ordered by (priority, primary key), so InnoDB locks every matching entry as a next-key lock and then a gap lock on the following entry (30,4) to stop new priority-20 or in-between rows (phantoms). The `X` without suffix IS the next-key lock.
हिंदी: `X` (बिना GAP/REC_NOT_GAP) = next-key lock; matching entries के बाद अगली entry पर सिर्फ gap lock लगता है।

## [Q132. Row-Level vs Table-Level Locking](../../sql-practice/07-transactions-acid/132-row-level-vs-table-level-locking.md)

**Q.**

What is the difference between row-level and table-level locking? Show that two sessions can update different rows at the same time, but an explicit table lock blocks everyone. Show the syntax in both MySQL and PostgreSQL.

**A.**

```sql
-- ============================================
-- SETUP (run this first) — MySQL and PostgreSQL
-- ============================================

CREATE TABLE accounts (
  id      INT PRIMARY KEY,
  owner   VARCHAR(50),
  balance DECIMAL(10,2)
);

INSERT INTO accounts VALUES (1, 'Alice', 1000), (2, 'Bob', 500);

-- ============================================
-- SOLUTION (MySQL, two sessions; lock_wait_timeout=1 so blocked ones fail fast)
-- ============================================

-- Session A: row lock on id=1 only
START TRANSACTION;
UPDATE accounts SET balance = balance - 10 WHERE id = 1;

-- Session B:
UPDATE accounts SET balance = balance + 1 WHERE id = 2;   -- OK, different row
UPDATE accounts SET balance = balance + 1 WHERE id = 1;   -- BLOCKED, same row
LOCK TABLES accounts WRITE;                               -- BLOCKED too (needs to wait for A's open txn)

-- Session A: ROLLBACK;  then explicit table lock:
LOCK TABLES accounts WRITE;
-- Session B:
SELECT * FROM accounts WHERE id = 2;                      -- BLOCKED, even a plain read
-- Session A: UNLOCK TABLES;

-- PostgreSQL equivalent of the explicit table lock (must be inside a transaction):
BEGIN;
LOCK TABLE accounts IN ACCESS EXCLUSIVE MODE;     -- blocks everything, even SELECT
-- COMMIT releases it (there is no UNLOCK in PG)

-- ============================================
-- EXPECTED OUTPUT (real MySQL 9.1)
-- ============================================
-- B update id=2 -> succeeds
-- B update id=1 -> ERROR 1205 (HY000): Lock wait timeout exceeded; try restarting transaction
-- B LOCK TABLES -> ERROR 1205 (metadata lock wait timeout)
-- B select id=2 while A holds LOCK TABLES WRITE -> ERROR 1205
--
-- PGlite (single session): LOCK TABLE ... ACCESS EXCLUSIVE shows in pg_locks:
-- mode                | granted
-- AccessExclusiveLock | true
```

InnoDB and PostgreSQL store lock info per row (or per tuple), so unrelated rows do not interfere. Explicit table locks and most DDL take a table-level lock that conflicts with the table-level intention locks (IX / RowExclusive) held by every writer.
हिंदी: DML row-level lock लेता है; LOCK TABLE और DDL table-level, जो सब readers/writers से टकराता है।

## [Q133. SAVEPOINT — Partial Rollback](../../sql-practice/07-transactions-acid/133-savepoint-partial-rollback.md)

**Q.**

A money-transfer transaction has several steps. If an optional step (e.g. loyalty bonus) fails, you want to undo only that step and still commit the rest. How do you do a partial rollback inside one transaction? What happens to a PostgreSQL transaction after an error, and what silently destroys savepoints in MySQL?

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE accounts (
  id      INT PRIMARY KEY,
  holder  VARCHAR(50),
  balance DECIMAL(10,2)       -- PgSQL: NUMERIC(10,2) (DECIMAL also works)
);

INSERT INTO accounts VALUES
  (1, 'Asha', 1000.00),
  (2, 'Ravi',  500.00);

-- ============================================
-- SOLUTION (MySQL)
-- ============================================

-- Step 1: open transaction, do the mandatory debit
-- Step 2: set a savepoint BEFORE the risky/optional step
-- Step 3: optional step does nothing useful -> roll back only to savepoint
-- Step 4: continue and COMMIT; the debit survives

BEGIN;                                                    -- MySQL: BEGIN or START TRANSACTION
UPDATE accounts SET balance = balance - 100 WHERE id = 1; -- mandatory debit
SAVEPOINT after_debit;
UPDATE accounts SET balance = balance + 100 WHERE id = 99; -- optional step, wrong id -> 0 rows
SELECT ROW_COUNT() AS rows_hit;                           -- MySQL only; app checks this
ROLLBACK TO SAVEPOINT after_debit;                        -- undo only the optional step
SELECT * FROM accounts ORDER BY id;

SAVEPOINT s2;
UPDATE accounts SET balance = balance + 100 WHERE id = 2; -- credit the receiver
RELEASE SAVEPOINT s2;                                     -- drop the mark, work is kept
COMMIT;
SELECT * FROM accounts ORDER BY id;

-- ============================================
-- EXPECTED OUTPUT (real MySQL 9.1.0 output)
-- ============================================

-- rows_hit
-- --------
-- 0
--
-- After ROLLBACK TO SAVEPOINT (debit still pending, inside txn):
-- id | holder | balance
-- ---+--------+--------
-- 1  | Asha   | 900.00
-- 2  | Ravi   | 500.00
--
-- After COMMIT:
-- id | holder | balance
-- ---+--------+--------
-- 1  | Asha   | 900.00
-- 2  | Ravi   | 600.00
```

Savepoints form a stack inside one transaction; ROLLBACK TO undoes changes made after that mark and discards later savepoints, but the transaction (and locks held so far) stay alive. Only the final COMMIT makes anything durable.
हिंदी: Savepoint stack की तरह काम करते हैं; ROLLBACK TO के बाद transaction चालू रहता है और आख़िर में COMMIT ही सब durable करता है।

## [Q134. MVCC — Multi-Version Concurrency Control](../../sql-practice/07-transactions-acid/134-mvcc-multi-version-concurrency-control.md)

**Q.**

How can readers not block writers (and vice versa) in MySQL InnoDB and PostgreSQL? Explain MVCC, show a snapshot read that does not see a concurrent committed update, and explain how each engine stores old row versions and cleans them up.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE products (
  id    INT PRIMARY KEY,
  name  VARCHAR(50),             -- PgSQL: TEXT also fine
  price DECIMAL(10,2)            -- PgSQL: NUMERIC(10,2)
);

INSERT INTO products VALUES (1, 'Keyboard', 1000.00);

-- ============================================
-- SOLUTION (MySQL, default REPEATABLE READ) - needs TWO sessions
-- ============================================

-- Session A:                                   -- Session B:
BEGIN;
SELECT price FROM products WHERE id = 1;        -- 1000.00  (snapshot taken here)
                                                BEGIN;
                                                UPDATE products SET price = 1200 WHERE id = 1;
                                                COMMIT;
SELECT price FROM products WHERE id = 1;        -- STILL 1000.00 (old version, no blocking)
SELECT price FROM products WHERE id = 1 FOR UPDATE;   -- 1200.00 (locking read = "current read")
COMMIT;
SELECT price FROM products WHERE id = 1;        -- 1200.00 (new transaction, new snapshot)

-- ============================================
-- EXPECTED OUTPUT (real MySQL 9.1.0, A and B ran concurrently)
-- ============================================

-- A first read                 | 1000.00
-- B committed                  | 1200.00
-- A second read                | 1000.00   <- consistent snapshot
-- A FOR UPDATE (current read)  | 1200.00   <- sees latest committed
-- A after commit               | 1200.00

-- ============================================
-- HOW OLD VERSIONS ARE STORED
-- ============================================
-- MySQL InnoDB : row updated IN PLACE; old version lives in the UNDO log
--                (rollback segment). Readers rebuild the old row by walking
--                the undo chain. Cleanup = purge thread (blocked if an old
--                transaction/snapshot is still open -> "History list length" grows).
-- PostgreSQL   : UPDATE = insert a NEW tuple, old tuple is marked dead (xmax set).
--                Both live in the heap. Cleanup = VACUUM / autovacuum.

-- ============================================
-- PostgreSQL: SEE the versions (hidden system columns)
-- ============================================

SELECT ctid, xmin, xmax, id, price FROM products;     -- ctid = physical location
UPDATE products SET price = 1200 WHERE id = 1;
SELECT ctid, xmin, xmax, id, price FROM products;

-- ============================================
-- EXPECTED OUTPUT (real PGlite; xmin numbers differ per run)
-- ============================================

-- before:  ctid=(0,1) | xmin=753 | xmax=0 | id=1 | price=1000.00
-- after :  ctid=(0,2) | xmin=754 | xmax=0 | id=1 | price=1200.00
-- ctid moved (0,1) -> (0,2): UPDATE wrote a NEW physical tuple. The old tuple
-- (0,1) is still on the page as a dead tuple until VACUUM reclaims it.
```

Every row version is tagged with the transaction id that created (and deleted) it; a snapshot defines which transaction ids are "visible", so a reader just picks the right version without taking row locks. Only writer-vs-writer on the same row conflict.
हिंदी: हर row version पर transaction id लगी होती है; snapshot तय करता है कौन सा version दिखेगा, इसलिए reader lock नहीं लेता; सिर्फ writer-writer टकराते हैं।

## [Q135. Long-Running Transaction Problems](../../sql-practice/07-transactions-acid/135-long-running-transaction-problems.md)

**Q.**

A transaction has been open for 30 minutes (e.g. an app opened BEGIN and then called a slow external API). What problems does it cause, how do you find it, and how do you prevent it?

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE orders (
  id     INT PRIMARY KEY,
  status VARCHAR(20),          -- PgSQL: TEXT also fine
  total  DECIMAL(10,2)         -- PgSQL: NUMERIC(10,2)
);

INSERT INTO orders VALUES
  (1, 'pending', 99.00),
  (2, 'pending', 49.00);

-- ============================================
-- REPRODUCE (MySQL, two sessions)
-- ============================================

-- Session A (the "forgotten" transaction):
BEGIN;
UPDATE orders SET status = 'processing' WHERE id = 1;
-- ... app now calls a slow payment API, never commits for minutes ...

-- Session B:
SET SESSION innodb_lock_wait_timeout = 2;                -- default is 50 seconds!
UPDATE orders SET status = 'shipped' WHERE id = 1;       -- blocks, then fails
-- ERROR 1205 (HY000): Lock wait timeout exceeded; try restarting transaction

UPDATE orders SET status = 'shipped' WHERE id = 2;       -- other row: fine, no problem

-- ============================================
-- FIND THE CULPRIT (MySQL)
-- ============================================

SELECT trx_id, trx_state, trx_started, trx_rows_locked, trx_query
FROM information_schema.innodb_trx
ORDER BY trx_started;                                    -- oldest first

-- ============================================
-- EXPECTED OUTPUT (real MySQL 9.1.0, run while session A was sleeping)
-- ============================================

-- trx_id | trx_state | trx_rows_locked | trx_query
-- -------+-----------+-----------------+------------
-- 1338   | RUNNING   | 1               | DO SLEEP(6)    <- trx_id/started differ per run
-- Session B on id=1 : ERROR 1205 Lock wait timeout exceeded
-- Session B on id=2 : succeeds -> orders = (1,pending,99.00) (2,shipped,49.00)

-- ============================================
-- FIND THE CULPRIT (PostgreSQL)
-- ============================================

SELECT pid, usename, state,
       now() - xact_start  AS xact_age,
       now() - state_change AS idle_for,
       left(query, 60)     AS last_query
FROM pg_stat_activity
WHERE xact_start IS NOT NULL
ORDER BY xact_start;
-- state = 'idle in transaction' with a big xact_age is the classic offender.
-- (PGlite has one connection, so it only returned its own row: pid=42, state=active.)

-- Kill it:
-- PgSQL : SELECT pg_terminate_backend(<pid>);       MySQL: KILL <processlist_id>;
-- Note: innodb_trx.trx_mysql_thread_id is the id to pass to KILL.
```

Locks are only released at COMMIT/ROLLBACK, so anything the transaction touched stays blocked, and MVCC cannot purge versions older than its snapshot. Monitoring views expose transaction start time so you can find and kill the oldest one.
हिंदी: Locks सिर्फ COMMIT/ROLLBACK पर छूटते हैं और MVCC पुराने versions तब तक नहीं हटा सकता; monitoring views से सबसे पुराना transaction ढूँढकर kill करो।

## [Q136. FOR UPDATE SKIP LOCKED — Queue Pattern](../../sql-practice/07-transactions-acid/136-for-update-skip-locked-queue-pattern.md)

**Q.**

Multiple workers poll a `jobs` table. How do you let each worker claim different jobs without blocking each other and without two workers taking the same job?

**A.**

```sql
-- ============================================
-- SETUP (MySQL)
-- ============================================

CREATE TABLE jobs (
  id         INT AUTO_INCREMENT PRIMARY KEY,
  payload    VARCHAR(100),
  status     VARCHAR(20) NOT NULL DEFAULT 'queued',
  locked_by  VARCHAR(20),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_status_id (status, id)          -- so the claim query is an index range scan
);

INSERT INTO jobs (payload) VALUES
  ('email:1'), ('email:2'), ('email:3'), ('email:4');

-- ============================================
-- SOLUTION (MySQL 8.0+) - two sessions
-- ============================================

-- Worker 1:
BEGIN;
SELECT id, payload FROM jobs
WHERE status = 'queued'
ORDER BY id
LIMIT 2
FOR UPDATE SKIP LOCKED;                     -- locks jobs 1,2
-- ... do the work (keep it short) ...
UPDATE jobs SET status = 'done', locked_by = 'worker1' WHERE id IN (1, 2);
COMMIT;

-- Worker 2 (runs WHILE worker 1 still holds its locks):
BEGIN;
SELECT id, payload FROM jobs
WHERE status = 'queued'
ORDER BY id
LIMIT 2
FOR UPDATE SKIP LOCKED;                     -- skips 1,2 -> gets 3,4 immediately
ROLLBACK;

-- ============================================
-- EXPECTED OUTPUT (real MySQL 9.1.0)
-- ============================================

-- worker1 gets: (1, email:1), (2, email:2)
-- worker2 gets: (3, email:3), (4, email:4)      <- no waiting, no overlap
-- Final table after worker1 commit: 1 done, 2 done, 3 queued, 4 queued

-- ============================================
-- PostgreSQL version: claim + mark in ONE atomic statement
-- ============================================

CREATE TABLE jobs (
  id        SERIAL PRIMARY KEY,
  payload   TEXT,
  status    TEXT NOT NULL DEFAULT 'queued',
  locked_by TEXT
);
INSERT INTO jobs (payload) VALUES ('email:1'),('email:2'),('email:3'),('email:4');
CREATE INDEX idx_jobs_queued ON jobs (id) WHERE status = 'queued';   -- partial index: stays tiny

WITH next_jobs AS (
  SELECT id FROM jobs
  WHERE status = 'queued'
  ORDER BY id
  LIMIT 2
  FOR UPDATE SKIP LOCKED
)
UPDATE jobs j
SET status = 'running', locked_by = 'worker1'
FROM next_jobs n
WHERE j.id = n.id
RETURNING j.id, j.payload, j.status;

-- Result (real PGlite):
-- id | payload | status
-- 1  | email:1 | running
-- 2  | email:2 | running
-- Remaining rows: 3 and 4 still 'queued'.
```

Row locks are taken as rows are scanned; SKIP LOCKED makes the scan ignore rows that another transaction has locked instead of waiting. The claim + status update in one statement means a crashed worker's locks vanish on rollback and the job returns to the queue.
हिंदी: Scan के दौरान locked rows skip हो जाती हैं; और worker crash होने पर lock अपने आप छूट जाता है, तो job वापस queue में आ जाती है।

## [Q137. Advisory Locks in PgSQL](../../sql-practice/07-transactions-acid/137-advisory-locks-in-pgsql.md)

**Q.**

You need to make sure only one instance of a cron job (or one worker per customer/invoice) runs at a time across many app servers, with no table row to lock. How do advisory locks solve this, what is the difference between session-level and transaction-level, and what is the MySQL equivalent?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
-- No tables needed: the lock key is just a bigint (or two ints).

-- ============================================
-- SOLUTION (PostgreSQL)
-- ============================================

-- Step 1: try to take the lock without waiting
SELECT pg_try_advisory_lock(42) AS got_first;                 -- true  = you are the leader
-- Step 2: the same session can take it again (re-entrant, counted)
SELECT pg_try_advisory_lock(42) AS got_again_same_session;    -- true
-- Step 3: look at it
SELECT locktype, classid, objid, mode, granted
FROM pg_locks WHERE locktype = 'advisory';
-- Step 4: must unlock as many times as you locked
SELECT pg_advisory_unlock(42);                                -- true
SELECT pg_advisory_unlock(42);                                -- true
SELECT pg_advisory_unlock(42);                                -- false (not held any more)

-- Transaction-scoped lock keyed by a string (hash it to a bigint):
BEGIN;
SELECT pg_try_advisory_xact_lock(hashtext('invoice:1001'));   -- true
-- ... process invoice 1001 safely ...
COMMIT;                                                       -- lock released automatically

-- ============================================
-- EXPECTED OUTPUT (real PGlite)
-- ============================================

-- got_first = true
-- got_again_same_session = true
-- locktype | classid | objid | mode          | granted
-- advisory | 0       | 42    | ExclusiveLock | true
-- unlock calls: true, true, false
-- xact lock: true ; advisory locks while in txn = 1 ; after COMMIT = 0
-- hashtext('invoice:1001') = -361589191   (stable hash; fine as a key)

-- ============================================
-- What a SECOND session would see (standard Postgres behaviour; not runnable on PGlite)
-- ============================================
-- SELECT pg_try_advisory_lock(42);   -> false  (immediately)
-- SELECT pg_advisory_lock(42);       -> BLOCKS until the first session unlocks/disconnects

-- ============================================
-- MySQL equivalent (real MySQL 9.1.0, two sessions)
-- ============================================
-- Session A: SELECT GET_LOCK('nightly_report', 5);          -- 1 (got it)
-- Session B: SELECT GET_LOCK('nightly_report', 0);          -- 0 (timeout 0 = don't wait)
-- Session B: SELECT IS_USED_LOCK('nightly_report') IS NOT NULL;   -- 1 (someone holds it)
-- Session A: SELECT RELEASE_LOCK('nightly_report');         -- 1
-- Session B: SELECT GET_LOCK('nightly_report', 5);          -- 1 (waited ~2s, then acquired)
-- MySQL locks are always session-level (no automatic per-transaction release),
-- names are strings (max 64 chars), and a session releases them on disconnect.
```

The lock manager treats the key like any lock: exclusive holders conflict, others wait or fail on try_. Because it is not tied to a row or table, it works for "one cron leader" or "serialize per tenant" without a dummy table.
हिंदी: Lock manager key को आम lock की तरह संभालता है; row या table से जुड़ा न होने से "एक ही cron चले" जैसे काम बिना dummy table के हो जाते हैं।

## [Q138. Two-Phase Commit — Distributed Transactions](../../sql-practice/07-transactions-acid/138-two-phase-commit-distributed-transactions.md)

**Q.**

A transfer must debit a wallet in database A and credit an account in database B atomically. How does two-phase commit (2PC) achieve this, how do you do it in MySQL and PostgreSQL, and why do most microservice systems avoid it?

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE wallet (
  user_id INT PRIMARY KEY,
  balance DECIMAL(10,2)          -- PgSQL: NUMERIC(10,2)
);

INSERT INTO wallet VALUES (1, 1000.00);

-- ============================================
-- SOLUTION (MySQL XA - one branch shown; the coordinator would run the same on DB B)
-- ============================================

-- Step 1: start a branch with a global transaction id (xid)
XA START 'transfer_77';
UPDATE wallet SET balance = balance - 250 WHERE user_id = 1;
-- Step 2: end the branch, then PREPARE (vote yes: changes are now durable in the redo log)
XA END 'transfer_77';
XA PREPARE 'transfer_77';

-- Step 3: the prepared branch survives disconnects/crashes; list it
XA RECOVER;

-- Step 4a: coordinator decided ROLLBACK (e.g. DB B said no)
XA ROLLBACK 'transfer_77';
-- Step 4b: or COMMIT when all voted yes  ->  XA COMMIT 'transfer_78';

-- ============================================
-- EXPECTED OUTPUT (real MySQL 9.1.0)
-- ============================================

-- XA RECOVER:
-- formatID | gtrid_length | bqual_length | data
-- ---------+--------------+--------------+------------
-- 1        | 11           | 0            | transfer_77
--
-- wallet after XA ROLLBACK 'transfer_77'  -> balance 1000.00 (unchanged)
-- wallet after a second branch: XA START 'transfer_78'; UPDATE (-250); XA END; XA PREPARE; XA COMMIT 'transfer_78'
--                                         -> balance 750.00
-- XA RECOVER afterwards -> empty set

-- ============================================
-- PostgreSQL (NOT RUN - PGlite has prepared transactions disabled)
-- ============================================
-- Real PGlite response:  SHOW max_prepared_transactions -> 0
--                        PREPARE TRANSACTION 'transfer_77' -> ERROR: prepared transactions are disabled
-- On a real server set max_prepared_transactions > 0 in postgresql.conf (restart), then:

BEGIN;
UPDATE wallet SET balance = balance - 250 WHERE user_id = 1;
PREPARE TRANSACTION 'transfer_77';        -- phase 1: durable, locks kept, session detached

SELECT gid, prepared, owner, database FROM pg_prepared_xacts;   -- list in-doubt txns

COMMIT PREPARED 'transfer_77';            -- phase 2 (from ANY session)
-- or: ROLLBACK PREPARED 'transfer_77';
```

After PREPARE a participant can no longer unilaterally abort; it keeps its locks until the coordinator decides, so either everyone commits or everyone rolls back. The price is blocking: if the coordinator dies, prepared transactions hold locks until someone resolves them.
हिंदी: PREPARE के बाद participant अपने मन से abort नहीं कर सकता; coordinator मर जाए तो locks तब तक रुके रहते हैं जब तक कोई फ़ैसला न करे।

## [Q139. WAL (Write-Ahead Log) — What and Why](../../sql-practice/07-transactions-acid/139-wal-write-ahead-log-what-and-why.md)

**Q.**

What is the write-ahead log, why does a database write the log before the data pages, how does it give the "D" in ACID, and which settings control the durability vs speed trade-off in MySQL and PostgreSQL?

**A.**

```sql
-- ============================================
-- SETUP (PostgreSQL / PGlite)
-- ============================================

CREATE TABLE payments (
  id     SERIAL PRIMARY KEY,
  amount NUMERIC(10,2)
);

-- ============================================
-- SOLUTION: watch the WAL position move (PostgreSQL)
-- ============================================

-- Step 1: note current WAL position (LSN = Log Sequence Number)
SELECT pg_current_wal_lsn() AS lsn_before;

-- Step 2: do some writes
INSERT INTO payments (amount) SELECT 10 FROM generate_series(1, 1000);

-- Step 3: position moved forward -> every change was logged first
SELECT pg_current_wal_lsn() AS lsn_after;

-- Step 4: how many bytes of WAL did 1000 inserts generate?
-- pg_wal_lsn_diff(lsn_after, lsn_before)

-- Step 5: look at the knobs
SELECT name, setting FROM pg_settings
WHERE name IN ('wal_level','synchronous_commit','fsync','full_page_writes',
               'wal_segment_size','max_wal_size','checkpoint_timeout')
ORDER BY name;

-- ============================================
-- EXPECTED OUTPUT (real PGlite; LSN values differ each run)
-- ============================================

-- lsn_before = 0/1722C10
-- lsn_after  = 0/1743510            -> 0x20900 = 133,376 bytes of WAL for 1000 rows
-- checkpoint_timeout | 300          (seconds)
-- fsync              | off          <- PGlite only! A real server must keep fsync = on
-- full_page_writes   | on
-- max_wal_size       | 1024         (MB)
-- synchronous_commit | on
-- wal_level          | replica
-- wal_segment_size   | 16777216     (16 MB files)

-- ============================================
-- MySQL (InnoDB): the same idea, two logs
-- ============================================

SHOW VARIABLES WHERE Variable_name IN
  ('innodb_flush_log_at_trx_commit','sync_binlog','innodb_redo_log_capacity',
   'innodb_doublewrite','log_bin');

-- Real MySQL 9.1.0 output:
-- innodb_doublewrite             | ON
-- innodb_flush_log_at_trx_commit | 1          <- fsync redo log at every COMMIT (full ACID)
-- innodb_redo_log_capacity       | 104857600  (100 MB)
-- log_bin                        | ON
-- sync_binlog                    | 1          <- fsync binary log at every COMMIT

SHOW STATUS LIKE 'Innodb_redo_log_current_lsn';   -- LSN, grows with writes (20475741 in our run)
```

Appending to a log is sequential I/O (fast) and one fsync per commit makes the transaction durable; data pages can be flushed lazily because the log can recreate them. Checkpoints bound how much log must be replayed after a crash.
हिंदी: Log में append करना sequential और तेज़ है; एक fsync से commit durable हो जाता है और checkpoint तय करता है crash के बाद कितना log replay करना पड़ेगा।

## [Q140. Transaction Isolation in Node.js (Sequelize / Prisma / Knex)](../../sql-practice/07-transactions-acid/140-transaction-isolation-in-nodejs-sequelize-prisma-knex.md)

**Q.**

How do you run a money transfer in a Node.js app so it is atomic, uses a chosen isolation level, rolls back on any thrown error, and uses row locks correctly? Show it with Knex, Sequelize and Prisma.

**A.**

```sql
-- ============================================
-- SETUP (run this first)
-- ============================================

CREATE TABLE accounts (
  id      INT PRIMARY KEY,
  balance DECIMAL(10,2)          -- PgSQL: NUMERIC(10,2)
);

INSERT INTO accounts VALUES (1, 1000.00), (2, 500.00);

-- ============================================
-- SOLUTION 1: Knex (JavaScript; run on MySQL via mysql2)
-- ============================================

-- const knex = require('knex')({ client: 'mysql2', connection: {...} });  // PgSQL: client 'pg'
--
-- async function transfer(from, to, amt, failAfterDebit) {
--   return knex.transaction(async (trx) => {
--     const [row] = await trx('accounts').where({ id: from }).forUpdate();   // SELECT ... FOR UPDATE
--     if (Number(row.balance) < amt) throw new Error('insufficient funds');
--     await trx('accounts').where({ id: from }).decrement('balance', amt);
--     if (failAfterDebit) throw new Error('simulated failure after debit');
--     await trx('accounts').where({ id: to }).increment('balance', amt);
--   }, { isolationLevel: 'serializable' });                                  // 2nd arg = config
-- }

-- ============================================
-- SOLUTION 2: Sequelize
-- ============================================

-- await sequelize.transaction(
--   { isolationLevel: Transaction.ISOLATION_LEVELS.READ_COMMITTED },
--   async (t) => {
--     await Account.findByPk(1, { transaction: t, lock: t.LOCK.UPDATE });   // FOR UPDATE
--     await Account.decrement('balance', { by: 100, where: { id: 1 }, transaction: t });
--   }
-- );

-- ============================================
-- SOLUTION 3: Prisma (NOT RUN here)
-- ============================================

-- await prisma.$transaction(async (tx) => {
--   const [acc] = await tx.$queryRaw`SELECT * FROM accounts WHERE id = 1 FOR UPDATE`;
--   await tx.accounts.update({ where: { id: 1 }, data: { balance: { decrement: 100 } } });
-- }, { isolationLevel: Prisma.TransactionIsolationLevel.Serializable, maxWait: 5000, timeout: 10000 });

-- ============================================
-- EXPECTED OUTPUT (real Knex run on MySQL 9.1.0; isolation read from information_schema.innodb_trx)
-- ============================================

-- transfer(1,2,100,false)   -> isolation in trx: SERIALIZABLE
--                              accounts: (1, 900.00), (2, 600.00)       committed
-- transfer(1,2,100,true)    -> caught: simulated failure after debit
--                              accounts: (1, 900.00), (2, 600.00)       debit rolled back
-- transfer(1,2,99999,false) -> caught: insufficient funds                nothing changed
-- Sequelize READ_COMMITTED  -> isolation in trx: READ COMMITTED
--                              throw new Error('boom') -> rolled back, balance unchanged

-- Equivalent raw SQL the drivers send:
-- SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;   -- applies to the NEXT transaction only
-- BEGIN;
-- SELECT * FROM accounts WHERE id = 1 FOR UPDATE;
-- UPDATE accounts SET balance = balance - 100 WHERE id = 1;
-- UPDATE accounts SET balance = balance + 100 WHERE id = 2;
-- COMMIT;
```

The library checks out one pooled connection, issues BEGIN, runs your callback, then COMMIT on success or ROLLBACK on a thrown error and returns the connection to the pool. The isolation option is sent as a one-shot SET TRANSACTION before BEGIN, so it never leaks to the next user of the connection.
हिंदी: Library एक connection लेकर BEGIN चलाती है, callback सफल तो COMMIT, error तो ROLLBACK; isolation सिर्फ उसी transaction पर लागू होता है।
