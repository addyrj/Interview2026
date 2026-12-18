# Autogen Complete Q&A

## Important scenario Q&A

**Q. Two AutoGen agents ask each other for clarification indefinitely. What stops them?**

**A.** Require a terminal result or explicit missing field, cap turns and detect no progress. Verify clean termination on an ambiguous fixture.

## [126. AutoGen v0.4 Architecture](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/126-autogen-v0-4-architecture.md)

**Q. When would you reach for Core directly?**

**A.** Use it when message types, subscriptions, runtime placement or custom lifecycle control drive the design.

[Microsoft AutoGen documentation](https://microsoft.github.io/autogen/stable/user-guide/core-user-guide/index.html)

## [127. AutoGen vs v0.2 Differences](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/127-autogen-vs-v0-2-differences.md)

**Q. Tricky interview question**

Interviewer: 'We have 30 v0.2 agents. Do we migrate to v0.4 or switch framework?'

**A.** A good answer is a decision, not a preference. (1) Inventory: which agents are chat-style (map to `AssistantAgent` + a team) and which need custom control flow (map to `BaseChatAgent` or Core `RoutedAgent`). (2) Check maintenance status of AutoGen versus Microsoft's newer agent framework and the community AG2 fork on their release pages at decision time, because this changes quickly (verify). (3) Estimate migration cost: the API surface changes (async, model_client, tools, termination conditions), but the prompts and tool functions carry over almost unchanged. (4) Build a thin adapter: keep your tool functions framework-free, so they work in v0.4, LangGraph or OpenAI SDK. (5) Migrate the most-used flow first behind a feature flag and compare outputs on a fixed eval set. The signal the interviewer wants: you separate prompts and tools (portable) from orchestration (not portable).

**Q1. [Easy] What is the biggest architectural change from v0.2 to v0.4?**

**A.** v0.4 is a rewrite into three layers (Core, AgentChat, Extensions) built on an async, event-driven actor runtime. v0.2 was a synchronous conversation object model around `ConversableAgent.initiate_chat`.

**Q2. [Medium] How do you define a tool in v0.4 compared with v0.2?**

**A.** v0.2: decorate with `register_for_llm` on one agent and `register_for_execution` on another. v0.4: pass a typed Python function (or `FunctionTool`) in `tools=[...]` of `AssistantAgent`; the same agent calls and executes it.

**Q3. [Hard] What replaced `GroupChat` and `GroupChatManager`?**

**A.** Teams: `RoundRobinGroupChat`, `SelectorGroupChat`, `Swarm`, `MagenticOneGroupChat`, `GraphFlow`. The manager role exists internally (for example `SelectorGroupChatManager`) and you configure it via team parameters: termination_condition, max_turns, selector_func.

**Q4. [Hard] Why can't you just call `initiate_chat` inside a FastAPI endpoint in v0.2?**

**A.** It is blocking: it ties up the event loop (or a thread). You need a thread pool and manual cancellation. v0.4 methods are coroutines with a `CancellationToken`, so they fit `async def` handlers and `asyncio.wait_for`.

**Q5. [System Design] Design a migration plan for a production v0.2 service with zero downtime.**

**A.** Keep tools and prompts framework-agnostic; build a v0.4 implementation behind the same HTTP contract; shadow-run both on mirrored traffic and compare answers and cost with an eval set; roll out with a feature flag by tenant; keep v0.2 in a separate virtualenv/container until parity is proven; then remove it.

## [128. Core Concepts v0.4](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/128-core-concepts-v0-4.md)

**Q. Tricky interview question**

Two requests with different session ids hit the same registered agent type at the same time. Does user B ever see user A's state?

**A.** No, as long as you use different `AgentId` keys. The runtime lazily creates one agent instance per (type, key), so `self` state is per key. But handlers of one instance are processed sequentially (single threaded runtime), so a slow handler blocks other messages for that same instance, not for other keys. The danger is shared module-level state or reusing one key for all users. For a multi-process deployment you also need an external store because instances live in process memory, and you must route the same key to the same worker.

**Q1. [Easy] What are the three layers of AutoGen v0.4?**

**A.** Core (runtime, messages, agents), AgentChat (AssistantAgent, teams), Extensions (model clients, code executors, MCP and other integrations).

**Q2. [Medium] What is the difference between `send_message` and `publish_message`?**

**A.** `send_message` is a direct RPC-style call to one AgentId and returns the handler's return value. `publish_message` broadcasts to a TopicId; every agent subscribed gets it and there is no return value.

**Q3. [Hard] How does a `RoutedAgent` decide which method handles a message?**

**A.** `@message_handler` inspects the type annotation of the `message` parameter; the runtime dispatches by message type (and optionally a match function).

**Q4. [Hard] Why does AutoGen use an actor-style runtime instead of a plain chat loop?**

**A.** Actors isolate state per instance, process messages sequentially per instance, and communicate only by messages. That gives concurrency without locks, easy distribution across processes, and loose coupling between agents.

**Q5. [System Design] Design a duty-and-compliance system where new checks are added without touching existing code.**

**A.** Publish a `Shipment` event to a topic. Each check (duty, sanctions, restricted goods) is a separate subscribed `RoutedAgent` that publishes its own result event. An aggregator agent subscribes to result events keyed by shipment id and publishes the final decision. Add checks by registering new agents; use a gRPC worker runtime when checks must scale independently.

## [129. AgentChat — High Level API](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/129-agentchat-high-level-api.md)

**Q. Tricky interview question**

A user closes the browser tab in the middle of a long team run. What happens, and what should you do?

**A.** The run keeps consuming tokens unless you cancel it. In FastAPI, detect the disconnect (`request.is_disconnected()` or the generator being closed) and call `cancellation_token.cancel()`; pass the same `CancellationToken` to `run_stream(..., cancellation_token=token)`. Also persist state with `save_state()` in a `finally` block if you want resume. Mention timeouts (`asyncio.wait_for`) as a second line of defence and `MaxMessageTermination` as a third, since a runaway loop is a cost incident.

**Q1. [Easy] What do `run()` and `run_stream()` return?**

**A.** `run()` returns a `TaskResult` (messages plus stop_reason). `run_stream()` is an async generator that yields messages/events and finally the `TaskResult`.

**Q2. [Medium] How do you stop a team?**

**A.** Pass `termination_condition`; combine with `|` (OR) and `&` (AND); also `max_turns`. A `CancellationToken` stops from outside.

**Q3. [Hard] How do you get token usage per request?**

**A.** Each LLM-produced message has `models_usage` (prompt_tokens, completion_tokens). Sum over `result.messages`, skipping `None`.

**Q4. [Hard] How do you keep conversation context across HTTP requests?**

**A.** Persist `await team.save_state()` keyed by session id (Redis/DB) and `load_state` into a freshly built team on the next request. State is a JSON-serialisable dict.

**Q5. [System Design] Design a streaming multi-agent chat backend for 1,000 concurrent users.**

**A.** Stateless FastAPI workers; per-session team built on demand; state in Redis; SSE or WebSocket streaming; timeouts and cancellation tokens; a cheap model for any selector; rate limiting and per-tenant token budgets from `models_usage`; metrics on stop_reason; retry only idempotent tools.

## [130. ConversableAgent](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/130-conversableagent.md)

**Q. Tricky interview question**

A v0.2 `ConversableAgent` used `register_reply` to intercept messages and answer with Python code. How do you port it?

**A.** Create a `BaseChatAgent` subclass. Move the reply function body into `on_messages`, return a `Response(chat_message=TextMessage(...))`. If the old function sometimes returned `(False, None)` to fall through to the LLM, you now compose two agents in a team (rule agent first, LLM agent second) or call a model client inside your agent when the rule does not match. Termination logic moves to the team. Test it without an LLM by calling `await agent.run(task='...')` directly, something v0.2 made hard.

**Q1. [Easy] Does `ConversableAgent` exist in v0.4?**

**A.** No. In `autogen-agentchat` 0.7.5 `hasattr(agents, 'ConversableAgent')` is False. Use `AssistantAgent` or `BaseChatAgent`.

**Q2. [Medium] What methods must a `BaseChatAgent` subclass implement?**

**A.** `produced_message_types` (property), `on_messages(messages, cancellation_token) -> Response`, and `on_reset(cancellation_token)`.

**Q3. [Hard] What is the benefit of a non-LLM agent in a team?**

**A.** Zero tokens, deterministic output, millisecond latency; use it for rules, lookups, validation, routing; keep the LLM for language tasks.

**Q4. [Hard] How do you stream partial results from a custom agent?**

**A.** Override `on_messages_stream` as an async generator: yield events or messages, and yield a final `Response`. `on_messages` can reuse it.

**Q5. [System Design] Design a hybrid team for tariff classification.**

**A.** Rule agent (exact HS table match, 0 tokens) -> if no match, LLM agent with a retrieval tool -> reviewer agent validates code format with regex -> `HandoffTermination` or `UserProxyAgent` for low-confidence cases. Track which path answered, to measure the LLM share of traffic and cost.

## [131. AssistantAgent](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/131-assistantagent.md)

**Q. Tricky interview question**

Your agent calls a tool, the tool returns a 20 KB JSON, and the next LLM call is slow and expensive. What do you do?

**A.** The raw tool result is added to the context and re-sent on every later call. Fixes: (1) shrink inside the tool: return only the fields the model needs; (2) use `tool_call_summary_formatter` / `tool_call_summary_format` so the reply is short when `reflect_on_tool_use=False`; (3) use a bounded `model_context` (keep last N messages) so old large results fall out; (4) for big documents store them outside and return an id plus a short summary, with a second tool to fetch pieces. Measure with `models_usage.prompt_tokens` before and after.

**Q1. [Easy] What does `reflect_on_tool_use` do?**

**A.** If True, after tools run the agent makes another model call so the model writes a natural-language answer from the tool results. If False, it returns the tool results formatted by `tool_call_summary_format` (default `{result}`). Cost: one more LLM call.

**Q2. [Medium] How does `AssistantAgent` handle tool errors?**

**A.** Exceptions are caught and returned as a `FunctionExecutionResult` with `is_error=True` and the error text, which is fed back to the model (verified offline: message 'db down' arrived as an error result).

**Q3. [Hard] What is `max_tool_iterations`?**

**A.** The maximum number of consecutive model-to-tool rounds in one turn (default 1 in 0.7.5). Raise it for tasks needing chained lookups.

**Q4. [Hard] How do you get typed JSON output?**

**A.** Pass a pydantic class as `output_content_type`; the final message becomes `StructuredMessage[YourModel]`. The model must support structured output (declared in `model_info`).

**Q5. [System Design] Design an agent that classifies goods, checks restrictions and cites sources, with predictable cost.**

**A.** `AssistantAgent` with 2 tools (hs_search, restriction_lookup), `max_tool_iterations=3`, `output_content_type` with a `sources: list[str]` field, bounded `model_context`, timeouts, per-request token budget checked from `models_usage`, and a cheaper model for the search step if you split into two agents.

## [132. UserProxyAgent](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/132-userproxyagent.md)

**Q. Tricky interview question**

Approvals can take 2 days. How do you design this with UserProxyAgent?

**A.** Do not keep a coroutine waiting for 2 days. Use the stop-and-resume pattern: the agent that needs approval hands off to the user (`handoffs=['user']` plus `HandoffTermination(target='user')` in a Swarm) or the team ends with a termination condition; you `save_state()` to a database together with the pending question, notify the human (email/Slack), and when they answer you rebuild the team, `load_state()` and `run(task=human_answer)`. `UserProxyAgent` with a Future is right only for waits of seconds to a few minutes while the connection is open.

**Q1. [Easy] What does `UserProxyAgent` do in v0.4?**

**A.** It represents a human: on its turn it calls `input_func` and returns the text as a message. No LLM, no code execution.

**Q2. [Medium] What is the default `input_func`?**

**A.** Python's blocking `input()`. Fine in a terminal, wrong in a web server.

**Q3. [Hard] How do you integrate it with FastAPI?**

**A.** Create an async `input_func` that registers a Future per run id; an endpoint resolves it; the team runs as a background task; protect with timeouts and cancellation.

**Q4. [Hard] What is the difference between `UserProxyAgent` and `HandoffTermination`?**

**A.** UserProxyAgent keeps the run alive and waits (short waits). HandoffTermination ends the run when an agent hands off to the user; you resume later with `run(task=...)` (long waits, serverless friendly).

**Q5. [System Design] Design an approval workflow for refunds above a threshold.**

**A.** Agent computes refund -> tool returns amount; rule: amount <= limit auto-approve; else hand off to user. Persist state + pending approval id in DB, notify approver, resume on webhook with the decision, log decision, approver id and the model's reasoning for audit, and enforce a deadline with default deny.

## [133. CodeExecutorAgent](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/133-codeexecutoragent.md)

**Q. Tricky interview question**

The model writes `import os; print(os.environ)` and your executor prints API keys into the transcript, which then goes to the next LLM call and your logs. How do you prevent it?

**A.** Layered defence: (1) run code in a container with a clean environment, so the keys are not there; (2) no network egress; (3) approval_func rejects obviously dangerous code and, for sensitive flows, requires human approval; (4) post-filter executor output for secret patterns before it re-enters the context or logs; (5) least-privilege credentials; (6) audit every execution with code hash, user and output size. The root fix is that secrets never exist inside the sandbox.

**Q1. [Easy] What does `CodeExecutorAgent` do?**

**A.** Finds code blocks in messages, runs them with the given executor and returns the output. It can optionally use a model client (to write code and reflect), but its core job is execution.

**Q2. [Medium] Which executors exist?**

**A.** In `autogen-ext`: local command line, Docker command line, Jupyter, and Azure container apps dynamic sessions (extras may be needed). Local is unsafe for untrusted code.

**Q3. [Hard] What is `approval_func` for?**

**A.** A sync or async callable receiving `ApprovalRequest(code, context)` and returning `ApprovalResponse(approved, reason)`; a gate for policy or human approval.

**Q4. [Hard] How do you limit runaway code?**

**A.** Executor `timeout`, container CPU/memory limits, `asyncio.wait_for`, and a maximum number of coder-executor iterations.

**Q5. [System Design] Design a data-analysis agent that is safe for multi-tenant SaaS.**

**A.** Per-request ephemeral Docker container (or a remote sandbox service), no network, read-only mounted dataset copy, CPU/memory/time limits, non-root user, output size limit, approval policy engine, code and output audit log, and a coder-executor loop capped at N iterations with cost tracking per tenant.

## [134. MultimodalConversableAgent](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/134-multimodalconversableagent.md)

**Q. Tricky interview question**

Your invoice agent works in dev but costs 10x more in prod and sometimes mixes up fields. Why?

**A.** Cost: images are tokenised and re-sent with the conversation history on every later turn; high-resolution pages from users cost far more than your dev samples. Provider billing for images varies by size/detail setting (verify current rules). Fix by resizing, extracting once into structured JSON, and continuing the conversation with the JSON only. Accuracy: scans with rotated or low-contrast text, multi-page documents and handwriting break vision models; add pre-processing (deskew, contrast), page splitting, schema-constrained output, arithmetic validation and a confidence-based human review path. Evaluate on a labelled set of real production documents, not clean samples.

**Q1. [Easy] Does v0.4 have a MultimodalConversableAgent?**

**A.** No. Use an `AssistantAgent` with a vision-capable model client and send a `MultiModalMessage`.

**Q2. [Medium] How do you create an `Image` object?**

**A.** `Image.from_file(Path)`, `Image.from_pil(pil_image)`, `Image.from_base64(str)` from `autogen_core`.

**Q3. [Hard] What happens if the model has no vision support?**

**A.** The model client rejects image input; with the replay client it must declare `vision: True` in `model_info`. Always check `model_info` for custom clients.

**Q4. [Hard] How do you control image cost?**

**A.** Resize, crop, extract once to JSON, remove the image from later context via a bounded `model_context`, and use cheaper models for easy documents.

**Q5. [System Design] Design a document-intake pipeline for 50k invoices per day.**

**A.** Queue-based workers; pre-process (deskew, resize); vision agent extracts to a pydantic schema; code validators (sums, HS format); low-confidence or failed validation to a human review queue; store extracted JSON, not images, in later agent contexts; per-document cost and accuracy metrics; retries with backoff; PII redaction and retention policy.

## [135. GroupChat — Complete](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/135-groupchat-complete.md)

**Q. Tricky interview question**

Your 4-agent team gives good answers but each request costs 6x the single-agent version. How do you cut cost without hurting quality?

**A.** Measure first: log tokens per agent from `models_usage`. Typical causes: every agent re-reads the whole shared history; a verbose reviewer; the selector call using a big model; redundant turns. Actions: (1) cheaper model for selector and reviewer; (2) bounded `model_context` for agents that need only the last few messages; (3) replace LLM agents that only validate with deterministic Python agents; (4) a stricter termination condition; (5) `selector_func` for the predictable parts of the flow; (6) ask whether the checker is needed on every request or only low-confidence ones. Verify quality on a fixed eval set after each change.

**Q1. [Easy] What replaced `GroupChat` in v0.4?**

**A.** Teams: `RoundRobinGroupChat`, `SelectorGroupChat`, `Swarm`, `MagenticOneGroupChat`, `GraphFlow` (all exported by `autogen_agentchat.teams` in 0.7.5).

**Q2. [Medium] How is the next speaker chosen in `RoundRobinGroupChat` vs `SelectorGroupChat`?**

**A.** Round robin follows participant order. Selector asks a model (using agent names and descriptions and the history) or runs your `selector_func`/`candidate_func`.

**Q3. [Hard] How do agents see each other's messages?**

**A.** Each agent's reply is broadcast to the team, so every agent's context holds the shared thread.

**Q4. [Hard] What are common termination conditions?**

**A.** `TextMentionTermination`, `MaxMessageTermination`, `HandoffTermination`, `TokenUsageTermination`, `TimeoutTermination`, `ExternalTermination`, `SourceMatchTermination`, `StopMessageTermination`; combine with `|` and `&`. Check the installed version for the exact list.

**Q5. [System Design] Design a support triage team (billing, tech, refunds) with SLAs.**

**A.** Swarm or Selector with a triage agent and specialists; each specialist has narrow tools; `HandoffTermination` to a human for refunds over a limit; per-conversation token and time budgets (`TokenUsageTermination`, `TimeoutTermination`); state saved per ticket; metrics: resolution rate, handoff count, cost per ticket.

## [136. GroupChatManager](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/136-groupchatmanager.md)

**Q. Tricky interview question**

You need the manager to also enforce a per-conversation budget of 20,000 tokens. There is no public GroupChatManager to subclass. What are your options?

**A.** Use composable termination conditions: `TokenUsageTermination(max_total_token=20000)` (check the exact parameter names in the installed version) combined with `MaxMessageTermination` and `TimeoutTermination` using `|`. They are evaluated by the manager after each message. If you need custom logic, `FunctionalTermination` accepts a function over the latest messages, or an `ExternalTermination` you trigger from your own budget monitor (for example, a Redis counter shared across services). Subclassing the internal manager is possible but not a stable public API, so avoid it.

**Q1. [Easy] Is there a `GroupChatManager` in v0.4?**

**A.** Not as a public class. The manager is an internal agent in each team, for example `SelectorGroupChatManager` extending `BaseGroupChatManager`.

**Q2. [Medium] How do you limit rounds, as `max_round` did in v0.2?**

**A.** `max_turns=N` on the team, or `MaxMessageTermination(N)` (which counts the task message too).

**Q3. [Hard] What does a second `team.run()` do?**

**A.** Resumes with the same shared thread. Use `reset()` to start fresh.

**Q4. [Hard] How do you persist and restore a team?**

**A.** `state = await team.save_state()` (a dict with type, version, agent_states), store it, later `await team.load_state(state)` on a freshly built team with the same agents.

**Q5. [System Design] Design a resumable long-running review workflow.**

**A.** Team with `max_turns` or `HandoffTermination` per stage; after every stage `save_state()` into DB with a version and the stop_reason; a scheduler or webhook resumes by rebuilding and loading; idempotent tools; a watchdog `TimeoutTermination`; metrics per stage.

## [137. GroupChat Speaker Selection](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/137-groupchat-speaker-selection.md)

**Q. Tricky interview question**

Your selector LLM keeps returning 'Let me think... the rater' and you see 'Model failed to select a speaker' warnings. What is happening and how do you fix it?

**A.** The framework expects the reply to contain exactly the agent name; extra prose or wrong names count as failures, and after `max_selector_attempts` it falls back to a default speaker (seen offline: 'Model failed to select a speaker after 3 and there was no previous speaker, using the first participant'). Fixes: tighten `selector_prompt` ('Return ONLY the name'), reduce the number of agents, give them short exact names, use a model with good instruction following at temperature 0, use `candidate_func` to cut options to 1-2, or use `selector_func` for the deterministic parts. Add monitoring on the warning count.

**Q1. [Easy] What does `selector_func` returning `None` mean?**

**A.** Fall back to the model-based selection. Returning a name forces that speaker.

**Q2. [Medium] What is `candidate_func` for?**

**A.** It returns the list of agent names the selector model may choose from; useful to prune options and to force order at specific points.

**Q3. [Hard] What does `allow_repeated_speaker` do?**

**A.** If False, the previous speaker is not eligible for the next turn.

**Q4. [Hard] How do you reduce selector cost?**

**A.** Deterministic `selector_func`, `candidate_func` with single candidates, small selector model, fewer agents, concise descriptions.

**Q5. [System Design] Design routing for 12 specialist agents.**

**A.** Do not expose all 12 to the LLM at once. Two-level routing: a triage agent or `candidate_func` first narrows to a domain (3-4 agents), then the selector picks. Use embeddings or rules to pre-filter, log routing decisions, and evaluate routing accuracy on a labelled set; keep a default fallback agent.

## [138. GroupChat with Custom Speaker](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/138-groupchat-with-custom-speaker.md)

**Q. Tricky interview question**

How do you make the retry loop converge instead of cycling between classifier and reviewer forever?

**A.** Give the loop memory and a budget. The selector function can count how many times the classifier has spoken (scan `messages`) and, after 2 rejections, route to a human or to an escalation agent instead. Combine with `MaxMessageTermination`, `TokenUsageTermination` and `TimeoutTermination`. Feed the reviewer's rejection reason to the classifier (the shared thread already does) and change something each retry (e.g. allow the classifier to use a retrieval tool on the second attempt), otherwise the same input produces the same output. Log retry counts as a quality metric.

**Q1. [Easy] What can a `selector_func` return?**

**A.** A participant name (forces that speaker) or None (use the LLM selector). It may be sync or async.

**Q2. [Medium] Is the selector model called when `selector_func` always returns a name?**

**A.** No. Offline we passed an empty `ReplayChatCompletionClient([])` and the run succeeded, which shows no call happened.

**Q3. [Hard] When use `Swarm` instead?**

**A.** When agents themselves should decide to hand off (`handoffs=['rate_agent']` creates a `transfer_to_rate_agent` tool), e.g. support triage; use selector_func when the workflow is owned by your code.

**Q4. [Hard] How do you test a selector function?**

**A.** Build fake messages (`TextMessage(content=..., source='reviewer')`), call the function, assert the returned name; no LLM, no runtime.

**Q5. [System Design] Design a four-eyes customs approval flow in AutoGen.**

**A.** selector_func state machine: prepare -> review_1 -> review_2 (different agent/model) -> final; any rejection returns to prepare with the reason; after 2 rejections hand off to a human via `UserProxyAgent`; all decisions logged with message hashes; hard caps on turns, tokens and time.

## [139. AutoGen Tools](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/139-autogen-tools.md)

**Q. Tricky interview question**

The model calls your `file_declaration` tool twice because the first response timed out. How do you protect the real world?

**A.** Treat tools as at-least-once. Add idempotency: require a client-generated key (hash of declaration payload plus session id) and make the backend return the existing result for a repeated key. Separate read tools from write tools; protect write tools with approval (`UserProxyAgent` or `approval` logic) and rate limits; log every call with the tool call id. Do not rely on the LLM to avoid duplicates. Also set a timeout inside the tool, since the agent waits for it.

**Q1. [Easy] How is a tool schema produced?**

**A.** From the function signature: parameter names and types (via pydantic), `Annotated[type, 'description']`, the function docstring or the `description` passed to `FunctionTool`.

**Q2. [Medium] Are async tools supported?**

**A.** Yes: the agent awaits them; blocking sync tools should be offloaded to threads if long-running.

**Q3. [Hard] What happens when a tool raises?**

**A.** The agent returns the error as a function result with `is_error=True` and gives it to the model; the run continues.

**Q4. [Hard] Why do tool schemas affect cost?**

**A.** They are included in every LLM request; more tools or long descriptions mean more prompt tokens on every call.

**Q5. [System Design] Design a safe set of tools for a tariff agent that can also file declarations.**

**A.** Read tools: hs_search, get_rate, get_restrictions. Write tool: submit_declaration with idempotency key, schema validation, dry-run mode, and human approval gate. Per-tenant authorisation inside each tool (never trust the model's arguments for identity), timeouts, audit log, rate limits, tests with a replay client that scripts bad arguments.

## [140. Tool Registration](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/140-tool-registration.md)

**Q. Tricky interview question**

A tenant's tool list changes at runtime (an admin enables a new integration). A long-lived agent doesn't see it. What do you do?

**A.** Agents read their tools at construction, so a static `tools=[...]` list will not change. Options: (1) build agents per request/session from the current tenant configuration (cheap with AgentChat; state in saved context); (2) pass a workbench object whose `list_tools()` reflects current configuration; (3) with MCP, the server's tool list is discovered through the workbench, so refreshing a connection updates it (verify behaviour for your versions). Whatever you choose, enforce authorisation inside tool implementations, not only by hiding schemas, and remember schema changes alter prompt size and cost.

**Q1. [Easy] How do you register a tool in v0.4?**

**A.** Pass a typed function or `FunctionTool` in `tools=[...]` when creating `AssistantAgent`.

**Q2. [Medium] What replaced `register_for_llm` / `register_for_execution`?**

**A.** A single `tools=` (or `workbench=`) argument: the same agent proposes and executes calls.

**Q3. [Hard] What is a Workbench?**

**A.** A container that provides tool schemas and executes tool calls: `StaticWorkbench` for fixed sets, `McpWorkbench` for MCP servers.

**Q4. [Hard] How do you give different users different tools?**

**A.** Create the agent (or workbench) per request from the user's permissions, and re-check permissions inside the tool.

**Q5. [System Design] Design tool registration for a multi-tenant platform with 200 integrations.**

**A.** Registry keyed by tenant; a resolver builds a `StaticWorkbench` per request with only the enabled integrations (max ~10 per agent to control prompt size); route first with a cheap classifier to choose the relevant subset; MCP for third-party servers behind an allow-list; per-tool authz, timeouts, audit and rate limits; contract tests with replay clients.

## [141. Tool Execution](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/141-tool-execution.md)

**Q. Tricky interview question**

Your tariff agent sometimes returns the wrong duty although the tool is correct. Where do you look?

**A.** Print the whole trace, not only the last message. Usually the model passed wrong arguments (for example a chapter instead of the full HS code) because the schema was vague, or the model ignored the tool result. Fix the docstring and parameter types, add argument validation inside the tool (raise ValueError with a clear message so the model can self-correct), and set `reflect_on_tool_use=True`. Also check `is_error` flags in `ToolCallExecutionEvent`: a swallowed error often looks like a hallucination.

**Q1. [Easy] How do you give an AssistantAgent a tool?**

**A.** Pass a Python function in `tools=[fn]`. Type hints and the docstring become the schema.

**Q2. [Medium] What does reflect_on_tool_use do?**

**A.** If True the agent makes one more model call after tools run so the model writes a final natural-language answer; if False it returns a summary of tool output using `tool_call_summary_format`.

**Q3. [Hard] What happens when a tool raises an exception?**

**A.** AutoGen catches it and returns a `FunctionExecutionResult` with `is_error=True` and the error text. The model sees it and may retry with new arguments. The example prints these captured errors (`'9999'` KeyError).

**Q4. [Hard] How do you stop an agent from looping on tools forever?**

**A.** Set `max_tool_iterations`, add a team termination condition (MaxMessageTermination, TokenUsageTermination) and wrap the call in `asyncio.wait_for`.

**Q5. [System Design] Design a tool layer for 200 tariff tools.**

**A.** Do not load all 200 into every prompt. Group tools into specialist agents, use a `Workbench` or per-agent subsets, add argument validation, per-tool timeouts, audit logs of every call, idempotent read-only tools by default and an approval step for write tools.

## [142. AutoGen Memory](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/142-autogen-memory.md)

**Q. Tricky interview question**

After 3 months the tariff agent confidently uses an importer's old origin country. How do you design memory to prevent this?

**A.** Memory without freshness is a liability. Store facts with metadata (source, created_at, confidence), make `update_context` rank by relevance and recency, include the date in the injected text ('as of 2026-01') so the model can hedge, let users view/edit/delete facts (a `clear` or delete endpoint), and for high-stakes fields (origin, product) always re-confirm through a tool or the user instead of trusting memory. Keep a TTL for facts that expire.

**Q1. [Easy] How do you attach memory to an AssistantAgent?**

**A.** `AssistantAgent(name, model_client, memory=[my_memory])`.

**Q2. [Medium] What does `update_context` do?**

**A.** It is called before each model call, reads the model context, finds relevant memories and appends them (as a SystemMessage in ListMemory) so the model sees them.

**Q3. [Hard] Which methods must a custom Memory implement?**

**A.** `add`, `query`, `update_context`, `clear`, `close` (all abstract in `autogen_core.memory.Memory`).

**Q4. [Hard] Memory vs chat history: difference?**

**A.** History is the running conversation in the model context and is trimmed or reset; memory is a separate store of facts that outlives one conversation and is injected on demand.

**Q5. [System Design] Design long-term memory for 10,000 importers.**

**A.** Per-importer namespaced store (vector DB such as the chromadb/redis extensions or your own table), embedding + keyword hybrid retrieval, top-k limit, TTL and edit/delete APIs, encryption and tenant isolation, evaluation of retrieval quality, and a token budget for the injected block.

## [143. AutoGen Code Execution](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/143-autogen-code-execution.md)

**Q. Tricky interview question**

The coder keeps producing code that fails with ModuleNotFoundError. What do you change?

**A.** The executor runs in an environment you control, so the model cannot assume packages. Options: pre-install packages in the Docker image or a virtualenv (`virtual_env_context`), tell the coder in its system message which libraries exist, allow it to emit a shell block with `pip install` only in a sandbox you can throw away, and add a retry limit so repeated failure stops with a clear error. Never let it pip-install on your host.

**Q1. [Easy] What does CodeExecutorAgent do?**

**A.** It finds fenced code blocks in incoming messages, runs them with a configured CodeExecutor and replies with the result.

**Q2. [Medium] Which languages can the local executor run?**

**A.** Python and shell variants by default (check `supported_languages` on the agent in your version); other languages need the right toolchain.

**Q3. [Hard] Why is a coder/executor loop usually better than asking for the final number directly?**

**A.** The executor gives ground truth (stdout, errors). The coder can fix mistakes using real feedback instead of guessing.

**Q4. [Hard] How do you stop runaway code?**

**A.** Executor `timeout`, output size caps, approval function, Docker resource limits, and team termination conditions.

**Q5. [System Design] Design a code-running data assistant for customers.**

**A.** API gateway -> per-request container (Docker or microVM) with CPU/memory/time limits and no network -> executor agent -> output truncation and redaction -> audit log of code + result -> human approval for anything that writes data.

## [144. LocalCommandLineCodeExecutor](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/144-localcommandlinecodeexecutor.md)

**Q. Tricky interview question**

A user prompt makes the coder write code that reads ~/.aws/credentials and prints it. The local executor ran it. What should have prevented this?

**A.** Local execution has no isolation by design. Defences: never run untrusted code with LocalCommandLineCodeExecutor on a host that has secrets; use the Docker executor with no network and no mounted secrets, drop privileges, add an `approval_func` or static deny-list (necessary but bypassable), redact outputs, and keep an audit log. Treat the deny-list as a speed bump and the container boundary as the real control.

**Q1. [Easy] What does the timeout do?**

**A.** Kills the code after N seconds; in our run a sleeping script returned exit code 124 and 'Timeout' in the output.

**Q2. [Medium] What does the `functions` parameter do?**

**A.** Makes the given Python functions importable in generated code as `from functions import name`.

**Q3. [Hard] Why use a virtual environment with the local executor?**

**A.** So installed packages are separated from the host environment; pass `virtual_env_context` from `venv.EnvBuilder`.

**Q4. [Hard] Is a deny-list of dangerous strings enough?**

**A.** No. Attackers can obfuscate (`__import__('o'+'s')`). It is a quick filter, not a security boundary.

**Q5. [System Design] When do you move from local to Docker executor?**

**A.** As soon as code comes from users or an LLM that sees user text, or the host holds secrets. Local is for unit tests and trusted internal scripts only.

## [145. DockerCommandLineExecutor](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/145-dockercommandlineexecutor.md)

**Q. Tricky interview question**

Docker executor works on your laptop but fails in CI with 'Failed to connect to Docker'. Why, and what are the options?

**A.** CI runners often have no Docker socket (or you are inside a container without Docker-in-Docker). Options: enable the runner's Docker service or Docker-in-Docker, use a remote Docker host, or run unit tests with the local executor and a faked coder while keeping Docker tests for an integration stage that is allowed to start containers. Make the choice injectable (`executor` passed into your function) so the same code is testable both ways.

**Q1. [Easy] What is the class name and module?**

**A.** `DockerCommandLineCodeExecutor` in `autogen_ext.code_executors.docker`.

**Q2. [Medium] How do you ensure the container is cleaned up?**

**A.** Use `async with`, or call `stop()` in a finally block; set `auto_remove=True` and `stop_container=True`.

**Q3. [Hard] Why reuse one container?**

**A.** Image pull and startup take seconds; a shared container amortises that. Files from earlier blocks stay in work_dir, so isolate users with separate dirs or containers.

**Q4. [Hard] Is Docker enough for hostile code?**

**A.** It is a strong step up from local but containers share the host kernel. For hostile multi-tenant code add gVisor/Firecracker-style isolation, no network, read-only root and resource limits.

**Q5. [System Design] Design a code-analysis service for many customers.**

**A.** Gateway authenticates and rate-limits; a pool of pre-warmed containers per tenant tier; work dirs per job; CPU/memory/time quotas; network off; stdout/size caps; audit logs; results streamed back; cleanup job destroys containers.

## [146. Code Execution Safety](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/146-code-execution-safety.md)

**Q. Tricky interview question**

Your deny-list blocks 'subprocess' and 'os.system'. An attacker still runs a shell command. How?

**A.** String matching sees text, not behaviour. Examples: `getattr(__import__('o'+'s'), 'sys'+'tem')('id')`, importing `pty`, `ctypes`, writing a shell file and running it via another allowed library, reading secrets with plain `open()`. That is why the control must be isolation: container with no network, no secrets mounted, non-root user, read-only root filesystem, CPU/memory/pids limits, short timeout, and egress firewall. Keep the deny-list only to cut noise and cost.

**Q1. [Easy] What does approval_func do?**

**A.** It is called with an ApprovalRequest before code runs and returns an ApprovalResponse; if approved is False the code does not execute and the agent returns the reason.

**Q2. [Medium] Why cap the request size?**

**A.** Prevents huge prompts/code from wasting tokens and CPU, and limits obfuscated payloads. In the example `Field(max_length=2000)` yields a 422 for oversized code.

**Q3. [Hard] Name layers in order from cheapest to strongest.**

**A.** Size cap, deny-list, approval/human review, timeout, container isolation without network, stronger sandbox (microVM), plus audit and monitoring.

**Q4. [Hard] How do you defend against prompt injection that arrives via a tool result?**

**A.** Treat tool output as untrusted data, never as instructions; keep the coder's system message strict; run code in isolation regardless of what the model says.

**Q5. [System Design] Design a safe code-execution API.**

**A.** AuthN/Z, per-tenant quotas, request validation, queue, per-job ephemeral container (no network, non-root, limits), output caps, secret redaction, result store, audit and anomaly alerts, kill-switch.

## [147. AutoGen Teams](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/147-autogen-teams.md)

**Q. Tricky interview question**

Your team sometimes runs 40 turns and costs 10x the average. How do you control this?

**A.** Add hard budgets: `MaxMessageTermination`, `TokenUsageTermination(max_total_token=...)` and `TimeoutTermination`, OR-combined with the semantic stop. Reduce participants' system prompts, use a cheaper model for the reviewer, and log `stop_reason` so you can see which rule fires. If it stops by cap often, the agents are not converging: fix prompts or add a stronger reviewer criterion instead of only raising the cap.

**Q1. [Easy] What is the minimum to create a team?**

**A.** A list of participants (and normally a termination_condition): `RoundRobinGroupChat([a, b], termination_condition=...)`.

**Q2. [Medium] How do you combine stop rules?**

**A.** Use `|` for OR and `&` for AND on termination conditions.

**Q3. [Hard] Why build a team per request in FastAPI?**

**A.** Team state and the event loop binding make a shared instance unsafe for concurrent users; per-request teams or `load_state` from a store are safe.

**Q4. [Hard] How do you stream partial progress?**

**A.** `async for item in team.run_stream(task=...)`; items are messages or events, and the final item is a TaskResult.

**Q5. [System Design] Design a resumable multi-agent job.**

**A.** Store `save_state()` JSON per session in a DB, rebuild the team on each request, `load_state`, run until termination, save again; add idempotency keys and a budget per session.

## [148. RoundRobinGroupChat](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/148-roundrobingroupchat.md)

**Q. Tricky interview question**

In your round-robin team the reviewer keeps approving bad drafts and the loop ends after one round. How do you make review meaningful?

**A.** The reviewer is an LLM with the same context and it tends to agree. Give it explicit rejection criteria in the system message (checklist: HS code format, chapter exists, evidence cited), make approval require a structured pattern (for example 'APPROVE' only when all criteria pass), add a deterministic validator agent (regex or lookup, zero tokens) before the LLM reviewer, and use a different or stronger model for review. Measure approval rate on a labelled set.

**Q1. [Easy] In what order do agents speak?**

**A.** In the order of the participants list, cycling back to the first after the last.

**Q2. [Medium] Does RoundRobinGroupChat call an LLM to choose the speaker?**

**A.** No. That is why it is cheaper than SelectorGroupChat.

**Q3. [Hard] How do you end a draft/review loop early?**

**A.** `TextMentionTermination('APPROVE') | MaxMessageTermination(n)`.

**Q4. [Hard] How do you handle transient failures?**

**A.** Wrap `team.run` in try/except with retries and `asyncio.wait_for`; rebuild the team per attempt because a failed run leaves state behind.

**Q5. [System Design] Design a content pipeline with writer, fact-checker, editor.**

**A.** Round robin writer -> fact-checker (tool agent) -> editor; terminate on 'PUBLISH' or 9 messages; persist state per document; human approval before publishing.

## [149. SelectorGroupChat](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/149-selectorgroupchat.md)

**Q. Tricky interview question**

The selector keeps choosing the reviewer before the classifier has spoken. Fix it without raising cost.

**A.** Do not rely on the LLM for ordering that is known. Use `selector_func` to return 'classifier' when the last message is from the user and 'rate_agent' after the classifier; return None only for genuinely ambiguous steps. Add `candidate_func` to remove invalid choices (reviewer cannot speak before the rate agent). Improve descriptions ('Use ONLY after an HS code exists'). This removes selector calls on the deterministic hops so cost falls and errors vanish.

**Q1. [Easy] What does SelectorGroupChat do differently from RoundRobinGroupChat?**

**A.** It chooses the next speaker dynamically instead of a fixed cycle.

**Q2. [Medium] Difference between selector_func and candidate_func?**

**A.** `selector_func` returns the exact next agent name (or None to let the model choose); `candidate_func` returns a list of allowed names for the model to choose from.

**Q3. [Hard] What is the cost trade-off?**

**A.** Extra model call every turn (input = selector prompt + history). Mitigate with selector_func/candidate_func and a small cheap selector model.

**Q4. [Hard] What happens if the model returns an invalid name?**

**A.** The team retries up to `max_selector_attempts`; keep descriptions clear to avoid it.

**Q5. [System Design] Design a support desk with billing, tariff and legal agents.**

**A.** SelectorGroupChat with descriptions, candidate_func by intent classifier (cheap rule or small model), allow_repeated_speaker=False, termination on resolved/handoff to human, per-session state, monitor selector accuracy.

## [150. MagenticOneGroupChat](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/150-magenticonegroupchat.md)

**Q. Tricky interview question**

Your Magentic-One team spends 30 model calls on a task a rules engine could do. How do you decide where it belongs?

**A.** Measure first: log calls/tokens per task and success rate against a baseline (single agent with tools, or a selector team). Use Magentic-One only for tasks where the path cannot be known in advance and the value per task justifies the cost. For recurring, well-understood tasks, convert the discovered plan into a fixed workflow (round robin, graph) and keep the orchestrator for the exceptions. Add budgets (max_turns, tokens, timeout) and a human escalation path when stalls occur.

**Q1. [Easy] What is the role of the orchestrator?**

**A.** It plans, tracks progress in a ledger, picks the next participant with an instruction, re-plans on stalls and writes the final answer.

**Q2. [Medium] What does max_stalls do?**

**A.** Number of consecutive rounds without progress before the orchestrator re-plans (we only checked that the parameter exists in 0.7.5).

**Q3. [Hard] Why is cost unpredictable?**

**A.** Orchestrator calls (plan, ledger every turn, final answer) are on top of worker calls, and re-planning adds more; the number of turns is model-decided.

**Q4. [Hard] How do you contain risk?**

**A.** Budgets, timeouts, sandboxed workers, restricted tools, human approval for side effects, full message logging.

**Q5. [System Design] Design a research assistant using Magentic-One.**

**A.** Workers: web researcher (read-only), analyst (sandboxed code), writer; orchestrator on a strong model, workers on cheaper ones; budgets and timeouts; cache results; evaluate on a task set and compare to a single-agent baseline.

## [151. Swarm Team](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/151-swarm-team.md)

**Q. Tricky interview question**

Two agents keep handing the case back to each other. How do you debug and prevent it?

**A.** Log every HandoffMessage with source/target and reason. Loops come from vague instructions ('transfer if unsure'). Give each agent explicit ownership rules (who may transfer to whom and under what condition), add a hop counter or `MaxMessageTermination`, make one agent a terminal owner that must answer or escalate to the human, and test with scripted models for each branch before using a real LLM.

**Q1. [Easy] How do you define a handoff?**

**A.** `AssistantAgent(..., handoffs=['target'])`; the target is a participant name or 'user'.

**Q2. [Medium] What tool does AutoGen create for a handoff?**

**A.** One named `transfer_to_<target>`; the model calls it and the agent emits a HandoffMessage.

**Q3. [Hard] How do you pause for a human and resume?**

**A.** Handoff to 'user', stop with `HandoffTermination(target='user')`, then call `team.run(task=HandoffMessage(source='user', target=<agent>, content=<reply>))` on the same (or state-restored) team.

**Q4. [Hard] Why is Swarm cheaper than SelectorGroupChat?**

**A.** The speaking agent chooses the next one inside its own call; no separate selector call per turn.

**Q5. [System Design] Design a customs support desk.**

**A.** front triage -> classification -> duties -> payments agents with explicit handoff rules; human escalation on low confidence; session state saved per case; audit of every handoff; caps on hops and tokens.

## [152. AutoGen Core API](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/152-autogen-core-api.md)

**Q. Tricky interview question**

When would you drop below AgentChat to Core?

**A.** When the conversation metaphor does not fit: independent services reacting to events, custom message protocols, agents that run for long times with their own state, multi-tenant agent instances addressed by key, or distributed deployment across processes. Use AgentChat for normal tool-using assistants and teams (less code); use Core when you need explicit control of messages, topics, identities and lifecycle. Both can mix: AgentChat agents can run on a Core runtime.

**Q1. [Easy] What does @message_handler do?**

**A.** It registers a method as the handler for the message type given in the annotation of its `message` parameter.

**Q2. [Medium] What is an AgentId?**

**A.** A pair (type, key): the registered agent type and an instance key, e.g. AgentId('classifier','default').

**Q3. [Hard] Why must you start the runtime?**

**A.** `runtime.start()` starts the background message-processing task; before it, send_message awaits forever.

**Q4. [Hard] How do errors in handlers surface?**

**A.** For request/response `send_message` the exception propagates to the caller (we mapped it to HTTP 422).

**Q5. [System Design] Design an event-driven customs system with Core.**

**A.** Typed events (ShipmentReceived, HSAssigned, DutyCalculated), one agent type per stage subscribing to topics, per-shipment keys for state, a dead-letter handling policy, runtime per process or distributed runtime, metrics per handler.

## [153. Message Protocol](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/153-message-protocol.md)

**Q. Tricky interview question**

Three agents subscribe to the same event and one of them is slow, delaying a customer response. How do you design it?

**A.** Publish-based processing is asynchronous: the API should acknowledge (`queued`) and return; do not wait for all subscribers. Give the customer a job id and notify (webhook, polling) when the slow subscriber finishes. Keep handlers small, put slow LLM calls in their own agent, add timeouts and failure events, and use idempotency (event ids) so retries are safe. If the response truly depends on the slow agent, use `send_message` to that agent with a timeout instead of pub/sub.

**Q1. [Easy] send_message vs publish_message?**

**A.** send_message addresses one agent by AgentId and awaits a reply; publish_message broadcasts an event to subscribers and returns immediately.

**Q2. [Medium] Why pydantic for messages?**

**A.** Validation, JSON serialisation and clear schemas; essential if the runtime is distributed.

**Q3. [Hard] How is a handler chosen?**

**A.** By the type annotation of the `message` parameter among the agent's @message_handler methods.

**Q4. [Hard] How do you make event handlers safe to retry?**

**A.** Idempotency keys (event id), side-effect checks, deduplication store, and failure events instead of raising.

**Q5. [System Design] Design a shipment event pipeline.**

**A.** Events: ShipmentReceived, HSValidated, DutyCalculated, Cleared/Rejected; one agent per stage; topics per tenant; dead-letter topic; metrics per event type; replay by event id.

## [154. Agent Runtime](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/154-agent-runtime.md)

**Q. Tricky interview question**

Your service restarts during a deploy and every importer's in-memory agent state is lost. Fix?

**A.** Treat agent instances as caches, not the source of truth. Persist state: call `save_state()` (runtime) or each agent's `save_state()` periodically and on shutdown into a database, and `load_state()` on startup, or store per-tenant data in your DB and load it on first message. Use `stop_when_idle()` for graceful drain, version your state schema, and test restore from a snapshot. For high availability use a distributed runtime or an external queue.

**Q1. [Easy] What is an AgentId?**

**A.** A (type, key) pair identifying one agent instance.

**Q2. [Medium] When is an agent instance created?**

**A.** Lazily, when the first message is addressed to that AgentId (via the registered factory).

**Q3. [Hard] stop() vs stop_when_idle()?**

**A.** `stop_when_idle()` waits for queued messages to finish; `stop()` stops immediately.

**Q4. [Hard] How do you isolate tenants?**

**A.** Use a different key per tenant so each gets its own instance and state; never share keys; validate the key from your auth layer.

**Q5. [System Design] Scale to 100k tenants.**

**A.** Agents are created lazily per key; evict idle instances after saving state; shard keys across processes with a distributed runtime; persist snapshots; monitor queue depth and handler latency.

## [155. SingleThreadedAgentRuntime](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/155-singlethreadedagentruntime.md)

**Q. What can block this runtime?**

**A.** Synchronous network calls or CPU-heavy processing stall its event loop. Use asynchronous I/O or offload heavy work.

[Microsoft AutoGen documentation](https://microsoft.github.io/autogen/stable/user-guide/core-user-guide/framework/agent-and-agent-runtime.html)

## [156. WorkerAgentRuntime](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/156-workeragentruntime.md)

**Q. Does distributing agents guarantee delivery or exactly-once side effects?**

**A.** Define those guarantees in the application and storage layer. Audit duplicates, timeouts and worker restarts with failure tests.

[Microsoft AutoGen documentation](https://microsoft.github.io/autogen/stable/user-guide/core-user-guide/framework/distributed-agent-runtime.html)

## [157. AutoGen + FastAPI](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/157-autogen-fastapi.md)

**Q. Can all requests share one mutable team object?**

**A.** Concurrent runs can mix context and interfere with each other. Use a separate team for each conversation or serialize access to a scoped instance.

[Microsoft AutoGen documentation](https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/tutorial/teams.html)

## [158. AutoGen Tracing](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/158-autogen-tracing.md)

**Q. What should you avoid logging by default?**

**A.** Omit credentials, customer documents and raw prompts. Use controlled fixture replay when raw detail is required for diagnosis.

[Microsoft AutoGen documentation](https://microsoft.github.io/autogen/stable/user-guide/core-user-guide/framework/open-telemetry.html)

## [159. AutoGen Testing](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/159-autogen-testing.md)

**Q. What is a useful test invariant?**

**A.** Every recommendation marked ready has cited evidence, and every unresolved recommendation stops with an explicit review status.

[Microsoft AutoGen documentation](https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/tutorial/teams.html)

## [160. AutoGen vs LangGraph](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/160-autogen-vs-langgraph.md)

**Q. How do you compare reliability?**

**A.** Prototype an interrupted run and a malformed intermediate result in both. Compare recovery behavior and the information exposed to the operator.

[Microsoft AutoGen documentation](https://microsoft.github.io/autogen/stable/user-guide/core-user-guide/index.html)

## [161. AutoGen vs CrewAI](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/161-autogen-vs-crewai.md)

**Q. What should drive the choice?**

**A.** Compare the work units, control over handoffs, test fixtures, and deployment requirements in a small prototype.

[Microsoft AutoGen documentation](https://microsoft.github.io/autogen/stable/user-guide/core-user-guide/index.html)

## [162. When to Use AutoGen](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/162-when-to-use-autogen.md)

**Q. What justifies adding the second agent?**

**A.** A measured improvement on difficult held-out cases, with acceptable latency, cost and operational complexity.

[Microsoft AutoGen documentation](https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/tutorial/teams.html)

## [163. AutoGen Best Practices](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/163-autogen-best-practices.md)

**Q. What do you test when the turn budget is reached?**

**A.** Assert that the workflow returns a typed incomplete outcome and leaves downstream writes untouched.

[Microsoft AutoGen documentation](https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/tutorial/teams.html)

## [164. AutoGen Studio](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/164-autogen-studio.md)

**Q. What should move from the prototype into the service?**

**A.** Export reviewed configuration and reproduce the run in code with tests for permissions, termination and tenant boundaries.

[Microsoft AutoGen documentation](https://microsoft.github.io/autogen/stable/user-guide/autogenstudio-user-guide/index.html)

## [165. AutoGen Deployment](../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/165-autogen-deployment.md)

**Q. How do you validate a deployment rollout?**

**A.** Exercise a mixed-version worker rollout with existing queued jobs, and verify that failures remain visible and safe to retry.

[Microsoft AutoGen documentation](https://microsoft.github.io/autogen/stable/user-guide/core-user-guide/framework/distributed-agent-runtime.html)
