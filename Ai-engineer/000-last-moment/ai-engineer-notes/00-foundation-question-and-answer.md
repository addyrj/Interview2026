# Foundation Q&A

## Important scenario Q&A

**Q. One AI request is fast but a batch of PDFs stalls the API. How do you isolate the bottleneck?**

**A.** Separate model waits from parser CPU and measure event-loop lag. Offload blocking work to bounded workers, then compare queue age and p95.

## [001. Python async/await — Complete Guide](../../ai-engineer-notes/00-foundation/001-python-async-await-complete-guide.md)

**Q. Tricky interview question**

**Q**: "You changed 50 sequential LLM calls to `asyncio.gather`. Latency is still 50x one call. Why?"

**A.** The calls are probably using a blocking client (sync `OpenAI()` or `requests`) inside `async def`, so each call blocks the loop and nothing overlaps. Fix: use `AsyncOpenAI` and `await`, or wrap the sync call in `asyncio.to_thread`. Also check if a lock or semaphore of size 1 is serialising the calls. Async only helps when the awaited work is truly non-blocking.

**Q1. What is the difference between a coroutine and a task? (Easy)**

**A.** A coroutine is the object returned by calling an `async def` function; it does nothing until awaited. A Task wraps a coroutine and schedules it on the event loop right away (`asyncio.create_task`), so it runs concurrently.

**Q2. When is async useful and when is it not? (Easy)**

**A.** Useful for I/O-bound work (network, DB, files via async libs). Not useful for CPU-bound work (embedding math, PDF parsing) because one thread still does the computing. For CPU work use processes (`ProcessPoolExecutor`) or a worker queue.

**Q3. What does `asyncio.gather` do on an exception? (Medium)**

**A.** By default the first exception propagates to the caller, while other tasks keep running (they are not cancelled). With `return_exceptions=True`, exceptions come back as values in the result list, so you can handle each one. For batch jobs, prefer handling errors inside each task as in our Advanced example.

**Q4. How do you limit concurrency to respect OpenAI rate limits? (Medium)**

**A.** Use `asyncio.Semaphore(n)` around each call, or `max_concurrency` in LangChain config. Add retry with exponential backoff on 429 errors. Rate limits are in requests-per-minute and tokens-per-minute, so also budget tokens.

**Q5. How would you run a CPU-heavy PDF parse inside an async FastAPI app? (Hard)**

**A.** `asyncio.to_thread` moves it to a thread, which frees the loop but the GIL still limits pure-Python CPU work. Libraries that release the GIL (C extensions) benefit. For real CPU work use `loop.run_in_executor` with a `ProcessPoolExecutor`, or push the job to Celery/ARQ and return a job id. Choose by job length: under 1 second thread, longer use a queue.

## [002. Python Decorators for AI Apps](../../ai-engineer-notes/00-foundation/002-python-decorators-for-ai-apps.md)

**Q. Tricky interview question**

**Q**: "Your `@cache` decorator on an LLM function returns the same answer for different users, and one user saw another user's data. What happened?"

**A.** The cache key ignored something that changes the answer, such as user id, tenant, system prompt or model name (or the user context was passed through a global, not an argument). Cache keys must include every input that affects the output. Also never cache personal data in a shared in-process dict. Fix: include `tenant_id`, `model`, `prompt_version` in the key, hash it, scope the cache per tenant, and set a TTL.

**Q1. What does `@decorator` mean in Python? (Easy)**

**A.** It is shorthand for `func = decorator(func)`. The decorator runs once at definition time and the returned wrapper replaces the original function.

**Q2. Why use `functools.wraps`? (Easy)**

**A.** It copies `__name__`, `__doc__`, and `__wrapped__` from the original to the wrapper. Without it, debugging, logging, and tools that read signatures (FastAPI, LangChain `@tool`) see the wrapper instead.

**Q3. How do you write a decorator that takes arguments? (Medium)**

**A.** Add an outer function (a factory) that takes the arguments and returns the real decorator, which returns the wrapper. `@retry(times=3)` calls `retry(3)` first, then applies the result to the function.

**Q4. How do you decorate both sync and async functions with one decorator? (Medium)**

**A.** Check `inspect.iscoroutinefunction(func)` and return an async wrapper for async functions and a sync wrapper for sync ones. A sync wrapper on an async function breaks `await` and error handling.

**Q5. Design a decorator that enforces a per-user token budget on LLM calls. (Hard)**

**A.** The decorator reads `user_id` from arguments, checks a counter in Redis (atomic `INCRBY` with a daily key and TTL), estimates input tokens before the call and rejects with a 429 if the budget is exceeded, then after the call adds the real `usage.total_tokens`. It must be async, use atomic Redis ops to avoid races under concurrency, and fail open or closed by policy if Redis is down.

## [003. Python Classes + OOP for LangChain](../../ai-engineer-notes/00-foundation/003-python-classes-oop-for-langchain.md)

**Q. Tricky interview question**

**Q**: "Two users of your chatbot sometimes see each other's messages. The code has `class Chat: messages = []`. Why?"

**A.** `messages = []` is a class attribute: one list shared by every instance (and the same object across requests in a long-running server). Appending from user A is visible to user B. This is also a privacy leak. Fix: initialise `self.messages = []` in `__init__`, or use `field(default_factory=list)` in a dataclass, and key sessions by `session_id` in a store such as Redis.

**Q1. What is the difference between a class and an object? (Easy)**

**A.** A class is the blueprint; an object (instance) is one thing built from it, with its own attribute values. `Classifier` is the class; `clf = Classifier()` is an object.

**Q2. What does `self` mean? (Easy)**

**A.** It is the instance the method is called on. `clf.classify(x)` is the same as `Classifier.classify(clf, x)`. It lets each object keep its own data.

**Q3. Dataclass vs Pydantic BaseModel? (Medium)**

**A.** A dataclass only generates boilerplate and does no validation at runtime (type hints are not enforced). Pydantic validates and coerces input, parses JSON and generates JSON Schema, which is why FastAPI and LangChain use it for request bodies and LLM structured output. Use dataclass for internal plain data, Pydantic at boundaries.

**Q4. Why prefer composition over inheritance for AI pipelines? (Medium)**

**A.** Inheritance chains get rigid (LLMRuleCachedClassifier...). Composition combines small parts at runtime: `FallbackClassifier(primary, secondary)`. It is easier to test with fakes and to add caching or guardrails as wrappers.

**Q5. How would you design swappable LLM providers in a codebase? (Hard)**

**A.** Define an abstract `LLMClient` with `async complete(messages, **opts) -> LLMResult` where `LLMResult` holds text and token usage. Implement `OpenAIClient`, `AnthropicClient`, `FakeClient`. Inject through FastAPI `Depends`. Normalise errors into your own exceptions (RateLimitError, ContextTooLong) so retry logic is provider-independent. In LangChain you get this free through `BaseChatModel`; with `init_chat_model` the provider is a config string.

## [004. Python Type Hints for AI Code](../../ai-engineer-notes/00-foundation/004-python-type-hints-for-ai-code.md)

**Q. Tricky interview question**

**Q**: "Your function is annotated `-> int` but returns a string and nothing fails. Production shows wrong totals. Why, and how do you stop it?"

**A.** Python ignores annotations at runtime; they are only metadata. Mypy/pyright in CI would catch it statically, but data coming from outside (LLM JSON, HTTP bodies) is never checked by them. Use Pydantic (or `TypeAdapter`) at boundaries to validate and coerce, run mypy in CI for internal code, and use `strict` mode in Pydantic if coercion ("12" to 12) is unwanted.

**Q1. What is `Optional[str]`? (Easy)**

**A.** It means `str | None`. The value may be a string or None. It does not mean the argument is optional; that is decided by having a default value.

**Q2. What does `-> None` mean? (Easy)**

**A.** The function returns nothing useful. A checker will complain if you try to use its result.

**Q3. What is the difference between `TypedDict` and a Pydantic `BaseModel`? (Medium)**

**A.** TypedDict is only a static hint for plain dicts: no runtime validation and no methods. BaseModel validates, converts and serialises. LangGraph state often uses TypedDict (fast, simple); API boundaries and LLM outputs use BaseModel.

**Q4. What is `Protocol` and why is it useful for LLM clients? (Medium)**

**A.** A Protocol defines an interface by shape (structural typing). Any class with `async complete(prompt) -> str` is accepted, without inheriting. It makes it easy to pass fakes in tests and swap providers without a shared base class.

**Q5. How do type hints help a model call tools correctly? (Hard)**

**A.** LangChain `@tool` and OpenAI function calling build a JSON schema from parameter annotations and the docstring. `Literal["IN","US"]` becomes an `enum`, `int` becomes `integer`, `Optional` becomes nullable. The model sees this schema in its prompt (these tokens are billed on every call), so precise types reduce wrong arguments, and concise descriptions keep the schema token cost low. The tool runner validates arguments with Pydantic before executing.

## [005. Python Error Handling in AI Apps](../../ai-engineer-notes/00-foundation/005-python-error-handling-in-ai-apps.md)

**Q. Tricky interview question**

**Q**: "After a provider outage, your retries made things worse and your bill spiked. What went wrong?"

**A.** Many clients retried at the same moment with fixed delays (thundering herd), hammering the provider, and some retries re-sent full large prompts that the provider had already started billing. Fixes: exponential backoff with jitter; a retry budget (max attempts plus a global cap); a circuit breaker that stops calls for 30 seconds after N failures; honour the `Retry-After` header; idempotent request design; and fallback to cache or a cheaper model so users are not blocked.

**Q1. What is the difference between `except Exception` and a bare `except`? (Easy)**

**A.** Bare `except:` also catches `KeyboardInterrupt` and `SystemExit`, which you almost never want. `except Exception` is better but still broad. Prefer specific exceptions.

**Q2. What do `else` and `finally` do in try blocks? (Easy)**

**A.** `else` runs only if no exception happened; `finally` always runs, for cleanup such as closing connections or releasing a semaphore.

**Q3. Which LLM errors should be retried? (Medium)**

**A.** Retry rate limits (429), server errors (500/502/503), timeouts and connection resets. Do not retry 400 (bad request), 401/403 (auth), or context-length errors; they fail the same way every time. Invalid JSON can be retried once with feedback.

**Q4. What is a circuit breaker? (Medium)**

**A.** A guard that counts consecutive failures; after a threshold it "opens" and fails fast (or uses the fallback) for a cooldown period, then lets one trial request through ("half-open"). It protects the provider and keeps your latency low during outages.

**Q5. Design error handling for a streaming LLM response in FastAPI. (Hard)**

**A.** Once streaming starts, the HTTP status 200 is already sent, so you cannot change it. Catch exceptions inside the generator and send an `error` event in the stream (for SSE: `event: error`), then close it. Before streaming, do cheap validations (token count, auth) to return real 4xx codes. Use `try/finally` to close the upstream request if the client disconnects (check `request.is_disconnected()`), so you stop paying for tokens nobody reads.

## [006. Python List Comprehensions + Generators for Data Processing](../../ai-engineer-notes/00-foundation/006-python-list-comprehensions-generators-for-data-processing.md)

**Q. Tricky interview question**

**Q**: "`results = (call_llm(x) for x in items)` and you expected 1000 LLM calls to be fired, but nothing happened and no tokens were billed. Why? And how would you then run them concurrently?"

**A.** A generator expression is lazy; nothing executes until something iterates it. Also, if `call_llm` is `async`, the generator only creates coroutine objects that still need `await`. To run them: `await asyncio.gather(*(call_llm(x) for x in items))` (with a semaphore to limit concurrency). Note that `gather(*gen)` creates all 1000 coroutines immediately, so for very large inputs process in batches to keep memory and rate limits under control.

**Q1. Difference between `[x for x in a]` and `(x for x in a)`? (Easy)**

**A.** The first builds a full list in memory immediately; the second is a lazy generator that produces one item per request and uses constant memory.

**Q2. What does `yield` do? (Easy)**

**A.** It returns a value to the caller and pauses the function, keeping its local state. The next `next()` call resumes right after the `yield`.

**Q3. When is a list comprehension better than a generator? (Medium)**

**A.** When you need the result more than once, need `len()`, indexing, or sorting, or the data is small. Lists are also slightly faster for small data because of lower overhead.

**Q4. How do you batch a large iterable for embedding calls? (Medium)**

**A.** Write a `batched` generator (or `itertools.batched` in Python 3.12+) that collects `size` items and yields lists. Pick batch size based on API limits (e.g. up to 2048 inputs per OpenAI embeddings request, and a total token cap per request). Process batches with bounded concurrency.

**Q5. How would you stream LLM tokens through FastAPI and what pitfall exists? (Hard)**

**A.** Use an async generator that does `async for chunk in client.chat.completions.create(..., stream=True)` and yields `data: ...\n\n` lines in a `StreamingResponse` (media type `text/event-stream`). Pitfalls: errors after the first byte cannot change the 200 status, so send an error event; reverse proxies (nginx) may buffer unless you disable buffering; and on client disconnect you must stop the upstream stream to avoid paying for unread tokens. Usage stats are only included at the end when you request `stream_options={"include_usage": True}`.

## [007. FastAPI Route Creation](../../ai-engineer-notes/00-foundation/007-fastapi-route-creation.md)

**Q. Tricky interview question**

**Q**: "You have `@app.get('/codes/{hs_code}')` and `@app.get('/codes/search')`. Calling `/codes/search` returns validation errors. Why?"

**A.** Routes are matched in registration order. `/codes/{hs_code}` is declared first and matches the string "search" as a path parameter, so the second route is never reached. Declare the fixed path `/codes/search` before the dynamic one (or use a different prefix). Also note that path params are strings in the URL and are converted using hints; if `hs_code: int` was used, "search" would produce a 422.

**Q1. What is the difference between path, query and body parameters? (Easy)**

**A.** Path parameters are part of the URL (`/codes/8517`), query parameters come after `?` (`?top_k=3`), and the body is JSON sent with POST/PUT. FastAPI decides by position and type: names in the path template are path params, Pydantic models are the body, simple types are query params.

**Q2. How do you see API docs? (Easy)**

**A.** Open `/docs` for Swagger UI or `/redoc` for ReDoc. The raw schema is at `/openapi.json`.

**Q3. `def` vs `async def` routes? (Medium)**

**A.** `async def` runs on the event loop: use it when you `await` non-blocking I/O. Plain `def` runs in a threadpool, which is safe for blocking libraries. Putting blocking code in `async def` blocks the loop and slows all requests.

**Q4. How do you version and organise routes? (Medium)**

**A.** Use `APIRouter(prefix="/v1", tags=[...])` per feature (classification, admin, health) and `app.include_router(...)`. Versioned prefixes let you change contracts without breaking clients.

**Q5. How would you make a classification endpoint idempotent and safe for client retries? (Hard)**

**A.** Accept an `Idempotency-Key` header, hash it with the user id, store the response in Redis with a TTL (SET NX to claim the key), and return the stored response for repeats. This stops duplicate LLM spend when mobile clients or gateways retry on timeouts. Handle the "in progress" state with a 409 or by awaiting the first result.

## [008. FastAPI Pydantic Models](../../ai-engineer-notes/00-foundation/008-fastapi-pydantic-models.md)

**Q. Tricky interview question**

**Q**: "Your endpoint accepts `amount: float`. A client sends `"amount": "1e9999"` and the server logs show `inf`, then totals go wrong. How do you prevent this?"

**A.** Lax mode accepts strings that parse as floats, including very large values or special values like `inf`/`nan`. Use constraints: `Field(gt=0, le=1_000_000, allow_inf_nan=False)`, or `Decimal` for money, and `strict=True` if you want to reject strings entirely. Add `max_length` for text fields too. Models are your first line of defence, so set bounds on every numeric and string field.

**Q1. What does Pydantic do that a dataclass does not? (Easy)**

**A.** Pydantic validates and coerces data at runtime, parses JSON, serialises, and generates JSON Schema. A dataclass only generates `__init__` and does not check types.

**Q2. How does FastAPI respond to invalid data? (Easy)**

**A.** It returns HTTP 422 with a JSON body listing each error (`loc`, `msg`, `type`). No handler code runs, so no LLM tokens are spent.

**Q3. Difference between `field_validator` and `model_validator`? (Medium)**

**A.** `field_validator` checks or transforms one field. `model_validator` (mode "before" or "after") sees the whole model, so it can check relationships between fields (for example start < end).

**Q4. Why create separate request, response and DB models? (Medium)**

**A.** They have different jobs. Request models validate input, response models control what is exposed, DB models mirror storage with internal fields. One shared model leaks private fields and makes API changes break the database layer.

**Q5. How do you handle LLM output that sometimes violates the schema? (Hard)**

**A.** Use provider structured output / JSON schema mode to reduce errors, then always validate with `model_validate_json`. On failure, retry once with the validation error message added to the prompt ("fix these errors"), cap retries, and fall back to a default or human review. Log failure rates by prompt version. Use `extra="forbid"` to detect hallucinated fields, and keep schemas small because the schema itself is sent as input tokens.

## [009. FastAPI Dependency Injection](../../ai-engineer-notes/00-foundation/009-fastapi-dependency-injection.md)

**Q. Tricky interview question**

**Q**: "A dependency `get_user` is used by the route and by `BudgetGuard`. Does it run twice per request? And what if you want it to run every time?"

**A.** By default FastAPI caches dependency results within one request (`use_cache=True`), so `get_user` runs once and both get the same value. If you need a fresh call each time (for example, a function that returns a random id or timestamp), use `Depends(get_user, use_cache=False)`. Caching is per request, not across requests, so a shared client must live in `app.state` or a module-level singleton instead.

**Q1. What is `Depends` used for? (Easy)**

**A.** It tells FastAPI to call a function and pass its result to the route. It is used for auth, DB sessions, config, shared clients, and common parameters.

**Q2. How do you replace a dependency in tests? (Easy)**

**A.** `app.dependency_overrides[real_dep] = fake_dep`, then clear it after the test. This lets you test routes without calling the real LLM or database.

**Q3. What does a dependency with `yield` do? (Medium)**

**A.** Code before `yield` runs before the route (setup) and the yielded value is injected. Code after `yield` runs after the response is sent (teardown), even if the route raised, when written in `try/finally`. Used for DB sessions and locks.

**Q4. Where should an expensive LLM client be created? (Medium)**

**A.** Once at startup using `lifespan` (or a module-level singleton), stored on `app.state` or returned by a dependency. Reusing it keeps HTTP connection pools warm and avoids per-request setup latency.

**Q5. How would you implement per-tenant rate limiting by tokens using DI? (Hard)**

**A.** A dependency reads the tenant from the auth token, estimates input tokens (tiktoken), and does an atomic Redis operation (Lua script or `INCRBY` plus `EXPIRE`) on a per-day key. If over budget, raise 429 before any LLM call. After the call, a second step (a background task or the `finally` of a yield-dependency) adds the actual `usage.total_tokens`. Fail policy for a Redis outage must be chosen: fail-open protects availability, fail-closed protects budget.

## [010. FastAPI Background Tasks](../../ai-engineer-notes/00-foundation/010-fastapi-background-tasks.md)

**Q. Tricky interview question**

**Q**: "Your background task writes usage to the DB, but sometimes the user's next request shows old usage. Why?"

**A.** The task runs after the response is sent, so a fast follow-up request can arrive before the write finishes (eventual consistency). If the budget check depends on up-to-date usage, do the atomic increment in the request path (Redis `INCRBY`, which is fast) and only do the slow durable DB write in the background. Also a request from a different worker process will not see in-memory state, so use shared storage.

**Q1. When does a background task run? (Easy)**

**A.** After the response has been sent to the client, in the same process.

**Q2. Can a background task change the response? (Easy)**

**A.** No. The response is already sent. Errors in the task do not reach the user.

**Q3. BackgroundTasks vs Celery? (Medium)**

**A.** BackgroundTasks is simple and in-process: no broker, no retries, lost on crash, not visible in monitoring. Celery/ARQ use a broker (Redis/RabbitMQ), run in separate workers, support retries, scheduling and scaling. Use BackgroundTasks for light side-effects (logs, metrics), a queue for long or must-not-lose jobs.

**Q4. Sync vs async functions as tasks? (Medium)**

**A.** An `async def` task runs on the event loop, so it must not block. A plain `def` task is run in a threadpool, so blocking libraries are fine there. Pick according to what the function calls.

**Q5. How do you design a reliable "summarise this 500-page tariff PDF" feature? (Hard)**

**A.** Return 202 with a job id after saving the upload to object storage. Enqueue a durable job; the worker splits the document into chunks, summarises chunks in parallel with a semaphore (map step), then merges them (reduce step), saving progress so retries resume instead of restarting (token savings). Store status in Redis/DB; clients poll or use SSE/webhook. Make jobs idempotent, add timeouts and a dead-letter queue, and track tokens per job for cost control.

## [011. FastAPI Error Responses](../../ai-engineer-notes/00-foundation/011-fastapi-error-responses.md)

**Q. Tricky interview question**

**Q**: "Your streaming `/chat` endpoint raised an exception halfway through the answer, but the client saw HTTP 200 and a truncated reply. How should errors be handled?"

**A.** The status line and headers are sent with the first chunk, so a later exception cannot change them (and exception handlers do not apply cleanly). Handle it in the generator: catch exceptions and yield a final error event (`event: error` with a JSON payload) then end the stream, and tell the client protocol to treat that event as failure. Do pre-flight checks (auth, input size, budget) before starting the stream so most errors still produce proper 4xx codes.

**Q1. What status code does FastAPI return for invalid request bodies? (Easy)**

**A.** 422 Unprocessable Entity, with a JSON `detail` list showing the location, message and type of each error.

**Q2. How do you return a 404 from a route? (Easy)**

**A.** `raise HTTPException(status_code=404, detail="not found")`.

**Q3. When do you use 429 vs 503? (Medium)**

**A.** 429 means the caller is sending too many requests or exceeded quota (their fault, include `Retry-After`). 503 means your service or its dependency is temporarily unavailable (your side). Clients should back off in both cases.

**Q4. How do you give all errors the same JSON shape? (Medium)**

**A.** Define a custom exception hierarchy and register `exception_handler`s for it, for `RequestValidationError`, for `HTTPException` (Starlette's) and for `Exception`. Each returns the same envelope `{"error": {"code", "message", "request_id"}}`.

**Q5. Which errors from an LLM provider map to which HTTP codes in your API? (Hard)**

**A.** Provider 429 maps to your 503 or 429 depending on whether it is your global quota (503, retry later) or the user's budget (429). Provider 400 context-length error maps to 413 or 422 with an actionable message. Provider 401/403 (your key is wrong) is a server misconfiguration: return 500, alert the team, do not expose it. Provider timeout maps to 504. Provider 5xx maps to 502. Content-policy block maps to 422 or 400 with a policy code. Also set `Retry-After` and ensure retries do not double-charge by checking whether tokens were already billed.

## [012. FastAPI Async Routes](../../ai-engineer-notes/00-foundation/012-fastapi-async-routes.md)

**Q. Tricky interview question**

**Q**: "You switched all routes to `async def` for speed, but under load the API got slower and `/health` times out. What is likely wrong?"

**A.** Some `async def` routes call blocking code (sync SDK, `requests`, a CPU-heavy parser, `time.sleep`). That blocks the single event loop thread, so every other request, including `/health`, waits. Before, plain `def` routes ran in a threadpool and hid the problem. Find blockers (enable asyncio debug mode or loop-lag monitoring), switch to async libraries, wrap unavoidable blocking calls in `asyncio.to_thread`, move CPU work to processes or workers, and run several Uvicorn workers.

**Q1. When should a FastAPI route be `async def`? (Easy)**

**A.** When it awaits non-blocking I/O such as an async LLM client, async DB driver, or async HTTP client.

**Q2. What happens with a plain `def` route? (Easy)**

**A.** FastAPI runs it in a threadpool, so blocking code does not freeze the event loop, but you are limited by the number of threads.

**Q3. How do you run two independent awaits at once? (Medium)**

**A.** `await asyncio.gather(a(), b())`, or `asyncio.TaskGroup` in Python 3.11+, which cancels siblings if one fails. Use `return_exceptions=True` with gather if you want partial results.

**Q4. How do you handle a blocking library in an async route? (Medium)**

**A.** `await asyncio.to_thread(func, *args)` (uses the default thread pool). For CPU-bound work, use `ProcessPoolExecutor` or a task queue, because threads still share the GIL.

**Q5. How do you protect an async API from overload when an LLM provider slows down? (Hard)**

**A.** Use timeouts on every outbound call, a semaphore (bulkhead) to cap in-flight calls, a bounded queue or load shedding (return 503 when queue is full), a circuit breaker, and backpressure to clients with `Retry-After`. Without limits, slow responses pile up as pending coroutines, memory grows and latency explodes (all requests become slow, not just a few). Monitor loop lag and in-flight request count.

## [013. FastAPI Streaming Responses](../../ai-engineer-notes/00-foundation/013-fastapi-streaming-responses.md)

**Q. Tricky interview question**

**Q**: "Streaming works on localhost but in production the answer appears all at once after 10 seconds. Nothing is wrong in the code. Why?"

**A.** Something between the app and the browser is buffering: nginx (`proxy_buffering on`), a CDN, a load balancer, or gzip compression middleware that waits to compress. Fix: disable buffering for that route (`X-Accel-Buffering: no` or `proxy_buffering off`), turn off compression for `text/event-stream`, make sure HTTP/1.1 keep-alive or HTTP/2 is used, and send periodic heartbeat comments (`: ping\n\n`) so idle connections are not closed by timeouts.

**Q1. Why stream LLM responses? (Easy)**

**A.** It reduces perceived latency (first token in under a second), avoids timeouts on long answers and lets users cancel early.

**Q2. What is SSE? (Easy)**

**A.** Server-Sent Events: a one-way text stream over HTTP with media type `text/event-stream`, where each message is `data: ...` followed by a blank line. Browsers have `EventSource`, which only supports GET; for POST use `fetch` with a stream reader.

**Q3. SSE vs WebSocket? (Medium)**

**A.** SSE is one-directional (server to client), simple, works over normal HTTP and auto-reconnects. WebSocket is bidirectional and needs a different protocol and infrastructure. For chat answers SSE is usually enough; use WebSocket for interactive voice or collaborative features.

**Q4. How do you get token usage when streaming? (Medium)**

**A.** With OpenAI set `stream_options={"include_usage": True}`; the final chunk contains `usage`. Otherwise count output tokens yourself using tiktoken on the accumulated text. Anthropic's stream returns usage in `message_start` and `message_delta` events. LangChain exposes `usage_metadata` on the final chunk for supported providers.

**Q5. How do you handle errors, retries and cancellation in a streaming endpoint? (Hard)**

**A.** Validate everything (auth, size, budget) before the stream starts so errors can still be 4xx. After start, catch exceptions in the generator and emit an `error` event, then close. Do not auto-retry mid-stream (it would duplicate text); if you retry, only before the first token. Detect disconnects (`request.is_disconnected()` or `asyncio.CancelledError`) and close the provider stream in `finally` to stop billing. Support resume by event ids (`Last-Event-ID`) only if you persist partial output.

## [014. FastAPI + PostgreSQL (asyncpg)](../../ai-engineer-notes/00-foundation/014-fastapi-postgresql-asyncpg.md)

**Q. Tricky interview question**

**Q**: "Under load your API starts failing with 'too many clients already' from Postgres, though each request is short. Pool max_size is 20 and you run 8 workers on 3 servers. Why?"

**A.** Pools are per process. 20 connections x 8 workers x 3 servers = 480 connections, above Postgres's default `max_connections` of 100. Fix: size the pool so the total fits (for example max_size 3 per worker), put PgBouncer (transaction pooling) in front, scale Postgres, and avoid holding connections during LLM calls. Note that with PgBouncer in transaction mode you must disable asyncpg's prepared statement cache (`statement_cache_size=0`).

**Q1. Why asyncpg instead of psycopg2 in FastAPI? (Easy)**

**A.** psycopg2 is blocking, so it would stall the event loop in `async def` routes. asyncpg is async-native and fast (binary protocol). (psycopg 3 also supports async.)

**Q2. What are `fetch`, `fetchrow`, `fetchval`, `execute`? (Easy)**

**A.** `fetch` returns a list of Records, `fetchrow` returns one Record or None, `fetchval` returns a single value, `execute` runs a statement and returns a status string.

**Q3. Why use a connection pool? (Medium)**

**A.** Opening connections is expensive and Postgres limits them. A pool keeps a small set of open connections and lends them out, which reduces latency and protects the database. `acquire()` waits when all are busy, giving natural backpressure.

**Q4. How do transactions work in asyncpg? (Medium)**

**A.** `async with conn.transaction():` begins a transaction; leaving normally commits, an exception rolls back. Keep them short and never include LLM calls inside, because they hold locks and the connection.

**Q5. How would you store and search embeddings for the tariff catalog in Postgres? (Hard)**

**A.** Install pgvector, add `embedding vector(1536)` to `hs_codes`, build an HNSW index (`CREATE INDEX ... USING hnsw (embedding vector_cosine_ops)`), and query `ORDER BY embedding <=> $1 LIMIT 10` with the query vector. With asyncpg you must register a codec or pass the vector as text (`'[0.1,0.2]'::vector`) or use the `pgvector` Python package's `register_vector`. Combine with SQL filters (chapter, country) for hybrid retrieval. Trade-offs: simple stack and transactional consistency versus a dedicated vector DB at very large scale.

## [015. FastAPI + Redis Integration](../../ai-engineer-notes/00-foundation/015-fastapi-redis-integration.md)

**Q. Tricky interview question**

**Q**: "You added Redis caching with temperature 0.7 and the cache hit rate is 60 percent, but users complain that answers feel repetitive and sometimes outdated after a prompt change. What did you miss?"

**A.** With temperature above 0 an LLM gives varied answers; caching freezes one sample, which is fine for factual classification but not for creative text. Cache only deterministic or factual tasks. The staleness comes from a key that does not include the prompt/model version and a TTL that is too long. Add version fields to the key, use a sensible TTL, invalidate by bumping the version on deploy, and consider semantic caching (embedding similarity) only where slightly different questions should share an answer, with a strict similarity threshold to avoid wrong matches.

**Q1. Why is Redis fast? (Easy)**

**A.** It keeps data in memory, uses simple data structures, and is mostly single-threaded for commands, avoiding lock overhead. Typical latency is under a millisecond.

**Q2. What is a TTL? (Easy)**

**A.** Time to live: the number of seconds after which a key is deleted automatically (`SET key value EX 3600`). It stops caches growing forever and limits staleness.

**Q3. How do you implement per-user rate limiting in Redis? (Medium)**

**A.** Fixed window: `INCR rl:user:minute` and `EXPIRE 60` on first increment. Sliding window: a sorted set of timestamps (`ZADD`, `ZREMRANGEBYSCORE`, `ZCARD`) in a Lua script for atomicity. Token bucket via a Lua script is smoother. Return 429 with `Retry-After`.

**Q4. Exact cache vs semantic cache? (Medium)**

**A.** Exact cache keys on the hash of the normalised input: fast, safe, but only hits identical queries. Semantic cache embeds the query and looks for a near neighbour above a similarity threshold: higher hit rate but risk of wrong answers (for example "HS code for men's shoes" versus "women's shoes") and extra embedding cost. Use it for FAQs, with careful thresholds and evaluation.

**Q5. What happens when Redis goes down and how do you design for it? (Hard)**

**A.** Decide per feature. Cache: fail open (skip cache, call LLM) but protect the LLM with a local in-process limiter so a cache outage does not cause a cost spike. Rate limiter: fail open for availability, or fail closed for strict budgets. Use short timeouts, a circuit breaker, Redis replication/Sentinel or managed Redis with failover, and alert on hit rate drops. Avoid cache stampede after recovery with locks or request coalescing and jittered TTLs.

## [016. FastAPI Project Structure for AI](../../ai-engineer-notes/00-foundation/016-fastapi-project-structure-for-ai.md)

**Q. Tricky interview question**

**Q**: "Your team wants to A/B test two prompt versions on 10 percent of traffic without redeploying. Where does that live in your structure?"

**A.** In the LLM/prompt layer plus the service. Keep prompts in a versioned registry (`PROMPTS["classify_v3"]`, `"classify_v4"`), and have the service pick a version through a small router (hash of user id modulo 100 against a flag stored in config or a feature-flag service). Record `prompt_version` in every response and DB row, so you can compare accuracy, token usage and latency per version. Routes do not change. Because the choice is in the service via injected settings, tests can force a version.

**Q1. Why keep routes thin? (Easy)**

**A.** Routes handle HTTP concerns only (parse, status codes). Logic in services is reusable (workers, CLI, tests) and testable without HTTP.

**Q2. Where do you put prompts? (Easy)**

**A.** In a dedicated module or files, versioned, separate from route code. Prompts change often and need tracking, review and evaluation.

**Q3. What is an app factory and why use it? (Medium)**

**A.** A function `create_app(settings, llm=...)` returning a configured FastAPI app. Tests build apps with fakes and different settings, avoiding global state and import-time side effects.

**Q4. How do you manage configuration and secrets? (Medium)**

**A.** `pydantic-settings` reads environment variables (and `.env` locally). Secrets come from the platform secret manager in production. Never commit `.env`; commit `.env.example`. Validate settings at startup so the app fails fast when a key is missing.

**Q5. How would you structure a multi-agent LangGraph feature inside this layout? (Hard)**

**A.** Create `app/agents/<name>/` with `state.py` (TypedDict/Pydantic), `nodes.py` (async functions that call services and tools), `graph.py` (builds and compiles the graph with a Postgres or Redis checkpointer), and `tools.py`. Build the compiled graph in `lifespan`, expose it through a dependency, and call it from a thin route or a worker with a `thread_id`. Nodes depend on services via injection rather than importing FastAPI. Evaluate graphs with a test suite using fake LLMs for determinism, and trace with LangSmith or OpenTelemetry. Keep token budgets per run in state.

## [017. FastAPI Middleware](../../ai-engineer-notes/00-foundation/017-fastapi-middleware.md)

**Q. Tricky interview question**

**Q**: "You added auth middleware and the browser app now fails with CORS errors, though CORS is configured. Why?"

**A.** Browsers send a preflight `OPTIONS` request without your API key. If the auth middleware runs before `CORSMiddleware`, it returns 401 with no CORS headers, and the browser reports a CORS error. Also error responses from inner layers need CORS headers. Order matters: add `CORSMiddleware` so that it is outside (runs before) auth (remember the last added middleware is the outermost), or let auth skip `OPTIONS`. Confirm by checking the preflight response in the browser's network tab.

**Q1. What is middleware? (Easy)**

**A.** Code that wraps every request/response, running before and after the route, used for cross-cutting needs like logging, CORS, auth and metrics.

**Q2. Middleware vs dependency? (Easy)**

**A.** Middleware runs for every request (even for unknown routes) and sees raw requests/responses. Dependencies run per route, can use parsed params and the body, can be overridden in tests and appear in OpenAPI. Use middleware for global concerns, dependencies for route-specific ones.

**Q3. In what order do middlewares run? (Medium)**

**A.** Like layers of an onion: the last one added is the outermost, so it sees the request first and the response last. Plan order deliberately: request id/logging outermost, then CORS, then limits, then auth.

**Q4. Why can `@app.middleware("http")` be a problem for streaming? (Medium)**

**A.** It is built on `BaseHTTPMiddleware`, which wraps the response in extra streaming machinery; if you read `response.body_iterator` or buffer the body you destroy streaming, and background tasks or cancellation behave in subtle ways. Pure ASGI middleware only touches headers and passes body messages through.

**Q5. How would you add per-tenant rate limiting and token accounting with middleware, and what are the limits of that approach? (Hard)**

**A.** Middleware can identify the tenant (API key header), do an atomic Redis `INCR` for requests per minute and return 429 early. Token accounting is harder: tokens are known only after the LLM responds, inside the route, so the route (or a dependency with `yield`) should report usage; middleware can read it from `request.state.tokens_used` after `call_next` and log or record metrics. For streaming, usage is known only at the end of the stream, so record it from the generator's `finally` block, not from the middleware's return path.

## [018. FastAPI Testing](../../ai-engineer-notes/00-foundation/018-fastapi-testing.md)

**Q. Tricky interview question**

**Q**: "Your CI is green, but production returns wrong HS codes after a prompt change. Your tests use a fake LLM. Are the tests useless?"

**A.** No, but they test a different thing. Fake-LLM tests verify code behaviour: validation, routing, error mapping, caching, retries and parsing. They cannot detect prompt or model quality regressions. You also need an evaluation suite: a labeled dataset (for example 200 products with expected codes), run against the real model on prompt changes or nightly, reporting accuracy, token usage and latency, with a threshold that blocks release. Add a small canary/smoke test in staging, plus production monitoring of confidence distribution and user corrections.

**Q1. What is `TestClient`? (Easy)**

**A.** A test client from Starlette/FastAPI (built on httpx) that sends requests to your app in-process, without a running server, so tests are fast.

**Q2. How do you replace a dependency in a test? (Easy)**

**A.** `app.dependency_overrides[original] = replacement`, then `.clear()` afterwards (ideally in a fixture).

**Q3. When do you need `httpx.AsyncClient` instead of `TestClient`? (Medium)**

**A.** When the test itself needs `await` (for example inspecting an async DB or running concurrent requests with `asyncio.gather`) or you want to test async behaviour. With `ASGITransport`, requests go straight to the ASGI app. Note: `AsyncClient` does not run lifespan events by default; use `asgi-lifespan`'s `LifespanManager` or manage startup in fixtures.

**Q4. How do you test error handling for flaky LLM providers? (Medium)**

**A.** Make the fake raise specific exceptions (timeout, rate limit, invalid JSON) via parametrised tests and assert status codes, retry counts (`fake.calls`), fallback behaviour and that no tokens are wasted on permanent errors. Use fake clocks or patch `asyncio.sleep` so backoff does not slow tests.

**Q5. How do you test and evaluate non-deterministic LLM behaviour in CI? (Hard)**

**A.** Split into layers. Unit and API tests with fakes (fast, deterministic, every commit). Contract tests on parsing using recorded real responses (VCR-style cassettes or stored fixtures) so schema changes are caught. Evaluation tests on a labeled golden set with real calls, at temperature 0, scored by exact match for structured fields or an LLM-judge/rubric for text, with thresholds and cost caps, run on prompt changes and nightly rather than on every commit. Track results over time (LangSmith, custom DB). Use a small smoke test in staging for wiring and keys.

## [019. PostgreSQL Async Queries](../../ai-engineer-notes/00-foundation/019-postgresql-async-queries.md)

**Q. Tricky interview question**

**Q**: "Two simultaneous requests from the same user both read `used=900` of a 1000-token budget, each reserves 80, and the user ends up spending 1,060. How do you fix it?"

**A.** It is a read-modify-write race. Fix with an atomic statement or a row lock: `SELECT ... FOR UPDATE` inside a transaction (as in `reserve_budget`), or a single `UPDATE budgets SET used = used + $2 WHERE user_id = $1 AND used + $2 <= $3 RETURNING used` and check whether a row came back. For very high rates use Redis `INCRBY` with a Lua script, then reconcile to Postgres. Always keep the transaction short and do not call the LLM inside it.

**Q1. Why must you use `$1` parameters instead of f-strings? (Easy)**

**A.** Parameters send values separately from SQL text, preventing SQL injection and letting Postgres cache plans.

**Q2. Difference between `fetch` and `fetchrow`? (Easy)**

**A.** `fetch` returns a list of all rows; `fetchrow` returns the first row (or None); `fetchval` returns the first column of the first row.

**Q3. Why is keyset pagination faster than OFFSET? (Medium)**

**A.** OFFSET makes Postgres read and discard all skipped rows, so deep pages get slower. Keyset uses an indexed `WHERE id < last_id` so each page is an index seek of constant cost. Trade-off: no random page jumps, needs a stable unique ordering.

**Q4. How do you bulk-insert 100K rows quickly? (Medium)**

**A.** `copy_records_to_table` (COPY protocol) is fastest; `executemany` is good for thousands; avoid per-row `execute`. For upserts, COPY into a temp staging table, then `INSERT ... SELECT ... ON CONFLICT`.

**Q5. How do you diagnose and fix a slow query affecting API latency? (Hard)**

**A.** Reproduce with `EXPLAIN (ANALYZE, BUFFERS)`; look for sequential scans on large tables, bad row estimates and sorts spilling to disk. Add the right composite index (equality columns first, then range/order column), avoid functions on indexed columns, run `ANALYZE`, consider partial indexes and partitioning by time for logs, and set `statement_timeout` or asyncpg `command_timeout` to protect the pool. Use `pg_stat_statements` to find top offenders in production, and check pool saturation (waiting acquires) to see if slow queries are starving other requests.

## [020. Connection Pooling in FastAPI](../../ai-engineer-notes/00-foundation/020-connection-pooling-in-fastapi.md)

**Q. Tricky interview question**

**Q**: "You increased pool max_size from 10 to 100 to fix timeouts, and the database got slower and started rejecting connections. Why?"

**A.** More connections do not mean more throughput. Postgres has a limited number of CPU cores and each connection is a process using memory; too many active connections cause context switching and lock contention, so latency rises. And since pools are per worker process, 100 x workers x replicas can exceed `max_connections`. The real fixes: find why connections are held too long (LLM calls inside the block, slow queries, missing indexes), shorten transactions, add indexes, use PgBouncer in transaction mode, cache reads in Redis, and set a modest pool (roughly `cores x 2` per database in total, tuned by measurement) with an acquire timeout to shed load.

**Q1. What is a connection pool? (Easy)**

**A.** A set of reusable open connections. Requests borrow one and return it, avoiding the cost of opening a new connection each time and limiting the load on the server.

**Q2. Where should pools be created in FastAPI? (Easy)**

**A.** In the `lifespan` startup handler, stored on `app.state` (or module-level singleton), and closed on shutdown. Never per request.

**Q3. What happens when the pool is exhausted? (Medium)**

**A.** `acquire()` waits until a connection is released. Without a timeout it can wait forever and requests pile up. Set an acquire timeout and return 503 with `Retry-After`; this is backpressure and protects the database.

**Q4. How do you compute the pool size? (Medium)**

**A.** Start from the database's capacity: `(max_connections - reserved) / (replicas x workers_per_replica)`. Then check that concurrency needs are met given short holding times: in-flight DB requests ≈ requests per second x average connection hold time (Little's law). Measure pool wait times and tune.

**Q5. Why do LLM-heavy APIs need fewer DB connections than they have concurrent users, and how do you ensure it? (Hard)**

**A.** Most of a request's life is waiting on the LLM (seconds), while DB work takes milliseconds. If the DB connection is held only during the actual queries, 5 connections can serve hundreds of concurrent users: with 100 requests per second and 10 ms of DB time per request, only about 1 connection is busy on average (Little's law: 100 x 0.01). Ensure this by never acquiring a connection (or opening a transaction) before the LLM call, using short `async with` blocks, avoiding connection-scoped dependencies on routes that call the LLM (a yield-dependency holds the connection until the response is sent, even during the LLM call!), and verifying with pool stats and `pg_stat_activity` (idle in transaction should be near zero).
