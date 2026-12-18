# Replication Scaling Q&A

## Important scenario Q&A

**Q. Reads from a replica miss a just-written setting. What are safe alternatives?**

**A.** Route read-after-write requests to the primary or use a tested consistency mechanism. Measure replica lag and specify when stale reads are acceptable.

## [Q201. MySQL Master-Replica Replication Setup](../../sql-practice/11-replication-scaling/201-mysql-master-replica-replication-setup.md)

**Q.**

Set up an asynchronous MySQL source (master) to replica (slave) replication using GTIDs, from creating the replication user to verifying `Replica_IO_Running` and `Replica_SQL_Running`.

**A.**

```sql
-- ============================================
-- SETUP -- MySQL  (needs TWO servers: the full end-to-end flow is NOT RUN here.
--   What I did run on a single MySQL 9.1.0: the user/grant, status commands,
--   variable checks, and a CHANGE REPLICATION SOURCE pointing at a dead port.)
-- ============================================

-- ---------- my.cnf on the SOURCE ----------
-- [mysqld]
-- server_id                = 1
-- log_bin                  = binlog           # default ON in 8.0+ (verified ON on 9.1)
-- binlog_format            = ROW              # verified default
-- gtid_mode                = ON
-- enforce_gtid_consistency = ON
-- sync_binlog              = 1                # verified default; durable
-- ---------- my.cnf on the REPLICA ----------
-- [mysqld]
-- server_id                = 2                # MUST differ
-- gtid_mode                = ON
-- enforce_gtid_consistency = ON
-- relay_log                = relay-bin
-- read_only                = ON
-- super_read_only          = ON
-- replica_parallel_workers = 4                # verified default is 4 on 9.1

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1 (SOURCE): replication account                      [RUN OK on 9.1]
CREATE USER 'repl'@'%' IDENTIFIED BY 'Repl#Pass123';
GRANT REPLICATION SLAVE ON *.* TO 'repl'@'%';

-- Step 2 (SOURCE): seed the replica with a consistent snapshot  [not run]
--   mysqldump --all-databases --single-transaction --source-data=2 --set-gtid-purged=ON > seed.sql
--   (or MySQL Clone plugin / XtraBackup for big datasets); load seed.sql on the replica

-- Step 3 (REPLICA): point at the source                    [syntax RUN OK; target dead]
CHANGE REPLICATION SOURCE TO
  SOURCE_HOST = '10.0.0.10',
  SOURCE_PORT = 3306,
  SOURCE_USER = 'repl',
  SOURCE_PASSWORD = 'Repl#Pass123',
  SOURCE_AUTO_POSITION = 1,            -- GTID mode
  SOURCE_SSL = 1;
-- Without GTID: SOURCE_LOG_FILE='binlog.000001', SOURCE_LOG_POS=4 instead of AUTO_POSITION

START REPLICA;                          -- pre-8.0.22: START SLAVE

-- Step 4: verify
SHOW REPLICA STATUS\G                   -- pre-8.0.22: SHOW SLAVE STATUS
-- On the SOURCE:
SHOW BINARY LOG STATUS;                 -- 8.4/9.x ; older: SHOW MASTER STATUS

-- ============================================
-- EXPECTED OUTPUT
-- ============================================
-- Healthy replica (documented values, NOT from a live pair):
--   Replica_IO_Running: Yes
--   Replica_SQL_Running: Yes
--   Seconds_Behind_Source: 0
--   Last_IO_Error:  (empty)
-- REAL output I got on MySQL 9.1.0 (single server):
--   SHOW BINARY LOG STATUS ->  File: binlog.000001 | Position: 690 | Executed_Gtid_Set: (empty, gtid_mode=OFF)
--   defaults: gtid_mode OFF, binlog_format ROW, sync_binlog 1, read_only 0, replica_parallel_workers 4,
--             binlog_expire_logs_seconds 2592000 (30 days)
--   Pointing REPLICA at an unreachable source -> after START REPLICA:
--     Replica_IO_Running: Connecting | Replica_SQL_Running: Yes | Seconds_Behind_Source: NULL
--     Last_IO_Error: Error connecting to source 'repl@127.0.0.1:33999'. This was attempt 1/10,
--                    with a delay of 60 seconds between attempts. Message: Can't connect ... (61)
```

`SOURCE_AUTO_POSITION=1` makes the replica send its executed GTID set, and the source streams only the missing transactions, which makes re-pointing and failover simple. Replication is asynchronous: the source commits without waiting for any replica.
हिंदी: AUTO_POSITION में replica अपना GTID set भेजता है और source सिर्फ बाकी transactions भेजता है; replication async है, source इंतज़ार नहीं करता।

## [Q202. Replication Lag — Causes + Monitoring](../../sql-practice/11-replication-scaling/202-replication-lag-causes-monitoring.md)

**Q.**

Users update their profile and immediately see old data because reads go to a replica that is 40 seconds behind. What causes replication lag, how do you measure it in MySQL and PostgreSQL, and how do you reduce it?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
-- Lag needs a live primary + replica pair. NOT RUN: I only ran the commands on a
-- single MySQL 9.1 (no replication configured) and PGlite, so lag VALUES below are
-- illustrative. Verified facts: variable names/defaults and that commands parse.

-- ============================================
-- SOLUTION -- MySQL
-- ============================================

-- Step 1: quick number (on REPLICA)
SHOW REPLICA STATUS\G
--   Seconds_Behind_Source: 40      -- NULL = SQL thread not running / unknown. Not 0 !
--   Replica_IO_Running / Replica_SQL_Running: Yes/Yes
--   Retrieved_Gtid_Set vs Executed_Gtid_Set: gap = received-but-not-applied

-- Step 2: more accurate than Seconds_Behind_Source -- heartbeat table (pt-heartbeat idea)
CREATE TABLE heartbeat (id INT PRIMARY KEY, ts TIMESTAMP(6) NOT NULL);
-- primary, every second:  REPLACE INTO heartbeat VALUES (1, NOW(6));
-- replica:  SELECT TIMESTAMPDIFF(MICROSECOND, ts, NOW(6))/1e6 AS lag_seconds FROM heartbeat WHERE id = 1;

-- Step 3: where is the apply time going? (performance_schema, MySQL 8+)
SELECT WORKER_ID, LAST_APPLIED_TRANSACTION, APPLYING_TRANSACTION
FROM performance_schema.replication_applier_status_by_worker;

-- ============================================
-- SOLUTION -- PostgreSQL
-- ============================================
-- On the PRIMARY: bytes behind per standby
SELECT client_addr, state,
       pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn) AS replay_lag_bytes,
       write_lag, flush_lag, replay_lag                      -- intervals (PG10+)
FROM pg_stat_replication;

-- On the STANDBY: time since last replayed transaction
SELECT now() - pg_last_xact_replay_timestamp() AS replay_delay;
-- caveat: grows even when the primary is idle (no new transactions to replay)

-- ============================================
-- EXPECTED OUTPUT (illustrative -- NOT from a live pair)
-- ============================================
-- Seconds_Behind_Source: 40
-- replay_lag_bytes | replay_lag
-- 83886080         | 00:00:38.4
```

Primary commits are parallel but classic replication replays them mostly serially, so write bursts, huge transactions (one 5-minute UPDATE takes 5 minutes to replay) and heavy replica reads all widen the gap. Measure both "received" (network) and "applied" (replay) to know which side is slow.
हिंदी: Primary पर commits parallel होते हैं पर replica पर replay कम parallel; बड़ी transaction और replica की भारी reads gap बढ़ाती हैं।

## [Q203. Read Replica — Connection Routing in App](../../sql-practice/11-replication-scaling/203-read-replica-connection-routing-in-app.md)

**Q.**

You have one primary and two read replicas. How do you route writes to the primary and reads to replicas from the application, and how do you avoid users seeing stale data right after their own write?

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
-- Routing lives in the application/proxy, so NOT RUN as SQL on a cluster here.
-- Verified on MySQL 9.1 only the SQL-level guards used by the pattern (read_only flag).

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: replicas must refuse writes (safety net against mis-routing)
SET GLOBAL read_only = 1;                 -- MySQL (verified); add super_read_only = 1
-- PostgreSQL standbys are read-only automatically (hot_standby = on)

-- Step 2: let the app discover role at connect time
SELECT @@read_only;                        -- MySQL:  0 = primary, 1 = replica
SELECT pg_is_in_recovery();                -- PgSQL:  false = primary, true = standby

-- Step 3: app-level routing rules (pseudo-code, NOT RUN)
--   def get_connection(sql, *, in_tx=False, user_wrote_recently=False):
--       is_write = sql.lstrip().split()[0].upper() in {"INSERT","UPDATE","DELETE","REPLACE","ALTER"}
--       if is_write or in_tx or user_wrote_recently:   # read-your-writes
--           return primary_pool.get()
--       return replica_pool.get_round_robin_healthy()
--   after each write: cache.set(f"wrote:{user_id}", 1, ttl=5)   # > typical lag

-- Step 4: proxy-level (ProxySQL) rules, not run
--   INSERT INTO mysql_query_rules (rule_id, active, match_digest, destination_hostgroup, apply)
--   VALUES (1, 1, '^SELECT .* FOR UPDATE', 10, 1),   -- hostgroup 10 = primary
--          (2, 1, '^SELECT',               20, 1);   -- hostgroup 20 = replicas
--   ProxySQL also removes replicas from hostgroup 20 when Seconds_Behind_Source > max_replication_lag.

-- ============================================
-- EXPECTED OUTPUT
-- ============================================
-- Verified on MySQL 9.1.0 : SET GLOBAL read_only=1; SELECT @@read_only; -> 1  (then reset to 0)
-- Everything else here (pools, ProxySQL, tracking recent writes) is illustrative, NOT executed.
-- Expected behaviour: user updates profile -> next 5 s of their reads hit primary -> then replicas.
```

Reads scale horizontally across replicas while a single primary keeps write ordering. The "recently wrote" flag (or GTID wait) hides replication lag from the user without sending all traffic to the primary.
हिंदी: Reads कई replicas में बंट जाती हैं और writes एक primary पर; recent-write flag से user को पुराना data नहीं दिखता।

## [Q204. Failover — Automatic vs Manual](../../sql-practice/11-replication-scaling/204-failover-automatic-vs-manual.md)

**Q.**

The primary database dies. Compare manual and automatic failover for MySQL and PostgreSQL: the step-by-step manual promotion, the tools that automate it, and the risks (split brain, data loss).

**A.**

```sql
-- ============================================
-- SETUP
-- ============================================
-- Needs a multi-node cluster: NOT RUN. Below are concrete runbooks/commands.
-- Verified on a single MySQL 9.1.0: STOP REPLICA / RESET REPLICA ALL / SET GLOBAL read_only
-- parse and execute (with no replication configured they are effectively no-ops).

-- ============================================
-- SOLUTION A: MANUAL FAILOVER -- MySQL (GTID)           [not run on a real pair]
-- ============================================
-- 1. FENCE the old primary: power off / remove from LB / revoke network. Never skip.
-- 2. Pick the most caught-up replica:
--      SHOW REPLICA STATUS\G      -- compare Executed_Gtid_Set across replicas (largest superset wins)
--      SELECT WAIT_FOR_EXECUTED_GTID_SET('<primary-last-gtid-set>', 30);  -- drain relay log
-- 3. Promote:
STOP REPLICA;
RESET REPLICA ALL;                -- forget the old source (verified command)
SET GLOBAL super_read_only = 0;
SET GLOBAL read_only = 0;
-- 4. Repoint the other replicas to the new primary:
--      CHANGE REPLICATION SOURCE TO SOURCE_HOST='<new-primary>', SOURCE_AUTO_POSITION=1; START REPLICA;
-- 5. Switch app endpoint (DNS / VIP / ProxySQL hostgroup).
-- 6. Rebuild the old primary as a replica later (it may have errant GTIDs -> re-clone it).

-- ============================================
-- SOLUTION B: MANUAL FAILOVER -- PostgreSQL              [not run]
-- ============================================
--   pg_ctl promote -D /var/lib/postgresql/data           -- or:
SELECT pg_promote();                    -- PG12+; run on the chosen standby
SELECT pg_is_in_recovery();             -- false once promoted
--   other standbys: update primary_conninfo, restart; old primary: pg_rewind or re-basebackup

-- ============================================
-- SOLUTION C: AUTOMATIC                                  [not run]
-- ============================================
--  MySQL:  InnoDB Cluster / Group Replication (built-in, Paxos-based) + MySQL Router
--          Orchestrator (+ ProxySQL), or managed: RDS Multi-AZ / Aurora failover (~30-60 s)
--  PgSQL:  Patroni (etcd/Consul leader key) + HAProxy/vip-manager ; repmgr ; managed: RDS/Cloud SQL HA

-- ============================================
-- EXPECTED OUTPUT
-- ============================================
-- Typical RTO (documented/typical, not measured here): manual 5-30 min, automatic 10-60 s.
-- After promotion:  MySQL  SELECT @@read_only -> 0 ;  PgSQL  SELECT pg_is_in_recovery() -> f
-- RPO: async replication may lose the last un-replicated transactions;
--      semi-sync / synchronous_commit = remote_apply reduces it to ~0 at a latency cost.
```

Promotion is just "make a copy writable and move traffic", and the hard parts are choosing the most up-to-date replica and guaranteeing only ONE primary exists (fencing/quorum). Automation encodes those checks; manual relies on a human following a runbook.
हिंदी: Promotion आसान है, कठिन हिस्सा सबसे updated replica चुनना और यह पक्का करना है कि सिर्फ एक primary रहे।

## [Q205. MySQL Group Replication](../../sql-practice/11-replication-scaling/205-mysql-group-replication.md)

**Q.**

How does MySQL Group Replication (GR) differ from classic async replication? Show the config to bootstrap a 3-node group, how to check member state, and what happens when a node fails or the network partitions.

**A.**

```sql
-- ============================================
-- NOTE: A real group needs 3 servers. NOT RUN here (only a standalone
-- MySQL 9.1 was available). What WAS run: the monitoring queries on a
-- standalone server (they return an empty set because no group exists).
-- ============================================

-- ============================================
-- Prerequisites on EVERY node (my.cnf) -- NOT RUN
-- ============================================
-- [mysqld]
-- server_id                         = 1            # unique per node
-- gtid_mode                         = ON
-- enforce_gtid_consistency          = ON
-- binlog_format                     = ROW
-- log_replica_updates               = ON
-- plugin_load_add                   = 'group_replication.so'
-- group_replication_group_name      = 'aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee'
-- group_replication_local_address   = 'db1:33061'
-- group_replication_group_seeds     = 'db1:33061,db2:33061,db3:33061'
-- group_replication_bootstrap_group = OFF
-- group_replication_single_primary_mode = ON       # 1 writer, N readers
-- All tables MUST be InnoDB and have a PRIMARY KEY.

-- ============================================
-- Bootstrap (ONLY on the first node, ONLY once) -- NOT RUN
-- ============================================
CREATE USER 'repl'@'%' IDENTIFIED BY 'Str0ng!Pass' REQUIRE SSL;
GRANT REPLICATION SLAVE, BACKUP_ADMIN ON *.* TO 'repl'@'%';
CHANGE REPLICATION SOURCE TO
  SOURCE_USER='repl', SOURCE_PASSWORD='Str0ng!Pass'
  FOR CHANNEL 'group_replication_recovery';

SET GLOBAL group_replication_bootstrap_group = ON;
START GROUP_REPLICATION;
SET GLOBAL group_replication_bootstrap_group = OFF;   -- never leave ON

-- On db2, db3: just START GROUP_REPLICATION; (they join + clone/recover)

-- ============================================
-- Monitoring (this part was run on standalone 9.1.0)
-- ============================================
SELECT MEMBER_HOST, MEMBER_STATE, MEMBER_ROLE
FROM performance_schema.replication_group_members;

-- Expected on a healthy 3-node group (NOT RUN):
-- MEMBER_HOST | MEMBER_STATE | MEMBER_ROLE
-- db1         | ONLINE       | PRIMARY
-- db2         | ONLINE       | SECONDARY
-- db3         | ONLINE       | SECONDARY

-- Real output on my standalone server: Empty set (no group configured)

SHOW VARIABLES LIKE 'binlog_format';   -- Real: ROW
SHOW VARIABLES LIKE 'gtid_mode';       -- Real: OFF  (GR needs ON)

-- Who is primary right now?
SELECT MEMBER_HOST FROM performance_schema.replication_group_members
WHERE MEMBER_ROLE = 'PRIMARY';

-- Lag / backlog per member
SELECT MEMBER_ID, COUNT_TRANSACTIONS_REMOTE_IN_APPLIER_QUEUE AS queue
FROM performance_schema.replication_group_member_stats;
```

PgSQL: no GR. Closest equivalents are streaming replication + Patroni (Q207, Q208), or extensions like BDR (multi-master).

A transaction is broadcast to the group; a majority must certify it (no write-set conflict) before the origin commits. Losing 1 of 3 nodes keeps quorum (2/3); losing 2 blocks writes to protect against split-brain.
हिंदी: Majority ने OK किया तभी commit। 3 में से 1 node गिरे तो चलता है, 2 गिरे तो writes रुक जाते हैं (split-brain से बचाव)।

## [Q206. ProxySQL — Connection Routing](../../sql-practice/11-replication-scaling/206-proxysql-connection-routing.md)

**Q.**

How do you use ProxySQL to split reads and writes across a MySQL primary and replicas without changing application code? Show hostgroups, query rules, and how to verify routing.

**A.**

```sql
-- ============================================
-- NOT RUN: ProxySQL is not installed here. Config is the standard admin-
-- interface syntax (connect: mysql -uadmin -padmin -h127.0.0.1 -P6032).
-- ============================================

-- Step 1: Define backend servers in hostgroups
--   HG 10 = writer, HG 20 = readers
INSERT INTO mysql_servers (hostgroup_id, hostname, port, weight, max_connections)
VALUES (10, 'db-primary', 3306, 1,    200),
       (20, 'db-replica1', 3306, 100, 200),
       (20, 'db-replica2', 3306, 100, 200),
       (20, 'db-primary',  3306, 1,   200);   -- primary also readable at low weight

-- Step 2: Auto-move servers between HG10/HG20 based on read_only flag
INSERT INTO mysql_replication_hostgroups (writer_hostgroup, reader_hostgroup, comment)
VALUES (10, 20, 'main cluster');

-- Step 3: Monitoring + app users
UPDATE global_variables SET variable_value='proxymon' WHERE variable_name='mysql-monitor_username';
UPDATE global_variables SET variable_value='MonPass!' WHERE variable_name='mysql-monitor_password';
INSERT INTO mysql_users (username, password, default_hostgroup, transaction_persistent)
VALUES ('app', 'AppPass!', 10, 1);    -- default = writer; txn stays on one backend

-- Step 4: Query rules (evaluated in rule_id order, first match with apply=1 wins)
INSERT INTO mysql_query_rules (rule_id, active, match_digest, destination_hostgroup, apply)
VALUES (1, 1, '^SELECT .* FOR UPDATE', 10, 1),   -- locking reads MUST hit primary
       (2, 1, '^SELECT',               20, 1);   -- other SELECTs -> replicas
-- Everything else (INSERT/UPDATE/DELETE/DDL) falls to default_hostgroup 10.

-- Step 5: Persist and activate (ProxySQL has 3 layers: MEMORY -> RUNTIME -> DISK)
LOAD MYSQL SERVERS TO RUNTIME;      SAVE MYSQL SERVERS TO DISK;
LOAD MYSQL USERS TO RUNTIME;        SAVE MYSQL USERS TO DISK;
LOAD MYSQL QUERY RULES TO RUNTIME;  SAVE MYSQL QUERY RULES TO DISK;
LOAD MYSQL VARIABLES TO RUNTIME;    SAVE MYSQL VARIABLES TO DISK;

-- ============================================
-- VERIFY (NOT RUN; typical shape of results)
-- ============================================
SELECT hostgroup, srv_host, status, ConnUsed, Queries, Latency_us
FROM stats_mysql_connection_pool;
-- hostgroup | srv_host    | status | ConnUsed | Queries | Latency_us
-- 10        | db-primary  | ONLINE | 3        | 18200   | 310
-- 20        | db-replica1 | ONLINE | 5        | 91000   | 290
-- 20        | db-replica2 | ONLINE | 4        | 90500   | 330

SELECT hostgroup, digest_text, count_star, sum_time
FROM stats_mysql_query_digest ORDER BY sum_time DESC LIMIT 5;

-- App connects to ProxySQL port 6033 instead of 3306:
--   mysql -uapp -pAppPass! -h127.0.0.1 -P6033
```

PgSQL equivalent: ProxySQL does not speak Postgres (a v3 PG mode is experimental). Use PgBouncer for pooling (Q215) and Pgpool-II or HAProxy + Patroni REST health checks for read/write split.

Rules match the query digest, so the app keeps one connection string while ProxySQL decides the backend. Replication hostgroups watch read_only, so after a failover the new primary moves into HG 10 automatically.
हिंदी: Rules query देखकर hostgroup चुनते हैं; failover में read_only flag देखकर writer अपने-आप बदल जाता है।

## [Q207. PgSQL Streaming Replication](../../sql-practice/11-replication-scaling/207-pgsql-streaming-replication.md)

**Q.**

Set up PostgreSQL physical streaming replication (primary + hot standby). Explain sync vs async, replication slots, how to monitor lag, and how to promote a standby.

**A.**

```sql
-- ============================================
-- NOT RUN: needs two real servers. Only the PGlite checks below were run
-- (PGlite = single-process Postgres 18.6 on WASM, no walsender).
-- ============================================

-- ============================================
-- PRIMARY: postgresql.conf  (NOT RUN)
-- ============================================
-- wal_level = replica                 # default, enough for physical
-- max_wal_senders = 10
-- max_replication_slots = 10
-- hot_standby = on
-- wal_keep_size = 1GB                 # extra safety if no slot
-- synchronous_commit = on
-- # synchronous_standby_names = 'FIRST 1 (standby1, standby2)'   # for sync

-- pg_hba.conf:
-- host replication replicator 10.0.0.0/24 scram-sha-256

CREATE ROLE replicator WITH REPLICATION LOGIN PASSWORD 'Str0ng!Pass';
SELECT pg_create_physical_replication_slot('standby1_slot');

-- ============================================
-- STANDBY: clone primary, create standby.signal  (NOT RUN, shell)
-- ============================================
-- pg_basebackup -h 10.0.0.1 -U replicator -D /var/lib/postgresql/data \
--   -R -X stream -S standby1_slot -C --progress
-- -R writes standby.signal + primary_conninfo into postgresql.auto.conf:
--   primary_conninfo = 'host=10.0.0.1 user=replicator password=... application_name=standby1'
--   primary_slot_name = 'standby1_slot'
-- systemctl start postgresql

-- ============================================
-- MONITOR on primary (NOT RUN, typical result)
-- ============================================
SELECT application_name, state, sync_state,
       pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn) AS replay_lag_bytes,
       replay_lag
FROM pg_stat_replication;
-- application_name | state     | sync_state | replay_lag_bytes | replay_lag
-- standby1         | streaming | async      | 0                | 00:00:00.001

-- On standby:
SELECT pg_is_in_recovery(),                    -- true
       pg_last_wal_replay_lsn(),
       now() - pg_last_xact_replay_timestamp() AS time_lag;

-- Slots that retain too much WAL (disk-full risk):
SELECT slot_name, active,
       pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) AS retained
FROM pg_replication_slots;

-- ============================================
-- PROMOTE (NOT RUN)
-- ============================================
SELECT pg_promote();            -- or: pg_ctl promote
-- After promotion the old primary must be rebuilt, or rewound with pg_rewind.

-- ============================================
-- What WAS run on PGlite 18.6 (real output)
-- ============================================
SHOW wal_level;          -- replica
SHOW max_wal_senders;    -- 10
SELECT * FROM pg_stat_replication;      -- 0 rows (no standby attached)
SELECT pg_current_wal_lsn();            -- e.g. 0/16EF9D0 (changes per run)
```

MySQL equivalent: binlog-based async/semi-sync replication (logical row events), not byte-level physical copy (see Q205 for Group Replication).

Every change is already written to WAL for crash recovery; the standby just replays the same stream, so it is an exact block-level copy. Sync mode (synchronous_standby_names) makes COMMIT wait for the standby's flush/apply, trading latency for zero data loss.
हिंदी: WAL पहले से बनता है, standby वही replay करता है। Sync में commit standby का इंतज़ार करता है — data loss zero, latency ज़्यादा।

## [Q208. PgSQL Patroni — HA Setup](../../sql-practice/11-replication-scaling/208-pgsql-patroni-ha-setup.md)

**Q.**

How does Patroni give PostgreSQL automatic failover? Show a minimal patroni.yml for a 3-node cluster with etcd, the failover flow, and the commands to inspect and switch over.

**A.**

```sql
-- ============================================
-- NOT RUN: Patroni/etcd/HAProxy are not installed here. Config is the
-- standard shape from the Patroni docs; verify keys against your version.
-- ============================================

-- ============================================
-- /etc/patroni/patroni.yml on node1  (YAML, NOT RUN)
-- ============================================
-- scope: orders-cluster                 # cluster name, same on all nodes
-- name: pg-node1                        # unique per node
-- restapi:
--   listen: 0.0.0.0:8008
--   connect_address: 10.0.0.1:8008
-- etcd3:
--   hosts: 10.0.0.11:2379,10.0.0.12:2379,10.0.0.13:2379
-- bootstrap:
--   dcs:
--     ttl: 30                           # leader key TTL (s)
--     loop_wait: 10
--     retry_timeout: 10
--     maximum_lag_on_failover: 1048576  # bytes; too-lagging replicas can't be promoted
--     synchronous_mode: false           # true = no data loss, may block writes
--     postgresql:
--       use_pg_rewind: true
--       parameters:
--         wal_level: replica
--         hot_standby: "on"
--         max_wal_senders: 10
--         max_replication_slots: 10
-- postgresql:
--   listen: 0.0.0.0:5432
--   connect_address: 10.0.0.1:5432
--   data_dir: /var/lib/postgresql/16/main
--   authentication:
--     replication: {username: replicator, password: "..."}
--     superuser:   {username: postgres,   password: "..."}

-- ============================================
-- Operate (shell, NOT RUN)
-- ============================================
-- patronictl -c /etc/patroni/patroni.yml list
-- + Cluster: orders-cluster -----+---------+-----------+----+-----------+
-- | Member    | Host      | Role    | State     | TL | Lag in MB |
-- | pg-node1  | 10.0.0.1  | Leader  | running   | 5  |           |
-- | pg-node2  | 10.0.0.2  | Replica | streaming | 5  | 0         |
-- | pg-node3  | 10.0.0.3  | Replica | streaming | 5  | 0         |
-- (illustrative layout, not captured output)

-- patronictl switchover --leader pg-node1 --candidate pg-node2   # planned, graceful
-- patronictl failover                                            # forced
-- patronictl edit-config                                         # change PG params cluster-wide

-- ============================================
-- Client routing: HAProxy health-checks Patroni REST API (NOT RUN)
-- ============================================
-- listen postgres_write
--   bind *:5000
--   option httpchk GET /primary         # 200 only on leader
--   server node1 10.0.0.1:5432 check port 8008
--   server node2 10.0.0.2:5432 check port 8008
-- listen postgres_read
--   bind *:5001
--   option httpchk GET /replica
-- REST: GET /primary, /replica, /health

-- Verify role from SQL on any node:
SELECT pg_is_in_recovery();      -- false on leader, true on replicas
```

MySQL equivalent: InnoDB Cluster/Group Replication (Q205) or Orchestrator + ProxySQL (Q206).

The leader must keep renewing the TTL key; if Patroni or the node dies, the key expires and replicas race to take it, the freshest (within maximum_lag_on_failover) wins. A node that cannot reach the DCS demotes itself, which prevents split-brain.
हिंदी: Leader को TTL key renew करनी पड़ती है; DCS से कटा node खुद demote हो जाता है, इसलिए split-brain नहीं होता।

## [Q209. PgSQL Logical Replication Use Cases](../../sql-practice/11-replication-scaling/209-pgsql-logical-replication-use-cases.md)

**Q.**

What is PostgreSQL logical replication (publications and subscriptions), when do you choose it over physical streaming replication, and what are its limitations?

**A.**

```sql
-- ============================================
-- SETUP (run on PGlite; publications can be created there)
-- ============================================
CREATE TABLE orders (
  id       INT PRIMARY KEY,      -- PK (or REPLICA IDENTITY) required for UPDATE/DELETE
  user_id  INT,
  total    NUMERIC(10,2)
);
INSERT INTO orders VALUES (1, 1, 10), (2, 2, 20);

-- ============================================
-- PUBLISHER side
-- ============================================
-- Needs wal_level = logical + restart (NOT RUN as such: PGlite has 'replica')
-- ALTER SYSTEM SET wal_level = 'logical';

CREATE PUBLICATION pub_orders FOR TABLE orders;

SELECT pubname, puballtables, pubinsert FROM pg_publication;
-- Real PGlite output:
-- pubname    | puballtables | pubinsert
-- pub_orders | f            | t

SELECT pubname, schemaname, tablename FROM pg_publication_tables;
-- Real PGlite output:
-- pubname    | schemaname | tablename
-- pub_orders | public     | orders

-- Creating the slot failed on PGlite, as expected:
-- SELECT pg_create_logical_replication_slot('s1','pgoutput');
-- Real error: logical decoding requires "wal_level" >= "logical"

-- ============================================
-- SUBSCRIBER side (NOT RUN; needs two servers)
-- ============================================
-- Same table DDL must exist first (DDL is NOT replicated!)
CREATE SUBSCRIPTION sub_orders
  CONNECTION 'host=pub-host dbname=shop user=replicator password=...'
  PUBLICATION pub_orders;
-- initial table copy happens automatically, then streaming begins

SELECT subname, received_lsn, latest_end_lsn FROM pg_stat_subscription;

-- ============================================
-- Typical use cases
-- ============================================
-- 1. Zero-downtime major upgrade: PG13 -> PG16 (subscribe, catch up, switch app)
-- 2. Selective sync: only orders + customers to the analytics DB
-- 3. Row/column filtering (PG15+):
--    CREATE PUBLICATION pub_eu FOR TABLE orders (id, user_id) WHERE (total > 100);
-- 4. CDC to Kafka via Debezium (it uses a logical slot + pgoutput)
-- 5. Consolidating many small DBs into a central reporting DB
-- 6. Cross-region read copy with different indexes than primary
```

MySQL equivalent: row-based binlog replication with replicate-do-table filters, or Debezium reading the binlog.

A logical slot on the publisher decodes WAL through the pgoutput plugin; the subscriber's apply worker replays the changes through normal SQL paths, so the target is a fully independent writable database. Physical replication cannot do any of that because it copies blocks.
हिंदी: Slot WAL को row changes में decode करता है; subscriber एक independent writable DB रहता है।

## [Q210. Horizontal Sharding — Shard Key Selection](../../sql-practice/11-replication-scaling/210-horizontal-sharding-shard-key-selection.md)

**Q.**

You must shard an `orders` table across 4 shards. How do you choose the shard key? Show how to test candidate keys for skew (hot shards) and explain hash vs range sharding trade-offs.

**A.**

```sql
-- ============================================
-- SETUP (run on MySQL 9.1.0 -- same SQL works on PostgreSQL)
-- ============================================
CREATE TABLE orders (
  order_id  INT PRIMARY KEY,
  user_id   INT,
  tenant_id INT,
  amount    DECIMAL(10,2)
);

INSERT INTO orders VALUES
  (1,101,1,10),(2,101,1,20),(3,102,1,30),(4,103,1,40),(5,104,1,50),(6,105,1,60),
  (7,106,2,70),(8,107,2,80),(9,108,3,90),(10,109,4,15),(11,110,5,25),(12,111,6,35);
-- tenant 1 is a "whale" customer with 6 of 12 rows

-- ============================================
-- SOLUTION: measure distribution of each candidate key
-- ============================================

-- Candidate A: tenant_id (natural for multi-tenant SaaS)
SELECT tenant_id AS k, COUNT(*) AS rows_cnt FROM orders GROUP BY tenant_id ORDER BY k;
-- k | rows_cnt
-- 1 | 6        <- one tenant = 50% of data: hot shard
-- 2 | 2
-- 3 | 1
-- 4 | 1
-- 5 | 1
-- 6 | 1

-- Candidate B: user_id % 4 (modulo)
SELECT user_id % 4 AS shard, COUNT(*) AS rows_cnt FROM orders GROUP BY user_id % 4 ORDER BY shard;
-- shard | rows_cnt
-- 0     | 2
-- 1     | 4
-- 2     | 3
-- 3     | 3

-- Candidate C: tenant_id % 4 (low-cardinality key, modulo)
SELECT tenant_id % 4 AS shard, COUNT(*) AS rows_cnt FROM orders GROUP BY tenant_id % 4 ORDER BY shard;
-- shard | rows_cnt
-- 0     | 1
-- 1     | 7        <- 58% of rows on shard 1
-- 2     | 3
-- 3     | 1

-- Candidate D: hash of user_id (MySQL CRC32; PostgreSQL: abs(hashtext(user_id::text)) % 4)
SELECT CRC32(CAST(user_id AS CHAR)) % 4 AS shard, COUNT(*) AS rows_cnt
FROM orders GROUP BY 1 ORDER BY 1;
-- shard | rows_cnt
-- 0     | 4
-- 1     | 3
-- 2     | 2
-- 3     | 3

-- Verdict: user_id (or hash(user_id)) distributes best here.
-- Trade-off: queries by tenant_id become scatter-gather (Q212).
-- Numbers above are from a 12-row toy table; use millions of rows in reality.

-- ============================================
-- Checklist (interview answer)
-- ============================================
-- 1. Cardinality   : millions of distinct values, not status/country
-- 2. Distribution  : no whale tenant, no monotonically increasing hot tail
-- 3. Query locality: most reads/writes carry the key (WHERE user_id = ?)
-- 4. Co-location   : child tables (order_items) shard by the SAME key
-- 5. Immutable     : the key value never changes after insert
-- 6. Growth        : resharding plan (consistent hashing / virtual shards, Q211)
```

Counting rows per candidate bucket exposes skew before you commit. Hash sharding spreads load evenly but kills range scans; range sharding keeps range queries cheap but creates hot spots for increasing keys (timestamps, auto-increment ids).
हिंदी: Candidate key से GROUP BY करके skew पहले ही दिख जाता है। Hash = बराबर load, range = range queries आसान पर hot spot का खतरा।

## [Q211. Consistent Hashing for Sharding](../../sql-practice/11-replication-scaling/211-consistent-hashing-for-sharding.md)

**Q.**

Why does `hash(key) % N` cause massive data movement when you add a shard, and how does consistent hashing (hash ring with virtual nodes) fix it? Demonstrate with SQL.

**A.**

```sql
-- ============================================
-- SETUP (run on MySQL 9.1.0)
-- ============================================
CREATE TABLE ring (
  node  VARCHAR(10),
  vnode INT,
  pos   BIGINT UNSIGNED,           -- position on ring = CRC32(...) in 0..2^32-1
  KEY (pos)
);

-- 3 physical shards x 50 virtual nodes each
INSERT INTO ring
WITH RECURSIVE v(i) AS (SELECT 0 UNION ALL SELECT i+1 FROM v WHERE i < 49)
SELECT n.node, v.i, CRC32(CONCAT(n.node, '#', v.i))
FROM (SELECT 'shardA' AS node UNION ALL SELECT 'shardB' UNION ALL SELECT 'shardC') n
CROSS JOIN v;

CREATE TABLE user_keys (k VARCHAR(20) PRIMARY KEY);
INSERT INTO user_keys
WITH RECURSIVE s(i) AS (SELECT 1 UNION ALL SELECT i+1 FROM s WHERE i < 1000)
SELECT CONCAT('user:', i) FROM s;

-- ============================================
-- SOLUTION: owner = first ring position >= hash(key), wrap to smallest
-- ============================================
CREATE VIEW key_owner AS
SELECT k.k,
       COALESCE(
         (SELECT r.node FROM ring r WHERE r.pos >= CRC32(k.k) ORDER BY r.pos LIMIT 1),
         (SELECT r.node FROM ring r ORDER BY r.pos LIMIT 1)      -- wrap-around
       ) AS node
FROM user_keys k;

CREATE TABLE owner_before AS SELECT * FROM key_owner;   -- snapshot

SELECT node, COUNT(*) AS keys_cnt FROM owner_before GROUP BY node ORDER BY node;
-- node   | keys_cnt
-- shardA | 398
-- shardB | 422
-- shardC | 180      <- uneven with only 50 vnodes; use 100-256 for tighter balance

-- Add a 4th shard
INSERT INTO ring
WITH RECURSIVE v(i) AS (SELECT 0 UNION ALL SELECT i+1 FROM v WHERE i < 49)
SELECT 'shardD', i, CRC32(CONCAT('shardD#', i)) FROM v;

SELECT o.node AS owner_before, n.node AS owner_after, COUNT(*) AS keys_cnt
FROM owner_before o JOIN key_owner n USING (k)
GROUP BY 1, 2 ORDER BY 1, 2;
-- owner_before | owner_after | keys_cnt
-- shardA       | shardA      | 318
-- shardA       | shardD      | 80
-- shardB       | shardB      | 329
-- shardB       | shardD      | 93
-- shardC       | shardC      | 138
-- shardC       | shardD      | 42
-- Every moved key goes ONLY to the new shard D; nothing shuffles among A/B/C.

SELECT SUM(o.node <> n.node) AS moved, COUNT(*) AS total
FROM owner_before o JOIN key_owner n USING (k);
-- moved | total
-- 215   | 1000     (21.5%, close to the ideal 1/4)

-- Compare with naive modulo going 3 -> 4 shards:
SELECT SUM(CRC32(k) % 3 <> CRC32(k) % 4) AS moved_mod, COUNT(*) AS total FROM user_keys;
-- moved_mod | total
-- 752       | 1000     (75% of data moves!)
```

PostgreSQL: same logic works; use `hashtext(k)::bigint & 4294967295` (or `('x'||substr(md5(k),1,8))::bit(32)::bigint`) instead of CRC32, and `WITH RECURSIVE` / `generate_series(0,49)` for vnodes. Not run on PGlite; MySQL was the executed engine.

Node positions do not depend on the node count, so adding a node only claims the arcs just before its vnodes. Virtual nodes smooth the distribution and let you weight bigger servers with more vnodes.
हिंदी: Node की position count पर निर्भर नहीं, इसलिए नया node सिर्फ अपने पास की arcs लेता है; vnodes से load बराबर रहता है।

## [Q212. Cross-Shard Queries — Challenges](../../sql-practice/11-replication-scaling/212-cross-shard-queries-challenges.md)

**Q.**

After sharding, what breaks for queries that span shards (aggregates, joins, ORDER BY/LIMIT, transactions, unique constraints)? Show a correct scatter-gather aggregation and the classic "average of averages" bug.

**A.**

```sql
-- ============================================
-- SETUP: two tables simulate two shards (run on MySQL 9.1.0; same SQL on PostgreSQL)
-- ============================================
CREATE TABLE s1 (order_id INT PRIMARY KEY, user_id INT, amount DECIMAL(10,2));
CREATE TABLE s2 LIKE s1;                       -- PgSQL: CREATE TABLE s2 (LIKE s1 INCLUDING ALL);

INSERT INTO s1 VALUES (1, 2, 100), (2, 4, 50), (3, 2, 30);   -- shard 1: 3 rows
INSERT INTO s2 VALUES (4, 1, 10);                            -- shard 2: 1 row

-- ============================================
-- WRONG: average of per-shard averages
-- ============================================
SELECT AVG(a) AS wrong_avg
FROM (SELECT AVG(amount) AS a FROM s1
      UNION ALL
      SELECT AVG(amount) FROM s2) t;
-- wrong_avg
-- 35.0000000000     ((60 + 10) / 2 -- ignores that shard 1 has 3x the rows)

-- ============================================
-- RIGHT: ship SUM and COUNT from each shard, divide at the coordinator
-- ============================================
SELECT SUM(s) / SUM(c) AS right_avg
FROM (SELECT SUM(amount) AS s, COUNT(*) AS c FROM s1
      UNION ALL
      SELECT SUM(amount), COUNT(*) FROM s2) t;
-- right_avg
-- 47.500000         (190 / 4)

-- ============================================
-- Top-N across shards: each shard returns its own top N, coordinator re-sorts
-- ============================================
-- (Per-shard GROUP BY first only works when a user lives on ONE shard.
--  If the same user can appear on both shards, merge SUMs by user before ranking.)
SELECT user_id, SUM(s) AS total
FROM (SELECT user_id, SUM(amount) AS s FROM s1 GROUP BY user_id
      UNION ALL
      SELECT user_id, SUM(amount)        FROM s2 GROUP BY user_id) t
GROUP BY user_id
ORDER BY total DESC LIMIT 2;
-- user_id | total
-- 2       | 130.00
-- 4       | 50.00
-- (Per-shard LIMIT 2 is safe only if each shard returns >= the global N it might contribute;
--  pushing LIMIT down before merging a re-grouped sum can drop a winning user.)

-- ============================================
-- Challenge list (what to say)
-- ============================================
-- 1. Joins        : cross-shard JOIN = fetch both sides to coordinator. Fix: co-locate
--                   by same shard key; replicate small reference tables to all shards.
-- 2. Aggregates   : decompose (SUM/COUNT); AVG = SUM/COUNT; COUNT(DISTINCT) needs
--                   sketches (HLL) or a shuffle; percentiles are not mergeable.
-- 3. ORDER BY/LIMIT/OFFSET: deep OFFSET pages fetch N+offset rows from every shard.
-- 4. Transactions : atomic across shards needs 2PC / sagas; most systems avoid it.
-- 5. Uniqueness   : UNIQUE(email) is per shard only; need a global lookup table.
-- 6. Auto-increment: ids collide across shards -> Snowflake/UUIDv7/range-allocated ids.
-- 7. Latency      : p99 of a scatter query = slowest of N shards.
-- 8. Schema change: DDL must roll out to every shard consistently.
```

Only partial states that can be combined (sum, count) are shipped back, so the coordinator reproduces the exact global result. AVG of AVGs is wrong whenever the shards hold different row counts, as the 35.0 vs 47.5 output shows.
हिंदी: हर shard से SUM और COUNT लाओ, coordinator पर भाग दो। AVG के AVG से गलत नतीजा आता है (35.0 बनाम 47.5)।

## [Q213. Vitess — MySQL Sharding (YouTube)](../../sql-practice/11-replication-scaling/213-vitess-mysql-sharding-youtube.md)

**Q.**

What is Vitess, what problem did it solve at YouTube, and how do VSchema, vindexes, VTGate and resharding work?

**A.**

```sql
-- ============================================
-- NOT RUN: Vitess is not installed here. Configs follow the documented
-- VSchema JSON format; check field names against your Vitess version.
-- ============================================

-- Architecture
--  app --(MySQL protocol)--> VTGate (stateless router)
--        --> VTTablet + mysqld  (one per shard replica, protects MySQL: pooling,
--            query killer, row limits, schema tracking)
--  topology (etcd/ZooKeeper/Consul): which shard owns which keyspace range
--  vtctld / vtctldclient: admin; VReplication: data copy engine for resharding

-- VSchema for keyspace "commerce" (sharded by user_id with a hash vindex)
-- {
--   "sharded": true,
--   "vindexes": { "hash": { "type": "hash" } },
--   "tables": {
--     "orders": {
--       "column_vindexes": [ { "column": "user_id", "name": "hash" } ]
--     },
--     "order_items": {
--       "column_vindexes": [ { "column": "user_id", "name": "hash" } ]  -- co-located
--     }
--   }
-- }
-- Shards are keyspace-id ranges: -80 and 80-  (2 shards), later -40, 40-80, 80-c0, c0-

-- ============================================
-- Application SQL stays plain SQL
-- ============================================
SELECT * FROM orders WHERE user_id = 42;       -- routed to exactly ONE shard
SELECT COUNT(*) FROM orders;                   -- scatter-gather, VTGate merges
SELECT o.id, i.sku FROM orders o JOIN order_items i ON i.user_id = o.user_id
WHERE o.user_id = 42;                          -- single-shard join (same vindex)

EXPLAIN FORMAT=vitess SELECT * FROM orders WHERE user_id = 42;
-- Typical plan shape (illustrative, not captured):
-- Route  Variant: EqualUnique  Keyspace: commerce  Query: select ... where user_id = :user_id

-- ============================================
-- Online resharding 1 -> 2 shards (shell, NOT RUN)
-- ============================================
-- vtctldclient Reshard --workflow reshard1 --target-keyspace commerce create \
--     --source-shards '0' --target-shards '-80,80-'
-- vtctldclient Reshard ... show / status          # watch VReplication copy + catch-up
-- vtctldclient VDiff ... create                   # verify source vs target data
-- vtctldclient Reshard ... switchtraffic --tablet-types=rdonly,replica
-- vtctldclient Reshard ... switchtraffic --tablet-types=primary   # brief write pause
-- vtctldclient Reshard ... complete
```

PgSQL equivalent: Citus (Q214). Vitess is MySQL-only.

A vindex maps a column value to a keyspace id, and shards own contiguous keyspace-id ranges, so routing is a lookup and resharding is a range split. VReplication copies and then streams binlog changes, making the cutover near-zero downtime.
हिंदी: Vindex value को keyspace id में बदलता है, shard एक range का मालिक है; resharding में VReplication copy करके traffic switch करता है।

## [Q214. Citus — PgSQL Distributed](../../sql-practice/11-replication-scaling/214-citus-pgsql-distributed.md)

**Q.**

How does Citus turn PostgreSQL into a distributed database? Explain distributed vs reference tables, co-location, and how queries are routed.

**A.**

```sql
-- ============================================
-- NOT RUN: Citus is an extension that PGlite does not provide, so
-- create_distributed_table etc. were not executed. The in-server analogue
-- (HASH partitioning) WAS run on PGlite 18.6; see the end.
-- ============================================

-- Coordinator (NOT RUN):
CREATE EXTENSION citus;        -- needs shared_preload_libraries = 'citus'

SELECT citus_add_node('worker1', 5432);
SELECT citus_add_node('worker2', 5432);

CREATE TABLE tenants (
  tenant_id BIGINT PRIMARY KEY,
  name      TEXT
);
CREATE TABLE orders (
  tenant_id BIGINT,
  order_id  BIGINT,
  total     NUMERIC(10,2),
  PRIMARY KEY (tenant_id, order_id)        -- PK/unique must include distribution column
);
CREATE TABLE countries (code TEXT PRIMARY KEY, name TEXT);

SELECT create_distributed_table('orders',  'tenant_id');          -- 32 shards by default
SELECT create_distributed_table('tenants', 'tenant_id', colocate_with => 'orders');
SELECT create_reference_table('countries');                       -- full copy on every node

-- Routed to ONE worker (filter on distribution column):
SELECT * FROM orders WHERE tenant_id = 42;

-- Co-located join: executes locally on each worker, in parallel:
SELECT t.name, SUM(o.total)
FROM tenants t JOIN orders o USING (tenant_id)
GROUP BY t.name;

-- Parallel aggregate across all shards (partial agg on workers, final on coordinator):
SELECT COUNT(*), AVG(total) FROM orders;

-- Inspect (NOT RUN):
SELECT * FROM citus_shards LIMIT 5;
EXPLAIN SELECT * FROM orders WHERE tenant_id = 42;
-- Custom Scan (Citus Adaptive)  Task Count: 1  (single-shard fast path)

-- Rebalance after adding a worker (NOT RUN):
SELECT citus_rebalance_start();

-- ============================================
-- What WAS run: PGlite 18.6 native hash partitioning
-- ============================================
CREATE TABLE ev (id INT, tenant INT) PARTITION BY HASH (tenant);
CREATE TABLE ev_0 PARTITION OF ev FOR VALUES WITH (MODULUS 2, REMAINDER 0);
CREATE TABLE ev_1 PARTITION OF ev FOR VALUES WITH (MODULUS 2, REMAINDER 1);
INSERT INTO ev SELECT g, g % 5 FROM generate_series(1, 20) g;

SELECT tableoid::regclass AS shard, COUNT(*) FROM ev GROUP BY 1 ORDER BY 1;
-- shard | count
-- ev_0  | 12
-- ev_1  | 8
-- Citus does the same hashing idea, but each shard lives on a different server.
```

MySQL equivalent: Vitess (Q213).

Rows with the same distribution-column value always land in the same shard, so any query filtered or joined on that column runs entirely on one worker. Small lookup tables become reference tables replicated everywhere so joins to them never cross nodes.
हिंदी: Distribution column की value से row हमेशा एक ही shard में जाती है; छोटी lookup tables हर node पर copy रहती हैं।

## [Q215. Connection Pooling — PgBouncer Modes](../../sql-practice/11-replication-scaling/215-connection-pooling-pgbouncer-modes.md)

**Q.**

Why does PostgreSQL need an external connection pooler, and how do PgBouncer's session, transaction and statement pooling modes differ? Which features break in transaction mode?

**A.**

```sql
-- ============================================
-- NOT RUN: PgBouncer is not installed here. The SQL checks below WERE run
-- on PGlite 18.6 (single connection, so counts are trivially small).
-- ============================================

-- Server limits and current usage
SHOW max_connections;                         -- Real PGlite: 100
SELECT COUNT(*) FROM pg_stat_activity;        -- Real PGlite: 1
-- On a real server:
SELECT state, COUNT(*) FROM pg_stat_activity GROUP BY state;
-- state               | count
-- active              | 12
-- idle                | 380       <- the waste PgBouncer removes
-- idle in transaction | 5

-- ============================================
-- pgbouncer.ini (NOT RUN)
-- ============================================
-- [databases]
-- shop = host=10.0.0.1 port=5432 dbname=shop
--
-- [pgbouncer]
-- listen_port        = 6432
-- auth_type          = scram-sha-256
-- auth_file          = /etc/pgbouncer/userlist.txt
-- pool_mode          = transaction        # session | transaction | statement
-- max_client_conn    = 5000               # app-side connections accepted
-- default_pool_size  = 20                 # server connections per (db,user)
-- reserve_pool_size  = 5
-- server_idle_timeout = 600
-- max_prepared_statements = 100           # 1.21+: prepared stmts in txn mode

-- Admin console:  psql -p 6432 -U pgbouncer pgbouncer
SHOW POOLS;
-- database | user | cl_active | cl_waiting | sv_active | sv_idle | pool_mode
-- shop     | app  | 20        | 0          | 20        | 0       | transaction  (illustrative)
SHOW STATS;

-- ============================================
-- Modes
-- ============================================
-- session     : server conn pinned for the whole client session. Safest; least
--               multiplexing (good for apps with long sessions / migrations).
-- transaction : server conn held only between BEGIN and COMMIT. Best ratio (typical).
-- statement   : returned after every statement; multi-statement txns NOT allowed.
--
-- BREAKS in transaction mode (state lives on the server connection):
--   SET / RESET (use SET LOCAL inside a txn), session advisory locks,
--   LISTEN/NOTIFY, WITH HOLD cursors, temp tables across txns,
--   protocol-level PREPARE (older PgBouncer), session_replication_role.

BEGIN;
SET LOCAL statement_timeout = '5s';   -- ✅ scoped to this transaction, pool-safe
SELECT pg_advisory_xact_lock(42);     -- ✅ xact lock released at COMMIT
COMMIT;
-- ❌ SELECT pg_advisory_lock(42);    -- session lock: may be held by another client's slot
```

MySQL equivalent: ProxySQL multiplexing (Q206) or the app-side pool (HikariCP); MySQL threads are lighter, so pooling matters less, but ProxySQL helps at high fan-in.

Most app connections are idle most of the time, so in transaction mode a few dozen server connections can serve thousands of clients. The price is that anything session-scoped is no longer reliable between transactions.
हिंदी: ज़्यादातर connections idle रहते हैं, इसलिए transaction mode में कुछ दर्जन server connections हज़ारों clients संभाल लेते हैं; session state भरोसेमंद नहीं रहती।

## [Q216. Database Proxy — What It Solves](../../sql-practice/11-replication-scaling/216-database-proxy-what-it-solves.md)

**Q.**

What problems does a database proxy (ProxySQL, PgBouncer, Pgpool-II, HAProxy, RDS Proxy) solve, what does it not solve, and what new risks does it add?

**A.**

```sql
-- ============================================
-- Mostly conceptual (no server to run). The two SQL probes below were run:
-- MySQL 9.1.0 standalone and PGlite 18.6 respectively.
-- ============================================

-- Problem 1: too many connections
--   MySQL probe:
SHOW VARIABLES LIKE 'max_connections';        -- Real MySQL 9.1.0: 151
SHOW STATUS LIKE 'Threads_connected';
--   PgSQL probe:
SHOW max_connections;                         -- Real PGlite: 100
--   Fix: pool/multiplex (ProxySQL, PgBouncer, RDS Proxy)

-- Problem 2: read/write split without app changes
--   Fix: ProxySQL query rules (Q206), Pgpool-II load_balance_mode, HAProxy on
--   Patroni /primary and /replica endpoints (Q208)

-- Problem 3: failover visible to the app
--   Fix: stable endpoint; proxy retries and reroutes to the new primary
--   (RDS Proxy cuts failover from ~60s to ~20s of app-visible errors, vendor claim)

-- Problem 4: one bad query / tenant overloads DB
--   Fix: ProxySQL query rules with max_connections per user, mysql_query_rules.timeout,
--   digest stats to find slow offenders; kill or rewrite without a deploy.

-- Problem 5: central visibility
--   Fix: stats_mysql_query_digest (ProxySQL), SHOW STATS (PgBouncer) -> one place
--   for QPS, latency, errors.

-- Problem 6: sharding routing   -> Vitess VTGate (Q213), Citus coordinator (Q214)

-- ============================================
-- Comparison
-- ============================================
-- Tool         | DB    | Pooling | R/W split | Failover aware | Notes
-- ProxySQL     | MySQL | yes     | yes       | yes            | rules, mirroring, caching
-- PgBouncer    | PgSQL | yes     | no        | no             | light, single-threaded
-- Pgpool-II    | PgSQL | yes     | yes       | yes            | heavier, more features
-- HAProxy      | both  | L4 only | by port   | via health chk | no SQL awareness
-- RDS Proxy    | both  | yes     | no        | yes            | managed AWS
-- MySQL Router | MySQL | no      | by port   | yes (InnoDB Cluster) | official
-- (qualitative summary, not benchmarked)
```

Placing a stateless-ish tier at the database protocol boundary gives one control point for connection counts, routing and failover. It does not make slow SQL fast or fix a lagging replica; it only manages how traffic reaches them.
हिंदी: Protocol boundary पर proxy से connections, routing और failover एक जगह control होते हैं; slow SQL ठीक नहीं होता।

## [Q217. Backup Strategies — Logical vs Physical](../../sql-practice/11-replication-scaling/217-backup-strategies-logical-vs-physical.md)

**Q.**

Compare logical backups (mysqldump, pg_dump) with physical backups (Percona XtraBackup, pg_basebackup, snapshots). When do you use each, and how do you take a consistent logical backup without locking?

**A.**

```sql
-- ============================================
-- SETUP (MySQL 9.1.0, run)
-- ============================================
CREATE TABLE orders (
  order_id  INT PRIMARY KEY,
  user_id   INT,
  tenant_id INT,
  amount    DECIMAL(10,2)
);
INSERT INTO orders VALUES (1,101,1,10),(2,101,1,20),(3,102,1,30);

-- ============================================
-- LOGICAL (MySQL) -- shell, RUN on 9.1.0
-- ============================================
-- mysqldump -uroot --single-transaction --routines --source-data=2 shop orders > shop.sql
--   --single-transaction : consistent snapshot via REPEATABLE READ, no table locks (InnoDB only)
--   --source-data=2      : writes the binlog coordinates as a comment (older: --master-data)
-- Real excerpt of the dump header and body:
-- -- CHANGE REPLICATION SOURCE TO SOURCE_LOG_FILE='binlog.000001', SOURCE_LOG_POS=38537;
-- DROP TABLE IF EXISTS `orders`;
-- CREATE TABLE `orders` ( `order_id` int NOT NULL, ... PRIMARY KEY (`order_id`) ) ENGINE=InnoDB ...;
-- INSERT INTO `orders` VALUES (1,101,1,10.00),(2,101,1,20.00),...;
-- (log file/position differ per server)
-- Restore: mysql shop < shop.sql        (single-threaded; hours for TB-scale)
-- Parallel logical: mysqlsh util.dumpInstance() / util.loadDump()  (NOT RUN)

-- ============================================
-- LOGICAL (PostgreSQL) -- shell, NOT RUN
-- ============================================
-- pg_dump -Fd -j 4 -f /backup/shop.dir shop     # directory format, 4 parallel jobs
-- pg_restore -j 4 -d shop_new /backup/shop.dir
-- pg_dumpall --globals-only > globals.sql       # roles, tablespaces (pg_dump skips them)
-- pg_dump uses one REPEATABLE READ snapshot -> consistent without blocking writers.

-- ============================================
-- PHYSICAL -- shell, NOT RUN
-- ============================================
-- MySQL : xtrabackup --backup --target-dir=/backup/full
--         xtrabackup --prepare --target-dir=/backup/full       (apply redo)
--         xtrabackup --backup --incremental-basedir=/backup/full --target-dir=/backup/inc1
--         (MySQL 8.0.17+/9.x also has CLONE plugin: CLONE LOCAL DATA DIRECTORY = '/backup/c1';)
-- PgSQL : pg_basebackup -h primary -U replicator -D /backup/base -X stream -Ft -z
--         or pgBackRest / Barman (incremental, parallel, retention, S3)
-- Storage snapshots (EBS/LVM): consistent only if DB is quiesced or WAL/redo is captured.

-- ============================================
-- Comparison
-- ============================================
-- Aspect           | Logical                   | Physical
-- Restore speed    | slow (replays INSERT+idx) | fast (copy files)
-- Portability      | cross-version, cross-OS   | same major version/arch
-- Size             | compresses well           | full data size (+indexes)
-- Granularity      | per table / schema        | whole instance (some tools: per table)
-- PITR             | no (alone)                | yes with binlog / WAL archive
-- Corruption check | rewrites clean pages      | copies corrupt pages too
-- Typical use      | small DBs, migrations, upgrade | production DR
```

Logical tools read through SQL under a consistent snapshot, so output is version-neutral but needs rebuild of indexes on load. Physical tools copy pages and the log, so restore is bounded by disk speed and can roll forward with archived logs.
हिंदी: Logical snapshot से rows पढ़ता है, load में indexes दोबारा बनते हैं; Physical pages copy करता है इसलिए तेज़ restore।

## [Q218. Point-in-Time Recovery (PITR)](../../sql-practice/11-replication-scaling/218-point-in-time-recovery-pitr.md)

**Q.**

At 14:05 someone ran `DELETE FROM orders` without a WHERE. Explain how to restore the database to 14:04:59 in MySQL and PostgreSQL, and what must be configured beforehand.

**A.**

```sql
-- ============================================
-- SETUP (MySQL 9.1.0 -- the binlog facts below were checked on the real server)
-- ============================================
SHOW VARIABLES LIKE 'log_bin';        -- Real: ON
SHOW VARIABLES LIKE 'binlog_format';  -- Real: ROW
SHOW BINARY LOGS;                     -- Real: binlog.000001 | 38537 | No (sizes vary)
SHOW BINARY LOG STATUS;               -- Real: File binlog.000001, Position 38537 (varies)
-- (MySQL 8.2+/9.x: SHOW BINARY LOG STATUS replaces SHOW MASTER STATUS)

-- ============================================
-- MySQL PITR (shell steps, NOT RUN -- standard procedure)
-- ============================================
-- Before incident: log_bin on, binlog_expire_logs_seconds >= backup interval + margin,
--   binlogs copied off-host continuously (mysqlbinlog --read-from-remote-server --raw --stop-never)
--   or at least every few minutes.
--
-- 1) Restore latest full backup to a NEW server (never on top of prod):
--      xtrabackup --prepare ... ; copy-back ; start mysqld
--    (or mysql < full_dump.sql, which recorded SOURCE_LOG_FILE/POS via --source-data=2)
-- 2) Find the exact position of the bad DELETE:
--      mysqlbinlog --base64-output=decode-rows -vv binlog.000042 | grep -n -B5 "DELETE FROM .orders."
-- 3) Replay from the backup coordinates to just before it:
--      mysqlbinlog --start-position=38537 --stop-datetime="2026-11-09 14:04:59" \
--                  binlog.000041 binlog.000042 | mysql -uroot
--    or by position: --stop-position=<pos before the DELETE>
--    GTID: --exclude-gtids='uuid:1234' to skip only the bad transaction and keep later ones
-- 4) Verify counts, then cut over or copy the lost rows back into prod.

-- ============================================
-- PostgreSQL PITR (NOT RUN: needs archiving + a base backup)
-- ============================================
-- Before incident (postgresql.conf):
--   wal_level = replica
--   archive_mode = on
--   archive_command = 'pgbackrest --stanza=main archive-push %p'   # or 'cp %p /arch/%f'
--   (and nightly: pg_basebackup / pgbackrest backup)
--
-- Restore:
--   1) stop PG on the NEW host, empty PGDATA, restore base backup
--   2) postgresql.conf:
--        restore_command = 'pgbackrest --stanza=main archive-get %f "%p"'
--        recovery_target_time = '2026-11-09 14:04:59+00'
--        recovery_target_action = 'pause'      # inspect before promote
--   3) touch $PGDATA/recovery.signal ; start PG
--   4) check data, then:
SELECT pg_is_in_recovery();       -- true while replaying
SELECT pg_wal_replay_resume();    -- or SELECT pg_promote(); when satisfied
-- Other targets: recovery_target_lsn, recovery_target_xid, recovery_target_name
-- Named marker (this DID run on PGlite 18.6, returns an LSN that varies):
SELECT pg_create_restore_point('before_bulk_delete');   -- real: 0/1726200
-- Timeline: after promote, a new timeline starts; archive keeps both histories.

-- Real PGlite fact: SHOW archive_mode;  -- off (default; must be enabled for PITR)
```

The base backup gives a consistent past state; the log holds every later change in order, so replaying it up to a target recreates any moment in between. The recovery target is just where replay stops.
हिंदी: Base backup = पुरानी consistent state, log = उसके बाद के सारे changes; target तक replay करने से किसी भी पल की state मिलती है।

## [Q219. Blue-Green Database Deployment](../../sql-practice/11-replication-scaling/219-blue-green-db-deployment.md)

**Q.**

How do you do a blue-green deployment for a database (major version upgrade or risky schema change) with minimal downtime and a rollback path? Walk through building the green copy, keeping it in sync, verifying it, switching traffic, and rolling back. Show the SQL-level verification and swap you can actually run.

**A.**

```sql
-- ============================================
-- SETUP — a single-server SIMULATION of the cut-over mechanics (MySQL 9.1 and PGlite)
-- ============================================
-- Real blue-green uses two SERVERS joined by replication (steps listed under "Alternative").
-- Below, two schemas stand in for the two environments so the verification and swap SQL is really executed.

-- MySQL:
CREATE DATABASE shop_blue;      -- live ("blue")
CREATE DATABASE shop_green;     -- candidate ("green")

CREATE TABLE shop_blue.orders (
  id          INT PRIMARY KEY,
  customer_id INT NOT NULL,
  total       DECIMAL(10,2) NOT NULL,
  status      VARCHAR(20) NOT NULL
);

INSERT INTO shop_blue.orders VALUES
  (1, 101,  49.99, 'paid'),
  (2, 102, 120.00, 'paid'),
  (3, 103,  15.50, 'pending');

-- ============================================
-- SOLUTION
-- ============================================

-- Step 1: build green = copy of blue (replication / snapshot restore in real life)
CREATE TABLE shop_green.orders LIKE shop_blue.orders;
INSERT INTO shop_green.orders SELECT * FROM shop_blue.orders;

-- Step 2: verify parity
CHECKSUM TABLE shop_blue.orders, shop_green.orders;
-- Result:
-- Table             | Checksum
-- shop_blue.orders  | 987140046
-- shop_green.orders | 987140046        <- identical content

-- Step 3: apply the risky change ONLY on green (online DDL, blue untouched)
ALTER TABLE shop_green.orders
  ADD COLUMN currency CHAR(3) NOT NULL DEFAULT 'INR',
  ADD INDEX idx_customer (customer_id),
  ALGORITHM=INPLACE, LOCK=NONE;

-- Step 4: blue keeps taking writes while green is being prepared -> drift
INSERT INTO shop_blue.orders VALUES (4, 104, 75.00, 'paid');

SELECT (SELECT COUNT(*) FROM shop_blue.orders)  AS blue_rows,
       (SELECT COUNT(*) FROM shop_green.orders) AS green_rows;
-- Result: blue_rows = 4, green_rows = 3      <- green is behind (this is what replication closes)

SELECT b.id AS missing_in_green
FROM shop_blue.orders b
LEFT JOIN shop_green.orders g ON g.id = b.id
WHERE g.id IS NULL;
-- Result: 4

-- Step 5: catch-up (replication does this continuously; here a manual delta copy)
INSERT INTO shop_green.orders (id, customer_id, total, status)
SELECT id, customer_id, total, status
FROM shop_blue.orders b
WHERE NOT EXISTS (SELECT 1 FROM shop_green.orders g WHERE g.id = b.id);

SELECT (SELECT SUM(total) FROM shop_blue.orders)  AS blue_sum,
       (SELECT SUM(total) FROM shop_green.orders) AS green_sum;
-- Result: blue_sum = 260.49, green_sum = 260.49     <- business-level reconciliation passes

-- Step 6: atomic swap (in real life: stop writes on blue, wait for lag = 0, repoint DNS/proxy)
RENAME TABLE shop_blue.orders TO shop_blue.orders_old,   -- keep old data = rollback copy
             shop_green.orders TO shop_blue.orders;       -- ONE atomic statement for all renames

SELECT table_schema, table_name FROM information_schema.tables
WHERE table_schema IN ('shop_blue', 'shop_green') ORDER BY 1, 2;
-- Result: shop_blue.orders, shop_blue.orders_old        (shop_green now empty)

SELECT id, currency FROM shop_blue.orders ORDER BY id;
-- Result: ids 1-4 all with currency = 'INR'             <- clients now see the new schema

-- ============================================
-- POSTGRESQL — same swap, transactional DDL (verified on PGlite)
-- ============================================
-- (shop_blue / shop_green created as SCHEMAS; green built with CREATE TABLE ... (LIKE ... INCLUDING ALL),
--  ALTER TABLE ... ADD COLUMN currency CHAR(3) NOT NULL DEFAULT 'INR', delta-copied: blue_sum = green_sum = 260.49)

BEGIN;
ALTER SCHEMA shop_blue  RENAME TO shop_old;
ALTER SCHEMA shop_green RENAME TO shop_blue;
COMMIT;                                    -- both renames become visible together, or neither

SELECT schema_name FROM information_schema.schemata WHERE schema_name LIKE 'shop%' ORDER BY 1;
-- Result: shop_blue, shop_old
SELECT id, currency FROM shop_blue.orders ORDER BY id;
-- Result: 1-4, all 'INR'
```

The expensive, risky work (copy, upgrade, DDL, index builds) happens on green while blue keeps serving; the cut-over itself is only a catch-up plus an atomic switch (renames, DNS, or proxy repoint) taking seconds. Because blue remains intact and can be synced backwards, rollback is a switch, not a restore.
हिंदी: भारी काम green पर होता है और blue चलता रहता है; switch सिर्फ कुछ सेकंड का होता है और blue rollback के लिए तैयार रहता है।

## [Q220. Zero-Downtime Schema Migration — Expand/Contract Pattern](../../sql-practice/11-replication-scaling/220-zero-downtime-migration.md)

**Q.**

How do you add a NOT NULL column, rename a column, and change a column type on a 100M row production table without downtime? Explain the Expand/Contract pattern step by step.

**A.**

```sql
-- ============================================
-- SCENARIO 1: ADD NOT NULL COLUMN WITH DEFAULT
-- (DANGEROUS if done naively on large table!)
-- ============================================

-- BAD (causes full table rewrite in older MySQL / full lock in PgSQL):
ALTER TABLE users ADD COLUMN phone VARCHAR(20) NOT NULL DEFAULT '';
-- MySQL 5.x: rewrites entire 100M row table! Minutes/hours of downtime
-- MySQL 8.0+: better but still risky
-- PgSQL: if DEFAULT is not volatile (constant), PgSQL 11+ adds it without rewrite!
--        But NOT NULL with DEFAULT may still need backfill verification

-- ✅ SAFE: Expand/Contract Pattern

-- PHASE 1: EXPAND — Add nullable column (instant — no table rewrite!)
ALTER TABLE users ADD COLUMN phone_new VARCHAR(20) NULL DEFAULT NULL;
-- NULL column with no DEFAULT → instant metadata change, no row rewrite
-- Deploy → app still works (column is nullable, app ignores it)

-- PHASE 2: BACKFILL in batches (no locking!)
DO $$
DECLARE
  batch_size INT := 1000;
  min_id BIGINT;
  max_id BIGINT;
  current_id BIGINT;
BEGIN
  SELECT MIN(id), MAX(id) INTO min_id, max_id FROM users;
  current_id := min_id;
  WHILE current_id <= max_id LOOP
    UPDATE users
    SET phone_new = COALESCE(phone, '')  -- backfill from old column
    WHERE id >= current_id AND id < current_id + batch_size
      AND phone_new IS NULL;
    current_id := current_id + batch_size;
    PERFORM pg_sleep(0.01);  -- 10ms pause to reduce I/O pressure
  END LOOP;
END $$;

-- MySQL equivalent:
-- Run in a loop from application or migration script:
UPDATE users SET phone_new = COALESCE(phone, '')
WHERE id >= ? AND id < ? AND phone_new IS NULL;
-- Run 1000 rows at a time with sleep between batches

-- PHASE 3: DEPLOY APP to dual-write (write to BOTH old and new column)
-- App reads from old column, writes to both:
-- INSERT INTO users (phone, phone_new) VALUES (?, ?)
-- UPDATE users SET phone = ?, phone_new = ? WHERE id = ?

-- PHASE 4: ADD NOT NULL constraint (after backfill is complete)
-- First verify no NULLs remain:
SELECT COUNT(*) FROM users WHERE phone_new IS NULL;
-- Must be 0!

-- PgSQL: add NOT NULL using NOT VALID (fast!) then validate separately:
ALTER TABLE users ADD CONSTRAINT users_phone_not_null
  CHECK (phone_new IS NOT NULL) NOT VALID;
-- NOT VALID: constraint added instantly (doesn't scan existing rows!)

-- Validate in background (scans table but doesn't hold full lock):
ALTER TABLE users VALIDATE CONSTRAINT users_phone_not_null;
-- Holds ShareUpdateExclusiveLock — reads/writes continue!

-- MySQL 8.0: ALTER TABLE is online by default (ALGORITHM=INPLACE, LOCK=NONE)
ALTER TABLE users MODIFY COLUMN phone_new VARCHAR(20) NOT NULL DEFAULT '';

-- PHASE 5: DEPLOY APP to read from new column
-- Switch reads: app reads phone_new instead of phone

-- PHASE 6: CONTRACT — Remove old column
ALTER TABLE users DROP COLUMN phone;
ALTER TABLE users RENAME COLUMN phone_new TO phone;  -- PgSQL
-- MySQL: ALTER TABLE users CHANGE phone_new phone VARCHAR(20) NOT NULL;

-- ============================================
-- SCENARIO 2: RENAME A COLUMN (Safest way)
-- ============================================

-- NEVER: ALTER TABLE users RENAME COLUMN email TO email_address;
-- → All existing queries break instantly!

-- Safe rename using virtual column / trigger:

-- PHASE 1: Add new column
ALTER TABLE users ADD COLUMN email_address VARCHAR(255) NULL;

-- PHASE 2: Sync with trigger (PgSQL)
CREATE OR REPLACE FUNCTION sync_email_columns()
RETURNS TRIGGER AS $$
BEGIN
  -- Write to email_address syncs to email and vice versa
  IF TG_OP = 'INSERT' OR TG_OP = 'UPDATE' THEN
    IF NEW.email IS DISTINCT FROM OLD.email THEN
      NEW.email_address := NEW.email;
    END IF;
    IF NEW.email_address IS DISTINCT FROM OLD.email_address THEN
      NEW.email := NEW.email_address;
    END IF;
  END IF;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER sync_email_cols
  BEFORE INSERT OR UPDATE ON users
  FOR EACH ROW EXECUTE FUNCTION sync_email_columns();

-- PHASE 3: Backfill
UPDATE users SET email_address = email WHERE email_address IS NULL;

-- PHASE 4: Deploy app to use new column name (email_address)
-- PHASE 5: Remove trigger
DROP TRIGGER sync_email_cols ON users;
DROP FUNCTION sync_email_columns();
-- PHASE 6: Drop old column
ALTER TABLE users DROP COLUMN email;

-- ============================================
-- SCENARIO 3: CHANGE COLUMN TYPE (e.g., INT → BIGINT)
-- ============================================

-- Same pattern: add new column, backfill, dual-write, switch, drop old

-- PHASE 1: Add bigint column alongside int
ALTER TABLE orders ADD COLUMN id_new BIGINT NULL;

-- PHASE 2: Backfill
UPDATE orders SET id_new = id WHERE id_new IS NULL;

-- PHASE 3: New column becomes the primary key (careful — FK constraints!)
-- Update all foreign key references too (orders.user_id etc.)

-- For INT→BIGINT PK specifically:
-- MySQL 8.0 InnoDB: ALTER TABLE orders MODIFY id BIGINT NOT NULL AUTO_INCREMENT;
-- Uses online DDL — reads/writes continue, rebuild happens in background
-- Verify with: SHOW PROCESSLIST; or monitor innodb_online_ddl_background_merge_events

-- ============================================
-- ADDING AN INDEX WITHOUT DOWNTIME
-- ============================================

-- MySQL 8.0: online DDL (default)
ALTER TABLE orders ADD INDEX idx_status (status),
  ALGORITHM=INPLACE, LOCK=NONE;
-- Reads/writes continue during index build!
-- If LOCK=NONE fails (some DDL types need LOCK=SHARED), MySQL tells you

-- PgSQL: CREATE INDEX CONCURRENTLY (always use this!)
CREATE INDEX CONCURRENTLY idx_orders_status ON orders(status);
-- ← No exclusive lock! Reads/writes continue.
-- Takes 2-3x longer than regular CREATE INDEX (two table scans)
-- Can fail: if it fails, leaves an INVALID index → DROP INDEX and retry

-- Drop invalid index (PgSQL):
SELECT indexname FROM pg_indexes
JOIN pg_index ON pg_indexes.indexname::regclass = pg_index.indexrelid
WHERE NOT pg_index.indisvalid AND tablename = 'orders';
-- If any result: DROP INDEX CONCURRENTLY the invalid index, then recreate

-- ============================================
-- TOOLS FOR SCHEMA MIGRATIONS
-- ============================================

/*
MySQL:
  gh-ost (GitHub's Online Schema Change):
    - Creates shadow table, replicates changes, atomic cutover
    - Works on tables of any size, supports MySQL replication
    - gh-ost --host=master --database=mydb --table=orders
              --alter="ADD COLUMN notes TEXT" --execute

  pt-online-schema-change (Percona Toolkit):
    - Trigger-based approach
    - Older but widely used

PostgreSQL:
  pg_repack:
    - Rebuilds table/indexes without holding locks
    - For reducing bloat or changing storage params

  Flyway / Liquibase:
    - Migration management tools
    - Support PgSQL and MySQL
    - Version-controlled migrations with rollback scripts

  squawker / migra:
    - PgSQL schema diff tools
    - Auto-generate migration SQL from schema differences
*/

-- ============================================
-- CHECKLIST FOR ZERO-DOWNTIME MIGRATION
-- ============================================

/*
Before migration:
  ✅ Test migration on staging with production-size data
  ✅ Measure migration duration on staging (estimate prod time)
  ✅ Have rollback plan for each phase
  ✅ Check for long-running transactions (they block DDL!)
  ✅ Notify team of deployment window

During backfill:
  ✅ Batch size: 1000-5000 rows per batch
  ✅ Sleep 10-50ms between batches (reduce I/O pressure)
  ✅ Monitor slow query log (backfill should not appear there)
  ✅ Monitor replication lag (backfill can cause lag on replicas)

For each ALTER TABLE:
  ✅ PgSQL: use CONCURRENTLY for indexes, NOT VALID for constraints
  ✅ MySQL: specify ALGORITHM=INPLACE, LOCK=NONE and let it fail gracefully
  ✅ Monitor active locks: pg_stat_activity / SHOW PROCESSLIST
  ✅ Set lock_timeout (PgSQL) to prevent indefinite waits:
     SET lock_timeout = '5s';  -- fail if can't acquire lock in 5 seconds
     ALTER TABLE ...;
*/
```

The key insight is that adding a nullable column is instant (metadata change only, no row rewriting), while adding a NOT NULL column triggers row rewrites on large tables. Expand/Contract separates the risky schema changes into safe incremental steps, each independently deployable and rollbackable. PgSQL's `NOT VALID` + `VALIDATE CONSTRAINT` and `CREATE INDEX CONCURRENTLY` are the specific tools that make constraint and index changes lock-free.
हिंदी: Nullable column add = instant (metadata only)। NOT NULL/DEFAULT column = full table rewrite। Expand/Contract = छोटे safe steps में break करो। PgSQL NOT VALID + CONCURRENTLY = lock-free।
