# Azure Databases Q&A

## Important scenario Q&A

**Q. A database scaling change reduces CPU but query latency remains high. What should you measure?**

**A.** Inspect query plans, waits, blocking and connection time. Compare the same workload before assuming more compute is the fix.

## [219. Azure SQL Database](../../cloud-notes/12-azure-databases/219-azure-sql-database.md)

**Q1. [Easy] What is Azure SQL Database?**

**A.** Managed SQL Server-engine database PaaS.

**Q2. [Medium] vCore vs DTU?**

**A.** vCore lets you pick CPU/memory/storage separately; DTU is a bundled blended unit.

**Q3. [Hard] SQL Database vs Managed Instance vs SQL on VM?**

**A.** DB is single-database PaaS; MI has near-full SQL Server compatibility (agent, cross-db); VM gives full OS control with your own ops.

## [220. Azure SQL vs AWS RDS](../../cloud-notes/12-azure-databases/220-azure-sql-vs-aws-rds.md)

**Q1. [Easy] RDS equivalent in Azure?**

**A.** Azure SQL Database or Azure Database for PostgreSQL/MySQL, depending on engine.

**Q2. [Medium] Multi-AZ equivalent?**

**A.** Zone-redundant high availability.

**Q3. [Hard] Migrating RDS PostgreSQL to Azure?**

**A.** Use pg_dump/restore for small, or Azure Database Migration Service / logical replication for near-zero downtime; then switch connection strings and test extensions compatibility.

## [221. Azure Cosmos DB (Multi-model NoSQL)](../../cloud-notes/12-azure-databases/221-azure-cosmos-db.md)

**Q1. [Easy] What is a Request Unit?**

**A.** A normalized cost of an operation (CPU, IO, memory). A point read of a 1 KB item is about 1 RU.

**Q2. [Medium] Provisioned vs serverless?**

**A.** Provisioned/autoscale suits steady traffic with SLAs; serverless suits spiky or dev workloads, billed per RU consumed.

**Q3. [Hard] You get 429 errors. What do you do?**

**A.** 429 = RU limit exceeded. Check for a hot partition, raise RU/s or enable autoscale, fix the partition key, add retry with backoff (SDK does by default), and tune the indexing policy to cut write RU.

## [222. Cosmos DB APIs (SQL, MongoDB, Cassandra, Gremlin, Table)](../../cloud-notes/12-azure-databases/222-cosmos-db-apis-sql-mongodb-cassandra-gremlin-table.md)

**Q1. [Easy] Which API is the native one?**

**A.** API for NoSQL (formerly Core/SQL).

**Q2. [Medium] When pick the MongoDB API?**

**A.** Migrating an existing Mongo/NestJS-mongoose app with minimal change and wanting Azure-managed global distribution.

**Q3. [Hard] Mongo RU vs vCore model?**

**A.** RU-based is serverless-style, elastic and billed by RU; vCore is a dedicated-cluster model with more native Mongo behavior and predictable pricing. Choose based on feature compatibility and workload shape.

## [223. Cosmos DB Consistency Levels](../../cloud-notes/12-azure-databases/223-cosmos-db-consistency-levels.md)

**Q1. [Easy] Name the five levels.**

**A.** Strong, Bounded Staleness, Session, Consistent Prefix, Eventual.

**Q2. [Medium] Why is Session the default?**

**A.** It guarantees read-your-writes and monotonic reads for a client at low latency and cost.

**Q3. [Hard] Cart service on multi-region writes: which level?**

**A.** Session (strong is unavailable with multi-write). Handle conflicts with last-writer-wins or a custom conflict policy and design idempotent updates.

## [224. Cosmos DB Partitioning](../../cloud-notes/12-azure-databases/224-cosmos-db-partitioning.md)

**Q1. [Easy] What is a logical partition?**

**A.** All items sharing one partition key value.

**Q2. [Medium] What makes a good key?**

**A.** High cardinality, even request distribution, and present in most query filters.

**Q3. [Hard] One tenant is huge and throttles. Fix?**

**A.** Use hierarchical partition keys (tenantId, userId) or a synthetic key to spread the tenant, check metrics for the hot partition, and raise autoscale RU/s.

## [225. Azure Database for PostgreSQL](../../cloud-notes/12-azure-databases/225-azure-database-for-postgresql.md)

**Q1. [Easy] Which Postgres deployment option should new projects use?**

**A.** Flexible Server (Single Server is retired).

**Q2. [Medium] How do you get HA and DR?**

**A.** Zone-redundant HA for in-region failover, read replicas or geo-redundant backup for cross-region recovery.

**Q3. [Hard] Slow queries after migration from VPS?**

**A.** Check pg_stat_statements/Query Performance Insight, missing indexes, connection storms (pooling), IOPS tied to storage size, and region latency between app and DB.

## [226. Azure Database for MySQL](../../cloud-notes/12-azure-databases/226-azure-database-for-mysql.md)

**Q1. [Easy] Which MySQL versions does it offer?**

**A.** Community MySQL 5.7 (legacy) and 8.x; check the docs for what is currently supported.

**Q2. [Medium] How do you scale reads?**

**A.** Add read replicas and route read-only queries from the app.

**Q3. [Hard] Migrate a VPS MySQL with minimal downtime?**

**A.** Use Azure Database Migration Service or replication (binlog / data-in replication), sync, then cut over DNS/connection string and verify.

## [227. Azure Cache for Redis](../../cloud-notes/12-azure-databases/227-azure-cache-for-redis.md)

**Q1. [Easy] What is cache-aside?**

**A.** App checks cache first, on miss reads DB and fills cache.

**Q2. [Medium] Redis eviction policy?**

**A.** When memory is full, policy (e.g. volatile-lru, allkeys-lru) decides what is removed; set it intentionally.

**Q3. [Hard] Cache stampede?**

**A.** Many requests miss together after expiry. Use jittered TTLs, request coalescing/locks, or refresh-ahead.

## [228. Azure Synapse Analytics](../../cloud-notes/12-azure-databases/228-azure-synapse-analytics.md)

**Q1. [Easy] Serverless vs dedicated SQL pool?**

**A.** Serverless bills per data scanned for ad-hoc lake queries; dedicated is a provisioned MPP warehouse billed for compute.

**Q2. [Medium] Why distribution columns?**

**A.** Dedicated pools spread rows across 60 distributions; a good hash key reduces data movement in joins.

**Q3. [Hard] Design a reporting pipeline for app data.**

**A.** Copy OLTP data via Data Factory into ADLS (Parquet, partitioned by date), transform with Spark/SQL, serve curated tables to Power BI, and orchestrate and monitor on a schedule.

## [229. Azure Data Factory](../../cloud-notes/12-azure-databases/229-azure-data-factory.md)

**Q1. [Easy] What is a linked service?**

**A.** A connection definition to a data store or compute.

**Q2. [Medium] What is an Integration Runtime?**

**A.** The compute that executes activities; self-hosted IR reaches private networks.

**Q3. [Hard] How do you do CI/CD for ADF?**

**A.** Author in a Git-backed factory, publish generates ARM templates, deploy via GitHub Actions/Azure Pipelines with environment parameter overrides.

## [230. Azure HDInsight](../../cloud-notes/12-azure-databases/230-azure-hdinsight.md)

**Q1. [Easy] What can HDInsight run?**

**A.** Spark, Hadoop, Hive, HBase, Kafka and more.

**Q2. [Medium] Why decouple storage and compute?**

**A.** Clusters become disposable and cheap; data persists.

**Q3. [Hard] Migrate on-prem Hadoop to Azure?**

**A.** Copy data to ADLS (DistCp/ADF), rewrite HDFS paths to abfss://, run Hive/Spark on HDInsight or move to Synapse/Databricks, validate and tune.

## [231. Choosing Azure Database](../../cloud-notes/12-azure-databases/231-choosing-azure-database.md)

**Q1. [Easy] Default choice for a CRUD app?**

**A.** Managed PostgreSQL (Flexible Server).

**Q2. [Medium] When Cosmos over Postgres?**

**A.** Multi-region low latency, massive horizontal scale, schema-flexible docs, predictable key-based access.

**Q3. [Hard] Design for an e-commerce platform.**

**A.** Postgres for orders/payments (ACID), Redis for cart/session/cache, Cosmos or Postgres JSONB for catalog if global reads matter, Blob for images with CDN, Synapse/Fabric for reporting.
