# Crewai Complete Q&A

## Important scenario Q&A

**Q. A CrewAI reviewer receives malformed output from the researcher. What contains the failure?**

**A.** Validate at the handoff and route invalid results to bounded retry or review. Verify no submission happens.

## [71. CrewAI — Architecture Deep](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/071-crewai-architecture-deep.md)

**Q. Tricky interview question**

Your crew has 3 tasks but the final answer ignores the first task's data. Where do you look?

**A.** First check `Task.context`. In sequential mode earlier outputs flow into later tasks by default, but if someone set `context=[]` that link is cut (we observed the earlier output was absent from the prompt with `context=[]` and present without it). Second, inspect `result.tasks_output` to confirm task 1 produced real data. Third, check `expected_output` of task 1: a vague contract gives vague data. Finally log the prompt the LLM saw (via `step_callback` or tracing) rather than guessing.

**Q1. [Easy] What are the main building blocks of CrewAI?**

**A.** Agent (role/goal/backstory/tools), Task (description/expected_output/agent), Crew (agents+tasks+process), and Process (sequential or hierarchical). `kickoff()` runs it.

**Q2. [Medium] What does `kickoff(inputs=...)` do?**

**A.** It interpolates `{placeholders}` in agent and task text with the inputs dict and starts execution, returning a `CrewOutput`.

**Q3. [Hard] Sequential vs hierarchical process?**

**A.** Sequential runs tasks in list order, each with its own agent. Hierarchical adds a manager (`manager_llm` or `manager_agent`) that delegates tasks to workers; it costs extra LLM calls for the manager's planning and review.

**Q4. [Hard] How do you stop a crew burning tokens?**

**A.** Set `max_iter` per agent, `max_execution_time`, `max_rpm`, keep descriptions tight, use cheaper models for simple agents, and read `token_usage` after runs.

**Q5. [System Design] Design a CrewAI service for 50 req/sec.**

**A.** Stateless FastAPI workers, a crew factory per request, `kickoff_async`, a queue for long runs, per-request timeouts, rate limit on LLM provider (`max_rpm`), tracing, result store keyed by job id, and a model tier router.

## [72. CrewAI vs LangGraph vs SDK](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/072-crewai-vs-langgraph-vs-sdk.md)

**Q. Tricky interview question**

The CTO asks: 'Why not just use one framework for everything?'

**A.** You can, but fit matters. A single framework avoids a mixed stack, yet CrewAI's declarative style hides control flow you may later need (cycles, resumable state), while LangGraph's explicitness is boilerplate for a 2-step pipeline. A pragmatic answer: standardise on tools via MCP/OpenAPI so they are framework-neutral, pick LangGraph for stateful core flows, allow CrewAI for quick role-based pipelines, and review quarterly because all three change fast.

**Q1. [Easy] One-line difference between CrewAI and LangGraph?**

**A.** CrewAI: declare agents/tasks and let the process run them. LangGraph: you draw the graph and own the state and control flow.

**Q2. [Medium] When would you pick the OpenAI Agents SDK?**

**A.** One or a few agents with function tools, handoffs, guardrails and tracing, mostly on OpenAI models, with minimal framework overhead.

**Q3. [Hard] How do you add human approval in CrewAI vs LangGraph?**

**A.** CrewAI: `human_input=True` on a Task prompts a human for feedback on that task. LangGraph: interrupt before/after a node with a checkpointer, resume later with the stored state. LangGraph is stronger for async approvals.

**Q4. [Hard] Which is cheapest in tokens?**

**A.** None inherently. Cost depends on prompts, number of LLM calls and model. CrewAI hierarchical adds manager calls; LangGraph lets you skip LLM calls on deterministic nodes. Measure.

**Q5. [System Design] Design a platform supporting all three frameworks.**

**A.** Shared tool layer (MCP/HTTP), common LLM gateway with rate limits and logging, a thin `run(workflow, input)` API, uniform tracing/IDs, per-framework adapters, and a benchmark harness using fixed prompts.

## [73. Agent — Complete Guide](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/073-agent-complete-guide.md)

**Q. Tricky interview question**

An agent keeps calling the same tool with the same arguments. Why and how do you fix it?

**A.** Usually the tool result is unhelpful (e.g. 'unknown' or an error) and the prompt gives no instruction on what to do next, so the ReAct loop repeats. CrewAI also caches identical tool calls by default (`cache=True`), so the repeated call returns instantly but does not change the situation. Fix: make tool errors descriptive, add backstory rules ('if unknown, stop and say unknown'), lower `max_iter`, and use a task guardrail to reject non-answers.

**Q1. [Easy] Which three fields define an agent's persona?**

**A.** `role`, `goal` and `backstory`.

**Q2. [Medium] What is the default `max_iter` and what happens at the limit?**

**A.** 25. At the limit the agent is asked to produce its best final answer; in our offline run with `max_iter=1` the agent made 2 LLM calls (one tool step plus the forced final answer).

**Q3. [Hard] `allow_delegation` default and effect?**

**A.** False. When True the agent gets tools to ask/delegate to other crew agents, which adds LLM calls and unpredictability.

**Q4. [Hard] Agent vs Task `tools`?**

**A.** Agent tools are available on all of that agent's tasks; `Task.tools` scopes tools to one task (check the current docs on whether they replace or add to the agent's tools), so you can limit exposure per task.

**Q5. [System Design] Many users, each with different tool permissions. Design?**

**A.** Build the agent per request from a factory that selects tools by the caller's role, pass user context via inputs, enforce authorisation inside tool code (never trust the LLM), cap iterations and time, and log tool calls for audit.

## [74. Agent role + goal + backstory](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/074-agent-role-goal-backstory.md)

**Q. Tricky interview question**

Does a better backstory always improve accuracy?

**A.** No. Persona text nudges style and boundaries but cannot add knowledge the model lacks, and it is resent on every iteration, so long backstories cost tokens and can dilute instructions. For factual accuracy use tools or retrieval; use the backstory for rules ('answer unknown if tool returns unknown'), then verify with a small eval set rather than intuition.

**Q1. [Easy] What do role, goal, backstory mean?**

**A.** Job title, objective, and background/behaviour rules that together form the agent's system prompt.

**Q2. [Medium] How do placeholders work?**

**A.** Write `{country}` in the fields; `crew.kickoff(inputs={'country': 'India'})` replaces them before execution.

**Q3. [Hard] Why is persona text a security concern?**

**A.** It sits in the system prompt; interpolating untrusted input there enables prompt injection with high privilege. Allow-list and validate inputs.

**Q4. [Hard] How do you test persona changes?**

**A.** Fix a dataset of tasks, run before/after with the same model and temperature, compare accuracy, refusal behaviour and token use.

**Q5. [System Design] One agent definition for 20 country teams?**

**A.** Template role/goal/backstory with `{country}`, load per-country rules from config, validate the country against a registry, build the agent per request, and version the template.

## [75. Agent tools](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/075-agent-tools.md)

**Q. Tricky interview question**

Your tool has side effects (sends an email). The agent calls it twice. Why and how do you prevent duplicates?

**A.** Agents retry on ambiguity, and CrewAI's cache only helps identical read-only calls conceptually; a side-effecting tool must not rely on it. Make the tool idempotent (idempotency key such as hash of recipient+subject), return a clear 'already sent' observation, require confirmation (`human_input`) for destructive actions, and log every call. Also reduce `max_iter` so a confused loop cannot repeat many times.

**Q1. [Easy] Two ways to define a CrewAI tool?**

**A.** `@tool("name")` on a function with type hints and docstring, or subclass `BaseTool` with `name`, `description`, `args_schema` and `_run`.

**Q2. [Medium] Why use `args_schema`?**

**A.** It documents and validates arguments with Pydantic so malformed LLM calls fail early with a clear error.

**Q3. [Hard] Agent-level vs task-level tools?**

**A.** Agent-level tools are available on all its tasks; task-level scopes tools to one task (verify replace-vs-extend in the docs for your version).

**Q4. [Hard] How to keep tool output from blowing up context?**

**A.** Truncate/summarise in the tool, return IDs plus short fields, paginate, and rely on `respect_context_window` as a safety net, not a design.

**Q5. [System Design] Expose 30 internal APIs as tools safely?**

**A.** Group into MCP/tool servers per domain, per-agent allow-lists, auth done server-side with the caller's identity, timeouts and rate limits, audit logs, read vs write separation with human approval for writes.

## [76. Agent llm config](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/076-agent-llm-config.md)

**Q. Tricky interview question**

The same crew gives different answers each run even at temperature 0. Why?

**A.** Temperature 0 reduces but does not guarantee determinism: providers may batch, update models, or use non-deterministic kernels, and tool outputs or ordering can differ. Also each ReAct step conditions on prior text, so small differences compound. For stability: pin the model version, use structured outputs (`output_pydantic`) with guardrails, cache tool results, and test with an eval set that tolerates minor wording changes.

**Q1. [Easy] Two ways to set an agent's model?**

**A.** A string like `llm="gpt-4o-mini"` or an `LLM(model=..., temperature=...)` object.

**Q2. [Medium] What is `function_calling_llm`?**

**A.** An optional separate LLM used to handle tool-calling; it lets a cheaper model format calls while the main LLM reasons.

**Q3. [Hard] How do you control cost with llm config?**

**A.** Cheaper models for simple agents, `max_tokens`, low temperature to avoid rambling, smaller `max_iter`, and fewer tools.

**Q4. [Hard] How do you test crews without a paid model?**

**A.** Subclass `BaseLLM` returning scripted replies (we used this) or use provider mocks; assert on prompts seen and outputs.

**Q5. [System Design] Multi-provider failover?**

**A.** Gateway or per-request tiers with retries and circuit breakers, same prompts tested on both providers, log model id per run, budget alarms, and an eval gate before changing defaults.

## [77. Agent memory config](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/077-agent-memory-config.md)

**Q. Tricky interview question**

Users complain the agent 'remembers' wrong or outdated duty rates. What is happening and how do you fix it?

**A.** Semantic memory returns similar items, not necessarily current ones; an old rate can outrank new data if it matches the query better. Fixes: store effective dates and sources, weight recency (the Memory object exposes `recency_weight`/`recency_half_life_days`), prefer tool lookups for volatile facts, expire or overwrite superseded entries, and add a guardrail that requires a fresh tool call for rates.

**Q1. [Easy] What does `memory=True` do?**

**A.** Enables CrewAI memory so the agent/crew can store and recall information across tasks and runs.

**Q2. [Medium] What extra resources does memory need?**

**A.** An embedding model (and API key or local embedder) plus a storage backend; also extra LLM calls for extracting/consolidating facts.

**Q3. [Hard] Memory vs context between tasks?**

**A.** Context passes specific task outputs within one run; memory persists and retrieves semantically across runs.

**Q4. [Hard] How do you stop PII leaking via memory?**

**A.** Don't store PII, redact before storing, scope per tenant, set retention, encrypt storage, and test cross-tenant recall.

**Q5. [System Design] Memory for a multi-tenant agent product?**

**A.** Per-tenant namespaces/scopes, central embedder service, TTL and deletion API (GDPR), store provenance, background consolidation, and evals measuring recall precision.

## [78. Agent max_iter](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/078-agent-max-iter.md)

**Q. Tricky interview question**

You lowered `max_iter` to 3 and accuracy dropped. Is the cap wrong?

**A.** Not necessarily. First read the traces: if the agent legitimately needs 5 tool calls, 3 is too low and you either raise it or redesign (one tool that does the whole lookup, better descriptions, fewer retries). If it wastes iterations on tool errors, fix the tool messages instead. The cap is a safety net, not a tuning knob for quality; measure the distribution of steps used (via `step_callback`) and set the cap near the 95th percentile with a guardrail on top.

**Q1. [Easy] Default `max_iter`?**

**A.** 25.

**Q2. [Medium] What happens when the limit is hit?**

**A.** CrewAI prompts the agent to give its best final answer so the run completes instead of failing (we saw 2 LLM calls with `max_iter=1`).

**Q3. [Hard] `max_iter` vs `max_execution_time`?**

**A.** `max_iter` bounds the number of loop iterations; `max_execution_time` bounds seconds. Use both: slow tools can hurt even with few iterations.

**Q4. [Hard] How to choose a value?**

**A.** Log steps per task in staging, choose near the 95th percentile plus buffer, and alert when runs hit the cap.

**Q5. [System Design] Prevent runaway cost across a fleet?**

**A.** Per-agent caps, `max_rpm`, per-request token budgets, circuit breaker on repeated cap hits, queue with timeouts, and dashboards on steps/tokens per task.

## [79. Agent verbose](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/079-agent-verbose.md)

**Q. Tricky interview question**

In production an answer was wrong and nothing was logged because verbose was off. How do you debug after the fact?

**A.** You need observability designed up front: per-request IDs, `step_callback` and task callbacks writing structured events (step type, tool name, duration, token counts) to your log store, optional full-trace capture behind a sampling flag with redaction, and tracing integrations. Then replay: re-run the same inputs against the offline fake or a recorded response to reproduce. Debugging by flipping verbose on in prod is slow and risky.

**Q1. [Easy] What does `verbose=True` do?**

**A.** Prints the agent/crew's reasoning, tool calls and results to the terminal.

**Q2. [Medium] Agent verbose vs Crew verbose?**

**A.** Both flags exist; Crew-level shows crew/task progress, agent-level shows each agent's thinking and tool use. Set both when debugging.

**Q3. [Hard] What replaces verbose in production?**

**A.** `step_callback` and task `callback` hooks, standard logging with request IDs, and a tracing backend.

**Q4. [Hard] Why not log full prompts?**

**A.** They may contain PII/secrets and are large; log metadata, sample and redact.

**Q5. [System Design] Observability for a crew service?**

**A.** Per-request trace ID through FastAPI middleware, event hooks per step/task, metrics (steps, tokens, latency, cap hits), error taxonomy, sampled redacted traces, dashboards and alerts.

## [80. Task — Complete Guide](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/080-task-complete-guide.md)

**Q. Tricky interview question**

Your task's `output_pydantic` is None sometimes. What do you do?

**A.** Treat it as expected failure. Read `TaskOutput.raw` to see what the model returned (prose around JSON, trailing text, wrong types). Tighten `expected_output` with an explicit JSON example, lower temperature, add a guardrail returning `(False, 'Return only valid JSON with hs_code and duty_percent')` so CrewAI retries with that feedback (up to `guardrail_max_retries`), and in your API return 502 with a clear message when it is still None. Log failures to improve prompts.

**Q1. [Easy] Which fields are required on a Task?**

**A.** `description` and `expected_output`; in sequential mode also an `agent`.

**Q2. [Medium] What does `context` do?**

**A.** Lists upstream tasks whose outputs are fed to this task. Without `context`, sequential tasks still receive previous outputs; `context=[]` disables that (observed).

**Q3. [Hard] How does a guardrail work?**

**A.** A function `(TaskOutput) -> (bool, result_or_error)`. On False the error text is sent back to the agent and the task retries up to `guardrail_max_retries` (default 3).

**Q4. [Hard] `async_execution` pitfalls?**

**A.** Parallel tasks need separate agents, a later task with `context` waits for them, and error handling must tolerate partial failure.

**Q5. [System Design] Design a validated multi-step document pipeline?**

**A.** Tasks with Pydantic outputs, guardrails per step, context links, per-task callbacks for metrics, idempotent job IDs, retries with backoff, human_input only for risky steps, and result persistence.

## [81. Task description](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/081-task-description.md)

**Q. Tricky interview question**

Two tasks have almost the same description but behave differently. Why?

**A.** Differences usually come from agent persona, tools, `context` and `expected_output` rather than description alone. The prompt is persona + description + expected_output + context + tool schemas. Compare the full prompts the model received (use a fake LLM that records `messages`, or tracing) and diff them; also check temperature and model. Then move shared rules into a single constant to avoid drift.

**Q1. [Easy] What is `description`?**

**A.** The task's instruction text, supporting `{placeholders}` from kickoff inputs.

**Q2. [Medium] What belongs in a good description?**

**A.** Goal, input values, allowed tools, constraints, edge-case handling and scope limits.

**Q3. [Hard] How do you stop prompt injection via descriptions?**

**A.** Fixed templates, validated inputs, allow-lists, treat user text as data, and keep tools authorised server-side.

**Q4. [Hard] How to test a description change?**

**A.** Run a fixed eval set with the same model and temperature before/after; compare accuracy, tokens and iterations.

**Q5. [System Design] Manage 100 task templates across teams?**

**A.** Store in versioned config/repo, schema for placeholders, CI eval per change, ownership, and a registry with deprecation.

## [82. Task expected_output](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/082-task-expected-output.md)

**Q. Tricky interview question**

The model returns the right JSON wrapped in markdown fences. What do you do?

**A.** That is a typical parse failure source. Say 'return only raw JSON, no markdown' in `expected_output`, supply a tiny example, use `output_pydantic` (CrewAI tries to convert), add a guardrail that returns `(False, 'Return only raw JSON')` to trigger a corrective retry, and consider the provider's native structured-output mode if available. Keep a counter of parse failures to decide when the prompt needs rework.

**Q1. [Easy] Is `expected_output` optional?**

**A.** No, a Task requires `description` and `expected_output`.

**Q2. [Medium] `expected_output` vs `output_pydantic`?**

**A.** The first is natural-language guidance in the prompt; the second parses and validates the result into a model.

**Q3. [Hard] How do you make outputs reliable?**

**A.** Precise format with example, Pydantic model, guardrail with corrective messages, low temperature, and handling of `None`.

**Q4. [Hard] Why align with FastAPI `response_model`?**

**A.** One schema for generation and API response gives validation, documentation and consistency.

**Q5. [System Design] Versioned output schemas for many consumers?**

**A.** Schema registry, versioned Pydantic models, backward-compatible additions, contract tests, and adapters per consumer.

## [83. Task agent assignment](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/083-task-agent-assignment.md)

**Q. Tricky interview question**

Hierarchical crew keeps giving tasks to the wrong worker. What do you check?

**A.** The manager routes using each worker's role/goal/backstory, so look there first: overlapping or vague roles confuse it. Make roles distinct, put tool-specific hints in goals, reduce worker count, and give the manager a stronger model. If routing is actually deterministic (task type -> agent), switch to sequential with explicit `agent=` or route in your own code before the crew; it is cheaper and predictable.

**Q1. [Easy] How do you assign a task to an agent?**

**A.** `Task(agent=my_agent, ...)`.

**Q2. [Medium] When can `agent` be omitted?**

**A.** In hierarchical process where the manager assigns; in sequential mode CrewAI raises a validation error.

**Q3. [Hard] Cost of hierarchical?**

**A.** Extra manager LLM calls for planning, delegation and review, plus larger prompts; variance in routing.

**Q4. [Hard] Sequential vs routing in code?**

**A.** If the router is a simple rule, do it in code and keep crews sequential: deterministic and cheaper.

**Q5. [System Design] Design a pool of specialist agents for 10 task types?**

**A.** Registry mapping task type -> agent factory, per-agent tool allow-lists, deterministic router with LLM fallback, agents built per request, metrics per agent, and evals for misrouting.

## [84. Task context](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/084-task-context.md)

**Q. Tricky interview question**

The final brief omits information from the first task even though context is set. Debug it.

**A.** Check in order: (1) was the first task's output actually produced (`result.tasks_output[0]`); (2) is it in the prompt (log messages with a recording fake LLM or tracing); (3) did truncation occur due to context window limits (`respect_context_window=True` summarises when overflowing) and drop details; (4) is `expected_output` of the last task asking for it; (5) did an upstream async task fail silently. Fix by shrinking upstream outputs to structured essentials instead of long prose.

**Q1. [Easy] What is `context` for?**

**A.** To feed outputs of selected tasks into this task as input.

**Q2. [Medium] Does a sequential task see the previous output without `context`?**

**A.** Yes by default (we observed it in the prompt); `context=[]` stops it.

**Q3. [Hard] How does `async_execution` interact with context?**

**A.** Async upstream tasks run concurrently; a downstream task listing them in `context` waits for all of them. Each concurrent task needs its own agent.

**Q4. [Hard] How do you control token cost of context?**

**A.** Make upstream outputs short and structured, pass only needed tasks, summarise, and use cheaper models for intermediate tasks.

**Q5. [System Design] Design a fan-out/fan-in research crew for 8 sources?**

**A.** 8 collector tasks (async, separate agents, timeouts), a merge task with context=[all], partial-failure policy, dedup guardrail, token budget per collector, and result schema.

## [85. Task output_file](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/085-task-output-file.md)

**Q. Tricky interview question**

Your tariff API writes `report.md` using `output_file`. Under load users complain that they receive another customer's report. Why, and how do you fix it?

**A.** A fixed `output_file` is shared global state. Two concurrent `kickoff` calls write the same path, and a reader may read the file after the other request overwrote it. Fix: unique path per request (UUID in file name), return `result.raw` from memory instead of re-reading the file, and treat the file as an audit artifact only. Also build the Crew per request. Do not rely on a lock, it hides the problem and kills throughput. For multi-tenant data add a tenant folder and access control, because `output_file` has no authorisation.

**Q1. [Easy] What does `output_file` do?**

**A.** It writes the task's output to a file when the task completes.

**Q2. [Medium] Can the path use input variables?**

**A.** Yes. `{item}` in `output_file` is filled from `kickoff(inputs=...)` (confirmed by running 1.15.41).

**Q3. [Hard] What happens with an absolute path or `..`?**

**A.** In 1.15.41 a leading slash is stripped so it becomes relative to the working directory, and `..` raises "Path traversal attempts are not allowed". Re-check on upgrade.

**Q4. [Hard] If the task has `output_pydantic`, what is in the file?**

**A.** The JSON of the model (my run showed `{"item":"steel","rate":10.0}`), not free text.

**Q5. [System Design] Design report generation for 1000 concurrent users.**

**A.** FastAPI accepts the request, returns a job id, and pushes to a queue. Workers run `akickoff` with a per-job crew and unique `output_file` on shared storage or local disk then upload to object storage. Return `result.raw` and a signed URL. Add timeouts, `max_iter`, retries with backoff, and a cleanup job for old files.

## [86. Task callback](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/086-task-callback.md)

**Q. Tricky interview question**

A callback on Task 2 sends the report by email. Sometimes the customer gets two emails. Why?

**A.** Retries. If a guardrail fails, or the whole crew is retried by your API layer or a queue (at-least-once delivery), the task runs again and the callback fires again. A callback is a notification of an attempt, not an exactly-once guarantee. Fix with an idempotency key (request id + task name) stored before sending, and send the email from the final successful path of your own code if exactly-once matters.

**Q1. [Easy] What argument does a task callback receive?**

**A.** A `TaskOutput` (raw text, optional pydantic/json, the agent, summary).

**Q2. [Medium] Task callback vs `Crew(task_callback)` vs `step_callback`?**

**A.** Task callback: one task, once at finish. Crew `task_callback`: every task finish. `step_callback`: every agent step (tool result, agent action) - in my run it saw `ToolResult` and `AgentAction` objects.

**Q3. [Hard] How do you keep callback state per request in FastAPI?**

**A.** Build the crew and a closure callback inside the request handler; never share a module-level list.

**Q4. [Hard] Can a callback change the task output?**

**A.** Treat it as read-only observation. To validate or modify output use `guardrail` (it can reject and trigger a retry).

**Q5. [System Design] Stream progress ("step 2 of 5 done") to a browser.**

**A.** Each task callback puts an event into an `asyncio.Queue` (or Redis stream) keyed by job id. A SSE/websocket endpoint reads that queue. The crew runs with `akickoff` in a background task. Add heartbeat, timeout and a final "done" event with token usage.

## [87. Task async_execution](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/087-task-async-execution.md)

**Q. Tricky interview question**

You mark all tasks `async_execution=True` for speed and the crew will not even start. Why, and what is the right design?

**A.** A crew must end with at most one async task. More important: tasks that depend on earlier outputs must wait. Make independent research tasks async, then end with one synchronous aggregation task that has `context=[...]` of all of them. Also check that parallel tool calls are thread-safe (shared HTTP clients, DB sessions) and that rate limits allow it.

**Q1. [Easy] What does `async_execution=True` do?**

**A.** Runs that task in the background so the crew can start the next task.

**Q2. [Medium] How does a later task use the async results?**

**A.** Through `context=[task_a, task_b]`; CrewAI waits for them.

**Q3. [Hard] Difference between `async_execution` and `akickoff`?**

**A.** `async_execution` parallelises tasks inside one crew. `akickoff`/`kickoff_async` lets your async program await a whole crew without blocking the event loop.

**Q4. [Hard] What are the risks of parallel tasks?**

**A.** Rate limits, non-thread-safe tools, nondeterministic ordering of logs/callbacks, harder debugging, bigger burst of cost.

**Q5. [System Design] Run 50 product lookups per request.**

**A.** Do not put 50 tasks in one crew. Fan out with `asyncio.Semaphore(5)` and one small crew per item (`akickoff`), collect with `gather(return_exceptions=True)`, cache by item, and return partial results with per-item errors.

## [88. Crew — Complete Guide](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/088-crew-complete-guide.md)

**Q. Tricky interview question**

Your crew takes 40 s and the HTTP gateway times out at 30 s. The client retries and you pay twice. Redesign.

**A.** Make the endpoint asynchronous at the product level: return `202 + job_id` immediately, run `akickoff` in a worker, store the result, and let the client poll or subscribe. Add idempotency key so retries return the same job. Add `max_iter`, per-task timeout (`asyncio.wait_for`) and cache identical inputs. Making the crew faster (parallel tasks, smaller model) is a bonus, not the fix.

**Q1. [Easy] What are the required parts of a Crew?**

**A.** `agents` and `tasks` (plus a `process`, default sequential).

**Q2. [Medium] `kickoff` vs `kickoff_for_each` vs `akickoff`?**

**A.** One run / one run per input dict / awaitable run for asyncio apps.

**Q3. [Hard] Where do you put cross-cutting logic?**

**A.** `before_kickoff_callbacks` (input cleaning, auth checks), `after_kickoff_callbacks` (post-process), `task_callback`/`step_callback` (observability), `max_rpm` (throttling).

**Q4. [Hard] Is a Crew thread-safe and reusable?**

**A.** Do not assume so; build per request. Agents and tasks keep runtime state (output, retries).

**Q5. [System Design] Multi-tenant tariff service on CrewAI.**

**A.** API gateway -> queue -> worker pool, each worker builds a crew per job with tenant-specific tools/credentials; tenant-scoped memory/storage; per-tenant rate limits and token budgets from `token_usage`; tracing; DLQ for failures.

## [89. Crew process types](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/089-crew-process-types.md)

**Q. Tricky interview question**

Your hierarchical crew produces good answers but costs 3x the sequential one and sometimes loops. Why and what do you do?

**A.** The manager adds LLM calls for planning, delegation and review, and every delegated sub-task repeats context. Loops happen when the manager keeps re-delegating. Fix: put hard `max_iter`, specify clear `expected_output` so the manager can accept results, reduce the worker pool, move the predictable part to a sequential sub-crew, and only keep hierarchical for the truly open-ended top level. Measure `token_usage` before and after.

**Q1. [Easy] Name the process types.**

**A.** `sequential` and `hierarchical`.

**Q2. [Medium] What does hierarchical require?**

**A.** `manager_llm` or `manager_agent`.

**Q3. [Hard] When would you choose sequential over hierarchical?**

**A.** Known steps, cost/latency sensitive, need reproducibility and easy debugging.

**Q4. [Hard] How do you get branching logic that CrewAI processes do not offer?**

**A.** Use CrewAI Flows (separate topic) or put the branching in your own Python and call different crews, or use LangGraph for graph control.

**Q5. [System Design] Design an agent that handles both simple and complex tariff questions.**

**A.** Classify the question first (cheap model). Simple -> sequential 2-task crew. Complex -> hierarchical crew with manager. Log tokens per route, set budget limits, fall back to human review when the manager exceeds iterations.

## [90. Sequential Process](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/090-sequential-process.md)

**Q. Tricky interview question**

Task 3 writes a note that contradicts the duty rate fetched in Task 2. Prompts look fine. What is the likely bug?

**A.** Task 3 had `context=[t1]` only, so Task 2's output never reached it (explicit context replaces the default previous-output context). The writer guessed. Fix: `context=[t1, t2]`. Also add a guardrail or structured output (`output_pydantic`) so the rate is a typed field, and add a test that prints the prompt of each task to confirm what context was sent.

**Q1. [Easy] In what order do tasks run in sequential mode?**

**A.** The order of the `tasks` list.

**Q2. [Medium] How does Task 2 get Task 1's output?**

**A.** By default as context; or explicitly with `context=[t1]`.

**Q3. [Hard] What happens if a task has explicit context?**

**A.** Only those tasks' outputs are passed (confirmed by prompt inspection in 1.15.41).

**Q4. [Hard] How do you run two independent steps faster inside a sequential crew?**

**A.** `async_execution=True` on both, then a synchronous task with `context=[both]`.

**Q5. [System Design] Add retries and resume to a 6-step pipeline.**

**A.** Wrap each step in a typed output (`output_pydantic`), persist after each task callback, use idempotency keys, and on retry skip steps already stored (or split into separate crews per stage); add timeouts and a dead-letter queue.

## [91. Hierarchical Process](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/091-hierarchical-process.md)

**Q. Tricky interview question**

A hierarchical crew sometimes returns an answer that no worker produced. Why?

**A.** The manager is an LLM and may answer from its own knowledge instead of delegating (in my offline test the manager returned its own final text after the worker reply). If you require grounded facts, make the manager's goal say it must delegate for facts, give workers tools (search, DB), require citations in `expected_output`, add a guardrail that checks for a source field, and log which tool calls happened (via `step_callback`). If correctness is critical, use a sequential pipeline where tool use is guaranteed.

**Q1. [Easy] What do you need for hierarchical?**

**A.** `process=Process.hierarchical` plus `manager_llm` or `manager_agent`.

**Q2. [Medium] `manager_llm` vs `manager_agent`?**

**A.** `manager_llm` lets CrewAI build a default manager; `manager_agent` gives your own role/goal/backstory/tools.

**Q3. [Hard] How does the manager actually delegate?**

**A.** Through built-in tools such as "Delegate work to coworker" and "Ask question to coworker", where the manager names the coworker role, task and context.

**Q4. [Hard] Why can it cost more?**

**A.** Extra manager calls for planning, delegation and review, plus context repeated in each delegated prompt.

**Q5. [System Design] Make a hierarchical crew safe for production.**

**A.** Per-request crew, iteration caps, timeout, token budget alarm, tool allow-lists per worker, structured final output, guardrails, tracing of delegation steps, fallback to sequential or human review.

## [92. Crew memory](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/092-crew-memory.md)

**Q. Tricky interview question**

After enabling memory the agent started giving an old, wrong HS code. How do you debug and fix it?

**A.** Memory recalled a stale fact. Inspect with `recall(...)` and `list_records(scope)`, find the wrong record, then `update()` or `forget()` it. Lower reliance on old items via recency weight/half-life, mark corrections with higher importance, store the source and date in metadata, and make the task's `expected_output` require the agent to check the current tariff tool and prefer it over memory. Memory is a hint, not ground truth.

**Q1. [Easy] How do you turn memory on?**

**A.** `Crew(memory=True)` or pass a `Memory(...)` instance.

**Q2. [Medium] What does recall score depend on?**

**A.** Semantic similarity, recency and importance, with weights 0.5/0.3/0.2 by default.

**Q3. [Hard] What LLM calls does memory make?**

**A.** Analysis/extraction on save (scope, categories, importance) and optional deep-recall exploration, so memory adds tokens beyond the tasks.

**Q4. [Hard] How do you isolate tenants?**

**A.** Scopes (`/tenant/<id>`), plus `root_scope`, `private` records and `read_only` where needed; validate ids.

**Q5. [System Design] Memory for 10,000 customers.**

**A.** Shared vector store (not local disk) with per-tenant scope, async writes (`drain_writes` on shutdown), TTL/cleanup, PII redaction before saving, evaluation set to catch stale facts, cost dashboard for extraction tokens.

## [093. Crew tools](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/093-crew-tools.md)

**Q. How do you verify least privilege?**

**A.** Capture calls in a fake tool and assert the analyst can perform lookups only. Test a denied operation as well as the intended path.

[CrewAI documentation](https://docs.crewai.com/en/concepts/agents)

## [094. Crew callbacks](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/094-crew-callbacks.md)

**Q. Where should error reporting run?**

**A.** Send a small, redacted event from the callback. Keep a trace ID and test that one reporting failure cannot duplicate a business action.

[CrewAI documentation](https://docs.crewai.com/en/concepts/crews)

## [095. Crew output](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/095-crew-output.md)

**Q. Should the service serialize the text directly?**

**A.** Parse and validate the structured payload first. Keep human-readable text for display and return a stable schema to callers.

[CrewAI documentation](https://docs.crewai.com/en/concepts/crews)

## [096. CrewOutput object](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/096-crewoutput-object.md)

**Q. What happens when the final task has no output schema?**

**A.** The caller can read raw text. Structured fields can be absent, so validate the configuration and handle that condition explicitly.

[CrewAI documentation](https://docs.crewai.com/en/concepts/crews)

## [097. TaskOutput object](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/097-taskoutput-object.md)

**Q. Why inspect a TaskOutput if the final answer looks valid?**

**A.** A correct-looking answer can hide a failed lookup. Validate intermediate evidence where the application needs provenance.

[CrewAI documentation](https://docs.crewai.com/en/concepts/tasks)

## [098. CrewAI Tools — Complete](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/098-crewai-tools-complete.md)

**Q. How do you keep tools economical?**

**A.** Return the fields the next decision needs. Measure tool latency, downstream token use and timeout rate.

[CrewAI documentation](https://docs.crewai.com/en/concepts/tools)

## [99. Built-in Tools (SerperDevTool, FileReadTool, WebsiteSearchTool, CodeInterpreterTool etc.)](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/099-built-in-tools-serper-fileread-websitesearch-codeinterpreter.md)

**Q. Tricky interview question**

Your CrewAI agent keeps calling `SerperDevTool` three times with near-identical queries and the bill is high. What do you check?

**A.** (1) Tool descriptions: if two tools sound alike the model hesitates and retries; sharpen them. (2) `max_iter` on the agent caps the loop. (3) Per-tool `max_usage_count` (a real field on `BaseTool`) caps calls per tool instance; we saw the framework return a usage-limit failure once it is spent (note #100). (4) Tool result caching (`cache_function` on `BaseTool`) avoids paying for identical queries. (5) Put the cheapest tool first in the instructions ("check the rates file before searching the web"). (6) Lower `n_results` so each observation is shorter. (7) Log tool calls per task to see the real pattern before changing anything.

**Q1. What is `crewai-tools`?**

**A.** A separate package of ready-made tools (search, scrape, file, RAG over files/sites, DB, cloud) that you pass to `Agent(tools=[...])`.

**Q2. How does the agent decide which tool to call?**

**A.** The tool's name, description and args schema are placed in the prompt; the LLM writes an action with JSON arguments, and CrewAI validates them and runs the tool.

**Q3. Why does `FileReadTool(file_path=...)` matter in production?**

**A.** It pre-binds the file so the model cannot choose arbitrary paths, which is both safer and cheaper (no path in each call).

**Q4. A built-in tool needs an API key and the key is missing at runtime. How do you design for it?**

**A.** Fail fast at start-up or build the tool list from the environment; catch exceptions around `kickoff_async` and return a clean error (we returned 502).

**Q5. System design: an agent service where tenants can enable different tools.**

**A.** Build the tool list per request from tenant config (allow-list), create fresh agent/tool objects per request, keep secrets in a secret manager not in the prompt, cap `max_iter` and per-tool `max_usage_count`, log every tool call with tenant id, and never share one mutable tool object with per-tenant state across requests.

## [100. Custom Tools in CrewAI](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/100-custom-tools-in-crewai.md)

**Q. Tricky interview question**

Your custom tool sometimes hits a flaky API. The agent retries the same failing call five times and burns tokens. How do you fix it properly?

**A.** Classify failures. Business failures (404, "not found") should return `ToolFailure(retryable=False)` so the agent stops asking. Transport failures (timeout, 5xx) are `retryable=True`, but retries belong inside the tool with a small bounded backoff, not in the LLM loop (each LLM retry costs a whole prompt). Add `max_usage_count`, an agent `max_iter`, a `cache_function` that does not cache failures, and a timeout on the HTTP client. The framework also has a `REPEATED_CALL` failure reason (seen in the installed source) for the agent repeating the same call, and a `tool_failure_policy` field where you can choose `RAISE` to abort the task; check how your version applies the policy before relying on it.

**Q1. Two ways to create a CrewAI tool?**

**A.** The `@tool("Name")` decorator on a typed, documented function, or subclass `BaseTool` with `name`, `description`, `args_schema` and `_run`.

**Q2. Where does the tool description go and why does it matter?**

**A.** Into the agent prompt. The LLM chooses tools by name/description, so poor wording causes wrong or missed calls.

**Q3. What happens with invalid arguments?**

**A.** In our test `tool.run()` raised a `ValueError` saying argument validation failed; inside a crew the error text is fed back to the agent so it can correct the call.

**Q4. `_run` vs `_arun`?**

**A.** `_run` is sync, `_arun` is async; `arun()` awaits `_arun`. Use `_arun` with async HTTP/DB clients so one slow tool does not block the event loop.

**Q5. Design: a tool that writes to a database safely.**

**A.** Narrow schema (enum of allowed operations, bounded values), parameterised SQL only, a read-only DB role by default, `max_usage_count`, idempotency key in the args, `ToolFailure` for constraint errors, human approval for destructive actions, and an audit log row per call (tenant, args hash, result).

## [101. CrewAI Memory — Complete](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/101-crewai-memory-complete.md)

**Q. What should an evaluation cover?**

**A.** Measure recall on useful facts, irrelevant retrieval, and isolation across tenants. Exercise correction and deletion too.

[CrewAI documentation](https://docs.crewai.com/en/concepts/memory)

## [102. Short-term Memory](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/102-short-term-memory.md)

**Q. When is typed state sufficient?**

**A.** Use it for facts already known in the run with a fixed structure. Retrieval helps when you need to search across a larger set of observations.

[CrewAI documentation](https://docs.crewai.com/en/concepts/memory)

## [103. Long-term Memory](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/103-long-term-memory.md)

**Q. What can safely be kept across runs?**

**A.** Start with consented preferences or verified summaries with provenance. Apply tenant boundaries, retention limits and correction policies.

[CrewAI documentation](https://docs.crewai.com/en/concepts/memory)

## [104. Entity Memory](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/104-entity-memory.md)

**Q. How do you handle an ambiguous entity?**

**A.** Ask for disambiguation or use trusted identifiers. Test lookalike names and verify that a match cannot cross tenant scope.

[CrewAI documentation](https://docs.crewai.com/en/concepts/memory)

## [105. Contextual Memory](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/105-contextual-memory.md)

**Q. Which metric shows that recall is helping?**

**A.** Compare end-task accuracy with and without recall and measure relevance against labeled cases. Track tokens and harmful stale recall separately.

[CrewAI documentation](https://docs.crewai.com/en/concepts/memory)

## [106. Memory Storage backends](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/106-memory-storage-backends.md)

**Q. How do you migrate embeddings?**

**A.** Version the embedding profile, build a new index, compare retrieval on fixed cases, and switch after validation.

[CrewAI documentation](https://docs.crewai.com/en/concepts/memory)

## [107. CrewAI Flows — New Feature](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/107-crewai-flows-new-feature.md)

**Q. Which decisions belong outside the model?**

**A.** Keep required validation, retry budgets, permission checks and review gates in deterministic steps.

[CrewAI documentation](https://docs.crewai.com/en/concepts/flows)

## [108. Flow — What + Why](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/108-flow-what-why.md)

**Q. What does a Flow improve in an interview design?**

**A.** It makes each transition, failure path and dependency visible. You can test the workflow without calling a real model.

[CrewAI documentation](https://docs.crewai.com/en/concepts/flows)

## [109. @start decorator](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/109-start-decorator.md)

**Q. Should an entry step perform a costly write?**

**A.** Prefer validation and preparation first. If a write is necessary, give it an idempotency key that survives retries.

[CrewAI documentation](https://docs.crewai.com/en/concepts/flows)

## [110. @listen decorator](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/110-listen-decorator.md)

**Q. What can go wrong with shared state?**

**A.** Concurrent listeners can overwrite one another. Give branches distinct outputs and merge with an explicit deterministic rule.

[CrewAI documentation](https://docs.crewai.com/en/concepts/flows)

## [111. @router decorator](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/111-router-decorator.md)

**Q. How do you test a router?**

**A.** Exercise each route and a case with missing input. Assert that unknown signals never reach a privileged action.

[CrewAI documentation](https://docs.crewai.com/en/concepts/flows)

## [112. Flow State](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/112-flow-state.md)

**Q. Does a checkpoint make an external write safe to repeat?**

**A.** The write needs its own idempotency contract. Test interruption after the write and before checkpoint commit.

[CrewAI documentation](https://docs.crewai.com/en/concepts/flows)

## [113. Flow + Crew Together](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/113-flow-plus-crew-together.md)

**Q. Tricky interview question**

Your Flow calls a Crew in step 2. Under load, the API worker freezes for minutes. Why, and how do you fix it?

**A.** `crew.kickoff()` is synchronous and blocks the thread. Inside an `async` FastAPI route it also blocks the event loop if called directly. Fix: use `await flow.kickoff_async(...)` (or `crew.kickoff_async`), wrap it with `asyncio.wait_for` for a timeout, set `max_iter` / `max_execution_time` on agents, and bound concurrency with a semaphore so one slow provider does not exhaust workers.

**Q1. [Easy] What is the difference between a Flow and a Crew?**

**A.** A Crew is a team of agents solving tasks (LLM-driven). A Flow is event-driven Python orchestration with typed state (code-driven). Flows can contain Crews.

**Q2. [Medium] How does data move between Flow steps?**

**A.** Through `self.state` (a pydantic model or dict) and through return values passed to `@listen` methods.

**Q3. [Hard] Why not build everything as one big Crew?**

**A.** Cost, latency and unpredictability. LLM steps are non-deterministic and billed per token. Rules, validation and DB writes are cheaper and safer as code. Flow gives you that split with tracing and resume.

**Q4. [Hard] How would you test a Flow that contains a Crew without calling an LLM?**

**A.** Subclass `BaseLLM` with a canned `call()` (as above) or monkeypatch the crew factory; assert on `flow.state` and the returned payload. Test each step's pure-Python logic separately.

**Q5. [System Design] Design a customs classification service that handles 50 requests per second.**

**A.** FastAPI + a queue (e.g. Redis/Celery) in front; workers run `TariffFlow.kickoff_async`; cache `(item text -> HS code)` to skip repeat LLM calls; per-request timeout and retry; rate limit per provider (`max_rpm`); store flow state for audit; autoscale workers on queue depth.

## [114. Flow Conditional Branching](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/114-flow-conditional-branching.md)

**Q. Tricky interview question**

Why might a `@listen(and_(a, b))` step never run, even though no error was raised?

**A.** `and_` waits until both `a` and `b` have completed. If `a` sits on a router branch that was not chosen, it never completes, so the join does not fire, and no exception is raised (verified on crewai 1.15.41: a flow with `@listen(and_(a, b))` where only branch `a` was routed returned `a`'s value and never ran the join). Fix: join exclusive branch outputs with `or_`, or restructure so both parents always run.

**Q1. [Easy] What does `@router` return?**

**A.** A string label that selects which `@listen("label")` methods run next.

**Q2. [Medium] Difference between `or_` and `and_`?**

**A.** `or_` triggers when any listed method completes; `and_` triggers only after all of them complete.

**Q3. [Hard] How do you avoid branching on unreliable LLM confidence numbers?**

**A.** Do not trust self-reported confidence. Use validators (code table check), agreement between two runs, or a separate judge, then route on that measurable signal.

**Q4. [Hard] How do you test every path?**

**A.** Inject inputs that force each label (`kickoff(inputs={...})`), assert on `flow.state`, and keep the router a pure function of state so it is trivially testable.

**Q5. [System Design] Design human-in-the-loop for low-confidence customs decisions.**

**A.** Router sends `"review"` items to a queue (DB table + UI); reviewer decision re-enters the flow (CrewAI also offers `human_feedback` / resume APIs in `crewai.flow`); SLA timers escalate; approved decisions feed a regression set.

## [115. Flow Error Handling](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/115-flow-error-handling.md)

**Q. Tricky interview question**

A Flow step succeeded on the LLM call but your DB write failed. On retry the LLM runs again and you pay twice. How do you avoid it?

**A.** Split the steps: step A (LLM) stores its result in `self.state` (and persist it with `@persist`); step B (DB write) retries separately using the stored result. With persistence you can also `resume` from the failed step instead of re-running the crew. Add an idempotency key to the DB write.

**Q1. [Easy] What happens to `flow.kickoff()` if a step raises?**

**A.** The flow is marked failed and the original exception propagates to the caller (observed on 1.15.41). Catch it at the boundary.

**Q2. [Medium] Which errors should be retried?**

**A.** Transient ones: timeouts, 429, 5xx. Not validation errors or bad prompts.

**Q3. [Hard] How do you keep token cost under control while retrying?**

**A.** Cap attempts, shrink the prompt on retry, cache successful sub-results in state, and switch to a cheaper model on the last attempt.

**Q4. [Hard] Where do guardrails fit?**

**A.** A Task `guardrail` callable validates the output and triggers a regeneration (bounded by `guardrail_max_retries`) before the Flow ever sees bad data.

**Q5. [System Design] Design failure handling for a batch of 10,000 classification jobs.**

**A.** Queue each job, per-job try/except, dead-letter queue after N tries, persisted flow state for resume, circuit breaker on provider errors, metrics on error rate and token spend.

## [116. CrewAI Planning](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/116-crewai-planning.md)

**Q. Tricky interview question**

You enabled planning and cost went up 25% but quality did not change. Why, and what do you do?

**A.** Planning adds one LLM call and longer task prompts for every task, so token cost rises. If tasks are already well specified (clear `description` and `expected_output`), the plan duplicates information. Measure quality on a fixed test set with and without planning, enable it only for complex or ambiguous requests, and use a small model for planning.

**Q1. [Easy] How do you enable planning in CrewAI?**

**A.** `Crew(..., planning=True, planning_llm=...)`.

**Q2. [Medium] Where does the plan go?**

**A.** The planner returns structured plans; each plan is appended to the matching task's description before execution.

**Q3. [Hard] Is planning the same as hierarchical process?**

**A.** No. Planning writes a plan once up front. Hierarchical process uses a manager agent that delegates and reviews during execution.

**Q4. [Hard] How would you measure whether planning helps?**

**A.** A/B on a labelled set: accuracy/pass rate, tokens per run, latency, iteration counts. Keep it only where the gain justifies the extra cost.

**Q5. [System Design] Design a service that decides per request whether to plan.**

**A.** A cheap router (rules or a small model) scores complexity (number of sub-questions, tools needed); complex -> `planning=True` with a mid model; simple -> no planning. Log the choice and outcome to tune the threshold.

## [117. Planning with LLM](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/117-planning-with-llm.md)

**Q. Tricky interview question**

Planning improves accuracy in your offline eval but hurts in production. Why?

**A.** Production inputs are messier and tool calls fail more often; a rigid plan written before seeing tool results can send the agent down a wrong path. Higher `reasoning_effort` with observation and replanning helps, but costs latency and tokens. Also check prompt-length growth and timeouts. Evaluate on production-like traces, not clean test inputs.

**Q1. [Easy] Which parameter picks the planner model for a crew?**

**A.** `planning_llm`.

**Q2. [Medium] Can the planner model differ from the agents' model?**

**A.** Yes; agents use their own `llm`. The planner only writes the plan text.

**Q3. [Hard] What do `reasoning_effort` levels mean in `PlanningConfig`?**

**A.** Per the installed field description: low skips per-step observation LLM calls (fastest), medium observes and replans only on step failure, high runs the full observation pipeline with replanning and early goal detection (most adaptive, slowest).

**Q4. [Hard] How do you control planning cost?**

**A.** Cheaper planner, `max_steps`, low effort, tier-based enabling, and monitoring tokens per run.

**Q5. [System Design] Design adaptive planning for a research agent platform.**

**A.** Router scores complexity; simple -> no planning; medium -> crew-level plan; complex -> agent-level high effort with replans and a hard budget on tokens/time; log plans and outcomes to tune thresholds.

## [118. CrewAI Training](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/118-crewai-training.md)

**Q. How do you distinguish a useful improvement from memorization?**

**A.** Use unseen cases including tricky inputs, compare to a baseline and watch for regressions, cost and leakage.

[CrewAI documentation](https://docs.crewai.com/en/concepts/training)

## [119. CrewAI Testing](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/119-crewai-testing.md)

**Q. Why split tests from evaluations?**

**A.** A fixed test catches a logic regression quickly. Repeated evaluations estimate model behavior and expose variation in final answers.

[CrewAI documentation](https://docs.crewai.com/en/concepts/testing)

## [120. CrewAI + FastAPI](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/120-crewai-fastapi.md)

**Q. Why avoid running a blocking model call in an async request handler?**

**A.** Blocking work can occupy the event loop. Offload the operation or enqueue the job and keep the API responsive.

[CrewAI documentation](https://docs.crewai.com/en/concepts/production-architecture)

## [121. CrewAI Tracing](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/121-crewai-tracing.md)

**Q. What should a trace explain?**

**A.** It should identify the slow or failing step, carry enough context to reproduce it on a test fixture, and explain retry cost.

[CrewAI documentation](https://docs.crewai.com/en/concepts/crews)

## [122. CrewAI Deployment](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/122-crewai-deployment.md)

**Q. How do you handle rollout with queued jobs?**

**A.** Attach a configuration version to the job and keep workers able to decode supported job schemas during rollout.

[CrewAI documentation](https://docs.crewai.com/en/concepts/production-architecture)

## [123. CrewAI vs LangGraph](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/123-crewai-vs-langgraph.md)

**Q. Can the two approaches solve the same problem?**

**A.** Yes. Prototype the most failure-prone path in each and compare testability, persistence, operational visibility and team familiarity.

[CrewAI documentation](https://docs.crewai.com/en/concepts/flows)

## [124. When to Use CrewAI](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/124-when-to-use-crewai.md)

**Q. What evidence supports adopting a crew?**

**A.** Show that it improves quality on representative cases while staying within latency and cost budgets.

[CrewAI documentation](https://docs.crewai.com/en/concepts/crews)

## [125. CrewAI Best Practices](../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/125-crewai-best-practices.md)

**Q. What should fail closed?**

**A.** Missing evidence, denied permissions, and unverified structured outputs should stop automated submission and surface a clear review state.

[CrewAI documentation](https://docs.crewai.com/en/concepts/production-architecture)
