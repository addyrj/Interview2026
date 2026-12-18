# Vector Databases Q&A

## Important scenario Q&A

**Q. A document appears without a tenant filter but disappears with it. What do you check?**

**A.** Keep the filter. Verify its metadata and compare exact versus approximate retrieval within the same authorized subset.

## [126. Vector Database — What + Why](../../ai-engineer-notes/05-vector-databases/126-vector-database-what-why.md)

**Q. Tricky interview question**

**Q**: "Why not just store embeddings in a normal Postgres JSON column and compute cosine in Python?"

**A.** It works for a few thousand rows, but cost grows linearly: every query scans everything and ships all vectors to the app. A vector DB (or pgvector) builds an ANN index (HNSW/IVF), so queries touch a tiny fraction of data, and pushes metadata filters into the index. The trade-off: ANN is approximate (recall under 100%) and indexes cost memory. Under ~50k vectors brute force is often fine; beyond that use an index.

**Q1. What does a vector database store?**

**A.** Vectors (embeddings), an id, and metadata (and sometimes the raw text). It indexes vectors for fast similarity search.

**Q2. What distance metrics are common?**

**A.** Cosine similarity (direction), dot product (direction + magnitude) and Euclidean/L2 distance. Use the metric the embedding model was trained for, usually cosine.

**Q3. How is a vector DB different from a traditional DB?**

**A.** Traditional DBs answer exact predicates (`=`, `<`, `LIKE`). A vector DB answers "most similar to this vector" using ANN indexes, and combines that with metadata filters.

**Q4. What is the recall vs latency trade-off?**

**A.** ANN indexes skip most vectors, so they may miss a true neighbour. Tuning parameters (HNSW `ef_search`, IVF `nprobe`) raises recall but increases latency. Teams usually target 95-99% recall.

**Q5. How would you choose between Pinecone, Qdrant, Chroma, FAISS and pgvector?**

**A.** FAISS is a library (no server, no metadata). Chroma is great for prototypes and small apps. pgvector fits when you already run Postgres and need transactions plus under ~10M vectors. Pinecone is fully managed and low-ops. Qdrant/Weaviate are open-source servers with rich filtering and hybrid search. Decide on scale, filtering needs, ops budget, hosting rules (data residency) and cost.

## [127. How Vector Search Works](../../ai-engineer-notes/05-vector-databases/127-how-vector-search-works.md)

**Q. Tricky interview question**

**Q**: "Cosine similarity and dot product give different rankings on your data. Why, and which should you use?"

**A.** Cosine ignores vector length; dot product includes it. If vectors are normalised to length 1 they are identical. If not, longer vectors win under dot product. Use the metric the embedding model was trained with (OpenAI embeddings are unit length so cosine = dot). Dot product is slightly faster, and some recommenders use magnitude on purpose (popularity). Mixing a cosine-trained model with an L2 index without normalising gives subtly wrong ranks.

**Q1. What is cosine similarity?**

**A.** The cosine of the angle between two vectors: dot(a,b)/(|a||b|). Range -1 to 1; closer to 1 means more similar direction/meaning.

**Q2. What is top-k?**

**A.** The number of nearest results returned. Typical RAG uses k = 3 to 10; too small misses the answer, too large wastes tokens and distracts the LLM.

**Q3. What is the difference between pre-filtering and post-filtering?**

**A.** Pre-filtering restricts candidates before ranking so you always get k valid results. Post-filtering ranks first and removes later, which can leave fewer than k or none. Modern DBs implement filtered ANN to keep both speed and correctness.

**Q4. Why use a reranker after vector search?**

**A.** Bi-encoder vectors compress text independently, which is fast but approximate. A cross-encoder reads (query, passage) together and is more accurate but slow, so run it only on the top 20-50 candidates.

**Q5. Search quality suddenly dropped after a model update. How do you debug?**

**A.** Check that query and document vectors come from the same model/version and dimension, that normalisation is the same, then compare Recall@k on a golden set between old and new. Inspect score distributions (a shift suggests mixed spaces), check the index metric config, and verify the filter logic. Roll back if documents were only partly re-embedded.

## [128. ANN — Approximate Nearest Neighbor](../../ai-engineer-notes/05-vector-databases/128-ann-approximate-nearest-neighbor.md)

**Q. Tricky interview question**

**Q**: "Your ANN index has 99% recall in benchmarks, but users complain a specific document is never found. How is that possible?"

**A.** Recall is an average. A specific vector can be consistently unreachable (e.g. an isolated node in an HNSW graph, or sitting in a poorly-assigned IVF cluster that is never probed). It can also be excluded by filtering: with post-filtering or restrictive filters, the candidate pool can run out. Check by querying with that document's own vector (should return itself), raise ef_search/nprobe, inspect the filter strategy, and rebuild the index if many deletes degraded the graph.

**Q1. What does "approximate" mean in ANN?**

**A.** The returned neighbours are usually, but not always, the true closest ones. We accept a small recall loss for big speed gains.

**Q2. What is recall@k?**

**A.** The fraction of the true top-k neighbours (from exact search) that the ANN search returned. 0.95 means 95% overlap.

**Q3. Name the main ANN families.**

**A.** Graph-based (HNSW), cluster-based (IVF), hashing (LSH), tree-based (Annoy), and compression-based (Product Quantisation, often combined with IVF as IVF-PQ or with graphs as DiskANN).

**Q4. Why do KD-trees fail for embeddings?**

**A.** In high dimensions almost all points are about equally distant (curse of dimensionality), so tree pruning stops working and the search degenerates into scanning everything.

**Q5. How do you choose an ANN algorithm and parameters for 50M vectors with a 20 ms budget?**

**A.** Estimate memory first: 50M x 768 x 4 bytes = 150 GB raw, too large for one RAM node, so use quantisation (PQ/SQ cut 4-32x) or disk-based DiskANN, or shard. Candidates: IVF-PQ (small, moderate recall) or sharded HNSW (high recall, bigger memory). Benchmark recall vs p95 latency on real queries with the real filters, choose the cheapest configuration that hits recall >= 0.95 and p95 < 20 ms, and monitor recall periodically as data changes.

## [129. HNSW Algorithm](../../ai-engineer-notes/05-vector-databases/129-hnsw-algorithm.md)

**Q. Tricky interview question**

**Q**: "You double `M` from 16 to 32. What changes, and is it always better?"

**A.** Each node keeps more links, so recall rises (more routes through the graph) especially for high-dimensional or clustered data. But memory grows (more links per node), build time increases, and each hop evaluates more neighbours so queries can get slower for the same `ef`. It is not always better: after a point recall saturates. Tune `M` (12-48), `ef_construction` (100-400) and `ef_search` together using recall-vs-latency curves on real data.

**Q1. What does HNSW stand for?**

**A.** Hierarchical Navigable Small World, a multi-layer proximity graph for approximate nearest neighbour search.

**Q2. What are the three key parameters?**

**A.** `M` (links per node), `ef_construction` (candidate list size while building) and `ef_search` (candidate list size while querying). Higher means better recall but more time or memory.

**Q3. Why is the layered structure useful?**

**A.** Upper layers have few nodes and long edges so the search crosses the space in a few hops; lower layers refine locally. It gives roughly logarithmic search time like a skip list.

**Q4. What are HNSW's weaknesses?**

**A.** High RAM usage, slow index build, awkward deletes (nodes are marked or the graph degrades), and filtered search can lose recall when filters are very selective.

**Q5. Compare HNSW and IVF for a 100M-vector workload.**

**A.** HNSW gives the best recall/latency but needs the full graph plus vectors in RAM (huge at 100M). IVF clusters the data and probes `nprobe` clusters, so it builds fast and uses less memory, especially with PQ, but has lower recall at the same latency and needs training. At 100M, teams commonly pick IVF-PQ or DiskANN, or shard HNSW across machines when recall matters most.

## [130. IVF Algorithm](../../ai-engineer-notes/05-vector-databases/130-ivf-algorithm.md)

**Q. Tricky interview question**

**Q**: "A query lies right on the boundary between two clusters. What happens with nprobe=1, and how do you fix it?"

**A.** The true neighbours may be split across both clusters, but nprobe=1 searches only the nearest centroid's cluster, so half the true neighbours are missed (the "boundary problem"). Fix: increase nprobe (search several clusters), use more clusters with higher nprobe, or use a hierarchical coarse quantiser (IVF + HNSW over centroids). Recall depends strongly on data clusteredness: embeddings with a uniform spread need larger nprobe.

**Q1. What does "inverted file" mean here?**

**A.** Like a search engine's inverted index mapping a word to documents, IVF maps each centroid (cluster id) to the list of vectors in that cluster.

**Q2. What are nlist and nprobe?**

**A.** `nlist` = number of clusters built at training; `nprobe` = number of clusters scanned per query. nprobe controls the recall/speed trade-off.

**Q3. How do you choose nlist?**

**A.** A common rule is about 4 x sqrt(N) to 16 x sqrt(N) for large N. Too few means big clusters (slow scans), too many means poor training and lots of boundary misses.

**Q4. What is IVF-PQ?**

**A.** IVF narrows the search; Product Quantisation compresses each vector into short codes (e.g. 64 bytes). Distances are computed on codes, giving 10-30x memory savings with some precision loss. Often followed by exact reranking.

**Q5. When would you pick IVF over HNSW, and what are the operational risks?**

**A.** Pick IVF when memory or build time dominates (100M+ vectors, disk-backed or compressed), or the data is static. Risks: the clusters are trained on the data distribution, so heavy drift or many new vectors from a different distribution degrades recall until you retrain; training needs representative samples; recall at low latency is generally below HNSW. Monitor recall and schedule retraining.

## [131. Pinecone — Complete Guide](../../ai-engineer-notes/05-vector-databases/131-pinecone-complete-guide.md)

**Q. Tricky interview question**

**Q**: "You upsert 1,000 vectors and immediately query, but get empty results. Is Pinecone broken?"

**A.** No. Pinecone is eventually consistent: freshly written vectors become searchable after a short delay (seconds on serverless). Other usual causes: querying a different namespace than you upserted into (namespaces are isolated, and the default namespace is `""`), a filter that matches nothing, or a metric/dimension mismatch. Check `describe_index_stats()` for per-namespace vector counts, and use the same namespace in both calls.

**Q1. What is Pinecone?**

**A.** A managed vector database offered as an API, with serverless and pod-based deployment, metadata filtering and namespaces.

**Q2. What is in a Pinecone vector record?**

**A.** An `id` (string), `values` (list of floats), optional `metadata` (key-value pairs for filtering) and, for hybrid search, optional `sparse_values`.

**Q3. What does upsert do?**

**A.** Inserts the vector if the id is new, otherwise overwrites it. This makes ingestion idempotent.

**Q4. How do namespaces help?**

**A.** They partition one index into isolated groups (per tenant, per environment). A query only searches within one namespace, which is great for multi-tenancy and faster scans.

**Q5. Design a multi-tenant RAG system on Pinecone for 2,000 customers.**

**A.** Use one serverless index with one namespace per customer (cheap and isolated, deletion is easy by dropping the namespace). Embed with a fixed model recorded in index naming/metadata. Ingest in batches of 100 with retries. At query time always pass the tenant's namespace derived from the authenticated user (never from request input), add metadata filters for document types, and rerank before the LLM. Monitor read/write units per tenant for chargeback, and keep raw text in object storage so you can re-embed when the model changes.

## [132. Pinecone Index Setup](../../ai-engineer-notes/05-vector-databases/132-pinecone-index-setup.md)

**Q. Tricky interview question**

**Q**: "You chose `dotproduct` metric but your vectors are not normalised. Search results favour long, repetitive documents. Why, and what is the fix?"

**A.** Dot product multiplies magnitudes, so vectors with larger norms score higher regardless of direction. Fix: normalise vectors to unit length (then dot product equals cosine) or use `cosine`. You cannot change the metric of an existing index, so create a new index with the correct metric, re-upsert and swap. Also note that `dotproduct` is required for Pinecone hybrid (sparse + dense) search, so in that case normalise or weight vectors yourself.

**Q1. What are the required arguments to create a Pinecone index?**

**A.** `name`, `dimension`, `metric` (defaults to cosine) and `spec` (ServerlessSpec or PodSpec).

**Q2. Can you change an index's dimension later?**

**A.** No. You must create a new index with the new dimension, re-embed and re-upsert your data.

**Q3. How do you pick the metric?**

**A.** Use the one the embedding model was trained for. OpenAI and most sentence-transformers models work well with cosine (equivalently dot product on unit vectors). Euclidean is used for some image/geo embeddings.

**Q4. How do you make index creation safe in CI/CD?**

**A.** Idempotent provisioning: list names, create only if missing, verify dimension/metric if existing, wait for readiness, enable deletion protection in production, and keep names versioned.

**Q5. How do you migrate an index to a new embedding model with zero downtime?**

**A.** Create a new versioned index, backfill by re-embedding all source documents (batch, rate limited), dual-write new documents to both indexes during the migration, evaluate retrieval quality on a golden set against the new index, switch the app's index name via config/feature flag, keep the old index for rollback for a few days, then delete it. Never mix vectors from two models in one index.

## [133. Pinecone Upsert + Query](../../ai-engineer-notes/05-vector-databases/133-pinecone-upsert-query.md)

**Q. Tricky interview question**

**Q**: "You upsert the same document twice with the new text but identical ids, yet some old chunks still appear in results. Why?"

**A.** If the new version has fewer chunks than the old one (say 8 instead of 10), ids `#8` and `#9` still exist: upsert only overwrites ids you send. Fix: delete by the document's old ids (or delete by metadata filter `doc_id` on pod indexes; on serverless list ids by prefix and delete them) before or after upserting, or version the ids (`doc#v2#0`) and delete the old version when done. Keep a manifest of ids per document in your own database.

**Q1. What is the difference between insert and upsert?**

**A.** Pinecone has no separate insert: upsert inserts when the id is new and overwrites (values and metadata) when it exists.

**Q2. What does `top_k` mean?**

**A.** The number of nearest results to return. Typical RAG values: 3-10.

**Q3. What do scores mean with cosine?**

**A.** Higher is more similar (about 0 to 1 for typical text embeddings). Use a threshold calibrated on your data rather than a fixed universal number.

**Q4. How do you update only metadata?**

**A.** `index.update(id=..., set_metadata={...}, namespace=...)`. It avoids re-embedding.

**Q5. How would you ingest 10 million chunks efficiently and safely?**

**A.** Stream chunks, embed in batches (OpenAI accepts up to 2048 inputs per request but keep it ~100-500), upsert batches of ~100 with bounded concurrency, exponential backoff with jitter on 429/5xx, stable ids for idempotency, and checkpoints (last successful batch) so a crash resumes instead of restarting. Alternatively use Pinecone's bulk import from object storage for very large loads. Validate with `describe_index_stats()` counts and spot-check queries afterwards.

## [134. Pinecone Metadata Filtering](../../ai-engineer-notes/05-vector-databases/134-pinecone-metadata-filtering.md)

**Q. Tricky interview question**

**Q**: "Your filtered query returns fewer than `top_k` results even though thousands of vectors match the filter. Why?"

**A.** Common causes: (1) a similarity score threshold in your own code drops matches; (2) the filter targets a field stored with a different type (e.g. `chapter` stored as string "85" but filtered as number 85); (3) you queried a different namespace than you wrote to; (4) metadata for some vectors lacks the field (use `$exists`); (5) eventual consistency after a recent upsert. Also, with very selective filters approximate search can return slightly fewer than k. Verify with `describe_index_stats()`, fetch a vector by id to inspect its real metadata, and test the filter on a known id.

**Q1. What types can Pinecone metadata hold?**

**A.** Strings, numbers, booleans and lists of strings. No nested objects. The metadata size limit is about 40 KB per vector.

**Q2. How do you express "country is IN and chapter is 84 or 85"?**

**A.** `{"country": {"$eq": "IN"}, "chapter": {"$in": [84, 85]}}`; multiple keys at the top level are ANDed.

**Q3. Is filtering applied before or after similarity ranking?**

**A.** Pinecone applies it as part of the search (pre-filtering/filtered ANN), so results satisfy the filter and you still get up to `top_k`.

**Q4. Should you filter or use namespaces?**

**A.** Namespaces for hard isolation (tenant, environment) because queries only scan that namespace; metadata filters for soft attributes (chapter, date, active) within a namespace.

**Q5. Design secure multi-tenant filtering and discuss what can go wrong.**

**A.** Use one namespace per tenant when tenants are many but isolated; the namespace comes from the server-side auth context, never from the client payload. Use metadata filters for attributes inside a tenant. Risks: forgetting the tenant filter in one code path (leak), trusting client-supplied filters (injection of `$or` clauses that bypass scope), schema drift (field types differ), and slow queries from over-selective filters on huge namespaces. Mitigate with a central query function that always injects the tenant scope, a pydantic filter model like `TariffFilter`, tests that assert cross-tenant queries return nothing, and audit logs.

## [135. Pinecone Namespaces](../../ai-engineer-notes/05-vector-databases/135-pinecone-namespaces.md)

**Q. Tricky interview question**

**Q**: "You have 50,000 tiny tenants. Namespaces per tenant or one namespace with a `tenant_id` filter?"

**A.** Namespaces are the recommended pattern for multi-tenancy: isolation is structural (no filter to forget), queries scan only that tenant's data (faster, cheaper reads), and deletion is one call. Pinecone serverless supports a very large number of namespaces per index (check the current limit in the docs). Use a metadata filter instead when you need to search across tenants in one query (since there is no cross-namespace query), or when categories are soft attributes rather than isolation boundaries. A hybrid works well: namespace per tenant, filters for attributes within the tenant.

**Q1. What is a namespace in Pinecone?**

**A.** A logical partition within an index. Operations target one namespace, and data in different namespaces is isolated.

**Q2. How do you create a namespace?**

**A.** Just upsert with a new `namespace` name; it is created implicitly. The default namespace is the empty string.

**Q3. How do you delete all data of one tenant?**

**A.** `index.delete(delete_all=True, namespace="tenant")`.

**Q4. Can one query search several namespaces?**

**A.** No. Query each one (in parallel) and merge results by score, or keep data in a single namespace and use metadata filters.

**Q5. How do namespaces and metadata filters compare for security and cost?**

**A.** Namespaces isolate by construction: a bug cannot accidentally return another tenant's vectors, and reads scan only that partition, which lowers read-unit cost. Filters share one data pool; a missing filter clause leaks data, and selective filters can scan large pools. For compliance workloads choose namespaces plus server-derived names, test cross-tenant access, log offboarding, and keep an external inventory of namespaces because listing them via stats can be large for many tenants.

## [136. Pinecone Serverless vs Pod](../../ai-engineer-notes/05-vector-databases/136-pinecone-serverless-vs-pod.md)

**Q. Tricky interview question**

**Q**: "Your serverless bill doubled although traffic stayed the same. What do you check?"

**A.** Read units scale with data scanned, so check (1) namespace growth: vectors added without cleanup increase per-query read cost; (2) `top_k` increased or `include_values=True`/larger metadata returned; (3) a new feature issuing multiple queries per request (fan-out across namespaces, retries); (4) missing cache; (5) a loop or retry storm in ingestion raising write units; (6) metadata bloat raising storage. Use `describe_index_stats()` to see namespace sizes, review application metrics per endpoint, and add caching plus namespace scoping. Then compare against a pod estimate to see whether a switch would really help.

**Q1. What is the main billing difference?**

**A.** Serverless bills storage plus read/write usage with no idle compute; pods bill reserved hardware hourly regardless of use.

**Q2. What do replicas do in pod-based indexes?**

**A.** Replicas copy the index to increase query throughput (QPS) and availability. Shards (more pods) increase capacity.

**Q3. Which model suits spiky traffic and why?**

**A.** Serverless, because capacity scales automatically and you do not pay for idle pods.

**Q4. What are the pod types?**

**A.** s1 (storage-optimised, more vectors per pod, slower), p1 (performance, low latency) and p2 (highest QPS, lowest latency), each with sizes x1, x2, x4, x8.

**Q5. How would you decide and migrate between the two for an existing production system?**

**A.** Gather real numbers: average and peak QPS, p95 latency requirement, vector count, namespace layout, monthly cost. Estimate serverless cost from read/write unit metrics and compare with pod cost. Create a new serverless index (it is not an in-place switch), backfill through a collection or re-ingestion, dual-write for a while, shadow-read to compare latency and recall, then switch traffic with a feature flag and keep the old index briefly for rollback. Re-check monthly since traffic patterns and prices change.

## [137. Weaviate Basics](../../ai-engineer-notes/05-vector-databases/137-weaviate-basics.md)

**Q. Tricky interview question**

**Q**: "Hybrid search returns a keyword-only match at rank 1 although the vector similarity is poor. Is that a bug?"

**A.** No. Hybrid search fuses two ranked lists (BM25 and vector) using a fusion method (relative score or ranked fusion) weighted by `alpha`. An exact keyword hit (like an HS code string) can legitimately rank highly even when its embedding is distant, which is exactly why hybrid is used for identifiers. If it hurts, raise `alpha` toward vector, apply filters, or use a reranker. Tune `alpha` on a golden set with both code-like and natural-language queries.

**Q1. What is a Weaviate collection?**

**A.** The equivalent of a table/class: a named set of objects that share a schema (properties) and vector index configuration.

**Q2. What vector index does Weaviate use?**

**A.** HNSW by default (also flat and dynamic indexes, and compression like PQ/BQ/SQ to reduce memory).

**Q3. What is hybrid search?**

**A.** A query that combines BM25 keyword scoring with vector similarity and fuses the results, controlled by `alpha` (0 = keyword only, 1 = vector only).

**Q4. Bring-your-own vectors vs vectorizer modules?**

**A.** With `Vectorizer.none()` you embed yourself and pass `vector=`. With a module (e.g. text2vec-openai) Weaviate calls the provider on insert and query, which is convenient but ties you to that provider and bills tokens there.

**Q5. How would you operate Weaviate in production for 50M objects?**

**A.** Run a multi-node cluster on Kubernetes with sharding and replication, enable vector compression (PQ or BQ) to reduce RAM, use multi-tenancy for tenant isolation, set resource limits and persistent volumes, back up regularly, and monitor memory, query latency and indexing queue. Benchmark recall after compression, batch-import with failure handling, and plan re-embedding (new collection, alias swap) for model changes.

## [138. Qdrant Basics](../../ai-engineer-notes/05-vector-databases/138-qdrant-basics.md)

**Q. Tricky interview question**

**Q**: "Your Qdrant filtered query returns good results in dev (10k points) but is slow and sometimes misses results in prod (50M points) when the filter matches only 0.01% of points. Why and what do you do?"

**A.** HNSW is built over all points, so a very selective filter can disconnect the graph for the allowed subset, and the traversal must skip many non-matching nodes. Qdrant mitigates this with filterable HNSW (extra links based on payload indexes) and by switching to a payload-index-based exact scan when the filter cardinality is small. For this to work you must create payload indexes on the filtered fields (ideally before inserting data) and, for tenant-style filters, mark the field as a tenant/partition key or use separate collections/shards. Check query plans through benchmarks, raise `hnsw_ef`, and measure recall against an exact search with `exact=True`.

**Q1. What is a point in Qdrant?**

**A.** A record made of an id (integer or UUID), one or more vectors and an optional JSON payload.

**Q2. How is Qdrant different from FAISS?**

**A.** FAISS is a library for in-process vector search with no storage, payloads or server. Qdrant is a full database with persistence, payload filtering, replication, an API and clustering.

**Q3. What are payload indexes for?**

**A.** They make filters on payload fields fast and let the engine plan filtered vector search efficiently.

**Q4. What is `wait=True` in upsert?**

**A.** The call returns only after the operation is applied (searchable/durable), avoiding "I wrote it but cannot find it" races in tests.

**Q5. How do you reduce Qdrant's memory use for 100M vectors?**

**A.** Store vectors on disk (`on_disk=True`) with HNSW in RAM, enable quantisation (scalar int8 gives ~4x, binary up to ~32x) and keep original vectors on disk for rescoring, use smaller embedding dimensions, and shard across nodes. Validate recall with and without quantisation using `search_params` (rescore) and exact search on a sample before rollout.

## [139. Chroma DB — Complete Guide](../../ai-engineer-notes/05-vector-databases/139-chroma-db-complete-guide.md)

**Q. Tricky interview question**

**Q**: "You ask Chroma for `n_results=5` with a `where` filter and get an error or fewer results. Why?"

**A.** Several possibilities: `n_results` larger than the number of matching/stored items (older versions raised a warning or error; new ones return fewer); an empty `where={}` is invalid; combining several conditions requires `$and`/`$or` instead of putting two keys in the same dict; metadata values must be str/int/float/bool (no lists or nested dicts); and stored embeddings with a different dimension than the query fail. Also, results are lists-of-lists: `res["documents"][0]` is the first query's list, a common indexing bug.

**Q1. What is a Chroma collection?**

**A.** A named group of embeddings, documents and metadata with one embedding function and distance setting, like a table.

**Q2. How do you persist Chroma data?**

**A.** Use `chromadb.PersistentClient(path=...)`, or run Chroma as a server and use `HttpClient`.

**Q3. What does Chroma do if you do not pass embeddings?**

**A.** It calls the collection's embedding function (default: a small local sentence-transformer model via ONNX) to embed `documents` and `query_texts`. You can set OpenAI or other embedding functions.

**Q4. How do you filter?**

**A.** `where={"country": "IN"}` for metadata, `where_document={"$contains": "phone"}` for text content, with `$and`, `$or`, `$in`, `$gt`, etc.

**Q5. When should you outgrow Chroma, and how do you prepare?**

**A.** Outgrow it when you need many API workers writing concurrently, multi-million vectors with high QPS, replication/SLAs, or advanced features such as hybrid search and multi-tenant isolation. Prepare by hiding Chroma behind a repository interface, keeping source documents and ids in your own store, versioning collections by embedding model, and measuring recall on a golden set so you can compare against the next database during migration.

## [140. Chroma — Local + Cloud](../../ai-engineer-notes/05-vector-databases/140-chroma-local-cloud.md)

**Q. Tricky interview question**

**Q**: "Your RAG API works with one Uvicorn worker but returns stale or missing data with four workers when using `PersistentClient`. Why?"

**A.** Each worker is a separate process with its own in-process Chroma instance (its own HNSW index in memory) pointing at the same files. Writes made by one process are not visible to the others' in-memory indexes, and concurrent access to the same SQLite/index files is unsafe. Solution: run Chroma as a server (one writer process) and connect all workers via `HttpClient`, or switch to a database built for multi-writer access (Qdrant, pgvector, Pinecone). Also keep ingestion as a separate job rather than inside web workers.

**Q1. What is the difference between `Client()` and `PersistentClient()`?**

**A.** `Client()` (ephemeral) keeps everything in memory and loses it on exit; `PersistentClient(path)` saves to disk and reloads on restart.

**Q2. How do you run Chroma as a server?**

**A.** `chroma run --path ./chroma_data --port 8000` (or the Docker image), then `chromadb.HttpClient(host=..., port=...)`.

**Q3. Does the collection API change between modes?**

**A.** No. `get_or_create_collection`, `add`, `upsert`, `query`, `get`, `delete` are the same; only client creation differs.

**Q4. How do you secure a Chroma server?**

**A.** Keep it on a private network behind a reverse proxy with TLS and authentication, restrict ports, never expose it to the public internet unauthenticated, and use token auth/headers supported by your version, or use Chroma Cloud's API keys.

**Q5. Plan a path from prototype to production on Chroma.**

**A.** Start with `PersistentClient` behind a repository interface. Add a golden-set evaluation. Before multiple workers, switch to server mode with a mounted volume and backups (volume snapshots), and move ingestion to a background job. Monitor latency and memory; if you need replication, SLAs or scale beyond one machine, choose Chroma Cloud or migrate to another database by copying ids, documents, metadata and embeddings in batches (no re-embedding) and validating with the golden set and spot-check queries before cutover.

## [141. FAISS — Complete Guide](../../ai-engineer-notes/05-vector-databases/141-faiss-complete-guide.md)

**Q. Tricky interview question**

**Q**: "You delete 30% of documents from a FAISS IVF index with `remove_ids`, but search memory and latency barely change. Why?"

**A.** Not every FAISS index supports efficient removal. IVF indexes can remove ids from inverted lists, but HNSW indexes do not support removal at all, and Flat indexes shift data around (removal is O(N)). Memory may not shrink immediately and list fragmentation remains. The common production pattern is: keep deletes in a tombstone set and filter results (over-fetching `k`), then rebuild the index periodically from the source of truth, and swap it atomically. This is also why a real database may be a better fit when updates and deletes are frequent.

**Q1. Is FAISS a vector database?**

**A.** No. It is a similarity-search library: no metadata, no server, no built-in persistence beyond saving the index file, no multi-user access. Databases like Chroma or Qdrant wrap similar algorithms with storage and APIs.

**Q2. What is the difference between `IndexFlatL2` and `IndexFlatIP`?**

**A.** Flat means exact (brute force). L2 ranks by Euclidean distance (smaller is better); IP ranks by inner product (larger is better), which equals cosine when vectors are normalised.

**Q3. Why does `search` sometimes return `-1` ids?**

**A.** When fewer than `k` vectors are found (empty index, IVF probing empty lists, filtered results), the remaining slots are filled with -1 and a large/zero distance. Always filter `i != -1`.

**Q4. How do you persist and reload an index?**

**A.** `faiss.write_index(index, path)` and `faiss.read_index(path)`. Persist metadata separately.

**Q5. How would you scale FAISS to 500M vectors?**

**A.** Use compressed indexes (IVF-PQ, OPQ+IVF-PQ) to fit in RAM, or on-disk/GPU indexes; shard the data over machines and merge top-k from each shard; train on a sample; tune `nprobe` for recall vs latency with a held-out ground truth; rerank the top few hundred with exact vectors; and plan rebuilds because updates are limited. If you also need metadata filtering, replication and updates, move to a vector database that uses FAISS-like algorithms internally.

## [142. FAISS — Local Vector Search](../../ai-engineer-notes/05-vector-databases/142-faiss-local-vector-search.md)

**Q. Tricky interview question**

**Q**: "Your FAISS search returns the right documents on your laptop, but in production behind 4 Uvicorn workers memory is 4x and reloads cause brief wrong answers. Explain and fix."

**A.** Each worker process loads its own copy of the index (4x memory) and reloads independently, so for a moment workers can run different versions or a half-written file. Fixes: build the index offline and publish it as a versioned, immutable folder (atomic rename or pointer flip); load with memory mapping where supported (`faiss.read_index(path, faiss.IO_FLAG_MMAP)` for compatible index types) so workers share the OS page cache; reduce workers or use one process per pod with more replicas; make reload explicit via an admin endpoint or rolling deploy; and include a version number in responses so inconsistencies are visible.

**Q1. Which FAISS index would you start with for 50,000 documents?**

**A.** `IndexFlatIP` on normalised vectors: exact, no training, fast enough (milliseconds), simplest to maintain.

**Q2. How do you keep text and metadata with FAISS?**

**A.** In your own structure (dict/JSON/SQLite) keyed by the vector's row number or external id, saved with the index.

**Q3. How can you filter by metadata with FAISS?**

**A.** Post-filter with over-fetch, keep separate indexes per category, or (newer FAISS versions) use ID selectors in search parameters. For heavy filtering a vector database is easier.

**Q4. How do you update an index with new documents?**

**A.** Flat/IVF: `add` the new vectors (IVF may need retraining if distribution shifts). HNSW: add works, remove does not. Common approach: nightly full rebuild plus a small delta index searched in parallel, merging the results.

**Q5. Design local semantic search for 5M documents on a single 32 GB machine.**

**A.** Raw float32 at 768 dims = ~15 GB, so Flat is possible but heavy. Use IVF-PQ (e.g. `IVF4096,PQ64`: ~0.4 GB of codes), train on a 200k sample, store the original vectors on disk for reranking the top 100, tune `nprobe` for recall >= 0.95, mmap the index, keep metadata in SQLite, build offline and swap atomically, and monitor recall with a held-out ground truth computed from exact search on a sample.

## [143. pgvector — PostgreSQL Extension](../../ai-engineer-notes/05-vector-databases/143-pgvector-postgresql-extension.md)

**Q. Tricky interview question**

**Q**: "Your query has `WHERE country = 'IN'` plus `ORDER BY embedding <=> q LIMIT 5`. EXPLAIN shows the HNSW index is used, but you often get fewer than 5 rows. Why?"

**A.** With approximate indexes, Postgres first scans the index for the nearest `hnsw.ef_search` candidates (default 40) and THEN applies the WHERE filter. If most candidates are from other countries, fewer than 5 survive. Fixes: raise `hnsw.ef_search` (e.g. 200), use pgvector 0.8+ iterative index scans (`SET hnsw.iterative_scan = relaxed_order`) which keep scanning until enough rows pass the filter, create partial indexes per hot filter value, or partition the table by country so each partition has its own index. Verify with EXPLAIN ANALYZE and recall tests against an exact (index-less) query.

**Q1. What do `<->`, `<=>` and `<#>` mean?**

**A.** L2 (Euclidean) distance, cosine distance, and negative inner product. Lower is closer for all three; to get cosine similarity use `1 - (a <=> b)`.

**Q2. HNSW or IVFFlat in pgvector?**

**A.** HNSW gives better speed/recall and can be created before data exists but builds slower and uses more memory. IVFFlat builds faster and is smaller but needs data first and lists/probes tuning.

**Q3. What is the maximum dimension?**

**A.** A `vector` column supports up to 16,000 dimensions, but an index on it is limited to 2,000 dimensions; use `halfvec` (up to 4,000 indexed) or dimension reduction for bigger embeddings.

**Q4. Why choose pgvector over Pinecone?**

**A.** One system, transactional consistency, SQL joins/filters, easy backups, lower cost at small to medium scale. Pinecone wins on managed scaling for very large or spiky workloads.

**Q5. How would you scale pgvector to 50M vectors?**

**A.** Use HNSW with tuned `m`/`ef_construction`, give Postgres enough RAM so the index stays hot (`shared_buffers`, OS cache), use halfvec or binary quantisation to shrink memory, partition by tenant or time, add read replicas for queries, build indexes with `maintenance_work_mem` and parallel workers, use iterative scans for filtered queries, and keep an eye on vacuum and bloat. Benchmark recall vs latency; if the working set cannot fit in RAM or QPS is very high, consider a dedicated vector database.

## [144. pgvector Setup](../../ai-engineer-notes/05-vector-databases/144-pgvector-setup.md)

**Q. Tricky interview question**

**Q**: "You created an HNSW index with `vector_l2_ops`, but your query uses `<=>` (cosine). Queries work but are slow. Why?"

**A.** The planner only uses an index when the query operator matches the index operator class. `vector_l2_ops` serves `<->`, `vector_cosine_ops` serves `<=>`, `vector_ip_ops` serves `<#>`. A mismatch silently falls back to a sequential scan, so results are correct but slow. Check with `EXPLAIN` and rebuild the index with the right ops class.

**Q1. What is pgvector?**

**A.** A Postgres extension adding the `vector` type, distance operators and ANN indexes (HNSW, IVFFlat), so embeddings can be stored and searched with SQL.

**Q2. Which command enables it?**

**A.** `CREATE EXTENSION IF NOT EXISTS vector;` once per database. Managed services (RDS, Supabase, Neon, Cloud SQL) support it.

**Q3. Why must the column dimension match the model?**

**A.** The `vector(n)` type has a fixed length. Inserting a different length raises an error. Changing models means a new column or table and re-embedding everything.

**Q4. What are the three distance operators?**

**A.** `<->` L2 (Euclidean), `<=>` cosine distance, `<#>` negative inner product. Choose the one your embedding model is trained for (OpenAI embeddings are normalised, so cosine and inner product give the same ranking).

**Q5. How would you set up pgvector for 10 million vectors?**

**A.** Use HNSW, load data first and build the index after (raise `maintenance_work_mem` so the graph fits in memory), use a pool, consider `halfvec` to halve storage, partition by tenant/country, monitor recall with `hnsw.ef_search`, and put read replicas behind the search path.

## [145. pgvector Queries](../../ai-engineer-notes/05-vector-databases/145-pgvector-queries.md)

**Q. Tricky interview question**

**Q**: "Your query asks `LIMIT 10` with a selective filter but returns only 3 rows, even though 500 matching rows exist. Is the data corrupt?"

**A.** No. ANN indexes find the nearest `ef_search` candidates first (default 40), then the filter removes non-matching ones. If few candidates match, you get fewer than k rows. Fixes: increase `hnsw.ef_search`, enable iterative index scans (pgvector 0.8+), build partial indexes (`WHERE country='IN'`), or partition the table. Exact scans (no index) always return correct counts but are slow.

**Q1. Which operator is cosine distance?**

**A.** `<=>`. `<->` is L2 and `<#>` is negative inner product.

**Q2. How do you turn cosine distance into similarity?**

**A.** `1 - (embedding <=> q)`. Keep `ORDER BY embedding <=> q` so the index is usable.

**Q3. What does `hnsw.ef_search` control?**

**A.** Candidate list size during search. Higher means better recall but slower queries. Set per transaction with `SET LOCAL`.

**Q4. How do you verify an index is used?**

**A.** `EXPLAIN ANALYZE` the query and look for `Index Scan using ... hnsw`. A `Seq Scan` means the operator or LIMIT/ORDER BY shape prevents index use.

**Q5. How do you measure recall of the ANN index?**

**A.** Run the same queries with the index disabled (`SET enable_indexscan = off`) for exact results, compare the top-k ids with ANN results, and compute overlap. Tune `ef_search`/`m` until recall is acceptable (for example above 0.95).

## [146. pgvector vs Pinecone](../../ai-engineer-notes/05-vector-databases/146-pgvector-vs-pinecone.md)

**Q. Tricky interview question**

**Q**: "Pinecone benchmarks show lower latency than pgvector, yet your pgvector service is faster end to end. How?"

**A.** Benchmarks measure the vector call only. In a real request, Pinecone adds a network hop to another cloud/region and then you still need a second query to Postgres for the metadata/rows (or duplicate data). pgvector returns vectors and relational data in one local query with a transaction. For modest data sizes the removed hop beats raw ANN speed. At very large scale or high QPS, the ANN engine itself becomes the bottleneck and the result flips.

**Q1. What is the main difference?**

**A.** pgvector is an extension you self-operate inside Postgres; Pinecone is a managed vector-only service.

**Q2. Name one advantage of pgvector.**

**A.** Joins, ACID transactions and one system for all data, with no extra service cost.

**Q3. Name one advantage of Pinecone.**

**A.** Managed scaling, no index tuning or backups to run, strong performance at very large scale.

**Q4. How do metadata filters differ?**

**A.** In Pinecone, metadata filters are native in the query. In pgvector, they are SQL `WHERE`, which is more expressive but with HNSW is applied after candidates unless iterative scan or partial indexes are used.

**Q5. How would you migrate from pgvector to Pinecone with no downtime?**

**A.** Put a VectorStore interface in place, backfill Pinecone from Postgres in batches (`COPY`/cursor, upsert 100 per batch), dual-write new data, shadow-read from both and compare top-k overlap, then switch reads by feature flag, and finally remove the old path after a stable period.

## [147. Redis as Vector DB](../../ai-engineer-notes/05-vector-databases/147-redis-as-vector-db.md)

**Q. Tricky interview question**

**Q**: "Your semantic cache returned a wrong answer: 'HS code for cotton shirts' got the answer for 'HS code for silk shirts'. How do you prevent it?"

**A.** Embeddings of near-identical sentences are very close, so a loose threshold causes false hits. Fixes: (1) tighten the threshold (for example 0.03-0.05) and measure on labelled pairs, (2) put critical attributes into an exact TAG filter (material, country, year) and filter before KNN, (3) cache only after validating answer quality, (4) include a cheap reranker or LLM check for borderline distances, (5) version keys when the tariff schedule changes and use TTLs.

**Q1. Which Redis module gives vector search?**

**A.** RediSearch (Search and Query), included in Redis Stack and Redis 8.

**Q2. FLAT vs HNSW?**

**A.** FLAT is exact brute force (good for small sets), HNSW is approximate and fast for large sets with higher memory use.

**Q3. Why is Redis fast for vectors?**

**A.** Data and index are in RAM, and there is no disk or network hop to a separate service if Redis is local.

**Q4. Main drawback?**

**A.** RAM cost. 1M vectors x 1536 dims x 4 bytes is about 6 GB plus HNSW links, much costlier than disk storage. Persistence is configurable but not the main design goal.

**Q5. How would you design a semantic cache at scale?**

**A.** Embed the query, KNN(1) with a tuned distance threshold plus exact TAG filters, TTL per entry, a namespace per prompt/model version, hit-rate metrics, a fallback to the LLM on any Redis error, and an eviction policy (`allkeys-lru`).

## [148. MongoDB Atlas Vector Search](../../ai-engineer-notes/05-vector-databases/148-mongodb-atlas-vector-search.md)

**Q. Tricky interview question**

**Q**: "You inserted documents but `$vectorSearch` returns nothing, with no error. Why?"

**A.** Atlas Search indexes are built asynchronously, so a new index (or freshly added documents) may not be searchable yet, and status must be `READY`. Other causes: wrong index name or `path`, a vector length that differs from `numDimensions` (such documents are skipped), or a filter that matches nothing. Check `list_search_indexes()`, document vector lengths, and try without a filter.

**Q1. Which stage performs vector search?**

**A.** `$vectorSearch` in an aggregation pipeline (it must be the first stage).

**Q2. Which similarity functions exist?**

**A.** `cosine`, `euclidean` and `dotProduct`.

**Q3. What is `numCandidates`?**

**A.** How many approximate neighbours the engine examines before returning `limit` results. Higher means better recall and more latency.

**Q4. How is it different from pgvector?**

**A.** Documents are flexible JSON, vector indexing runs in the separate Atlas Search process (`mongot`) with eventual consistency, and scaling uses dedicated search nodes. pgvector offers SQL joins and transactional consistency.

**Q5. How do you keep embeddings in sync when text changes?**

**A.** Use a change stream or an ingestion service: on update, re-embed only if the text hash changed, then `$set` the new vector. Atlas also offers automated embedding for some tiers, but explicit control with a content hash is portable and cheap.

## [149. Elasticsearch Vector Search](../../ai-engineer-notes/05-vector-databases/149-elasticsearch-vector-search.md)

**Q. Tricky interview question**

**Q**: "Hybrid results look strange: BM25 scores are around 12 while kNN scores are between 0 and 1, so keyword hits always win. What do you do?"

**A.** Scores from different scorers are not on the same scale. Use `boost` to weight them, normalise scores, or better use Reciprocal Rank Fusion (RRF), which merges by rank instead of raw score and is available in Elasticsearch's retriever API. RRF avoids hand-tuned weights and is robust when score distributions differ.

**Q1. Which field type stores embeddings?**

**A.** `dense_vector`.

**Q2. What does `index: true` do for it?**

**A.** Builds an HNSW structure so `knn` search is approximate and fast; without it you can only brute-force with `script_score`.

**Q3. kNN `k` vs `num_candidates`?**

**A.** `k` is results returned; `num_candidates` is candidates examined per shard. Larger values improve recall at higher cost.

**Q4. Why choose Elasticsearch for vectors?**

**A.** Hybrid keyword plus vector search, rich filters, aggregations, and mature operations when it is already deployed.

**Q5. How do you reduce memory for large vector indices?**

**A.** Use quantized index types (`int8_hnsw`, `int4_hnsw`, or binary quantization in newer versions), lower dimensions, fewer shards or replicas, and keep vectors out of `_source` using `excludes` in mappings.

## [150. Choosing Right Vector DB](../../ai-engineer-notes/05-vector-databases/150-choosing-right-vector-db.md)

**Q. Tricky interview question**

**Q**: "Your CTO says 'use the fastest vector DB'. How do you respond?"

**A.** Fastest at what? ANN speed alone rarely dominates end-to-end latency, because the LLM call takes seconds and the vector query takes milliseconds. Choose on total cost, recall under your filters, operational burden, security and team skills. A 5 ms versus 15 ms difference is irrelevant next to a 2-second generation, while an extra service to run is a permanent cost. Benchmark with real data and pick the simplest option that meets the SLA.

**Q1. Name four factors for choosing a vector DB.**

**A.** Scale (vector count), latency/QPS, filtering and hybrid needs, and operational/cost constraints.

**Q2. When is pgvector enough?**

**A.** Up to roughly tens of millions of vectors, moderate QPS, and when you already run Postgres and need joins and transactions.

**Q3. Why test with your own data?**

**A.** Recall and latency depend on embedding distribution, dimension, filters and hardware. Public benchmarks seldom match your workload.

**Q4. What is vendor lock-in here and how do you reduce it?**

**A.** Proprietary APIs make switching costly. Use an adapter interface or LangChain's VectorStore, keep raw text and metadata in your own database, and store the embedding model name/version so you can re-embed.

**Q5. Design the evaluation plan for choosing between pgvector and Qdrant.**

**A.** Take 100K to 1M real documents and 200 labelled queries. Build the same HNSW parameters. Measure recall@10 against exact search, p50/p95/p99 latency at target QPS, filter-heavy query behaviour, ingestion speed, memory, backup/restore, and monthly cost at 12-month volume. Score with weights agreed by stakeholders, then decide and record the reasoning.

## [151. Vector DB Indexing Strategy](../../ai-engineer-notes/05-vector-databases/151-vector-db-indexing-strategy.md)

**Q. Tricky interview question**

**Q**: "HNSW gives 99 percent recall in tests, but in production with a strict metadata filter it drops to 60 percent. Why?"

**A.** HNSW is built over all vectors without knowing your filter. Filtering after the graph walk discards many candidates, so fewer than k valid results remain, and the filtered subgraph may be poorly connected. Solutions: engines with filter-aware traversal (Qdrant, Weaviate, Elasticsearch filtered kNN), larger `ef_search`, iterative scans (pgvector 0.8), partial indexes or partitions per frequent filter value (tenant, country), or fall back to exact scan when the filter is very selective.

**Q1. What is the difference between exact and approximate search?**

**A.** Exact (FLAT) checks every vector and gives 100 percent recall. Approximate indexes check a subset and give faster answers with a small recall loss.

**Q2. What does `nprobe` mean in IVF?**

**A.** How many clusters are scanned per query. More probes means higher recall and higher latency.

**Q3. Name the main HNSW parameters.**

**A.** `m` (links per node, memory and recall), `ef_construction` (build quality), `ef_search` (query-time candidates).

**Q4. HNSW vs IVF trade-off?**

**A.** HNSW is faster and has better recall at the cost of memory and slower builds; IVF uses less memory, builds quickly and pairs well with quantization, but needs training and tuning `nprobe`.

**Q5. How do you index 500M vectors on limited RAM?**

**A.** Use IVF-PQ or DiskANN-style disk-based indexes, scalar or binary quantization with re-scoring on full vectors, shard across nodes, and keep full-precision vectors on SSD. Validate recall at each step against a held-out exact baseline.

## [152. Hybrid Search Setup](../../ai-engineer-notes/05-vector-databases/152-hybrid-search-setup.md)

**Q. Tricky interview question**

**Q**: "Hybrid search gave worse results than pure vector search on your evaluation. What could be wrong?"

**A.** Possible causes: (1) the keyword side uses a poor analyzer (stemming or language mismatch, for example Hindi text with an English config), (2) fusion weights over-favour noisy keyword hits, (3) stop-word-heavy natural-language queries produce garbage BM25 matches, (4) the keyword and vector indexes are out of sync, (5) the evaluation set contains only paraphrase queries where vectors already excel. Diagnose by evaluating each retriever separately (recall@k), then the fusion; tune weights or use query routing: identifiers go to keyword, long questions go to vector-heavy.

**Q1. What is hybrid search?**

**A.** Combining keyword and vector retrieval and merging their results.

**Q2. What is RRF?**

**A.** Reciprocal Rank Fusion: each document gets the sum of 1/(k + rank) across result lists; k is usually 60. It needs no score normalisation.

**Q3. Why is BM25 still useful with embeddings?**

**A.** Exact terms, codes, names and rare words match precisely; embeddings can blur them.

**Q4. Where can you run hybrid search?**

**A.** Postgres (tsvector + pgvector), Elasticsearch/OpenSearch, Weaviate, Qdrant (sparse + dense), Pinecone (sparse-dense), or in application code with LangChain's EnsembleRetriever.

**Q5. How would you evaluate and tune hybrid search?**

**A.** Build 100-300 labelled queries with relevant ids, compute recall@k and MRR for keyword-only, vector-only and hybrid, sweep fusion weight and `k`, segment by query type (identifier vs question), and add a reranker if the top-20 contains the answer but the top-5 does not.

## [153. Vector DB Performance](../../ai-engineer-notes/05-vector-databases/153-vector-db-performance.md)

**Q. Tricky interview question**

**Q**: "Single-query latency is 8 ms, but under 200 concurrent users p99 reaches 3 seconds. Why, and what do you check?"

**A.** Latency under load is dominated by queuing, not by the index. Check: connection pool size (requests wait for a free connection), CPU saturation (HNSW search is CPU-bound, so QPS is limited by cores), memory (index not fully in RAM causes disk reads), synchronous code blocking the event loop in the API, and lock contention during writes or index builds. Fixes: bigger pool with a limit, read replicas, caching, batching embeddings, async clients, and separating ingestion from query nodes.

**Q1. What is p95 latency?**

**A.** 95 percent of requests finish faster than this value. It reflects typical worst-case user experience better than the average.

**Q2. What is recall@k?**

**A.** The fraction of the true top-k neighbours (from exact search) that the ANN index returned.

**Q3. Which knob trades recall for speed in HNSW?**

**A.** `ef_search` at query time (and `m`/`ef_construction` at build time).

**Q4. Why keep the index in RAM?**

**A.** ANN graph walks do random access; reading from disk makes each hop slow and p99 explodes.

**Q5. How do you scale a vector DB to 10x traffic?**

**A.** First cache and cut work (embedding cache, smaller k). Then add read replicas or shards, increase pool limits, use quantization to fit RAM, batch writes, separate ingestion from serving, and verify recall at each step with the benchmark set.

## [154. Vector DB Cost Optimization](../../ai-engineer-notes/05-vector-databases/154-vector-db-cost-optimization.md)

**Q. Tricky interview question**

**Q**: "You cut vector storage 8x with binary quantization and search got much faster, yet answer quality dropped. How do you keep the savings?"

**A.** Binary or int8 codes lose precision, so ranking is noisier. Use two-stage retrieval: search the compact index for a wide candidate set (for example top 100 with `oversampling`), then rescore those candidates with the original full-precision vectors (kept on cheap disk) and return the top k. This usually recovers most recall while memory stays small. Also validate on labelled queries, and consider a modest reduction (int8, or fewer dimensions) rather than binary if the data is subtle.

**Q1. What drives vector storage size?**

**A.** Number of vectors x dimensions x bytes per value, plus index overhead.

**Q2. How can you reduce dimensions?**

**A.** `text-embedding-3-*` models accept a `dimensions` parameter that returns a shortened embedding with modest quality loss. Other options are PCA or Matryoshka-trained models.

**Q3. Why store a content hash?**

**A.** To detect unchanged chunks and skip embedding them again, saving API cost.

**Q4. What is quantization?**

**A.** Storing numbers with fewer bits (float16, int8, binary) to reduce memory and speed up distance computation, usually with some recall loss.

**Q5. Give a full cost-reduction plan for a RAG system.**

**A.** Dedupe and clean content; chunk sensibly; reduce dimensions or quantize with rescoring; incremental embedding by hash; cache query embeddings and final answers; set k and score threshold to limit LLM tokens; route simple queries to a cheaper LLM; tier cold data; monitor cost per query and recall together so savings never silently hurt quality.

## [155. Vector DB Best Practices](../../ai-engineer-notes/05-vector-databases/155-vector-db-best-practices.md)

**Q. Tricky interview question**

**Q**: "A customer invokes their right to erasure. You delete their rows from Postgres, but they say their data still appears in AI answers. What did you miss?"

**A.** Copies live in many places: the vector store (embeddings and the text payload), caches (semantic cache, embedding cache, answer cache), search indexes, backups, logs and traces, and possibly fine-tuning data. Embeddings can leak content, so they count as personal data. A correct design tags every record with `tenant_id`/`subject_id`, deletes by filter in the vector DB, flushes caches by tag, expires logs, and documents backup retention. Test it: after deletion, query for the person's content and confirm that nothing returns.

**Q1. Why store the embedding model name with each vector?**

**A.** Vectors from different models are not comparable. The name lets you detect mixing and plan migrations.

**Q2. Why deterministic ids?**

**A.** Re-ingestion becomes an idempotent upsert, avoiding duplicates and enabling updates and deletes by id.

**Q3. How do you handle document updates?**

**A.** Compare content hashes, re-embed changed chunks, upsert by id, and delete chunks that no longer exist for that source (or mark them superseded).

**Q4. How do you secure a multi-tenant vector DB?**

**A.** Enforce tenant filters server-side from auth claims, use namespaces or separate collections for strict isolation, least-privilege credentials, encryption in transit and at rest, and audit logs.

**Q5. How do you detect quality regression after changes?**

**A.** Maintain a labelled evaluation set with expected sources, run recall@k and MRR in CI on every change to chunking, model or index, alert on drops, and sample production queries for human review. Keep the old index until the new one passes.
