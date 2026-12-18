# Auth Security Api Q&A

## Important scenario Q&A

**Q. A retried API request must remain authorized after a role change. Where do you enforce the rule?**

**A.** Recheck current access for the requested action and resource before replaying protected results. Scope idempotency state to actor and operation.

## [54. JWT Authentication](../03-Auth-Security-API/54-JWT-Authentication.md)

**Q1. What is a JWT and how is it verified?**

**A.** A token of the form base64url(header).base64url(payload).signature. The payload carries claims (sub, role, exp, iss, aud). The issuer signs header plus payload with an HMAC secret (HS256) or a private key (RS256/ES256). A server verifies by recomputing or validating the signature with the secret or public key, pinning the expected algorithm, then checking exp, nbf, iss and aud. If valid, it trusts the claims without a DB lookup.

**Q2. Why use short-lived access tokens with refresh tokens?**

**A.** JWTs can't easily be revoked before expiry, so a short lifetime (5–15 min) limits the damage if one is stolen. Refresh tokens are long-lived but stored server-side (hashed), revocable, sent only to the auth endpoint, and rotated on each use, with reuse detection to catch theft. This combines stateless, fast API auth with the ability to log users out, ban them or change roles within minutes.

**Q3. How do you log out a user or revoke a JWT?**

**A.** Revoke the refresh token (delete or mark revoked in the DB) so no new access tokens can be issued. The current access token stays valid until it expires (short). For immediate revocation, keep a Redis denylist of revoked `jti`s with a TTL equal to the remaining lifetime, or compare a per-user `tokenVersion` claim with the current value (cached). On "logout all devices", revoke all refresh tokens and bump tokenVersion.

**Q4. Where should a web app store JWTs? What about mobile?**

**A.** Web: avoid localStorage for long-lived tokens, because any XSS can read it. Prefer HttpOnly, Secure, SameSite cookies for the refresh token (and optionally the access token, then add CSRF protection), or keep the access token in memory and refresh silently via the cookie. Mobile: use the OS secure storage (iOS Keychain, Android Keystore via expo-secure-store or react-native-keychain), never AsyncStorage. In both cases use HTTPS only and short expiry.

**Q5. HS256 vs RS256 — when to use which?**

**A.** HS256 uses one shared secret for signing and verifying. It's simple and fast, fine when a single service both issues and verifies, but every verifier holds the signing power, so a leak anywhere lets an attacker mint tokens. RS256/ES256 use a private key to sign (only the auth server) and a public key to verify (any service, distributed via JWKS), which is better for microservices and third parties and allows key rotation via `kid`. Always pin the algorithm to prevent algorithm-confusion attacks.

## [55. OAuth 2.0](../03-Auth-Security-API/55-OAuth-2.md)

**Q1. What is OAuth 2.0 and what problem does it solve?**

**A.** An authorization framework for delegated access. A client app obtains a scoped, time-limited access token from an authorization server, after the resource owner (the user) authenticates there and consents, and uses it to call a resource server's API. It removes the need to share passwords with third-party apps, limits access by scope, and lets users revoke access per app.

**Q2. Explain the Authorization Code flow with PKCE.**

**A.** The client generates a random code_verifier and its SHA-256 code_challenge, then redirects the user to the authorize endpoint with client_id, redirect_uri, scopes, state and the challenge. The user logs in and consents, and the auth server redirects back with a short-lived authorization code. The client validates state and posts the code plus code_verifier (plus a secret if confidential) to the token endpoint. The server checks the verifier against the challenge and returns access and refresh tokens (plus an ID token with OIDC). PKCE stops an intercepted code from being redeemed by an attacker. It's mandatory for mobile and SPA public clients.

**Q3. What's the difference between authentication and authorization, and where does OAuth fit?**

**A.** Authentication proves who the user is. Authorization decides what they may access. OAuth 2.0 is an authorization protocol: an access token says "this client may do X on the user's behalf", not reliably who the user is. Using OAuth access tokens as proof of identity led to vulnerabilities, so OpenID Connect adds a standard authentication layer on top: an ID token (a signed JWT) and a userinfo endpoint.

**Q4. Which OAuth flow would you use for (a) a mobile app, (b) a cron job calling an API, (c) a smart TV?**

**A.** (a) Authorization Code + PKCE using the system browser (ASWebAuthenticationSession or Custom Tabs), with tokens in Keychain/Keystore. (b) Client Credentials: the service authenticates as itself with client_id and secret (or a private key JWT or mTLS) and gets a scoped token, with no user involved. (c) The Device Authorization grant: the TV shows a code and URL, the user approves on their phone, and the TV polls the token endpoint.

**Q5. Why were the Implicit and Password grants deprecated?**

**A.** Implicit returned access tokens directly in the URL fragment, exposing them to browser history, referrers and malicious scripts, with no way to bind the token to the client and no refresh tokens. Code + PKCE now works safely in browsers. The Password grant requires the app to collect the user's credentials directly, which defeats OAuth's purpose, trains users to type passwords into third-party apps, and can't support MFA or SSO properly. OAuth 2.1 removes both.

## [56. OpenID Connect (OIDC)](../03-Auth-Security-API/56-OpenID-Connect.md)

**Q1. What is OpenID Connect and how does it differ from OAuth 2.0?**

**A.** OIDC is an identity layer on OAuth 2.0. OAuth provides delegated authorization through access tokens for APIs. OIDC adds authentication: the `openid` scope makes the provider return an ID token, a signed JWT with standard claims about the user and the login event (iss, sub, aud, exp, nonce, auth_time). It also standardizes discovery, JWKS, the UserInfo endpoint and logout, so login works uniformly across providers and SSO is possible.

**Q2. How do you validate an ID token?**

**A.** Fetch the provider's keys via discovery or `jwks_uri` (cached, rotated by `kid`). Verify the signature with an expected algorithm, check `iss` equals the provider's issuer, `aud` includes your client_id (and `azp` if present), `exp`/`iat` are valid, and `nonce` matches the one you generated for this login. Before trusting the email, require `email_verified`. Then identify the user by the (iss, sub) pair.

**Q3. Should you send the ID token to your backend APIs as a bearer token?**

**A.** No. The ID token's audience is the client application, and it describes a login event. Its purpose is to let the client establish who the user is. APIs should receive access tokens whose audience is the API, with scopes or permissions, or the app's own session or token issued after login. Mixing them causes audience confusion and security issues.

**Q4. Why identify users by `sub` instead of email?**

**A.** `sub` is a stable, unique identifier for the user at that issuer and never changes. Emails can change, be reassigned (corporate addresses reused), be unverified at some providers, or be hidden (Apple private relay). Linking accounts purely by email enables account-takeover attacks. Store (provider/iss, sub) in an identities table, and only link by email when it's verified and from a trusted provider, ideally with user confirmation.

**Q5. How does SSO work with OIDC?**

**A.** All apps trust the same OpenID Provider. When the user first logs into app A, they authenticate at the OP, which sets its own session cookie. When they open app B, it redirects to the OP, which sees the existing session and immediately redirects back with an authorization code without prompting, and B gets its own ID token. Central MFA, password policies and offboarding are enforced at the OP. Single logout uses OIDC front-channel or back-channel logout to notify the apps.

## [57. Session vs Token Auth](../03-Auth-Security-API/57-Session-vs-Token-Auth.md)

**Q1. What's the difference between session-based and token-based authentication?**

**A.** Session-based: the server stores session state (user ID, role) in a store like Redis and gives the client an opaque session ID, usually in an HttpOnly cookie, which is looked up on every request. Token-based: the server issues a self-contained signed token (JWT) carrying claims, which the client sends (usually in the Authorization header) and any server verifies by signature without a lookup. Sessions give easy revocation and fresh data. Tokens give stateless scaling and work across services and mobile.

**Q2. When would you choose sessions over JWTs?**

**A.** For browser-based web apps on a single site or monolith (server-rendered pages or an SPA with a BFF), where cookies work naturally, HttpOnly cookies protect against token theft via XSS, and instant logout or revocation and immediate role changes matter (admin panels, banking web). Redis-backed sessions scale horizontally fine. JWTs add revocation complexity there without much benefit.

**Q3. When are tokens better?**

**A.** Mobile apps (no natural cookie jar across domains), APIs consumed by third parties, microservices where many services must authenticate requests without a shared session store, cross-domain or multi-region setups, and server-to-server calls. Use short-lived access tokens with rotating, revocable refresh tokens to recover revocation ability.

**Q4. Cookies are vulnerable to CSRF and localStorage is vulnerable to XSS — what's the safest web setup?**

**A.** Store credentials in HttpOnly, Secure cookies (JS can't read them, so XSS can't exfiltrate them) with `SameSite=Lax` or `Strict`, and add CSRF tokens for state-changing requests or rely on strict SameSite plus Origin checks. Keep any access token in memory only and obtain it via a refresh-cookie endpoint, or use a BFF so tokens never reach the browser. Prevent XSS with a CSP, output encoding, and avoiding `dangerouslySetInnerHTML`. Never put long-lived tokens in localStorage.

**Q5. How do you implement "log out from all devices"?**

**A.** Sessions: track session IDs per user (a Redis set) and delete them all. Tokens: revoke all refresh tokens for the user in the DB, and to kill current access tokens immediately, bump a per-user `tokenVersion` (checked against a cached value) or add the active `jti`s to a denylist until expiry. Then require re-login. Also show active sessions or devices to the user so they can revoke individually.

## [58. RBAC — Role Based Access Control](../03-Auth-Security-API/58-RBAC.md)

**Q1. What is RBAC and why use it?**

**A.** An authorization model where permissions (resource:action) are grouped into roles, and users get roles. It simplifies management (change a role and every holder updates), supports least privilege and separation of duties, makes audits easy ("who has refund:create?"), and centralizes authorization logic instead of scattering ad-hoc checks.

**Q2. What's the difference between authentication and authorization?**

**A.** Authentication verifies identity: who are you (password, OTP, OIDC, passkey)? It fails with 401. Authorization decides what an authenticated identity may do: may this user cancel this order? It fails with 403. RBAC, ABAC and ReBAC are authorization models.

**Q3. What is IDOR and how does RBAC relate to it?**

**A.** Insecure Direct Object Reference: an endpoint uses an ID from the request (`/orders/124`) without checking that the user is allowed to access that specific object, so users can read or modify others' data by changing IDs. RBAC answers "can customers read orders?" but not "is this their order?". Prevent IDOR with ownership or scope checks on every resource access, ideally in the query itself (`WHERE id=? AND user_id=?`), plus non-guessable IDs as defence in depth.

**Q4. RBAC vs ABAC vs ReBAC — when to use which?**

**A.** RBAC for clear, stable job functions with coarse permissions (admin, support, customer). It's simple and auditable, but gets "role explosion" for fine-grained rules. ABAC for rules depending on attributes and context (amount ≤ 500, same region, working hours, device trust). It's flexible but harder to audit. ReBAC for permissions derived from relationships and hierarchies (documents in shared folders, org trees, social sharing), as in Google Zanzibar or OpenFGA. Real systems often combine RBAC with ownership and some ABAC conditions.

**Q5. Should you put roles/permissions inside the JWT?**

**A.** Putting the role, or a small set of permissions, in the JWT avoids per-request lookups and works well for coarse checks. But claims become stale until the token expires, so a revoked admin keeps access for up to 15 minutes, and tokens grow large with many permissions. Use short token lifetimes, keep fine-grained or frequently changing permissions in a cached lookup (Redis with invalidation on change), and always perform resource-level ownership checks server-side.

## [59. Rate Limiting](../03-Auth-Security-API/59-Rate-Limiting.md)

**Q1. What is rate limiting and why is it important?**

**A.** Restricting the number of requests a client (identified by user, API key, IP or tenant) can make in a period, and rejecting or delaying the excess with 429. It protects against brute force, scraping and DoS, prevents one client from monopolizing resources, controls costs (SMS, LLM calls), shields downstream dependencies, and enforces business plans or quotas.

**Q2. How do you implement rate limiting across multiple servers?**

**A.** Keep counters or buckets in a shared, fast store (usually Redis) and update them atomically (INCR with EXPIRE, MULTI, or a Lua script for token bucket or sliding window), keyed by client identity and route. Use Redis Cluster or sharding at scale. For very high scale or low latency, use local in-memory buckets with periodic synchronization or a dedicated global rate-limit service, accepting slight inaccuracy. Decide the fail-open vs fail-closed behaviour if the store is unavailable.

**Q3. What should the API return when a client is rate-limited?**

**A.** HTTP 429 Too Many Requests with a `Retry-After` header (seconds or a date), and ideally `RateLimit-Limit`, `RateLimit-Remaining` and `RateLimit-Reset` (or X- variants) on all responses so clients can self-throttle, plus a clear error body. Clients should back off with jitter and retry only idempotent requests.

**Q4. Rate limit by IP or by user? What are the pitfalls?**

**A.** By user or API key for authenticated traffic, since it's accurate and fair. By IP for anonymous endpoints, combined with other signals. IP pitfalls: many legitimate users share one IP (mobile carrier NAT, offices, colleges), while attackers rotate IPs via botnets or proxies. Behind proxies you must use the real client IP (trusted X-Forwarded-For). For sensitive flows, combine per-IP, per-account and per-device limits with CAPTCHA and anomaly detection.

**Q5. How would you protect an OTP endpoint from abuse?**

**A.** Layered limits: per phone number (e.g. 3 per hour, with increasing cooldowns), per IP and per device fingerprint, plus a global circuit breaker on SMS spend. Add CAPTCHA or app attestation (Play Integrity, App Attest) after thresholds, block premium or high-risk country prefixes, and limit verification attempts per OTP (e.g. 5 tries, then invalidate). Use short OTP expiry, monitor delivery and conversion ratios to detect SMS pumping, and consider WhatsApp or flash-call alternatives.

## [60. Token Bucket Algorithm](../03-Auth-Security-API/60-Token-Bucket.md)

**Q1. Explain the token bucket algorithm.**

**A.** Each client has a bucket with capacity B, refilled at R tokens per second. A request consumes tokens (usually one). If enough tokens are present it's allowed, otherwise it's rejected or delayed. The capacity bounds the maximum burst, and the refill rate bounds the long-term average. It's implemented lazily: on each request, add `elapsed × R` tokens (capped at B), then try to subtract the cost.

**Q2. How is token bucket different from a fixed window counter?**

**A.** A fixed window counts requests per calendar window and resets abruptly, so clients can send 2× the limit across a window boundary, and it can't express "allow a short burst but limit the average". The token bucket refills continuously, so there are no boundary spikes, and its burst size is configurable separately from the sustained rate.

**Q3. How would you implement a token bucket in a distributed system?**

**A.** Store `tokens` and `last_refill_ts` per key in Redis and do the refill and consume step atomically in a Lua script (or with a transaction), so concurrent requests on different instances can't double-spend. Expire idle keys. Use server time consistently (the script's `now` from one source, or Redis `TIME`) to avoid clock skew. For extreme scale, use local buckets per instance with a share of the global rate, or a centralized rate-limit service.

**Q4. How do you choose capacity (B) and rate (R)?**

**A.** R is the sustained throughput the backend or business allows per client (from capacity planning, or the plan tier: 10 req/s). B should cover legitimate bursts, such as the number of parallel calls when an app screen loads, or batch operations, without letting a client spike enough to hurt others. Monitor 429 rates and adjust. Use weighted costs for expensive endpoints, and add a second long-window bucket (daily quota) if needed.

**Q5. When would you prefer leaky bucket over token bucket?**

**A.** When the downstream system needs a smooth, constant rate with no bursts: sending to an SMS provider at exactly 50 per second, writing to a fragile legacy system, or network traffic shaping. A leaky bucket queues requests and processes them at a fixed rate (excess dropped when the queue is full). A token bucket is better for user-facing APIs where short bursts are normal and you want to limit the average.

## [61. Leaky Bucket Algorithm](../03-Auth-Security-API/61-Leaky-Bucket.md)

**Q1. Explain the leaky bucket algorithm.**

**A.** Requests enter a fixed-capacity FIFO queue (the bucket) and are processed or forwarded at a constant rate R (the leak). If requests arrive faster than R, they accumulate. When the queue is full, new arrivals are dropped. The output is perfectly smooth regardless of input bursts, at the cost of queueing delay. A "meter" variant tracks a level that drains at R and rejects instead of queuing, which is equivalent to a token bucket (GCRA).

**Q2. Token bucket vs leaky bucket?**

**A.** Both control average rate. A token bucket allows bursts up to its capacity to pass immediately (bursty output), which is good for user-facing APIs. A leaky bucket (as a queue) emits at a constant rate, smoothing bursts into delay, which is good for protecting fragile downstream systems or meeting strict per-second contracts. As meters without a queue, they're mathematically equivalent, with tokens as the inverse of water level.

**Q3. Where would you use a leaky bucket in a real system?**

**A.** Outbound integrations with strict rate limits (SMS, email, push providers, bank and payment partners, third-party APIs), job processing where workers must not exceed DB or partner capacity, smoothing writes to a legacy system, network traffic shaping, and webhook delivery to customers (pace deliveries per endpoint).

**Q4. What are the downsides of the queue-based leaky bucket?**

**A.** Added latency, since requests wait in the queue, which is bad for interactive APIs where users expect fast responses or failures. Memory or storage for the queue, and possible stale work if requests sit too long (add TTLs or deadlines). And a full queue still rejects requests, so you need backpressure signalling to producers. Size the queue by the acceptable wait time (capacity / R = maximum delay).

**Q5. How does Nginx's `limit_req` relate to leaky bucket?**

**A.** Nginx `limit_req` implements a leaky bucket. `rate` is the leak rate. Without `burst`, excess requests are rejected (pure policing). With `burst=N`, up to N excess requests are queued and released at the configured rate (shaping, adding delay). With `burst=N nodelay`, the burst is served immediately but its slots are freed at the rate, which behaves like a token bucket with capacity N.

## [62. Sliding Window Algorithm](../03-Auth-Security-API/62-Sliding-Window.md)

**Q1. What's wrong with fixed window rate limiting?**

**A.** Windows reset at fixed clock boundaries, so a client can use its full quota at the end of one window and again at the start of the next, sending up to 2× the limit in a short span. Traffic also spikes synchronously at window starts across many clients. It's simple and cheap (one counter with a TTL), and acceptable for coarse limits.

**Q2. Explain sliding window log vs sliding window counter.**

**A.** The log stores a timestamp per request (e.g. in a Redis sorted set), removes entries older than the window and counts the rest. It's exact, but memory is O(limit) per client and operations cost more. The counter keeps only the current and previous fixed-window counts and estimates the sliding count as `prev × overlap_fraction + curr`. It's O(1) memory and nearly exact (assuming requests were uniform in the previous window). That's what Cloudflare uses at scale.

**Q3. How would you implement a sliding window limiter in Redis atomically?**

**A.** Put the logic in a Lua script so the read-compute-increment happens atomically on the Redis server. For the counter variant: compute current and previous window keys from time, GET both, compute the weighted estimate, reject if it's at or over the limit, otherwise INCR the current key with an EXPIRE of about 2 windows. For the log variant: ZREMRANGEBYSCORE, ZCARD, conditional ZADD and PEXPIRE inside the script. Use a consistent time source.

**Q4. Sliding window vs token bucket — which would you choose for an API?**

**A.** Both are good O(1) choices. The token bucket explicitly allows bursts up to capacity while enforcing an average rate, which fits clients that naturally send bursts (an app screen load). The sliding window counter enforces "no more than N in any rolling window" with smoother behaviour and simpler semantics for users ("100 per minute"). Many gateways offer both. Pick based on whether bursts are desirable, and expose clear headers either way.

**Q5. Design rate limiting for "5 failed login attempts per account in any 15 minutes, then lock".**

**A.** Use a sliding window log per account key (low volume, needs exactness): on each failure, ZADD the timestamp and ZREMRANGEBYSCORE older than 15 minutes. If ZCARD reaches 5 or more, set a lock key with a 15-minute TTL and reject logins with a generic message. Clear on successful login. Add a per-IP limit to stop credential stuffing across accounts, CAPTCHA after 3 failures, alerts for spikes, and don't reveal whether the account exists.

## [63. API Versioning](../03-Auth-Security-API/63-API-Versioning.md)

**Q1. Why do APIs need versioning, especially for mobile?**

**A.** Clients you don't control (installed mobile apps, partner integrations, other services) can't update in lockstep with your backend. Mobile users run old app versions for months. Breaking changes (renaming or removing fields, changing types or semantics) would crash them. Versioning lets you evolve the API while keeping existing clients working, then retire old versions in a controlled way.

**Q2. What changes are backward-compatible vs breaking?**

**A.** Compatible: adding endpoints, adding optional request parameters, adding response fields, relaxing validation, and adding enum values (if clients are tolerant readers). Breaking: removing or renaming fields or endpoints, changing data types, formats or units, making optional inputs required, tightening validation, changing error formats or status codes, changing default behaviour or ordering, and changing auth. Breaking changes require a new version.

**Q3. URI versioning vs header versioning — which do you prefer?**

**A.** URI major versioning (`/v1`, `/v2`) is explicit, easy to route at gateways and load balancers, cache-friendly, and easy to test with curl or a browser, which is why it's the common pragmatic choice. Header or media-type versioning keeps URLs stable and is more "RESTful", but it's less visible and harder to debug. Date-based header versions (Stripe, GitHub) allow fine-grained evolution with response transformations. Pick one and be consistent. Most changes should be additive anyway.

**Q4. How do you deprecate and remove an old API version safely?**

**A.** Announce with a migration guide and timeline. Add `Deprecation` and `Sunset` headers plus a docs link. Instrument per-version and per-client usage, and contact the remaining heavy users. For mobile, raise the minimum supported app version and show update prompts, then force updates. Run brownouts (short planned disables) to flush out unknown dependents. Remove only after usage is near zero and the sunset date has passed, and keep the code paths isolated so removal is clean.

**Q5. How do you avoid maintaining several full copies of your API code for each version?**

**A.** Keep a single domain or service layer, and version only the edges: per-version controllers or serializers (DTO mappers) that adapt the request and response shapes. Or, like Stripe, generate the latest shape and apply a chain of version-transform functions down to the requested version. Prefer additive changes so versions are rare, and enforce compatibility with OpenAPI diff checks and contract tests in CI.

## [64. Idempotency](../03-Auth-Security-API/64-Idempotency.md)

**Q1. What is idempotency and why does it matter in distributed systems?**

**A.** An operation is idempotent if repeating it has the same effect as doing it once. In distributed systems, clients can't distinguish a failed request from a lost response, and retries happen everywhere (mobile networks, load balancers, SDKs, at-least-once queues, webhooks). Without idempotency, retries cause duplicate charges, orders or messages. With it, retries are safe, which effectively gives exactly-once effects on top of at-least-once delivery.

**Q2. How do you implement an idempotency key for a payment API?**

**A.** The client generates a unique key per logical operation and sends it in an `Idempotency-Key` header on every retry. The server atomically inserts the key (scoped per user, with a request fingerprint) into a store with a unique constraint and status "processing". The first request performs the work and saves the response. Subsequent requests with the same key replay the stored response, return 409 if still processing, or 422 if the payload differs. Keys expire after 24 hours to 7 days. Ideally the business write and key completion are in one transaction.

**Q3. Which HTTP methods are idempotent?**

**A.** GET, HEAD, OPTIONS, PUT and DELETE are idempotent by definition (GET, HEAD and OPTIONS are also safe). POST is not, and PATCH may or may not be, depending on the operation (setting a value is, incrementing isn't). Idempotency is about server state, not identical responses: a second DELETE may return 404, but the state is the same.

**Q4. How do you make message queue consumers idempotent?**

**A.** Assume duplicates. Give each message a unique ID. In the consumer, insert the ID into a processed-messages table inside the same database transaction that applies the effect. If the insert conflicts, skip. ACK only after commit. Alternatively design effects as upserts or state transitions (`UPDATE ... WHERE status='PENDING'`) that are naturally idempotent. Avoid side effects outside the transaction (emails), or make them idempotent too (dedup by message ID at the provider).

**Q5. A user double-tapped "Place Order" and the network was slow. How do you guarantee only one order?**

**A.** Client-side: disable the button and show progress, and generate one idempotency key per checkout attempt that's reused on retries and persisted across app restarts. Server-side: an idempotency middleware or a unique `client_request_id` constraint, so both requests map to one order. The second gets the same response (or 409 while in progress). Payments are tied to the order ID, and webhook handlers dedupe by event ID. Reconciliation jobs catch anything missed.
