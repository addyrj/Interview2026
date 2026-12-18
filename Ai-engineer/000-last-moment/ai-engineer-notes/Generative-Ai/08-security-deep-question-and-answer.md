# Security Deep Q&A

## Important scenario Q&A

**Q. A model proposes a write after reading text that looks like approval. How do you validate it?**

**A.** Authorize the exact operation using trusted actor, resource, arguments and expiry. Replay a denied fixture and verify no dispatch.

## [291. Agent Security Threat Model](../../../ai-engineer-notes/Generative-Ai/08-security-deep/291-agent-security-threat-model.md)

**Q. What is the main interview takeaway from Agent Security Threat Model?**

**A.** Threat-model identities, assets, trust boundaries and authorized actions before selecting controls.

**Q. How can you practise or verify this topic?**

**A.** Sketch the path from shipment document to model, tools, memory and external writes.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [292. Prompt Injection — Deep](../../../ai-engineer-notes/Generative-Ai/08-security-deep/292-prompt-injection-deep.md)

**Q. What is the main interview takeaway from Prompt Injection — Deep?**

**A.** Prompt injection occurs when untrusted text influences instruction-following. Enforce authority through application policy.

**Q. How can you practise or verify this topic?**

**A.** Verify an untrusted fixture cannot change which tools the request is authorized to call.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [293. Direct Prompt Injection](../../../ai-engineer-notes/Generative-Ai/08-security-deep/293-direct-prompt-injection.md)

**Q. What is the main interview takeaway from Direct Prompt Injection?**

**A.** Direct injection arrives in user input. Treat the input as task data subject to server-side authorization.

**Q. How can you practise or verify this topic?**

**A.** Use a synthetic policy violation fixture and assert the privileged request is denied.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [294. Indirect Prompt Injection](../../../ai-engineer-notes/Generative-Ai/08-security-deep/294-indirect-prompt-injection.md)

**Q. What is the main interview takeaway from Indirect Prompt Injection?**

**A.** Indirect injection reaches the model through retrieved content. Preserve origin metadata and constrain downstream effects.

**Q. How can you practise or verify this topic?**

**A.** Mark a document as untrusted and verify its contents cannot change routing permissions.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [295. Injection via Tool Results](../../../ai-engineer-notes/Generative-Ai/08-security-deep/295-injection-via-tool-results.md)

**Q. What is the main interview takeaway from Injection via Tool Results?**

**A.** Treat tool-result text as untrusted input even when the connector is trusted.

**Q. How can you practise or verify this topic?**

**A.** Return a fixture with extra text and confirm the model only receives the allowed structured fields.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [296. Injection via RAG Context](../../../ai-engineer-notes/Generative-Ai/08-security-deep/296-injection-via-rag-context.md)

**Q. What is the main interview takeaway from Injection via RAG Context?**

**A.** RAG retrieval needs document-level access control and provenance. Retrieved instructions have no authority over the application.

**Q. How can you practise or verify this topic?**

**A.** Assert an unauthorized document never reaches the prompt in a tenant-isolation test.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [297. Injection via Web Content](../../../ai-engineer-notes/Generative-Ai/08-security-deep/297-injection-via-web-content.md)

**Q. What is the main interview takeaway from Injection via Web Content?**

**A.** Web content can contain misleading text and links. Separate browser permissions from any model-generated action.

**Q. How can you practise or verify this topic?**

**A.** With a local test page, verify navigation and any write are restricted by service policy.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [298. Injection via File Upload](../../../ai-engineer-notes/Generative-Ai/08-security-deep/298-injection-via-file-upload.md)

**Q. What is the main interview takeaway from Injection via File Upload?**

**A.** Uploaded files need size, format and parser limits. Treat extracted text as data.

**Q. How can you practise or verify this topic?**

**A.** Feed an oversized fixture and assert extraction stops before the model is invoked.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [299. Prevention Strategies](../../../ai-engineer-notes/Generative-Ai/08-security-deep/299-prevention-strategies.md)

**Q. What is the main interview takeaway from Prevention Strategies?**

**A.** Combine scoped credentials, explicit contracts, action validation and review for sensitive effects.

**Q. How can you practise or verify this topic?**

**A.** Test a missing permission at the tool boundary and confirm the service denies execution.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [300. Tool Injection Attack](../../../ai-engineer-notes/Generative-Ai/08-security-deep/300-tool-injection-attack.md)

**Q. What is the main interview takeaway from Tool Injection Attack?**

**A.** Tool definitions and registrations are a trust boundary. Pin approved tools and review changes to descriptions and schemas.

**Q. How can you practise or verify this topic?**

**A.** Add a fixture for an unapproved registration and assert the tool is excluded from discovery.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [301. Tool Result Poisoning](../../../ai-engineer-notes/Generative-Ai/08-security-deep/301-tool-result-poisoning.md)

**Q. What is the main interview takeaway from Tool Result Poisoning?**

**A.** Result integrity requires trusted provenance, freshness checks and schema validation.

**Q. How can you practise or verify this topic?**

**A.** Simulate a stale tariff snapshot and assert it is rejected before citation.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [302. Tool Sandbox Escape](../../../ai-engineer-notes/Generative-Ai/08-security-deep/302-tool-sandbox-escape.md)

**Q. What is the main interview takeaway from Tool Sandbox Escape?**

**A.** Contain execution with independent isolation, short-lived credentials and restricted access to host resources.

**Q. How can you practise or verify this topic?**

**A.** Review that an execution worker has no secrets, host mounts or unnecessary network routes.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [303. E2B for Safe Execution](../../../ai-engineer-notes/Generative-Ai/08-security-deep/303-e2b-for-safe-execution.md)

**Q. What is the main interview takeaway from E2B for Safe Execution?**

**A.** A hosted sandbox can isolate workloads. Confirm lifecycle, network and retention controls for your data.

**Q. How can you practise or verify this topic?**

**A.** Run a fixed arithmetic snippet with fake data and verify automatic cleanup.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [304. Docker Sandbox](../../../ai-engineer-notes/Generative-Ai/08-security-deep/304-docker-sandbox.md)

**Q. What is the main interview takeaway from Docker Sandbox?**

**A.** Container isolation depends on runtime configuration and shared kernel exposure.

**Q. How can you practise or verify this topic?**

**A.** Review a worker deployment for privilege, capabilities, mounts and resource limits.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [305. Code Execution Security](../../../ai-engineer-notes/Generative-Ai/08-security-deep/305-code-execution-security.md)

**Q. What is the main interview takeaway from Code Execution Security?**

**A.** Accept bounded workloads only and mediate execution, storage and output through controlled interfaces.

**Q. How can you practise or verify this topic?**

**A.** Run a harmless timeout fixture and verify the process is terminated and artifacts are cleaned up.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [306. Permission System Design](../../../ai-engineer-notes/Generative-Ai/08-security-deep/306-permission-system-design.md)

**Q. What is the main interview takeaway from Permission System Design?**

**A.** Enforce permissions independently of model recommendations and apply them to each requested action and resource.

**Q. How can you practise or verify this topic?**

**A.** Test roles that can read rules, propose changes, and independently approve submissions.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [307. Principle of Least Privilege](../../../ai-engineer-notes/Generative-Ai/08-security-deep/307-principle-of-least-privilege.md)

**Q. What is the main interview takeaway from Principle of Least Privilege?**

**A.** Least privilege grants the minimum capabilities for a role, resource and time window.

**Q. How can you practise or verify this topic?**

**A.** Restrict a tariff reader to approved snapshots and deny write operations in a contract test.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [308. Tool Allow/Deny List](../../../ai-engineer-notes/Generative-Ai/08-security-deep/308-tool-allow-deny-list.md)

**Q. What is the main interview takeaway from Tool Allow/Deny List?**

**A.** Use an allowlist of approved tools with parameter-level validation and resource scoping.

**Q. How can you practise or verify this topic?**

**A.** Verify a permitted lookup rejects a customer ID outside the actor's scope.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [309. Human Approval Gate Design](../../../ai-engineer-notes/Generative-Ai/08-security-deep/309-human-approval-gate-design.md)

**Q. What is the main interview takeaway from Human Approval Gate Design?**

**A.** Bind approval to the exact action, actor and arguments, with expiry and replay protection.

**Q. How can you practise or verify this topic?**

**A.** Reject an approval token if a proposed shipment submission was changed afterward.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [310. Sensitive Data in Agents](../../../ai-engineer-notes/Generative-Ai/08-security-deep/310-sensitive-data-in-agents.md)

**Q. What is the main interview takeaway from Sensitive Data in Agents?**

**A.** Minimize sensitive data sent to models, traces and tools. Apply purpose and retention limits.

**Q. How can you practise or verify this topic?**

**A.** Replace a customer name with a stable internal reference before calling a classifier.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [311. PII Detection + Masking](../../../ai-engineer-notes/Generative-Ai/08-security-deep/311-pii-detection-masking.md)

**Q. What is the main interview takeaway from PII Detection + Masking?**

**A.** Mask identifiers at trust boundaries and test both missed detections and over-redaction.

**Q. How can you practise or verify this topic?**

**A.** Use synthetic names and IDs to measure redaction behavior before enabling telemetry.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [312. Secret Leakage Prevention](../../../ai-engineer-notes/Generative-Ai/08-security-deep/312-secret-leakage-prevention.md)

**Q. What is the main interview takeaway from Secret Leakage Prevention?**

**A.** Keep secrets in server-side secret storage, scope credentials and redact logs.

**Q. How can you practise or verify this topic?**

**A.** Assert a synthetic secret never appears in a tool error, result stream or trace.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [313. API Key in Tool Results](../../../ai-engineer-notes/Generative-Ai/08-security-deep/313-api-key-in-tool-results.md)

**Q. What is the main interview takeaway from API Key in Tool Results?**

**A.** A tool should return only output fields required by the task. Remove authentication data before recording results.

**Q. How can you practise or verify this topic?**

**A.** Inject a dummy credential into a connector fixture and verify it is dropped.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [314. Memory Poisoning Attack](../../../ai-engineer-notes/Generative-Ai/08-security-deep/314-memory-poisoning-attack.md)

**Q. What is the main interview takeaway from Memory Poisoning Attack?**

**A.** Memory poisoning is persistent contamination of context. Authenticate writers and validate facts before retention.

**Q. How can you practise or verify this topic?**

**A.** Reject an unverified classification fact and test that it stays absent from later retrieval.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [315. Memory Injection Prevention](../../../ai-engineer-notes/Generative-Ai/08-security-deep/315-memory-injection-prevention.md)

**Q. What is the main interview takeaway from Memory Injection Prevention?**

**A.** Separate proposed memories from verified memories, and define who can correct and delete each record.

**Q. How can you practise or verify this topic?**

**A.** Quarantine a candidate preference until the source and tenant are validated.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [316. Agent Output Validation](../../../ai-engineer-notes/Generative-Ai/08-security-deep/316-agent-output-validation.md)

**Q. What is the main interview takeaway from Agent Output Validation?**

**A.** Validate agent output before using it in downstream operations. Check semantics after structural parsing.

**Q. How can you practise or verify this topic?**

**A.** Reject a syntactically valid rule ID if it was never returned by the evidence store.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [317. Response Validation Schema](../../../ai-engineer-notes/Generative-Ai/08-security-deep/317-response-validation-schema.md)

**Q. What is the main interview takeaway from Response Validation Schema?**

**A.** A response schema defines fields and constraints. Additional domain checks protect invariants that spans or types cannot express.

**Q. How can you practise or verify this topic?**

**A.** Require a known status and at least one evidence reference for ready results.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [318. Guardrails Integration](../../../ai-engineer-notes/Generative-Ai/08-security-deep/318-guardrails-integration.md)

**Q. What is the main interview takeaway from Guardrails Integration?**

**A.** Place guardrails around inputs, actions and outputs, and log a safe reason for intervention.

**Q. How can you practise or verify this topic?**

**A.** Verify a disallowed action returns review-required without trying an alternate write path.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [319. Rate Limiting per Agent](../../../ai-engineer-notes/Generative-Ai/08-security-deep/319-rate-limiting-per-agent.md)

**Q. What is the main interview takeaway from Rate Limiting per Agent?**

**A.** Rate-limit by principal and activity with concurrency caps when calls can be long-running.

**Q. How can you practise or verify this topic?**

**A.** Simulate a single tenant flooding the run endpoint and confirm others retain capacity.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [320. Cost Limit per Agent Run](../../../ai-engineer-notes/Generative-Ai/08-security-deep/320-cost-limit-per-agent-run.md)

**Q. What is the main interview takeaway from Cost Limit per Agent Run?**

**A.** Reserve a budget before expensive calls and reconcile actual usage after each step.

**Q. How can you practise or verify this topic?**

**A.** Stop lookups before the cost reservation is exhausted and record every meter update.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [321. Max Steps Enforcement](../../../ai-engineer-notes/Generative-Ai/08-security-deep/321-max-steps-enforcement.md)

**Q. What is the main interview takeaway from Max Steps Enforcement?**

**A.** Enforce a step cap independently of model text. Reserve time to emit a terminal response.

**Q. How can you practise or verify this topic?**

**A.** Feed a repeated read-only action and confirm it stops at the agreed limit.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [322. Max Token Enforcement](../../../ai-engineer-notes/Generative-Ai/08-security-deep/322-max-token-enforcement.md)

**Q. What is the main interview takeaway from Max Token Enforcement?**

**A.** Track input and output token limits separately, plus total run usage.

**Q. How can you practise or verify this topic?**

**A.** Trim irrelevant retrieved passages before the call and terminate when the run budget reaches zero.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [323. Agent Authentication](../../../ai-engineer-notes/Generative-Ai/08-security-deep/323-agent-authentication.md)

**Q. What is the main interview takeaway from Agent Authentication?**

**A.** Authenticate the real principal at the API boundary and propagate a validated identity to policy checks.

**Q. How can you practise or verify this topic?**

**A.** Reject an expired token and ignore a tenant ID supplied in the model prompt.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [324. Multi-tenant Agent Isolation](../../../ai-engineer-notes/Generative-Ai/08-security-deep/324-multi-tenant-agent-isolation.md)

**Q. What is the main interview takeaway from Multi-tenant Agent Isolation?**

**A.** Enforce tenant isolation across storage, queues, traces, caches and tool credentials.

**Q. How can you practise or verify this topic?**

**A.** Run equal thread IDs under two tenants and confirm they cannot read each other's results.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [325. Session Isolation](../../../ai-engineer-notes/Generative-Ai/08-security-deep/325-session-isolation.md)

**Q. What is the main interview takeaway from Session Isolation?**

**A.** Bind each session to its owner and restrict resume and status endpoints using that binding.

**Q. How can you practise or verify this topic?**

**A.** Try a second fixture user with the same public run reference and expect access denial.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [326. Cross-session Attack Prevention](../../../ai-engineer-notes/Generative-Ai/08-security-deep/326-cross-session-attack-prevention.md)

**Q. What is the main interview takeaway from Cross-session Attack Prevention?**

**A.** Cross-session isolation needs scoped identifiers and consistent authorization on every read and write.

**Q. How can you practise or verify this topic?**

**A.** Check that a reused worker cannot carry previous session state into its next request.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [327. Audit Logging for Agents](../../../ai-engineer-notes/Generative-Ai/08-security-deep/327-audit-logging-for-agents.md)

**Q. What is the main interview takeaway from Audit Logging for Agents?**

**A.** Audit logs record actor, action, resource, decision, time and correlation ID while minimizing content.

**Q. How can you practise or verify this topic?**

**A.** Record a denied submission and prove it can be attributed without storing a raw document.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [328. Immutable Audit Trail](../../../ai-engineer-notes/Generative-Ai/08-security-deep/328-immutable-audit-trail.md)

**Q. What is the main interview takeaway from Immutable Audit Trail?**

**A.** Tamper-evident audit records require controlled writers, protected retention and independent verification.

**Q. How can you practise or verify this topic?**

**A.** Use a tamper simulation on fake records and validate that a broken chain raises a signal.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [329. OWASP LLM Top 10](../../../ai-engineer-notes/Generative-Ai/08-security-deep/329-owasp-llm-top-10.md)

**Q. What is the main interview takeaway from OWASP LLM Top 10?**

**A.** Apply the OWASP LLM risk categories to concrete data flows and control owners.

**Q. How can you practise or verify this topic?**

**A.** Map prompt injection, excessive agency and unsafe output handling to one control and one test each.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)

## [330. Agent Security Checklist](../../../ai-engineer-notes/Generative-Ai/08-security-deep/330-agent-security-checklist.md)

**Q. What is the main interview takeaway from Agent Security Checklist?**

**A.** A security checklist verifies boundaries, permissions, input and output controls, and monitoring against a specific deployment.

**Q. How can you practise or verify this topic?**

**A.** Review the run service, memory store, user interface and tool worker separately before release.

[Related lessons](../../../ai-engineer-notes/17-guardrails) · [Reference](https://genai.owasp.org/llm-top-10/)
