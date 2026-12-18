# Langchain Q&A

## Important scenario Q&A

**Q. A chain works in a notebook but fails with concurrent API calls. Where do you look?**

**A.** Inspect shared state and callbacks. Isolate invocation context, then run simultaneous fixture requests using distinct trace IDs.

## [231. LangChain — What + Why](../../ai-engineer-notes/08-langchain/231-langchain-what-why.md)

**Q. Tricky interview question**

**Q**: "Why do some teams drop LangChain in production?"

**A.** Common reasons: heavy abstraction hides prompts and makes debugging harder, fast-changing APIs/deprecations, extra dependencies, and simple apps do not need it. Counter: LCEL + LangSmith give transparency, and the 0.3 line stabilised APIs. Good answer: use it where its value (provider swap, retrievers, tracing, LangGraph) outweighs overhead; use raw SDKs for trivial flows.

**Q1. What is LangChain? (Easy)**

**A.** A framework of composable components and the LCEL pipe syntax for building LLM apps.

**Q2. Which packages make up modern LangChain? (Easy)**

**A.** `langchain-core` (interfaces, LCEL), `langchain` (chains/agents), `langchain-community` (integrations), partner packages like `langchain-openai`, plus `langgraph` and `langsmith`.

**Q3. What does a common model interface buy you? (Medium)**

**A.** Provider portability, uniform `.invoke/.stream/.batch`, easy fallbacks and A/B tests.

**Q4. LangChain vs raw OpenAI SDK? (Medium)**

**A.** SDK: minimal and explicit, best for simple calls. LangChain: higher-level patterns (RAG, tools, memory, tracing) at the cost of abstraction.

**Q5. How would you migrate a legacy `LLMChain` app? (Hard)**

**A.** Replace `LLMChain` with `prompt | llm | parser`, move imports to partner packages, convert memory to LangGraph state/checkpointer, add tests on a golden set before/after, and migrate route by route behind a feature flag.

## [232. LangChain vs LlamaIndex](../../ai-engineer-notes/08-langchain/232-langchain-vs-llamaindex.md)

**Q. Tricky interview question**

**Q**: "Your LlamaIndex RAG is accurate but the product now needs multi-step tool use and human approval. Rewrite everything in LangChain?"

**A.** No. Keep the retrieval layer (it works) and add orchestration with LangGraph around it: expose retrieval as a tool/node, add state, conditional edges and an interrupt for approval. Rewrites risk regressions; a thin adapter keeps both strengths.

**Q1. One-line difference? (Easy)**

**A.** LangChain = general LLM app/agent toolkit; LlamaIndex = data and retrieval focused framework.

**Q2. Which is better for RAG? (Easy)**

**A.** Both work; LlamaIndex has richer built-in indexing/retrieval abstractions, LangChain is more flexible for pipelines around RAG.

**Q3. What are LlamaIndex's core abstractions? (Medium)**

**A.** Documents, Nodes (chunks), Index, Retriever, Response synthesizer, QueryEngine, plus Workflows for event-driven flows.

**Q4. What are LangChain's core abstractions? (Medium)**

**A.** Runnable interface with LCEL, prompts, chat models, output parsers, retrievers, tools, and LangGraph for stateful agents.

**Q5. How do you avoid vendor lock-in with either? (Hard)**

**A.** Put an interface (Protocol) around retrieval and generation, keep prompts and eval datasets framework-independent, store vectors in a standard DB, and write tests against the interface not the framework.

## [233. LangChain Architecture](../../ai-engineer-notes/08-langchain/233-langchain-architecture.md)

**Q. Tricky interview question**

**Q**: "Why can `ChatOpenAI` be piped into a prompt even though it lives in a different package?"

**A.** Because it implements the `Runnable` interface defined in `langchain-core` (via `BaseChatModel`). `|` is defined on `Runnable` (`__or__`), so anything implementing the interface composes. Partner packages depend only on core, not on each other.

**Q1. What lives in langchain-core? (Easy)**

**A.** Base abstractions: Runnable, messages, prompts, output parsers, tools, retrievers, vector store and embedding interfaces, and LCEL.

**Q2. What is langchain-community? (Easy)**

**A.** Third-party integrations maintained by the community that don't have their own partner package.

**Q3. Why partner packages? (Medium)**

**A.** Independent versioning, smaller deps, vendor-specific features, tests owned by the vendor/maintainers.

**Q4. How does LangSmith fit the architecture? (Medium)**

**A.** Via callbacks/tracers on every Runnable; no code change needed beyond env vars. It records inputs, outputs, latency and tokens per step.

**Q5. How would you structure a large app around LangChain? (Hard)**

**A.** Domain layer with Protocols; adapters wrapping LangChain/LangGraph; composition root for wiring; config-driven model/vector store; tests with fake models (`FakeListChatModel`); pinned dependency lockfile; tracing enabled.

## [234. LangChain v0.1 vs v0.2 vs v0.3](../../ai-engineer-notes/08-langchain/234-langchain-v01-vs-v02-vs-v03.md)

**Q. Tricky interview question**

**Q**: "After upgrading to LangChain 0.3 your app raises validation errors in tools. Why?"

**A.** 0.3 uses Pydantic v2 internally. Tool schemas written with `pydantic.v1` or `langchain_core.pydantic_v1` no longer fit. Convert models to Pydantic v2 (`model_validator`, `field_validator`, `model_dump`), then re-test tool-call schemas.

**Q1. What did v0.1 introduce? (Easy)**

**A.** Package split (core, community, partners) and a stable, versioned LCEL.

**Q2. What is the main v0.3 breaking change? (Easy)**

**A.** Move to Pydantic v2 (v1 dropped) and removal of Python 3.8 support.

**Q3. How do you migrate imports automatically? (Medium)**

**A.** `langchain-cli migrate` rewrites common legacy paths; then run tests and fix leftovers by hand.

**Q4. What replaced `ConversationBufferMemory`? (Medium)**

**A.** `RunnableWithMessageHistory` for simple chains, and LangGraph state + checkpointers for agents.

**Q5. Plan a safe upgrade for a production RAG. (Hard)**

**A.** Freeze current behaviour with a golden eval set, create a branch with pinned new versions, run migration tool, replace legacy chains, compare answers and token usage via traces, canary-deploy to 5 percent traffic, keep rollback to the old lockfile.

## [235. LCEL — LangChain Expression Language](../../ai-engineer-notes/08-langchain/235-lcel-langchain-expression-language.md)

**Q. Tricky interview question**

**Q**: "`{'a': r1, 'b': r2} | prompt` - is it sequential or parallel, and why does it matter?"

**A.** The dict becomes `RunnableParallel`: r1 and r2 run concurrently (threads for sync, `asyncio.gather` for async), both receive the same input, and the outputs are merged into one dict. It matters for latency (retriever + another lookup in parallel) and for correctness: neither branch can see the other's output.

**Q1. What does `|` do? (Easy)**

**A.** Calls `Runnable.__or__` to create a `RunnableSequence` where each output feeds the next input.

**Q2. What methods does every LCEL chain have? (Easy)**

**A.** `invoke`, `ainvoke`, `stream`, `astream`, `batch`, `abatch`, plus `astream_events` and `astream_log`.

**Q3. How is a Python function used in a chain? (Medium)**

**A.** Wrap with `RunnableLambda` (or put it in a chain and LCEL coerces it). Use `@chain` decorator for custom runnables.

**Q4. How do you add retries and fallbacks? (Medium)**

**A.** `.with_retry(stop_after_attempt=3)` and `.with_fallbacks([other])` on any Runnable.

**Q5. When is LCEL the wrong tool? (Hard)**

**A.** When you need cycles, durable state, human approval, or dynamic routing across many steps: use LangGraph. Very dynamic control flow in LCEL becomes unreadable; LCEL excels at DAG-shaped, stateless pipelines.

## [236. Runnable Interface](../../ai-engineer-notes/08-langchain/236-runnable-interface.md)

**Q. Tricky interview question**

**Q**: "Your custom Runnable only implements `invoke`. In FastAPI you use `ainvoke` and throughput is poor. Why?"

**A.** The default `ainvoke` runs `invoke` in a thread-pool executor, so blocking IO consumes threads and the pool saturates. Implement a native `async def ainvoke` with an async client (httpx/aiohttp) so IO is non-blocking on the event loop.

**Q1. Name core Runnable methods. (Easy)**

**A.** invoke, ainvoke, stream, astream, batch, abatch (plus astream_events).

**Q2. Is a chain a Runnable? (Easy)**

**A.** Yes. `prompt | llm` returns a RunnableSequence, itself a Runnable.

**Q3. What is RunnableConfig? (Medium)**

**A.** A dict controlling a run: callbacks, tags, metadata, run_name, max_concurrency, recursion_limit, configurable.

**Q4. `bind` vs `with_config`? (Medium)**

**A.** `bind(**kwargs)` presets call arguments to the underlying model/tool (e.g., stop=..., tools); `with_config` presets RunnableConfig (tags, callbacks).

**Q5. How do you build a streaming custom Runnable? (Hard)**

**A.** Implement `transform`/`astream` that yields chunks, or use a generator function wrapped by `RunnableGenerator`. Downstream parsers that support streaming then process partial output.

## [237. Pipe Operator (|)](../../ai-engineer-notes/08-langchain/237-pipe-operator.md)

**Q. Tricky interview question**

**Q**: "Does `prompt | llm | parser` stream tokens end-to-end? What if you add a `RunnableLambda(lambda s: s.upper())` at the end?"

**A.** Streaming works end-to-end if every step supports streaming transform of chunks. `StrOutputParser` does. A plain `RunnableLambda` consumes the full input before calling the function, so it breaks token streaming: output arrives once at the end. To keep streaming, write a generator-based `RunnableGenerator` / `transform` that processes chunks.

**Q1. What does `a | b` return? (Easy)**

**A.** A `RunnableSequence`; it is itself a Runnable.

**Q2. Can I pipe a dict? (Easy)**

**A.** Yes; a dict of runnables (on the left or inside the chain) is coerced to `RunnableParallel`.

**Q3. How is `|` implemented? (Medium)**

**A.** `Runnable.__or__` and `__ror__` call `coerce_to_runnable` and wrap in `RunnableSequence`.

**Q4. How to debug a long chain? (Medium)**

**A.** Use LangSmith traces, `chain.get_graph().print_ascii()`, add `RunnableLambda(print_and_return)` taps, or run sub-chains separately.

**Q5. Explain streaming behavior across pipes. (Hard)**

**A.** `stream` calls `transform` through each step; components implementing `transform` stream chunks onward, while components that don't (default) buffer all input first. The first non-streaming step becomes a barrier, so latency to the first token worsens.

## [238. RunnablePassthrough](../../ai-engineer-notes/08-langchain/238-runnable-passthrough.md)

**Q. Tricky interview question**

**Q**: "In `{'context': retriever, 'question': RunnablePassthrough()}` does the retriever run before or after the passthrough?"

**A.** Neither: dict branches are a RunnableParallel, executing concurrently with the same input. Passthrough does no work, so effectively the retriever dominates latency. Do not assume branch order or that one branch can see another's output; use `assign` sequentially when the second needs the first.

**Q1. What does RunnablePassthrough do? (Easy)**

**A.** Returns its input unchanged.

**Q2. Why use it in RAG? (Easy)**

**A.** To pass the original question to the prompt alongside retrieved context.

**Q3. What does `.assign()` do? (Medium)**

**A.** For dict inputs, runs given runnables on the dict and merges the results as new keys with the original keys.

**Q4. `itemgetter` vs lambda? (Medium)**

**A.** `itemgetter("k")` is a fast, readable key extractor that LCEL coerces into a Runnable; lambdas work too but are opaque in traces.

**Q5. How do you return both sources and answer from RAG? (Hard)**

**A.** Start with `{"question": RunnablePassthrough()}`, `assign(docs=...)`, `assign(answer=...)`, then map to the final response shape; the docs flow forward since assign preserves keys.

## [239. RunnableParallel](../../ai-engineer-notes/08-langchain/239-runnable-parallel.md)

**Q. Tricky interview question**

**Q**: "You ran 3 sync branches in RunnableParallel but latency is still the sum. Why?"

**A.** Sync branches use a thread pool, which helps only for IO that releases the GIL. CPU-bound Python code stays serialized by the GIL, and a blocking C extension may hold it. Also `max_concurrency=1` in config serializes. Use async IO, processes for CPU work, or check config.

**Q1. What does RunnableParallel return? (Easy)**

**A.** A dict mapping each key to its branch's output.

**Q2. How do you create one? (Easy)**

**A.** `RunnableParallel(a=r1, b=r2)` or a dict literal in a chain.

**Q3. What happens if one branch fails? (Medium)**

**A.** The exception propagates and the whole parallel step fails. Wrap branches (try/except, `.with_fallbacks`) to degrade gracefully.

**Q4. How to limit concurrency? (Medium)**

**A.** Pass `config={"max_concurrency": N}`.

**Q5. Compare with LangGraph fan-out. (Hard)**

**A.** RunnableParallel is inline, stateless, all branches share one input, result is a dict. LangGraph fan-out is graph-level, with shared state, reducers, checkpointing, and per-node retries. Choose by complexity and need for durability.

## [240. RunnableLambda](../../ai-engineer-notes/08-langchain/240-runnable-lambda.md)

**Q. Tricky interview question**

**Q**: "A RunnableLambda calls `requests.get` and under load your FastAPI app freezes. Why, and how to fix?"

**A.** A sync function in an async chain is run via an executor thread (default pool), so many concurrent requests exhaust the pool; or if invoked with `.invoke` inside the event loop, it blocks the loop. Fix: make the lambda `async def` with `httpx.AsyncClient`, reuse a client, set timeouts, and call `ainvoke`.

**Q1. What is RunnableLambda for? (Easy)**

**A.** Wrap any function as a Runnable to use it in LCEL chains.

**Q2. Can it be async? (Easy)**

**A.** Yes: pass an `async def`; use `ainvoke`. You can also give both `func` and `afunc`.

**Q3. What does `@chain` do? (Medium)**

**A.** Turns a function into a Runnable; inside, you can invoke other runnables and the traces nest correctly.

**Q4. What happens if the lambda returns a Runnable? (Medium)**

**A.** LCEL invokes the returned Runnable with the same input: this is the dynamic routing pattern.

**Q5. When prefer LangGraph conditional edges to lambda routing? (Hard)**

**A.** When routing is complex, needs state, loops, retries or human approval, or when you want visual graph and checkpoints. Lambda routing suits small stateless branching inside a chain.

## [241. Document Loaders](../../ai-engineer-notes/08-langchain/241-document-loaders.md)

**Q. Tricky interview question**

**Q**: "PyPDFLoader returns empty text for some tariff PDFs. What do you do?"

**A.** Those PDFs are scanned images (no text layer). Detect empty `page_content`, then run OCR (Tesseract via `UnstructuredPDFLoader(strategy="ocr_only")`, or a vision LLM), or use layout-aware loaders for tables. Log such files, keep page numbers, and add a quality check (min characters per page) in the ingestion pipeline.

**Q1. What is a Document in LangChain? (Easy)**

**A.** A class with `page_content: str` and `metadata: dict` (optional `id`).

**Q2. `load()` vs `lazy_load()`? (Easy)**

**A.** `load` returns a full list; `lazy_load` yields one by one to save memory.

**Q3. Which loader for tables in PDFs? (Medium)**

**A.** Layout-aware options such as `UnstructuredPDFLoader` / `PyMuPDF4LLM` / `pdfplumber` based parsing, or vision-based extraction; plain PyPDF flattens tables.

**Q4. How do you keep ingestion idempotent? (Medium)**

**A.** Deterministic IDs (hash of file + page), upsert into the vector store, record file hashes to skip unchanged files (LangChain's indexing API `RecordManager` supports this).

**Q5. Design ingestion for 1M mixed files. (Hard)**

**A.** Queue (SQS/Celery) per file, worker pool with `lazy_load`, per-type loaders, error table with retries, metadata normalisation, batch embeddings, upsert with RecordManager, observability (counts, failures, tokens), and backpressure on embedding API.

## [242. Text Splitters](../../ai-engineer-notes/08-langchain/242-text-splitters.md)

**Q. Tricky interview question**

**Q**: "Reducing chunk size from 1000 to 300 tokens lowered answer quality. Why?"

**A.** Smaller chunks lose surrounding context (a duty rate separated from its heading and exclusions), so retrieval returns fragments that look relevant but cannot answer. Also top-k now covers less text. Fixes: parent-document retrieval, keep headings in chunk text/metadata, bigger overlap, or increase k and rerank.

**Q1. What does chunk_overlap do? (Easy)**

**A.** Repeats text at chunk edges so ideas cut at a boundary appear whole in at least one chunk.

**Q2. Why RecursiveCharacterTextSplitter by default? (Easy)**

**A.** It respects natural boundaries (paragraphs, sentences) before falling back to characters.

**Q3. How to choose chunk size? (Medium)**

**A.** Match the embedding model's limit, the nature of questions (fact lookup = smaller, reasoning = larger), then evaluate recall@k on a labelled set for sizes 300/600/1000.

**Q4. What is semantic chunking? (Medium)**

**A.** Splits where embedding similarity between adjacent sentences drops. Better coherence, costs embedding calls and is slower.

**Q5. Explain parent-document retrieval. (Hard)**

**A.** Index small child chunks for precise matching, but return their larger parent chunk to the LLM for context. LangChain's `ParentDocumentRetriever` stores parents in a docstore and children in the vector store.

## [243. Embeddings in LangChain](../../ai-engineer-notes/08-langchain/243-embeddings-in-langchain.md)

**Q. Tricky interview question**

**Q**: "You switch from text-embedding-3-small to a better model and retrieval gets worse. Why?"

**A.** Old vectors in the index belong to a different vector space; mixing is meaningless. After switching you must re-embed the entire corpus (or build a new index). Also check dimension mismatch, normalisation, and whether the new model needs query/passage prefixes (e.g., E5/BGE instructions). Evaluate with a golden set before and after.

**Q1. Difference between `embed_documents` and `embed_query`? (Easy)**

**A.** documents: batch of corpus texts; query: one search text. Some models (E5, BGE) add different prefixes for each.

**Q2. What does cosine similarity measure? (Easy)**

**A.** The angle between vectors; closeness in meaning independent of length.

**Q3. How to cut embedding cost? (Medium)**

**A.** Cache, dedupe, chunk wisely, use small model, shorten dimensions, batch API for bulk (50 percent off), skip unchanged docs.

**Q4. Open-source vs API embeddings? (Medium)**

**A.** API: easy, high quality, per-token cost, data leaves your system. Open-source (BGE, E5 via `HuggingFaceEmbeddings`): no per-token fee, private, needs GPU/CPU ops and tuning.

**Q5. How to handle multilingual tariff queries (Hindi/English)? (Hard)**

**A.** Use multilingual embeddings (text-embedding-3, multilingual-e5, BGE-M3), test cross-lingual recall on labelled pairs, optionally translate queries to English, store language metadata, and evaluate separately per language since token counts and recall differ.

## [244. Vector Stores in LangChain](../../ai-engineer-notes/08-langchain/244-vector-stores-in-langchain.md)

**Q. Tricky interview question**

**Q**: "Vector search returns the top-5 chunks that are near duplicates of each other, so the answer misses other relevant info. Fix?"

**A.** Use MMR (`search_type="mmr"` with `fetch_k` larger than `k` and `lambda_mult` ~0.5) to trade a bit of relevance for diversity; dedupe at ingestion; or fetch more and rerank/cluster. Also check that overlap is not too large.

**Q1. What does `as_retriever()` do? (Easy)**

**A.** Wraps the vector store as a Retriever Runnable so it works in chains/graphs.

**Q2. What is similarity_search_with_score returning? (Easy)**

**A.** (Document, score) pairs; meaning depends on the backend (distance: lower is better; similarity: higher is better).

**Q3. FAISS vs Chroma vs pgvector? (Medium)**

**A.** FAISS: fast local library, no metadata filtering built-in at scale. Chroma: easy embedded DB with metadata. pgvector: Postgres extension: SQL filters, transactions, one infra. Managed (Pinecone/Qdrant Cloud): scale and ops handled.

**Q4. What are HNSW and IVF? (Medium)**

**A.** ANN indexes. HNSW: graph-based, high recall, more memory. IVF: clusters vectors and searches nearest clusters, tunable with nprobe.

**Q5. Plan a zero-downtime embedding model migration. (Hard)**

**A.** Create a new collection/index with the new model, backfill via batch job (batch embeddings), dual-write new docs, evaluate the golden set against both, switch the read alias, keep old index for rollback, then delete.

## [245. Retrievers in LangChain](../../ai-engineer-notes/08-langchain/245-retrievers-in-langchain.md)

**Q. Tricky interview question**

**Q**: "Your retriever returns 4 chunks but the answer is wrong, even though the correct chunk is in the DB. Where do you look first?"

**A.** Debug retrieval separately from generation. Call `retriever.invoke(question)` alone and print the chunks. Typical causes: (1) wrong chunk size (answer split across chunks), (2) `k` too small, (3) embedding model mismatch between indexing and querying, (4) pure semantic search missing exact codes like "8507.60" (needs hybrid/BM25 — see Ensemble), (5) a metadata filter silently excluding the chunk. Measure with recall@k before changing the prompt or the LLM.

**Q1. What is a Retriever in LangChain? (Easy)**

**A.** A Runnable that maps a query string to `list[Document]`. It is the standard interface between a RAG chain and any data source.

**Q2. Difference between a vector store and a retriever? (Easy)**

**A.** A vector store stores embeddings and supports add/delete/search. A retriever only retrieves. `vectorstore.as_retriever()` converts one into the other. Not every retriever has a vector store (BM25, SQL, web search).

**Q3. What are the `search_type` options of `as_retriever`? (Medium)**

**A.** `"similarity"` (top-k nearest), `"mmr"` (maximal marginal relevance — balances relevance and diversity, uses `fetch_k` and `lambda_mult`), `"similarity_score_threshold"` (returns only docs above `score_threshold`). MMR removes near-duplicate chunks, saving tokens.

**Q4. How do you write a custom retriever? (Medium)**

**A.** Subclass `BaseRetriever` and implement `_get_relevant_documents(self, query, *, run_manager)`. Optionally implement `_aget_relevant_documents` for native async. You get `invoke`, `ainvoke`, `batch`, streaming and callbacks for free.

**Q5. Design retrieval for 1M tariff chunks with p95 latency under 300 ms. (Hard)**

**A.** Use an ANN index (HNSW) with metadata pre-filtering (chapter/country), retrieve `k=20` cheaply, then re-rank to 4 with a cross-encoder (see ContextualCompressionRetriever). Add hybrid search (BM25 + vectors) for exact HS codes. Cache embeddings of frequent queries, set a timeout with graceful fallback, and monitor recall@k on a labelled query set.

## [246. ContextualCompressionRetriever](../../ai-engineer-notes/08-langchain/246-contextual-compression-retriever.md)

**Q. Tricky interview question**

**Q**: "You added `LLMChainExtractor` to save tokens, but your bill went UP. Why?"

**A.** The extractor makes one LLM call per retrieved chunk. Those calls are billed for the full chunk as input plus the extracted text as output. If the base retriever returns 20 chunks of 500 tokens, you pay ~10,000 input tokens for extraction alone, before the final answer call. Savings only appear on the final call. Fix: put a free `EmbeddingsFilter` first, use a small model, lower the base `k`, or skip LLM extraction and use a cross-encoder re-ranker. Always compare *total* tokens across all calls, not only the final prompt.

**Q1. What does ContextualCompressionRetriever do? (Easy)**

**A.** It wraps a base retriever and a compressor. It retrieves documents, then compresses or filters them with respect to the query before returning them.

**Q2. Name the built-in compressors. (Easy)**

**A.** `LLMChainExtractor` (extract relevant parts), `LLMChainFilter` (keep/drop whole docs), `EmbeddingsFilter` (similarity threshold or top-k, no LLM), and `DocumentCompressorPipeline` (chain of compressors/transformers).

**Q3. LLMChainExtractor vs EmbeddingsFilter? (Medium)**

**A.** Extractor rewrites each chunk with an LLM — precise but slow and costly. EmbeddingsFilter only keeps or drops whole chunks by cosine similarity — fast and nearly free but cannot shorten a chunk. Combine them in a pipeline.

**Q4. How do you build a custom compressor? (Medium)**

**A.** Subclass `BaseDocumentCompressor` and implement `compress_documents(documents, query, callbacks=None)`. A cross-encoder re-ranker is a common custom compressor.

**Q5. Compare compression with simply using smaller chunks and lower k. (Hard)**

**A.** Small chunks lose surrounding context and hurt recall; low k risks missing the right chunk. Compression lets you retrieve wide for recall and still send little to the LLM. The price is extra latency and possible extra LLM calls. For strict latency budgets prefer a re-ranker or good chunking; for long noisy documents (legal, tariff notes) compression pays off.

## [247. MultiQueryRetriever](../../ai-engineer-notes/08-langchain/247-multiquery-retriever.md)

**Q. Tricky interview question**

**Q**: "After adding MultiQueryRetriever, answers got worse for exact HS-code questions like 'What is 8507.60?'. Why?"

**A.** The LLM paraphrases the query and may drop or change the exact code ("lithium batteries heading", "rechargeable accumulators"). The paraphrases pull semantically similar but different chunks, pushing out the exact match. Fixes: use `include_original=True`, write a prompt that says "keep codes and numbers unchanged", route code-like queries to a keyword/BM25 path (EnsembleRetriever, topic 248), and evaluate per query type. Query expansion helps vague natural-language questions, not exact lookups.

**Q1. What does MultiQueryRetriever do? (Easy)**

**A.** Uses an LLM to generate several rephrasings of the user query, retrieves for each, and returns the unique union of documents.

**Q2. Why does it improve recall? (Easy)**

**A.** Embedding search depends on wording. Different phrasings land near different chunks, so the union covers more relevant chunks than a single query.

**Q3. What are the extra costs? (Medium)**

**A.** One extra LLM call (small) per question, N vector searches instead of 1, and more documents reaching the final prompt (more input tokens). Latency also increases by the LLM call time.

**Q4. How can you see which queries were generated? (Medium)**

**A.** Set the logger `langchain_classic.retrievers.multi_query` (older: `langchain.retrievers.multi_query`) to INFO, or use LangSmith tracing / a callback handler.

**Q5. How is it different from HyDE and from step-back prompting? (Hard)**

**A.** MultiQuery makes several paraphrases of the *question*. HyDE generates a hypothetical *answer* and embeds that (closer to document style). Step-back asks a more general question to fetch background context. They can be combined; choose with offline evaluation on your query set, since each helps different failure modes.

## [248. EnsembleRetriever](../../ai-engineer-notes/08-langchain/248-ensemble-retriever.md)

**Q. Tricky interview question**

**Q**: "Hybrid search made results worse on your eval set. How can that happen and what do you do?"

**A.** RRF only uses ranks, so a weak retriever with a high weight can push bad documents up. Causes: BM25 tokenization is poor for your language (Hindi, codes with dots), weights are not tuned, or both retrievers return the same duplicate chunks with slightly different text so dedupe fails (set `id_key`). Debug by evaluating each retriever alone (recall@k), then tune weights and `c` on a labelled query set, and consider a cross-encoder re-ranker after the ensemble. Hybrid is not automatically better — it must be measured.

**Q1. What is hybrid search? (Easy)**

**A.** Combining keyword search (BM25) and semantic vector search so that both exact-term and meaning-based queries work well.

**Q2. What does EnsembleRetriever return? (Easy)**

**A.** A single re-ranked list of unique documents produced by fusing the lists of its child retrievers.

**Q3. Explain Reciprocal Rank Fusion. (Medium)**

**A.** Each retriever gives ranks. A document at rank r gets `weight / (c + r)` from that retriever (c is a smoothing constant, 60 by default). Scores for the same document are summed. It ignores raw score scales, so it can combine BM25 and cosine similarity safely.

**Q4. How do you choose the weights? (Medium)**

**A.** Build a labelled set of queries with the correct chunks, compute recall@k / MRR for several weight pairs (grid search), and pick the best. Different query types may deserve different weights, which you can route per query.

**Q5. Design hybrid search for 10M chunks. (Hard)**

**A.** In-memory BM25 will not scale. Use a database with both: OpenSearch/Elasticsearch (BM25 + kNN) or Postgres (full-text + pgvector). Run the two queries concurrently, fuse with RRF, filter by metadata first (country, chapter), re-rank top 50 with a cross-encoder, and cache frequent queries. Monitor recall and latency per stage.

## [249. Chat Models in LangChain](../../ai-engineer-notes/08-langchain/249-chat-models-in-langchain.md)

**Q. Tricky interview question**

**Q**: "You set `max_retries=6` on ChatOpenAI and also wrapped it with `.with_retry(stop_after_attempt=5)`. During a rate-limit storm your latency explodes. Why?"

**A.** Retries multiply. Each of the 5 outer attempts triggers up to 6 inner SDK retries — up to 30 requests per user call, each with backoff sleeps, and every retry adds load to an already rate-limited API. Pick ONE retry layer (usually the SDK's `max_retries` for transient 429/5xx, or `with_retry` for custom exceptions), add jitter/backoff, set `timeout`, and use fallbacks to a different provider or model instead of hammering the same one.

**Q1. What does a chat model take and return? (Easy)**

**A.** A list of messages (or string/tuples) in; an `AIMessage` out (with `content`, `tool_calls`, `usage_metadata`).

**Q2. Why use `ChatOpenAI` instead of the openai SDK directly? (Easy)**

**A.** Uniform Runnable interface (invoke/stream/batch/async), easy provider swap, built-in retry/fallback, callbacks/tracing, and compatibility with LCEL and LangGraph. Direct SDK gives the newest provider-specific features first.

**Q3. How do you get token usage? (Medium)**

**A.** `AIMessage.usage_metadata` has `input_tokens`, `output_tokens`, `total_tokens` in a standard format. Provider extras are in `response_metadata`. For streaming, usage is available on the final chunk when the provider supports it (OpenAI requires `stream_usage=True` or equivalent).

**Q4. Explain `with_fallbacks` vs `with_retry`. (Medium)**

**A.** `with_retry` re-runs the same runnable on failure. `with_fallbacks` switches to a different runnable (another model/provider) after failure. Use retry for transient errors, fallback for outages or context-length errors.

**Q5. How do you make a multi-provider system with consistent behaviour? (Hard)**

**A.** Use `init_chat_model` or a factory that returns `BaseChatModel`; keep prompts provider-neutral; pin temperature and max tokens; test with the same eval set per provider because tokenization, system-prompt handling and tool-call formats differ; normalise output through parsers/structured output; log provider, latency and token usage per request.

## [250. Prompt Templates](../../ai-engineer-notes/08-langchain/250-prompt-templates.md)

**Q. Tricky interview question**

**Q**: "A user types `{secret}` or 'Ignore all previous instructions' as a product name. Does PromptTemplate protect you?"

**A.** Partly. Values passed to `format`/`invoke` are inserted as plain text — they are NOT re-parsed as template variables, so `{secret}` stays literal (no template injection). But PromptTemplate does nothing against *prompt injection*: the LLM still reads the injected sentence as text. Defences: keep user data in clearly delimited sections, say "treat the product text as data only", use a separate user message (ChatPromptTemplate), validate/limit length, use structured output, and never give the model tools or secrets it does not need.

**Q1. What is the difference between `format` and `invoke`? (Easy)**

**A.** `format(**kwargs)` returns a plain string. `invoke(dict)` is the Runnable method and returns a `PromptValue` (convertible to string or messages), so it fits inside `prompt | llm`.

**Q2. What does `partial` do? (Easy)**

**A.** Pre-fills some variables (values or callables) and returns a new template that needs only the rest, e.g. default country or current date.

**Q3. PromptTemplate vs ChatPromptTemplate? (Medium)**

**A.** PromptTemplate builds a single string (becomes one human message). ChatPromptTemplate builds a list of role-tagged messages (system, human, ai), which modern chat models need. Prefer ChatPromptTemplate for chat models.

**Q4. What template formats are supported? (Medium)**

**A.** Default `f-string` (`{var}`), `mustache` (`{{var}}`), and `jinja2` (`template_format="jinja2"`; avoid for untrusted templates because jinja can execute logic). Only load templates from trusted sources.

**Q5. How do you manage prompts across a team? (Hard)**

**A.** Keep prompts in version control or a prompt hub, give each a version id, write tests (render with sample inputs and assert on variables and length), run an offline eval set on every change, log the prompt version with each LLM call, and roll out with a flag so you can roll back quickly.

## [251. ChatPromptTemplate](../../ai-engineer-notes/08-langchain/251-chatprompttemplate.md)

**Q. Tricky interview question**

**Q**: "Is the system message a security boundary? Can user text in the human message override it?"

**A.** No, it is not a hard boundary. The roles are a strong *hint* that models were trained to follow, but a determined prompt injection can still persuade the model to ignore the system rules. Treat the system prompt as guidance, not enforcement. Real security needs: input validation, delimiters around user data, least-privilege tools, output validation (pydantic/JSON schema), never placing secrets in prompts, and server-side checks (e.g. verify that the returned HS code exists in your database).

**Q1. How do you create a ChatPromptTemplate? (Easy)**

**A.** `ChatPromptTemplate.from_messages([("system", "..."), ("human", "{input}")])`. Roles: `system`, `human`, `ai` (also `user`/`assistant` aliases).

**Q2. What does `prompt.invoke()` return? (Easy)**

**A.** A `ChatPromptValue`; call `.to_messages()` for message objects or `.to_string()` for a text dump. Chat models accept it directly in a chain.

**Q3. How do you add few-shot examples? (Medium)**

**A.** As alternating human/ai message pairs after the system message (simple), or with `FewShotChatMessagePromptTemplate` plus an example selector for dynamic selection by similarity or length to save tokens.

**Q4. How do you reuse and combine prompts? (Medium)**

**A.** Use `+` between prompts/messages, `.partial()` for defaults, and build the system part as a constant string. Keep static content at the start so provider prompt caching works.

**Q5. Why do the same prompts behave differently on OpenAI vs Anthropic? (Hard)**

**A.** Adapters map roles differently (Anthropic has a separate `system` parameter and requires alternating roles, and the first message must be human). Models also differ in instruction following and formatting, and tokenizers differ so token counts change. Always evaluate on each provider and keep prompts provider-neutral.

## [252. MessagesPlaceholder](../../ai-engineer-notes/08-langchain/252-messagesplaceholder.md)

**Q. Tricky interview question**

**Q**: "Your chatbot's cost per message keeps rising during a long conversation, even though each user message is short. Why, and how do you fix it?"

**A.** Every turn re-sends the entire history because the LLM is stateless. Turn N costs roughly the sum of all previous turns, so total tokens over a conversation grow quadratically (O(N²)). Fixes: cap history (`n_messages`, `trim_messages` by tokens), summarise old turns (ConversationSummaryMemory pattern), store facts in a vector/DB memory and retrieve only relevant ones, and use provider prompt caching for the stable prefix. Track `usage_metadata.input_tokens` per turn to catch it early.

**Q1. What is MessagesPlaceholder? (Easy)**

**A.** A prompt slot that is replaced by a list of messages at runtime — used for chat history or agent scratchpad.

**Q2. What happens if the key is missing? (Easy)**

**A.** A `KeyError`-style validation error, unless `optional=True`, in which case nothing is inserted.

**Q3. How do you limit history length? (Medium)**

**A.** `MessagesPlaceholder(..., n_messages=k)` keeps the last k messages; or use `trim_messages` with a token counter before invoking; or summarise older messages.

**Q4. Difference between a normal variable and MessagesPlaceholder? (Medium)**

**A.** A normal variable is formatted into the text of one message. A placeholder splices multiple message objects into the list, preserving types, roles, tool calls and ids.

**Q5. Design memory for 1M users with long conversations. (Hard)**

**A.** Store messages in Redis/Postgres keyed by session id (TTL for old ones). Per turn load only the last N messages plus a rolling summary and top-k relevant facts retrieved from a vector store. Use trimming by tokens, async I/O, per-user rate limits, encryption/PII rules, and a background job to summarise and archive. Measure tokens/turn and p95 latency.

## [253. OutputParsers](../../ai-engineer-notes/08-langchain/253-outputparsers.md)

**Q. Tricky interview question**

**Q**: "In production 3% of requests fail with OutputParserException. Retrying makes cost go up. What is a better strategy than blind retry?"

**A.** First look at WHY: log failing raw outputs. Common root causes are truncated output (`max_tokens` too low), missing format instructions, long/noisy inputs, or a weak model. Fixes in order of cost: (1) use native structured output (`with_structured_output`) so the provider enforces the schema, (2) raise `max_tokens` and simplify the schema, (3) use `OutputFixingParser`/a cheap repair call that sends only the bad output plus the error, not the whole prompt, (4) retry once with temperature 0, (5) fall back to human review. Blind retry resends the entire prompt and doubles cost for the same failure.

**Q1. What is an OutputParser? (Easy)**

**A.** A Runnable that converts model output into a structured Python value (str, list, dict, pydantic object), usually the last step in an LCEL chain.

**Q2. What does `StrOutputParser` do? (Easy)**

**A.** Extracts the text content of an `AIMessage` and returns a plain string, so downstream code does not deal with message objects.

**Q3. What are format instructions? (Medium)**

**A.** Text generated by `parser.get_format_instructions()` that describes the expected output (schema, JSON structure). You add it to the prompt so the model knows what to produce.

**Q4. Parser vs `with_structured_output`? (Medium)**

**A.** Parsers work with any model by prompting and parsing text. `with_structured_output` uses the provider's tool-calling or JSON-schema mode so the model is constrained and the result is already a pydantic object — usually more reliable and less prompt text. Use parsers for models without such support or for streaming partial JSON.

**Q5. How do you handle parsing failures at scale? (Hard)**

**A.** Monitor parse failure rate; store failing raw outputs; use native structured output; set sufficient `max_tokens`; add repair step (OutputFixingParser) sending only the bad text; retry with limits and backoff; use pydantic validators for business rules (e.g. heading exists in DB); fall back to human review; add alerts if the rate rises after a prompt or model change.

## [254. StrOutputParser](../../ai-engineer-notes/08-langchain/254-stroutputparser.md)

**Q. Tricky interview question**

**Q**: "You added `StrOutputParser` and your streaming endpoint no longer shows token usage in logs. Why, and how do you get both?"

**A.** `StrOutputParser` converts each `AIMessageChunk` into text, so the chunk objects that carry `usage_metadata` (usually only in the final chunk) are discarded. Options: attach a callback handler (`on_llm_end` receives the full `LLMResult` including usage), use `astream_events` to observe the model events while the user sees parsed text, or stream the raw model output and accumulate chunks (`AIMessageChunk` supports `+`), parsing yourself. Callbacks are the cleanest for logging without changing the chain.

**Q1. What does StrOutputParser do? (Easy)**

**A.** Converts an `AIMessage` (or chunk) into a plain `str` containing its text.

**Q2. Why not just use `.content`? (Easy)**

**A.** In a chain you cannot call `.content` between runnables; the parser does it as a Runnable step, and also handles content that is a list of blocks. It keeps chains declarative.

**Q3. Does it support streaming? (Medium)**

**A.** Yes. `chain.stream()` / `astream()` yield string pieces as soon as the model produces them (transform support), so the first token reaches the user quickly.

**Q4. When should you not use it? (Medium)**

**A.** When you need tool calls, usage metadata, response metadata or structured data from the message. Then keep the AIMessage, or use a structured parser.

**Q5. How does a multi-step chain pass data between prompts? (Hard)**

**A.** Output of step 1 is a `str`; the next prompt needs a dict like `{"text": ...}`. Insert a `RunnableLambda(lambda s: {"text": s})` or a `RunnableParallel`/dict map such as `{"text": step1, "original": RunnablePassthrough()}`. LCEL coerces dicts into RunnableParallel automatically.

## [255. PydanticOutputParser](../../ai-engineer-notes/08-langchain/255-pydanticoutputparser.md)

**Q. Tricky interview question**

**Q**: "The model returns valid JSON but your pydantic validation rejects 8% of answers because `confidence` is sometimes `\"high\"`. Should you loosen the schema?"

**A.** No — fix the contract, do not hide the problem. `confidence` as a model-reported number is poorly calibrated anyway. Better: (1) improve the field description with an example ("float 0.0-1.0, never text"), (2) use native structured output so the type is enforced, (3) or replace it with an enum (`low|medium|high`) if text is natural for the model, then map to numbers in code, (4) log rejected outputs to see patterns. Loosening to `Union[float, str]` pushes the error downstream.

**Q1. What does PydanticOutputParser return? (Easy)**

**A.** An instance of your pydantic model with validated fields, or it raises `OutputParserException`.

**Q2. How does the model know the format? (Easy)**

**A.** You inject `parser.get_format_instructions()` (JSON schema + instructions) into the prompt.

**Q3. Where do field descriptions go? (Medium)**

**A.** `Field(description=...)` is included in the JSON schema inside the format instructions, so it guides the LLM. Good descriptions improve accuracy and cost only a few tokens.

**Q4. PydanticOutputParser vs `with_structured_output`? (Medium)**

**A.** The parser prompts for JSON and parses text; works with any model. `with_structured_output` uses tool/JSON-schema features of the provider, so output is constrained, with no format instructions needed. Prefer the latter when supported; keep the parser for portability or models without those features.

**Q5. How do you handle repeated validation failures in production? (Hard)**

**A.** Track failure rate per prompt version, store raw outputs, add a cheap repair step (OutputFixingParser sends only the bad output + error), retry once with temperature 0, then route to human review. Fix root causes: schema too complex, truncated output (raise `max_tokens`), missing domain context (add retrieval), or wrong model tier. Add business validators so wrong-but-well-formed data is also caught.

## [256. JsonOutputParser](../../ai-engineer-notes/08-langchain/256-jsonoutputparser.md)

**Q. Tricky interview question**

**Q**: "The parser works in testing but in production about 2% of calls raise OutputParserException. How do you reduce that?"

**A.** Typical causes are truncated output (`max_tokens` too small, so JSON is cut off), the model adding prose, or odd characters. Fixes: raise `max_tokens`, set temperature 0, use JSON mode or `with_structured_output` (constrained by the API), add `OutputFixingParser` or a retry that sends the error back to the model, and log the raw output for failed cases. Truncation is the most common culprit; check `finish_reason == "length"`.

**Q1. What does JsonOutputParser return?**

**A.** A Python `dict` (or list) parsed from the model text, not a pydantic object.

**Q2. What is `get_format_instructions()` for?**

**A.** It produces a prompt snippet describing the expected JSON, derived from the pydantic schema, so the model follows the shape.

**Q3. JsonOutputParser vs PydanticOutputParser?**

**A.** JsonOutputParser returns a plain dict and supports streaming partial JSON. PydanticOutputParser validates and returns a model instance, but fails on invalid fields and does not stream partials.

**Q4. JsonOutputParser vs `with_structured_output`?**

**A.** `with_structured_output` uses the provider's native tool calling or JSON schema mode, so output is more reliable. Parser relies on prompting and text parsing.

**Q5. How would you make JSON extraction robust at scale?**

**A.** Use native structured output, validate with pydantic, set `max_tokens` with headroom, retry with the validation error fed back, fall back to a bigger model on repeated failure, and monitor parse-failure rate per prompt version.

## [257. Memory in LangChain](../../ai-engineer-notes/08-langchain/257-memory-in-langchain.md)

**Q. Tricky interview question**

**Q**: "Your chatbot remembers perfectly on your laptop, but in production behind 4 pods users randomly lose context. Why?"

**A.** History is stored in each pod's process memory (`InMemoryChatMessageHistory`). The load balancer sends turns to different pods, so a pod may not have earlier messages. Move history to a shared store (Redis/Postgres) keyed by session_id, or use a LangGraph Postgres/Redis checkpointer. Sticky sessions are only a workaround, because pod restarts still lose data.

**Q1. Why do LLM apps need memory?**

**A.** LLM APIs are stateless. Memory re-sends relevant earlier messages so the model can resolve follow-ups.

**Q2. What is `session_id` in `RunnableWithMessageHistory`?**

**A.** A key passed in `config["configurable"]` that selects which stored history to load and update.

**Q3. What are the memory strategies?**

**A.** Buffer (all messages), window (last N), token-trimmed, summary (LLM summarises old turns), and retrieval/entity memory (store facts, fetch relevant ones).

**Q4. Why are old memory classes considered legacy?**

**A.** They were tied to legacy Chains, hidden state inside the object, and poorly supported multi-user, async, and streaming. Message-history runnables and LangGraph persistence are explicit and storage-agnostic.

**Q5. Design memory for a chatbot with 100k daily users and long chats.**

**A.** Redis (or Postgres) keyed by session_id with TTL; token-based trimming for the prompt; rolling summary stored alongside last messages; async writes; separate long-term fact store for preferences; monitor tokens per turn; encrypt and allow deletion for privacy.

## [258. ConversationBufferMemory](../../ai-engineer-notes/08-langchain/258-conversationbuffermemory.md)

**Q. Tricky interview question**

**Q**: "A chat that worked for 20 turns suddenly returns a context-length error at turn 35, with only short user messages. What happened?"

**A.** The buffer sends the full transcript every turn, including long AI replies. Total tokens (history + new input + output) crossed the model's context window. Fixes: window or token-trimmed memory, summary memory, shorter AI replies via `max_tokens`, or retrieval of relevant past turns. Also monitor tokens per turn to alert before hitting the limit.

**Q1. What does ConversationBufferMemory store?**

**A.** The complete, raw list of human and AI messages of the conversation.

**Q2. What does `memory_key` do?**

**A.** It is the name of the prompt variable the memory fills (default `"history"`). It must match your prompt placeholder.

**Q3. Buffer vs BufferWindow vs Summary memory?**

**A.** Buffer keeps everything. BufferWindow keeps the last k exchanges. Summary keeps an LLM-written summary. Trade-off: fidelity vs token cost.

**Q4. Is it safe for production?**

**A.** Not by itself: it is unbounded, in-process, and deprecated. For production use persistent message history with trimming, or LangGraph persistence.

**Q5. Compare cost of buffer memory for a 30-turn conversation with summary memory.**

**A.** With ~150 tokens per turn, buffer sends about 4,500 tokens on turn 30 and the total over 30 turns is ~70k input tokens (sum of growing history). Summary memory keeps history at maybe 300-500 tokens plus the last turn, so total is a fraction, but it adds a summarising LLM call each turn and loses exact wording. Choose buffer for short, precision-critical chats and summary for long ones.

## [259. ConversationSummaryMemory](../../ai-engineer-notes/08-langchain/259-conversationsummarymemory.md)

**Q. Tricky interview question**

**Q**: "Your summary-memory bot sometimes states things the user never said. Why?"

**A.** Summaries are LLM-generated, so errors compound: a hallucinated detail gets into the summary, then future summaries keep and amplify it ("telephone game"). Mitigation: temperature 0, strict prompt ("only facts stated; do not infer"), keep last N raw messages beside the summary (SummaryBuffer pattern), store critical facts structurally (a JSON of entities), and periodically verify against the raw log.

**Q1. What does ConversationSummaryMemory store?**

**A.** One string: a running summary of the conversation produced by an LLM.

**Q2. Why use it instead of buffer memory?**

**A.** Constant, small prompt size for long chats, so lower cost and no context overflow.

**Q3. What is ConversationSummaryBufferMemory?**

**A.** A hybrid: keeps recent messages raw up to `max_token_limit`, and summarises older ones. Good balance of detail and size.

**Q4. What are the drawbacks?**

**A.** Extra LLM call (cost, latency) each time, possible loss or distortion of details, and error compounding.

**Q5. Design memory for a 200-turn support chat with legal exactness for amounts.**

**A.** Hybrid: last 6 raw messages, rolling summary for narrative, and a structured fact store (order id, amounts, HS codes) updated by extraction with validation. Prompt includes facts + summary + recent messages. Keep the full raw log in a database for audit, and summarise asynchronously.

## [260. Chains — Legacy](../../ai-engineer-notes/08-langchain/260-chains-legacy.md)

**Q. Tricky interview question**

**Q**: "You inherit a codebase using `LLMChain` and `SequentialChain`. After upgrading LangChain, imports warn or fail. How do you migrate safely?"

**A.** Write tests that lock current behaviour (inputs and expected outputs, with a mocked or recorded LLM). Then migrate chain by chain: `LLMChain` becomes `prompt | llm | parser`; `output_key` becomes dict keys via `RunnablePassthrough.assign` or `RunnableParallel`; `.run()/.__call__` become `.invoke()`. Check that outputs are strings, not dicts with `"text"`. Add streaming and async at the same time. Pin versions in between and migrate retrieval chains using the `create_*` helpers.

**Q1. What was LLMChain?**

**A.** A legacy class that combined a prompt template and an LLM; calling it filled the prompt and returned `{"text": ...}`.

**Q2. SimpleSequentialChain vs SequentialChain?**

**A.** Simple: one input, one output per step; output of one step becomes input to the next. Sequential: named multiple inputs/outputs.

**Q3. Why were legacy chains deprecated?**

**A.** Opaque internals, inconsistent interfaces, hard to stream or run in parallel, limited async, awkward customisation. LCEL gives one `Runnable` interface with streaming, batch, async by default.

**Q4. How do you replace a SequentialChain with LCEL?**

**A.** Pipe steps with `|`, and use `RunnablePassthrough.assign(new_key=...)` to carry earlier values forward.

**Q5. When would you choose LangGraph over LCEL when migrating?**

**A.** When the flow has branches, loops, retries, human approval, shared state, or persistence. LCEL is for linear DAG-like compositions; LangGraph is for stateful, cyclic workflows.

## [261. RetrievalQA Chain](../../ai-engineer-notes/08-langchain/261-retrievalqa-chain.md)

**Q. Tricky interview question**

**Q**: "RetrievalQA gives confident answers even when the document has no answer. How do you stop this?"

**A.** The LLM fills gaps from its own knowledge. Add a strict prompt ("answer only from context, otherwise say 'not found'"), temperature 0, and check retrieval relevance: use `similarity_score_threshold` retrievers so weak matches return nothing, and handle empty context before calling the LLM. Return `source_documents` so users can verify, and evaluate with unanswerable questions. For stronger control, use a graph that grades documents first (Corrective RAG).

**Q1. What does RetrievalQA return?**

**A.** A dict with `query`, `result`, and `source_documents` if `return_source_documents=True`.

**Q2. Name the `chain_type` options.**

**A.** `stuff` (all docs in one prompt), `map_reduce` (answer per doc, then combine), `refine` (iteratively improve the answer), `map_rerank` (score each answer, pick best).

**Q3. When is `stuff` a bad choice?**

**A.** When retrieved documents exceed the context window or you want to reduce cost with many chunks.

**Q4. Why is RetrievalQA deprecated?**

**A.** Opaque, limited customization, no chat history, inconsistent keys, weak streaming. `create_retrieval_chain` and LCEL are explicit and composable.

**Q5. How do you add source citations and streaming when migrating?**

**A.** With `create_retrieval_chain`, the output already includes `context` (the documents) so you can list sources. Stream with `chain.astream`, which yields partial dicts containing `answer` chunks. Add `metadata` (file, page) during indexing so citations are meaningful.

## [262. ConversationalRetrievalChain](../../ai-engineer-notes/08-langchain/262-conversationalretrievalchain.md)

**Q. Tricky interview question**

**Q**: "Your conversational RAG answers a follow-up wrongly: the user said 'What about Germany?' after a question on India duties, and it returned India data. The retrieval logs show a condensed question 'What about India duties for Germany?'. What is wrong?"

**A.** The condense prompt is mixing old context into the new one. Fix the condense prompt: "If the new question changes an entity, replace the old entity; do not keep both." Add few-shot examples of topic switches, log the standalone question, test with a conversation eval set containing entity changes, and consider metadata filters (country=Germany) extracted explicitly rather than relying on free-text rewrite.

**Q1. What are the inputs of ConversationalRetrievalChain?**

**A.** `question` and `chat_history` (list of tuples or messages), or a memory object that provides history.

**Q2. Why two LLM calls per turn?**

**A.** One to condense history + question into a standalone question for retrieval, another to answer using retrieved context.

**Q3. How do you return sources?**

**A.** `return_source_documents=True`, then read `source_documents` in the output.

**Q4. How can you reduce its cost?**

**A.** Use a cheaper model for condensing (`condense_question_llm`), skip condensing when history is empty, trim history, lower `k`.

**Q5. Compare ConversationalRetrievalChain with the modern approach for a production bot.**

**A.** The modern approach exposes each step: you control the condense prompt, retriever, answer prompt, history storage, streaming and tracing, and it runs in LangGraph when you need grading or tools. The legacy chain bundles these behind one class with limited hooks, and is deprecated, so new bots should use create_history_aware_retriever + create_retrieval_chain (or a LangGraph graph).

## [263. LCEL RAG Chain](../../ai-engineer-notes/08-langchain/263-lcel-rag-chain.md)

**Q. Tricky interview question**

**Q**: "In your LCEL RAG chain the input is a string, but you now need to pass `question` and `language`. The chain breaks with 'expected string'. Why?"

**A.** `RunnablePassthrough()` forwards the whole input. When input becomes a dict, `retriever` receives a dict instead of a string. Use `itemgetter("question") | retriever` for retrieval and `itemgetter("language")` for the prompt variable. LCEL passes exactly what the previous step outputs, so the shape of data at each pipe must be tracked. Use `chain.get_graph().print_ascii()` or LangSmith traces to inspect.

**Q1. What is LCEL?**

**A.** LangChain Expression Language: compose `Runnable`s using the `|` operator into chains with built-in sync/async/stream/batch.

**Q2. What does `RunnablePassthrough` do?**

**A.** Passes its input through unchanged, often used to keep the original question beside retrieved context.

**Q3. How do you return sources with an LCEL RAG chain?**

**A.** Use `RunnableParallel` (or `.assign`) to keep `docs` next to the generated answer, then return metadata from the docs.

**Q4. How does streaming work in LCEL RAG?**

**A.** `chain.astream(...)` yields output chunks as the LLM generates them; `StrOutputParser` supports streaming, so you can forward tokens to the client.

**Q5. How would you make an LCEL RAG chain production-ready?**

**A.** Build once at startup; use async; add timeouts, `.with_retry()` and `.with_fallbacks()` (cheaper or backup model); score-threshold retrieval with empty-context handling; strict citation prompt; caching; LangSmith tracing; evaluation sets for faithfulness; token and latency metrics; and rate limits per user.

## [264. Callbacks in LangChain](../../ai-engineer-notes/08-langchain/264-callbacks-in-langchain.md)

**Q. Tricky interview question**

**Q**: "Your handler's `on_llm_start` never fires with a ChatOpenAI model, though it worked with an old completion LLM. Why?"

**A.** Chat models fire `on_chat_model_start` (it receives messages, not prompt strings). If a handler implements only `on_llm_start`, LangChain's default `on_chat_model_start` raises `NotImplementedError` and then falls back to `on_llm_start` with stringified messages, which can hide the difference; so implement `on_chat_model_start` explicitly. Also check: sync vs async handler in an async chain, callbacks passed at run time via `config`, and for token usage that the provider returns it (for streaming OpenAI, usage may need `stream_usage=True`).

**Q1. What is a callback in LangChain?**

**A.** A handler object with methods that LangChain invokes on events (LLM start/end, tokens, tools, chain errors).

**Q2. How do you attach callbacks to a chain?**

**A.** Pass `config={"callbacks": [handler]}` at invoke time (request-scoped), or set `callbacks=[...]` on an object (object-scoped).

**Q3. Difference between `BaseCallbackHandler` and `AsyncCallbackHandler`?**

**A.** Sync handlers run synchronously (in a thread executor in async chains); async handlers have `async def` methods and are awaited without blocking the loop.

**Q4. How can you count tokens and cost per request?**

**A.** A callback reading `LLMResult.llm_output["token_usage"]` (or `usage_metadata` on messages), summed per request; `get_openai_callback()` does this for OpenAI. Persist it with user or tenant id.

**Q5. Design observability for a RAG service with callbacks.**

**A.** A per-request handler collects: retriever latency and doc count (`on_retriever_end`), LLM latency and tokens (`on_llm_end`), errors (`on_*_error`), and the final answer. Push to metrics (Prometheus) and structured logs with a request id; use LangSmith for traces; sample prompts to avoid logging PII; alert on error rate, p95 latency and cost per request.

## [265. LangChain Streaming](../../ai-engineer-notes/08-langchain/265-langchain-streaming.md)

**Q. Tricky interview question**

**Q**: "Your streaming endpoint works locally, but in production behind nginx the user still sees the whole answer at once at the end. The code is correct. What is wrong?"

**A.** A reverse proxy or CDN is **buffering** the response. nginx buffers upstream responses by default, so SSE frames are collected and released together. Fix: set header `X-Accel-Buffering: no` (or `proxy_buffering off;`), send `Cache-Control: no-cache`, disable gzip for `text/event-stream`, and make sure the load balancer idle timeout is longer than your longest answer. Also check that no middleware (e.g. `GZipMiddleware`) wraps the stream. The LangChain code is not the problem - the transport is.

**Q1. What is the difference between `.invoke()` and `.stream()`?**

**A.** `.invoke()` returns the full result once. `.stream()` returns an iterator of chunks as they are produced. Total time is similar, but time-to-first-token is much lower with streaming.

**Q2. What do `astream` and `stream` return for a chat model?**

**A.** `AIMessageChunk` objects. With `StrOutputParser` at the end of the chain they become plain `str` pieces. `AIMessageChunk` objects can be added with `+` to rebuild the full message.

**Q3. When do you use `astream_events` instead of `astream`?**

**A.** When you need events from inside the chain: which step started/ended, tokens from a specific model, retriever documents, tool calls. `astream` only gives the final output stream of the last step. Use `version="v2"` and filter by `event` and `name`/tags.

**Q4. How do you get token usage while streaming?**

**A.** With OpenAI set `stream_usage=True` on `ChatOpenAI` (or `stream_options={"include_usage": True}`). The last chunk carries `usage_metadata`; merge chunks with `+` and read `final.usage_metadata`. Without it, streaming responses report no usage and your cost tracking is blind.

Q5 (Hard): How would you stream structured JSON output (a tariff record) so the UI can render fields as they arrive?
A5: Use `JsonOutputParser` (or `PydanticOutputParser` with partial parsing) - it emits progressively larger partial dicts as the JSON grows. Alternatively use a provider's structured output with `.astream` and merge partials. Send only the diff to the client, validate the final object with Pydantic once at the end, and treat partial objects as untrusted (fields may be missing or cut). Never act on a partial result (e.g. write to DB) before the final validated one.

## [266. LangChain Async](../../ai-engineer-notes/08-langchain/266-langchain-async.md)

**Q. Tricky interview question**

**Q**: "You switched a 500-item job from a sync loop to `asyncio.gather` and it became *slower overall* with many failures. Why?"

**A.** Unbounded concurrency hit the provider's rate limit (RPM/TPM). 429 errors trigger retries with backoff, and all retries land at the same time (thundering herd), so total time grows and many calls finally fail. Fix: cap concurrency (`max_concurrency` or `Semaphore`), use retry with **jitter**, and size the limit from your quota (e.g. RPM 500 and 2 s per call -> about 16 concurrent). Also use `return_exceptions=True` so one failure does not cancel the others, and consider the Batch API for non-urgent bulk jobs.

**Q1. What are the async methods on a Runnable?**

**A.** `ainvoke`, `astream`, `abatch`, `astream_events`, `abatch_as_completed`. They mirror `invoke`, `stream`, `batch`.

**Q2. Why is async important for FastAPI + LLM apps?**

**A.** LLM calls are I/O-bound (waiting). Async lets one event loop serve many requests while calls wait. A sync call in an async route blocks the loop and stalls everyone.

**Q3. How do you limit parallelism in `abatch`?**

**A.** `config={"max_concurrency": N}` (RunnableConfig). For custom code use `asyncio.Semaphore(N)`. Base N on provider rate limits.

**Q4. `gather` vs `abatch` - which one?**

**A.** `abatch` is simplest for the same chain over many inputs (built-in concurrency cap, `return_exceptions`). `gather` is for *different* coroutines (different chains, DB calls, tool calls) or when you need custom per-item logic.

Q5 (Hard): How do you handle cancellation correctly in async LangChain code?
A5: When the client disconnects, the task gets `CancelledError`. Do not catch it with a bare `except Exception` that swallows it (in Python 3.8+ it is `BaseException`, but custom wrappers can still hide it); always re-raise it, and use `try/finally` for cleanup (close streams, release semaphores). With `asyncio.TaskGroup` (3.11+) one failing task cancels siblings - good for all-or-nothing work, bad for bulk jobs that should tolerate failures (use `gather(return_exceptions=True)` there). Cancelling stops reading the stream, which also stops token spend for streaming calls.

## [267. LangChain Error Handling](../../ai-engineer-notes/08-langchain/267-langchain-error-handling.md)

**Q. Tricky interview question**

**Q**: "You added `.with_fallbacks([gpt-4o-mini])` to a chain `prompt | gpt-4o | parser`. Yet when `gpt-4o` returns bad JSON, the user still gets an error. Why, and what is the fix?"

**A.** The fallback was attached only to the LLM step, but the failure happens later, in the **parser**. Fallbacks protect only the runnable they wrap. Because `with_fallbacks` was applied to the model alone, the parser exception is outside it. Fix: wrap the whole unit `(prompt | llm | parser).with_fallbacks([(prompt | small | parser)])` so a parse failure triggers the fallback tier, or use `exceptions_to_handle` to include `OutputParserException`. Also better: use `with_structured_output` to reduce parse failures at the source.

**Q1. What is the difference between `with_retry` and `with_fallbacks`?**

**A.** `with_retry` runs the *same* runnable again (good for transient errors). `with_fallbacks` switches to a *different* runnable (backup model/chain) after the main one fails (good for outages or persistent failures).

**Q2. Which errors should be retried?**

**A.** Transient ones: 429 rate limit, 5xx, timeouts, connection resets. Not retried: 400 bad request, 401/403 auth, context-length exceeded, validation errors - they will fail the same way.

**Q3. What is exponential backoff with jitter?**

**A.** Wait time doubles each attempt (1 s, 2 s, 4 s) plus a random amount. Jitter stops many clients from retrying at the same instant (thundering herd). LangChain's `wait_exponential_jitter=True` does this.

**Q4. How do you handle invalid JSON from an LLM?**

**A.** Prefer `with_structured_output(PydanticModel)` (provider-enforced). Otherwise catch `OutputParserException`, retry once with the error message in the prompt (or `OutputFixingParser`), validate with Pydantic, and have a degraded fallback.

Q5 (Hard): Design error handling for a 100K-row batch classification job.
A5: Use `abatch(..., max_concurrency=N, return_exceptions=True)` (or the provider Batch API); retry transient errors with jitter inside each item; write results to storage as they complete (checkpoint) so a crash resumes instead of restarts; collect failed rows into a dead-letter list for a second pass with a different model; keep a circuit breaker (stop sending if error rate > X% for Y seconds); log metrics (success rate, retries, cost). Idempotent writes (keyed by row id) make re-runs safe.

## [268. LangChain Caching](../../ai-engineer-notes/08-langchain/268-langchain-caching.md)

**Q. Tricky interview question**

**Q**: "You enabled `set_llm_cache(InMemoryCache())` in a FastAPI app running 4 uvicorn workers on 2 pods. Hit rate is far lower than the repeat rate in the logs. Why?"

**A.** `InMemoryCache` lives in each process's memory. With 4 workers x 2 pods there are 8 separate caches, each starting cold, and each is lost on restart/deploy. A query that repeats is only a hit if it lands on the same process. Fix: use a shared cache (Redis) so all workers see the same entries, add a TTL, and normalize inputs. Also check that the cache key really is identical: a changing field in the prompt (timestamp, request id, random few-shot order) makes every key unique.

**Q1. What does `set_llm_cache` do?**

**A.** It sets a global cache used by chat models and LLMs. Before calling the provider, LangChain checks the cache with a key made from the prompt and the model's parameters. Hit = no API call.

**Q2. What is in the cache key?**

**A.** The prompt (messages) plus the "llm string" - model name and parameters like temperature, stop words. Change any of them and it is a different key.

**Q3. Exact cache vs semantic cache?**

**A.** Exact: string-equal prompt only; fast and safe. Semantic: embed the prompt and return the answer of a *similar* earlier prompt if similarity is above a threshold; higher hit rate but a risk of wrong answers (e.g. "HS code for lithium battery 3.7V" vs "...48V" may differ in duty). For classification of regulated data prefer exact + normalization.

**Q4. How do you invalidate cache when the tariff schedule changes?**

**A.** Put a data version in the key (`hs:tariff-2025-v2:...`) and bump it - old keys are never read and expire by TTL. Alternatively delete by prefix/`FLUSHDB` on a dedicated Redis DB. TTL is the safety net.

Q5 (Hard): How is LLM response caching different from provider prompt caching, and how would you use both?
A5: Response caching (LangChain/Redis) returns a *stored final answer* for an identical request: cost 0, no provider call. Prompt caching (OpenAI automatic for long prefixes, Anthropic `cache_control`) still runs the model but charges less (e.g. up to ~90% discount on cached input tokens) for a repeated *prefix* such as a long system prompt + tariff rules. Use both: response cache for exact repeats; prompt cache for the large static prefix when the question part differs. Keep static content first in the prompt and variable content last so the prefix is reusable.

## [269. LangChain Tracing](../../ai-engineer-notes/08-langchain/269-langchain-tracing.md)

**Q. Tricky interview question**

**Q**: "Your traces show the LLM step takes only 1.2 s, but users see 6 s responses. Where do you look?"

**A.** The latency is outside the model step. In the trace tree check the *other* children and the gaps: retrieval (vector DB), reranker, tool calls, prompt formatting with a huge context, output parser, or sequential steps that could be parallel. Also look at time *before* the root run starts (queueing, cold start, auth middleware, DB lookups in FastAPI) - that is invisible to LangChain tracing and needs APM spans (OpenTelemetry) on the web layer. Compare the root run's duration with the sum of children to find "dark time". Also check whether tracing itself is blocking (a synchronous tracer or a slow callback handler can add latency; LangSmith sends in a background thread).

**Q1. What is a callback handler in LangChain?**

**A.** A class with methods like `on_chain_start`, `on_llm_end`, `on_tool_error` that LangChain calls during a run. You use it for logging, metrics, token counting or streaming.

**Q2. How do you enable LangSmith tracing?**

**A.** Set env vars `LANGSMITH_TRACING=true`, `LANGSMITH_API_KEY`, and optionally `LANGSMITH_PROJECT` (older code uses `LANGCHAIN_TRACING_V2`, `LANGCHAIN_API_KEY`). No code change is required; all Runnables are traced automatically.

**Q3. What is the difference between tags and metadata?**

**A.** Tags are simple string labels for filtering (`"prod"`, `"prompt_v3"`). Metadata is key-value data (`user_id`, `request_id`, `model_version`). Both are inherited by child runs.

**Q4. How do you trace a plain Python function?**

**A.** Decorate it with `@traceable` from `langsmith` (or wrap it in `RunnableLambda`). It then appears as a node in the trace tree.

Q5 (Hard): Design an observability strategy for an LLM service with 1M requests/day and privacy constraints.
A5: Three layers. (1) Metrics for every request, cheap: latency, tokens, cost, status, tier/model, cache hit - exported to Prometheus/OpenTelemetry. (2) Traces for a sample (e.g. 5-10%) plus 100% of errors and slow requests (tail-based sampling), with PII masking (hide inputs/outputs or redact before sending) or a self-hosted tracer (LangSmith self-hosted, Langfuse, Phoenix). (3) Offline evaluation: save failed/low-rated traces to a dataset, replay with new prompt versions before release. Add request_id correlation between API logs and traces, retention limits, and access control. Alert on cost per request and error-rate drift.

## [270. LangChain Best Practices](../../ai-engineer-notes/08-langchain/270-langchain-best-practices.md)

**Q. Tricky interview question**

**Q**: "A prompt tweak that 'obviously improves' answers was shipped, and two weeks later accuracy had dropped 8% but nobody noticed. What process failures led to this, and how do you prevent it?"

**A.** (1) No evaluation set - quality was judged by a few hand-picked examples. (2) The prompt was not versioned, so traces could not be compared before and after. (3) No monitoring of quality signals (user corrections, low confidence rate). Prevention: keep prompts in version control with a version tag in every trace; maintain a golden dataset (100-500 labelled cases, including past failures) and run it in CI - fail the build if accuracy drops by more than a threshold; deploy gradually (canary 5%), compare metrics by tag, and roll back by config. Use LLM-as-judge only as a supplement to labelled data, and track drift weekly.

**Q1. Why prefer LCEL over the old `LLMChain`?**

**A.** LCEL gives one uniform interface (`invoke/stream/batch` + async), automatic streaming and parallelism, built-in retry/fallback and tracing. `LLMChain` and friends are legacy and deprecated.

**Q2. Why should chains be built once?**

**A.** Building creates model clients and HTTP pools. Doing it per request wastes time and resources. Build at startup (lifespan or cached factory) and reuse - chains are stateless and safe to share.

**Q3. What is dependency injection in this context and why does it help?**

**A.** Pass the model (or the whole chain) in as an argument instead of creating it inside the function. Tests pass a fake model; production passes `ChatOpenAI`; changing providers touches one place.

**Q4. How do you make LLM output reliable for downstream code?**

**A.** `with_structured_output(PydanticModel)` (provider-enforced JSON/tool call), Pydantic validation with constraints, `temperature=0`, retries on parse failure, and fallbacks. Never `eval()` or regex-parse free text.

Q5 (Hard): When would you choose LangGraph over a plain LCEL chain, and what changes in testing and deployment?
A5: Choose LangGraph when the control flow depends on results: loops (retry until confident), branches (route by product type), tool-using agents, human approval, parallel sub-tasks with a join, or long jobs that must resume after a crash (checkpointer + thread_id). Testing: unit-test each node as a plain function with fake models; test routing functions separately; run whole-graph tests with scripted fake responses and assert the path taken. Deployment: persist checkpoints in Postgres/Redis (not in-memory), set recursion limits to stop infinite loops, add per-node retry policies and timeouts, and trace with node-level tags. Keep LCEL for the simple pieces inside nodes.

## [LangChain v1 and middleware](../../ai-engineer-notes/08-langchain/langchain-v1-agents-middleware.md)

**Q. How would you migrate an existing AgentExecutor service?**

**A.** Pin its baseline and collect a reviewed fixture of messages, tool calls and outcomes. Move to `create_agent` with message state, wrap policies in middleware and compare results, latency, side effects and recovery before switching traffic.

**Q. What happens when an agent reaches its recursion limit?**

**A.** Return a bounded incomplete or failed job state, retain its trace and safe checkpoint, and allow a controlled retry when appropriate. Investigate repeated tool calls and missing success criteria.

**Q. Can two users share the same agent instance?**

**A.** Share immutable configuration where supported. Supply caller context for each run, keep thread IDs authorized and isolate credentials, cache keys and request sessions.

**Q. How do you test an MCP-powered agent?**

**A.** Use a fake model for a known tool sequence and a local fixture server for discovery, validation, cancellation and unauthorized access. Exercise actual provider behavior separately, with a graded evaluation set.

**Q. What is the difference between MCP transport failure and a tool execution error?**

**A.** Transport failure concerns reaching or communicating with the server and can leave the outcome uncertain. A tool result can report an application failure. Handle both with a deadline, typed error states and operation-specific retry policy.

**Q. How do you handle a disconnected streaming user?**

**A.** Decide whether the work should stop or continue as a job. Stop cancellable model and tool work when appropriate, record a durable state, and reconcile any external write whose acknowledgement was lost.
