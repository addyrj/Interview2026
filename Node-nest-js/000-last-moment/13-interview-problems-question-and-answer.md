# Interview Problems Q&A

## Important scenario Q&A

**Q. How would you explain a production Node failure you solved?**

**A.** State the first signal, compare two likely causes with measurements, describe your change and report before-and-after evidence.

## [273. Build REST API from Scratch](../13-interview-problems/273-build-rest-api-from-scratch.md)

**Q1. What's the difference between PUT and PATCH?**

**A.** PUT replaces the ENTIRE resource — any field not included in the request body is expected to be removed/reset. It's idempotent (calling it N times produces the same result as once). PATCH applies a PARTIAL update — only the fields included change, others remain untouched. In practice, many APIs use PATCH loosely for partial updates even where PUT would be "more correct," but interviewers expect you to know the semantic difference.

**Q2. What does "idempotent" mean and which HTTP methods are idempotent?**

**A.** An idempotent operation produces the same result no matter how many times it's repeated. GET, PUT, DELETE, and HEAD are idempotent (deleting an already-deleted resource still results in "resource doesn't exist" — same end state). POST is NOT idempotent (calling it twice creates two resources). This matters for retry logic: clients can safely retry idempotent requests on network failure without side effects, but retrying a POST could cause duplicate orders/payments.

**Q3. How would you design pagination for a `GET /products` endpoint?**

**A.** Common approaches: (1) Offset-based: `?page=2&limit=20` — simple but has consistency issues if items are added/removed between page requests. (2) Cursor-based: `?cursor=eyJpZCI6MjB9&limit=20` — more stable under concurrent writes, commonly used by Twitter/Stripe APIs. Always return metadata: `{ data: [...], meta: { total, page, hasMore } }` so clients know whether more pages exist without guessing.

**Q4. How do you handle API versioning, and why does it matter?**

**A.** Common strategies: URL versioning (`/api/v1/products` — most common, easy to understand), header versioning (`Accept: application/vnd.myapp.v2+json`), or query param (`?version=2`). It matters because once mobile apps or third parties integrate with your API, you can't change response shapes without breaking them — versioning lets you introduce v2 while v1 keeps working for clients that haven't migrated yet.

**Q5. What status code should you return for validation errors, and how should the error body be structured?**

**A.** `400 Bad Request` for malformed/invalid client input (missing required fields, wrong types), `422 Unprocessable Entity` for syntactically valid but semantically invalid input (some APIs distinguish this, many just use 400 for both). Error body should be a consistent, machine-parseable shape: `{ error: { code: 'VALIDATION_ERROR', message: '...', details: [...] } }` so frontend code can branch on `error.code` rather than parsing message strings.

**Q. Tricky interview question**

```javascript
// Interviewer: "Should DELETE return 200 or 204? And does it matter?"
app.delete('/products/:id', (req, res) => {
  // ... delete logic ...
  res.status(200).json({ message: 'deleted' }); // vs res.status(204).send();
});
```

**A.** Both are technically valid, but they mean different things. **204 No Content** is the more RESTfully "correct" choice when there's truly nothing meaningful to return — it tells the client "success, don't expect a body." **200 OK** with a body is acceptable when you want to return extra info (e.g. the deleted record for undo functionality, or a confirmation message). The key interview insight: whichever you choose, be CONSISTENT across your API, and never send a 204 with a response body (HTTP spec violation — some clients/proxies will error on this) or a 200 with an empty body (ambiguous — did it work or not?).

## [274. Build Auth System (JWT)](../13-interview-problems/274-build-auth-system-jwt.md)

**Q1. What are the three parts of a JWT and what does each contain?**

**A.** `header.payload.signature`, base64url-encoded and dot-separated. **Header**: algorithm used (e.g. `HS256`) and token type. **Payload**: claims — custom data like `userId`, plus standard claims like `exp` (expiry), `iat` (issued at). **Signature**: HMAC or RSA signature over header+payload using the secret/private key — proves the token wasn't tampered with. Note: payload is only base64-ENCODED, not encrypted — anyone can decode and read it (never put passwords/secrets in the payload).

**Q2. Why use both an access token and a refresh token instead of one long-lived token?**

**A.** A single long-lived token (e.g. 7 days) is dangerous if stolen — the attacker has access for the full duration. Splitting into a short-lived access token (15 min, used for API calls) and a long-lived refresh token (7 days, used ONLY to get new access tokens, stored more securely as an httpOnly cookie) limits the damage window: even if an access token leaks, it expires quickly; the refresh token is used less frequently and can be more easily revoked/rotated.

**Q3. How do you handle JWT verification failures (expired vs malformed vs invalid signature)?**

**A.** `jwt.verify()` throws different error types: `TokenExpiredError` (expired — client should try refreshing), `JsonWebTokenError` (malformed or invalid signature — client should re-login, this could indicate tampering). Handle them distinctly: `if (err.name === 'TokenExpiredError') { /* prompt refresh */ } else { /* force re-login */ }`. Always return a generic 401 to the client regardless (don't leak which specific failure occurred — minor security hardening).

**Q4. Should you store user roles/permissions inside the JWT payload?**

**A.** It's common for simple role checks (`role: 'admin'`) baked into the access token, avoiding a DB lookup on every request. BUT: if a user's role changes (demoted from admin), the OLD token still has the OLD role until it expires — a security gap. Mitigation: keep access tokens short-lived (15 min) so stale role data self-corrects quickly, or do a fresh DB/permission check for highly sensitive operations regardless of what the token claims.

**Q5. What is the difference between authentication and authorization, and where does JWT fit?**

**A.** Authentication** = verifying WHO you are (login with email/password, JWT proves "this request comes from user X"). **Authorization** = verifying WHAT you're allowed to do (role/permission checks — "is user X allowed to delete this product?"). JWT itself only handles authentication (identity) directly; authorization is built ON TOP by checking claims (like `role`) in the token or doing a fresh permissions lookup, typically in a separate middleware like `requireRole()`.

**Q. Tricky interview question**

```javascript
// Can you "delete" or "invalidate" a JWT before its expiry?
const token = jwt.sign({ userId: 1 }, SECRET, { expiresIn: '1h' });
// User logs out immediately. Is this token still valid for the next 59 minutes?
```

**A.** YES, by default — JWTs are STATELESS, meaning the server doesn't track which tokens are "active." Once issued, a JWT remains valid until its `exp` claim passes, regardless of logout. To actually revoke it before expiry, you need server-side state: a blocklist (Redis set of revoked token IDs/jti, checked on every verify), or short expiry (e.g. 15 min) combined with refresh-token revocation (as in the advanced example — deleting from `refreshTokens` set), limiting the exposure window. This statelessness-vs-revocability tradeoff is a classic JWT interview topic.

## [275. Build File Upload API (Multer)](../13-interview-problems/275-build-file-upload-api-multer.md)

**Q1. What's the difference between `diskStorage` and `memoryStorage` in Multer, and when would you use each?**

**A.** `diskStorage` writes the file directly to the server's local filesystem as it streams in — good for large files since it doesn't hold the whole file in RAM, but ties the file to that specific server instance (problematic for horizontally-scaled/containerized apps where local disk isn't shared). `memoryStorage` buffers the entire file in RAM as a `Buffer`, exposed via `req.file.buffer` — convenient for immediately forwarding to cloud storage (S3) without a disk round-trip, but risky for very large files (can exhaust memory under concurrent uploads) — hence pairing it with a strict `fileSize` limit.

**Q2. How would you validate that an uploaded file is actually an image, not just that its extension/mimetype claims so?**

**A.** Client-supplied `mimetype` and filename extension are untrustworthy (easily spoofed). Proper validation reads the file's "magic bytes" (the first few bytes of the actual binary content that identify the true file format) using a library like `file-type`. For images specifically, you can also attempt to process the buffer with `sharp` — if it fails to parse as a valid image, reject it. This defends against disguised-executable attacks.

**Q3. How do you handle very large file uploads (e.g. 500MB videos) without exhausting server memory?**

**A.** Use `diskStorage` (not `memoryStorage`) so Multer streams directly to disk in chunks rather than buffering in RAM. For truly massive files or scale, better architecture is to have the CLIENT upload directly to cloud storage using a **pre-signed URL** (the Node server generates a time-limited S3 upload URL and returns it to the client, which then PUTs the file directly to S3, bypassing the Node server entirely for the actual bytes) — this avoids the Node server being a bottleneck/single point of failure for large transfers.

**Q4. What security risks exist in file upload endpoints, and how does Multer config mitigate them?**

**A.** Risks: (1) Disk/storage exhaustion via large or many files — mitigated by `limits.fileSize` and `limits.files`. (2) Malicious file execution if uploads are served from a path that's also executable — mitigate by serving uploads from a separate, non-executable static directory/CDN, never the app's own code directory. (3) Path traversal via crafted filenames (`../../etc/passwd`) — mitigate by NEVER using the client-supplied filename directly for storage; generate your own safe filename (UUID/timestamp). (4) Content-type spoofing — mitigate with magic-byte verification as in Q2.

**Q5. How would you show upload progress to the client for a large file?**

**A.** Pure Express/Multer on the server side doesn't provide built-in progress events to the CLIENT (Multer processes the request once fully received by Node's HTTP layer in most configurations). For real progress feedback, the client-side `XMLHttpRequest`/`fetch` with a `ProgressEvent` listener on the upload (`xhr.upload.onprogress`) is the typical approach, OR use the pre-signed-URL-to-S3 pattern where the client uploads directly and tracks progress against S3's response, decoupling it from the Node server entirely.

**Q. Tricky interview question**

```javascript
// What happens if the client sends a file LARGER than the fileSize limit?
const upload = multer({ limits: { fileSize: 1024 } }); // 1KB limit
app.post('/upload', upload.single('file'), (req, res) => {
  res.json({ received: true }); // does this line ever run?
});
```

**A.** No — if the uploaded file exceeds `fileSize`, Multer throws a `MulterError` with code `LIMIT_FILE_SIZE` BEFORE your route handler executes. Multer streams the file while enforcing the limit (it doesn't wait for the full upload to complete before checking) — the moment the limit is exceeded, it aborts the stream and passes the error to Express's next registered error-handling middleware (4-argument `(err, req, res, next)`). If no such error handler exists, Express's default error handler sends a generic 500 — which is why defining a custom Multer error handler (as in the advanced example) is essential for returning a proper 413 with a clear message.

## [276. Build Real-Time Chat (Socket.io)](../13-interview-problems/276-build-real-time-chat-socket.io.md)

**Q1. What's the difference between WebSockets and Socket.io?**

**A.** WebSocket is a low-level browser/network PROTOCOL providing a persistent, full-duplex connection — you'd need to manually handle reconnection, message framing/parsing, and fallback for environments that block WebSockets (corporate proxies). Socket.io is a LIBRARY built on top that adds: automatic reconnection, fallback to HTTP long-polling when WebSocket isn't available, built-in event-based API (`emit`/`on` instead of raw message parsing), rooms/namespaces, and acknowledgements. Socket.io is NOT a drop-in replacement for raw WebSocket — its wire protocol differs, so a Socket.io client can't connect to a plain `ws://` server and vice versa.

**Q2. How do rooms differ from namespaces in Socket.io?**

**A.** A **namespace** is a separate communication channel at the top level (e.g. `/chat` vs `/notifications`), established at connection time with its own middleware/auth — think of it as separate "apps" sharing one server. A **room** is a dynamic, arbitrary grouping of sockets WITHIN a namespace (a socket can join/leave multiple rooms at runtime, e.g. `chat-room-42`) — used for targeted broadcasts like a specific group chat or a specific document's collaborators.

**Q3. How would you handle a user's "online/offline" presence status reliably?**

**A.** On `connection`, mark the user online and broadcast; on `disconnect`, mark offline and broadcast. The tricky part: a user might have multiple tabs/devices open (multiple sockets, same userId) — track a COUNT or SET of active socket IDs per userId, and only mark them offline when the count reaches zero. Also handle `disconnect` reasons: network drop vs intentional close vs reconnect-pending (Socket.io has a brief grace period before firing `disconnect` on flaky networks) — many apps delay marking "offline" by a few seconds to avoid flickering status during brief reconnections.

**Q4. Why might you choose long-polling over WebSocket for certain clients, and how does Socket.io handle this automatically?**

**A.** Some corporate networks/proxies block WebSocket upgrade requests (the `Connection: Upgrade` header) entirely, only allowing plain HTTP. Socket.io's transport negotiation automatically detects this failure and falls back to HTTP long-polling (repeated HTTP requests that the server holds open until there's data) — functionally similar in API to the client code, but less efficient. This automatic fallback is one of Socket.io's main value-adds over raw WebSocket.

**Q5. How do you prevent a malicious client from spamming messages (flooding) through a socket connection?**

**A.** Implement rate limiting on the socket event handler itself — track timestamps of recent messages per `socket.id`/`userId` (similar to HTTP rate limiting but applied to socket events, often using a sliding window in memory or Redis), and either drop/throttle messages exceeding the limit or disconnect repeat offenders. Also validate/sanitize message content server-side (length limits, profanity filters) since clients can emit arbitrary event payloads directly, bypassing any client-side UI restrictions.

**Q. Tricky interview question**

```javascript
// Two Node.js server instances (A and B) run this exact same code behind a load balancer.
// User 1 connects to instance A. User 2 connects to instance B. Both join room "chat1".
io.on('connection', (socket) => {
  socket.on('joinRoom', (roomId) => socket.join(roomId));
  socket.on('sendMessage', ({ roomId, text }) => {
    io.to(roomId).emit('newMessage', text);
  });
});
// User 1 sends a message. Does User 2 receive it?
```

**A.** NO, not without the Redis adapter (or another adapter). By default, Socket.io's room tracking is IN-MEMORY, local to each server process. Instance A has no idea that "User 2 in room chat1" is connected to instance B — `io.to('chat1').emit()` on instance A only reaches sockets that instance A itself knows about. This is a classic horizontal-scaling gotcha: adding the `@socket.io/redis-adapter` makes each instance publish/subscribe room events through Redis pub/sub, so `io.to(roomId).emit()` on ANY instance reaches clients connected to ALL instances.

## [277. Build Rate Limiter from Scratch](../13-interview-problems/277-build-rate-limiter-from-scratch.md)

**Q1. Compare Token Bucket vs Fixed Window Counter — when would you choose one over the other?**

**A.** Fixed Window is simpler to implement and reason about but has the boundary-burst flaw (2x limit possible at window edges). Token Bucket naturally allows controlled bursts (useful for bursty-but-legitimate traffic like batch operations) while still enforcing a steady-state average rate via the refill rate — generally preferred for APIs where occasional bursts are acceptable but sustained abuse isn't. Fixed Window is fine for simpler use cases (e.g. "max 100 requests/hour") where boundary effects are tolerable.

**Q2. How would you rate-limit per API key instead of per IP, and why might that be better for a B2B API?**

**A.** Extract the key from `Authorization` header or a custom `X-API-Key` header, use it as the counter identity instead of `req.ip`. This is better for B2B APIs because: multiple legitimate clients/users at one company might share an office IP (NAT issue from above) but should each get their own quota based on their individual API key/subscription tier; also API keys map directly to billing/plan tiers (free tier: 100/day, paid tier: 10,000/day), which IP addresses cannot represent.

**Q3. What HTTP status code and headers should a rate-limited response include?**

**A.** `429 Too Many Requests` is the standard status code (RFC 6585). Headers: `Retry-After` (seconds until the client should retry), `X-RateLimit-Limit` (max allowed in window), `X-RateLimit-Remaining` (how many left), `X-RateLimit-Reset` (Unix timestamp when the window resets). These let well-behaved clients implement proper backoff instead of guessing or hammering retries.

**Q4. How would you implement a DISTRIBUTED rate limiter using Redis, and what race condition must you avoid?**

**A.** Use Redis `INCR` (atomic increment) on a key like `rate:{clientId}:{windowId}`, setting `EXPIRE` on first increment. The race condition to avoid: checking `GET` then conditionally `SET`/`INCR` separately is NOT atomic — two concurrent requests could both read "4" (under the limit of 5), both proceed, and both increment to 6, overshooting the limit. Fix: use Redis's atomic `INCR` (single command, no read-then-write gap) or a Lua script (`EVAL`) for more complex multi-step logic (like token bucket) to ensure atomicity across the check-and-update.

**Q5. Should rate limiting happen at the application layer (Express middleware) or the infrastructure layer (Nginx, API Gateway, CDN)?**

**A.** Both, for different purposes. Infrastructure-layer limiting (Nginx `limit_req`, AWS API Gateway throttling, Cloudflare rate limiting) is cheap, fast, and blocks abusive traffic BEFORE it even reaches your Node process — ideal for coarse, IP-based DDoS-style protection. Application-layer limiting (Express middleware, as built above) is needed for business-logic-aware limits (per-user quotas, per-API-key tiers, different limits per endpoint sensitivity) that infra layers typically can't express. Production systems usually layer both: infra as the first coarse filter, app-layer for fine-grained business rules.

**Q. Tricky interview question**

```javascript
// Interviewer: "Your rate limiter uses req.ip as the key. What breaks this?"
app.use((req, res, next) => {
  const key = req.ip;
  // ... rate limit logic keyed by IP ...
});
```

**A.** Several things break IP-based rate limiting: (1) **NAT/shared IPs** — an entire office or mobile carrier's users can share one public IP, so one heavy user exhausts the limit for everyone behind that IP (common complaint: "why am I rate-limited, I just started using this app?"). (2) **Behind a proxy/load balancer**, `req.ip` might show the PROXY's IP for every client unless `app.set('trust proxy', 1)` is configured to read `X-Forwarded-For` correctly — otherwise ALL traffic looks like it's from one IP (the LB), instantly hitting the limit for everyone. (3) **IP spoofing/rotation** — attackers can rotate through many IPs (via proxies/VPNs/botnets) to bypass IP-based limits entirely. Better: combine IP with authenticated user ID or API key where available, since those are harder to rotate freely.

## [278. Build Caching Layer (Redis)](../13-interview-problems/278-build-caching-layer-redis.md)

**Q1. What is the difference between cache-aside, write-through, and write-behind caching strategies?**

**A.** Cache-aside** (most common, as built above): app checks cache on read, populates it on miss; writes go to the DB and the cache is invalidated/updated separately. **Write-through**: every write goes to the cache AND the DB synchronously, keeping them always in sync, but adds write latency. **Write-behind (write-back)**: writes go to the cache first, and the DB is updated asynchronously later — fastest writes but risks data loss if the cache fails before the DB write completes; used in specific high-throughput scenarios with tolerance for eventual consistency.

**Q2. How do you choose an appropriate TTL for cached data?**

**A.** Balance freshness vs load reduction: shorter TTL means fresher data but more cache misses (more DB load); longer TTL reduces DB load but risks serving stale data longer. Factors: how often the underlying data actually changes (rarely-changing config → long TTL; frequently-updated stock counts → short TTL or event-based invalidation instead), and the business cost of staleness (showing a slightly outdated restaurant rating is low-risk; showing stale payment/stock-availability status is high-risk and should prefer invalidation over TTL alone).

**Q3. What's the risk of using Redis as your ONLY data store (no underlying database)?**

**A.** Redis is primarily an in-memory store — while it supports persistence (RDB snapshots, AOF logs), a server crash/restart can still lose recent writes depending on persistence configuration, and it's not designed for complex relational queries, joins, or ACID transactions across multiple keys the way a traditional database is. Redis is best used as a CACHE or fast auxiliary store (sessions, rate limits, leaderboards) layered on top of a durable primary database, not as the sole source of truth for critical business data.

**Q4. How would you cache data that varies by user (e.g. a personalized dashboard) without the cache growing unbounded?**

**A.** Key the cache per-user (`dashboard:user:<userId>`) with a reasonably short TTL, and set a Redis `maxmemory` policy (e.g. `allkeys-lru` — evict least-recently-used keys automatically when memory limit is hit) so the cache self-manages size instead of growing forever. For truly personalized, rarely-repeated views, caching may not even help much (low hit rate) — profile actual access patterns before investing in caching infrastructure for low-reuse data.

**Q5. How do you keep a Redis cache in sync when multiple Node.js instances can each write/invalidate it?**

**A.** Since Redis is a single shared store (not per-instance), any instance invalidating a key (`DEL`) immediately makes it unavailable to ALL instances — this is actually one of Redis's advantages over in-memory per-process caching. The remaining challenge is ORDERING: if instance A updates the DB and invalidates the cache, but instance B's slightly-delayed read repopulates the cache with now-stale data (race condition between the DB write and cache invalidation), you can get a brief stale window. Mitigations: invalidate the cache key BEFORE committing the DB write is finalized is wrong order too; the safer pattern is to update DB first, then delete cache key (not set it) — forcing the NEXT read to repopulate fresh from the now-updated DB.

**Q. Tricky interview question**

```javascript
// Two requests arrive at the EXACT same millisecond, cache is empty for this key.
// What happens with this naive implementation under high concurrency?
async function getProduct(id) {
  const cached = await client.get(`product:${id}`);
  if (cached) return JSON.parse(cached);

  const product = await db.query('SELECT * FROM products WHERE id = ?', [id]); // slow, 500ms
  await client.set(`product:${id}`, JSON.stringify(product), { EX: 60 });
  return product;
}
// If 1000 requests for the SAME uncached product arrive within that 500ms window...
```

**A.** This is the **cache stampede** (or "thundering herd") problem. All 1000 requests see a cache miss (none of them has written the result yet), so ALL 1000 independently query the database simultaneously — exactly the load spike caching was supposed to prevent, potentially overwhelming the DB. Fixes: (1) **Request coalescing/locking** — track in-flight computations (as in the advanced example's `locks` Map) so only ONE request actually queries the DB while the other 999 await that same promise. (2) **Distributed lock via Redis** (`SET key value NX EX ttl` — only one process successfully acquires it) for multi-instance deployments. (3) **Probabilistic early expiration** — refresh the cache slightly before actual TTL expiry, spreading out refreshes instead of all happening at the exact same expiry moment.

## [279. Build Job Queue (BullMQ)](../13-interview-problems/279-build-job-queue-bullmq.md)

**Q1. What's the difference between a Queue, a Worker, and a Job in BullMQ?**

**A.** Queue** is the producer-side API — used to ADD jobs (`queue.add()`) and inspect/manage the queue (pause, get job counts). **Worker** is the consumer-side process that PULLS jobs off the queue and executes a processor function on each. **Job** is a single unit of work with a name, data payload, options (retries, delay, priority), and lifecycle state (waiting → active → completed/failed). Multiple Worker instances (even across different machines) can connect to the same queue and share the workload — BullMQ handles distributing jobs so no two workers process the same job simultaneously.

**Q2. How do you implement job prioritization in BullMQ?**

**A.** Pass a `priority` option when adding a job: `queue.add('name', data, { priority: 1 })` — lower numbers mean HIGHER priority (processed first). Use cases: a premium user's report generation request should jump ahead of free-tier users' queued jobs. Note: priority adds some overhead (BullMQ needs to maintain a sorted structure) so it's used selectively, not for every queue.

**Q3. How would you prevent duplicate jobs from being processed twice (e.g. a user double-clicking "Generate Report")?**

**A.** Use a deterministic `jobId` based on the business key instead of letting BullMQ auto-generate one: `queue.add('generate-report', data, { jobId: `report-${userId}-${reportType}-${date}` })`. If a job with that exact ID already exists and hasn't completed, BullMQ will reject/ignore the duplicate add rather than creating a second job — a form of idempotency at the queue level.

**Q4. What's the purpose of `removeOnComplete`/`removeOnFail` options, and why not just keep all job history forever?**

**A.** By default, BullMQ keeps completed/failed job records in Redis indefinitely, which grows Redis memory usage unboundedly over time in a high-throughput system. `removeOnComplete`/`removeOnFail` (with `age` or `count` limits) auto-prune old job records, keeping Redis memory bounded while still retaining recent history for debugging. Production systems almost always set these — unbounded growth is a common "it worked in testing but Redis ran out of memory after 3 months in production" incident.

**Q5. How does BullMQ's retry with exponential backoff help with transient failures, and when is it the WRONG choice?**

**A.** Exponential backoff (`{ attempts: 3, backoff: { type: 'exponential', delay: 1000 } }`) retries after increasing delays (1s, 2s, 4s...), giving a temporarily-down dependency (email API, payment gateway) time to recover rather than hammering it immediately. It's the WRONG choice for errors that are NOT transient — e.g. a validation error (malformed job data) will fail identically on every retry, wasting time/resources; such errors should be caught and NOT re-thrown (or use a specific non-retryable error type) so the job fails immediately instead of retrying 3 times pointlessly.

**Q. Tricky interview question**

```javascript
// A worker crashes (process killed) WHILE actively processing a job.
// What happens to that job?
const worker = new Worker(queueName, async (job) => {
  await doSomethingThatTakes10Seconds(job.data);
  // process gets killed (OOM, deploy restart) at second 5, mid-job
}, { connection });
```

**A.** BullMQ uses a "lock" mechanism — while a worker is processing a job, it periodically renews a lock (`lockDuration`, default 30s) signaling "I'm still alive and working on this." If the worker process dies without releasing the lock (crash, not graceful shutdown), the lock eventually EXPIRES (after `lockDuration` with no renewal), and BullMQ considers the job "stalled." A stalled job is automatically moved back to the waiting state and picked up by another available worker (or the same worker after restart) — it gets RE-PROCESSED from the beginning, not resumed mid-way. This means job processors must be designed to be safely re-runnable (idempotent) — e.g. if the job sends an email, a crash-and-retry could send a duplicate email unless you track "already sent" state separately (e.g. check a DB flag before sending).

## [280. Build Webhook Handler](../13-interview-problems/280-build-webhook-handler.md)

**Q1. Why must webhook signature verification use the RAW request body instead of the re-serialized parsed object?**

**A.** HMAC signatures are computed over the EXACT bytes the provider sent. `JSON.stringify(JSON.parse(rawBody))` can produce a DIFFERENT byte sequence than the original (different key ordering if the parser doesn't preserve it, different whitespace/number formatting, e.g. `1.0` vs `1`). Even a single-byte difference produces a completely different HMAC hash, causing legitimate requests to fail verification. This is why raw-body capture (via `express.raw()` or a middleware storing `req.rawBody` before any JSON parsing) is mandatory for webhook routes specifically.

**Q2. What's the security risk of NOT verifying webhook signatures at all?**

**A.** Without verification, your `/webhooks/payment` endpoint is a PUBLIC URL that anyone can POST to — an attacker could forge a `payment.captured` event claiming a fake order was paid, tricking your system into shipping goods or granting access without actual payment. Signature verification proves the request genuinely came from the provider (who holds the matching secret), not an arbitrary forged request.

**Q3. How should you handle webhook retries from the provider's perspective (what counts as "success")?**

**A.** Return `2xx` (typically `200`) ONLY when you've successfully received and at least acknowledged the event (even if async processing is still pending) — this tells the provider "don't retry." Return `4xx`/`5xx`/timeout if you genuinely couldn't process it (invalid signature, malformed payload, your server down) — this signals the provider to retry later. Never return `200` prematurely if you haven't even validated the signature, since a forged/garbage request would then stop being retried (not relevant since it was fake anyway) but you also shouldn't accidentally return non-200 for valid events due to slow downstream code — hence the "verify fast, ack fast, process async" pattern.

**Q4. How would you test a webhook handler locally when the third-party provider needs a public URL to send to?**

**A.** Use a tunneling tool like **ngrok** (`ngrok http 3000`) to expose your local server via a temporary public HTTPS URL, which you register as the webhook endpoint in the provider's dashboard/test mode. Most providers (Stripe, Razorpay) also offer a CLI tool (`stripe listen --forward-to localhost:3000/webhooks`) that forwards real or simulated events directly to your local server without needing ngrok, and lets you trigger specific test events on demand.

**Q5. What happens if your database write succeeds but your process crashes BEFORE sending the 200 response — will the provider retry, and is that a problem?**

**A.** Yes, the provider will retry (it never received a 200, so from its perspective the delivery failed/timed out). This IS handled correctly by proper idempotency: on retry, your handler re-checks `processed_events` for that `event.id` — if the DB write already happened (it did, before the crash), the idempotency check prevents re-applying the side effects (like re-sending a confirmation email), while still allowing the handler to respond with 200 this time. This is exactly why the idempotency marker should be written atomically WITH or BEFORE the side-effect-causing action, using a DB transaction/unique constraint, not as an afterthought.

**Q. Tricky interview question**

```javascript
// The provider says webhooks are delivered "at least once." What does this mean
// for this handler, and what's missing?
app.post('/webhooks/payment', verifySignature, async (req, res) => {
  const event = JSON.parse(req.body);
  await db.query('UPDATE orders SET status = ? WHERE id = ?', ['paid', event.orderId]);
  await emailService.sendConfirmation(event.orderId); // sends an email EVERY time this runs
  res.status(200).json({ received: true });
});
```

**A.** "At least once" delivery means the SAME event can arrive MORE than once (due to network retries, provider-side retry logic if your server was slow/down momentarily, or provider bugs) — it's never "exactly once" without extra work on your end. This handler is missing **idempotency**: if the webhook is delivered twice for the same `event.id`, `sendConfirmation` runs twice, emailing the customer TWICE for one payment. The fix: before processing, check (and atomically record) whether `event.id` has already been handled — e.g. an `INSERT ... ON CONFLICT DO NOTHING` into a `processed_events` table with `event_id` as a UNIQUE column, and only proceed with side effects (email, status update) if the insert actually happened (wasn't a duplicate).

## [281. Build Email Service (Nodemailer)](../13-interview-problems/281-build-email-service-nodemailer.md)

**Q1. What's the difference between SMTP relay (Nodemailer+SES/SendGrid SMTP) and using a provider's HTTP API directly?**

**A.** SMTP relay uses the standard email protocol over a persistent connection — Nodemailer's `createTransport` with SMTP settings works universally across providers with minimal code changes if you switch providers. Provider HTTP APIs (SendGrid's REST API, SES's `SendEmail` API call) offer provider-specific features (templates hosted on their side, detailed analytics, batch sending) but lock you into that provider's SDK. Many production systems use SMTP for portability and simplicity, switching to the HTTP API only when a provider-specific feature is needed.

**Q2. How do you prevent your emails from landing in spam folders?**

**A.** Key factors: (1) **SPF/DKIM/DMARC** DNS records authenticating that your domain authorizes the sending server — without these, many inbox providers heavily penalize or reject mail. (2) Consistent sending patterns and low bounce/complaint rates (sender reputation) — hence tracking and suppressing bounced addresses. (3) Avoiding spammy content patterns (excessive caps, suspicious links). (4) Using a reputable ESP (SendGrid, SES, Mailgun) rather than a random SMTP server, since major inbox providers trust established senders more.

**Q3. Why use connection pooling (`pool: true`) in the Nodemailer transporter?**

**A.** Without pooling, Nodemailer opens a new SMTP connection (TCP handshake + TLS negotiation + SMTP auth) for EVERY email sent — expensive overhead if sending many emails. `pool: true` with `maxConnections` reuses a small set of persistent connections across multiple sends, dramatically reducing per-email overhead for high-volume sending, while `rateLimit` prevents overwhelming the provider even with pooled connections.

**Q4. How would you handle a transactional email that MUST be delivered (e.g. a password reset link) vs a promotional email that's best-effort?**

**A.** Transactional emails (password reset, order confirmation) warrant a higher-priority queue with more aggressive retries and alerting on final failure (a failed password-reset email directly blocks the user). Promotional/marketing emails can tolerate best-effort delivery, lower priority, and fewer retries, since occasional failures are low-stakes. In BullMQ terms: separate queues with different `attempts`/`priority` settings, or at minimum different failure-handling logic in the `failed` event listener.

**Q5. What's the role of templating (Handlebars/EJS) in an email service, and what are the risks of raw string concatenation instead?**

**A.** Templating cleanly separates email CONTENT/DESIGN from the sending logic, letting designers/marketers update email copy without touching application code, and ensures consistent structure across all transactional emails. Raw string concatenation (`` `<h1>Hi ${userInput}</h1>` ``) risks HTML/script injection if user-supplied data (like a name field) contains malicious HTML — proper templating engines auto-escape interpolated values by default (Handlebars does `{{var}}` escaped, `{{{var}}}` unescaped), closing this injection vector unless explicitly bypassed.

**Q. Tricky interview question**

```javascript
// Why might this "welcome email" be sent TWICE to the same user?
app.post('/signup', async (req, res) => {
  await createUser(req.body);
  await emailQueue.add('welcome-email', { email: req.body.email }); // no jobId specified
  res.status(201).json({ message: 'done' });
});
// Client's network is flaky — the signup request times out on their end,
// so their app retries the SAME signup POST a few seconds later.
```

**A.** Without idempotency protection, a client-side retry of the signup request re-runs the whole handler — if `createUser` doesn't reject duplicate signups cleanly (or the retry happens before the first request's response even returns), the welcome email gets enqueued and sent TWICE. The fix spans two layers: (1) the signup endpoint itself should be idempotent (check if the user already exists before creating, perhaps keyed by a client-supplied idempotency key or by unique email constraint), and (2) the job queue add can use a deterministic `jobId` (e.g. `welcome-${userId}`) so BullMQ itself de-duplicates identical enqueue attempts even if the API layer's idempotency check has a gap.

## [282. Build SMS Service (Twilio)](../13-interview-problems/282-build-sms-service-twilio.md)

**Q1. Why use Redis instead of a regular database table for storing OTPs?**

**A.** OTPs are short-lived (minutes) by design — Redis's native `EX` (expiry) support handles automatic cleanup without needing a cron job to purge old rows, and Redis's sub-millisecond read/write latency matters for a flow that's in the user's critical login/verification path. A regular DB table would work but requires manual TTL management and adds unnecessary latency for a transient value.

**Q2. What is "SMS pumping fraud" and how do you defend against it?**

**A.** SMS pumping (also called "toll fraud") is when attackers exploit an open OTP-send endpoint to trigger massive volumes of SMS to premium-rate or attacker-controlled numbers, the attacker profiting from a revenue-share with the receiving carrier while the victim company pays Twilio per message — costing real money with no legitimate traffic involved. Defenses: rate limiting per phone number AND per IP/session, CAPTCHA before allowing an OTP request, geographic/carrier anomaly detection (Twilio offers fraud-guard features), and monitoring for unusual spikes in OTP-send volume.

**Q3. How would you design the system to work even if Twilio itself is down (multi-provider fallback)?**

**A.** Abstract the SMS-sending logic behind an interface (`sendSms(to, body)`) with multiple provider implementations (Twilio, MSG91, AWS SNS). On failure from the primary provider, fall back to a secondary. This also helps with COST optimization — route different countries/volumes to whichever provider is cheapest/most reliable for that corridor, a common practice at scale (Paytm-scale companies often use 2-3 SMS providers simultaneously).

**Q4. Should the OTP verification endpoint also check the rate-limit or just the OTP endpoint?**

**A.** Both. The send endpoint's rate limit prevents send-flooding (cost/fraud). A SEPARATE attempt-limit on the VERIFY endpoint (as in the advanced example's `otp-attempts` key) prevents brute-forcing the OTP value itself once it's been sent — these are two distinct attack surfaces requiring two distinct protections, and interviewers often check if candidates conflate them into a single rate limit.

**Q5. What status callback information does Twilio provide, and why would a Node app care about asynchronous delivery status after already getting a response from `messages.create()`?**

**A.** `messages.create()` returns almost immediately with the message queued for sending (status `queued` or `sent`) — it does NOT confirm actual delivery to the recipient's device. Twilio's status callback webhook later reports `delivered`, `undelivered`, or `failed` as the message progresses through the carrier network, sometimes seconds to minutes later. For critical flows (e.g. confirming a payment alert actually reached the user), tracking the final delivery status via webhook — not just the initial API response — matters for accurate monitoring/alerting and potentially triggering a fallback (e.g. an email) if SMS delivery ultimately fails.

**Q. Tricky interview question**

```javascript
// What's wrong with storing the OTP comparison result this way?
const storedOtp = await redis.get(`otp:${phone}`);
if (submittedOtp == storedOtp) { // note: == not ===
  // verification passes
}
```

**A.** Beyond the `==` vs `===` type-coercion sloppiness (minor here since both are strings from Redis), the REAL issue is using a NON-constant-time string comparison for a secret value. While less critical for a short-lived 6-digit OTP compared to, say, comparing cryptographic signatures, the broader interview point is: whenever comparing a secret (API keys, tokens, OTPs) against user input, prefer timing-safe comparison (`crypto.timingSafeEqual`) for genuinely sensitive values, since naive string comparison can theoretically leak information via response-time differences (how many leading characters matched before the comparison short-circuited). For OTPs specifically, the attempt-limiting (max 5 tries) is a FAR more practical defense than timing-safety, since the search space (1 million combos) makes timing attacks impractical anyway — this question tests whether you understand WHICH mitigation matters most for which threat.

## [283. Build PDF Generator](../13-interview-problems/283-build-pdf-generator.md)

**Q1. When would you choose PDFKit over Puppeteer, and vice versa?**

**A.** PDFKit: lightweight (no browser needed), fast, low memory — ideal for simple, highly structured documents (invoices with predictable layouts) generated at high volume where Puppeteer's overhead isn't justified. Puppeteer: renders full HTML/CSS (flexbox, grid, custom fonts, charts via SVG/Canvas) — ideal for visually complex documents where replicating the layout in PDFKit's coordinate-based drawing API would be tedious, at the cost of a heavier runtime (needs Chrome installed, more memory per instance).

**Q2. How do you handle PDF generation for a very large dataset (e.g. a report with 50,000 rows) without running out of memory?**

**A.** Avoid building the ENTIRE HTML string (or in-memory data structure) for all 50,000 rows before rendering — for PDFKit, STREAM content page by page, writing and flushing incrementally rather than holding the whole document in memory. For Puppeteer-based HTML rendering, consider paginating the report into multiple smaller PDFs or using PDFKit instead for pure tabular data at that scale, since Puppeteer's DOM-based rendering of tens of thousands of rows can itself become a memory/performance bottleneck in the headless browser.

**Q3. Why must Puppeteer's browser launch include flags like `--no-sandbox` in many server/container environments?**

**A.** Chrome's sandboxing feature (a security mechanism isolating renderer processes) relies on OS-level primitives that often aren't available or are restricted inside containers (Docker) or CI environments running as root without the right kernel capabilities — without disabling it via `--no-sandbox`, Puppeteer fails to launch at all in these environments. This is a common "works on my Mac, fails on the Docker image" interview/debugging scenario; the tradeoff is accepting reduced process isolation, acceptable since the content being rendered is YOUR OWN generated HTML, not arbitrary untrusted web pages.

**Q4. How would you cache a generated PDF so it's not regenerated on every request for the same unchanged data?**

**A.** For a FINALIZED document (e.g. an invoice that's been issued and won't change), generate once, upload to S3/cloud storage, and store the resulting URL/key in your database alongside the order record — subsequent requests simply redirect to or stream the cached file instead of regenerating. For documents that CAN change (a draft report), cache with a version/hash key tied to the underlying data (similar to the Redis caching pattern), invalidating when the source data updates.

**Q5. What security risks exist in HTML-to-PDF generation if user-supplied content is included in the template?**

**A.** If user input (e.g. a custom message field) is interpolated into the HTML without escaping, it's an XSS-style injection risk — malicious HTML/JS COULD execute within Puppeteer's rendering context (less dangerous than a browser since there's no interactive user, but still risky if the rendered page can make network requests during rendering, potentially exfiltrating data or hitting internal services via SSRF). Mitigations: use a templating engine with auto-escaping (Handlebars `{{var}}`), disable JavaScript execution during PDF rendering if not needed (`page.setJavaScriptEnabled(false)`), and restrict/validate any user-supplied content before it reaches the template.

**Q. Tricky interview question**

```javascript
// Why might this leak memory over time, even though each page is correctly closed?
app.get('/invoice/:id', async (req, res) => {
  const page = await browser.newPage();
  await page.setContent(bigHtmlWithEmbeddedImages);
  const pdf = await page.pdf();
  await page.close(); // closed correctly...
  res.send(pdf);
});
// Server has been running for days under moderate load; memory usage keeps climbing.
```

**A.** Even with correct `page.close()` calls, Puppeteer/Chrome's underlying process can accumulate memory over very long uptimes due to Chrome's own internal caching, zombie renderer processes from edge-case crashes, or leaked event listeners if `page.on(...)` handlers were attached without being removed. The practical production mitigation many teams use: periodically RESTART the browser instance (e.g. every N hours or every M generations) rather than assuming a single long-lived browser process stays perfectly clean forever — treating the browser instance itself as a resource with a health-checked lifecycle, not an infinitely-reusable singleton. This is a classic "it works in a 10-minute load test but degrades over a week in production" interview gotcha.

## [284. Build CSV Import/Export](../13-interview-problems/284-build-csv-import-export.md)

**Q1. What's the advantage of batch inserts over row-by-row inserts during CSV import?**

**A.** Each individual `INSERT` statement carries network round-trip overhead (even for a fast local DB, this adds up) and often transaction/connection overhead. Batching (e.g. a single `INSERT INTO products (...) VALUES (...), (...), (...)` with 500 rows, or using the driver's bulk-insert API) reduces the NUMBER of round-trips from potentially millions to thousands, often making bulk imports 10-100x faster. The tradeoff: a batch failure (e.g. one bad row violating a constraint) can fail the entire batch depending on DB settings — requiring either pre-validation (as shown) or `ON CONFLICT`/upsert handling.

**Q2. How would you handle a CSV file with inconsistent/unexpected column order or extra/missing columns?**

**A.** Most streaming CSV parsers (csv-parser, fast-csv) use the FIRST row as a header row by default, mapping subsequent rows to objects keyed by header name — so column ORDER doesn't matter, only header NAMES do. For extra columns, simply ignore unrecognized keys during validation. For missing REQUIRED columns, validate their presence explicitly and reject/report rows (or the whole file) accordingly — a good import tool often validates the header row itself upfront before processing any data rows, failing fast with "missing required column: price" rather than discovering it row-by-row.

**Q3. How do you prevent a malicious/malformed CSV from causing a denial-of-service (e.g. a file with a single 1GB line, or deeply nested quoting)?**

**A.** Set upload size limits (Multer's `limits.fileSize`) to cap the overall file size regardless of content. For line-length attacks, streaming parsers generally handle this gracefully since they process byte-by-byte rather than reading full lines into memory first — but it's worth testing your specific parser library's behavior with pathological inputs. Also sanitize/validate field values before using them in SQL (always use parameterized queries, never string-concatenate CSV values into a SQL string) to prevent injection via malicious CSV content.

**Q4. Why might you prefer `fast-csv`'s formatter (a transform stream) over `Array.join(',')` for CSV export?**

**A.** Proper CSV formatting must handle edge cases: values containing commas, quotes, or newlines need to be quoted/escaped correctly (`"Product, Deluxe"` needs surrounding quotes, embedded quotes need doubling `""`). A naive `.join(',')` breaks the moment any field contains a comma, producing a malformed CSV. Dedicated CSV libraries handle RFC 4180 escaping rules correctly and, as transform STREAMS, integrate directly into Node's piping model for memory-efficient large exports.

**Q5. How would you let a user track the progress of a very large (e.g. 1-hour-long) CSV import?**

**A.** Move the import into a background job (BullMQ), returning a job ID immediately on upload. Use `job.updateProgress(percentComplete)` periodically as rows are processed (e.g. every 1000 rows), and expose a `/import-status/:jobId` polling endpoint (or push updates via Socket.io/WebSocket) so the frontend can show a progress bar instead of a blocked, possibly-timing-out HTTP request.

**Q. Tricky interview question**

```javascript
// This CSV export works fine for 100 rows. What breaks it at 5 million rows?
app.get('/export', async (req, res) => {
  const allProducts = await db.collection('products').find().toArray(); // loads ALL into memory
  const csvString = allProducts.map(p => `${p.id},${p.name},${p.price}`).join('\n');
  res.send(csvString);
});
```

**A.** `.toArray()` materializes ALL 5 million documents into a JS array in memory simultaneously — for large collections this can exhaust available heap memory, crash the process, or at minimum cause massive GC pressure and a multi-second (or longer) delay before ANY data is sent to the client (the whole string must be built before `res.send()` is even called). The fix: use the database driver's native cursor/streaming API (`.find().stream()` in MongoDB, `pg-cursor` in Postgres) to pull rows incrementally, and PIPE each row through a CSV-formatting transform stream directly into `res` — this way memory usage stays roughly constant (just the current chunk being processed) regardless of whether the export is 100 rows or 5 million, and the client starts receiving data almost immediately rather than waiting for the entire query to complete first.

## [285. Build Search API](../13-interview-problems/285-build-search-api.md)

**Q1. When would you choose Elasticsearch over PostgreSQL's built-in full-text search?**

**A.** Postgres full-text search is sufficient for moderate scale (up to low millions of rows), simpler ops (no separate service to run), and when search needs are relatively basic (keyword matching, simple ranking). Elasticsearch becomes worth the added operational complexity when you need: advanced relevance tuning (custom scoring functions, boosting), faceted search/aggregations at scale, fuzzy/typo-tolerant matching out of the box, geo-spatial search, or search volume/data size that strains a single Postgres instance's full-text capabilities. Many companies start with Postgres FTS and migrate to Elasticsearch only once genuinely needed.

**Q2. How do you keep a separate search index (Elasticsearch) in sync with your primary database?**

**A.** Common patterns: (1) **Dual-write**: application code writes to both the primary DB and the search index on every write — simple but risks inconsistency if one write succeeds and the other fails. (2) **Change Data Capture (CDC)**: tools like Debezium read the database's write-ahead log/binlog and stream changes to the search index asynchronously — more reliable (captures ALL changes, even from direct DB access bypassing the app) but adds infrastructure complexity. (3) **Periodic full reindex**: simplest but introduces staleness windows; often combined with one of the above as a fallback/repair mechanism.

**Q3. How would you implement "search as you type" / autocomplete efficiently?**

**A.** Use prefix matching (`:*` suffix in Postgres tsquery, or an Elasticsearch `match_phrase_prefix`/edge-ngram-based field) rather than full-word matching, since the user hasn't finished typing. Debounce the client-side requests (wait ~200-300ms after the last keystroke before firing the API call) to avoid flooding the server with a request per keystroke. For very snappy autocomplete, a dedicated lightweight index (precomputed list of common search terms/product names) queried separately from the main full-text search can be faster than running the full ranked-search query on every keystroke.

**Q4. Why is a separate COUNT query needed for pagination metadata, and what's its performance cost at scale?**

**A.** `LIMIT`/`OFFSET` alone tells you the current page of results but not the TOTAL number of matches (needed for "Page 3 of 47" UI or "1,234 results found"). A separate `COUNT(*)` query with the same WHERE clause gets this, but COUNT over a large filtered result set can itself be slow (requires scanning/counting all matches, not just the current page). Mitigations: cache the count for a few seconds if exact real-time accuracy isn't critical, use approximate counts (Postgres `pg_class.reltuples` for rough total-table estimates, or Elasticsearch's efficient aggregation counts), or simply omit total count and offer "load more" instead of numbered pagination when exact counts aren't essential.

**Q5. How do you handle multi-field search where different fields should have different relevance weight (e.g. matching the product NAME should rank higher than matching the DESCRIPTION)?**

**A.** In Postgres, use `setweight()` when building the tsvector: `setweight(to_tsvector(name), 'A') || setweight(to_tsvector(description), 'B')` — weight 'A' contributes more to the final `ts_rank` score than weight 'B'. In Elasticsearch, use field boosting in the query (`{ match: { name: { query: term, boost: 3 } } }` vs description with boost 1) to achieve the same effect — ensuring a product whose NAME matches the search term ranks above one that only matches in its description.

**Q. Tricky interview question**

```javascript
// Why does this search index go stale, causing search results to miss recently added products?
async function createProduct(data) {
  const result = await db.query('INSERT INTO products (name, price) VALUES ($1, $2) RETURNING id', [data.name, data.price]);
  return result.rows[0];
  // search_vector column is never populated!
}
```

**A.** The `search_vector` column is only populated by an EXPLICIT update (`UPDATE ... SET search_vector = to_tsvector(...)`), which this `createProduct` function never calls — so newly inserted products have a `NULL` search_vector and are invisible to `WHERE search_vector @@ to_tsquery(...)` searches, despite existing in the table and being findable by direct ID lookup. This is a classic "search index out of sync with primary data" bug. Fixes: (1) Always call the sync step (`updateSearchVector`) immediately after every insert/update in application code — risky if a code path forgets to call it. (2) Use a database TRIGGER (`CREATE TRIGGER ... BEFORE INSERT OR UPDATE ... EXECUTE FUNCTION tsvector_update_trigger(...)`) so the database itself guarantees the column is always populated, regardless of which application code path wrote the row — the more robust, foolproof approach for critical search sync.

## [286. Build Pagination API](../13-interview-problems/286-build-pagination-api.md)

**Q1. Why does `OFFSET` performance degrade for large page numbers?**

**A.** `OFFSET N` doesn't jump directly to row N — the database must still scan/count through all N preceding rows (even though it discards them) before returning the requested page. For `OFFSET 1000000`, the database does a huge amount of wasted work skipping a million rows just to return the next 20. This is why deep pagination (users jumping to page 5000) is noticeably slower than page 1, and why cursor-based pagination (which uses an indexed `WHERE id > X` condition, directly seekable via the index) doesn't have this degradation — it's always roughly the same speed regardless of how "deep" into the dataset you are.

**Q2. Why can't cursor-based pagination support "jump to page N" the way offset pagination can?**

**A.** A cursor only encodes "the position right after THIS specific row" — it has no concept of a numeric page number, since it's not counting rows, just seeking relative to a known anchor point. To jump to "page 50" you'd need to know the cursor value at that exact position, which requires having already paged through (or precomputed) the preceding 49 pages. This is an inherent tradeoff: cursor pagination trades "arbitrary page jumping" for "stable, performant sequential/infinite-scroll pagination" — which is why infinite-scroll feeds (Twitter, Instagram) use cursors, while admin dashboards with numbered page controls often use offset pagination.

**Q3. How would you implement "total count" alongside cursor-based pagination, given that cursors don't naturally provide one?**

**A.** Run a SEPARATE `COUNT(*)` query (with the same filters, no cursor/limit) if an accurate total is genuinely needed — accepting the extra query cost. For very large tables, consider an approximate count (cached periodically, or using database-specific fast estimation like Postgres's `pg_class.reltuples`) rather than an exact real-time count, since exact counting over huge filtered datasets can itself be a performance bottleneck. Many cursor-based APIs (Stripe, GitHub) simply DON'T expose a total count at all, relying on `hasMore`/`has_next_page` booleans instead — a deliberate design choice to avoid this cost.

**Q4. What happens if a client sends a tampered or malformed cursor value?**

**A.** Since cursors are typically opaque encoded strings (base64 of a JSON payload, as in the advanced example), a malformed cursor fails to decode cleanly — the server should catch this (as `decodeCursor` does, returning `null` on parse failure) and respond with a clear `400 Bad Request` rather than crashing or silently returning wrong results. For added security/integrity, some APIs sign the cursor (HMAC) so tampering with the encoded values (e.g. manually crafting a cursor to skip ahead to another user's private data in a poorly-scoped query) can be detected and rejected.

**Q5. How do you combine cursor-based pagination with additional sorting criteria, e.g. "sort by price, not creation date"?**

**A.** The cursor must encode ALL fields used in the `ORDER BY`, in the same order, plus a unique tiebreaker (usually the primary key) to handle ties. For "sort by price ascending," the cursor becomes `{ price, id }`, and the query becomes `WHERE (price, id) > ($1, $2) ORDER BY price ASC, id ASC`. If price has duplicates (many products at the same price), the `id` tiebreaker ensures deterministic, non-overlapping pages even among tied values — omitting it would reintroduce the same instability problem offset pagination has.

**Q. Tricky interview question**

```javascript
// User is viewing page 1 (items 1-20, sorted by creation time, newest first).
// Someone creates 5 NEW items while the user is about to load page 2.
// What happens with offset-based pagination here?
app.get('/items', (req, res) => {
  const offset = (page - 1) * limit; // page=2, limit=20 → offset=20
  const items = db.query(`SELECT * FROM items ORDER BY created_at DESC LIMIT 20 OFFSET 20`);
});
```

**A.** Because sorting is `DESC` (newest first) and 5 new items were inserted at the TOP, everything the user already saw on page 1 (positions 1-20) SHIFTS DOWN by 5 positions. What was at position 20 (the last item of page 1) is now at position 25 — still within the "already seen" range. But page 2's query (`OFFSET 20 LIMIT 20`) now fetches positions 21-40 of the NEW ordering, which includes items 16-20 from the user's ORIGINAL page 1 view (now shifted to positions 21-25) — causing those 5 items to appear AGAIN on page 2, duplicated from what the user already saw. This is the canonical offset-pagination consistency bug under concurrent inserts, and it's exactly why cursor-based pagination (anchored to a specific row's identity, not a numeric position) avoids it — new inserts anywhere in the table don't shift the meaning of "give me everything after THIS specific row."

## [287. Build Multi-tenant API](../13-interview-problems/287-build-multi-tenant-api.md)

**Q1. What's the main tradeoff between shared-schema and separate-database-per-tenant multi-tenancy?**

**A.** Shared-schema (one DB, `tenant_id` column everywhere) is operationally cheap — one set of migrations, one connection pool, trivial to add new tenants (just a new row/ID) — but the isolation is purely application-enforced, meaning a single missed `WHERE tenant_id` filter is a serious data leak. Separate-database-per-tenant provides the strongest isolation (a bug in one tenant's queries literally cannot touch another tenant's database) and simplifies compliance requirements (some enterprise contracts REQUIRE physical data separation), but massively increases operational complexity — migrations, backups, and monitoring must all be done per-tenant-database, which doesn't scale well past a few hundred tenants without heavy automation.

**Q2. How does Postgres Row-Level Security (RLS) provide defense-in-depth for multi-tenant isolation?**

**A.** RLS policies are enforced by the DATABASE itself, independent of application code correctness — once enabled with a policy like `USING (tenant_id = current_setting('app.current_tenant'))`, even a raw, unscoped `SELECT * FROM orders` run by ANY database connection (including a developer debugging directly, or a bug in application code that forgot to filter) will only return rows matching the currently-set tenant context. It's a safety net that catches application-layer mistakes that would otherwise silently leak data, at the cost of needing to correctly set the session-level tenant context on every connection/transaction.

**Q3. How would you design per-tenant rate limiting to prevent a "noisy neighbor" problem?**

**A.** Use the tenant ID (not just IP or user ID) as the rate-limiting key, so each tenant gets an independent quota regardless of how many individual users they have. Size limits based on the tenant's subscription tier (free tier: 100 req/min; enterprise: 10,000 req/min). For truly strong isolation against resource exhaustion (not just request COUNT but actual compute/DB load), some systems go further with per-tenant connection pool limits or dedicated worker queues for heavy operations, so one tenant running an expensive report generation can't starve other tenants' simple read requests.

**Q4. Why is deriving the tenant ID from a subdomain (`acme.yourapp.com`) sometimes preferred over a header or JWT claim?**

**A.** Subdomain-based tenant identification is visible and verifiable at the DNS/routing layer BEFORE the request even reaches application code — it can be used for infra-level isolation (different subdomains routed to different infrastructure/regions for enterprise tenants with data-residency requirements) and gives users a clear, bookmarkable, branded URL per tenant. The downside: it requires wildcard DNS/SSL setup and more complex routing logic. JWT-claim-based identification is simpler to implement and works fine for API-only products without a tenant-specific UI domain requirement.

**Q5. How do you handle a user who legitimately belongs to MULTIPLE tenants (e.g. a consultant working with several client organizations)?**

**A.** The JWT/session shouldn't hardcode a single tenant at login if a user can belong to multiple — instead, store the user's list of accessible tenant IDs, and require the client to specify WHICH tenant context they're currently operating in for each request (e.g. via an explicit "switch organization" action that issues a new scoped token, or a tenant-selection header validated against the user's allowed-tenants list server-side). Critically, the server must verify the requested tenant is actually one the authenticated user is a MEMBER of — never trust a client-supplied tenant ID as automatically authorized just because the user is logged in to SOME tenant.

**Q. Tricky interview question**

```javascript
// This endpoint has been in production for months with no reported issues.
// What's the subtle multi-tenant bug, and why did it go unnoticed?
app.get('/api/orders/:id/invoice', requireTenant, tenantDb, async (req, res) => {
  const order = await req.db.findOne('orders', req.params.id); // correctly tenant-scoped
  if (!order) return res.status(404).json({ error: 'Not found' });

  // Fetch the customer info for the invoice — DIFFERENT table, DIFFERENT query
  const customerResult = await pool.query('SELECT * FROM customers WHERE id = $1', [order.customerId]);
  res.json({ order, customer: customerResult.rows[0] });
});
```

**A.** The `order` lookup is correctly tenant-scoped via `req.db.findOne`, but the SECOND query (fetching `customers`) uses the raw `pool.query` directly, bypassing the `TenantScopedDb` wrapper entirely — it has NO `tenant_id` filter at all. If `order.customerId` were ever manipulable or if there's any data-integrity issue where a `customerId` could point to a record belonging to a DIFFERENT tenant (e.g. due to a prior bug, a migration error, or an admin tool bug that created cross-tenant references), this query would happily return that other tenant's customer data with no isolation check. This went unnoticed because in NORMAL operation, `order.customerId` always correctly points to a same-tenant customer — the bug only manifests under edge cases (data corruption, a separate bug elsewhere) that monitoring hadn't yet surfaced. The broader interview lesson: EVERY database query touching tenant-scoped tables must go through the scoped-query layer, with NO exceptions for "just this one related lookup" — consistency of the discipline matters more than any single query being individually correct.

## [288. Build Audit Log System](../13-interview-problems/288-build-audit-log-system.md)

**Q1. Why should audit logs be stored separately from the main application database?**

**A.** Separation provides defense-in-depth: if the main application database is compromised (SQL injection, stolen credentials, insider threat with full DB access), a SEPARATE audit store (different credentials, different infrastructure, possibly write-once storage like S3 with object lock) means the attacker can't simply delete the evidence of their own actions along with everything else. It also prevents audit-log write volume/growth from impacting the performance of the primary transactional database, and allows different retention/backup policies suited to compliance needs (years of audit history vs. typical application data retention).

**Q2. What's the difference between application logs (Winston/Pino output) and audit logs, and why not just use one for both?**

**A.** Application logs are typically high-volume, unstructured/semi-structured, developer-facing, and rotated/discarded quickly (days to weeks) — meant for debugging and operational monitoring. Audit logs are a deliberately curated SUBSET of events (specifically ones with accountability/compliance significance), structured consistently (same schema for every entry), retained for much longer (often years, per regulation), and must support reliable investigator queries ("all actions by user X"). Mixing them means either audit-relevant events get lost in rotation, or you're retaining ALL verbose debug logs for years unnecessarily (expensive, and makes genuine investigation harder due to noise).

**Q3. How would you ensure audit log integrity — proving logs haven't been tampered with after the fact?**

**A.** Options with increasing strength: (1) Database-level permission restrictions (`REVOKE UPDATE, DELETE`) preventing modification through normal access. (2) Write-once storage (S3 Object Lock in compliance mode, or append-only log files with restricted filesystem permissions). (3) Cryptographic hash-chaining — each log entry includes a hash of the PREVIOUS entry (similar to a blockchain's structure), so altering any historical entry breaks the hash chain for everything after it, making tampering detectable even if direct deletion/editing were somehow possible. Most systems use layer (1) and (2); hash-chaining (3) is reserved for the highest-compliance-bar systems (e.g. certain financial/legal audit requirements).

**Q4. How do you balance audit log verbosity with storage cost and query performance at scale?**

**A.** Only log genuinely AUDITABLE actions (not every single read/GET request — focus on mutations and sensitive access), store only the FIELDS THAT CHANGED rather than entire before/after record snapshots (as the advanced example's `changedFields` diffing does), index on commonly-queried fields (`actor_id`, `resource_type + resource_id`, `created_at`) for fast investigator queries, and implement a tiered retention strategy — recent logs (e.g. last 90 days) in fast, queryable storage, older logs archived to cheaper cold storage (S3 Glacier) that's still retrievable for compliance but not optimized for frequent querying.

**Q5. Should audit logging happen synchronously (blocking the main request) or asynchronously?**

**A.** For most use cases, audit logging should NOT block the primary operation's response — log asynchronously (fire-and-forget, or via a background queue) so a slow/failing audit-log write doesn't degrade the user-facing API's latency or availability. However, for the HIGHEST-compliance-bar actions (e.g. an irreversible financial transaction), some systems intentionally make the audit write part of the SAME database transaction as the business mutation (ensuring the audit record and the actual change either both succeed or both roll back together) — trading a small latency cost for the guarantee that no mutation can ever happen without a corresponding audit entry, even under partial failures.

**Q. Tricky interview question**

```javascript
// This audit log entry looks correct. What's missing that would matter for a real investigation?
await auditLogger.log({
  actorId: req.user.id,
  action: 'user.role_changed',
  resourceId: targetUserId,
  before: { role: 'member' },
  after: { role: 'admin' },
});
// A week later, security needs to investigate: was this role change legitimate?
```

**A.** The entry captures WHO (actorId), WHAT (role changed member→admin), and WHICH record — but is missing crucial CONTEXT for a real investigation: the actor's IP address and user agent (was this done from a known office IP or a suspicious location?), a request correlation ID (to cross-reference with other logs/traces from the same request), and WHY (was there an approval ticket/reason field associated with this privilege escalation? Many compliance-grade systems require a `reason` or `ticketId` field for sensitive actions like granting admin access). Without IP/metadata, investigators can't distinguish "the legitimate admin did this from the office" from "someone's compromised session did this from an unusual location" — the `metadata` field (as included in the advanced example) exists specifically to capture this investigative context that the core who/what/when alone doesn't provide.

## [289. Build Notification Service](../13-interview-problems/289-build-notification-service.md)

**Q1. Why use a queue instead of calling providers directly from the request?**

**A.** Queues decouple the fast "business write" path from slow third-party API calls, enable automatic retries with backoff, provide back-pressure control (don't overload Twilio/SES), and let you scale notification workers independently from the API servers.

**Q2. How do you handle a user who wants to turn off SMS but keep email?**

**A.** Store per-user, per-channel preferences in a DB table (userId, channel, enabled). The notification worker checks preferences before sending each channel, skipping disabled ones. Also respect legal opt-outs (e.g., TRAI DND regulations in India) by checking a separate consent flag.

**Q3. How do you prevent duplicate notifications if a job is retried?**

**A.** Use idempotency keys — before sending, check (and set) a "notification_sent:{jobId}" flag in Redis with a TTL. If already sent, skip. Also design provider calls to be idempotent where the provider supports a client-generated message ID.

**Q4. How would you template multi-language notifications?**

**A.** Store templates keyed by `(templateName, locale)` in DB or files, resolve locale from user profile, and use a templating engine (Handlebars/EJS) to interpolate variables. Fallback to a default locale ('en') if a translation is missing.

**Q5. How do you monitor notification delivery health?**

**A.** Track metrics per channel/provider: sent count, failure count, latency, bounce/delivery webhooks from provider (SES bounce, Twilio delivery status callback). Alert when failure rate crosses a threshold; store delivery logs for audit/support queries.

**Q. Tricky interview question**

```javascript
const { EventEmitter } = require('events');
const bus = new EventEmitter();

bus.on('notify', async (data) => {
  throw new Error('boom'); // thrown inside an async listener
});

bus.emit('notify', {});
console.log('after emit');
```

**A.** `"after emit"` prints, then the process crashes with an **unhandled promise rejection** (or `uncaughtException` depending on Node version/flags). `EventEmitter.emit` is synchronous and does NOT await async listeners — it just calls them and moves on. Since the listener is `async`, the thrown error becomes a rejected Promise that nobody `.catch()`es, which Node treats as an unhandled rejection. This is why production notification workers never throw inside raw EventEmitter listeners directly — they wrap handlers in try/catch or use a queue library (BullMQ) that properly awaits and catches job processor errors.

## [290. Build URL Shortener API](../13-interview-problems/290-build-url-shortener-api.md)

**Q1. How do you choose between hash-based codes and auto-increment + base62 codes?**

**A.** Auto-increment + base62 guarantees no collisions and very short codes early on, but requires a centralized counter (or distributed ID generator like Snowflake) and can leak growth rate. Hash-based codes are stateless and parallelizable but need collision handling. Most production systems use a distributed unique ID (DB sequence, Snowflake ID, or UUID shortened) then base62-encode it.

**Q2. How do you handle 10,000 redirects/second?**

**A.** Put a Redis (or CDN edge) cache in front of the DB for shortCode -> longUrl lookups since reads vastly outnumber writes. Use read replicas for DB fallback. Keep the redirect handler lightweight — no heavy middleware, async-log clicks instead of blocking on a DB write.

**Q3. How would you add link expiry?**

**A.** Store `expiresAt` with each row; check it on resolve and treat expired as 404. Set Redis cache TTL to match expiry, so expired links auto-evict without a cleanup job. Optionally run a background job to purge expired rows from the DB.

**Q4. How do you prevent abuse (e.g., shortening malicious/phishing URLs)?**

**A.** Validate URL scheme (http/https only), check against a blocklist/Google Safe Browsing API before creating the short link, rate-limit the `/shorten` endpoint per IP/API key, and allow reporting + disabling malicious codes.

**Q5. Custom aliases — how do you support `short.ly/my-brand` instead of a random code?**

**A.** Allow an optional `customAlias` field in the request; check uniqueness in DB (unique constraint), fall back to auto-generated code if taken or not provided. Validate alias characters (alphanumeric + hyphen only) to avoid path-traversal or XSS-prone values.

**Q. Tricky interview question**

```javascript
// Two requests arrive at the exact same millisecond for the SAME long URL
createShortUrl('https://example.com/a');
createShortUrl('https://example.com/a');
```

**A.** If the hash function uses only `url + Date.now()` and both calls land in the same millisecond, they could generate the **same code**, causing a collision. The fix shown in the advanced example mitigates this with a `while (await db.find(code))` collision-retry loop plus an `attempt` salt — but a truly race-safe system should rely on a DB-level unique constraint on `shortCode` and catch the duplicate-key error to retry, since two concurrent requests could both pass the "not found" check before either insert completes (a classic TOCTOU race). The robust answer: use `INSERT ... ON CONFLICT` / unique index + retry, not just an application-level check.

## [291. Build Payment API (Stripe/Razorpay)](../13-interview-problems/291-build-payment-api-stripe-razorpay.md)

**Q1. Why must webhook signature verification use the raw request body?**

**A.** The gateway computes the HMAC signature over the exact bytes it sent. If Express (or any middleware) parses the body to JSON and you re-serialize it to verify, whitespace/key-ordering differences produce a different byte string, making the signature mismatch even for a legitimate request. You must capture and verify against the untouched raw bytes.

**Q2. What's the difference between a payment "authorized" and "captured" state (Stripe/Razorpay)?**

**A.** "Authorized" means the bank has reserved the funds but money hasn't moved yet (common for pre-auth flows like hotel bookings). "Captured" means the funds are actually transferred to the merchant. Some integrations auto-capture; others require an explicit capture API call within a time window (e.g., 5 days), useful for order-confirmation-before-charge flows.

**Q3. How do you handle a payment that's captured but your server crashes before updating the DB?**

**A.** Design the webhook handler to be safely retried — gateways retry undelivered/failed webhooks automatically. Also implement a periodic reconciliation job that polls the gateway's API for recent payments and cross-checks against your DB for any "paid at gateway but pending in DB" mismatches, self-healing the gap.

**Q4. How do you prevent a user from double-paying by clicking "Pay" twice quickly?**

**A.** Disable the pay button immediately on click (frontend), and more importantly, use a unique `receipt`/idempotency key per checkout attempt on the gateway's order-creation API so duplicate order-creation calls with the same key return the same order instead of creating two.

**Q5. How would you implement refunds?**

**A.** Call the gateway's refund API with the original `paymentId` and amount (full or partial), store a `refund` record linked to the payment, and listen for a `refund.processed` webhook to confirm completion since refunds can also be asynchronous (especially for bank transfers/UPI).

**Q. Tricky interview question**

```javascript
// Gateway retries a webhook delivery (network blip) -> same event arrives TWICE
processWebhookEvent({ event: 'payment.captured', payload: { payment: { entity: { id: 'pay_1', order_id: 'order_1' } } } });
processWebhookEvent({ event: 'payment.captured', payload: { payment: { entity: { id: 'pay_1', order_id: 'order_1' } } } });
```

**A.** Without an idempotency check, the second call would re-trigger downstream side effects (sending a second receipt email, double-crediting a wallet, re-releasing inventory) even though it's the SAME payment. The advanced example guards this with `db.processedPayments.has(paymentId)` — webhooks are "at-least-once delivery" by design (gateways retry on timeout/non-200), so your handler MUST be idempotent, keyed by the gateway's unique payment/event ID, not just the order ID.

## [292. Build OTP System](../13-interview-problems/292-build-otp-system.md)

**Q1. Why hash the OTP before storing it instead of storing it in plaintext?**

**A.** Defense in depth — if Redis/DB is compromised or logs leak, plaintext OTPs could be used within their validity window to hijack accounts. Hashing (even with a fast hash like SHA-256, since OTPs are short-lived and rate-limited, unlike passwords) prevents direct reuse from a data dump.

**Q2. How do you prevent SMS-bombing (someone spamming OTP requests to a victim's phone)?**

**A.** Rate-limit OTP requests per phone number (e.g., max 3 per 10 minutes) AND per IP/device, use CAPTCHA on repeated requests, and consider exponential backoff between allowed requests (1st instant, 2nd after 30s, 3rd after 2min).

**Q3. Should OTP verification be case-sensitive or allow leading zeros to be dropped?**

**A.** Always compare as exact strings with leading zeros preserved (`"007123"`, not `7123`) — store and compare as zero-padded strings, not numbers, to avoid `parseInt` stripping leading zeros and causing false negatives.

**Q4. How do you handle OTP for email vs SMS differently?**

**A.** Same core logic (generate, hash, store, verify, rate-limit), but email delivery is typically slower/less reliable for time-sensitive OTP, so some systems use a longer TTL for email (10-15 min) vs SMS (5 min), and may offer a magic-link alternative for email instead of a numeric code.

**Q5. How would you scale this across multiple server instances?**

**A.** Store OTP state in a shared store (Redis) rather than in-memory `Map`, as shown in the advanced example — this ensures any server instance handling the verify request sees the same state as the one that handled the request-OTP call, which is essential in a load-balanced multi-instance deployment.

**Q. Tricky interview question**

```javascript
// Two requests happen in quick succession for the same phone:
await requestOtp('+919999999999', sms); // generates OTP "123456", stores in Redis
await requestOtp('+919999999999', sms); // generates OTP "654321", OVERWRITES the key
// User receives BOTH SMS messages but only the SECOND OTP is valid now.
verifyOtp('+919999999999', '123456'); // what happens?
```

**A.** It returns `{ success: false, reason: 'Incorrect OTP' }` (and burns an attempt) — because the second `requestOtp` call **overwrote** the Redis key with a new hash, invalidating the first OTP even though the user has a valid-looking SMS in hand. This is actually correct, expected behavior (only the latest OTP should ever be valid), but it's a common source of user confusion/support tickets ("I entered the right code!") when double-tapping "Resend OTP" — good UX disables the resend button for a cooldown period to avoid this.

## [293. Implement Event Emitter](../13-interview-problems/293-implement-event-emitter.md)

**Q1. Why does `emit()` call listeners synchronously instead of queuing them as microtasks?**

**A.** Node's real `EventEmitter.emit()` is intentionally synchronous — it calls every listener immediately, in registration order, before returning. This gives predictable ordering and avoids surprises where code after `emit()` runs before listeners do. If you need async behavior, listeners themselves can be async functions, but `emit()` doesn't await them.

**Q2. What happens if you emit an 'error' event with no listeners attached, in Node's real EventEmitter?**

**A.** Node throws the error synchronously (crashing the process if uncaught), specifically because 'error' is treated as a special event — this is a deliberate design to force developers to handle errors explicitly rather than silently swallowing them.

**Q3. How would you implement a `once` listener without wrapping it in an extra function?**

**A.** You generally can't avoid a wrapper cleanly, because `once` needs to call `off` upon firing — but since `off` typically matches by function reference, the wrapper must either be returned/tracked or store a reference to the original (as shown via `wrapper.original`) so that calling `off(event, originalListener)` can also find and remove the wrapped version.

**Q4. Why does Node warn about "possible EventEmitter memory leak detected"?**

**A.** Because each `.on()` call without a matching cleanup accumulates listeners in the array — in long-running servers, repeatedly attaching listeners (e.g., inside a request handler without removing old ones) causes unbounded memory growth and, eventually, the listeners firing many times for a single event. The default cap of 10 is a sane heuristic trip-wire, adjustable via `setMaxListeners()`.

**Q5. How is Node's `Stream`, `http.Server`, and `process` all related to EventEmitter?**

**A.** They all **extend** `EventEmitter` internally. `http.Server` emits `'request'`, `'connection'`, `'close'`; streams emit `'data'`, `'end'`, `'error'`; `process` emits `'exit'`, `'uncaughtException'`. Understanding EventEmitter internals (like you built here) directly explains how these core Node APIs notify your code of lifecycle events.

**Q. Tricky interview question**

```javascript
const emitter = new MyEventEmitter();

emitter.once('greet', () => console.log('hello once'));
emitter.emit('greet'); // fires -> removes itself
emitter.emit('greet'); // ???

// Separately:
function fn() { console.log('fn called'); }
emitter.on('x', fn);
emitter.on('x', fn); // same function reference added TWICE
emitter.emit('x');
emitter.off('x', fn); // removes only ONE instance
emitter.emit('x');
```

**A.** First block: only `"hello once"` prints once — the second `emit('greet')` finds no listeners since `once` removed itself after firing. Second block: `emit('x')` after double `on(fn)` prints `"fn called"` **twice** (same function registered twice = two separate array entries, both fire). After one `off(x, fn)`, only ONE instance is removed (because of `indexOf` + `splice` removing just the first match), so the final `emit('x')` still prints `"fn called"` **once more** — this mirrors Node's real `EventEmitter` behavior exactly, and is a common gotcha: `off`/`removeListener` only removes ONE matching instance per call, not all of them.

## [294. Implement Rate Limiter](../13-interview-problems/294-implement-rate-limiter.md)

**Q1. Compare fixed window, sliding window, and token bucket algorithms.**

**A.** Fixed window: simplest, but allows 2x burst at window boundaries. Sliding window: smooths boundaries by weighting previous window's count, more accurate but slightly more computation. Token bucket: tokens refill continuously at a fixed rate, allows controlled bursts up to bucket capacity while enforcing a long-term average rate — generally preferred in production APIs.

**Q2. How do you rate-limit per-user AND per-IP simultaneously?**

**A.** Apply two independent rate limiter checks in the middleware chain — one keyed by `req.user.id` (if authenticated) and one keyed by `req.ip` — and reject if EITHER limit is exceeded. This protects against both a single compromised account and a single IP running many accounts.

**Q3. Why use Redis instead of an in-memory counter for rate limiting in production?**

**A.** Production APIs run multiple instances behind a load balancer; an in-memory counter is per-process, so the "global" limit effectively multiplies by the number of instances. Redis (or similar shared store) gives a single source of truth so limits hold true cluster-wide, and Redis's atomic operations (INCR, Lua scripts) avoid race conditions.

**Q4. How should a rate-limited response communicate retry timing to the client?**

**A.** Return HTTP 429 with a `Retry-After` header (seconds until next allowed request) and optionally `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset` headers so well-behaved clients can back off intelligently instead of retrying immediately and making things worse.

**Q5. How would you rate-limit a GraphQL API differently from REST?**

**A.** Since a single GraphQL request can contain many nested queries/mutations, simple request-count limiting is insufficient — you typically compute a "query cost" (based on query complexity/depth/field count) and rate-limit on cumulative cost per time window (a token bucket where each query consumes variable tokens based on its complexity), rather than treating every request as equal cost.

**Q. Tricky interview question**

```javascript
// Fixed-window limiter: max 5 requests per 10-second window.
// A client sends 5 requests at t=9.9s (end of window 1), then 5 more at t=10.1s (start of window 2).
```

**A.** All 10 requests get through — because the fixed-window algorithm resets the count the instant the window boundary passes, a client can send `maxRequests` right before a boundary and `maxRequests` again right after, effectively doubling their allowed rate in a short burst around the boundary. This is the classic "boundary burst" flaw of fixed windows. The fix: use a **sliding window** (weight the previous window's count proportionally into the current one) or a **token bucket** (continuous refill, no hard reset boundary) — both of which smooth out this burst behavior, which is why production systems (Razorpay, Stripe) prefer token/leaky bucket over naive fixed windows.

## [295. Implement LRU Cache](../13-interview-problems/295-implement-lru-cache.md)

**Q1. Why combine a Map with a doubly linked list instead of just one data structure?**

**A.** A Map alone gives O(1) key lookup but no cheap way to track/reorder "recency" without scanning. A linked list alone gives O(1) reordering (moving nodes) but O(n) key lookup to find the node. Combining both gives O(1) for everything: Map gives direct node references, linked list gives O(1) move-to-front/remove-from-tail.

**Q2. Why use sentinel head/tail nodes instead of tracking head/tail as plain `null`-able references?**

**A.** Sentinels eliminate special-case code for empty lists or single-node lists — every real node always has both a `prev` and `next` (even if one points to a sentinel), so `_remove`/`_insertAtHead` never need null checks. This significantly simplifies and de-bugs the implementation.

**Q3. How does Redis implement LRU-like eviction at scale, and is it exact LRU?**

**A.** Redis uses an **approximated LRU** by default — rather than tracking exact access order for every key (expensive at scale), it samples a small set of keys and evicts the one with the oldest access timestamp among the sample. This trades perfect accuracy for much lower memory/CPU overhead, which is acceptable because approximate LRU behaves statistically close to true LRU.

**Q4. What's the time/space complexity of this LRU implementation?**

**A.** `get` and `put` are both O(1) time. Space is O(capacity) — one Map entry + one linked list node per cached item, bounded by the fixed capacity.

**Q5. How would you make this LRU cache thread-safe / usable across concurrent async operations in Node.js?**

**A.** Node.js is single-threaded for JS execution, so this implementation is inherently safe from traditional race conditions within one process — operations complete synchronously without interleaving. The real concern is multi-process/distributed caching (multiple Node instances), which requires a shared external cache like Redis instead of this in-process structure.

**Q. Tricky interview question**

```javascript
const cache = new LRUCache(2);
cache.put(1, 'A');
cache.put(2, 'B');
cache.get(1);        // touches key 1 -> now most recently used
cache.put(3, 'C');   // cache full, must evict -> which key?
console.log(cache.get(2)); // ?
console.log(cache.get(1)); // ?
```

**A.** `cache.get(2)` returns `-1` and `cache.get(1)` returns `'A'`. Reasoning: after `put(1,'A')` and `put(2,'B')`, order (most→least recent) is `[2, 1]`. Then `get(1)` touches key 1, moving it to the front: `[1, 2]` — meaning key `2` is now the LEAST recently used. `put(3, 'C')` triggers eviction since capacity is 2, and evicts the LRU item — key `2`, not key `1`. This trips up people who assume "oldest inserted" is evicted (FIFO) rather than "least recently accessed" (LRU) — `get()` calls change recency, not just `put()` calls.

## [296. Implement Pub/Sub](../13-interview-problems/296-implement-pub-sub.md)

**Q1. What's the difference between Pub/Sub and a message queue (like RabbitMQ work queues)?**

**A.** Pub/Sub broadcasts each message to ALL current subscribers of a topic (fan-out, zero or more receivers). A queue typically delivers each message to exactly ONE consumer among a competing group (load-balanced work distribution), and messages persist until consumed/acked. Pub/Sub is for "notify everyone interested"; queues are for "process this job exactly once."

**Q2. How would you implement wildcard topic subscriptions (e.g., subscribing to `order.*` to catch `order.placed`, `order.cancelled`, etc.)?**

**A.** Store subscriptions with their pattern, and on publish, iterate registered patterns checking if the published topic matches (convert wildcard pattern to regex: `order.*` → `/^order\..*$/`), delivering to all matching subscriber sets. Redis supports this natively via `PSUBSCRIBE` with glob-style patterns.

**Q3. Why can't a single Redis connection both subscribe and run other commands?**

**A.** Once a Redis client issues `SUBSCRIBE`, the connection enters a special pub/sub mode where the server starts actively pushing messages down that same socket; the client/server protocol in this mode restricts the command set available (mostly just (un)subscribe variants and PING), so you need a separate connection for normal read/write commands.

**Q4. How do you make Pub/Sub reliable (not lose messages if a subscriber is briefly down)?**

**A.** Switch to a persistence-backed primitive: Redis Streams (`XADD`/`XREAD` with consumer groups, which remember each consumer's last-read position) or a full message broker like Kafka/RabbitMQ, where messages are stored until explicitly acknowledged, allowing late or restarted consumers to catch up.

**Q5. In a microservices architecture, when would you choose Pub/Sub over direct REST calls between services?**

**A.** When the producer shouldn't need to know or care who consumes an event, when you expect to add new consumers over time without touching the producer, and when a single event logically triggers multiple independent reactions (notification + analytics + inventory) that shouldn't block each other or the producer's response.

**Q. Tricky interview question**

```javascript
// Process A subscribes to 'order.placed'
// Process B publishes to 'order.placed' BEFORE Process A has finished subscribing (race at startup)
```

**A.** Process A will **miss** that publish entirely. Redis Pub/Sub (like most basic pub/sub systems) has no message buffering or persistence — a message published to a channel is delivered only to subscribers connected and subscribed AT THAT EXACT MOMENT. If the subscription call (`SUBSCRIBE`) hasn't completed on the Redis server before the `PUBLISH` happens, that message is simply gone for that subscriber. This is a critical distinction from queue systems (RabbitMQ, Kafka, Redis Streams) where messages are durably stored and consumers can catch up on backlog — pub/sub trades durability for simplicity and low latency.

## [297. Event Loop Output Questions](../13-interview-problems/297-event-loop-output-questions.md)

**Q1. What are the six phases of the Node.js Event Loop, in order?**

**A.** Timers → Pending callbacks (I/O error callbacks) → Idle/Prepare (internal) → Poll (I/O callbacks, waits here if nothing else to do) → Check (`setImmediate`) → Close callbacks (`socket.on('close')`). Microtasks (nextTick + Promises) drain between EVERY phase transition and after every individual callback.

**Q2. Why does `process.nextTick` run before Promise callbacks in Node.js specifically?**

**A.** Node.js implements two separate microtask queues: the "nextTick queue" and the "Promise/microtask queue". By design, Node fully drains the nextTick queue before processing ANY promise microtask, at every checkpoint. This is Node-specific behavior (not part of the ECMAScript spec) — browsers only have the Promise microtask queue, no `process.nextTick` equivalent with this priority.

**Q3. Can `process.nextTick` callbacks cause starvation of the Event Loop?**

**A.** Yes — if a `nextTick` callback recursively schedules another `nextTick`, it can create an infinite loop that NEVER lets the Event Loop proceed to I/O, timers, or anything else, effectively starving the whole application (this is a documented footgun; `setImmediate` recursion doesn't have this problem since it yields to the Poll phase each cycle).

**Q4. In what phase does `setImmediate` run relative to I/O callbacks?**

**A.** `setImmediate` runs in the "Check" phase, which comes immediately after the "Poll" phase (where I/O callbacks like `fs.readFile` run) in the SAME loop iteration. This is why calling `setImmediate` inside an I/O callback deterministically fires before any `setTimeout(fn, 0)` scheduled in the same callback — the timer has to wait for the NEXT loop iteration's Timers phase, while `setImmediate` runs in the Check phase of the CURRENT iteration.

**Q5. How would you debug a real production issue where callbacks seem to run "out of order"?**

**A.** Add `console.log` with precise labels at every scheduling point AND every execution point (not just execution), use `async_hooks` or `--trace-sync-io` for deeper tracing, and mentally simulate: synchronous code first, then nextTick queue fully, then Promise queue fully, then proceed through macrotask phases — draining micro-queues after every single macrotask callback.

**Q. Tricky interview question**

```javascript
// The ultimate combo question:
console.log('start');

setTimeout(() => console.log('timeout 1'), 0);

Promise.resolve()
  .then(() => {
    console.log('promise 1');
    process.nextTick(() => console.log('nextTick inside promise'));
  })
  .then(() => console.log('promise 2'));

process.nextTick(() => {
  console.log('nextTick 1');
  Promise.resolve().then(() => console.log('promise inside nextTick'));
});

console.log('end');
```

**A.** Output is: `start`, `end`, `nextTick 1`, `promise 1`, `promise inside nextTick`, `nextTick inside promise`, `promise 2`, `timeout 1`.
Walkthrough: (1) Sync code runs first: `start`, `end`. (2) Microtask queue drains — `nextTick 1` runs (nextTick queue has priority), which SCHEDULES a new promise `.then` (queued to microtask/promise queue, processed after current nextTick queue empties but this is added to the END of the promise queue). (3) Then the already-queued `promise 1` .then callback runs, printing `promise 1`, and schedules `nextTick inside promise` — crucially, Node checks the nextTick queue again before continuing the promise queue (nextTick ALWAYS jumps ahead of pending promise callbacks), so `promise inside nextTick` (queued in step 2) actually resolves after `promise 1`'s nextTick is processed. The key insight: **every time the nextTick queue is non-empty, it fully drains before the next promise microtask runs**, even mid-way through chained `.then()` calls. (4) Finally, after all microtasks settle, `timeout 1` runs in the Timers phase.

## [298. Async/Await Tricky Questions](../13-interview-problems/298-async-await-tricky-questions.md)

**Q1. Does `await` block the entire Node.js process/thread?**

**A.** No. `await` only pauses the execution of the CURRENT async function, yielding control back to the Event Loop. Other code (other requests, timers, I/O callbacks) continues to run normally while that function is "paused" waiting for its Promise to settle. This is the entire point of async/await — non-blocking concurrency with synchronous-looking syntax.

**Q2. What happens if you `await` a value that's not a Promise, like `await 5`?**

**A.** JavaScript automatically wraps it as `Promise.resolve(5)` and resolves immediately — execution still yields to the microtask queue (as shown in the tricky question above) before continuing, meaning even a trivial `await` introduces an asynchronous boundary.

**Q3. What's the difference between `Promise.all`, `Promise.allSettled`, `Promise.race`, and `Promise.any`?**

**A.** `Promise.all` resolves with all results IF all succeed, rejects immediately on the FIRST failure (losing other results). `Promise.allSettled` always resolves with an array of `{status, value|reason}` for every promise, regardless of failures. `Promise.race` settles as soon as the FIRST promise settles (resolve or reject). `Promise.any` resolves as soon as the FIRST promise FULFILLS, only rejecting if ALL reject.

**Q4. How do you add a timeout to an `await`ed operation that might hang forever?**

**A.** Race it against a timeout promise: `await Promise.race([actualOperation(), new Promise((_, reject) => setTimeout(() => reject(new Error('timeout')), 5000))])`. Whichever settles first wins; if the timeout fires first, the actual operation's eventual settlement is simply ignored (though it keeps running in the background unless explicitly cancelled, e.g., via `AbortController`).

**Q5. Why can an unhandled promise rejection crash a Node.js process (since Node 15)?**

**A.** Prior to Node 15, unhandled rejections only printed a deprecation warning. Since Node 15, by default, an unhandled rejection triggers the same behavior as an uncaught exception — terminating the process — because silently swallowing a failed async operation is considered dangerous (state may be inconsistent). This is why EVERY async operation that can fail must have a `.catch()` or be inside a `try/catch` with an `await`.

**Q. Tricky interview question**

```javascript
async function foo() {
  console.log('1');
  await null; // even awaiting a non-promise value still yields to the microtask queue!
  console.log('2');
}

console.log('3');
foo();
console.log('4');

// What's the order?
```

**A.** Output is `3`, `1`, `4`, `2`. Walkthrough: `console.log('3')` runs synchronously. `foo()` is called — it runs synchronously UP TO the first `await`, printing `1`. The moment it hits `await null`, even though `null` isn't a Promise, the `await` operator STILL defers the rest of the function to the microtask queue (JavaScript wraps any awaited value in `Promise.resolve()` internally) — so execution returns control to the caller immediately. `console.log('4')` then runs synchronously. Only after the current synchronous stack fully unwinds does the microtask queue drain, resuming `foo()` to print `2`. This proves: **everything after the first `await` in an async function is effectively deferred, even if you await a plain value, not just a real pending Promise.**

## [299. Stream + Buffer Questions](../13-interview-problems/299-stream-and-buffer-questions.md)

**Q1. What is backpressure in Node.js streams, and why does it matter?**

**A.** Backpressure occurs when a Readable stream produces data faster than a Writable stream can consume it. Without handling it, the writable's internal buffer grows unboundedly, risking out-of-memory crashes. Node signals backpressure via `.write()` returning `false`, and streams should pause production until the subsequent `'drain'` event. `.pipe()` handles this automatically, which is why it's preferred over manual `data`/`write` wiring.

**Q2. What are the four fundamental stream types in Node.js?**

**A.** Readable** (source of data, e.g. `fs.createReadStream`), **Writable** (destination, e.g. `fs.createWriteStream`), **Duplex** (both readable and writable, e.g. TCP sockets), **Transform** (a Duplex stream that modifies data as it passes through, e.g. `zlib.createGzip()`).

**Q3. Why shouldn't you decode (`.toString()`) each data chunk from a UTF-8 text stream independently?**

**A.** Because a multi-byte UTF-8 character can be split across two chunk boundaries (as shown in the tricky question), and decoding an incomplete byte sequence produces replacement characters (`�`), permanently corrupting the data. Use `StringDecoder` (which buffers incomplete trailing bytes across `.write()` calls) or concatenate raw Buffers before decoding.

**Q4. What's the difference between `highWaterMark` for object-mode streams vs byte-mode streams?**

**A.** For byte/buffer streams, `highWaterMark` is the number of BYTES to buffer before backpressure kicks in (default 16KB for fs/network streams). For object-mode streams (`objectMode: true`, used when streaming JS objects instead of bytes), `highWaterMark` is the number of OBJECTS/chunks to buffer, since object sizes vary and byte-counting doesn't apply.

**Q5. How would you process a huge CSV file line-by-line without loading it all into memory?**

**A.** Use `fs.createReadStream(file)` piped into the built-in `readline.createInterface()` (or a CSV-parsing Transform stream), handling each `'line'` event as it arrives. This keeps memory usage proportional to one line/chunk at a time, not the whole file size, and naturally respects backpressure since `readline` consumes the underlying stream properly.

**Q. Tricky interview question**

```javascript
const buf1 = Buffer.from('\u{1F600}'); // 😀 emoji, 4 bytes in UTF-8
console.log(buf1.length); // ?

const half1 = buf1.slice(0, 2);
const half2 = buf1.slice(2, 4);
console.log(half1.toString('utf8')); // ?
console.log(half2.toString('utf8')); // ?
console.log(half1.toString('utf8') + half2.toString('utf8')); // ?
console.log(Buffer.concat([half1, half2]).toString('utf8')); // ?
```

**A.** `buf1.length` is `4` (the 😀 emoji takes 4 bytes in UTF-8, NOT 1 "character" in byte terms). `half1.toString('utf8')` and `half2.toString('utf8')` BOTH print the Unicode replacement character `�` (U+FFFD) — because each half is an INVALID, incomplete UTF-8 byte sequence on its own, and `Buffer.prototype.toString()` replaces undecodable bytes with `�`. Concatenating the two decoded (already-mangled) STRINGS gives `"��"` — two replacement characters, the original emoji is PERMANENTLY LOST because decoding happened too early, per-half. But `Buffer.concat([half1, half2]).toString('utf8')` correctly prints `😀` — because concatenation happens at the BYTE level BEFORE decoding, reconstructing the valid 4-byte sequence first. **Lesson: never decode (`.toString()`) partial buffer chunks independently — concatenate the raw Buffers first, or use `StringDecoder` which tracks incomplete multi-byte sequences across chunks.**

## [300. System Design — Node.js Backend](../13-interview-problems/300-system-design-nodejs-backend.md)

**Q1. Why is Node.js commonly chosen for I/O-bound backends like food delivery/e-commerce APIs specifically?**

**A.** Most such backends spend most of their time waiting on I/O (DB queries, external API calls, network) rather than doing heavy CPU computation. Node's non-blocking Event Loop lets a single process handle thousands of concurrent I/O-bound connections efficiently with low memory overhead compared to a thread-per-request model, and the full-stack JavaScript appeal (shared code/types with frontend) is a bonus for many teams.

**Q2. How would you handle a sudden traffic spike (e.g., a flash sale) in this architecture?**

**A.** Auto-scale the number of Node instances/pods horizontally (Kubernetes HPA based on CPU/request metrics), ensure the cache layer (Redis) absorbs most read traffic so DB isn't the bottleneck, apply stricter rate limiting to prevent any single client from monopolizing capacity, and use a queue to smooth out write bursts (order creation) so downstream services aren't overwhelmed even if the acceptance rate of new orders has to be throttled.

**Q3. How do you ensure payment correctness in this distributed, horizontally-scaled setup?**

**A.** Treat payment gateway webhooks (not frontend callbacks) as the source of truth, process them idempotently keyed by the gateway's payment ID (since multiple instances could theoretically receive retried webhook deliveries), and use DB transactions/unique constraints for the final order-state write so concurrent updates from different instances can't corrupt the order record.

**Q4. What single point of failure risks exist in this design, and how do you mitigate them?**

**A.** The database can be a SPOF — mitigate with read replicas, connection pooling, and failover setups (managed Postgres with automatic failover). Redis can be a SPOF for caching/pub-sub — mitigate with Redis Sentinel/Cluster for high availability. The load balancer itself needs redundancy (multiple LB nodes). Queue brokers (RabbitMQ/Kafka) should run in a clustered/replicated mode, not a single node.

**Q5. How would you add observability to debug a slow order-placement endpoint in production?**

**A.** Structured logging with correlation/trace IDs that follow a request across services (API → queue → worker), distributed tracing (OpenTelemetry/Jaeger) to see latency breakdown across the DB call, cache lookup, and queue enqueue steps, and metrics dashboards (Prometheus/Grafana) tracking p50/p95/p99 latency per endpoint, queue depth, and worker processing time — so you can pinpoint whether the DB, cache, or queue is the bottleneck rather than guessing.

**Q. Tricky interview question**

**Q: "Your Node.js order-service is horizontally scaled across 10 instances behind a load balancer. A customer's app opens a WebSocket to instance #3 to receive live order status updates. The order gets updated by a background worker that happens to publish the update — but that worker isn't guaranteed to be 'close to' instance #3. How does the customer's WebSocket on instance #3 find out about the update?"**

**A.** This is exactly why you need **Redis Pub/Sub (or a similar broker) as a cross-instance fan-out layer**, not just in-process EventEmitter. The background worker publishes `order:status` updates to a Redis channel. EVERY API instance (including instance #3) subscribes to that channel on startup. When instance #3's Redis subscription receives the update, it looks up its LOCAL in-memory map of `orderId -> WebSocket connection` and pushes the update down that specific socket. Without this pattern, instance #3 would have no way of knowing about an event that originated in a totally different process — in-memory EventEmitter alone can't cross process boundaries, which is the core insight this question is testing: horizontal scaling breaks naive "just use an in-process event system" assumptions, and you need a shared, cross-instance messaging layer for anything that must reach a specific client connection pinned to a specific instance.
