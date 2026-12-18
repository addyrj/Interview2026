# Production troubleshooting · Agentic AI and mobile full stack

Use each case to practise explaining the symptom, evidence, root cause, fix, verification and trade-off. The failures and targets are illustrative rehearsal cases.

| Scenario | Evidence to collect | Fix to explain | Verification |
| --- | --- | --- | --- |
| FastAPI p95 rises while CPU is low | Request traces, event-loop lag, async driver and pool wait time | Move blocking I/O to a suitable async path, bound concurrency and pool wait; isolate CPU-bound jobs | Compare p95 and timeout rate at the same offered load |
| Database CPU and reads rise after a new filter | Slow query fingerprint, EXPLAIN (ANALYZE, BUFFERS) on safe representative data, index and table stats | Check predicate selectivity and join cardinality; add or adjust the measured index | Verify results, execution plan, reads and write cost |
| MCP tool returns timeout after a payment request | Run ID, operation ID, server trace, provider operation record | Reconcile operation state and use a persistent idempotency key | Replay a lost acknowledgement and confirm a single effect |
| React streaming answer arrives all at once | Browser response timing, FastAPI generator, proxy buffering, upstream chunks | Stream flushable events, configure proxy and heartbeat, bound queued output | Measure time to first event through the production route |
| User changes account but sees a prior conversation | Caller, tenant, cache key, thread owner and authorization decision | Authorize each thread and scope retrieval/cache state to validated identity | Run a denied cross-account test and a permitted same-account test |
| Mobile login sends ten refresh calls | 401 timeline, token generation, app session and interceptor traces | Single-flight refresh, server-side token rotation and session-scoped retry | Concurrent 401 test, refresh failure and logout during refresh |
| Offline inspection duplicates after reconnect | Local outbox operation ID, server unique constraint, commit time | Persist operation ID and outcome atomically; replay same operation with same ID | Kill app after server commit before acknowledgement, restart and sync |
| Android release crashes while debug works | Installed build ID, symbolicated trace, ABI, shrinker and library versions | Reproduce signed release, correct the failing package/configuration and stage rollout | Verify the same device/OS/build path before increasing rollout |
| AWS API returns 502/504 | ALB or API Gateway logs, target readiness, upstream timeouts, service logs | Diagnose unhealthy tasks or timeout mismatch; fix readiness or asynchronous job path | Correlate one request across layers and measure target health |
| Linux service is unreachable | `systemctl status`, `journalctl -u`, `ss -ltnp`, `curl` local health, DNS resolution and proxy logs | Fix the layer identified from evidence, then check the configured exposure | Local health, authorized remote request, restart and log correlation |
| Deployment adds a column while older app versions run | SQL migration revision, lock waits, old/new binary versions | Expand schema, backfill in bounded batches, switch reads/writes, contract after compatibility window | Run both client versions against the expanded schema and test rollback |
| Log contains a credential or sensitive user data | Redacted incident timeline, logging fields, affected consumers | Restrict access, rotate the affected credential, fix redaction at the logging boundary | Inject a dummy secret into normal and failure paths, assert absence from logs |

## Quick interview Q&A

**Q. Where do you start when a mobile screen is slow?**

**A.** Capture interaction timing in a release build, separate network, parsing, JS render and UI-thread work, then optimize the measured bottleneck. Confirm data correctness and compare the same device and test flow.

**Q. A 504 error appears during an agent run. Do you immediately retry?**

**A.** Find which deadline expired. Retry a bounded safe operation where appropriate. Resolve the state of uncertain writes first and preserve the run ID.

**Q. What numbers do you report after a fix?**

**A.** Compare p50/p95 latency, throughput, errors and resource use at matched workload and environment. For mobile, include startup, frame time and crash-free sessions. For AI, include grounded quality, cost and tool success.

**Q. When would you use a queue for an agent API?**

**A.** When execution must survive HTTP disconnects or exceeds the request budget. Return an authorized run ID, persist state and support replayable progress and cancellation.

**हिंदी में।** पहले किस layer में failure है, trace और logs से पता करें। Fix के बाद वही test दोबारा चलाएँ, edge cases verify करें और वास्तविक metric से result बताएँ।
