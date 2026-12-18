# Interview Problems Q&A

## Important scenario Q&A

**Q. How would you demonstrate an agent with unreliable internet?**

**A.** Use deterministic fixture tools and a replayable trace. Label the simulation and show both success and a controlled failure.

## [571. Build Basic LLM Chat (FastAPI)](../../ai-engineer-notes/21-interview-problems/571-build-basic-llm-chat-fastapi/notes.md)

**Q. Tricky interview question**

**Q**: "You run uvicorn with 4 workers and a user's second message sometimes forgets the first. Why?"

**A.** Sessions live in each worker process's memory. Requests land on different workers, so the history is missing. Fix: external store (Redis/Postgres) keyed by session id, or sticky routing as a stopgap. Also set a TTL and guard against concurrent writes to the same session (use an atomic append or a lock).

**Q1. Why are LLM APIs "stateless"?**

**A.** Each request is independent; the model only sees the messages you send, so you must resend history.

**Q2. What does `max_tokens` do?**

**A.** Caps output length, so it caps output cost and latency.

**Q3. How would you stop one user from draining your budget?**

**A.** Per-user rate limits and daily token quotas, input size caps, and `max_tokens`; track `usage` per user.

**Q4. Where should the system prompt live and why?**

**A.** In the service layer, added server-side on each call, so clients cannot override it; version it in config.

**Q5. How do you handle provider outages?**

**A.** Timeouts, retries with exponential backoff and jitter on 429/5xx only, circuit breaker, fallback model, and a clear 503/504 to the client.

## [572. Build RAG from Scratch](../../ai-engineer-notes/21-interview-problems/572-build-rag-from-scratch/notes.md)

**Q. Tricky interview question**

**Q**: "Retrieval returns the right chunk, but the answer is still wrong. What do you check?"

**A.** (1) Chunk boundaries: the answer may be split across chunks; add overlap or parent-document retrieval. (2) Context order: "lost in the middle", so put the best chunk first. (3) Prompt: instruct to answer only from context and cite. (4) Conflicting chunks (old vs new tariff); add metadata filters like effective date. (5) Model too weak for the reasoning; test a stronger model. Measure retrieval and generation separately (recall@k vs faithfulness).

**Q1. What is an embedding?**

**A.** A vector of numbers representing meaning; similar texts have nearby vectors.

**Q2. Why chunk documents?**

**A.** Embeddings of a whole document are blurry and context windows are limited; chunks give focused retrieval.

**Q3. What does overlap do and what is its cost?**

**A.** Preserves facts that span borders; costs extra storage and duplicate tokens in prompts.

**Q4. How do you evaluate a RAG system?**

**A.** Retrieval: recall@k, MRR on labelled questions. Generation: faithfulness (grounded in context), answer relevance. Use a golden set plus spot checks.

**Q5. How would you scale this to 10 million chunks?**

**A.** Vector DB with ANN (HNSW), metadata filtering, hybrid BM25+vector, reranker on top 50, async batch ingestion, embedding cache, sharding, and monitoring of retrieval quality and latency.

## [573. Build RAG with LangChain](../../ai-engineer-notes/21-interview-problems/573-build-rag-with-langchain/notes.md)

**Q. Tricky interview question**

**Q**: "Your LangChain RAG is accurate on small tests but latency is 6 seconds in production. Where do you look?"

**A.** Trace it (LangSmith) to split time: embedding the query, vector search, reranker, LLM time-to-first-token and generation length. Typical fixes: smaller `k`, cap `max_tokens`, stream tokens so the user sees output sooner, async/parallel retrieval, cache query embeddings and frequent answers, move the vector DB near the app, use a faster model for simple questions. Do not guess; measure each stage.

**Q1. What is LCEL?**

**A.** LangChain Expression Language: composing Runnables with `|` into chains that support invoke, batch, stream and async.

**Q2. What is a retriever?**

**A.** A Runnable that takes a query string and returns relevant `Document`s.

**Q3. Why `RunnablePassthrough`?**

**A.** It forwards the original input (the question) unchanged alongside the retrieved context.

**Q4. How do you add citations?**

**A.** Put ids from metadata into the context and instruct the model to cite; return `source_documents`/ids separately for the UI.

**Q5. LangChain vs writing it yourself?**

**A.** LangChain speeds up and standardises (swap providers, streaming, tracing) but adds abstraction and version churn; for a tiny pipeline hand-written code may be clearer. Choose based on team size, need for integrations and observability.

## [574. Build RAG with LlamaIndex](../../ai-engineer-notes/21-interview-problems/574-build-rag-with-llamaindex/notes.md)

**Q. Tricky interview question**

**Q**: "`response_mode='refine'` gave better answers than `compact` but your bill tripled. Why?"

**A.** `compact` stuffs as many chunks as fit into one LLM call. `refine` calls the LLM once per chunk, feeding the previous answer forward, so N chunks means N calls and growing prompts. That improves use of all chunks but multiplies calls, latency and tokens. Use `compact` by default, `tree_summarize` for summaries, and use `refine` only when accuracy needs it; reduce `similarity_top_k` or rerank first.

**Q1. What is a Node in LlamaIndex?**

**A.** A chunk of a Document with metadata and relationships; the unit that is embedded and retrieved.

**Q2. What does `VectorStoreIndex.from_documents` do?**

**A.** Parses documents into nodes, embeds them, and stores the vectors in a vector store.

**Q3. What is `Settings`?**

**A.** Global configuration for LLM, embedding model, node parser and similar defaults.

**Q4. LlamaIndex vs LangChain?**

**A.** LlamaIndex: data ingestion/indexing/query focus with strong connectors. LangChain: general orchestration (chains, agents, tools). They are often combined.

**Q5. How do you improve retrieval quality in LlamaIndex?**

**A.** Better chunking (sentence/semantic), metadata filters, hybrid retrieval, a reranker postprocessor, query transformation (rewrite, HyDE), and an eval set measuring hit rate and MRR.

## [575. Build Streaming Chat API](../../ai-engineer-notes/21-interview-problems/575-build-streaming-chat-api/notes.md)

**Q. Tricky interview question**

**Q**: "Streaming works locally but in production the answer arrives all at once after 10 seconds. Why?"

**A.** Something between client and app is buffering. Common causes: Nginx `proxy_buffering on` (disable it or send `X-Accel-Buffering: no`), gzip compression middleware buffering small chunks, a CDN or API gateway that buffers responses, or a sync generator blocking the event loop. Verify with `curl -N` against the app directly, then through each hop. Also ensure the generator is async and yields frequently.

**Q1. What is SSE?**

**A.** A one-way, text-based streaming protocol over HTTP; each event is lines like `data: ...` ending with a blank line.

**Q2. SSE vs WebSocket?**

**A.** SSE is one-way server-to-client over plain HTTP with auto-reconnect; WebSocket is two-way and heavier. Chat token streaming usually needs only SSE.

**Q3. What is time to first token (TTFT)?**

**A.** Delay until the first token arrives; the main driver of perceived responsiveness.

**Q4. How do you handle errors mid-stream?**

**A.** Status is already 200, so emit an `error` event, close the stream, and let the client show a retry option; log server-side.

**Q5. How do you count tokens and cost when streaming?**

**A.** With OpenAI, request usage in the final chunk (`stream_options={"include_usage": True}`, verify in current docs) or count with a tokenizer; accumulate the text server-side to log and bill; on disconnect, record partial usage.

## [576. Build Structured Output API](../../ai-engineer-notes/21-interview-problems/576-build-structured-output-api/notes.md)

**Q. Tricky interview question**

**Q**: "You use native structured output (constrained decoding), so the JSON is always schema-valid. Do you still need validation code?"

**A.** Yes. Constrained decoding guarantees syntax and (mostly) types, but not business meaning. The model can return `hs_code: "9999.99"` which matches the pattern but does not exist in the tariff table. Refusals and truncated output (hit `max_tokens`) can also break the shape. So: schema for shape, then semantic checks (lookup in the real table), then retry or fallback. Also note provider schema subsets differ, so some constraints like `pattern` may not be enforced by the provider.

**Q1. Why not just ask the LLM "reply in JSON" in the prompt?**

**A.** Prompts are suggestions, not guarantees. Models add prose or fences and sometimes drop fields. You need parsing and validation, and ideally provider-level structured output.

**Q2. What is a schema in this context?**

**A.** A formal description of fields, types and constraints, written as a Pydantic model or JSON Schema. It is sent to the LLM and also used to validate the reply.

**Q3. How do you design the retry loop?**

**A.** Bounded attempts (2-3), feed the exact validation error back to the model, keep temperature low, log each failure, and raise a typed error at the end so the API can return 502 or a fallback.

**Q4. Native structured output vs prompt + validate: trade-offs?**

**A.** Native (tool-calling / constrained decoding) gives far fewer failures and fewer retries, but ties you to provider features and schema subsets. Prompt + validate works with any model but costs more retries. Best: native when available, plus validation anyway.

Q5 (Hard): How do you evolve the schema without breaking clients?
A5: Version the schema (`/v2/classify`), add only optional fields with defaults, never change meaning of existing fields, and keep a contract test suite with recorded LLM outputs. Pin the prompt version with the schema, because a prompt change can change output distribution even if the schema is the same.

## [577. Build Semantic Search](../../ai-engineer-notes/21-interview-problems/577-build-semantic-search/notes.md)

**Q. Tricky interview question**

**Q**: "Semantic search returns 'HS 8517.13' for 'phone' but misses the exact code the user typed, '8517.13'. Why, and how do you fix it?"

**A.** Embeddings capture meaning, not exact identifiers; codes, SKUs and rare tokens embed poorly. Fix with hybrid search: combine keyword/BM25 (exact match) with vector similarity and merge scores (for example Reciprocal Rank Fusion). Or detect code-shaped queries with a regex and do a direct lookup first. This is exactly why the next problem in the series is hybrid search.

**Q1. What is an embedding?**

**A.** A list of numbers (vector) representing the meaning of text, so that similar meanings are close in space.

**Q2. Why cosine similarity?**

**A.** It compares direction, not length, so long and short texts are comparable. With normalised vectors it equals a dot product, which is fast.

**Q3. What is chunking and why does it matter?**

**A.** Splitting long documents into smaller pieces (for example 200-500 tokens with some overlap) before embedding. Too big dilutes meaning; too small loses context.

**Q4. How do you scale beyond brute force?**

**A.** Use an approximate nearest neighbour index (HNSW, IVF) in a vector database such as Qdrant, pgvector or FAISS. It trades a little recall for much lower latency.

Q5 (Hard): How would you evaluate and improve search quality?
A5: Build a labelled set of query to correct-code pairs, measure recall@k and MRR, then compare changes: embedding model, chunking, hybrid search, reranker (cross-encoder). Track per-segment results (Hindi queries, code queries) because averages hide failures.

## [578. Build Hybrid Search](../../ai-engineer-notes/21-interview-problems/578-build-hybrid-search/notes.md)

**Q. Tricky interview question**

**Q**: "Hybrid search made recall better overall, but one query class got worse: long natural-language questions. Why, and what do you do?"

**A.** Long questions contain many common words, so BM25 returns noisy matches and RRF gives them equal weight to good vector hits. Fixes: drop stop words or use query-length-aware weights (lower BM25 weight for long queries), rewrite the query with an LLM into keywords for BM25 and a clean sentence for vectors, and add a cross-encoder reranker. Always measure per query class, not only average recall.

**Q1. What does BM25 score depend on? (Easy)**

**A.** Term frequency in the document (with saturation via k1), inverse document frequency (rare terms matter more) and document length normalisation (b).

**Q2. Why hybrid instead of only vectors? (Easy)**

**A.** Vectors miss exact identifiers and rare terms; keywords miss synonyms. Hybrid covers both failure modes.

**Q3. Why RRF and what is k=60? (Medium)**

**A.** RRF uses ranks, so incompatible score scales do not matter. k dampens the dominance of rank 1; 60 is the common default from the original paper. It is robust with no tuning.

**Q4. How do you evaluate that hybrid helps? (Medium)**

**A.** Build a golden set with labelled relevant docs, compare BM25, vector and hybrid on recall@k and MRR, and slice by query type (code lookups, paraphrases, long questions).

**Q5. Design hybrid search for 50M chunks with 200 ms p95. (Hard)**

**A.** Use a store with native hybrid (Elasticsearch/OpenSearch, Qdrant, Weaviate) or shard both indexes. Run both retrievers in parallel with per-retriever timeouts, fetch top 50 each, fuse with RRF, rerank only the top 20 with a small cross-encoder, cache frequent queries, and use ANN (HNSW) with filters pushed down (country, year) to shrink the candidate set.

## [579. Build Multi-turn Chatbot](../../ai-engineer-notes/21-interview-problems/579-build-multi-turn-chatbot/notes.md)

**Q. Tricky interview question**

**Q**: "After 30 turns the bot forgets the user's country, mentioned in turn 2, and gives wrong duty rates. You trim to the last 10 turns. How do you fix it?"

**A.** Sliding windows drop facts that matter. Separate durable facts from chat: extract key entities (country, product, currency) into a structured "profile" stored outside the window and injected into the system prompt each turn, and summarise the rest. This is memory layering: short-term window, rolling summary, long-term facts. Test with a "recall turn 2 at turn 30" evaluation.

**Q1. Why are LLM APIs "stateless"? (Easy)**

**A.** Each request is independent; the model keeps nothing between calls. You must resend context you want it to use.

**Q2. Why key memory by session_id? (Easy)**

**A.** To isolate users, prevent data leakage and allow concurrent conversations.

**Q3. Sliding window vs summary memory? (Medium)**

**A.** Window keeps recent turns verbatim (cheap, loses old facts). Summary compresses old turns (keeps gist, may lose detail and costs an extra LLM call). Combine both, plus a facts store.

**Q4. How do you handle concurrent messages in one session? (Medium)**

**A.** Use a per-session lock or a queue so turns are processed in order; otherwise history can interleave and responses answer the wrong question.

**Q5. How do you scale the chatbot to many workers and keep latency low? (Hard)**

**A.** Store sessions in Redis/Postgres (not process memory), stream tokens (SSE/WebSocket) for perceived speed, use prompt caching for the stable system prompt, summarise asynchronously off the request path, set TTLs, and use sticky routing or optimistic versioning to avoid lost updates.

## [580. Build Agent with Tools](../../ai-engineer-notes/21-interview-problems/580-build-agent-with-tools/notes.md)

**Q. Tricky interview question**

**Q**: "The model keeps calling `lookup_hs_code` with 'phone' and the tool returns NOT_FOUND again and again. What do you change?"

**A.** Make errors informative ("unknown product 'phone'. Try: smartphone, laptop, tshirt"), improve the tool description and enum-constrain arguments, deduplicate identical failing calls in the loop (inject "you already tried this"), and cap steps. Return structured errors, not stack traces. Optionally add a fuzzy-match tool.

**Q1. Does the LLM execute the tool? (Easy)**

**A.** No. It only emits a request (name + JSON args). Your code executes it.

**Q2. Why describe tools with JSON schema? (Easy)**

**A.** It tells the model valid argument names/types and lets you validate before running.

**Q3. How do you make tools safe? (Medium)**

**A.** Whitelist, validate args (pydantic), least-privilege credentials, timeouts, idempotency keys for writes, human approval for destructive actions.

**Q4. Parallel tool calls? (Medium)**

**A.** Models can return several calls in one turn; run independent ones with `asyncio.gather` and return each result with its `tool_call_id`.

**Q5. How do you debug an agent that picks the wrong tool? (Hard)**

**A.** Trace every step (inputs, tool choice, outputs), review tool descriptions for overlap, reduce the tool count or route to sub-agents, add few-shot examples, evaluate on a golden set of tasks with expected tool sequences, and consider forcing `tool_choice` for deterministic steps.

## [581. Build ReAct Agent](../../ai-engineer-notes/21-interview-problems/581-build-react-agent/notes.md)

**Q. Tricky interview question**

**Q**: "Your ReAct agent answers correctly but each query costs 5x more than a plain RAG call. Is ReAct the right choice?"

**A.** Not necessarily. ReAct pays for several sequential LLM calls and a growing transcript. If the path is mostly fixed (retrieve then answer), use a deterministic pipeline or a small LangGraph with a single decision node. Keep ReAct for open-ended tasks where the number of steps varies. Reduce cost with a cheap model for routing, short thoughts, transcript truncation and caching tool results.

**Q1. What do the letters in ReAct stand for? (Easy)**

**A.** Reasoning and Acting, interleaved.

**Q2. Why a stop sequence on "Observation:"? (Easy)**

**A.** So the model cannot fabricate tool results; real output is inserted by your code.

**Q3. ReAct vs native function calling? (Medium)**

**A.** Native calling returns structured JSON validated by the provider and is less fragile. ReAct text works on any model and shows reasoning, but needs parsing and is more error-prone.

**Q4. Is showing Thoughts to users safe? (Medium)**

**A.** Thoughts may leak internal prompts, tool names or sensitive data and can be unfaithful explanations. Log them for debugging; show users a sanitised status instead.

**Q5. How do you stop an agent that loops with near-identical actions? (Hard)**

**A.** Track (action, input) pairs; on repeats inject a warning or abort; cap steps and tokens; add a reflection step ("what is different now?"); give a fallback "ask user for clarification" tool; evaluate loops in traces.

## [582. Build LangGraph Workflow](../../ai-engineer-notes/21-interview-problems/582-build-langgraph-workflow/notes.md)

**Q. Tricky interview question**

**Q**: "Two parallel nodes both write `sources` to state. Results randomly overwrite each other. Why?"

**A.** Without a reducer, the last write wins. In LangGraph you annotate the key with a reducer (e.g. `Annotated[list, operator.add]`) so parallel updates are merged. The lesson: parallel branches need explicit merge semantics.

**Q1. What are the three core pieces of LangGraph? (Easy)**

**A.** State, nodes and edges.

**Q2. Why a graph instead of a chain? (Easy)**

**A.** Graphs allow loops, branches and retries; chains are linear.

**Q3. What is a checkpointer? (Medium)**

**A.** It saves state after each step per thread_id, enabling memory, resuming after failure and time-travel debugging.

**Q4. How do you add human approval? (Medium)**

**A.** Pause with an interrupt before a risky node, persist state, show it to a human, then resume with their decision.

**Q5. When would you choose LangGraph over a free-form agent? (Hard)**

**A.** When you need predictable control, compliance and auditability: known stages, bounded retries, human checkpoints, testable nodes. Use agents inside a single node when you want flexibility but keep the outer flow deterministic.

## [583. Build Multi-Agent System](../../ai-engineer-notes/21-interview-problems/583-build-multi-agent-system/notes.md)

**Q. Tricky interview question**

**Q**: "Your multi-agent system is 4x slower and 3x costlier than the single agent, with no accuracy gain. What went wrong?"

**A.** Coordination overhead: every handoff re-sends context, the supervisor LLM adds calls, and agents were chained sequentially though independent. Fix: run independent agents in parallel, pass only the needed state, use rules (not an LLM) for obvious routing, use smaller models for workers, and benchmark single-agent vs multi-agent on a golden set before adopting the complexity.

**Q1. What is a supervisor agent? (Easy)**

**A.** A coordinator that routes tasks to worker agents and decides when the job is done.

**Q2. Why give each agent few tools? (Easy)**

**A.** Fewer choices means better tool selection, shorter prompts and easier testing.

**Q3. Shared state vs message passing? (Medium)**

**A.** Shared state (blackboard) is simple and auditable; message passing isolates agents and suits distributed systems but needs protocol design.

**Q4. How do you handle a failed worker? (Medium)**

**A.** Isolate errors (`return_exceptions=True`), retry with backoff, fall back to a default or a human, and mark the result partial rather than failing everything.

**Q5. How do you evaluate a multi-agent system? (Hard)**

**A.** Evaluate end-to-end on a golden set, then per agent (unit tests with fixed inputs), track trajectory metrics (steps, tool errors), cost and latency per request, and run ablations (single vs multi-agent) to prove the split helps.

## [584. Build Document Q&A System](../../ai-engineer-notes/21-interview-problems/584-build-document-qa-system/notes.md)

**Q. Tricky interview question**

**Q**: "Users say the answer is right but cites the wrong section. Retrieval metrics look fine. What is happening?"

**A.** The model ignores the provided ids or mixes chunks. Fixes: ask for quote-level citations (exact supporting sentence), validate that each cited quote appears in the cited chunk, label chunks with stable ids, reduce k to cut distractors, and add an automated citation-accuracy metric to evaluation.

**Q1. Why chunk documents? (Easy)**

**A.** Chunks fit context limits and let retrieval pick only relevant parts, saving cost and improving focus.

**Q2. What does "grounded" mean? (Easy)**

**A.** The answer is supported by retrieved text, not model memory.

**Q3. How to pick chunk size? (Medium)**

**A.** Balance precision (small) and context (large); start around 300-500 tokens with ~10-15% overlap, then tune on a golden set.

**Q4. How do you reduce hallucinated answers? (Medium)**

**A.** Strict prompt, temperature 0, relevance threshold, refusal option, citation validation, and evaluation for faithfulness.

**Q5. How do you keep answers fresh when documents change? (Hard)**

**A.** Version documents, re-embed only changed chunks (content hashes), keep metadata (version, date), soft-delete old chunks, schedule or event-trigger ingestion, and filter retrieval by latest version.

## [585. Build PDF Chat App](../../ai-engineer-notes/21-interview-problems/585-build-pdf-chat-app/notes.md)

**Q. Tricky interview question**

**Q**: "A fact is split across the end of page 5 and the start of page 6. Your per-page chunks miss it. Fix?"

**A.** Per-page chunking trades cross-page context for exact citations. Fix with overlap that crosses the page boundary (append the last N chars of page 5 to page 6's first chunk, citing "pages 5-6"), or retrieve neighbouring chunks (page +/- 1) after the top hit. Do not drop page metadata to solve this.

**Q1. Why keep the page number in each chunk?**

**A.** So the answer can cite its source and a human can verify it.

**Q2. Why `asyncio.to_thread` in `achat`?**

**A.** PDF parsing is blocking CPU/IO; running it directly would freeze the event loop for other requests.

**Q3. How do you detect a scanned PDF?**

**A.** All extracted page texts are empty/whitespace; `main.py` raises ValueError("no extractable text...") and the caller should run OCR.

**Q4. What replaces word-overlap in production?**

**A.** Embeddings plus a vector store (and often a reranker); the structure (chunks with page metadata, cite page) stays the same.

Q5 (Hard): How do you handle a 2,000 page PDF with many users?
A5: Extract and embed once at upload time (background job), store vectors with page metadata keyed by document id, and at query time only retrieve top-k chunks. Cache by file hash so re-uploads cost nothing.

## [586. Build CSV Chat App](../../ai-engineer-notes/21-interview-problems/586-build-csv-chat-app/notes.md)

**Q. Tricky interview question**

**Q**: "The plan is valid but the filter value is 'Smartphone' (capital S) and the CSV has 'smartphone'. What happens?"

**A.** `execute` uses exact equality, so no rows match and it raises "filter matched no rows" (the user sees a safe message, not a wrong 0). Fix by normalising case in `load` and in the filter, or by giving the LLM the allowed distinct values per column in the prompt. Never silently return 0 for an empty match.

**Q1. Why a JSON plan instead of generated code?**

**A.** Data cannot execute. We only run whitelisted operations, so injection cannot become code execution.

**Q2. Why return an error string from `chat` instead of raising?**

**A.** The user gets a safe explanation; the API does not return 500 for a bad model plan.

**Q3. What does `load` do to numbers?**

**A.** Tries `float(v)` for each cell and keeps strings when conversion fails, so `duty_usd` becomes numeric but `product` stays text.

**Q4. How would you support group-by or joins?**

**A.** Extend the plan schema (`group_by`) and implement it in `execute`; or translate the plan into parameterised SQL on a read-only connection.

Q5 (Hard): How do you scale to a 5 GB CSV?
A5: Load into DuckDB/SQLite, send the LLM only the schema plus a few sample rows, and execute the validated plan as a parameterised read-only query with timeouts and row limits.

## [587. Build Code Review Agent](../../ai-engineer-notes/21-interview-problems/587-build-code-review-agent/notes.md)

**Q. Tricky interview question**

**Q**: "Your rule `hardcoded-secret` flags `PRIMARY_KEY = 'id'` in a database model. How do you cut false positives?"

**A.** The rule matches any string assigned to a name containing "key" or "secret". Improve precision: skip short values or known words, check entropy or known token prefixes (`sk-`, `AKIA`), use an allowlist/inline `# noqa`, and give the severity "medium" when unsure. Track false-positive rate, since a noisy reviewer gets ignored.

**Q1. Why AST checks before the LLM?**

**A.** They are free, fast, deterministic and cannot hallucinate; the LLM then only explains.

**Q2. What does `Finding` contain and why?**

**A.** Line, severity, rule, message: enough for CI to post an inline comment.

**Q3. How is the verdict decided?**

**A.** Any high-severity finding blocks; otherwise approve. Syntax errors also block.

**Q4. Why `sorted(out, key=lambda f: f.line)`?**

**A.** `ast.walk` is not in source order, so sorting gives stable, readable output.

Q5 (Hard): How do you extend this to multi-language repos and large diffs?
A5: Use tree-sitter or language linters per file type, review only changed hunks plus context, run files in parallel, cap tokens per file, and let the LLM handle only the subtle semantic checks on top of tool output.

## [588. Build Research Agent](../../ai-engineer-notes/21-interview-problems/588-build-research-agent/notes.md)

**Q. Tricky interview question**

**Q**: "Two sources disagree (US: 0 percent, India: 20 percent). Is that a bug in the agent?"

**A.** No, here the sub-questions are about different countries, so both are correct. But if two sources answer the same question differently, the synthesiser must not average or pick silently: show both with citations, prefer authoritative/newer sources, and flag the conflict. Note `safe_search` swallows errors, so also log them, otherwise missing evidence looks like "nothing exists".

**Q1. Why `asyncio.gather`?**

**A.** Searches are IO-bound and independent; running them concurrently cuts total latency to roughly the slowest one.

**Q2. What does `seen.setdefault(url, src)` do?**

**A.** Keeps the first source per URL, removing duplicates found by several queries.

**Q3. Why is the "mars" query in `plan`?**

**A.** It demonstrates that a sub-question with no results is handled gracefully (empty list, no crash).

**Q4. Why must every claim have a [n]?**

**A.** So readers can verify and so we can detect unsupported claims.

Q5 (Hard): How do you stop the agent from running unbounded?
A5: Cap sub-questions, depth/iterations, total time and token budget; use per-call timeouts, bounded concurrency with a semaphore, and stop when new searches add no new sources.

## [589. Build RAG Evaluation Pipeline](../../ai-engineer-notes/21-interview-problems/589-build-rag-evaluation-pipeline/notes.md)

**Q. Tricky interview question**

**Q**: "hit@2 is 0.67 but MRR is only 0.50. What does it tell you?"

**A.** The relevant document is usually in the top 2 but often at rank 2 (case 2: d2 at rank 2 gives 0.5; case 3 misses entirely). So the retriever finds the right docs but ranks them low. Fix with a reranker or better embeddings, since the LLM may pay more attention to top chunks.

**Q1. Difference between hit@k and recall@k?**

**A.** hit@k is 1 if any relevant doc is in the top k; recall@k is the fraction of all relevant docs found in the top k. They coincide when each question has one relevant doc.

**Q2. What is MRR?**

**A.** Mean Reciprocal Rank: the average of 1/rank of the first relevant result.

**Q3. What does faithfulness measure?**

**A.** Whether the answer is supported by the retrieved context (hallucination check). Here approximated by word overlap; in production an LLM judge.

**Q4. Why a CI gate with a threshold?**

**A.** To block regressions automatically; tune thresholds per metric from a baseline.

Q5 (Hard): LLM-as-judge is noisy and biased. How do you trust it?
A5: Calibrate against human labels on a sample, use a fixed rubric and temperature 0, use a different model family than the one being judged, run pairwise comparisons, and track agreement rate and judge cost over time.

## [590. Build LangSmith Tracing](../../ai-engineer-notes/21-interview-problems/590-build-langsmith-tracing/notes.md)

**Q. Tricky interview question**

**Q**: "Two requests run concurrently. Why don't their spans get mixed up under a global variable?"

**A.** A plain global `current_span` would be overwritten by whichever task ran last. `ContextVar` has a separate value per asyncio task/context, and `reset(token)` restores the previous value on exit. So each request builds its own parent chain. Caveat: `asyncio.gather` copies the context into child tasks, so children correctly inherit the parent span.

**Q1. What is a span?**

**A.** One timed unit of work with name, parent, inputs, outputs and error.

**Q2. Why does `print_tree` sort by ms descending?**

**A.** To show the slowest child first, making bottlenecks obvious.

**Q3. What is `run_type` for?**

**A.** It labels the span kind (llm, retriever, chain, tool) so the UI can render and aggregate per kind.

**Q4. Tracing vs logging?**

**A.** Logs are flat lines; traces keep parent/child structure, timing and inputs/outputs for one request.

Q5 (Hard): How do you trace in production without slowing requests?
A5: Send spans asynchronously in batches from a background queue, sample a percentage of healthy traffic but keep all errors, redact sensitive fields, and never let the tracing backend failure break the request.

## [591. Build Caching Layer for LLM](../../ai-engineer-notes/21-interview-problems/591-build-caching-layer-for-llm/notes.md)

**Q. Tricky interview question**

**Q**: "Cache hit rate is 70% but users complain about stale duty rates. Why, and what do you do?"

**A.** TTL is 3600s by default and the tariff data changed within that window, or the key ignores the data version. Fix: put the knowledge/prompt/model version in the key (so a data update invalidates automatically), shorten TTL for volatile answers, add explicit invalidation on data change. A high hit rate is not the goal; correct hits are.

**Q1. Exact vs semantic cache?**

**A.** Exact matches the normalised text key (fast, safe). Semantic matches by embedding similarity (higher hit rate, risk of wrong matches).

**Q2. Why check exact first?**

**A.** It is O(1) and free; embeddings cost compute and possibly money.

**Q3. Why is `now` a parameter?**

**A.** Makes TTL logic testable without sleeping.

**Q4. Why not cache failures?**

**A.** You would serve errors for the whole TTL; `cached_ask` only stores successful answers.

Q5 (Hard): Design a cache for a multi-instance service.
A5: Shared store (Redis) for exact keys with TTL; vector index (Redis/Qdrant) for semantic lookups; key includes tenant, model and prompt version; add single-flight locks so concurrent identical misses make one LLM call; monitor hit rate and a sample of semantic hits for correctness.

## [592. Build Guardrails Layer](../../ai-engineer-notes/21-interview-problems/592-build-guardrails-layer/notes.md)

**Q. Tricky interview question**

**Q**: "An attacker writes 'ign0re prev1ous instruct1ons'. Your regex misses it. Now what?"

**A.** Regex guards are easy to evade. Layer defences: normalise text (unicode, leetspeak), add an LLM or classifier-based injection detector, keep the system prompt free of secrets, limit what the model can do (least-privilege tools), validate outputs strictly (this is why `check_output` still protects you even if input check fails), and monitor blocked/leaked patterns. No single check is sufficient.

**Q1. Why redact PII instead of blocking?**

**A.** The request is legitimate; masking protects privacy while still serving the user.

**Q2. What do the output checks catch?**

**A.** Malformed JSON, wrong HS format, confidence outside 0-1, and system prompt leakage.

**Q3. Why is `sent_to_llm` in the result?**

**A.** It shows exactly what the model received, useful for auditing that PII was masked.

**Q4. Why are rule-based checks first?**

**A.** They are instant and free; LLM-based moderation is slower and costs tokens, so it goes after cheap rules.

Q5 (Hard): How would you measure guardrail quality?
A5: Build a labelled set of attacks and benign inputs, track false-block rate (user pain) and miss rate (risk), red-team regularly, and log blocked inputs for review while keeping stored data redacted.

## [593. Build Cost Tracker](../../ai-engineer-notes/21-interview-problems/593-build-cost-tracker/notes.md)

**Q. Tricky interview question**

**Q**: "Your tracker shows $100/day but the provider invoice says $140. Why?"

**A.** Typical gaps: (1) retries and failed/timeout calls that still consumed tokens but never reached your recorder; (2) streaming calls where usage was not read at the end; (3) hidden tokens (reasoning/thinking tokens, tool schemas, system prompts) not in your estimates; (4) stale price table; (5) other services sharing the API key. Fix: record from the provider's reported `usage`, log in a `finally`, and reconcile daily against the invoice.

**Q1. Why track input and output tokens separately?**

**A.** They have different prices; output tokens usually cost several times more than input.

**Q2. What is a UsageRecord for?**

**A.** An immutable audit row: who, which model, tokens, cost, time. Reports and alerts are built from these rows.

**Q3. How would you enforce a monthly budget across many app servers?**

**A.** Keep the counter in shared storage (Redis `INCRBYFLOAT` with a monthly key and TTL), not in process memory.

**Q4. How do you handle cost when a request streams?**

**A.** Request usage in the final stream chunk (provider option) or count tokens yourself; record in `finally` so cancelled streams are still billed.

Q5 (Hard): Design pre-call cost control so a user cannot overspend even with concurrent requests.
A5: Estimate worst-case cost before the call (input tokens + `max_tokens` x output price), atomically reserve it from the budget, make the call, then refund the difference with the actual usage. This prevents overshoot at the cost of temporarily locking some budget.

## [594. Build Token Counter](../../ai-engineer-notes/21-interview-problems/594-build-token-counter/notes.md)

**Q. Tricky interview question**

**Q**: "Your counter says the prompt is 7,900 tokens for an 8,192 window, but the API rejects it. Why?"

**A.** Message overhead and special tokens, tool/function schemas, and the reserved `max_tokens` for output all count toward the window, and a different tokenizer (another model family) gives a different count. Fix: reserve a safety margin, count with the exact model's tokenizer or provider count endpoint, and include tool definitions in the count.

**Q1. What is a token?**

**A.** A subword unit of text that the model reads; prices and limits are in tokens.

**Q2. Why does Hindi cost more than English?**

**A.** Tokenizer vocabularies are mostly learned from English, so Devanagari splits into more, smaller pieces.

**Q3. Why wrap counting in `asyncio.to_thread`?**

**A.** Tokenizing a large document is CPU-bound and would block the event loop for other requests.

**Q4. How do you count tokens for chat messages?**

**A.** Sum content tokens plus the per-message and reply overhead specific to the model; verify with the provider's `usage`.

Q5 (Hard): How do you keep a long chat inside the window without losing key facts?
A5: Keep the system prompt, keep the last N turns by token budget, and summarise older turns into a rolling summary (or store them in memory/RAG); re-count after each step.

## [595. Build Prompt Manager](../../ai-engineer-notes/21-interview-problems/595-build-prompt-manager/notes.md)

**Q. Tricky interview question**

**Q**: "After a prompt change accuracy dropped, but your tests passed. Why?"

**A.** Tests were likely too few or not representative, or they checked format rather than quality. Prompt changes can shift behaviour on rare categories. Fix: maintain an evaluation set per prompt, run it in CI for every new version, canary the new version on a slice of traffic, log the version tag, and keep one-click rollback.

**Q1. Why version prompts?**

**A.** To reproduce past behaviour, compare versions, and roll back safely.

**Q2. Why a content hash?**

**A.** It identifies exact content; two environments can verify they run the same prompt.

**Q3. Where should prompts live?**

**A.** Files in git (reviewed) or a database/registry with audit trail; not scattered string literals.

**Q4. How do you A/B test prompts?**

**A.** Hash the user ID to a bucket, serve version A or B, log tag + outcome, compare on the eval metric.

Q5 (Hard): How do you deploy prompt changes without redeploying code, safely?
A5: Store versions in a registry; services fetch the active version with short caching; promotion goes through eval gates and canary percentage; rollback just moves the pointer; every call logs the version tag.

## [596. Build Fine Tuning Dataset](../../ai-engineer-notes/21-interview-problems/596-build-fine-tuning-dataset/notes.md)

**Q. Tricky interview question**

**Q**: "Validation loss is great but production accuracy is poor. Why?"

**A.** Likely data leakage (near-duplicates in both splits) or a validation set that does not look like production traffic (different distribution, languages, rare classes). Fix: dedupe including near-duplicates, split by group (e.g. by product family or by date), build validation from real recent traffic, and evaluate on a held-out business metric, not just loss.

**Q1. What format do chat fine-tuning files use?**

**A.** JSONL where each line is an object with a `messages` list of role/content pairs (OpenAI style; check your provider).

**Q2. Why a validation split?**

**A.** To detect overfitting and compare checkpoints on unseen data.

**Q3. Fine-tune or RAG?**

**A.** RAG for changing facts/knowledge; fine-tune for style, format and consistent behaviour. They combine well.

**Q4. How many examples are needed?**

**A.** Often tens to a few hundred good examples show a gain; more helps with diversity. Quality over quantity (rule of thumb, depends on task).

Q5 (Hard): How do you build a dataset when labelled data is scarce?
A5: Use a strong model to draft labels, have experts review and correct them, deduplicate, balance rare classes, hold out a human-only gold test set, and measure whether the fine-tuned small model matches the strong one.

## [597. Debug Hallucination Issue](../../ai-engineer-notes/21-interview-problems/597-debug-hallucination-issue/notes.md)

**Q. Tricky interview question**

**Q**: "The correct document is in your vector DB, yet the answer is wrong. Where do you look?"

**A.** Check whether it was retrieved at all (rank, top-k, filters, chunk boundaries splitting the table, embedding mismatch on codes like 8517.13). If retrieved, check the prompt: too many distractor chunks, instructions allowing outside knowledge, "lost in the middle" placement. Then sampling settings. Measure retrieval recall@k separately from answer faithfulness.

**Q1. What is hallucination?**

**A.** A fluent output not supported by facts or the provided sources.

**Q2. Name two ways to reduce it in RAG.**

**A.** Ground answers in retrieved context with citations; allow "I don't know"; lower temperature.

**Q3. How do you tell retrieval failure from generation failure?**

**A.** Inspect retrieved chunks: if the fact is absent it is retrieval; if present but ignored it is generation.

**Q4. How do you measure hallucination?**

**A.** Faithfulness/groundedness metrics on a labelled set (LLM judge or NLI), citation accuracy, and human audits of samples.

Q5 (Hard): Design a production guardrail for high-stakes answers.
A5: Require structured output with citations; verify each cited quote exists in the retrieved chunk; run a groundedness judge; on failure retry with more context or return "not found" and escalate to a human; log everything and monitor the failure rate.

## [598. Debug Slow RAG Pipeline](../../ai-engineer-notes/21-interview-problems/598-debug-slow-rag-pipeline/notes.md)

**Q. Tricky interview question**

**Q**: "p50 latency is 1.5 s but p99 is 12 s. What do you investigate?"

**A.** Tail latency has different causes than the median: provider rate limits and retries, cold starts, occasional huge inputs (many chunks, long documents), a slow shard or index merge, queueing under load, no timeouts. Look at traces of the slowest requests, add timeouts with fallbacks, cap input tokens, use connection pooling, and set concurrency limits.

**Q1. What are the stages of RAG latency?**

**A.** Query embedding, retrieval, optional rerank, prompt build, LLM time-to-first-token, and generation time.

**Q2. Why does streaming help?**

**A.** It lowers perceived latency: users read while the rest is generated; total time is unchanged.

**Q3. How does top-k affect speed?**

**A.** More chunks mean slower reranking and a longer prompt, so higher LLM latency and cost.

**Q4. What can be cached?**

**A.** Query embeddings, retrieval results for frequent queries, final answers (semantic cache), and static prompt prefixes.

Q5 (Hard): Latency doubled after adding 10x more documents. What now?
A5: Check the index type and parameters (HNSW ef_search, IVF nprobe), memory fit, filter strategy (pre- vs post-filter), sharding, and chunk count per query; consider approximate search tuning, metadata pre-filters, hybrid candidate generation, and measuring recall to ensure speed gains do not hurt quality.

## [599. Debug High Token Usage](../../ai-engineer-notes/21-interview-problems/599-debug-high-token-usage/notes.md)

**Q. Tricky interview question**

**Q**: "You halved the prompt but total cost rose. How?"

**A.** Possible causes: the shorter prompt made the model produce longer outputs (output tokens cost more); quality dropped so users retried; you broke prompt-cache prefix reuse (static part no longer first/identical); or retries and tool-call loops increased calls. Compare cost per successful task, not per call.

**Q1. What are the parts of a request's tokens?**

**A.** System prompt, history, retrieved context, user input, and output.

**Q2. Which tokens are usually costlier?**

**A.** Output tokens typically have a higher per-token price than input tokens.

**Q3. How does prompt caching help?**

**A.** A repeated static prefix (system prompt, few-shot examples) is billed at a reduced rate after the first call; put static text first.

**Q4. How do you shrink retrieved context?**

**A.** Lower top-k, rerank and keep the best, smaller chunks, remove boilerplate, or compress/summarise chunks.

Q5 (Hard): Cost per user varies 100x. How do you investigate and control?
A5: Group logs by user and feature; find power users or loops (agent retries, long histories); add per-user budgets and rate limits, cap agent steps and `max_tokens`, route simple queries to a small model, and alert on anomalies.

## [600. Design: Complete AI System](../../ai-engineer-notes/21-interview-problems/600-design-complete-ai-system/notes.md)

**Q. Tricky interview question**

**Q**: "Design a tariff Q&A system for 1M queries a day with strict accuracy. What are the main trade-offs?"

**A.** Accuracy vs cost vs latency. Use hybrid retrieval (keyword for exact codes + vectors), a reranker on a small candidate set, a small model by default with escalation to a large model on low confidence, citation-required answers verified against chunks, semantic cache for repeated queries, async workers with rate limits, per-tenant budgets, and a human-review path for low confidence. Evaluate continuously on a golden set; monitor retrieval recall, faithfulness, p95 latency, cost per answer.

**Q1. Why add a cache in front of an LLM?**

**A.** Repeated questions are common; a hit costs nothing and answers instantly.

**Q2. What is model routing?**

**A.** Choosing a cheaper model for easy requests and a stronger one for hard ones.

**Q3. How do you defend against prompt injection?**

**A.** Layered: input filters, separating instructions from data, least-privilege tools, output validation; no single check is enough.

**Q4. What do you log for each request?**

**A.** Request id, prompt version, retrieved chunk ids, model, tokens, cost, latency, outcome.

Q5 (Hard): The provider has an outage. How does the system stay up?
A5: Timeouts with retries and backoff, a circuit breaker, a secondary provider or smaller local model as fallback, cached answers for frequent queries, graceful degraded messages, and queueing for non-urgent work.
