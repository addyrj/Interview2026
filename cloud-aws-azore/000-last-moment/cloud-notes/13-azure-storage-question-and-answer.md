# Azure Storage Q&A

## Important scenario Q&A

**Q. A client can upload an Azure blob but cannot read the result. How do you check access?**

**A.** Trace the exact identity or scoped grant, operation, expiry and network path. Verify allowed access and denial of unrelated objects.

## [232. Azure Blob Storage](../../cloud-notes/13-azure-storage/232-azure-blob-storage.md)

**Q1. [Easy] Types of blobs?**

**A.** Block (files), append (logs), page (VM disks).

**Q2. [Medium] How do browsers upload without exposing keys?**

**A.** API issues a short-lived SAS URL scoped to one blob; the browser PUTs directly.

**Q3. [Hard] Protect against accidental deletion?**

**A.** Enable soft delete, blob versioning, and resource locks; add immutability policies for compliance.

## [233. Blob vs S3 Comparison](../../cloud-notes/13-azure-storage/233-blob-vs-s3-comparison.md)

**Q1. [Easy] S3 bucket equals what in Azure?**

**A.** A Blob container inside a storage account.

**Q2. [Medium] Presigned URL equals what?**

**A.** A SAS token (best: user delegation SAS signed with Entra ID).

**Q3. [Hard] Migrate S3 to Blob?**

**A.** Use AzCopy (supports S3 source) or Data Factory, map lifecycle/tiers and IAM to RBAC/SAS, validate checksums, then switch app SDK and endpoints.

## [234. Blob Storage Tiers](../../cloud-notes/13-azure-storage/234-blob-storage-tiers.md)

**Q1. [Easy] Which tier is offline?**

**A.** Archive.

**Q2. [Medium] How to automate tiering?**

**A.** Lifecycle management policy with days-since-modified or last-access rules.

**Q3. [Hard] Cost of reading Archive data?**

**A.** Rehydrate (standard priority takes hours; high priority faster at higher cost), pay rehydration and read fees; plan DR runbooks accordingly.

## [235. Azure Files](../../cloud-notes/13-azure-storage/235-azure-files.md)

**Q1. [Easy] Protocols supported?**

**A.** SMB and NFS (NFS on premium shares).

**Q2. [Medium] Files vs Blob?**

**A.** Files = filesystem semantics and shared mount; Blob = object API, cheaper and more scalable.

**Q3. [Hard] Share across Container Apps replicas?**

**A.** Define an Azure Files storage mount on the environment and mount it in each app; watch file-locking and latency; consider Blob if no filesystem need.

## [236. Azure Queue Storage](../../cloud-notes/13-azure-storage/236-azure-queue-storage.md)

**Q1. [Easy] What is visibility timeout?**

**A.** Time a received message is hidden from other consumers.

**Q2. [Medium] Queue Storage vs Service Bus?**

**A.** Queue Storage is simple and cheap; Service Bus adds FIFO sessions, DLQ, topics, transactions.

**Q3. [Hard] Worker crashes mid-job?**

**A.** Message reappears after timeout and is retried; idempotent handling and dequeueCount limits prevent duplicates and infinite loops.

## [237. Azure Table Storage](../../cloud-notes/13-azure-storage/237-azure-table-storage.md)

**Q1. [Easy] What identifies an entity?**

**A.** PartitionKey + RowKey.

**Q2. [Medium] Table Storage vs Cosmos Table API?**

**A.** Cosmos adds global distribution, secondary indexes, guaranteed latency SLAs at higher cost.

**Q3. [Hard] Need sort by time and lookup by user?**

**A.** Use RowKey as a reverse-timestamp for newest-first within a user partition; denormalize for other access patterns.

## [238. Azure Data Lake Storage](../../cloud-notes/13-azure-storage/238-azure-data-lake-storage.md)

**Q1. [Easy] What makes it "Gen2"?**

**A.** Blob Storage plus hierarchical namespace.

**Q2. [Medium] Which URI scheme for Spark?**

**A.** abfss:// (TLS) against the dfs endpoint.

**Q3. [Hard] Design a lake layout.**

**A.** Separate containers or folders for raw/cleaned/curated, partition by date, store Parquet, apply ACLs per zone, lifecycle old raw data to Cool/Archive.

## [239. Storage Account Setup](../../cloud-notes/13-azure-storage/239-storage-account-setup.md)

**Q1. [Easy] Recommended account kind?**

**A.** StorageV2 (general purpose v2).

**Q2. [Medium] LRS vs ZRS vs GRS?**

**A.** LRS = copies in one datacenter; ZRS = across zones in one region; GRS = also replicated to a paired region.

**Q3. [Hard] Lock down an account for production.**

**A.** Disable public blob access and ideally shared-key auth, use Entra ID RBAC with managed identities, private endpoints + firewall, TLS 1.2, soft delete, diagnostics logs, and Defender for Storage.

## [240. SAS Tokens](../../cloud-notes/13-azure-storage/240-sas-tokens.md)

**Q1. [Easy] What is a SAS?**

**A.** Signed URL token granting limited access to storage resources.

**Q2. [Medium] Why prefer user delegation SAS?**

**A.** Signed with Entra ID credentials, not the account key; works with RBAC and can be revoked by revoking the delegation key.

**Q3. [Hard] How to revoke a leaked service SAS?**

**A.** If bound to a stored access policy, delete or modify the policy; otherwise rotate the account key (breaks all keyed access) - hence use short expiries and user delegation SAS.

## [241. Azure CDN](../../cloud-notes/13-azure-storage/241-azure-cdn.md)

**Q1. [Easy] What does a CDN do?**

**A.** Serves cached content from edge locations near the user, reducing latency and origin load.

**Q2. [Medium] How do you update content that is already cached?**

**A.** Wait for TTL, purge the path, or (better) version file names so the URL changes.

**Q3. [Hard] Azure CDN vs Front Door - which for a new project?**

**A.** Front Door combines CDN, global load balancing, WAF and routing; Microsoft recommends it for new builds. Classic Azure CDN SKUs are being retired.

## [242. Storage Replication Options](../../cloud-notes/13-azure-storage/242-storage-replication-options.md)

**Q1. [Easy] LRS vs ZRS?**

**A.** LRS keeps copies in one datacenter; ZRS spreads them across availability zones.

**Q2. [Medium] What does RA-GRS add?**

**A.** Read-only access to the secondary region endpoint at any time, useful for read availability during primary outage.

**Q3. [Hard] Is S3 Standard comparable to ZRS or GRS?**

**A.** S3 Standard stores data across multiple AZs in one region, so it is closest to ZRS; cross-region needs explicit CRR, similar to GRS.
