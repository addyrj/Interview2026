# Interview Playbook Q&A

## Start here for a five-year interview

**Q. What should I revise in the last five hours?**

**A.** Spend 30 minutes choosing questions from the job's stack. Spend two hours answering priority Q&A aloud, one hour working through a failure scenario and 30 minutes sketching a system design. Use the final hour for a project story, a technical decision and a production issue from your own work.

**Q. How do I explain a feature at a five-year level?**

**A.** Start with the user problem and the constraints. State your responsibility and decision, mention the closest alternative, and explain the evidence that supported the choice. Finish with one measurable result or a concrete lesson from the rollout.

**Q. What makes a production incident story credible?**

**A.** State the first signal, user impact and your own role. Walk through how you narrowed the cause, mitigated the issue and confirmed recovery. Name one prevention step and how the team checked it.

## Important scenario Q&A

**Q. How do you answer when a design requirement is uncertain?**

**A.** State the assumption and show how it changes architecture under a plausible alternative. Ask for evidence or make the decision reversible.

**Q. How do you explain a failure when you contributed but did not own the whole incident?**

**A.** State the team's context and your specific responsibility, describe the evidence you collected and the change you made, then explain how recovery was verified.

## [01. How to Answer a Backend System Design Round (step-by-step framework)](../11-Interview-Playbook/01-How-to-Answer-Backend-System-Design-Round.md)

**Q1. What should you do in the first five minutes?**

**A.** Clarify and scope. Ask about core functional requirements and prioritize the top few. Pin down non-functional needs (scale in DAU and QPS, latency targets, availability, consistency requirements, geography, compliance), identify read/write patterns and peaks, and explicitly list what's out of scope. State assumptions out loud and write the requirements down. This prevents designing the wrong system and gives you criteria for every later decision.

**Q2. How much estimation is enough?**

**A.** Enough to drive decisions, which usually takes 3–5 minutes of rounded math: average and peak QPS for reads and writes, storage growth over the retention period (including replication), bandwidth, and cache size for the hot set. Then use the numbers explicitly ("20k reads/s means we need caching and replicas; 3 TB fits in a sharded cluster"). Avoid spending ten minutes on precise arithmetic.

**Q3. How do you choose what to deep dive into?**

**A.** Pick the parts that are hardest or most critical for this specific system and its requirements: the hot read path for a feed, consistency and idempotency for payments, fan-out and ordering for chat, geo indexing and matching for ride-hailing, ingestion and transcoding for video. Offer two or three options to the interviewer and follow their interest, since they often want to probe a particular area.

**Q4. How do you discuss trade-offs effectively?**

**A.** Frame each decision as options with pros and cons tied to the requirements and numbers ("SQL gives transactions we need for orders; NoSQL scales writes but we'd handle consistency in application code"), state which you choose and why, mention when you'd revisit the choice (at 10× scale, or if multi-region becomes a requirement), and acknowledge operational costs (complexity, ops burden, money). Avoid absolute claims.

**Q5. What if you get stuck or the interviewer pushes back?**

**A.** Treat it as collaboration. Restate the problem, think aloud about the constraint they're hinting at, propose a simpler version first, then improve it. If they challenge a choice, ask what concern they have (latency? consistency?) and either defend it with reasoning or adapt. Interviewers reward adaptability and clear reasoning over stubbornness. Use the parking lot to come back to open questions.

## [02. How to Answer a Frontend / Mobile System Design Round](../11-Interview-Playbook/02-How-to-Answer-Frontend-Mobile-System-Design-Round.md)

**Q1. How do you structure a frontend system design answer?**

**A.** Clarify requirements first (flows, platforms, data scale, real-time, offline, SEO, devices and networks, performance and accessibility targets, languages). Draw a layered client architecture (UI, state and hooks, data and network layer, storage, platform services) and choose a rendering strategy for web. Define the data model and state categories, then the API contract (pagination, real-time, errors, versioning). Spend most time on two or three deep dives relevant to the prompt (performance, network resilience, real-time correctness, accessibility, security), and close with trade-offs, testing and monitoring.

**Q2. What do interviewers look for that's specific to frontend and mobile rounds?**

**A.** Sound state ownership and data flow, API design driven by UI needs, attention to all UX states (loading, empty, error, offline, optimistic), performance on realistic devices and networks (virtualization, images, bundle size, startup), accessibility and i18n, security in the client (XSS, token storage), and for mobile: lifecycle, background limits, push, offline sync and release realities (old versions, OTA). They also want trade-off reasoning, not just library names.

**Q3. How much backend should you include?**

**A.** Enough to define the client contract and data sources: a BFF or API shape, real-time channel (SSE, WebSocket or push), CDN for media, auth flow and key backend constraints (pagination, consistency). Avoid deep backend scaling discussions unless asked. The interviewer wants client-side depth, so mention backend choices briefly and move on.

**Q4. How do you show depth in performance?**

**A.** Quantify budgets (LCP under 2.5 s, INP under 200 ms, cold start under 2 s, 60 fps lists) and map them to techniques. For web: rendering strategy, code splitting, image optimization and caching. For mobile: Hermes, lazy init, FlashList recycling, sized images, UI-thread animations. Also cover measurement (Web Vitals RUM, profilers, Perf Monitor on low-end devices) and regression prevention (budgets in CI). Concrete numbers and tools signal real experience.

**Q5. What are common mistakes in these rounds?**

**A.** Jumping into component code or library debates, ignoring requirements and constraints, designing only the happy path, forgetting accessibility, i18n and security, skipping API and pagination design, treating mobile like web (no lifecycle, offline or old-version thinking), over-engineering (micro-frontends for a small app), and not managing time. Fix these by following the framework, narrating trade-offs and asking the interviewer which deep dive they prefer.

## [03. Back-of-the-Envelope Estimation ⭐](../11-Interview-Playbook/03-Back-of-the-Envelope-Estimation.md)

**Q1. How do you convert daily active users into QPS?**

**A.** Multiply DAU by the number of relevant actions per user per day to get daily requests, then divide by roughly 10⁵ seconds per day for the average QPS. Apply a peak factor (2–5× for daily peaks, higher for events like sales or cricket matches) to get peak QPS. Do this separately for reads and writes, since their ratio drives caching and replication decisions.

**Q2. How do you estimate storage needs?**

**A.** Estimate the size of one item including metadata (text, IDs, timestamps), multiply by items created per day and by the retention period in days, then multiply by the replication factor (typically 3) and add overhead for indexes (~20–30%). Estimate large blobs like images and videos separately, since they usually dominate and belong in object storage with CDN delivery. Express results in TB or PB per year.

**Q3. Why does estimation matter if numbers are rough?**

**A.** Because design choices depend on order of magnitude, not exact values. A hundred QPS, ten thousand QPS and a million QPS lead to fundamentally different architectures (single database, replicas plus caching, sharding plus queues plus multi-region). Estimation also reveals the dominant bottleneck or cost early (media storage, egress bandwidth, concurrent connections, LLM tokens) and shows the interviewer quantitative reasoning.

**Q4. How do you estimate the number of servers?**

**A.** Take peak QPS for a component and divide by a reasonable sustainable throughput per instance (benchmarked or rule-of-thumb, depending on workload complexity), then add headroom (30–50%) for failures and deploys, and consider N+1 or N+2 redundancy across zones. For stateful systems, also check memory or storage per node (cache hot set ÷ memory per node, connections per gateway). State that you'd confirm with load testing.

**Q5. What are common estimation mistakes?**

**A.** Spending too long on precise arithmetic, forgetting peak versus average, mixing units (bits vs bytes, MB vs GB), ignoring replication and index overhead, missing the dominant cost (media or egress), not separating reads from writes, and computing numbers but never using them to justify decisions. Round aggressively, label units and connect every number to a design choice.

## [04. Numbers Every Engineer Should Know (latency, sizes, QPS)](../11-Interview-Playbook/04-Numbers-Every-Engineer-Should-Know.md)

**Q1. Why do latency numbers matter in system design?**

**A.** They let you reason about where time goes and which designs can meet latency targets. Memory access is nanoseconds, SSD reads tens of microseconds, intra-datacenter round trips sub-millisecond, database queries milliseconds and cross-continent calls hundreds of milliseconds. That justifies caching hot data in memory, batching or parallelizing calls instead of chatty sequential RPCs, placing servers and CDNs near users (Mumbai for Indian users), and minimizing mobile round trips.

**Q2. What does 99.99% availability mean in practice?**

**A.** About 52.6 minutes of downtime per year, or roughly 4.4 minutes per month. Achieving it requires redundancy across availability zones, no single points of failure, automated failover, safe deployments (canaries, quick rollback), strong monitoring and limited dependencies, because serial dependencies multiply unavailability. Ask whether the business really needs it, since each extra nine increases cost and complexity significantly.

**Q3. Roughly how much can a single Redis or Postgres node handle?**

**A.** As rules of thumb for simple operations on well-tuned hardware, a Redis node handles on the order of 100k operations per second (more with pipelining), with clustering for more. A Postgres or MySQL primary handles thousands to tens of thousands of simple indexed queries per second, with writes lower and results heavily dependent on schema, indexes, transaction patterns and I/O. Use these for initial sizing, then benchmark real workloads.

**Q4. How does geography affect your design for Indian users?**

**A.** Round trips from India to US regions are ~180–250 ms and to Europe ~110–150 ms, while within India they're tens of ms. Since a request involves multiple round trips (TCP, TLS, API calls), hosting in Indian regions (Mumbai, Hyderabad) with CDN edges in major Indian cities dramatically improves latency. Data-residency rules (RBI for payments data, DPDP considerations) often require Indian regions anyway. For global users, deploy multi-region with geo-routing.

**Q5. What LLM performance numbers should you keep in mind?**

**A.** Roughly 4 characters of English per token (Indic languages often need several times more), time to first token around 0.3–1.5 s for typical prompts (longer for very large contexts or reasoning models), output speeds of tens to ~150 tokens per second, context windows from about 100k to over a million tokens depending on model, and pricing per million input and output tokens with discounts for cached input and batch jobs. These drive latency budgets (stream responses), cost estimates and context design.

## [05. Revision Sheet — Fundamentals](../11-Interview-Playbook/05-Revision-Sheet-Fundamentals.md)

**Q1. What happens when you type a URL and press Enter?**

**A.** The browser checks its caches, then DNS resolves the domain to an IP (recursive resolver, root, TLD, authoritative). It opens a TCP connection (or QUIC for HTTP/3), performs a TLS handshake and verifies the certificate, then sends the HTTP request. A CDN or load balancer routes it to a server, which processes it (cache or DB) and responds. The browser parses HTML, fetches CSS, JS and images (often from the CDN), builds the DOM and CSSOM, lays out, paints and runs JavaScript.

**Q2. TCP vs UDP — when do you choose each?**

**A.** TCP when you need reliable, ordered delivery with congestion control: web, APIs, databases, file transfer. UDP when low latency matters more than reliability, or when the application implements its own reliability: real-time voice and video, gaming, DNS, and QUIC (HTTP/3), which builds reliability and encryption on top of UDP.

**Q3. Why should application servers be stateless?**

**A.** So any instance can handle any request. That enables horizontal scaling, load balancing without sticky sessions, rolling deploys and easy recovery from instance failures. Session and user state go to shared stores (Redis, DB) or signed tokens (JWT). Stateful components (DBs, WebSocket gateways) are scaled with specific techniques such as replication, sharding and connection routing.

**Q4. How do you remove single points of failure?**

**A.** Identify every component whose failure stops the system (load balancer, database primary, cache, region, DNS, third-party dependency). Add redundancy (multiple instances across AZs, replicas with automated failover, multi-region for critical paths), health checks and automatic rerouting, graceful degradation when dependencies fail (serve cached data), backups and tested runbooks. Also avoid human SPOFs through on-call rotation and documentation.

**Q5. REST vs GraphQL vs WebSocket — one-line guidance?**

**A.** REST for resource-oriented, cacheable request-response APIs (the default). GraphQL when many clients need different shapes of nested data in one round trip. WebSocket when the server and client exchange real-time messages both ways (chat, live tracking). SSE when only the server pushes updates.

## [06. Revision Sheet — Databases + Caching](../11-Interview-Playbook/06-Revision-Sheet-Databases-Caching.md)

**Q1. How do you scale a relational database?**

**A.** First optimize queries and indexes (EXPLAIN) and add connection pooling. Then add caching (Redis or CDN) for hot reads, scale vertically, add read replicas for read-heavy traffic (handling replication lag with read-your-writes on the primary), partition large tables by time or key for pruning and retention, and finally shard across servers by a key matching access patterns (user_id or tenant_id), with consistent hashing or a directory for rebalancing. Move analytics to an OLAP store.

**Q2. Explain isolation levels and anomalies.**

**A.** Read Uncommitted allows dirty reads. Read Committed prevents dirty reads but allows non-repeatable reads and phantoms. Repeatable Read gives a stable snapshot within a transaction (preventing non-repeatable reads, and in Postgres also phantoms), though write skew may still occur. Serializable makes concurrent transactions behave as if serial, preventing all anomalies, at the cost of aborts that the application must retry. Choose based on correctness needs: payments and inventory often use explicit row locks or conditional updates even at Read Committed.

**Q3. Cache-aside vs write-through vs write-back?**

**A.** Cache-aside: the application reads through the cache and on a miss loads from the DB, writing to the DB and invalidating the cache on updates. It's simple, resilient and the most common, with a brief staleness window. Write-through: writes go synchronously to cache and DB, so the cache stays fresh at the cost of higher write latency and caching data that may never be read. Write-back: writes go to the cache and are flushed asynchronously, giving the fastest writes but risking loss on cache failure, so it suits counters and metrics rather than money.

**Q4. How do you prevent a cache stampede?**

**A.** Use request coalescing (a single-flight lock, so only one request recomputes a missing key while others wait or get stale data), add jitter to TTLs so hot keys don't expire together, refresh hot keys early or probabilistically before expiry, serve stale-while-revalidate, and for extremely hot keys keep them non-expiring with background refresh. Also protect the DB with rate limits and circuit breakers.

**Q5. How do you choose a shard key?**

**A.** Pick a key aligned with the dominant access pattern, so most queries hit a single shard (user_id for user-centric apps, tenant_id for SaaS), with high cardinality and even distribution to avoid hotspots. Plan for skew (celebrities, large tenants) with sub-sharding or dedicated shards. Avoid keys that force frequent cross-shard joins or transactions, and use consistent hashing or many logical shards mapped to physical nodes for easier rebalancing.

## [07. Revision Sheet — Auth, Security + Distributed Systems](../11-Interview-Playbook/07-Revision-Sheet-Auth-Security-Distributed-Systems.md)

**Q1. How do you guarantee a payment isn't charged twice?**

**A.** Clients send an idempotency key per payment attempt. The server records the key with the request fingerprint and result atomically, returning the stored result for retries and rejecting concurrent duplicates. Payment creation with the PSP also passes an idempotency reference. Confirmation comes from verified webhooks processed idempotently, and daily reconciliation against PSP records catches anomalies. Downstream consumers of payment events dedupe by event ID because queues are at-least-once.

**Q2. Saga vs 2PC?**

**A.** 2PC coordinates an atomic commit across participants via prepare and commit phases. It gives strong atomicity but blocks resources, depends on a coordinator and hurts availability, so it rarely fits microservices. A saga breaks the workflow into local transactions, each with a compensating action, executed via an orchestrator or event choreography. It gives availability and loose coupling with eventual consistency, but requires idempotent steps and well-designed compensations (refund, release inventory).

**Q3. How do you call an unreliable downstream service safely?**

**A.** Set a timeout shorter than the caller's own deadline. Retry only transient failures, only for idempotent operations, with exponential backoff, jitter and a cap. Wrap the call in a circuit breaker that fails fast when the dependency is unhealthy. Isolate it with a bulkhead (a dedicated pool or concurrency limit), provide a fallback (cached data or degraded feature), and monitor latency and error rates with alerts.

**Q4. Explain at-least-once delivery and how to handle duplicates.**

**A.** Most queues guarantee a message is delivered one or more times, because redeliveries happen after timeouts, crashes or missing acks. Consumers must therefore be idempotent: dedupe by message or event ID (a processed-IDs table or unique constraint), use upserts or conditional updates, and make side effects idempotent (idempotency keys to external APIs). Exactly-once effects come from idempotency plus transactional outbox and inbox patterns, not from the broker alone.

**Q5. What does R + W > N mean?**

**A.** In quorum-replicated systems with N replicas, a write is acknowledged by W replicas and a read queries R replicas. If R + W > N, every read quorum overlaps every write quorum in at least one replica, so reads see the latest acknowledged write. Tuning W and R trades latency and availability (W=1 for fast writes, R=1 for fast reads) against consistency.

## [08. Revision Sheet — Frontend + Mobile](../11-Interview-Playbook/08-Revision-Sheet-Frontend-Mobile.md)

**Q1. How would you improve a slow product page on mobile web?**

**A.** Measure with field RUM and Lighthouse first. For LCP, serve SSR or ISR HTML from a CDN, preload a correctly sized AVIF/WebP hero image with high fetch priority, inline critical CSS and defer JS. For INP, reduce JS and hydration (RSC, code splitting), break long tasks and audit third-party scripts. For CLS, reserve space for images, ads and fonts. Then cache hashed assets for a year, prefetch likely next routes, and add bundle and Web Vitals budgets in CI.

**Q2. Where do you store auth tokens on web and on mobile?**

**A.** On web, keep the short-lived access token in memory and the refresh token in an HttpOnly, Secure, SameSite cookie with rotation, or use BFF server sessions so no tokens reach JS, with CSRF protections on cookie-authenticated endpoints. On mobile, store the refresh token in the Keychain or Keystore (optionally biometric-gated) and the access token in memory, with single-flight refresh and device-bound keys for sensitive apps. Never use localStorage or AsyncStorage for long-lived secrets.

**Q3. How do you design an offline-first mobile feature?**

**A.** Make the local database (SQLite or WatermelonDB) the UI's source of truth. Writes update local rows and append to an outbox in one transaction, and a sync engine pushes outbox items in order with idempotency keys and backoff, then pulls server deltas with cursors and tombstones. Resolve conflicts with server versions and domain rules, show pending, synced and failed states, trigger sync on foreground, connectivity and background tasks, and keep payments and OTP online-only.

**Q4. FlatList vs FlashList?**

**A.** Both avoid rendering entire lists. FlatList virtualizes by mounting items near the viewport and unmounting distant ones, which creates JS work and blank areas on slow devices. FlashList recycles mounted cells per item type, re-rendering them with new data like RecyclerView, so it's much faster on low-end Android. It needs care with local state in cells and item types for heterogeneous lists. In both, use memoized rows, stable keys, sized images and per-row state selectors.

**Q5. What can and can't OTA updates fix?**

**A.** OTA (EAS Update) replaces the JavaScript bundle and assets for binaries with a matching runtime version (fingerprint): JS bug fixes, UI changes and logic tweaks within store policy. It can't change native code or dependencies, RN or Expo SDK versions, permissions, entitlements, icons or native config. Those require a store release. Roll OTA out gradually with signing, monitoring by update ID and a rollback path.

## [09. Revision Sheet — AI Engineering](../11-Interview-Playbook/09-Revision-Sheet-AI-Engineering.md)

**Q1. Design a RAG chatbot in two minutes.**

**A.** Ingestion is event-driven: parse documents, chunk by structure with metadata and ACLs, embed and index into vector and BM25 indexes. At query time: an input guard, then query condensation, hybrid retrieval with permission filters, cross-encoder reranking with an abstention threshold, and a grounded prompt with tagged sources and citation instructions, streamed to the user. Output checks cover citations, unsupported claims and PII, and everything is traced. Evals gate changes in CI (retrieval recall, faithfulness, Hindi and Hinglish segments), and online judges plus feedback monitor production. Cost and latency are managed with routing, prompt caching and top-k limits.

**Q2. How do you stop an agent from issuing wrong refunds?**

**A.** Keep business rules and permissions in code: the refund tool checks ownership from the session, amount caps, frequency limits and policy, requires explicit user confirmation and routes larger amounts to human approval. Make it idempotent and audit-logged. Report only refunds confirmed by successful tool results, validate outputs for unbacked commitments, and test with red-team prompts, including injection through emails or tickets.

**Q3. RAG vs fine-tuning?**

**A.** Use RAG for knowledge that is private, large, changing or must be cited and permission-filtered: update the index rather than the model. Use fine-tuning to change behaviour (format, tone, narrow-task accuracy, multilingual fluency) or to cut cost and latency with a smaller model at high volume. They combine: a fine-tuned small model can be the generator, and fine-tuned embeddings or rerankers can improve retrieval.

**Q4. How do you control LLM cost at scale?**

**A.** Estimate tokens per turn and TPM first. Then route tasks to the smallest adequate model (with cascades), use workflows instead of LLM calls for known paths, keep prompts lean and per-route with stable cacheable prefixes, rerank to few chunks, summarize history, cap outputs, cache FAQ responses (scoped), use batch APIs offline, bound agent steps, and attribute cost per feature and tenant with budgets and alerts, verifying quality with evals after each optimization.

**Q5. How do you evaluate an AI feature before launch?**

**A.** Build a versioned eval set from expert golden answers, sampled production questions and reviewed synthetic cases, including unanswerable, adversarial and multilingual items. Measure retrieval (recall@k, context recall and precision) and generation (faithfulness, correctness, refusal accuracy, tool-call correctness), plus safety red-team success rate, latency and cost. Gate in CI against baselines, run shadow mode against humans, then A/B with guardrail metrics, and keep online sampling and feedback loops running after launch.

## [10. Top 100 Most-Asked Questions (with short answers)](../11-Interview-Playbook/10-Top-100-Most-Asked-Questions.md)

**Q1. How should you use this list?**

**A.** For active recall and spaced repetition: answer aloud before reading, mark misses, revisit the linked deep-dive topics, and retest after a few days. Combine it with full mock designs, so you practise connecting short answers into end-to-end systems.

**Q2. Should you memorize these answers word for word?**

**A.** No. Understand the mechanism and trade-off behind each so you can adapt it to the interviewer's context and follow-ups. Use the short answers as anchors, then expand with numbers and examples relevant to the prompt.

**Q3. What if an interviewer asks something not on the list?**

**A.** Apply the same structure: clarify the question, state the core mechanism, give a concrete example, discuss trade-offs and alternatives, and relate it to the system being designed. Most new questions are variations of these fundamentals.

**Q4. How many questions should you be fluent in before an interview?**

**A.** Aim to answer all 100 comfortably in under a minute each, and to expand any of the 14 design prompts in section F into a structured 45-minute design. Prioritize the sections matching the role (backend, frontend, mobile or AI).

**Q5. How do you know you're ready?**

**A.** When you can run mock interviews end to end within time, consistently clarify requirements, use numbers to justify decisions, handle follow-ups from every section without long pauses, and explain trade-offs clearly, ideally validated by peers or mentors giving rubric-based feedback.

## [11. Common Mistakes in System Design Interviews](../11-Interview-Playbook/11-Common-Mistakes-in-System-Design-Interviews.md)

**Q1. What's the single most common mistake?**

**A.** Starting to design before clarifying requirements and scale. It leads to solving the wrong problem, unjustified components and wasted time. Spend the first five minutes on functional and non-functional requirements, scale assumptions and scope, and write them down.

**Q2. How do you avoid over-engineering?**

**A.** Design for the stated scale and requirements, justify every component with a requirement or a number, prefer the simplest architecture that works, and explicitly describe how it would evolve at 10× or 100× (sharding, multi-region, more async processing). Interviewers reward judgement about when complexity is warranted.

**Q3. How do you recover if you realize you've gone off track?**

**A.** Say so briefly and steer back: "I've spent a while on storage. Let me finish the end-to-end flow and come back to it." Interviewers value self-awareness and time management. Use the parking-lot list to keep open threads visible.

**Q4. How should you respond when the interviewer challenges your design?**

**A.** Treat it as collaboration. Ask what concern drives the question (latency, consistency, cost, failure), then either explain your reasoning with trade-offs or adapt the design. Acknowledge good points quickly. Defensiveness and stubbornness are negative signals, while thoughtful adaptation is positive.

**Q5. What should the last three minutes look like?**

**A.** Summarize the design against the requirements, highlight key trade-offs and their alternatives, mention failure handling, monitoring, security and cost briefly, note what you'd improve with more time or at larger scale, and ask the interviewer one or two thoughtful questions.

## [12. "Tell me about a system you designed" — how to present your own projects](../11-Interview-Playbook/12-Tell-Me-About-a-System-You-Designed.md)

**Q1. How do you structure your answer to "Tell me about a system you designed"?**

**A.** Give the context and scale, then your role, then requirements and constraints. Draw the architecture and walk through key flows, then explain two or three major decisions with the alternatives and trade-offs, describe a significant challenge or incident and how you resolved it, share measurable results, and close with what you learned or would change. Keep the first pass to about ten minutes and invite deeper questions.

**Q2. How do you handle questions about parts you didn't build?**

**A.** Be honest about ownership boundaries: say who owned it, describe the interface and contract between your component and theirs, explain how it affected your design, and share what you understand about how it works without overstating. Interviewers respect precision and honesty far more than inflated claims, which collapse under follow-ups.

**Q3. What if your project wasn't at large scale?**

**A.** Focus on the quality of your decisions, testing and measurement at the scale you had (load tests, profiling, cost), the hardest problem you solved deeply, and how the design would evolve at 10× or 100× using estimates. Clear reasoning about scaling paths shows the same competence interviewers look for in large-scale experience.

**Q4. How do you show impact?**

**A.** Tie technical work to user or business outcomes with numbers: latency reduced (p95 1.8 s to 600 ms), error rates, uptime, cost savings (₹/month), support tickets reduced, conversion or retention changes, and developer productivity (deploy time). Explain how you measured (dashboards, A/B tests, before and after) and any caveats.

**Q5. What makes a "lessons learned" answer strong?**

**A.** Specific, technical and honest reflections that show growth: what assumption was wrong, what you'd design differently (e.g., idempotency or observability from day one, a different data model), and how you've applied that lesson since. Avoid generic answers like "better communication" without concrete examples.

## [Senior full-stack consulting interview practice](../11-Interview-Playbook/13-Consulting-Interview-Practice.md)

**Q. How would you run a Fit/Gap review?**

**A.** Map mandatory requirements to existing capability, collect evidence for each assessment, and have the decision owner choose how to handle each gap.

**Q. How would you scope a POC?**

**A.** Timebox it, agree on representative data and acceptance criteria, and demo both a successful and a rejected input before recommending a decision.

## [Azure and SQL Server interview walkthrough](../11-Interview-Playbook/14-Azure-SQL-Interview-Walkthrough.md)

**Q. How would you roll back a React and FastAPI or Node release with a database change?**

**A.** Stop promotion when smoke checks fail, redeploy the previous compatible artifact, and verify the critical path. Plan schema compatibility before deployment so old and new versions can coexist.

## [Agile/Scrum and collaboration](../11-Interview-Playbook/15-agile-scrum-and-production-collaboration.md)

**Q. Product asks for a new AI refund feature halfway through the sprint.**

**A.** Clarify value and risk, discuss impact on the Sprint Goal with the Product Owner, and negotiate scope. Establish acceptance criteria for authorization, approval, auditability and failure behavior. Update the plan transparently.

**Q. A mobile designer and backend engineer disagree about offline edits.**

**A.** Use concrete user flows to agree on contract semantics, version conflicts and visible sync states. Document the API and run a prototype with a network interruption before implementing both sides.

**Q. How do you review a junior engineer's code?**

**A.** Check correctness, existing contracts, tests, error handling and ownership of resources. Separate questions from requested changes, explain consequences and demonstrate a reproducible failing case. Agree on the fix and review the new tests.

**Q. How do you handle a production incident during planned work?**

**A.** Assess severity and coordinate immediate mitigation under the incident process. Communicate impact and changes to the plan. Record evidence, follow up on the root cause and assign recovery or prevention work with measurable acceptance criteria.

**Q. What is your contribution in a retrospective?**

**A.** Describe an observed bottleneck, its impact and a small improvement to try. For example, agree to run a shared mobile/backend contract test earlier in CI and measure how many integration failures it catches.

## [Production troubleshooting](../11-Interview-Playbook/16-production-troubleshooting-for-both-jds.md)

**Q. Where do you start when a mobile screen is slow?**

**A.** Capture interaction timing in a release build, separate network, parsing, JS render and UI-thread work, then optimize the measured bottleneck. Confirm data correctness and compare the same device and test flow.

**Q. A 504 error appears during an agent run. Do you immediately retry?**

**A.** Find which deadline expired. Retry a bounded safe operation where appropriate. Resolve the state of uncertain writes first and preserve the run ID.

**Q. What numbers do you report after a fix?**

**A.** Compare p50/p95 latency, throughput, errors and resource use at matched workload and environment. For mobile, include startup, frame time and crash-free sessions. For AI, include grounded quality, cost and tool success.

**Q. When would you use a queue for an agent API?**

**A.** When execution must survive HTTP disconnects or exceeds the request budget. Return an authorized run ID, persist state and support replayable progress and cancellation.
