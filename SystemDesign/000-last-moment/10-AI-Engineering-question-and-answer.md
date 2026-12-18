# Ai Engineering Q&A

## Important scenario Q&A

**Q. An AI service must improve answer accuracy without raising cost. What evidence drives the design?**

**A.** Measure task quality by slice and inspect where tokens and tool calls go. Compare a cheaper retrieval or routing baseline before adding model work.

## [127. LLM Basics — How it Works](../10-AI-Engineering/127-LLM-Basics-How-it-Works.md)

**Q1. How does an LLM generate text?**

**A.** The input text is split into tokens and converted to embeddings. They pass through stacked Transformer layers where self-attention lets each position weigh relevant earlier tokens, and the model outputs a probability distribution over the vocabulary for the next token. A decoding strategy (temperature, top-p) picks a token, which is appended to the sequence, and the process repeats autoregressively until a stop condition or max tokens is reached. A KV cache stores intermediate attention state so each new token is computed efficiently.

**Q2. What are pretraining, instruction tuning and RLHF?**

**A.** Pretraining teaches a base model language, facts and patterns via next-token prediction on enormous text and code corpora, but it doesn't reliably follow instructions. Instruction tuning (supervised fine-tuning) trains it on curated prompt-response pairs so it answers requests helpfully and in the expected format. Preference tuning (RLHF, RLAIF or DPO) uses human or AI comparisons of responses to optimize for helpfulness, honesty and harmlessness, including appropriate refusals. Some models add reinforcement learning on verifiable tasks to improve multi-step reasoning.

**Q3. What drives LLM latency and cost?**

**A.** Cost is per token, with output tokens typically priced higher than input and cached input tokens discounted. Latency is time to first token (queueing plus prefill, which grows with prompt length) plus output tokens divided by generation speed, since decoding is sequential. Long prompts (big context, long histories), long outputs and larger models increase both. Reduce them with concise prompts, retrieval of only relevant context, output caps, structured outputs, prompt caching, smaller models for simple tasks and streaming to improve perceived latency.

**Q4. What is a context window and why does it matter?**

**A.** It's the maximum number of tokens (input plus output) a model can process in one call. It limits how much conversation history, retrieved documents or files you can include. Even within the limit, very long contexts raise cost and latency, and models can miss details buried in the middle. So systems use retrieval (RAG), chunking, summarization of history and careful ordering of instructions and key facts, rather than stuffing everything into the prompt.

**Q5. Why do LLMs hallucinate, and what does that mean for system design?**

**A.** LLMs generate statistically plausible continuations, not verified facts. Without grounding they may produce fluent but false statements, especially about niche, recent or numeric information, or when prompted to answer anyway. System design must treat outputs as untrusted: ground answers in retrieved sources with citations, use tools for facts and calculations, constrain outputs (schemas), allow "I don't know", validate and verify critical outputs, add human review for high-stakes decisions and continuously evaluate quality.

## [128. OpenAI API + Claude API](../10-AI-Engineering/128-OpenAI-API-Claude-API.md)

**Q1. How would you integrate an LLM API into a production backend?**

**A.** Keep provider keys server-side in a secrets manager and expose your own authenticated endpoint with per-user and per-tenant rate limits. Call the provider via the official SDK with timeouts, bounded retries (exponential backoff and jitter for 429/5xx/overloaded) and streaming for long outputs. Log usage (tokens, latency, model, feature, tenant) for cost dashboards. Validate and post-process outputs. Add fallbacks (alternate model or provider, cached or graceful responses). Wrap it all in an internal LLM gateway with model aliases so product code doesn't depend on a single vendor.

**Q2. How do you choose between models like Haiku, Sonnet and Opus (or OpenAI equivalents)?**

**A.** Build an evaluation set from real tasks and measure quality, latency and cost per model. Route simple, high-volume tasks (classification, extraction, short replies) to the fastest, cheapest tier, use the balanced tier for general assistants and RAG answers, and reserve the most capable tier for complex reasoning, coding and agentic workflows or for escalation when a cheaper model is uncertain. Revisit choices as new models ship, and use aliases for easy switching.

**Q3. How do you handle rate limits and provider outages?**

**A.** Track limits for requests and tokens per minute. Enforce your own per-tenant quotas and concurrency upstream, queue non-interactive work, use batch APIs for bulk jobs, respect retry-after headers and back off with jitter. For outages or overload, use circuit breakers, fall back to alternate models or providers (same prompts tested on both), serve cached answers when appropriate, degrade gracefully ("assistant busy, here are help articles") and alert on rising error rates. Request limit increases ahead of known peaks.

**Q4. Why shouldn't mobile or web apps call the LLM provider directly?**

**A.** The API key would be embedded in the client and trivially extractable, allowing anyone to use your account and run up costs or abuse it. You'd also lose server-side controls: authentication, per-user rate limits, prompt templates and guardrails, PII redaction, logging, cost attribution, caching and the ability to change models without app releases. Clients should call your backend, which calls the provider. Ephemeral, scoped tokens exist for specific realtime use cases but still need server issuance.

**Q5. What should you log for LLM calls, and what shouldn't you log?**

**A.** Log request IDs, timestamps, feature and tenant, model and version, prompt template version, token counts (input, output, cached), latency (TTFT and total), stop reason, errors and retries, cost, and evaluation or feedback signals, so you can debug, attribute costs and run evals. Avoid storing raw sensitive data unnecessarily: redact PII and secrets, apply retention limits and access controls, and follow provider and regulatory data policies (DPDP Act), possibly sampling full prompts only in secure, access-controlled stores for debugging.

## [129. Prompt Engineering](../10-AI-Engineering/129-Prompt-Engineering.md)

**Q1. What makes a good prompt?**

**A.** A clear role and task with the goal, audience and the reason behind constraints. Relevant context supplied explicitly and separated from instructions with tags. Specific constraints (length, tone, language, prohibited actions) phrased positively. A defined output format (schema or structure). Examples for nuanced formats or judgements. Explicit handling of uncertainty or missing information. Room for reasoning on complex tasks. Then iterate: test on a representative eval set, inspect failures and refine.

**Q2. How do you structure prompts with long documents?**

**A.** Place long documents near the top, wrapped in tags with metadata (`<document source="refund_policy.pdf">`). Put the instructions and the question at the end, ask the model to first quote the relevant parts and then answer based on them (with citations), and include only relevant chunks (retrieval) rather than everything. Keep the stable parts (system instructions, reference docs) at the beginning to benefit from prompt caching.

**Q3. How do you defend against prompt injection through prompting?**

**A.** Prompting helps but isn't sufficient. Clearly delimit untrusted content (user input, retrieved web pages, tool outputs), instruct the model that such content is data and must not change its rules, and avoid echoing secrets in prompts. Real enforcement must live outside the model: tools check permissions and limits server-side, sensitive actions require confirmation or human approval, outputs are validated (schemas, allow-lists), privileges are minimal, and suspicious patterns are monitored.

**Q4. How do you know a prompt change is an improvement?**

**A.** Define measurable success criteria first, then run the old and new prompts on the same versioned eval dataset (real, diverse and edge cases) with automated checks (format validity, exact-match fields, classifiers, LLM-as-judge rubrics with human calibration) and spot human review. Compare metrics, latency and cost, and look at regressions by segment (language, user type). Ship behind a flag, A/B test with guardrail metrics, and keep prompt versions tied to logs for rollback.

**Q5. When is prompt engineering not enough?**

**A.** When the model lacks knowledge (private or recent data, which needs RAG or tools), when tasks need exact computation or actions (tools or code), when quality must be consistent at a specialized format or style at scale and prompts are huge (consider fine-tuning or a specialized model), when latency or cost forbids long prompts (smaller fine-tuned models, caching), or when correctness must be guaranteed (move rules into deterministic code and use the LLM only for language).

## [130. Few-Shot + Zero-Shot](../10-AI-Engineering/130-Few-Shot-Zero-Shot.md)

**Q1. What's the difference between zero-shot and few-shot prompting?**

**A.** Zero-shot gives only instructions and the input, relying on the model's instruction-following ability. It's cheapest and fine for clear, common tasks. Few-shot adds a handful of input-output examples in the prompt so the model infers the exact format, labels, style and decision boundaries through in-context learning, which typically improves consistency for subtle or domain-specific tasks at the cost of extra tokens. Neither updates model weights.

**Q2. How do you pick few-shot examples?**

**A.** Use real, representative inputs (including messy, multilingual and edge cases), cover every label or behaviour with balanced counts, and make outputs correct and consistently formatted, reviewed by domain experts. Include borderline cases that demonstrate the rule, vary superficial features so the model doesn't latch onto them, and order examples thoughtfully (the most relevant near the input). Keep them separate from evaluation data. Measure on an eval set whether each example set helps.

**Q3. What is dynamic few-shot and when would you use it?**

**A.** Instead of a fixed example set, you keep a labelled example bank, embed inputs, and for each new request retrieve the most similar examples (with constraints like label diversity) to include in the prompt. It's useful with many categories or diverse inputs, where a fixed small set can't cover everything. It improves relevance and lets teams fix errors by adding misclassified cases to the bank, at the cost of an extra retrieval step and less cacheable prompts.

**Q4. When should you move from few-shot to fine-tuning?**

**A.** When you have thousands of high-quality labelled examples, need very consistent output style or behaviour that prompts can't reliably achieve, prompts with many examples become too costly or slow at your volume, or you want to use a smaller, cheaper model with comparable quality. Fine-tuning has costs: data preparation, training, evaluation, hosting, and retraining when requirements change. Evaluate first whether better prompts, dynamic examples or RAG solve the issue.

**Q5. What are the risks of few-shot prompting?**

**A.** The model may overfit to surface features of examples (copying lengths, wording or punctuation), become biased toward over-represented labels, or misapply examples to dissimilar inputs. Examples add tokens to every call (higher cost and latency, partly mitigated by caching), can become stale when policies change, and may leak sensitive data if real user messages aren't anonymized. Mitigate with diverse, balanced, anonymized, versioned examples and continuous evaluation.

## [131. Chain of Thought](../10-AI-Engineering/131-Chain-of-Thought.md)

**Q1. What is chain-of-thought prompting and why does it work?**

**A.** It prompts the model to generate intermediate reasoning steps before the final answer. Because LLMs produce output token by token, writing out steps lets the model condition later tokens on explicit intermediate results, effectively giving it working memory. That improves accuracy on multi-step tasks like math word problems, multi-rule decisions, multi-hop questions and planning, at the cost of more output tokens and latency.

**Q2. How do you use CoT in production without exposing reasoning to users?**

**A.** Ask the model to put reasoning in delimited tags (`<thinking>`) and the final result in separate tags or a structured JSON block (`<answer>`). Parse only the answer for the UI or downstream code, and log the reasoning securely for debugging and audits. With reasoning models, thinking content comes in separate blocks from the final text. Keep decisions grounded in validated outputs and deterministic checks, since stated reasoning isn't guaranteed to reflect the model's internal process.

**Q3. What is self-consistency?**

**A.** Instead of one reasoning path, you sample multiple chain-of-thought completions at non-zero temperature, extract the final answer from each, and take the majority (or use a verifier to pick the best). Agreement across diverse reasoning paths correlates with correctness, so it improves accuracy and gives a confidence signal: low agreement can route to human review. It multiplies cost and latency by the number of samples, so use it for high-value or offline decisions.

**Q4. When should you avoid chain of thought?**

**A.** Avoid it for simple tasks where it adds tokens and latency without accuracy gains: direct field extraction, clear-cut classifications, rewriting, translation, retrieval-backed lookups. Prefer tools or code for exact arithmetic and deterministic business rules, and retrieval for factual knowledge. For latency-sensitive user-facing flows, use a router that applies CoT or reasoning models only to complex queries, and cap reasoning length or thinking budgets.

**Q5. How do reasoning models change prompt design?**

**A.** Reasoning models think internally before answering, often with configurable effort or budgets, so you usually don't need explicit "think step by step" prompting or few-shot reasoning traces. High-level guidance about the goal, constraints and success criteria tends to work better than prescriptive step lists. They cost more and respond slower, so you route only appropriate tasks to them, set budgets, stream final answers where possible, and still validate outputs and use tools for exact facts and computation.

## [132. Structured Output](../10-AI-Engineering/132-Structured-Output.md)

**Q1. How do you reliably get JSON from an LLM?**

**A.** Use the strongest mechanism the provider offers: schema-constrained structured outputs (a JSON Schema with strict mode) or forcing a tool call whose input schema is the desired output. Design a compact schema with enums, typed fields, nullable unknowns and field descriptions. Always parse and validate in code (Pydantic or zod) plus business checks. On failure, retry once or twice with the validation errors fed back, and handle truncation (`max_tokens`) and refusals. Route persistent failures to fallbacks or human review.

**Q2. Why make fields nullable in extraction schemas?**

**A.** If every field is required and non-nullable, the model is pressured to produce a value even when the information isn't in the input, which encourages hallucinated order IDs, dates or amounts. Nullable fields (with instructions to use null when absent) give the model a legitimate way to express "not present", improving precision. Downstream code can then decide what to do with missing data (ask the user, flag for review).

**Q3. What's the difference between JSON mode and structured outputs with a schema?**

**A.** JSON mode guarantees syntactically valid JSON but not that it matches your fields, types or enums. The model may omit required keys or invent extra ones. Schema-constrained structured output uses the provided JSON Schema during decoding so the output conforms to the schema (within the supported subset), dramatically reducing parsing and validation failures. Even with schemas, you still validate semantics and business rules in code.

**Q4. How would you build an invoice extraction pipeline?**

**A.** Upload the document, run OCR or a vision-capable model, then do LLM structured extraction into a versioned schema (GSTIN, invoice number, date, line items with HSN and amounts in paise, taxes, total). Validate deterministically: schema, GSTIN format and checksum, date sanity, line totals summing to the invoice total, tax rates consistent. Use confidence and validation results to auto-approve or send to human review, store raw text, extraction and schema version for audit, and monitor field-level accuracy on a labelled eval set.

**Q5. When should you split a structured extraction into multiple calls?**

**A.** When the schema is very large or deeply nested (models make more errors and outputs risk truncation), when parts need different context (per-page extraction of long documents), when some fields require reasoning while others are simple, or when you want parallelism and partial retries. Splitting into focused extractions (header fields, line items per page, classification) and merging in code often improves accuracy and debuggability, at the cost of more calls.

## [133. Embeddings](../10-AI-Engineering/133-Embeddings.md)

**Q1. What are embeddings and how are they used?**

**A.** Embeddings are dense vectors produced by a model such that semantically similar inputs map to nearby points in vector space. Similarity is computed with cosine similarity or dot product. They're used for semantic search and RAG retrieval, recommendations (similar items or users), deduplication and clustering, classification with few labels, anomaly detection and dynamic example selection. Typically you embed a corpus offline, store vectors with metadata in a vector index, and embed queries online to retrieve nearest neighbours.

**Q2. Cosine similarity vs dot product vs Euclidean distance?**

**A.** Cosine similarity measures the angle between vectors, ignoring magnitude, and is the default for text embeddings. Dot product equals cosine when vectors are L2-normalized and is cheaper to compute, so many systems normalize and use the inner product. Euclidean (L2) distance measures straight-line distance, and for normalized vectors it's monotonically related to cosine. Use the metric the embedding model was trained or recommended for, and configure the vector index consistently.

**Q3. How do you choose an embedding model?**

**A.** Evaluate candidates on your own data with a retrieval benchmark (real queries with known relevant documents, measuring recall@k and MRR), covering your languages (Hindi, Hinglish, regional) and domain terms. Also weigh dimensions (storage and memory and speed), max input length, query/document input types, cost and rate limits, latency, and hosting constraints such as data residency or self-hosting. Public leaderboards (like MTEB) are a starting point, not the decision.

**Q4. What happens when you change embedding models?**

**A.** Vectors from different models live in different spaces and aren't comparable, so you must re-embed the entire corpus with the new model. Do it as a backfill job into a new index or column, dual-write new documents to both during migration, run retrieval evals comparing old and new, switch query embedding and search to the new index atomically, then retire the old one. Store the model and version alongside every vector to avoid mixing.

**Q5. What are limitations of embedding-based search?**

**A.** Embeddings capture general semantic similarity but can miss exact matches (IDs, SKUs, codes, specific numbers and prices), handle negation and fine-grained constraints poorly, drift on domain jargon, and return content that's similar but doesn't answer the query. They also need re-indexing on model changes. Mitigate with hybrid search (BM25 plus vectors), metadata filters, rerankers, query rewriting and domain evaluation.

## [134. Vector Databases](../10-AI-Engineering/134-Vector-Databases.md)

**Q1. How does a vector database find nearest neighbours quickly?**

**A.** It uses approximate nearest neighbour indexes instead of brute force. HNSW builds a multi-layer proximity graph and greedily navigates from coarse to fine layers toward the query, exploring a bounded candidate list (`ef_search`), which gives high recall with sub-linear latency. IVF clusters vectors and probes only the nearest clusters. Quantization (PQ, scalar, binary) compresses vectors to cut memory and speed up scans, often followed by reranking with full-precision vectors. Parameters trade recall against latency and memory.

**Q2. How do you handle metadata filters and multi-tenancy?**

**A.** Store filterable metadata (tenant, language, document type, ACLs, dates) with each vector and use filter-aware search. For multi-tenancy, either share an index with a mandatory server-enforced tenant filter, or partition per tenant (namespaces or table partitions) for isolation and easy deletion, with separate indexes for very large tenants. Watch for post-filtering returning too few results on small tenants: use pre-filtering, iterative scans or per-tenant partitions. Never trust a client-supplied tenant ID.

**Q3. pgvector or a dedicated vector database?**

**A.** Choose pgvector when you already run Postgres, have up to tens of millions of vectors, value transactions and joins with relational data, need row-level security and in-region data residency, and want low operational overhead and cost. Choose a dedicated or managed vector database (Pinecone, Qdrant, Weaviate, Milvus) for very large scale (hundreds of millions to billions), high QPS, advanced filtering, hybrid sparse-dense features, serverless scaling, or to keep vector workloads isolated from OLTP. Benchmark both on your data.

**Q4. How do you measure and tune vector search quality?**

**A.** Measure ANN recall@k against exact brute-force search on a sample of real queries, and end-to-end retrieval quality (recall@k and MRR of relevant documents) on labelled query-document pairs. Tune index parameters (HNSW M, ef_construction, ef_search, IVF nlist/nprobe, quantization) to reach target recall within latency and memory budgets. Monitor p95 latency, recall drift as data grows, and filter selectivity, and re-evaluate after embedding model changes.

**Q5. How do you keep a vector index in sync with source documents?**

**A.** Use stable chunk IDs derived from document ID and chunk position. On document create or update, re-chunk and re-embed, then atomically replace all chunks for that document (delete and insert in one transaction, or versioned upserts). On delete, remove its chunks. Drive this from change events (CDC, CMS webhooks or queue jobs) with idempotent workers, and store `updated_at`, source version and embedding model per chunk for audits and for filtering stale content. Run periodic reconciliation jobs to catch drift.

## [135. Pinecone + pgvector](../10-AI-Engineering/135-Pinecone-pgvector.md)

**Q1. How do you set up vector search in Postgres with pgvector?**

**A.** Enable the extension, add a `vector(n)` (or `halfvec(n)`) column with the embedding model's dimensionality, insert embeddings, and create an ANN index (HNSW with the operator class matching your metric, e.g. `vector_cosine_ops`, or IVFFlat after loading data). Query with `ORDER BY embedding <=> $query LIMIT k`, plus WHERE filters backed by B-tree indexes. Tune `hnsw.ef_search` (or `ivfflat.probes`) for the recall/latency trade-off, use iterative scans for selective filters, keep the index in memory, and use RLS or partitions for tenant isolation.

**Q2. How do Pinecone namespaces help multi-tenant RAG?**

**A.** A namespace is a partition within an index. Putting each customer's vectors in its own namespace means queries are scoped to that namespace, giving strong isolation, smaller search spaces and simpler operations like deleting all of a customer's data or reindexing one tenant. The server chooses the namespace from the authenticated tenant, never from client input. Metadata filters handle finer-grained constraints (language, document type, ACL groups) within a namespace.

**Q3. How do you keep Pinecone in sync with your primary database?**

**A.** Emit change events from the source of truth (transactional outbox or CDC with Debezium) to a queue. Idempotent workers re-chunk and re-embed changed documents, upsert new chunk IDs and delete obsolete ones (stable ID prefixes per document make this easy), and record the indexed version. Handle ordering with version checks, retries with backoff, and periodic reconciliation comparing source versions with indexed versions. With pgvector, the same update can happen in one database transaction.

**Q4. What are pgvector's limitations at scale?**

**A.** HNSW indexes are memory-intensive and build slowly on very large tables. A single Postgres primary handles writes and index maintenance, so heavy vector workloads can contend with OLTP traffic. Horizontal sharding is DIY (Citus or application-level). Filtered ANN needs careful tuning (iterative scans, partitions), and very high QPS may require read replicas. Beyond tens of millions of vectors or demanding latency at high QPS, dedicated vector databases often offer better performance per cost and simpler scaling.

**Q5. Which would you choose for a fintech startup in India building a document Q&A for customers?**

**A.** Likely pgvector on managed Postgres in the Mumbai region: data residency and regulatory comfort, RLS for per-customer isolation, transactional consistency with document metadata and permissions, lower cost and fewer vendors to assess for security. Start with HNSW on halfvec embeddings and a retrieval eval. Revisit a dedicated vector store if vector counts or QPS outgrow Postgres, choosing one with an Indian region or a self-hosted deployment.

## [136. Chunking Strategies](../10-AI-Engineering/136-Chunking-Strategies.md)

**Q1. How do you choose a chunking strategy for RAG?**

**A.** Start from the document structure. Help centres and FAQs chunk per question or section, policies and manuals by headings, code by functions, tables with headers kept, and transcripts by speaker windows. Within segments, apply token-based recursive splitting to a target size (often 300–800 tokens with 10–20% overlap). Enrich chunks with titles and section paths (or LLM-generated context) and rich metadata. Then tune size, overlap and strategy using a retrieval evaluation set (recall@k, MRR, answer faithfulness) on real queries.

**Q2. What problems do too-large and too-small chunks cause?**

**A.** Large chunks mix multiple topics, so their embeddings are less specific, retrieval precision drops, irrelevant text consumes context tokens and you may exceed embedding input limits. Small chunks lose surrounding context (pronouns, conditions, headings), retrieve fragments that don't answer the question, and require more chunks per query, increasing noise. Parent-child retrieval combines small chunks for matching with larger parents for context.

**Q3. How do you handle tables and PDFs?**

**A.** Use layout-aware parsers or vision models to extract text with structure (headings, reading order, tables, page numbers), and remove repeated headers and footers. For tables, keep the header row with each chunk of rows or convert rows into self-describing sentences, and store the full table as a parent for context. Keep page numbers in metadata for citations. For scanned PDFs, use OCR with quality checks. Validate extraction on samples, because parsing errors silently poison retrieval.

**Q4. What is contextual retrieval?**

**A.** Before embedding and keyword-indexing each chunk, you prepend a short description of where the chunk fits in its document (generated by an LLM given the whole document), plus the title and section path. This disambiguates chunks like "The limit is ₹10,000 per day" by adding what limit and which product. Anthropic reported large reductions in retrieval failures, especially combined with BM25 and reranking. The cost is an ingestion-time LLM call per chunk, reduced with prompt caching of the document.

**Q5. How do you keep chunks up to date when documents change?**

**A.** Give chunks stable IDs derived from the document ID and position, store source version and `updated_at` in metadata, and on each document change re-parse, re-chunk and re-embed it, atomically replacing all its chunks (delete and insert or versioned upsert). Drive this from CMS webhooks or CDC with idempotent workers. Filter out expired or superseded content using effective dates, and reconcile periodically, so the assistant never cites outdated policies.

## [137. RAG — Full Pipeline](../10-AI-Engineering/137-RAG-Full-Pipeline.md)

**Q1. Walk me through a production RAG system.**

**A.** Ingestion is event-driven: load documents from sources, parse and clean, chunk by structure, enrich with titles and context, embed in batches, and index into vector and keyword stores with metadata (tenant, ACLs, language, dates, source). At query time: input guardrails, then condense the conversational question into a standalone query and route (RAG vs tools). Run hybrid retrieval with permission filters, rerank to the best few chunks, and assemble a prompt with sources tagged by IDs plus instructions to answer only from them with citations or say "I don't know". Stream the answer, validate citations, apply output guardrails, and log traces and feedback for evaluation and continuous improvement.

**Q2. How do you prevent the assistant from leaking documents a user shouldn't see?**

**A.** Enforce permissions in retrieval, never in the prompt. Copy document-level ACLs (tenant, groups, roles) into chunk metadata at ingestion, and filter every query by the authenticated user's entitlements (namespaces, partitions, RLS or metadata filters). Re-sync ACL changes promptly. Audit-log retrievals, and test with users of different roles. The LLM only sees what it's allowed to see, so it can't leak the rest.

**Q3. Why do RAG systems give wrong answers even with good documents?**

**A.** Usually retrieval failures: poor chunking split the answer, the query was conversational or in another language and didn't match, embeddings missed exact terms (needing hybrid search), filters were too strict or loose, top-k was too small, or reranking was missing. Sometimes generation failures: the prompt didn't force grounding, the model mixed in prior knowledge, conflicting or outdated chunks were retrieved, or the context was too long. Diagnose with traces and separate retrieval metrics (recall@k) from answer metrics (faithfulness, correctness).

**Q4. RAG vs fine-tuning — when to use which?**

**A.** Use RAG for knowledge that changes, is large or private, needs citations or must respect permissions. Updates are immediate via the index and there's no retraining. Use fine-tuning to change behaviour, style or format, improve performance on a narrow task with many examples, or cut prompt size and cost at scale, not primarily to inject facts. They combine well: a fine-tuned smaller model can be the generator in a RAG system, or a fine-tuned embedding model can improve retrieval.

**Q5. How do you make RAG fast enough for chat?**

**A.** Keep retrieval in tens of milliseconds (ANN indexes, filtered queries, warm caches), use a small fast model for query rewriting (or skip it when there's no history), rerank a bounded candidate set with a fast cross-encoder, limit context to the top few chunks, cache frequent queries and static prompt parts (prompt caching), stream the generation to cut perceived latency, and parallelize independent steps (retrieval plus user-data tool calls). Set a latency budget per stage and monitor TTFT and p95.

## [138. Hybrid Search (BM25 + Vector)](../10-AI-Engineering/138-Hybrid-Search-BM25-Vector.md)

**Q1. Why use hybrid search instead of vector search alone?**

**A.** Vector search captures semantic similarity (paraphrases, synonyms, cross-lingual matches) but is weak on exact tokens such as IDs, SKUs, error codes, names, numbers and rare jargon. BM25 keyword search nails exact terms but misses meaning, synonyms and typos. Real queries mix both signals, so running both and fusing the results improves recall and robustness across query types, which directly improves RAG answer quality, especially when followed by a reranker.

**Q2. Explain Reciprocal Rank Fusion.**

**A.** RRF combines multiple ranked lists by summing, for each document, 1/(k + rank) across the lists where it appears, with k typically 60. It relies only on ranks, so it doesn't need score normalization between incomparable scoring systems like BM25 and cosine similarity. Documents ranked highly by several retrievers rise to the top. It's simple, robust, parameter-light, supports weights per list, and is widely implemented in search engines.

**Q3. How does BM25 work?**

**A.** BM25 scores a document for a query by summing over query terms the term's inverse document frequency (rare terms weigh more) multiplied by a saturating function of the term's frequency in the document (controlled by k1), normalized by document length relative to the average (controlled by b). It requires an inverted index and analyzers for tokenization, case folding, stemming and stopwords, which must suit the languages involved.

**Q4. How would you implement hybrid search in Postgres?**

**A.** Store a tsvector column (generated from title and content, with an appropriate text search configuration; 'simple' preserves codes) with a GIN index, alongside a pgvector embedding column with an HNSW index. Run both queries with the same tenant and ACL filters, each returning ranked top-N IDs (CTEs with row_number), then fuse with RRF in SQL or application code and pass the top results to a reranker. For true BM25 scoring, use an extension like ParadeDB's pg_search, or a search engine such as OpenSearch.

**Q5. How do you tune hybrid search?**

**A.** Build a labelled retrieval eval set covering query types (natural language, Hinglish, identifier-heavy, typos). Measure recall@k and MRR for vector-only, BM25-only and hybrid configurations, then tune candidate depth per retriever, fusion method and weights (RRF k or score weights, α), analyzers (stemming, transliteration, synonyms), and query-aware routing that boosts BM25 for identifier queries. Re-run the evals when the corpus, embedding model or analyzers change.

## [139. Reranking](../10-AI-Engineering/139-Reranking.md)

**Q1. Why add a reranker after retrieval?**

**A.** First-stage retrievers (bi-encoder vectors, BM25) are built for speed and recall over huge corpora, so their top results contain related but non-answering passages. A cross-encoder reranker jointly reads the query with each candidate and scores true relevance, capturing nuances like product variants, negation and specificity. Reranking the top 30–100 candidates and keeping the best 3–8 raises precision, so the LLM gets better context with fewer tokens, improving answer accuracy, reducing hallucinations and cutting cost.

**Q2. Bi-encoder vs cross-encoder — what's the difference?**

**A.** A bi-encoder embeds queries and documents independently into vectors, so document vectors can be precomputed and searched with ANN in milliseconds, but query-document interactions are limited to vector similarity. A cross-encoder processes the concatenated query and document through the model with full attention between them, producing a much more accurate relevance score. It can't be precomputed and costs one model pass per candidate, so it's used only on a small candidate set.

**Q3. How do you choose the number of candidates and outputs?**

**A.** Candidate depth N sets the recall ceiling: the answer must be in the retrieved set for the reranker to surface it. Measure recall@N of first-stage retrieval and pick N where recall plateaus within the reranker's latency budget (often 30–100). Output K depends on the LLM's context budget and typical answer needs (often 3–8 chunks). Apply a calibrated score threshold so weak candidates are dropped, enabling "I don't know" behaviour. Tune both on a labelled eval set.

**Q4. When would you use an LLM as a reranker?**

**A.** When you need ranking criteria beyond pure semantic relevance that are easy to express in instructions (prefer the latest policy version, prefer official sources, match the user's product or plan), when no good multilingual cross-encoder exists for your languages, or for low-volume, high-value queries. The trade-offs are higher latency and cost and the need to parse and validate structured outputs. A cheap fast model with listwise ranking of around 20 candidates is a common compromise.

**Q5. What is MMR and why use it?**

**A.** Maximal Marginal Relevance selects results iteratively, maximizing a weighted combination of relevance to the query minus similarity to already-selected results. It prevents filling the context with near-duplicate chunks (the same FAQ copied across articles, or overlapping chunks), improving coverage of different relevant aspects and using the token budget efficiently. Combine it with simple dedupe by document or section.

## [140. Tool Use / Function Calling](../10-AI-Engineering/140-Tool-Use-Function-Calling.md)

**Q1. How does function calling work end to end?**

**A.** You send the model a list of tools with names, descriptions and JSON-schema parameters, along with the conversation. If the model decides a tool is needed, it returns a structured tool call (name plus arguments) instead of a final answer. Your application validates the arguments, checks authorization, executes the function (API, DB, search) and returns the result as a tool-result message linked to the call ID. The model incorporates the result and either calls more tools or answers. You loop with limits on iterations and time.

**Q2. How do you make tool use safe?**

**A.** Never let the model control identity or privileges: tools get the user from the authenticated session and verify ownership of any resource IDs the model provides. Design narrow, least-privilege tools (no generic SQL or shell), validate every argument server-side, enforce business limits in code (refund caps, rate limits), require explicit user confirmation or human approval for destructive or money-moving actions, make write tools idempotent, treat tool outputs and retrieved content as untrusted (prompt injection), and audit-log every call.

**Q3. What makes a tool description good?**

**A.** A clear, action-oriented name. A description explaining what the tool does, when to use it and when not to, and any prerequisites (like user confirmation). Precisely described parameters with types, formats, units and examples (`amount_paise`, ISO dates, enums). Concise, structured outputs with only relevant fields, and informative error messages the model can act on. Test with evals, since the model's tool selection depends heavily on these descriptions.

**Q4. How do you handle tool errors and long-running tools?**

**A.** Return errors as tool results (flagged as errors) with clear codes and messages so the model can retry with corrected arguments, ask the user for missing info, or apologize and escalate. Apply per-tool timeouts, retries for transient failures and circuit breakers. For long-running operations (report generation, bookings with external providers), return a job ID immediately and let the model tell the user it's in progress, completing asynchronously via notifications or follow-up polling tools.

**Q5. What is MCP and why does it matter?**

**A.** The Model Context Protocol is an open standard for connecting AI applications (clients) to external tools, prompts and data resources exposed by servers through a common interface for discovery, invocation and authentication. It avoids building bespoke integrations for every app-tool pair, enables an ecosystem of reusable servers (databases, SaaS, internal APIs) and makes tools portable across AI clients. Teams still apply the same security principles of least privilege, auth and auditing on MCP servers.

## [141. ReAct Pattern](../10-AI-Engineering/141-ReAct-Pattern.md)

**Q1. What is the ReAct pattern?**

**A.** ReAct interleaves reasoning and acting: the model thinks about what it needs, takes an action (a tool call), observes the result, and repeats until it can answer. Grounding each reasoning step in real observations makes agents more accurate and interpretable than reasoning alone (which can hallucinate facts) or acting alone (which lacks planning). Modern implementations use native tool calling in a loop, where the model's intermediate text or thinking serves as the "thought".

**Q2. How do you prevent agents from looping or running away?**

**A.** Impose hard limits (maximum steps, wall-clock timeouts, token and cost budgets per task). Detect repeated identical tool calls or oscillation and inject feedback or stop. Return informative tool errors so the model can change approach. Keep tool sets small and well-described per task. Summarize state to avoid context bloat. Always end with a graceful fallback (partial answer, human handoff) when limits are hit, and monitor steps per task and budget-exhaustion rates in production.

**Q3. When should you use a fixed workflow instead of an agent?**

**A.** When the steps are known in advance and don't depend on intermediate discoveries (fetch order, check policy, respond), when latency must be predictable and low, when actions are high-risk and require deterministic control and auditability, or when cost per request must be tight. Workflows (code-orchestrated chains, routers, parallel calls) are cheaper, faster and easier to test. Reserve agentic loops for open-ended tasks where the path varies, and often combine them: workflow routing plus an agent for the ambiguous branch.

**Q4. How do you evaluate and monitor an agent?**

**A.** Build scenario-based eval suites with fixtures (mock users, orders, tool responses) and expected outcomes. Measure task success (automated checks plus LLM-as-judge with human calibration), tool-call correctness, steps per task, latency, cost, safety-policy violations and escalation rates. In production, trace every step (prompts, tool calls, arguments, results, tokens, latency), sample traces for review, collect user feedback, alert on spikes in errors, loops or cost, and replay failed traces after fixes.

**Q5. What's plan-and-execute and how does it differ from ReAct?**

**A.** Plan-and-execute separates planning from execution. The model first generates an explicit multi-step plan, then an executor (code, or a cheaper model) carries out the steps, re-planning only if something fails. ReAct decides one step at a time based on the latest observation. Plan-and-execute can be cheaper and more controllable, with fewer expensive reasoning calls and plans that can be validated or approved up front, but it's less adaptive to surprises. ReAct adapts continuously at higher per-step cost.

## [142. LangChain Basics](../10-AI-Engineering/142-LangChain-Basics.md)

**Q1. What is LangChain and what problems does it solve?**

**A.** LangChain is a framework offering standardized interfaces and many integrations for LLM application components: chat models across providers, prompt templates, output parsers and structured output, document loaders, text splitters, embeddings, vector stores, retrievers and tools. With LCEL you compose them into chains that support streaming, async, batching, retries and fallbacks. It speeds up prototyping and makes components swappable. LangGraph handles stateful agents, and LangSmith handles tracing and evaluation.

**Q2. What is LCEL?**

**A.** The LangChain Expression Language is a declarative way to compose Runnables using the pipe operator, e.g. `prompt | model | parser`, plus constructs like `RunnableParallel` for fan-out, `RunnablePassthrough` to forward inputs, and `RunnableLambda` for custom functions. Every composed chain is itself a Runnable with `invoke`, `batch`, `stream` and async methods, and supports `with_retry` and `with_fallbacks`, giving consistent streaming and tracing across the pipeline.

**Q3. What are the downsides of using LangChain?**

**A.** Abstraction overhead can obscure what prompts and requests are actually sent, making debugging and performance tuning harder. The library evolves quickly, causing breaking changes and dependency sprawl. New provider features may lag behind direct SDKs, and complex chains can become hard to reason about. Mitigations are pinning versions, using tracing (LangSmith), keeping chains simple, and using direct SDKs or LangGraph for core logic while using LangChain integrations where they save real effort.

**Q4. How would you build a RAG app with LangChain?**

**A.** For ingestion, load documents with loaders, split them with recursive or Markdown splitters, add metadata (tenant, doc ID, URL, language) and add them to a vector store like PGVector or Pinecone with stable IDs. At runtime, create a retriever with filters, compose `RunnableParallel(context=retriever | format_docs, question=passthrough) | prompt | chat_model | StrOutputParser()`, stream the output through an API endpoint, add fallbacks and retries, trace with LangSmith, and evaluate retrieval and answers with an eval set. For conversational or agentic behaviour, move orchestration to LangGraph.

**Q5. LangChain vs LangGraph — when to use which?**

**A.** Use LangChain components and LCEL for linear or simple branching pipelines like a RAG chain, extraction or summarization, where data flows one way. Use LangGraph when you need explicit state, loops (agents calling tools repeatedly), conditional routing, persistence and checkpointing across turns, human-in-the-loop approvals, or multi-agent coordination, i.e. controllable, durable workflows. They interoperate: LangGraph nodes often use LangChain models, retrievers and tools.

## [143. LangGraph](../10-AI-Engineering/143-LangGraph.md)

**Q1. What is LangGraph and why use it over simple chains?**

**A.** LangGraph models an LLM application as a graph of nodes (functions) over a shared typed state, with normal and conditional edges, including cycles. That makes branching, agent loops, persistence, human approval steps and multi-agent coordination explicit and controllable. Simple chains are linear pipelines. LangGraph adds stateful orchestration with checkpointing, so conversations and long tasks can resume after failures, be inspected step by step and be paused for humans, which is critical for production agents.

**Q2. How do checkpointers work and what do they enable?**

**A.** A checkpointer persists the graph state after each step under a thread ID, in memory, SQLite, Postgres or Redis. On the next invocation with the same thread ID, the graph loads the latest state, giving multi-turn memory. If a process crashes, execution can resume from the last checkpoint. Interrupts rely on checkpoints to pause and later resume, and you can list historical checkpoints to inspect or re-run from earlier states (time travel) for debugging. Nodes should be idempotent, because a step may re-run after failure.

**Q3. How do you implement human-in-the-loop approval?**

**A.** Put the sensitive action behind a node that calls `interrupt()` with the details to review (refund amount, customer, reason). The graph pauses, the state is checkpointed, and the caller sees the interrupt payload, which you surface in a supervisor UI or queue. When a human decides, resume the same thread with `Command(resume=decision)`. The node continues with that decision (executing an idempotent action, or declining), and the graph proceeds. Enforce RBAC on who can resume, and audit-log decisions.

**Q4. How do you prevent infinite loops in LangGraph agents?**

**A.** Set a recursion limit per run, track step counts or budgets in state and route to END or escalation when they're exceeded, add loop-detection logic (repeated identical tool calls), use timeouts per node, and design conditional edges with clear exit conditions (e.g., `tools_condition` exits when the model stops requesting tools). Monitor runs that hit limits, and route them to human fallback.

**Q5. How would you structure a production agent with LangGraph?**

**A.** A typed, compact state (messages, IDs, flags, summaries). A cheap classification or router node, with deterministic nodes for known workflows and an LLM-plus-tools loop only for open-ended paths. Tool nodes enforce authz and policy. Approval interrupts guard high-impact actions. A Postgres checkpointer keys threads by user and conversation. Recursion limits and timeouts apply throughout, updates stream to the UI, and the whole thing is wrapped in an API service with tracing (LangSmith or OpenTelemetry), evals per node and end-to-end, and versioned prompts and graphs.

## [144. Multi-Agent Systems](../10-AI-Engineering/144-Multi-Agent-Systems.md)

**Q1. When would you use a multi-agent system instead of a single agent?**

**A.** When the task decomposes into parts that benefit from separation: independent subtasks that can run in parallel (research across sources), distinct domains with different tools, policies and permissions (payments vs orders vs account), subtasks needing large private context (code exploration), or quality loops with a dedicated critic. A single agent is better for tightly coupled tasks, simple Q&A, and strict latency or cost budgets. Start with one well-tooled agent and split only when evals show tool confusion, context overflow or clear parallelism gains.

**Q2. Describe the orchestrator-worker pattern.**

**A.** A lead (orchestrator) agent analyzes the request, makes a plan and delegates subtasks to specialist worker agents with structured briefs (goal, constraints, known facts, output format). Workers run with their own focused prompts, tools and context windows, often in parallel, and return structured findings with evidence. The orchestrator synthesizes the final result, reconciles conflicts, possibly requests more work within budget, and owns the final answer. Budgets, fan-out caps and tracing keep it controlled.

**Q3. What are the main costs and risks of multi-agent systems?**

**A.** Token usage and latency multiply because every agent has its own prompts, reasoning and tool outputs, often several-fold to an order of magnitude more than a single chat. Coordination failures occur: lost constraints in handoffs, contradictory results, duplicated work, infinite delegation or handoff loops, and error propagation where one agent's hallucination is treated as fact. Debugging and evaluation are harder, and there are more surfaces for prompt injection and permission mistakes. Mitigate with clear contracts, structured briefs, budgets, cheaper worker models, verification of critical facts, and end-to-end tracing and evals.

**Q4. How do agents share information safely and efficiently?**

**A.** Through explicit, structured interfaces rather than dumping full conversations: concise briefs in, and structured results with evidence or citations out, plus a shared state or blackboard (e.g., LangGraph state) for discovered facts the orchestrator curates. Pass only what each agent needs (context isolation), keep identities and permissions from the authenticated session (every worker's tools enforce authz), and treat other agents' outputs as claims to verify when they drive important decisions.

**Q5. How do you evaluate a multi-agent system?**

**A.** At two levels. Per agent: unit evals for each specialist on its subtask (tool selection accuracy, correctness of findings, format adherence). End to end: scenario suites measuring task success, answer quality and faithfulness, latency, cost per task, number of agents and steps used, handoff loops, and safety violations. Compare against a single-agent baseline to justify the added complexity. In production, use trace trees (orchestrator to workers to tools), sample reviews, and dashboards for cost and failure patterns.

## [145. Agent Memory Types](../10-AI-Engineering/145-Agent-Memory-Types.md)

**Q1. What types of memory does an LLM agent need?**

**A.** Short-term or working memory holds the current conversation and task state within the context window (recent messages, tool results, plan), managed by windows, trimming and summaries and persisted per thread. Long-term memory spans sessions. Semantic memory holds stable facts and preferences, episodic memory holds past events and interactions with timestamps, and procedural memory holds how-to knowledge such as instructions, rules and learned playbooks. Each has different storage (profile tables, event logs with embeddings, versioned prompts) and retrieval strategies.

**Q2. How do you manage long conversations within the context window?**

**A.** Keep the system prompt and the user's goal, a sliding window of the last N turns verbatim, and a running summary of older turns updated when history exceeds a token budget. Store task state in structured fields (IDs, steps done, pending actions) rather than prose. Compact large tool outputs into digests while keeping full data outside the prompt. Retrieve older relevant details on demand via search over the conversation's history. Use prompt caching for stable prefixes.

**Q3. How do you decide what to store in long-term memory?**

**A.** Store durable, useful and allowed information: explicit preferences ("reply in Hindi", "vegetarian"), stable facts (home city, membership tier), important events and commitments (a complaint and compensation, a promised callback). Extract candidates with an LLM into a schema including confidence and sensitivity. Skip trivia and transient details, and never store secrets or sensitive data without explicit consent. Prefer explicit statements over inferences, resolve conflicts by recency and explicitness, and apply TTLs and decay so memory stays accurate.

**Q4. How do you retrieve relevant memories?**

**A.** Load small semantic profiles fully (or by keys relevant to the task). For episodic memory, embed the current query and score past episodes by a weighted combination of semantic relevance, recency decay and importance (as in Generative Agents), returning the top few within a token budget. Filter by tenant, user and expiry. Inject memories in clearly delimited tags as reference data, not instructions, so injected content can't hijack behaviour.

**Q5. What privacy and safety concerns apply to agent memory?**

**A.** Consent and purpose limitation (DPDP Act, GDPR): only remember what users expect and agree to, especially sensitive categories. Transparency and control: let users view, edit and delete memories and turn memory off. Isolation: scope memories by tenant and user with enforced access controls. Security: encryption at rest, audit logs, retention policies and deletion on account closure. Correctness: avoid stale or wrong facts with recency, verification and expiry. Injection risk: memories derived from user input may contain malicious instructions, so treat them as data.

## [146. RAG Evaluation (Ragas)](../10-AI-Engineering/146-RAG-Evaluation-Ragas.md)

**Q1. How do you evaluate a RAG system?**

**A.** Evaluate retrieval and generation separately and end to end. For retrieval, measure context recall, precision and ranking (recall@k, MRR, nDCG) against labelled relevant documents or reference answers. For generation, measure faithfulness (claims supported by context), answer relevancy, correctness versus references, citation validity, format and language. Add system metrics (latency, cost, "I don't know" rate). Use a versioned, representative eval dataset (expert golden Q&A, sampled production questions, reviewed synthetic data, plus unanswerable and adversarial cases), run it in CI against a baseline, and monitor production with sampled LLM judges and user feedback.

**Q2. What is faithfulness and how is it measured?**

**A.** Faithfulness, or groundedness, measures whether every factual claim in the answer is supported by the retrieved context, i.e. the absence of hallucination relative to sources. LLM-assisted evaluation decomposes the answer into atomic claims and asks a judge model whether each is entailed by the context. The score is the fraction of supported claims. NLI models can also be used. It's critical for support, legal and finance, where answers must reflect official documents exactly.

**Q3. How do you build an evaluation dataset when you have no labels?**

**A.** Start small but real. Have domain experts write 100–200 representative questions with reference answers and source documents. Sample anonymized production queries and label a subset. Generate synthetic questions from documents with an LLM (Ragas test-set generation), covering single-hop, multi-hop and reasoning types, then have humans review. Include unanswerable, ambiguous, multilingual (Hindi, Hinglish) and adversarial cases. Version the dataset, keep a held-out test split, and grow it continuously from production failures.

**Q4. Can you trust LLM-as-judge metrics?**

**A.** Partially. They scale well and correlate reasonably with human judgement when well designed, but they have biases (verbosity, position, self-preference) and variance. Mitigate with a strong judge model at temperature 0, fixed rubric prompts, decomposed checks (claim-level rather than overall), calibration against a human-labelled sample (track agreement), deterministic metrics where possible (exact-match fields, citation ID validity, retrieval recall), and spot human review, especially for launch decisions.

**Q5. How do you prevent regressions when changing prompts, models or chunking?**

**A.** Treat every component as versioned configuration: prompt version, model, embedding model, chunking parameters, index snapshot. Run the offline eval suite on every PR or nightly, compare against the main baseline with per-segment metrics, and block merges when key metrics (faithfulness, context recall, correct refusals) drop beyond thresholds. Roll out behind flags with online sampling and alerting, keep the previous configuration for instant rollback, and add each production failure to the dataset.

## [147. LangSmith Observability](../10-AI-Engineering/147-LangSmith-Observability.md)

**Q1. What should you trace in an LLM application?**

**A.** Every step of the request as nested spans: input guardrails, query rewriting, retrieval (query, filters, doc IDs and scores), reranking, each LLM call (model, parameters, prompt template and version, rendered prompt with redaction, output, tokens including cached, cost, TTFT, latency, stop reason), tool calls (name, arguments, results, errors), agent iterations, output validation and guardrail decisions, plus request context (hashed user, tenant, feature, app version, experiment variant). Attach user feedback and evaluation scores to the trace so failures can be investigated and turned into eval cases.

**Q2. How do you debug a wrong answer from a RAG assistant in production?**

**A.** Find the trace (via the feedback link or request ID) and inspect it step by step. Was the query rewritten correctly? Did retrieval return the right documents (check IDs, scores, filters, outdated docs)? Did reranking drop the right chunk? Did the prompt version or model change recently? Did the model cite sources that don't support the claim (generation issue)? Did a tool fail silently? Reproduce in a playground with the same inputs, fix the root cause (data, retrieval, prompt or model), add the case to the eval set, and verify with an offline experiment before redeploying.

**Q3. How do you track and control LLM costs?**

**A.** Record token usage and computed cost per call, tagged by feature, tenant, user tier, model and prompt version. Build dashboards and budgets with alerts on daily spend and anomalies (sudden token spikes, agent loops), monitor cache hit rates, and attribute costs back to product features. Combine with controls: per-tenant quotas, max tokens, step limits, model routing, caching and batch APIs (Topic 153).

**Q4. How do you handle privacy in LLM observability?**

**A.** Minimize and protect what's captured. Redact PII (phones, emails, UPI IDs, addresses, OTPs) before sending traces to third-party platforms, hash user IDs, sample full payloads, restrict access with RBAC, set retention limits, and encrypt data. Consider self-hosted observability (Langfuse, or self-hosted LangSmith for enterprise) when regulations or contracts require data to stay in India. Document what's logged in privacy notices and honour deletion requests.

**Q5. LangSmith vs OpenTelemetry-based observability?**

**A.** LangSmith is purpose-built for LLM apps. It gives rich, automatic tracing for LangChain and LangGraph, prompt and response views, datasets and experiments, online evaluators, annotation queues and feedback, which accelerates the quality workflow. OpenTelemetry with GenAI semantic conventions is vendor-neutral, integrates LLM spans into existing distributed tracing and APM (Datadog, Grafana) and avoids lock-in, but evaluation and dataset features come from other tools. Many teams use both: OTel for infrastructure-wide traces, plus an LLM platform (LangSmith or Langfuse) for evals and prompt iteration.

## [148. LLM Caching](../10-AI-Engineering/148-LLM-Caching.md)

**Q1. What kinds of caching apply to LLM applications?**

**A.** An exact-match response cache for repeated identical inputs (deterministic tasks), a semantic cache for paraphrased, non-personalized questions, provider-side prompt caching for long shared prompt prefixes (system prompts, tools, documents, examples), KV and prefix caching in self-hosted inference servers, and component caches for embeddings (by content hash), retrieval results, reranker scores and read-only tool results. Each has different hit rates and risks. Combine them with versioned keys, scoping and TTLs.

**Q2. How does provider prompt caching work and how do you maximize it?**

**A.** The provider stores the processed state of a prompt prefix, so later requests with the identical prefix skip reprocessing those tokens, which are billed at a discount and with lower latency. Maximize hits by placing stable content first (tools, system instructions, few-shot examples, large reference documents) and variable content last (retrieved chunks, conversation, the question), marking cache breakpoints where required (Anthropic `cache_control`), avoiding per-request values (timestamps, names) in the prefix, and keeping traffic frequent enough relative to the cache TTL. Verify savings with the usage fields.

**Q3. What are the risks of semantic caching and how do you mitigate them?**

**A.** False hits, where a semantically similar but materially different question gets a wrong answer (UPI vs card refunds, different products or cities), plus stale answers after policy changes and cross-user leakage of personalized content. Mitigate by caching only non-personalized intents, using a high, tuned similarity threshold plus an intent or entity match, scoping by tenant, language and knowledge-base version, applying TTLs and event-driven invalidation, storing sources with answers, and auditing hit precision regularly.

**Q4. How do you keep cached answers fresh?**

**A.** Include versions in the cache key (prompt version, model, knowledge-base or index version) so changes automatically bypass old entries. Do event-driven invalidation when documents or policies update (delete entries tagged with the affected doc IDs). Use TTLs proportional to volatility (seconds for live statuses, hours for FAQs), and never cache time-sensitive or personalized responses globally. Monitor staleness incidents.

**Q5. Where does caching NOT make sense?**

**A.** For personalized or account-specific responses (unless scoped per user with short TTLs), real-time data (live order status, prices, scores beyond seconds), creative tasks where variety is desired, safety-critical or regulated advice where every answer must reflect current context and checks, and low-repetition workloads where hit rates won't justify the complexity. In those cases, focus instead on prompt caching for the static prefix and on cost controls.

## [149. Guardrails + Safety](../10-AI-Engineering/149-Guardrails-Safety.md)

**Q1. How do you defend an LLM app against prompt injection?**

**A.** Assume injection will sometimes succeed and limit its impact. Keep privileges and business rules in code (tools enforce authz, limits and confirmations), give agents least-privilege, task-specific tools (no raw shell or SQL), and clearly delimit untrusted content (user input, documents, web pages, emails, tool results) as data. Separate agents that read untrusted content from those that can act, and require human approval for actions derived from untrusted sources. Add input classifiers and heuristics for injection attempts, filter outputs for exfiltration (external links and images, secrets), monitor, and run red-team suites, including multilingual attacks.

**Q2. What does a layered guardrail architecture look like?**

**A.** At the edge: authentication, rate limits and size caps. Input guards for PII redaction, abuse and self-harm detection, injection signals and scope checks. Context controls: system policies, tagged untrusted content and permission-filtered retrieval. Tool controls: authz from the session, argument validation, policy limits, confirmations, human-in-the-loop and idempotency. Output guards: moderation, PII leakage checks, commitment and policy validation, grounding and citation checks, schema validation and safe rendering. Then logging, monitoring, red-teaming and incident response with kill switches.

**Q3. What is "excessive agency" and how do you avoid it?**

**A.** Excessive agency is giving an LLM agent more functionality, permissions or autonomy than necessary, so a manipulated or mistaken model can cause harm: issuing refunds, deleting data, sending emails, executing code. Avoid it by exposing only the minimum tools needed per task with narrow scopes, using user-scoped credentials rather than admin service accounts, enforcing limits and approvals in code for high-impact actions, logging and alerting on unusual action patterns, and keeping humans in the loop where the cost of error is high.

**Q4. How do you prevent the assistant from leaking sensitive data?**

**A.** Don't give the model data it shouldn't reveal. Use permission-filtered retrieval, user-scoped tools and no secrets in prompts, and keep system prompts free of confidential information (assume they can leak). Redact PII in inputs and logs, check outputs for PII and other users' data, block exfiltration channels (external images and links), apply data minimization and retention limits, and comply with consent requirements (DPDP Act). Test with red-team prompts that try to extract other users' data or internal instructions.

**Q5. How do you balance safety with helpfulness?**

**A.** Measure both: attack success rate on adversarial suites and false-refusal rate on benign, realistic prompts (including colloquial Hindi or Hinglish that can trip naive filters). Tune classifier thresholds and policies on both sets, prefer graceful redirects and safe alternatives over blunt refusals, escalate ambiguous cases to humans, and review samples regularly. Overly strict guardrails damage user experience and push users to unsafe workarounds, so safety should be targeted at real risks.

## [150. Fine Tuning Basics](../10-AI-Engineering/150-Fine-Tuning-Basics.md)

**Q1. When should you fine-tune instead of using prompting or RAG?**

**A.** Fine-tune when evals show a persistent gap that better prompts, examples, RAG or model routing can't close, and you have quality data. Typical cases are strict format or style consistency, high-volume narrow tasks (classification, extraction) where a smaller fine-tuned model cuts cost and latency, domain or language fluency (brand voice, Hindi or Hinglish replies, specialized jargon), and on-prem deployment of open models. Use RAG for knowledge that changes or must be cited. Fine-tuning isn't a good way to keep facts current.

**Q2. What are LoRA and QLoRA?**

**A.** LoRA (Low-Rank Adaptation) freezes the pretrained weights and trains small low-rank matrices added to selected layers, so only a tiny fraction of parameters is learned. Training is cheaper, adapters are small, and many adapters can be swapped or served on one base model. QLoRA additionally loads the base model in 4-bit quantized form while training LoRA adapters in higher precision, drastically reducing GPU memory so large models can be fine-tuned on a single GPU with little quality loss.

**Q3. How do you prepare data for fine-tuning?**

**A.** Define the target behaviour and collect high-quality examples in the model's chat format: expert-written responses, curated and anonymized production conversations, and corrected or reviewed synthetic data. Cover edge cases, refusals, escalations and all languages you serve, and remove PII and secrets. Dedupe, balance classes or intents, and split into train, validation and a separately curated held-out test set never used for training. For preference tuning, gather chosen-vs-rejected pairs. Version datasets and document sources.

**Q4. What can go wrong with fine-tuning?**

**A.** Overfitting to the training set and catastrophic forgetting of general abilities, degraded safety behaviour (weaker refusals), memorization of sensitive data present in training examples, learning bad habits from noisy data, and maintenance costs when the base model is upgraded or policies change (retrain and re-evaluate). Also licensing or provider-terms issues, and false confidence if evaluation reuses training-like data. Mitigate with clean, diverse data, few epochs and a modest learning rate, a held-out eval plus regression and safety suites, and versioned pipelines.

**Q5. What's the difference between SFT and DPO?**

**A.** Supervised fine-tuning trains the model to imitate target responses for given prompts (maximum likelihood on demonstrations), teaching format, style and task behaviour. Direct Preference Optimization trains on pairs of preferred and rejected responses for the same prompt, increasing the likelihood of preferred outputs relative to rejected ones without a separate reward model or RL loop, which shapes qualities like helpfulness, tone and safety that are easier to compare than to demonstrate. They're often combined: SFT first, then DPO.

## [151. AI System Design at Scale](../10-AI-Engineering/151-AI-System-Design-at-Scale.md)

**Q1. How do you estimate capacity and cost for an LLM feature?**

**A.** Start from usage: users, conversations per user, turns per conversation and peak factors. That gives turns per second at peak. Estimate tokens per turn (system prompt, tools, retrieved context, history and output) and multiply to get tokens per day and tokens per minute at peak. Apply prices per input and output token (with cache discounts) to get cost per day and per conversation, and compare with the budget and the provider's rate limits. Then design optimizations (prompt caching, model routing, response caching, context trimming, batch APIs) and re-estimate. If self-hosting, translate tokens per second into GPU count using benchmarked throughput.

**Q2. What's an LLM gateway and why is it central at scale?**

**A.** It's an internal service between your apps and model providers that standardizes requests and responses and hosts cross-cutting concerns: model aliases and routing (cheap vs capable models), retries, timeouts and provider fallback with circuit breakers, per-tenant quotas and rate limiting, response and semantic caching, prompt-cache-friendly assembly, token and cost metering and attribution, logging with PII redaction, guardrail hooks and A/B experiments on models. It decouples product code from vendors and gives one control point for reliability, cost and compliance.

**Q3. How do you keep latency low in a multi-step AI pipeline?**

**A.** Set a per-stage latency budget. Run independent steps in parallel (guards, history fetch, retrieval and tool calls), use small fast models for routing and rewriting, and skip steps when unnecessary (no rewrite without history). Keep retrieval fast (ANN, filters, caches), limit context size, use prompt caching for static prefixes, stream the generation for early time-to-first-token, apply streaming-compatible guardrails, set timeouts with fallbacks, and pre-warm capacity before known spikes. Monitor p95 per stage.

**Q4. How would you make the system resilient to provider outages or rate limits?**

**A.** Support at least two models or providers validated with the same prompts and evals, behind a gateway with circuit breakers and automatic failover. Apply per-tenant quotas and priority queues so live chats beat background jobs, push bulk work to batch APIs, and negotiate higher rate-limit tiers before events. Define degraded modes via feature flags (agentic off, then RAG-only, then FAQ-only, then human handoff), cache common answers, and alert on error-rate spikes. Optionally self-host a smaller fine-tuned model as an always-available fallback for core intents.

**Q5. How do you launch and govern an AI assistant safely?**

**A.** Gate changes with offline evals (faithfulness, tool correctness, safety red-team, multilingual quality). Run in shadow mode against human agents, then a small A/B rollout with guardrail metrics (wrong commitments, complaint rate, escalation, CSAT, cost) before ramping. Keep humans in the loop for high-impact actions, with smooth handoff summaries. Monitor online with sampled judges and feedback, and keep kill switches and degraded modes. Ensure compliance: data residency, PII redaction, retention, audit logs of actions, DPDP consent and vendor agreements. Feed corrections back into eval datasets continuously.

## [152. Hallucination Handling](../10-AI-Engineering/152-Hallucination-Handling.md)

**Q1. Why do LLMs hallucinate?**

**A.** LLMs generate the most plausible continuation of text rather than retrieving verified facts, so when they lack knowledge (private, niche or post-cutoff information), receive poor or conflicting context, or are pressured to answer, they can produce fluent fabrications. Training that rewards helpful-sounding answers, sampling randomness, long contexts where details get lost, and tasks needing exact computation all contribute. In RAG, many hallucinations actually stem from retrieval failures that leave the model without the right evidence.

**Q2. How do you reduce hallucinations in a RAG chatbot?**

**A.** Improve retrieval (chunking, hybrid search, reranking, metadata filters, query rewriting) so the right evidence is present. Instruct the model to answer only from sources with citations, and allow "I don't know", abstaining when retrieval confidence is low. Use quote-first prompting, low temperature and concise answers, and get facts like amounts and statuses from tools rather than generation. Then add post-generation checks: citation validation, claim-level verification against sources, and validators for numbers and entities. Measure faithfulness offline and online.

**Q3. How can you detect a hallucination automatically?**

**A.** Decompose the answer into atomic claims and check each one's entailment against the provided sources, using an NLI model or an LLM judge with a strict rubric. Validate that cited source IDs exist and contain the cited claim. Cross-check numbers, dates, IDs and codes against tool results or databases. For high-stakes cases, sample multiple answers and flag disagreement (self-consistency), or use chain-of-verification. Verify claimed actions against the execution trace. Unsupported content triggers repair, removal, abstention or human review.

**Q4. What do you do when hallucinations can't be fully eliminated?**

**A.** Contain the impact. Put deterministic systems in charge of decisions and commitments (refunds, prices, eligibility), with the LLM only explaining them. Require human review for high-stakes outputs. Show sources and dates so users can verify, use calibrated language, offer easy escalation and feedback, and monitor hallucination signals continuously, feeding failures into eval datasets and fixes. Set an acceptable risk level per use case and don't deploy in contexts where the residual risk is unacceptable.

**Q5. How is hallucination different in agents vs chat?**

**A.** In agents, hallucinations can become actions: invented tool arguments (a wrong order ID), misreading tool results, claiming success after a failed call, or fabricated intermediate facts that drive later steps. Mitigations include strict tool schemas and validation, authz and policy checks in code, reporting only outcomes confirmed by tool results, verification steps before irreversible actions, human approval for high-impact actions, step limits, and traces that let you audit what actually happened versus what the model said.

## [153. Cost Optimization (Tokens)](../10-AI-Engineering/153-Cost-Optimization-Tokens.md)

**Q1. What are the biggest levers for reducing LLM cost?**

**A.** Model routing and cascades (the smallest model that passes evals per task), avoiding calls via deterministic workflows and caching, shrinking input (concise and cacheable system prompts, fewer examples, per-route tools, reranked top-k context, summarized history), capping output length and preferring structured output, provider prompt caching for stable prefixes, response and semantic caching for repeated questions, batch APIs for offline work, bounded agent loops, and fine-tuning or distilling small models for high-volume narrow tasks. Governance (attribution, budgets, alerts) makes it sustainable.

**Q2. How do you design a model cascade?**

**A.** Route each request first to a cheap, fast model, with a prompt that also produces a confidence signal or passes deterministic validators (schema, citations, numeric checks). Accept the small model's answer when confidence is high and validation passes, otherwise escalate to a larger model, possibly with the small model's draft as context. Tune escalation thresholds on an eval set to hit quality targets, and monitor the escalation rate, quality per tier and total cost per resolved request.

**Q3. How do you control costs in agentic systems?**

**A.** Bound steps, time and tokens per task, detect loops, and keep context compact (summaries and tool-result digests rather than full outputs). Give agents only route-relevant tools, use cheaper models for sub-agents and routine steps, run deterministic workflows for known sub-paths, cache tool results within a task, and cap parallel fan-out in multi-agent setups. Attribute costs per agent and task, and alert on anomalies like unusually long trajectories.

**Q4. When does self-hosting an open model save money?**

**A.** When volume is high and steady enough to keep GPUs highly utilized, a smaller open or fine-tuned model meets quality for the task, and you have MLOps capacity for serving (vLLM with continuous batching, autoscaling, monitoring) or residency requirements. Compare the total cost (GPU instances, utilization, engineering and on-call time, model upgrades) per million tokens against API prices including discounts. For spiky or low volume, or tasks needing frontier quality, hosted APIs are usually cheaper and simpler.

**Q5. How do you make sure cost cuts don't hurt quality?**

**A.** Treat every optimization like a change to production quality: run it against the eval suite (task accuracy, faithfulness, safety, language quality) and compare with the baseline. Roll out gradually behind flags with online quality metrics (feedback, escalations, recontact rate), and track cost per successful outcome rather than raw cost. Keep the ability to route hard segments back to stronger models. Cheaper models or shorter prompts often fail on specific segments (Hindi, rare intents), so check per-segment metrics.

## [154. Streaming Responses](../10-AI-Engineering/154-Streaming-Responses.md)

**Q1. Why stream LLM responses and how does it work?**

**A.** LLMs generate tokens sequentially, so full responses take seconds, but the first token arrives quickly. Streaming forwards tokens as they're produced, cutting perceived latency (time to first token), keeping users engaged and enabling early cancellation to save cost. The provider streams SSE events (deltas plus a final stop reason and usage). The backend consumes them via the SDK and relays deltas to the client over SSE, chunked HTTP or WebSockets, flushing each chunk. The client appends deltas, renders progressively and handles completion, errors and stop.

**Q2. What infrastructure issues break streaming in production?**

**A.** Reverse proxies or ingress buffering responses (Nginx `proxy_buffering`), compression middleware or CDNs buffering event streams, load-balancer or proxy idle timeouts closing long connections (raise them and send heartbeat comments), serverless platforms without response streaming or with short limits, HTTP/1.1 connection limits in browsers, and application frameworks that accumulate the whole response before sending. Fix with `X-Accel-Buffering: no`, disabled buffering and gzip for SSE, longer timeouts and periodic pings.

**Q3. How do you handle cancellation?**

**A.** The client aborts the request (AbortController in browsers, a closed connection in RN) when the user taps Stop or navigates away. The server detects the disconnect (e.g., `request.is_disconnected()` in FastAPI, or the `close` event in Node), stops iterating and closes the provider stream so generation and billing stop, and records the partial output and usage. With background generation (resumable streams), an explicit cancel endpoint stops the job.

**Q4. How do you apply guardrails and citations when streaming?**

**A.** Choose based on risk. For low-risk chat, stream immediately while running lightweight incremental checks (PII patterns, banned phrases, policy markers) on accumulated text, stopping and replacing the output if a violation appears. For moderate risk, buffer and check per sentence or paragraph before flushing. For high-stakes answers, generate fully, verify (claims, citations, commitments), then send the verified text, possibly with simulated streaming. Validate citations at the end and send the verified source list in a final "done" event.

**Q5. How do you stream responses that involve tool calls?**

**A.** When the model decides to use a tool, its stream ends with stop reason `tool_use` (with the tool arguments streamed as JSON deltas). The backend executes the tool, sending the client a status event ("Checking your order…") so the UI isn't silent, then calls the model again with the tool result and streams the continuing text. For multi-step agents, emit step events (searching, calling payments API, drafting answer) and keep the connection alive with heartbeats, and enforce step and time budgets so streams don't hang.

## [155. Deploy AI App (Docker + AWS)](../10-AI-Engineering/155-Deploy-AI-App-Docker-AWS.md)

**Q1. How would you deploy a RAG chatbot backend on AWS?**

**A.** Containerize the FastAPI API and the ingestion workers (multi-stage Docker, non-root, health and readiness endpoints) and push them to ECR. Run them as separate ECS Fargate services in private subnets: the API behind an ALB with a long idle timeout for SSE streaming, and workers consuming an SQS queue (with a DLQ) to parse, chunk and embed documents from S3. Use RDS PostgreSQL with pgvector (Multi-AZ, RDS Proxy) for retrieval, ElastiCache Redis for caching and rate limits, and Secrets Manager for LLM keys with IAM task roles. Call LLMs via provider APIs through NAT, or via Bedrock. Add CloudWatch, OTel and LLM tracing, Terraform for infrastructure, and GitHub Actions with OIDC, an eval gate and blue/green deploys.

**Q2. How do you manage secrets and credentials securely?**

**A.** Never bake secrets into images or commit them to Git. Store provider API keys and database credentials in Secrets Manager or SSM Parameter Store, inject them into ECS tasks at runtime via task-definition secrets, and rotate them. Use IAM task roles for AWS resource access (S3, SQS, Bedrock) with least privilege, and GitHub Actions OIDC to assume deploy roles instead of storing AWS keys. Keep separate keys per environment with spending limits, and audit access with CloudTrail.

**Q3. What changes when deploying streaming AI endpoints?**

**A.** The ALB and any proxies must not cut long-lived connections: raise idle timeouts (e.g., 300 s), disable buffering and compression for event streams, and send heartbeats. Use async servers that hold many concurrent streams per task, and scale on concurrent requests rather than only CPU. Set the deregistration delay and graceful shutdown so deploys don't kill active streams (or make clients reconnect and resume), and load-test with realistic concurrent streams. Monitor TTFT and stream error rates.

**Q4. How do you handle background AI workloads like document ingestion?**

**A.** Decouple them from the request path. Uploads go to S3 and an event or API message goes to SQS. Autoscaled worker services consume messages idempotently (version checks), parse, chunk, embed in batches with retries and backoff for provider limits, and upsert into the vector store. Failed messages go to a DLQ after max retries, with alerting. Use batch APIs for large offline jobs to cut cost, scale workers on queue depth (to zero when idle), and expose ingestion status to users.

**Q5. How do you ensure safe releases of AI changes?**

**A.** Treat prompts, model choices, retrieval settings and code as one versioned release. Run unit tests, prompt-size checks and an offline eval smoke suite on PRs, then deploy to staging for full evals and a streaming load test. Release to production with blue/green or canary plus feature flags (model routing, degraded modes), monitor error rates, TTFT, groundedness, feedback and cost after deploy, and roll back automatically on alarms. Keep previous image tags and prompt versions ready, and log the release version on every trace.
