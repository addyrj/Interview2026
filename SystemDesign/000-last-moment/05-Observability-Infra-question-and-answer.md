# Observability Infra Q&A

## Start here for a five-year interview

**Q. Tail latency rises while average latency is stable. What do you check?**

**A.** Confirm the affected endpoints, regions and deployment versions. Inspect p95 and p99 alongside error rate, saturation and queue time. Use traces to locate the slow segment and compare a matched time window after mitigation.

**Q. How would you set an SLO for an AI feature?**

**A.** Define success from a user-visible outcome, including latency and a meaningful failure mode. Track availability separately from answer quality and use an evaluation sample for groundedness. Set a target from user needs and observed baseline, then define the response to a sustained breach.

## Important scenario Q&A

**Q. One region has elevated p99 and dashboards look normal globally. How do you respond?**

**A.** Break metrics down by region and version, examine traces and recent changes, and verify the mitigation in the affected cohort.

## [100. Observability — Logs](../05-Observability-Infra/100-Observability-Logs.md)

**Q1. What are the three pillars of observability, and where do logs fit?**

**A.** Logs (timestamped event records with context), metrics (numeric time series aggregated over time: rates, latencies, saturation) and traces (end-to-end request paths across services, as spans). Logs answer "what exactly happened in this case?" with detailed context. Metrics answer "is something wrong and how much?" cheaply. Traces answer "where in the call path is the time or error?". They're most useful when linked through shared trace and request IDs.

**Q2. Why structured logging?**

**A.** JSON key-value logs can be parsed, indexed, filtered and aggregated reliably (by service, userId, orderId or error type) without fragile regexes. They support consistent fields across services (service, env, version, traceId), enable dashboards and alerts on log fields, and make correlation across systems possible. Plain text is only good for humans reading a single process's output.

**Q3. How do you trace a single user request across many microservices using logs?**

**A.** Generate a correlation ID (or W3C trace context) at the edge (gateway or BFF) and propagate it in headers to every downstream HTTP or gRPC call, in message headers for queues and events, and into background jobs. Every service binds it to its logger context so all log lines carry it. Then search for that ID in the centralized log store to see the full timeline. Return it to clients in responses and error messages for support.

**Q4. What should never be logged, and how do you prevent it?**

**A.** Secrets and credentials (passwords, OTPs, API keys, tokens, session cookies), full payment card data and CVV, and sensitive personal data (Aadhaar, PAN, health data), unless masked and legally required. Prevent it with logger-level redaction rules, serializers that whitelist fields instead of dumping whole objects, code review and lint rules, automated scanning of logs for patterns, restricted access to log stores, and retention limits.

**Q5. Logs are getting too expensive. What do you do?**

**A.** Reduce volume: lower the default level to INFO or WARN, remove noisy and duplicate logs, stop logging health checks, sample high-volume success logs while keeping all errors, and convert repetitive logs into metrics (counters). Reduce cost per GB: tiered retention (short hot retention, cheap S3 archive), cheaper backends (Loki or ClickHouse vs full-text indexing of everything), and indexing only key fields. Set per-team budgets and show cost visibility.

## [101. Observability — Metrics](../05-Observability-Infra/101-Observability-Metrics.md)

**Q1. What's the difference between logs, metrics and traces?**

**A.** Metrics are numeric aggregates over time (counts, rates, gauges, histograms). They're cheap, fast to query, and ideal for dashboards, trends and alerts, but low in detail. Logs are detailed event records, good for investigating specific occurrences, but costly at volume and slow to aggregate. Traces follow one request across services as timed spans, showing where latency or errors occur. You alert on metrics, then use traces and logs to diagnose.

**Q2. Explain counter, gauge and histogram with examples.**

**A.** A counter only increases (reset on restart), for example total requests, errors or orders placed, and you query its rate. A gauge is a current value that goes up and down, like in-flight requests, memory, queue depth or open connections. A histogram records observations into buckets, like request latency or payload sizes. It lets you compute percentiles over time windows and aggregate across instances, which is why it's preferred over summaries for latency.

**Q3. What are the RED and USE methods?**

**A.** RED is for request-driven services: Rate (requests per second), Errors (failed requests), Duration (latency distribution). USE is for resources (CPU, memory, disks, network, connection pools, queues): Utilization (how busy), Saturation (how much work is waiting), Errors. Together with Google's four golden signals (latency, traffic, errors, saturation), they give a standard minimum set of metrics. Add business metrics like orders per minute.

**Q4. What is high cardinality and why is it dangerous?**

**A.** Cardinality is the number of unique label combinations for a metric, and each one is a separate time series. Labels with unbounded values (user IDs, order IDs, raw URLs, emails, timestamps) create millions of series, exhausting memory in Prometheus, slowing queries and exploding costs in SaaS tools. Use bounded labels (route templates, status classes, region, version) and put per-entity detail in logs or traces.

**Q5. How do you design good alerts?**

**A.** Alert on user-visible symptoms (high error rate, latency SLO violations, drops in key business metrics), using rates and percentiles over windows with a `for` duration to avoid flapping. Prefer SLO burn-rate alerts. Every page must be urgent, actionable and owned, with a runbook. Route non-urgent issues to tickets or chat. Regularly prune noisy alerts to avoid alert fatigue. Include dashboards and links in alert annotations.

## [102. Observability — Traces (Distributed Tracing)](../05-Observability-Infra/102-Observability-Traces.md)

**Q1. What is distributed tracing and why is it needed?**

**A.** Recording the full path of a request across services as a tree of timed spans sharing a trace ID. In microservices, a single user action fans out to many services, databases, caches and queues. Metrics show that something is slow and logs are fragmented, while tracing shows exactly which hop or dependency caused the latency or error, plus the call structure (sequential vs parallel, retries, N+1s).

**Q2. Explain traces, spans and context propagation.**

**A.** A trace is the whole request journey, identified by a trace ID. A span is one operation within it, with a span ID, parent span ID, name, timing, attributes, events and status. Context propagation passes the trace ID and current span ID to the next service, through the W3C `traceparent` header for HTTP and gRPC, or message headers for queues, so downstream spans attach to the right parent. Without propagation, you get disconnected fragments.

**Q3. What is OpenTelemetry?**

**A.** A vendor-neutral, CNCF standard set of APIs, SDKs, auto-instrumentation libraries, the OTLP protocol and the Collector for generating, processing and exporting traces, metrics and logs. You instrument once and send data to any backend (Jaeger, Tempo, X-Ray, Datadog, Honeycomb). The Collector handles batching, sampling, enrichment and PII scrubbing centrally.

**Q4. Head vs tail sampling?**

**A.** Head sampling decides whether to record a trace when the request starts (e.g. 5% randomly). It's cheap and simple, but might drop the rare error or slow traces you care about. Tail sampling buffers spans and decides after the trace completes, based on outcome: keep all errors and slow traces, plus a small percentage of normal ones. It's more useful, but needs a collector with memory and complete traces routed to the same instance.

**Q5. How would you use tracing to fix a slow checkout?**

**A.** Start from the latency alert or dashboard, open exemplar or slow traces for the checkout route, and inspect the waterfall. Look for the longest spans (an external payment API, a slow SQL query), sequential calls that could run in parallel, repeated small DB spans (N+1), retries, and time spent waiting in queues. Then fix it: add an index, batch the queries, parallelize, add timeouts or fallbacks, cache, or move non-critical calls async. Verify with p95/p99 metrics and new traces after deploying.

## [103. SLI / SLO / SLA](../05-Observability-Infra/103-SLI-SLO-SLA.md)

**Q1. What is the difference between SLI, SLO and SLA?**

**A.** An SLI is a quantitative measure of service level from the user's perspective, typically good events over valid events (successful requests, requests under X ms). An SLO is the target value for an SLI over a window (99.9% over 30 days), an internal goal guiding engineering decisions. An SLA is a contract with customers that specifies the promised level and the consequences (credits, refunds) if missed. It's usually set looser than the SLO to leave a safety margin.

**Q2. Why not set a 100% SLO?**

**A.** 100% is impossible in practice (networks, dependencies, deploys and hardware all fail) and the cost rises exponentially with each nine. It also blocks change, because any risk becomes unacceptable. Users can't tell the difference above a certain level, since their own networks and devices fail more often. A realistic SLO gives an error budget for innovation and planned risk.

**Q3. What makes a good SLI?**

**A.** It reflects real user experience (measured as close to the user as possible: load balancer, client RUM, synthetic probes), it's expressed as a ratio of good to valid events, it excludes events that aren't the service's fault (such as 4xx client errors), it's tied to important user journeys (checkout, login, search), and it's simple enough that everyone understands it. Avoid internal metrics like CPU as SLIs.

**Q4. How do you choose SLO targets?**

**A.** Start with user and business needs per journey (payments stricter than recommendations), then look at historical performance (weeks of data) and set achievable targets, slightly above today's to drive improvement. Account for dependencies, since you can't exceed what hard dependencies provide. Agree on the targets with product and engineering, document them with owners and an error budget policy, and review them quarterly.

**Q5. How should alerting relate to SLOs?**

**A.** Alert on SLO burn rate, the speed at which the error budget is being consumed, using multiple windows: a fast burn (e.g. 14× the normal rate over 1 h and 5 min windows) pages immediately, and a slow burn (e.g. 1× to 3× over days) creates tickets. This focuses on-call on user-impacting problems, reduces noisy threshold alerts, and catches both sudden outages and slow degradations.

## [104. Error Budgets](../05-Observability-Infra/104-Error-Budgets.md)

**Q1. What is an error budget?**

**A.** The allowed amount of unreliability implied by an SLO: 100% minus the SLO target over the SLO window. For a 99.9% monthly availability SLO, that's about 43 minutes of downtime or 0.1% of requests failing. It's spent by incidents, risky changes and planned maintenance, and an error budget policy dictates actions (like freezing features) when it's exhausted.

**Q2. How do error budgets balance velocity and reliability?**

**A.** They make the trade-off objective and pre-agreed. When budget remains, users are getting the promised reliability, so teams can ship quickly and take risks. When it's exhausted, users are hurting, so effort shifts to reliability until the budget recovers. Product and engineering agree on the policy in advance, which removes political debates, and the same mechanism discourages over-engineering reliability beyond what users need.

**Q3. What is a burn rate and how do you alert on it?**

**A.** Burn rate is how fast the error budget is being consumed relative to a steady rate that would exactly use it up over the window: observed error ratio divided by (1 − SLO). A burn rate of 1 uses the whole budget in 30 days, and 14.4 uses 2% of it per hour. Use multi-window, multi-burn-rate alerts: page on high burn over 1 h confirmed by 5 min (and 6 h / 30 min), and ticket on slow burns over days. This catches both sudden outages and slow degradations with few false alarms.

**Q4. What should an error budget policy contain?**

**A.** SLO definitions and owners; thresholds and corresponding actions (normal, caution, freeze); what changes are still allowed during a freeze (security and critical fixes, reliability work); requirements for postmortems (e.g. any incident consuming more than 20% of the budget); how the freeze ends (budget recovery or a period meeting the SLO); and an escalation path for disagreements. It must be agreed and signed off by product and engineering leadership.

**Q5. Your team never uses its error budget. Is that good?**

**A.** Not necessarily. It may mean the SLO is too loose, or the team is too risk-averse and slower than necessary. Either tighten the SLO if users would benefit, or use the budget: deploy more frequently, run experiments and chaos tests, and do overdue migrations. Error budgets are meant to be spent wisely, not hoarded. It also helps to check that the SLI measures the right thing (it could be missing real user pain).

## [105. Disaster Recovery (RPO / RTO)](../05-Observability-Infra/105-Disaster-Recovery-RPO-RTO.md)

**Q1. What are RPO and RTO?**

**A.** RPO (Recovery Point Objective) is the maximum acceptable amount of data loss, measured as time between the last recoverable point and the disaster (RPO 5 minutes means losing at most 5 minutes of writes). It's driven by backup frequency and replication. RTO (Recovery Time Objective) is the maximum acceptable time to restore service after a disaster. It's driven by standby infrastructure, automation and runbooks. Both are business decisions, traded against cost.

**Q2. Describe the main DR strategies and their trade-offs.**

**A.** Backup and restore: periodic backups copied offsite, with infrastructure rebuilt and data restored on disaster. Cheapest, but RPO of hours and RTO of hours to days. Pilot light: data continuously replicated to the DR region with minimal or off compute that's scaled up on disaster, giving low RPO and moderate RTO. Warm standby: a smaller fully functional environment running in DR, scaled up and switched over in minutes. Multi-site active-active: full capacity in multiple regions serving traffic, with near-zero RPO and RTO but highest cost and complexity (data consistency across regions).

**Q3. Why aren't database replicas enough for disaster recovery?**

**A.** Replicas copy every change immediately, including mistakes, so a `DELETE`, a corrupting bug or ransomware encryption propagates to all replicas within seconds. They protect against hardware or zone failure, not logical corruption or malicious deletion. You need point-in-time backups (snapshots plus WAL or binlog archives), versioned and immutable storage, offsite copies in a separate account, and tested restores.

**Q4. How do you make backups ransomware- and insider-proof?**

**A.** Keep backups immutable (S3 Object Lock in compliance mode, AWS Backup vault lock) with retention that can't be shortened, even by admins. Store them in a separate account or organization with restricted, MFA-protected access and different credentials. Copy them cross-region, encrypt them with separately controlled keys, monitor and alert on backup deletion attempts, and regularly test restores into an isolated environment.

**Q5. How would you design DR for a payments platform in India?**

**A.** Classify it as Tier 0: RPO near zero, RTO of minutes. Run the primary in one Indian region with multi-AZ HA, and a warm standby or active-passive in a second Indian region (data localization rules require keeping data in India), with synchronous or near-synchronous replication for the ledger (or a distributed SQL database across regions). Use DNS or global-accelerator failover, IaC-defined environments, replicated secrets and images, immutable PITR backups in a separate account, reconciliation jobs after failover, and RBI-mandated periodic DR drills with documented RTO and RPO results.

## [106. Multi-Region Architecture](../05-Observability-Infra/106-Multi-Region-Architecture.md)

**Q1. Why go multi-region, and when is it not worth it?**

**A.** For resilience against full-region outages, lower latency for geographically distributed users, data residency compliance, and capacity beyond one region. It's not worth it when users are concentrated near one region, the availability target is achievable with multi-AZ plus backups, or the team lacks the operational maturity. It roughly doubles infrastructure, adds cross-region data transfer costs, and introduces consistency complexity. Many companies use one region with multi-AZ plus pilot-light DR.

**Q2. Active-passive vs active-active multi-region?**

**A.** Active-passive: one region serves all traffic while another holds replicated data and minimal or warm infrastructure. On failure you promote and switch, so RTO is minutes and RPO equals the replication lag, with a single-writer data model. Active-active: multiple regions serve traffic simultaneously, giving lower latency and near-instant failover with capacity in use, but writes need a strategy (a single primary with write forwarding, geo-partitioned home regions, or multi-writer with conflict resolution or distributed SQL).

**Q3. How do you handle data in an active-active setup?**

**A.** Choose per data type. Read-mostly data is replicated to all regions. User-owned data is partitioned by a home region (writes are local, with no conflicts, which helps compliance). Data needing global strong consistency uses a distributed SQL database (Spanner, CockroachDB), accepting cross-region write latency. Data tolerant of eventual consistency (sessions, carts, preferences) uses multi-writer replication with LWW or CRDTs. Search and caches are rebuilt per region from events.

**Q4. What hidden single-region dependencies break multi-region designs?**

**A.** Centralized auth or identity providers, a single global config or feature-flag service, CI/CD and container registries in one region, secrets stored in one region, DNS managed by a single provider or account, monitoring that lives only in the failed region, third-party APIs with single endpoints, cron or leader jobs pinned to one region, and global databases whose primary sits in the failed region. Audit dependencies and run regional evacuation drills to find them.

**Q5. How would you route users to the right region?**

**A.** Latency-based or geolocation DNS routing with health checks (Route 53, Cloud DNS), or anycast-based global load balancers (AWS Global Accelerator, Cloudflare, GCP global LB) that direct users to the nearest healthy region. For home-region data designs, an edge layer or gateway maps the user or tenant to their home region and forwards the request there. Clients use a single hostname, and failover happens by health checks removing the unhealthy region.

## [107. Kubernetes Basics](../05-Observability-Infra/107-Kubernetes-Basics.md)

**Q1. What is Kubernetes and what problems does it solve?**

**A.** A container orchestration platform with a declarative API. You specify the desired state, and controllers continuously reconcile actual state to match it. It handles scheduling containers onto nodes, self-healing (restarting and rescheduling failed pods), rolling updates and rollbacks, service discovery and load balancing, config and secret injection, storage attachment, and horizontal autoscaling, portably across clouds.

**Q2. Explain Pod, Deployment and Service.**

**A.** A Pod is the smallest deployable unit: one or more containers sharing a network namespace (IP) and volumes, and it's ephemeral. A Deployment manages a ReplicaSet to keep N identical pods running and performs rolling updates and rollbacks for stateless apps. A Service gives a stable virtual IP and DNS name that load-balances to the current set of healthy pods matching its label selector, decoupling clients from changing pod IPs.

**Q3. What's the difference between resource requests and limits?**

**A.** Requests are the guaranteed CPU and memory the scheduler reserves when placing a pod on a node, and they affect scheduling and HPA percentages. Limits are hard caps: exceeding the memory limit gets the container OOM-killed, and exceeding the CPU limit gets it throttled. Set realistic requests from observed usage, always set memory limits, and be cautious with tight CPU limits, which can cause latency spikes from throttling.

**Q4. How does Kubernetes achieve zero-downtime deployments?**

**A.** A Deployment's rolling update creates new pods (maxSurge) before removing old ones (maxUnavailable 0). New pods receive traffic only after the readiness probe passes. Old pods are removed from Service endpoints, get SIGTERM, and have a grace period (plus a preStop hook) to finish in-flight requests. PodDisruptionBudgets protect availability during node maintenance. If the new version is bad, `kubectl rollout undo` or automated canaries (Argo Rollouts) revert it.

**Q5. When would you NOT use Kubernetes?**

**A.** For small teams or a few services where operational overhead outweighs the benefits: cluster upgrades, networking, security, observability and YAML sprawl. Simpler managed options (AWS ECS/Fargate, App Runner, Google Cloud Run, Render, Fly.io, Heroku-like platforms, or Docker Compose on a VPS for tiny apps) provide deploys, scaling and health checks with much less complexity. Adopt Kubernetes when scale, team count, portability or customization needs justify a platform team.

## [108. Chaos Engineering](../05-Observability-Infra/108-Chaos-Engineering.md)

**Q1. What is chaos engineering?**

**A.** Experimenting on a system by deliberately injecting realistic failures (instance or pod termination, latency, errors, network partitions, resource exhaustion, AZ or region loss) under controlled conditions, to build confidence that it withstands turbulent production conditions. It follows a scientific approach: define the steady state, hypothesize, run experiments with a limited blast radius and abort conditions, observe, learn, and fix weaknesses.

**Q2. How do you run chaos experiments safely in production?**

**A.** Have solid observability and basic resilience first. Define steady-state metrics and automatic abort conditions tied to SLOs. Start in staging, then production with a minimal blast radius (one instance, a small percentage of traffic, internal users). Run during business hours with engineers watching and stakeholders informed. Have a rollback or kill switch ready, and expand scope gradually. Document results and track fixes.

**Q3. What's the difference between chaos engineering and regular testing?**

**A.** Traditional tests verify known expected behaviour of components, usually in controlled environments. Chaos engineering explores emergent behaviour of the whole system under real-world failure conditions (often in production, with real traffic, configurations and dependencies), revealing unknowns like missing timeouts, retry storms, broken failover, bad alerts and human process gaps. It complements unit, integration and load tests.

**Q4. What is a game day?**

**A.** A planned exercise where the team simulates a significant failure scenario (database failover, region evacuation, dependency outage), often in production or a production-like environment, and practices detection, response, communication and recovery using real runbooks and tools. It tests both systems and people. It ends with a retrospective and action items: improved alerts, runbooks, automation and architecture fixes.

**Q5. Give examples of weaknesses chaos experiments typically reveal.**

**A.** Missing or too-long timeouts that cause resource exhaustion when a dependency is slow; retry storms; cache failures overloading the database; health checks that cause restart storms; failover slower than the RTO because of DNS caching or stale connection pools; alerts that don't fire or fire too late; hidden single points of failure (one NAT gateway, a config service, a leader cron); and runbooks with outdated steps.

## [109. Infrastructure as Code (Terraform)](../05-Observability-Infra/109-Infrastructure-as-Code-Terraform.md)

**Q1. What is Infrastructure as Code and why use it?**

**A.** Managing infrastructure through machine-readable, version-controlled definition files instead of manual console changes. Benefits: reproducible, consistent environments (staging matches prod); code review and audit history for every change; automation in CI/CD; fast recovery and new-region builds; less drift and fewer human errors; and documentation of the system as code. It also enables policy-as-code security checks.

**Q2. What is Terraform state and why is it important?**

**A.** A file mapping Terraform resources in code to real infrastructure IDs and their attributes. Terraform uses it to compute diffs (plan) and to know what it manages. It must be stored remotely (S3, GCS, Terraform Cloud) with locking (DynamoDB) to prevent concurrent corruption, encrypted and access-restricted (it can contain sensitive values), backed up, and split per environment or component to limit blast radius. Never edit it by hand except through `terraform state` commands.

**Q3. Declarative vs imperative IaC?**

**A.** Declarative tools (Terraform, CloudFormation, Kubernetes manifests) describe the desired end state, and the tool figures out the operations, handles ordering via the dependency graph, and is idempotent. Imperative approaches (shell scripts with the cloud CLI, some SDK code) specify step-by-step commands, so you must handle ordering, retries, idempotency and drift yourself. Pulumi and CDK use general-purpose languages but still produce a declarative desired state.

**Q4. How do you safely manage Terraform changes in a team?**

**A.** A Git PR workflow where CI runs fmt, validate, lint, security scans and `terraform plan`, posting the plan for review. Apply only from CI after approval, using a least-privilege role (OIDC, no long-lived keys). Use remote state with locking and separate states per environment, pin provider and module versions, use reusable modules, and protect critical resources (`prevent_destroy`, deletion protection). Run drift detection and restrict manual console write access in production.

**Q5. What is configuration drift and how do you handle it?**

**A.** Drift is when real infrastructure diverges from the code and state, usually because of manual changes or other tools. Detect it with scheduled `terraform plan` (detailed exit codes) or drift-detection features. Resolve it by either re-applying the code to restore the declared state, or updating the code to adopt an intentional change (with `import` if needed). Prevent it by limiting console permissions and making IaC the only change path.

## [110. Capacity Planning](../05-Observability-Infra/110-Capacity-Planning.md)

**Q1. How do you do capacity planning for a system?**

**A.** Forecast demand (growth trends, seasonality, planned events) and translate business volumes into technical load (requests, queries, messages, storage). Measure per-unit capacity of each component via load tests and production metrics. Identify bottlenecks across the full request path, including third-party and cloud limits. Compute required capacity with target utilization (around 60–70% at peak) and redundancy (survive losing an AZ). Account for lead times, pre-scale for known spikes, validate with load tests at target scale, and track actual vs forecast continuously.

**Q2. Why isn't autoscaling enough?**

**A.** Autoscaling reacts after load rises and takes minutes (instance boot, image pull, warm-up), while some spikes happen in seconds (a push notification blast, IPL toss). It also mostly applies to stateless tiers. Databases, caches, connection limits, cloud quotas, third-party API limits and Kafka partitions don't autoscale instantly or at all. Planning, pre-scaling, quota increases and architectural headroom are still required.

**Q3. What headroom would you keep and why?**

**A.** Typically plan peak utilization around 60–70% of tested capacity, because latency rises sharply near saturation (queueing) and there needs to be room for traffic variance, failover and retries. Also plan for redundancy: with 3 AZs, the remaining 2 must handle the full load if one fails, so each AZ should normally run at or below about 66% of its capacity. Critical event days may warrant even more headroom.

**Q4. How do you estimate the number of servers needed for a given RPS?**

**A.** Measure (via load test) how many requests per second one instance handles within the latency SLO, then divide peak RPS by (per-instance RPS × target utilization) and add redundancy. For example, 7,000 RPS ÷ (400 × 0.7) ≈ 25, then about 38 to tolerate an AZ loss. Cross-check downstream limits: the DB connections those instances open, DB QPS, cache ops, and external API TPS. Use Little's Law (concurrency = throughput × latency) to size pools and workers.

**Q5. You expect 10× traffic for a one-day sale next month. What's your plan?**

**A.** Forecast per-endpoint traffic and the order rate. Load test the full purchase journey at 10–12× in a production-like environment to find bottlenecks. Fix those (indexes, caching hot items, PgBouncer, read replicas, queueing non-critical work). Raise cloud quotas and vendor limits (payment, SMS, push), and add fallback providers. Pre-scale app tiers and warm caches before the start, and set up a waiting room or rate limits and feature kill switches (graceful degradation). Freeze risky deploys, staff a war room with dashboards and runbooks, and run a game day rehearsal. After the event, compare actual vs forecast to improve the model.

## [110a. Deployment Strategies](../05-Observability-Infra/110a-Deployment-Strategies.md)

**Q1. What deployment strategy would you choose for a payment service update?**

**A.** Blue-Green — instant rollback is critical for payments. I'd deploy to Green, run smoke tests, then switch ALB. If any issue, switch back to Blue in under a minute. I'd also run both versions for 30 minutes before killing Blue.

**Q2. What is the difference between Canary and Blue-Green?**

**A.** Blue-Green switches 100% of traffic at once (with instant rollback). Canary gradually routes a small percentage to the new version. Canary is better for feature validation with real users; Blue-Green is better for fast, safe full releases with instant rollback capability.

**Q3. When would you use Feature Flags over Canary?**

**A.** Feature flags are better when you want to control rollout by user segment (beta users, specific region, paying customers) or when you need to test a feature without routing by percentage. Canary is better for infrastructure/backend changes where you test the code itself, not just a feature.

**Q4. What is the Strangler Fig pattern?**

**A.** A migration strategy to decompose a monolith incrementally. New features go directly to new services; old features migrate one by one. A proxy routes traffic to the correct system. The monolith "shrinks" over time until it can be deleted — no big-bang rewrite needed.

**Q5. How do you handle database schema changes in Blue-Green deployments?**

**A.** The DB is typically shared between Blue and Green. Schema changes must be backward-compatible — add columns with defaults, never drop columns until both versions are gone. Use expand-and-contract pattern: first expand (add new column), deploy both versions, then contract (remove old column after old version is gone).
