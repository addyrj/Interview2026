# Mobile System Design Q&A

## Important scenario Q&A

**Q. A mobile user edits a record offline while the server changes it. What happens after reconnect?**

**A.** Send the base version with the edit, reconcile using domain rules and surface conflicts where the UI needs a decision. Test restart and replay.

## [M01. Mobile System Design Framework](../08-Mobile-System-Design/M01-Mobile-System-Design-Framework.md)

**Q1. How is mobile system design different from web frontend design?**

**A.** Mobile apps run under OS lifecycle control (backgrounded, suspended, killed), so state must be persisted and work resumed. Networks are unreliable, which makes offline-first storage, retries and sync central. Devices vary widely in CPU, memory and storage, and battery use matters. Push notifications, background execution limits, permissions and deep links are first-class concerns. Releases go through app-store review and old versions persist for years, so APIs must be backward compatible, with force-update and OTA strategies. Web can refresh and deploy instantly; mobile can't.

**Q2. What does a typical mobile app architecture look like?**

**A.** Layers: a UI layer (screens, components, navigation) bound to state via hooks or view models; a domain layer with use-cases; and a data layer using the repository pattern, coordinating local persistence (SQLite or WatermelonDB for entities, MMKV for key-value, Keychain/Keystore for secrets, a file cache for media) with remote sources (REST/GraphQL via a BFF, WebSocket) through a sync engine (outbox, retries, delta pull, conflicts). Platform services cover push, background tasks, location, media, deep links and permissions. Cross-cutting concerns include auth, flags and remote config, analytics, crash reporting, i18n and OTA updates.

**Q3. What requirements would you clarify for a mobile chat app?**

**A.** Supported platforms and minimum OS versions, 1:1 vs group sizes, media types and size limits, offline read and send (queueing), delivery and read receipts, notification behaviour (foreground, background, killed), end-to-end encryption, multi-device sync, history retention and local storage limits, target devices and networks (low-end Android, 2G/3G), performance targets (cold start, scroll fps), battery constraints for keeping connections, and release cadence with backward compatibility.

**Q4. Why make the local database the source of truth?**

**A.** The UI reads from local storage, which is always available, fast and consistent, while the network asynchronously syncs it. That gives instant screens (no spinners on reopen), offline support, a single place for optimistic writes (marked pending and queued), simpler UI logic (observe the DB) and resilience when the app is killed mid-operation, since the queue persists. The costs are sync complexity (delta sync, conflicts, schema migrations) and storage management.

**Q5. How do you handle users on old app versions?**

**A.** Design APIs to be backward compatible: additive changes only, tolerant readers that ignore unknown fields and widget types, server-side defaults, and versioned endpoints for breaking changes. Send the app version with requests so the backend can adapt responses. Use remote config for minimum and recommended versions to drive force or soft update prompts. Use OTA updates for JS-only fixes in React Native. Keep feature flags with safe defaults. Track version adoption and sunset old versions deliberately.

## [M02. How React Native Works (Bridge vs New Architecture — JSI, Fabric, TurboModules)](../08-Mobile-System-Design/M02-How-React-Native-Works-Bridge-JSI-Fabric-TurboModules.md)

**Q1. How does React Native render native UI?**

**A.** React runs in a JS engine (Hermes) and produces a tree of host components (View, Text, Image). In the New Architecture, Fabric commits that tree to an immutable C++ shadow tree, Yoga computes flexbox layout, and the renderer diffs it against the previous tree to produce mount operations that create or update real platform views on the UI thread. Native modules (TurboModules) expose platform APIs. The result is genuine native UI driven by React state, not a WebView.

**Q2. What was wrong with the old bridge?**

**A.** All communication between JS and native went through an asynchronous, batched message queue with JSON serialization. That added copying and serialization overhead, especially for high-frequency events like scroll, gestures and animation and for large payloads. It made synchronous calls and measurements impossible (layout flicker), forced eager initialization of all native modules at startup, offered no type safety across the boundary, and couldn't support concurrent React rendering.

**Q3. Explain JSI, Fabric and TurboModules.**

**A.** JSI is a C++ interface that lets the JS runtime hold references to native (C++) host objects and invoke their methods directly, synchronously or asynchronously, without serialization, and it's engine-agnostic. Fabric is the new renderer built on JSI, with a C++ shadow tree shared across threads, synchronous layout when needed, view flattening and support for React 18+ concurrent features. TurboModules are native modules accessed via JSI, lazily loaded on first use and type-safe through Codegen-generated interfaces from TypeScript specs. Together with bridgeless mode they replace the bridge.

**Q4. Why does a busy JS thread cause jank, and how do you avoid it?**

**A.** In React Native, your component logic, state updates, JS-driven animations and event handlers run on the JS thread. If it's blocked by heavy computation, large JSON parsing, expensive renders or synchronous storage, taps and JS-based animations wait, even though the UI thread could draw. Avoid it by running animations on the UI thread (Reanimated worklets, the native driver), keeping renders cheap (memoization, FlashList), deferring non-urgent work, moving heavy work to native modules or background threads, paginating data, and using fast JSI-based storage like MMKV.

**Q5. When would you write a native module?**

**A.** When you need platform capabilities or performance that JS libraries don't provide: hardware or SDK access (custom Bluetooth devices, payment SDKs, proprietary maps or AR SDKs), heavy computation better done in native or C++ (image processing, encryption), synchronous low-latency access (key-value storage, sensors), or deep OS integration (widgets, background services). Prefer existing community or Expo modules first, then use the Expo Modules API or TurboModules with Codegen for type-safe, lazy, JSI-based modules.

## [M03. Hermes + App Startup Time](../08-Mobile-System-Design/M03-Hermes-App-Startup-Time.md)

**Q1. What is Hermes and why is it faster for app startup?**

**A.** Hermes is Meta's JavaScript engine optimized for React Native. It compiles JavaScript ahead of time into compact bytecode during the build, so at launch the app memory-maps and executes bytecode directly instead of parsing and compiling source on the device. That cuts startup time and memory, and there's no JIT, so memory use is lower and more predictable. It also produces smaller app sizes and uses a concurrent GC (Hades) to reduce pauses. The trade-off is potentially slower peak throughput for long-running compute-heavy JS, which rarely matters for UI apps.

**Q2. How would you reduce the cold start time of a React Native app?**

**A.** Measure first, in release builds on low-end devices, with phase marks. Then make sure Hermes is on and enable inline requires. Lazy-load screens and heavy libraries, and remove top-level side effects. Trim the bundle and dependencies. Defer non-critical SDK initialization (analytics, ads, chat) until after first render. Lazily initialize native SDKs and avoid main-thread disk I/O. Use fast synchronous storage (MMKV) for boot data and parallelize boot requests. Render the first screen from cached data with skeletons, and hide the splash screen when meaningful content is ready. Add Android baseline profiles and track startup percentiles per release.

**Q3. What's the difference between cold, warm and hot start?**

**A.** A cold start launches the app process from scratch: loading native libraries, initializing the runtime, loading and executing the JS bundle and rendering the first screen. It's the slowest and most important to optimize. A warm start happens when the process exists but the activity or UI must be recreated (e.g., after the system destroyed it under memory pressure). A hot start brings an app already in memory back to the foreground, which is the fastest. Measure all three, but budget primarily on cold start.

**Q4. Why can analytics and other SDKs slow startup, and what do you do?**

**A.** Many SDKs initialize eagerly in native application startup or at JS import time. They read config from disk, open network connections, register lifecycle hooks and sometimes do synchronous work on the main thread, adding hundreds of milliseconds before the first frame. Audit startup traces and initialize SDKs lazily (on first use) or after the first screen renders. Batch analytics events captured before init. Choose lighter SDKs and remove unused ones.

**Q5. How do you show content quickly even when the network is slow?**

**A.** Persist server-state caches (React Query persistence or a local DB) and render the last known data immediately on launch, marked as possibly stale, then refresh in the background. Show skeletons for missing pieces rather than blocking spinners. Avoid gating the first screen on network calls such as token refresh (use cached session state and refresh in parallel with timeouts). Prefetch critical data on the previous session's exit or via background fetch where allowed.

## [M04. App Lifecycle + Background Tasks](../08-Mobile-System-Design/M04-App-Lifecycle-Background-Tasks.md)

**Q1. What happens to an app when it goes to the background on iOS vs Android?**

**A.** On iOS the app moves to the background state with a few seconds to finish work (extendable briefly via `beginBackgroundTask`), then is suspended: frozen in memory with no code running. It may be terminated without notice under memory pressure. It can only run in the background via specific mechanisms (background URLSession, BGTaskScheduler, declared modes like location or audio, silent push). On Android, `onPause/onStop` are called and the process stays cached but can be killed anytime. Background work should use WorkManager or foreground services, subject to Doze, standby buckets, Android 12+/14 restrictions and OEM battery killers.

**Q2. How would you make a large video upload reliable when the user leaves the app?**

**A.** Persist an upload job record (file URI, upload session ID, uploaded chunks) in the local DB. Use OS-managed transfers: a background URLSession on iOS (continues while suspended or after termination) and WorkManager on Android (optionally a dataSync foreground service with a progress notification). Upload in resumable chunks to presigned URLs (multipart or tus). On interruption, resume from the last acknowledged chunk. Make the finalize call idempotent, show progress and completion via notifications, and retry with backoff under network constraints.

**Q3. How do you handle process death on Android?**

**A.** Assume the process can be killed whenever the app is backgrounded. Persist important state continuously (drafts, form input, outbox, current screen and params) to fast storage, use the local DB as the data source of truth, and restore the navigation state and inputs on relaunch. Make in-flight operations resumable and idempotent. Test by enabling "Don't keep activities" or killing the process via adb while the app is backgrounded.

**Q4. How would you implement continuous location tracking for a ride app without killing battery?**

**A.** Request foreground and background ("Always") location permission with clear rationale. Run tracking in an Android foreground service (location type) with a persistent notification, and use iOS background location mode. Adapt accuracy and frequency to trip state (high accuracy and every few seconds on an active trip; low frequency or significant-change when idle or offline), use distance filters, batch uploads every 10–15 s over a single connection, buffer locally when offline, stop tracking promptly when the driver goes offline, and monitor battery impact. More in M20.

**Q5. Can you rely on background fetch or silent push for syncing?**

**A.** Not for correctness. iOS background app refresh and silent pushes are scheduled at the OS's discretion, throttled based on usage, battery and Low Power Mode, and don't run if the user force-quit the app. Android periodic work is subject to Doze and standby buckets and OEM killers. Use them as opportunistic optimizations. Guarantee correctness by syncing on app foreground, using user-visible push notifications for important events, server-side retries, and OS-managed transfers for uploads.

## [M05. Local Storage (AsyncStorage, MMKV, SQLite, WatermelonDB, Keychain)](../08-Mobile-System-Design/M05-Local-Storage-AsyncStorage-MMKV-SQLite-WatermelonDB-Keychain.md)

**Q1. Which storage would you use for tokens, settings and chat messages in a React Native app?**

**A.** Tokens and secrets go in Keychain/Keystore via expo-secure-store or react-native-keychain: encrypted, hardware-backed where available, excluded from device-transfer backups with "ThisDeviceOnly", and optionally biometric-gated. Settings and small flags go in MMKV for synchronous, fast reads at startup. Chat messages go in SQLite or WatermelonDB with indexes on chat and time, pagination, transactions and FTS for search, with media as files and paths in the DB.

**Q2. Why is MMKV faster than AsyncStorage?**

**A.** MMKV uses memory-mapped files with an efficient protobuf-based append format, so reads and writes are close to memory speed, and react-native-mmkv calls it synchronously through JSI with no async bridge round trip or JSON serialization. AsyncStorage is asynchronous and historically bridged through native modules backed by SQLite (Android) or files (iOS), adding overhead per call. MMKV also supports encryption and multiple instances. It's still a key-value store, so large structured data belongs in a database.

**Q3. How do you handle local database migrations across app versions?**

**A.** Track a schema version (`PRAGMA user_version` or the library's schema version) and maintain an ordered list of migrations. On startup, apply every migration from the current version to the latest inside a transaction, because users may jump from v1 to v5. Prefer additive changes, backfill data where needed, and test upgrade paths from old versions with real data. For irrecoverable issues, have a fallback that resets the cache tables and resyncs from the server, without losing unsynced outbox data.

**Q4. How do you keep local data secure?**

**A.** Store secrets only in Keychain/Keystore. Encrypt sensitive databases (SQLCipher) and KV stores (MMKV encryption) with keys held in the secure store, and use OS file protection classes. Exclude sensitive files from backups. Avoid logging PII. Wipe user data on logout and account switch. Consider root/jailbreak detection for high-risk apps, and minimize what is stored locally (e.g., no full card numbers). Clear clipboard-sensitive data and screenshots of sensitive screens where required (M15).

**Q5. When would you choose WatermelonDB over plain SQLite?**

**A.** When the app has large, relational datasets (thousands to hundreds of thousands of records) that the UI must observe reactively, such as task lists, CRM data or chat. WatermelonDB provides lazy loading (records instantiated only when needed), observable queries that re-render components on change, a model layer and a built-in pull/push sync protocol, all on SQLite. Plain SQLite (op-sqlite/expo-sqlite) is simpler and more flexible when you want direct SQL control, have smaller datasets, or use another sync solution.

## [M06. Offline-First Architecture](../08-Mobile-System-Design/M06-Offline-First-Architecture.md)

**Q1. What does offline-first mean and how is it different from caching?**

**A.** Offline-first makes the local database the primary source of truth for the UI. All reads come from local storage and writes are applied locally first and queued durably for background sync, so the app is fully usable without connectivity and the network only keeps the local state in sync. Caching (offline-tolerant) stores some responses for faster or occasional offline reads but still treats the server as the primary path and usually blocks writes when offline. Offline-first adds an outbox, a sync engine, conflict handling and sync-state UI.

**Q2. How do you design the write path for offline actions?**

**A.** In a single local transaction, apply the change to the entity (marked pending) and append an outbox record with a unique ID used as the idempotency key, an entity reference, type, payload and sequence. The UI updates optimistically with a pending indicator. A sync engine processes the outbox in order (respecting dependencies) when online, sending requests with idempotency keys. On success it reconciles the server response and removes the item. On transient failure it retries with exponential backoff and jitter. On business errors it marks the item failed, notifies the user and rolls back or offers a fix.

**Q3. How does delta sync work?**

**A.** The server maintains a change log or per-row update sequence (monotonic sequence or updated_at plus id) scoped by user or tenant. The client stores a cursor from its last sync and calls `GET /sync?since=cursor`, receiving created, updated and deleted records (tombstones) plus a new cursor, paginated for large deltas. The client applies changes transactionally, skipping or merging records with unsynced local edits (conflict handling), and saves the new cursor. First-time sync uses a snapshot. Tombstones must be kept long enough for infrequent clients, or those clients must re-bootstrap.

**Q4. What should never be done offline?**

**A.** Operations that require authoritative, real-time server state or external verification: payments and refunds, OTP or 2FA verification, booking scarce inventory (seats, slots, limited stock), placing time-sensitive orders where prices or availability can change, and security changes (password, device binding). For these, preserve the user's input, show a clear "needs internet" state and resume when online, or queue only an intent the server re-validates.

**Q5. What are the hardest parts of offline-first?**

**A.** Conflict resolution when the same data changes on the server and offline devices. Ordering and dependencies within the outbox. Idempotency across retries. Schema migrations on devices with pending unsynced data. Partial sync and storage limits (what subset of data to keep locally). Permission changes (data the user can no longer access must be removed). Large initial bootstrap. Clock skew. Testing combinations of offline and online transitions. Communicating sync state clearly in the UI.

## [M07. Data Sync + Conflict Resolution](../08-Mobile-System-Design/M07-Data-Sync-Conflict-Resolution.md)

**Q1. How do you detect conflicts during sync?**

**A.** Track a version per record (an integer incremented by the server on each change, or an ETag). Clients send the base version they edited from. If it matches the current server version, the change applies and the version increments. If not, another change happened concurrently, which is a conflict. HTTP expresses this with `If-Match` and 412/409 responses. For multi-master or peer-to-peer replication, use version vectors or vector clocks to distinguish concurrent from causally ordered updates. Avoid relying on device timestamps due to clock skew. Use server ordering or hybrid logical clocks.

**Q2. What conflict resolution strategies exist and how do you choose?**

**A.** Last-writer-wins per record or per field (simple, accepts some loss), server-authoritative with domain rules (orders, payments, inventory), 3-way merge of non-overlapping field changes with manual resolution for true clashes (notes, documents), operation-based updates with commutative intents (counters, carts, sets, append-only logs), CRDTs for automatic convergence in collaborative or local-first apps, OT for real-time text with a central server, and user-driven resolution (conflicted copies) for opaque files. Choose per data type based on how harmful losing an update is, which invariants must hold, and how often concurrent edits occur.

**Q3. Why is last-writer-wins with device timestamps risky?**

**A.** Device clocks can be wrong, drift, or be deliberately changed, and time zones or DST mistakes happen. A device with a fast clock would always win, silently discarding newer edits. LWW also inherently loses one of two concurrent changes. Mitigate by using server-assigned ordering, hybrid logical clocks, per-field LWW to reduce the blast radius, or merge/operation-based strategies for important data.

**Q4. How do you handle a delivery app marking an order delivered offline after it was cancelled?**

**A.** The server is authoritative and enforces an order state machine where CANCELLED and DELIVERED are terminal. When the offline update arrives, the server compares it with the current state. Since the order is already cancelled, it rejects with 409 and the current state, or, if there is proof of delivery that predates the cancellation, flags it for operations review. The client rolls back the local status, informs the partner, and stops related queued actions. Idempotency keys prevent duplicates on retries, and stale or duplicate transitions are treated as no-ops.

**Q5. What are CRDTs and when would you use them?**

**A.** Conflict-free Replicated Data Types are data structures (counters, sets, maps, registers, sequences and text) whose merge operation is commutative, associative and idempotent, so replicas that receive the same updates in any order converge to the same state without coordination. Use them for collaborative editing, local-first apps with peer-to-peer or offline-heavy usage, and presence or reactions. The trade-offs are metadata and tombstone overhead, complexity, and difficulty enforcing global invariants (like non-negative stock or unique usernames), which still need server validation.

## [M08. Networking on Mobile (Flaky Network, Retry, Batching)](../08-Mobile-System-Design/M08-Networking-Mobile-Flaky-Network-Retry-Batching.md)

**Q1. How do you design retries for a mobile app?**

**A.** Retry only idempotent requests (GET, PUT, DELETE) or POSTs carrying an idempotency key, and only on retryable failures (network errors, timeouts, 502/503/504, 429 honouring Retry-After). Use exponential backoff with jitter and a cap, with a small attempt limit for user-visible actions and longer schedules for background outbox items. Never retry 4xx validation or auth errors, except a single token refresh on 401. Add a client-side circuit breaker to stop hammering a failing host and show an offline or error state. Jitter prevents synchronized retry storms after outages.

**Q2. Why does batching matter on mobile?**

**A.** Each network burst wakes the cellular radio into a high-power state, which then stays on for a tail period. Many small, spread-out requests keep the radio awake, draining battery and adding wake-up latency. Batching analytics, logs, location points and prefetches into fewer, larger requests lets the radio return to idle, reduces per-request overhead (headers, TLS, round trips) and server load, and improves throughput on high-latency links.

**Q3. How would you make a screen load fast on a high-latency 3G network?**

**A.** Minimize round trips: one aggregated BFF or GraphQL request instead of sequential calls, parallelize the rest over a reused HTTP/2 or HTTP/3 connection, and avoid redirects. Show cached data immediately and refresh in the background. Shrink payloads (only needed fields, compression, device-sized images, pagination). Use a CDN near users, prefetch likely-next data when the network is good, and prioritize user-visible requests over background ones. Use skeletons rather than blocking spinners.

**Q4. What benefits does HTTP/3 (QUIC) bring to mobile apps?**

**A.** QUIC runs over UDP with built-in TLS 1.3. Connection setup is faster (1-RTT, or 0-RTT on resumption), independent streams avoid TCP head-of-line blocking when packets are lost (common on cellular), and connection migration via connection IDs keeps the connection alive when the device switches from Wi-Fi to cellular or changes IP. Loss recovery and congestion control are also better and can evolve in user space. The result is lower tail latency on lossy mobile networks.

**Q5. How do you adapt behaviour to network quality?**

**A.** Detect connection type, cellular generation, whether the connection is metered, and reachability (NetInfo), and combine that with measured latency and throughput of recent requests, since "connected" can still mean lie-fi. On poor or metered networks, reduce image quality, disable video autoplay and preloading, use smaller page sizes, and defer large uploads and backups to Wi-Fi or charging per user settings. Offline, serve cached data and queue writes. Expose a data saver setting and remember the user's preferences.

## [M09. API Design for Mobile (Payload, Versioning, Backward Compatibility)](../08-Mobile-System-Design/M09-API-Design-Mobile-Payload-Versioning-Compatibility.md)

**Q1. Why is backward compatibility more critical for mobile APIs than web APIs?**

**A.** A web frontend is redeployed with the backend and users get the new code on refresh. Mobile apps are installed binaries updated through app stores with review delays, many users update slowly or never (auto-update off, low storage), and older versions persist for months or years. Any breaking API change instantly breaks all those installed versions, and you can't hotfix them. Mobile APIs must therefore evolve additively, version breaking changes, and offer force-update mechanisms.

**Q2. Which API changes are safe vs breaking?**

**A.** Safe changes are additive: new optional response fields, new endpoints, new optional request parameters with defaults, and new enum values or widget types only if clients were built to handle unknowns. Breaking changes: removing or renaming fields, changing types, units or meaning, making optional inputs required, changing error codes or status semantics, altering pagination or ordering behaviour, and changing auth flows without a compatibility period. Breaking changes need a new version and a deprecation window, measured by per-version usage.

**Q3. How would you design the home screen API for a food delivery app?**

**A.** A single BFF endpoint returning the screen as typed sections (banners, cuisines, offers, restaurant lists) with only the fields each card renders. Images come as size-templated CDN URLs with dimensions and blurhash, money as integer paise plus currency, and timestamps in UTC. Aggregation runs internally in parallel with timeouts and returns partial results when non-critical services fail. The endpoint is version-aware (new widget types only for supporting app versions), has cursor-paginated lists for "load more", and caching hints. Old apps skip unknown section types.

**Q4. How do you implement force update safely?**

**A.** Keep `minSupportedVersion` and soft-update thresholds in remote config, fetched at startup with cached values for offline use. Below the minimum, block with an update screen linking to the store (Play in-app updates API on Android). Below the soft threshold, show a dismissible prompt. Add a server-side safety net that returns 426 on critical endpoints for unsupported versions, and make sure the update screen itself works offline. Use force update sparingly, communicate why, and monitor version adoption. For JS-only fixes in React Native, consider OTA updates instead.

**Q5. What is a tolerant reader and why does it matter?**

**A.** A tolerant reader is a client that parses only what it needs and tolerates changes. It ignores unknown fields, provides defaults for missing optional fields, maps unknown enum values to a safe fallback, and logs rather than crashes on unexpected data. It lets the server evolve additively without breaking clients. It must be designed in from version 1, because you can't retrofit tolerance into apps already in users' hands.

## [M10. Push Notifications (FCM + APNs)](../08-Mobile-System-Design/M10-Push-Notifications-FCM-APNs.md)

**Q1. How do push notifications work end to end?**

**A.** The app requests permission and registers with the platform push service (APNs, or FCM which also covers iOS via APNs), receiving a device token. The app sends the token, with user, device, platform, locale and app version, to the backend, which stores it. When an event occurs, the backend's notification service applies preferences, rate limits and templating, then calls the FCM or APNs API with the token and payload. The vendor delivers the message over the OS's persistent connection, and the OS displays it or wakes the app. The backend handles responses, removing invalid tokens.

**Q2. Notification message vs data message — what's the difference?**

**A.** A notification (alert) message contains display fields that the OS renders automatically when the app is backgrounded or killed, which makes it reliable for user-visible alerts. A data message carries key-value data delivered to app code for custom handling (sync, custom UI via Notifee, call invites). On Android, high-priority data messages can wake the app but should lead to user-visible notifications. On iOS, background (silent) pushes are throttled, low priority and not delivered to force-quit apps, so don't depend on them for critical flows. Many apps send both: a notification block plus data for deep linking.

**Q3. How do you manage device tokens correctly?**

**A.** Upsert the token on every app start and on token-refresh callbacks, with last-seen timestamps. Support multiple devices per user. Detach the token on logout so another user on the same device doesn't receive pushes. Delete or disable tokens on invalid-token responses (APNs 410, FCM UNREGISTERED). Prune stale tokens unseen for months. Store platform, app version and locale for targeting and formatting. Keep vendor credentials (APNs .p8 key, FCM service account) in a secrets manager.

**Q4. Design order-status notifications for a food delivery app.**

**A.** Order service events (accepted, picked up, out for delivery, delivered) go to Kafka. A notification service consumes them, dedupes by event ID, checks user preferences, picks channels (push plus in-app, SMS for critical cases), localizes templates and enqueues sends. Push workers call FCM and APNs with high priority, a collapse key per order (latest ETA replaces older ones), a short TTL and a deep link to the tracking screen. They track sent, delivered and opened, and prune bad tokens. iOS Live Activities and Android ongoing notifications show progress. The app always fetches the latest state on open, since push is best-effort.

**Q5. Why shouldn't push be your only delivery mechanism for important information?**

**A.** Push delivery is best-effort: messages can be delayed by Doze or low-power modes, dropped when the device is offline beyond the TTL, collapsed, blocked by revoked permissions or muted channels, or never shown if the token is stale. Critical information (OTP, payment status, order state) must also be available in the app (fetched on open or via sync) and via fallback channels like SMS or email where required. Push should notify, not be the system of record.

## [M11. Deep Linking + Universal Links](../08-Mobile-System-Design/M11-Deep-Linking-Universal-Links.md)

**Q1. What's the difference between custom URL schemes and Universal/App Links?**

**A.** Custom schemes (`myapp://`) are simple to set up but unverified: any app can register the same scheme, which enables hijacking (e.g., intercepting OAuth redirects). They do nothing if the app isn't installed, and they can show "open with" dialogs. Universal Links (iOS) and App Links (Android) use regular HTTPS URLs verified via files hosted on your domain, so only your app can handle them. They open the app when installed and fall back to the website otherwise, and they work across web, email and social. They're the recommended choice, with custom schemes kept for internal or inter-app cases.

**Q2. How do deferred deep links work?**

**A.** When a user without the app taps a smart link, an attribution service records the click (with the Play Install Referrer on Android, or probabilistic matching within iOS privacy limits) and redirects to the app store. After install and first open, the app's SDK queries the service, which matches the install to the click and returns the original link data (route plus parameters like a referral code). The app then navigates there and credits attribution. Match accuracy on iOS is limited by privacy rules (ATT, SKAdNetwork).

**Q3. How do you handle deep links that require login?**

**A.** Parse and validate the link, and if the route requires authentication and the user isn't logged in, persist the pending destination (memory, or MMKV for cold starts), show the login flow, and after successful authentication navigate to the saved destination. Validate it against the route allow-list to avoid open redirects. Build a sensible back stack. Handle cold-start timing by waiting until navigation and auth bootstrap are ready before navigating.

**Q4. What security considerations apply to deep links?**

**A.** Treat all link data as untrusted input. Allow-list routes and validate parameter formats. Never perform state-changing or sensitive actions directly from a link without explicit confirmation and authentication. Never embed tokens or secrets in links. Use verified HTTPS links (Universal/App Links) for OAuth and payment returns instead of custom schemes. Validate URLs before opening them in WebViews. For payment intents like UPI, always verify the final status on the server rather than trusting the returned intent data.

**Q5. Why might a Universal Link open the website instead of the app?**

**A.** The apple-app-site-association file may be invalid, unreachable, redirected or have the wrong content type. The app ID, team ID or path patterns may be wrong, or the associated domains entitlement may be missing. The user may have long-pressed and chosen "Open in Safari" (iOS remembers that). The link may have been typed into Safari's address bar, or be a same-domain navigation. Some in-app browsers don't honour universal links. On Android, App Link verification fails if `assetlinks.json` doesn't match the Play App Signing certificate fingerprint. Debug with OS tools (`pm get-app-links`, the Apple AASA validator) and keep a web fallback with "Open in app".

## [M12. Image Loading + Caching on Mobile](../08-Mobile-System-Design/M12-Image-Loading-Caching-Mobile.md)

**Q1. Design an image loading library for a mobile app.**

**A.** Expose an API like `load(url, targetSize, options) → into(view)` with placeholders, transformations, priority and cancellation. Internally, a two-level cache: a memory LRU of decoded bitmaps sized by bytes (cleared on memory pressure) and a disk LRU of encoded bytes with size limits and TTL or immutable-URL semantics. Deduplicate identical in-flight requests, use a prioritized download queue with limited concurrency, and decode and downsample on background threads to the target size. Bind requests to views to avoid wrong images in recycled cells, cancel when views detach, support prefetching into the disk cache, and record metrics (hit rates, decode time, memory).

**Q2. Why do images cause OOM crashes, and how do you prevent them?**

**A.** A decoded bitmap uses roughly width × height × 4 bytes regardless of the compressed file size, so a 12 MP photo is about 48 MB in memory. Loading several full-size images, especially in lists, exhausts the heap on low-memory devices. Prevent it by requesting appropriately sized images from the CDN, downsampling during decode to the view's pixel size, using memory-efficient configs (RGB_565 or hardware bitmaps), bounding the memory cache by bytes, releasing images for off-screen views, and trimming caches on memory warnings.

**Q3. How do you avoid showing the wrong image in a recycled list cell?**

**A.** Associate each view with the key (URL plus size) it currently needs, set at bind time. When an async load completes, display it only if the view's current key still matches, otherwise just cache it. Cancel or detach the previous request when the cell is rebound, clear or set a placeholder immediately on rebind, and use library features like `recyclingKey` (expo-image) or Glide's lifecycle-aware request clearing.

**Q4. How should caching and invalidation work for images?**

**A.** Use immutable, content-addressed URLs (a new upload gets a new URL or hash) so cached images never need invalidation and can be cached for a long time on CDN, disk and memory. For mutable resources like avatars at fixed URLs, add a version parameter from the API (`?v=12`) or rely on HTTP revalidation (ETag) with a reasonable TTL. Keep the disk cache in the OS caches directory with an LRU size cap, since the OS may purge it, and use the memory cache only for the current session.

**Q5. How do you make image-heavy screens feel fast?**

**A.** Render fixed-size placeholders immediately (BlurHash or dominant colour from the API) to avoid layout shifts. Serve from memory cache without animation when scrolling back. Prefetch the next items and the next screen's hero on press-in. Request correctly sized, modern formats (WebP) from a nearby CDN. Prioritize visible images over prefetches, use progressive or low-res-first loading for large images, limit concurrent downloads, and virtualize lists (FlashList) so only visible cells load.

## [M13. List Performance (FlatList vs FlashList)](../08-Mobile-System-Design/M13-List-Performance-FlatList-vs-FlashList.md)

**Q1. What's the difference between FlatList and FlashList?**

**A.** Both avoid rendering entire lists. FlatList virtualizes: it mounts items within a window around the viewport and unmounts those outside, which creates and destroys component trees on the JS thread while scrolling and can cause blank areas and GC pressure on slow devices. FlashList recycles: it keeps a pool of mounted cells per item type and reuses them by re-rendering with new item props, like RecyclerView and UICollectionView. That greatly reduces JS work and blank cells. Recycling requires care that cells don't retain stale local state, and v1 needs an estimated item size (v2 measures automatically).

**Q2. Your list shows blank areas while scrolling fast. Why, and how do you fix it?**

**A.** The JS thread can't produce new items fast enough. Cells are too expensive to render, renders block the thread, or the virtualization window is too small. Fixes: switch to FlashList (recycling), memoize cells with stable props and renderItem, simplify cell layouts, size images properly and cache them, move heavy computation out of render, avoid re-rendering all rows on state changes (selectors, correct `extraData`), use `getItemLayout` for fixed sizes, tune batch and window sizes, and verify in release mode on a low-end device.

**Q3. How do you prevent all list rows from re-rendering when one item changes?**

**A.** Keep item components memoized with `React.memo` and pass stable, primitive or referentially stable props. Have each row subscribe only to its own slice of state (Zustand or Redux selectors keyed by item ID) instead of passing the whole state through the list. Keep `renderItem` stable with `useCallback`. Pass only the minimal `extraData`. Avoid creating new objects or arrow functions per render for row props. The React Compiler can help automate memoization.

**Q4. How would you build a chat message list?**

**A.** Use an inverted recycled list (FlashList) with newest messages first, client-generated IDs as keys for optimistic messages, and item types for bubble variants (mine, theirs, image, system). Load older messages when reaching the top via cursor pagination from the local DB, maintain the visible content position when prepending, auto-scroll to the bottom only if the user is already near it, use sticky day headers, keep bubbles lightweight, and use properly sized, cached media thumbnails.

**Q5. What are common mistakes with lists in React Native?**

**A.** Rendering long lists with `ScrollView` and `map`. Using index as the key for dynamic data. Inline functions and styles in `renderItem` and cells. Unmemoized heavy cells. Passing the whole app state as `extraData`. Full-size images in thumbnails. Local state in recycled cells that leaks between items. Nested vertical scroll views. Huge `initialNumToRender`. Measuring performance only in debug mode or on high-end iPhones.

## [M14. Mobile Performance (JS Thread vs UI Thread, Memory, Re-renders)](../08-Mobile-System-Design/M14-Mobile-Performance-JS-UI-Thread-Memory-Rerenders.md)

**Q1. How do you find whether jank comes from the JS thread or the UI thread?**

**A.** Use the Perf Monitor or a profiler to look at JS FPS and UI FPS separately during the janky interaction, in a release build on a low-end device. If JS FPS drops while UI FPS stays high, the JS thread is overloaded (re-renders, heavy logic, JS-driven animations). Profile with the React DevTools Profiler and the Hermes sampling profiler. If UI FPS drops, the native side is overloaded (complex view hierarchies, overdraw, image decoding, layout-heavy animations). Use Android Studio/Perfetto or Xcode Instruments. Production metrics (slow and frozen frames per screen) help prioritize.

**Q2. How do you reduce unnecessary re-renders in a React Native app?**

**A.** Colocate state close to where it's used. Subscribe to global stores via fine-grained selectors. Split and memoize context values. Wrap expensive or list-row components in `React.memo` with stable props, using `useCallback`/`useMemo` for callbacks and objects passed to them (or adopt the React Compiler). Compute derived data with memoized selectors instead of effects. Keep fast-changing values (scroll, animation) in shared values or refs rather than React state. Freeze inactive screens. Verify with the Profiler.

**Q3. Why use Reanimated instead of the Animated API with setState?**

**A.** Driving animations through React state or JS-thread Animated updates every frame from the JS thread, so any JS work (renders, network parsing) causes stutter, and gestures lag behind the finger. Reanimated runs animation logic as worklets on the UI thread using shared values, and combines with native gesture recognizers, so animations and gesture-driven UI stay at 60 or 120 fps even when JS is busy. The Animated API with `useNativeDriver: true` also offloads simple transform and opacity animations, but is less flexible.

**Q4. How do you find and fix memory leaks?**

**A.** Reproduce a long session (navigate back and forth, scroll feeds) while monitoring memory in Android Studio Profiler or Xcode Instruments, and take Hermes heap snapshots before and after to compare retained objects. Common causes are unremoved listeners and subscriptions, uncleared intervals, global caches holding screen data or closures, unbounded arrays, oversized images and ever-growing navigation stacks. Fix with cleanup functions in every subscribing effect, bounded LRU caches, image downsampling, and resetting navigation for completed flows. LeakCanary helps for native Android leaks.

**Q5. What's your checklist for a smooth screen on low-end Android?**

**A.** Lean view hierarchy, a recycled list with memoized lightweight cells, properly sized and cached images, selector-based state subscriptions, no heavy work during transitions (defer with InteractionManager), animations and gestures on the UI thread, MMKV for synchronous reads, no console logging in release, native-stack navigation with frozen inactive screens, paginated data from a local DB rather than huge in-memory arrays, and measuring FPS, slow frames and memory in release builds with budgets in CI.

## [M15. Mobile Security (Secure Storage, SSL Pinning, Root/Jailbreak)](../08-Mobile-System-Design/M15-Mobile-Security-Secure-Storage-SSL-Pinning-Root.md)

**Q1. How do you store secrets and sensitive data securely on mobile?**

**A.** Store credentials, tokens and encryption keys only in the platform secure stores: iOS Keychain with an appropriate accessibility class (WhenUnlockedThisDeviceOnly) and Android Keystore (hardware-backed or StrongBox where available), optionally gated by biometrics. Encrypt sensitive local databases with keys from those stores. Exclude sensitive files from backups, never log PII or tokens, and wipe data on logout. Never embed server secrets in the app binary, since it can be decompiled. Keep secrets on the backend and proxy third-party calls.

**Q2. What is SSL pinning and what are its risks?**

**A.** Pinning makes the app trust only specific server public keys or certificates (by hash) instead of any CA-trusted certificate, preventing man-in-the-middle attacks using rogue or compromised CAs or user-installed proxy certificates. Pin SPKI hashes of your key plus at least one backup key. The risks are operational: if certificates or keys rotate without matching pins in shipped apps, all users lose connectivity until they update, and native config can't be OTA-fixed. Mitigate with backup pins, pin expiration dates, coordinated rotation, monitoring of pin failures, and limiting pinning to high-risk apps and endpoints. Determined attackers on rooted devices can bypass pinning, so combine it with server-side controls.

**Q3. Should apps block rooted or jailbroken devices?**

**A.** It depends on risk. Client-side root and jailbreak detection can be bypassed (hooking frameworks), so treat it as one risk signal combined with server-verified attestation (Play Integrity, App Attest), device fingerprinting and behavioural signals. High-risk apps (banking, UPI, trading) often block sensitive actions on compromised devices or require step-up verification, consistent with regulatory expectations. Consumer apps might only increase monitoring or limits. Blocking outright can exclude legitimate users, so explain clearly when you do.

**Q4. How do you stop bots or modified apps from abusing your API?**

**A.** Use app attestation (Play Integrity verdicts, App Attest assertions) bound to server-issued nonces and verify them server-side before sensitive operations (sign-up, login, coupons, payments). Combine with authentication, rate limiting per user, device and IP, device-binding keys stored in the Keystore that sign requests, risk scoring (velocity, emulator signals, ASN reputation), and challenges (OTP, CAPTCHA) for suspicious traffic. Never rely only on API keys in the app, since they are extractable.

**Q5. What should never be in a mobile app bundle?**

**A.** Server-side secrets: database credentials, cloud access keys, payment-gateway secret keys, private signing keys, LLM or SMS provider secret keys, admin endpoints or backdoors, and debug flags that disable security. Hermes bytecode, minified JS, resources and native binaries are all extractable. Keys that must be public (Maps SDK keys, Firebase config, Razorpay key_id, Sentry DSN) should be restricted by package name and signing certificate, bundle ID, referrers and quotas, with privileged operations done by your backend.

## [M16. Mobile Auth (Token Refresh + Biometric Login)](../08-Mobile-System-Design/M16-Mobile-Auth-Token-Refresh-Biometric.md)

**Q1. How would you design OTP login for an Indian consumer app?**

**A.** The client sends the phone number plus app hash and an attestation token. The server rate-limits per phone, device and IP with exponential resend cooldowns, verifies the device, generates a random 6-digit OTP, stores only its HMAC hash with a 5-minute TTL and an attempt counter, and sends it via a DLT-registered SMS template (or WhatsApp). Android auto-reads it with the SMS Retriever API and iOS uses one-time-code autofill. Verification does a constant-time compare, limits attempts and deletes the OTP on success, then issues a session: a short-lived access token, a rotating refresh token and device-key binding. Monitor SMS costs for pumping fraud and block suspicious number ranges.

**Q2. Where should a React Native app store tokens and how do you refresh them?**

**A.** Keep the access token in memory and the refresh token in Keychain/Keystore (expo-secure-store or react-native-keychain) with a this-device-only accessibility class. On app start, read the refresh token and obtain a new access token (ideally with a signature from a device-bound key). On 401, a single-flight refresh shares one in-flight promise across concurrent failures, then retries the queued requests. Rotate refresh tokens on every use with reuse detection. If refresh fails with an auth error, clear the session and route to login, preserving local drafts for the same user.

**Q3. How does biometric login actually work, and what does the server see?**

**A.** Biometric verification happens entirely on the device in secure hardware. The app never receives fingerprint or face data, and the server never does either. The OS releases a protected secret (a refresh token stored with biometric access control) or authorizes the use of a hardware-backed private key after a successful biometric match. The server only sees normal token refreshes or signatures over its challenges. Provide PIN or passcode fallback, invalidate keys when biometric enrollment changes, and use biometrics for convenience and step-up, not as the identity proof at first login.

**Q4. What is device binding and why is it valuable?**

**A.** At login, the app generates a non-exportable key pair in the Secure Enclave or Android Keystore and registers the public key with the server for that session. Sensitive calls (refresh, payments) include a signature over a server nonce, so possession of the specific device is proven. A refresh token stolen via backup, logs or malware can't be used from another device without the private key. UPI apps add SIM binding by sending an SMS from the registered SIM. Device binding also enables "trusted device" UX and per-device revocation.

**Q5. Why must OAuth on mobile use the system browser instead of a WebView?**

**A.** In an embedded WebView the host app can read keystrokes and cookies, so it could capture the user's identity-provider password. Users can't verify the real URL (phishing risk), and they don't benefit from existing browser sessions or password managers. RFC 8252 requires external user agents (ASWebAuthenticationSession, Chrome Custom Tabs) with Authorization Code + PKCE and redirects via claimed HTTPS links or app links. Major providers like Google block sign-in from embedded WebViews.

## [M17. OTA Updates (EAS Update / CodePush)](../08-Mobile-System-Design/M17-OTA-Updates-EAS-Update-CodePush.md)

**Q1. What can and can't be updated over the air in React Native?**

**A.** OTA can update the JavaScript bundle and bundled assets: bug fixes, UI changes, copy, business logic, new screens using existing native modules, and images and fonts in the bundle. It can't change native code (Swift, Kotlin, C++), native dependencies, React Native or Expo SDK versions, permissions and entitlements, the app icon or native splash, deep-link domain config, or anything in the native project. Those require a new store build with a new runtime version.

**Q2. How do you prevent an OTA update from crashing incompatible app binaries?**

**A.** Use runtime versions as a compatibility contract. Each binary is built with a runtime version (ideally a fingerprint hash of the native layer) and updates are published for that runtime only, so they're served only to compatible binaries. Native changes automatically produce a new fingerprint and require a store release. Add pre-publish checks that compare fingerprints, test on a staging channel with release builds, and rely on expo-updates' crash recovery, which falls back to the previous or embedded bundle if a new update fails at launch.

**Q3. How would you roll out an OTA hotfix safely?**

**A.** Publish to a staging channel and verify on internal builds. Then publish to production with a small rollout percentage. Monitor crash-free sessions, errors and key business metrics segmented by update ID, then expand gradually to 100%. Keep a rollback ready (republish the previous update). Apply on next launch by default, and force an immediate reload only for critical fixes. Sign updates so the app verifies authenticity, and keep update checks from blocking startup.

**Q4. Are OTA updates allowed by Apple and Google?**

**A.** Generally yes, for interpreted code like React Native JS bundles, provided updates don't change the app's primary purpose, add significant features that bypass review, or create a storefront or platform for other code. They must also comply with all other policies. Use OTA for bug fixes and incremental improvements, and ship major features through store releases. Downloading executable native code is prohibited. Keep release notes and an audit trail.

**Q5. What are the risks of relying heavily on OTA updates?**

**A.** Compatibility mistakes can crash apps (a JS bundle calling missing native modules) without runtime-version discipline. Bad updates reach users fast without staged rollouts and monitoring. Dependence on the OTA vendor is a risk (CodePush's retirement forced migrations). Security depends on update integrity (use code signing and HTTPS). Policy violations are possible if OTA is used to bypass review, and debugging is harder with multiple JS versions on the same binary. Mitigate with fingerprints, staging channels, gradual rollouts, update-tagged telemetry, signing and clear policies on what goes OTA versus store.

## [M18. App Release, Versioning + Force Update](../08-Mobile-System-Design/M18-App-Release-Versioning-Force-Update.md)

**Q1. How would you set up a release process for a large mobile app?**

**A.** A fixed release train (weekly or bi-weekly) with a scheduled branch cut and code freeze. Main stays releasable, and unfinished features ship dark behind flags. Release branches accept only cherry-picked fixes. QA regression and employee dogfooding run on release builds, then beta tracks (TestFlight, Play testing). Production uses staged rollouts with automated gates on crash-free rate, ANRs, startup time and business metrics, with clear ownership (a release captain) and a documented hotfix path (halt, OTA if JS-only, or expedited native hotfix). Feature flags provide kill switches.

**Q2. How do staged rollouts work on Android and iOS?**

**A.** On Google Play you release the production build to a chosen percentage of users and manually increase it (1%, 5%, 20%, 50%, 100%). You can halt at any point to stop new installs or updates, then ship a fix. On the App Store, phased release automatically ramps auto-updating users over seven days (1%, 2%, 5%, 10%, 20%, 50%, 100%) and can be paused for up to 30 days, while users can still manually download the update. In both cases, watch crash and ANR vitals and key metrics per version before progressing.

**Q3. Version name vs build number — why both?**

**A.** The version name (5.15.0) is the human-readable marketing version that users see, used for release notes, support and semver comparisons for update policies. The build number (versionCode or CFBundleVersion) is a monotonically increasing integer that stores use to order and uniquely identify uploads. Each submission needs a higher build number even for the same version, such as rebuilds and hotfix builds. Both should be sent in telemetry and API headers, compared with semver logic, and auto-managed by CI.

**Q4. When and how do you force users to update?**

**A.** Only when necessary: security vulnerabilities, legal or regulatory requirements, or backend changes that make old versions unworkable. Maintain `minSupportedVersion` and a recommended version in remote config, fetched at startup with cached fallbacks. Show a blocking update screen below the minimum (Play In-App Updates IMMEDIATE on Android, an App Store link on iOS) and a dismissible prompt below the recommended version. Add a server-side 426 safety net on critical endpoints, communicate the reason, and track version adoption to set thresholds without stranding many users.

**Q5. A crash spike appears at 10% rollout. What do you do?**

**A.** Halt the Play rollout or pause the phased release immediately, and turn off the suspected feature via its flag if possible. Triage with crash reports (stack traces, devices, OS versions, update ID) and identify whether it's JS-only (fix via OTA to that runtime) or native (cut a hotfix build with a bumped patch version and build number, and request expedited review). Verify the fix on beta tracks, resume the rollout with the fixed build, communicate status, and write a post-mortem adding tests or gates to prevent recurrence.

## [M19. Mobile CI/CD (EAS Build, Fastlane, GitHub Actions)](../08-Mobile-System-Design/M19-Mobile-CI-CD-EAS-Build-Fastlane-GitHub-Actions.md)

**Q1. Describe a CI/CD pipeline for a React Native app.**

**A.** On every PR, run install with caching, type-checking, linting and unit and component tests on Linux runners. A fingerprint check decides between a JS-only preview (an OTA update on a PR branch with a QR code for QA) and a native preview build. On merge, produce beta builds and run E2E tests (Maestro or Detox) on emulators and a device-farm subset, then distribute internally (TestFlight, Play internal). On release tags, build signed production binaries via EAS Build or Fastlane on macOS for iOS, submit to stores with staged rollout and monitoring gates, and handle JS hotfixes via OTA channels. Secrets live in CI or EAS, never in the repo.

**Q2. How do you manage code signing in CI?**

**A.** For Android, store the upload keystore and passwords as CI secrets (or EAS-managed credentials) and enroll in Play App Signing so Google holds the app signing key and a lost upload key can be reset. For iOS, use EAS-managed credentials or fastlane match (certificates and profiles in an encrypted repo shared by the team), plus an App Store Connect API key for non-interactive uploads. Profiles must include the needed entitlements (push, associated domains). Rotate credentials, restrict access and never commit signing material.

**Q3. How do you keep mobile CI fast and affordable?**

**A.** Run JS checks and Android builds on Linux runners and reserve expensive macOS runners for iOS builds (or offload to EAS). Cache dependencies and build outputs (npm, Gradle, CocoaPods, ccache). Skip native builds when the fingerprint shows no native changes and use OTA previews instead. Parallelize jobs, run long E2E suites nightly or on merge rather than every PR, keep PR E2E to a smoke subset, and fail fast on cheap checks.

**Q4. What would you E2E test in a food delivery app?**

**A.** Only critical user journeys, against a stable staging backend with test data: OTP login with a test number, location selection, search to restaurant to add items to cart, coupon application, checkout with a sandbox payment, order confirmation and tracking screen, a deep link opening a restaurant, and logout. Add a push notification tap if feasible. Run them on representative Android and iOS versions and popular budget devices via device farms, and keep them deterministic (mock time, stable IDs, retries for flaky waits).

**Q5. What's the role of preview builds and updates?**

**A.** They let QA, designers and PMs try each PR on real devices before merge. For JS-only changes, an OTA update published to a PR branch loads instantly in a development or preview client via QR code. For native changes, an internal-distribution build is produced. This shortens feedback loops, catches UX issues early, and avoids "works in simulator only" surprises, without touching production channels.

## [M20. Location Tracking + Maps](../08-Mobile-System-Design/M20-Location-Tracking-Maps.md)

**Q1. How would you implement battery-efficient location tracking for delivery partners?**

**A.** Use an adaptive state machine: no tracking when offline, balanced accuracy at low frequency when online and idle, high accuracy every few seconds with distance filters during active deliveries, and geofences near pickup and drop to trigger arrival and higher precision. Run it in an Android foreground service and iOS background location mode with clear user-visible indicators. Detect stationary periods to reduce frequency, batch points and upload every 10–15 s, drop low-accuracy points, persist buffers for offline periods, and lower accuracy in low-battery or power-saver modes. Measure battery impact per hour of tracking.

**Q2. How do you show a smooth moving rider marker on the customer's map?**

**A.** The partner app sends positions with bearing and timestamps every few seconds, and the backend filters or snaps them to roads and publishes them on the order's real-time channel. The customer app keeps the last position and, on each new point, animates the marker along the path from old to new over roughly the update interval (interpolation), rotating it by bearing. It never teleports, only re-renders the marker (not the whole map), draws the route polyline once, and if updates stop for too long shows a "location updating" state instead of a stale or wrong position.

**Q3. How should an app request location permissions?**

**A.** Ask at the moment of need with a pre-permission explanation of the benefit. Request foreground ("While using") first, and request background ("Always") only for features that truly need it, as a separate step after foreground is granted, with store-required justifications (Play background location declaration, Apple review). Handle approximate-only grants (offer manual pin adjustment or a temporary precise request), provide fallbacks like manual address or pincode entry when denied, link to Settings for re-enabling, and re-check permissions on app foreground because users can revoke them anytime.

**Q4. How do you handle GPS noise and fraud?**

**A.** On device, drop points with poor reported accuracy, duplicates and mock-provider points (`isMock`). On the server, reject impossible jumps or speeds, smooth with filters (Kalman or simple averaging), and map-match points to the road network. For fraud (fake delivery or attendance), combine mock-location detection, developer-options checks, attestation (Play Integrity), cross-checks with network or cell data and timing patterns, geofenced proof (photos with timestamps, OTP at handover), and anomaly detection, with penalties or manual review.

**Q5. How do you design address capture for Indian deliveries?**

**A.** Use the map pin as the source of truth for coordinates, with the user dragging the map to set it precisely and reverse geocoding only to prefill a suggested address. Collect structured fields: house or flat number, floor, building or society, landmark, area and pincode, plus optional "how to reach" instructions and address labels (Home, Work). Validate pincode serviceability, save multiple addresses, and let delivery partners add corrections or notes that improve future deliveries. Geocoding Indian free-form text is unreliable, so precise pins plus landmarks matter most.

## [M21. Media Upload from Mobile (Chunked + Resumable)](../08-Mobile-System-Design/M21-Media-Upload-Mobile-Chunked-Resumable.md)

**Q1. Design video upload for a mobile app on flaky networks.**

**A.** On the device, trim and transcode to a reasonable resolution and bitrate natively, compute a hash and create a local upload record. The backend validates the request and starts an S3 multipart upload, returning presigned part URLs (5–8 MB parts). The app uploads 2–3 parts in parallel via background-capable transfers, persists each part's ETag, retries failed parts with backoff, and on interruption resumes by listing completed parts. It then calls an idempotent complete endpoint. The server processes asynchronously (scan, transcode to HLS, thumbnails, moderation) and notifies when ready. The UI shows progress and a pending post, offers a Wi-Fi-only option, and a lifecycle rule cleans abandoned uploads.

**Q2. Why use presigned URLs instead of uploading through your API servers?**

**A.** Direct-to-storage uploads offload bandwidth and long-lived connections from application servers to highly scalable object storage. That avoids API timeouts and load-balancer limits for large files, reduces cost and latency (regional endpoints, transfer acceleration), and keeps authorization in your backend (it issues short-lived URLs scoped to a specific key, method and content type). The backend still validates metadata, enforces quotas and processes files after upload via events.

**Q3. How does a resumable upload work after the app is killed?**

**A.** Upload state is persisted in local storage: upload ID, object key, part size and completed part numbers with ETags, or a byte offset for tus. On the next launch or when connectivity returns, the app resumes pending uploads, asks the server or S3 which parts are complete (ListParts, or a HEAD for the tus offset), uploads only the remaining parts with fresh presigned URLs, and completes. Background transfer APIs (iOS background URLSession, Android WorkManager) can continue parts even while the app is suspended. Idempotent initiate and complete calls with a client ID prevent duplicates.

**Q4. Should you compress media on the client? What are the trade-offs?**

**A.** Usually yes. Resizing photos to 1.5–2K pixels and transcoding videos to a sensible bitrate cuts upload size by 5–20×, saving user data, time and storage costs, and improving success rates on weak networks. The trade-offs are CPU and battery on device, processing time before upload (show progress), some quality loss (offer HD options where needed), and device variability (use native encoders). Keep originals only when the product needs them (photo backup, professional sellers) and still process server-side for standardized renditions.

**Q5. How do you secure user uploads?**

**A.** Authenticate initiation and issue short-lived presigned URLs bound to an exact key, content type and size limits. Keep buckets private and serve via signed CDN URLs if content is private. Validate file type by magic bytes server-side, enforce size quotas and rate limits, scan for malware, strip or handle EXIF metadata (GPS privacy), run content moderation for user-generated media, use checksums for integrity, store under unguessable keys, and clean up incomplete uploads with lifecycle rules.

## [M22. Crash Reporting + Analytics (Sentry, Firebase)](../08-Mobile-System-Design/M22-Crash-Reporting-Analytics-Sentry-Firebase.md)

**Q1. How do you set up crash reporting for a React Native app?**

**A.** Integrate an SDK (Sentry or Crashlytics) that captures JS exceptions, native crashes, ANRs and hangs, persists reports immediately and uploads them on the next launch. Tag every event with release, build, OTA update ID, environment, device and OS, plus hashed user IDs and breadcrumbs. Upload symbolication artifacts per build in CI (Hermes source maps, iOS dSYMs, Android R8 mappings and NDK symbols). Scrub PII in `beforeSend`. Track release health (crash-free users and sessions, ANR rate), alert on new or regressed issues, route them to owners and gate rollouts on these metrics.

**Q2. What's an ANR and how do you reduce it?**

**A.** An ANR (Application Not Responding) occurs on Android when the main thread is blocked long enough that the app can't respond to input (about 5 s for input dispatch) or a broadcast receiver or service doesn't finish in time. Causes include disk or network I/O on the main thread, heavy synchronous native work, lock contention, slow SDK initialization at startup and huge layouts. Reduce them by moving I/O and heavy work to background threads, lazy-initializing SDKs, avoiding synchronous main-thread storage on large data, profiling with StrictMode and Perfetto, and monitoring ANR clusters in Play vitals and your crash tool.

**Q3. How do you design product analytics events?**

**A.** Define a tracking plan as a typed schema shared across platforms, with consistent `object_action` event names, well-defined properties (IDs, amounts in minor units, source, position, experiment variant) and global context (app version, platform, locale, network). Use an anonymous ID merged with the user ID after login. Never include PII. Govern changes like API changes (reviews, versioning) and validate events server-side against the schema. Batch, persist and dedupe events, and design dashboards for funnels, retention and experiment analysis.

**Q4. How do you avoid analytics hurting performance or battery?**

**A.** Buffer events in memory, persist them to fast storage, and flush in batches on time or size thresholds and when backgrounded rather than per event. Compress payloads and piggyback on existing network activity where possible. Sample or aggregate high-frequency events like impressions and scrolls. Initialize SDKs lazily after the first screen, limit the number of third-party SDKs, and cap offline queue sizes. Provide a remote kill switch for misbehaving SDKs.

**Q5. What privacy obligations apply to mobile telemetry?**

**A.** Collect only what you need for stated purposes, obtain consent where required (DPDP Act in India, GDPR in the EU), and respect platform rules (iOS App Tracking Transparency for IDFA and cross-app tracking, App Store privacy labels, Play Data safety declarations). Exclude PII from events and crash reports, hash identifiers, mask session replays, set retention limits and support user deletion requests across vendors. Disclose third-party SDKs and their data use, and allow opt-out where applicable.
