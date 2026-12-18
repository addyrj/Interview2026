# Embeddings Q&A

## Important scenario Q&A

**Q. Retrieval quality drops after an embedding upgrade. What do you compare?**

**A.** Verify query and indexed vectors use the same model. Re-embed into a separate index and compare recall and latency on identical fixtures.

## [101. What are Embeddings](../../ai-engineer-notes/04-embeddings/101-what-are-embeddings.md)

**Q. Tricky interview question**

**Q**: "Your tariff search works great for English queries, but Hindi queries return wrong results even though the documents are also in Hindi. What's wrong?"

**A.** The embedding model choice. `text-embedding-3-small` is primarily trained on English — it creates much weaker semantic representations for Hindi. The vectors for Hindi words don't cluster meaningfully. Solutions: (1) Use `multilingual-e5-large` (Hugging Face) — specifically trained on 100+ languages for cross-lingual similarity. (2) Use `text-embedding-3-large` which has better multilingual coverage. (3) Translate Hindi queries to English before embedding (extra latency). (4) For production multilingual apps, benchmark embedding models with your actual data before choosing.

**Q1. What dimensions are used for OpenAI embeddings and can you change them?**

**A.** `text-embedding-3-small`: 1536 dimensions (default) or smaller via `dimensions` parameter (min 256). `text-embedding-3-large`: 3072 dimensions. Smaller dimensions = faster search, less storage, slightly lower quality. The `dimensions` parameter truncates the vector using Matryoshka Representation Learning — a special training technique where shorter prefixes of the full vector remain semantically meaningful.

**Q2. What is cosine similarity and why is it preferred over Euclidean distance for embeddings?**

**A.** Cosine similarity measures the angle between two vectors — range [-1, 1]. It's length-invariant — a short document and a long document with the same meaning have similar cosine similarity. Euclidean distance is magnitude-sensitive — longer documents generate larger vectors, so distance is biased. For embeddings that may come from documents of varying lengths, cosine similarity is more reliable.

**Q3. What is the difference between `embed_query` and `embed_documents` in LangChain?**

**A.** For some embedding models (like E5, BGE), the document and query are prefixed differently — "passage: " for documents, "query: " for queries — to optimize retrieval. LangChain's `embed_query` and `embed_documents` handle this automatically. For OpenAI, the same prefix is used for both, so the methods behave identically. Always use the right method to ensure optimal retrieval performance with asymmetric models.

**Q4. What is embedding drift and why does it matter in production?**

**A.** Embedding drift occurs when OpenAI (or another provider) updates their embedding model — the new model produces different vectors for the same text. If you update your embedding model without re-indexing all your documents, your queries (embedded with the new model) won't match your indexed documents (embedded with the old model) — search quality degrades silently. Solution: version your embeddings, test new models before switching, re-index all documents when changing models.

**Q5. How would you embed 10 million tariff document chunks efficiently and cost-effectively?**

**A.** (1) Use OpenAI Batch API — 50% cheaper than real-time API, rate limit much higher. (2) Process in parallel — `asyncio.gather` with multiple batch requests. (3) Use `text-embedding-3-small` not `large` — 5x cheaper, nearly same quality for retrieval. (4) Deduplicate before embedding — many tariff docs repeat the same regulations. (5) Cache embeddings in Redis — identical text chunks won't need re-embedding. Estimate: 10M chunks × 200 tokens = 2B tokens × $0.02/1M = **$40 total** for small model.

## [102. Why Embeddings Work](../../ai-engineer-notes/04-embeddings/102-why-embeddings-work.md)

**Q. Tricky interview question**

**Q**: "Why do 'The movie was good' and 'The movie was not good' often have very high cosine similarity, and why can that hurt a classifier?"

**A.** Embeddings are trained on context overlap and topical similarity; both sentences share the same words, topic and structure, so vectors are close even though the sentiment is opposite. Negation is a subtle signal. For tasks sensitive to polarity, use a cross-encoder/reranker or an LLM to check the final candidates, fine-tune the embedding on polarity-aware pairs, or combine embeddings with keyword/rule checks.

**Q1. What is the distributional hypothesis?**

**A.** Words used in similar contexts have similar meanings; the basis for learning embeddings.

**Q2. What is cosine similarity?**

**A.** The cosine of the angle between two vectors; 1 means same direction (very similar), 0 unrelated, -1 opposite. It ignores vector length.

**Q3. How are modern text embeddings trained?**

**A.** Transformer encoders trained with contrastive learning: matching pairs (query-passage, paraphrases) are pulled together, in-batch negatives are pushed apart.

**Q4. Why do embeddings find synonyms keyword search misses?**

**A.** They compare meaning-in-context, not spelling, so "cans" near "headphones" can match.

**Q5. What are the limits of embeddings?**

**A.** Weak on negation, exact identifiers (codes, SKUs), numbers and rare jargon; domain mismatch; fixed context length; language bias. Mitigate with hybrid search (BM25 + vectors), reranking, domain fine-tuning and evaluation on your own data.

## [103. Vector Space — Visual Explanation](../../ai-engineer-notes/04-embeddings/103-vector-space-visual-explanation.md)

**Q. Tricky interview question**

**Q**: "In a 1536-dimensional space, why do all points seem about equally far from each other, and does that break similarity search?"

**A.** This is the "curse of dimensionality": in very high dimensions, distances concentrate, so the gap between the nearest and farthest neighbour shrinks for random data. Embeddings from trained models are not random: they lie on a much lower-dimensional manifold, so meaningful differences still exist and cosine search works well. But it explains why normalisation, good models, approximate nearest-neighbour indexes (HNSW) and reranking are used, and why raw Euclidean distance on unnormalised vectors can mislead.

**Q1. What is a vector?**

**A.** An ordered list of numbers; here, the coordinates of a text in embedding space.

**Q2. Cosine similarity vs Euclidean distance?**

**A.** Cosine measures the angle (direction), ignoring length; Euclidean measures straight-line distance. For normalised vectors they give the same ranking.

**Q3. Why normalise embeddings?**

**A.** Makes dot product equal cosine similarity, which is faster to compute and makes scores comparable.

**Q4. How can you visualise embeddings?**

**A.** Reduce dimensions with PCA, t-SNE or UMAP and scatter-plot; colour by label to see clusters.

**Q5. What is approximate nearest neighbour (ANN) search and why is it needed?**

**A.** Exact search compares the query to every vector (O(N)). ANN indexes like HNSW or IVF trade a little recall for big speed gains, enabling millisecond search over millions of vectors; tune recall vs latency, and measure recall against brute force on a sample.

## [104. Cosine Similarity — Complete Guide](../../ai-engineer-notes/04-embeddings/104-cosine-similarity.md)

**Q. Tricky interview question**

**Q**: "Your tariff search returns cosine score 0.78 for a correct HS code and 0.76 for a wrong one. Is a threshold of 0.75 safe?"

**A.** No. Cosine scores are not calibrated probabilities. The absolute range depends on the model (OpenAI v3 models rarely give scores above 0.9 even for near duplicates, other models differ). Close scores mean the embedding cannot separate the two codes. Use a re-ranker (cross-encoder) or LLM for the final decision, and set thresholds by evaluating on labelled queries, not by guessing.

**Q1. What range does cosine similarity have?**

**A.** -1 to 1. For most text embedding models real scores fall between about 0 and 1.

**Q2. Why is cosine preferred over Euclidean for text?**

**A.** It ignores vector length, which is often noise (text length, frequency). Direction carries the meaning.

**Q3. If vectors are normalised, what is the relation between cosine and dot product?**

**A.** They are identical. OpenAI embeddings are normalised to length 1, so a dot product (faster) gives the same ranking as cosine.

**Q4. How do cosine similarity and cosine distance relate, and how do vector DBs expose them?**

**A.** distance = 1 - similarity. Many DBs (Chroma, pgvector `<=>`) return distance where lower is better. Always check docs before sorting or thresholding.

**Q5. Cosine search over 50 million vectors is slow. What do you do?**

**A.** Use approximate nearest neighbour indexes (HNSW, IVF) instead of brute force; normalise vectors so inner product can be used; reduce dimensions (e.g. `dimensions=512` for OpenAI v3) and optionally quantise. Accept small recall loss and measure it.

## [105. Euclidean Distance — Complete Guide](../../ai-engineer-notes/04-embeddings/105-euclidean-distance.md)

**Q. Tricky interview question**

**Q**: "Same OpenAI embeddings, but FAISS L2 and cosine give the same top-5 order. Why?"

**A.** OpenAI embeddings have length 1. For unit vectors, ||a-b||^2 = 2 - 2cos(a,b), a monotonic decreasing function of cosine, so the ranking is identical. They differ only if vectors are not normalised (e.g. some sentence-transformer models or after averaging vectors).

**Q1. What is Euclidean distance?**

**A.** The straight-line (L2) distance: sqrt of the sum of squared differences.

**Q2. Does smaller or larger mean more similar?**

**A.** Smaller. 0 means identical vectors.

**Q3. When would you pick Euclidean over cosine?**

**A.** When magnitude is meaningful, for clustering with k-means, or when the index/library is built for L2 (FAISS flat L2).

**Q4. Why do ANN libraries use squared L2?**

**A.** It avoids the sqrt, which is costly and does not change the ranking.

**Q5. Why can Euclidean distance degrade in very high dimensions?**

**A.** "Curse of dimensionality": distances concentrate, so nearest and farthest points look almost equally far. Mitigate with normalisation, dimensionality reduction, and good embedding models, then verify with recall tests.

## [106. Dot Product Similarity — Complete Guide](../../ai-engineer-notes/04-embeddings/106-dot-product-similarity.md)

**Q. Tricky interview question**

**Q**: "Why does pgvector have three operators (`<->`, `<#>`, `<=>`) and why does `<#>` return negative numbers?"

**A.** `<->` is L2 distance, `<=>` cosine distance, `<#>` the **negative** inner product. Postgres index scans only return results in ascending order, so pgvector negates the inner product so that "smaller is better" like the other operators. Multiply by -1 to get the real dot product.

**Q1. What is the dot product of two vectors?**

**A.** The sum of the element-wise products. Larger means more aligned and/or longer.

**Q2. How does it relate to cosine similarity?**

**A.** cosine = dot / (|a||b|). For unit vectors both are equal.

**Q3. Why do many systems normalise embeddings and use dot product?**

**A.** Normalising once at write time removes norm computation at query time, and dot product maps to fast BLAS/GPU matrix multiplication.

**Q4. When is magnitude information useful?**

**A.** In recommendation or models trained with inner product, where bigger norm means popularity/confidence. Normalising would throw that away.

**Q5. How do you choose a metric when a model card does not say?**

**A.** Test on a labelled query set: compute recall@k for cosine, dot, and L2. For normalised outputs they agree, so choose dot for speed. For un-normalised outputs, prefer the metric used in the model's training or benchmark.

## [107. OpenAI Embeddings API — Complete Guide](../../ai-engineer-notes/04-embeddings/107-openai-embeddings-api.md)

**Q. Tricky interview question**

**Q**: "You embedded 1M documents with `text-embedding-ada-002` last year. Now you want `text-embedding-3-small` for queries only, to save money. Will it work?"

**A.** No. Each model has its own vector space; vectors from different models cannot be compared even if dimensions match (or are shortened to match). You must re-embed the whole corpus with the new model (about 1M x avg tokens x $0.02/1M), or keep the old model for queries. Plan model versioning and store the model name in metadata.

**Q1. What does the Embeddings API return?**

**A.** A list `data` where each item has `embedding` (floats), `index`, plus `usage` token counts.

**Q2. How many inputs and tokens can one request take?**

**A.** Up to 2048 input strings, each up to 8191 tokens (and a total token cap per request, so batch moderately).

**Q3. How do you handle rate limits?**

**A.** Batch inputs, limit concurrency with a semaphore, retry with exponential backoff and jitter on `RateLimitError`, and use the Batch API for offline bulk jobs.

**Q4. What is the `dimensions` parameter?**

**A.** Only for v3 models. It returns a shortened vector (e.g. 256 or 512) with small quality loss, saving storage and search time.

**Q5. Design embedding ingestion for 10M documents.**

**A.** Chunk with tiktoken, dedupe by content hash, check cache, batch 500-1000 per request, run N workers with backoff, write vectors + model name + hash to the vector DB in bulk, make the job idempotent and resumable (store progress), and use the Batch API (50% cheaper, 24h) for non-urgent loads.

## [108. text-embedding-3-small vs large — Complete Guide](../../ai-engineer-notes/04-embeddings/108-text-embedding-3-small-vs-large.md)

**Q. Tricky interview question**

**Q**: "Large at 256 dimensions beat ada-002 at 1536 on MTEB. Why does that matter for cost?"

**A.** Matryoshka-style training puts the most important information in the first dimensions, so you can shorten vectors with little loss. A 256-d large vector is 6x smaller than 1536-d: 6x less memory and faster search, with accuracy still above old models. You pay the same embedding API price (per token, not per dimension), but you save on vector DB RAM and latency.

**Q1. Which is cheaper, small or large?**

**A.** Small: about $0.02 vs $0.13 per 1M tokens.

**Q2. Default dimensions of each?**

**A.** Small 1536, large 3072.

**Q3. How do you reduce vector size?**

**A.** Pass `dimensions=N` in the API call (e.g. 512, 1024). The vector is shortened and renormalised by the service.

**Q4. Can you switch models without re-embedding?**

**A.** No. Different vector spaces; re-embed the corpus. Do a blue/green migration: build a new index, compare, then switch.

**Q5. How do you decide between them for a multilingual tariff corpus?**

**A.** Build a labelled set in each language, measure recall@k and MRR for small, large, and large with reduced dims. Compute total cost = embedding + storage + search latency. Choose the cheapest configuration meeting target recall, and monitor over time for drift.

## [109. Embedding Dimensions — Complete Guide](../../ai-engineer-notes/04-embeddings/109-embedding-dimensions.md)

**Q. Tricky interview question**

**Q**: "You reduced vectors from 3072 to 256 by slicing `vec[:256]` and search got worse than expected. Why?"

**A.** The sliced vector is no longer unit length, so cosine/dot comparisons are skewed, and the vector may differ from what the API's `dimensions=256` produces (which renormalises). Re-normalise after slicing. Also verify that the model supports Matryoshka truncation; for ordinary models, cutting dims loses arbitrary information.

**Q1. What does "1536 dimensions" mean?**

**A.** Each embedding has 1536 floating point numbers.

**Q2. Do all vectors in an index need the same dimension?**

**A.** Yes. Distance metrics require equal lengths and DB columns are fixed.

**Q3. How much memory do 1M vectors of 768 d need in float32?**

**A.** 1M x 768 x 4 bytes = about 2.9 GB, plus index overhead.

**Q4. What are ways to reduce memory?**

**A.** Smaller dims (Matryoshka), lower precision (float16, int8, binary quantisation), and product quantisation in the index.

**Q5. How would you choose dimension for 500M vectors with a latency budget of 50 ms?**

**A.** Do capacity math (500M x d x bytes), eval recall for several d and quantisation levels, use HNSW or IVF-PQ with sharding, retrieve more candidates at low d then rerank with full vectors or a cross-encoder. Pick the cheapest config that meets recall and latency.

## [110. Anthropic Embeddings — Complete Guide](../../ai-engineer-notes/04-embeddings/110-anthropic-embeddings.md)

**Q. Tricky interview question**

**Q**: "We use Claude for generation. Is it a problem to use OpenAI embeddings for retrieval?"

**A.** No. Embeddings and generation are independent: retrieval only needs consistent vectors, then retrieved text (not vectors) goes into Claude's prompt. The trade-offs are operational: two vendors, two keys, two privacy reviews, and data leaves your network to both. Pick the embedding model by retrieval quality on your eval set, price, and latency.

**Q1. Does Anthropic provide an embeddings API?**

**A.** No. Anthropic recommends Voyage AI.

**Q2. What is `input_type` in Voyage?**

**A.** "query" or "document"; it tells the model how to encode the text, improving retrieval.

**Q3. Can query vectors from Voyage be compared with OpenAI document vectors?**

**A.** No. Different vector spaces. Use one model for both sides.

**Q4. What dimensions does `voyage-3` produce?**

**A.** 1024 by default (check the docs; some Voyage models support multiple output dimensions).

**Q5. Design a Claude-based RAG with Voyage for a privacy-sensitive company.**

**A.** Chunk and embed with Voyage (check their data retention terms) or a local model if data cannot leave; store vectors in your own DB; retrieve top-k; rerank; send only the necessary chunks to Claude; log token usage; add citations and a refusal path when no chunk is relevant; version the embedding model name in metadata.

## [111. Cohere Embeddings — Complete Guide](../../ai-engineer-notes/04-embeddings/111-cohere-embeddings.md)

**Q. Tricky interview question**

**Q**: "Hindi queries retrieve English documents poorly with your English-only model. What are your options and trade-offs?"

**A.** (1) Translate queries to English with a small LLM first: adds latency and cost per request, translation errors. (2) Use a multilingual embedding model (Cohere multilingual, multilingual-e5, OpenAI v3 large) so both languages share a space: no extra call, but test per-language recall. (3) Embed documents in both languages: doubles storage. Evaluate each with a labelled Hindi/English set; usually (2) wins on simplicity.

**Q1. What is `input_type` for?**

**A.** It tells the model if the text is a document, query, or for classification/clustering, so it encodes appropriately.

**Q2. Name Cohere's multilingual embedding model.**

**A.** `embed-multilingual-v3.0` (and `embed-v4.0`, which is also multilingual).

**Q3. What are `embedding_types`?**

**A.** The numeric format returned: `float`, `int8`, `uint8`, `binary`, `ubinary`. Smaller types save storage.

**Q4. Why add a reranker after embeddings?**

**A.** Embedding search is fast but approximate. A cross-encoder reranker reads query and document together to reorder the top-k, raising precision.

**Q5. How would you cut vector storage 8x with minimal loss?**

**A.** Request `int8` (4x) or `binary` (32x) embeddings; search compressed vectors for candidates and rescore the top few hundred with float vectors. Measure recall@k before and after.

## [112. Sentence Transformers (local embeddings) — Complete Guide](../../ai-engineer-notes/04-embeddings/112-sentence-transformers-local-embeddings.md)

**Q. Tricky interview question**

**Q**: "Your local model gives great results in a notebook but your FastAPI service is slow under load. Why and how to fix?"

**A.** Likely causes: model loaded per request; blocking `encode` stalls the event loop; batch size of 1 wastes the GPU; multiple workers each load a copy and exhaust memory. Fixes: load once in lifespan, run encode in a thread or a dedicated worker, use dynamic micro-batching (collect requests for ~10 ms and encode together), limit workers per GPU, and consider ONNX/quantised models or a dedicated server such as Text Embeddings Inference.

**Q1. What does `model.encode` return?**

**A.** A numpy array of shape (n_texts, dimension), or a tensor if requested.

**Q2. Name a small, fast local model and its dimension.**

**A.** `all-MiniLM-L6-v2`, 384 dimensions.

**Q3. Why pass `normalize_embeddings=True`?**

**A.** Makes vectors unit length so a dot product equals cosine similarity.

**Q4. Cloud API or local model: how to choose?**

**A.** Local if privacy, steady high volume, or offline needs; API if you want top quality quickly, low ops, and bursty volume. Compare on your eval data.

**Q5. How would you serve local embeddings for 500 requests/second?**

**A.** GPU instances with a dedicated embedding server (e.g. Hugging Face TEI or Triton), dynamic batching, FP16/ONNX, autoscaling on queue length, warm model loading, and a cache for repeated queries.

## [113. Hugging Face Embeddings — Complete Guide](../../ai-engineer-notes/04-embeddings/113-hugging-face-embeddings.md)

**Q. Tricky interview question**

**Q**: "Model A scores higher than model B on MTEB, but B performs better on your tariff data. Is the benchmark wrong?"

**A.** No. MTEB is an average over many tasks and mostly general English text; your task is domain-specific (HS codes, legal wording, multilingual short queries). Also the model might be trained on the benchmark data (leakage). Always build a domain eval set and choose by recall@k, latency, size and licence.

**Q1. What is MTEB?**

**A.** Massive Text Embedding Benchmark, a leaderboard comparing embedding models on retrieval, clustering, classification, and more.

**Q2. What is mean pooling?**

**A.** Averaging the token vectors (excluding padding) to get one sentence vector.

**Q3. What is Text Embeddings Inference (TEI)?**

**A.** A fast Rust-based server from Hugging Face that serves embedding models with dynamic batching.

**Q4. Why do some models need prefixes?**

**A.** They were trained with task prefixes (e.g. "query:" / "passage:"), so omitting them moves the input off-distribution.

**Q5. How would you fine-tune an embedding model for tariff search?**

**A.** Build (query, positive HS description, hard negative) triples from past classifications, fine-tune with contrastive loss (MultipleNegativesRankingLoss in sentence-transformers), evaluate recall@k against the base model on a held-out set, and version the model; then re-embed the whole corpus.

## [114. Embedding Cost Optimization — Complete Guide](../../ai-engineer-notes/04-embeddings/114-embedding-cost-optimization.md)

**Q. Tricky interview question**

**Q**: "Embedding bill is only $50 a month, yet finance says the retrieval system is expensive. Where is the money?"

**A.** Embedding API cost is the small part. Vector DB memory (dimensions x count x replicas), LLM generation tokens for retrieved context, rerankers, and engineering time dominate. Fix by reducing dimensions/quantising, retrieving fewer but better chunks (rerank), caching answers, and using smaller LLMs for simple queries.

**Q1. Are embedding output tokens billed?**

**A.** No. Only input tokens.

**Q2. What is the simplest big saving?**

**A.** Do not re-embed unchanged text (content hash cache).

**Q3. How does the Batch API help?**

**A.** Asynchronous jobs complete within 24 hours at 50% lower price, ideal for backfills.

**Q4. How do dimensions affect cost?**

**A.** Not the API price, but vector DB storage/RAM and query speed.

**Q5. Plan a migration from ada-002 to text-embedding-3-small for 200M tokens.**

**A.** Cost is 200M x $0.02/1M = $4 (or $2 via Batch). The real work: build a parallel index, run both on an eval set, dual-read during rollout, then switch and delete the old index. Store model names in metadata; keep rollback until metrics are stable.

## [115. Embedding Caching — Complete Guide](../../ai-engineer-notes/04-embeddings/115-embedding-caching.md)

**Q. Tricky interview question**

**Q**: "After a model upgrade your search quality suddenly dropped, but nothing in the code changed except the model name. The cache is suspected. Why?"

**A.** The cache key did not include the model name, so old vectors from the previous model were still served for repeated texts while new texts got vectors from the new model. The index then mixes two vector spaces, so cosine scores are meaningless. Fix: include model+dims in the key (or namespace), flush the cache, and re-embed the entire corpus.

**Q1. What should the cache key contain?**

**A.** Hash of the text plus model name and dimensions.

**Q2. Where can you store the cache?**

**A.** Memory (fastest, lost on restart), Redis (shared, TTL), disk/SQLite (persistent), or the vector DB metadata.

**Q3. Why batch the misses?**

**A.** Fewer API calls, lower latency, fewer rate limit problems.

**Q4. How do you measure its value?**

**A.** Hit rate, dollars saved (hits x avg tokens x price), and p95 latency before/after.

**Q5. How would you cache query embeddings safely for user-specific data?**

**A.** Query embeddings are derived from the text only, so sharing by text hash is fine unless the text contains PII. Hash keys avoid storing raw text, set TTLs, scope by tenant if the policy requires it, and encrypt Redis at rest. For privacy rules (GDPR) provide deletion by tenant or text hash.

## [116. Batch Embedding — Complete Guide](../../ai-engineer-notes/04-embeddings/116-batch-embedding.md)

**Q. Tricky interview question**

**Q**: "Your batch job embedded 1M rows, but 3,000 vectors are attached to the wrong documents. What went wrong?"

**A.** Results were matched by arrival order instead of by `index`/ID. With concurrency, batches finish out of order; also within a response you should sort by `data[i].index`. Another cause: dropping empty or failed texts shifts the list. Fix: carry stable IDs with every text, write results by ID, validate counts (`len(vectors) == len(texts)`), and run a spot check by re-embedding samples.

**Q1. Max inputs per OpenAI embeddings request?**

**A.** 2048 inputs, each up to 8191 tokens (and a total token limit per request).

**Q2. Why is batching faster?**

**A.** Fewer network round trips and better hardware utilisation.

**Q3. What is the Batch API trade-off?**

**A.** 50% cheaper, higher rate limits, but results within up to 24 hours; not for real-time.

**Q4. How do you avoid rate-limit failures?**

**A.** Bounded concurrency, backoff with jitter, respect `Retry-After`, and spread load.

**Q5. Design a resumable pipeline for 100M documents.**

**A.** Shard data by ID range; a queue of shard tasks; workers embed batches and bulk-upsert (id, vector, model, content_hash) into the vector DB; a progress table marks shards done; idempotent upserts allow retries; dead-letter queue for poison documents; metrics on tokens, errors, and throughput; use Batch API where latency is not needed.

## [117. Embedding for Different Data Types — Complete Guide](../../ai-engineer-notes/04-embeddings/117-embedding-for-different-data-types.md)

**Q. Tricky interview question**

**Q**: "Users search 'duty under 5%' and get items with 15% duty. The embedding model is good. Why?"

**A.** Embeddings capture topical similarity, not numeric comparison or logic. "5%" and "15%" look alike to the model. Use structured filtering (metadata `duty < 5`) combined with semantic search: have an LLM parse the query into a semantic part and filters (self-query retriever), apply the filter in the vector DB, then rank the remaining items by similarity.

**Q1. Why not embed raw JSON?**

**A.** Syntax and keys add noise and waste tokens; render only meaningful fields as text.

**Q2. How do you embed a spreadsheet row?**

**A.** Convert it to a sentence with column names and values; store key values as metadata.

**Q3. What changes for code embeddings?**

**A.** Split by function/class, include file path and docstrings, and prefer a code-trained model (e.g. voyage-code-3, OpenAI text-embedding-3 also works).

**Q4. How to handle scanned PDFs?**

**A.** OCR first (Tesseract, cloud OCR, or a vision model), clean the text, then chunk and embed. Check OCR quality, as errors become embedding errors.

**Q5. Design retrieval over mixed data: PDFs, tables, and images of invoices.**

**A.** Separate pipelines per type with a shared metadata schema; PDFs chunked by section; tables rendered as row sentences plus a table summary; images via OCR or a multimodal embedding; one or multiple indexes; query router (LLM or classifier) decides which index/filters; rerank across results; evaluate each source type and the combined system.

## [118. Image Embeddings Basics — Complete Guide](../../ai-engineer-notes/04-embeddings/118-image-embeddings-basics.md)

**Q. Tricky interview question**

**Q**: "Two photos of different electronics (a charger and a power bank) from the same angle on a white background score 0.95, while two photos of the same charger from different angles score 0.80. Why and what do you do?"

**A.** General vision models weigh composition, colour, and background heavily, so look-alike scenes cluster together. Remedies: crop/segment the product (remove background), embed multiple views and aggregate, use a domain fine-tuned model, combine with text embeddings of titles, add metadata filters (category), and re-rank with a classifier or an LLM with vision.

**Q1. What is an image embedding?**

**A.** A numeric vector produced by a vision model that represents the image content.

**Q2. Which model is popular for image and text in one space?**

**A.** CLIP (OpenAI), plus open versions like OpenCLIP and SigLIP.

**Q3. What similarity metric do you use?**

**A.** Cosine similarity (or dot product on normalised vectors).

**Q4. Why store the image file separately from the vector?**

**A.** Vector DBs store vectors and small metadata; images belong in object storage (S3), with the URL as metadata.

**Q5. How do you scale image search to 100M images?**

**A.** Batch embed on GPUs, store 512-d vectors (quantised) in an ANN index (HNSW/IVF-PQ), shard, store images in S3/CDN, precompute thumbnails, filter by metadata, re-rank top results with a heavier model, and monitor recall using a labelled set.

## [119. Multimodal Embeddings — Complete Guide](../../ai-engineer-notes/04-embeddings/119-multimodal-embeddings.md)

**Q. Tricky interview question**

**Q**: "CLIP retrieves a photo of a dog for the query 'cat', because the top image-to-text scores are all around 0.25. What is happening?"

**A.** The "modality gap": image and text embeddings occupy different regions of the shared space, so cross-modal cosine scores are small (about 0.2 to 0.35 for CLIP) and differences between good and bad matches are narrow. Rank is meaningful, absolute value is not. Use relative ranking, calibrate thresholds on labelled data, re-rank with a vision LLM, or use a newer model (SigLIP, Cohere v4) with better alignment.

**Q1. What is a multimodal embedding?**

**A.** A vector in a shared space for multiple data types, so text and images can be compared.

**Q2. How are CLIP-like models trained?**

**A.** Contrastively on image-caption pairs: pull matching pairs together, push mismatched ones apart.

**Q3. Why embed PDF pages as images?**

**A.** It keeps layout, tables and charts that text extraction and OCR lose (the ColPali-style approach).

**Q4. What is the modality gap?**

**A.** Text and image vectors cluster in separate zones, so cross-modal similarities are lower than within-modality ones.

**Q5. Design multimodal RAG for invoices and photos.**

**A.** Render pages to images, embed pages and photos with a multimodal model, also OCR the text and embed it for exact terms, store modality/source/page metadata, do hybrid retrieval and rank fusion, send the top pages and images to a vision LLM with citations, evaluate recall by modality, and cache embeddings by file hash.

## [120. Embedding Evaluation — Complete Guide](../../ai-engineer-notes/04-embeddings/120-embedding-evaluation.md)

**Q. Tricky interview question**

**Q**: "Recall@10 improved from 0.85 to 0.92 after switching models, but users say answers got worse. How?"

**A.** Recall@10 only says the right chunk is somewhere in the top 10; the LLM may use only the top 3, or the new model might rank noisy chunks above the right one (MRR/nDCG fell), or the labels may not match real user intent. Also check the end-to-end answer quality, chunk ordering, and the "lost in the middle" effect. Track MRR, nDCG, and recall@3 together with answer faithfulness.

**Q1. What is recall@k?**

**A.** The fraction of all relevant documents that appear in the top-k results.

**Q2. What is MRR?**

**A.** Mean reciprocal rank: average of 1/rank of the first relevant result across queries.

**Q3. How do you get labels cheaply?**

**A.** Use logs (clicks, accepted answers), expert review, or LLM-generated synthetic questions per chunk, then manually spot-check a sample.

**Q4. Why evaluate per segment?**

**A.** Averages hide failures; a model may be strong in English and weak in Hindi or on long queries.

**Q5. How do you detect regression in production?**

**A.** Keep a frozen golden set run in CI; monitor online signals (click-through, thumbs down, empty-result rate); sample live queries for periodic labelling; alert when metrics fall below thresholds; compare against embedding drift checks.

## [121. Semantic Search — Complete Guide](../../ai-engineer-notes/04-embeddings/121-semantic-search.md)

**Q. Tricky interview question**

**Q**: "A user searches 'HS code 8518.30' and semantic search returns unrelated codes. Why?"

**A.** Embeddings encode meaning and treat numbers/codes as weak tokens; exact string matching is not their strength. Fix: detect identifier patterns (regex) and route to keyword or SQL lookup, or use hybrid search (BM25 + vectors with rank fusion) so that exact matches score high.

**Q1. What does semantic search compare?**

**A.** The query embedding and document embeddings, usually with cosine similarity.

**Q2. Why must query and documents use the same model?**

**A.** Different models create incompatible vector spaces.

**Q3. What is top-k and why a threshold?**

**A.** Top-k returns the k nearest; a threshold stops weak matches from being returned when nothing relevant exists.

**Q4. How does a reranker improve results?**

**A.** A cross-encoder reads query + document together and scores relevance more precisely than vector distance; apply it to the top 20 to 50.

**Q5. How would you scale semantic search to 50M documents with 100 queries per second?**

**A.** Use an ANN index (HNSW/IVF-PQ) in a vector DB like Qdrant/pgvector/Pinecone, shard and replicate, reduce dimensions or quantise, cache hot queries, pre-filter with metadata, rerank only a small top-k, monitor recall vs latency, and batch embed ingestion offline.

## [122. Semantic vs Keyword Search — Complete Guide](../../ai-engineer-notes/04-embeddings/122-semantic-vs-keyword-search.md)

**Q. Tricky interview question**

**Q**: "Your semantic search handles 'cheap phones' well but returns 'NOT waterproof' products for 'waterproof phones'. Why, and how to fix?"

**A.** Embeddings capture topic similarity, so "not waterproof" is close to "waterproof"; negation and exact attributes are weak. Fixes: extract attributes into structured metadata (waterproof: true) and filter, add keyword matching, use a reranker/cross-encoder that understands negation, or an LLM verification step on the top results.

**Q1. What does BM25 do?**

**A.** A keyword ranking function using term frequency, inverse document frequency, and length normalisation.

**Q2. What is hybrid search?**

**A.** Running keyword and semantic search together and fusing their results.

**Q3. What is Reciprocal Rank Fusion?**

**A.** Combines ranked lists by summing 1/(k + rank) for each document; scale-free and simple.

**Q4. Where does keyword search beat semantic?**

**A.** Exact IDs, product codes, names, rare jargon, legal citations, and negations.

**Q5. How do you tune hybrid weights?**

**A.** Build a labelled set across query types, grid search alpha or RRF settings, optimise recall@k/MRR, and verify per segment; consider query-type routing instead of one global weight.

## [123. Embedding Drift — Complete Guide](../../ai-engineer-notes/04-embeddings/123-embedding-drift.md)

**Q. Tricky interview question**

**Q**: "Nothing in your code changed, yet retrieval quality dropped last month. The provider says the model name is unchanged. What can you check?"

**A.** (1) Data drift: new documents or vocabulary; compare distributions and novelty. (2) Query drift: users ask different things; look at the no-match rate and new query clusters. (3) Provider-side changes: some "latest" aliases move; check the exact model version and re-run the golden set against a stored sample of old vectors (re-embed 100 old texts and compare with stored vectors; cosine near 1.0 means same model). (4) Pipeline issues: chunking or cleaning changes, a corrupted ingestion, or mixed dimensions. Fix according to the root cause and pin versions.

**Q1. What is embedding drift?**

**A.** Degradation of retrieval quality over time caused by changes in data, queries, or the embedding model.

**Q2. How do you detect it?**

**A.** Golden-set recall, tracking average top-k similarity, no-result rate, query/document distribution shift, and user feedback.

**Q3. Why should you never mix model versions in one index?**

**A.** Different models have different vector spaces, so similarity scores between them are meaningless.

**Q4. How do you migrate to a new embedding model safely?**

**A.** Build a parallel index, run the eval set on both, shadow-test live traffic, switch with an alias (blue/green), keep rollback, and then delete the old index.

**Q5. Design a drift monitoring system.**

**A.** Log query text hash, top-k scores and chosen result; nightly job embeds a sample, compares to baseline (centroid shift, novelty rate, KS test on scores); weekly golden-set recall; dashboards and alerts; a canary test that re-embeds fixed sample texts and compares to stored vectors to detect silent model changes; runbook for re-index; track costs of re-embedding.

## [124. Fine-tuned Embeddings](../../ai-engineer-notes/04-embeddings/124-fine-tuned-embeddings.md)

**Q. Tricky interview question**

**Q**: "You fine-tuned your embedding model. Offline Recall@5 improved from 0.62 to 0.84, but after deployment overall answer quality dropped for general queries. Why?"

**A.** Catastrophic forgetting / narrow overfitting. The model got better at tariff jargon and worse at general language, and the held-out set only had tariff queries. Also check for deployment bugs (old index, mixed model versions). Fixes: use a lower LR and fewer epochs, mix in general data, evaluate on both domain and general sets, or combine fine-tuned dense search with BM25 hybrid search as a safety net.

**Q1. What is fine-tuning an embedding model?**

**A.** Continuing training of a pre-trained embedding model on domain (query, positive) pairs so relevant texts get higher cosine similarity.

**Q2. Why must you re-embed all documents after fine-tuning?**

**A.** Vectors from different models live in different spaces. Mixing them makes similarity scores meaningless, so the whole index must be rebuilt with the new model.

**Q3. What is MultipleNegativesRankingLoss and why is it popular?**

**A.** For each (query, positive) in a batch, all other positives in the batch are treated as negatives. You only need positive pairs, no labelled negatives, and larger batches give better training signal.

**Q4. How do you get training data if you have no labels?**

**A.** Use click or accept logs, expert-labelled classifications, or generate synthetic queries with an LLM for each chunk ("write 3 questions this chunk answers"), then filter low-quality ones.

**Q5. When is fine-tuning NOT worth it compared with hybrid search or a better base model?**

**A.** If a stronger base model or BM25 hybrid search already reaches the target recall, skip it. Fine-tuning adds a retraining pipeline, versioning, re-indexing and drift monitoring. It pays off when jargon is heavy, you have 1k+ good pairs, and the recall gap is measurable. Always try cheap fixes first (better chunking, query rewriting, hybrid search, a bigger model).

## [125. Embedding Best Practices](../../ai-engineer-notes/04-embeddings/125-embedding-best-practices.md)

**Q. Tricky interview question**

**Q**: "Your index returns good results for long queries but poor results for 1-2 word queries like 'chargers'. What do you do?"

**A.** Short queries carry little signal and sit far from long document embeddings. Options: query expansion/rewriting with a cheap LLM ("chargers" -> "power adapters, static converters, 8504"), HyDE (embed a generated hypothetical answer), hybrid search with BM25 so keyword match rescues short queries, and embedding documents with a title/keywords prefix. Measure each on a golden set that includes short queries.

**Q1. Why normalise embeddings?**

**A.** With unit-length vectors, dot product equals cosine similarity, which is faster and makes scores comparable. Many models (and OpenAI embeddings) are already normalised, but check.

**Q2. What chunk size should I use?**

**A.** Start with 200-500 tokens and 10-15% overlap, split on natural boundaries. Tune on your own golden set because the best size depends on how questions are phrased.

**Q3. How do you handle model upgrades?**

**A.** Treat the model as part of the schema. Build a new index with the new model, dual-run both on the golden set, switch traffic when quality is better, then delete the old index. Never mix vectors.

**Q4. How do you reduce embedding cost?**

**A.** Content-hash caching, only re-embed changed docs, batch requests, dedupe identical chunks, choose a cheaper/smaller model, and use shorter dimensions (OpenAI `dimensions` parameter on text-embedding-3).

**Q5. How would you evaluate an embedding setup end to end?**

**A.** Build a golden set of 100-300 real queries with known relevant chunks. Compute Recall@k, MRR and nDCG. Track by query type (short, long, jargon, multilingual). Add it to CI so any change (model, chunking, preprocessing) must not reduce metrics, and monitor live click or thumbs-up rates for drift.
