# Observability Q&A

## Important scenario Q&A

**Q. Overlapping model calls make a trace look more expensive than expected. What do you measure?**

**A.** Aggregate billed usage per attempt, and use the critical path for elapsed time. Identify which retries add cost.

## [417. LangSmith — What + Why](../../ai-engineer-notes/15-observability/417-langsmith-what-why.md)

**Q. Tricky interview question**

**Q**: "Does turning on LangSmith tracing slow down or break your production API?"

**A.** Tracing is sent asynchronously from a background thread, so the request path is almost unaffected. If LangSmith is unreachable, the SDK logs a warning and the app continues. Still, at high volume you should sample traces, avoid giant payloads, and ensure the process flushes on shutdown (in short-lived serverless functions, wait for the tracer to finish, e.g. `LANGSMITH_TRACING_BACKGROUND=false` or call the client's flush). Never put tracing outcome in the critical path.

**Q1. What is a trace and what is a run? (Easy)**

**A.** A run is one step (LLM call, retriever, tool). A trace is the tree of all runs for one request.

**Q2. Is LangSmith only for LangChain apps? (Easy)**

**A.** No. It works with any code through `@traceable`, `wrap_openai`, OpenTelemetry and its REST API.

**Q3. What three things do you check first when an answer is wrong? (Medium)**

**A.** (1) The exact prompt that reached the model, (2) the retrieved context, (3) tool inputs/outputs and errors. This separates prompt bugs, retrieval bugs and tool bugs.

**Q4. How do you use LangSmith to improve quality over time? (Medium)**

**A.** Collect feedback, save failing traces into a dataset, run offline evaluations on prompt/model variants as experiments, compare, ship the winner, monitor online.

**Q5. What are the privacy and cost concerns of tracing at scale? (Hard)**

**A.** Traces contain user data, so mask PII, choose region/self-hosted deployment if required, set retention limits, and sample (e.g. 10%) because trace volume is billed. Large retrieved contexts inflate payload size, so truncate or hide them. Keep keys in secrets and give least-privilege API keys per environment.

## [418. LangSmith Setup](../../ai-engineer-notes/15-observability/418-langsmith-setup.md)

**Q. Tricky interview question**

**Q**: "You enabled LangSmith in production but the project shows no traces from your Lambda function. Local runs are fine. Why?"

**A.** Tracing is sent from a background thread. A Lambda/serverless runtime may freeze or exit before the buffer is flushed. Fix: call `wait_for_all_tracers()` (LangChain) or `client.flush()` (SDK) before returning. Also check that env vars exist in the Lambda config (not just local `.env`), that the function has outbound internet/VPC egress to `api.smith.langchain.com`, and that the key belongs to the right workspace.

**Q1. Which env vars enable tracing? (Easy)**

**A.** `LANGSMITH_TRACING=true`, `LANGSMITH_API_KEY`, and optionally `LANGSMITH_PROJECT`. Older docs use `LANGCHAIN_TRACING_V2` and `LANGCHAIN_API_KEY`.

**Q2. Where do you keep the API key? (Easy)**

**A.** In environment variables or a secrets manager, never in source control.

**Q3. How do you separate dev and prod traces? (Medium)**

**A.** Different `LANGSMITH_PROJECT` per environment, and ideally different API keys/workspaces so prod data has stricter access.

**Q4. How do you trace only some requests? (Medium)**

**A.** Use `tracing_v2_enabled` / `langsmith.tracing_context(enabled=True)` conditionally based on a sampling rule, or set `LANGSMITH_TRACING=false` globally and enable per request.

**Q5. Your company needs data to stay in-house. What are the options? (Hard)**

**A.** Use the EU region or self-hosted LangSmith (Kubernetes deployment, enterprise plan), point `LANGSMITH_ENDPOINT` to it, mask inputs/outputs with `process_inputs`/`process_outputs` or `hide_inputs`/`hide_outputs`, or choose an open-source alternative such as Langfuse self-hosted. Also set data retention and RBAC.

## [419. Tracing in LangSmith](../../ai-engineer-notes/15-observability/419-tracing-in-langsmith.md)

**Q. Tricky interview question**

**Q**: "A streamed response shows 0 output tokens in the trace. Why, and how do you fix it?"

**A.** Streaming APIs return usage only if requested. With OpenAI use `stream_options={"include_usage": True}`; with `wrap_openai` or LangChain's `ChatOpenAI(stream_usage=True)` the final chunk contains token counts that LangSmith can record. Otherwise LangSmith cannot compute cost. For custom models, return or set `usage_metadata` on the run.

**Q1. What is the difference between a trace and a span/run? (Easy)**

**A.** A trace is the whole request; runs (spans) are the individual steps in it, linked by parent ids.

**Q2. What are tags and metadata for? (Easy)**

**A.** Tags are free labels, metadata are key-value pairs. Both are used to filter and group traces (e.g. `tier=pro`, `prompt_version=v3`).

**Q3. What is `run_type` and why set it? (Medium)**

**A.** A hint like `llm`, `chain`, `tool`, `retriever`. The UI renders them differently and computes token/cost only for `llm` runs.

**Q4. How do you trace a non-LangChain function and keep nesting? (Medium)**

**A.** Decorate with `@traceable`. Nesting works through contextvars, so decorated functions that call each other form a tree.

**Q5. How would you debug an intermittent slow request from a trace? (Hard)**

**A.** Filter traces by latency > p95, open the waterfall, compare slow vs normal traces of the same chain. Look for large retrieved context (token count), retries (repeated child runs), cold vector DB calls, or rate-limit backoff. Add metadata such as model name and chunk count to confirm the pattern, then fix (reduce `k`, add timeouts, cache) and verify with the same filter.

## [420. Projects in LangSmith](../../ai-engineer-notes/15-observability/420-projects-in-langsmith.md)

**Q. Tricky interview question**

**Q**: "Prod and staging both write to the same project. What goes wrong and how do you fix it without losing history?"

**A.** Metrics mix (error rate and latency blend), alerts fire on staging noise, and staging testers can see prod customer data. Fix: from now on set distinct `LANGSMITH_PROJECT` per environment with separate keys. Old mixed traces cannot be split by name, but if they carry metadata or tags (e.g. `env`) you can filter them; otherwise treat the old project as archived history. Add a startup assertion that the project name contains the environment.

**Q1. What is a LangSmith project? (Easy)**

**A.** A named group of traces, used to separate apps and environments.

**Q2. How is a project created? (Easy)**

**A.** Automatically when the first trace is sent to a new name, or explicitly with `client.create_project`.

**Q3. Project vs tag vs metadata? (Medium)**

**A.** Project is the coarse container (app/env). Tags and metadata are fine-grained attributes inside a project (version, user, tier) used for filtering.

**Q4. How do you compare two prompt versions in production? (Medium)**

**A.** Keep one project, add `metadata.prompt_version`, then filter and compare error rate, latency, tokens and feedback per version. Or run both as offline experiments on the same dataset.

**Q5. How do you design project structure and access for a 20-service company? (Hard)**

**A.** Convention `<service>-<env>`; one workspace per business unit; service API keys scoped per environment; developers get read access to dev/staging only; prod read via RBAC; automation to delete stale experiment projects; monitoring per prod project with alerts to the owning team; retention shorter for dev.

## [421. Runs in LangSmith](../../ai-engineer-notes/15-observability/421-runs-in-langsmith.md)

**Q. Tricky interview question**

**Q**: "The root run is marked success, but the user got a wrong answer. A child run has an error. How?"

**A.** Errors in child runs do not automatically fail the parent. If your code catches the exception (e.g. fallback answer), the root completes successfully while the child shows an error. This is why you should search for child errors, not only root status, and add explicit metadata such as `fallback_used=true` when you degrade gracefully. Also check output validity with an evaluator, because "success" only means no exception.

**Q1. What is a run? (Easy)**

**A.** One execution of a step (LLM, retriever, tool, chain) with inputs, outputs, timing and status.

**Q2. How is a run related to a trace? (Easy)**

**A.** A trace is the root run plus all its descendants, tied by `trace_id`.

**Q3. How do you find all slow LLM calls last week? (Medium)**

**A.** `client.list_runs(project_name=..., run_type="llm", start_time=..., filter='gt(latency, "5s")')`, then sort or aggregate.

**Q4. How can you turn bad runs into tests? (Medium)**

**A.** Select runs by filter (error or thumbs-down), take `run.inputs`, and call `create_examples` into a dataset; a human fills the correct `outputs`.

**Q5. How would you build a cost report per feature? (Hard)**

**A.** Tag/metadata every root run with `feature`. Query llm runs with `total_tokens`/`total_cost`, group by root-run metadata (join via `trace_id`), and sum per day. Handle missing token data for streaming and custom models, and sample if the volume is too high. Store results in a warehouse for dashboards.

## [422. Feedback in LangSmith](../../ai-engineer-notes/15-observability/422-feedback-in-langsmith.md)

**Q. Tricky interview question**

**Q**: "Thumbs-up rate is 92%, yet the business says quality is poor. Why can feedback mislead?"

**A.** User feedback is biased: only a tiny, self-selected fraction responds; people rarely click on wrong answers they cannot recognise as wrong (HS codes look plausible); and politeness inflates positives. Combine with expert review on a random sample, automatic evaluators, and outcome signals (e.g. customs rejection of a declaration). Use feedback to *find* candidates, not as the only measure.

**Q1. What is feedback in LangSmith? (Easy)**

**A.** A score/comment with a key attached to a run, from users, humans or automatic evaluators.

**Q2. Name three sources of feedback. (Easy)**

**A.** End-user thumbs, human annotators (annotation queues), and programmatic evaluators or LLM judges.

**Q3. How do you connect UI feedback to the right trace? (Medium)**

**A.** Return the run id with the answer; the UI posts it back; the backend calls `create_feedback(run_id=...)`.

**Q4. How do you use feedback to improve the system? (Medium)**

**A.** Filter negative runs, review root causes, add them to a dataset with corrected answers, change prompt/retrieval, and re-run the evaluation to confirm improvement without regressions.

**Q5. How do you design a feedback strategy for a high-traffic app? (Hard)**

**A.** Collect cheap implicit signals (copy, retry, edit), explicit thumbs for a fraction, auto LLM-judge on sampled traces, expert review on random plus low-confidence samples. Use consistent keys, normalise scores to 0-1, store a reviewer id, handle duplicate submissions, protect against spam, and monitor feedback trends per prompt version with alerts on drops.

## [423. Datasets in LangSmith](../../ai-engineer-notes/15-observability/423-datasets-in-langsmith.md)

**Q. Tricky interview question**

**Q**: "You improved the prompt, and the score on the dataset went from 78% to 91%, but production did not improve. Why?"

**A.** Likely overfitting to the dataset (you tuned on the same examples), a dataset that does not represent real traffic (too easy, wrong distribution), or leakage (reference answers visible in the prompt/examples). Check with a held-out `test` split, refresh the dataset with recent production samples, de-duplicate near-identical examples, and compare score by segment (difficulty, language, section).

**Q1. What does a dataset example contain? (Easy)**

**A.** `inputs`, optional `outputs` (reference), and optional `metadata`.

**Q2. What are dataset versions? (Easy)**

**A.** Each add/edit/delete creates a version; you can run experiments against a specific version or tag to keep results comparable.

**Q3. How do you build a dataset quickly? (Medium)**

**A.** Import CSV, sample production traces, add failures from negative feedback, and optionally generate synthetic examples with an LLM, then have humans review.

**Q4. Why use splits? (Medium)**

**A.** To tune on `dev` and report on a never-touched `test` split, which gives honest generalisation numbers.

**Q5. How do you keep a dataset healthy over a year? (Hard)**

**A.** Review quarterly: remove duplicates and obsolete cases (rules changed), rebalance coverage vs. current traffic (embedding clustering), tag a version per release, track label disagreement, and add the top-N production failure clusters each month. Keep PII out or masked and keep an audit trail of who edited examples.

## [424. Evaluation in LangSmith](../../ai-engineer-notes/15-observability/424-evaluation-in-langsmith.md)

**Q. Tricky interview question**

**Q**: "Experiment B scores 0.86 and A scores 0.84 on 100 examples. Do you declare B the winner?"

**A.** Not necessarily. With 100 examples a 2-point difference is within sampling noise (standard error is about 3.5 points for accuracy near 0.85). Use paired comparison on the same examples, look at which examples flipped, repeat runs to estimate evaluator noise, or increase the dataset. Also weigh cost and latency. Declare a winner only when the gap exceeds the uncertainty or is consistently positive across segments.

**Q1. What are the three inputs of `evaluate()`? (Easy)**

**A.** The target function, the data (dataset), and the evaluators.

**Q2. What is an experiment? (Easy)**

**A.** A saved result of running a target on a dataset, with outputs, scores and traces per example.

**Q3. Code evaluator vs LLM-judge evaluator? (Medium)**

**A.** Code evaluators are deterministic, free and fast (format, exact match). LLM judges handle fuzzy qualities (groundedness, tone) but cost tokens, add noise and need calibration.

**Q4. How do you evaluate a LangGraph agent? (Medium)**

**A.** Use the compiled graph as target; evaluate the final answer and also the trajectory (tools called, number of steps) with custom evaluators reading the run tree.

**Q5. How do you stop evaluation costs from exploding? (Hard)**

**A.** Tiered datasets (smoke/full), `max_concurrency` to avoid rate-limit retries, cheap judge with binary output and `max_tokens` cap, caching target outputs when only evaluators change, deterministic checks first and judge only the ambiguous cases, and scheduled full runs instead of per-commit.

## [425. LangSmith Hub (Prompts)](../../ai-engineer-notes/15-observability/425-langsmith-hub-prompts.md)

**Q. Tricky interview question**

**Q**: "Prompts live in Hub and can be changed without deployment. What new risks does that create?"

**A.** Behaviour can change without code review, tests or release process. Risks: bad edit breaks JSON output format, variable names change (`{product}` removed) and crash chains, or Hub downtime breaks the app. Mitigation: tags for environments, mandatory evaluation before moving `prod`, schema/variable checks in CI, access control (who can move `prod`), TTL caching with a local fallback, logging of prompt ref/commit in every trace, and an easy rollback.

**Q1. What is the Prompt Hub used for? (Easy)**

**A.** Storing, versioning, sharing and pulling prompts separately from application code.

**Q2. How do you load a prompt from Hub? (Easy)**

**A.** `Client().pull_prompt("owner/name:tag")` (or just `"name"`), which returns a LangChain prompt object.

**Q3. Why use tags like `prod` and `staging`? (Medium)**

**A.** Tags are movable pointers to commits, so you can promote or roll back a prompt without changing code or hashes.

**Q4. How do you test a prompt change safely? (Medium)**

**A.** Push as a new commit, run `evaluate()` on a dataset comparing with the current prod commit, check quality, tokens and format validity, then move the tag.

**Q5. When would you keep prompts in code instead of a Hub? (Hard)**

**A.** When prompts are tightly coupled to code (structured output schemas, tool names), when compliance needs every change reviewed in git, when offline/air-gapped deployment is required, or when latency/availability risk of an external dependency is unacceptable. A hybrid works: prompts in git, synced to Hub on release for visibility and evaluation.

## [426. LangSmith Monitoring](../../ai-engineer-notes/15-observability/426-langsmith-monitoring.md)

**Q. Tricky interview question**

**Q**: "Error rate is 0.5%, latency is normal, cost is normal. Yet users complain answers got worse. What does monitoring need that you lack?"

**A.** Quality monitoring. Infra metrics only show the app runs, not that answers are right. You need online evaluators on sampled traces (groundedness, format validity, an LLM-judge), user feedback trends, retrieval-quality signals (empty retrieval rate, average similarity score), and drift detection on input distribution. Then alert on those quality metrics too.

**Q1. What metrics should an LLM app dashboard show? (Easy)**

**A.** Traffic, error rate, latency percentiles, tokens, cost, and quality/feedback scores.

**Q2. Why percentiles instead of averages? (Easy)**

**A.** Averages hide slow outliers; p95/p99 reflect what the worst-served users experience.

**Q3. What are automation rules in LangSmith? (Medium)**

**A.** Rules that match runs by filter (and sampling rate) and trigger actions: run an online evaluator, add to a dataset or annotation queue, or send a webhook.

**Q4. How do you detect a provider model update that hurt quality? (Medium)**

**A.** Pin dated model versions, track metrics by model metadata, run online evaluators on a sample, and compare feedback/judge scores before and after; keep an offline golden set for quick confirmation.

**Q5. Design an alerting strategy for an LLM service. (Hard)**

**A.** Tiered: (1) page on user-visible outages (error rate, p99 sustained), (2) ticket on slow degradation (quality score trend, cost per request +30%), (3) daily report for token spend by feature. Use multi-window thresholds, minimum sample sizes, per-tenant breakdowns, runbooks with links to filtered traces, and alerts on the monitor itself (no data received for 10 minutes).

## [427. Langfuse — Alternative](../../ai-engineer-notes/15-observability/427-langfuse-alternative.md)

**Q. Tricky interview question**

**Q**: "Your Langfuse dashboard shows cost per trace as $0 for a self-hosted model. Is the model free?"

**A.** No. Langfuse computes cost from token usage times a model price entry. If the model name is not in its price table (or no usage is reported), cost is empty or zero. Your real cost is GPU time. Define a custom model definition with your effective per-token price (GPU cost divided by tokens served) so dashboards reflect reality.

**Q1. What is Langfuse?**

**A.** An open-source LLM engineering platform for tracing, evals, prompt management and cost monitoring.

**Q2. Why choose Langfuse over LangSmith?**

**A.** Self-hosting for data control, open-source, framework neutrality and no lock-in. LangSmith may offer tighter LangChain integration.

**Q3. What is a trace vs a span?**

**A.** A trace is one end-to-end request; spans are the steps inside it (retrieval, LLM call, tool call).

**Q4. How are scores used?**

**A.** Scores attach numbers or labels to traces (user thumbs, LLM-judge, human review). They drive dashboards, alerts and dataset building.

**Q5. How would you roll Langfuse out for 20 services safely?**

**A.** Standardise a tracing wrapper library, enforce PII masking, set sampling for high-volume paths, tag by service/env/version, use separate projects per environment, load-test the self-hosted stack, and add alerts on error rate, latency and cost. Ensure tracing failures never break requests (async batching, timeouts).

## [428. Langfuse Setup](../../ai-engineer-notes/15-observability/428-langfuse-setup.md)

**Q. Tricky interview question**

**Q**: "Tracing works locally but no traces appear from your short-lived Cloud Run job. Why?"

**A.** The SDK sends events in a background batch. If the process exits before the batch is sent, events are lost. Call `flush()` (or `shutdown()`) before exit, and keep a short flush interval for serverless. Also verify the env vars exist in the deployed environment and the container has outbound network access to the Langfuse host.

**Q1. What credentials does the Langfuse SDK need?**

**A.** A public key, a secret key and the host URL of your Langfuse instance.

**Q2. How do you verify the setup?**

**A.** Call `auth_check()`, send a smoke-test trace, and confirm it in the UI.

**Q3. Why separate projects per environment?**

**A.** Keeps dev noise out of prod dashboards, allows different retention and access control, and limits blast radius of leaked keys.

**Q4. What does `flush()` do?**

**A.** Forces the SDK to send queued events immediately; essential for scripts and serverless.

**Q5. How would you roll out Langfuse with zero risk to latency?**

**A.** Rely on async batching, set short timeouts, wrap tracing so failures are swallowed and logged, sample high-volume endpoints, and load-test before enabling in prod. Treat tracing as best effort: the request must succeed even if Langfuse is down.

## [429. Langfuse Tracing](../../ai-engineer-notes/15-observability/429-langfuse-tracing.md)

**Q. Tricky interview question**

**Q**: "Tracing is on, but p99 latency of your API increased by 200 ms after adding Langfuse. Why and how do you fix it?"

**A.** Langfuse SDK sends events in a background thread, so it should not block. Likely causes: (1) calling `flush()` inside the request path, (2) `capture_input/output` of huge documents (serialisation cost on the hot path), (3) synchronous custom exporter. Fix: flush only at shutdown, truncate/mask big payloads, use sampling (e.g. trace 10% of traffic, but 100% of errors), and keep the Langfuse host close to the app.

Q1 (Easy): What is the difference between a trace, a span and a generation?
A1: A trace is one end-to-end request. A span is one timed step inside it. A generation is a special span for an LLM call that also stores model, prompt, completion, token usage and cost.

Q2 (Easy): Why not just use print/logging?
A2: Logs are flat and unlinked. Traces keep parent-child structure, timings, tokens and cost per step, and let you search by user or session and replay the exact inputs.

Q3 (Medium): How do you trace a multi-turn chat conversation?
A3: Set the same `session_id` on every trace of that conversation. Langfuse groups them into a session view so you can read the whole dialogue and see where it went wrong.

Q4 (Medium): How do you control tracing cost and volume in production?
A4: Use sampling (`sample_rate`), always keep error traces, truncate large inputs, mask PII, set retention, and self-host Langfuse if data cannot leave your network.

Q5 (Hard): Design tracing for a RAG agent with parallel tool calls so that latency of each branch is visible.
A5: Wrap each tool and retrieval in its own `@observe` span. With async code the context is propagated through `contextvars`, so parallel `asyncio.gather` tasks become sibling spans under the same parent and the timeline shows overlap. For threads or queues, pass the trace context explicitly (trace_id / parent observation id), otherwise spans become orphan traces.

## [430. Langfuse Evaluation](../../ai-engineer-notes/15-observability/430-langfuse-evaluation.md)

**Q. Tricky interview question**

**Q**: "Your offline accuracy is 90% but users thumbs-down 30% of answers. What is wrong?"

**A.** The dataset does not represent production. Typical causes: golden set is clean and short while real inputs are messy (typos, Hindi/English mix, vague descriptions); exact-match metric ignores explanation quality; selection bias in feedback (unhappy users click more). Fix: sample real production traces into the dataset (with labels), add online scores, stratify metrics by segment, and track both offline and online numbers.

Q1 (Easy): What is a score in Langfuse?
A1: A named numeric, boolean or categorical value attached to a trace or observation, such as `exact_match=1` or `user_feedback=0`.

Q2 (Easy): What is a dataset?
A2: A versioned collection of inputs with optional expected outputs, used to run repeatable experiments.

Q3 (Medium): Offline vs online evaluation?
A3: Offline runs on a fixed dataset before release (regression testing). Online scores live traffic after release (drift, real user quality). You need both.

Q4 (Medium): When would you use LLM-as-judge instead of code evaluators?
A4: When quality is subjective or open-ended (explanation, tone, faithfulness). Use code evaluators when a ground truth exists (HS code equality) because they are free, fast and deterministic.

Q5 (Hard): How do you stop prompt regressions reaching production?
A5: Put the dataset run in CI: run the new prompt/model on the golden set, compute metrics, compare with the last accepted run, and fail the pipeline if any key metric drops beyond a tolerance. Add canary traffic and online scores after release, and keep adding failed production cases to the dataset.

## [431. Phoenix (Arize) Tracing](../../ai-engineer-notes/15-observability/431-phoenix-arize-tracing.md)

**Q. Tricky interview question**

**Q**: "You use Phoenix and also Datadog. Do you need two instrumentations?"

**A.** No. Both consume OpenTelemetry. Phoenix uses OpenInference semantic attributes (LLM-specific) on top of OTel. You can configure two span processors/exporters on the same tracer provider, sending the same spans to Phoenix (LLM-aware view) and to an OTel collector that forwards to Datadog (infrastructure view). Watch out for payload size and PII in prompt attributes going to the general APM.

Q1 (Easy): What is Phoenix?
A1: An open-source LLM observability and evaluation tool from Arize that accepts OpenTelemetry traces and shows them in a local UI.

Q2 (Easy): What is OpenInference?
A2: A set of semantic conventions and instrumentors that define LLM-specific span attributes (model name, token counts, retrieved documents) on top of OTel.

Q3 (Medium): Phoenix vs Langfuse?
A3: Phoenix is OTel-native, strong in notebooks, retrieval and embedding analysis. Langfuse has a richer production platform: prompt management, datasets, users/sessions, cost dashboards, and a hosted cloud. Many teams use Phoenix in dev and Langfuse in prod, or either with OTel.

Q4 (Medium): How do you add a custom span for a non-LLM step like HS code validation?
A4: Use `tracer.start_as_current_span("validate")`, set `openinference.span.kind` (e.g. TOOL or CHAIN), attach input/output attributes, and record exceptions.

Q5 (Hard): Spans from a Celery worker do not connect to the API request trace. Why?
A5: Context propagation is missing. Trace context lives in contextvars and does not cross process boundaries. Inject the W3C `traceparent` header into the task message with `propagate.inject` and extract it in the worker (`propagate.extract`) before starting spans.

## [432. OpenTelemetry for AI Apps](../../ai-engineer-notes/15-observability/432-opentelemetry-for-ai-apps.md)

**Q. Tricky interview question**

**Q**: "Your trace for a chat request breaks into two separate traces when the API calls a background worker. How do you keep one trace?"

**A.** Context is stored in `contextvars` and does not cross network or process boundaries. Serialize it with `propagate.inject(carrier)` (adds `traceparent`) into the HTTP header or queue message, then in the worker call `propagate.extract(carrier)` and start spans with that context. For `asyncio.create_task` inside one process, contextvars are copied automatically, so no extra work is needed.

Q1 (Easy): What are the three OTel signals?
A1: Traces (request flow), metrics (numeric aggregates over time), logs (event records). They can be correlated by trace_id.

Q2 (Easy): What is OTLP?
A2: OpenTelemetry Protocol, the standard wire format (HTTP or gRPC) for sending telemetry to a collector or backend.

Q3 (Medium): Why use an OTel Collector?
A3: It decouples apps from backends: apps send OTLP to the collector, which batches, filters PII, samples, and fans out to multiple vendors. Changing vendor needs only a collector config change.

Q4 (Medium): What are GenAI semantic conventions?
A4: Standard attribute names such as `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`. They make LLM spans portable across tools. (They are still evolving, so pin versions.)

Q5 (Hard): How would you sample traces for an LLM app where errors and slow requests matter most?
A5: Head sampling decides at the start, so it cannot know the outcome. Use tail sampling in the Collector: keep 100% of traces with errors or latency above threshold, and 5-10% of the rest. Cost: the collector must buffer spans until the trace completes.

## [433. AI Observability Metrics](../../ai-engineer-notes/15-observability/433-ai-observability-metrics.md)

**Q. Tricky interview question**

**Q**: "Error rate is 0.1%, p95 is 1.2 s, cost is flat, but customers complain. What is missing?"

**A.** Quality metrics. An LLM can return HTTP 200 with a wrong or hallucinated answer. You need output-level metrics: sampled accuracy vs human labels, groundedness/faithfulness scores, refusal rate, fallback rate, thumbs-down ratio, and per-segment breakdown (language, product category). Also check for silent changes: model version updated by provider, data drift in inputs.

Q1 (Easy): What is TTFT?
A1: Time To First Token: delay until the first streamed token arrives. It drives perceived speed in chat UIs.

Q2 (Easy): Why track input and output tokens separately?
A2: They have different prices (output is usually 3-5x more), and they point to different fixes (long context vs verbose answers).

Q3 (Medium): What is an SLO and an error budget in this context?
A3: SLO is a target, e.g. 99% of classifications under 3 s. Error budget is the allowed 1% failure; if burned too fast, stop feature releases and fix reliability.

Q4 (Medium): Why must metric labels be low-cardinality?
A4: Each unique label combination creates a time series. user_id or prompt text creates millions of series, breaking storage and queries. Put those on traces instead.

Q5 (Hard): Design the metric set for an agent that calls tools in a loop.
A5: Per-run: steps count histogram, total tokens, total cost, success rate, wall time. Per-tool: call count, latency, error rate. Safety: max-step-hit rate (runaway loops), repeated-identical-call rate. Quality: task success vs golden set. Alert on step count p99 and cost per run because loops cause cost explosions.

## [434. Cost Tracking per Request](../../ai-engineer-notes/15-observability/434-cost-tracking-per-request.md)

**Q. Tricky interview question**

**Q**: "Your computed cost is 20% lower than the provider invoice. Why?"

**A.** Common gaps: (1) retries and timeouts not logged, (2) streaming calls where usage was not requested (`stream_options={"include_usage": True}`), (3) hidden tokens such as reasoning tokens (billed as output) or tool/function definitions counted in input, (4) image/audio tokens, (5) embedding, moderation and eval-judge calls not tracked, (6) outdated price table, (7) calls from notebooks or other services using the same key. Reconcile daily by key/project and alert on drift above 5%.

Q1 (Easy): Where do I get token counts?
A1: From `response.usage` (`prompt_tokens`, `completion_tokens`). Use tiktoken only for estimates before the call.

Q2 (Easy): Why are output tokens priced higher?
A2: Generating each token requires a sequential forward pass, while input tokens are processed in parallel, so output costs more compute.

Q3 (Medium): How do you attribute cost to a user when an agent makes many calls?
A3: Put a request/run id and user id in a contextvar at the entry point; every LLM wrapper adds its cost to that context. Persist one ledger row per call plus a roll-up per request.

Q4 (Medium): How do you handle streaming?
A4: Pass `stream_options={"include_usage": True}`; the final chunk contains usage. Without it, estimate with tiktoken and mark the record as estimated.

Q5 (Hard): Design a multi-tenant chargeback system.
A5: Each call writes an immutable event (tenant, feature, model, tokens, price version) to a queue; a consumer aggregates into per-tenant daily tables. Use a price-version table so historical cost does not change when prices change. Enforce real-time soft quotas with Redis counters, reconcile nightly against provider usage APIs, and expose a dashboard plus invoices.

## [435. Latency Tracking](../../ai-engineer-notes/15-observability/435-latency-tracking.md)

**Q. Tricky interview question**

**Q**: "Latency doubles at 9 PM, but the LLM provider status page shows no issue and your per-call LLM time is unchanged. Where is the time going?"

**A.** Probably queueing/saturation in your own service: the event loop or worker pool is full, or you hit client connection-pool/semaphore limits and requests wait before the call starts. Measure queue time (time from request arrival to start of work) separately from service time. Check in-flight gauge, CPU/event-loop lag, connection pool size, and provider 429 retries with backoff, which add waiting that does not show up as LLM time.

Q1 (Easy): What is p95 latency?
A1: 95% of requests finish faster than this value; 5% are slower. It shows the tail experience.

Q2 (Easy): What is TTFT and why does it matter?
A2: Time to first token. With streaming, users judge speed by when text starts appearing.

Q3 (Medium): What increases LLM latency?
A3: Longer input (prefill), longer output (each token is sequential), larger models, provider load, cold start, and network distance. Output length is usually the biggest lever.

Q4 (Medium): How can you reduce latency without changing the model?
A4: Stream, cap `max_tokens`, shorten the prompt, cache results, run independent steps in parallel with `asyncio.gather`, reduce rerank candidates, use prompt caching, and place services near the provider region.

Q5 (Hard): How do you prove which step causes a p99 regression after a release?
A5: Compare per-step histograms before and after, using version labels, and look at traces of slowest requests (exemplars). Check whether the shift is in all requests (code or prompt change) or only a fraction (data-dependent, e.g. long documents). Reproduce with the golden set under load and bisect the change.

## [436. Error Tracking in AI Apps](../../ai-engineer-notes/15-observability/436-error-tracking-in-ai-apps.md)

**Q. Tricky interview question**

**Q**: "Error rate is near zero but 8% of users report wrong results. How do you track this?"

**A.** These are silent errors. Track via quality signals: schema and range validation (soft errors), confidence thresholds, self-consistency checks (second call or rule-based validator against the tariff table), user feedback/escalations, and sampled human or LLM-judge review linked to traces. Treat "low confidence", "validator disagrees" and "user corrected" as first-class error events with counters and alerts.

Q1 (Easy): Which errors should you retry?
A1: Transient ones: 429, 5xx, timeouts, connection errors. Not 400, 401, 403, 404 or content-policy failures.

Q2 (Easy): What is exponential backoff with jitter?
A2: Waiting 1s, 2s, 4s... between retries plus random jitter, so many clients do not retry at the same instant.

Q3 (Medium): What is a fallback and what are its risks?
A3: Switch to another model/provider when the primary fails. Risks: different output quality, format and cost, so validate outputs and log which model answered.

Q4 (Medium): How do you stop a retry storm?
A4: Cap attempts, use jitter, add a circuit breaker that opens after repeated failures, and respect `Retry-After` headers.

Q5 (Hard): Design error handling for an agent that calls 5 tools.
A5: Each tool returns a typed result or error. Retry transient errors inside the tool with limits, feed non-transient errors back to the model as observations once, cap total steps and cost per run, and use a circuit breaker per tool. If the run fails, return partial results with a clear status and keep the full trace for debugging.

## [437. Token Usage Monitoring](../../ai-engineer-notes/15-observability/437-token-usage-monitoring.md)

**Q. Tricky interview question**

**Q**: "Same prompt, same model, but billed input tokens are 30% higher than your tiktoken count. Why?"

**A.** Chat formatting adds overhead tokens per message and for the reply primer; function/tool definitions and the JSON schema for structured outputs are serialised into the prompt and billed; images count by size; frameworks add system text (LangChain agents add tool descriptions); and tiktoken may use the wrong encoding for the model. Use `response.usage` as the source of truth and tiktoken only for pre-call estimates, calibrating the offset.

Q1 (Easy): What are the two main token counters in usage?
A1: `prompt_tokens` (input) and `completion_tokens` (output); total is their sum.

Q2 (Easy): What does `finish_reason="length"` mean?
A2: Generation stopped because `max_tokens` (or context) was reached; the answer is incomplete.

Q3 (Medium): What are cached tokens?
A3: Input tokens served from the provider's prompt cache (repeated prefix). They are billed at a discount and processed faster. Monitor cache-hit ratio; keep static content at the start of the prompt.

Q4 (Medium): How do you set token alert thresholds?
A4: Use a baseline per feature (median, p95) and alert on relative change (for example +30% for an hour) plus absolute limits (80% of context window). Avoid one global threshold.

Q5 (Hard): How do you control tokens in a long-running agent?
A5: Budget per run (max steps, max total tokens), summarise or truncate tool outputs before they re-enter context, keep a scratchpad summary instead of full history, store large artifacts outside the prompt and pass references, and abort with a clear status when the budget is hit.

## [438. Model Performance Monitoring](../../ai-engineer-notes/15-observability/438-model-performance-monitoring.md)

**Q. Tricky interview question**

**Q**: "You have no ground-truth labels in production. How do you monitor accuracy?"

**A.** Use proxy signals plus sampling. Proxies: schema validity, validator/rule agreement (code exists in the tariff table), self-consistency (multiple samples agree), confidence calibration, retrieval score, user corrections and escalations. Then label a small stratified sample (humans or a calibrated LLM judge) to estimate true accuracy with confidence intervals, and use the proxies to decide which cases to sample. Track the correlation between proxies and true labels so you know when a proxy stops being reliable.

Q1 (Easy): What is a golden set?
A1: A fixed, human-verified set of inputs and expected outputs used to measure quality repeatedly.

Q2 (Easy): What is a regression?
A2: A drop in quality after a change (prompt, model, data, provider update).

Q3 (Medium): What is groundedness?
A3: Whether each claim in the answer is supported by the retrieved context. Low groundedness signals hallucination.

Q4 (Medium): Why pin model versions?
A4: Aliases can point to new snapshots; pinning makes behaviour reproducible, and you upgrade only after running evals.

Q5 (Hard): How would you detect a quality drop quickly when labels arrive slowly?
A5: Use leading indicators (validator disagreement, low-confidence rate, refusal rate, correction rate, judge scores on a small sample) with statistical process control such as CUSUM or a two-proportion test versus baseline. Lagging labels then confirm. Keep the golden canary running as a cheap, fast detector of provider changes.

## [439. Drift Detection](../../ai-engineer-notes/15-observability/439-drift-detection.md)

**Q. Tricky interview question**

**Q**: "Input drift is high, but accuracy on labelled samples is unchanged. Do you act?"

**A.** Not urgently, but investigate. Input drift is a risk signal, not proof of failure. The model may generalise well to the new inputs. Check segment-level accuracy (the new segment may have few labels), retrieval scores, and confidence for the drifted segment. Conversely, concept drift (rules change) can occur with NO input drift, so you need both input monitoring and label-based quality monitoring.

Q1 (Easy): What is data drift?
A1: A change in the distribution of input data over time compared with the data you built or tested on.

Q2 (Easy): What is concept drift?
A2: The relationship between input and correct output changes, for example the tariff schedule is revised and the same product now has a different code.

Q3 (Medium): What is PSI and what thresholds are common?
A3: Population Stability Index measures how much a distribution shifted. Rule of thumb: below 0.1 stable, 0.1 to 0.25 moderate, above 0.25 significant.

Q4 (Medium): How do you monitor drift for free-text inputs?
A4: Track simple stats (length, language, vocabulary), cluster embeddings and watch cluster proportions, measure centroid distance, and watch the rate of queries with low retrieval scores or "unknown" intents.

Q5 (Hard): How do you distinguish model drift from data drift when accuracy drops?
A5: Replay a fixed golden set on the current model: if it still scores the same, the model is stable and the inputs/knowledge changed (data/concept drift). If the golden set score drops with no input change, the provider model changed. Also run the old pinned model on current traffic for comparison.

## [440. AI Observability Best Practices](../../ai-engineer-notes/15-observability/440-ai-observability-best-practices.md)

**Q. Tricky interview question**

**Q**: "All your dashboards are green (no errors, normal latency), yet users say answers got worse this week. What do you do?"

**A.** Green infrastructure metrics do not measure answer quality. Check quality signals: user feedback rate, LLM-judge scores on sampled traces, and eval on a fixed golden set. Compare traces by `prompt_version`, `model`, retrieval index version and data source. Likely culprits: a prompt or model version change, a stale or re-indexed vector store, upstream data drift, or a silent provider model update. Add quality alerts, pin model versions, and run the golden set in CI and on a schedule.

**Q1. What are the minimum fields to log per LLM call?**

**A.** Trace id, model, prompt version, input/output (redacted), tokens in/out, cost, latency, status/error, user or tenant id.

**Q2. Why track p95 and p99 latency, not just average?**

**A.** Averages hide slow tail requests that users feel; LLM latency has long tails.

**Q3. What is sampling and when to use it?**

**A.** Keeping only a fraction of traces to control cost and storage, while always keeping errors and flagged requests.

**Q4. How do you detect quality drift without human labels on everything?**

**A.** Sample traces for LLM-as-judge or rule checks, collect implicit user signals, and run a golden dataset regularly; alert on score drops.

**Q5. Design observability for a multi-tenant RAG API.**

**A.** One trace per request with spans for retrieval, rerank and generation. Tag tenant, plan, prompt/model/index versions. Per-tenant cost and rate dashboards with budgets and alerts. PII redaction at ingestion, tenant-scoped access to traces. Retrieval metrics (hit rate, empty results), faithfulness scores on samples, user feedback loop, and CI evals using exported failures. Trace failures never block requests.
