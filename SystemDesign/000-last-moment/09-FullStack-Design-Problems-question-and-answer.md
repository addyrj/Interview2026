# Fullstack Design Problems Q&A

## Important scenario Q&A

**Q. Chat users see sent messages before reconnect and duplicates afterward. How do you reconcile the feed?**

**A.** Use client operation IDs and authoritative server IDs. Reconcile optimistic entries with acknowledgments, then resume from a cursor or rebuild a snapshot.

## [P01. WhatsApp — Mobile App + Web + Backend (End-to-End Design)](../09-FullStack-Design-Problems/P01-WhatsApp-Mobile-Web-Backend.md)

**Q1. How do you guarantee a message is delivered exactly once to the user?**

**A.** The network can only give at-least-once delivery, so you make the effect exactly-once with idempotency. The sender assigns a client message ID and stores it in a durable outbox, retrying until the server ACKs. The server dedupes by (sender device, message ID), persists to the recipient device inboxes before ACKing, and delivers repeatedly until the recipient ACKs. The recipient inserts with the message ID as primary key (insert-or-ignore), so duplicates never show. Receipts are monotonic (never downgrade read to delivered).

**Q2. How are messages ordered?**

**A.** Per-chat ordering uses server-assigned timestamps or sequence numbers when the server accepts each message, not device clocks. Clients sort by server sequence, with the client timestamp as a fallback for local pending messages. If a gap in sequence is detected, the client syncs missing messages. Global ordering across chats isn't needed. In groups, the server's accept order defines the canonical order, and concurrent sends are ordered by arrival.

**Q3. What happens when the recipient is offline for three days?**

**A.** The message stays in the recipient device's durable inbox on the server (store-and-forward), with a retention TTL of around 30 days. A push notification via FCM/APNs wakes or alerts the device, and multiple messages collapse into one notification per chat. When the device reconnects, it authenticates, drains the inbox in order and ACKs. The server then deletes those entries and sends delivered receipts to senders. If the TTL expires undelivered, the message is dropped and the sender keeps a single ✓.

**Q4. How does WhatsApp Web work without the phone being online (multi-device)?**

**A.** Each companion device (web, desktop) has its own identity keys and is linked by scanning a QR code with the phone, which signs it into the account's device list. Contacts' clients fetch the user's device list and encrypt each message separately for every device (and senders also encrypt for their own other devices, to sync sent messages). The server routes each envelope to each device's inbox independently, so the web client receives messages directly over its own WebSocket. History is transferred from the phone once at link time, encrypted.

**Q5. How do you scale millions of persistent connections?**

**A.** Use dedicated connection gateway servers optimized for many idle sockets (Erlang, Go or tuned Node with epoll), behind L4 load balancers, with lightweight heartbeats. A session registry (Redis or a distributed map) records which gateway holds each device, refreshed by heartbeats. Routers forward via pub/sub or direct RPC to the right gateway, and offline devices get inbox storage plus push. Gateways scale horizontally across regions near users. Clients reconnect with backoff and jitter to avoid storms after gateway restarts, and you drain connections gracefully during deploys.

## [P02. Instagram — Feed + Stories + Reels (End-to-End Design)](../09-FullStack-Design-Problems/P02-Instagram-Feed-Stories-Reels.md)

**Q1. How would you make Reels start instantly?**

**A.** Return a page of ranked reels with HLS manifests, MP4 fallbacks, a first-frame image and a blurhash. On the client, keep a small player pool (previous, current, next): the next reel is preloaded and buffered for its first second or so while paused, the current one plays, and others are released to save memory. Show the first-frame image immediately and swap to video when ready. Start adaptive bitrate at a lower rendition on cellular for a fast first frame, adapt preload depth to the network (more on Wi-Fi, less on data saver), and serve video from a nearby CDN with segments cached at the edge.

**Q2. How do you implement story seen state at scale?**

**A.** Stories for an owner are time-ordered and expire in 24 hours, so per viewer you only need the timestamp of the latest story seen per owner, not a row per story. The client marks seen locally for an instant UI and batches updates. The server keeps `seen:{viewer}` as a hash of owner → last_seen_ts (updated only if greater). The tray computes "has unseen" by comparing it with each owner's latest story timestamp. The owner's "Seen by" list is written asynchronously via a stream to a story_views store with TTL.

**Q3. How is the home feed generated for users who follow celebrities?**

**A.** With a hybrid fan-out. Posts from normal accounts are fanned out on write into followers' feed caches. Posts from accounts with huge follower counts aren't fanned out; they're fetched at read time from those celebrities' recent posts and merged. The merged candidates, plus recommended and suggested content, go through ML ranking (predicted engagement, recency, relationship strength), already-seen posts are filtered, ads are inserted, and the result is returned as a cursor page with sized media URLs.

**Q4. How do you handle video autoplay in the feed efficiently?**

**A.** Track viewability and play only the single most-visible video item (for example ≥ 60% visible), muted by default, pausing others immediately as they scroll out. Reuse one or two player instances instead of creating a player per cell. Show poster images and blurhash before playback. Prefetch only the first segment of the next video when on Wi-Fi. Respect data saver and the OS low-power mode by disabling autoplay. Release players when the screen is blurred or the app is backgrounded.

**Q5. How do you keep data usage reasonable for Indian users on prepaid plans?**

**A.** Use network-aware policies: detect cellular generation or data-saver settings and request lower-resolution images and lower video renditions, reduce preload depth (next one reel only), disable feed video autoplay on cellular if the user chooses, and use efficient codecs and formats (HEVC/AV1 where supported, AVIF/WebP images). Cache aggressively on disk to avoid re-downloads, prefetch heavier content only on Wi-Fi, expose a "Data saver" toggle, and measure bytes per session as a product metric.

## [P03. Uber/Ola — Rider App + Driver App + Backend (End-to-End Design)](../09-FullStack-Design-Problems/P03-Uber-Ola-Rider-Driver-Backend.md)

**Q1. How do you find nearby drivers quickly?**

**A.** Maintain an in-memory geo index updated on every driver location ping. Map the position to a hexagonal H3 cell (or geohash) and keep per-cell sets of available drivers by vehicle type, plus each driver's last position with a short TTL so stale drivers disappear. For a pickup, compute its cell and the surrounding k-ring cells, union the sets, then rank candidates by road-network ETA (not straight-line distance) along with acceptance rate, heading and fairness. Expand rings over time if no one accepts. Persist the location stream to Kafka for analytics and trip reconstruction.

**Q2. How do you prevent a driver from being assigned two rides?**

**A.** Offer to one driver at a time with a per-driver lock in Redis (SET NX with a TTL equal to the offer window), so concurrent dispatchers can't offer the same driver. On accept, run a database transaction that transitions the trip from REQUESTED to DRIVER_ASSIGNED only if it's still REQUESTED (conditional update or version check) and the driver from AVAILABLE to BUSY. Idempotency keys handle repeated taps, and a lost race returns 409. Locks expire automatically if a dispatcher crashes.

**Q3. How does the driver app keep working in the background on Android?**

**A.** When online, it runs a foreground service of type location with a persistent notification, requests background location permission, adapts GPS frequency to trip state, and batches uploads over a persistent connection. Ride offers arrive over the socket, with FCM high-priority data messages as backup to show a full-screen, ringing notification even if the app is backgrounded. It guides drivers to disable OEM battery optimizations, persists trip state locally, and detects location gaps to alert the driver and ops.

**Q4. What happens if the driver loses connectivity during a trip?**

**A.** The trip continues. The driver app keeps collecting GPS points locally and queues state actions with idempotency keys. The server keeps the trip IN_PROGRESS and the rider sees "Driver location updating". On reconnect, the app uploads the buffered points (the server reconstructs the route for fare calculation) and replays queued actions like ending the trip. The server validates them against the state machine. If ending happened offline, the fare is computed from the reconstructed route or an estimate per policy, with payment processed afterwards.

**Q5. How do surge pricing and fare quotes work?**

**A.** A pricing service periodically (around every minute) computes a demand-to-supply ratio per H3 cell from open requests, app opens and available drivers, smooths it, and maps it to a capped surge multiplier. A quote request computes route distance and time via the routing engine and applies base, per-km and per-minute rates, fees and the cell's surge, then returns a signed quote valid for a few minutes. Requesting a ride references the quote ID so the rider pays the price they saw, with adjustments only for route changes or waiting time per policy.

## [P04. Swiggy/Zomato — Customer App + Restaurant Panel + Delivery App (End-to-End Design)](../09-FullStack-Design-Problems/P04-Swiggy-Zomato-Customer-Restaurant-Delivery.md)

**Q1. How do you make sure restaurants never miss orders?**

**A.** Use multiple escalating channels. A persistent socket on the restaurant tablet triggers a loud, looping alert with keep-awake until acknowledged. High-priority push serves as backup if the socket is down. If not accepted within about a minute, an automated IVR call goes to the restaurant, then an alert to the ops team. After a deadline, the order is auto-cancelled with an instant refund to protect the customer. Actions from the tablet are queued locally with idempotency keys to survive flaky Wi-Fi, and acceptance rates and latencies are monitored per restaurant.

**Q2. When should you assign a delivery partner to an order?**

**A.** Just in time: assign so the rider arrives about when the food is ready. Compute the predicted ready time (an ML prep-time model using restaurant history, item complexity and current kitchen load) minus the predicted rider travel time from nearby supply and a small buffer, and schedule assignment then, re-planning if the restaurant updates prep time. Too early wastes riders' paid time and clogs restaurants; too late makes food wait and breaks ETAs. Batch compatible orders when routes and promises allow, and during scarcity widen the radius and adjust incentives.

**Q3. How do you keep menus accurate so customers don't order unavailable items?**

**A.** Restaurants toggle item or variant availability in their app, which writes to the catalog and emits an event that invalidates menu caches, so customer-facing menu APIs reflect changes within seconds. Clients refetch menus on screen focus and use short cache TTLs for availability. The authoritative check happens server-side at cart repricing and checkout: unavailable items are blocked before payment. If an item becomes unavailable after the order is placed, the restaurant marks it, the customer is notified and offered alternatives, and a partial refund is issued automatically.

**Q4. How do you handle payments and refunds reliably?**

**A.** Create the order and payment with idempotency keys and set the order to PAYMENT_PENDING. The client completes UPI or card flows via the PSP, but the order becomes PLACED only after a verified PSP webhook or server-side status check. Pending and timeout states are polled and reconciled, so a payment that eventually succeeds still places the order or is auto-refunded. Refunds (full or partial) are idempotent API calls tied to order events, and daily reconciliation against PSP settlement reports catches mismatches. Store money as integer paise and generate GST invoices.

**Q5. How do you handle a sudden spike, like heavy rain in Bengaluru at dinner time?**

**A.** Demand rises while rider supply drops. Pre-scale stateless services and caches, and protect core paths with rate limiting and load shedding (non-critical widgets off). Adjust the marketplace: surge delivery fees and rider incentives, a temporarily shrunk serviceability radius for far restaurants, batching more orders per rider, realistic ETAs shown as "high demand", and restaurants pausing via busy mode. Monitor order-to-rider ratios per zone in real time and communicate proactively to customers, using feature flags to toggle these modes instantly.

## [P05. Google Docs — Collaborative Editor (End-to-End Design)](../09-FullStack-Design-Problems/P05-Google-Docs-Collaborative-Editor.md)

**Q1. How do OT and CRDTs differ, and which would you pick?**

**A.** OT represents edits as position-based operations and relies on a central server to order them and transform concurrent operations against each other so that intent is preserved. It's compact and well-proven (Google Docs), but needs a central authority and complex transform functions for rich-text structures. CRDTs assign unique IDs to elements so concurrent operations commute and merge deterministically on every replica without central transformation, which enables offline-first and peer-to-peer at the cost of metadata overhead and harder invariant enforcement. Pick OT for a centralized product with strict control; pick CRDTs (Yjs, Automerge) for offline-heavy or local-first apps and faster development with existing libraries.

**Q2. How do you scale collaboration servers?**

**A.** Keep each document's live session on one authoritative server process, so ordering and merging happen in one place, by routing connections by document ID (consistent hashing at the load balancer or a session registry). Shard documents across many servers. Persist ops or updates to an append-only log and snapshot periodically, so a server can crash and another can reload the document quickly. Use pub/sub for cross-instance notifications, and rebalance hot documents. Presence is held in memory and is ephemeral.

**Q3. How does offline editing work?**

**A.** The client persists document state and unsent changes locally (IndexedDB or SQLite) and keeps editing optimistically. On reconnect, CRDT clients exchange state vectors and send only the missing updates, which merge automatically. OT clients send buffered ops based on their last known revision, and the server transforms them against everything that happened meanwhile (the client also transforms incoming ops against its pending ones). The UI shows offline status, and long offline periods may produce surprising merges, so version history allows recovery.

**Q4. How do comments stay attached to the right text?**

**A.** Anchor comments to positions that move with edits: relative positions tied to element IDs (CRDT), or marks or decorations in the document model that are transformed with each operation (OT). When text is inserted before the range, the anchor shifts. When the anchored text is edited, the range adapts, and if it's deleted entirely the comment becomes orphaned with the original quoted text retained. Comment threads live in a separate service with their own permissions and notifications.

**Q5. How do you enforce permissions in a real-time editor?**

**A.** Authenticate the WebSocket connection with a short-lived token and look up the user's role for the document before joining the session. Enforce the role on every incoming message: viewers can't send edits, commenters can only send comment and suggestion ops, editors can edit. When permissions change (unshared or downgraded), push the change to the collaboration server to downgrade or close live sessions immediately. Serve snapshots and exports through authorized, short-lived URLs, and audit-log sharing changes and access.

## [P06. Search Autocomplete / Typeahead (End-to-End Design)](../09-FullStack-Design-Problems/P06-Search-Autocomplete-Typeahead.md)

**Q1. How do you keep autocomplete under 100 ms at high QPS?**

**A.** Keep the hot path entirely in memory: a prebuilt prefix structure (trie, radix tree or FST) storing the top-k suggestions per node, so a lookup is O(prefix length) with no subtree scan or database call. Replicate stateless suggest servers per region, cache popular short prefixes at the CDN and edge (keyed by prefix, city and language, without user data), apply only lightweight personalization at request time, and debounce, cache and cancel on the client to cut request volume. Build indexes offline and hot-swap them.

**Q2. How do you prevent out-of-order suggestions on the client?**

**A.** Cancel the previous in-flight request whenever the input changes (AbortController), and/or tag each response with the prefix it was for and ignore responses that don't match the current input. Debouncing reduces the number of requests, and a local cache gives immediate results for previously seen prefixes. Libraries like React Query handle this when the prefix is part of the query key. Never render results for an older prefix after a newer one.

**Q3. How do you update suggestions with trending queries?**

**A.** Run two layers. A batch pipeline (hourly or daily) aggregates normalized query logs with decay into popularity scores and rebuilds the main index. A streaming job (Flink or Kafka Streams) detects sudden spikes over short windows (15–60 minutes) per region and maintains a small trending index merged at query time with a boost. Moderation filters both layers. Swap indexes atomically, and keep previous versions for quick rollback.

**Q4. How would you handle Indian languages and Hinglish?**

**A.** Normalize input (Unicode NFC, lowercase, common spelling variants), detect the script, and index suggestions in both Latin transliteration and native scripts with transliteration mappings (dictionary plus ML), so "paneer" matches "पनीर". Add fuzzy matching tuned for common misspellings, synonyms and colloquial terms, and per-language ranking data. Show results in the user's preferred language. Build training data from query reformulations (users correcting themselves) to improve spelling correction.

**Q5. Trie vs Elasticsearch for autocomplete?**

**A.** A custom in-memory trie or FST with precomputed top-k per node gives the lowest, most predictable latency for query completions at huge QPS, but requires an offline build pipeline and custom ranking logic. Elasticsearch (completion suggester, `search_as_you_type`, edge n-grams) is quicker to build and great for entity suggestions with filters (geo, open now), fuzzy matching and frequent updates, but adds cluster latency and cost under very high QPS. Many systems combine both: an in-memory index for popular queries and Elasticsearch for entity lookups.

## [P07. YouTube — Video Player + Upload (End-to-End Design)](../09-FullStack-Design-Problems/P07-YouTube-Video-Player-Upload.md)

**Q1. How does adaptive bitrate streaming work?**

**A.** The video is transcoded into multiple renditions (resolutions and bitrates) and split into short segments, with an HLS or DASH manifest listing them. The player downloads segments sequentially and, before each one, picks a rendition based on measured throughput (a moving average of recent downloads) and buffer health, preferring the highest quality it can sustain without stalling. It drops quickly when the buffer is low and climbs gradually when healthy, caps quality at screen size and user preferences, and starts at a modest rendition for a fast first frame.

**Q2. How do you make video processing fast for creators?**

**A.** Split the source into GOP-aligned chunks and transcode chunks and renditions in parallel across an autoscaled worker fleet (often spot instances), orchestrated as a DAG with retries. Publish the lowest renditions first so the video is watchable within minutes, then add HD, 4K and efficient codecs (VP9, AV1) later. Run thumbnails, captions and fingerprinting concurrently, and cache intermediate outputs to avoid recomputation. Prioritize popular creators or short videos in queues, and notify creators of each stage.

**Q3. How do you reduce video startup time?**

**A.** Return the manifest URL with the metadata (or even inline the master playlist), preconnect to the CDN, start with a lower rendition and short initial segments, prefetch the init segment and first segment (for likely-next videos in feeds), serve from edge or ISP caches close to users, use HTTP/2 or HTTP/3, show a poster or first frame immediately, and avoid blocking playback on non-critical calls like ads, recommendations or comments. Measure startup time as a QoE metric per network type.

**Q4. How would you design offline downloads?**

**A.** Let the user choose a quality with a size estimate, then download the manifest, segments and captions via a background-capable downloader (Android WorkManager or ExoPlayer DownloadManager, iOS AVAssetDownloadTask) with resume support and Wi-Fi-only options. Store them encrypted in the app sandbox. For protected content, acquire offline DRM licenses with expiry that need periodic online renewal, and enforce download limits per account. Track storage usage, allow deletion and auto-cleanup, and sync watch progress when back online.

**Q5. How are views counted accurately at scale?**

**A.** Clients send playback events (start, heartbeats, quartiles) with session IDs to an ingestion pipeline (Kafka). Streaming jobs dedupe, apply validity rules (minimum watch time, one view per session or time window) and filter fraud (bot patterns, abnormal IP or device rates, refresh spam). Real-time counters are approximate and are finalized by batch reconciliation. Public counts may be delayed or frozen during validation, while creator analytics come from the same validated stream aggregated in an OLAP store.

## [P08. Amazon/Flipkart — Product Page + Cart + Checkout (End-to-End Design)](../09-FullStack-Design-Problems/P08-Amazon-Flipkart-Product-Page-Cart-Checkout.md)

**Q1. How would you render a product page for speed and SEO when price and stock change constantly?**

**A.** Separate content by volatility. Serve the stable parts (title, images, specs, description) via SSG or ISR from a CDN with on-demand revalidation when the catalog changes, which gives fast LCP and full SEO with JSON-LD structured data. Fetch volatile and personalized parts (price, offers, stock, pincode-based delivery date, seller, cart count) from a low-latency offer API, streamed into the page via Suspense or loaded client-side, never baked into shared cached HTML. Lazy-load reviews, Q&A and recommendations below the fold, and preload the hero image.

**Q2. How do you prevent overselling during a flash sale?**

**A.** Don't use the relational database as the hot counter. Keep hot SKU stock in Redis and reserve with an atomic script that checks stock and per-user limits and decrements in one step. Winners get a time-limited reservation and their orders are created asynchronously via a queue, while losers see "sold out" immediately. Put a waiting room or queue and rate limits in front to admit traffic at a sustainable rate, and use bot protection. Expire unpaid reservations to release stock, then reconcile Redis counts with database orders after the sale.

**Q3. How do you make "Place order" safe against double clicks and retries?**

**A.** The client sends an idempotency key, generated once per checkout attempt, with the place-order request. The server stores the key with the response and returns the same order for repeated requests instead of creating new ones. Order creation, inventory reservation and payment creation also use the order ID as an idempotency reference with the PSP. Payment confirmation comes from signed PSP webhooks processed idempotently. A failed payment can be retried against the same order, and the UI disables the button and shows progress while waiting.

**Q4. How should carts work across devices and for guests?**

**A.** Make the cart server-side and authoritative, keyed by user ID, or by a guest token stored on the device. Clients keep an optimistic local copy and refetch on focus. Changes are sent as operations (add 1, remove item) so edits from multiple devices combine without lost updates, and a version number detects staleness. On login, merge the guest cart into the user cart, capping quantities by stock and purchase limits. Every read reprices from current offers, coupons and fees and surfaces changes such as price drops, low stock or unavailable items.

**Q5. How do you handle UPI payments that stay "pending"?**

**A.** Treat the PSP's server-side status as authoritative. After the user returns from the UPI app, show a clear "waiting for confirmation" state while polling the backend (or listening via WebSocket) for a few minutes. The backend receives signed PSP webhooks and also polls the PSP's status API for pending payments. If the payment succeeds late, confirm the order and notify the user; if it fails or times out, release the reservation and let the user retry. Daily reconciliation against PSP settlements catches mismatches, and any amount debited without an order is auto-refunded.

## [P09. Notification Center (In-app + Push + Email) (End-to-End Design)](../09-FullStack-Design-Problems/P09-Notification-Center-InApp-Push-Email.md)

**Q1. How do you design a notification system that sends across push, email, SMS and in-app?**

**A.** Producers publish semantic events with idempotency keys to priority-separated queues. A central notification service dedupes, resolves the recipient's profile, devices and locale, checks category-by-channel preferences and legal consent, applies policies (priority, frequency caps, quiet hours, aggregation, channel selection and fallback), renders localized templates (with A/B variants) and enqueues per-channel jobs. Channel workers integrate with providers (FCM/APNs, SES, SMS gateways with DLT templates, the WhatsApp BSP) with per-provider rate limits, retries and dead-letter queues. The in-app inbox is stored per user with real-time fan-out, and delivery and engagement events flow back for tracking and analytics.

**Q2. How do you prevent notification fatigue?**

**A.** Use category-level preferences with easy opt-outs, frequency caps per user, category and channel, quiet hours in the user's timezone, aggregation and digests for social events, and suppression of pushes when the user is actively in the app (show an in-app toast instead). Rank and filter by relevance (only notify for high-predicted-value events), stagger campaigns, and monitor opt-out and uninstall rates as guardrail metrics. LinkedIn's ATC is a reference: a central decision-maker over all notifications.

**Q3. How do you keep unread counts and read state consistent across web and mobile?**

**A.** The server is the source of truth: notifications have `read_at`, and a fast unread counter in Redis is updated transactionally with inserts and read operations and reconciled periodically with the database. Clients show optimistic updates. When a notification is read on any device (including via a push tap carrying the notification ID), the server publishes a read event on the user's real-time channel, so other connected devices update their lists and badges. Disconnected devices refetch the count on foreground, and iOS badges are set from the server count in push payloads.

**Q4. How do you guarantee OTPs and critical alerts arrive quickly?**

**A.** Isolate them on a dedicated high-priority queue and workers with reserved capacity so marketing spikes can't delay them. Bypass quiet hours and caps, use the fastest channel with fallback (push, then SMS within seconds if not delivered, or SMS-first for OTP), and use multiple SMS gateways with health-based routing and DLT-approved templates. Set short TTLs so stale OTPs aren't delivered late, monitor end-to-end latency and delivery rates per provider with alerts, and make sends idempotent to avoid duplicate OTPs.

**Q5. How would you aggregate "X and 5 others liked your post"?**

**A.** Assign a group key per target and action (`post:123:likes`). When a like event arrives, upsert the user's open (unread) notification with that group key, appending the actor and incrementing the count and timestamp instead of creating a new row. The title is re-rendered ("Asha and 5 others…"). Hold pushes for an aggregation window (minutes) so the user gets one push summarizing several likes, and close the group when the user reads it, so new likes start a new notification.

## [P10. Real-Time Admin / Analytics Dashboard (End-to-End Design)](../09-FullStack-Design-Problems/P10-Real-Time-Admin-Analytics-Dashboard.md)

**Q1. Why not run dashboard queries directly on the production database?**

**A.** OLTP databases are row-oriented and tuned for transactional point reads and writes. Large aggregations over millions of rows cause full scans, high CPU and I/O, cache eviction and lock contention that slow customer-facing traffic like checkout. Analytical workloads belong in column-oriented OLAP stores (ClickHouse, Pinot, Druid) or warehouses fed by event streams or CDC. They compress data, scan only needed columns with vectorized execution, support rollups and pre-aggregation, and isolate analytics load from production.

**Q2. How do you keep a live dashboard fresh without overloading the backend?**

**A.** Pre-aggregate in the stream processor into per-minute rollups, so live queries are tiny. Push updates from the server (SSE or WebSocket) every 5–10 seconds per channel or tenant, computed once and fanned out, rather than having every client poll heavy queries. Cache query results briefly (10–30 s) keyed by normalized query and tenant, throttle client re-renders, pause updates for hidden tabs, and apply per-user concurrency limits and query timeouts. Incrementally append new buckets to charts instead of refetching full ranges.

**Q3. How do you render charts and tables with lots of data in the browser?**

**A.** Downsample on the server to roughly the number of horizontal pixels (time bucketing or LTTB), and render with canvas or WebGL libraries (uPlot, ECharts) that handle thousands of points efficiently, updating series incrementally. For tables, use server-side pagination, sorting and filtering, plus a virtualized grid that only renders visible rows and columns. Move heavy transforms (CSV parsing, client aggregations) to Web Workers, lazy-load off-screen widgets, and isolate each widget with error boundaries and skeletons.

**Q4. How do you ensure merchants only see their own data?**

**A.** Enforce row-level security on the server. The tenant or merchant ID comes from the authenticated token (never from client parameters), and every parameterized query template injects the tenant filter. Optionally use database-level row policies or per-tenant views, with role scopes for internal users (region managers see their region). Cache keys include the tenant, exports are scoped and audited, and tests verify isolation. Never allow arbitrary SQL from the client.

**Q5. How do you handle late or duplicate events in real-time metrics?**

**A.** Give each event a unique ID and an event timestamp. In the stream processor, dedupe by ID within a window, use event-time windows with watermarks and an allowed lateness (say, 5 minutes) so late events update the right minute bucket, and emit corrections (upserts) to the OLAP store (ReplacingMergeTree or upsert tables in Pinot). For very late data, rely on periodic batch recomputation from the raw lake to correct historical aggregates. The dashboard labels the latest minute as "provisional".
