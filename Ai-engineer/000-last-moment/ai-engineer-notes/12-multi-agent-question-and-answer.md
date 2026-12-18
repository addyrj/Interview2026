# Multi Agent Q&A

## Important scenario Q&A

**Q. Two specialists disagree but only one provides evidence. What should the supervisor do?**

**A.** Validate provenance before synthesis and flag unresolved claims. Test unsupported consensus as well as genuine disagreement.

## [346. Multi-Agent — What + Why](../../ai-engineer-notes/12-multi-agent/346-multi-agent-what-why.md)

**Q. Tricky interview question**

**Q**: "You split a working single-agent bot into 4 agents. Accuracy did not improve but cost tripled. Why, and what do you do?"

**A.** Each agent adds an LLM call, repeated system prompts and handoff text, so tokens multiply. If the original task did not suffer from tool confusion or long context, splitting only adds overhead and new failure points (lost information at handoffs). Fix: measure per-agent contribution, merge agents that do trivial work back into code or one prompt, use a cheap model for simple agents, pass minimal context, and keep multi-agent only where it improves a metric.

**Q1. What is a multi-agent system?**

**A.** Several LLM agents with different roles/tools that cooperate on one goal, coordinated by a supervisor, a graph or a shared state.

**Q2. Name two benefits of multi-agent design.**

**A.** Specialisation (small prompt, few tools, higher accuracy) and parallelism or modularity (test, replace or scale each agent separately).

**Q3. What are the main costs of multi-agent systems?**

**A.** More LLM calls (cost, latency), handoff information loss, harder debugging, and more failure modes such as loops or conflicting outputs.

**Q4. Single agent with tools versus multi-agent: how do you choose?**

**A.** Use a single agent when tools are few (under about 10) and context is short. Move to multi-agent when tool selection errors rise, prompts become huge, tasks are independent (parallel) or need different models/permissions.

**Q5. How would you design a multi-agent tariff system to be reliable at scale?**

**A.** Typed state between agents (Pydantic), small agents with one tool each, a validator agent plus deterministic code checks, timeouts and retries per agent, a max-step limit to prevent loops, cheap models for extraction and a strong model only for final reasoning, tracing (LangSmith) and an offline evaluation set measuring accuracy, cost and latency per agent.

## [347. Agent Types + Roles](../../ai-engineer-notes/12-multi-agent/347-agent-types-roles.md)

**Q. Tricky interview question**

**Q**: "Your researcher and critic agents keep agreeing with each other even when the answer is wrong. Why?"

**A.** They share the same model, similar prompts and often the same context, so errors correlate (shared bias). Make the critic independent: give it different instructions (checklist of rules), different tools or data (chapter notes, deterministic validators), possibly a different model, and hide the researcher's reasoning so it checks the result, not the argument. Measure critic recall on a set of known-bad answers.

**Q1. Name common agent types.**

**A.** Router, planner, researcher, executor, writer, critic/validator, and supervisor/orchestrator.

**Q2. What goes into a role spec?**

**A.** Goal, allowed tools, input and output schema, limits (max steps, tokens) and escalation rule.

**Q3. Why restrict tools per agent?**

**A.** Better tool choice accuracy, smaller prompts, and safety (a writer agent should not be able to call a delete or payment tool).

**Q4. How do you test a role?**

**A.** Unit-test it alone with a golden dataset and a mock for its tools, check output schema validity and measure accuracy per role.

**Q5. How do you stop roles from overlapping in a large system?**

**A.** Write a responsibility matrix, make inputs/outputs disjoint, use a router with a clear decision rule, log which agent handled each request and review overlaps in traces, merging or sharpening roles where two agents often produce the same output.

## [348. Agent Communication](../../ai-engineer-notes/12-multi-agent/348-agent-communication.md)

**Q. Tricky interview question**

**Q**: "Two agents keep replying to each other forever. How do you detect and stop it?"

**A.** Add a max-hop counter in the message (or `recursion_limit` in LangGraph), a `final` message type that ends the run, loop detection (same payload hash repeated), and a timeout. Also fix the cause: a missing termination rule in the prompts. On limit, return a partial result with an error flag instead of continuing.

**Q1. What are the ways agents communicate?**

**A.** Direct messages, shared state (blackboard) and a message bus (pub/sub or queue).

**Q2. Why use structured messages?**

**A.** They can be validated, parsed, logged and replayed; free text is ambiguous and error-prone.

**Q3. Shared state versus message passing?**

**A.** Shared state is simple and good for small workflows, but agents may overwrite each other. Message passing isolates agents, scales better and is easier to audit, but needs routing code.

**Q4. What is a trace id?**

**A.** One id attached to every message of a request, so all LLM calls and messages can be grouped in logs or LangSmith.

**Q5. How do you keep communication cost low in a 10-agent system?**

**A.** Send summaries or references (ids, not full documents), use typed fields, address messages so each agent reads only its own, store big artifacts in a database and pass keys, compress history with summarisation, and cap hops.

## [349. Supervisor Architecture](../../ai-engineer-notes/12-multi-agent/349-supervisor-architecture.md)

**Q. Tricky interview question**

**Q**: "Your supervisor is the bottleneck: every worker call needs two supervisor LLM calls and latency doubled. What can you do?"

**A.** Replace LLM routing with deterministic rules where the path is predictable (state-based `if` checks, as in the basic example). Use a small model for routing, run independent workers in parallel (fan-out), let workers hand off directly when the next step is obvious, and cache routing decisions for repeated task patterns. Keep the LLM supervisor only for ambiguous cases.

**Q1. What does a supervisor do?**

**A.** It chooses which worker runs next and when to finish, based on the task and current state.

**Q2. Why add a max-steps limit?**

**A.** To stop infinite loops and runaway cost when workers and supervisor keep bouncing.

**Q3. How is a supervisor different from a fixed chain?**

**A.** A chain has a fixed order; the supervisor decides dynamically, can skip or repeat steps.

**Q4. Weakness of a supervisor design?**

**A.** Single point of failure and extra LLM calls (latency/cost); the supervisor prompt can become complicated as workers grow.

**Q5. Supervisor has 25 workers and routing accuracy drops. What now?**

**A.** Make it hierarchical: group workers into teams with team supervisors, or add a retrieval step that shows only top-k relevant workers' descriptions. Evaluate routing accuracy on a labelled set.

## [350. Hierarchical Agents](../../ai-engineer-notes/12-multi-agent/350-hierarchical-agents.md)

**Q. Tricky interview question**

**Q**: "Adding a middle manager layer made answers worse. Why?"

**A.** Each layer compresses information (summaries lose details) and adds a chance of misrouting; this is like a game of telephone. Fix: pass structured fields, not prose; let workers write detailed artifacts to shared storage and pass only references; limit depth; test accuracy per level; flatten the hierarchy if a team has fewer than about 5 workers.

**Q1. What are hierarchical agents?**

**A.** Agents in levels: a top manager, team supervisors and workers, each delegating downward.

**Q2. Why not one flat supervisor?**

**A.** With many workers its prompt grows and routing accuracy and cost get worse.

**Q3. How do subgraphs help in LangGraph?**

**A.** A compiled graph can be used as a node, so each team is built and tested independently and then embedded in the parent graph.

**Q4. What goes wrong with deep hierarchies?**

**A.** Latency adds up per level, details are lost in summaries, and debugging gets harder.

**Q5. How do you design the interface between levels?**

**A.** A typed contract: task in (goal, constraints), result out (status, summary, artifact_ids, confidence). Large data goes into a store and only ids move between levels. Add timeouts and fallbacks per team so one team failure gives a partial answer.

## [351. Peer-to-Peer Agents](../../ai-engineer-notes/12-multi-agent/351-peer-to-peer-agents.md)

**Q. Tricky interview question**

**Q**: "In a swarm, two agents each think the other is better suited and bounce the user back and forth. How do you fix this?"

**A.** This is a handoff loop from overlapping or unclear responsibilities. Fixes: a hop limit and visited-agent counter, rules that an agent must answer if it was already visited, clearer role boundaries and handoff criteria in prompts, a fallback "owner" agent (or human) after N hops, and trace review to see which phrases trigger the bounce.

**Q1. What is a peer-to-peer agent system?**

**A.** Agents hand off directly to each other without a central supervisor.

**Q2. Name one benefit and one risk.**

**A.** Benefit: no central bottleneck and fewer LLM calls. Risk: loops and unpredictable paths.

**Q3. What should a handoff contain?**

**A.** Target agent, reason and a concise context summary (plus any structured data needed).

**Q4. Supervisor versus network pattern?**

**A.** Supervisor centralises decisions (predictable, easier to control, extra calls). Network decentralises (faster, flexible, harder to debug).

**Q5. How do you make a swarm production-safe?**

**A.** Hop and time limits, loop detection, typed handoffs, persisted active-agent per session, tracing of the path, a human-escalation fallback, and tests that replay recorded conversations to confirm routing stays stable after prompt changes.

## [352. Specialist Agents](../../ai-engineer-notes/12-multi-agent/352-specialist-agents.md)

**Q. Tricky interview question**

**Q**: "Router sends a 'smartwatch with cotton strap' to the textile agent, and the answer is wrong. How do you handle borderline products?"

**A.** Specialist routing has hard edge cases. Let the router return top-2 candidates with scores, run both specialists in parallel when the margin is small, then use a validator (or a judge with chapter notes) to pick, or escalate to a human when both are low confidence. Also log such cases and add them to the router's evaluation set and few-shot examples. Specialists must report `in_domain` and confidence so the system can detect misrouting.

**Q1. What is a specialist agent?**

**A.** An agent focused on one narrow domain with its own prompt, knowledge and tools.

**Q2. Why are specialists more accurate?**

**A.** Shorter, domain-specific context, relevant retrieval only, fewer tools to confuse the model.

**Q3. How does the system choose a specialist?**

**A.** A router (rules, embeddings similarity or an LLM classifier) selects based on the input.

**Q4. How do you handle questions outside every specialist's domain?**

**A.** A generalist fallback, a clarification question, or human escalation, plus logging.

**Q5. How do you decide between fine-tuning and RAG for a specialist?**

**A.** Use RAG first for changing knowledge (rulings, notes updated often). Fine-tune only for stable style/format or latency needs. Measure on the domain test set; combine them if needed.

## [353. Orchestrator Agent](../../ai-engineer-notes/12-multi-agent/353-orchestrator-agent.md)

**Q. Tricky interview question**

**Q**: "The orchestrator's plan sometimes misses sub-tasks (35 of 40 invoice lines processed). How do you guarantee completeness?"

**A.** Do not trust the LLM for counting. Create sub-tasks deterministically in code when the structure is known (one per line). When the LLM must plan, validate the plan against the input (coverage check), compare the number of results with the number of expected items, reconcile by id, retry the missing ids, and fail loudly or flag for review if still missing. Give each sub-task a stable id.

**Q1. What is an orchestrator agent?**

**A.** An agent that plans sub-tasks dynamically, delegates them to workers and combines results.

**Q2. Orchestrator versus supervisor?**

**A.** A supervisor loops and picks the next worker step by step; an orchestrator plans a set of sub-tasks up front (often parallel) and then synthesises. They are often combined.

**Q3. Which LangGraph API creates a dynamic number of workers?**

**A.** `Send`, returned from a conditional edge, with a reducer (e.g. `operator.add`) in the state.

**Q4. How do you handle partial failures?**

**A.** Per-item try/except, retries with backoff, return successes plus an error list, and queue failures for human review.

**Q5. How do you control cost and rate limits for 1,000 sub-tasks?**

**A.** Concurrency semaphore, batching, cheap model for workers, caching duplicate items, Batch API for non-urgent jobs, backoff on 429, a token budget per job and progress tracking via job ids.

## [354. Researcher + Writer Pattern](../../ai-engineer-notes/12-multi-agent/354-researcher-writer-pattern.md)

**Q. Tricky interview question**

**Q**: "Writer output includes a plausible fact that is not in the notes. How do you prevent it?"

**A.** Constrain the prompt ("use only the notes; if missing say unknown"), give the writer no tools, require citations per sentence, add an automatic grounding check (all citations exist; optionally an NLI/LLM-judge confirming each claim is supported), use temperature 0-0.3, and add a critic step (next topics). Log ungrounded drafts as evaluation failures.

**Q1. What does the researcher produce?**

**A.** Structured notes with sources, not prose.

**Q2. Why separate writer from researcher?**

**A.** Cleaner context, easier grounding checks, independent testing and different model choices.

**Q3. How do you make output traceable?**

**A.** Source ids on every note, citations in the draft, and a check that cited ids exist.

**Q4. What if research sources conflict?**

**A.** Researcher records both with confidence and recency; writer states the conflict or a rule (newest ruling wins); escalate if material.

**Q5. How would you scale the pattern for 100 reports per hour?**

**A.** Async parallel retrieval, caching of retrieved notes per topic, cheap model for research summarisation and better model for writing, queues with concurrency limits, a grounding check as a quality gate, and tracing to find slow sources.

## [355. Planner + Executor Pattern](../../ai-engineer-notes/12-multi-agent/355-planner-executor-pattern.md)

**Q. Tricky interview question**

**Q**: "Plan has 6 steps, step 3 fails. Should you retry, replan, or abort?"

**A.** Classify the failure. Transient (timeout, 429): retry with backoff, no replan. Wrong input or missing data: replan with the error as context. Policy or impossible goal: abort and tell the user. Keep a replan budget (for example 2) and make steps idempotent so retries are safe. Never let the executor silently skip a failed step, later steps depend on it.

**Q1. [Easy] What are the two roles?**

**A.** Planner makes the ordered steps; Executor performs one step at a time using tools.

**Q2. [Easy] Why is it cheaper than pure ReAct?**

**A.** The big model plans once; a smaller model executes simple steps with short context.

**Q3. [Medium] What is a replanner?**

**A.** A node that looks at completed steps and results and either finishes or rewrites the remaining plan.

**Q4. [Medium] Static plan vs dynamic plan?**

**A.** Static is predictable and cheap but breaks on surprises. Dynamic (replanning) adapts but costs more tokens and needs loop limits.

**Q5. [Hard] How do you evaluate a planner?**

**A.** Score plan validity (every step maps to a tool), completeness, minimality (no useless steps), and final task success on a test set. Track steps per task, replan rate, and cost per success.

## [356. Critic + Generator Pattern](../../ai-engineer-notes/12-multi-agent/356-critic-generator-pattern.md)

**Q. Tricky interview question**

**Q**: "The critic always approves. Quality did not improve. Why?"

**A.** Same model and similar prompt create self-preference bias: the critic likes its own style. Fixes: use a different (or stronger) model as critic, give a strict rubric with required evidence, ask for issues first and decision last, include deterministic checks (regex, schema, database lookups) that do not use an LLM, test the critic on known-bad drafts and measure its recall of errors.

**Q1. [Easy] What does the critic return?**

**A.** A verdict (approved or not), a score and specific issues to fix, ideally as structured JSON.

**Q2. [Easy] Why a separate critic instead of asking the generator to double-check?**

**A.** A fresh prompt with a strict rubric (and maybe another model) is less biased and easier to evaluate.

**Q3. [Medium] How do you stop endless revisions?**

**A.** Max rounds, score threshold, and stop if the score does not improve. Return the best draft and flag it.

**Q4. [Medium] Can the critic be non-LLM?**

**A.** Yes. Schema validation, regex, tariff-table lookups and unit tests are cheaper and more reliable. Combine them with an LLM critic for style and reasoning.

**Q5. [Hard] How do you measure whether the pattern is worth its cost?**

**A.** Compare with and without critic on a labelled set: error rate, human edits per output, latency and cost. If the gain in accuracy per extra dollar is small, reduce to one revision or use deterministic checks only.

## [357. Agent State Sharing](../../ai-engineer-notes/12-multi-agent/357-agent-state-sharing.md)

**Q. Tricky interview question**

**Q**: "Two agents run in parallel and both update `confidence`. Final value is random. What is wrong and how do you fix it?"

**A.** A last-write-wins field with parallel writers is a race. Fix by design: separate fields (`classifier_conf`, `validator_conf`) and compute the final value in a later join node, or use an explicit reducer (for example `min`), so the result is deterministic. Also add tests that run parallel branches repeatedly.

**Q1. [Easy] What is shared state?**

**A.** One typed object all agents read and write, used instead of passing long messages.

**Q2. [Easy] What is a reducer?**

**A.** A function that tells how to combine the old value and an update, for example overwrite or list append.

**Q3. [Medium] Why return partial updates from nodes?**

**A.** It avoids overwriting fields the node does not own, lets the framework merge parallel results, and keeps nodes simple.

**Q4. [Medium] Where should state live in production?**

**A.** In a checkpointer backed by Postgres, Redis or SQLite so it survives restarts and supports resume. Not in process memory.

**Q5. [Hard] How do you keep shared state from growing without bound?**

**A.** Store large artifacts (documents) outside and keep only ids in state, trim or summarise message lists, use TTLs, and give each agent a filtered view so prompts stay small.

## [358. Agent Context Management](../../ai-engineer-notes/12-multi-agent/358-agent-context-management.md)

**Q. Tricky interview question**

**Q**: "After you trimmed context, the agent became cheaper but started making wrong tariff decisions. What happened?"

**A.** Trimming removed information the agent needed (for example a customer constraint stated early or a prior decision). Fixes: separate "must-keep" facts into structured state (constraints, decisions) that is always included; trim only chatter; summarise instead of dropping; evaluate with regression tests before and after the trimming change; pick budgets from measured accuracy, not guesses.

**Q1. [Easy] Why not give every agent the whole conversation?**

**A.** It costs more, is slower, may exceed the window, and distracts the model. It may also leak sensitive data.

**Q2. [Easy] What is context trimming?**

**A.** Keeping only the most recent or most important messages that fit a token budget.

**Q3. [Medium] Trimming vs summarising?**

**A.** Trimming drops old content (cheap, loses info). Summarising compresses it (costs an LLM call, keeps the gist). Often combine both.

**Q4. [Medium] How do you handle huge tool outputs?**

**A.** Offload to storage, return a compact summary plus a reference id, and let the agent fetch details with a tool only if needed.

**Q5. [Hard] Design context policy for 5 agents sharing a workflow.**

**A.** Define a per-role view of state (allow-list), a per-agent token budget, must-keep structured memory, rolling summary for chat, redaction layer for PII, and monitoring of tokens per agent per run with alerts when a budget is exceeded.

## [359. Agent Conflict Resolution](../../ai-engineer-notes/12-multi-agent/359-agent-conflict-resolution.md)

**Q. Tricky interview question**

**Q**: "Three agents built on the same model all agree, yet the answer is wrong. Is majority voting enough?"

**A.** No. Same-model agents make correlated errors, so agreement is weak evidence. Increase diversity (different models, prompts, retrieval sources), add independent verification (rules, database lookups, tools), and calibrate against labelled data. Voting reduces random noise but not systematic bias.

**Q1. [Easy] Why do agents conflict?**

**A.** Different prompts, models, data and goals produce different outputs or incompatible actions.

**Q2. [Easy] Name two resolution strategies.**

**A.** Majority vote and a judge agent. Others: authority priority, deterministic validators, human escalation.

**Q3. [Medium] When is a judge agent better than voting?**

**A.** When there are only two agents, votes are close, or reasoning quality matters more than counts. The judge reads the arguments.

**Q4. [Medium] What is a deterministic validator's role?**

**A.** It rejects impossible answers (unknown code, rule violations) before voting, so hallucinations cannot win.

**Q5. [Hard] How do you prevent two agents from editing the same record?**

**A.** Field ownership, optimistic locking with version numbers, a single writer agent, or a queue that serialises writes. Reject stale writes and replan.

## [360. AutoGen Basics](../../ai-engineer-notes/12-multi-agent/360-autogen-basics.md)

**Q. Tricky interview question**

**Q**: "Your two-agent AutoGen team costs 10x a single call and sometimes loops. Why and how do you fix it?"

**A.** In group chats every agent sees the full growing transcript, so input tokens grow roughly quadratically with turns, and weak termination lets agents keep agreeing politely. Fixes: strict termination (`APPROVE` token + max messages), shorter system messages, cheaper models for reviewers, tools with deterministic checks, summarise long transcripts, and consider a graph (LangGraph) when the flow is fixed.

**Q1. [Easy] What is AutoGen?**

**A.** Microsoft's framework for multi-agent LLM apps in which agents collaborate through conversation.

**Q2. [Easy] What is a termination condition?**

**A.** A rule that ends the chat, such as a keyword like `APPROVE` or a maximum number of messages.

**Q3. [Medium] RoundRobin vs Selector team?**

**A.** RoundRobin gives each agent a turn in fixed order. Selector uses an LLM to pick the next speaker based on the conversation.

**Q4. [Medium] How do agents use tools in AutoGen 0.4+?**

**A.** Pass Python functions (sync or async, with type hints and docstrings) in `tools=[...]`; the agent calls them via function calling.

**Q5. [Hard] AutoGen vs LangGraph for a regulated workflow?**

**A.** LangGraph gives explicit control, checkpoints, human interrupts and determinism, better for regulated flows. AutoGen suits exploratory, conversational collaboration and code-execution scenarios. Often use LangGraph as the outer workflow and AutoGen inside one node.

## [361. CrewAI Basics](../../ai-engineer-notes/12-multi-agent/361-crewai-basics.md)

**Q. Tricky interview question**

**Q**: "A 3-agent CrewAI pipeline gives different results on the same input each run, and the output format breaks downstream code. How do you stabilise it?"

**A.** Set low temperature on the LLM, define `expected_output` precisely, enforce a schema using `output_pydantic` (or `output_json`) on the Task, validate the result in code and retry on failure, use deterministic tools for facts, and cap `max_iter`. Add evaluation tests with fixed examples. Never parse free text with regex when a schema is available.

**Q1. [Easy] What are the three core CrewAI objects?**

**A.** Agent (who), Task (what), Crew (the team and process that runs the tasks).

**Q2. [Easy] What does `kickoff` do?**

**A.** Starts the crew run, fills `{placeholders}` from `inputs`, and returns a CrewOutput.

**Q3. [Medium] Sequential vs hierarchical process?**

**A.** Sequential runs tasks in listed order passing outputs forward. Hierarchical adds a manager LLM that delegates and validates, costing more calls.

**Q4. [Medium] How do you get structured output?**

**A.** Use `output_pydantic=MyModel` on the Task so the output is validated against a pydantic model.

**Q5. [Hard] CrewAI vs LangGraph: how do you choose?**

**A.** CrewAI is faster to prototype and reads like a team org chart; LangGraph gives explicit state, branching, checkpoints and human-in-the-loop. For production workflows with audit needs choose LangGraph; use CrewAI for contained role-based sub-tasks.

## [362. Multi-Agent Memory](../../ai-engineer-notes/12-multi-agent/362-multi-agent-memory.md)

**Q. Tricky interview question**

**Q**: "A user corrected a fact two weeks ago, but the agent keeps using the old fact. Why, and how do you design memory to prevent it?"

**A.** Memory is append-only and the old fact still ranks high in retrieval. Fix with update semantics: store facts under stable keys and overwrite, keep `updated_at` and prefer newer, mark superseded items as inactive, run a consolidation job that resolves contradictions, and let user corrections have higher priority. Add tests where a fact changes.

**Q1. [Easy] Why do agents need memory?**

**A.** LLMs are stateless, so memory carries facts, decisions and preferences across steps and sessions.

**Q2. [Easy] Name three memory scopes.**

**A.** Private (one agent), shared (team or run), long-term (user or organisation).

**Q3. [Medium] Short-term vs long-term memory in LangGraph?**

**A.** Short-term is graph state saved by a checkpointer per thread. Long-term is a Store shared across threads, organised by namespaces.

**Q4. [Medium] How do you stop memory leaks between users?**

**A.** Namespace every item by user or tenant, take identity from authentication, filter at query time, and test isolation.

**Q5. [Hard] How do you keep memory from growing forever and filling prompts with junk?**

**A.** TTLs, size caps, importance scoring, summarisation and dedupe jobs, retrieval limited to top-k with a similarity threshold, and periodic evaluation of recall quality.

## [363. Multi-Agent Tools](../../ai-engineer-notes/12-multi-agent/363-multi-agent-tools.md)

**Q. Tricky interview question**

**Q**: "The model calls `submit_declaration` twice because of a retry, and a duplicate filing is created. How do you prevent this?"

**A.** Write tools must be idempotent. Require an `idempotency_key` (for example hash of shipment id and version) that the backend de-duplicates, avoid automatic retries on writes, require human approval for high-risk tools, and record every attempt in an audit log. Retrying reads is fine; retrying writes without an idempotency key is a bug.

**Q1. [Easy] What is a tool in an agent system?**

**A.** A function with a name, description and argument schema that the LLM can ask the runtime to run.

**Q2. [Easy] Why should tool descriptions be clear?**

**A.** The model chooses tools by reading the descriptions and schemas. Vague text causes wrong or missed calls.

**Q3. [Medium] What is least privilege for tools?**

**A.** Each agent gets only the tools its role needs, and risky tools need extra checks like approval.

**Q4. [Medium] How do you handle tool errors?**

**A.** Return structured error messages to the agent so it can retry or adapt, set timeouts, retry only idempotent reads, and cap total tool calls.

**Q5. [Hard] How do you scale to 100 tools?**

**A.** Group tools by domain, route to specialist agents, use retrieval over tool descriptions to select a few tools per request, keep schemas compact, and measure tool-selection accuracy.

## [364. Multi-Agent Evaluation](../../ai-engineer-notes/12-multi-agent/364-multi-agent-evaluation.md)

**Q. Tricky interview question**

**Q**: "Your multi-agent system scores 92 percent, a single-agent baseline scores 91 percent but costs 5 times less. What do you do?"

**A.** A 1-point gain may be within noise; check confidence intervals and per-category breakdown. If the multi-agent is better only on a hard slice (for example ambiguous products), route only those cases to it (a router). Otherwise, ship the single agent. Always report quality per dollar and latency, not accuracy alone.

**Q1. [Easy] What is a golden dataset?**

**A.** A set of inputs with verified expected outputs used to measure the system repeatedly.

**Q2. [Easy] Outcome vs trajectory evaluation?**

**A.** Outcome checks the final result. Trajectory checks the path: tools used, order, hand-offs, and number of steps.

**Q3. [Medium] What is LLM-as-judge and its risk?**

**A.** An LLM scores outputs against a rubric. Risks: bias toward its own style, verbosity bias, inconsistency. Mitigate with clear rubrics, calibration against human labels, and pairwise comparisons.

**Q4. [Medium] How do you find which agent is the weak one?**

**A.** Unit-eval each agent with fixed inputs, inspect traces for first error, and compute per-agent error attribution.

**Q5. [Hard] How do you handle non-determinism in evals?**

**A.** Low temperature, fixed seeds where possible, multiple runs per case, report mean and variance, use enough cases for statistical power, and compare with significance tests before deciding.

## [365. Multi-Agent Best Practices](../../ai-engineer-notes/12-multi-agent/365-multi-agent-best-practices.md)

**Q. Tricky interview question**

**Q**: "Leadership wants 'more agents for more intelligence'. How do you respond?"

**A.** More agents add cost, latency, and failure surface (each hand-off can lose information). Intelligence comes from better context, tools and evaluation, not agent count. Show a benchmark: baseline single agent vs team, with accuracy, cost and p95. Add agents only for clear reasons: different tools or permissions, parallelism, independent verification, or separate context windows.

**Q1. [Easy] When should you not use multiple agents?**

**A.** When a single prompt, chain or tool-using agent already meets quality. Extra agents add cost and failure points.

**Q2. [Easy] Why trace every run?**

**A.** To debug failures, attribute cost, audit decisions and build evaluation datasets from real traffic.

**Q3. [Medium] How do you keep costs under control?**

**A.** Cheap models for simple agents, minimal context per agent, step and token budgets, caching, deterministic code instead of LLM where possible.

**Q4. [Medium] How do you make agent teams safe?**

**A.** Least-privilege tools, validators, human approval for risky actions, idempotent writes, prompt-injection defences, and audit logs.

**Q5. [Hard] How do you roll out a new multi-agent version?**

**A.** Offline eval on a golden set, shadow mode on live traffic, canary to a small percent, compare metrics (accuracy, escalation rate, cost, latency), automatic rollback, and continuous sampling for human review.
