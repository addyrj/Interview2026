# Caching Q&A

## Important scenario Q&A

**Q. A cached answer is accurate but in the wrong language. What was missing?**

**A.** Include locale and relevant prompt, policy and data versions in cache eligibility. Verify different locales never share that entry.

## [441. LLM Caching — What + Why](../../ai-engineer-notes/16-caching/441-llm-caching-what-why.md)

**Q. Tricky interview question**

**Q**: "You added caching and the bill dropped 60%, but a customer reports a stale HS code after a tariff update. What went wrong and how do you fix it?"

**A.** Stale cache: entries outlived the facts. Fix: use a TTL matched to data freshness, include a data version (for example `tariff_schedule_version`) in the key so a new schedule naturally misses, and support explicit invalidation (purge by tag when rules update). Keep monitoring hit rate versus complaint rate. Never cache without an invalidation story.

**Q1. What is LLM caching?**

**A.** Reusing stored model responses for repeated requests to save cost and latency.

**Q2. What does TTL mean?**

**A.** Time to live: how long a cached entry stays valid before it expires.

**Q3. Exact vs semantic cache?**

**A.** Exact matches identical normalised input (fast, safe, lower hit rate). Semantic matches by embedding similarity (higher hit rate, risk of wrong matches).

**Q4. Why is caching harder at high temperature?**

**A.** Outputs are meant to vary; caching freezes one sample. Use it mainly for deterministic or factual tasks.

**Q5. How do you measure whether caching is worth it?**

**A.** Track hit rate, tokens and dollars saved, latency p95, and quality incidents from stale or wrong hits. Value = hit_rate x (avg call cost) minus cache infra cost and staleness risk. Run an A/B test or shadow comparison before widening scope.

## [442. Exact Match Caching](../../ai-engineer-notes/16-caching/442-exact-match-caching.md)

**Q. Tricky interview question**

**Q**: "Your exact cache hit rate is only 8% although users ask similar things all day. How can you raise it without semantic search?"

**A.** Improve key design: normalise whitespace, punctuation and casing; strip volatile parts (timestamps, request ids, user names) from the prompt before hashing and put them outside the cached call; canonicalise structured inputs (sort JSON keys, round numbers); split a big prompt into a cacheable stable part and a small dynamic part; and cache at sub-task level (for example "classify this product title") rather than whole conversations. If hit rate is still low, then consider semantic caching (443) knowing its risks.

**Q1. What is exact match caching?**

**A.** Caching where a stored response is reused only when the normalised request is identical.

**Q2. Why include the model and temperature in the key?**

**A.** Different models or parameters produce different outputs; sharing a key would return wrong results.

**Q3. What is the main downside?**

**A.** Low hit rate for paraphrased questions.

**Q4. Why hash the key?**

**A.** Prompts can be huge; a SHA-256 digest gives a fixed-size, safe key for stores like Redis.

**Q5. How do you invalidate entries safely when the tariff schedule updates?**

**A.** Put a `schedule_version` in the key or namespace so new data uses new keys (old ones expire by TTL), or tag entries and delete by tag. Version-in-key is simplest and atomic.

## [443. Semantic Caching](../../ai-engineer-notes/16-caching/443-semantic-caching.md)

**Q. Tricky interview question**

**Q**: "Your semantic cache saves 55% of LLM spend, but a compliance review finds some importers received another country's duty rate. How did it happen and how do you prevent it?"

**A.** Embeddings capture topic, not every critical detail: "duty on laptops to India" and "duty on laptops to USA" are very close vectors, so one answer was reused for the other. Prevention: put critical attributes (country, date, tenant) in metadata filters or in the cache key, never rely on similarity for them; raise the threshold; add a cheap verification step (extract entities from both queries and require they match); exclude high-risk categories from semantic caching; log and audit hits with sampled human review.

**Q1. What is semantic caching?**

**A.** Reusing cached answers when a new query is semantically similar, found through embedding similarity.

**Q2. What is the main risk?**

**A.** False hits: similar-looking queries with different correct answers.

**Q3. How do you pick the similarity threshold?**

**A.** Build a labelled set of query pairs (same answer or not), plot precision and recall against threshold, and choose the point meeting your false-hit tolerance. Re-check after embedding model changes.

**Q4. Does semantic caching cost tokens?**

**A.** Yes, a small embedding cost per lookup, much less than a generation call. Hits remove generation cost.

**Q5. Compare exact, semantic and provider prompt caching.**

**A.** Exact: safest, low hit rate. Semantic: higher hit rate, risk of wrong matches, needs embeddings and a vector index. Provider prompt caching: still calls the model but discounts repeated prompt prefix tokens and reduces latency; it works with unique questions. A good system layers them: exact first, semantic for safe categories, provider caching for long shared prompts.

## [444. Redis for LLM Caching](../../ai-engineer-notes/16-caching/444-redis-for-llm-caching.md)

**Q. Tricky interview question**

**Q**: "You added Redis caching with temperature=0.7 and the hit rate is great, but users complain every answer looks identical. Is that a bug?"

**A.** It is expected. A cache returns the stored sample, so the randomness of temperature is removed. For classification, extraction and FAQ this is good (consistency, cost). For creative tasks it is wrong. Decide per endpoint: cache only deterministic calls (temperature 0), or include a `variant` number in the key and rotate between N stored answers.

**Q1. Why use Redis instead of a Python dict for LLM caching? (Easy)**

**A.** A dict is per process and lost on restart. Redis is shared by all workers/pods, persists optionally, has TTL and eviction, and handles concurrent access.

**Q2. What is cache-aside? (Easy)**

**A.** App checks cache first; on miss it calls the source (LLM), then writes the result to cache. The cache never calls the LLM itself.

**Q3. How do you stop many identical requests from calling the LLM at the same moment (cache stampede)? (Medium)**

**A.** Use a short lock (`SET lock:key 1 NX EX 30`). The first request holds the lock and calls the LLM; others wait briefly and re-read the cache. Add TTL jitter so keys do not expire together.

**Q4. What should be in the cache key? (Medium)**

**A.** Model name, full messages, temperature/top_p, max_tokens, tools/response schema, and a prompt-version number. Anything that changes the output must be in the key.

**Q5. Redis memory is full. What happens and how do you design for it? (Hard)**

**A.** With `maxmemory` set, Redis evicts per `maxmemory-policy`. For a pure cache use `allkeys-lru` (or `allkeys-lfu`). Without a policy writes fail with OOM errors. Also keep values small (store the answer, not the full API response), set TTLs, and monitor `evicted_keys` and hit rate.

## [445. GPTCache Library](../../ai-engineer-notes/16-caching/445-gptcache-library.md)

**Q. Tricky interview question**

**Q**: "Your semantic cache returns the HS code for 'wooden table' when a user asks about 'wooden table with glass top'. Hit rate is 80 percent. Is this a success?"

**A.** No. A high hit rate with wrong answers is a quality bug (false positives). Measure precision of hits with a labelled set, raise the threshold, add a cross-encoder or a cheap LLM verification for borderline scores, and include key attributes (material, parts) as exact metadata filters. Hit rate must be reported together with answer accuracy.

**Q1. What does GPTCache do? (Easy)**

**A.** It caches LLM responses and can return them for semantically similar queries using embeddings and a vector store.

**Q2. Name the main modules in GPTCache. (Easy)**

**A.** Pre-processor, embedding generator, cache storage (scalar), vector store, similarity evaluator, post-processor, eviction manager.

**Q3. What is the difference between exact and semantic caching? (Medium)**

**A.** Exact needs identical text (hash match): fast, 100 percent safe, low hit rate. Semantic matches by meaning: higher hit rate, risk of false positives, needs embeddings and a threshold.

**Q4. Where does the embedding cost come from, and is it worth it? (Medium)**

**A.** Each lookup embeds the query (a local ONNX model is free but uses CPU; OpenAI embeddings cost tiny per token). It is worth it when LLM calls cost much more than embedding, which is usually true by 100x or more.

**Q5. How would you evaluate and keep a semantic cache safe in production? (Hard)**

**A.** Build a labelled pair set (same-intent vs different-intent). Sweep the threshold, plot precision vs hit rate, choose the point meeting your accuracy SLA. Log every hit with score, sample for human review, add per-tenant namespaces and TTL, invalidate on prompt or data-version change, and fall back to the LLM for scores in a grey zone.

## [446. LangChain Caching](../../ai-engineer-notes/16-caching/446-langchain-caching.md)

**Q. Tricky interview question**

**Q**: "You enabled `InMemoryCache` in a FastAPI app on Kubernetes with 6 pods. Hit rate is only 15 percent although traffic repeats a lot. Why, and what do you change?"

**A.** Each pod has its own memory, so a prompt cached in pod A misses in pod B (expected hit rate about 1/6 of ideal at first), and every deploy empties it. Move to a shared backend such as Redis, add TTL, and keep keys stable. Also check that the prompt contains no timestamps or request IDs that make every key unique.

**Q1. How do you enable caching in LangChain? (Easy)**

**A.** `from langchain_core.globals import set_llm_cache` then `set_llm_cache(InMemoryCache())` (or SQLite/Redis).

**Q2. What is the cache key made of? (Easy)**

**A.** The prompt (or serialised messages) plus an `llm_string` that has the model and its parameters.

**Q3. How is semantic caching different from InMemoryCache in LangChain? (Medium)**

**A.** InMemoryCache needs identical prompt and params. Semantic caches (for example `RedisSemanticCache`) embed the prompt and return the answer of a close-enough earlier prompt using a score threshold.

**Q4. How do you disable cache for one call? (Medium)**

**A.** Create the model with `cache=False`, or set the global cache to `None`.

**Q5. What are the limits of LangChain's LLM cache for a multi-tenant production API? (Hard)**

**A.** Keys do not include tenant/user, so two tenants with the same prompt share answers, which is dangerous for private context. There is no built-in per-tenant namespace, TTL support varies by backend, and streaming/tool-call results may behave differently. For strict isolation implement caching at the API layer with tenant-prefixed keys (topics 451 and 457).

## [447. Prompt Caching (Anthropic Native)](../../ai-engineer-notes/16-caching/447-prompt-caching-anthropic-native.md)

**Q. Tricky interview question**

**Q**: "You added cache_control but `cache_read_input_tokens` is always 0 and `cache_creation_input_tokens` is large every time. Why?"

**A.** The prefix is not identical between calls. Common causes: a timestamp or request id in the system prompt, tools listed in a different order, JSON serialised with unstable key order, changing the model or tool choice between calls, or calls arriving more than the TTL apart. Order of cache levels is tools, then system, then messages, so a change early invalidates everything after it. Fix by freezing the prefix and logging a hash of it.

**Q1. What is prompt caching? (Easy)**

**A.** The provider stores the processed prefix of your prompt and reuses it for later calls, charging much less for those tokens and reducing latency.

**Q2. How do you enable it on Anthropic? (Easy)**

**A.** Add `cache_control: {"type": "ephemeral"}` to a content block (tool, system or message block). Everything up to that block is the cached prefix.

**Q3. How do I know it worked? (Medium)**

**A.** The `usage` object shows `cache_creation_input_tokens` and `cache_read_input_tokens`. Reads greater than 0 mean a hit.

**Q4. Prompt caching vs response caching? (Medium)**

**A.** Prompt caching reuses the input prefix but the model still generates a new answer (works for different questions with the same context). Response caching returns a stored answer and skips the model completely (works only for repeated or similar questions).

**Q5. Design caching for a RAG app where retrieved chunks change each query. (Hard)**

**A.** Cache only what is stable: system prompt, tool definitions and few-shot examples at the front with a breakpoint. Retrieved chunks vary, so they go after the breakpoint. If a few documents are queried repeatedly, group by document: one prefix per document with its text cached, so many questions on that document hit. Use the 1-hour TTL if requests are spaced, and verify using usage metrics that read tokens dominate.

## [448. Prompt Caching (OpenAI Native)](../../ai-engineer-notes/16-caching/448-prompt-caching-openai-native.md)

**Q. Tricky interview question**

**Q**: "A teammate says OpenAI prompt caching will make your answers cheaper AND identical. Correct?"

**A.** Only cheaper, not identical. Prompt caching reuses the processed input; generation still happens, so with temperature above 0 answers still vary. It is also not guaranteed: it is best effort, depends on prefix match, traffic and timing, and the first request after idle is always a miss. For identical answers you need a response cache (topic 444).

**Q1. Do I need to change code to use OpenAI prompt caching? (Easy)**

**A.** No, it is automatic for supported models when the prompt is at least 1,024 tokens. You just structure the prompt so the static part is first.

**Q2. How can I see cache usage? (Easy)**

**A.** `response.usage.prompt_tokens_details.cached_tokens`.

**Q3. What breaks the cache? (Medium)**

**A.** Any change in the prefix: different system text, reordered tools, timestamps or user data early in the prompt, different images, or a different model. Also idle time beyond retention.

**Q4. Compare OpenAI and Anthropic prompt caching. (Medium)**

**A.** OpenAI: automatic, no write surcharge, discount on reads, 1,024-token minimum. Anthropic: explicit `cache_control` breakpoints, write premium, steeper read discount, configurable TTL (5 minutes or 1 hour). Anthropic gives you more control; OpenAI is simpler.

**Q5. You see low cached_tokens despite a long identical system prompt. Debug it. (Hard)**

**A.** Check (1) prompt is above 1,024 tokens, (2) the first message is truly byte-identical (log a hash), (3) tools and response_format are identical and ordered, (4) traffic spacing versus retention, (5) many servers: use `prompt_cache_key` to improve routing, (6) rate of requests per key is not so high that it overflows one machine, (7) the model supports caching. Then compare cached_tokens before and after fixes.

## [449. Cache Invalidation Strategy](../../ai-engineer-notes/16-caching/449-cache-invalidation-strategy.md)

**Q. Tricky interview question**

**Q**: "You bump the data version at midnight; at 00:00:01 every key misses and the LLM provider rate-limits you. What went wrong and how do you prevent it?"

**A.** Global invalidation causes a thundering herd: all traffic misses at once. Fixes: warm the cache for top-N queries before switching the version, use request coalescing (single-flight lock per key), stale-while-revalidate during rollout, a gradual rollout of the new version per tenant or percentage, and a rate limiter or queue in front of the LLM.

**Q1. Name three ways to invalidate a cache. (Easy)**

**A.** TTL expiry, explicit delete/purge (by key or tag), and versioned keys where a version bump makes old entries unreachable.

**Q2. Why include prompt version and model in the key? (Easy)**

**A.** Different prompts or models produce different answers; without them users would get answers made by an old prompt or model.

**Q3. What is stale-while-revalidate? (Medium)**

**A.** Serve the old cached value immediately and refresh it in the background, so users see low latency and the cache gets fresh data soon.

**Q4. Compare version bump and tag purge. (Medium)**

**A.** Version bump: O(1), global, leaves garbage until TTL. Tag purge: targeted, needs extra index storage and deletes cost O(n). Use both: version for big changes, tags for targeted fixes.

**Q5. How do you invalidate semantic-cache entries when a source document changes? (Hard)**

**A.** Store metadata with each entry (source doc ids, doc version). On document update, delete by metadata filter in the vector store (for example `doc_id` in payload), or include the doc version in the filter at query time so only entries built from the current version match. Also keep TTLs because related questions may depend on the document indirectly.

## [450. Cache TTL for LLM](../../ai-engineer-notes/16-caching/450-cache-ttl-for-llm.md)

**Q. Tricky interview question**

**Q**: "Your cache TTL is 1 hour. A very popular query is cached at 10:00:00. At 11:00:00 the key expires and 2,000 concurrent users ask it. What happens, and how do you fix it?"

**A.** Cache stampede: all 2,000 miss and call the LLM at once (cost, rate limits, slow). Fixes: single-flight lock so one request recomputes while others wait or receive the stale value, probabilistic early refresh (refresh slightly before expiry), stale-while-revalidate, and jitter so many keys do not expire together.

**Q1. What is TTL? (Easy)**

**A.** Time to live: the number of seconds after which a cache entry is removed automatically.

**Q2. Why add jitter? (Easy)**

**A.** To spread expirations so many keys do not expire at the same time and cause a burst of LLM calls.

**Q3. How do you choose TTL for an LLM feature? (Medium)**

**A.** By volatility of the facts, cost of a stale answer, and cost of recomputing. Static facts: days. Business rates: minutes to hours. Real-time facts: do not cache the LLM answer.

**Q4. Sliding vs fixed TTL? (Medium)**

**A.** Fixed expires a set time after write. Sliding extends on each access, good for popular items, but needs a max age or data can stay stale forever.

**Q5. How does cache TTL relate to provider prompt-cache TTL? (Hard)**

**A.** They are different layers. Your response cache TTL decides how long answers are reused. Provider prompt cache (Anthropic 5 min or 1 hour, OpenAI minutes) only reduces input-token cost for the prefix. Choose the Anthropic TTL based on request spacing: if calls arrive every few minutes the 5-minute cache is refreshed by reads; for sparse traffic pay for the 1-hour write only if reads per hour justify the higher write price.

## [451. Cache Key Design](../../ai-engineer-notes/16-caching/451-cache-key-design.md)

**Q. Tricky interview question**

**Q**: "Two different users ask 'summarise my last shipment'. The prompt text is identical, and your cache returns user A's summary to user B. What design error caused this and how do you fix it?"

**A.** The key contained only the text, but the answer depends on hidden context (user's data pulled by a tool or retrieval). Anything that influences the output must be in the key, including user or tenant id and the data version, or the call must be marked non-cacheable. Fix: add tenant and user scope, or skip caching for personalised prompts, and audit for data leaks.

**Q1. Why hash the prompt for the key? (Easy)**

**A.** Fixed length, safe characters, and raw text (which may be private) is not exposed in Redis keys or logs.

**Q2. What happens if temperature is not in the key? (Easy)**

**A.** A temperature 0 answer could be served for a temperature 1 request, or the opposite. Parameters that change output belong in the key.

**Q3. How does normalisation affect hit rate and safety? (Medium)**

**A.** It raises hit rate by merging trivially different inputs. Over-normalising (for example lowercasing case-sensitive codes like "IN" vs "in" in IDs) can merge different intents, so normalise only fields where it is semantically safe.

**Q4. Why use a key prefix with versions? (Medium)**

**A.** It allows invalidation by version bump, easy debugging (SCAN by prefix), and per-tenant metrics and eviction.

**Q5. Design keys for RAG answers. (Hard)**

**A.** Include normalised question, model, prompt version, tenant, retrieval config (top_k, embedding model) and an index/data version (or a hash of the retrieved chunk ids). Without the chunk ids or index version, an answer can stay cached after the knowledge base changes. Trade-off: including chunk ids lowers hit rate but guarantees the answer matches the evidence, so choose it for high-stakes domains such as customs.

## [452. Semantic Cache with Redis](../../ai-engineer-notes/16-caching/452-semantic-cache-with-redis.md)

**Q. Tricky interview question**

**Q**: "'How do I import 5 laptops?' and 'How do I import 50 laptops?' have cosine similarity 0.98. Your semantic cache treats them as the same. Is that fine?"

**A.** Not necessarily. Embeddings capture topic well but are weak on numbers, negation and small but decisive details; the answer may differ above a quantity limit. Mitigations: extract such attributes into the exact key (a TAG field or hash), use a stricter threshold, add a cheap verification step (small LLM or cross-encoder) for borderline distances, and evaluate false-hit rate with labelled pairs.

**Q1. What is a semantic cache? (Easy)**

**A.** A cache that finds stored answers by meaning using embeddings and vector search rather than by exact text.

**Q2. Which Redis features are needed? (Easy)**

**A.** Redis Stack or Redis 8 with the search module (vector fields, HNSW or FLAT index, KNN queries).

**Q3. What is the cost of a semantic lookup? (Medium)**

**A.** One embedding call (about 20-50 tokens, very cheap) plus a Redis vector query (milliseconds). Both are far cheaper than a typical LLM call.

**Q4. Cosine similarity vs distance in Redis? (Medium)**

**A.** Redis returns cosine distance = 1 minus similarity. So lower is better, and a threshold of 0.12 means similarity at least 0.88.

**Q5. How do you pick and monitor the threshold in production? (Hard)**

**A.** Build labelled pairs (same intent / different intent) from real logs. Compute precision and recall across thresholds, choose the point satisfying the accuracy target. In production log score, hit/miss and sampled hits for review, run shadow mode (compute the LLM answer in parallel for 1-5 percent of hits and compare), and alert when disagreement rises.

## [453. Semantic Cache with Qdrant](../../ai-engineer-notes/16-caching/453-semantic-cache-with-qdrant.md)

**Q. Tricky interview question**

**Q**: "Your semantic cache hit rate is 60% but users complain about wrong answers. Do you lower or raise the threshold?"

**A.** Raise it (stricter) and add filters. Wrong answers from a cache are **false positives**: two questions that look similar but need different answers (e.g. different HS version or country). Measure with a labelled set: plot precision vs hit rate at several thresholds. Also cache only deterministic answers (temperature 0), add metadata filters, and consider a cheap reranker or exact-key check for entity values (numbers, product codes) before returning a hit.

**Q1. What is a semantic cache?**

**A.** A cache whose key is the embedding of the question. Similar questions return the same stored answer via vector similarity search.

**Q2. Why Qdrant for caching?**

**A.** Fast ANN search, payload filtering (tenant, TTL), `score_threshold`, async client, easy self-hosting, and persistence. Redis with vector search is another valid option.

**Q3. How do you choose the similarity threshold?**

**A.** Build a labelled set of question pairs (same intent / different intent). Compute scores, pick the threshold that gives the precision you need (e.g. 99%), then check the hit rate. It depends on the embedding model, so re-tune when you change it.

**Q4. How do you handle expiry in Qdrant?**

**A.** Qdrant has no built-in TTL on points. Store `created_at` in the payload, filter by range at query time, and delete old points with `delete` + filter in a scheduled job.

**Q5. (Hard) How do you prevent cache poisoning and cross-tenant leakage?**

**A.** Always include tenant_id in the filter (and index it), never cache answers produced from untrusted tool output, store only answers that passed output guardrails, authenticate writes, and keep per-tenant collections or a tenant-indexed payload for strong isolation.

## [454. Cost Savings from Caching](../../ai-engineer-notes/16-caching/454-cost-savings-from-caching.md)

**Q. Tricky interview question**

**Q**: "Cache hit rate is 50% yet your LLM bill dropped only 15%. Why?"

**A.** Hits are not equal. Cheap short queries are cached more often, while long expensive requests (big RAG context, many output tokens) miss. Weighted by tokens, the savings are lower than the count-based hit rate. Also output-token-heavy calls cost more per token. Report a **cost-weighted hit rate** (saved dollars / baseline dollars), not just a count-based one. Other causes: embedding costs, TTL evictions, and cache writes for entries never reused.

**Q1. What are the main caching layers for LLM apps?**

**A.** Exact response cache (Redis), semantic cache (vector DB), and provider prompt caching (discounted repeated prefix tokens).

**Q2. What is break-even hit rate?**

**A.** The hit rate where savings equal cache overhead: `lookup_cost / llm_cost_per_call`. Usually very low, because lookups are much cheaper than LLM calls.

**Q3. How would you forecast savings before building a cache?**

**A.** Take 1-2 weeks of production logs, normalise and cluster queries (exact and by embedding), compute the share of repeats, multiply by token costs, subtract overhead.

**Q4. How does prompt caching differ from response caching?**

**A.** Prompt caching still calls the model with new output but charges less for the repeated prefix and cuts latency. Response caching skips the call entirely, but can return stale or wrong answers.

**Q5. (Hard) Design a system to prove cache ROI to finance.**

**A.** Log per request: cache status, tokens, model, tenant. Compute counterfactual cost for hits using stored token counts. Run an A/B holdout (say 2% of traffic bypasses the cache) to measure true savings and check answer quality. Dashboard: cost-weighted hit rate, $ saved, p95 latency, quality score of cached vs fresh.

## [455. Cache Hit Rate Optimization](../../ai-engineer-notes/16-caching/455-cache-hit-rate-optimization.md)

**Q. Tricky interview question**

**Q**: "You raised the hit rate from 30% to 70%, and customer complaints went up. What happened and what do you do?"

**A.** Optimising for hit rate alone traded precision for volume: the threshold was probably lowered or normalisation merged distinct queries. Hit rate is a means, not a goal. Track **precision of hits** (sampled and judged, or user thumbs-down on cached answers) next to the hit rate. Roll back to the best precision-constrained point, add metadata filters, keep identifiers in the key, and introduce a "verify" step (cheap model or rules) for risky categories.

**Q1. What lowers cache hit rate the most?**

**A.** Noisy keys (timestamps, IDs), short TTLs, strict thresholds, and cold caches after deploys.

**Q2. What is cache warming?**

**A.** Pre-populating the cache with the most frequent queries before users arrive, e.g. after a deploy or nightly.

**Q3. How do you split a prompt to improve provider prompt caching?**

**A.** Put the static parts (system prompt, tools, reference docs) first and dynamic user input last. Provider caches match on the prefix, so any change early in the prompt invalidates everything after it.

**Q4. How do you set the TTL?**

**A.** By how fast the underlying data changes and the cost of staleness. Tariff rates might use days; static FAQs weeks. Use event-based invalidation for known updates.

**Q5. (Hard) How do you increase hit rate for personalised queries without leaking data?**

**A.** Split the answer into a shared, cacheable part (general tariff info) and a personalised part (user's shipment), cache the first globally and compose the second at request time. Or key by segment (country, plan) instead of by user.

## [456. Streaming + Caching](../../ai-engineer-notes/16-caching/456-streaming-plus-caching.md)

**Q. Tricky interview question**

**Q**: "Two users send the same new question at the same moment. Both miss and both call the LLM. How do you avoid paying twice, even with streaming?"

**A.** Use **request coalescing** (single-flight). The first request takes a lock (e.g. Redis `SET key NX` with a short expiry) and streams from the LLM, publishing chunks to a channel (Redis Streams / pub-sub) as well. The second request sees the lock and subscribes to the same chunk stream instead of calling the LLM. When the first finishes it writes the cache and releases the lock. Handle failures: lock expiry so a crashed leader does not block followers forever.

**Q1. Why not cache each token chunk?**

**A.** Chunks are meaningless alone and would cost many writes. Cache the final joined text under one key.

**Q2. How do you make a cache hit "feel" like streaming?**

**A.** Replay the stored text in small chunks over SSE, optionally with a tiny delay, using the same event format as live streaming.

**Q3. When should you skip writing to cache after a stream?**

**A.** If it was cancelled, errored, hit `max_tokens` (`finish_reason == "length"`), or was blocked by a content filter.

**Q4. How do you get token usage with streaming?**

**A.** With OpenAI use `stream_options={"include_usage": True}`; the final chunk carries usage. Store it with the cache entry for cost reports.

**Q5. (Hard) How would you run output guardrails with streaming + caching?**

**A.** Options: (a) buffer and validate in sentence-sized windows before forwarding, (b) stream optimistically but validate the full text before caching, so unsafe text is never served from cache, and (c) mark entries with a guardrail version. Never cache unvalidated output.

## [457. Multi-tenant Caching](../../ai-engineer-notes/16-caching/457-multi-tenant-caching.md)

**Q. Tricky interview question**

**Q**: "Tenants A and B ask the identical question, and the cached answer is generated from A's private documents. Is it safe to serve B from the shared cache?"

**A.** No. Even if the question text is identical, the answer was derived from A's private context (RAG documents, system prompt, preferences). The cache key must represent **all inputs that influence the output**: tenant, retrieved-document set / ACL, prompt version, model, and temperature. Only answers generated **without** tenant-specific context can go into the global cache. A safe design is a flag set by the pipeline ("used_private_context") that decides the namespace.

**Q1. Why must the cache key include tenant_id?**

**A.** To prevent one customer seeing another's cached answers (data leak).

**Q2. Where should tenant_id come from?**

**A.** From the authenticated identity (JWT claim, API key lookup), never from client-supplied fields.

**Q3. Shared collection with filter or one collection per tenant in a vector DB?**

**A.** Shared collection plus a tenant-indexed payload filter scales better for many small tenants; separate collections give stronger isolation and simpler deletion for few large or regulated tenants. A hybrid is common.

**Q4. How do you stop a noisy tenant evicting others?**

**A.** Per-tenant quotas and TTLs, per-tenant key counters, separate Redis DBs or instances for large tenants, and eviction policies that account for namespaces.

**Q5. (Hard) How do you delete all of a tenant's cached data for GDPR erasure?**

**A.** Namespaced keys let you scan by prefix (or keep a per-tenant set index of keys), delete vectors by tenant filter, rotate tenant-specific encryption keys, and log the deletion. Avoid `KEYS` in production; use `SCAN` or an index set.

## [458. Cache Security](../../ai-engineer-notes/16-caching/458-cache-security.md)

**Q. Tricky interview question**

**Q**: "How can an attacker poison a *semantic* cache without direct access to it?"

**A.** By being a normal user. They send a query crafted so that (a) the LLM answers wrongly (via prompt injection in the query or in a document they control), and (b) its embedding is close to a high-traffic query. The system caches the bad answer, and nearby queries from other users hit it. Defences: only cache answers validated against ground truth, do not cache flagged requests or answers using user-supplied documents, use higher thresholds plus entity checks, scope entries per tenant/user for user-controlled content, and keep a quick purge tool with monitoring on sudden new high-hit entries.

**Q1. What is cache poisoning?**

**A.** Getting a malicious or wrong value stored in a cache so later users receive it.

**Q2. Why encrypt cached values?**

**A.** Cached prompts/answers may contain sensitive data; encryption at rest limits damage if the store is breached.

**Q3. How do you detect tampering?**

**A.** Sign entries with an HMAC using a server-side secret and verify on read; a mismatch is treated as a miss.

**Q4. Should the cache be reachable from the internet?**

**A.** No. Keep it in a private network, require TLS and ACL auth, and restrict commands.

**Q5. (Hard) Design a secure caching policy for an LLM app with user-uploaded documents.**

**A.** Treat answers derived from user documents as private to that user/tenant (key includes document ID/hash), never global. Run injection detection and output validation before write. Redact PII, encrypt, short TTL. Log cache writes and hits with tenant for audit. Provide purge by tenant/document. Monitor anomalies (new entries with extreme hit counts).

## [459. Cache Monitoring](../../ai-engineer-notes/16-caching/459-cache-monitoring.md)

**Q. Tricky interview question**

**Q**: "Your cache hit rate is 60% but the finance team says LLM cost did not drop. Why?"

**A.** Hits may be on cheap, short queries while expensive long-context queries always miss. Hit rate counts requests, not dollars. Track dollars saved and token-weighted hit rate. Also check that cache writes (embedding calls, vector DB cost) are not eating the savings.

**Q1. [Easy] What is cache hit rate?**

**A.** hits divided by total lookups. 40 hits out of 100 lookups is 0.40.

**Q2. [Easy] Why monitor an LLM cache?**

**A.** To know if it saves money, stays fast, and does not return wrong or stale answers.

**Q3. [Medium] Which metrics would you put on the dashboard?**

**A.** Hit rate, token-weighted hit rate, dollars saved, p50/p95 latency for hits and misses, eviction count, memory use, error rate, and sampled stale-answer rate.

**Q4. [Medium] How do you detect a bad semantic-cache threshold?**

**A.** Sample hits, re-run them through the LLM, and compare answers. Plot similarity score vs correctness. Choose the threshold where wrong answers stay below your target.

**Q5. [Hard] How would you alert on cache problems without noise?**

**A.** Alert on a sustained drop versus a rolling baseline (for example a 7-day same-hour average), not a fixed number. Add a separate alert for stale-answer rate and for Redis latency. Use hysteresis so one slow minute does not page anyone.

## [460. Caching Best Practices](../../ai-engineer-notes/16-caching/460-caching-best-practices.md)

**Q. Tricky interview question**

**Q**: "You deploy a new system prompt but users still see old-style answers for a day. Why, and how to prevent it?"

**A.** The cache key did not include the prompt version, so old entries were still valid. Include a prompt/version hash in the key (or bump a namespace). Then a prompt release naturally orphans old entries; they expire by TTL.

**Q1. [Easy] What should go in a cache key for LLM calls?**

**A.** Model, prompt version, normalized input, key parameters (temperature), and tenant/user scope.

**Q2. [Easy] What is TTL?**

**A.** Time to live: how long an entry stays valid before it expires.

**Q3. [Medium] What is a cache stampede and the fix?**

**A.** Many requests recompute the same expired key at once. Fix with per-key locks, TTL jitter, and serving stale data while refreshing in the background.

**Q4. [Medium] What should never be cached?**

**A.** Errors, refusals, low-confidence answers, personalised answers, and anything with secrets or PII unless scoped and encrypted.

**Q5. [Hard] Design invalidation for a tariff system when rules change daily.**

**A.** Version keys by a "rules_version" stored in the key; bump it when a new notification is ingested. Keep short TTLs for rate answers, long TTLs for static definitions, and add an event-driven prefix delete. Audit a sample of hits against fresh answers.
