# Patterns Deep Q&A

## Important scenario Q&A

**Q. How do you decide whether a reviewer agent is worth adding?**

**A.** Compare caught errors, false rejects, latency and cost against the simpler baseline on the same hard cases.

## [166. Agent Patterns Overview](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/166-agent-patterns-overview.md)

**Q. What is the main interview takeaway from Agent Patterns Overview?**

**A.** Choose a workflow pattern by identifying who selects the next action, where state lives, and how execution stops.

**Q. How can you practise or verify this topic?**

**A.** Compare a fixed tariff lookup pipeline with a bounded agent. Measure unsupported answers and p95 latency.

[Related lessons](../../../ai-engineer-notes/10-agents) · [Reference](https://www.anthropic.com/research/building-effective-agents)

## [167. Augmented LLM Pattern](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/167-augmented-llm-pattern.md)

**Q. What is the main interview takeaway from Augmented LLM Pattern?**

**A.** An augmented LLM combines inference with retrieval, tools or memory. Keep retrieved evidence separate from instructions.

**Q. How can you practise or verify this topic?**

**A.** Add a read-only tariff lookup and require the answer to cite the returned rule ID.

[Related lessons](../../../ai-engineer-notes/10-agents) · [Reference](https://www.anthropic.com/research/building-effective-agents)

## [168. Prompt Chaining Pattern](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/168-prompt-chaining-pattern.md)

**Q. What is the main interview takeaway from Prompt Chaining Pattern?**

**A.** Prompt chaining feeds validated output from one model call into the next. Each transition needs an explicit schema.

**Q. How can you practise or verify this topic?**

**A.** Extract product attributes, validate them, then classify. Feed malformed extraction into the validator.

[Related lessons](../../../ai-engineer-notes/10-agents) · [Reference](https://www.anthropic.com/research/building-effective-agents)

## [169. Routing Pattern — Deep](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/169-routing-pattern-deep.md)

**Q. What is the main interview takeaway from Routing Pattern — Deep?**

**A.** A router selects a workflow from a finite set. Define an explicit route for ambiguous inputs.

**Q. How can you practise or verify this topic?**

**A.** Route rate questions, evidence disputes, and unknown requests to distinct handlers. Measure misroutes per intent.

[Related lessons](../../../ai-engineer-notes/10-agents) · [Reference](https://www.anthropic.com/research/building-effective-agents)

## [170. Parallelization Pattern — Deep](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/170-parallelization-pattern-deep.md)

**Q. What is the main interview takeaway from Parallelization Pattern — Deep?**

**A.** Parallelize independent tasks. Bound concurrency and define what happens when a branch fails.

**Q. How can you practise or verify this topic?**

**A.** Fetch country rules and product evidence concurrently. Simulate a timeout in each branch.

[Related lessons](../../../ai-engineer-notes/10-agents) · [Reference](https://www.anthropic.com/research/building-effective-agents)

## [171. Orchestrator-Workers Pattern](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/171-orchestrator-workers-pattern.md)

**Q. What is the main interview takeaway from Orchestrator-Workers Pattern?**

**A.** An orchestrator decomposes a request into work items at runtime. Workers return bounded results for synthesis.

**Q. How can you practise or verify this topic?**

**A.** Split a multi-product shipment into work items. Check for missing results and cap the number of workers.

[Related lessons](../../../ai-engineer-notes/10-agents) · [Reference](https://www.anthropic.com/research/building-effective-agents)

## [172. Evaluator-Optimizer Pattern](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/172-evaluator-optimizer-pattern.md)

**Q. What is the main interview takeaway from Evaluator-Optimizer Pattern?**

**A.** An evaluator applies explicit criteria to a candidate, and an optimizer revises it within a budget.

**Q. How can you practise or verify this topic?**

**A.** Score evidence completeness before accepting a tariff explanation. Stop after two unsuccessful revisions.

[Related lessons](../../../ai-engineer-notes/10-agents) · [Reference](https://www.anthropic.com/research/building-effective-agents)

## [173. Fully Autonomous Agent Pattern](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/173-fully-autonomous-agent-pattern.md)

**Q. What is the main interview takeaway from Fully Autonomous Agent Pattern?**

**A.** An autonomous agent can choose actions dynamically. Restrict the action space and impose runtime, step and cost limits.

**Q. How can you practise or verify this topic?**

**A.** On synthetic catalogue data, stop once evidence suffices or the budget expires. Require review for submissions.

[Related lessons](../../../ai-engineer-notes/10-agents) · [Reference](https://www.anthropic.com/research/building-effective-agents)

## [174. Tool Use Pattern — Deep](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/174-tool-use-pattern-deep.md)

**Q. What is the main interview takeaway from Tool Use Pattern — Deep?**

**A.** Tool use requires validated parameters, execution permissions, stable outputs and clear failure semantics.

**Q. How can you practise or verify this topic?**

**A.** Reject unknown rule IDs and record whether a lookup returned data, timed out, or denied access.

[Related lessons](../../../ai-engineer-notes/10-agents) · [Reference](https://www.anthropic.com/research/building-effective-agents)

## [175. ReAct Pattern — Deep](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/175-react-pattern-deep.md)

**Q. What is the main interview takeaway from ReAct Pattern — Deep?**

**A.** ReAct alternates model-selected actions and observations. Persist actionable events for diagnosis and constrain the loop.

**Q. How can you practise or verify this topic?**

**A.** Allow two read-only evidence lookups and stop on a repeated identical request.

[Related lessons](../../../ai-engineer-notes/10-agents) · [Reference](https://www.anthropic.com/research/building-effective-agents)

## [176. Plan and Execute — Deep](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/176-plan-and-execute-deep.md)

**Q. What is the main interview takeaway from Plan and Execute — Deep?**

**A.** Separate planning from execution when you need to inspect or revise dependencies before work starts.

**Q. How can you practise or verify this topic?**

**A.** Represent tasks with dependencies and validate the plan for cycles before dispatch.

[Related lessons](../../../ai-engineer-notes/10-agents) · [Reference](https://www.anthropic.com/research/building-effective-agents)

## [177. Reflection Pattern — Deep](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/177-reflection-pattern-deep.md)

**Q. What is the main interview takeaway from Reflection Pattern — Deep?**

**A.** Reflection revisits an attempt using feedback. Require a concrete change to justify another attempt.

**Q. How can you practise or verify this topic?**

**A.** Revise a tariff explanation only when a reviewer identifies a missing cited rule.

[Related lessons](../../../ai-engineer-notes/10-agents) · [Reference](https://www.anthropic.com/research/building-effective-agents)

## [178. Self-Critique Pattern](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/178-self-critique-pattern.md)

**Q. What is the main interview takeaway from Self-Critique Pattern?**

**A.** Self-critique asks the same model to inspect its output. External evidence is valuable because failure modes can repeat.

**Q. How can you practise or verify this topic?**

**A.** Compare unsupported-claim detection with and without a deterministic citation checker.

[Related lessons](../../../ai-engineer-notes/10-agents) · [Reference](https://www.anthropic.com/research/building-effective-agents)

## [179. Self-Consistency Pattern](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/179-self-consistency-pattern.md)

**Q. What is the main interview takeaway from Self-Consistency Pattern?**

**A.** Self-consistency aggregates multiple independently sampled answers. Agreement may reflect shared bias.

**Q. How can you practise or verify this topic?**

**A.** Vote on canonical product codes and send ties or evidence disagreements to review.

[Related lessons](../../../ai-engineer-notes/10-agents) · [Reference](https://www.anthropic.com/research/building-effective-agents)

## [180. Tree of Thought — Deep](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/180-tree-of-thought-deep.md)

**Q. What is the main interview takeaway from Tree of Thought — Deep?**

**A.** Tree-of-thought style search explores multiple candidate branches with a scoring and pruning rule.

**Q. How can you practise or verify this topic?**

**A.** Explore candidate product categories with bounded width, and prune those that conflict with verified attributes.

[Related lessons](../../../ai-engineer-notes/10-agents) · [Reference](https://www.anthropic.com/research/building-effective-agents)

## [181. Chain of Thought — Deep](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/181-chain-of-thought-deep.md)

**Q. What is the main interview takeaway from Chain of Thought — Deep?**

**A.** Stepwise decomposition can help solve multi-part tasks. Evaluate checkable outcomes and request concise evidence summaries.

**Q. How can you practise or verify this topic?**

**A.** Ask for product attributes, rule ID and a short justification, then validate each field independently.

[Related lessons](../../../ai-engineer-notes/10-agents) · [Reference](https://www.anthropic.com/research/building-effective-agents)

## [182. Debate Pattern](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/182-debate-pattern.md)

**Q. What is the main interview takeaway from Debate Pattern?**

**A.** Debate collects distinct positions and applies a resolution rule. Require independent evidence before participants see each other’s answers.

**Q. How can you practise or verify this topic?**

**A.** Have two reviewers cite rules separately and record whether adjudication improves held-out accuracy.

[Related lessons](../../../ai-engineer-notes/10-agents) · [Reference](https://www.anthropic.com/research/building-effective-agents)

## [183. Critic Pattern](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/183-critic-pattern.md)

**Q. Tricky interview question**

Your critic approves 98% of drafts, yet users still report wrong HS codes. What is wrong, and how do you fix it?

**A.** The critic is probably a "yes-man": same model family, no ground truth, and a loose rubric. An LLM critic can only catch errors it can recognise from text. Fixes: (1) add deterministic checks first (regex, lookup in the official tariff table) and use the LLM critic only for what rules cannot check; (2) build a labelled eval set of known-bad drafts and measure the critic's recall on it; (3) have the critic verify claims against retrieved evidence instead of its own memory; (4) use a different, stronger model; (5) track approval rate and disagreement with human review as a metric. A critic with no ground truth is a confidence amplifier, not a verifier.

**Q1. (Easy) What does a critic agent do?**

**A.** It reviews another agent's output against a rubric and returns a structured verdict with issues. It judges, it does not rewrite.

**Q2. (Medium) Why separate the critic from the worker?**

**A.** Self-review is biased; the model tends to defend its own output. A separate call with a different prompt (and maybe model) gives an independent view and a clean place to attach a rubric, logging and metrics.

**Q3. (Hard) How do you stop a critic from being too lenient or too harsh?**

**A.** Calibrate on a labelled set, measure precision and recall of its rejections, use explicit scored criteria, and tune a threshold. Combine with deterministic validators for hard rules.

**Q4. (Hard) Critic vs guardrail vs evaluator: what is the difference?**

**A.** A guardrail blocks unsafe or invalid input/output in the live path (usually fast, rule-based). A critic is a quality judge in the live path that may trigger retries. An evaluator runs offline over many samples to measure quality. They can share the same rubric code.

**Q5. (System Design) Design a critic layer for a tariff-classification API serving 50 requests per second.**

**A.** Worker returns a draft; run cheap deterministic checks first (format, table lookup); only borderline cases go to an LLM critic (small model, strict JSON schema, 3-5 s timeout). Run the critic async and in parallel across requests with a concurrency limit. On reject, return a "needs review" status or hand to the loop in note 184, with a max-attempt cap. Log verdicts, rubric version and tokens; sample a percentage for human audit to detect critic drift; cache verdicts by hash of (product, code).

## [184. Generator-Critic Loop](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/184-generator-critic-loop.md)

**Q. Tricky interview question**

Your loop averages 2.8 rounds and costs triple what you budgeted. Quality barely improved after round 1. What do you do?

**A.** Measure per-round gain: if round 2 and 3 rarely flip a rejection into approval, the loop is wasting money. Options: lower MAX_ROUNDS to 2, make the generator better in round 1 (few-shot, better prompt), make critic feedback more actionable, stop early when the score stops improving (plateau detection) or when the same issue repeats twice, and use a cheaper model for revisions. Also check whether the critic is too strict about cosmetic issues; split issues into blocking and advisory so only blocking ones trigger another round. Track "approved at round k" as a histogram to choose the cap with data.

**Q1. (Easy) What are the two roles in the loop?**

**A.** Generator creates or revises the draft; critic reviews it and returns issues.

**Q2. (Medium) How do you prevent infinite loops?**

**A.** A hard round cap, a framework recursion limit as backup, plateau detection, and a defined fallback result (best draft plus `needs_human_review`).

**Q3. (Hard) What is "reward hacking" in this loop?**

**A.** The generator learns to satisfy the critic's wording instead of the real goal (for example, inventing a source string so "source:" appears). Mitigate with checks that verify the source really exists, a different critic model, and periodic human audits.

**Q4. (Hard) How do you make this loop resumable after a crash?**

**A.** Persist state each round (LangGraph checkpointer, or your own DB row keyed by request id) including round number and feedback. On restart, resume from the last completed node instead of regenerating.

**Q5. (System Design) Design this loop for 1,000 concurrent requests with a 10 s p95 latency goal.**

**A.** Async workers, a concurrency semaphore per LLM provider, MAX_ROUNDS=2, per-call timeouts (about 3 s), small critic model, early exit on approval, queue for rejected cases that go to human review, and metrics: rounds histogram, approval rate, tokens per request, p95 latency.

## [185. Ensemble Pattern](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/185-ensemble-pattern.md)

**Q. Tricky interview question**

Your 5-model ensemble is 3x the cost of one model but accuracy rose only 1 point. Why, and what now?

**A.** Errors are correlated: the models share training data and similar failure modes, so they are wrong on the same items. Ensembles help only with independent errors. Check pairwise error correlation on an eval set. Fixes: add diversity (retrieval-grounded agent, rule-based classifier, different prompt framings), drop redundant members, and use the ensemble selectively: run a single cheap model first and invoke the panel only on low-confidence items. Measure marginal accuracy per extra member and stop at the knee.

**Q1. (Easy) What is an ensemble of agents?**

**A.** Several agents answer the same task independently and their outputs are combined, usually by voting.

**Q2. (Medium) Majority vote vs weighted vote vs judge?**

**A.** Majority is simple but treats all equal. Weighted uses measured accuracy per member. A judge model reads all answers and reasons, but adds cost and its own bias.

**Q3. (Hard) Why use an odd number of members?**

**A.** To avoid ties in binary or small-label votes; with more labels you still need a tie-break rule (weights or judge).

**Q4. (Hard) How do you evaluate whether the ensemble is worth it?**

**A.** On a labelled set compare accuracy, cost and latency of single model vs ensemble, measure error correlation, and compute cost per correct answer.

**Q5. (System Design) Design an ensemble classifier for 100 requests per second.**

**A.** Cheap model first; if its confidence is below a threshold, fan out to a panel in parallel with per-call timeouts and a quorum rule; aggregate with weights learned from eval data; escalate low agreement to a review queue; cache by input hash; monitor agreement rate, per-member accuracy and cost.

## [186. Router Pattern — Deep](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/186-router-pattern-deep.md)

**Q. Tricky interview question**

Users often send multi-intent messages: "What is the HS code for a laptop and what duty will I pay in India?" Your router picks one route and half the question is lost. How do you fix it?

**A.** Detect multi-intent. Options: (1) router returns a list of routes with sub-queries and you run specialists in parallel then merge (this becomes scatter-gather, note 191); (2) a planner decomposes the query first; (3) route to a supervisor agent (note 187) that can call both specialists; (4) ask the user to split the question. Keep the router single-label for simple traffic and add the multi-label path behind a classifier flag so cost stays low. Add multi-intent cases to the routing eval set.

**Q1. (Easy) What does a router do?**

**A.** It picks which specialist handles a request, and only that. It does not generate the final answer.

**Q2. (Medium) Rule-based vs embedding vs LLM router?**

**A.** Rules are fastest and free but brittle; embeddings handle paraphrase cheaply but need examples; an LLM handles nuance but costs latency and money. Cascade them: rules, then embeddings, then LLM for the uncertain remainder.

**Q3. (Hard) How do you evaluate a router?**

**A.** Build a labelled set of queries with correct routes, measure accuracy, per-route precision and recall, and the cost of each type of misroute (some are worse than others). Re-run on every prompt or model change.

**Q4. (Hard) Router vs supervisor?**

**A.** A router makes one decision and exits. A supervisor stays in the loop, can call several workers, and decides after each result. Router is cheaper and simpler; supervisor is more flexible.

**Q5. (System Design) Design routing for 20 specialist agents with changing tools.**

**A.** Registry of agents with descriptions and example queries; embed descriptions for top-k retrieval; small LLM picks among top-k with enum output; confidence threshold plus general fallback; log all decisions; shadow-test new routing prompts against recorded traffic before rollout.

## [187. Supervisor Pattern — Deep](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/187-supervisor-pattern-deep.md)

**Q. Tricky interview question**

Your supervisor system is accurate but the supervisor becomes a bottleneck: every step needs a supervisor LLM call, latency is 6 s, and cost is high. How do you improve it without losing control?

**A.** Not every step needs LLM reasoning. (1) Encode known dependencies as a static graph or plan (classifier then duty), and use the LLM supervisor only for branches that need judgment. (2) Run independent workers in parallel in one supervisor turn. (3) Use a small model for supervisor decisions and a larger one only for the final synthesis. (4) Cache decisions for repeated state patterns. (5) Stream partial results to the user. This turns the supervisor from a per-step LLM into a hybrid: deterministic workflow with an LLM at decision points.

**Q1. (Easy) What is a supervisor agent?**

**A.** A central agent that decides which worker acts next, collects results, and decides when the task is finished.

**Q2. (Medium) Supervisor vs router?**

**A.** A router decides once and hands off. A supervisor stays in control across many steps and can call several workers in sequence or parallel.

**Q3. (Hard) What are the failure modes?**

**A.** Bottleneck and single point of failure, endless delegation loops, context bloat, wrong worker choice early causing cascading errors, and cost from per-step LLM calls. Mitigate with step caps, compact state, validation of decisions and a hybrid static plan.

**Q4. (Hard) Flat supervisor vs hierarchical supervisors?**

**A.** Flat: one supervisor with all workers, simple but crowded when there are many. Hierarchical: top supervisor delegates to team supervisors (research team, tariff team); each has few workers and a small prompt, but adds latency and complexity.

**Q5. (System Design) Design a supervisor system for tariff, compliance and shipping cost with audit requirements.**

**A.** Supervisor with typed state and an enum decision; every decision and worker call is logged with inputs and outputs for audit; checkpoint state after each step for resume; per-worker timeouts and retries; early exit on legal blocks; human-in-the-loop approval before any irreversible action; budget limits for steps and tokens.

## [188. Swarm Pattern — Deep](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/188-swarm-pattern-deep.md)

**Q. Tricky interview question**

Why does a swarm often feel faster than a supervisor system, yet is harder to debug and govern?

**A.** Faster because no coordinator LLM call sits between steps: the agent already in control picks the next owner, so there is one hop less per transfer. Harder to debug because control flow is emergent: no single component owns the plan, so a wrong handoff decision is distributed across prompts. Governance suffers too: budgets, audit and stop rules must be enforced by a shared runtime, not by a boss agent. Mitigations: an allow-list of handoffs, a trail logged on every turn, a max-handoff cap, evaluation of handoff accuracy, and falling back to a supervisor for sensitive flows (payments, legal).

**Q1. (Easy) What is a swarm of agents?**

**A.** Peer agents that hand the conversation to each other without a central coordinator.

**Q2. (Medium) Swarm vs supervisor?**

**A.** Supervisor: central control, more predictable, one extra LLM call per step. Swarm: decentralized, lower coordination overhead, emergent control flow.

**Q3. (Hard) How do you prevent infinite handoffs?**

**A.** Max handoff count, trail tracking to block cycles, an allow-list graph, and an escalation path to a human or supervisor.

**Q4. (Hard) What state should travel on handoff?**

**A.** The conversation history (possibly summarized), structured variables (hs_code, user_id), and the reason for the handoff. Not raw private tool outputs the next agent should not see.

**Q5. (System Design) Design a support swarm for tariff questions across 5 specialties.**

**A.** Triage entry agent; specialists with small prompts and an allow-list; shared structured context in Redis or a DB keyed by session; handoff cap of about 4; escalation to humans; trace every handoff with reason; evaluation set of conversations with labelled correct owners; canary new agents.

## [189. Handoff Pattern](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/189-handoff-pattern.md)

**Q. Tricky interview question**

After a handoff, the user says "go back to the previous agent". How do you support this safely, and what state must you keep?

**A.** Keep a stack or trail of agents and the packet for each transfer. A "return" is another handoff, validated by the same allow-list, whose packet carries what the second agent learned (for example the compliance result). Do not let the old agent restart from scratch: give it the updated shared state. Also guard against loops (A to B to A to B) using a cap, and decide who owns the conversation at all times (exactly one active agent). If the previous agent was only a helper, consider agent-as-tool instead, so control never left the caller.

**Q1. (Easy) What is a handoff?**

**A.** Transfer of conversation ownership from one agent to another with context.

**Q2. (Medium) Handoff vs agent-as-tool?**

**A.** Handoff: the new agent talks to the user from now on. Agent-as-tool: the caller invokes a sub-agent for a result, then continues itself.

**Q3. (Hard) What belongs in the packet and what must be excluded?**

**A.** Include reason, short summary, required structured fields, user intent. Exclude secrets, tokens, unrelated PII and bulky tool outputs.

**Q4. (Hard) How do you test handoffs?**

**A.** A labelled set of conversations with the expected target agent, precision and recall per route, tests that illegal targets are rejected, and replay of production traces after each prompt change.

**Q5. (System Design) Design handoff infrastructure for 10 agents owned by different teams.**

**A.** A registry with agent name, capabilities, allowed inbound edges; a versioned packet schema; validation and redaction middleware; audit log; timeouts and a fallback to a human; contract tests per agent pair; metrics: handoff rate, loop rate, re-ask rate after handoff.

## [190. Map-Reduce Pattern — Deep](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/190-map-reduce-pattern-deep.md)

**Q. Tricky interview question**

Your map-reduce summary of 500 documents misses a fact that only appears when two documents are read together. Why, and how do you fix it?

**A.** Map isolates chunks, so cross-chunk relationships are invisible to map calls, and the reduce step only sees compressed partials. Fixes: (1) map extracts structured facts and entities, not summaries, so reduce can join them; (2) use overlapping windows or group related documents (by customer or shipment id) into the same chunk before mapping; (3) add a second pass: reduce finds candidate links, then a targeted "refine" call reads the original source passages; (4) hierarchical reduce with rich intermediate state. Map-reduce suits decomposable tasks; if the task needs global reasoning, consider a retrieval-based or iterative refine approach.

**Q1. (Easy) What are map and reduce in LLM workflows?**

**A.** Map applies the same prompt to each chunk in parallel; reduce combines the partial outputs into the final answer.

**Q2. (Medium) Map-reduce vs refine vs stuff?**

**A.** Stuff: put everything in one prompt (simple, limited by context). Map-reduce: parallel, scalable, loses cross-chunk links. Refine: sequential, carries a running answer across chunks, better coherence but slow.

**Q3. (Hard) What do you do when reduce input is too big?**

**A.** Hierarchical (tree) reduce: reduce groups of partials, then reduce the results again; or have map emit compact structured data and merge with code.

**Q4. (Hard) How do you control cost and rate limits?**

**A.** Bounded concurrency, small chunk prompts, a cheaper model for map, caching per chunk hash, retries with backoff, and a token budget per job.

**Q5. (System Design) Design a service that processes 10,000 invoices per day with 200 lines each.**

**A.** Queue-based workers; chunk per invoice section; map with a cheap model and strict JSON schema; per-chunk idempotency key and cache; reduce in code; results store with coverage and failures; dead-letter queue for failed chunks; metrics for tokens per invoice and failure rate.

## [191. Scatter-Gather Pattern](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/191-scatter-gather-pattern.md)

**Q. What is the main interview takeaway from Scatter-Gather Pattern?**

**A.** Scatter-gather dispatches work across branches and collects results under a deadline or quorum policy.

**Q. How can you practise or verify this topic?**

**A.** Query three internal catalogues and report partial coverage explicitly when one times out.

[Related lessons](../../../ai-engineer-notes/10-agents)

## [192. Pipeline Pattern](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/192-pipeline-pattern.md)

**Q. What is the main interview takeaway from Pipeline Pattern?**

**A.** A pipeline uses fixed stages with explicit contracts. Keep independently testable validation at stage boundaries.

**Q. How can you practise or verify this topic?**

**A.** Compose normalize, lookup and format stages. Reject malformed dates before lookup.

[Related lessons](../../../ai-engineer-notes/10-agents)

## [193. Event-Driven Pattern](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/193-event-driven-pattern.md)

**Q. What is the main interview takeaway from Event-Driven Pattern?**

**A.** An event-driven workflow processes messages that describe facts. Consumers need deduplication and schema compatibility.

**Q. How can you practise or verify this topic?**

**A.** Publish a completed-review event with its run ID and verify duplicate delivery creates only one record.

[Related lessons](../../../ai-engineer-notes/10-agents)

## [194. Reactive Pattern](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/194-reactive-pattern.md)

**Q. What is the main interview takeaway from Reactive Pattern?**

**A.** A reactive workflow runs on a change notification. Coalesce bursts and ignore stale versions.

**Q. How can you practise or verify this topic?**

**A.** Re-evaluate affected shipments when a rule update arrives. Send updates out of order to test version checks.

[Related lessons](../../../ai-engineer-notes/10-agents)

## [195. Proactive Pattern](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/195-proactive-pattern.md)

**Q. What is the main interview takeaway from Proactive Pattern?**

**A.** A proactive workflow starts from a clock or internal signal. Scope frequency, ownership and effects.

**Q. How can you practise or verify this topic?**

**A.** Generate a weekly digest of expiring rules and deduplicate notifications for each rule version.

[Related lessons](../../../ai-engineer-notes/10-agents)

## [196. Stateful vs Stateless](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/196-stateful-vs-stateless.md)

**Q. What is the main interview takeaway from Stateful vs Stateless?**

**A.** Stateless workers recover request context externally. Stateful flows maintain progress across steps.

**Q. How can you practise or verify this topic?**

**A.** Restart a worker mid-review and verify that persisted progress identifies the next safe action.

[Related lessons](../../../ai-engineer-notes/10-agents)

## [197. Push vs Pull Pattern](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/197-push-vs-pull-pattern.md)

**Q. What is the main interview takeaway from Push vs Pull Pattern?**

**A.** Push delivers an event to subscribers. Pull lets workers fetch at their own rate and simplifies backpressure.

**Q. How can you practise or verify this topic?**

**A.** Compare polling a review queue with notifications under bursty arrivals.

[Related lessons](../../../ai-engineer-notes/10-agents)

## [198. Checkpoint + Resume Pattern](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/198-checkpoint-resume-pattern.md)

**Q. What is the main interview takeaway from Checkpoint + Resume Pattern?**

**A.** Checkpointing persists progress for resumption. External effects need idempotency even when progress is checkpointed.

**Q. How can you practise or verify this topic?**

**A.** Crash after recording a review but before saving state, and verify resumption does not create a duplicate.

[Related lessons](../../../ai-engineer-notes/11-langgraph)

## [199. Fallback + Retry Pattern](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/199-fallback-retry-pattern.md)

**Q. What is the main interview takeaway from Fallback + Retry Pattern?**

**A.** Retries repeat a transient failure with bounded backoff. Fallbacks provide a defined degraded result or alternate action.

**Q. How can you practise or verify this topic?**

**A.** Retry an evidence timeout once and use a clearly marked pending result if it fails again.

[Related lessons](../../../ai-engineer-notes/10-agents)

## [200. Circuit Breaker for Agents](../../../ai-engineer-notes/Generative-Ai/05-patterns-deep/200-circuit-breaker-for-agents.md)

**Q. What is the main interview takeaway from Circuit Breaker for Agents?**

**A.** A circuit breaker stops calling a failing dependency temporarily and probes recovery with limited requests.

**Q. How can you practise or verify this topic?**

**A.** Trigger the open state with timeouts, check fast failure, then allow a single recovery probe.

[Related lessons](../../../ai-engineer-notes/10-agents)
