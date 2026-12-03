# Problems Q&A

## [521. Build MCP Server from Scratch](../../../../ai-engineer-notes/Generative-Ai/15-problems/521-build-mcp-server-from-scratch/notes.md)

**Q. What is the main interview takeaway from Build MCP Server from Scratch?**

**A.** An MCP server exposes typed operations and resources through a defined protocol. Start with a read-only fixture catalogue.

**Q. How can you practise or verify this topic?**

**A.** Build a tool that receives a rule ID and returns known, missing or invalid. Verify discovery and all three results.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/Generative-Ai/01-mcp/010-building-mcp-server-python.md)

## [522. Build MCP Client Integration](../../../../ai-engineer-notes/Generative-Ai/15-problems/522-build-mcp-client-integration/notes.md)

**Q. What is the main interview takeaway from Build MCP Client Integration?**

**A.** An MCP client connects to an approved server, discovers tools and validates responses.

**Q. How can you practise or verify this topic?**

**A.** Connect to the fixture server and verify a refused or unknown tool produces a clear client error.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/Generative-Ai/01-mcp/013-mcp-client-integration.md)

## [523. Build OpenAI SDK Agent](../../../../ai-engineer-notes/Generative-Ai/15-problems/523-build-openai-sdk-agent/notes.md)

**Q. What is the main interview takeaway from Build OpenAI SDK Agent?**

**A.** An SDK agent combines instructions, a runner and typed tools. Keep tool effects bounded and independently authorized.

**Q. How can you practise or verify this topic?**

**A.** Implement a fixture tariff lookup and verify the response includes the returned evidence ID.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/Generative-Ai/02-openai-agents-sdk/034-agent-class-complete.md)

## [524. Build Handoff System](../../../../ai-engineer-notes/Generative-Ai/15-problems/524-build-handoff-system/notes.md)

**Q. What is the main interview takeaway from Build Handoff System?**

**A.** A handoff transfers control with only the context required by the receiver.

**Q. How can you practise or verify this topic?**

**A.** Pass a disputed result from analyst to reviewer and test that it cannot hand off to an unapproved destination.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/Generative-Ai/02-openai-agents-sdk/037-handoffs-complete-guide.md)

## [525. Build CrewAI Research Crew](../../../../ai-engineer-notes/Generative-Ai/15-problems/525-build-crewai-research-crew/notes.md)

**Q. What is the main interview takeaway from Build CrewAI Research Crew?**

**A.** A research crew separates evidence collection and synthesis into tasks with explicit contracts.

**Q. How can you practise or verify this topic?**

**A.** Build a two-role crew over static fixtures and reject a summary that invents a citation.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/088-crew-complete-guide.md)

## [526. Build CrewAI Flow](../../../../ai-engineer-notes/Generative-Ai/15-problems/526-build-crewai-flow/notes.md)

**Q. What is the main interview takeaway from Build CrewAI Flow?**

**A.** A Flow coordinates routing, typed state and deterministic checks around flexible reasoning.

**Q. How can you practise or verify this topic?**

**A.** Create normalize, lookup and decision steps and test ready and review branches.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/113-flow-plus-crew-together.md)

## [527. Build AutoGen GroupChat](../../../../ai-engineer-notes/Generative-Ai/15-problems/527-build-autogen-groupchat/notes.md)

**Q. What is the main interview takeaway from Build AutoGen GroupChat?**

**A.** An AutoGen team coordinates turns and termination among participants.

**Q. How can you practise or verify this topic?**

**A.** Build an analyst and reviewer exchange with a mock client. Assert it stops at consensus or the turn cap.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/148-roundrobingroupchat.md)

## [528. Build Agentic RAG Complete](../../../../ai-engineer-notes/Generative-Ai/15-problems/528-build-agentic-rag-complete/notes.md)

**Q. What is the main interview takeaway from Build Agentic RAG Complete?**

**A.** Agentic RAG chooses whether to retrieve further evidence according to a bounded policy.

**Q. How can you practise or verify this topic?**

**A.** Build a lookup and evidence checker and verify when a second query is useful and when the workflow stops.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/21-interview-problems/572-build-rag-from-scratch/notes.md)

## [529. Build Self-RAG System](../../../../ai-engineer-notes/Generative-Ai/15-problems/529-build-self-rag-system/notes.md)

**Q. What is the main interview takeaway from Build Self-RAG System?**

**A.** Self-RAG style workflows decide when to retrieve and critique the relevance and grounding of evidence.

**Q. How can you practise or verify this topic?**

**A.** Add a relevance gate to a fixture RAG system and compare unsupported statements before and after.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/07-rag-pipeline)

## [530. Build Corrective RAG](../../../../ai-engineer-notes/Generative-Ai/15-problems/530-build-corrective-rag/notes.md)

**Q. What is the main interview takeaway from Build Corrective RAG?**

**A.** Corrective RAG changes the retrieval path if initial evidence is inadequate.

**Q. How can you practise or verify this topic?**

**A.** Seed an irrelevant first result, then use a controlled alternate query and route persistent misses to review.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/07-rag-pipeline)

## [531. Build Supervisor Multi-Agent](../../../../ai-engineer-notes/Generative-Ai/15-problems/531-build-supervisor-multi-agent/notes.md)

**Q. What is the main interview takeaway from Build Supervisor Multi-Agent?**

**A.** A supervisor delegates typed work items and aggregates independently validated outcomes.

**Q. How can you practise or verify this topic?**

**A.** Build a supervisor with two fixture workers and test incomplete, duplicate and conflicting results.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/21-interview-problems/583-build-multi-agent-system/notes.md)

## [532. Build Agent + E2B Code Exec](../../../../ai-engineer-notes/Generative-Ai/15-problems/532-build-agent-e2b-code-exec/notes.md)

**Q. What is the main interview takeaway from Build Agent + E2B Code Exec?**

**A.** A sandbox integration runs scoped analysis and returns a typed result or artifact reference.

**Q. How can you practise or verify this topic?**

**A.** Compute a fixed summary from mock data. Assert session cleanup on success and failure.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/Generative-Ai/10-e2b-code-execution/372-running-python-in-sandbox.md)

## [533. Build Browser Agent](../../../../ai-engineer-notes/Generative-Ai/15-problems/533-build-browser-agent/notes.md)

**Q. What is the main interview takeaway from Build Browser Agent?**

**A.** A browser agent needs a bounded environment, approved actions and verified stopping conditions.

**Q. How can you practise or verify this topic?**

**A.** Build read-only navigation inside a local catalogue fixture and test blocked navigation and timeout.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/Generative-Ai/11-browser-computer-use/392-playwright-agent.md)

## [534. Build Data Analysis Agent](../../../../ai-engineer-notes/Generative-Ai/15-problems/534-build-data-analysis-agent/notes.md)

**Q. What is the main interview takeaway from Build Data Analysis Agent?**

**A.** A data analysis agent validates data, computes results and reports provenance.

**Q. How can you practise or verify this topic?**

**A.** Calculate counts and totals from a synthetic CSV and compare them with a baseline calculation.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/21-interview-problems/586-build-csv-chat-app/notes.md)

## [535. Build SQL Agent](../../../../ai-engineer-notes/Generative-Ai/15-problems/535-build-sql-agent/notes.md)

**Q. What is the main interview takeaway from Build SQL Agent?**

**A.** A SQL agent needs scoped credentials, bounded result size and independently validated operations.

**Q. How can you practise or verify this topic?**

**A.** Query a read-only fixture view with prepared parameters. Verify write attempts cannot reach the database.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/09-tool-use)

## [536. Build Document Agent](../../../../ai-engineer-notes/Generative-Ai/15-problems/536-build-document-agent/notes.md)

**Q. What is the main interview takeaway from Build Document Agent?**

**A.** A document agent extracts evidence with page provenance and explicit uncertainty.

**Q. How can you practise or verify this topic?**

**A.** Read a synthetic invoice, validate totals and return the page source for each critical field.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/21-interview-problems/584-build-document-qa-system/notes.md)

## [537. Build Research + Write Agent](../../../../ai-engineer-notes/Generative-Ai/15-problems/537-build-research-write-agent/notes.md)

**Q. What is the main interview takeaway from Build Research + Write Agent?**

**A.** Separate research artifacts from drafted text so claims can be verified.

**Q. How can you practise or verify this topic?**

**A.** Write a short report from fixture sources and reject every claim without a supported citation.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/21-interview-problems/588-build-research-agent/notes.md)

## [538. Build Agent with mem0](../../../../ai-engineer-notes/Generative-Ai/15-problems/538-build-agent-with-mem0/notes.md)

**Q. What is the main interview takeaway from Build Agent with mem0?**

**A.** A memory integration should retain selected facts across runs under an authorized identity.

**Q. How can you practise or verify this topic?**

**A.** Store a synthetic language preference with Mem0, verify scoped recall, then delete and recheck.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/13-memory/379-mem0-library.md)

## [539. Build Agent with Zep](../../../../ai-engineer-notes/Generative-Ai/15-problems/539-build-agent-with-zep/notes.md)

**Q. What is the main interview takeaway from Build Agent with Zep?**

**A.** Temporal context matters when graph facts change. Record and query relationships at their effective times.

**Q. How can you practise or verify this topic?**

**A.** Use synthetic Zep data where a customer changes its supplier and query before and after the change.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/13-memory/378-zep-memory-server.md)

## [540. Add LangSmith to Agent](../../../../ai-engineer-notes/Generative-Ai/15-problems/540-add-langsmith-to-agent/notes.md)

**Q. What is the main interview takeaway from Add LangSmith to Agent?**

**A.** Tracing should connect the request, model and tool operations while protecting data.

**Q. How can you practise or verify this topic?**

**A.** Instrument a fixture run in LangSmith and verify parent-child structure and redaction.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/21-interview-problems/590-build-langsmith-tracing/notes.md)

## [541. Add Evaluation Pipeline](../../../../ai-engineer-notes/Generative-Ai/15-problems/541-add-evaluation-pipeline/notes.md)

**Q. What is the main interview takeaway from Add Evaluation Pipeline?**

**A.** An evaluation pipeline freezes inputs and compares outcomes by version.

**Q. How can you practise or verify this topic?**

**A.** Create a fixture dataset and fail the check on a new violation of the evidence requirement.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/21-interview-problems/589-build-rag-evaluation-pipeline/notes.md)

## [542. Add Guardrails to Agent](../../../../ai-engineer-notes/Generative-Ai/15-problems/542-add-guardrails-to-agent/notes.md)

**Q. What is the main interview takeaway from Add Guardrails to Agent?**

**A.** Guardrails check independently enforceable invariants around inputs, actions and outputs.

**Q. How can you practise or verify this topic?**

**A.** Add a missing-evidence gate and verify no ready result is emitted for unsupported claims.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/21-interview-problems/592-build-guardrails-layer/notes.md)

## [543. Build Complete Agent API](../../../../ai-engineer-notes/Generative-Ai/15-problems/543-build-complete-agent-api/notes.md)

**Q. What is the main interview takeaway from Build Complete Agent API?**

**A.** A complete API needs authorization, typed job states, progress and recoverable execution.

**Q. How can you practise or verify this topic?**

**A.** Implement submit, status and cancel against a fake queue and test unauthorized access.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/21-interview-problems/571-build-basic-llm-chat-fastapi/notes.md)

## [544. Build Multi-tenant Agent](../../../../ai-engineer-notes/Generative-Ai/15-problems/544-build-multi-tenant-agent/notes.md)

**Q. What is the main interview takeaway from Build Multi-tenant Agent?**

**A.** Multi-tenant designs isolate every storage, execution and observability boundary.

**Q. How can you practise or verify this topic?**

**A.** Create two tenants with matching run IDs and verify neither can retrieve the other's outputs.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/Generative-Ai/08-security-deep/324-multi-tenant-agent-isolation.md)

## [545. Add Security Layer](../../../../ai-engineer-notes/Generative-Ai/15-problems/545-add-security-layer/notes.md)

**Q. What is the main interview takeaway from Add Security Layer?**

**A.** An agent security layer consists of authentication, scoped tool policy, validation and an audit trail.

**Q. How can you practise or verify this topic?**

**A.** Use dummy users and synthetic actions to prove authorization works at the execution boundary.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/Generative-Ai/08-security-deep/330-agent-security-checklist.md)

## [546. Debug Infinite Loop](../../../../ai-engineer-notes/Generative-Ai/15-problems/546-debug-infinite-loop/notes.md)

**Q. What is the main interview takeaway from Debug Infinite Loop?**

**A.** A loop investigation needs a trace of work, progress and repeated calls.

**Q. How can you practise or verify this topic?**

**A.** Replay repeated read-only calls and demonstrate a no-progress stop before the step cap.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/Generative-Ai/07-evaluation-deep/262-loop-detection-scoring.md)

## [547. Debug Tool Failure](../../../../ai-engineer-notes/Generative-Ai/15-problems/547-debug-tool-failure/notes.md)

**Q. What is the main interview takeaway from Debug Tool Failure?**

**A.** Diagnose tool failures by separating validation, transport, upstream and domain errors.

**Q. How can you practise or verify this topic?**

**A.** Inject one failure of each kind and show how retry behavior differs.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/Generative-Ai/07-evaluation-deep/263-recovery-ability-scoring.md)

## [548. Debug Memory Leak](../../../../ai-engineer-notes/Generative-Ai/15-problems/548-debug-memory-leak/notes.md)

**Q. What is the main interview takeaway from Debug Memory Leak?**

**A.** Memory leak diagnosis compares retained objects and resource counts across runs.

**Q. How can you practise or verify this topic?**

**A.** Repeat a fixture job with an open resource, then verify proper teardown stops unbounded growth.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/Generative-Ai/09-performance-deep/360-performance-monitoring.md)

## [549. Optimize Slow Agent](../../../../ai-engineer-notes/Generative-Ai/15-problems/549-optimize-slow-agent/notes.md)

**Q. What is the main interview takeaway from Optimize Slow Agent?**

**A.** Optimize only after measuring the critical path, and compare quality and latency together.

**Q. How can you practise or verify this topic?**

**A.** Parallelize two independent reads and confirm result equivalence on fixed cases.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/21-interview-problems/598-debug-slow-rag-pipeline/notes.md)

## [550. Scale Agent to Production](../../../../ai-engineer-notes/Generative-Ai/15-problems/550-scale-agent-to-production/notes.md)

**Q. What is the main interview takeaway from Scale Agent to Production?**

**A.** Production scaling needs backpressure, worker limits, quotas and recovery tests.

**Q. How can you practise or verify this topic?**

**A.** Run a burst simulation with a slow dependency and verify admission, p95 and progress reporting.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/Generative-Ai/14-deployment/520-agent-production-checklist.md)

## [551. Framework Comparison](../../../../ai-engineer-notes/Generative-Ai/15-problems/551-framework-comparison/notes.md)

**Q. What is the main interview takeaway from Framework Comparison?**

**A.** Compare frameworks by orchestration, persistence, collaboration model and operational requirements.

**Q. How can you practise or verify this topic?**

**A.** Fill a comparison for one tariff scenario using LangGraph state, CrewAI roles, SDK handoffs and AutoGen teams.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/072-crewai-vs-langgraph-vs-sdk.md)

## [552. When to Use Which Framework](../../../../ai-engineer-notes/Generative-Ai/15-problems/552-when-to-use-which-framework/notes.md)

**Q. What is the main interview takeaway from When to Use Which Framework?**

**A.** Choose based on deterministic transitions, model-directed delegation, team semantics and deployment needs.

**Q. How can you practise or verify this topic?**

**A.** Pick a framework for two different workflows and justify the choice using a failure case for each.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/Generative-Ai/04-autogen-complete/160-autogen-vs-langgraph.md)

## [553. Agent Architecture Decisions](../../../../ai-engineer-notes/Generative-Ai/15-problems/553-agent-architecture-decisions/notes.md)

**Q. What is the main interview takeaway from Agent Architecture Decisions?**

**A.** Record decisions as requirements, options, assumptions, choice and measurable validation.

**Q. How can you practise or verify this topic?**

**A.** Write an architecture decision for using a queue and state when synchronous execution would suffice.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/19-system-design)

## [554. Agent System Design Interview](../../../../ai-engineer-notes/Generative-Ai/15-problems/554-agent-system-design-interview/notes.md)

**Q. What is the main interview takeaway from Agent System Design Interview?**

**A.** In an interview, clarify scope, sketch data flow, explain trade-offs, estimate capacity and discuss failures.

**Q. How can you practise or verify this topic?**

**A.** Walk through a shipment agent from request to grounded output, including policy, recovery and review.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/21-interview-problems/600-design-complete-ai-system/notes.md)

## [555. Agent Cost Estimation](../../../../ai-engineer-notes/Generative-Ai/15-problems/555-agent-cost-estimation/notes.md)

**Q. What is the main interview takeaway from Agent Cost Estimation?**

**A.** Estimate cost from input/output tokens, tool use, retries and compute, calibrated by measured traffic.

**Q. How can you practise or verify this topic?**

**A.** Compute cost for expected and peak usage using example rates and label the assumptions.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/21-interview-problems/593-build-cost-tracker/notes.md)

## [556. MCP Interview Questions](../../../../ai-engineer-notes/Generative-Ai/15-problems/556-mcp-interview-questions/notes.md)

**Q. What is the main interview takeaway from MCP Interview Questions?**

**A.** Know MCP roles, tool discovery, transport choices and trust boundaries.

**Q. How can you practise or verify this topic?**

**A.** Explain why discovery alone cannot authorize a tool, then discuss a malformed response and recovery.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/Generative-Ai/01-mcp/001-mcp-what-why.md)

## [557. OpenAI SDK Interview Questions](../../../../ai-engineer-notes/Generative-Ai/15-problems/557-openai-sdk-interview-questions/notes.md)

**Q. What is the main interview takeaway from OpenAI SDK Interview Questions?**

**A.** Know how SDK agents are run, how tools and handoffs work, and where application policy belongs.

**Q. How can you practise or verify this topic?**

**A.** Explain how to test an agent with a fake tool and confirm no unapproved handoff occurs.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/Generative-Ai/02-openai-agents-sdk/034-agent-class-complete.md)

## [558. CrewAI Interview Questions](../../../../ai-engineer-notes/Generative-Ai/15-problems/558-crewai-interview-questions/notes.md)

**Q. What is the main interview takeaway from CrewAI Interview Questions?**

**A.** Know CrewAI roles, tasks, process types and how Flows coordinate deterministic decisions.

**Q. How can you practise or verify this topic?**

**A.** Compare a sequential crew with a Flow that routes uncertain results to review.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/Generative-Ai/03-crewai-complete/125-crewai-best-practices.md)

## [559. LangGraph Advanced Questions](../../../../ai-engineer-notes/Generative-Ai/15-problems/559-langgraph-advanced-questions/notes.md)

**Q. What is the main interview takeaway from LangGraph Advanced Questions?**

**A.** Know reducer semantics, Send, Command, interrupts, checkpoints and streaming boundaries.

**Q. How can you practise or verify this topic?**

**A.** Explain why resuming a paused node can duplicate side effects unless the application handles replay.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/Generative-Ai/06-langgraph-advanced/201-langgraph-advanced-state-design.md)

## [560. Complete Agent System Design](../../../../ai-engineer-notes/Generative-Ai/15-problems/560-complete-agent-system-design/notes.md)

**Q. What is the main interview takeaway from Complete Agent System Design?**

**A.** A complete design ties user outcomes to architecture, data and tool policy, evaluation and operations.

**Q. How can you practise or verify this topic?**

**A.** Design a tariff research service with explicit schemas, evidence, human review, a failure matrix and an evaluation plan.

[Related lessons](../../../../ai-engineer-notes/21-interview-problems)

[Implementation reference](../../../../ai-engineer-notes/21-interview-problems/600-design-complete-ai-system/notes.md)
