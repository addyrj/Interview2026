# Project scenarios · AI Engineer last-minute Q&A

Use these answers to discuss the practice project. State your own implementation results and use the linked full walkthrough for details.

## Knowledge Base RAG Chatbot

[Complete project walkthrough](../../project-scenarios/ai-projects-notes/project-a-knowledge-bot/02-25-project-walkthrough.md)

1. **Why RAG?** Compare actual FAQ and search failures first. RAG adds generation over retrieved evidence.
2. **When is keyword search enough?** When users reliably reach the correct passage with existing terminology.
3. **What is your document grain?** Immutable version and section/chunk IDs with source offsets.
4. **What about duplicates?** Content hash and version-scoped chunk identity with atomic activation.
5. **How do you handle deletion?** Revoke visibility, invalidate affected cache and remove obsolete chunks on a controlled cleanup path.
6. **Why overlap?** Preserve boundary context at the cost of duplicate tokens.
7. **How choose embedding model?** Compare held-out retrieval, dimensions, language coverage and cost.
8. **Change dimensions safely?** Build a versioned parallel index; evaluate before switching.
9. **Why pgvector?** SQL access predicates and transactional metadata fit the example corpus; profile before scaling.
10. **HNSW trade-off?** Fast approximate lookup with extra index memory/build cost and possible recall loss.
11. **How prevent access leakage?** Authorize before retrieval and scope cache and thread data.
12. **What is hybrid search?** Combine lexical and semantic rankings for exact terms and paraphrases.
13. **Why rerank?** Improve relevance among retrieved candidates, subject to the latency budget.
14. **How detect retrieval failure?** Inspect whether a supporting passage appears in the authorized candidate list.
15. **How detect generation failure?** Compare the output claim to the retrieved evidence.
16. **Does a citation guarantee accuracy?** Verify the cited passage supports the actual claim.
17. **What is your abstention policy?** Missing, conflicting or unauthorized evidence leads to clarification or handoff.
18. **Handle prompt injection in a PDF?** Treat content as data and enforce policies outside the model.
19. **How protect memory?** Authorize thread ownership, limit context and refresh facts from current sources.
20. **How recover a timeout?** Use run state, bounded deadline and safe retry of reads.
21. **What if a model returns malformed output?** Validate schema and apply a limited repair or return an explicit unavailable state.
22. **How test streaming?** Exercise event order, first-event latency, disconnect and authorized resume.
23. **How estimate cost?** Multiply observed token and tool usage by applicable rates, including retries and cache hit rate.
24. **How roll back?** Restore compatible prompt/model/index configuration and check policy revisions and caches.
25. **What did you measure?** State actual local fixture results and distinguish them from pilot targets.

## Customer Support AI Agent

[Complete project walkthrough](../../project-scenarios/ai-projects-notes/project-b-support-agent/02-25-project-walkthrough.md)

1. **Why an agent?** It interprets variable customer questions and selects permitted tools with context.
2. **When use a fixed workflow?** Repeated, regulated or sensitive transitions need explicit state and rules.
3. **What is MCP?** A protocol for exposing discoverable tools and context through standardized connections.
4. **Why MCP for order tools?** Reuse across applications and a deployable service boundary, with extra network and auth cost.
5. **Where does identity come from?** The authenticated application context passed to the service.
6. **Can tool arguments contain a customer ID?** Validate resource ownership against the authenticated caller in the handler.
7. **What if discovery passes but invocation fails?** Check scopes, caller and resource authorization at invocation.
8. **How represent a refund?** A proposed action with stable operation ID, amount, eligibility and explicit state.
9. **Why human review?** A policy-controlled decision for exceptions or sensitive operations.
10. **How persist approval?** Record operation fingerprint, reviewer, expiry and decision.
11. **Why recheck after approval?** Order state, eligibility and permissions can change while a run is paused.
12. **What is idempotency?** The same logical operation returns its recorded outcome without repeating its effect.
13. **What if an operation ID has different arguments?** Reject the conflict and require a new operation identity.
14. **What if the provider times out?** Query or reconcile its outcome using the stable provider key before retry.
15. **How use LangGraph?** Represent intent, tool, approval, execute, and terminal states explicitly.
16. **What is middleware useful for?** Bounded calls, structured policies and invocation-level controls.
17. **How avoid loops?** Use a recursion/iteration budget, observe progress and return a bounded failure.
18. **What about prompt injection?** Tool allowlists, authenticated resource checks and output validation remain enforced outside prompts.
19. **What is your fallback?** Clarification or support handoff with a safe summary and known operation status.
20. **What metrics matter?** Correct task completion, unsafe operations, escalation, tool success, latency and cost.
21. **Do you log full tool arguments?** Use redacted trace metadata and audited sensitive records with controlled access.
22. **What about parallel tools?** Parallelize independent reads with concurrency bounds and serialized or reconciled writes.
23. **How test a model upgrade?** Replay transcripts, evaluate tool decisions and compare outcomes before rollout.
24. **How recover across deployment?** Persist run/checkpoint schema and maintain versioned workflow compatibility.
25. **What did you actually verify?** The local SQLite lab checks scoped access, approval and replay of one simulated effect.

## Classification Review Assistant

[Complete project walkthrough](../../project-scenarios/ai-projects-notes/project-c-tariff-system/02-25-project-walkthrough.md)

1. **What user pain are you solving?** Reduce reviewer time gathering likely entries, attributes and supporting evidence.
2. **Why keep a human decision?** Evidence and product attributes can be incomplete and decisions have downstream consequences.
3. **What is the data grain?** Candidate ID within a specific catalog version, with source passages.
4. **What attributes extract?** Supplied material, use and other relevant product details, leaving unknowns explicit.
5. **How handle exact codes?** Validate and look up the exact code in the intended reference version.
6. **Why hybrid retrieval?** Identifier/keyword matching and semantic descriptions have different strengths.
7. **Why hierarchy-aware chunking?** Preserve context and distinguish similar sibling entries.
8. **How handle a catalog update?** Stage and validate a full version, then atomically activate it.
9. **Why store historic versions?** Reproduce the evidence and rules available at a previous review.
10. **What is top-k recall?** Fraction of resolvable examples where a reviewed relevant candidate appears in the top k.
11. **What is top-one accuracy?** Fraction of resolved reviewed examples with the expected top-ranking candidate.
12. **Is similarity a confidence probability?** Calibrate any confidence policy against reviewed examples.
13. **How handle missing material?** Preserve plausible candidates and ask for the attribute that distinguishes them.
14. **What if only one candidate appears?** Validate its required fields and evidence before showing it for review.
15. **What if the LLM invents a code?** Verify against the retrieved permitted identifiers, then repair or defer.
16. **Why structured output?** Predictable API fields, easier validation and evaluation.
17. **How use MCP?** Expose controlled versioned reference lookup, with caller and resource scope enforced.
18. **When use LangGraph?** Explicit clarification, review pause, resume and terminal decisions need observable state.
19. **Why PostgreSQL?** Relational links and transactional review history fit the data model, plus optional pgvector.
20. **How avoid race conditions in review?** Row versions and conditional updates, followed by append-only review history.
21. **How estimate cost?** Track retrieval latency, model tokens and reviewer effort per completed case.
22. **How handle upstream timeouts?** Preserve case state, bound retries and offer a reviewable incomplete result.
23. **How compare an index change?** Use a stable reviewed dataset, inspect top-k recall per category and measure latency.
24. **How secure the service?** Authenticated case ownership, permitted reference access, controlled reviewer privilege and audit.
25. **What did you implement?** A fictional exact-attribute review exercise and tests for ambiguity and version isolation.
