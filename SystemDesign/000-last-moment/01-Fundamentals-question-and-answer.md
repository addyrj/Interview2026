# Fundamentals Q&A

## Important scenario Q&A

**Q. The system must support a tenfold read spike. What do you quantify before scaling?**

**A.** Estimate throughput, payload and latency budgets. Identify the limiting layer and compare one backpressure or caching change with a load test.

## [01. How Internet Works](../01-Fundamentals/01-How-Internet-Works.md)

**Q1. What happens when you type a URL in the browser and press Enter?**

**A.** (Most famous question.) 1) Browser checks its cache, then does a **DNS lookup** to get the IP. 2) Opens a **TCP connection** (3-way handshake) to that IP on port 443. 3) Does a **TLS handshake** to set up encryption. 4) Sends an **HTTP request**. 5) Request reaches load balancer/Nginx → app server → maybe DB/cache. 6) Server sends an **HTTP response**. 7) Browser parses HTML, downloads CSS/JS/images (more requests), builds DOM + CSSOM, and **renders** the page. Mention caching (browser, DNS, CDN) at every step for bonus points.

**Q2. What is packet switching and why is it better than circuit switching?**

**A.** Circuit switching (old telephone) reserves a full dedicated path for the whole call — wasteful when idle and fails if the path breaks. Packet switching splits data into packets that share the network and can take different routes. Benefits: efficient sharing of bandwidth, and resilience — if a router fails, packets are re-routed.

**Q3. Explain the TCP/IP model layers.**

**A.** Application (HTTP, DNS — meaning of data), Transport (TCP/UDP — ports, reliability), Internet (IP — addressing and routing between networks), Link (Ethernet/Wi-Fi — physical transfer). Each layer adds its own header (encapsulation). L4 = transport, L7 = application, which is why we say "L4 load balancer" vs "L7 load balancer".

**Q4. What is an ISP and an IXP?**

**A.** An ISP (Internet Service Provider like Jio, Airtel) connects you to the internet. ISPs connect to each other at IXPs (Internet Exchange Points) so traffic between two Indian ISPs doesn't have to go abroad. Big companies (Netflix, Google) also "peer" at IXPs or put caches inside ISPs to reduce latency.

**Q5. Why does server location matter for system design?**

**A.** Data can't travel faster than light in fiber (~200,000 km/s). Mumbai → US East and back is ~200+ ms just in travel time, before any processing. For users in India, host in Mumbai (ap-south-1), use a CDN for static content, and for global apps use multi-region deployment. Fewer round trips and closer servers = lower latency.

## [02. DNS — Domain Name System](../01-Fundamentals/02-DNS.md)

**Q1. Explain how DNS resolution works.**

**A.** Browser cache → OS cache → recursive resolver (ISP / 8.8.8.8). On a miss, the resolver asks a root server (which points to the TLD server), then the TLD server (which points to the domain's authoritative server), then the authoritative server, which returns the IP and a TTL. The resolver caches it for the TTL and returns it to the client.

**Q2. What's the difference between an A record and a CNAME?**

**A.** An A record maps a name directly to an IPv4 address. A CNAME maps a name to another name (alias), which is then resolved further. CNAMEs can't be used at the zone apex (`myapp.com`) per the DNS standard, so providers offer ALIAS/ANAME records (Route 53 Alias) for that case.

**Q3. What is TTL, and how do you choose it?**

**A.** TTL is how long a DNS answer can be cached. A high TTL reduces lookups and latency but slows down changes. A low TTL (30–60s) allows fast failover and migrations but increases DNS traffic. Use a low TTL for records you might fail over (API, LB) and a higher one for stable records (MX). Lower the TTL before planned migrations.

**Q4. How can DNS be used for load balancing and failover? What are its limits?**

**A.** Return multiple IPs (round robin), return different IPs based on user location/latency (geo routing), or switch IPs when health checks fail (failover routing), all supported by Route 53. Limits: clients and resolvers cache answers, so traffic doesn't shift instantly; some ignore TTL; DNS doesn't know real-time server load. That's why DNS is used for coarse routing (region-level), and a real load balancer is used inside the region.

**Q5. Is DNS TCP or UDP? Why?**

**A.** Mostly **UDP on port 53**, because queries are tiny and one round trip is enough, with no handshake overhead. It falls back to **TCP** when the response is too large (more than 512 bytes classic / EDNS limits, e.g. DNSSEC) and for zone transfers between DNS servers. Modern privacy options are DNS-over-HTTPS (DoH) and DNS-over-TLS (DoT).

## [03. IP Address + Ports](../01-Fundamentals/03-IP-Address-Ports.md)

**Q1. What is the difference between an IP address and a port?**

**A.** An IP identifies a machine (network interface) on the network; a port identifies a specific process/service on that machine. The OS uses the destination port to deliver incoming packets to the right application. A connection is uniquely identified by the 4-tuple: source IP, source port, destination IP, destination port.

**Q2. Public vs private IP — and what is NAT?**

**A.** Public IPs are globally unique and routable on the internet. Private IPs (10.x, 172.16–31.x, 192.168.x) are only valid inside a local network and can be reused by everyone. NAT lets many private devices share one public IP by rewriting addresses/ports and keeping a translation table. It saves IPv4 addresses and adds a layer of protection, since outsiders can't start connections to private devices.

**Q3. How many concurrent connections can a server handle on port 443 if there are only 65,535 ports?**

**A.** The 65,535 limit applies to ports on one IP, but a connection is identified by the 4-tuple. All clients connect to the same server port 443, and each has a different source IP/port, so a server can hold millions of connections. The real limits are memory, file descriptors (`ulimit -n`) and CPU. The port limit matters on the **client** side, e.g. one Nginx making many outbound connections to one upstream, which can cause ephemeral port exhaustion. The fix is keep-alive connection reuse.

**Q4. Why should your database not have a public IP? How do you design network access for a typical web app?**

**A.** To reduce the attack surface: if the DB port isn't reachable from the internet, it can't be brute-forced or exploited directly. The design: public subnet holds only the load balancer (443), private subnets hold app servers and databases, security groups allow traffic only from the layer in front (LB → App → DB), and outbound traffic goes through a NAT gateway. Admin access goes through a bastion host / VPN / AWS SSM.

**Q5. What is the difference between IPv4 and IPv6, and why hasn't IPv6 fully replaced IPv4?**

**A.** IPv4 is 32-bit (~4.3B addresses); IPv6 is 128-bit (practically unlimited), removes the need for NAT, and has simpler headers. Adoption is slow because NAT extended IPv4's life, and old devices, ISPs and software need upgrades. Most systems run **dual stack** (both). Indian mobile networks like Jio are heavily IPv6, so your APIs should support AAAA records.

## [04. TCP vs UDP](../01-Fundamentals/04-TCP-vs-UDP.md)

**Q1. What is the difference between TCP and UDP? When would you pick each?**

**A.** TCP is connection-oriented and reliable: it guarantees delivery and order, and has flow and congestion control, at the cost of extra latency and overhead. UDP is connectionless with no guarantees, but it's fast and lightweight. Pick TCP when correctness matters (APIs, payments, DB, file transfer). Pick UDP when low latency matters and a little loss is OK (voice/video, gaming, live streaming, DNS, metrics), or when you build your own reliability (QUIC).

**Q2. Explain the TCP three-way handshake. Why three steps and not two?**

**A.** SYN → SYN-ACK → ACK. Each side must announce its initial sequence number and confirm the other's. With two steps, the server would never know whether the client received its sequence number. Old duplicate SYNs could also create ghost connections. Three steps is the minimum for both sides to agree.

**Q3. What is head-of-line blocking? How does HTTP/3 fix it?**

**A.** In TCP, data is a single ordered stream, so if one packet is lost, all later packets wait in the buffer until it's retransmitted, even if they belong to unrelated HTTP requests multiplexed over HTTP/2. HTTP/3 uses QUIC over UDP, where each stream has independent ordering. A loss on one stream doesn't block the others. QUIC also merges the transport and TLS handshakes (1-RTT, 0-RTT on resume) and supports connection migration.

**Q4. Why does DNS use UDP?**

**A.** Queries and answers are small and a single request/response is enough. A TCP handshake would triple the latency for no benefit. If the answer is too large or truncated, the client retries over TCP. Zone transfers also use TCP.

**Q5. Your API latency is high only for the first request from mobile clients. Why, and how do you fix it?**

**A.** The first request pays for DNS lookup + TCP handshake (1 RTT) + TLS handshake (1–2 RTT) before any data. On a 100 ms mobile network that's 300+ ms of overhead. Fixes: keep-alive and connection reuse (one shared HTTP client instance in the app), HTTP/2 multiplexing, TLS 1.3 (1-RTT) and session resumption, HTTP/3 (QUIC), a CDN edge close to users to terminate TCP/TLS nearby, and `preconnect` hints on web.

## [05. HTTP vs HTTPS](../01-Fundamentals/05-HTTP-vs-HTTPS.md)

**Q1. What's the difference between HTTP and HTTPS?**

**A.** HTTPS is HTTP sent over a TLS-encrypted connection (port 443 instead of 80). It gives confidentiality (encryption), integrity (tampering is detected), and authentication (the server's identity is verified by a certificate from a trusted CA). The HTTP messages themselves are identical. Cost: an extra TLS handshake, which is tiny with TLS 1.3 and session resumption.

**Q2. Difference between 401 and 403? 502, 503 and 504?**

**A.** 401 = not authenticated (missing/invalid/expired token, so log in or refresh). 403 = authenticated but not allowed. 502 = the proxy got an invalid response or couldn't connect to the upstream (Node crashed or wrong port). 503 = the service is temporarily unavailable (overloaded, maintenance, no healthy targets). 504 = the proxy timed out waiting for the upstream (slow query, slow downstream API).

**Q3. What does idempotent mean? Which HTTP methods are idempotent?**

**A.** An operation is idempotent if doing it once or many times leaves the server in the same state. GET, HEAD, PUT, DELETE and OPTIONS are idempotent; POST is not, and PATCH may not be. This matters for retries: clients and proxies can safely retry idempotent requests. For POST (create order, payment) we use an **Idempotency-Key** header so the server can detect duplicates.

**Q4. What did HTTP/2 improve over HTTP/1.1, and what did HTTP/3 improve over HTTP/2?**

**A.** HTTP/2 added multiplexing (many concurrent requests over one TCP connection), binary framing and header compression (HPACK), which removed the need for multiple connections and hacks like domain sharding and sprite sheets. HTTP/2 is still on TCP, so one lost packet stalls all streams. HTTP/3 runs over QUIC (UDP) with independent streams, a faster combined handshake, and connection migration, which is a big win on lossy mobile networks.

**Q5. HTTP is stateless — so how do websites keep you logged in?**

**A.** The client sends identifying data with every request: a session cookie, whose ID maps to session data stored on the server or in Redis, or a token (JWT) in the `Authorization` header that carries signed user info. Because each request is self-contained, any server behind the load balancer can handle it, which enables horizontal scaling.

## [06. TLS/SSL — How Encryption Works](../01-Fundamentals/06-TLS-SSL.md)

**Q1. Walk me through a TLS handshake.**

**A.** (TLS 1.3) The client sends ClientHello with supported cipher suites, a key share (ephemeral ECDHE public value) and SNI (hostname). The server replies with ServerHello (chosen cipher, its key share), its certificate, a signature proving it owns the private key (CertificateVerify), and Finished. The client validates the certificate chain against its trust store, checks hostname and expiry, and both sides derive the same symmetric session key from the key shares. All further data is encrypted with AES-GCM or ChaCha20. One round trip, or 0-RTT on resumption.

**Q2. Why does TLS use both asymmetric and symmetric encryption?**

**A.** Asymmetric crypto solves key agreement and identity between strangers, but it's slow. Symmetric crypto is very fast but needs a shared key. TLS uses asymmetric operations only during the handshake to authenticate and agree on a key, then symmetric encryption for the bulk data.

**Q3. How does the browser know a certificate is valid?**

**A.** It builds a chain from the server's leaf certificate through intermediate CAs to a root CA that is pre-installed in the OS/browser trust store, and verifies each signature. It also checks that the hostname matches the certificate's SAN, that the certificate is within its validity dates, and its revocation status (OCSP/CRL, often via OCSP stapling). Public certificates must also appear in Certificate Transparency logs.

**Q4. Where should TLS be terminated in a microservices architecture?**

**A.** Usually at the edge (CDN/load balancer/API gateway), which centralizes certificates, offloads CPU, and allows L7 routing and a WAF. Internal traffic stays inside a private VPC. For zero-trust or compliance (PCI, healthcare), re-encrypt to the backends, or use mTLS between services, often automated by a service mesh such as Istio or Linkerd.

**Q5. What is forward secrecy and why does it matter?**

**A.** With forward secrecy, each session uses ephemeral Diffie-Hellman keys that are thrown away afterwards. If the server's long-term private key is stolen later, attackers still can't decrypt previously recorded sessions. TLS 1.3 makes it mandatory by removing RSA key exchange.

## [07. REST API Design](../01-Fundamentals/07-REST-API-Design.md)

**Q1. What makes an API RESTful?**

**A.** Resources are identified by URLs, manipulated through a uniform interface of standard HTTP methods, and passed around as representations (usually JSON). The interaction is stateless (every request carries auth and context), responses are cacheable where appropriate, and the system can be layered (CDN, LB, gateway). Most practical "REST" APIs reach Richardson level 2: resources plus proper methods and status codes.

**Q2. PUT vs PATCH vs POST?**

**A.** POST creates a new resource (or triggers an action) and is not idempotent. PUT replaces the entire resource at a known URL and is idempotent: sending the same body twice gives the same result. PATCH partially updates specific fields. It's idempotent if it sets values (`{"name":"x"}`), but not if it's an operation like "increment by 1".

**Q3. How would you design an endpoint for an action that isn't CRUD, like cancelling an order?**

**A.** Model the action as a sub-resource or state change. Either `POST /orders/{id}/cancel` (a clear, common action endpoint) or `PATCH /orders/{id}` with `{"status": "CANCELLED"}` plus validation of the allowed state transitions. Return 409 Conflict if the order is already delivered. Avoid `GET /cancelOrder?id=…`, because GET must be safe: crawlers and prefetchers can trigger it.

**Q4. How do you handle pagination for a large, frequently-changing list like a feed?**

**A.** Use cursor (keyset) pagination: `?limit=20&cursor=<opaque encoded last id/timestamp>`, querying `WHERE (created_at, id) < (:ts, :id) ORDER BY created_at DESC, id DESC LIMIT 21`. It stays fast with an index regardless of depth, and doesn't skip or duplicate items when new rows are inserted, unlike `OFFSET`, which gets slower and shifts results. Return `nextCursor` and `hasMore`.

**Q5. How do you evolve a REST API without breaking existing mobile clients?**

**A.** Make only additive, backward-compatible changes within a version: add optional fields, never rename or remove fields or change their types. Clients must ignore unknown fields. Breaking changes go into `/v2`, while v1 keeps running with deprecation headers (`Sunset`, `Deprecation`) and a migration window. Track client versions via headers (`X-App-Version`) and use a force-update screen for very old app versions. Contract tests help, using the OpenAPI spec.

## [07a. GraphQL ⭐](../01-Fundamentals/07a-GraphQL.md)

**Q1. What problems does GraphQL solve compared to REST?**

**A.** Over-fetching (REST returns fixed, often large payloads), under-fetching (one screen needs many REST calls) and endpoint sprawl (new endpoints for each client need). GraphQL lets clients request exactly the fields and nested relations they need in one round trip, against a strongly typed, self-documenting schema. The schema evolves with deprecations instead of versions.

**Q2. What is the N+1 problem in GraphQL, and how do you solve it?**

**A.** When resolving a list, each item's nested field triggers its own DB call: 1 query for N orders plus N queries for their restaurants. The fix is DataLoader, which collects all keys requested in one tick of the event loop, runs a single batched query (`WHERE id IN (...)`) and caches results for the lifetime of the request. Alternatives are SQL joins/look-ahead in resolvers, or tools like Hasura/PostGraphile that compile queries to SQL.

**Q3. Why is caching harder in GraphQL, and how do you handle it?**

**A.** Everything is POST to one URL with varying bodies, so HTTP/CDN caching keyed by URL doesn't work naturally. Solutions: client-side normalized caches (Apollo, urql, Relay) keyed by `__typename:id`; persisted queries sent as GET with a hash, which become CDN-cacheable; server-side response caching per query plus variables; and DataLoader/Redis caching at the resolver level. Cache-control hints per field (Apollo) help too.

**Q4. How do you secure a public GraphQL API?**

**A.** Authenticate in the context, and authorize at the resolver/field level. Limit query depth and complexity, cap pagination sizes, and set timeouts. Rate-limit by query cost, not request count. Disable introspection or use persisted query allow-lists in production. Mask internal errors. Protect against batching attacks (many operations in one request).

**Q5. When would you NOT use GraphQL?**

**A.** For simple CRUD services or a single client; public APIs where HTTP caching and simplicity matter; file upload/download-heavy services; and internal service-to-service calls, where gRPC is better. Also when the team lacks GraphQL experience: it adds complexity (schema design, N+1, cost analysis, monitoring per resolver). It shines as a BFF aggregating many microservices for multiple, rich UIs.

## [08. WebSockets](../01-Fundamentals/08-WebSockets.md)

**Q1. How does a WebSocket connection get established?**

**A.** The client sends an HTTP/1.1 GET with `Upgrade: websocket`, `Connection: Upgrade` and a random `Sec-WebSocket-Key`. The server replies `101 Switching Protocols` with `Sec-WebSocket-Accept` (a hash of the key) to prove it understood. From then on, the same TCP connection carries WebSocket frames in both directions. Use `wss://` (over TLS) in production.

**Q2. WebSocket vs SSE vs long polling — how do you choose?**

**A.** SSE when only the server pushes (notifications, live scores, LLM token streaming): it's simple, works over normal HTTP, and reconnects automatically. WebSocket when you need bidirectional, low-latency, high-frequency messages (chat, multiplayer, collaborative editing, live location). Long polling is mainly a fallback for restrictive networks. Short polling is fine for rare updates (every minute or more).

**Q3. How do you scale WebSockets to millions of users across many servers?**

**A.** Connections are stateful, so: (1) a connection/gateway tier of servers whose only job is to hold sockets; (2) a pub/sub backplane (Redis Pub/Sub, Kafka, NATS) so any service can publish to a user/room and the gateway holding that socket delivers it; (3) a presence registry (Redis: userId → gateway node); (4) a load balancer that supports Upgrade, with sticky sessions if needed; (5) tuned OS limits (file descriptors, memory), heartbeats, and graceful drain on deploy with client reconnect and jitter.

**Q4. What happens if a WebSocket disconnects in the middle of a chat? How do you avoid losing messages?**

**A.** WebSocket gives no application-level delivery guarantee. Persist every message in the DB before fanning it out, give each a sequential ID per conversation, and have the client ACK. On reconnect, the client sends its last received ID and fetches missed messages via REST (or the server replays them). The client also retries unsent messages with a client-generated ID, so the server de-duplicates (idempotency).

**Q5. Why might WebSockets not work well for a mobile app in the background?**

**A.** iOS and Android suspend background apps and kill network sockets to save battery, and mobile networks drop idle connections. So WebSockets are used only while the app is in the foreground. In the background, the server sends push notifications via FCM/APNs, and when the app reopens it reconnects and syncs. Heartbeats need to be tuned for mobile networks too.

## [09. Client-Server Architecture](../01-Fundamentals/09-Client-Server-Architecture.md)

**Q1. What is client-server architecture and what are its main benefits?**

**A.** Clients send requests; a server processes them and responds, owning the data and business rules. Benefits: a single source of truth, centralized security and access control, easy updates, independent scaling of server resources, and a clear separation between UI and backend through an API contract.

**Q2. Explain 2-tier vs 3-tier architecture. Why is 3-tier preferred?**

**A.** In 2-tier, the client talks to the database directly, which means DB credentials on clients, business logic duplicated in clients, and poor scalability. 3-tier adds an application layer between UI and data, which centralizes logic, validation and security, hides the DB, allows caching, and lets each tier scale independently. Modern systems extend this to N-tier with CDN, LB, gateway, services, caches and queues.

**Q3. What does "never trust the client" mean? Give examples.**

**A.** Anything from the client can be modified (dev tools, proxies like Burp, decompiled mobile apps). So the server must re-validate inputs, enforce authorization on every request (not just hide buttons in the UI), compute prices, discounts and balances, check ownership (`order.userId === req.user.id`, to prevent IDOR), and never rely on client-side flags like `isAdmin: true`. Secrets must never be shipped in the JS bundle or mobile app.

**Q4. Thin client vs thick client — when to pick which?**

**A.** A thin client (server-rendered pages) gives faster first load, better SEO, a simpler client and instant updates, which suits content and e-commerce pages. A thick client (SPA, mobile apps) gives rich interactions, offline support and less server load, which suits dashboards, chat and editors. Modern apps are hybrids: Next.js SSR for first paint, then client-side interactivity. Mobile apps are thick but still keep critical logic on the server.

**Q5. How does client-server differ from peer-to-peer? When would you use P2P?**

**A.** Client-server has a central authority, which makes it easy to secure, consistent and simple to reason about, but the server is a bottleneck and cost center. P2P peers communicate directly: it scales with users and is resilient, but is hard to secure, moderate and keep consistent. P2P suits file sharing (BitTorrent), blockchains and WebRTC video calls (media flows peer-to-peer, while a server still does signaling and TURN fallback).

## [10. Request-Response Lifecycle](../01-Fundamentals/10-Request-Response-Lifecycle.md)

**Q1. Walk me through what happens when a mobile app makes an API call to your backend.**

**A.** The app builds an HTTPS request with an auth token. DNS resolves the API domain, and TCP and TLS connections are set up or reused. The request passes the CDN/WAF, then the load balancer picks a healthy instance, and the reverse proxy forwards it to the app. Middleware handles request ID, logging, CORS, auth, rate limiting and validation. The handler runs business logic using cache and DB, often inside a transaction, and enqueues async side effects. The response is serialized, compressed and returned through the same layers. The client updates its state and UI. Mention timeouts and tracing at every hop.

**Q2. A user reports the "Place Order" API takes 5 seconds. How do you find the cause?**

**A.** Reproduce it and break down timing. Client-side timing or `curl -w` separates network from server time. Nginx `request_time` vs `upstream_response_time` separates proxy from app. Distributed tracing or APM shows which span is slow inside the app (DB query, Redis, an external payment API). For the DB, check `pg_stat_statements` and `EXPLAIN ANALYZE` for missing indexes or lock waits, and the connection pool for exhaustion. Typical fixes are adding an index, caching, moving non-critical work to a queue, adding timeouts to external calls, and reusing connections.

**Q3. What's the difference between 502 and 504 errors, and at which layer do they occur?**

**A.** Both come from a proxy or gateway (Nginx/ALB). 502 Bad Gateway: the upstream app refused the connection, crashed, closed it unexpectedly or sent an invalid response (often the app is down, a wrong port, or keep-alive timeout mismatches). 504 Gateway Timeout: the upstream accepted the request but didn't respond within the proxy's timeout (slow query or slow external API).

**Q4. Why should side effects like emails and notifications be async?**

**A.** They're slow and unreliable third-party calls that aren't needed to answer the user. Doing them inline increases latency and couples the success of the order to the SMS provider's uptime. Instead, commit the core transaction, publish an event (via a transactional outbox, to avoid losing events), respond quickly, and let workers process events with retries and a DLQ.

**Q5. How do you set timeouts across layers?**

**A.** Every network hop needs a timeout, and inner layers should time out before outer ones so errors are handled meaningfully: e.g. DB query 5 s < app request 25 s < Nginx 30 s < LB 60 s < client 30–60 s with a retry policy. Set Node's `keepAliveTimeout` higher than the LB idle timeout to avoid races that cause 502s. External calls get short timeouts plus retries with backoff and a circuit breaker.

## [11. Reverse Proxy (Nginx)](../01-Fundamentals/11-Reverse-Proxy-Nginx.md)

**Q1. What is the difference between a forward proxy and a reverse proxy?**

**A.** A forward proxy sits in front of clients and makes requests on their behalf. Servers see the proxy's IP. Uses: corporate filtering, VPNs, anonymity, caching for an office. A reverse proxy sits in front of servers and receives requests on their behalf. Clients see only the proxy. Uses: TLS termination, load balancing, caching, security and routing (Nginx, Cloudflare, ALB).

**Q2. Why put Nginx in front of a Node.js app instead of exposing Node directly?**

**A.** Nginx handles TLS, gzip and static files much more efficiently. It buffers slow clients so Node's event loop isn't tied up, and enforces limits (body size, rate limits, timeouts). It load-balances across multiple Node processes/containers, supports zero-downtime reloads, and hides internal ports and IPs. It can also serve stale cached responses when Node is down. Node then focuses on business logic.

**Q3. How does Nginx handle so many concurrent connections?**

**A.** An event-driven, non-blocking architecture: a master process and a small number of worker processes (usually one per CPU core). Each worker runs an event loop using epoll/kqueue to multiplex thousands of connections without a thread per connection. Memory per idle connection is tiny, which is how Nginx solved the C10k problem.

**Q4. Is a reverse proxy a single point of failure? How do you make it highly available?**

**A.** Yes, if you run just one. Solutions: run two or more Nginx instances behind a cloud load balancer (ALB/NLB) or DNS failover; use keepalived with a floating virtual IP (active-passive) on bare metal; or use managed edges (Cloudflare, CloudFront, ALB), which are redundant by design. Also keep config in Git and test it with `nginx -t` in CI.

**Q5. A user sees intermittent 502 errors behind Nginx/ALB. What could cause it?**

**A.** The upstream app crashed or is restarting (check the container/PM2 logs), there's a wrong upstream host or port, the app is out of memory, or the connection pool is exhausted. A classic cause is keep-alive timeout mismatch: the app closes an idle keep-alive connection exactly when the proxy reuses it. Fix it by setting the Node `keepAliveTimeout` higher than the proxy/ALB idle timeout. Deploys without graceful shutdown (killing in-flight requests) also cause 502s, and so do health checks that mark all instances unhealthy.

## [12. Forward Proxy](../01-Fundamentals/12-Forward-Proxy.md)

**Q1. What is a forward proxy and how is it different from a reverse proxy?**

**A.** A forward proxy acts on behalf of clients: it sends their outbound requests and hides their IPs, and the client's organization controls it (VPN, corporate proxy, NAT gateway). A reverse proxy acts on behalf of servers: it receives inbound requests and hides backend servers, and the server's organization controls it (Nginx, Cloudflare). Same mechanics, opposite sides.

**Q2. How does a forward proxy handle HTTPS if traffic is encrypted?**

**A.** The client sends `CONNECT host:443`. The proxy opens a TCP connection to that host and blindly relays bytes, and the TLS handshake happens end-to-end between client and server. The proxy only sees the hostname (from CONNECT/SNI) and traffic volume. To see content, the proxy must do TLS interception with its own CA installed on clients (common in enterprises).

**Q3. Your payment partner requires a fixed source IP but your app auto-scales. What do you do?**

**A.** Put app instances in private subnets and route outbound traffic through a NAT gateway with an Elastic IP (or a dedicated egress proxy like Squid or Envoy), then share that static IP with the partner. For high availability, use one NAT gateway per AZ (each with its own EIP, so whitelist all of them). Also add timeouts, retries and monitoring on that path, because it's now a critical dependency.

**Q4. What are the security benefits of an egress proxy for backend servers?**

**A.** It allow-lists the external domains services can call, which blocks data exfiltration and command-and-control callbacks if a server is compromised. It centralizes logging and auditing of outbound calls (for compliance), applies uniform TLS and timeout policies, and gives a single place to rotate IPs. SSRF damage is also limited, because requests to internal or metadata IPs can be blocked.

**Q5. What is a transparent proxy?**

**A.** A proxy that intercepts traffic without the client being configured, usually by network routing (ISPs, school or hotel Wi-Fi captive portals). Clients don't know it's there. It can cache and filter HTTP, but can only see hostnames for HTTPS unless it does TLS interception, which causes certificate warnings unless the CA is trusted.

## [13. Monolith Architecture](../01-Fundamentals/13-Monolith-Architecture.md)

**Q1. What is a monolith? What are its pros and cons?**

**A.** A single deployable application containing all business features, usually with one shared database. Pros: simple development, testing, debugging and deployment; fast in-process calls; ACID transactions across features; low infrastructure and ops cost; fast iteration for small teams. Cons: as it grows, builds and deploys get slow; one bug can take everything down; you can't scale or choose a different technology for individual parts; and large teams step on each other.

**Q2. Can a monolith scale? How?**

**A.** Yes. Run many stateless instances behind a load balancer (horizontal scaling), keep sessions in Redis or JWT, add caching (Redis, CDN), read replicas and good indexing for the DB, and move heavy work to background workers from the same codebase. Shopify, GitHub and Stack Overflow serve huge traffic with monoliths. The limits usually come from team and organization scaling, not technical scaling.

**Q3. What is a modular monolith and why is it often recommended?**

**A.** A monolith split internally by business domains (orders, payments, users). Each module has a clear public interface, owns its data/tables, and communicates via interfaces or in-process events, with boundaries enforced by lint or tooling. You get most of the organizational benefits of microservices (ownership, decoupling) without distributed-systems complexity. Modules can later be extracted into services if needed.

**Q4. When would you move from a monolith to microservices?**

**A.** When there are clear signals: many teams blocked by a shared deploy pipeline; parts with very different scaling needs (search, media processing); failure isolation required for critical paths (payments); different tech needs (an ML service in Python); and a codebase too big to understand. Even then, extract incrementally with the Strangler Fig pattern, starting with the most independent, high-value domain, never a big-bang rewrite.

**Q5. You're starting a new startup product. Monolith or microservices?**

**A.** Almost always a well-structured modular monolith. Requirements change rapidly, so domain boundaries aren't known yet, and wrong service boundaries are very expensive to fix. A small team can't afford the operational overhead (service discovery, distributed tracing, eventual consistency, many pipelines). Keep it stateless and modular so it can scale horizontally and split later. "Monolith first" (Martin Fowler).

## [14. Microservices Architecture](../01-Fundamentals/14-Microservices-Architecture.md)

**Q1. What are microservices? What are their benefits and drawbacks?**

**A.** An architecture of small, independently deployable services, each owning one business capability and its own data, communicating over the network. Benefits: independent deploys and scaling, fault isolation, team autonomy and ownership, and freedom to choose technology per service. Drawbacks: distributed-system complexity (network failures, latency), no cross-service ACID transactions, harder testing and debugging, heavy ops and observability requirements, and data duplication.

**Q2. How do microservices communicate? When do you choose sync vs async?**

**A.** Synchronously via REST/gRPC when the caller needs an immediate answer to continue (validate a user, get a price, authorize a payment). Asynchronously via a message broker (Kafka, RabbitMQ, SQS) for side effects, fan-out and long workflows (order placed → notify, assign delivery, analytics). Async reduces coupling and cascading failures but brings eventual consistency. A good design minimizes long synchronous call chains.

**Q3. How do you handle a transaction that spans multiple services (e.g., order + payment + inventory)?**

**A.** Use the Saga pattern: a sequence of local transactions, each publishing an event. If a step fails, run compensating actions (refund the payment, release the inventory). It's either orchestrated, with a central coordinator such as an order workflow or Temporal, or choreographed, with services reacting to each other's events. Use the transactional outbox so a DB write and its event publish are atomic, and make consumers idempotent. Avoid 2PC across services: it's blocking and fragile.

**Q4. How do you decide service boundaries?**

**A.** Use Domain-Driven Design. Identify bounded contexts (ordering, payments, catalog, delivery) where the language and data model are cohesive. A service should be ownable by one team, change mostly independently, and own its data. Signals of wrong boundaries are chatty synchronous calls between two services, frequent coordinated deploys, and shared tables. Start coarse and split later, rather than starting with nano-services.

**Q5. What is a "distributed monolith" and how do you avoid it?**

**A.** A system split into services that are still tightly coupled: a shared database, lockstep deploys, long synchronous call chains, shared libraries containing business logic. It has the costs of microservices with none of the benefits. Avoid it with a database per service, backward-compatible API contracts and versioning, async events for cross-domain workflows, consumer-driven contract tests, and clear team ownership.

## [15. Vertical Scaling](../01-Fundamentals/15-Vertical-Scaling.md)

**Q1. What is vertical scaling? Give pros and cons.**

**A.** Adding more resources (CPU, RAM, disk, network) to a single machine. Pros: no code or architecture changes, simple operations, no distributed-consistency problems, and low latency (everything is local). Cons: a hard hardware ceiling, cost rising faster than capacity at the top end, a single point of failure, and usually downtime to resize.

**Q2. When would you prefer vertical over horizontal scaling?**

**A.** Early-stage products, where it's the simplest fix. Stateful components that are hard to distribute, like the primary relational DB for writes, a single Redis instance, or a legacy app with in-memory state. Workloads that need large shared memory (in-memory analytics, big caches). And when operational simplicity matters more than unlimited scale. A common pattern is to scale the DB up and scale the stateless app tier out.

**Q3. You doubled the CPU cores of your Node.js server but throughput didn't improve. Why?**

**A.** A Node.js process runs JavaScript on a single main thread, so it uses about one core. Run multiple processes (PM2 cluster mode, Node's `cluster` module, or multiple containers behind a load balancer) to use all cores. Also check whether the bottleneck was actually the database, network or an external API rather than CPU.

**Q4. How do you vertically scale a production database with minimal downtime?**

**A.** Use a managed DB with Multi-AZ/standby: the standby is modified first, then a failover is triggered (seconds to a minute of disruption). Do it in a low-traffic window, and make sure apps reconnect automatically (connection pool retry, DNS TTL). Alternatively, create a bigger replica, let it catch up, then promote it. Retune DB memory settings after the resize.

**Q5. What are the limits of vertical scaling?**

**A.** The biggest available machine is the ceiling. Price/performance gets worse at large sizes. There's no redundancy, so the machine is a single point of failure, and any hardware fault or maintenance means downtime. Some software can't use more resources (single-threaded processes, lock contention). Beyond a point you need horizontal scaling, replication and partitioning.

## [16. Horizontal Scaling](../01-Fundamentals/16-Horizontal-Scaling.md)

**Q1. What is horizontal scaling and what does an application need to support it?**

**A.** Adding more instances and spreading load with a load balancer. The application must be stateless: no user sessions, uploaded files or authoritative caches in local memory or disk. Store them in shared systems (Redis, a DB, S3), or use JWTs. Background jobs need coordination (a single scheduler or distributed locks), and instances need health checks and graceful shutdown.

**Q2. How does auto-scaling work, and what metrics would you use?**

**A.** A controller watches metrics and adjusts instance count between min and max. Use target tracking (keep CPU at about 60%, or requests per target at N), with scale-out fast and scale-in slow (cooldown) to avoid flapping. Metrics depend on the tier: CPU or requests for APIs, queue depth or age for workers, and custom latency or concurrent connections for WebSocket gateways. For predictable spikes (sales, matches), pre-scale on a schedule, because reactive scaling lags behind.

**Q3. Why is the database the hardest part to scale horizontally?**

**A.** The DB holds state and must keep it consistent. Reads can be scaled out with read replicas, though replication lag means stale reads. Writes all go to one primary, and spreading them requires sharding: choosing a shard key, cross-shard queries and transactions, and rebalancing, which is complex. So teams first scale the DB vertically, add caching, replicas and partitioning, and shard only when necessary, or adopt distributed SQL/NoSQL stores built for it.

**Q4. During a flash sale, auto-scaling added servers but the site still went down. What could be wrong?**

**A.** Typical causes: scaling was too slow (instances take minutes to boot, warm-up, health checks), so you should have pre-scaled. The bottleneck moved to a shared dependency: DB connections exhausted (100 instances × a pool of 20 = 2,000 connections, so use PgBouncer), the DB CPU, Redis, a third-party payment API, or rate limits. There may have been no load shedding or caching for hot items, or the load balancer itself needed pre-warming. Horizontal scaling of one tier just pushes load onto the next.

**Q5. Horizontal vs vertical scaling — which would you choose for (a) a Node.js API and (b) PostgreSQL?**

**A.** (a) Horizontal: stateless Node instances behind an ALB, auto-scaled, spread across AZs for availability. (b) Vertical first, with a bigger instance and tuning, plus read replicas for read scaling, caching in Redis, and partitioning big tables. Shard or move to distributed databases only when write volume truly exceeds one machine. Most real architectures combine both.

## [17. Latency](../01-Fundamentals/17-Latency.md)

**Q1. What is latency and how is it different from throughput?**

**A.** Latency is the time to complete one operation (ms). Throughput is how many operations complete per unit of time (req/s). They're related but different. A system can have high throughput with high latency (batch processing) or low latency with low throughput. Under overload, queueing makes latency rise sharply while throughput plateaus.

**Q2. Why do we use p95/p99 instead of average latency?**

**A.** Latency distributions have long tails. The average hides slow outliers, and a few very slow requests can be severe user pain. Percentiles show what X% of users experience. p99 matters especially when one user action fans out into many backend calls, because the chance of hitting at least one slow call grows with the fan-out ("tail at scale"). SLOs are usually defined on p95/p99.

**Q3. How would you reduce the latency of an API that takes 2 seconds?**

**A.** Measure first, with tracing or APM, and break the 2 s down by span. Common fixes: add missing DB indexes and avoid N+1 queries; cache hot reads in Redis; run independent calls in parallel; add timeouts and fallbacks for slow third-party calls, or move them async; reduce payload size and compress; reuse connections (pooling, keep-alive); move compute closer to users (region, CDN). Re-measure p95/p99 after each change.

**Q4. Your servers are in Mumbai. Users in the US complain the app is slow. What do you do?**

**A.** Physics: each round trip is about 200 ms, and a page load needs many. Short term: put static assets and cacheable API responses on a CDN, terminate TLS at the edge, reduce round trips (batching, HTTP/2/3, keep-alive) and cache on the client. Long term: deploy app servers in a US region with read replicas or a geo-distributed DB, and route with latency-based DNS. Writes might still go to the primary region, or you go multi-region active-active if the business needs it.

**Q5. What is the difference between actual latency and perceived latency? How do you improve the latter?**

**A.** Actual latency is measured time; perceived latency is how fast it feels. UX techniques reduce perceived latency: skeleton screens instead of spinners, optimistic updates, showing cached or stale data first and refreshing in the background (stale-while-revalidate), progressive rendering and streaming (SSR streaming, LLM token streaming), prefetching likely next screens, and instant feedback on tap.

## [18. Throughput](../01-Fundamentals/18-Throughput.md)

**Q1. Define throughput and how it relates to latency.**

**A.** Throughput is operations completed per unit of time (RPS, TPS, MB/s). Latency is the time per operation. By Little's Law, concurrency = throughput × latency. With fixed concurrency (threads, connections), higher latency means lower throughput. Under overload, throughput plateaus while latency grows sharply because of queueing.

**Q2. How would you find the maximum throughput of your API?**

**A.** Load test in a production-like environment with tools like k6, Gatling, JMeter or Locust, using realistic traffic mixes and data. Ramp up load while watching throughput, p95/p99 latency, error rate and resource metrics (CPU, DB connections, IOPS). The max sustainable throughput is the point just before latency or error thresholds are violated. Then identify the saturated component (the bottleneck).

**Q3. Adding more app servers didn't increase throughput. Why?**

**A.** The bottleneck is elsewhere: the database (CPU, locks, connection limit, slow queries), a shared cache, a third-party API with rate limits, the load balancer, network bandwidth, or a global lock in code. More app servers can even reduce throughput by opening more DB connections and creating contention. Find the saturated resource and fix that: caching, indexes, read replicas, batching, or queueing.

**Q4. Explain Little's Law with an example.**

**A.** L = λ × W, so average items in the system = arrival rate × average time in the system. If an API handles 1,000 req/s with 300 ms average latency, about 300 requests are in flight at any time, so the system needs capacity for roughly 300 concurrent requests (threads, connections, memory). It's used for sizing connection pools, worker counts and queue consumers.

**Q5. How can you increase write throughput to a database?**

**A.** Batch inserts (multi-row inserts, COPY), use fewer, wider transactions, remove unnecessary indexes on write-heavy tables, use faster storage (higher IOPS), and tune commit settings where durability allows. Buffer writes through a queue and write in bulk (write-behind). Partition hot tables, and shard across multiple primaries when one node is saturated. Use append-only designs or a store optimized for writes (Cassandra, time-series DBs) for event or log data.

## [19. Availability](../01-Fundamentals/19-Availability.md)

**Q1. What does 99.99% availability mean in downtime?**

**A.** About 52.6 minutes per year, ~4.4 minutes per month, or ~8.6 seconds per day. 99.9% allows about 8.76 hours per year (~43.8 minutes per month). Each additional nine is roughly 10× less downtime and significantly higher cost.

**Q2. How do you calculate availability of components in series and in parallel?**

**A.** In series (all must work), multiply the availabilities: 0.999 × 0.999 = 0.998. In parallel (any one is enough), use 1 − product of the failure probabilities: two components at 99% give 1 − 0.01² = 99.99%. This is why long synchronous dependency chains hurt availability and redundancy helps, as long as failures are independent (different AZs, hardware, deploy times).

**Q3. How would you design a system for high availability?**

**A.** Remove single points of failure with redundancy at every layer: multiple app instances across AZs behind a load balancer, a DB with synchronous standby and automatic failover, a replicated cache, and managed queues. Add health checks with auto-replacement, timeouts, retries, circuit breakers, graceful degradation for non-critical dependencies, zero-downtime deploys (rolling or canary with auto-rollback), and backups with tested restores. Use monitoring and alerting to reduce MTTR, and multi-region deployment for the highest targets.

**Q4. What's the difference between availability, reliability and durability?**

**A.** Availability: is the system reachable and responding (uptime). Reliability: does it work correctly and consistently over time, with no wrong results or data corruption. Durability: once data is stored, will it survive (S3 is designed for 11 nines of durability through replication across facilities). A system can be available but unreliable (returns errors or wrong data), or durable but temporarily unavailable.

**Q5. Why might adding a cache or a new microservice reduce availability?**

**A.** Each new synchronous dependency in the request path adds a component in series, and its availability multiplies into the total. If the cache is required (requests fail when Redis is down), availability drops. Mitigate by making the dependency optional (fall back to the DB if the cache is down), making it redundant (replicas, cluster), using async communication, and setting timeouts and circuit breakers so its failure doesn't cascade.

## [20. Bandwidth](../01-Fundamentals/20-Bandwidth.md)

**Q1. What's the difference between bandwidth, throughput and latency?**

**A.** Bandwidth is the maximum data rate a link can carry (its capacity, Mbps). Throughput is the actual data rate achieved, which is less than or equal to bandwidth because of overhead, congestion and loss. Latency is the delay for data to travel (ms). High bandwidth doesn't fix high latency: a satellite link can have big bandwidth but 600 ms latency.

**Q2. How would you estimate bandwidth needs for a video streaming service?**

**A.** Concurrent viewers × bitrate. For example, 500k concurrent × 3 Mbps = 1.5 Tbps peak. That's far beyond what origin servers can serve, so the design must use CDNs and ISP caches, adaptive bitrate streaming (HLS/DASH) to match each user's bandwidth, efficient codecs (H.265/AV1), and chunked segments that cache well at the edge. Also estimate egress cost.

**Q3. How do you design an app for users on slow or expensive mobile networks?**

**A.** Minimize bytes: compress API responses (gzip/brotli), return only needed fields and paginate, serve responsive WebP/AVIF images via a CDN, lazy-load, and use code splitting and small bundles. Cache aggressively (HTTP caching, offline storage) and send deltas. Use adaptive quality for media, plus a data-saver mode. Avoid unnecessary polling (use push). Test with network throttling.

**Q4. Why should large file uploads go directly to object storage instead of through your API server?**

**A.** Routing uploads through the API doubles bandwidth usage (client → server → S3), ties up server memory, connections and threads for a long time, limits throughput, and makes autoscaling harder. Presigned URLs (with multipart and resumable upload) let clients upload straight to S3, which scales without limit, while the server only issues short-lived signed URLs and processes the file asynchronously via events.

**Q5. Your AWS bill shows huge "data transfer out" costs. How do you reduce it?**

**A.** Put a CDN (CloudFront) in front of static and media content. CloudFront egress is cheaper and caching reduces origin egress. Compress responses, optimize image formats and sizes, set long cache headers for versioned assets, and use ETag/304. Remove unnecessary payload fields and keep chatty service-to-service traffic within the same AZ/VPC (cross-AZ transfer also costs). Use VPC endpoints for S3 to avoid NAT gateway data charges.

## [21. Load Balancing Basics](../01-Fundamentals/21-Load-Balancing-Basics.md)

**Q1. What is a load balancer and why do we need it?**

**A.** A component that distributes incoming traffic across multiple backend servers behind a single endpoint. It enables horizontal scaling, improves availability (health checks remove failed servers), allows zero-downtime deploys (draining), and can offload TLS, routing and security features.

**Q2. Explain the difference between L4 and L7 load balancers.**

**A.** L4 works at the transport layer. It routes based on IP and port without inspecting content, so it's very fast, protocol-agnostic (any TCP/UDP), and usually passes TLS through. L7 understands HTTP. It can route by path, host, headers or cookies, terminate TLS, do sticky sessions, rewrites, compression and WAF, and supports canary splits, at higher CPU cost. Use L7 for web/API/gRPC routing and L4 for raw TCP/UDP, extreme throughput, or static IPs (AWS NLB).

**Q3. How do health checks work? What makes a good health check?**

**A.** The LB probes each target periodically (e.g. HTTP GET `/health` every 10 s) and marks it unhealthy after N consecutive failures and healthy after M successes. Passive checks watch real traffic errors. A good readiness check is fast, unauthenticated, and verifies the instance can truly serve (critical dependencies like the DB reachable). It shouldn't check every downstream service, because one shared dependency failing would mark all instances unhealthy at once. Liveness should be separate and simpler.

**Q4. Isn't the load balancer itself a single point of failure?**

**A.** It can be. Managed cloud LBs are built from many nodes across AZs, so they're redundant. Self-hosted ones should run as a pair: active-passive with a floating virtual IP (keepalived/VRRP), or active-active behind DNS or anycast. For global systems, DNS-based global load balancing spreads traffic across regional LBs.

**Q5. What is connection draining and why does it matter?**

**A.** When a target is removed (deploy, scale-in, failure), the LB stops sending it new requests but lets in-flight requests and connections finish for a configured period (deregistration delay). Without it, users get errors during every deploy. The app should cooperate: on SIGTERM, fail readiness, stop accepting new work, finish current requests, then exit.

## [22. Load Balancing Algorithms](../01-Fundamentals/22-Load-Balancing-Algorithms.md)

**Q1. Name common load balancing algorithms and when you'd use each.**

**A.** Round robin for identical servers and uniform requests. Weighted round robin for heterogeneous servers or canary traffic splits. Least connections or least outstanding requests for variable-duration or long-lived requests (WebSockets, uploads). IP hash or cookie affinity when a client must stick to a server. Consistent hashing for caches or sharded state, where minimal remapping matters. Power of two choices for large-scale distributed LBs needing good balance without global state.

**Q2. Why is round robin sometimes bad?**

**A.** It ignores actual load. If requests vary in cost (some take 5 ms, others 5 s) or servers differ in capacity, some servers pile up work while others idle. A server stuck in a GC pause keeps receiving its share. Least outstanding requests or P2C adapt to real load.

**Q3. What's the problem with IP hash, and what's better?**

**A.** Many users share one public IP (mobile carrier NAT, corporate proxies), so one server gets a disproportionate load. Also, plain `hash % N` remaps almost all clients when N changes. For stickiness, prefer L7 cookie-based affinity, or better, make servers stateless. For sharding, use consistent hashing with virtual nodes.

**Q4. Explain the "power of two choices" algorithm and why it works well.**

**A.** For each request, randomly choose two servers and send the request to the less loaded one. Pure "least loaded" across many independent load balancers causes herding, because they all pick the same server at once. Pure random gives uneven load. Two random choices reduce the maximum load exponentially compared to one random choice, need only local information, and avoid herding. Envoy and Nginx's `random two` implement it.

**Q5. How would you do a canary release with a load balancer?**

**A.** Deploy the new version as a separate target group or pool. Use weighted routing to send a small percentage (1–5%) of traffic to it, optionally by header or cookie for internal users first. Monitor error rate, latency and business metrics against the baseline. Increase the weight gradually, and roll back instantly by setting the weight to 0 if metrics degrade. Tools: ALB weighted target groups, Nginx `split_clients`, Argo Rollouts, Istio.

## [23. Stateless vs Stateful](../01-Fundamentals/23-Stateless-vs-Stateful.md)

**Q1. What's the difference between stateless and stateful services?**

**A.** A stateless service keeps no client-specific data between requests. Each request is self-contained, so any instance can serve it, and instances can be added, removed or restarted freely. A stateful service retains data that affects future requests (sessions, connections, stored data), so requests depend on a specific instance, and scaling or failover requires replication, partitioning or affinity.

**Q2. Why are stateless services easier to scale?**

**A.** All instances are interchangeable, so the load balancer can use any algorithm, auto-scaling can add or remove instances without migrating data, failures lose nothing (just retry on another instance), and deploys can replace instances one by one. The state is centralized in purpose-built stores that handle replication and durability.

**Q3. How do you make a legacy app with in-memory sessions horizontally scalable?**

**A.** Quick fix: sticky sessions at the load balancer, but that gives uneven load and loses sessions when an instance dies. Proper fix: move sessions to a shared store (Redis) or switch to token-based auth (JWT with refresh tokens). Also move uploaded files to S3, in-memory caches to Redis, counters and locks to Redis, and cron jobs to a single scheduler or distributed locks.

**Q4. Can you avoid stateful components entirely?**

**A.** No. Databases, caches, queues and search indexes hold state by definition, and some workloads are inherently stateful (WebSocket gateways, game servers, stream processing). The goal is to isolate state into a few well-managed systems (often managed cloud services) with replication and backups, and keep everything else stateless.

**Q5. JWT makes auth stateless — what's the downside?**

**A.** You can't easily revoke a JWT before it expires, since the server doesn't look anything up. Logout, banning or a role change won't take effect until expiry. Mitigations: short-lived access tokens (5–15 min) with refresh tokens stored server-side (revocable), a small denylist in Redis for revoked token IDs, and a token version per user checked occasionally. JWTs are also bigger than session IDs and must not hold sensitive data, since the payload is only base64-encoded, not encrypted.

## [24. Single Point of Failure (SPOF)](../01-Fundamentals/24-Single-Point-of-Failure.md)

**Q1. What is a SPOF? Give examples in a typical web architecture.**

**A.** A component whose failure brings down the whole system because it has no redundancy. Examples: a single database primary without a standby, a single load balancer or Nginx VM, all instances in one AZ, one DNS provider, a cache the app can't work without, one NAT gateway, one payment provider, manually managed TLS certificates, and a single engineer with production knowledge.

**Q2. How do you eliminate a SPOF in the database layer?**

**A.** Run a standby replica in another AZ with synchronous (or semi-synchronous) replication, plus automatic failover (RDS Multi-AZ, Patroni for self-managed Postgres). Clients connect via a DNS endpoint or proxy that follows the primary, with retry logic. Add backups and point-in-time recovery, copied to another region, and regularly test restores. For read availability add read replicas, and for regional disasters use cross-region replicas.

**Q3. What's the difference between active-active and active-passive redundancy?**

**A.** Active-active: all copies serve traffic at the same time. On failure the others absorb the load, which gives better utilization and instant failover, but each copy needs headroom and the data must be synchronized (hard for writes). Active-passive: a standby takes over only on failure. It's simpler and common for databases, but resources sit idle and failover takes time, with a risk that the standby is broken if it isn't tested.

**Q4. You added a second server, but the system still failed during an AWS AZ outage. Why?**

**A.** Both servers were in the same AZ (or on the same host or rack), so they shared fate. Or another dependency was still single: the DB in one AZ, one NAT gateway, a single Redis, or a shared synchronous service. Redundancy only works when the copies fail independently. Spread across AZs, and audit every dependency in the request path.

**Q5. Is it always worth removing every SPOF?**

**A.** No. It's a cost and complexity trade-off driven by business impact and the availability target (SLO). Multi-region active-active is expensive and complex. For an internal tool, a single instance with good backups and fast recovery (low MTTR) may be fine. Prioritize SPOFs on critical user paths (checkout, payments, login), and accept documented, monitored SPOFs elsewhere, with a recovery plan.
