# Mobile full-stack project · Last-minute Q&A

[Complete React Native, FastAPI, PostgreSQL and AWS scenario](../project-scenarios/mobile-projects-notes/project-a-field-checklist/README.md)

1. **Why React Native?** Share normal screens and business logic across platforms, with measured native integration boundaries.
2. **Why FastAPI?** Typed REST contracts and Python service ecosystem suit the proposed backend.
3. **Why PostgreSQL?** Atomic ledger and record writes, uniqueness and conditional updates.
4. **Why UUID operations?** A stable identifier survives network failure and restart.
5. **When acknowledge a write?** After the database commits the record and response together.
6. **What if the server commits but the mobile response is lost?** Replay the same operation and return its persisted result.
7. **How detect mismatched payloads?** Compare a stored request fingerprint under the same scoped operation ID.
8. **How resolve concurrent edits?** Conditional base version, conflict response and explicit merge.
9. **Why avoid deleting queued operations on error?** Retain them for authorized resolution or retry.
10. **How isolate local users?** Derive a verified identity, scope local storage and reset visible state on session switches.
11. **How handle 401?** Single-flight refresh in a production client, then retry safe requests or sign in.
12. **Where store refresh tokens?** Protected platform storage using the chosen session policy.
13. **How verify ownership?** Server query includes authenticated owner or policy-scoped resource grant.
14. **Where enforce validation?** Client aids UX; server validates all accepted input.
15. **What do you return for stale version?** A typed 409 response and a workflow for refreshed data.
16. **How manage mobile background?** Persist queue and schedule limited work; resume reconciliation in foreground.
17. **How optimize long lists?** Server pagination and measured virtualized rendering.
18. **What is your AWS architecture?** HTTPS ingress, private service compute, private RDS, optional S3, logs and alarms.
19. **Why use an RDS pool?** Bound connections across worker processes and reduce connection setup overhead.
20. **What if an AZ or DB instance fails?** Use appropriate RDS HA, health checks, bounded reconnect and restore testing.
21. **How deploy safely?** Compatible migrations, staging, health checks, gradual rollout and verified recovery.
22. **Can OTA add native APIs?** Ship the necessary matching native runtime in a new binary.
23. **What do you measure?** Sync delay, retry/conflict frequency, API p95 and device interaction/crash metrics.
24. **How test a real device?** Exercise permissions, disconnect, restart, accessibility, release build and older client data.
25. **What work did you actually complete?** Describe the measured local queue exercise and any API/device/deployment tests you personally run.
