# Distributed Systems Q&A

## Important scenario Q&A

**Q. A queue consumer processes a message again after restarting. What guarantees the business effect happens once?**

**A.** Use durable idempotency at the effect boundary and acknowledge after persistence. Test a crash after the write and before the acknowledgment.

## [65. CAP Theorem](../04-Distributed-Systems/65-CAP-Theorem.md)

**Q1. Explain the CAP theorem.**

**A.** In a distributed system with replicated data, when a network partition occurs you can't provide both consistency (every read sees the latest write, i.e. linearizability) and availability (every non-failed node returns a non-error response). Partitions are unavoidable in real networks, so during a partition you choose CP (reject or block some requests to stay consistent) or AP (keep responding, possibly with stale or conflicting data, and reconcile later). Without partitions, both are possible.

**Q2. Is MongoDB/Cassandra CP or AP?**

**A.** It depends on configuration, and many systems are tunable. Cassandra is designed AP (leaderless, any replica accepts writes), but with QUORUM reads and writes (R + W > N) it provides stronger consistency at the cost of availability when replicas are down. MongoDB, with a single primary and majority write and read concerns, behaves CP (a minority partition can't elect a primary or accept writes). With `w:1` and secondary reads it's more AP. Always answer with the specific settings.

**Q3. Why isn't "CA" a real option?**

**A.** CA would mean consistent and available with no tolerance for partitions. In a distributed system, partitions (dropped or delayed messages) happen regardless of design, so a system must define its behaviour when they occur. Giving up P just means you haven't decided, and the system will violate C or A unpredictably. Only a single-node system is trivially CA.

**Q4. What is PACELC and why is it useful?**

**A.** It extends CAP: if there's a Partition, choose Availability or Consistency. Else, in normal operation, choose Latency or Consistency. It captures that strong consistency costs latency even without failures (waiting for quorum or cross-region consensus). DynamoDB and Cassandra are PA/EL (fast, eventually consistent by default), while Spanner and CockroachDB are PC/EC. It's a better lens for real system choices.

**Q5. Design choice: for an e-commerce system, which parts would be CP and which AP?**

**A.** CP: payments, wallet balances, order placement and inventory decrement for limited stock, coupon redemption limits, and seat or slot booking, where it's better to fail or retry than to double-sell. AP: product catalog browsing, search results, recommendations, reviews and ratings, cart (merge conflicts), view and like counts, delivery tracking display, and notifications, where stale-by-seconds is fine and availability drives revenue. Use different stores or settings per path.

## [66. Strong Consistency](../04-Distributed-Systems/66-Strong-Consistency.md)

**Q1. What is strong consistency (linearizability)?**

**A.** A guarantee that operations appear to take effect atomically at some point between their start and completion, in real-time order. After a write is acknowledged, every subsequent read from any client or replica returns that value or a newer one, and once a client observes a new value, nobody can observe an older one later. The system behaves like a single, up-to-date copy.

**Q2. How do distributed databases achieve strong consistency?**

**A.** By routing reads and writes through a single leader with synchronous replication, by quorum reads and writes where R + W > N so reads overlap the latest write, or by consensus protocols (Raft/Paxos) where a majority agrees on a replicated log of operations, with leader election and safe reads (leader leases or ReadIndex). Spanner adds tightly bounded global clocks (TrueTime) for externally consistent multi-region transactions.

**Q3. What does strong consistency cost?**

**A.** Latency, because writes and sometimes reads wait for replicas or a majority, which is very expensive across regions. Availability, because during partitions the minority side can't serve consistent requests (CP). Throughput, because a single leader per shard becomes a bottleneck. And operational complexity. That's why systems use it selectively, for money, inventory, locks and metadata.

**Q4. What's the difference between strong consistency and read-your-writes?**

**A.** Read-your-writes is weaker: it only guarantees that a client sees its own writes, for example by routing that user to the primary after a write. Other clients may still see stale data. Strong consistency guarantees all clients see the latest acknowledged write. Many products only need read-your-writes for good UX, which is much cheaper to provide.

**Q5. When would you require strong consistency in a system design interview?**

**A.** For operations where stale reads cause incorrect irreversible outcomes: financial balances and ledgers, payment state, inventory reservations for scarce stock, seat or slot booking, unique username or handle claims, leader election, distributed locks, configuration and service metadata, and permission revocations. I'd keep these on a single-leader ACID database or a consensus-based store, and let the rest (feeds, counts, catalog) be eventually consistent.

## [67. Eventual Consistency](../04-Distributed-Systems/67-Eventual-Consistency.md)

**Q1. What is eventual consistency?**

**A.** A consistency model where replicas may temporarily disagree after updates, but if writes stop, all replicas converge to the same value. Reads can return stale data during the inconsistency window. It enables local reads and writes, asynchronous replication, high availability during partitions and low latency at global scale.

**Q2. How are conflicts resolved in eventually consistent systems?**

**A.** Last-write-wins by timestamp (simple, but can silently drop writes and is sensitive to clock skew); detecting concurrency with version vectors and keeping siblings for application or user merge (Amazon's cart union); CRDTs that merge deterministically (G-Counters, PN-Counters, OR-Sets, sequence CRDTs for text); domain-specific merge rules; or avoiding conflicts with single-writer-per-key (a home region or owner).

**Q3. How do you give users a consistent experience on an eventually consistent backend?**

**A.** Provide session guarantees. Read-your-writes: route the user's reads to the primary or home region after a write, or update the client cache from the write response or optimistically. Monotonic reads: stick a session to one replica or track versions. Show pending or optimistic states, use approximate counts, and keep critical decisions (payment, final stock) on strongly consistent paths.

**Q4. Give examples where eventual consistency is acceptable and where it's not.**

**A.** Acceptable: social feeds, like and view counts, follower lists, product catalogs and reviews, search indexes, recommendations, analytics dashboards, notifications, DNS, CDN caches, shopping carts (with merge). Not acceptable: account balances at debit time, payment authorization state, inventory for limited stock, booking unique seats or slots, unique username claims, permission revocation and security-sensitive settings, and leader election.

**Q5. What mechanisms help replicas converge in systems like Cassandra?**

**A.** Hinted handoff (a coordinator stores writes for a down replica and replays them later), read repair (detect and fix divergent replicas during reads), anti-entropy repair using Merkle trees to compare and sync data ranges in the background, gossip for membership and state dissemination, and tombstones with grace periods to propagate deletes correctly.

## [68. Distributed Transactions](../04-Distributed-Systems/68-Distributed-Transactions.md)

**Q1. What is a distributed transaction and why is it hard?**

**A.** An operation that must change state across multiple independent resources (databases, services, brokers, external APIs) atomically or consistently. It's hard because there's no shared transaction manager, components fail independently, networks make outcomes uncertain (timeouts), holding locks across systems kills availability, and external systems can't be rolled back. Solutions trade strict atomicity for coordination patterns: 2PC, sagas, outbox, TCC, idempotency and reconciliation.

**Q2. What is the dual-write problem and how does the outbox pattern solve it?**

**A.** Writing to a database and then publishing to a message broker (or calling another service) as two separate operations. A crash between them leaves the systems inconsistent: a lost event or a ghost event. The outbox pattern writes the business change and an "event" row in the same local DB transaction, so they're atomic. A separate relay (polling or CDC like Debezium) reliably publishes outbox rows to the broker. Delivery is at-least-once, so consumers must be idempotent.

**Q3. 2PC vs Saga — when to use each?**

**A.** 2PC gives atomic commit across participants that support prepare/commit (XA databases, some brokers). Use it within a tightly controlled environment, with short transactions and few participants. It blocks if the coordinator fails and hurts availability and latency. A saga breaks the operation into local transactions with compensating actions, giving eventual consistency, high availability, and support for long-running flows and external APIs. It's the standard for microservices, but requires designing compensations and handling intermediate states.

**Q4. What do you do when a call to an external payment API times out?**

**A.** Treat the outcome as unknown, never as failure or success. Mark the order as payment pending or unknown. Retry the same request with the same idempotency key, or query the provider's status endpoint, or wait for its webhook. Use a delayed verification job. Only after confirmation, proceed or compensate. Reconcile daily with the provider's settlement reports.

**Q5. How do you design an order + payment + inventory flow across microservices?**

**A.** The order service creates the order (PENDING) plus an outbox event in one transaction. Inventory reserves stock with a TTL (TCC Try). Payment authorizes (holds) the amount with an idempotency key. On success: confirm the reservation, capture the payment, mark the order CONFIRMED. On any failure or timeout: compensate (release stock, void or refund the payment, cancel the order). Orchestrate with a workflow engine or choreograph via events, with idempotent consumers, a DLQ, monitoring of stuck states and reconciliation jobs.

## [69. Two Phase Commit (2PC)](../04-Distributed-Systems/69-Two-Phase-Commit.md)

**Q1. Explain the two-phase commit protocol.**

**A.** A coordinator manages a transaction across participants. In phase 1 (prepare), it asks each participant to prepare. Each executes the transaction, durably logs it, holds locks, and votes yes (a promise it can commit) or no. In phase 2, if all voted yes, the coordinator durably logs COMMIT and instructs all to commit. Otherwise it logs ABORT and instructs rollback. Participants then commit or roll back and release locks, so everyone reaches the same outcome.

**Q2. Why is 2PC called a blocking protocol?**

**A.** After voting yes, a participant can no longer decide unilaterally. If the coordinator fails before telling it the outcome, the participant must wait, keeping its locks, until the coordinator recovers, because committing or aborting on its own might contradict what others did. This blocks other transactions and reduces availability. Replicating the coordinator with consensus (as in Spanner and CockroachDB) mitigates it.

**Q3. What are the drawbacks of 2PC in microservices?**

**A.** Synchronous coupling across all services (availability multiplies down), locks held across network round trips (poor throughput), a coordinator SPOF, and higher latency. Most services and external APIs (HTTP services, payment gateways, many NoSQL stores) don't support prepare/commit semantics. Long-running business processes (minutes or hours) can't hold locks. Hence sagas with compensations are preferred.

**Q4. Where is 2PC still a good choice?**

**A.** Inside distributed SQL databases for cross-shard transactions (with consensus-replicated participants and coordinator), in tightly controlled enterprise environments with XA-capable resources and short transactions, and in streaming systems' internal transaction protocols (Kafka exactly-once). Essentially, where all participants are under one system's control and failures are handled by replication.

**Q5. What's 3PC and why isn't it widely used?**

**A.** Three-phase commit adds a "pre-commit" phase between voting and commit, so participants can reach a decision even if the coordinator fails, reducing blocking under the assumption of bounded delays and no partitions. In real networks with partitions and unbounded delays, 3PC can lead to inconsistency, and it adds another round trip. Practical systems prefer 2PC over a consensus-replicated coordinator (Paxos/Raft commit) instead.

## [70. Saga Pattern](../04-Distributed-Systems/70-Saga-Pattern.md)

**Q1. What is the Saga pattern?**

**A.** A way to maintain data consistency across services without distributed transactions. A business transaction becomes a sequence of local transactions, each in one service, publishing events or replies that trigger the next step. If a step fails, previously completed steps are undone by compensating transactions (business-level reversals like refunds or cancellations). The result is eventual consistency, with high availability and support for long-running processes.

**Q2. Choreography vs orchestration — when to use which?**

**A.** Choreography: services publish and subscribe to events with no central controller. It's loosely coupled and simple for a few steps, but the overall flow is implicit, harder to understand, debug and change, and risks cyclic dependencies. Orchestration: a central orchestrator (a state machine or a workflow engine like Temporal or Step Functions) commands each step and handles failures and compensations, giving explicit visibility, timeouts and easier evolution, at the cost of an extra component. I use orchestration for complex, business-critical flows like orders and payments.

**Q3. How do you guarantee a saga doesn't get stuck or lose steps?**

**A.** Persist saga state durably (a workflow engine or a saga table). Publish step events via the transactional outbox. Make all steps and compensations idempotent and retry them with backoff. Set per-step timeouts with a watchdog that retries or triggers compensation. Alert on sagas stuck beyond SLAs, use DLQs for poison messages, and run reconciliation jobs. Workflow engines like Temporal provide most of this out of the box.

**Q4. What isolation problems do sagas have and how do you handle them?**

**A.** Sagas lack isolation: intermediate states are visible and other transactions can interleave, giving dirty reads (seeing a payment that later gets refunded), lost updates, or decisions made on soon-to-be-compensated data. Countermeasures: semantic locks (status fields like PENDING that block conflicting actions), commutative updates, versioning or rereading before updating, ordering steps so risky ones come first, and UI that shows pending states until completion.

**Q5. Design compensations for: create order → charge card → reserve inventory → send confirmation email.**

**A.** Reorder so the email is last (it can't be undone) and inventory reservation happens before charging if stock is the likely failure. Compensations: cancel order (mark CANCELLED); refund or void payment (an idempotent refund using the payment ID); release the inventory reservation (or let it expire via TTL). The email has no compensation, so send it only after the pivot step succeeds, or send a "cancelled" email if a later failure happens. Each compensation retries until success, with alerts if it fails.

## [71. CQRS Pattern](../04-Distributed-Systems/71-CQRS-Pattern.md)

**Q1. What is CQRS?**

**A.** A pattern that separates the responsibility of changing state (commands) from reading state (queries) into different models, and often different datastores. The write model enforces business rules and consistency (normalized, transactional). Read models are denormalized projections optimized for specific queries and scaled independently, kept up to date asynchronously from write-side events.

**Q2. What are the benefits and costs of CQRS?**

**A.** Benefits: independent scaling and optimization of reads and writes, query-specific read models (search, dashboards, feeds) without burdening the transactional DB, simpler write logic focused on invariants, and multiple views of the same data for different clients. Costs: more components and code, eventual consistency between write and read sides, projection maintenance and rebuilds, event schema evolution, and harder debugging. Overkill for simple CRUD.

**Q3. How do you keep read models in sync with the write model?**

**A.** Publish domain events from the write side reliably (transactional outbox or CDC from the DB log) to a broker. Projector services consume them idempotently, in order per aggregate (partition by entity ID), and update their read stores. Track the last processed offset or version. Support full rebuilds by replaying events or re-scanning the write DB. Monitor projection lag.

**Q4. How do you deal with the user reading stale data right after a command?**

**A.** Return the resulting state in the command response and update the client cache optimistically. Provide read-your-writes, routing that user's reads to the write model or primary briefly. Or include a version or sequence number in the response and have the query side wait until the projection has caught up to it (or fall back to the write model). Show "updating" for aggregate views.

**Q5. Is CQRS the same as event sourcing?**

**A.** No. They're often used together but are independent. CQRS separates read and write models. Event sourcing stores state changes as an immutable sequence of events, which becomes the write-side source of truth, with current state derived by replay. You can do CQRS with a normal relational write model (state stored, events published via outbox), and event sourcing almost always uses CQRS, because querying an event log directly is impractical.

## [72. Event Sourcing](../04-Distributed-Systems/72-Event-Sourcing.md)

**Q1. What is event sourcing?**

**A.** Persisting an entity's state as an ordered, append-only sequence of domain events, instead of only its current state. Current state is derived by replaying (folding) the events, optimized with snapshots. Events are immutable facts, and corrections are new compensating events. The event log is the write-side source of truth, typically combined with CQRS projections for queries.

**Q2. What are the benefits of event sourcing?**

**A.** A complete, tamper-evident audit trail. Temporal queries: state at any point in time. The ability to rebuild or fix read models by replaying, and to create new projections from historical data. Natural fit with event-driven integration. Optimistic concurrency per stream. Better debugging, since you can see exactly what happened. It's valuable for finance, compliance-heavy and workflow-rich domains.

**Q3. What are the main challenges?**

**A.** Event schema evolution (events live forever, so you need versioning and upcasters). Eventually consistent projections. You can't query the current state directly, so projections are required. Performance of long streams needs snapshots. Deleting personal data conflicts with immutability (crypto-shredding or keeping PII outside events). Steeper learning curve and more infrastructure. Easy to misapply to simple CRUD.

**Q4. How do you handle concurrency in event sourcing?**

**A.** Optimistic concurrency per stream: the command loads the aggregate at version N and appends new events with an expected version of N+1. The event store enforces uniqueness (for example a primary key on stream_id and version). If another writer appended first, the append fails, and the command reloads the latest state, revalidates business rules and retries, or returns a conflict.

**Q5. How is event sourcing different from just publishing events to Kafka?**

**A.** Event-driven publishing means services emit events about changes, but their source of truth may still be normal tables, and events are notifications. In event sourcing the events are the source of truth for the write model: state is reconstructed from them, they're retained forever, and appends are concurrency-controlled per aggregate. Kafka is great for distributing events, but on its own it usually lacks per-entity optimistic concurrency and indefinite, queryable per-stream storage, so event-sourced systems often store events in a DB or event store and stream them via Kafka.

## [73. Circuit Breaker Pattern](../04-Distributed-Systems/73-Circuit-Breaker.md)

**Q1. What is a circuit breaker and why is it needed?**

**A.** A wrapper around remote calls that tracks failures and, when they exceed a threshold, opens to reject calls immediately (or return a fallback) for a cool-down period, then half-opens to test recovery with limited calls before closing again. It prevents cascading failures (callers exhausting threads or connections while waiting on a failing dependency), gives the dependency time to recover instead of hammering it, and enables graceful degradation.

**Q2. Explain the three states.**

**A.** Closed: normal, calls pass and outcomes are recorded in a rolling window. Open: the failure or slow-call rate exceeded the threshold, so calls fail fast with no traffic to the dependency for the reset timeout. Half-open: after the timeout, a small number of probe calls go through. If they succeed, the breaker returns to closed (stats reset). If they fail, it goes back to open.

**Q3. What should count as a failure for the breaker?**

**A.** Signals that the dependency is unhealthy: timeouts and slow calls above a latency threshold, connection refused or reset, 5xx responses, and possibly 429 or 503 overload signals. Not client errors like 400, 404 or 422, which mean the request was bad, not the service. Count only after a minimum number of calls to avoid tripping on noise.

**Q4. How do circuit breakers, retries and timeouts work together?**

**A.** Every attempt has a timeout so callers never hang. Retries (few, with exponential backoff and jitter, only for idempotent operations and transient errors) handle brief blips. The circuit breaker sits around them and stops retries entirely when the dependency is clearly down, preventing retry storms. Retry budgets and bulkheads (separate pools per dependency) complete the picture.

**Q5. Give examples of fallbacks when a breaker is open.**

**A.** Serve cached or stale data (last known menu, cached profile), return defaults or partial responses (a home screen without recommendations, a distance-based ETA instead of a maps API ETA), switch to an alternate provider (backup SMS or payment gateway), queue the operation for later (emails, analytics), or return a clear, fast error with a retry hint for critical operations like payments.

## [74. Retry + Exponential Backoff](../04-Distributed-Systems/74-Retry-Exponential-Backoff.md)

**Q1. What is exponential backoff and why use it?**

**A.** A retry strategy where the delay between attempts grows exponentially (base × 2^n, capped at a maximum), with a limited number of attempts. It gives an overloaded or recovering dependency time to recover, spreads retry load over time, and avoids hammering. It's combined with jitter so clients don't retry in sync.

**Q2. Which errors should be retried?**

**A.** Transient ones: network errors, connection resets and refusals, DNS hiccups, timeouts (only for idempotent operations or with idempotency keys), 502, 503 and 504, 429 (respecting Retry-After), and DB deadlocks or serialization failures. Don't retry client errors (400, 401, 403, 404, 409, 422), business rule failures or deterministic bugs, since retrying wastes resources and can't succeed.

**Q3. What is retry amplification and how do you prevent it?**

**A.** When multiple layers each retry, a single failure multiplies into many downstream calls (3 retries across 4 layers is up to 81 calls), which can turn a partial outage into a full one. Prevent it by retrying at a single layer, using retry budgets (cap retries as a percentage of traffic), circuit breakers, propagating deadlines and timeouts, honouring server overload signals (Retry-After, "don't retry" hints), and adding jitter.

**Q4. How do you safely retry a non-idempotent request like creating a payment?**

**A.** Attach a unique idempotency key generated once per logical operation and reused on every retry. The server deduplicates and returns the original result. If unsure whether the first attempt succeeded (timeout), query the operation's status before retrying, or rely on the provider's idempotency. Never blindly retry POSTs without this.

**Q5. How many retries and what delays would you configure for a user-facing API call vs a background job?**

**A.** User-facing: 1–3 retries with small exponential delays (e.g. 100 ms–1 s, jittered), within a total deadline that matches UX tolerance (2–5 s), then fail fast with a fallback or clear error. Background job: more attempts (e.g. 5–10) with exponential backoff growing to minutes or an hour, then move to a dead-letter queue for inspection or alerting, with idempotent processing throughout.

## [75. Jitter](../04-Distributed-Systems/75-Jitter.md)

**Q1. What is jitter and why is it needed with exponential backoff?**

**A.** Jitter adds randomness to delays. Exponential backoff spaces retries out, but clients that failed together still retry at the same times, producing synchronized spikes that re-overload the server. Randomizing each client's delay spreads retries across the window, smoothing load and letting the system recover faster with fewer total attempts.

**Q2. What's the difference between full, equal and decorrelated jitter?**

**A.** Full jitter sleeps `random(0, min(cap, base·2^n))`, which gives maximum spread and typically the lowest total work. Equal jitter sleeps half the exponential value plus a random amount up to the other half, which guarantees a minimum wait. Decorrelated jitter sleeps `min(cap, random(base, previous_sleep·3))`, so each delay depends on the previous one, which also performs well. AWS's analysis favours full or decorrelated jitter.

**Q3. Besides retries, where would you apply jitter?**

**A.** Client reconnects (WebSocket, MQTT), cache TTLs (avoid mass expiry and stampedes), scheduled jobs and cron across fleets and devices, mobile background sync, polling intervals, token or certificate refresh times, heartbeats and health checks, and consensus election timeouts (Raft uses randomized timeouts to avoid split votes).

**Q4. How does jitter help after a deploy or outage?**

**A.** When servers restart or recover, all clients notice at the same moment and reconnect or retry together. That thundering herd can knock the fresh servers over again. Randomized reconnect delays (plus server-side admission control and gradual ramp-up) spread reconnections over seconds or minutes, so capacity isn't exceeded.

**Q5. Does jitter increase latency for users?**

**A.** For an individual retry, the expected wait can be slightly different, and sometimes longer than fixed backoff, but overall success happens sooner because the system isn't repeatedly overloaded. For user-facing calls, keep base and cap small and the number of retries low, so jitter adds only milliseconds while still preventing synchronized storms.

## [76. Bulkhead Pattern](../04-Distributed-Systems/76-Bulkhead-Pattern.md)

**Q1. What is the bulkhead pattern?**

**A.** Isolating resources into separate pools per dependency, workload type or tenant, so a failure or overload in one can't consume the resources others need. Examples: separate connection or thread pools per downstream service, separate queues and workers for critical vs bulk jobs, separate deployments for checkout vs browsing, separate DBs or replicas for analytics, and per-tenant concurrency limits.

**Q2. How does a bulkhead differ from a circuit breaker?**

**A.** A bulkhead limits how much of your resources a dependency or workload can occupy at once (concurrency or capacity isolation), so even while a dependency is slow, the damage is contained. A circuit breaker decides whether to call a dependency at all, based on its recent failure rate, and stops calls when it's unhealthy. They complement each other: the bulkhead protects while failures accumulate, and the breaker then stops the calls entirely.

**Q3. Give examples of bulkheads at different levels.**

**A.** Code: separate HTTP agents or semaphores per external API. Process: separate thread or worker pools. Queue: critical vs bulk queues with dedicated workers. Service: separate pods or deployments for critical endpoints and admin or reporting. Data: an OLTP primary vs a reporting replica, a cache Redis vs a queue Redis. Tenant: per-customer quotas and dedicated cells for big customers. Infrastructure: cell-based architecture and multi-AZ isolation.

**Q4. What is cell-based architecture?**

**A.** Partitioning the whole system into multiple independent, identical "cells", each a complete stack (services, data) serving a subset of users or tenants, routed by a thin global layer. A failure, bad deploy or overload is limited to one cell's users, deployments roll out cell by cell, and capacity scales by adding cells. AWS, Slack, DoorDash and Salesforce use it. Shuffle sharding further reduces the overlap between customers' resources.

**Q5. How do you size bulkhead pools?**

**A.** From the dependency's capacity and your traffic share, using Little's Law: needed concurrency = RPS × latency. For example, 100 RPS × 200 ms = 20 concurrent calls, plus headroom. Make critical dependencies' pools generous and non-critical ones tight. Add a small queue with short timeouts and reject beyond it. Monitor pool saturation and rejections and tune. Ensure the sum across pools doesn't exceed shared limits (DB max_connections, file descriptors).

## [77. Graceful Degradation](../04-Distributed-Systems/77-Graceful-Degradation.md)

**Q1. What is graceful degradation?**

**A.** Designing the system so that when dependencies fail or capacity is exceeded, it continues to provide core functionality with reduced features or quality, rather than failing entirely. Non-critical features are disabled, simplified or served from cache or defaults, and the key user journeys keep working.

**Q2. How would you apply graceful degradation to an e-commerce home page?**

**A.** Classify the components. Product listing and cart are critical. Recommendations, banners, reviews and personalization are optional. Call optional services in parallel with tight timeouts and circuit breakers, and fall back to cached or popular items or hide the section. Return partial responses with a `degraded` list. Keep a cached "last good" home page per city as the fallback. Add feature flags to disable expensive widgets under load. Make the client render whatever sections are present.

**Q3. What techniques enable graceful degradation?**

**A.** Dependency criticality classification, timeouts, circuit breakers with fallbacks, parallel calls with `allSettled` and partial responses, caching and stale-while-revalidate, last-known-good data, feature flags and kill switches, load shedding by priority, asynchronous processing for non-critical side effects, read-only modes, static or CDN fallbacks, and resilient clients (offline cache, placeholders, error boundaries).

**Q4. Difference between graceful degradation and fault tolerance?**

**A.** Fault tolerance aims to keep full functionality despite failures, usually through redundancy (replicas, failover), so users notice nothing. Graceful degradation accepts reduced functionality when failures exceed what redundancy covers, or when redundancy is too expensive for non-critical features. In practice you use both: redundancy for critical paths, degradation for the rest.

**Q5. How do you test graceful degradation?**

**A.** Chaos and fault-injection tests in staging and production (kill or slow down dependencies, inject latency and errors with tools like Gremlin, Chaos Mesh, Toxiproxy or Istio fault injection), and verify core flows still work and degraded sections behave as designed. Run game days with feature-flag "panic levels", load tests that push past capacity, and contract tests ensuring clients handle missing optional fields. Monitor degradation counters in production.

## [78. Load Shedding](../04-Distributed-Systems/78-Load-Shedding.md)

**Q1. What is load shedding and why is it better than accepting all requests?**

**A.** Deliberately rejecting some requests when a service is beyond capacity, so the accepted ones complete within normal latency. If everything is accepted, queues grow, latency explodes, clients time out and retry, and the server wastes work on abandoned requests until it collapses, so goodput falls to near zero. Fast rejections are cheap and keep goodput at capacity.

**Q2. How do you decide which requests to shed?**

**A.** Assign priorities by business criticality: payments, login, checkout, order status and health checks are highest; browsing is next; recommendations, prefetch, analytics and bots are lowest. Propagate the priority via headers or RPC metadata. Under rising load, shed the lowest tiers first. Prefer keeping in-progress sessions or transactions, and drop requests whose deadlines have already passed.

**Q3. What signals trigger load shedding?**

**A.** In-flight request count or a concurrency limit (simple and effective), queue length or queue wait time, latency SLO breaches, CPU, memory or event-loop lag, and downstream pool saturation. Adaptive concurrency algorithms adjust limits automatically based on observed latency. Shedding decisions should be fast and happen early in the request pipeline.

**Q4. Load shedding vs rate limiting vs autoscaling?**

**A.** Rate limiting enforces per-client quotas for fairness and abuse prevention, even when the system has spare capacity. Load shedding protects the service as a whole when total demand exceeds capacity. Autoscaling adds capacity, but takes minutes. Shedding protects the system until autoscaling catches up, and handles spikes that exceed the maximum scale.

**Q5. How would you handle a sudden 10× traffic spike on a ticket sale?**

**A.** Put a virtual waiting room at the edge to admit users at a sustainable rate. Pre-scale before the event, cache static pages and seat maps at the CDN, rate-limit per user and IP, and block bots. Shed low-priority APIs, protect checkout and payments with dedicated capacity (bulkheads), use short holds or reservations with expiry for seats, and have the client back off on 503 with jitter. Monitor and adjust the admission rate live.

## [79. Timeout Pattern](../04-Distributed-Systems/79-Timeout-Pattern.md)

**Q1. Why are timeouts important in distributed systems?**

**A.** Remote calls can hang indefinitely: lost packets, dead hosts, overloaded services. Without timeouts, waiting requests accumulate and hold threads, sockets, memory and DB connections, exhausting resources and causing cascading failure. Timeouts bound the waiting time, free resources, and produce failure signals that retries, circuit breakers and fallbacks act on.

**Q2. How do you choose timeout values?**

**A.** From the dependency's observed latency distribution (around p99–p99.9 plus a margin), the caller's end-to-end budget (sequential calls plus retries must fit the user-facing deadline), and the criticality of the call (optional calls get tight timeouts with fallbacks). Separate connect and read timeouts. Make inner layers time out before outer layers. Revisit as latencies change, and monitor timeout rates.

**Q3. What is deadline propagation?**

**A.** Passing the remaining time budget of the original request down through every downstream call, so each service uses `min(own timeout, remaining)` and stops work once the deadline passes. It prevents wasted work on requests the client has already abandoned, and keeps total latency bounded. gRPC supports it natively. With HTTP, propagate a deadline header and use cancellation (AbortController, context).

**Q4. What happens if the proxy timeout is shorter than the app's processing time?**

**A.** The proxy returns 504 to the client while the app keeps processing and may complete the operation (e.g. create an order). The client thinks it failed and may retry, which can create duplicates, and resources are wasted. Fix: app-level deadlines shorter than proxy timeouts, cancellation of in-flight work, idempotency keys for writes, and long-running work moved to async jobs (202 + status polling).

**Q5. How should a client handle a timeout on a payment request?**

**A.** Treat the outcome as unknown. Don't show failure or success immediately. Show "Checking payment status…". Query the payment status by order or idempotency key (or wait for push or webhook-driven updates), and retry only with the same idempotency key. The server reconciles with the gateway. Only then show the final result, and never let the user pay again blindly.

## [80. Health Checks (Liveness + Readiness)](../04-Distributed-Systems/80-Health-Checks.md)

**Q1. What's the difference between liveness and readiness probes?**

**A.** Liveness answers "is this process alive and not stuck?". If it fails, the orchestrator restarts the container. Readiness answers "should this instance receive traffic right now?". If it fails, the instance is removed from load balancing but not restarted. Readiness covers warm-up, temporary overload, dependency unavailability or shutdown. A startup probe delays liveness for slow-booting apps.

**Q2. Why shouldn't a liveness probe check the database?**

**A.** Restarting the app doesn't fix the database. If the DB has a blip, every pod fails liveness simultaneously and gets restarted, causing restart storms, cold caches, connection floods on the recovering DB, and a much longer outage. Liveness should only detect conditions that a restart fixes (deadlock, an unresponsive event loop, memory corruption).

**Q3. What makes a good health check endpoint?**

**A.** Fast (well under the probe timeout), cheap (cache dependency results, don't run heavy queries on every probe from every instance), accurate for its purpose (shallow for liveness, critical-dependency-aware for readiness), unauthenticated but safe (no secrets exposed), excluded from noisy logs and metrics, and versioned or detailed info available on a separate protected endpoint for humans.

**Q4. How do health checks enable zero-downtime deployments?**

**A.** New instances only receive traffic once their startup and readiness probes pass. On shutdown, the old instance flips readiness to failing (or the orchestrator deregisters it), the load balancer stops sending new requests (deregistration delay or preStop sleep), in-flight requests complete within the grace period, and then the process exits. Rolling updates proceed one batch at a time, gated by readiness.

**Q5. What can go wrong if readiness depends on a shared downstream service?**

**A.** When that dependency fails, all instances become unready at once, the load balancer has zero healthy targets, and everything returns 503, including requests that could have been served degraded or from cache. Be selective: readiness should mostly reflect instance-local state. Handle shared dependency failures with graceful degradation and circuit breakers, and rely on load balancer fail-open behaviour as a last resort.

## [81. Failover](../04-Distributed-Systems/81-Failover.md)

**Q1. What is failover and what are its steps?**

**A.** Switching service from a failed primary component to a standby. Steps: detect the failure (health checks or heartbeats), confirm it to avoid false positives (quorum), fence the old primary so it can't keep acting, promote the standby, redirect clients (DNS, VIP, proxy, discovery), then restore redundancy and investigate, possibly failing back later.

**Q2. Active-passive vs active-active — trade-offs?**

**A.** Active-passive keeps standby resources idle or read-only. It's simpler, especially for databases (one writer), but failover takes time (promotion plus redirection) and the standby must be kept healthy and tested. Active-active has all nodes or regions serving traffic, so failover is near-instant and capacity is used, but each must have headroom to absorb the failed one's load, and multi-writer setups need conflict resolution or partitioned ownership.

**Q3. What is split brain and how do you prevent it?**

**A.** When a network partition causes two nodes to both believe they're the primary and both accept writes, the data diverges. Prevent it with quorum-based leader election (only a majority side can elect a leader: Raft, Patroni with etcd, an odd number of nodes or a witness), fencing (STONITH, revoking storage or network access, or fencing tokens or epochs so a stale leader's writes are rejected), and self-demotion when a node loses quorum contact.

**Q4. Why do applications sometimes stay down longer than the DB failover itself?**

**A.** They cache DNS or connection targets and keep talking to the old primary (or get read-only errors). Connection pools hold dead connections without health checks. There's no retry on transient connection errors, or long connect timeouts. And there are thundering-herd reconnects. Fixes: use endpoint DNS with short TTLs and no long-lived DNS caching, pool connection recycling and validation, retries with backoff for idempotent operations, failover-aware drivers, and failover testing.

**Q5. How would you design regional failover for a critical API?**

**A.** Deploy the stack in two regions (active-active, or warm standby for cost). Replicate data cross-region (Aurora Global Database, DynamoDB Global Tables, S3 CRR), knowing that async replication means a nonzero RPO. Route via Route 53 latency or failover routing with health checks, or Global Accelerator. Keep infrastructure as code so both regions are identical, pre-provision or quickly scale capacity, keep secrets and config replicated, define RTO and RPO, write runbooks, and run regular regional evacuation drills.

## [82. Message Queues](../04-Distributed-Systems/82-Message-Queues.md)

**Q1. What is a message queue and why use one?**

**A.** A broker that durably stores messages from producers until consumers process them, enabling asynchronous communication. Benefits: faster user-facing responses (slow work offloaded), decoupling (producer and consumer evolve and fail independently), load leveling during spikes, reliable retries and DLQs, fan-out to multiple services, and independent scaling of consumers.

**Q2. Point-to-point vs publish/subscribe?**

**A.** Point-to-point (work queue): each message is processed by exactly one of the competing consumers, used for distributing tasks across workers. Pub/sub: each message is delivered to every subscriber (or every consumer group), used for broadcasting events that multiple services react to. Kafka consumer groups combine both: pub/sub across groups, competing consumers within a group.

**Q3. Explain at-most-once, at-least-once and exactly-once delivery.**

**A.** At-most-once: ack before processing, so a crash loses the message but never duplicates it. At-least-once: ack after processing, so a crash causes redelivery and possible duplicates. This is the common default. Exactly-once: each message affects state once. True end-to-end exactly-once is hard, so it's achieved within a system (Kafka transactions) or effectively via at-least-once delivery plus idempotent consumers (dedup by message ID in the same transaction as the effect).

**Q4. How do you guarantee a message is published when the DB transaction commits?**

**A.** Avoid dual writes (DB commit then publish, where a crash in between loses the event). Use the transactional outbox: insert the event into an outbox table in the same DB transaction as the business change, and have a relay process or CDC (Debezium) publish outbox rows to the broker and mark them sent. Delivery is at-least-once, so consumers deduplicate.

**Q5. Queue depth keeps growing. What do you do?**

**A.** Determine whether consumers are too slow or failing. Check the error rate, the DLQ, processing time per message and downstream bottlenecks (DB, third-party rate limits). Scale consumers horizontally if the downstream can handle it, and batch processing. Fix poison messages (DLQ) and optimize handlers. Apply backpressure to or throttle producers for non-critical messages, add TTLs to drop stale work, and alert on oldest-message age.

## [83. Kafka — Event Streaming](../04-Distributed-Systems/83-Kafka-Event-Streaming.md)

**Q1. Explain Kafka's architecture: topics, partitions, offsets, brokers.**

**A.** A topic is a named stream of events, split into partitions: ordered, append-only logs distributed across brokers (servers). Each event in a partition has a sequential offset. Partitions are replicated across brokers with one leader and followers (in-sync replicas). Producers write to partition leaders, choosing the partition by key hash. Consumers read sequentially by offset. Metadata and leader election are handled by the controller quorum (KRaft) or, in older versions, ZooKeeper.

**Q2. How does Kafka guarantee ordering?**

**A.** Only within a partition: events are appended and read in offset order. To keep all events for an entity ordered, use the entity ID as the message key, so they hash to the same partition, and process each partition with a single consumer thread. There's no global ordering across partitions. With idempotent producers, retries don't reorder or duplicate within a partition.

**Q3. What are consumer groups and how do they scale?**

**A.** A consumer group is a set of consumers sharing a subscription. Each partition is assigned to exactly one consumer in the group, so partitions are processed in parallel and in order. Adding consumers (up to the partition count) scales throughput. Different groups each receive all events independently, with their own committed offsets. Membership changes trigger rebalances. Consumer lag (latest offset minus committed offset) is the key metric.

**Q4. How do you avoid losing or duplicating messages in Kafka?**

**A.** No loss: producer `acks=all` with `min.insync.replicas=2` and replication factor 3, retries enabled, and consumers committing offsets only after processing. No duplicates: idempotent producers prevent producer-side duplicates, but consumer-side redelivery after crashes still happens, so make consumers idempotent (dedup by event ID or upsert). For read-process-write pipelines within Kafka, use transactions (exactly-once semantics, as in Kafka Streams).

**Q5. Kafka vs RabbitMQ — how do you choose?**

**A.** Kafka is a distributed log: very high throughput, retention and replay, many independent consumer groups reading the same stream, per-partition ordering, and an ecosystem for CDC and stream processing. It's best for event streaming, analytics, event sourcing and integration backbones. RabbitMQ is a traditional broker: flexible routing (exchanges), per-message acks, priorities, delays and TTLs, lower ops complexity at modest scale, and messages deleted after consumption. It's best for task and job queues and RPC-like work distribution. Many companies use both.

## [84. RabbitMQ](../04-Distributed-Systems/84-RabbitMQ.md)

**Q1. Explain RabbitMQ's exchange, queue and binding model.**

**A.** Producers publish to exchanges, never directly to queues (except via the default exchange). Exchanges route messages to queues according to bindings: a direct exchange needs an exact routing key match, a topic exchange matches patterns with `*` and `#`, fanout broadcasts to all bound queues, and headers matches on header values. Consumers subscribe to queues and acknowledge messages, and acked messages are removed.

**Q2. How do you make RabbitMQ messaging reliable?**

**A.** Durable exchanges and queues, persistent messages, publisher confirms (the producer knows the broker stored the message), manual consumer acks after processing (at-least-once), quorum queues for replication across nodes, a dead-letter exchange for poison or expired messages, idempotent consumers to handle redelivery, and monitoring of memory and disk alarms and unacked counts.

**Q3. What is prefetch and why does it matter?**

**A.** Prefetch (basic.qos) limits how many unacknowledged messages the broker pushes to a consumer. With a large prefetch, one consumer can hoard many messages while others sit idle, which is bad for slow, uneven jobs. Prefetch=1 gives fair dispatch for heavy tasks. Higher values improve throughput for small, fast messages. It also bounds consumer memory.

**Q4. How do you implement delayed retries in RabbitMQ?**

**A.** Either use the delayed-message exchange plugin, or the TTL + DLX pattern: on failure, publish or dead-letter the message into a "retry" queue with a message TTL (e.g. 30 s) whose dead-letter exchange points back to the main exchange. When the TTL expires, the message returns to the main queue. Track attempts via headers (`x-death` or the delivery count) and route to a final dead queue after N attempts.

**Q5. When would you choose RabbitMQ over Kafka?**

**A.** For task and job queues needing per-message acks, retries, delays, priorities and TTLs, complex routing logic in the broker (topic patterns, fanout per instance), RPC-style request and reply, lower latency at modest volume, and simpler operations for small teams. Choose Kafka when you need very high throughput, long retention and replay, many independent consumers of the same event stream, CDC and stream processing.

## [85. AWS SQS + SNS](../04-Distributed-Systems/85-AWS-SQS-SNS.md)

**Q1. What's the difference between SQS and SNS?**

**A.** SQS is a pull-based message queue: messages are stored until a consumer receives and deletes them, which suits work distribution, buffering and retries. SNS is push-based pub/sub: a message published to a topic is immediately pushed to all subscribers (SQS, Lambda, HTTP, email, SMS, mobile push) with no long-term storage. Combined (SNS → multiple SQS queues), you get durable fan-out where each consumer processes at its own pace.

**Q2. SQS Standard vs FIFO — when to use each?**

**A.** Standard: nearly unlimited throughput, at-least-once delivery (occasional duplicates) and best-effort ordering. Good for most background jobs with idempotent consumers. FIFO: strict ordering within a message group and exactly-once processing via deduplication IDs (5-minute window), with lower throughput limits. Use it when the order of operations per entity matters (order state transitions, account ledger events), with MessageGroupId set to the entity ID for parallelism across entities.

**Q3. What is the visibility timeout and what goes wrong if it's too short?**

**A.** After a consumer receives a message, SQS hides it from other consumers for the visibility timeout. If the consumer deletes it in time, it's done. If not (crash or slowness), it reappears and is redelivered. If the timeout is shorter than processing time, another consumer receives the same message while the first is still working, causing duplicate processing. Set it above the maximum processing time (or extend it with ChangeMessageVisibility), and keep consumers idempotent.

**Q4. How do you implement fan-out of an "order placed" event to several services on AWS?**

**A.** Publish to an SNS topic (ideally via an outbox relay for reliability). Subscribe one SQS queue per consuming service, with raw message delivery and filter policies so each receives only relevant event types. Each queue has its own DLQ and redrive policy, and consumers (ECS workers or Lambda with partial batch responses) process idempotently. Alternatively, use EventBridge rules for richer content-based routing and archive/replay.

**Q5. How do you handle messages larger than 256 KB?**

**A.** Use the claim-check pattern: store the payload in S3 (or a DB) and send a small message with a reference (S3 key or ID). Consumers fetch the payload, and lifecycle rules clean up S3. The Amazon SQS Extended Client Library automates this for Java and Python. Also consider sending only IDs and letting consumers fetch fresh data.

## [86. Dead Letter Queue (DLQ)](../04-Distributed-Systems/86-Dead-Letter-Queue.md)

**Q1. What is a dead letter queue and why is it important?**

**A.** A separate queue where messages go after exceeding retry limits or failing validation, or after expiring. It prevents poison messages from being retried forever, from blocking ordered queues or partitions, and from being silently dropped. It preserves failed messages for debugging, and enables replay once the issue is fixed, which turns hidden failures into visible, recoverable work.

**Q2. What's a poison message?**

**A.** A message that consistently fails processing regardless of retries, due to malformed data, a schema mismatch, a business rule violation or a consumer bug triggered by that specific input. Without a DLQ it can loop endlessly, consume resources, and in ordered systems block all messages behind it.

**Q3. How should you handle retries before sending to a DLQ?**

**A.** Classify errors. Transient errors (timeouts, 503, throttling, deadlocks) get limited retries with exponential backoff and jitter, possibly via delayed retry queues or topics to avoid blocking. Permanent errors (validation, 4xx, unknown types) go straight to the DLQ. Keep max attempts and total retry duration bounded, record the attempt count and error details, and keep processing idempotent so retries are safe.

**Q4. How do you operate DLQs in production?**

**A.** Alert on any DLQ messages (or rising rates) with ownership per queue, and keep dashboards for depth, oldest age and error categories. Store rich context (payload, error, attempts, trace ID, consumer version). Have runbooks: inspect, fix code or data, then redrive at a controlled rate to idempotent consumers and verify. Set retention to cover investigation time, and archive to S3 if needed. Never treat the DLQ as a trash bin.

**Q5. Kafka doesn't have a built-in DLQ. How do you implement one?**

**A.** In the consumer, catch processing failures and publish the record (with headers for error, attempts and original topic, partition and offset) to a dead letter topic (`topic.DLT`), then commit the offset so the partition continues. For transient errors, use tiered retry topics with increasing delays (`topic.retry.1m`, `topic.retry.10m`) before the DLT. Spring Kafka, Uber's framework and Confluent connectors offer this. Note that it can reorder retried messages relative to others with the same key.

## [87. Event-Driven Architecture (EDA)](../04-Distributed-Systems/87-Event-Driven-Architecture.md)

**Q1. What is event-driven architecture and what are its benefits?**

**A.** An architecture where components communicate by publishing and consuming events (immutable facts about state changes) through a broker, rather than calling each other directly. Benefits: loose coupling (producers don't know consumers), easy extensibility (new consumers subscribe without changing producers), better resilience and availability (consumers can be down and catch up later), independent scaling, real-time reactions, and natural support for audit, analytics and CQRS read models.

**Q2. What's the difference between an event and a command?**

**A.** An event states that something already happened (`OrderPlaced`). It's broadcast to any interested consumers, the producer doesn't care who handles it, and it can't be rejected. A command is a request for a specific action (`SendInvoice`, `ChargeCard`), directed at one handler that may accept or reject it. Events are named in the past tense, commands in the imperative. Mixing them up leads to hidden coupling.

**Q3. Thin events vs fat events?**

**A.** Thin (notification) events carry only identifiers. Consumers call the producer's API for details, which keeps events small but adds latency, load and runtime coupling, and the data may have changed since the event. Fat (event-carried state transfer) events include the relevant state, so consumers can act and keep local copies without callbacks. They're larger, and you must manage schema evolution and avoid sensitive data. Fat events are usually preferred for integration.

**Q4. What are the main challenges of EDA and how do you address them?**

**A.** Eventual consistency (design UX and processes for it). Observability (correlation and trace IDs in event headers, distributed tracing, an event catalog). Duplicates and ordering (idempotent consumers, partition by aggregate key). Reliable publishing (transactional outbox or CDC). Schema evolution (versioned events, schema registry, tolerant readers). Error handling (retries, DLQs). Complexity from implicit flows (documentation, and orchestration for critical multi-step workflows).

**Q5. When should you NOT use event-driven communication?**

**A.** When the caller needs an immediate answer to continue (authentication, price calculation, stock check at checkout, fraud decisions that block a payment); for simple CRUD systems with few services, where a broker adds unnecessary complexity; when strict strong consistency is required across steps (keep them in one service or transaction); and for request/response queries. Most systems mix synchronous APIs for queries and critical decisions with events for side effects and integration.

## [88. Distributed Locks](../04-Distributed-Systems/88-Distributed-Locks.md)

**Q1. How do you implement a distributed lock with Redis?**

**A.** Acquire with `SET key <unique_token> NX PX <ttl>`, which is atomic: it sets only if absent and expires automatically. Do the work within the lease, renewing it for long tasks. Release with a Lua script that deletes only if the value equals your token, so you never release someone else's lock after your lease expired. Use tryLock with short waits rather than blocking forever.

**Q2. What's the problem with lease-based locks, and what are fencing tokens?**

**A.** A lock holder can be paused (GC, VM suspend, network delay) beyond its lease. The lock expires, another client acquires it, and the paused client resumes believing it still holds the lock, so both act. Timing can't fully prevent this. Fencing tokens are monotonically increasing numbers issued with each lock grant. The protected resource accepts operations only with a token higher than the last seen, so a stale holder's writes are rejected.

**Q3. Is Redlock safe?**

**A.** Redlock acquires the lock on a majority of independent Redis masters within a time bound. Critics (Kleppmann) note it relies on bounded clock drift, network delay and process pauses, provides no fencing tokens, and so isn't safe for correctness-critical locking under adverse timing. It's fine for efficiency locks. For correctness, use consensus systems (etcd, ZooKeeper) with fencing tokens, and make operations idempotent or protected by DB constraints.

**Q4. How would you ensure a scheduled job runs only once across 10 instances?**

**A.** Options: a dedicated single scheduler (a Kubernetes CronJob with `concurrencyPolicy: Forbid`, EventBridge Scheduler triggering one task); a lock (Postgres advisory lock or Redis SET NX PX with renewal) around the job on every instance; or enqueueing the job with a deterministic job ID (e.g. `settlement:2026-10-18`) so duplicates are rejected. Regardless, make the job idempotent (per-batch status, unique payout constraints) so an accidental double run causes no damage.

**Q5. When should you avoid distributed locks?**

**A.** Whenever the problem can be solved with simpler, safer primitives: DB transactions with row locks or conditional updates, unique constraints and idempotency keys, single-writer partitioning (one consumer per key), job queues that guarantee one consumer per job, or CRDTs and commutative updates. Locks add latency, contention, failure modes (expired leases, a lock service outage) and correctness pitfalls. Use them as a last resort, and use strong ones when correctness matters.

## [89. Leader Election](../04-Distributed-Systems/89-Leader-Election.md)

**Q1. What is leader election and why is it needed?**

**A.** A distributed protocol where nodes agree on a single leader to coordinate a task (ordering writes, scheduling, assigning work) while others follow, and re-elect automatically when the leader fails. It provides the simplicity and consistency of a single decision-maker without making it a permanent single point of failure.

**Q2. How does Raft elect a leader?**

**A.** All nodes start as followers expecting heartbeats. If a follower's randomized election timeout expires without a heartbeat, it becomes a candidate, increments the term, votes for itself and requests votes. Nodes vote for at most one candidate per term, and only for candidates whose log is at least as up-to-date as theirs. A candidate with a majority becomes leader and sends heartbeats. Randomized timeouts reduce split votes, and higher terms supersede stale leaders.

**Q3. How do you prevent split brain in leader election?**

**A.** Require a majority quorum to elect and to keep leading, so a minority partition can't have a leader. Use leases with expiry, and have new leaders wait out the old lease. Use monotonically increasing terms or epochs as fencing tokens that resources and peers check, rejecting stale leaders' actions. Leaders step down when they lose contact with the majority. Use an odd number of voters (3 or 5), or a witness or arbiter.

**Q4. How would you implement leader election in your own application?**

**A.** Don't write the consensus algorithm yourself. Use a CP coordination service: etcd or ZooKeeper election recipes, Consul sessions, Kubernetes Lease-based leader election, or a DB-based lock (Postgres advisory lock) for simpler cases. The leader renews a lease, followers watch, and on lease loss the leader stops work immediately. Use the lease's revision or epoch as a fencing token for any writes that must not come from a stale leader.

**Q5. What's the difference between a distributed lock and leader election?**

**A.** They're closely related, and leader election is often built on a lock. A lock is usually short-lived, protecting one critical section or operation. Leader election grants a long-lived role ("you coordinate until you fail"), with continuous lease renewal, followers watching, and automatic succession. Both need leases, quorum-backed storage and fencing for correctness.

## [90. Quorum](../04-Distributed-Systems/90-Quorum.md)

**Q1. What is a quorum in distributed systems?**

**A.** The minimum number of nodes that must participate for an operation to succeed. With N replicas, writes need W acknowledgements and reads query R replicas. If R + W > N, read and write sets overlap, so a read sees the latest acknowledged write (with version comparison). In consensus, a majority quorum ensures any two decisions share at least one node, which prevents conflicting decisions such as two leaders.

**Q2. Why R + W > N?**

**A.** If the number of replicas read plus the number written exceeds the total, then by the pigeonhole principle, at least one replica in any read set also received the latest successful write. The reader compares versions or timestamps and returns the newest. If R + W ≤ N, a read could contact only replicas that missed the write, so you get stale data.

**Q3. Why do consensus clusters use an odd number of nodes?**

**A.** Majority quorum size is ⌊N/2⌋+1. A 4-node cluster needs 3 for a majority and tolerates only 1 failure, the same as 3 nodes, but costs more and adds a node to coordinate. Odd sizes maximize fault tolerance per node: 3 tolerates 1, 5 tolerates 2, 7 tolerates 3. Two nodes is the worst case, since any single failure loses the majority.

**Q4. What is a sloppy quorum and hinted handoff?**

**A.** In Dynamo-style systems, when some of a key's designated replicas are unreachable, a sloppy quorum lets the write be accepted by other healthy nodes, which store it with a "hint" and hand it off to the proper replica when it recovers. This keeps writes available during failures and partitions, but weakens the R + W > N guarantee, since reads from designated replicas may miss hinted writes until handoff completes.

**Q5. How would you configure consistency for a chat app on Cassandra across two regions?**

**A.** RF=3 in each region. LOCAL_QUORUM for message writes and reads, which gives strong-enough consistency within the user's region, tolerance of one node failure, and no cross-region latency per request. Cross-region replication is asynchronous, so a user switching regions might briefly not see the latest messages, which is acceptable. Use lower levels (ONE) for ephemeral data like typing indicators, and keep account and billing data in a strongly consistent store.

## [91. Vector Clocks / Lamport Clocks](../04-Distributed-Systems/91-Vector-Lamport-Clocks.md)

**Q1. Why can't we just use timestamps to order events in distributed systems?**

**A.** Physical clocks on different machines drift and are only approximately synchronized (NTP errors of milliseconds or more, VM pauses, leap seconds, misconfigured hosts). Two events close in time can get timestamps in the wrong order, and last-write-wins can silently discard the actually-latest write. Timestamps also can't express causality or detect concurrent independent updates. Logical clocks (or bounded-uncertainty clocks like TrueTime) solve this.

**Q2. Explain Lamport clocks and their limitation.**

**A.** Each process keeps a counter, incremented on each event and send. Messages carry the counter, and receivers set `max(local, received) + 1`. This guarantees that if A happened-before B, then L(A) < L(B), and ties can be broken by process ID for a total order. The limitation: L(A) < L(B) doesn't imply causality, since the events may be concurrent, so Lamport clocks can't detect conflicts.

**Q3. How do vector clocks detect concurrent updates?**

**A.** Each node keeps a vector of counters, one per node, incremented on its own events and merged element-wise (max) on receive. Comparing two vectors: if one is less than or equal in every component (and different), it happened-before the other. If each is greater in some component, neither saw the other, so they're concurrent. Replicated stores use this to keep both versions as siblings and trigger merge or conflict resolution.

**Q4. What are the downsides of vector clocks?**

**A.** Their size grows with the number of participants (nodes or clients that write), so they need pruning or per-replica rather than per-client vectors, or dotted version vectors to avoid sibling explosion. Concurrent siblings must be merged by application logic or users. That's why many systems prefer single-leader writes with version numbers, Hybrid Logical Clocks, or CRDTs that merge automatically.

**Q5. What is a Hybrid Logical Clock?**

**A.** A timestamp combining physical time with a logical counter. It stays close to wall-clock time (so it's useful for TTLs and human-readable ordering) while preserving the happened-before guarantee even when physical clocks drift slightly: on receive, take the max of local physical time and the message timestamp, incrementing the logical part on ties. CockroachDB, YugabyteDB and MongoDB use HLCs to order transactions without special hardware.

## [92. Service Discovery](../04-Distributed-Systems/92-Service-Discovery.md)

**Q1. What is service discovery and why is it needed in microservices?**

**A.** A mechanism to dynamically find the network addresses of healthy instances of a service by name. In containerized, autoscaled environments, instances constantly appear, disappear and change IPs, so static configuration breaks. A registry tracks instances (via registration and health checks), and clients or load balancers query it to route requests to live instances.

**Q2. Client-side vs server-side discovery?**

**A.** Client-side: the client queries the registry, caches the instance list and load-balances itself (Eureka + Ribbon, gRPC with xDS). There's no extra hop and LB can be smart, but every client needs discovery logic, so it's language-specific. Server-side: the client calls a stable endpoint (load balancer, Kubernetes Service, proxy), which uses the registry to pick an instance. Clients stay simple, at the cost of an extra hop and an HA requirement on the LB. Service meshes put the "server-side" proxy in a local sidecar.

**Q3. How does service discovery work in Kubernetes?**

**A.** Pods matching a Service's label selector, and passing readiness probes, become its endpoints (EndpointSlices). CoreDNS resolves `service.namespace.svc.cluster.local` to the Service's ClusterIP (a virtual IP), and kube-proxy (iptables or IPVS) or an eBPF data plane load-balances connections to pod IPs. Headless Services return pod IPs directly for client-side balancing or StatefulSets.

**Q4. What problems can DNS-based discovery cause?**

**A.** Caching: clients or runtimes caching DNS results longer than TTLs keep calling dead IPs (the JVM's old infinite cache was a classic problem). Long-lived keep-alive connections stick to old instances, leading to uneven load after scaling. DNS round robin isn't health-aware or load-aware, and TTL propagation delays matter. Mitigations: short TTLs, respecting TTL in clients, recycling connections, using a virtual IP or proxy, or a service mesh with active health checking.

**Q5. How do you make the service registry itself highly available?**

**A.** Run it as a replicated cluster (Consul or etcd servers with Raft, typically 3 or 5 nodes across AZs, and Eureka peers). Clients cache the last known instance lists, so a registry outage doesn't immediately break traffic. Use agents on each node to reduce load on the central servers. Monitor registry health, and use the platform's managed discovery (Kubernetes control plane, AWS Cloud Map) where possible.

## [93. API Gateway](../04-Distributed-Systems/93-API-Gateway.md)

**Q1. What is an API gateway and what does it do?**

**A.** A single entry point for external clients to a microservices backend. It routes requests to the appropriate services and centralizes cross-cutting edge concerns: TLS termination, authentication (JWT, OAuth, API keys), rate limiting and quotas, request validation and size limits, CORS, caching, request and response transformation, protocol translation, canary routing, logging, metrics and tracing. It hides internal service topology from clients.

**Q2. API gateway vs load balancer vs service mesh?**

**A.** A load balancer distributes traffic across instances of a service (L4/L7). An API gateway sits at the edge for north-south traffic, routing to many services and adding API-level policies (auth, keys, quotas, transformations). A service mesh handles east-west service-to-service traffic inside the cluster, with sidecar or ambient proxies providing mTLS, retries, timeouts, load balancing and telemetry. Many architectures use all three.

**Q3. What should NOT go into an API gateway?**

**A.** Business logic and domain rules (pricing, order validation), heavy data aggregation tied to specific UIs (put that in a BFF), and anything that makes the gateway a coordination bottleneck owned by one team. Also avoid per-request synchronous calls to external auth services (verify tokens locally with JWKS) and complex stateful logic. Keep it thin, declarative and highly available.

**Q4. How does authentication work with a gateway in front of microservices?**

**A.** The gateway validates the client's credential (JWT signature and claims via JWKS, an OAuth introspection result, or an API key lookup with caching), rejects invalid requests, and forwards identity to services, either as trusted headers after stripping any client-supplied versions, or as a short-lived internal signed token. Services still enforce authorization (resource ownership and RBAC) and only accept traffic from the gateway (network policies, mTLS).

**Q5. Isn't the API gateway a single point of failure and bottleneck?**

**A.** It can be, so run multiple gateway instances across AZs behind a load balancer (managed gateways do this), autoscale them, keep plugins lightweight, avoid blocking calls, and set timeouts and circuit breakers to backends. For large organizations, use multiple gateways or BFFs per client domain to avoid one giant shared choke point and team bottleneck.

## [93a. BFF — Backend For Frontend ⭐](../04-Distributed-Systems/93a-BFF-Backend-For-Frontend.md)

**Q1. What is the BFF pattern and why use it?**

**A.** Backend For Frontend: a dedicated server-side layer per client type (mobile, web, TV, partner) that aggregates and adapts data from downstream services for that client's screens. It reduces round trips and payload size (critical on mobile), isolates client-specific needs and versioning from generic services, lets frontend teams evolve their API independently, and can keep sensitive tokens server-side for web.

**Q2. How is a BFF different from an API gateway?**

**A.** An API gateway is a generic, shared edge component handling cross-cutting concerns (TLS, auth validation, rate limiting, routing) for all clients. A BFF is client-specific application code that composes multiple service calls and shapes responses for particular UI screens. A typical setup is gateway, then BFF per client, then domain services. Some teams merge them for small systems.

**Q3. What logic should and shouldn't live in a BFF?**

**A.** Should: aggregation of reads, response shaping and formatting, client-specific pagination, caching and degradation, session or token handling for that client, feature flags for that UI, and compatibility shims for old app versions. Shouldn't: core business rules (pricing, payments, inventory, authorization decisions on domain data), which belong in domain services so all clients behave consistently. Duplicated logic across BFFs should be pushed down into services.

**Q4. BFF vs GraphQL — when choose which?**

**A.** GraphQL provides one flexible schema where clients choose fields, so it can serve many clients without separate BFFs, and works well with many teams via federation. But it adds complexity (resolvers, N+1, cost limits, caching). REST BFFs per client are simpler, very cacheable, and let each team design screen-specific endpoints, at the cost of more services to maintain. Many companies use GraphQL as the BFF layer. Smaller teams often prefer a REST BFF, or Next.js server components.

**Q5. What are the risks of BFFs?**

**A.** Code duplication across BFFs. More deployable services to operate. BFFs becoming bloated with business logic. Fan-out latency and failures if aggregation isn't parallelized with timeouts and fallbacks. And inconsistent behaviour between clients. Mitigate with shared libraries, clear ownership rules, timeouts and circuit breakers, contract tests, and keeping domain rules in services.

## [94. Service Mesh (Istio)](../04-Distributed-Systems/94-Service-Mesh-Istio.md)

**Q1. What is a service mesh?**

**A.** A dedicated infrastructure layer for service-to-service communication. A data plane of proxies (Envoy sidecars, or node or ambient proxies) intercepts all traffic between services, and a control plane (Istio, Linkerd) configures them. It provides mTLS and service identity, traffic management (routing, canary, retries, timeouts), resilience (circuit breaking, outlier detection), authorization policies, and uniform telemetry, all transparently, without application code changes.

**Q2. What are the data plane and control plane?**

**A.** The data plane is the set of proxies that actually handle requests: routing, load balancing, encryption, retries, metrics. The control plane manages and distributes configuration and certificates to the proxies (service discovery, routing rules, security policies, a certificate authority), for example istiod via the xDS APIs. The control plane isn't in the request path, so if it's briefly down, proxies keep working with their last config.

**Q3. What problems does a service mesh solve, and what does it cost?**

**A.** It solves consistent cross-language resilience and observability, zero-trust security (automatic mTLS and fine-grained service authorization), and progressive delivery (canaries, mirroring, fault injection) without code changes. Costs: operational complexity (installing, upgrading and debugging the mesh), resource overhead per pod (CPU and memory for sidecars), added latency per hop (around a millisecond or more), and a learning curve. Ambient or sidecar-less modes and lighter meshes reduce the overhead.

**Q4. How does mTLS work in a mesh?**

**A.** The control plane acts as a certificate authority and issues each workload a short-lived certificate encoding its identity (a SPIFFE ID tied to its Kubernetes service account), rotating it automatically. When service A calls B, A's proxy and B's proxy perform a mutual TLS handshake: both present certificates, verify each other, and encrypt the traffic. B's proxy can then enforce authorization policies based on A's verified identity, not on IP addresses.

**Q5. When would you NOT introduce a service mesh?**

**A.** With a handful of services, a small team without platform engineers, or a single language where well-tested libraries already provide resilience and tracing, or when latency and resource budgets are very tight. Simpler options often suffice: library-based timeouts, retries and breakers, OpenTelemetry instrumentation, Kubernetes NetworkPolicies, and managed cloud service-to-service networking. Adopt a mesh when the number of services, security requirements or release practices justify its cost.

## [95. gRPC](../04-Distributed-Systems/95-gRPC.md)

**Q1. What is gRPC and how does it work?**

**A.** A high-performance RPC framework. You define services and messages in Protocol Buffers `.proto` files, and the toolchain generates strongly typed client stubs and server interfaces in many languages. Calls go over HTTP/2 as binary protobuf payloads with metadata (headers). It supports unary and streaming calls, deadlines and cancellation, standard status codes, interceptors (auth, logging, tracing) and pluggable load balancing.

**Q2. Why is gRPC faster than REST/JSON?**

**A.** Protobuf is a compact binary format with numbered fields and varint encoding, so payloads are smaller than JSON and serialize and parse faster with less CPU. HTTP/2 multiplexes many concurrent calls over one connection with header compression, avoiding connection setup costs and request queuing at the HTTP layer. Generated code avoids reflection-heavy parsing. The gains are biggest for high-volume internal traffic with small messages.

**Q3. When would you choose gRPC over REST?**

**A.** For internal service-to-service calls where performance, low latency and strict contracts matter; in polyglot environments that benefit from codegen; and when you need streaming (live updates, bidirectional, batch uploads). Prefer REST for public APIs, browser clients, cacheable resources, simple CRUD, and when human readability and universal tooling matter. A BFF often translates REST or GraphQL from clients into gRPC calls internally.

**Q4. What are common pitfalls with gRPC?**

**A.** Load balancing: long-lived HTTP/2 connections defeat L4 load balancers, so you need L7 or client-side load balancing and a maximum connection age. Missing deadlines cause hung calls and cascading failures. Breaking proto changes (renumbering fields, changing types, reusing numbers) need guarding with buf's breaking-change check. Browsers need gRPC-Web or Connect. Binary payloads need grpcurl and reflection to debug. Large messages hit the default 4 MB limit, so stream them instead.

**Q5. How do you evolve a protobuf API safely?**

**A.** Add new fields with new field numbers. Old clients ignore unknown fields, and new clients see defaults when a field is missing. Never change the number or type of an existing field. When removing a field, mark its number and name `reserved` so they're never reused. Avoid making fields semantically required. For incompatible changes, create a new versioned package or service (`v2`) and run both during migration. Enforce all of this with linting and breaking-change detection in CI.

## [96. WebSocket at Scale](../04-Distributed-Systems/96-WebSocket-at-Scale.md)

**Q1. How do you scale WebSockets to millions of users?**

**A.** Use a horizontally scaled gateway tier dedicated to holding connections, tuned for file descriptors and memory and built on an event loop, behind load balancers that support Upgrade and long idle timeouts. Keep business logic in backend services. Use a pub/sub backplane (Redis, Kafka, NATS) so any service can publish to user or room channels and whichever gateway holds the socket delivers it. Keep a presence registry (userId to gateway) with TTL heartbeats. Handle reconnects with resync, graceful drains and jittered backoff, and autoscale on connection count.

**Q2. How does a message reach a user connected to a different server?**

**A.** The send path persists the message, then publishes it on the backplane to a channel keyed by the recipient (`user:B`) or the room. The gateway holding B's socket is subscribed to that channel and pushes the message down. At very large scale, a presence lookup finds B's gateway and the message is sent to that node directly, which is cheaper. If B is offline, a push notification goes out instead and the message is delivered on the next sync.

**Q3. How do you avoid losing messages when connections drop?**

**A.** Persist messages before fanning them out, with per-conversation sequence numbers. Clients ACK what they receive and track the last sequence number. On reconnect, they request messages after `lastSeq`, resyncing from the DB or stream. Senders retry with client-generated IDs, so inserts are idempotent. Offline users get push notifications. For short disconnects, Socket.IO's connection-state recovery or a Redis Streams adapter helps.

**Q4. What happens during a deploy of WebSocket gateways, and how do you make it smooth?**

**A.** Every socket on a restarting node disconnects. If all those clients reconnect instantly, the remaining nodes face a thundering herd. To smooth it: roll the deploy a few nodes at a time, drain gracefully (stop accepting new sockets and disconnect clients in batches over time, optionally with a "reconnect" hint), have clients use exponential backoff with jitter, keep spare capacity, and resync so nobody misses messages.

**Q5. How would you broadcast live cricket scores to 10 million users?**

**A.** Don't push every event to every socket from one place. Publish score updates to a topic that all gateways consume (Kafka or NATS), shard by match, and have each gateway push to its own subscribers. Coalesce updates (send the latest state every 1–2 s with small deltas) and keep messages tiny. Viewers who only read can use SSE or poll a CDN-cached JSON every few seconds, which the CDN scales cheaply. Apps in the background get push notifications only for key events, such as wickets.

## [97. Real-Time Systems](../04-Distributed-Systems/97-Real-Time-Systems.md)

**Q1. How do you choose between polling, SSE, WebSockets and push notifications?**

**A.** Start from the latency need, direction and client state. Infrequent updates (minutes) suit short polling. Server-to-client streams (notifications, scores, dashboards, LLM tokens) suit SSE: simple, works over plain HTTP, reconnects automatically. Bidirectional, high-frequency interaction (chat, typing, multiplayer, collaboration, trading) suits WebSockets, or MQTT for constrained devices and networks. Use push notifications when the app is backgrounded or closed, and WebRTC for audio and video. Keep fallbacks (WebSocket to SSE to polling).

**Q2. Design live delivery-partner tracking for a food app.**

**A.** The rider app sends GPS points every 2–5 s (adaptive by speed, batched, over HTTP or MQTT) to an ingest service, which updates the latest position in Redis (geo plus hash) and appends points to Kafka for history and analytics (batched to Cassandra or S3). A tracking service map-matches the points and computes the ETA. The update is published to the customer's channel, and the WebSocket gateway pushes it to the app, which ignores out-of-order points and animates the marker. If the customer app is in the background, send only milestone push notifications. Under load, reduce frequency and coalesce updates.

**Q3. How do you implement presence ("online", "last seen") at scale?**

**A.** Clients send heartbeats over their connection, and the gateway sets a Redis key with a TTL (e.g. 60 s). The user is online while the key exists. Publish changes only on transitions (online/offline), not on every heartbeat, to avoid fan-out storms. Write "last seen" lazily on disconnect. For large contact lists, fetch presence on demand when a chat screen opens rather than pushing it to everyone. Respect privacy settings.

**Q4. How do collaborative editors like Google Docs handle concurrent edits?**

**A.** Each user applies edits locally immediately (optimistic) and sends operations to a server or peers. Operational Transformation (Google Docs) transforms concurrent operations against each other so all replicas converge in the same order, usually with a central server ordering operations. CRDTs (Yjs, Automerge, Figma-style approaches) use data structures whose merges are commutative and convergent without a central transform. Both broadcast operations via WebSocket, with snapshots and versioning for persistence and recovery.

**Q5. How do you keep a real-time feature working under massive load (e.g. an IPL final)?**

**A.** Reduce per-user work: coalesce and throttle updates (latest-value-wins every 1–2 s), pre-aggregate in streams, and send small deltas. Serve read-only broadcasts through CDN-cacheable endpoints or SSE rather than per-user sockets. Pre-scale gateways and the backplane, shed non-critical real-time features (typing, presence) first, use jittered reconnects, and fall back to polling. Monitor end-to-end latency (event time to render time) as the key SLO.

## [98. Microservices Boundaries](../04-Distributed-Systems/98-Microservices-Boundaries.md)

**Q1. How do you decide microservice boundaries?**

**A.** Use Domain-Driven Design. Identify business capabilities and bounded contexts, the areas where a model and its vocabulary are consistent (Ordering, Payments, Catalog, Delivery). Each service owns its context's data and invariants, so anything that must change atomically lives in one service. Align services with team ownership, keep most changes local to one service, separate parts with different scaling or compliance needs, and minimize synchronous chatter between services. Event Storming is a practical way to discover the contexts.

**Q2. What is a bounded context?**

**A.** A DDD concept: an explicit boundary within which a particular domain model and its ubiquitous language apply consistently. The same real-world concept can have different models in different contexts. An "Order" means a customer purchase in Ordering, a kitchen ticket in Restaurant and a delivery task in Delivery. Contexts integrate through well-defined contracts (APIs and events) and translation layers. They're natural candidates for service boundaries.

**Q3. What are signs that your microservice boundaries are wrong?**

**A.** Services that must deploy together; shared databases or one service reading another's tables; features that routinely require coordinated changes across several services; long synchronous call chains per request; frequent distributed transactions or sagas for simple operations; very chatty service pairs; anemic "entity services" with logic spread elsewhere; and teams constantly blocked on other teams. The fix is to merge, re-split by capability, or move data ownership.

**Q4. Should you start a new product with microservices?**

**A.** Usually not. Early on the domain isn't well understood, and wrong boundaries are costly to change. Start with a well-structured modular monolith whose modules follow bounded contexts with enforced boundaries (separate schemas, public interfaces, events), then extract services when there's a concrete need: team scaling, independent deployment, different scaling or reliability profiles, or isolation for compliance. Use the Strangler Fig pattern for extraction.

**Q5. What is an anti-corruption layer?**

**A.** A translation layer at the boundary between your context and another context or legacy system. It converts their models, terminology and APIs into your own domain model, so changes or quirks on their side don't leak into your code. It's typically implemented as adapters or translators when consuming another service's API or events, or when wrapping a legacy system during migration.

## [99. Database Per Service](../04-Distributed-Systems/99-Database-Per-Service.md)

**Q1. What is the database-per-service pattern and why use it?**

**A.** Each microservice exclusively owns its data store, and others access that data only via its API or events. It ensures loose coupling (schema changes stay internal), independent deployment and scaling, clear data ownership and validation, fault isolation (one DB's problems don't take down everything), and the freedom to choose the best database per service (polyglot persistence). A shared database creates a distributed monolith.

**Q2. How do you query data that spans multiple services?**

**A.** API composition: an aggregator (BFF or gateway) calls the owning services in parallel and merges the results, which gives fresh data but adds latency and failure points. Event-driven replication: services keep local read copies of the data they need from others' events, which is fast but eventually consistent. CQRS read models: a query service builds denormalized views from many services' events. For analytics and reporting, CDC into a data warehouse where cross-service joins are allowed. Never join across service databases directly in production code.

**Q3. How do you maintain consistency without cross-service transactions?**

**A.** Use sagas (local transactions plus compensations) orchestrated or choreographed via events. Publish events with the transactional outbox, make consumers idempotent, and design for eventual consistency in the UX. Use reference IDs instead of foreign keys and handle missing references gracefully. Run reconciliation jobs for critical data like payments. Keep data that must be updated atomically inside one service's boundary.

**Q4. Do you need a separate database server for every service?**

**A.** Not necessarily. The key rule is exclusive ownership and no direct cross-service access. Cost-effective options are private tables or schemas per service on a shared database server, enforced with separate DB roles and grants. Move to dedicated instances when a service needs independent scaling, different technology, stricter isolation (compliance, like payments under PCI), or to avoid noisy-neighbour effects. Managed databases reduce the operational burden.

**Q5. How would you migrate from a shared database to database-per-service?**

**A.** First assign ownership of each table to one service and document it. Find all cross-service reads and writes (query logs). Add APIs or events on the owning service and switch consumers to them, building local read copies where needed. Restrict access with DB roles so new violations can't appear. Move the owned tables to a separate schema or DB using replication or CDC with a short cutover. Do it one service at a time (Strangler Fig), and keep a warehouse fed by CDC for reporting that used to rely on cross-table joins.
