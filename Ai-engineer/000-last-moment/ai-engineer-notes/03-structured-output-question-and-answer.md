# Structured Output Q&A

## Important scenario Q&A

**Q. Schema-valid JSON contains a fabricated invoice ID. What failed?**

**A.** Validate referenced IDs against authorized source records. Add a fixture that passes structural validation but fails the business invariant.

## [081. Structured Output — What + Why](../../ai-engineer-notes/03-structured-output/081-structured-output-what-why.md)

**Q. Tricky interview question**

**Q**: "You use schema-enforced structured output, yet accuracy of the `hs_code` field did not improve versus plain prompting. Why? Did structured output fail?"

**A.** No. Structured output guarantees format, not factual correctness or reasoning quality. It removes parse errors and retries, but the model's knowledge is unchanged. Improving accuracy needs better context (RAG), examples, reasoning fields before the answer (e.g. a `reasons` field generated first), constrained enums from the official list, verification steps and evals. Also, forcing the answer format can slightly hurt reasoning on hard tasks if the model has no room to think; add a short rationale field before the final answer.

**Q1. What is structured output?**

**A.** LLM output that follows a fixed schema (typically JSON) so code can consume it directly.

**Q2. Name the levels of getting structured data from an LLM.**

**A.** Prompt-only JSON, JSON mode (valid JSON), function/tool calling, and schema-enforced structured outputs.

**Q3. Why use Pydantic?**

**A.** It defines the schema in Python, generates JSON Schema for the API, validates the reply, and gives typed objects. FastAPI uses the same models.

**Q4. What does constrained decoding do?**

**A.** It masks tokens that would violate the grammar at each step, so output always matches the schema's structure.

Q5 (Hard): What are the limits and trade-offs of structured outputs?
A5: Only a subset of JSON Schema is supported by providers (e.g. limits on recursion, required fields, nesting depth); the first call with a new schema may have extra latency for grammar compilation; truncation by `max_tokens` can still break JSON; refusals return a different shape; the format does not guarantee correct content; and overly rigid schemas can reduce answer quality. Mitigate with simple schemas, `finish_reason` checks, semantic validators, and evals.

## [082. JSON Mode in OpenAI](../../ai-engineer-notes/03-structured-output/082-json-mode-in-openai.md)

**Q. Tricky interview question**

**Q**: "JSON mode is on, yet `json.loads` still fails in about 0.5% of requests. How is that possible?"

**A.** The most common cause is truncation: when the output hits `max_tokens` (finish_reason `length`) the JSON is cut mid-object. Other causes: a refusal or content filter result (finish_reason `content_filter`), whitespace-only streams in edge cases (the model emitting endless whitespace if not told to produce JSON), or parsing a streamed partial response. Fixes: check `finish_reason` before parsing, set a larger `max_tokens`, always instruct the model to produce JSON, handle refusals, and retry with validation feedback or switch to strict Structured Outputs.

**Q1. What does JSON mode guarantee?**

**A.** That the reply is valid JSON syntax (a JSON object), assuming it was not truncated.

**Q2. What does it not guarantee?**

**A.** It does not guarantee your keys, types or enum values, nor that the content is correct.

**Q3. What is a requirement when using JSON mode?**

**A.** The conversation must instruct the model to produce JSON (the word "JSON" must appear in the messages), otherwise the API returns an error.

**Q4. JSON mode vs Structured Outputs?**

**A.** JSON mode: valid JSON only. Structured Outputs (`json_schema` with `strict: true`, or `client.beta.chat.completions.parse` with a Pydantic class): valid JSON that matches your schema. Prefer Structured Outputs on models that support them.

Q5 (Hard): Design a migration from prompt-only JSON to strict Structured Outputs for a high-volume service.
A5: Measure baseline parse-failure, schema-failure and retry rates and cost. Define Pydantic models; shadow-run the new path on a sample, compare field-level accuracy against the old path and human labels; check schema support limits (required fields, nesting, enums); roll out via canary with alerts on refusals and truncations; keep a fallback to JSON mode plus validation if the new path errors; update tests, and track token cost since schemas add input tokens while removing retries.

## [083. Structured Output in OpenAI](../../ai-engineer-notes/03-structured-output/083-structured-output-in-openai.md)

**Q. Tricky interview question**

**Q**: "You turned on strict Structured Output, so the JSON is always valid. Does that mean the HS code is always correct?"

**A.** No. Structured Output guarantees **syntax and shape**, not **truth**. The model can return a perfectly formed `{"hs_code": "9999.99"}` that does not exist. You still need semantic validation (lookup in the real tariff table), confidence thresholds and human review for low confidence. Also check `finish_reason` — if `length`, the JSON may be cut off, and check `refusal`.

**Q1. What is Structured Output?**

**A.** A feature where the model's reply is forced to match a JSON Schema you give, so you get predictable, parseable data.

**Q2. What does `strict: true` do?**

**A.** It makes the API guarantee the output follows the schema exactly (all required keys, correct types, no extra keys), using constrained decoding.

**Q3. How is Structured Output different from JSON mode?**

**A.** JSON mode (`{"type":"json_object"}`) only guarantees the text is valid JSON — any keys, any types. Structured Output guarantees it matches your specific schema.

**Q4. How do you handle a model refusal?**

**A.** With `parse()`, check `message.refusal` before `message.parsed`. A refusal is not schema data; log it, return a clean error or fallback.

**Q5. Your schema is huge and the first request is slow. Why and how to fix?**

**A.** OpenAI compiles the schema to a grammar on first use and caches it. Large or deeply nested schemas increase that latency and prompt tokens. Fix: simplify the schema, flatten nesting, keep descriptions short, reuse the same schema so cache hits, and keep it under the documented limits for properties and depth.

## [084. response_format Parameter](../../ai-engineer-notes/03-structured-output/084-response-format-parameter.md)

**Q. Tricky interview question**

**Q**: "Your JSON-mode call randomly returns a half-finished JSON string and `json.loads` fails. The schema mode is on. What happened?"

**A.** `finish_reason == "length"` — the reply hit `max_tokens` before the JSON closed. Constrained decoding keeps tokens valid but cannot finish a document the budget cuts off. Check `finish_reason`, raise `max_tokens`, shorten output fields, and retry. Also with `json_object` alone the model might emit endless whitespace if prompt lacks instruction.

**Q1. Name the three `response_format` types.**

**A.** `text`, `json_object`, `json_schema`.

**Q2. Which mode guarantees my exact keys?**

**A.** Only `json_schema` with `strict: true`.

**Q3. Why does `json_object` need the word JSON in the prompt?**

**A.** It is an API safeguard so the model is clearly told to produce JSON; otherwise it may generate whitespace forever. The API returns an error if missing.

**Q4. Which models support `json_schema`?**

**A.** GPT-4o family (gpt-4o-2024-08-06 and later, gpt-4o-mini) and newer models. Older gpt-3.5/gpt-4 models support only `json_object` at best. Always check the current docs.

**Q5. How would you migrate a prototype using `json_object` to `json_schema` safely?**

**A.** Define a Pydantic model from the keys you already use, shadow-run both modes on logged traffic, compare parse failures, make nullable fields explicit, deploy behind a flag, and keep `json.loads` plus validation as a second safety net.

## [085. Pydantic + OpenAI Integration](../../ai-engineer-notes/03-structured-output/085-pydantic-openai-integration.md)

**Q. Tricky interview question**

**Q**: "Pydantic says `duty_percent` must be `le=100`, but OpenAI strict mode sometimes returned 150 and your API crashed with 500. Why, and how do you fix it?"

**A.** Strict constrained decoding enforces structure and types; numeric bounds and regex patterns are often not part of the supported schema subset, so they are checked only when the SDK validates after the response. Fix: wrap the call, catch `ValidationError`, retry once with the error message in the prompt (topic 091), or fall back to human review. Never let a validation error become an unhandled 500.

**Q1. How do you pass a Pydantic model to OpenAI?**

**A.** `client.beta.chat.completions.parse(..., response_format=MyModel)` and read `message.parsed`.

**Q2. What is the benefit over writing JSON Schema by hand?**

**A.** Single source of truth, less code, automatic validation, editor type hints.

**Q3. Where do field descriptions go and why?**

**A.** `Field(description="...")`. They become schema `description` entries that guide the model on what each field means, like mini prompts.

**Q4. How do you add business rules (HS code must exist)?**

**A.** Use `@field_validator` or `@model_validator` for local rules; for database lookups validate after parsing in service code.

**Q5. How do you handle a Pydantic model that is not strict-compatible (e.g. `dict[str, Any]`, defaults)?**

**A.** Strict mode needs all fields required and no free-form objects. Replace dicts with explicit models or lists of key/value models, represent optional as `Optional[T]` with no default, or fall back to tool calling / Instructor for looser schemas.

## [086. Instructor Library](../../ai-engineer-notes/03-structured-output/086-instructor-library.md)

**Q. Tricky interview question**

**Q**: "Instructor retried 3 times and your bill doubled for a batch job. Where did the cost come from and how do you cut it?"

**A.** Each retry resends the original prompt plus the failed answer plus the error, so input tokens grow every attempt (about 2-4x for 3 retries). Fixes: improve the prompt and descriptions so the first try passes, put valid options in the schema as an `Enum`/`Literal` so invalid values are impossible, lower `max_retries`, and monitor the retry rate.

**Q1. What is Instructor?**

**A.** A library that adds `response_model` and retry-with-validation on top of LLM clients.

**Q2. What does `max_retries` do?**

**A.** On validation failure, it re-calls the model, adding the error text, up to that many times.

**Q3. How is Instructor different from `parse()` of OpenAI?**

**A.** `parse()` is OpenAI-only and does not re-ask on semantic failures; Instructor is multi-provider and retries using validator messages.

**Q4. Which modes can Instructor use under the hood?**

**A.** Tool calling (default for OpenAI), JSON mode, and native structured-output modes (`Mode.JSON_SCHEMA`/`TOOLS_STRICT`), chosen via `from_openai(client, mode=...)`.

**Q5. How do you track total tokens with retries?**

**A.** Use `create_with_completion` and read `raw.usage`, which Instructor accumulates across attempts; also log via hooks or a proxy like LangSmith/Helicone.

## [087. Structured Output in Claude](../../ai-engineer-notes/03-structured-output/087-structured-output-in-claude.md)

**Q. Tricky interview question**

**Q**: "You forced a tool with `tool_choice`, yet Claude's output is missing a required field once in a thousand calls. Is that a bug?"

**A.** Not a bug in the API; tool input is model-generated and the schema is guidance, not a hard grammar guarantee (unless you use Anthropic's strict/structured-output feature where available). Always validate with Pydantic, retry on failure, and put the schema constraints (enums, required) clearly. Also check `stop_reason == "max_tokens"`, which truncates tool input.

**Q1. How do you get JSON from Claude?**

**A.** Define a tool with an `input_schema`, force it with `tool_choice`, read the `tool_use` block's `input`.

**Q2. What is the schema key name in Anthropic tools?**

**A.** `input_schema` (OpenAI uses `parameters`).

**Q3. What is prefill and can it help?**

**A.** You can start the assistant message with `{` so Claude continues with JSON. It works for simple cases but tool use is safer. (Some newest models restrict prefill; check docs.)

**Q4. Why validate after tool use?**

**A.** To guard against missing/wrong fields and apply business rules; schema adherence is high but not mathematically guaranteed in every mode.

**Q5. How do you build a provider-agnostic classifier?**

**A.** Keep one Pydantic model; write thin adapters (OpenAI `parse`, Claude tool use) that return that model; route with a LangChain/LangGraph node or a simple function, with fallbacks on errors and shared validation after.

## [088. Tool Use for Structured Output](../../ai-engineer-notes/03-structured-output/088-tool-use-for-structured-output.md)

**Q. Tricky interview question**

**Q**: "Native Structured Outputs exists. Why would you still use tool use?"

**A.** (1) Choosing between multiple output shapes (a union) — the model picks the tool. (2) Providers/models without native schema mode. (3) Real agent loops where the function *is* executed afterwards. (4) Portability across OpenAI, Claude and Gemini with the same pattern. Downside: a bit more token overhead and parsing steps; for a single fixed shape on OpenAI, native `parse()` is simpler.

**Q1. What is a tool call?**

**A.** The model's request to run a named function with JSON arguments; your code decides whether and how to run it.

**Q2. How does tool use produce structured output?**

**A.** The arguments follow the tool's parameter schema, so you read them as your data and skip executing anything.

**Q3. What does `tool_choice="required"` do?**

**A.** Forces the model to call at least one tool, preventing plain-text answers.

**Q4. What if arguments JSON is invalid?**

**A.** Catch `JSONDecodeError`/`ValidationError`; retry with the error or fall back. With `strict: True` on OpenAI tools, arguments are guaranteed to match the schema.

**Q5. How do you let the model return a list of items through tools?**

**A.** Either wrap the list in an object (`{"items": [...]}`) or allow parallel tool calls so each item is one call; the wrapper is more predictable.

## [089. Parsing LLM Output](../../ai-engineer-notes/03-structured-output/089-parsing-llm-output.md)

**Q. Tricky interview question**

**Q**: "Your parser works in testing but in production 2% of replies still fail. The raw text looks fine to a human. What do you check?"

**A.** (1) Truncation (`finish_reason == "length"`), (2) smart quotes or Unicode characters, (3) JSON inside a string field containing braces that confuses naive bracket counting (need string-aware scanning), (4) comments or `...` placeholders, (5) the model apologising before the JSON. Log the raw text of failures, add the failing cases to a test set, and prefer native structured output or tool calling to avoid parsing entirely.

**Q1. Why not call `json.loads` directly on LLM text?**

**A.** The text often contains explanations or code fences, so parsing raises an error.

**Q2. Name a LangChain output parser.**

**A.** `StrOutputParser`, `JsonOutputParser`, `PydanticOutputParser`.

**Q3. What does `get_format_instructions()` do?**

**A.** Produces prompt text describing the required JSON format so the model knows how to answer.

**Q4. What is "output repair"?**

**A.** Fixing small defects such as trailing commas, single quotes or missing braces automatically (e.g. `json-repair` library or LangChain `OutputFixingParser`), or asking the LLM to fix its output.

**Q5. When is parsing better than native structured output?**

**A.** For models or servers without schema support, for streaming text mixed with JSON, or for reasoning models where you let the model think first and then extract the final JSON block. Otherwise, native modes are more reliable and cheaper to maintain.

## [090. Output Validation](../../ai-engineer-notes/03-structured-output/090-output-validation.md)

**Q. Tricky interview question**

**Q**: "Your validation rejects 15% of LLM outputs, mostly 'HS code not in table'. Is raising the retry limit the right fix?"

**A.** No. Retries treat the symptom. Investigate the cause: the table might be outdated, the prompt does not give valid options, or the product text is ambiguous. Better: retrieve candidate HS codes first (RAG) and restrict the output to those with an `Enum`/`Literal`, so invalid codes cannot be produced. Then validation failures become rare, and the retry budget stays small.

**Q1. What are the layers of output validation?**

**A.** Syntax, schema, semantics (and business/safety rules).

**Q2. Why validate if I use strict structured output?**

**A.** Strict output guarantees shape only; values can still be wrong or unsafe.

**Q3. What is a `model_validator`?**

**A.** A Pydantic v2 hook (`@model_validator(mode="after")`) to check rules involving several fields at once.

**Q4. How do you give feedback to the LLM on a failure?**

**A.** Convert validation errors to short, precise messages and append them to the conversation (this is what Instructor does).

**Q5. How do you measure validation quality in production?**

**A.** Track metrics: validation failure rate per rule, retry rate, review rate, final acceptance accuracy against labelled samples, and alert on drift after prompt/model changes.

## [091. Retry on Invalid Output](../../ai-engineer-notes/03-structured-output/091-retry-on-invalid-output.md)

**Q. Tricky interview question**

**Q**: "Your retry loop has max_retries=5 and a prompt of 3,000 tokens. A bad deploy makes 40% of outputs invalid. What happens to cost, and how would you protect against it?"

**A.** Each retry resends the growing conversation (3,000 + previous answers + errors), so a failing request may cost 5-6x. With 40% failing, total cost can rise 2-3x within minutes. Protections: low retry caps (2), a circuit breaker that stops retrying when failure rate exceeds a threshold, budget alerts, caching, a cheaper fallback or human queue, and canary deploys with eval gates.

**Q1. Why add the error message when retrying?**

**A.** So the model knows what to fix; blind retries often repeat the same mistake.

**Q2. What is exponential backoff?**

**A.** Waiting longer after each failure (1s, 2s, 4s...), usually with random jitter, so clients do not hammer a struggling API together.

**Q3. Which errors should be retried?**

**A.** Timeouts, connection errors, 429 and 5xx. Not 400 (bad request) or 401/403.

**Q4. How many validation retries are sensible?**

**A.** 1-3. Success rate gains flatten quickly while cost grows.

**Q5. Design a retry strategy for 1M requests/day.**

**A.** Separate transient vs validation retries; backoff with jitter; per-request token budget; global circuit breaker; idempotency keys; metrics on retry rate and cost per success; fallback model/human queue; dead-letter queue for permanent failures; and replay failed items off-peak with the Batch API for 50% savings.

## [092. Nested Structured Output](../../ai-engineer-notes/03-structured-output/092-nested-structured-output.md)

**Q. Tricky interview question**

**Q**: "The nested schema works with 3 items but with a 40-item invoice the JSON is cut off and invalid. Why, and what do you do?"

**A.** Output tokens hit `max_tokens` (or the model's output limit), so the JSON ends mid-array. Fixes: raise `max_tokens`, shrink field names/descriptions, split the document into chunks (e.g. 10 items per call) and merge results, or use streaming with incremental parsing. Always check `finish_reason == "length"`.

**Q1. How do you represent nested data in Pydantic?**

**A.** Use a model as a field type, e.g. `classification: Classification`, or `list[Item]`.

**Q2. What are `$defs` and `$ref`?**

**A.** JSON Schema's way to define a reusable sub-schema once and reference it from many places.

**Q3. Does strict mode support nested objects?**

**A.** Yes, as long as each object lists all properties as required with `additionalProperties: false`, within depth/size limits.

**Q4. Why compute totals in code?**

**A.** LLMs are unreliable at arithmetic; code is exact and free.

**Q5. How would you extract a 200-line invoice reliably?**

**A.** Chunk by page/sections, extract each chunk with the same nested schema, merge and de-duplicate, validate totals against the document's stated total, and flag mismatches for review.

## [093. Array Output](../../ai-engineer-notes/03-structured-output/093-array-output.md)

**Q. Tricky interview question**

**Q**: "You send 25 products in one call and get 24 results back, no error. What happened and how do you design for it?"

**A.** LLMs may silently skip or merge items, especially in long lists. Because output is valid, nothing raises. Design: give each input an id, require one output per id, verify the id set equals the input set, retry only missing ids, and keep batch sizes moderate. Alternatively run one call per item concurrently when accuracy matters more than token cost.

**Q1. Why wrap an array in an object?**

**A.** Strict structured output (and tools) require a top-level object, so use `{"items": [...]}`.

**Q2. How do you type a list in Pydantic?**

**A.** `items: list[Item]`.

**Q3. How do you handle an empty list?**

**A.** Decide if empty is legitimate; add `min_length=1` if not, else treat as "nothing found" and log.

**Q4. One call with many items vs many calls: trade-offs?**

**A.** One call saves shared prompt tokens and requests but risks skipped items and truncation; many calls cost more input tokens but are parallel and more accurate per item.

**Q5. How would you stream a large array to the UI?**

**A.** Use streaming with an incremental parser (Instructor `create_iterable` or partial JSON parsing) so each completed item is emitted as soon as it closes, while the final validation happens at the end.

## [094. Enum in Structured Output](../../ai-engineer-notes/03-structured-output/094-enum-in-structured-output.md)

**Q. Tricky interview question**

**Q**: "Your enum has the values 'electronics' and 'electrical'. The model keeps confusing them. Is it a model problem?"

**A.** Usually a schema/prompt problem. Similar labels without definitions are ambiguous. Add short descriptions per value (in the field description or as a legend in the system prompt), include few-shot examples, merge labels that are not truly different, and add an "unsure" option. Check a confusion matrix on labelled data to see which pairs fail.

**Q1. How do you restrict a field to a few values?**

**A.** Use `Literal[...]` or an `Enum` in Pydantic; the JSON Schema gets an `enum`.

**Q2. Why subclass `str` in `class Category(str, Enum)`?**

**A.** So members behave like strings and serialize to JSON without extra code.

**Q3. What happens if the model outputs a value outside the enum in non-strict mode?**

**A.** Pydantic raises `ValidationError`; handle with retry or fallback.

**Q4. How do you include per-value meaning?**

**A.** Put descriptions in the prompt or `Field(description=...)`, e.g. "electronics: powered devices; electrical: wiring and fittings".

**Q5. How would you handle a label set that changes weekly?**

**A.** Build the Enum dynamically at request time from the DB (`create_model`), cache per version, include the version in logs, and add tests that run when labels change.

## [095. Optional Fields](../../ai-engineer-notes/03-structured-output/095-optional-fields.md)

**Q. Tricky interview question**

**Q**: "You made `country_of_origin` Optional, yet the model still fills it with 'China' for every T-shirt. Why and how do you fix it?"

**A.** The model is biased toward completing fields; the prompt does not make null attractive. Fixes: explicit instruction "use null unless the text states it", describe the field ("only if explicitly mentioned"), add few-shot examples showing null, make the type `Literal[...,"unknown"]` if null is awkward, and evaluate on a set containing missing-value cases. Also verify claims by requiring an evidence quote field.

**Q1. How do you declare an optional field?**

**A.** `Optional[str]` or `str | None` in Pydantic.

**Q2. Optional vs required in OpenAI strict mode?**

**A.** All keys must be required; optional is modeled as a nullable type (union with null).

**Q3. Why prefer null over a default string like "N/A"?**

**A.** Null is unambiguous in code (`is None`), type-safe for numbers/dates and cannot be confused with real data.

**Q4. How do you reduce hallucination for missing data?**

**A.** Explicit "do not guess" instruction, field descriptions, few-shot null examples, an `evidence` field quoting the source, and post-validation.

**Q5. How do you design the follow-up question flow?**

**A.** After extraction, compute required-but-missing fields, generate (or template) a question per field, keep partial state (LangGraph checkpointer), resume extraction when the user answers and merge instead of overwriting.

## [096. Streaming + Structured Output](../../ai-engineer-notes/03-structured-output/096-streaming-structured-output.md)

**Q. Tricky interview question**

**Q**: "With streaming, the user saw `hs_code: 8518` and then the final answer was `8518.30`. A downstream system used the first value. What went wrong?"

**A.** Partial values are prefixes, not facts. Strings and numbers are still growing when partially parsed, so `"8518"` was only a prefix of `"8518.30"`. Rule: UI may render partials; business logic consumes only the final, fully validated object (or fields explicitly marked complete, e.g. when the next key starts). Also handle stream errors and disconnects: treat an unfinished stream as failed.

**Q1. Why stream LLM output?**

**A.** Lower perceived latency: users see output after the first tokens rather than waiting for the full answer.

**Q2. Why is streaming JSON harder than streaming text?**

**A.** JSON is invalid until it is complete, so normal parsers fail on partial text.

**Q3. What is SSE?**

**A.** Server-Sent Events: a one-way HTTP stream (`text/event-stream`) from server to browser; simple and works through most proxies.

**Q4. How do you validate a streamed response?**

**A.** Accumulate the full text (or use the SDK final helper), then parse and validate with Pydantic once the stream ends.

**Q5. What happens to token usage and errors in streaming?**

**A.** Usage is sent at the end only if you ask (`stream_options={"include_usage": True}` for raw streams; the helper collects it). Errors can happen mid-stream, after HTTP 200 was already sent, so send an explicit error event and make the client handle incomplete streams.

## [097. Structured Output in FastAPI](../../ai-engineer-notes/03-structured-output/097-structured-output-in-fastapi.md)

**Q. Tricky interview question**

**Q**: "Under load, your FastAPI classify endpoint's latency spikes to 40s and you get 429s from OpenAI. The server CPU is idle. What do you do?"

**A.** The bottleneck is the upstream rate limit and unbounded concurrency, not CPU. Add an `asyncio.Semaphore` to limit concurrent LLM calls, client timeouts, retries with backoff for 429, queueing (Celery/Redis/RQ) for non-interactive work, caching of repeated products, a cheaper model for easy cases, and request shedding (return 503 with `Retry-After`). Monitor tokens-per-minute usage against your tier limits.

**Q1. Why is FastAPI a good fit for LLM apps?**

**A.** Async support, Pydantic validation and automatic OpenAPI docs; one model can serve request, LLM schema and response.

**Q2. Which HTTP status for an invalid LLM output?**

**A.** 502 (Bad Gateway) when the upstream gave bad data; 422 if the client's input was unprocessable; 504 for timeouts; 503/429 for overload.

**Q3. What is `lifespan` used for?**

**A.** Startup/shutdown: create shared resources like the LLM client and close them cleanly.

**Q4. Why use `response_model`?**

**A.** It validates and filters the returned data, hides extra fields and documents the contract.

**Q5. How do you limit cost abuse on an LLM endpoint?**

**A.** Auth, per-user rate limits and daily token quotas, input length caps (`max_length`), `max_tokens`, caching, and anomaly alerts on spend.

## [098. Schema Design Best Practices](../../ai-engineer-notes/03-structured-output/098-schema-design-best-practices.md)

**Q. Tricky interview question**

**Q**: "Two schemas have identical fields but different names (`d` vs `duty_percent`). Same model, same prompt. Accuracy differs by 8 points. How is that possible?"

**A.** Field names and descriptions are tokens the model reads, so they act as instructions. `duty_percent` tells unit and meaning; `d` is ambiguous. Likewise order matters: autoregressive models generate fields in order, so earlier fields condition later ones. Therefore schema design is prompt engineering and needs evaluation like any prompt.

**Q1. Why add descriptions to fields?**

**A.** They tell the model what to put (format, units, null rules); they are read as instructions.

**Q2. Why put reasoning before the answer?**

**A.** Generation is sequential; reasoning first gives the model "working space" before committing to a final value.

**Q3. Flat vs nested schemas?**

**A.** Prefer flat/shallow for accuracy and cost; nest only where the data is truly hierarchical.

**Q4. How many fields are too many?**

**A.** Roughly more than 10-15 starts hurting accuracy and cost; split into stages.

**Q5. How do you evolve a schema safely in production?**

**A.** Version it, keep the old one running, evaluate the new one on a labelled set and shadow/canary traffic, add new fields as optional, migrate consumers, then retire the old version.

## [099. Common Structured Output Patterns](../../ai-engineer-notes/03-structured-output/099-common-structured-output-patterns.md)

**Q. Tricky interview question**

**Q**: "LLM scores (1-10) for the same text vary between runs even at temperature 0 and between prompt versions. How do you make scoring reliable?"

**A.** Numeric scales are poorly calibrated. Use a small rubric with defined levels (anchors) in the prompt, fewer levels (1-5 or categorical: poor/ok/good), reasons before the score, few-shot examples per level, and calibrate against human labels. Average across multiple samples or use pairwise comparisons if consistency is critical, and track agreement with humans over time.

**Q1. Name common structured output patterns.**

**A.** Extraction, classification, routing, scoring, decision-with-evidence.

**Q2. Why include an evidence quote?**

**A.** It reduces hallucination and makes answers verifiable: you can check that the quote exists in the source text.

**Q3. How is routing different from classification?**

**A.** Classification labels data; routing chooses an action/next node. Routing outputs drive control flow.

**Q4. Why a confidence field? Is it reliable?**

**A.** It enables thresholds and review queues. LLM self-reported confidence is poorly calibrated, so calibrate it against labelled data or use logprobs/agreement across samples.

**Q5. How do you build a reusable library of patterns?**

**A.** A generic `run_pattern(schema, system, input)` helper plus a registry of schemas and prompts, shared validation/retry/usage logging, a labelled eval set per pattern, and CI that re-runs evals when prompts or schemas change.

## [100. Structured Output for Tariff System](../../ai-engineer-notes/03-structured-output/100-structured-output-for-tariff-system.md)

**Q. Tricky interview question**

**Q**: "Your pipeline reports 97% accuracy in testing but customs auditors find 8% wrong in production. What could explain the gap, and how do you fix it?"

**A.** (1) Test set too easy or leaked into prompts/few-shots; production has vaguer descriptions, other languages and rare items. (2) Retrieval misses: if the right code is not among the candidates, the model must pick a wrong one, so measure recall@K separately. (3) Confidence is not calibrated, so auto-approval lets mistakes through. (4) Tariff table updates not reflected. Fix: sample production traffic into a labelled eval set, measure per-stage metrics (retrieval recall, decision accuracy, routing precision), tune the auto-approve threshold for a target error rate, keep a human-review sample even for auto-approved items, and re-evaluate on every table, prompt or model change.

**Q1. Why two stages (extract then decide)?**

**A.** Extraction identifies facts and missing information; the decision stage works from clean facts and a restricted candidate list, which is more accurate and easier to audit.

**Q2. Why take duty from the table?**

**A.** Facts like rates must come from a source of truth; the LLM only selects/extracts.

**Q3. What is the purpose of the `evidence_quote`?**

**A.** Verifiability: you can check that the quote appears in the input and show it to auditors.

**Q4. How do you decide the auto-approve threshold?**

**A.** Plot accuracy vs confidence on a labelled set and choose the threshold giving the acceptable error rate (e.g. <1%); recheck regularly.

**Q5. How would you evolve this system to handle 1M classifications/day within a budget?**

**A.** Cache repeated products (normalised text hash), use a small model for extraction and a stronger one only when confidence is low (cascade), batch offline requests via Batch API, restrict candidates with embeddings, prompt-cache stable prefixes, queue non-interactive jobs, monitor cost per request and accuracy by segment, and fine-tune a small model on reviewed data if volume justifies.
