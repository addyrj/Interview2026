# Transactions Locking Q&A

## Important scenario Q&A

**Q. Two procedures deadlock occasionally. How do you fix the pattern?**

**A.** Collect deadlock graphs and identify resource order. Shorten transactions or use consistent ordering, then verify under contention.

## [Q117. ACID in SQL Server](../../sqlserver-practice/08-transactions-locking/117-acid-in-sql-server.md)

**Q.**

Explain Atomicity, Consistency, Isolation and Durability with a bank transfer, and say which SQL Server mechanism provides each one.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Accounts (
    AccountId INT           NOT NULL PRIMARY KEY,
    Owner     VARCHAR(50)   NOT NULL,
    Balance   DECIMAL(12,2) NOT NULL CONSTRAINT CK_Accounts_Balance CHECK (Balance >= 0)
);

INSERT INTO dbo.Accounts (AccountId, Owner, Balance) VALUES
  (1, 'Asha', 1000.00),
  (2, 'Ravi',  500.00);
GO

-- ============================================
-- A + D: transfer 300 from Asha to Ravi, atomically
-- ============================================

SET XACT_ABORT ON;
BEGIN TRANSACTION;
    UPDATE dbo.Accounts SET Balance = Balance - 300 WHERE AccountId = 1;
    UPDATE dbo.Accounts SET Balance = Balance + 300 WHERE AccountId = 2;
COMMIT TRANSACTION;           -- log record flushed to disk before COMMIT returns = Durable

SELECT AccountId, Owner, Balance FROM dbo.Accounts ORDER BY AccountId;
-- Result derived from equivalent statements on SQLite; not executed on SQL Server:
-- AccountId | Owner | Balance
-- 1         | Asha  | 700
-- 2         | Ravi  | 800

-- ============================================
-- C: the CHECK constraint rejects an invalid state, so the whole transaction rolls back
-- ============================================

BEGIN TRANSACTION;
    UPDATE dbo.Accounts SET Balance = Balance + 2000 WHERE AccountId = 2;
    UPDATE dbo.Accounts SET Balance = Balance - 2000 WHERE AccountId = 1;   -- violates CK_Accounts_Balance
COMMIT TRANSACTION;
-- The second UPDATE raises a constraint-violation error; with XACT_ABORT ON the whole transaction is rolled back.
-- Equivalent test on SQLite: error "CHECK constraint failed: Balance>=0", balances stay 700 / 800.
-- (SQL Server's exact error text/number not reproduced here.)

SELECT AccountId, Balance FROM dbo.Accounts ORDER BY AccountId;
-- AccountId | Balance
-- 1         | 700
-- 2         | 800

-- ============================================
-- I: isolation is chosen per session
-- ============================================

SET TRANSACTION ISOLATION LEVEL READ COMMITTED;   -- default; see Q119/Q120 for the others
```

Every change is first written to the transaction log (write-ahead logging); COMMIT waits for the log flush, so recovery can redo committed work and undo uncommitted work after a crash. Constraints are validated per statement, and an error plus rollback restores the previous state. Locks (or row versions) keep other sessions from reading uncommitted values.
हिंदी: पहले log में लिखा जाता है, फिर commit return होता है। Crash के बाद redo/undo से recovery होती है। Locks या row versions से isolation मिलता है।

## [Q118. BEGIN TRAN, COMMIT, ROLLBACK and XACT_ABORT](../../sqlserver-practice/08-transactions-locking/118-begin-tran-commit-rollback-and-xact-abort.md)

**Q.**

How do explicit transactions work in T-SQL? What does `@@TRANCOUNT` show for nested BEGIN TRAN, what does ROLLBACK do, and why do you need `SET XACT_ABORT ON`?

**A.** NOTE: not executed on SQL Server; behaviour per Microsoft docs. Outputs below are stated from documented semantics only.

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Payments (
    PaymentId  INT IDENTITY(1,1) PRIMARY KEY,
    OrderId    INT           NOT NULL,
    Amount     DECIMAL(10,2) NOT NULL CHECK (Amount > 0)
);
GO

-- ============================================
-- SOLUTION: the safe template
-- ============================================

SET XACT_ABORT ON;               -- any run-time error aborts and rolls back the transaction

BEGIN TRY
    BEGIN TRANSACTION;
        INSERT INTO dbo.Payments (OrderId, Amount) VALUES (1, 250.00);
        INSERT INTO dbo.Payments (OrderId, Amount) VALUES (1, -5.00);   -- fails the CHECK constraint
    COMMIT TRANSACTION;
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0
        ROLLBACK TRANSACTION;
    THROW;                       -- re-raise to the caller
END CATCH;

SELECT COUNT(*) AS PaymentRows FROM dbo.Payments;
-- Expected per documented behaviour: 0 (the first INSERT was rolled back too)

-- ============================================
-- @@TRANCOUNT with nested BEGIN TRAN
-- ============================================

BEGIN TRAN;                      -- @@TRANCOUNT = 1
    BEGIN TRAN;                  -- @@TRANCOUNT = 2 (still one physical transaction)
        SELECT @@TRANCOUNT AS DepthInside;     -- 2
    COMMIT;                      -- @@TRANCOUNT = 1 (nothing is committed yet!)
ROLLBACK;                        -- undoes ALL work, @@TRANCOUNT = 0
SELECT @@TRANCOUNT AS DepthAfter;              -- 0

-- ============================================
-- Check for an open transaction (e.g. in a CATCH block or a connection-pool cleanup)
-- ============================================

SELECT XACT_STATE() AS TxnState;
--  1 = active and committable, 0 = no transaction, -1 = doomed (only ROLLBACK is allowed)
```

Nested BEGIN TRAN only counts depth; a single ROLLBACK anywhere undoes the outermost transaction, while COMMIT only commits at depth 0. XACT_ABORT ON converts statement-level errors into transaction-level rollbacks, so no half-applied work remains. TRY...CATCH plus a guarded ROLLBACK handles the doomed-transaction case.
हिंदी: Nested BEGIN TRAN सिर्फ गिनती है। Rollback हमेशा पूरा undo करता है। XACT_ABORT ON से error पर आधा काम नहीं बचता।

## [Q119. Isolation Levels Overview](../../sqlserver-practice/08-transactions-locking/119-isolation-levels-overview.md)

**Q.**

List SQL Server's five isolation levels, which anomalies (dirty read, non-repeatable read, phantom) each one allows, and how to set them.

**A.** NOTE: table below is the documented behaviour (Microsoft docs); not executed on SQL Server.

```sql
-- ============================================
-- SETUP (for the examples)
-- ============================================

CREATE TABLE dbo.Inventory (
    ProductId INT PRIMARY KEY,
    Qty       INT NOT NULL
);
INSERT INTO dbo.Inventory (ProductId, Qty) VALUES (1, 10), (2, 5);
GO

-- ============================================
-- ANOMALY MATRIX (documented)
-- ============================================
-- Level                      | Dirty read | Non-repeatable read | Phantom | Mechanism
-- READ UNCOMMITTED           | possible   | possible            | possible| no shared locks (same as NOLOCK)
-- READ COMMITTED (default)   | no         | possible            | possible| shared locks released after read
--   + READ_COMMITTED_SNAPSHOT| no         | possible            | possible| row versions, readers do not block
-- REPEATABLE READ            | no         | no                  | possible| shared locks held to end of transaction
-- SNAPSHOT                   | no         | no                  | no      | row versions, needs ALLOW_SNAPSHOT_ISOLATION
-- SERIALIZABLE               | no         | no                  | no      | key-range locks

-- ============================================
-- SET THE LEVEL (per session / transaction)
-- ============================================

SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;
BEGIN TRANSACTION;
    SELECT Qty FROM dbo.Inventory WHERE ProductId = 1;   -- shared lock kept until COMMIT
    -- another session's UPDATE on ProductId = 1 now blocks until we finish
    SELECT Qty FROM dbo.Inventory WHERE ProductId = 1;   -- same value guaranteed
COMMIT TRANSACTION;

-- Check the current session level
SELECT CASE transaction_isolation_level
         WHEN 0 THEN 'Unspecified'
         WHEN 1 THEN 'ReadUncommitted'
         WHEN 2 THEN 'ReadCommitted'
         WHEN 3 THEN 'RepeatableRead'
         WHEN 4 THEN 'Serializable'
         WHEN 5 THEN 'Snapshot'
       END AS IsolationLevel
FROM sys.dm_exec_sessions
WHERE session_id = @@SPID;
-- Expected for a fresh connection: ReadCommitted

-- Per-table override with a hint:
SELECT Qty FROM dbo.Inventory WITH (HOLDLOCK) WHERE ProductId = 1;   -- = SERIALIZABLE for this table
```

Locking levels (REPEATABLE READ, SERIALIZABLE) keep shared or key-range locks to the end of the transaction, so other writers wait. Snapshot levels give each transaction a consistent view from row versions in tempdb (or the PVS with Accelerated Database Recovery), so readers and writers do not block each other. You choose between blocking and version storage cost.
हिंदी: Locking levels में lock अंत तक रखा जाता है, इसलिए writers रुकते हैं। Snapshot levels में row versions से consistent view मिलता है, blocking कम।

## [Q120. READ COMMITTED vs READ_COMMITTED_SNAPSHOT (RCSI)](../../sqlserver-practice/08-transactions-locking/120-read-committed-vs-read-committed-snapshot.md)

**Q.**

Readers are blocked by an open UPDATE transaction. What is the difference between the default READ COMMITTED and READ_COMMITTED_SNAPSHOT, how do you turn it on, and what are the costs?

**A.** NOTE: not executed on SQL Server (two concurrent sessions needed); timeline below is documented behaviour.

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Products (
    ProductId INT PRIMARY KEY,
    Name      VARCHAR(50)   NOT NULL,
    Price     DECIMAL(10,2) NOT NULL
);
INSERT INTO dbo.Products (ProductId, Name, Price) VALUES (1, 'Keyboard', 50.00);
GO

-- ============================================
-- TIMELINE (two sessions)
-- ============================================
-- Session A:  BEGIN TRAN; UPDATE dbo.Products SET Price = 60 WHERE ProductId = 1;   -- X lock, not committed
-- Session B:  SELECT Price FROM dbo.Products WHERE ProductId = 1;
--
--   Default READ COMMITTED : B waits (blocked) until A commits or rolls back
--   RCSI ON                : B returns 50.00 immediately (last committed value)
--
-- Session A:  COMMIT;
-- Session B:  SELECT again -> 60.00 in both modes (RCSI is statement-level, not transaction-level)

-- ============================================
-- ENABLE RCSI
-- ============================================

-- Needs exclusive access for the moment of the change; ROLLBACK IMMEDIATE kicks other sessions out.
ALTER DATABASE ShopDb SET READ_COMMITTED_SNAPSHOT ON WITH ROLLBACK IMMEDIATE;

-- Verify
SELECT name, is_read_committed_snapshot_on, snapshot_isolation_state_desc
FROM sys.databases
WHERE name = 'ShopDb';
-- Expect is_read_committed_snapshot_on = 1 after the change.

-- ============================================
-- COSTS
-- ============================================
-- * Row versions are kept (tempdb, or the persistent version store with Accelerated Database Recovery)
-- * Each modified row gets 14 extra bytes of versioning info
-- * Long-running open transactions make the version store grow
-- * Writers still block writers (update conflicts are not detected in RCSI - last writer wins after the lock)

-- Opt a single query out and force the old locking read:
SELECT Price FROM dbo.Products WITH (READCOMMITTEDLOCK) WHERE ProductId = 1;
```

With RCSI each statement sees the data as of the statement start, built from row versions kept for modified rows. The shared-lock requirement for reads disappears, which removes most reader-writer blocking and many deadlocks without changing application code. The price is version store space and slightly more IO/CPU for writes.
हिंदी: हर statement अपने शुरू होने के समय का committed data देखता है। Shared lock की ज़रूरत नहीं, इसलिए reader-writer blocking खत्म। कीमत: version store की जगह।

## [Q121. SNAPSHOT Isolation](../../sqlserver-practice/08-transactions-locking/121-snapshot-isolation.md)

**Q.**

What is SNAPSHOT isolation, how is it enabled, how does it differ from RCSI, and what is an update conflict?

**A.** NOTE: not executed on SQL Server (needs two sessions); behaviour per Microsoft docs. The error number for an update conflict is deliberately not quoted here.

```sql
-- ============================================
-- SETUP
-- ============================================

ALTER DATABASE ShopDb SET ALLOW_SNAPSHOT_ISOLATION ON;
GO

USE ShopDb;
GO

CREATE TABLE dbo.Inventory (
    ProductId INT PRIMARY KEY,
    Qty       INT NOT NULL
);
INSERT INTO dbo.Inventory (ProductId, Qty) VALUES (1, 10);
GO

-- ============================================
-- TIMELINE
-- ============================================
-- Session A:
SET TRANSACTION ISOLATION LEVEL SNAPSHOT;
BEGIN TRANSACTION;
    SELECT Qty FROM dbo.Inventory WHERE ProductId = 1;      -- 10 (snapshot taken at first data access)

-- Session B (autocommit):
--   UPDATE dbo.Inventory SET Qty = 7 WHERE ProductId = 1;   -- commits

-- Session A (continued):
    SELECT Qty FROM dbo.Inventory WHERE ProductId = 1;      -- still 10 (repeatable, no blocking)

    UPDATE dbo.Inventory SET Qty = Qty - 1 WHERE ProductId = 1;
    -- Row was changed by a transaction that committed after A's snapshot started:
    -- SQL Server raises an update-conflict error and A's transaction is aborted. Retry from the start.
COMMIT TRANSACTION;

-- ============================================
-- SNAPSHOT vs RCSI
-- ============================================
-- Feature                    | READ_COMMITTED_SNAPSHOT        | SNAPSHOT
-- Consistency                | per statement                  | per transaction
-- Enable                     | database option, changes the   | ALLOW_SNAPSHOT_ISOLATION + the session
--                            | default behaviour automatically| must SET the level explicitly
-- Update-conflict detection  | no                             | yes
-- Phantoms / non-repeatable  | possible                       | not possible

-- Retry pattern for the conflict (application side or T-SQL): catch the error, ROLLBACK, re-run the transaction.
```

At first data access the transaction is stamped with a sequence number and only reads versions at or before it. Writers still take exclusive locks; when a writer finds a newer committed version of a row than its snapshot, the engine aborts it to avoid a lost update. That is why SNAPSHOT is "optimistic" and needs retry logic.
हिंदी: Transaction शुरू होने पर एक snapshot number मिलता है, उसके बाद की changes नहीं दिखतीं। नई committed version मिले तो update fail होता है, इसलिए retry logic चाहिए।

## [Q122. Locks — Shared, Exclusive, Update, Intent](../../sqlserver-practice/08-transactions-locking/122-locks-shared-exclusive-update-intent.md)

**Q.**

Explain S, X, U and intent locks (IS, IX), lock granularity (row, page, table), compatibility, and how you inspect current locks.

**A.** NOTE: not executed on SQL Server; behaviour per Microsoft docs. The DMV columns used (resource_type, request_mode, request_status, request_session_id) are documented ones; no sample rows are shown.

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Customers (
    CustomerId INT PRIMARY KEY,
    Name       VARCHAR(50) NOT NULL,
    City       VARCHAR(50) NOT NULL
);
INSERT INTO dbo.Customers (CustomerId, Name, City) VALUES
  (1, 'Asha', 'Pune'), (2, 'Ravi', 'Delhi'), (3, 'Meera', 'Mumbai');
GO

-- ============================================
-- COMPATIBILITY (documented, requested mode vs granted mode)
-- ============================================
--        | granted IS | IX | S  | U  | X
-- req IS |    yes     | yes| yes| yes| no
-- req IX |    yes     | yes| no | no | no
-- req S  |    yes     | no | yes| yes| no
-- req U  |    yes     | no | yes| no | no
-- req X  |    no      | no | no | no | no

-- ============================================
-- WHAT A SINGLE-ROW UPDATE LOCKS (conceptually)
-- ============================================
-- IX on the table  ->  IX on the page  ->  X on the key (row)
-- A second session updating a different row: IX + IX compatible, different keys -> no blocking.

-- ============================================
-- LOOK AT LOCKS HELD BY OPEN TRANSACTIONS
-- ============================================

BEGIN TRANSACTION;
    UPDATE dbo.Customers SET City = 'Bengaluru' WHERE CustomerId = 1;

    SELECT request_session_id, resource_type, request_mode, request_status
    FROM sys.dm_tran_locks
    WHERE resource_database_id = DB_ID()
      AND request_session_id = @@SPID;
    -- Expect (per docs): an OBJECT lock in IX mode, a PAGE lock in IX mode and a KEY lock in X mode,
    -- all with request_status GRANT.
ROLLBACK TRANSACTION;

-- ============================================
-- Why U locks exist
-- ============================================
-- Two sessions both do: SELECT (S lock) ... then UPDATE (needs X) -> each waits for the other's S -> deadlock.
-- UPDLOCK takes U instead: only one session can hold U on the row, so the second waits at the read, no cycle.

BEGIN TRANSACTION;
    SELECT Name, City FROM dbo.Customers WITH (UPDLOCK) WHERE CustomerId = 2;
    UPDATE dbo.Customers SET City = 'Chennai' WHERE CustomerId = 2;
COMMIT TRANSACTION;

-- ============================================
-- Lock escalation: ~5,000 locks on one object in a statement can escalate row/page locks to a table lock
-- ============================================
ALTER TABLE dbo.Customers SET (LOCK_ESCALATION = AUTO);   -- options: TABLE (default), AUTO, DISABLE
```

Intent locks let the engine check for conflicts at table level without scanning every row lock. U locks are asymmetric (compatible with S, not with another U) so two read-then-update transactions serialize safely. Locks are held until the end of the transaction for writes, which is why short transactions matter.
हिंदी: Intent locks से table level पर conflict जल्दी पता चलता है। U lock दो read-then-update transactions को serialize करता है। Write locks transaction के अंत तक रहते हैं।

## [Q123. Blocking vs Deadlock — How to Detect](../../sqlserver-practice/08-transactions-locking/123-blocking-vs-deadlock-how-to-detect.md)

**Q.**

The API is timing out. How do you tell blocking from a deadlock, find the head blocker, and see what it is running?

**A.** NOTE: not executed on SQL Server (needs concurrent sessions); DMV and column names are documented ones, no sample rows are shown.

```sql
-- ============================================
-- SETUP (to reproduce blocking manually)
-- ============================================

CREATE TABLE dbo.Orders (
    OrderId INT PRIMARY KEY,
    Status  VARCHAR(20) NOT NULL
);
INSERT INTO dbo.Orders (OrderId, Status) VALUES (1, 'Pending'), (2, 'Pending');
GO

-- Session 1 (leave open):
--   BEGIN TRAN; UPDATE dbo.Orders SET Status = 'Shipped' WHERE OrderId = 1;
-- Session 2 (hangs = blocked):
--   SELECT Status FROM dbo.Orders WHERE OrderId = 1;     -- (under default READ COMMITTED)

-- ============================================
-- STEP 1: who is blocked and by whom
-- ============================================

SELECT
    r.session_id,
    r.blocking_session_id,
    r.wait_type,
    r.wait_time,                 -- milliseconds
    r.status,
    DB_NAME(r.database_id)       AS database_name,
    t.text                       AS running_sql
FROM sys.dm_exec_requests AS r
OUTER APPLY sys.dm_exec_sql_text(r.sql_handle) AS t
WHERE r.blocking_session_id <> 0;

-- ============================================
-- STEP 2: find the head blocker (blocks others but is not blocked itself)
-- ============================================

SELECT DISTINCT r.blocking_session_id AS head_blocker
FROM sys.dm_exec_requests AS r
WHERE r.blocking_session_id <> 0
  AND r.blocking_session_id NOT IN (SELECT session_id FROM sys.dm_exec_requests WHERE blocking_session_id <> 0);

-- What is the head blocker doing? (it may be sleeping with an open transaction)
SELECT s.session_id, s.status, s.login_name, s.host_name, s.program_name, s.open_transaction_count
FROM sys.dm_exec_sessions AS s
WHERE s.session_id = 55;          -- replace with the id found above

-- Quick legacy view: EXEC sp_who2;   (BlkBy column)

-- ============================================
-- STEP 3: deadlocks are different - they resolve themselves
-- ============================================
-- * Victim gets error 1205 and its transaction is rolled back
-- * Evidence: system_health xml_deadlock_report (see Q116)
-- Blocking symptom : many sessions with the same blocking_session_id, wait_type LCK_M_* (e.g. LCK_M_S, LCK_M_X)
-- Deadlock symptom : sporadic 1205 errors in the application log, no long-lasting wait

-- ============================================
-- Resolve (last resort): KILL the head blocker - rolls back its work
-- ============================================
-- KILL 55;
```

`blocking_session_id` in sys.dm_exec_requests gives the wait chain; following it to a session that is not itself blocked finds the root. A sleeping session with an open transaction (open_transaction_count > 0) is the typical culprit: the app forgot to commit. Deadlocks leave a trace in Extended Events instead of a persistent wait.
हिंदी: blocking_session_id से chain मिलती है, जो खुद blocked नहीं है वह head blocker है। अक्सर कोई session transaction खुली छोड़कर बैठा होता है।

## [Q124. Deadlock Prevention Patterns](../../sqlserver-practice/08-transactions-locking/124-deadlock-prevention-patterns.md)

**Q.**

Two transfers run at the same time: A to B and B to A. They deadlock. Show the cause and the prevention patterns: consistent ordering, short transactions, indexes, UPDLOCK, RCSI and retry.

**A.** NOTE: the deadlock itself is not executed (needs two sessions on SQL Server); the final balances below are hand-checked arithmetic (1000-300+100, 500+300-100), not an engine result.

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Accounts (
    AccountId INT           NOT NULL PRIMARY KEY,
    Owner     VARCHAR(50)   NOT NULL,
    Balance   DECIMAL(12,2) NOT NULL CHECK (Balance >= 0)
);
INSERT INTO dbo.Accounts (AccountId, Owner, Balance) VALUES (1, 'Asha', 1000), (2, 'Ravi', 500);
GO

-- ============================================
-- THE DEADLOCK (opposite order)
-- ============================================
-- T1: UPDATE ... WHERE AccountId = 1   (X on 1)      T2: UPDATE ... WHERE AccountId = 2   (X on 2)
-- T1: UPDATE ... WHERE AccountId = 2   (waits for T2)  T2: UPDATE ... WHERE AccountId = 1   (waits for T1)
-- -> cycle; SQL Server picks a victim (error 1205).

-- ============================================
-- PATTERN 1: consistent lock order - always lock the lower AccountId first
-- ============================================

CREATE PROCEDURE dbo.TransferMoney
    @FromId INT, @ToId INT, @Amount DECIMAL(12,2)
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @First INT  = CASE WHEN @FromId < @ToId THEN @FromId ELSE @ToId END;
    DECLARE @Second INT = CASE WHEN @FromId < @ToId THEN @ToId   ELSE @FromId END;

    BEGIN TRANSACTION;
        -- Touch rows in ascending id order regardless of transfer direction
        SELECT AccountId FROM dbo.Accounts WITH (UPDLOCK, ROWLOCK) WHERE AccountId = @First;
        SELECT AccountId FROM dbo.Accounts WITH (UPDLOCK, ROWLOCK) WHERE AccountId = @Second;

        UPDATE dbo.Accounts SET Balance = Balance - @Amount WHERE AccountId = @FromId;
        UPDATE dbo.Accounts SET Balance = Balance + @Amount WHERE AccountId = @ToId;
    COMMIT TRANSACTION;
END;
GO

EXEC dbo.TransferMoney @FromId = 1, @ToId = 2, @Amount = 300;
EXEC dbo.TransferMoney @FromId = 2, @ToId = 1, @Amount = 100;   -- same lock order, no cycle
GO

SELECT AccountId, Balance FROM dbo.Accounts ORDER BY AccountId;
-- Hand-checked; not executed on SQL Server:
-- AccountId | Balance
-- 1         | 800
-- 2         | 700

-- ============================================
-- PATTERN 2-5 (summary)
-- ============================================
-- 2. Keep transactions short: no user input, no HTTP calls, no big loops inside BEGIN TRAN
-- 3. Index the predicates (Q116): fewer rows scanned = fewer locks
-- 4. UPDLOCK on read-then-update to avoid S->X conversion deadlocks (Q122)
-- 5. RCSI for reader/writer deadlocks (Q120); retry on 1205 as safety net (Q130)
-- Optional: SET DEADLOCK_PRIORITY LOW; for background jobs so they become the victim, not the user request.
```

With a global ordering rule a cycle cannot form: whoever gets the lower id first makes the other wait, and the waiter holds nothing the first needs. UPDLOCK makes the "reserve" step explicit. Shorter transactions reduce the window in which a conflict can occur at all.
हिंदी: Global order हो तो चक्र बन ही नहीं सकता। UPDLOCK से पहले ही row reserve हो जाती है। छोटा transaction = conflict का समय कम।

## [Q125. Lock Hints — NOLOCK Dangers, UPDLOCK, READPAST](../../sqlserver-practice/08-transactions-locking/125-lock-hints-nolock-dangers-updlock-readpast.md)

**Q.**

What do `NOLOCK`, `UPDLOCK`, `HOLDLOCK`, `ROWLOCK`, `XLOCK` and `READPAST` do? Why is NOLOCK dangerous, and what are the safer alternatives?

**A.** NOTE: lock behaviour not executed on SQL Server; behaviour per Microsoft docs.

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.Orders (
    OrderId    INT PRIMARY KEY,
    CustomerId INT           NOT NULL,
    Status     VARCHAR(20)   NOT NULL,
    Amount     DECIMAL(10,2) NOT NULL
);
INSERT INTO dbo.Orders (OrderId, CustomerId, Status, Amount) VALUES
  (1, 10, 'Pending', 100), (2, 11, 'Pending', 200), (3, 12, 'Shipped', 300);
GO

-- ============================================
-- NOLOCK DANGERS
-- ============================================
SELECT SUM(Amount) FROM dbo.Orders WITH (NOLOCK);
-- 1. Dirty read: sees an UPDATE that is later rolled back
-- 2. Missing/duplicate rows: a page split during the scan can make rows be skipped or read twice
-- 3. Can fail with an error about data movement in some cases (allocation-order scan)
-- 4. Not a "free speed-up": under RCSI (Q120) readers do not block anyway, so use that instead.
-- Acceptable only for rough monitoring counts where wrong numbers are fine.

-- ============================================
-- UPDLOCK: safe read-then-write on one row
-- ============================================
BEGIN TRANSACTION;
    SELECT Status FROM dbo.Orders WITH (UPDLOCK, ROWLOCK) WHERE OrderId = 1;   -- reserve the row
    UPDATE dbo.Orders SET Status = 'Processing' WHERE OrderId = 1 AND Status = 'Pending';
COMMIT TRANSACTION;

-- ============================================
-- HOLDLOCK (= SERIALIZABLE): protect "insert if not exists" from races
-- ============================================
BEGIN TRANSACTION;
    IF NOT EXISTS (SELECT 1 FROM dbo.Orders WITH (UPDLOCK, HOLDLOCK) WHERE OrderId = 4)
        INSERT INTO dbo.Orders (OrderId, CustomerId, Status, Amount) VALUES (4, 13, 'Pending', 50);
COMMIT TRANSACTION;
-- Range lock stops another session inserting OrderId = 4 between the check and the insert.

-- ============================================
-- READPAST: skip locked rows instead of waiting (queue pattern, see Q126)
-- ============================================
SELECT TOP (1) OrderId FROM dbo.Orders WITH (READPAST, UPDLOCK) WHERE Status = 'Pending' ORDER BY OrderId;

-- ============================================
-- Others
-- ============================================
-- ROWLOCK  : prefer row-level locks (can raise total lock count and escalation risk)
-- TABLOCKX : exclusive table lock (bulk loads, maintenance)
-- XLOCK    : take exclusive locks on read
-- READCOMMITTEDLOCK : force locking read even when RCSI is on
```

Lock hints change which lock mode and how long it is held for that table in that statement. UPDLOCK + HOLDLOCK make a check-then-insert atomic; READPAST turns "wait" into "skip". NOLOCK skips locking entirely, which is why correctness guarantees disappear.
हिंदी: Hint बताता है कौन सा lock और कितनी देर। UPDLOCK+HOLDLOCK से check-then-insert atomic होता है। NOLOCK में correctness की guarantee ही खत्म।

## [Q126. Queue Processing with READPAST](../../sqlserver-practice/08-transactions-locking/126-queue-processing-with-readpast.md)

**Q.**

Several worker processes pull jobs from a `JobQueue` table. How do you let each worker claim different jobs without blocking each other or processing a job twice, using `READPAST`, `UPDLOCK` and `OUTPUT`?

**A.** NOTE: not executed on SQL Server (concurrency + OUTPUT). The claim logic (oldest 2 pending rows, then status change) was checked with SQLite using LIMIT; READPAST skip behaviour is per Microsoft docs.

```sql
-- ============================================
-- SETUP
-- ============================================

CREATE TABLE dbo.JobQueue (
    JobId     INT IDENTITY(1,1) PRIMARY KEY,
    Payload   VARCHAR(100) NOT NULL,
    Status    VARCHAR(20)  NOT NULL DEFAULT 'Pending',
    CreatedAt DATETIME2    NOT NULL DEFAULT SYSUTCDATETIME()
);
CREATE INDEX IX_JobQueue_Status_JobId ON dbo.JobQueue (Status, JobId);   -- worker seeks, not scans
GO

INSERT INTO dbo.JobQueue (Payload, Status) VALUES
  ('email-1', 'Pending'),
  ('email-2', 'Pending'),
  ('email-3', 'Pending'),
  ('email-4', 'Done'),
  ('email-5', 'Pending');
GO

-- ============================================
-- SOLUTION: claim up to 2 jobs atomically
-- ============================================

CREATE PROCEDURE dbo.ClaimJobs
    @BatchSize INT = 2
AS
BEGIN
    SET NOCOUNT ON;

    ;WITH NextJobs AS (
        SELECT TOP (@BatchSize) JobId, Payload, Status
        FROM dbo.JobQueue WITH (ROWLOCK, READPAST, UPDLOCK)
        WHERE Status = 'Pending'
        ORDER BY JobId
    )
    UPDATE NextJobs
    SET Status = 'Processing'
    OUTPUT inserted.JobId, inserted.Payload;
END;
GO

EXEC dbo.ClaimJobs @BatchSize = 2;
-- Expected (worker 1, equivalent query on SQLite; not executed on SQL Server):
-- JobId | Payload
-- 1     | email-1
-- 2     | email-2

EXEC dbo.ClaimJobs @BatchSize = 2;   -- a second worker, even while the first transaction is still open
-- Expected: next unlocked pending rows
-- JobId | Payload
-- 3     | email-3
-- 5     | email-5

SELECT JobId, Status FROM dbo.JobQueue ORDER BY JobId;
-- JobId | Status
-- 1     | Processing
-- 2     | Processing
-- 3     | Processing   (after the second claim)
-- 4     | Done
-- 5     | Processing   (after the second claim)

-- When a worker finishes:
UPDATE dbo.JobQueue SET Status = 'Done' WHERE JobId = 1;
```

Selecting and updating in one statement means a row is claimed under a single lock, so two workers cannot both read it as Pending. READPAST makes a worker skip rows locked by others instead of waiting, and the (Status, JobId) index lets each claim seek instead of scan. OUTPUT returns exactly the claimed rows without a second query.
हिंदी: Select और update एक ही statement में, इसलिए दो workers एक job नहीं ले सकते। READPAST locked rows skip करता है। OUTPUT से claimed rows सीधे मिल जाते हैं।

## [Q127. Optimistic Concurrency with rowversion](../../sqlserver-practice/08-transactions-locking/127-optimistic-concurrency-rowversion.md)

**Q.**

Two users open the same Product in an admin screen and both press Save. The second save must NOT silently overwrite the first. Implement optimistic concurrency with a `rowversion` column and show the UPDATE, the stored procedure, and the Node.js `mssql` call that returns HTTP 409 on conflict.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Products (
  ProductId INT IDENTITY(1,1) PRIMARY KEY,
  Name      NVARCHAR(100) NOT NULL,
  Price     DECIMAL(10,2) NOT NULL,
  RowVer    ROWVERSION                -- auto-maintained, never insert/update it
);

INSERT INTO dbo.Products (Name, Price)
VALUES (N'Keyboard', 49.99), (N'Mouse', 19.99);
GO

-- ============================================
-- SOLUTION: stored procedure with version check
-- ============================================
CREATE OR ALTER PROCEDURE dbo.usp_UpdateProductPrice   -- CREATE OR ALTER: SQL Server 2016 SP1+
  @ProductId INT,
  @Price     DECIMAL(10,2),
  @RowVer    BINARY(8)
AS
BEGIN
  SET NOCOUNT ON;

  UPDATE dbo.Products
  SET    Price = @Price
  WHERE  ProductId = @ProductId
    AND  RowVer    = @RowVer;          -- the optimistic check

  IF @@ROWCOUNT = 0
  BEGIN
    -- row deleted OR changed by someone else
    THROW 50001, 'Concurrency conflict: the product was modified by another user.', 1;
  END

  SELECT ProductId, Name, Price, RowVer FROM dbo.Products WHERE ProductId = @ProductId;
END;
GO

-- Session A and B both read the row first:
DECLARE @v BINARY(8) = (SELECT RowVer FROM dbo.Products WHERE ProductId = 1);
EXEC dbo.usp_UpdateProductPrice @ProductId = 1, @Price = 59.99, @RowVer = @v;  -- A wins
EXEC dbo.usp_UpdateProductPrice @ProductId = 1, @Price = 39.99, @RowVer = @v;  -- B uses stale @v -> THROW 50001
```

```js
// Node.js (mssql) - map conflict to HTTP 409
const r = await pool.request()
  .input('ProductId', sql.Int, id)
  .input('Price', sql.Decimal(10, 2), price)
  .input('RowVer', sql.VarBinary(8), Buffer.from(rowVerHex, 'hex'))  // rowversion comes back as Buffer
  .execute('dbo.usp_UpdateProductPrice')
  .catch(e => { if (e.number === 50001) return null; throw e; });
if (!r) return res.status(409).json({ error: 'Modified by another user, reload' });
```

```sql
-- EXPECTED OUTPUT (rowversion values are opaque binaries, so only the logic is shown)
-- Result derived from equivalent query on SQLite using an INTEGER version column; not executed on SQL Server.
-- Equivalent: UPDATE ... SET Price=59.99, RowVer=RowVer+1 WHERE ProductId=1 AND RowVer=1
--   Session A: 1 row affected  -> row becomes (1, 'Keyboard', 59.99, RowVer=2)
--   Session B (stale RowVer=1): 0 rows affected -> app raises conflict
-- On SQL Server, B gets error 50001 from the THROW above (custom number >= 50000).
```

No locks are held while the user thinks; the check happens atomically inside the UPDATE, so lost updates are impossible. Only the first writer matches the old RowVer; the second matches zero rows.
हिंदी: Lock नहीं रखते, बस UPDATE के अंदर ही version check होता है। पहला writer जीतता है, दूसरे का WHERE match नहीं करता।

## [Q128. Savepoints and Nested Transactions](../../sqlserver-practice/08-transactions-locking/128-savepoints-nested-transactions.md)

**Q.**

Insert an Order, then try to insert its optional OrderItems; if the items part fails, keep the order and undo only the items. Also explain what `@@TRANCOUNT` does when a procedure calls another procedure that has its own BEGIN TRAN, and why "nested transactions" are not real.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Orders (
  OrderId    INT IDENTITY(1,1) PRIMARY KEY,
  CustomerId INT NOT NULL,
  Total      DECIMAL(10,2) NOT NULL
);
CREATE TABLE dbo.OrderItems (
  ItemId  INT IDENTITY(1,1) PRIMARY KEY,
  OrderId INT NOT NULL REFERENCES dbo.Orders(OrderId),
  Sku     VARCHAR(20) NOT NULL,
  Qty     INT NOT NULL CHECK (Qty > 0)
);
GO

-- ============================================
-- SOLUTION: savepoint inside one transaction
-- ============================================
SET XACT_ABORT OFF;   -- with ON, any runtime error dooms the whole transaction, savepoint cannot help
BEGIN TRANSACTION;
  INSERT INTO dbo.Orders (CustomerId, Total) VALUES (10, 100.00);
  DECLARE @OrderId INT = SCOPE_IDENTITY();

  SAVE TRANSACTION sp_items;
  BEGIN TRY
    INSERT INTO dbo.OrderItems (OrderId, Sku, Qty) VALUES (@OrderId, 'SKU-A', 0);  -- violates CHECK
  END TRY
  BEGIN CATCH
    IF XACT_STATE() = 1                       -- 1 = still committable
      ROLLBACK TRANSACTION sp_items;          -- undo ONLY the items
  END CATCH;

  INSERT INTO dbo.OrderItems (OrderId, Sku, Qty) VALUES (@OrderId, 'SKU-B', 1);
COMMIT TRANSACTION;

SELECT * FROM dbo.Orders;  SELECT * FROM dbo.OrderItems;
GO

-- ============================================
-- NESTED "TRANSACTIONS" and @@TRANCOUNT
-- ============================================
BEGIN TRAN;            -- @@TRANCOUNT = 1
  BEGIN TRAN;          -- @@TRANCOUNT = 2  (not a new transaction!)
  COMMIT;              -- @@TRANCOUNT = 1  (nothing is committed yet)
ROLLBACK;              -- @@TRANCOUNT = 0  (everything rolled back, even the "committed" inner)
```

```sql
-- EXPECTED OUTPUT
-- Savepoint logic result derived from equivalent SAVEPOINT / ROLLBACK TO on SQLite; not executed on SQL Server.
-- Orders:     OrderId=1, CustomerId=10, Total=100.0   (order kept)
-- OrderItems: ItemId=2 (SQLite numbering; SQL Server IDENTITY would show 1 or 2: a rolled-back
--             insert still consumes the identity value), OrderId=1, Sku='SKU-B', Qty=1
-- SKU-A row is gone (rolled back to the savepoint).
-- @@TRANCOUNT behaviour per Microsoft docs; not executed.
```

A savepoint records a position in the log, so rolling back to it undoes later work but leaves the transaction open for more work and a final COMMIT. SQL Server has a single physical transaction; `@@TRANCOUNT` is just a nesting counter, and only the outermost COMMIT makes data durable.
हिंदी: Savepoint तक rollback करने पर transaction खुली रहती है। असली transaction एक ही होती है, सिर्फ़ सबसे बाहरी COMMIT ही data को पक्का करता है।

## [Q129. Distributed Transactions (MSDTC) Concepts](../../sqlserver-practice/08-transactions-locking/129-distributed-transactions-msdtc.md)

**Q.**

An order must be written to the `Orders` database on server A and a ledger row to the `Billing` database on server B atomically. What is a distributed transaction, what is MSDTC, what does two-phase commit do, why is it a poor default in Azure SQL and microservices, and what do you use instead?

**A.**

```sql
-- ============================================
-- SETUP: linked server pointing at the second instance (names are examples)
-- ============================================
-- EXEC sp_addlinkedserver @server = N'BILLSRV', @srvproduct = N'', @provider = N'MSOLEDBSQL', @datasrc = N'billing.contoso.local';
-- EXEC sp_serveroption N'BILLSRV', N'rpc out', N'true';

-- ============================================
-- SOLUTION 1: explicit distributed transaction
-- ============================================
SET XACT_ABORT ON;               -- REQUIRED for remote modifications inside a distributed tran
BEGIN DISTRIBUTED TRANSACTION;   -- escalates the tran to MSDTC
  INSERT INTO dbo.Orders (CustomerId, Total) VALUES (10, 100.00);
  INSERT INTO BILLSRV.Billing.dbo.Ledger (CustomerId, Amount) VALUES (10, 100.00);
COMMIT TRANSACTION;              -- MSDTC: phase 1 PREPARE on both, phase 2 COMMIT on both

-- Note: a plain BEGIN TRAN that touches a linked server with XACT_ABORT ON is
-- promoted to a distributed transaction automatically.

-- ============================================
-- How to see it (DMV exists, output not reproduced here)
-- ============================================
-- SELECT * FROM sys.dm_tran_active_transactions;
```

```sql
-- EXPECTED OUTPUT
-- No engine available here supports linked servers or MSDTC; not executed on SQL Server.
-- Documented behaviour: both inserts become visible together on COMMIT, or neither on failure.
-- If MSDTC is unreachable the statement fails at BEGIN DISTRIBUTED TRANSACTION / first remote
-- statement with an error (exact number not asserted here).
```

**Two-phase commit in one glance**
```
Coordinator -> A,B : PREPARE   (each flushes log, votes yes/no, keeps locks)
Coordinator -> A,B : COMMIT    (only if all voted yes; otherwise ROLLBACK)
Risk: if coordinator dies between phases, participants stay "in doubt" holding locks.
```

Prepare makes every participant promise it can commit; only then does the coordinator log the decision and send commit. This gives atomicity across servers at the cost of extra round trips, longer locking and an availability dependency on the coordinator.
हिंदी: पहले सब "हाँ" बोलते हैं (prepare), फिर coordinator commit का आदेश देता है। इसकी कीमत है ज़्यादा latency और locks।

## [Q130. Retry Logic for Deadlock Victims (Error 1205)](../../sqlserver-practice/08-transactions-locking/130-retry-logic-deadlock-victims-1205.md)

**Q.**

Under load, `usp_TransferFunds` occasionally fails with "Transaction was deadlocked ... chosen as the deadlock victim" (error 1205). Write retry logic in T-SQL and in Node.js so the caller transparently retries a limited number of times.

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
CREATE TABLE dbo.Accounts (
  AccountId INT PRIMARY KEY,
  Balance   DECIMAL(12,2) NOT NULL CHECK (Balance >= 0)
);
INSERT INTO dbo.Accounts VALUES (1, 1000.00), (2, 500.00);
GO

CREATE OR ALTER PROCEDURE dbo.usp_TransferFunds
  @From INT, @To INT, @Amount DECIMAL(12,2)
AS
BEGIN
  SET NOCOUNT ON; SET XACT_ABORT ON;
  BEGIN TRAN;
    UPDATE dbo.Accounts SET Balance = Balance - @Amount WHERE AccountId = @From;
    UPDATE dbo.Accounts SET Balance = Balance + @Amount WHERE AccountId = @To;
  COMMIT;
END;
GO

-- ============================================
-- SOLUTION: T-SQL retry wrapper
-- ============================================
CREATE OR ALTER PROCEDURE dbo.usp_TransferFunds_Retry
  @From INT, @To INT, @Amount DECIMAL(12,2)
AS
BEGIN
  SET NOCOUNT ON;
  DECLARE @try INT = 1, @max INT = 3, @delay CHAR(12);

  WHILE @try <= @max
  BEGIN
    BEGIN TRY
      EXEC dbo.usp_TransferFunds @From, @To, @Amount;
      RETURN 0;                                   -- success
    END TRY
    BEGIN CATCH
      IF XACT_STATE() <> 0 ROLLBACK;              -- make sure nothing is left open

      IF ERROR_NUMBER() = 1205 AND @try < @max    -- deadlock victim -> retry
      BEGIN
        SET @try += 1;
        -- 50-250 ms jitter so both sessions do not collide again
        SET @delay = '00:00:00.' + RIGHT('000' + CAST(50 + ABS(CHECKSUM(NEWID())) % 200 AS VARCHAR(3)), 3);
        WAITFOR DELAY @delay;
      END
      ELSE
        THROW;                                    -- other errors or retries exhausted
    END CATCH
  END
END;
GO

EXEC dbo.usp_TransferFunds_Retry @From = 1, @To = 2, @Amount = 100.00;
```

```js
// Node.js (mssql): retry on 1205 (and optionally transient Azure errors 40613, 40501, 49918)
async function withRetry(fn, max = 3) {
  for (let attempt = 1; ; attempt++) {
    try { return await fn(); }
    catch (e) {
      const retryable = e.number === 1205 || (e.originalError && e.originalError.number === 1205);
      if (!retryable || attempt >= max) throw e;
      await new Promise(r => setTimeout(r, 50 * attempt + Math.random() * 100));
    }
  }
}
await withRetry(() => pool.request()
  .input('From', sql.Int, 1).input('To', sql.Int, 2).input('Amount', sql.Decimal(12,2), 100)
  .execute('dbo.usp_TransferFunds'));
```

```sql
-- EXPECTED OUTPUT
-- Deadlocks cannot be reproduced on a single connection; not executed on SQL Server.
-- Balances after a successful transfer of 100.00 (hand-checked): AccountId 1 = 900.00, AccountId 2 = 600.00
-- If 1205 hits the first attempt the whole transaction was rolled back, so the retry applies the
-- transfer exactly once.
```

The victim's transaction is fully rolled back, so re-running the unit of work cannot double-apply it. Jitter breaks symmetry, and the retry cap prevents infinite loops during a real design-level deadlock.
हिंदी: Victim का transaction पूरा rollback हो चुका होता है, इसलिए दोबारा चलाने से दो बार apply नहीं होगा। Jitter से दोनों session फिर नहीं टकराते।

## [Q131. Transaction Log and Recovery Models](../../sqlserver-practice/08-transactions-locking/131-transaction-log-recovery-models.md)

**Q.**

The `.ldf` file of the Orders database has grown to 200 GB although data is 20 GB. Explain how the transaction log works, the three recovery models, why the log may not truncate, and how you diagnose and fix it.

**A.**

```sql
-- ============================================
-- SOLUTION: diagnose first
-- ============================================
-- 1) Which recovery model, and why can't the log truncate?
SELECT name, recovery_model_desc, log_reuse_wait_desc
FROM sys.databases
WHERE name = N'OrdersDb';
-- log_reuse_wait_desc values (documented): NOTHING, LOG_BACKUP, ACTIVE_TRANSACTION,
-- REPLICATION, AVAILABILITY_REPLICA, ACTIVE_BACKUP_OR_RESTORE ... The value tells you the blocker.

-- 2) Log size and usage
DBCC SQLPERF(LOGSPACE);

-- 3) Oldest open transaction (the classic culprit)
DBCC OPENTRAN (N'OrdersDb');

-- ============================================
-- FIX A: FULL recovery + no log backups  -> take log backups on a schedule
-- ============================================
BACKUP LOG OrdersDb TO DISK = N'D:\backup\OrdersDb_log.trn';
-- Log space inside the file is then reused; file size does not shrink by itself.

-- ============================================
-- FIX B: change model (only if point-in-time restore is NOT needed, e.g. dev/test)
-- ============================================
ALTER DATABASE OrdersDb SET RECOVERY SIMPLE;

-- ============================================
-- FIX C: one-time shrink after the cause is fixed (avoid routine shrinking)
-- ============================================
DBCC SHRINKFILE (N'OrdersDb_log', 8192);   -- target size in MB
```

| Model | Log truncates | Point-in-time restore | Typical use |
|---|---|---|---|
| SIMPLE | at checkpoint | no (only to last full/diff) | dev, staging, rebuildable data |
| FULL | only after log backup | yes | production OLTP |
| BULK_LOGGED | after log backup | yes except within bulk-logged ops | temporary, for big imports/index rebuilds |

```sql
-- EXPECTED OUTPUT
-- Not executed on SQL Server; no equivalent engine exists here. Illustrative shape only (values depend on server):
-- name     | recovery_model_desc | log_reuse_wait_desc
-- OrdersDb | FULL                | LOG_BACKUP        <- typical when log backups are missing
-- Fix: BACKUP LOG, after which the wait becomes NOTHING on the next truncation point.
```

In FULL recovery the log is the chain needed for point-in-time restore, so SQL Server will not reuse space until a log backup captures it. Log backups free space inside the file; they do not shrink the file, which is why you fix the cause and size the file once.
हिंदी: FULL में log backup होने तक space reuse नहीं होता। Log backup file को छोटा नहीं करता, सिर्फ़ अंदर की जगह खाली करता है।
