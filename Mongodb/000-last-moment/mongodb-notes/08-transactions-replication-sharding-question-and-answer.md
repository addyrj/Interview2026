# Transactions Replication Sharding Q&A

## Important scenario Q&A

**Q. A transaction retry sends two emails. Where should the side effect live?**

**A.** Use an outbox or another idempotent post-commit path. Treat the transaction callback as repeatable and test retry after ambiguous completion.

## [93. ACID in MongoDB + Multi-Document Transactions](../../mongodb-notes/08-transactions-replication-sharding/093-acid-in-mongodb-multi-document-transactions.md)

**Q. Tricky interview question**

Q: Two transactions both read Asha's balance 1000 and both try to debit 700 with `$set: {bal: 300}`. What happens?

**A.** MongoDB uses optimistic concurrency with snapshot isolation. The first to write the document wins; the second gets a `WriteConflict` (a `TransientTransactionError`) and, with `withTransaction`, is automatically retried against fresh data — where the guard `bal: {$gte: 700}` now fails. This is why you write `updateOne({bal:{$gte:amt}}, {$inc:{bal:-amt}})` (check-and-update in one atomic step) instead of read-modify-write in application code. Snapshot isolation does not prevent write skew across different documents, so design invariants carefully.

**Q1. Is MongoDB ACID?**

**A.** Yes. Single-document operations are always atomic. Since 4.0 (replica sets) and 4.2 (sharded) multi-document transactions are ACID with snapshot isolation. Durability depends on write concern (`w: 'majority'`, `j: true`).

**Q2. Why do transactions need a replica set?**

**A.** They rely on the oplog and logical session/cluster-time machinery to commit atomically and replicate as a unit. A standalone node has neither.

**Q3. What is `withTransaction` vs manual `startTransaction`?**

**A.** `withTransaction` wraps start/commit/abort and retries on `TransientTransactionError` and `UnknownTransactionCommitResult`. Manual mode gives control but you must write retry logic yourself.

**Q4. Which read/write concerns should you use?**

**A.** `readConcern: 'snapshot'` and `writeConcern: { w: 'majority' }` for strongest guarantees; transaction-level concerns override session defaults. Individual operations inside cannot set their own.

**Q5. Can you create collections inside a transaction?**

**A.** From MongoDB 4.4 you can create collections/indexes implicitly inside a transaction (if the collection does not exist and it is the first operation on it); earlier versions required them to exist beforehand. Some commands (e.g. `listCollections` variants, `drop` of in-use collections) have restrictions — check your version's docs.

## [94. Replica Sets — How They Work](../../mongodb-notes/08-transactions-replication-sharding/094-replica-sets-how-they-work.md)

**Q. Tricky interview question**

Q: A 3-member set has the primary plus one secondary alive, and the third member is down. Can the set accept writes with `w: 3`?

**A.** Elections and `w: 'majority'` still work (2 of 3 is a majority), so the set has a primary and accepts majority writes. But `w: 3` can never be satisfied while a member is down — the write waits until `wtimeout` and fails with a write concern error, even though the data may already be applied on the primary and one secondary (write concern errors do not roll back the write). In our single-node test, `w: 2` returned `UnsatisfiableWriteConcern - Not enough data-bearing nodes` for the same reason. Prefer `w: 'majority'`, which adapts to the set size.

**Q1. How does a secondary stay in sync?**

**A.** It reads the primary's (or a sync source's) `local.oplog.rs` capped collection and applies each entry in order using multiple parallel writer threads batched by collection/document. Oplog entries are idempotent.

**Q2. What is an arbiter and should you use one?**

**A.** A voting member with no data. It helps reach a majority cheaply, but it cannot hold data or acknowledge `w: 'majority'` writes, so with a PSA (Primary-Secondary-Arbiter) setup losing a data node can stall majority writes. Prefer three data-bearing members.

**Q3. What does `priority: 0` do?**

**A.** The member can vote and replicate but can never become primary — useful for remote/DR sites or hidden analytics nodes.

**Q4. How many members can a replica set have?**

**A.** Up to 50 members, but only 7 can vote. Most production sets use 3 or 5.

**Q5. Difference between replication and sharding?**

**A.** Replication copies the SAME data to many nodes (availability, read scaling). Sharding splits DIFFERENT data across shards (storage and write scaling). Production sharded clusters have each shard as a replica set.

## [95. Replica Set Elections and Failover](../../mongodb-notes/08-transactions-replication-sharding/095-replica-set-elections-and-failover.md)

**Q. Tricky interview question**

Q: A 5-member set splits by a network partition into groups of 3 and 2. Which side gets a primary, and what happens to a client connected to the 2-member side that was previously the primary side?

**A.** Only the 3-member side holds a majority (3 of 5), so it elects (or keeps) the primary. If the old primary was in the 2-member side, it cannot see a majority, so it **steps down** to secondary on its own and refuses writes (reads from it may still work with `secondary` read preference). Writes with `w: 1` it accepted just before stepping down but not replicated will be rolled back when the partition heals. Clients with `retryWrites` re-route to the 3-side primary. This is the CP behaviour of MongoDB in CAP terms.

**Q1. What triggers an election?**

**A.** Primary unreachable for `electionTimeoutMillis`, a `rs.stepDown()`, a reconfig that changes members, a higher-priority node becoming caught-up (priority takeover), or startup of a new set.

**Q2. Who can win an election?**

**A.** A voting, electable member (`priority > 0`) whose oplog is at least as fresh as a majority of voters it contacts. The term number prevents old primaries from acting after being replaced.

**Q3. What is a rollback and how do you avoid it?**

**A.** When a former primary rejoins having writes the new primary never saw, it reverts them and saves to `rollback/` BSON files. Avoid with `w: 'majority'` (those writes are guaranteed to survive failover).

**Q4. What is pre-vote (4.0+)?**

**A.** Before incrementing its term, a candidate polls peers whether they would vote for it; this prevents a disconnected node from forcing everyone's term up and causing needless elections when it reconnects.

**Q5. How long does failover take and how to reduce it?**

**A.** About 10–12 s by default. Lower `electionTimeoutMillis` (stable networks only), use `rs.stepDown()` for planned work (near-instant handover), and make clients resilient with retryable writes.

## [96. Read Preference and Write Concern Deep Dive](../../mongodb-notes/08-transactions-replication-sharding/096-read-preference-and-write-concern-deep-dive.md)

**Q. Tricky interview question**

Q: You use `w: 'majority'` and `readConcern: 'majority'`. Is a subsequent read guaranteed to see your write?

**A.** Only if the read goes to a member that has advanced its majority commit point past your write. If the read goes to the primary right after the write acknowledged with majority, yes. If it goes to a lagging secondary, no — unless you use a **causally consistent session** (which makes the read wait until the node reaches your `afterClusterTime`) or `linearizable` on the primary. Majority/majority gives durability and no-rollback reads but not automatically read-your-writes across nodes.

**Q1. What is the default write concern?**

**A.** `w: 'majority'` since MongoDB 5.0 (for most deployments; `w: 1` when arbiters make a majority impossible). Before 5.0 it was `w: 1`.

**Q2. What does `j: true` add?**

**A.** The member waits until the write is flushed to its on-disk journal, so it survives a process or host crash. With `w: 'majority'` on journaling members, the default behaviour already waits for journal on majority in modern versions, but explicit `j: true` states the intent.

**Q3. Difference between read preference and read concern?**

**A.** Read preference selects the node (where). Read concern selects the data visibility level on that node (what version: local vs majority-committed vs linearizable vs snapshot).

**Q4. When would you use `nearest`?**

**A.** Geo-distributed apps where latency matters more than freshness, e.g. serving a catalog from the closest region. Not for read-your-writes.

**Q5. What are the options to avoid stale secondary reads?**

**A.** Read from primary, use `maxStalenessSeconds`, use causally consistent sessions, or use `linearizable` read concern for the rare strongest-consistency read.

## [97. Oplog and Change Streams](../../mongodb-notes/08-transactions-replication-sharding/097-oplog-and-change-streams.md)

**Q. Tricky interview question**

Q: With `fullDocument: 'updateLookup'`, does `ch.fullDocument` always equal the document right after that update?

**A.** No. `updateLookup` performs a separate lookup when the event is delivered, so it returns the document's CURRENT state. If two updates happen quickly, the event for update #1 may carry the result of update #2, and for a deleted document `fullDocument` is `null`. For exact post-update state use `fullDocument: 'required'/'whenAvailable'` with `changeStreamPreAndPostImages` enabled (6.0+), which records the true post-image at the time of change. Also, `updateDescription.updatedFields` is exact, so prefer it when only the diff is needed.

**Q1. What is the oplog and is it a normal collection?**

**A.** It is a capped collection `local.oplog.rs`, only on replica set members, recording all writes in order. Fixed size; old entries are overwritten. Secondaries tail it. (Since 4.0 it can be resized online with `replSetResizeOplog`.)

**Q2. Change streams vs polling vs tailing oplog?**

**A.** Polling = wasteful and laggy. Raw oplog tailing = unsupported and fragile. Change streams = supported, filtered with aggregation, resumable, majority-committed, works across shards.

**Q3. How does a change stream resume?**

**A.** Each event's `_id` is a resume token. Use `resumeAfter` (or `startAfter` after an invalidate event, or `startAtOperationTime`) to continue; works only while that point is in the oplog.

**Q4. Delivery guarantees?**

**A.** Ordered, at-least-once from the app's viewpoint if you persist tokens after processing — so handlers must be idempotent. Events are delivered only after majority commit.

**Q5. Can change streams watch a whole database or cluster?**

**A.** Yes: `collection.watch()`, `db.watch()` (4.0+), and `client.watch()` (4.0+) for the whole deployment.

## [98. Sharding — Concepts and Architecture](../../mongodb-notes/08-transactions-replication-sharding/098-sharding-concepts-and-architecture.md)

**Q. Tricky interview question**

Q: You shard by `{ customerId: 'hashed' }`. Is `db.orders.find({ orderId: 'O1' })` fast? And `db.orders.find({ customerId: 'C7' }).sort({ createdAt: -1 })`?

**A.** The first one is slow-ish: `orderId` is not the shard key, so mongos scatter-gathers to every shard (we saw 2 of 2) and each runs the query (hopefully with an index on `orderId`). The second is good: `customerId` targets one shard; with an index on `{ customerId: 1, createdAt: -1 }` that shard serves the sort from the index. Design the shard key around your most frequent, latency-critical query, and keep other lookups index-backed and rare, or maintain a lookup collection.

**Q1. Replication vs sharding?**

**A.** Replication = copies of the same data (availability, read scale). Sharding = partitions of different data (storage and write scale). Production uses both: each shard is a replica set.

**Q2. What does mongos do?**

**A.** It's a stateless router. It caches the chunk map from config servers, targets or scatter-gathers queries, merges results (sorts, limits, aggregation merge stage), and routes writes. It stores no data.

**Q3. What are config servers?**

**A.** A replica set (CSRS) holding cluster metadata — shards, databases, collections, chunk ranges, balancer settings. If they're unavailable, the cluster can still serve existing routed traffic from cached metadata but cannot split/migrate chunks.

**Q4. When should you shard?**

**A.** When the dataset exceeds what one replica set can store, the working set exceeds RAM, or sustained write throughput exceeds a single primary — and after optimising everything else.

**Q5. Can transactions span shards?**

**A.** Yes since 4.2 (distributed transactions), with higher latency; design to keep transactions within one shard when possible.

## [99. Shard Keys — Choosing a Good One](../../mongodb-notes/08-transactions-replication-sharding/099-shard-keys-choosing-a-good-one.md)

**Q. Tricky interview question**

Q: Is a hashed `_id` shard key always better than a ranged `_id` key?

**A.** It's better for **write distribution** — ObjectIds are monotonic so ranged `_id` sends all inserts to the last chunk (we saw 20,000 of 20,000 documents on one shard). But hashed has costs: range queries and sorts on `_id` become scatter-gather, and "data locality" is lost (documents of one customer scatter everywhere). If most queries are `find({customerId})`, then `customerId` (hashed, or compound with another field) is the better key, because it both distributes writes AND targets reads. The best key is the one aligned with the dominant query plus good distribution, not simply "hash everything".

**Q1. What are the properties of a good shard key?**

**A.** High cardinality, low frequency (even value distribution), non-monotonic change, and presence in common queries (query isolation). A compound key often achieves this mix.

**Q2. Hashed vs ranged sharding?**

**A.** Hashed gives an even spread and good insert scaling but kills range queries on the key. Ranged keeps contiguous values together (efficient range queries, zone sharding) but risks hotspots with monotonic keys.

**Q3. What is a jumbo chunk?**

**A.** A chunk larger than the max size (128 MB default) that cannot be split because all documents share one shard-key value. The balancer won't move it automatically (until 5.0+ improvements). Fix with a more granular key (`refineCollectionShardKey`) or resharding.

**Q4. Can you change a shard key?**

**A.** Yes: `refineCollectionShardKey` (4.4+) adds suffix fields; `reshardCollection` (5.0+) changes it completely online. Both are heavy operations — plan carefully.

**Q5. Are shard key values mutable?**

**A.** Since 4.2 the shard key VALUE of a document can be updated (via `updateOne` with the full key in the filter or in a transaction), and the document may migrate to another shard. The field itself must remain present.

## [100. Chunks, Balancer and mongos](../../mongodb-notes/08-transactions-replication-sharding/100-chunks-balancer-and-mongos.md)

**Q. Tricky interview question**

Q: The balancer is on, yet one shard has 90% of the data. Why?

**A.** Common causes: (1) a monotonic ranged shard key funnels all new inserts to one chunk, and migrations lag behind insert speed (in our test, 20,000 time-ordered documents were all on one shard with a single chunk); (2) jumbo chunks that can't split or move; (3) the balancer is disabled globally or for that collection (`sh.disableBalancing`), or limited by an `activeWindow`; (4) the unsharded collections of a database live on its primary shard, which is by design; (5) migrations failing due to `range deleter` backlog or long-running cursors. The first check is `balancerStatus`, then `config.chunks` distribution, then `jumbo` flags — and the long-term fix is almost always a better shard key, not a faster balancer.

**Q1. What exactly is a chunk?**

**A.** A metadata range `[min, max)` over shard-key values assigned to one shard. Documents belong to a chunk by their key; chunks are the unit of balancing. Default max 128 MB.

**Q2. How does a chunk migration stay safe for reads/writes?**

**A.** The donor keeps serving the chunk during cloning, records writes made meanwhile and forwards them; only a brief critical section at commit blocks writes to that chunk. The config server atomically flips ownership; the donor then deletes orphaned documents in the background. mongos handles stale routing via `StaleConfig` retries.

**Q3. What does mongos store?**

**A.** Nothing persistent. It caches routing metadata from config servers in memory and can be restarted or scaled freely.

**Q4. How can you speed up initial loading into a new sharded collection?**

**A.** Use a hashed key with `numInitialChunks` (pre-splitting), or zone-based pre-splitting for ranged keys, and insert with `ordered: false` in parallel from multiple clients through multiple mongos.

**Q5. What changed in 6.0 about balancing?**

**A.** The balancer balances by data size per collection rather than just chunk counts, and the default chunk size became 128 MB (from 64 MB in 5.x); autosplit moved to the shards themselves.

## [101. CAP Theorem and MongoDB](../../mongodb-notes/08-transactions-replication-sharding/101-cap-theorem-and-mongodb.md)

**Q. Tricky interview question**

**Q:** A 3-node replica set is split 1 | 2. A client connected to the isolated single node sends `insertOne` with `w: 1`. What happens, and is the write safe?

**A.** The isolated old primary cannot see a majority, so it steps down and (after the heartbeat timeout) refuses writes. But there is a short window *before* it steps down where it may still accept and ack a `w: 1` write. That write is not on the majority, so the 2-node side elects a new primary without it; when the old node rejoins it **rolls back** the write (saved in a `rollback` folder). Therefore `w: 1` is NOT safe under partition; `w: "majority"` would simply time out (error) instead of silently losing data. That is exactly CP behaviour: error rather than inconsistency.

**Q1. Is MongoDB CP or AP?**

**A.** By default CP: a single primary takes writes, and the minority side of a partition becomes read-only/unavailable for writes. It is tunable — secondary reads and `w:1` push it toward AP behaviour.

**Q2. What is PACELC and how does it extend CAP?**

**A.** If **P**artition -> choose **A** or **C**; **E**lse (normal operation) -> choose **L**atency or **C**onsistency. MongoDB is PC/EC by default (majority + primary reads), but lower writeConcern/secondary reads trade consistency for latency in normal operation.

**Q3. How long is MongoDB unavailable for writes during a failover?**

**A.** Typically ~10-12 seconds (election timeout 10 s + election). With `retryWrites` and `serverSelectionTimeoutMS` the driver hides it from the user in most cases.

**Q4. What do `readConcern: "majority"` and `"linearizable"` guarantee?**

**A.** `majority` returns data acknowledged by a majority (won't be rolled back). `linearizable` additionally guarantees the read reflects all majority-acknowledged writes that completed before it (only on primary, slower, needs `maxTimeMS`).

**Q5. Why use an odd number of voting members or an arbiter?**

**A.** Elections need a strict majority. 3 nodes tolerate 1 failure; 2 nodes tolerate 0 (a split leaves no majority). An arbiter votes but holds no data; it is discouraged because it weakens `w: majority` durability.

## [102. Journaling, WiredTiger and Storage Engine](../../mongodb-notes/08-transactions-replication-sharding/102-journaling-wiredtiger-and-storage-engine.md)

**Q. Tricky interview question**

**Q:** You run `db.orders.insertOne({...})` with default settings on a standalone `mongod`, and the machine loses power 50 ms later. Is the order lost?

**A.** It may be. On a standalone server the default write concern `{ w: 1 }` does not wait for the journal (`j` defaults to false, except `w: "majority"` implies it in a replica set). The write is in the cache and in the journal buffer, but the journal is flushed every ~100 ms. So up to ~100 ms of acknowledged writes can be lost. The checkpoint (60 s) is irrelevant for durability here, because recovery = last checkpoint + journal replay. To be safe, pass `j: true`, or use a replica set with `w: "majority"`. Data does NOT revert to the last checkpoint, which is a common wrong answer.

**Q1. What is WiredTiger and why did MongoDB switch to it?**

**A.** It is the default storage engine since 3.2 (MMAPv1 was removed in 4.2). It gives document-level concurrency control, compression, a configurable cache, checkpoints plus a journal for durability, and MVCC snapshots (which make multi-document transactions and change streams possible).

**Q2. What is the difference between a checkpoint and the journal?**

**A.** A checkpoint is a full consistent snapshot of the data files written about every 60 seconds. The journal is a write-ahead log of individual operations flushed about every 100 ms. Recovery loads the last checkpoint and then replays the journal to reach the latest state.

**Q3. Can you disable the journal?**

**A.** Since MongoDB 6.1 you cannot (`--nojournal` was removed) for replica set members; journaling is always on. It was possible earlier only on standalone with a checkpoint-only recovery model, which risked losing up to 60 seconds of data. Do not rely on it.

**Q4. How big is the WiredTiger cache and what happens when it is full?**

**A.** By default the larger of 50 percent of (RAM - 1 GB) or 256 MB. Clean pages are evicted; dirty pages must be written by checkpoint/eviction threads first. If application threads are forced to evict pages, you see latency spikes, a sign of too little RAM or slow disks.

**Q5. How do you choose a compressor?**

**A.** snappy (default) is fast with a decent ratio; zlib and zstd compress more but use more CPU, good for archives and cold data; none is for already-compressed data. Set it per collection at creation with `storageEngine.wiredTiger.configString`, or globally via `wiredTiger.collectionConfig.blockCompressor` for new collections.

## [103. MongoDB Atlas — Clusters, Search, Vector Search](../../mongodb-notes/08-transactions-replication-sharding/103-mongodb-atlas-clusters-search-vector-search.md)

**Q. Tricky interview question**

**Q:** Your Atlas Search query returns no results for a document you inserted one second ago, though a normal `find()` returns it. Is the index broken?

**A.** No. Atlas Search indexes are **eventually consistent**: `mongot` tails the oplog / change stream and builds the Lucene index asynchronously, so there is a small lag (usually sub-second to a few seconds, longer under heavy writes or during the initial build). `find()` reads the primary directly. Design for it: do not use `$search` for read-your-own-writes flows (use `find` by `_id` right after insert), and check index status (`READY`) and `numLag`-style metrics in the Atlas UI if the lag grows.

**Q1. What do you get with an Atlas M10+ cluster that you do not get with a DIY server?**

**A.** A managed 3-node replica set across zones with automatic failover, TLS by default, automated backups with point-in-time restore, monitoring and alerts, Performance Advisor, auto-scaling, one-click major upgrades, and integrated Search, Vector Search and Charts.

**Q2. Difference between M0, Flex and dedicated tiers?**

**A.** M0 is free and shared (512 MB, limited features, no backups). Flex is a low-cost shared option with capped throughput. M10 and above are dedicated hardware with full features (backups, VPC peering, advanced security, sharding on M30+).

**Q3. How is Atlas Search different from a `$text` index?**

**A.** `$text` is a basic built-in text index (stemming, no typo tolerance, limited ranking). Atlas Search uses Lucene: fuzzy matching, autocomplete, custom analyzers, scoring/boosting, facets, highlighting, and synonyms. It runs in separate `mongot` processes and is queried via `$search`.

**Q4. What is an SRV connection string and why use it?**

**A.** `mongodb+srv://` looks up DNS SRV and TXT records to find all replica-set hosts and options (TLS on, replicaSet name, authSource). So you never hard-code hosts; Atlas can change topology without app changes.

**Q5. Does Atlas lock you in?**

**A.** Atlas runs the same MongoDB server (Community-compatible API), so you can `mongodump` and move to self-hosted. What does not move is Atlas-only features: `$search`, `$vectorSearch`, Triggers, Data Federation, Charts.

## [104. Atlas Vector Search for AI Apps](../../mongodb-notes/08-transactions-replication-sharding/104-atlas-vector-search-for-ai-apps.md)

**Q. Tricky interview question**

**Q:** Vector search with cosine similarity returns the top-5 chunks, but the answer is still wrong. Name three non-LLM reasons.

**A.** (1) **Bad chunking**: chunks too large dilute meaning, too small lose context, so the right fact is split across two chunks. (2) **Recall limits of ANN**: HNSW is approximate; too low `numCandidates` can miss the true nearest chunk. (3) **Semantic is not lexical**: queries with exact identifiers ("error E4021", SKU numbers) embed poorly, so combine with `$search` (hybrid, reciprocal rank fusion). Others: stale embeddings after a doc edit, mixing models, no score threshold so irrelevant chunks are passed to the LLM, and missing metadata filters (wrong tenant/language).

**Q1. What is an embedding and what does `similarity: "cosine"` mean?**

**A.** An embedding is a fixed-length numeric vector that represents the meaning of text/image. Cosine similarity measures the angle between two vectors (1 = same direction, 0 = unrelated), ignoring magnitude. Use `dotProduct` for normalised vectors (fastest) and `euclidean` when magnitude matters.

**Q2. ANN vs exact (ENN) search in Atlas?**

**A.** Default `$vectorSearch` is approximate (HNSW graph): very fast but may miss a few true neighbours. Setting `exact: true` (instead of `numCandidates`) does a full scan for exact results; it is slow, so use it for small filtered sets or to measure recall.

**Q3. Why store vectors in MongoDB instead of a separate vector database?**

**A.** One system to run, secure and back up; text, metadata and embedding are updated together; the same query can pre-filter on metadata and join other stages; no sync pipeline. Trade-off: very large or very specialised vector workloads may prefer a dedicated engine.

**Q4. How do you handle multi-tenant RAG?**

**A.** Put `tenantId` on every chunk, declare it as a `filter` field in the vector index, and ALWAYS add `filter: { tenantId }` from the server (derived from the auth token, never from the client). Skipping it leaks one customer's documents into another's answers.

**Q5. How big can the vectors be and how do you reduce storage?**

**A.** Atlas supports up to 8192 dimensions. Reduce cost with a smaller-dimension model (Matryoshka/`dimensions` parameter), or enable scalar/binary quantisation in the index definition (`quantization: "scalar" | "binary"`), which cuts RAM sharply with small recall loss.

## [166. Transactions in MongoDB](../../mongodb-notes/08-transactions-replication-sharding/166-transactions-in-mongodb.md)

**Q. What is the main interview takeaway from Transactions in MongoDB?**

**A.** A transaction groups supported database operations into one commit or abort. Keep work in a session and choose options according to the invariant.

**Q. How can you practise or verify this topic?**

**A.** Describe how to record a reservation and decrement stock together. Add a failing-operation test where no change remains.

[Reference](https://www.mongodb.com/docs/manual/core/transactions/)

## [167. ACID in MongoDB](../../mongodb-notes/08-transactions-replication-sharding/167-acid-in-mongodb.md)

**Q. What is the main interview takeaway from ACID in MongoDB?**

**A.** Discuss atomicity, consistency, isolation and durability separately. Read and write concerns influence observable guarantees.

**Q. How can you practise or verify this topic?**

**A.** Explain why a successful commit under one durability policy does not imply identical visibility under every read configuration.

[Reference](https://www.mongodb.com/docs/manual/core/transactions/)

## [168. Single Document Atomicity](../../mongodb-notes/08-transactions-replication-sharding/168-single-document-atomicity.md)

**Q. What is the main interview takeaway from Single Document Atomicity?**

**A.** A single-document write is atomic. Conditions in the update can enforce a state transition without an extra read.

**Q. How can you practise or verify this topic?**

**A.** Use a stock predicate and decrement in one update. Treat zero matched rows as the expected insufficient-stock outcome.

[Reference](https://www.mongodb.com/docs/manual/core/transactions/)

## [169. Multi-document Transactions](../../mongodb-notes/08-transactions-replication-sharding/169-multi-document-transactions.md)

**Q. What is the main interview takeaway from Multi-document Transactions?**

**A.** Multi-document transactions suit invariants that span independently stored records. A model that co-locates the invariant may avoid them.

**Q. How can you practise or verify this topic?**

**A.** Compare embedded reservation details with a transaction across inventory and reservation collections.

[Reference](https://www.mongodb.com/docs/manual/core/transactions/)

## [170. When to Use Transactions](../../mongodb-notes/08-transactions-replication-sharding/170-when-to-use-transactions.md)

**Q. What is the main interview takeaway from When to Use Transactions?**

**A.** Use transactions where partial persistence would violate a real invariant. Keep external effects outside retried callbacks or record intent atomically.

**Q. How can you practise or verify this topic?**

**A.** Choose how to send a notification after the transaction commits, with a durable outbox where needed.

[Reference](https://www.mongodb.com/docs/manual/core/transactions/)

## [171. Transaction Limitations](../../mongodb-notes/08-transactions-replication-sharding/171-transaction-limitations.md)

**Q. What is the main interview takeaway from Transaction Limitations?**

**A.** Transactions have deployment, operation, duration and workload constraints. Review limits for the exact server and driver release.

**Q. How can you practise or verify this topic?**

**A.** Consider a long backfill and decide whether bounded resumable batches are a better design.

[Reference](https://www.mongodb.com/docs/manual/core/transactions/)

## [172. Session — What it is](../../mongodb-notes/08-transactions-replication-sharding/172-session-what-it-is.md)

**Q. What is the main interview takeaway from Session — What it is?**

**A.** A client session scopes transaction operations and lifecycle. Every participating call needs that session.

**Q. How can you practise or verify this topic?**

**A.** Show how omitting the session on one write can let it survive an abort.

[Reference](https://www.mongodb.com/docs/manual/core/transactions/)

## [173. startSession()](../../mongodb-notes/08-transactions-replication-sharding/173-startsession.md)

**Q. What is the main interview takeaway from startSession()?**

**A.** Start a session from the same client that runs the operations. End it using the driver's lifecycle API.

**Q. How can you practise or verify this topic?**

**A.** Test cleanup when an exception occurs before the first database operation.

[Reference](https://www.mongodb.com/docs/manual/core/transactions/)

## [174. startTransaction()](../../mongodb-notes/08-transactions-replication-sharding/174-starttransaction.md)

**Q. What is the main interview takeaway from startTransaction()?**

**A.** Starting a transaction establishes transaction context and options. Execute supported operations with the session.

**Q. How can you practise or verify this topic?**

**A.** Test two writes and make the second fail in a controlled fixture.

[Reference](https://www.mongodb.com/docs/manual/core/transactions/)

## [175. commitTransaction()](../../mongodb-notes/08-transactions-replication-sharding/175-committransaction.md)

**Q. What is the main interview takeaway from commitTransaction()?**

**A.** Commit attempts to make the transaction durable under configured write concern. A network interruption can leave the outcome unknown.

**Q. How can you practise or verify this topic?**

**A.** Explain how to verify a logical operation by idempotency key before repeating its effects.

[Reference](https://www.mongodb.com/docs/manual/core/transactions/)

## [176. abortTransaction()](../../mongodb-notes/08-transactions-replication-sharding/176-aborttransaction.md)

**Q. What is the main interview takeaway from abortTransaction()?**

**A.** Abort discards uncommitted changes. Failure handling should preserve useful diagnostics and close the session.

**Q. How can you practise or verify this topic?**

**A.** Trigger a business rule violation and verify writes are absent after abort.

[Reference](https://www.mongodb.com/docs/manual/core/transactions/)

## [177. Transaction with Node.js](../../mongodb-notes/08-transactions-replication-sharding/177-transaction-with-node-js.md)

**Q. What is the main interview takeaway from Transaction with Node.js?**

**A.** In Node.js, a session transaction callback can be retried by the driver under eligible conditions. Pass the session to each operation and avoid parallel operations inside it.

**Q. How can you practise or verify this topic?**

**A.** Fail one statement in a fixture and confirm persisted state and external effects both follow the design.

[Reference](https://www.mongodb.com/docs/manual/core/transactions/)

## [178. Transaction with Python](../../mongodb-notes/08-transactions-replication-sharding/178-transaction-with-python.md)

**Q. What is the main interview takeaway from Transaction with Python?**

**A.** In Python, use the driver's session context manager and pass the session into every participating collection call.

**Q. How can you practise or verify this topic?**

**A.** Compare a normal callback return with an exception and describe what should happen to the transaction and session.

[Reference](https://www.mongodb.com/docs/manual/core/transactions/)

## [179. Transaction Error Handling](../../mongodb-notes/08-transactions-replication-sharding/179-transaction-error-handling.md)

**Q. What is the main interview takeaway from Transaction Error Handling?**

**A.** Separate business rejection, transient transaction error, and unknown commit outcome. These require different handling.

**Q. How can you practise or verify this topic?**

**A.** Make a table showing when to surface the error, retry the unit, or resolve commit outcome.

[Reference](https://www.mongodb.com/docs/manual/core/transactions/)

## [180. Retry Logic for Transactions](../../mongodb-notes/08-transactions-replication-sharding/180-retry-logic-for-transactions.md)

**Q. What is the main interview takeaway from Retry Logic for Transactions?**

**A.** Use driver-supported retry handling or correct error-label logic with a deadline. A callback may run multiple times.

**Q. How can you practise or verify this topic?**

**A.** Verify a retry does not duplicate a logical reservation or send multiple notifications.

[Reference](https://www.mongodb.com/docs/manual/core/transactions/)

## [181. Transaction Performance Impact](../../mongodb-notes/08-transactions-replication-sharding/181-transaction-performance-impact.md)

**Q. What is the main interview takeaway from Transaction Performance Impact?**

**A.** Transactions can extend lock and snapshot lifetime and consume resources under contention.

**Q. How can you practise or verify this topic?**

**A.** Measure p95, conflicts and throughput with representative concurrency and compare a single-document update.

[Reference](https://www.mongodb.com/docs/manual/core/transactions/)

## [182. Distributed Transactions](../../mongodb-notes/08-transactions-replication-sharding/182-distributed-transactions.md)

**Q. What is the main interview takeaway from Distributed Transactions?**

**A.** Cross-shard transactions coordinate participants and may add latency and failure modes.

**Q. How can you practise or verify this topic?**

**A.** Explain how a shard key that co-locates a workload can reduce participants.

[Reference](https://www.mongodb.com/docs/manual/core/transactions/)

## [183. Two-phase Commit in MongoDB](../../mongodb-notes/08-transactions-replication-sharding/183-two-phase-commit-in-mongodb.md)

**Q. What is the main interview takeaway from Two-phase Commit in MongoDB?**

**A.** Distributed commit coordination determines a durable decision across participants. It introduces recovery concerns beyond a local write.

**Q. How can you practise or verify this topic?**

**A.** Trace one commit at a high level and explain why an application still needs handling for an ambiguous reply.

[Reference](https://www.mongodb.com/docs/manual/core/transactions/)

## [184. Transaction Best Practices](../../mongodb-notes/08-transactions-replication-sharding/184-transaction-best-practices.md)

**Q. What is the main interview takeaway from Transaction Best Practices?**

**A.** Keep transactions short, model data around core invariants and test commit, abort, contention and replay.

**Q. How can you practise or verify this topic?**

**A.** Write a checklist covering session propagation, bounded retries and absence of non-idempotent external calls.

[Reference](https://www.mongodb.com/docs/manual/core/transactions/)
