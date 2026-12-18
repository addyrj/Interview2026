# Backend Design Problems Q&A

## Important scenario Q&A

**Q. How would you design notification delivery when recipients may be offline?**

**A.** Separate durable messages from delivery attempts. Track status and deduplicate retries. Verify offline catch-up and respect preferences.

## [111. URL Shortener (bit.ly / TinyURL)](../06-Backend-Design-Problems/111-URL-Shortener.md)

**Q1. How would you generate unique short codes at scale?**

**A.** Use a distributed ID source that avoids per-request coordination: a key generation service or counter handing out ID ranges to each app instance, or Snowflake-style IDs. Base62-encode the ID (7 characters cover about 3.5 trillion codes). To avoid enumerable sequential codes, apply a bijective scramble (Feistel or Sqids) before encoding. Alternatives are random codes with a unique constraint and retry on collision, or hashing the URL with collision handling. Custom aliases are checked for uniqueness and reserved words.

**Q2. 301 or 302 for redirects?**

**A.** A 301 (permanent) lets browsers and proxies cache the redirect, which reduces load and latency, but repeat clicks bypass our servers (losing analytics) and changing the destination later is unreliable. A 302 (temporary) means every click reaches us, giving accurate analytics and editable destinations, at the cost of more traffic. Shorteners focused on analytics use 302, or 301 with care for static links.

**Q3. How do you make redirects fast and highly available?**

**A.** A stateless redirect tier behind load balancers, with a Redis cache-aside layer for hot codes (sub-millisecond), negative caching and a Bloom filter for invalid codes, and a key-value store (DynamoDB, Cassandra or sharded Postgres) as the source of truth with replicas. Optionally cache at the CDN edge. Analytics are recorded asynchronously, never in the redirect's critical path. Deploy multi-AZ and multi-region with latency-based DNS for global users.

**Q4. How do you build click analytics without slowing redirects?**

**A.** On each redirect, emit a lightweight event (code, timestamp, country, device, referrer, hashed IP) to a buffer or Kafka asynchronously. Stream processors or batch jobs aggregate per link per minute, hour and day into an OLAP store (ClickHouse, BigQuery, Druid), with HyperLogLog for unique visitors. The stats API reads the aggregates. Accept slight analytics lag in exchange for fast redirects.

**Q5. What abuse problems exist and how do you mitigate them?**

**A.** Shorteners are used to hide phishing and malware links, spam, and redirect chains. Mitigations: check destination URLs against threat intelligence (Google Safe Browsing) at creation and periodically, rate-limit link creation per user, IP and API key, require accounts or CAPTCHA for bulk creation, block redirects to other shorteners (loops), show interstitial warnings for flagged links, provide abuse reporting and quick disabling, and allow only http/https schemes.

## [112. Rate Limiter Design (Distributed)](../06-Backend-Design-Problems/112-Rate-Limiter-Design.md)

**Q1. Design a distributed rate limiter for an API used by millions of users.**

**A.** Enforce at the API gateway (plus edge per-IP limits and service-level business limits). Use configurable rules (key type, algorithm, limits, failure mode) stored in a rules service and cached in gateways. Keep counters in a sharded Redis cluster, updated atomically via Lua scripts (token bucket for API limits, sliding window for security limits), with keys expiring by TTL. Return 429 with Retry-After and RateLimit headers, emit metrics per rule, fail open with local fallback for general limits and fail closed for security limits, keep limiter calls on a tight timeout budget, and use per-region counters for multi-region deployments.

**Q2. How do you keep the limiter from adding latency?**

**A.** Co-locate Redis with the gateways (same AZ or region), evaluate all applicable rules in one Lua call (one round trip), pipeline requests, and use short timeouts. For extremely hot keys, keep a local in-memory token cache synced periodically or use local plus global hybrid limiting (accepting slight overshoot). Cache rules locally rather than fetching them per request. Overhead is typically under 1–2 ms.

**Q3. What happens if Redis goes down?**

**A.** Decide per rule. For general API fairness limits, fail open, allowing traffic, optionally with a conservative per-instance in-memory limiter so you still have some protection. For security-critical limits (login, OTP, payments abuse), fail closed or degrade (CAPTCHA). Protect Redis calls with timeouts and a circuit breaker so a slow limiter doesn't stall the API. Run Redis with replicas and automatic failover.

**Q4. How do you handle rate limiting across multiple regions?**

**A.** Simplest: independent per-region counters, with limits split per region, which gives low latency but lets a client using several regions get more in total. For global limits, replicate counters asynchronously between regions (CRDT-style G-Counters summed per region) and accept temporary overshoot. Strict global synchronous counters add cross-region latency and are rarely worth it. Route each client to a home region when strictness matters.

**Q5. How do you prevent race conditions in the counters?**

**A.** Never read a counter in the app and write it back separately, because concurrent requests on different servers would both pass. Perform the check-and-update atomically on the Redis server: INCR with EXPIRE for fixed windows, a sorted-set ZREMRANGEBYSCORE/ZCARD/ZADD sequence inside MULTI or Lua for sliding logs, or a Lua token bucket. Use the server's clock (`TIME`) inside the script. In Redis Cluster, keep multi-key scripts on one slot using hash tags.

## [113. Authentication Service (Design)](../06-Backend-Design-Problems/113-Authentication-Service.md)

**Q1. Design an authentication service for web and mobile apps with many microservices.**

**A.** A dedicated, stateless auth service behind the gateway, owning users, credentials, identities, sessions and refresh tokens (Postgres), with OTPs, rate limits and revocations in Redis and signing keys in KMS. It supports password, OTP, social OIDC, passkeys and MFA. It issues short-lived JWT access tokens (RS256/ES256 with kid and JWKS) and rotating refresh tokens bound to devices. Services verify tokens locally via JWKS. It publishes auth events for notifications, risk and audit. Add strong protections: hashing, rate limits, bot and credential-stuffing defences, no enumeration, audit logs. Run it multi-AZ with high availability.

**Q2. How do you store passwords securely?**

**A.** Never store plaintext or reversibly encrypted passwords. Use a slow, salted, memory-hard hash: argon2id (preferred), scrypt, or bcrypt with an appropriate cost. Each hash includes a unique salt, optionally with a pepper kept in KMS. Verify in constant time, rehash on login when parameters are upgraded, check new passwords against breached-password lists, enforce a reasonable minimum length (no arbitrary complexity rules), and rate-limit login attempts.

**Q3. How would you implement OTP login securely?**

**A.** Generate a random 6-digit code with a CSPRNG, store only its hash with a short TTL (about 5 minutes) and an attempt counter, and send it through a reliable provider with a fallback. Enforce per-phone, per-IP and per-device rate limits plus CAPTCHA or app attestation for suspicious traffic, and cap verification attempts (e.g. 5) before invalidating the code. Compare in constant time, delete the code after success, monitor for SMS pumping fraud, and bind the resulting session to the device. Prefer stronger MFA (TOTP, passkeys) for high-risk actions because of SIM-swap risks.

**Q4. How do you revoke access immediately when an account is compromised?**

**A.** Revoke all of the user's refresh tokens (and their families) in the DB so no new access tokens can be issued. For live access tokens, maintain a Redis denylist of session IDs or JTIs (or bump a per-user token version checked by services) until those tokens expire, keeping access tokens short-lived (5–15 min). Force password reset or MFA re-enrollment, notify the user, and audit the incident. Services can subscribe to "session revoked" events to clear caches.

**Q5. Should you build your own auth or use a provider?**

**A.** Use a provider (Auth0, Okta, Cognito, Clerk, Firebase, Keycloak) when you want speed, built-in security features, SSO, MFA and compliance, and the cost per user is acceptable. Build your own when you need deep customization (complex India-specific OTP and device-binding flows), very large scale where per-MAU pricing is expensive, data residency or regulatory control, or tight integration. Even then, use proven libraries and standards (OAuth 2.1, OIDC, WebAuthn) and get security reviews. Many teams start with a provider and migrate later.

## [114. Notification System (Design)](../06-Backend-Design-Problems/114-Notification-System.md)

**Q1. Design a notification system for a large consumer app.**

**A.** A central notification service exposes an API or event topic. It validates and deduplicates requests (dedup key), loads preferences, devices and locale, selects channels with fallback rules, renders localized templates, and applies quiet hours, frequency caps and scheduling. It then enqueues to per-channel, per-priority queues. Channel workers call providers (FCM, APNs, SMS, email, WhatsApp) with rate limits, retries with backoff, circuit-breaker failover between providers, and token cleanup. Delivery receipts and opens feed a status store and analytics. An in-app inbox is stored (with a TTL) and pushed live via WebSocket. Campaigns are fanned out in batches at controlled rates.

**Q2. How do you ensure OTP notifications aren't delayed by marketing campaigns?**

**A.** Isolate by priority with bulkheads: separate queues, workers and even provider routes or accounts for critical messages (OTP, security alerts), with reserved capacity. Marketing goes through separate, rate-limited queues that are paused or slowed under load. Monitor per-priority latency SLOs (OTP p99 under 10 s) and alert on breaches.

**Q3. How do you avoid sending duplicate notifications?**

**A.** Producers include a deterministic idempotency or dedup key (`order:9001:delivered`). The notification service records it under a unique constraint and ignores repeats. Queue job IDs are derived from the key plus channel, and workers check status before sending (at-least-once queues still redeliver). Use collapse keys or thread IDs on push to merge rapid updates on the device. Frequency caps add a further guard against spamming.

**Q4. How do you send a campaign to 20 million users without breaking things?**

**A.** Precompute the segment (from a warehouse or DB) and stream user IDs in batches into a campaign queue. Throttle to provider and internal capacity, respecting per-user frequency caps, preferences, quiet hours and time zones (send at local 7 PM). Use separate workers so transactional traffic isn't affected. Monitor delivery and error rates with automatic pause on high failure, spread sends over time with jitter to avoid backend spikes from users opening the app, and track opens and clicks.

**Q5. Push notifications are "best effort". How do you make important notifications reliable?**

**A.** Combine channels. Store the notification in the in-app inbox (the durable source of truth) and show it on next app open. Send push with high priority and an appropriate TTL. If there's no active device token or no delivery confirmation within a window, fall back to SMS or WhatsApp for critical messages. Track delivery receipts where available, keep device tokens fresh (refresh on app start, remove invalid ones), and use deep links with tracking IDs to confirm engagement.

## [115. Chat Application (WhatsApp)](../06-Backend-Design-Problems/115-Chat-Application-WhatsApp.md)

**Q1. How do you deliver a message from user A to user B in real time?**

**A.** Both clients keep persistent connections (WebSocket or MQTT) to gateway servers, and presence in Redis maps each user to their gateway. A sends a message with a client-generated ID. The chat service deduplicates, assigns a per-conversation sequence number, persists it and acks "sent" to A. It looks up B's gateway and pushes the message to B's socket. B's device acks, the service records "delivered" and notifies A, and read receipts follow when B opens the chat. If B is offline, the message waits in B's pending queue and a push notification is sent. On reconnect, B syncs from its last sequence number.

**Q2. How do you guarantee no lost or duplicated messages and correct order?**

**A.** Persist before acknowledging the sender. Senders retry with the same client message ID, which the server deduplicates. The server assigns a monotonically increasing sequence per conversation (a single writer per conversation, or an atomic counter). Recipients ack by sequence, and on reconnect they request messages after their last sequence to fill gaps. Clients sort by sequence and dedupe by message ID. Delivery is at-least-once with idempotent handling at every hop.

**Q3. How would you implement group messaging efficiently?**

**A.** Store each group message once in the conversation log, then fan out notifications. For normal groups (up to about 1,000), deliver to each online member's gateway, and enqueue offline members with pushes. Track per-member read and delivery cursors (last seq) rather than per-message rows, and aggregate receipts. For very large channels, use fan-out on read: members pull from the log by sequence and the server sends only lightweight "new activity" signals. With E2E encryption, use sender keys so the sender encrypts once per message rather than per member.

**Q4. Which database would you use for messages and why?**

**A.** A wide-column store such as Cassandra, ScyllaDB or HBase: massive append-heavy writes, a primary access pattern of "latest N messages in a conversation" (partition by conversation ID plus a time bucket, clustered by sequence descending), linear horizontal scaling and multi-datacenter replication. User profiles and group metadata can live in a relational DB, presence and sessions in Redis, media in object storage behind a CDN, and search in Elasticsearch (if not E2E encrypted).

**Q5. How does end-to-end encryption change the design?**

**A.** Encryption and decryption happen on devices (Signal protocol: X3DH plus Double Ratchet). The server distributes public keys and stores and forwards only ciphertext, so it can't do server-side search, spam scanning of content, or rich push previews. Multi-device requires encrypting per device, or device-linking protocols. Group messages use sender keys. Media is encrypted with per-file keys sent in the message. Backups must be client-encrypted. Metadata (who talks to whom, when) is still visible to the server unless further minimized.

## [116. Instagram Design](../06-Backend-Design-Problems/116-Instagram-Design.md)

**Q1. How would you design Instagram's home feed?**

**A.** A hybrid fan-out. When a regular user posts, a worker pushes the post ID into each active follower's precomputed feed (Redis sorted set or Cassandra), capped in size. Celebrities' posts aren't fanned out but fetched at read time from their recent-posts list. Reading the feed merges the precomputed IDs with followed celebrities' posts, applies a ranking model (affinity, recency, engagement prediction), paginates with a cursor, and hydrates posts and users from caches. Inactive users' feeds are built on demand when they return.

**Q2. How do you handle photo uploads at scale?**

**A.** Clients upload directly to object storage via presigned (multipart) URLs, so app servers never handle the bytes. Upload events trigger async processing workers that validate and scan content, strip EXIF location if required, generate multiple resized variants in modern formats (WebP/AVIF), transcode video to HLS, and compute blurhash placeholders. Processed media is stored under immutable keys and served through a CDN with long cache lifetimes. The post is created only after media is processed, and clients request the right size for their screen.

**Q3. How do you store and count likes for viral posts?**

**A.** Store individual likes as `(post_id, user_id)` rows for correctness and the "did I like this" check. Maintain counts separately and denormalized: increment in Redis (or sharded counters) and flush aggregated deltas to the posts' counter table periodically (write-back). This avoids hot-row lock contention when thousands of likes per second hit one post. Display approximate counts and reconcile periodically from the source rows.

**Q4. How would you shard the data?**

**A.** Shard user-centric data (profile, posts, following lists) by user_id, so a user's posts and profile live together and profile grids are single-shard queries. Use time-sortable IDs that embed the shard ID (Snowflake-style) so any post ID can be routed. Followers lists for celebrities can be huge, so store them in a scalable wide-column store partitioned by user and bucket. Comments and likes are partitioned by post_id. Media lives in object storage, which scales on its own.

**Q5. What consistency guarantees would you provide?**

**A.** Eventual consistency for feeds, counts and explore: a few seconds of delay is fine, and it favours availability and latency. Read-your-writes for the author, so their new post appears immediately on their own profile and feed (client inserts it optimistically, or reads from the primary). Strong checks for privacy and permission decisions (private accounts, blocks), which are evaluated at read time against an authoritative graph and cache.

## [117. Twitter / News Feed System](../06-Backend-Design-Problems/117-Twitter-Feed-System.md)

**Q1. How do you design the home timeline for Twitter?**

**A.** Precompute timelines with fan-out on write. When a user tweets, a fan-out service inserts the tweet ID into each (active) follower's timeline list in an in-memory store (Redis), capped around 800 entries. High-follower accounts are excluded from fan-out, and their recent tweets are merged at read time. Reading the timeline fetches the IDs, merges in celebrity tweets, sorts (Snowflake IDs are time-ordered) or ranks, and hydrates tweet and user objects from caches. Inactive users' timelines are rebuilt on demand.

**Q2. Explain the celebrity problem and how to solve it.**

**A.** A celebrity with 100M followers would need 100M timeline writes per tweet, which creates bursts, delays and wasted work for inactive followers. Solve it with a hybrid approach: no fan-out for accounts above a follower threshold, with their tweets pulled and merged when followers read their timelines (cheap, since there are few celebrities per user). Optionally fan out only to the most active followers, or in deferred batches.

**Q3. How do you generate unique, sortable tweet IDs at scale?**

**A.** Snowflake-style 64-bit IDs: a 41-bit millisecond timestamp, a 10-bit worker or machine ID and a 12-bit per-millisecond sequence. They're generated locally on each worker without coordination, are unique (given unique worker IDs), and are roughly time-sortable, so they double as timeline ordering keys and pagination cursors. Watch for clock skew (refuse to go backwards) and worker ID assignment (via config or ZooKeeper).

**Q4. How would you implement trending topics?**

**A.** Consume the tweet stream with a stream processor. Extract hashtags and entities, and count occurrences per location in sliding time windows using memory-efficient structures (Count-Min Sketch, heavy-hitter top-K). Score terms by acceleration relative to their historical baseline rather than raw volume, filter spam, bot activity and policy-violating terms, and publish the top N per region every minute to a cache served by the trends API.

**Q5. How does search work for a real-time stream of tweets?**

**A.** An ingestion pipeline consumes tweet events and adds them to in-memory inverted index segments within seconds (near real-time), partitioned by time and sharded by tweet ID. Recent partitions stay in fast memory, while older data moves to larger archive indexes. Queries fan out to relevant partitions, each returns top results scored by relevance plus recency plus engagement, and a broker merges them. Deletions and visibility filters are applied at query time.

## [118. E-Commerce Platform (Amazon / Flipkart)](../06-Backend-Design-Problems/118-E-Commerce-Platform.md)

**Q1. How do you prevent overselling inventory?**

**A.** Check and decrement stock atomically at reservation time: a conditional update (`UPDATE ... SET available = available - q WHERE available >= q`) in the inventory DB, or an atomic Redis Lua script for hot flash-sale SKUs. Reserve stock with a TTL when the order is created, and commit the reservation on successful payment or release it on failure or expiry. Never rely on the stock shown on product pages (cached and approximate). Reconcile the Redis and DB counts.

**Q2. Walk through the checkout process across services.**

**A.** The BFF or checkout service re-prices the cart on the server (pricing, coupons, tax, shipping) and checks serviceability. It creates an order in PENDING_PAYMENT with an idempotency key, reserves inventory (TTL), and creates a gateway payment order. The client pays, and the gateway webhook or a server-side verification marks it captured. The order is confirmed, the reservation committed, and OrderConfirmed is emitted to fulfilment and notifications. On failure or timeout, compensations release stock and cancel the order. It's implemented as an orchestrated saga with an outbox, idempotent consumers and reconciliation.

**Q3. How would you design for a flash sale with 1M users trying to buy 10,000 phones at 12:00?**

**A.** Pre-register users and use a virtual waiting room or token admission at the edge to let users in at a controlled rate. Cache and pre-render product pages on the CDN, and keep sale stock in Redis with atomic Lua decrements plus per-user limits and bot protection. Successful reservations go into a queue for asynchronous order creation at a sustainable DB rate, with payment windows and reservation expiry. Autoscale and pre-scale, isolate the sale path (bulkheads) from normal shopping, and degrade non-critical features. Communicate clearly ("you're in queue", "sold out").

**Q4. Which parts need strong consistency and which can be eventual?**

**A.** Strong: inventory reservation and decrement, order creation and state transitions, payment and ledger, coupon redemption limits, and refunds. Eventual: catalog display, search index, displayed prices and stock badges (re-validated at checkout), reviews and ratings aggregates, recommendations, analytics, and seller dashboards. Carts can be eventually consistent with merge semantics.

**Q5. How do you keep search results in sync with catalog, price and stock changes?**

**A.** Treat the catalog, pricing and inventory DBs as sources of truth, and publish change events via the outbox or CDC (Debezium) to Kafka. An indexer service builds denormalized product documents and upserts them into Elasticsearch idempotently. Stock badges may update via partial updates or be filtered at query time from a fast availability cache. For mapping changes, reindex into a new index and swap the alias. Monitor indexing lag, since a few seconds of staleness is acceptable.

## [119. Payment System (Design)](../06-Backend-Design-Problems/119-Payment-System.md)

**Q1. How do you guarantee a customer is never charged twice?**

**A.** Use idempotency at every boundary: a client idempotency key per checkout attempt (the server returns the existing payment on retry), one payment record per order attempt with unique constraints, a provider-side idempotency key or receipt ID when creating gateway orders and refunds, webhook deduplication by event ID, and guarded state transitions (`WHERE status='PENDING'`). On timeouts, query the payment status instead of creating a new payment. Disable double taps in the UI. Reconciliation detects and auto-refunds any duplicates.

**Q2. Why a double-entry ledger?**

**A.** Every money movement is recorded as balanced entries (debits equal credits, summing to zero) in an immutable, append-only log. It gives a complete audit trail, makes balances derivable and verifiable (the sum per transaction must be zero, which catches bugs), supports corrections via reversing entries rather than edits, enables reconciliation with external statements, and maps directly to accounting and financial reporting. Mutable balance columns alone lose history and hide errors.

**Q3. How do you handle a payment where the gateway call timed out?**

**A.** Treat the status as unknown, not failed. Record it as pending or unknown and don't retry by creating a new charge. A status-check worker queries the gateway (by our order ID or receipt) with backoff, and the webhook may arrive later. If captured, proceed. If definitively failed, release inventory and notify. If it succeeds after the order was cancelled, auto-refund or reinstate. The client UI shows "verifying payment" and polls the server.

**Q4. How do you reconcile payments?**

**A.** Daily (and intraday for high volume), ingest gateway or bank settlement reports and compare them against our payments and ledger by transaction IDs and amounts. Categorize mismatches: captured at the gateway but not in our system (missed webhook, so apply the capture), in our system but not at the gateway (investigate or reverse), amount differences, fee or GST discrepancies, and missing settlements. Auto-fix the known categories, alert finance or ops for the rest, and track until resolved. Verify that ledger totals per account match the settlement amounts.

**Q5. How do you stay PCI-DSS compliant and secure?**

**A.** Never let card data touch your servers. Use the PSP's hosted checkout, SDK or iframe fields and card tokenization (mandated by RBI), which shrinks PCI scope dramatically. Use TLS everywhere, verify webhook signatures, restrict and audit access to payment systems, encrypt sensitive data, manage secrets in a vault or KMS, require maker-checker approval for manual adjustments and refunds above thresholds, run fraud detection, and meet RBI rules (data localization, additional factor authentication, failed-transaction reversal timelines).

## [120. File Storage & Sync (Google Drive / Dropbox)](../06-Backend-Design-Problems/120-File-Storage-Google-Drive.md)

**Q1. Why split files into chunks?**

**A.** Chunking enables resumable uploads (retry only the failed chunks), parallel transfer, delta sync (when part of a file changes, only the affected chunks are uploaded, especially with content-defined chunking), deduplication (identical chunks across versions or users are stored once by content hash), and easier integrity verification per chunk. The file version is just an ordered list of chunk hashes.

**Q2. How does sync across devices work?**

**A.** Each change (create, update, move, delete) is committed to the metadata service and appended to a per-namespace change journal with a monotonically increasing sequence. Devices keep a cursor. A notification channel (long-poll, WebSocket or push) tells them changes exist, and they fetch changes since their cursor, then download only the chunks they lack. Offline devices catch up from their cursor when they reconnect, or do a full rescan if the cursor is too old.

**Q3. How do you handle conflicting edits from two offline devices?**

**A.** Commits carry the base version. The metadata service uses optimistic concurrency, so the first commit wins and the second sees a version mismatch. The client then preserves the user's work as a "conflicted copy" file (or offers a merge for supported formats) rather than overwriting. Real-time collaborative documents avoid file-level conflicts by using OT or CRDT co-editing instead of whole-file sync.

**Q4. How would you design storage for exabytes of data cost-effectively?**

**A.** Separate metadata (sharded SQL or distributed DB) from content (object storage). Use content-addressed, deduplicated chunks, with compression where useful. Tier storage by access frequency (hot SSD-backed vs infrequent-access vs archive), use erasure coding instead of 3× replication for cold data, and garbage-collect unreferenced chunks safely and asynchronously. Enforce quotas and keep only limited version history. At very large scale, consider building your own storage, as Dropbox did with Magic Pocket.

**Q5. How do you implement sharing securely?**

**A.** Store ACLs (user, group or link principal with role and optional expiry) in the metadata service, and check permissions on every metadata and download operation, issuing short-lived presigned URLs only after authorization. Share links use unguessable tokens with optional password and expiry, and can be revoked. Permission changes are propagated via the journal so collaborators' clients update. Audit sharing events, support domain restrictions for organizations, and scan files for malware.

## [121. Video Streaming (YouTube / Netflix / Hotstar)](../06-Backend-Design-Problems/121-Video-Streaming-YouTube.md)

**Q1. Walk through what happens when a user uploads a video.**

**A.** The client initiates an upload and gets resumable multipart presigned URLs, then uploads chunks directly to object storage. Completion triggers an event, and a processing workflow validates and probes the file, splits it into GOP-aligned segments, and transcodes them in parallel into a bitrate ladder (multiple resolutions and codecs). It packages them as HLS/DASH segments with playlists, generates thumbnails and captions, applies DRM, and runs copyright and moderation checks. Outputs go to object storage behind a CDN, metadata is set to READY and indexed for search, and the creator is notified.

**Q2. What is adaptive bitrate streaming and why is it essential?**

**A.** The video is encoded at multiple bitrates and resolutions and cut into short segments described by playlists (HLS/DASH). The player continuously measures throughput and buffer level and picks the quality for each next segment, dropping quality when the network degrades (avoiding stalls) and raising it when bandwidth allows. It serves everything from 2G phones to 4K TVs from the same content, and segments cache efficiently on CDNs.

**Q3. How do you deliver video at petabyte-per-day scale?**

**A.** Through CDNs and edge caches close to users, including ISP-embedded caches (Netflix Open Connect, YouTube GGC), with origin shielding and tiered caching. Pre-position popular content during off-peak hours, use multiple CDNs for redundancy and cost, and use efficient codecs (HEVC, VP9, AV1) and per-title encoding to cut bytes. Long cache TTLs on immutable segments. Origin object storage serves only cache misses.

**Q4. How would you count views accurately at scale?**

**A.** Players emit view and heartbeat events (start, watched X seconds) to an ingestion pipeline (Kafka). Stream processing validates them (minimum watch time, deduplication per user and session, bot and fraud filtering) and aggregates counts in windows, then flushes to counter storage in batches. Public counts are eventually consistent and may freeze during validation spikes. Raw events also go to the warehouse for analytics and creator dashboards.

**Q5. What changes for live streaming of a major cricket match?**

**A.** Ingest via RTMP or SRT with redundancy, then real-time transcoding into an ABR ladder and packaging into low-latency HLS or DASH (2–5 s target) with short segments or partial chunks. Use multi-CDN distribution with pre-warmed edges and origin shields, and plan capacity for the 10–20× surges at toss and key moments: pre-scale, load-test with simulated tens of millions of viewers, cap bitrates if needed, and degrade non-critical features. Monitor rebuffering and startup time in real time per CDN and region, and switch traffic between CDNs on issues.

## [122. Search System (Web Search like Google)](../06-Backend-Design-Problems/122-Search-System-Google.md)

**Q1. Describe the main components of a web search engine.**

**A.** A crawler (URL frontier with prioritization and per-host politeness, distributed fetchers, robots.txt compliance, URL and content dedup) feeds a processing pipeline (parsing, language detection, near-duplicate detection, link extraction), which builds a sharded inverted index and computes link-based authority (PageRank). A multi-stage ranking system and a query-serving layer (query understanding, fan-out to index shards with deadlines, merging, re-ranking, snippets, caching) answer queries, with autocomplete and spell correction on the side.

**Q2. How is the index partitioned and queried at scale?**

**A.** Usually by document: each shard holds the full inverted index for a subset of documents, replicated for throughput. A query is sent to every shard in parallel. Each computes a local top-K using cheap scoring, and an aggregator merges results and applies expensive ML re-ranking to the top candidates. Term partitioning reduces per-query fan-out but suffers from hot terms and expensive multi-term intersections across machines. Tail latency is handled with replicas, hedged requests and partial results.

**Q3. How does PageRank work, and is it enough for ranking?**

**A.** PageRank models a random surfer: a page's importance is the probability of landing on it, computed iteratively from inbound links weighted by the linking pages' rank divided by their out-degree, with a damping factor. It measures query-independent authority. Alone it's insufficient. Modern ranking combines query relevance (BM25, term proximity, field matches, semantic and neural matching), freshness, user engagement signals, page quality and spam signals, and personalization, learned with ranking models.

**Q4. How would you make the crawler polite and efficient?**

**A.** Respect robots.txt and crawl-delay, and identify the bot with a user agent and contact URL. Use per-host queues so each domain gets limited concurrency and a minimum delay between fetches. Prioritize URLs by importance and change frequency, normalize and dedupe URLs (with Bloom filters), and detect near-duplicate content (simhash). Avoid crawler traps with path-depth and per-host limits, use conditional GETs (ETag, If-Modified-Since) to skip unchanged pages, and use sitemaps for discovery.

**Q5. How do you keep search results fresh for news?**

**A.** Maintain a separate real-time or incremental index for recently crawled content, fed by high-frequency crawling of news sources, feeds, sitemaps and pings. The query layer merges results from the fresh index and the main (batch-built) index, and the ranking model boosts freshness for time-sensitive queries (detected by query intent and spikes). The main index is rebuilt or merged in batches over time.

## [123. Real-Time IoT Platform](../06-Backend-Design-Problems/123-Real-Time-IoT-Platform.md)

**Q1. Why MQTT for IoT instead of HTTP?**

**A.** MQTT is a lightweight pub/sub protocol over persistent TCP, with tiny headers, which suits constrained CPUs, batteries and bandwidth. The persistent connection lets the server push commands to devices behind NAT. QoS levels allow trading reliability for cost, retained messages and last-will give state and offline detection, and persistent sessions queue messages while a device is briefly offline. HTTP polling would waste power and data, add latency, and can't push to the device.

**Q2. How do you ingest a million messages per second reliably?**

**A.** A horizontally scaled MQTT broker cluster (shared subscriptions for consumers) bridges into a durable streaming backbone (Kafka or Kinesis) partitioned by device ID, preserving per-device order. Independent consumers write to the time-series DB in batches, run stream processing for rules, and archive raw data to S3. Writes are idempotent (device ID plus sequence or timestamp) to absorb QoS 1 duplicates, and downsampling and retention policies control storage.

**Q3. What is a device shadow (digital twin) and why is it useful?**

**A.** A server-side JSON document holding a device's last reported state and the desired state set by apps or users. Apps read it instantly even when the device is offline, desired changes are queued as deltas, and the device syncs when it reconnects, applies them, and reports back. It decouples applications from intermittent device connectivity and provides a consistent view of fleet state.

**Q4. How do you secure millions of IoT devices?**

**A.** Give each device its own identity (X.509 certificate in a secure element) via secure provisioning, with no shared keys. Use mutual TLS for every connection and least-privilege policies per device (publish and subscribe only to its own topics). Rotate and revoke certificates, use signed firmware with secure boot, encrypt data in transit and at rest, monitor for anomalous behaviour (unusual message rates, locations), and segment the network. Treat devices as untrusted inputs and validate payloads.

**Q5. How do you roll out firmware updates safely to a fleet?**

**A.** Use signed, versioned firmware images on S3 or a CDN, and announce updates via a job or command with a download URL and hash. Roll out in stages (canary 1%, then 10%, 50%, 100%), gated by health metrics (crash and reboot rates, connectivity) with automatic pause. Devices verify the signature, use A/B partitions so a failed boot rolls back to the previous image, report status, respect battery and connectivity constraints, and randomize download times to avoid overwhelming the network.

## [124. Food Delivery (Swiggy / Zomato)](../06-Backend-Design-Problems/124-Food-Delivery-Swiggy-Zomato.md)

**Q1. How do you show restaurants that can deliver to a user right now?**

**A.** Index the city with geospatial cells (H3 or geohash), and precompute which restaurants serve each cell, based on delivery radius, zone polygons and business rules. At request time, compute the user's cell, fetch candidate restaurants, filter by open status, current rider supply and surge or rain restrictions, estimate ETAs, and rank by relevance, ETA, rating, offers and ads. Cache the results per cell and time slot for 30–60 seconds, since many nearby users share the same answer.

**Q2. How would you assign delivery partners to orders?**

**A.** Run a dispatcher per zone every few seconds that considers all unassigned orders and nearby candidate riders (geo queries on the latest positions). Compute costs based on predicted rider arrival vs food-ready time, travel distance, batching opportunities with orders the rider already carries, fairness and rider acceptance probability. Solve a matching or optimization problem (min-cost bipartite matching or heuristics), send time-limited offers, and re-dispatch on rejection or timeout. Greedy nearest-rider assignment is simpler but globally worse.

**Q3. How do you handle real-time tracking for hundreds of thousands of active orders?**

**A.** Rider apps send batched GPS updates every 3–5 seconds to a location service, which updates the latest position in Redis GEO (for dispatch) and appends to Kafka (history, analytics, ETA training). For each active order, the update is published to an order channel, and WebSocket or SSE gateways push it to the customer app, which animates the marker smoothly. When the customer app is in the background, only milestone push notifications are sent. Updates are throttled and coalesced under load.

**Q4. What happens if the restaurant doesn't accept an order?**

**A.** The order saga has a timeout. The restaurant is notified via its device app or POS (high-priority push, sound alerts), with escalation via automated IVR call or SMS if unacknowledged. If there's still no acceptance within the SLA (around 3–5 minutes), or the restaurant rejects, the order is auto-cancelled: the payment is refunded or voided (compensation), the customer is notified with alternatives, and restaurant reliability metrics are updated (which affects ranking). All transitions are idempotent and evented.

**Q5. How do you prepare for the dinner peak and events like IPL finals or New Year's Eve?**

**A.** Capacity planning and pre-scaling of the listing, order, dispatch and tracking services. Aggressive caching of listings per cell, city-level isolation so one city's issues don't spread, and queueing non-critical work. Graceful degradation switches (disable recommendations, lower tracking frequency, simplify ranking), rider supply incentives and surge pricing, and serviceability adjustments (rain mode, limiting radius). Payment-provider failover, war-room monitoring of orders per minute per city, and load tests and game days beforehand.

## [125. Ride Sharing (Uber / Ola / Rapido)](../06-Backend-Design-Problems/125-Ride-Sharing-Uber-Ola.md)

**Q1. How do you find nearby available drivers quickly when they're constantly moving?**

**A.** Keep an in-memory geospatial index partitioned by city: discretize locations into cells (H3 hexagons, geohash or S2) and maintain the set of available drivers per cell, updating a driver's cell membership only when it changes (location updates every few seconds). For a pickup, query its cell plus neighbouring rings to get candidates, filter by status and vehicle, then rank by road-network ETA rather than straight-line distance. Redis GEO or in-memory quadtrees are alternatives. A relational distance query per request is too slow.

**Q2. How do you prevent a driver from being assigned two trips at once?**

**A.** Make assignment an atomic compare-and-set on the driver's state (AVAILABLE to ON_TRIP only if still available), together with the trip's state transition (MATCHING to ASSIGNED), in one transaction or via a per-driver lock or a single-writer actor per driver, keyed by driver ID. Offers are sequential or carefully coordinated, and if acceptance races with another assignment or a rider cancellation, the conditional update fails and dispatch continues. All operations are idempotent.

**Q3. How does surge pricing work?**

**A.** For each geographic cell or zone, the system continuously computes demand (ride requests and app opens in a recent window) and supply (available drivers nearby). The ratio maps to a multiplier, smoothed over time and capped (also subject to regulations). The multiplier is applied to fare estimates and locked into the quote for a short TTL so the rider sees a consistent price. Higher prices reduce demand and attract drivers to the area, rebalancing the market. Driver apps show heatmaps.

**Q4. How do you calculate ETAs and fares accurately?**

**A.** Use a routing service over the road graph (OSRM, Valhalla, Google Maps, or in-house) with live traffic and historical speed profiles, plus ML models trained on past trips for corrections (time of day, weather, local patterns). Fare estimates use the predicted route distance and time with the surge multiplier and taxes. Final fares use the actual map-matched GPS trace (distance and time), with checks against GPS spoofing and route manipulation, and upfront-pricing rules where applicable.

**Q5. How would you design the system to stay reliable during peaks and partial failures?**

**A.** Partition by city or region (dispatch, geo index, surge), so failures and load are isolated. Scale location ingestion horizontally on Kafka, and keep trip state in a strongly consistent store with idempotent APIs (request, accept, start, end, pay). Degrade non-critical features (detailed ETAs, recommendations) when dependencies are slow, using cached ETAs and fallbacks. Clients queue events offline with jittered reconnects, and payments are retried asynchronously with reconciliation. Monitor match rate, time-to-match and cancellation rate per city as key SLOs.

## [126. Analytics Platform (Event Analytics / Data Platform)](../06-Backend-Design-Problems/126-Analytics-Platform.md)

**Q1. Design an analytics pipeline for billions of app events per day.**

**A.** Client and server SDKs batch events (with offline queues and retries) to a stateless collector that validates schemas, enriches events (server timestamp, geo) and writes to Kafka partitioned by user or device. From Kafka: a lake loader writes compressed, partitioned Parquet or Iceberg tables to S3 (the raw zone); stream processors compute real-time metrics and alerts and feed a real-time OLAP store (ClickHouse, Druid, Pinot); batch ELT (Spark or dbt) cleans, dedupes, stitches identities, sessionizes and builds modeled fact and dimension tables in a warehouse or lakehouse for BI, funnels, experiments and ML. Invalid events go to a quarantine topic, and governance covers schemas, PII and retention.

**Q2. How do you handle late, duplicate and out-of-order events?**

**A.** Assign each event a unique ID on the client and dedupe in stream state or during batch processing (ReplacingMergeTree, DISTINCT, MERGE). Process by event time, with watermarks and allowed lateness for streaming windows, and reprocess recent batch partitions when late data arrives (e.g. recompute the last 3 days nightly). Store both client and server timestamps to correct clock skew, and design metrics to tolerate small corrections.

**Q3. Data lake vs data warehouse vs real-time OLAP — why all three?**

**A.** The data lake (object storage plus open formats) stores everything cheaply and durably and supports reprocessing, ML and schema evolution. The warehouse or lakehouse provides governed, modeled tables with fast SQL for analysts and BI over large history. Real-time OLAP gives sub-second aggregations on fresh data (minutes old) for live dashboards and user-facing analytics. Each optimizes a different cost, latency and flexibility trade-off. Modern lakehouses (Iceberg or Delta plus Trino or Spark) blur the lake–warehouse line.

**Q4. Why compute revenue from backend data instead of client events?**

**A.** Client events can be lost (offline, app killed, ad blockers), duplicated (retries), spoofed, or have wrong timestamps, so they're unreliable for financial facts. Orders and payments are authoritative in OLTP databases, so ingest them via CDC into fact tables and use them for revenue, GMV and refunds. Client events remain valuable for behavioural analysis (funnels, engagement, attribution) where small inaccuracies are acceptable.

**Q5. How do you ensure privacy and compliance in an analytics platform?**

**A.** Collect minimal data under a governed tracking plan, with no raw PII in event properties (hash or tokenize identifiers where needed). Respect consent (don't track or send without it in regulated regions), encrypt data, apply role-, column- and row-level access controls, set retention policies, and support user deletion requests with tooling that removes or anonymizes a user across the lake and warehouse (table formats with delete support help). Audit access and comply with laws such as India's DPDP Act and GDPR.
