# Databases Caching Q&A

## Important scenario Q&A

**Q. A cache serves the old value after a successful write. How do you define acceptable behavior?**

**A.** State the consistency promise, track versions and coordinate invalidation with commit. Test an interleaved read and write.

## [25. SQL Databases (MySQL / PostgreSQL)](../02-Databases-Caching/25-SQL-Databases.md)

**Q1. What is a relational database and when would you choose one?**

**A.** A database that stores data in tables with a fixed schema, related through primary and foreign keys, queried with SQL, and providing ACID transactions and integrity constraints. Choose it for structured, related data needing consistency: users, orders, payments, inventory, bookings. Also when you need complex queries, joins and reporting, or when correctness matters more than extreme write scale.

**Q2. PostgreSQL vs MySQL — which would you pick and why?**

**A.** Both are excellent, ACID-compliant and battle-tested at scale. Postgres has richer features: JSONB with GIN indexes, advanced index types (partial, expression, GIN/GiST/BRIN), extensions (PostGIS, pgvector, TimescaleDB), strong standards compliance and logical replication. MySQL is simpler to operate for some teams, with very mature replication tooling and great read performance, and is widely used in legacy stacks. For a new product I'd default to Postgres unless the team or ecosystem strongly favours MySQL.

**Q. How do you protect a database query boundary?**

**A.** Bind untrusted values as parameters and allowlist authorized structural choices. Keep the database role scoped, and test ownership and tenant rules independently.

**Q4. What's the difference between a primary key and a foreign key? What about UNIQUE?**

**A.** A primary key uniquely identifies each row (NOT NULL + UNIQUE, one per table, usually indexed). A foreign key is a column referencing another table's primary key, enforcing referential integrity: you can't create an order for a non-existent user, and with `ON DELETE` rules you control cascades. UNIQUE constraints enforce uniqueness on other columns (email) and create an index.

**Q5. Why should money be stored as NUMERIC/DECIMAL, not FLOAT?**

**A.** Floating-point types are binary approximations, so 0.1 + 0.2 ≠ 0.3, and rounding errors accumulate in sums and balances. Use `NUMERIC(precision, scale)` for exact decimal math, or store integer minor units (paise/cents as BIGINT), which many payment systems do (Stripe and Razorpay amounts are in the smallest unit).

## [26. NoSQL Databases](../02-Databases-Caching/26-NoSQL-Databases.md)

**Q1. What are the main types of NoSQL databases? Give a use case for each.**

**A.** Document (MongoDB): flexible JSON documents, for catalogs, CMS and user profiles. Key-value (Redis, DynamoDB): fast lookups by key, for sessions, carts, caching and rate limits. Wide-column (Cassandra, ScyllaDB): massive write throughput and partitioned time-ordered data, for chat messages, IoT and activity logs. Graph (Neo4j): relationship traversal, for social networks, recommendations and fraud detection.

**Q2. How do NoSQL databases scale horizontally?**

**A.** By partitioning (sharding) data on a partition key, using hashing or ranges, across many nodes, often with consistent hashing so nodes can be added with minimal data movement. Each partition is replicated (e.g. a replication factor of 3) for availability. Queries that include the partition key go to a single partition, so performance stays constant as data grows. Poor key choice creates hot partitions.

**Q3. In MongoDB, when do you embed vs reference?**

**A.** Embed when the child data is accessed together with the parent, is bounded in size, and belongs only to that parent (order line items, address, menu of a restaurant), which gives one read and atomic updates. Reference when the child set is unbounded (comments, reviews, events), shared by many parents, or updated independently and frequently, which avoids the 16 MB limit and huge rewrites. Hybrids exist, like embedding the latest 5 reviews plus a reference collection.

**Q4. What is a "hot partition" and how do you avoid it?**

**A.** When a disproportionate share of traffic or data hits one partition key, e.g. partitioning by `date` (today's partition gets all writes) or a celebrity user. That node becomes the bottleneck while others idle. Avoid it with high-cardinality keys (userId, orderId), composite keys with bucketing (`channel_id + month`), write sharding (append a random suffix 0–9 and read from all 10), and caching hot reads.

**Q5. Does NoSQL mean no transactions and no consistency?**

**A.** Not anymore. Many NoSQL systems offer configurable or strong consistency: MongoDB has multi-document ACID transactions and majority read/write concerns, DynamoDB has strongly consistent reads and transactions, and Cassandra has tunable consistency (QUORUM) and lightweight transactions. They're often more expensive or limited in scope than in SQL databases, so data models are designed so that most operations touch a single document or partition.

## [27. SQL vs NoSQL — When to Use](../02-Databases-Caching/27-SQL-vs-NoSQL.md)

**Q1. How do you decide between SQL and NoSQL for a new system?**

**A.** Look at the requirements. If I need multi-entity ACID transactions, strong consistency, relational data with joins, or ad-hoc reporting, I choose SQL (usually Postgres). If access patterns are simple and known (key or partition lookups) at very high scale or write throughput, need multi-region always-on availability, or the schema varies widely, I choose an appropriate NoSQL store. I also consider the team's expertise, managed-service options and cost, and I often combine both: SQL as the source of truth and NoSQL for specific high-scale paths.

**Q2. Which database would you use for a chat application's messages? Why?**

**A.** A wide-column store like Cassandra or ScyllaDB (or DynamoDB). Writes are append-heavy and enormous in volume, reads are "latest N messages in a conversation" (partition by `conversation_id` plus a time bucket, clustered by message ID), and it needs horizontal scaling and high availability. User accounts and group metadata could stay in Postgres, with Redis for presence and unread counters.

**Q3. Which database for a payment/wallet system? Why?**

**A.** A relational database with ACID transactions (Postgres/MySQL), using a double-entry ledger table, constraints (balance ≥ 0), proper isolation or row locks to prevent double spending, idempotency keys, and an audit trail. Correctness beats scale here. When scale demands it, partition or shard by account, or use distributed SQL (Spanner, CockroachDB, Aurora) rather than an eventually consistent store.

**Q4. Can PostgreSQL replace MongoDB?**

**A.** In many cases yes. JSONB with GIN indexes supports flexible documents and containment queries, and you keep SQL joins and transactions alongside relational tables. MongoDB still shines when the whole model is document-oriented with deep nesting, when you want built-in horizontal sharding, or when the team prefers its developer experience and Atlas features. For a typical startup, Postgres + JSONB avoids running two databases.

**Q5. What does "design for queries, not data" mean in NoSQL?**

**A.** In SQL you normalize the data and rely on joins to answer any query. In NoSQL (Cassandra, DynamoDB) you first list the exact access patterns, then create tables or keys so each query hits one partition, duplicating data across multiple tables if needed (e.g. `messages_by_channel` and `messages_by_user`). Writes do more work (they update several copies) so reads are fast and predictable at scale.

## [28. Database Indexes](../02-Databases-Caching/28-Database-Indexes.md)

**Q1. What is a database index and how does it work?**

**A.** An auxiliary data structure, typically a B+tree, that keeps a column's values sorted with pointers to the rows. A lookup walks from root to leaf in O(log n) page reads instead of scanning the whole table, and the linked leaves allow efficient range scans and ordered reads. The database's query planner decides when to use it based on statistics and selectivity.

**Q2. Why not index every column?**

**A.** Every index must be updated on each insert, update and delete, so writes slow down. Indexes consume disk and memory, crowding out useful cached data. Many indexes go unused, or the planner prefers a sequential scan for low-selectivity columns. Index based on real query patterns (WHERE, JOIN, ORDER BY), monitor usage, and drop unused ones.

**Q3. When will the database NOT use an index even if one exists?**

**A.** When the query wraps the column in a function or cast (`lower(email)`, `date(created_at)`), uses a leading wildcard (`LIKE '%x'`), has a type mismatch, or uses OR conditions across different columns. Also when the predicate matches a large fraction of rows (a scan is cheaper), when statistics are stale (run ANALYZE), and with composite indexes when the query doesn't use the leftmost column. Solutions: expression indexes, trigram/full-text indexes, rewriting queries, updating stats.

**Q4. What is a covering index / index-only scan?**

**A.** An index that contains all the columns a query needs, either as key columns or via `INCLUDE`, so the DB answers from the index alone without visiting the table heap. Example: `CREATE INDEX ON orders(user_id) INCLUDE (status, total)` for `SELECT status, total FROM orders WHERE user_id=?`. Fewer I/Os, faster. In Postgres it also depends on the visibility map being up to date (VACUUM).

**Q5. How do you add an index to a 500 GB production table without downtime?**

**A.** In Postgres, use `CREATE INDEX CONCURRENTLY`, which builds without blocking writes. It takes longer and must run outside a transaction, and if it fails, drop the INVALID index and retry. In MySQL, use online DDL (`ALGORITHM=INPLACE, LOCK=NONE`) or tools like gh-ost/pt-online-schema-change. Run during low traffic, watch replication lag and disk space, and test on a staging copy first.

## [29. Composite Indexes](../02-Databases-Caching/29-Composite-Indexes.md)

**Q1. What is a composite index and the leftmost-prefix rule?**

**A.** An index on multiple columns, ordered by the first column, then the second within it, and so on. The DB can use it for queries that filter on a leftmost prefix of its columns: (A), (A,B) or (A,B,C) for index (A,B,C). It can't use it efficiently for queries on B or C alone, because those values are scattered across the index.

**Q2. How do you decide the order of columns in a composite index?**

**A.** Follow ESR: equality-filtered columns first, then the columns used for sorting, then range-filtered columns. Among equality columns, put the one that's always present (tenant_id/user_id) first. Range predicates stop further index narrowing, so put them last. Validate with EXPLAIN ANALYZE that there's no extra sort and few rows are filtered.

**Q3. Is a composite index (A, B) the same as two indexes on A and B?**

**A.** No. Two single indexes can sometimes be combined (bitmap AND/OR), but that's less efficient and can't provide ordered results across both. A composite index (A, B) serves `A=? AND B=?` and `A=? ORDER BY B` directly. It also serves queries on A alone, so a separate index on A becomes redundant, but it doesn't help queries on B alone.

**Q4. Given `WHERE status = 'PAID' AND created_at > now() - interval '1 day' ORDER BY created_at`, what index?**

**A.** `(status, created_at)`: equality on status first, then created_at, which serves both the range and the sort. If `status='PAID'` covers most rows and you mostly query recent data, consider a partial index `ON orders(created_at) WHERE status='PAID'`, which is smaller and faster.

**Q5. Too many composite indexes — what's the risk and how do you consolidate?**

**A.** Each extra index slows writes and uses memory, and overlapping ones like (user_id), (user_id, created_at) and (user_id, status, created_at) are often redundant. Consolidate by keeping indexes whose prefixes serve multiple queries, removing ones that are prefixes of others, and checking `pg_stat_user_indexes` for unused ones. Weigh read gains against write costs on hot tables.

## [30. Query Optimization + EXPLAIN](../02-Databases-Caching/30-Query-Optimization-EXPLAIN.md)

**Q1. How do you find and fix a slow query in production?**

**A.** Identify it via `pg_stat_statements`, the slow query log or APM, ranking by total time (calls × mean), not just the slowest single run. Get the plan with `EXPLAIN (ANALYZE, BUFFERS)` using real parameters. Look for sequential scans on large tables, sorts spilling to disk, nested loops with huge loop counts, and wrong row estimates. Fix with a suitable index, a query rewrite, less data selected, pagination, caching or moving the work off the hot path. Verify the new plan and monitor p95 and DB CPU afterwards.

**Q2. What's the difference between EXPLAIN and EXPLAIN ANALYZE?**

**A.** EXPLAIN shows the planner's chosen plan with estimated costs and rows, without running the query. EXPLAIN ANALYZE executes the query and adds actual time, actual rows and loops per node, so you can compare estimates with reality. Be careful: ANALYZE really runs INSERT/UPDATE/DELETE, so wrap them in a transaction and roll back.

**Q3. What is the N+1 query problem and how do you fix it?**

**A.** Fetching a list with 1 query and then running 1 extra query per item to load related data, which gives N+1 round trips that grow with page size. It's common with ORM lazy loading and GraphQL resolvers. Fix it with eager loading or joins (`include`, `selectinload`), batching into one `WHERE id IN (...)` query, or DataLoader in GraphQL. Detect it by logging query counts per request in dev and tests.

**Q4. Why is OFFSET pagination slow for deep pages?**

**A.** `OFFSET N LIMIT 20` makes the database produce and discard the first N rows on every request, so the cost grows linearly with page depth. The results also shift when rows are inserted, causing duplicates or skips. Keyset/cursor pagination (`WHERE (created_at, id) < (last_ts, last_id) ORDER BY ... LIMIT 20`) uses the index to jump straight to the position, so the cost is constant.

**Q5. The planner isn't using your index. What could be happening?**

**A.** Stale statistics (run ANALYZE). The predicate isn't sargable (function on the column, implicit cast, leading wildcard). The query doesn't match the composite index's leftmost prefix. Low selectivity makes a sequential scan genuinely cheaper. A parameter type mismatch or generic plan in prepared statements. A small table where a scan is faster anyway. Check `EXPLAIN` while testing variations, and never force plans blindly.

## [31. Normalization](../02-Databases-Caching/31-Normalization.md)

**Q1. What is normalization and why is it important?**

**A.** Organizing a relational schema so each fact is stored once, splitting data into related tables based on functional dependencies. It prevents update, insert and delete anomalies, saves space, enforces integrity through keys and constraints, and keeps a single source of truth, which makes the data correct and easier to evolve.

**Q2. Explain 1NF, 2NF and 3NF with examples.**

**A.** 1NF: atomic values and no repeating groups, so one row per order item rather than a comma-separated list. 2NF: 1NF plus no non-key column depending on only part of a composite key, so item_name moves from order_items(order_id, item_id) to a menu_items table. 3NF: 2NF plus no transitive dependencies, so customer_city moves out of orders into customers because it depends on customer_id, not order_id. Summary: depend on the key, the whole key, and nothing but the key.

**Q3. Is storing `price_at_order` in order_items a violation of normalization?**

**A.** No. It's a different fact: the price the customer actually paid at that time, which must not change when the menu price changes later. Normalization removes duplication of the same fact. Historical snapshots (prices, addresses, tax rates on invoices) are required for correctness and auditing.

**Q4. What are update, insert and delete anomalies?**

**A.** Update: the same data is stored in many rows, so changing it requires updating all of them, and missing one leaves the data inconsistent. Insert: you can't store some data without unrelated data (no restaurant without an order). Delete: deleting a row unintentionally removes other facts (the last order deletes the restaurant's info). Normalized schemas avoid these.

**Q5. When would you NOT fully normalize?**

**A.** For read-heavy paths where joins become a bottleneck (feeds, dashboards, search listings), for analytics/OLAP schemas (star schemas are intentionally denormalized), and in NoSQL databases designed around access patterns. Then I denormalize selectively with a clear sync strategy: triggers, events, materialized views or a cache. I keep the normalized OLTP tables as the source of truth.

## [32. Denormalization](../02-Databases-Caching/32-Denormalization.md)

**Q1. What is denormalization and when would you use it?**

**A.** Intentionally storing redundant or precomputed data to speed up reads by avoiding joins and aggregations at query time. Use it on read-heavy, latency-sensitive paths (feeds, listings, product pages, dashboards), for frequently computed aggregates (counts, ratings), and in NoSQL designs modeled around access patterns. Normalize first, then denormalize where measurements show a need.

**Q2. How do you keep denormalized data consistent?**

**A.** Options, from strongest to weakest: update the copy in the same DB transaction, or with triggers (strong but adds write latency and lock contention); publish domain events or use CDC (Debezium/Kafka) to update read models asynchronously (eventual, scalable); periodically refresh materialized views; and run reconciliation jobs that recompute and fix drift. Make updates idempotent and decide explicitly how much staleness each field can tolerate.

**Q3. How would you implement a like counter for a post that may go viral?**

**A.** Store likes as rows (user_id, post_id, unique) for correctness. Don't increment one DB row synchronously at high volume, because hot-row lock contention will hurt. Instead increment in Redis (INCR/HINCRBY) and flush deltas to the DB periodically, or use sharded counters (N counter rows per post, sum on read). Show approximate counts, cache the count in the post object, and reconcile periodically from the source rows.

**Q4. What's the difference between denormalization and caching?**

**A.** Both trade freshness for speed. Denormalization changes the data model: redundant data lives in the database itself as persistent columns, tables or views, maintained on writes. Caching keeps temporary copies in a separate fast layer (Redis, CDN) with TTL and invalidation, and can be thrown away and rebuilt. Denormalized data is often part of the source of truth's read path. A cache is purely an optimization.

**Q5. What are the risks of denormalization?**

**A.** Data inconsistency if sync fails or is forgotten, more complex and slower writes, more storage, write amplification, and hot-row contention for counters. Logic gets spread across triggers, events and jobs, which makes the system harder to reason about. Mitigate by documenting the owner and source of truth for each field, using idempotent async updates with retries/DLQ, and adding reconciliation and monitoring for drift.

## [33. Transactions](../02-Databases-Caching/33-Transactions.md)

**Q1. What is a database transaction?**

**A.** A sequence of operations executed as a single logical unit with ACID guarantees: all succeed and are committed, or all are rolled back. It also isolates concurrent transactions from each other's intermediate state and ensures committed data survives crashes. Typical uses are money transfers, order + stock + payment records, and anything where partial updates would corrupt data.

**Q2. How do you prevent two users from buying the last item at the same time?**

**A.** Make the check and the update atomic. Best: `UPDATE items SET stock = stock - 1 WHERE id = ? AND stock > 0` and check that the affected row count is 1. Alternatives: `SELECT ... FOR UPDATE` row locking (pessimistic), optimistic locking with a version column and retry, or SERIALIZABLE isolation with retry. At extreme scale (flash sales), use Redis atomic decrements or Lua scripts plus a queue, and reconcile with the DB.

**Q3. Why shouldn't you call external APIs inside a DB transaction?**

**A.** The transaction holds row locks and a DB connection for the entire duration. Slow or hanging external calls block other transactions, exhaust the pool and can cascade into an outage. Also, the external side effect can't be rolled back if the transaction later fails. Commit the local state first (e.g. status=PENDING plus an outbox event), then call the external service, and handle its result in a separate transaction, idempotently.

**Q4. What is a deadlock and how do you handle it?**

**A.** Two or more transactions wait for each other's locks in a cycle: T1 locks A then wants B, T2 locks B then wants A. The DB detects it and aborts one, with an error like Postgres 40P01. Prevent it by acquiring locks in a consistent order (sort IDs), keeping transactions short, and indexing foreign keys to reduce lock scope. Handle it by retrying the aborted transaction with backoff.

**Q5. Can you have a transaction across two microservices' databases?**

**A.** Not a normal ACID transaction. Two-phase commit exists but is blocking, slow and fragile, and is rarely used in microservices. Use the Saga pattern instead: a sequence of local transactions, each publishing an event, with compensating actions on failure (refund, release stock). Combine it with the transactional outbox and idempotent consumers. Design for eventual consistency between services.

## [34. ACID Properties](../02-Databases-Caching/34-ACID-Properties.md)

**Q1. Explain each ACID property with an example.**

**A.** Atomicity: a ₹500 transfer debits A and credits B together. If anything fails, neither happens. Consistency: constraints like `balance >= 0` and foreign keys always hold, and a transaction violating them is rejected. Isolation: a report running during the transfer doesn't see A debited before B is credited, so each transaction behaves as if alone (to the isolation level). Durability: once the app gets "committed", the transfer survives a crash or power loss, because the WAL was flushed to disk and possibly replicated.

**Q2. How does a database implement atomicity and durability?**

**A.** Mainly with write-ahead logging. Every change is written to a sequential log before the data pages. On COMMIT, the log record is flushed to stable storage (fsync), which gives durability. After a crash, recovery replays committed changes from the log (redo) and discards or undoes uncommitted ones, which gives atomicity. MVCC databases make uncommitted row versions invisible. Replication of the WAL to standbys adds durability across machines.

**Q3. What's the difference between Consistency in ACID and in CAP?**

**A.** ACID consistency means a transaction preserves the database's integrity constraints and invariants (valid state to valid state). CAP consistency means linearizability in a distributed system: every read sees the most recent write, across all replicas. A single-node Postgres is ACID-consistent. A replicated system can be ACID per node yet serve stale reads from replicas, which is not CAP-consistent.

**Q4. Does ACID mean my data is safe from all loss?**

**A.** No. Durability protects committed transactions from crashes and power loss on the storage it was written to. It doesn't protect against disk or machine destruction without replication, region outages without cross-region copies, accidental `DELETE`/`DROP` by people or bugs, ransomware, or corruption from bad hardware. You need replication, backups with point-in-time recovery, regularly tested restores, and access controls.

**Q5. Why do some systems relax ACID, and what do they gain?**

**A.** Strict isolation and synchronous durability cost latency and throughput, and limit availability during network partitions. Distributed NoSQL systems relax them (eventual consistency, single-item atomicity, async replication) to get horizontal scale, low latency and always-on availability, e.g. shopping carts, feeds, metrics and chat. The trade-off moves complexity to the application: handling conflicts, duplicates and stale reads.

## [35. Isolation Levels](../02-Databases-Caching/35-Isolation-Levels.md)

**Q1. What are the four isolation levels and what does each prevent?**

**A.** Read Uncommitted (allows dirty reads; in Postgres it behaves as Read Committed). Read Committed (no dirty reads, but non-repeatable reads and phantoms possible; the Postgres default). Repeatable Read (the same snapshot or rows for the whole transaction, so no non-repeatable reads; in Postgres also no phantoms, since it's snapshot isolation; the MySQL default). Serializable (equivalent to some serial order, prevents all anomalies including write skew, at the cost of aborts and retries).

**Q2. What is write skew? Give an example and fix.**

**A.** Two concurrent transactions read an overlapping set of data, each makes a decision based on it, and each updates different rows, so together they violate an invariant that each alone would preserve. Example: two doctors each see two on call and each goes off call, leaving zero. Snapshot isolation (Repeatable Read) doesn't prevent it. Fixes: SERIALIZABLE with retries, explicitly locking the rows read (`FOR UPDATE`), or materializing the constraint (a row or constraint that both transactions must update).

**Q3. What is the default isolation level in PostgreSQL and MySQL, and does it matter?**

**A.** Postgres: Read Committed. MySQL InnoDB: Repeatable Read. It matters because code that is safe in one might not be in the other. In Postgres Read Committed, a read-then-update without locking can lose updates. MySQL Repeatable Read gives a stable snapshot for plain reads, but plain read-then-write can still lose updates without `FOR UPDATE`. Always use atomic updates or explicit locking for critical read-modify-write.

**Q4. Why not always use Serializable?**

**A.** It reduces concurrency and adds overhead (dependency tracking or locking). Under contention, many transactions abort with serialization failures and must be retried, which hurts latency and throughput, and every code path needs retry logic. Most workloads get correctness from Read Committed plus targeted techniques (atomic updates, row locks, unique or exclusion constraints). Use Serializable where complex invariants span multiple rows.

**Q5. How do you prevent two users from booking the same time slot?**

**A.** Best is a database constraint: a unique constraint on (resource, slot) for fixed slots, or a Postgres exclusion constraint with range types for arbitrary intervals. The DB guarantees no overlap even under concurrency, and the losing transaction gets an error to show "slot taken". Alternatives: lock the resource row with `SELECT ... FOR UPDATE` before checking and inserting, or Serializable isolation with retries. For high contention (concert tickets), add short-lived holds in Redis and a queue.

## [36. Database Locks](../02-Databases-Caching/36-Database-Locks.md)

**Q1. What's the difference between shared and exclusive locks?**

**A.** A shared lock allows other transactions to also take shared locks (read) but blocks exclusive ones (write). An exclusive lock blocks both. UPDATE and DELETE take exclusive row locks automatically, and `SELECT ... FOR UPDATE` takes them explicitly. In MVCC databases, plain SELECTs read a snapshot without locks, so reads and writes don't block each other.

**Q2. What is a deadlock and how do you prevent it?**

**A.** A cycle of transactions each waiting for a lock held by another. The DB detects it and aborts one (Postgres error 40P01). Prevent it by acquiring locks in a consistent global order (sort IDs), keeping transactions short, avoiding user interaction or network calls inside them, and indexing foreign keys. Handle it with automatic retries with backoff.

**Q3. Optimistic vs pessimistic locking — when to use which?**

**A.** Pessimistic (`FOR UPDATE`) locks before modifying, which is good for high-contention, short critical sections like wallet debits or stock decrements, where conflicts are likely and retries are expensive. Optimistic uses no lock and checks a version or timestamp at write time, then retries or reports a conflict. It's good for low contention and long user think-time, like editing a profile or document in a form, and maps naturally to HTTP ETag/If-Match.

**Q4. How can a schema migration take down production, and how do you avoid it?**

**A.** DDL like ALTER TABLE needs a strong table lock. If a long query is running, the ALTER waits, and every new query on the table queues behind the waiting ALTER, so the table is effectively frozen. Avoid it by setting `lock_timeout` (fail fast and retry), using non-blocking operations (`CREATE INDEX CONCURRENTLY`, nullable columns or constant defaults, `NOT VALID` constraints then VALIDATE), backfilling in small batches, running during low traffic, and linting migrations with tools like squawk or strong_migrations.

**Q5. How would you build a reliable job queue on PostgreSQL?**

**A.** A jobs table with status and run_at columns. Workers claim jobs with `SELECT ... FOR UPDATE SKIP LOCKED LIMIT n` inside a transaction (or an UPDATE ... RETURNING with that subquery), so each job is claimed by exactly one worker without blocking others. Add retries with attempt counts and backoff, a visibility timeout for stuck "running" jobs, and an index on (status, run_at). You get transactional enqueue with business data (same commit). For very high throughput, use a dedicated broker.

## [37. MVCC — Multi-Version Concurrency Control](../02-Databases-Caching/37-MVCC.md)

**Q1. What is MVCC and why is it used?**

**A.** Multi-Version Concurrency Control keeps multiple versions of each row. Writers create new versions instead of overwriting, and each transaction reads from a consistent snapshot of committed versions. Readers never wait for writers and vice versa, which gives high concurrency, consistent reads for long queries and backups, and the basis for snapshot isolation. It's used by Postgres, MySQL InnoDB, Oracle, MongoDB and others.

**Q2. Does MVCC eliminate all locking?**

**A.** No. It removes read/write blocking, but concurrent writes to the same row still conflict. The second writer waits for the first to commit (row lock), and at higher isolation levels it may be aborted. DDL still needs table locks, and explicit locks (`FOR UPDATE`) are still used for read-modify-write correctness.

**Q3. What is VACUUM in PostgreSQL and why is it needed?**

**A.** Because updates and deletes leave dead tuple versions in the table, VACUUM reclaims space from tuples no longer visible to any transaction, updates the visibility map (enabling index-only scans), and freezes old transaction IDs to prevent XID wraparound. Autovacuum runs it automatically, but busy tables may need tuned thresholds. `VACUUM FULL` rewrites the table to shrink it but takes an exclusive lock, so use pg_repack online instead.

**Q4. How can a long-running transaction hurt a Postgres database?**

**A.** It holds an old snapshot, so VACUUM can't remove any dead tuples created after it began, anywhere in the database. Hot tables bloat, indexes grow, queries slow down, and in extreme cases it pushes toward XID wraparound. It may also hold locks that block DDL. Mitigate with `idle_in_transaction_session_timeout` and statement timeouts, by running analytics on replicas, by monitoring `pg_stat_activity`, and by watching replication slots too, because abandoned slots have the same effect.

**Q5. How does MVCC differ between PostgreSQL and MySQL InnoDB?**

**A.** Postgres stores new row versions in the table heap itself (append-new, mark-old-dead), so old versions live in the table until VACUUM. Non-HOT updates must also update every index, causing write amplification. InnoDB updates rows in place in the clustered index and writes the previous version to the undo log. Readers reconstruct old versions from undo, and a purge thread cleans it. Long transactions in InnoDB grow the undo history and slow reads, while in Postgres they cause table bloat.

## [38. Connection Pooling](../02-Databases-Caching/38-Connection-Pooling.md)

**Q1. What is connection pooling and why is it important?**

**A.** Maintaining a set of open, reusable DB connections that requests borrow and return. Creating a connection costs tens of milliseconds (TCP, TLS, auth, backend process spawn) and server memory, and databases support a limited number of connections. Pooling removes per-request connection overhead, caps concurrency against the DB to protect it, and improves latency and stability under load.

**Q2. How do you size a connection pool?**

**A.** Based on DB capacity, not app traffic. A DB can only execute roughly `2 × cores` queries efficiently in parallel, and more connections add contention. Set a total connection budget (below `max_connections`, with room for admin and migrations), divide it across app instances and workers, and validate with Little's Law (RPS × average query time). Use a short acquire timeout to fail fast, and monitor waiting count, utilization and DB load, then adjust.

**Q3. What's PgBouncer and when do you need it?**

**A.** A lightweight external Postgres connection pooler. Clients connect to PgBouncer, which multiplexes them onto a small number of real server connections. In transaction mode, a server connection is assigned only for the duration of a transaction. You need it when many app instances, processes or serverless functions would otherwise exceed the DB's connection limit, or to absorb connection storms. The caveat is that transaction mode breaks session-level features (SET, LISTEN/NOTIFY, temp tables, session advisory locks, and prepared statements in older versions).

**Q4. Your app's requests are timing out but DB CPU is low. What do you suspect?**

**A.** Pool exhaustion: all connections are checked out and requests wait for one. Likely causes are connection leaks (not released on error paths), long-held connections (transactions spanning external API calls or user waits), too small a pool for traffic, or slow queries and N+1 holding connections. Check pool metrics (waiting count), `pg_stat_activity` for idle-in-transaction sessions, and add `finally { release() }`, timeouts and `idle_in_transaction_session_timeout`.

**Q5. How do you handle database connections in serverless functions?**

**A.** Each concurrent function instance may open its own connections, which can overwhelm the DB during spikes. Mitigations: reuse the client across warm invocations (global scope), set the per-instance pool size to 1–2, put a managed pooler in front (RDS Proxy, PgBouncer, Supabase/Neon poolers, Prisma Accelerate), or use HTTP-based DB drivers (Neon/PlanetScale serverless drivers). Also cap function concurrency.

## [39. Pagination (Cursor vs Offset)](../02-Databases-Caching/39-Pagination-Cursor-vs-Offset.md)

**Q1. Explain offset vs cursor pagination and their trade-offs.**

**A.** Offset (`LIMIT n OFFSET k`) is simple and supports jumping to arbitrary pages, but the DB scans and discards k rows, so deep pages get slow, and concurrent inserts or deletes shift results (duplicates or skips). Cursor/keyset pagination uses the last item's sort key as a bookmark (`WHERE (created_at,id) < (…) LIMIT n`), so with a matching index it costs the same at any depth and stays stable under inserts. But you can't jump to page 57 or easily show total pages.

**Q2. Why do you need a tie-breaker column in cursor pagination?**

**A.** The sort key (e.g. created_at) may not be unique, since many rows can share a timestamp. Without a unique tie-breaker (id), rows with the same value can be skipped or repeated at page boundaries. Sort by `(created_at DESC, id DESC)`, compare with the row-value `(created_at, id) < (:t, :id)`, and index both columns in the same order.

**Q3. How would you paginate a news feed that updates in real time?**

**A.** Cursor pagination on a stable sort key (created_at plus id, or a ranking score plus id snapshot), with an opaque cursor token and `hasMore`. Scrolling down uses `nextCursor`. New items at the top are fetched separately with a "newer than first item" query or a "new posts" banner via push/WebSocket. Personalized ranked feeds often precompute a ranked list per user (in Redis), and the cursor is the position or score within that list.

**Q4. How do you show the total count efficiently on a huge table?**

**A.** Avoid exact `COUNT(*)` per request on large tables. Options: show approximate counts ("10k+") from planner statistics, maintain counter tables updated via triggers or events, cache counts in Redis with a TTL, cap counting (`SELECT count(*) FROM (SELECT 1 ... LIMIT 1001)`), or use the search engine's count. Many products drop total pages entirely in favour of infinite scroll.

**Q5. What should a good paginated API response look like?**

**A.** A consistent envelope: `data` (items), `pagination: { nextCursor, hasMore }` (and maybe `prevCursor`). Use an opaque, possibly signed cursor. Enforce a server-side max limit (e.g. 100) with a sensible default, document a stable sort order, and keep filter parameters with the cursor (or embedded in it) so pages stay consistent. For offset-based admin APIs: `page`, `limit`, an optional `total`, and a cap on maximum page depth.

## [40. Read Replicas](../02-Databases-Caching/40-Read-Replicas.md)

**Q1. What are read replicas and when would you use them?**

**A.** Copies of the primary database kept up to date via replication (usually async). They serve read-only queries. Use them when the workload is read-heavy and the primary's CPU or IO is saturated by reads, to isolate heavy reporting, analytics or exports from OLTP traffic, to serve reads closer to users in other regions, and as standby candidates for failover. They don't scale writes.

**Q2. What is replication lag and how do you handle it?**

**A.** The delay between a commit on the primary and its application on a replica, ranging from milliseconds to seconds or more under load. It causes stale reads, especially read-after-write anomalies. Handle it by routing critical and just-written reads to the primary (read-your-own-writes for a short window), tracking the replication position (LSN/GTID) and only reading from caught-up replicas, returning updated data in write responses, monitoring lag and removing lagging replicas from rotation, and accepting staleness where it's fine.

**Q3. Synchronous vs asynchronous replication — trade-offs?**

**A.** Synchronous: the primary waits for the replica to confirm before acknowledging a commit. There's no data loss on failover (RPO ≈ 0), but write latency is higher, and writes can stall if the standby is slow or unavailable. Asynchronous: the commit is acknowledged immediately, so writes are fast, but replicas lag, and if the primary fails, recent commits may be lost. Common setup: one synchronous standby for HA and async read replicas for scaling.

**Q4. Can read replicas replace backups?**

**A.** No. Replication copies every change instantly, including mistakes: an accidental `DELETE FROM users` or `DROP TABLE` replicates to all replicas within milliseconds, and logical corruption propagates too. Backups with point-in-time recovery (snapshots + WAL archiving), ideally in another region or account, are needed to restore to a moment before the mistake. A delayed replica is a partial safety net, not a substitute.

**Q5. Your read replicas are lagging minutes behind. What could cause it?**

**A.** Heavy write bursts on the primary (bulk imports, large migrations), a replica that's under-provisioned (smaller instance, less IOPS) or overloaded by heavy queries, long-running queries on the replica conflicting with WAL replay (Postgres `max_standby_streaming_delay`/hot standby feedback), network bottlenecks between regions, or single-threaded apply (older MySQL). Fix by right-sizing replicas, batching bulk writes, moving analytics to a dedicated replica or warehouse, tuning replay settings, and monitoring.

## [41. Database Partitioning](../02-Databases-Caching/41-Database-Partitioning.md)

**Q1. What is database partitioning and why use it?**

**A.** Splitting a large table into smaller physical partitions by a key, while it stays one logical table. Benefits: partition pruning (queries scan only relevant partitions), smaller per-partition indexes that fit in memory, faster maintenance (vacuum, reindex, backups per partition), and cheap data lifecycle management (drop or detach old partitions instantly instead of mass DELETEs). It's done within one database server.

**Q2. What are range, list and hash partitioning? When to use each?**

**A.** Range: by value ranges, usually time (monthly), for time-series, logs, orders and retention policies. List: by discrete values (region, tenant tier, status), when queries naturally target categories. Hash: by hash of a key, for even distribution when there's no natural range and the goal is spreading data and IO evenly (but no range pruning). Subpartitioning can combine them, e.g. range by month, then hash by user.

**Q3. What's the difference between partitioning and sharding?**

**A.** Partitioning divides a table within a single database instance. It's transparent to the app, keeps normal ACID transactions, and improves manageability and query performance, but doesn't add CPU or IO capacity beyond one server. Sharding distributes data across multiple database servers, scaling writes and storage horizontally, but requires routing, makes cross-shard queries and transactions hard, and is much more complex. Partition first, shard when one server isn't enough.

**Q4. What are pitfalls of partitioning in PostgreSQL?**

**A.** Queries without the partition key hit all partitions. Unique and primary keys must include the partition key, so global uniqueness of `id` alone needs another approach. Too many partitions increase planning time. Future partitions must be pre-created (pg_partman). Rows landing in a default partition can block creating new ranges. Moving rows between partitions on key updates is costly. And a bad partition key makes partitions uneven.

**Q5. How would you design storage for 2 billion events per month with 90-day retention?**

**A.** Range-partition by day or week on event time (or use TimescaleDB hypertables or ClickHouse for analytics), with indexes local to each partition on the common filters (user_id, event_type). Insert in batches. Use automated partition creation and retention that drops partitions older than 90 days (archive to S3/Parquet first if needed). Run heavy analytics on a columnar store fed via CDC. If write volume exceeds one node, shard by user_id or tenant across nodes (Citus, or Cassandra/ClickHouse clusters).

## [42. Database Sharding](../02-Databases-Caching/42-Database-Sharding.md)

**Q1. What is sharding and when should you do it?**

**A.** Splitting a dataset across multiple independent database servers by a shard key, so each holds a subset and handles part of the load. Do it when write throughput, data size or the working set exceeds what one well-tuned primary can handle, after exhausting indexing, caching, read replicas, vertical scaling, partitioning and functional decomposition. Or adopt a natively distributed DB from the start if huge scale is a known requirement.

**Q2. How do you choose a shard key?**

**A.** High cardinality with an even distribution of both data and traffic. It should be included in most queries so they hit one shard, and it should co-locate data that's accessed or transacted together (shard by user_id or tenant_id so a user's orders, wallet and addresses live together). Avoid monotonic keys (timestamps), low-cardinality keys (country, status) and keys with celebrity hotspots. Think about future cross-shard needs.

**Q3. What problems does sharding introduce and how do you handle them?**

**A.** Cross-shard queries (handle with scatter-gather or, better, CDC into a search or analytics store), cross-shard transactions (co-location, sagas, rarely 2PC), global IDs (Snowflake, UUIDv7, IDs embedding the shard), joins (denormalize, reference tables), hot shards (isolate big tenants, split shards), resharding (logical shards plus online migration), and operational overhead (automated migrations, backups and monitoring per shard).

**Q4. Why use many logical shards instead of hash % number_of_servers?**

**A.** With `hash % N`, adding a server changes N and remaps nearly every key, which forces massive data movement. With a fixed large number of logical shards (1024) mapped to physical servers, a key's logical shard never changes. Scaling just moves some logical shards to new servers and updates the mapping. Consistent hashing gives a similar benefit with less data movement when nodes change.

**Q5. Design the data layer for a multi-tenant SaaS with 50,000 businesses, a few of them huge.**

**A.** Shard by tenant_id using a directory (lookup) mapping tenants to shards, so all of a tenant's data is co-located and transactions stay single-shard. Small tenants are packed many per shard. Huge tenants get dedicated shards, and the lookup can move them. Use global small tables as reference tables, a tenant-aware connection router with caching, CDC to a warehouse for cross-tenant analytics, and per-tenant rate limits to avoid noisy neighbours. Citus or a schema-per-tenant approach can simplify it.

## [43. Redis — Caching](../02-Databases-Caching/43-Redis-Caching.md)

**Q1. What is Redis and why is it fast?**

**A.** An in-memory key-value store with rich data structures. It's fast because data is in RAM, operations are simple and mostly O(1) or O(log n), commands run on a single thread (no locking or context switching, and each command is atomic), it uses an efficient event loop for networking, and it has a compact protocol with pipelining. Typical latency is sub-millisecond, and one node handles 100k+ ops/sec.

**Q2. When should you use a cache, and what should you not cache?**

**A.** Cache read-heavy, expensive or slow-to-compute data that's reused across requests and can tolerate some staleness: product and menu data, config, aggregates, external API responses, sessions. Avoid caching data that must be perfectly fresh at decision time (balances, stock at checkout), low-reuse personalized data (poor hit rate), and very large values. Never treat the cache as the only copy of important data unless Redis is configured as a durable store.

**Q3. What happens if Redis goes down?**

**A.** If designed correctly, the app falls back to the database with short Redis timeouts and graceful error handling, at higher latency. The risk is a sudden load spike on the DB (all misses at once), which can take it down. Mitigations: Redis replicas with automatic failover (Sentinel, ElastiCache Multi-AZ), circuit breakers around cache calls, request coalescing, rate limiting and load shedding during cache outages, and warming the cache after recovery.

**Q4. How do you measure if your cache is effective?**

**A.** Hit ratio (hits / (hits + misses)) per key pattern, latency of cache calls (p99), DB load reduction (QPS and CPU before vs after), memory usage, eviction rate (high evictions mean the cache is too small or TTLs are wrong) and key count. Also track staleness incidents, i.e. bugs from stale data, to tune TTLs and invalidation.

**Q5. Redis vs Memcached?**

**A.** Both are in-memory caches with similar latency. Redis has rich data types (hashes, lists, sets, sorted sets, streams, geo), optional persistence, replication and failover, clustering, Lua scripting and pub/sub, so it's the default choice. Memcached is simpler: strings only, multi-threaded, no persistence or replication. It's good for very large, simple caches, and Facebook famously uses it at massive scale. Pick Redis unless you have a specific reason.

## [44. Redis Data Structures](../02-Databases-Caching/44-Redis-Data-Structures.md)

**Q1. Which Redis data structure would you use for a leaderboard and why?**

**A.** A sorted set (ZSET). Members are user IDs and scores are points. `ZINCRBY` updates a score atomically in O(log n), `ZREVRANGE 0 9 WITHSCORES` returns the top 10, and `ZREVRANK` gives a user's rank, all efficient even with millions of members, thanks to the skip list + hash table implementation. For multiple time windows (daily or weekly), use separate keys with TTL, or `ZUNIONSTORE` to aggregate.

**Q2. How would you implement a rate limiter in Redis?**

**A.** Fixed window: `INCR rl:user:minute` with `EXPIRE 60`, and reject if the count exceeds the limit. Simple, but bursty at window edges. Sliding window log: a sorted set of request timestamps, removing old entries with `ZREMRANGEBYSCORE`, counting with `ZCARD`, and adding the new one, wrapped in MULTI or Lua for atomicity. Token bucket: store tokens and last refill time in a hash, updated by a Lua script. Redis is shared across all API instances, so the limit is global (Topics 59–62).

**Q3. Redis List vs Stream for a job queue?**

**A.** Lists (`LPUSH`/`BRPOP`) are simple, but a message popped by a worker that then crashes is lost unless you use `BLMOVE` to a processing list and handle recovery yourself. Streams provide consumer groups, per-message IDs, acknowledgements (`XACK`), a pending list and reclaiming of stuck messages (`XAUTOCLAIM`), plus history and replay, giving at-least-once delivery. Use Streams (or BullMQ, or a real broker) when you need reliability.

**Q4. How do you count unique visitors efficiently for millions of users?**

**A.** HyperLogLog: `PFADD uv:page:date userId` and `PFCOUNT`. It uses a fixed ~12 KB per key with about 0.81% standard error, and HLLs can be merged (`PFMERGE`) for weekly or monthly counts. If you need exact counts or set operations with numeric IDs, bitmaps (`SETBIT`/`BITCOUNT`) are compact (1 bit per user ID). Avoid storing millions of IDs in a Set if approximate counts are acceptable.

**Q5. Why should you avoid the KEYS command in production, and what are other Redis pitfalls?**

**A.** `KEYS *` scans the whole keyspace in one blocking O(n) command, freezing the single-threaded server for every client. Use `SCAN` with a cursor instead. Other pitfalls: big keys (huge values or collections) cause latency spikes and slow deletes (use `UNLINK`), keys without TTLs grow memory, hot keys overload one cluster shard, `FLUSHALL` and other dangerous commands should be renamed or ACL-restricted, and Pub/Sub messages are lost if subscribers are disconnected (use Streams for durability).

## [45. Cache-Aside Pattern (Lazy Loading)](../02-Databases-Caching/45-Cache-Aside-Pattern.md)

**Q1. Explain the cache-aside pattern.**

**A.** The application owns the caching logic. On read, it checks the cache. On a hit it returns the value. On a miss it loads from the database, populates the cache with a TTL and returns. On write, it updates the database (the source of truth) and then invalidates the cached entry, so the next read loads fresh data. Only requested data gets cached, and if the cache fails, the app can still read from the DB.

**Q2. Why delete the cache entry on write instead of updating it?**

**A.** Concurrent writers can update the cache out of order and leave a permanently stale value until TTL. Updating the cache also wastes work for keys that may never be read, and with complex cached views it's error-prone to recompute correctly. Deleting is idempotent and simple: the next reader fetches the current value from the DB.

**Q3. What consistency issues does cache-aside have and how do you mitigate them?**

**A.** Stale reads are possible within the TTL. A race where a reader that missed writes an old value after a writer's invalidation can make it last until the TTL. If invalidation fails, stale data stays. Mitigations: always use TTLs (with jitter), update the DB then delete (never the reverse), delayed double delete, versioned keys, lease or compare-and-set mechanisms (Facebook leases), CDC-driven invalidation, and bypassing the cache for critical reads.

**Q4. What is negative caching and why use it?**

**A.** Caching "not found" results (e.g. a `null` marker with a short TTL) so repeated requests for non-existent keys don't hit the DB every time. It protects against cache penetration attacks (random IDs) and buggy clients. Keep the TTL short so newly created items appear soon, or invalidate on create. Bloom filters are a complementary defence (Topic 53).

**Q5. When is cache-aside not a good fit?**

**A.** When data must always be fresh (use the DB directly), when write-heavy data is invalidated so often the hit rate is poor, when the first-request (cold miss) latency is unacceptable (use refresh-ahead or pre-warming), or when you want the cache always populated with writes (write-through). It also needs discipline: every write path must invalidate, which is why CDC-based invalidation helps in larger systems.

## [46. Write-Through Pattern](../02-Databases-Caching/46-Write-Through-Pattern.md)

**Q1. What is write-through caching?**

**A.** A strategy where every write updates both the cache and the database synchronously, and success is returned only when both are done. The cache always holds the latest written data, so reads (especially right after writes) are fast and fresh. It's often combined with read-through loading for misses.

**Q2. Write-through vs cache-aside — when would you choose write-through?**

**A.** When data is read soon and often after being written and stale or missed reads are costly: sessions, user profiles and settings, configuration, game state, recently created content. Cache-aside is better for general read-heavy data, where caching only what's read avoids polluting memory and writes stay cheaper. Many systems combine them: write-through for hot entities, cache-aside for the rest.

**Q3. What are the downsides of write-through?**

**A.** Higher write latency, because every write hits two systems. Cache pollution, because data that's never read still takes memory, so use TTLs. Complexity in keeping the cache and DB in sync on partial failures and with concurrent writers (out-of-order sets). And if the cache is down, you must decide whether writes fail or degrade, usually degrading by writing the DB and invalidating.

**Q4. What should happen if the DB write succeeds but the cache write fails?**

**A.** The DB is the source of truth, so the user's write is successful and shouldn't fail. Remove the possibly stale key (delete), or retry the set asynchronously, log or alert, and rely on TTL as the final safety net. Never write the cache first and then the DB, because if the DB fails you'd serve data that doesn't exist.

**Q5. How do you avoid stale data from concurrent write-through updates?**

**A.** Include a monotonically increasing version (or updated_at) with each write, and make the cache update conditional, only if newer (an atomic compare-and-set via a Lua script). Or serialize writes per entity (row locks or a single writer per key), or fall back to delete-on-write. Short TTLs bound any inconsistency.

## [47. Write-Back Pattern (Write-Behind)](../02-Databases-Caching/47-Write-Back-Pattern.md)

**Q1. What is write-back caching and how is it different from write-through?**

**A.** Write-back writes only to the cache and acknowledges immediately, then persists to the DB asynchronously, in batches and coalesced. Write-through writes to the cache and the DB synchronously before acknowledging. Write-back gives the lowest write latency and much lower DB load, but the DB lags behind and unflushed data can be lost if the cache fails. Write-through is consistent and durable but slower on writes.

**Q2. When would you use write-back?**

**A.** For very high-volume, low-criticality writes where losing a few seconds of updates is acceptable and eventual DB consistency is fine: view, like and play counters, last-seen timestamps, telemetry and location pings, analytics events, game scores, rate-limit counters. Never for payments, orders, inventory reservations or anything legally or financially critical.

**Q3. How do you reduce data-loss risk in write-back?**

**A.** Persist the cache (Redis AOF with fsync every second) and replicate it with automatic failover. Flush frequently and on shutdown. Make the "read and reset" of pending deltas atomic. Better still, write events to a durable log (Kafka, Redis Streams) and aggregate from there, so data can be replayed after a crash. Make flushes idempotent and monitor flush lag and backlog.

**Q4. How would you design a view counter for a viral video receiving 1M views per minute?**

**A.** Don't update one DB row per view. Increment an in-memory counter (Redis INCR, possibly sharded into N keys to avoid a hot key, summed on read) and also append events to Kafka if per-view analytics or fraud filtering is needed. A worker flushes aggregated deltas to the DB every few seconds in a single batched update. Display the count from Redis, possibly approximated. Reconcile periodically from the event log, and deduplicate bot or repeated views in the stream pipeline.

**Q5. What happens to reads in a write-back system?**

**A.** Reads should come from the cache, which has the latest state. Reading from the DB returns slightly stale data, which is acceptable for analytics and reports. If the cache entry is evicted before a flush, you lose pending updates unless they're tracked separately, so dirty entries must not be evicted (or must be flushed first), or deltas should be kept in a structure that isn't evicted (maxmemory policies, separate Redis instance with noeviction).

## [48. Cache TTL + Invalidation](../02-Databases-Caching/48-Cache-TTL-Invalidation.md)

**Q1. How do you choose a TTL?**

**A.** By the maximum staleness the business can tolerate for that data and how often it changes. Rarely changing catalog data gets minutes to hours (plus invalidation). Fast-changing but important data (availability, stock display) gets seconds. Must-be-exact data (balances at payment) isn't cached at all. Also consider hit ratio vs freshness, the cost of a miss, and add jitter to avoid synchronized expirations. TTL is also the safety net for missed invalidations, so always set one.

**Q2. What cache invalidation strategies do you know?**

**A.** Explicit delete on write (update the DB, then delete the key). Event or CDC-driven invalidation from the DB change stream, which covers every writer. Versioned keys and namespace bumps, for bulk invalidation without scanning. Tag- or surrogate-key-based purges, for CDNs and page caches. Pub/sub broadcasts to clear in-process caches across instances. Time-based expiry and stale-while-revalidate. Often combined in layers.

**Q3. How do you invalidate data cached in multiple layers (Redis, CDN, browser)?**

**A.** Invalidate from the innermost layer outward: DB, then Redis, then app L1 via pub/sub, then CDN purge by URL or tag, so outer layers refill from fresh data. Browser and mobile caches can't be purged remotely, so use short `max-age` with ETag revalidation, versioned URLs for static assets, and optionally push events (WebSocket or silent push) that tell clients to refetch. Never publicly cache user-specific responses.

**Q4. Why is cache invalidation considered hard?**

**A.** Caches are distributed copies updated asynchronously. Race conditions (a stale value set after an invalidation), many write paths (admin tools, batch jobs, other services) that can forget to invalidate, derived or aggregated cached data (lists, search pages) that depend on many entities, multiple cache layers with different controls, network failures during invalidation, and ordering across regions all make it hard to guarantee that no stale value survives. TTLs, CDC and versioning reduce the risk.

**Q5. What is stale-while-revalidate and when is it useful?**

**A.** A strategy where an expired (stale) cached response is served immediately while a background request refreshes it, so users never wait for the refresh and the origin gets a single revalidation instead of a stampede. It's supported in the HTTP `Cache-Control` header, CDNs, SWR and React Query, and server-side caches. Useful for data where slight staleness is fine (feeds, listings, profiles) and latency matters.

## [49. Cache Eviction (LRU / LFU)](../02-Databases-Caching/49-Cache-Eviction-LRU-LFU.md)

**Q1. What is LRU and how would you implement it in O(1)?**

**A.** Least Recently Used evicts the item that hasn't been accessed for the longest time. For O(1) get and put, combine a hash map (key → node) with a doubly linked list ordered by recency. On get, look up the node and move it to the head. On put, insert or update at the head, and if capacity is exceeded, remove the tail node and delete its key from the map. In JS, a `Map`'s insertion order can emulate this.

**Q2. LRU vs LFU — when is each better?**

**A.** LRU adapts quickly to changing access patterns and is simple, good for workloads with temporal locality (recent items get reaccessed). But one-off scans can flush hot data. LFU keeps consistently popular items and resists scans, which suits skewed, stable popularity (top products, config). But it can keep formerly popular items too long without decay, and new items get evicted before building frequency. Modern caches (W-TinyLFU, Redis LFU with decay) combine both.

**Q3. Which Redis eviction policy would you use?**

**A.** For a pure cache, `allkeys-lru`, or `allkeys-lfu` if popularity is skewed and stable. For Redis used as a data store (queues, sessions, rate limiter state) where silent data loss is unacceptable, use `noeviction` and monitor memory, so writes fail loudly rather than dropping data. `volatile-*` policies apply only to keys with TTLs, which is useful when mixing cache keys (with TTL) and persistent keys in one instance, though separate instances are cleaner.

**Q4. How do you know your cache is too small?**

**A.** A high eviction rate (`evicted_keys` growing steadily), a falling hit ratio, memory constantly at `maxmemory`, and DB load rising even though data is cacheable. Compare the working set size to cache size. Fixes: add memory or shards, reduce value sizes (compression, fewer fields), set appropriate TTLs, stop caching low-value data, or switch to a policy that suits the access pattern (LFU).

**Q5. What's the difference between eviction and expiration?**

**A.** Expiration removes a key because its TTL elapsed, which is a freshness and correctness decision you control per key. Eviction removes keys because memory is full, which is a capacity decision made by the cache's policy, regardless of TTL. In a healthy system most removals are expirations. Lots of evictions means memory pressure and probably a worse hit ratio.

## [50. Cache Stampede + Thundering Herd](../02-Databases-Caching/50-Cache-Stampede-Thundering-Herd.md)

**Q1. What is a cache stampede and how do you prevent it?**

**A.** When a hot cached item expires or is invalidated, many concurrent requests miss at once and all hit the backend to recompute it, overloading it. Prevention: a distributed lock or single-flight so only one request recomputes, in-process request coalescing, stale-while-revalidate (serve the old value while one refresh runs), probabilistic early refresh (XFetch), TTL jitter to avoid synchronized expiry, pre-warming or background refresh of known hot keys, and edge features like Nginx `proxy_cache_lock`.

**Q2. What is the thundering herd problem? Give examples outside caching.**

**A.** Many clients or processes simultaneously reacting to the same event and hitting the same resource. Examples: all mobile clients reconnecting to WebSocket servers after a deploy, synchronized retries after an outage, cron jobs at exactly midnight on millions of devices, many workers woken by one available lock or connection, and everyone loading a ticket page at sale time. Fixes: backoff with jitter, randomized schedules, waiting rooms or queues, rate limiting and load shedding, and gradual traffic ramp-up.

**Q3. Locking vs stale-while-revalidate — which is better?**

**A.** Locking guarantees one recomputation, but other requests must wait (added latency) or need a fallback, and locks need TTLs and careful release. Stale-while-revalidate gives the best user latency, since requests get the slightly stale value instantly while one background refresh runs, but you must store the value past its soft expiry and accept brief staleness. In practice, use SWR for hot keys where slight staleness is fine, and a lock or single-flight for cold misses.

**Q4. Why add jitter to TTLs?**

**A.** If many keys are written at the same time (deploy, cache warm-up, batch job) with the same TTL, they all expire at the same moment, causing a synchronized wave of misses and a DB load spike. Randomizing TTLs (e.g. ±10–20%) spreads expirations over time, smoothing backend load. The same idea applies to retries and reconnects.

**Q5. Your Redis cluster restarted and the DB is getting crushed. What do you do now and to prevent it next time?**

**A.** Now: shed or rate-limit traffic to protect the DB (serve degraded responses for non-critical features, return cached CDN content), enable request coalescing or locks if available, and prioritize warming the hottest keys. Prevention: Redis replicas with automatic failover (no full cold start), persistence for faster warm restarts, pre-warming scripts, single-flight and SWR in code, circuit breakers and bulkheads around DB calls, gradual traffic ramp-up, and capacity tests for the cold-cache scenario.

## [51. CDN — Content Delivery Network](../02-Databases-Caching/51-CDN.md)

**Q1. What is a CDN and how does it work?**

**A.** A geographically distributed network of edge caches. DNS (GeoDNS) or anycast routes each user to a nearby edge, which serves cached content directly. On a miss, it fetches from the origin, often via a shield tier, and caches the response according to Cache-Control. This reduces latency (shorter distance, TLS terminated nearby), offloads origin bandwidth and CPU, absorbs traffic spikes, and adds DDoS and WAF protection.

**Q2. What content should and shouldn't be cached on a CDN?**

**A.** Cache static assets (with hashed filenames and long immutable TTLs), images, video segments, downloads, public HTML/SSG pages, and public, non-personalized API GETs with short TTLs. Don't publicly cache authenticated or personalized responses, sensitive data, or responses varying by cookies. Mark them `private, no-store`, or use edge logic that segments carefully. Misconfigurations here cause data leaks.

**Q3. How do you invalidate content on a CDN?**

**A.** The best way is to avoid invalidation by using versioned or hashed URLs: a new deploy references new filenames, and old ones expire naturally. For content at fixed URLs, purge by path or wildcard, or by tag or surrogate key (Fastly, Cloudflare), triggered from the CMS or backend on change. Use short `s-maxage` with `stale-while-revalidate` for semi-dynamic content. Keep HTML entry points (index.html) short-lived so they pick up new asset versions.

**Q4. How does a CDN improve performance for dynamic, uncacheable APIs?**

**A.** Even without caching, the edge terminates TCP and TLS close to the user, which saves round trips, and keeps persistent, optimized connections to the origin over the provider's backbone. It supports HTTP/2 and HTTP/3 and compression, and can route to the nearest healthy origin region. Edge functions can also handle auth checks, redirects or simple logic without reaching the origin, and WAF and rate limits protect the origin.

**Q5. How would you serve paid video content securely via a CDN?**

**A.** Keep the origin private (S3 with Origin Access Control). Serve HLS/DASH through the CDN using signed URLs or signed cookies with short expiry, scoped to the user's entitled content and optionally IP- or geo-restricted. For stronger protection, encrypt segments (AES-128 HLS keys served from an authenticated key server, or DRM like Widevine/FairPlay). Monitor for link sharing, and rotate signing keys.

## [51a. Object Storage (AWS S3) ⭐](../02-Databases-Caching/51a-Object-Storage-S3.md)

**Q1. What is object storage and how is it different from block and file storage?**

**A.** Object storage keeps data as immutable objects (bytes + metadata + key) in a flat namespace, accessed via HTTP APIs. It scales without limit, is cheap and very durable, but has higher latency and no in-place edits. Block storage (EBS) provides raw disks attached to one machine, with the lowest latency, used for databases and OS disks. File storage (EFS/NFS) provides a shared hierarchical filesystem for multiple machines. Use object storage for media, backups, logs and data lakes.

**Q2. How do you design file uploads from a mobile app at scale?**

**A.** The client asks the API for a presigned URL (the API authenticates the user, validates type and size, and generates a random key scoped to that user). The client uploads directly to S3, using multipart with per-part presigned URLs for large files, which allows resume and parallel parts. On completion the client notifies the API, or an S3 event triggers processing (virus scan, MIME validation, thumbnails or transcoding) via a queue. Store only the key and metadata in the DB, and serve files through a CDN (signed URLs if private). Lifecycle rules clean up abandoned uploads.

**Q3. How durable is S3 and how is that achieved?**

**A.** S3 Standard is designed for 99.999999999% (11 nines) durability. Objects are stored redundantly across multiple devices in at least three Availability Zones, with checksums and automatic repair of lost copies. Durability is different from availability (99.99%) and doesn't protect against your own deletes or overwrites. Use versioning, Object Lock, replication and backups for that.

**Q4. How would you reduce S3 storage costs for a large media app?**

**A.** Use lifecycle policies to move older objects to cheaper classes (Standard-IA, Glacier) or Intelligent-Tiering for unknown access patterns. Delete temporary and abandoned uploads, incomplete multipart uploads, and old versions after N days. Compress and transcode media to efficient formats (WebP/AVIF, H.265/AV1). Deduplicate by content hash. Serve via CDN to reduce request and egress costs, and use VPC endpoints so internal traffic doesn't go through the NAT gateway. Review S3 Storage Lens.

**Q5. How do you serve private user files (like invoices or paid videos) securely?**

**A.** Keep the bucket private with Block Public Access. When an authorized user requests a file, the API checks permissions and returns a short-lived presigned GET URL, or a CloudFront signed URL or cookie for CDN delivery. Use non-guessable keys, encrypt at rest (SSE-KMS for sensitive data), log access, and keep expiry times short. For video, use HLS with signed URLs and optional segment encryption or DRM.

## [52. Consistent Hashing](../02-Databases-Caching/52-Consistent-Hashing.md)

**Q1. What problem does consistent hashing solve?**

**A.** Distributing keys across a changing set of nodes with minimal remapping. With `hash % N`, changing N remaps almost all keys, which causes mass cache misses or data migration. Consistent hashing places nodes and keys on a ring and assigns each key to the next node clockwise, so adding or removing a node moves only the keys in that node's arc, about K/N keys. That's essential for elastic caches and distributed databases.

**Q2. Why are virtual nodes needed?**

**A.** With few physical nodes on the ring, their random positions create uneven arcs, so some nodes own much more data and traffic. Mapping each physical node to many virtual points (100–200+) evens out the distribution statistically, spreads a failed node's load across many nodes instead of one neighbour, and allows weighting (more vnodes for bigger servers).

**Q3. How does consistent hashing support replication?**

**A.** A key is stored on its owner node plus the next R−1 distinct physical nodes clockwise (skipping vnodes of the same physical node, and ideally ones in the same rack or AZ). Dynamo, Cassandra and Riak use this "preference list". Reads and writes use quorums (R + W > N) across these replicas. When a node fails, its neighbours already have copies.

**Q4. How does Redis Cluster distribute keys? Is it consistent hashing?**

**A.** Redis Cluster uses 16,384 fixed hash slots: slot = CRC16(key) mod 16384. Each master node owns a subset of slots, and adding a node migrates some slots to it. It achieves the same goal as consistent hashing (minimal key movement, even distribution) with explicit slot assignment instead of a ring. Hash tags (`{user:42}`) force related keys into the same slot so multi-key operations work.

**Q5. Design a distributed cache that can scale from 10 to 100 nodes without huge cache misses.**

**A.** Client-side (or proxy) routing with consistent hashing and virtual nodes, so adding nodes moves only ~1/N of keys at a time, and scale gradually. Optionally replicate hot keys to two nodes. Keep membership in a coordination service (etcd/ZooKeeper) or use a proxy (Twemproxy, mcrouter), and refresh client rings. Add request coalescing and TTL jitter to absorb the misses that do occur, and warm new nodes before taking traffic. Alternatively use Redis Cluster's slot migration.

## [53. Bloom Filters](../02-Databases-Caching/53-Bloom-Filters.md)

**Q1. What is a Bloom filter and what guarantees does it give?**

**A.** A probabilistic set-membership structure made of a bit array and k hash functions. Adding an item sets k bits. Querying checks those k bits: if any is 0, the item is definitely not in the set (no false negatives). If all are 1, it's probably in the set, and false positives are possible because other items may have set those bits. It's extremely memory-efficient (~10 bits per item for 1% FP).

**Q2. Why can't you delete from a standard Bloom filter?**

**A.** Bits are shared between items. Clearing an item's bits could clear bits that other items rely on, which would create false negatives and break the main guarantee. Counting Bloom filters (small counters instead of bits, decremented on delete) or Cuckoo filters (store fingerprints and support deletion) solve this at some extra cost.

**Q3. How do LSM-tree databases like Cassandra use Bloom filters?**

**A.** Data is spread across many immutable SSTable files on disk. To read a key, the DB would otherwise check many files. Each SSTable has an in-memory Bloom filter of its keys. The read path checks the filters first and only reads files that might contain the key, skipping most disk I/O, especially for keys that don't exist. The FP rate is tunable per table (memory vs extra reads).

**Q4. How would you use a Bloom filter to protect against cache penetration?**

**A.** Cache penetration is when requests for non-existent keys (often malicious random IDs) always miss the cache and hit the DB. Maintain a Bloom filter of all valid IDs (loaded at startup, updated on insert). Before querying cache or DB, check the filter. If it says "definitely not", return 404 immediately. Combine it with negative caching of misses and rate limiting.

**Q5. How do you size a Bloom filter?**

**A.** Decide the expected item count n and the acceptable false-positive rate p. Bits m = −n·ln(p)/(ln 2)², and hash functions k = (m/n)·ln 2. For example, 10M items at 1% FP needs about 96 million bits (≈12 MB) with k ≈ 7. If the actual count grows beyond n, the FP rate rises, so rebuild larger or use a scalable Bloom filter.

## [53a. Search Engines (Elasticsearch / OpenSearch) ⭐](../02-Databases-Caching/53a-Search-Engines-Elasticsearch.md)

**Q1. What is an inverted index and why is it fast for search?**

**A.** A mapping from each term to the list of documents (and positions) containing it, built after text analysis (tokenizing, lowercasing, stemming). A query only reads the postings lists of its terms and combines them, so cost depends on the number of query terms and matches, not on scanning every document. Relevance scores (BM25) are computed from term statistics stored in the index.

**Q2. Why not just use SQL LIKE for search?**

**A.** `LIKE '%term%'` can't use normal B-tree indexes and scans the table. It has no relevance ranking, typo tolerance, synonyms, stemming, phrase or proximity matching, language analysis or efficient facet counts. Postgres full-text search and trigram indexes help at moderate scale. Dedicated engines handle large scale, complex ranking, autocomplete, geo and aggregations much better.

**Q3. How do you keep Elasticsearch in sync with your primary database?**

**A.** Treat the DB as the source of truth and ES as a derived index. Avoid dual writes from the API. Use the transactional outbox or CDC (Debezium reading the Postgres WAL) to publish changes to Kafka, and have an indexer service build denormalized documents and upsert them by ID (idempotent, retryable, ordered per entity). For mapping changes or recovery, build a new index, backfill, then switch the alias atomically. Monitor lag and run periodic reconciliation.

**Q4. How does Elasticsearch scale and stay available?**

**A.** An index is split into primary shards (fixed at creation, routed by document ID hash) distributed across nodes, each with replica shards on other nodes. Writes go to the primary and are replicated. Searches scatter to one copy of each shard and gather the top results. More nodes and replicas give more read throughput and fault tolerance. Use enough shards for growth, but not too many small ones (overhead), index lifecycle management for time-based indices (logs), and dedicated master nodes for cluster stability.

**Q5. How would you design search for a food delivery app?**

**A.** Index restaurants and dishes as denormalized documents (name, dishes, cuisines, geo_point, rating, open hours, price, delivery zones) using analyzers with synonyms (Hinglish), edge n-grams for autocomplete, and fuzziness for typos. Queries filter by serviceability (geo or zone, is_open), match text, and rank with function_score combining BM25, rating, distance, popularity and personalization, with facets for cuisines. Feed updates via CDC from Postgres, cache popular queries briefly, debounce on the client, and log clicks to improve ranking (learning-to-rank).

## [53b. OLTP vs OLAP — Data Warehouse, Data Lake, ETL/ELT, Batch vs Streaming](../02-Databases-Caching/53b-OLTP-OLAP-DataWarehouse-ETL.md)

**Q1. Why can't I just run analytics on my production database?**

**A.** Analytics queries (heavy JOINs, full-table scans, GROUP BY over millions of rows) lock rows and consume CPU/IO, which directly increases latency for your app's write operations. Separate OLAP systems (Redshift, BigQuery) are designed for this workload and don't affect your production DB.

**Q2. What is the difference between a Data Warehouse and a Data Lake?**

**A.** A data warehouse stores structured, cleaned, schema-on-write data optimised for BI and SQL analytics. A data lake stores raw, unprocessed data (any format) at low cost on object storage like S3. Data lakes are good for ML and exploration; warehouses are better for dashboards and reporting. Modern systems often use a "lakehouse" combining both.

**Q3. ETL vs ELT — which is better?**

**A.** ELT is generally preferred with modern cloud warehouses (BigQuery, Redshift, Snowflake) because their compute is cheap and powerful. Load raw data first, transform it with SQL (dbt) inside the warehouse. ETL makes sense when you need to clean or mask sensitive data before it touches the warehouse, or when the warehouse compute is expensive.

**Q4. When would you use streaming over batch?**

**A.** Use streaming when latency matters — fraud detection (must decide in <100ms), IoT alerts, live dashboards, real-time recommendations. Use batch when you need to process large volumes cheaply and results can wait hours — nightly reports, ML model retraining, monthly billing.

**Q5. What is dbt?**

**A.** dbt (data build tool) is an ELT transformation framework. You write SQL models; dbt runs them in order inside your warehouse, manages dependencies, tests data quality, and generates documentation. It's the most popular tool for the "T" step in ELT.
