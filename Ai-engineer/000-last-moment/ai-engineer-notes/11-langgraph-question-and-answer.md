# Langgraph Q&A

## Important scenario Q&A

**Q. You deploy graph changes while old runs wait for approval. How do you recover them?**

**A.** Version persistent state and keep compatible workers or migrate explicitly. Resume old fixtures and confirm prior writes are not repeated.

## [316. LangGraph — What + Why](../../ai-engineer-notes/11-langgraph/316-langgraph-what-why.md)

**Q. Tricky interview question**

**Q**: "What is the difference between LangGraph and LangChain chains (LCEL)?"

**A.** LCEL composes steps into mostly linear, acyclic pipelines (`prompt | model | parser`). LangGraph models a **stateful graph** that can contain cycles, conditional routing, parallel branches, persistent checkpoints, interrupts and time travel. They work together: chains are great *inside* nodes, LangGraph orchestrates the control flow *between* nodes. Use LCEL for straight pipelines, LangGraph when behaviour depends on state or you need loops, memory or human approval.

**Q1. What are the core building blocks of LangGraph?**

**A.** State, nodes, edges (normal and conditional), `START`/`END`, and `compile()` (optionally with a checkpointer).

**Q2. What does a node return?**

**A.** A dict of state updates. LangGraph merges it into the state (using reducers per key when defined).

**Q3. Why is LangGraph called "durable"?**

**A.** With a checkpointer it saves state after each step, so runs can resume after failure, pause for humans and be replayed by thread.

**Q4. Is LangGraph only for agents?**

**A.** No. It orchestrates any multi-step workflow, with or without LLMs.

**Q5. (Hard) How would you run parallel branches and merge results?**

**A.** Add edges from one node to several nodes; they run in the same superstep. Use a reducer on shared keys (for example `Annotated[list, operator.add]`) so each branch's output is appended rather than overwritten. Then edge all branches to a join node.

## [317. LangGraph vs AgentExecutor](../../ai-engineer-notes/11-langgraph/317-langgraph-vs-agentexecutor.md)

**Q. Tricky interview question**

**Q**: "You set `recursion_limit=6` in LangGraph and your agent with 3 tool rounds fails with GraphRecursionError. Why, since AgentExecutor with `max_iterations=6` worked?"

**A.** `recursion_limit` counts graph **steps** (supersteps), not agent iterations. One tool round = `agent` step + `tools` step, plus the final agent step. 3 rounds need about 7+ steps. Set it higher (about 2 x desired iterations + 1), and treat the error as a normal outcome to catch and handle.

**Q1. Why did LangChain move agents to LangGraph?**

**A.** Control, persistence and extensibility: explicit state and edges, checkpoints, human-in-the-loop, streaming and easier customisation.

**Q2. What replaces `agent_scratchpad`?**

**A.** The `messages` list in state (AI messages with tool calls and tool messages).

**Q3. Can I still use LangChain tools and models in LangGraph?**

**A.** Yes. Tools, prompts, retrievers and chat models are used inside nodes.

**Q4. What does `tools_condition` do?**

**A.** A prebuilt router that returns `"tools"` if the last AI message has tool calls, otherwise `END`.

**Q5. (Hard) How do you add approval before a specific tool only?**

**A.** Add a gate node between `agent` and `tools` that checks `tool_calls` names; for risky ones call `interrupt()`, resume with the human's decision, and either forward to `tools` or inject a rejection `ToolMessage`. With AgentExecutor you would wrap the tool itself, which is awkward and cannot pause.

## [318. State Graph Concept](../../ai-engineer-notes/11-langgraph/318-state-graph-concept.md)

**Q. Tricky interview question**

**Q**: "Two parallel nodes both return `{'count': 1}`. Final state `count` is 1, not 2. What happened?"

**A.** The default reducer overwrites. (If both ran in the same step with no reducer LangGraph typically raises an error for concurrent updates.) To sum, define `count: Annotated[int, operator.add]`. Reducers define how concurrent updates combine, so design them deliberately for any key that several nodes touch.

**Q1. What is state in LangGraph?**

**A.** A shared schema (TypedDict, dataclass or pydantic model) holding all data nodes read and update.

**Q2. What is a reducer?**

**A.** A function `(old, new) -> merged` attached to a key with `Annotated`. It controls how updates combine; default is overwrite.

**Q3. What is a superstep?**

**A.** One round where all currently-ready nodes run (in parallel) and their updates are applied together before the next round.

**Q4. What does `compile()` do?**

**A.** Validates the graph and returns a runnable app, optionally with a checkpointer and interrupt settings.

**Q5. (Hard) Why use separate input and output schemas?**

**A.** To keep the public API small and safe: callers send only required inputs and see only final outputs, while internal keys (scores, errors, scratch data) stay hidden. It also prevents leaking intermediate data to clients.

## [319. State — TypedDict](../../ai-engineer-notes/11-langgraph/319-state-typeddict.md)

**Q. Tricky interview question**

**Q**: "Two parallel nodes both return `{"messages": [...]}`. One graph keeps both, another loses data or errors. What is different?"

**A.** Whether the `messages` key has a reducer. With `Annotated[list, add_messages]` (or `operator.add`) the updates are merged. Without a reducer, parallel writes to one key conflict (LangGraph raises `InvalidUpdateError`) and in sequential flows the last write wins. Define reducers on any key that more than one node writes, and keep the update order-independent (appending is safe; overwriting is not).

**Q1. What is State in LangGraph?**

**A.** The shared, typed data passed between nodes; nodes return partial updates that LangGraph merges.

**Q2. Why TypedDict and not a plain dict?**

**A.** TypedDict documents keys and types for editors and for LangGraph to build channels. It has no runtime validation, though.

**Q3. What does a reducer do?**

**A.** It defines how to combine the old value and a new update for a key, such as appending to a list. Without it, the new value overwrites.

**Q4. What is `add_messages`?**

**A.** A reducer for chat messages: appends new messages and replaces ones with the same id; also converts tuples/dicts to message objects.

**Q5. (Hard) When would you choose Pydantic state over TypedDict?**

**A.** When you need runtime validation of node outputs and defaults, for example untrusted tool data. Costs: slightly more overhead and stricter errors. You can keep TypedDict for internal state and validate API input/output with Pydantic at the FastAPI boundary.

## [320. Nodes in LangGraph](../../ai-engineer-notes/11-langgraph/320-nodes-in-langgraph.md)

**Q. Tricky interview question**

**Q**: "Your graph is retried after a crash and the 'send_email' node sends the email twice. How do nodes and checkpoints relate to this?"

**A.** Checkpoints are saved after each node (superstep). If the process crashes after the email API call but before the checkpoint is written, on resume the node runs again, so side effects can repeat. Make side-effect nodes idempotent: use an idempotency key (for example order id) with the email provider, or record "email_sent" in a database before and check it, and put the side effect in its own node so only that small step is retried.

**Q1. What does a node receive and return?**

**A.** It receives the current state and returns a dict of updates for some keys.

**Q2. Can nodes be async?**

**A.** Yes. Use `async def` and `graph.ainvoke`/`astream`. Sync nodes work too.

**Q3. How do you give a node access to request-specific settings?**

**A.** Add a `config: RunnableConfig` parameter and read `config["configurable"]`.

**Q4. How do you retry a flaky node?**

**A.** `add_node("name", fn, retry_policy=RetryPolicy(max_attempts=3))`. It retries on transient exceptions with backoff.

**Q5. (Hard) How do you decide node granularity?**

**A.** One node per unit that you want to retry, trace, test, pause (human-in-the-loop) or run in parallel independently. Too coarse hides failures and loses resumability; too fine adds overhead and checkpoint cost. Isolate side effects and LLM calls into their own nodes.

## [321. Edges in LangGraph](../../ai-engineer-notes/11-langgraph/321-edges-in-langgraph.md)

**Q. Tricky interview question**

**Q**: "A node has two normal edges leaving it (`a -> b` and `a -> c`). Is that a branch (either b or c)? What if you want an either/or?"

**A.** Two normal edges from one node means a fan-out: BOTH b and c run in the next superstep (in parallel). It is not an if/else. For either/or, use `add_conditional_edges` with a router returning one target. Because b and c may write the same state key, the key needs a reducer, and if a later node depends on both, LangGraph waits for all incoming branches in that superstep (use `add_edge(["b","c"], "join")` to wait for both explicitly).

**Q1. What is the difference between `add_edge` and `add_conditional_edges`?**

**A.** `add_edge` is a fixed route. `add_conditional_edges` calls a function on the state to choose the next node(s) at run time.

**Q2. What are START and END?**

**A.** Special nodes: START is the graph entry (connect it to the first node); END marks the finish.

**Q3. How does a ReAct agent loop use edges?**

**A.** `agent -> tools_condition -> tools or END`, then `tools -> agent`. The loop continues until the model makes no tool calls.

**Q4. How do you prevent infinite loops?**

**A.** Count iterations in state and branch away after a limit, and set `recursion_limit` in the config; catch `GraphRecursionError`.

**Q5. (Hard) How would you implement parallel research with a join?**

**A.** A conditional edge returns multiple `Send("research", {...})` objects (one per sub-question); each run writes results into a list key with an `operator.add` reducer; a following node (the join) runs after all finish and summarises. Control concurrency and cost with a cap on the number of Sends.

## [322. Conditional Edges](../../ai-engineer-notes/11-langgraph/322-conditional-edges.md)

**Q. Tricky interview question**

**Q**: "Your router returns `'electronic'` (typo) but the node is named `'electronics'`. What happens, and how do you stop it reaching production?"

**A.** Without a `path_map`, LangGraph tries to run a node called `electronic`, which does not exist, and raises an error at runtime (only for that branch, so tests that skip it will pass!). Prevention: (1) annotate the router with `Literal[...]` so the compiled graph knows all possible targets and type checkers flag typos, (2) pass an explicit `path_map` dict, (3) write one test per branch, (4) return an enum value, not free text, especially when an LLM produces the key.

**Q1. What is the difference between `add_edge` and `add_conditional_edges`? (Easy)**

**A.** `add_edge(a, b)` always goes from a to b. `add_conditional_edges(a, fn)` calls `fn(state)` after a finishes and goes to whichever node `fn` returns.

**Q2. What can a routing function return? (Easy)**

**A.** A node name, `END`, a key of the `path_map`, or a list of node names/`Send` objects for parallel fan-out. It should be a pure function of state.

**Q3. How do you build a retry loop in LangGraph? (Medium)**

**A.** Add a conditional edge from the evaluating node back to the earlier node, keep an `attempts` counter in state, and route to an escalate/END node when attempts run out. Also set `recursion_limit` in config as a safety net.

**Q4. Router in a node (`Command`) vs conditional edge - when to choose which? (Medium)**

**A.** A conditional edge keeps routing separate from work and shows up clearly in the graph drawing. `Command(goto=..., update=...)` lets one node update state AND choose the next node in one step, which is better when the decision needs data computed inside that same node (handoffs, multi-agent). Use edges for simple branching, `Command` for dynamic or agent-style routing.

**Q5. Design routing for a tariff graph with 30 chapters without 30 hard-coded branches. (Hard)**

**A.** Use a two-level design: a cheap classifier returns a chapter group (`Literal` of ~6 groups), then a sub-graph per group does fine-grained work. Alternatively the router returns `Send("chapter_node", {...})` for dynamic fan-out, or a single generic "chapter" node receives the chapter id from state and loads the right prompt/tools from a registry. This keeps the graph small, testable, and cheap (only one branch's tokens are spent).

## [323. Entry Point + END](../../ai-engineer-notes/11-langgraph/323-entry-point-end.md)

**Q. Tricky interview question**

**Q**: "A node has no outgoing edge and is not connected to END. Does the graph stop gracefully?"

**A.** In current LangGraph a node with no outgoing edges simply finishes the run when it executes (nothing is scheduled next), so it may work, but this is bad practice: the drawing is ambiguous, compile-time validation cannot prove termination, and `Command(goto=...)` nodes are special because their targets are not visible as edges. Always add explicit `add_edge(node, END)` (or declare `Command[Literal[...]]` return types) so the intent is clear and graph drawings are correct. Also remember that reaching END ends only when no other parallel branches are still running.

**Q1. What are START and END in LangGraph? (Easy)**

**A.** Special virtual nodes imported from `langgraph.graph`. An edge from `START` marks the entry node; an edge to `END` marks completion.

**Q2. Are `set_entry_point` and `add_edge(START, ...)` different? (Easy)**

**A.** No, they are equivalent. `add_edge(START, "x")` is the modern, preferred style, and it also allows multiple entry nodes (parallel start).

**Q3. Can a graph have more than one END path? (Medium)**

**A.** Yes. Any number of nodes or routers can point to END (success, validation failure, escalation). The final state returned depends on which path ran, so make state fields optional or defaulted.

**Q4. How do you implement an early exit that saves tokens? (Medium)**

**A.** Put cheap deterministic checks first (empty input, blocked topic, cache hit) and add a conditional edge that returns END on failure. The expensive LLM nodes never run.

**Q5. How would you guarantee a graph with loops terminates? (Hard)**

**A.** Combine three controls: (1) an explicit counter in state and a router that sends to END/escalation after N tries, (2) `recursion_limit` in the run config (default 25) which raises `GraphRecursionError`, (3) timeouts at node/API level. Add tests that force the worst case (classifier always unsure) and assert the graph ends.

## [324. StateGraph vs MessageGraph](../../ai-engineer-notes/11-langgraph/324-stategraph-vs-messagegraph.md)

**Q. Tricky interview question**

**Q**: "Two parallel nodes both return `{'confidence': 0.8}` and `{'confidence': 0.6}` in the same step. What happens?"

**A.** `confidence` has no reducer, so LangGraph cannot decide which write wins and raises `InvalidUpdateError` ("can receive only one value per step"). Fix by giving the key a reducer (for example `max` via a small function, or `operator.add` for lists), or by writing to different keys and combining them in a join node. The default overwrite behaviour is only safe when one node writes the key per step.

**Q1. What is the main difference between `StateGraph` and `MessageGraph`? (Easy)**

**A.** `StateGraph` has a custom multi-field state schema; `MessageGraph` had only a list of messages as state. `MessageGraph` is deprecated.

**Q2. What is `MessagesState`? (Easy)**

**A.** A ready-made state class with one key, `messages`, using the `add_messages` reducer. Subclass it to add your own fields.

**Q3. What does a reducer do? (Medium)**

**A.** It defines how a node's returned value is merged into the existing value of that key. Default is overwrite; `add_messages` appends/updates by id; `operator.add` concatenates lists. Reducers make parallel branches safe.

**Q4. TypedDict vs Pydantic state - trade-offs? (Medium)**

**A.** TypedDict is lightweight and fast, with no runtime validation. Pydantic models validate on input (type coercion, constraints) but add overhead and can behave differently with partial updates. Use TypedDict for internal state; use Pydantic for the API boundary or when strict validation matters.

**Q5. How do you control the size of `messages` so cost does not explode in long chats? (Hard)**

**A.** Trim before the LLM call with `trim_messages` (keep last N tokens), summarise old turns into one message and delete originals with `RemoveMessage`, or keep long-term facts in separate state fields/a store. Input tokens grow with every turn because the full history is resent, so unbounded history makes cost grow quadratically across a conversation.

## [325. Checkpointer — Memory](../../ai-engineer-notes/11-langgraph/325-checkpointer-memory.md)

**Q. Tricky interview question**

**Q**: "Your chatbot remembers history, but after two hours of chatting each reply takes longer and costs 10x more. The checkpointer is working fine. What is wrong?"

**A.** The checkpointer is *too* good: the full `messages` list is persisted and sent to the LLM every turn, so input tokens grow every turn. Memory is not the bug; unbounded history is. Fix: trim (`trim_messages`), summarise old turns and remove them with `RemoveMessage`, or send only the last N messages plus a running summary. Also prune old checkpoints in the DB, because every step stores a snapshot and the table grows quickly.

**Q1. What does a checkpointer do? (Easy)**

**A.** It saves graph state after each step, keyed by `thread_id`, so later runs continue from the saved state.

**Q2. What is a `thread_id`? (Easy)**

**A.** A string in `config["configurable"]` that identifies one conversation. Same id = same memory; different id = separate memory.

**Q3. What other features depend on checkpointers? (Medium)**

**A.** Human-in-the-loop (`interrupt` needs a saved state to resume from), time-travel (replay or fork from an old checkpoint), fault tolerance (resume after crash), and `get_state` / `update_state` inspection.

**Q4. Checkpointer vs Store - difference? (Medium)**

**A.** A checkpointer holds per-thread state (short-term memory). A `Store` holds data shared across threads, such as user preferences or learned facts (long-term memory), usually namespaced by user id.

**Q5. How would you design memory for 100k daily users on a tariff chatbot? (Hard)**

**A.** Use `PostgresSaver` (or Redis for speed) with connection pooling, namespaced thread ids bound to the authenticated user, a TTL/cleanup job for old checkpoints, message trimming plus summarisation to cap tokens, and a `Store` for durable user facts. Keep the app stateless so any worker can serve any thread. Encrypt sensitive data and avoid storing raw PII in state.

## [326. MemorySaver](../../ai-engineer-notes/11-langgraph/326-memorysaver.md)

**Q. Tricky interview question**

**Q**: "Your chatbot works in testing with `MemorySaver`, but in production on Kubernetes users randomly lose their conversation. Logs show no errors. Why?"

**A.** `MemorySaver` keeps data in the RAM of one process. In production you have several pods and several workers, and a load balancer sends each request to a random one. A thread created in pod A does not exist in pod B, and pods restart on deploys. The fix is a shared, durable checkpointer (Postgres, Redis or a managed LangGraph deployment), or sticky sessions as a weak workaround. Also set a TTL or cleanup policy, because a durable store grows forever.

**Q1. What does a checkpointer do in LangGraph? (Easy)**

**A.** It saves a snapshot of the graph state after each super-step under a `thread_id`. This enables memory across calls, pause/resume (human in the loop), time travel and fault tolerance.

**Q2. What is `thread_id`? (Easy)**

**A.** A key in `config["configurable"]` that identifies one conversation. Same id means the same saved state. A new id means a clean state. It is usually the session or case id.

**Q3. What is the difference between a checkpointer and a Store? (Medium)**

**A.** A checkpointer holds the state of one thread (short-term memory). A `Store` holds data shared across threads, such as user profile facts (long-term memory). Both can be backed by RAM, SQL or Redis.

**Q4. What exactly is saved in a checkpoint? (Medium)**

**A.** Channel values (the state), the checkpoint id and timestamp, the `next` nodes to run, pending writes and metadata (step number, source). That is why you can resume mid-graph after an interrupt.

**Q5. How would you migrate from MemorySaver to a durable saver without changing graph logic, and what pitfalls exist? (Hard)**

**A.** Graph code does not change because every saver implements `BaseCheckpointSaver`. Only the saver object passed to `compile()` changes. Pitfalls: (1) state must be serialisable, so custom classes need to be msgpack/JSON friendly, (2) sync vs async savers (use AsyncSqliteSaver or AsyncPostgresSaver with `ainvoke`), (3) schema setup (`.setup()`), (4) connection lifecycle (context manager or pool), (5) growth of old checkpoints needs pruning, (6) previously saved states are not migrated automatically.

## [327. SqliteSaver](../../ai-engineer-notes/11-langgraph/327-sqlitesaver.md)

**Q. Tricky interview question**

**Q**: "You switched from MemorySaver to SqliteSaver, but your API now throws `database is locked` under load. What is happening and what do you do?"

**A.** SQLite allows only one writer at a time. Every graph step writes a checkpoint, so many concurrent requests (or several worker processes) compete for the write lock. Fixes: (1) run a single process with async code so the connection is serialised by one event loop, (2) enable WAL mode and a busy timeout, (3) reduce checkpoint frequency by using fewer nodes or coarser steps, (4) most importantly, move to PostgresSaver or RedisSaver when you need multiple workers or hosts. SQLite is a great single-node choice, not a horizontally scalable one.

**Q1. When do you choose SqliteSaver over MemorySaver? (Easy)**

**A.** When memory must survive restarts but you do not want to run a database server. Typical cases are local apps, CLIs, internal tools and small single-VM deployments.

**Q2. What is the difference between `SqliteSaver` and `AsyncSqliteSaver`? (Easy)**

**A.** `SqliteSaver` uses the blocking `sqlite3` driver and works with `invoke`/`stream`. `AsyncSqliteSaver` uses `aiosqlite` and works with `ainvoke`/`astream`. Mixing them causes errors.

**Q3. Which tables does the saver create and why? (Medium)**

**A.** `checkpoints` stores the serialised state snapshots with thread id, checkpoint id and parent id, which forms a linked history. `writes` stores intermediate writes from nodes that finished inside a super-step, so a crashed step can resume without re-running successful nodes.

**Q4. How do you inspect or roll back a case? (Medium)**

**A.** `get_state_history(config)` lists the checkpoints (newest first). Pick a `checkpoint_id` and call `invoke(None, config_with_checkpoint_id)` to replay from that point, or `update_state` to edit and fork. This is time travel and is useful for debugging bad classifications.

**Q5. Design persistence for a tariff assistant that grows from 5 internal users to 5,000 users on several servers. (Hard)**

**A.** Start with SqliteSaver for the pilot. When traffic grows, move to PostgresSaver (or RedisSaver) because checkpoints must be shared by all pods. Use connection pooling, call `.setup()` in a migration job, set a retention policy that deletes old checkpoints, keep large documents outside the state (store a reference id), and add monitoring on checkpoint size and write latency. Graph code is unchanged because the saver is a one-line swap.

## [328. RedisSaver](../../ai-engineer-notes/11-langgraph/328-redissaver.md)

**Q. Tricky interview question**

**Q**: "After a Redis restart, half of your users' chats are gone, even though you used RedisSaver. Is this a LangGraph bug?"

**A.** No. Redis is an in-memory store. Unless persistence is configured (RDB snapshots and/or AOF), a restart loses data, and an eviction policy such as `allkeys-lru` can also remove checkpoints under memory pressure. Decide what is acceptable: for casual chats it is fine (with TTL); for legal or audit trails use Postgres or enable AOF with `appendfsync everysec` and replicas. Also check that TTL with `refresh_on_read` is not deleting threads you expected to keep.

**Q1. Why choose RedisSaver for production? (Easy)**

**A.** It is shared across pods, very fast, and supports automatic expiry. Good for high-traffic chat where memory is temporary.

**Q2. What does `setup()` do? (Easy)**

**A.** It creates the Redis search indices the saver needs to find checkpoints by thread and checkpoint id. It is run once at startup or migration, not per request.

**Q3. RedisSaver vs PostgresSaver, how do you choose? (Medium)**

**A.** Redis: lowest latency, TTL, ephemeral conversations, but memory is expensive and durability must be configured. Postgres: durable by default, easy backup, SQL queries and audit, slightly slower. Many teams use Redis for hot chat sessions and Postgres for long-lived or regulated cases.

**Q4. How does TTL work, and what is `refresh_on_read`? (Medium)**

**A.** `default_ttl` (minutes) sets an expiry on checkpoint keys. With `refresh_on_read=True` each read of a thread resets the timer, so only truly idle threads expire. This stops the store growing forever.

**Q5. A pod crashes in the middle of a graph run. What does Redis give you and what must you design for? (Hard)**

**A.** Checkpoints are saved after each super-step, and nodes that finished in a step have their writes stored. Another pod can resume the same `thread_id` from the last checkpoint with `invoke(None, config)`. You must make nodes idempotent (an LLM call or payment may run twice), add a request id for deduplication, use a distributed lock or one-request-per-thread rule so two pods do not advance the same thread at once, and set client timeouts and retries for Redis itself.

## [329. Human in the Loop (HITL)](../../ai-engineer-notes/11-langgraph/329-human-in-the-loop-hitl.md)

**Q. Tricky interview question**

**Q**: "An officer approves a case two days later, but the declaration is filed twice. The graph used `interrupt()` and a Postgres checkpointer. Why?"

**A.** Two common causes. First, the node re-runs from its start on resume, so a side effect placed before `interrupt()` runs again. Second, the UI sent the approval twice (double click, retry), and there was no check that the thread was still waiting. Fix: put side effects after `interrupt()` in a separate node, make them idempotent with a unique key (case id + action), check `get_state(cfg).next` before resuming (return 409 if not waiting), and store a decision id for deduplication.

**Q1. What is Human in the Loop? (Easy)**

**A.** A design where an AI workflow pauses at sensitive steps for a person to approve, edit or reject. It improves safety and trust.

**Q2. What is needed in LangGraph to pause a run? (Easy)**

**A.** A checkpointer, a `thread_id` in config, and `interrupt()` (or `interrupt_before` at compile time). Resume with `Command(resume=value)`.

**Q3. `interrupt()` versus `interrupt_before`? (Medium)**

**A.** `interrupt()` is called inside a node, can send a custom payload, and returns the human's value on resume. `interrupt_before=["node"]` is a static breakpoint that stops before a named node and resumes with `invoke(None, cfg)`. It is simpler and good for debugging, but less flexible.

**Q4. How do you let a human edit the state instead of only approving? (Medium)**

**A.** Return the edited value through `Command(resume=...)` and update state in the node, or call `graph.update_state(cfg, {...})` while paused, then resume with `invoke(None, cfg)`. `update_state` can also act as a specific node (`as_node`).

**Q5. How would you design HITL for 10,000 cases per day with 20 reviewers? (Hard)**

**A.** Automate high-confidence cases. Store paused cases in a durable checkpointer, keep a review queue table (case id, priority, SLA, assignee, interrupt payload), and show it in a UI. Add timeouts and escalation jobs (if no decision in 24 hours, escalate). Use idempotent resume with decision ids, role-based access and an audit log. Feed rejected and edited cases into an evaluation set and fine-tuning or prompt improvement so the human load decreases over time.

## [330. Interrupt + Resume](../../ai-engineer-notes/11-langgraph/330-interrupt-resume.md)

**Q. Tricky interview question**

**Q**: "Your node calls the LLM, then `interrupt()`, then writes to a database. After resume, you see two LLM charges for the same case. Why, and how do you fix it?"

**A.** On resume, LangGraph re-executes the interrupted node from its first line, so the LLM call before `interrupt()` runs again. The cost doubles and the second answer may even differ from what the human reviewed. Split the work: `classify` node (LLM, result saved in state) then a separate `review` node with only `interrupt()`, then a `write` node. A node that finished is checkpointed and never re-runs. Alternatively keep the LLM result in state and skip calling when it already exists.

**Q1. What does `interrupt()` return the first time? (Easy)**

**A.** It does not return; it pauses the graph and sends its argument to the caller in `__interrupt__`. On resume it returns the resume value.

**Q2. How do you resume a paused graph? (Easy)**

**A.** Call `invoke` (or `stream`) with `Command(resume=value)` and the same `thread_id`. For static breakpoints call with `None` as input.

**Q3. What is the difference between `interrupt_before` and `interrupt_after`? (Medium)**

**A.** `interrupt_before=["x"]` stops just before node x runs (good for approvals). `interrupt_after=["x"]` stops after x finished and its output is saved (good for reviewing output). Both are set in `compile()` or at run time, and need a checkpointer.

**Q4. How can you see what a paused graph is waiting for? (Medium)**

**A.** `graph.get_state(cfg)` returns a `StateSnapshot`. `.next` has the waiting nodes, `.interrupts` has the interrupt payloads, `.tasks` has details per task, and `.values` is the current state.

**Q5. Explain re-execution semantics and how they affect design. (Hard)**

**A.** Resume re-runs the whole interrupted node, replaying earlier `interrupt()` calls with their saved answers. Therefore code before an interrupt must be idempotent or cheap; side effects go in later nodes; interrupt order must be deterministic; and nodes should be small, one responsibility each. For parallel branches that interrupt at the same time you resume with a mapping of interrupt id to value, so each branch gets its own answer.

## [331. Parallel Execution in LangGraph](../../ai-engineer-notes/11-langgraph/331-parallel-execution-in-langgraph.md)

**Q. Tricky interview question**

**Q**: "You fan out to branches A (1 s) and B (5 s), then join. A teammate says 'A's result is ready at 1 s, so the join node should start at 1 s.' Is that right? And if A fails at 0.5 s, what happens to B?"

**A.** No. With `add_edge(["A","B"], "join")` the join waits for both. LangGraph also executes by super-steps: all nodes in a step must finish before the next step starts, so the join starts at about 5 s. (A separate `add_edge("A", "join")` and `add_edge("B", "join")` would trigger join after each, which is a different and usually unwanted behaviour.) If A raises, the exception fails the super-step: B is allowed to finish its work in that step, but the run raises and the join never runs. Writes of successful nodes in that step are saved in the checkpoint (when a checkpointer exists), so a retry only re-runs the failed node. To get "best effort" behaviour, catch errors inside the node and return a failure record.

**Q1. How do you run two nodes in parallel in LangGraph? (Easy)**

**A.** Add two edges from the same source node (e.g. both from START). They run in the same super-step. Join them with `add_edge([a, b], "join")`.

**Q2. Why do parallel branches need a reducer? (Easy)**

**A.** When two nodes write the same state key in one step, LangGraph must know how to combine the values. Without a reducer it raises `InvalidUpdateError`. `operator.add` concatenates lists; `add_messages` merges chat messages.

**Q3. What is `Send` and when do you use it? (Medium)**

**A.** `Send(node_name, payload)` creates a dynamic branch with its own private input. Use it when the number of parallel tasks is unknown until runtime (e.g. one task per line item or per document chunk). It is the map step of map-reduce.

**Q4. Do sync nodes run in parallel too? (Medium)**

**A.** In `invoke`, sync nodes of one step run in a thread pool, so I/O-bound calls overlap, but CPU-bound Python code is limited by the GIL. In `ainvoke`, async nodes overlap on the event loop. Prefer async for I/O such as LLM and HTTP.

**Q5. How do you design parallel LLM calls safely at scale? (Hard)**

**A.** Use `Send` for dynamic fan-out, `max_concurrency` and a rate limiter (token bucket) matching provider limits, retries with exponential backoff and jitter, per-branch error isolation (return failure records), timeouts, and a deterministic reduce (sort results). Keep branch payloads small to reduce checkpoint size. Track tokens per branch for cost. Remember parallelism reduces latency, not tokens, so combine it with caching and a small model for the map step.

## [332. Subgraphs](../../ai-engineer-notes/11-langgraph/332-subgraphs.md)

**Q. Tricky interview question**

**Q**: "A subgraph with `interrupt()` is called from a wrapper function (`child.invoke(...)` inside a parent node). On resume the child restarts from its first node, not from the interrupt. Why, and how to avoid this?"

**A.** When you call the child manually inside a function, the child is just a function call; the parent node is the unit LangGraph checkpoints. On resume the parent node runs again from the top and calls `child.invoke` again, and the child starts a fresh run (unless it has its own persistent thread). When the compiled subgraph is added directly with `add_node` (or called with the parent's config so it inherits the checkpointer), LangGraph tracks the child's checkpoints under a namespace and can resume inside it. Fix: add the subgraph as a node when schemas allow, or add a small transform node before and after it (instead of a wrapper), or pass the same `config` into the child call so it shares the parent's thread context. Also keep the code before the child call idempotent.

**Q1. What is a subgraph? (Easy)**

**A.** A compiled graph used as a node in another graph, for modularity and reuse.

**Q2. How do you attach a subgraph? (Easy)**

**A.** If parent and child share state keys, `parent.add_node("name", compiled_child)`. If schemas differ, write a function node that converts parent state to child input, calls the child, and converts the output back.

**Q3. Which graph gets the checkpointer? (Medium)**

**A.** Only the top-level parent in `compile(checkpointer=...)`. It is automatically propagated to subgraphs, so they appear as namespaced checkpoints and support interrupts and time travel.

**Q4. How do you see what happens inside a subgraph while streaming? (Medium)**

**A.** Pass `subgraphs=True` to `stream`/`astream`. Each event then comes as `(namespace, chunk)` where namespace such as `("classification:<task_id>",)` tells you which subgraph produced it.

**Q5. When should you NOT split into subgraphs, and how do you keep them maintainable in a large team? (Hard)**

**A.** Do not split tiny graphs; overhead and indirection hurt readability. Split when a part has a clear contract, separate ownership, reuse or independent tests. Keep contracts explicit with `input_schema`/`output_schema`, version subgraphs as Python packages, avoid hidden shared keys, write unit tests per subgraph with fake LLMs, and set tracing metadata (tags, run names) so LangSmith traces show the nesting. Watch checkpoint size, because every subgraph state is stored.

## [333. Multi-Agent with LangGraph](../../ai-engineer-notes/11-langgraph/333-multi-agent-with-langgraph.md)

**Q. Tricky interview question**

**Q**: "You split one agent into five, and quality improved but cost tripled and latency doubled. Was multi-agent the right call?"

**A.** Not automatically. Every extra agent adds an LLM call plus repeated context (each agent re-reads shared messages). Keep multi-agent only where specialisation gives measurable gains. Reduce cost by: (1) passing agents only the fields they need, not the full message history, (2) using cheaper models for routing and formatting agents, (3) running independent agents in parallel, (4) merging agents that always run together, (5) replacing LLM routers with rules. Measure with an eval set: accuracy gain per extra dollar.

**Q1. What is a multi-agent system? (Easy)**

**A.** Several focused agents (each with own prompt and tools) cooperating on one task, usually through shared state and a coordination pattern.

**Q2. How do agents share information in LangGraph? (Easy)**

**A.** Through the shared graph state; each node reads fields and returns partial updates, merged by reducers.

**Q3. Name the main coordination patterns. (Medium)**

**A.** Pipeline (fixed sequence), supervisor (a central LLM routes to workers), swarm (agents hand off to each other directly), hierarchical (supervisors of supervisors), and parallel fan-out/fan-in.

**Q4. How do you prevent infinite loops between agents? (Medium)**

**A.** A step counter in state with a router that ends or escalates, `recursion_limit` in config, per-agent timeouts, and tests that simulate permanent disagreement.

**Q5. How would you evaluate and debug a multi-agent system in production? (Hard)**

**A.** Trace each run (LangSmith) to see node order, inputs, outputs and tokens per agent. Build an offline dataset with expected outputs and score end-to-end plus per-agent metrics. Replay failing threads from checkpoints. Track cost, latency and loop counts per agent, and alert on step-cap hits.

## [334. Supervisor Pattern](../../ai-engineer-notes/11-langgraph/334-supervisor-pattern.md)

**Q. Tricky interview question**

**Q**: "The supervisor keeps calling `classifier` again and again though the code is already in state. Why, and how do you fix it?"

**A.** The supervisor's prompt or state view does not show that the classifier already finished (for example, the worker's result was written to a field the supervisor never reads, or the history is truncated). LLM supervisors also repeat actions when "done" criteria are vague. Fixes: (1) give the supervisor explicit status flags (`hs_code_done: true`), (2) use structured output with an enum and explain each worker's output in the prompt, (3) add deterministic guards before the LLM (if `hs_code` exists, remove `classifier` from the options), (4) cap steps and detect repeated choices. The root cause is information design, not the pattern.

**Q1. What does the supervisor do? (Easy)**

**A.** It decides which worker acts next (or FINISH) based on state, and receives control back after each worker.

**Q2. How is it different from a fixed pipeline? (Easy)**

**A.** A pipeline always runs the same sequence. A supervisor chooses dynamically, can skip workers, repeat them or stop early.

**Q3. What is `Command` and why is it used here? (Medium)**

**A.** `Command(goto=..., update=...)` lets a node update state and choose the next node in one return value, so the supervisor and workers do not need pre-declared conditional edges.

**Q4. Drawbacks of the supervisor pattern? (Medium)**

**A.** Extra LLM call per hop (cost and latency), single point of failure/bottleneck, supervisor prompt can become complex, and workers cannot collaborate directly.

**Q5. How would you scale the pattern to 20 specialised workers? (Hard)**

**A.** Use hierarchical supervisors: a top supervisor picks a team (tariff, legal, logistics), and each team has its own sub-supervisor in a sub-graph with 3-5 workers. This keeps each routing prompt small and accurate. Add rule-based pre-routing for obvious cases, cache decisions, and log routing accuracy on an eval set.

## [335. Swarm Pattern](../../ai-engineer-notes/11-langgraph/335-swarm-pattern.md)

**Q. Tricky interview question**

**Q**: "In a swarm, two agents keep transferring the user back and forth ('that is not my area'). What happened and how do you fix it?"

**A.** Their prompts describe overlapping or incomplete responsibilities, so each thinks the other owns the question. Fix: (1) write each agent's scope and a clear 'answer if unsure within your domain' rule, (2) give one agent a catch-all role, (3) limit handoffs per turn and escalate to a human or default agent after the limit, (4) log handoff pairs and look for A->B->A cycles, (5) add examples of ambiguous queries to the eval set.

**Q1. What is the main idea of the swarm pattern? (Easy)**

**A.** Agents transfer control directly to each other, and the currently active agent handles the next message. There is no central supervisor.

**Q2. Which state field is essential in a swarm? (Easy)**

**A.** `active_agent`, together with a checkpointer so it persists between turns.

**Q3. Supervisor vs swarm: when do you prefer each? (Medium)**

**A.** Supervisor for task decomposition where one request needs several workers in sequence and you want central control. Swarm for conversational flows where the user stays with one specialist for a while and you want fewer routing calls.

**Q4. How is a handoff implemented? (Medium)**

**A.** As a `Command(goto=target, update={...})` returned by a node, or by a tool that returns a `Command` (with `graph=Command.PARENT` when the tool runs inside a sub-agent). The update changes `active_agent`.

**Q5. What are the security risks of swarms and how do you reduce them? (Hard)**

**A.** Prompt injection can trick an agent into handing off to a more privileged agent (for example one with refund or database-write tools). Mitigate with least privilege per agent, a server-side allowed-transfer map, authorization checks inside tools (not in prompts), logging of every handoff, and human approval for sensitive tools.

## [336. Handoff Between Agents](../../ai-engineer-notes/11-langgraph/336-handoff-between-agents.md)

**Q. Tricky interview question**

**Q**: "After a handoff, the OpenAI API returns 400: 'An assistant message with tool_calls must be followed by tool messages'. Why?"

**A.** The handoff tool changed routing but did not append a `ToolMessage` with the matching `tool_call_id`. The next agent then sends a history that contains an AI `tool_call` with no result, which providers reject. Fix: the handoff tool must add `ToolMessage(content=..., tool_call_id=tool_call_id)` in `update["messages"]` (use `InjectedToolCallId`). Also watch for parallel tool calls: if the LLM calls the handoff tool and another tool in the same turn, you need results for all of them, so many frameworks disable parallel tool calls for handoffs.

**Q1. How do you hand off control in LangGraph? (Easy)**

**A.** Return `Command(goto="target", update={...})` from a node or tool.

**Q2. What does `update` in a handoff do? (Easy)**

**A.** It writes values to the shared state (merged by reducers) so the next agent receives context such as `hs_code` or a summary.

**Q3. Why do handoff tools need `InjectedToolCallId`? (Medium)**

**A.** The tool must reply with a `ToolMessage` carrying the id of the call it answers. `InjectedToolCallId` gives the tool that id at runtime without exposing it to the LLM as an argument.

**Q4. What does `graph=Command.PARENT` mean? (Medium)**

**A.** It tells LangGraph that `goto` refers to a node in the parent graph, not in the current sub-graph. Needed when an agent (sub-graph) hands off to a sibling agent in the parent.

**Q5. How do you decide how much context to pass in a handoff? (Hard)**

**A.** Pass the minimum the receiver needs: structured fields (ids, codes, constraints), a short summary of the conversation, and the last user message. Full history is only worth it when the receiver must reason over details. Measure with evals: if accuracy stays the same with less context, keep the smaller one. Redact PII or sensitive data that the receiving agent has no right to see.

## [337. LangGraph Streaming](../../ai-engineer-notes/11-langgraph/337-langgraph-streaming.md)

**Q. Tricky interview question**

**Q**: "Streaming works locally but behind Nginx/a cloud load balancer the client receives everything at the end in one burst. Why?"

**A.** Proxies buffer responses by default. The graph streams correctly, but the proxy holds chunks until the buffer fills or the response ends. Fix: disable proxy buffering for the route (`X-Accel-Buffering: no` header for Nginx, `proxy_buffering off`), use `text/event-stream`, send periodic heartbeat comments, avoid gzip on the stream, and confirm that the platform supports streaming (some serverless gateways need a special streaming mode). The bug is in the transport layer, not LangGraph.

**Q1. Which stream modes exist? (Easy)**

**A.** `values` (full state each step), `updates` (node deltas), `messages` (LLM tokens), `custom` (your events), `debug` (detailed traces). A list can combine them.

**Q2. Difference between `values` and `updates`? (Easy)**

**A.** `values` sends the entire state after each step; `updates` sends only what each node changed, keyed by node name. `updates` is lighter on the network.

**Q3. How do you emit progress events from inside a node? (Medium)**

**A.** `writer = get_stream_writer(); writer({"progress": "..."})` and consume them with `stream_mode="custom"`.

**Q4. How do you stream only the final answer tokens to the user? (Medium)**

**A.** Use `stream_mode="messages"` and filter on `metadata["langgraph_node"]` (or tags) so only the answering node's tokens are forwarded.

**Q5. What happens if the client disconnects mid-stream, and how do you handle it? (Hard)**

**A.** The graph may keep running and keep spending tokens unless you stop it. In FastAPI check `request.is_disconnected()` or catch `CancelledError`, break out of the `async for`, and use timeouts. For long jobs, run the graph in a background task with a job id and let the client re-attach to a stored stream (or poll), so a disconnect does not cancel paid work that you still want.

## [338. LangGraph + FastAPI](../../ai-engineer-notes/11-langgraph/338-langgraph-fastapi.md)

**Q. Tricky interview question**

**Q**: "You deploy with 4 uvicorn workers and `MemorySaver`. Users complain the bot sometimes remembers them and sometimes doesn't. Why?"

**A.** Each worker is a separate process with its own in-RAM `MemorySaver`. A user's first request may land on worker 1 (memory saved there) and the next on worker 3 (no memory). Restarts also wipe memory. Use a shared persistent checkpointer (Postgres or Redis), keep the app stateless, and keep `thread_id` stable per user session. Sticky sessions would be a fragile workaround.

**Q1. Where should you compile the graph in a FastAPI app? (Easy)**

**A.** Once at startup (lifespan or module level), stored on `app.state`, and reused for all requests.

**Q2. Why use `ainvoke` instead of `invoke` in async routes? (Easy)**

**A.** `invoke` is blocking and freezes the event loop; `ainvoke` awaits without blocking, so other requests continue.

**Q3. How do you isolate users' conversations? (Medium)**

**A.** Build `thread_id` from the authenticated user id plus a session id, never from an unchecked client field, and optionally verify ownership before `get_state`.

**Q4. How do you protect the endpoint from runaway cost? (Medium)**

**A.** Input length limits, `max_tokens` on the LLM, `recursion_limit`, `asyncio.wait_for` timeouts, per-user rate limiting, and budget alerts based on token usage logged per request.

**Q5. Design a production deployment for the tariff API handling 200 requests/second. (Hard)**

**A.** Stateless FastAPI pods behind a load balancer (several workers each), `AsyncPostgresSaver` with a connection pool (or Redis for hot threads), async nodes, a global semaphore to respect LLM rate limits, retries with backoff for 429/5xx, response caching for repeated product queries, streaming endpoint for UX, structured logs + LangSmith tracing, readiness probes that check the DB, and autoscaling on queue depth/latency. Load test to find the LLM provider rate-limit ceiling first, because that is usually the real bottleneck.

## [339. LangGraph Deployment](../../ai-engineer-notes/11-langgraph/339-langgraph-deployment.md)

**Q. Tricky interview question**

**Q**: "A run takes 4 minutes (many tool calls). Behind your load balancer, requests fail after 60 seconds although the graph finishes fine. What do you do?"

**A.** The HTTP timeout, not LangGraph, kills the request. Do not just raise timeouts everywhere. Use an asynchronous job pattern: `POST /runs` returns a `run_id` immediately, a worker executes the graph (background task, queue, or LangGraph server background runs), and the client polls `GET /runs/{id}` or reconnects to a stream. Checkpointing lets a crashed worker resume. Add idempotency keys so a retried POST does not start a duplicate (paid) run.

**Q1. What is `langgraph.json`? (Easy)**

**A.** The config file for the LangGraph CLI/server: it lists dependencies, graph entry points (`name: path:variable`), env file and runtime version.

**Q2. Why not use `MemorySaver` in production? (Easy)**

**A.** It lives in process RAM: lost on restart and not shared across replicas. Use Postgres/Redis savers.

**Q3. What does `langgraph dev` do? (Medium)**

**A.** Starts a local development server with hot reload and in-memory persistence, and connects to LangGraph Studio for visual debugging. It is not for production.

**Q4. How do you handle secrets and config? (Medium)**

**A.** Environment variables injected by the platform/secret manager, never baked into images; a `.env` file only for local dev and excluded from git and from the image.

**Q5. Design zero-downtime deploys for a graph whose state schema changes. (Hard)**

**A.** Existing checkpoints were written with the old schema. Make changes backward compatible: add optional fields with defaults, do not rename or retype keys in place, and write a migration node/script for breaking changes. Deploy with canary or blue/green, keep old and new versions running while old threads drain, and test by loading real old checkpoints in CI. Version the state (a `schema_version` field) so nodes can adapt.

## [340. LangGraph Best Practices](../../ai-engineer-notes/11-langgraph/340-langgraph-best-practices.md)

**Q. Tricky interview question**

**Q**: "Your graph worked in testing but in production the same user sometimes sees another user's conversation. What went wrong?"

**A.** The `thread_id` is not unique per user/session (for example a constant or a shared default), so the checkpointer loads the same saved state for different users. Fix: derive `thread_id` from an authenticated user id plus conversation id, never from client-controlled shared values; use a persistent checkpointer scoped by that id and add an authorisation check before resuming a thread.

**Q1. Why use a TypedDict for state?**

**A.** It documents the shape, helps type checking and keeps nodes agreeing on keys.

**Q2. What is a reducer?**

**A.** A function that tells LangGraph how to merge a node's update into a key, for example appending to a list instead of replacing it.

**Q3. How do you prevent infinite loops?**

**A.** Bound retries with a counter in state, route to a fallback after the limit, and set `recursion_limit` in the run config as a safety net.

**Q4. How do you test a graph without paying for LLM calls?**

**A.** Inject fake LLM functions or runnables, test routers as pure functions, and assert on state transitions. Run a small real-LLM suite separately.

**Q5. How would you make a long-running graph survive a server restart?**

**A.** Compile with a durable checkpointer (SQLite or Postgres saver), use a stable `thread_id`, make nodes idempotent so replays do not duplicate side effects (payments, emails), and resume with `ainvoke(None, config)` after an interrupt or crash.

## [341. LangGraph Studio](../../ai-engineer-notes/11-langgraph/341-langgraph-studio.md)

**Q. Tricky interview question**

**Q**: "A bug only appears after step 7 of a 12-step run that costs money each time. How do you debug efficiently?"

**A.** Use checkpoints. Load the thread in Studio (or fetch its state history), select the checkpoint just before step 7, optionally edit state, and fork/replay from there. Earlier steps are not re-executed so tokens are saved, and you can compare outputs between the original and the forked run. Add a breakpoint with `interrupt_before` on the suspicious node for repeated inspection.

**Q1. What is LangGraph Studio?**

**A.** A visual IDE to run, inspect, edit and replay LangGraph graphs.

**Q2. What command starts the local server?**

**A.** `langgraph dev` from the langgraph-cli package.

**Q3. What does langgraph.json contain?**

**A.** Dependencies, a mapping of graph names to `file:variable`, and the env file path.

**Q4. What is time travel in Studio?**

**A.** Choosing a past checkpoint, optionally editing state, and re-running from there as a new branch.

**Q5. How do Studio, LangSmith and production deployment fit together?**

**A.** Develop and debug locally in Studio with `langgraph dev`; traces go to LangSmith for evaluation; the same graph code is deployed as an API (self-hosted container or LangGraph Platform) and served to your FastAPI/front-end. Studio is not part of the request path.

## [342. LangGraph Cloud](../../ai-engineer-notes/11-langgraph/342-langgraph-cloud.md)

**Q. Tricky interview question**

**Q**: "Why not just deploy the graph inside FastAPI with a SQLite checkpointer? When does managed cloud win?"

**A.** FastAPI + SQLite works for small, single-instance apps. It breaks when you need multiple replicas (SQLite file is local), runs longer than request timeouts, queues and retries, human pauses lasting days, streaming at scale, and cron jobs. The platform gives a task queue, Postgres persistence and horizontal scaling out of the box. Trade-offs: vendor cost, less control over infrastructure, and data residency; a self-hosted container of the same server is the middle path. Decide by traffic, run duration and compliance.

**Q1. What is LangGraph Cloud?**

**A.** A managed service that deploys LangGraph graphs as scalable APIs with built-in persistence and queues.

**Q2. What file configures the deployment?**

**A.** `langgraph.json`, listing dependencies, graphs and env.

**Q3. What are threads and runs?**

**A.** A thread is a persistent conversation/state container; a run is one execution of a graph on a thread.

**Q4. How do you handle a human approval that takes two days?**

**A.** Use `interrupt` (or `interrupt_before`); state is checkpointed, the run stops, and later you resume on the same thread with the human's input.

**Q5. How do you move from local dev to production safely?**

**A.** Test with `langgraph dev`, add evaluations in LangSmith, deploy a staging revision, load-test, then promote. Keep secrets in the platform, keep a gateway for auth, version graphs, and monitor traces, latency and cost. Have a self-hosted fallback or rollback revision.

## [343. Common LangGraph Patterns](../../ai-engineer-notes/11-langgraph/343-common-langgraph-patterns.md)

**Q. Tricky interview question**

**Q**: "Your ReAct agent calls the same search tool 10 times with slightly different queries and then hits the recursion limit. What do you change?"

**A.** The agent has no stopping signal or good observations. Improve the tool (return richer, ranked results with ids), tell the model in the system prompt when to stop and to answer with what it has, add a tool-call counter in state with a forced "final answer" node after N calls, dedupe repeated calls (cache by arguments), lower the `recursion_limit` and return a graceful "needs human review" instead of an error. Also check that the tool output is not an unhelpful empty string.

**Q1. What is the ReAct pattern?**

**A.** The model alternates reasoning and acting: it decides to call a tool, reads the observation, and repeats until it can answer.

**Q2. What is a conditional edge?**

**A.** An edge whose next node is chosen by a function reading the state; it implements routers and loop exits.

**Q3. When use reflection?**

**A.** When output quality can be checked (against rules or notes) and one more pass likely improves it; always with a round cap.

**Q4. Plan-and-execute versus ReAct?**

**A.** Plan-and-execute writes a full plan first (fewer LLM calls per step, better for long tasks) but is less adaptive; ReAct decides step by step, more flexible but can wander and costs more calls.

**Q5. Design a graph to classify a 200-line invoice quickly and safely.**

**A.** Split lines (map step), fan out with the `Send` API to parallel classify nodes with limited concurrency, each with a validate step and capped retries, merge results with a reducer, route low-confidence lines to a human gate, then a final aggregation node. Use a cheap model, cache repeated descriptions, and a checkpointer so a failure resumes without redoing finished lines.

## [344. LangGraph for RAG](../../ai-engineer-notes/11-langgraph/344-langgraph-for-rag.md)

**Q. Tricky interview question**

**Q**: "Your Corrective-RAG graph improved accuracy but the bill doubled. Why, and what do you do?"

**A.** Every grading call and every rewrite is an extra LLM call, and a loop can run several times. Fixes: grade with a cheap model (gpt-4o-mini) or a cross-encoder reranker instead of an LLM, grade chunks in one batched call, cap retries at 1-2, skip grading when the vector similarity score is already high, cache rewrites, and measure the rewrite rate. Accuracy gain must be weighed against cost per answered query.

**Q1. [Easy] Why use LangGraph instead of a simple RAG chain?**

**A.** A chain is linear. LangGraph supports conditional edges and loops, so we can grade retrieval, rewrite queries, retry, and fall back.

**Q2. [Easy] What is the state in a RAG graph?**

**A.** A typed dict (or pydantic model) with question, documents, answer, retries. Each node returns a partial update that LangGraph merges into the state.

**Q3. [Medium] What is Corrective RAG versus Adaptive RAG?**

**A.** Corrective RAG grades retrieved documents and re-retrieves or searches the web if they are poor. Adaptive RAG first routes the question (no retrieval needed, vectorstore, or web search) based on its type, then may also correct.

**Q4. [Medium] How do you prevent infinite loops?**

**A.** Keep a retries counter in state, stop at a limit with a fallback node, and also set `recursion_limit` in the run config as a hard safety net.

**Q5. [Hard] How would you evaluate whether the graph is better than a plain chain?**

**A.** Build a labelled test set of tariff questions. Compare answer correctness, faithfulness (answer supported by sources), retrieval hit rate, latency p95, and cost per query for both. Track the rewrite rate and fallback rate in production; a high fallback rate means the knowledge base has gaps, not a graph problem.

## [345. LangGraph for Tariff System](../../ai-engineer-notes/11-langgraph/345-langgraph-for-tariff-system.md)

**Q. Tricky interview question**

**Q**: "The model says confidence 0.97 but the code is wrong 8 percent of the time. How do you fix the gate?"

**A.** LLM self-reported confidence is poorly calibrated. Build a labelled set, measure accuracy per confidence bucket, and set the threshold from data. Add independent signals: retrieval similarity of the chosen code, agreement across two prompts or models (self-consistency), and rule validators (chapter notes). Combine them into a score, and always send high-duty or high-value shipments to a human regardless of confidence.

**Q1. [Easy] Why split classification into several nodes?**

**A.** Each step becomes testable, debuggable and replaceable, and we get an audit trail per node.

**Q2. [Easy] What does the checkpointer do?**

**A.** It saves state after every node, so the graph can pause, resume, survive a crash and support time-travel debugging.

**Q3. [Medium] How does human-in-the-loop work in LangGraph?**

**A.** A node calls `interrupt(payload)`. The run stops and returns the payload. Later you call the graph with `Command(resume=value)` and the same `thread_id`; `interrupt` returns that value.

**Q4. [Medium] Where would you put the validator and why?**

**A.** After classify and before finalize, as deterministic code, not LLM. It enforces hard rules (code exists, chapter matches) that the model must never override.

**Q5. [Hard] How do you handle 50,000 classifications per day with a human bottleneck?**

**A.** Route by risk. Auto-approve high-confidence, low-duty items; queue the rest by priority; cache decisions for identical descriptions; use batch API for non-urgent work; feed human corrections back into a few-shot set and evaluation set; monitor the review rate and drift weekly.
