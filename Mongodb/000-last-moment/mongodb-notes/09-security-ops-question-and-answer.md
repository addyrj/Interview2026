# Security Ops Q&A

## Important scenario Q&A

**Q. A restored test system contains production identities and exposed endpoints. What should it do before serving traffic?**

**A.** Isolate the restore, restrict access and sanitize data according to policy. Verify authorized identities and a recovery smoke test before using it.

## [105. MongoDB Authentication + RBAC](../../mongodb-notes/09-security-ops/105-mongodb-authentication-and-rbac.md)

**Q. Tricky interview question**

**Q:** You enabled `--auth` and created a user in database `shop` with role `readWrite` on `shop`. The app connects and gets "Authentication failed". The password is right. Why?

**A.** The user's identity is the pair **(username, authentication database)**. The user was created in `shop`, but the connection string has no `authSource` (it defaults to the database in the URI path, or `admin` if no database is given) or points to `admin`, so the server looks for `appsvc@admin`, which does not exist. Fix: add `?authSource=shop`. A second subtlety: a user created in `shop` can be granted roles on OTHER databases (`{ role: "read", db: "reports" }`), but still must authenticate against `shop`. Also check that special characters in the password are URL-encoded.

**Q1. Is MongoDB secure by default?**

**A.** A self-hosted install is not: access control is disabled and (before 3.6) it bound to all interfaces. You must enable authorization, restrict `bindIp`, and enable TLS. Atlas enables authentication and TLS by default and requires an IP access list.

**Q2. What is SCRAM and which versions are used?**

**A.** Salted Challenge Response Authentication Mechanism: the client proves it knows the password without sending it. MongoDB supports SCRAM-SHA-1 and SCRAM-SHA-256 (default for new users since 4.0; SHA-256 is stronger).

**Q3. Built-in roles you should know?**

**A.** `read`, `readWrite` (per DB); `dbAdmin`, `userAdmin`, `dbOwner`; `readAnyDatabase`, `readWriteAnyDatabase`, `userAdminAnyDatabase` (admin DB); `clusterMonitor`, `clusterAdmin`; `backup`, `restore`; `root` (superuser).

**Q4. What is the localhost exception?**

**A.** When access control is on but no users exist, connections from localhost may create the first user (only). Once any user exists, the exception closes. This lets you bootstrap securely.

**Q5. How do you grant "can only read one collection"?**

**A.** Create a custom role with a privilege on `{ db, collection }` and actions `["find"]`, then assign it to the user (`createRole` + `createUser`). Built-in roles are database-wide, so custom roles are how you narrow further.

## [106. MongoDB Security Checklist (TLS, encryption, network)](../../mongodb-notes/09-security-ops/106-mongodb-security-checklist.md)

**Q. Tricky interview question**

**Q:** You enabled `security.authorization: enabled` on a server that already has data but no users. What happens, and how do you create the first user?

**A.** Thanks to the **localhost exception**, a client connecting from the **same machine** (localhost) can create the *first* user in the `admin` database even though auth is enabled and nobody is logged in. Once that first user exists, the exception closes. Remote clients get "requires authentication" immediately. So the safe flow is: start with auth enabled, connect locally, create a `userAdminAnyDatabase` user, then reconnect with credentials and create app users. Existing data is untouched; it just becomes protected.

**Q1. What are the three A's of MongoDB security?**

**A.** Authentication (who are you: SCRAM-SHA-256, x.509, LDAP, Kerberos), Authorization (what may you do: RBAC roles), Auditing (record what happened). Network/TLS and encryption complete the picture.

**Q2. TLS vs encryption at rest — what does each protect?**

**A.** TLS protects data **in transit** between client/server or between members. Encryption at rest protects **stored files/backups** from disk theft. CSFLE protects fields even from the DB server and admins (data **in use**).

**Q3. What is the principle of least privilege here?**

**A.** Each user gets only the roles/DBs it needs: `read` for reporting, `readWrite` on one DB for the service, custom roles for finer actions (e.g., only `find` and `insert` on one collection).

**Q4. Why is `$where` / server-side JavaScript a risk?**

**A.** It executes attacker-influenced JS inside the server (injection, DoS with infinite loops). Disable with `javascriptEnabled: false` unless needed, and prefer `$expr`.

**Q5. How do replica set members authenticate each other?**

**A.** Via a shared `keyFile` (simple) or x.509 certificates (stronger). Both also enable internal RBAC when `authorization` is on.

## [107. NoSQL Injection + Prevention](../../mongodb-notes/09-security-ops/107-nosql-injection-and-prevention.md)

**Q. Tricky interview question**

**Q:** Your login uses `findOne({ email, password })` with Mongoose models and the `password` field is typed `String` in the schema. Is it still injectable?

**A.** Partly protected, not fully. Mongoose **casts** values to the schema type, so `{ $ne: null }` for a `String` path is rejected as a cast error in many cases, but **query operators are allowed on typed paths** (`password: { $ne: null }` is a legitimate filter and is NOT cast away). Without `sanitizeFilter: true`, an attacker can still send `{ "$ne": "x" }`. Hence you need explicit validation (Zod), `sanitizeFilter`, and the better design of not querying by password at all. The native driver has no casting, so it is fully injectable.

**Q1. How is NoSQL injection different from SQL injection?**

**A.** SQL injection injects text that changes the query string; NoSQL injection injects **structure** (objects/operators like `$ne`, `$gt`, `$regex`, `$where`) via JSON or parsed query strings. Parameterisation does not exist in the same way, so type validation is the key defence.

**Q2. What does `mongoose.set('sanitizeFilter', true)` do?**

**A.** It wraps any object value containing `$` operators in `$eq` so `{ pass: { $ne: null } }` becomes "pass equals the literal object" and matches nothing. Opt in to specific operators with `mongoose.trusted({ $gt: 5 })`.

**Q3. Can `$regex` be abused?**

**A.** Yes: blind data extraction (`^a`, `^ab`…), and catastrophic regex backtracking (ReDoS). Escape user input and anchor patterns; use indexes with prefix regex.

**Q4. Why disable server-side JavaScript?**

**A.** `$where`, `$function`, `$accumulator` and `mapReduce` run JS in the server: injection and CPU DoS risk. `security.javascriptEnabled: false`.

**Q5. List the defence layers.**

**A.** Input validation/types, ORM sanitize, no raw body to queries, hashed passwords, JS disabled, least-privilege DB user, rate limiting, logging.

## [108. Backup and Restore (mongodump, mongorestore, snapshots)](../../mongodb-notes/09-security-ops/108-backup-and-restore.md)

**Q. Tricky interview question**

**Q:** Is a `mongodump` of a busy replica set a consistent snapshot of the database?

**A.** No. Without `--oplog`, mongodump reads collections one after another while writes continue, so the result is **not point-in-time consistent** across collections (an order may exist but its payment, written later, is missing). Adding `--oplog` records the oplog entries made during the dump and `mongorestore --oplogReplay` applies them to reach one consistent moment. `--oplog` is allowed only for whole-instance dumps (no `--db/--collection`). For sharded clusters mongodump is unsuitable for consistency; use Atlas/Ops Manager coordinated snapshots.

**Q1. mongodump vs filesystem snapshot — when each?**

**A.** mongodump is portable, selective (db/collection/query) and simple but slow to restore for big data (re-inserts + reindex). Snapshots are fast and exact for large data but copy the whole volume and need coordination (journal/fsyncLock).

**Q2. What does a dump contain?**

**A.** `.bson` data files and `.metadata.json` with index definitions/options. Users/roles are dumped only with `--db admin` or full dumps (`--dumpDbUsersAndRoles`).

**Q3. What is point-in-time recovery?**

**A.** Restoring to an exact moment using a snapshot plus oplog replay up to that timestamp (Atlas continuous backup). It undoes accidental deletes with low RPO.

**Q4. RPO and RTO?**

**A.** RPO = maximum tolerable data loss (time between backups); RTO = maximum tolerable downtime to restore. Choose method to meet them.

**Q5. How to restore only one collection?**

**A.** `mongorestore --nsInclude 'db.coll' dump/` (optionally `--nsFrom/--nsTo` to rename).

## [109. mongoexport, mongoimport and Data Migration](../../mongodb-notes/09-security-ops/109-mongoexport-mongoimport-and-data-migration.md)

**Q. Tricky interview question**

**Q:** You `mongoexport` a collection containing `{ price: NumberDecimal("10.10"), at: ISODate(...) }` as relaxed JSON and `mongoimport` it back. Are the types identical?

**A.** mongoexport (4.x+) writes **Extended JSON v2 relaxed** by default: Dates become `{"$date":"..."}`, Decimal128 becomes `{"$numberDecimal":"10.10"}`, and `mongoimport` understands them, so Date/Decimal128/ObjectId survive. But relaxed mode writes plain **Int32/Int64/Double as ordinary numbers**, so `NumberLong(5)` may come back as an Int32 or Double depending on the value — numeric width is not guaranteed. Verified: default output was `"l":5,"i":5,"d":5.5`; adding `--jsonFormat=canonical` gives `{"$numberLong":"5"}`, `{"$numberInt":"5"}`, `{"$numberDouble":"5.5"}` and keeps widths. For full fidelity (and indexes) use `mongodump` (BSON). CSV loses everything (all text).

**Q1. mongoexport vs mongodump?**

**A.** Export gives readable JSON/CSV, no indexes, possible type drift; dump gives binary BSON with exact types and index metadata, faster for restore. Dump for backup/migration between MongoDB instances; export for sharing with humans/other tools.

**Q2. How do you import a large CSV efficiently?**

**A.** `mongoimport --numInsertionWorkers N`, drop indexes first and rebuild after, use `--mode=insert` with unique `_id`, or stream-parse in Node and `insertMany` in 1000-document unordered batches.

**Q3. How do you migrate with near-zero downtime?**

**A.** Initial bulk copy, then apply deltas via change streams (or `updatedAt` polling), verify counts/checksums, switch writes (cutover), keep old DB read-only for rollback. Atlas Live Migrate automates this.

**Q4. What does `--mode=merge` do?**

**A.** Upserts and merges imported fields into the existing document (keeping other fields), unlike `upsert` which replaces the whole document.

**Q5. Can mongoexport export nested arrays to CSV?**

**A.** Not usefully; CSV needs flat fields, so use dot notation for sub-document fields (`address.city`) and pre-flatten arrays with an aggregation (`$unwind`/`$project`) or use JSON.

## [110. Monitoring MongoDB (mongostat, Atlas metrics)](../../mongodb-notes/09-security-ops/110-monitoring-mongodb.md)

**Q. Tricky interview question**

**Q:** `mongostat` shows `*0` under insert while the primary is idle but secondaries are applying writes. What does the asterisk mean, and why is it important?

**A.** An asterisk (`*`) before a number means that operation was **applied via replication** (executed from the oplog), not issued directly by a client. On a secondary you will see `*N` for inserts/updates, even though no client wrote there. It helps distinguish client load from replication apply load, and a secondary whose `*` counts lag far behind the primary's counts is falling behind (check `rs.printSecondaryReplicationInfo()`).

**Q1. Which `mongostat` columns would you look at first?**

**A.** `qrw`/`arw` (queued/active readers-writers: queueing means contention), `dirty`/`used` (WiredTiger cache pressure), `conn`, `res` memory, and the op counters for traffic shape.

**Q2. How do you find slow queries?**

**A.** Profiler level 1 with `slowms`, the slow-query lines in the log, Atlas Performance Advisor/Query Profiler; then `explain('executionStats')` to compare `totalDocsExamined` vs `nReturned` and look for COLLSCAN.

**Q3. What is replication lag and how do you measure it?**

**A.** Time a secondary's last applied oplog entry is behind the primary. `rs.printSecondaryReplicationInfo()` or `rs.status()` (`optimeDate` differences). Causes: slow disk, heavy writes, network, long-running ops.

**Q4. What is the WiredTiger cache and why watch it?**

**A.** Internal cache (default 50% of (RAM-1GB)). If dirty bytes approach the limit, writes stall and eviction threads burn CPU; working set not fitting RAM leads to disk reads and latency spikes.

**Q5. Which Atlas metrics matter most?**

**A.** Operation execution time, connections, replication lag, normalized CPU/memory, disk IOPS and free space, cache usage, and Query Targeting (scanned/returned ratio).

## [111. Connection Pooling and Limits](../../mongodb-notes/09-security-ops/111-connection-pooling-and-limits.md)

**Q. Tricky interview question**

**Q:** `maxPoolSize` is 10 and 50 requests arrive at once, each running a 100 ms query. Does the app fail? What changes if each request starts a transaction and awaits an external API for 2 s before committing?

**A.** No failure in the first case: 10 run in parallel, 40 wait in the queue, and all finish in roughly 5 rounds x 100 ms = ~500 ms (assuming `waitQueueTimeoutMS` is unset or larger than ~400 ms). In the second case a transaction/session **pins its connection** for the entire 2 s, so 10 transactions block the pool; the remaining 40 wait ~2 s per round (~8 s total) and any with `waitQueueTimeoutMS` shorter than that fail with `MongoWaitQueueTimeoutError`. Lesson: never hold a transaction (or an open cursor) across slow external I/O.

**Q1. What is the default `maxPoolSize`?**

**A.** 100 (driver default for most official drivers). `minPoolSize` default 0.

**Q2. Why does each MongoClient also have extra connections?**

**A.** Monitoring connections (heartbeats, RTT) per server, separate from the operation pool, so server discovery isn't starved by busy operation sockets.

**Q3. How to handle MongoDB in AWS Lambda?**

**A.** Create the client outside the handler (global scope) so warm invocations reuse it, small `maxPoolSize` (1-5), use Atlas serverless/RDS-proxy-like limits awareness, and set `maxIdleTimeMS`.

**Q4. What error appears on pool exhaustion vs server limit?**

**A.** Pool: `MongoWaitQueueTimeoutError` (client-side). Server limit: connection refused / `too many open connections` (server `connections.available` 0).

**Q5. How do you size the pool?**

**A.** Estimate concurrent in-flight operations (throughput x latency by Little's law: 1000 ops/s x 0.02 s = 20), add headroom, and ensure instances x pool < server limit.

## [112. MongoDB with Docker and Docker Compose](../../mongodb-notes/09-security-ops/112-mongodb-with-docker-and-compose.md)

**Q. Tricky interview question**

**Q:** Your Compose `api` service connects to `mongodb://mongo:27017/shop?replicaSet=rs0` but you get `ReplicaSetNoPrimary` / hostname `localhost:27017` errors from outside Docker (your laptop), while it works inside the network. Why?

**A.** A replica set advertises the **member hostnames stored in its config** (`host: 'mongo:27017'`). Inside the Compose network `mongo` resolves, so it works. From the host machine, the driver discovers the set via the seed but then tries to connect to `mongo:27017`, which doesn't resolve on the laptop, so it never finds a primary. Fixes: add `127.0.0.1 mongo` to `/etc/hosts`, use `directConnection=true` for a single node, or configure the member host as `localhost:27017` for dev only.

**Q1. What is the difference between a bind mount and a named volume for `/data/db`?**

**A.** Named volumes are managed by Docker (portable, correct permissions, faster on macOS/Windows). Bind mounts map a host folder (convenient for init scripts/config) but can have permission and performance issues for the data directory.

**Q2. How do you create application users automatically?**

**A.** Put a `.js` script in `/docker-entrypoint-initdb.d` that runs `db.createUser({...})`; it executes once, on a fresh data dir, as the root user.

**Q3. How to run a replica set in Docker?**

**A.** `--replSet rs0`, then `rs.initiate()` with a member host reachable by clients (service name), optionally a keyFile when auth is enabled. Needed for transactions and change streams.

**Q4. Why is `depends_on` alone not enough?**

**A.** It only waits for the container to start, not for `mongod` to accept connections. Use `healthcheck` + `condition: service_healthy` and driver retry/`serverSelectionTimeoutMS`.

**Q5. Should production databases run in Docker?**

**A.** Possible (with volumes, resource limits, pinned versions, backups, monitoring), but many teams prefer managed Atlas or Kubernetes operators; Docker is ideal for dev and CI.

## [113. MongoDB in CI/CD (testing with mongodb-memory-server)](../../mongodb-notes/09-security-ops/113-mongodb-in-ci-cd-testing-with-mongodb-memory-server.md)

**Q. Tricky interview question**

"Your tests pass locally with `mongodb-memory-server`, but in CI the test job fails with a timeout in `beforeAll`. Production is MongoDB Atlas 7. What are the likely causes?"

**A.** (1) The first run downloads the `mongod` binary (100+ MB) inside the hook, exceeding the test framework's default timeout (Jest: 5 s); fix by caching the binary, pre-downloading in a `postinstall` step, and raising the hook timeout. (2) The CI image lacks libraries the downloaded binary needs (e.g. `libcurl`/OpenSSL on minimal Alpine/Debian images) or has no outbound internet; fix by using a supported base image, `MONGOMS_SYSTEM_BINARY`, or a service container. (3) Version drift: default `mongodb-memory-server` version may differ from Atlas 7, so pin `MONGOMS_VERSION=7.0.x`. We reproduced cause (1) on our machine: the hook exceeded 5 s until a 60 s timeout was set. An in-memory `mongod` is real MongoDB, not Atlas, so Atlas-only features (Atlas Search, Vector Search) cannot be tested this way.

**Q1. Why not just mock the MongoDB driver in unit tests?**

**A.** Mocks verify only that your code calls certain methods, not that queries are correct. They cannot catch wrong operators, missing indexes, unique-constraint behaviour or schema validation. Use mocks for pure business logic, and a real (in-memory/containerized) MongoDB for repository and API tests.

**Q2. `mongodb-memory-server` vs Docker service container vs Testcontainers?**

**A.** `mongodb-memory-server` needs only npm, starts in ~1-2 s and gives per-test-file isolation, but downloads a binary and is Node-only. A CI service container is language-agnostic and matches production images exactly, but is one shared instance per job (use separate database names). Testcontainers starts a Docker container per test suite from code (any language), isolated but needs Docker available and is slower to start.

**Q3. How do you test transactions or change streams?**

**A.** Use `MongoMemoryReplSet` (a one-node replica set) or a container started with `--replSet`. A standalone `mongod` rejects transactions and change streams.

**Q4. How do you keep tests fast as the suite grows?**

**A.** One server per test file (or per worker, via a global setup), clear collections instead of dropping the database, avoid recreating indexes (build once in setup), run files in parallel since each has its own port, and keep the binary cached.

**Q5. What should CI never do with MongoDB?**

**A.** Never connect tests to production or a shared staging database, never put real credentials in test configs or logs, and never leave the test database around: use unique throw-away database names and tear them down. For security tests also run with auth enabled to mimic production.

## [114. GDPR, Data Retention and TTL Strategy](../../mongodb-notes/09-security-ops/114-gdpr-data-retention-and-ttl-strategy.md)

**Q. Tricky interview question**

```javascript
db.t.createIndex({ createdAt: 1 }, { expireAfterSeconds: 60 });
db.t.insertOne({ createdAt: "2020-01-01" });   // note: a STRING
// Will this doc be deleted after a minute?
```

**A.** No.** The TTL monitor only considers fields of BSON `Date` type. A string never expires, and nothing warns you. Always store `new Date(...)`. Related trap: setting `expireAfterSeconds: 0` with a field that has a *future* date means "delete at that date", while with a *past/now* date it is deleted on the next 60-second pass.

**Q1. How does a TTL index work and how often does it delete?**

**A.** A background TTL monitor thread runs every 60 seconds, scans the TTL index for entries older than `now - expireAfterSeconds` and deletes those documents. Deletion is approximate; on a busy server it may lag. Secondaries don't run it themselves; the deletes replicate from the primary.

**Q2. Relative vs absolute TTL — which to choose?**

**A.** Relative (`expireAfterSeconds: N` on `createdAt`) gives every document the same lifetime. Absolute (`expireAfterSeconds: 0` on `expireAt`) lets each document choose (OTP 5 min, trial token 7 days) and lets you *extend* life by updating `expireAt`. Use absolute when lifetimes vary or must be extended.

**Q3. How do you implement the GDPR "right to be forgotten" in MongoDB?**

**A.** Identify every collection holding the user's PII, then either hard-delete or anonymize (keep the row for legal/accounting but null the identity fields), remove denormalized copies, purge caches/search indexes, log the erasure (without PII), and make sure backups age out. Also expose a data export (right of access) endpoint.

**Q4. Can you change a TTL value after creating the index?**

**A.** Yes: `db.runCommand({ collMod: "c", index: { keyPattern: { f: 1 }, expireAfterSeconds: N } })`. No rebuild. (Converting a regular index into a TTL one is version dependent; if collMod refuses, drop and recreate it.)

**Q5. Why prefer anonymization over deletion sometimes?**

**A.** Foreign keys, financial records, fraud analysis and aggregate statistics need the rows. Anonymization removes the personal link (name/email/phone) while preserving totals and referential integrity. Note: truly anonymous data falls outside GDPR; merely pseudonymized data (still re-identifiable) does not.
