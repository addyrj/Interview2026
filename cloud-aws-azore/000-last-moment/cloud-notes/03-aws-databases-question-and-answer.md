# Aws Databases Q&A

## Important scenario Q&A

**Q. A managed database failover recovers but APIs still error. What did resilience miss?**

**A.** Inspect stale pooled connections, DNS behavior and retries. Reconnect safely, resolve ambiguous writes and measure recovery during a staged failover.

## [60. RDS — Complete Guide](../../cloud-notes/03-aws-databases/060-rds-complete-guide.md)

**Q1. [Easy] What does RDS manage that EC2-hosted DB does not?**

**A.** Provisioning, OS and engine patching, backups, monitoring and automated failover.

**Q2. [Medium] Multi-AZ vs read replica?**

**A.** Multi-AZ uses a synchronous standby for failover (not readable in the classic single-standby setup); read replicas are asynchronous and serve reads.

**Q3. [Hard] App connections spike and RDS runs out of connections; fix?**

**A.** Use RDS Proxy or PgBouncer, pool in the app, right-size `max_connections`, and cap Lambda/ECS concurrency.

## [61. RDS ENGINE OPTIONS](../../cloud-notes/03-aws-databases/061-rds-engine-options.md)

**Q1. [Easy] Which engines does RDS support?**

**A.** MySQL, PostgreSQL, MariaDB, Oracle, SQL Server, Db2, plus Aurora (MySQL/PostgreSQL compatible).

**Q2. [Medium] RDS or self-managed Postgres on EC2?**

**A.** RDS for managed backups, Multi-AZ, patching. EC2 only if you need superuser/OS access or unsupported extensions.

**Q3. [Hard] What do you lose with RDS compared to a VPS install?**

**A.** No OS/SSH access, no superuser (rds_superuser instead), only allow-listed extensions, and parameters changed via parameter groups.

## [62. RDS MULTI-AZ](../../cloud-notes/03-aws-databases/062-rds-multi-az.md)

**Q1. [Easy] What does Multi-AZ protect against?**

**A.** Instance or AZ failure; it fails over automatically to the standby.

**Q2. [Medium] Multi-AZ vs read replica?**

**A.** Multi-AZ = synchronous, HA, standby not readable. Read replica = asynchronous, scales reads, can be promoted manually.

**Q3. [Hard] Your app errors for a minute during failover. How do you reduce impact?**

**A.** Connection pool with retries and short timeouts, use endpoint DNS, consider Multi-AZ DB cluster or RDS Proxy to preserve connections.

## [63. RDS READ REPLICAS](../../cloud-notes/03-aws-databases/063-rds-read-replicas.md)

**Q1. [Easy] What is a read replica for?**

**A.** Offloading read queries from the primary.

**Q2. [Medium] Why might a user not see data they just saved?**

**A.** Async replication lag; the read hit a replica that is behind.

**Q3. [Hard] Design read scaling for an analytics-heavy API.**

**A.** Replicas per workload, route reports to a dedicated replica, monitor ReplicaLag, cache hot queries in Redis, and use a cross-region replica for DR.

## [64. RDS BACKUP + SNAPSHOTS](../../cloud-notes/03-aws-databases/064-rds-backup-snapshots.md)

**Q1. [Easy] Automated backup vs manual snapshot?**

**A.** Automated is scheduled with PITR and expires; manual persists until deleted.

**Q2. [Medium] A dev dropped a table 10 minutes ago. What do you do?**

**A.** PITR to a time just before, into a new instance, then copy the table back.

**Q3. [Hard] Design DR for RDS with RPO of minutes in another Region.**

**A.** Cross-region read replica or cross-region automated backup replication, plus a runbook to promote/restore and flip DNS; test regularly.

## [65. RDS PARAMETER GROUPS](../../cloud-notes/03-aws-databases/065-rds-parameter-groups.md)

**Q1. [Easy] What is a parameter group?**

**A.** A reusable collection of DB engine settings applied to RDS instances.

**Q2. [Medium] Dynamic vs static parameters?**

**A.** Dynamic apply without reboot; static need a reboot to take effect.

**Q3. [Hard] Upgrading Postgres 15 to 16, what happens to parameters?**

**A.** Parameter group family is version-specific, so create a new group for the new family, port settings, attach it during the upgrade.

## [66. RDS SECURITY GROUPS](../../cloud-notes/03-aws-databases/066-rds-security-groups.md)

**Q1. [Easy] Are security groups stateful?**

**A.** Yes, return traffic is allowed automatically.

**Q2. [Medium] Why reference an SG instead of an IP?**

**A.** Instances scale and change IPs; SG membership follows them.

**Q3. [Hard] How does your laptop reach a private RDS safely?**

**A.** SSM Session Manager port forwarding via a bastion, or VPN; never open the DB to the internet.

## [67. AURORA - WHAT + WHY](../../cloud-notes/03-aws-databases/067-aurora-what-why.md)

**Q1. [Easy] What is Aurora?**

**A.** AWS-built MySQL/PostgreSQL-compatible database with distributed shared storage.

**Q2. [Medium] Why is Aurora failover faster?**

**A.** Replicas share the same storage volume, so no data copy is needed; a reader is promoted.

**Q3. [Hard] When would you not use Aurora?**

**A.** Small/cheap workloads where a t4g RDS is enough, strict portability or non-supported extensions, or need for a different engine.

## [68. AURORA VS RDS](../../cloud-notes/03-aws-databases/068-aurora-vs-rds.md)

**Q1. [Easy] One benefit of Aurora over RDS?**

**A.** Faster failover and auto-scaling storage with up to 15 low-lag readers.

**Q2. [Medium] Is Aurora always better?**

**A.** No, it costs more and is less portable; RDS fits small or portability-sensitive workloads.

**Q3. [Hard] Migrate a live RDS Postgres to Aurora with minimal downtime?**

**A.** Create an Aurora read replica cluster from the RDS instance, wait for lag near zero, stop writes, promote, switch the app endpoint.

## [69. AURORA SERVERLESS](../../cloud-notes/03-aws-databases/069-aurora-serverless.md)

**Q1. [Easy] What is an ACU?**

**A.** Aurora Capacity Unit, a bundle of compute and memory that serverless scales in.

**Q2. [Medium] Best use case?**

**A.** Dev/test, variable or unpredictable traffic, multi-tenant with idle periods.

**Q3. [Hard] Cold-start after auto-pause breaks your API timeouts. Fix?**

**A.** Keep a minimum capacity above zero in prod, add connection retries, or use provisioned for latency-critical paths.

## [70. DYNAMODB - COMPLETE GUIDE](../../cloud-notes/03-aws-databases/070-dynamodb-complete-guide.md)

**Q1. [Easy] What is DynamoDB?**

**A.** Serverless NoSQL key-value/document DB with millisecond latency.

**Q2. [Medium] Query vs Scan?**

**A.** Query uses the key to read one partition's matching items; Scan reads the whole table and costs far more.

**Q3. [Hard] How do you model orders with "orders by user" and "orders by status"?**

**A.** Table PK=userId, SK=orderId; add a GSI with PK=status, SK=createdAt for the second pattern.

## [71. DYNAMODB TABLES + KEYS](../../cloud-notes/03-aws-databases/071-dynamodb-tables-keys.md)

**Q1. [Easy] Partition key vs sort key?**

**A.** Partition key locates the partition; sort key orders items within it.

**Q2. [Medium] Why is a hot partition bad?**

**A.** One key gets too much traffic and gets throttled although the table has spare capacity overall.

**Q3. [Hard] Spread writes for a celebrity user with millions of events?**

**A.** Write sharding: append a suffix (userId#0..N) to the key and query all shards, or use a time-bucketed key.

## [72. DYNAMODB READ/WRITE CAPACITY](../../cloud-notes/03-aws-databases/072-dynamodb-read-write-capacity.md)

**Q1. [Easy] What is 1 RCU?**

**A.** One strongly consistent read per second up to 4 KB (two eventually consistent).

**Q2. [Medium] Compute WCU for 200 writes/s of 3 KB.**

**A.** 3 WCU per write, so 600 WCU.

**Q3. [Hard] You are throttled but table usage is low. Why?**

**A.** Hot partition; capacity is divided across partitions and a single key exceeds its share. Fix the key design (sharding), not just raise capacity.

## [73. DYNAMODB ON-DEMAND VS PROVISIONED](../../cloud-notes/03-aws-databases/073-dynamodb-on-demand-vs-provisioned.md)

**Q1. [Easy] Default choice for a new app?**

**A.** On-demand, since traffic is unknown and ops effort is zero.

**Q2. [Medium] When is provisioned cheaper?**

**A.** Steady, predictable, well-utilised load, especially with reserved capacity.

**Q3. [Hard] Can on-demand still throttle?**

**A.** Yes; it has per-partition limits, and a sudden jump far beyond previous peak or a hot key can throttle until it adapts.

## [74. DYNAMODB GSI + LSI](../../cloud-notes/03-aws-databases/074-dynamodb-gsi-lsi.md)

**Q1. [Easy] GSI or LSI, which can be added later?**

**A.** GSI.

**Q2. [Medium] Can you do a strongly consistent read on a GSI?**

**A.** No, GSIs are eventually consistent.

**Q3. [Hard] Your GSI throttles table writes. Why?**

**A.** If the GSI lacks write capacity (or has a hot key), back-pressure throttles base-table writes; give it enough capacity and a well-distributed key.

## [75. DYNAMODB STREAMS](../../cloud-notes/03-aws-databases/075-dynamodb-streams.md)

**Q1. [Easy] How long are stream records kept?**

**A.** 24 hours.

**Q2. [Medium] Ordering guarantee?**

**A.** Ordered per item (partition key); not globally across the table.

**Q3. [Hard] Keep OpenSearch in sync with DynamoDB.**

**A.** Stream with NEW_IMAGE to Lambda, upsert/delete in OpenSearch idempotently with the item key, DLQ for failures, and a backfill job for initial data.

## [76. DYNAMODB DAX (CACHE)](../../cloud-notes/03-aws-databases/076-dynamodb-dax-cache.md)

**Q1. [Easy] What is DAX?**

**A.** A DynamoDB-specific in-memory cache.

**Q2. [Medium] DAX vs ElastiCache Redis?**

**A.** DAX is drop-in, API-compatible with DynamoDB and caches automatically; Redis is general-purpose and you manage cache logic.

**Q3. [Hard] Stale data concerns with DAX?**

**A.** Item cache TTL controls staleness; writes through DAX update the cache but writes directly to DynamoDB do not, so route all writes via DAX or use short TTLs.

## [77. ELASTICACHE - REDIS + MEMCACHED](../../cloud-notes/03-aws-databases/077-elasticache-redis-memcached.md)

**Q1. [Easy] Redis vs Memcached?**

**A.** Redis has data structures, persistence, replication; Memcached is simple and multi-threaded.

**Q2. [Medium] What is cache-aside?**

**A.** App checks cache, on miss reads DB and fills the cache.

**Q3. [Hard] Prevent a cache stampede on a hot key expiry.**

**A.** Use request coalescing/locks, jittered TTLs, or refresh-ahead so one worker repopulates.

## [78. ELASTICACHE REDIS SETUP](../../cloud-notes/03-aws-databases/078-elasticache-redis-setup.md)

**Q1. [Easy] Which port does Redis use?**

**A.** 6379.

**Q2. [Medium] Why use a replication group?**

**A.** Replicas give failover and read scaling.

**Q3. [Hard] App cannot connect after enabling TLS. Debug?**

**A.** TLS must be enabled in the client, endpoint DNS used, SG allows 6379, and the app is in the same VPC or peered network.

## [79. ELASTICACHE CLUSTER MODE](../../cloud-notes/03-aws-databases/079-elasticache-cluster-mode.md)

**Q1. [Easy] How many hash slots?**

**A.** 16384.

**Q2. [Medium] Cluster mode enabled vs disabled?**

**A.** Enabled shards data across nodes for scale; disabled is one shard with replicas, simpler.

**Q3. [Hard] You get CROSSSLOT errors on a Lua script. Fix?**

**A.** Ensure all keys the script touches share a hash tag so they map to the same slot.

## [80. DOCUMENTDB (MONGODB COMPATIBLE)](../../cloud-notes/03-aws-databases/080-documentdb-mongodb-compatible.md)

**Q1. [Easy] Is DocumentDB MongoDB?**

**A.** No, it is an AWS-built database compatible with the MongoDB API.

**Q2. [Medium] How do you connect securely?**

**A.** TLS with the CA bundle, in a private subnet, SG allowing 27017 from the app only.

**Q3. [Hard] Mongo Atlas vs DocumentDB?**

**A.** Atlas is real MongoDB with full features and multi-cloud; DocumentDB is cheaper to integrate with AWS (IAM, VPC) but has feature gaps and AWS lock-in.

## [81. Neptune (Graph DB)](../../cloud-notes/03-aws-databases/081-neptune-graph-db.md)

**Q1. [Easy] When do you choose a graph DB?**

**A.** When queries are relationship-heavy and multi-hop (recommendations, fraud, social, knowledge graphs).

**Q2. [Medium] Gremlin vs openCypher vs SPARQL?**

**A.** Gremlin = property-graph traversal language; openCypher = declarative SQL-like for property graphs; SPARQL = for RDF triple stores.

**Q3. [Hard] How do you scale Neptune reads and make it HA?**

**A.** Add read replicas (up to 15) behind the reader endpoint; storage is replicated across 3 AZs and a replica gets promoted on writer failure. Writes scale only vertically (or use Serverless capacity).

## [82. Redshift (Data Warehouse)](../../cloud-notes/03-aws-databases/082-redshift-data-warehouse.md)

**Q1. [Easy] OLTP vs OLAP?**

**A.** OLTP = many small transactions (RDS); OLAP = few huge analytical queries (Redshift).

**Q2. [Medium] Why is columnar storage faster for analytics?**

**A.** A query reads only the needed columns, and similar values compress well, so far less I/O.

**Q3. [Hard] How do you query S3 data without loading it?**

**A.** Redshift Spectrum with external schema and Glue Data Catalog; pay per data scanned, best with Parquet and partitioning.

## [83. Timestream (Time Series)](../../cloud-notes/03-aws-databases/083-timestream-time-series.md)

**Q1. [Easy] What is time-series data?**

**A.** Measurements indexed by time, usually append-only: CPU metrics, IoT readings, stock ticks.

**Q2. [Medium] What are dimensions vs measures?**

**A.** Dimensions are metadata labels (device_id, region); measures are the values over time (temperature).

**Q3. [Hard] How do you control cost?**

**A.** Short memory-store retention, batch writes, narrow time ranges in queries, and rely on magnetic tier for history.

## [84. Choosing Right AWS Database](../../cloud-notes/03-aws-databases/084-choosing-right-aws-database.md)

**Q1. [Easy] RDS or DynamoDB for a typical CRUD app with relations?**

**A.** RDS/Aurora, because you need JOINs and transactions.

**Q2. [Medium] When is DynamoDB the better choice?**

**A.** Known key-based access patterns, massive scale, spiky traffic, serverless apps needing predictable low latency.

**Q3. [Hard] Design storage for an e-commerce app.**

**A.** Aurora PostgreSQL for orders/payments, Redis for cart/session cache, DynamoDB for catalog or events at scale, OpenSearch for search, S3 + Redshift/Athena for analytics (polyglot persistence, with CDC to sync).
