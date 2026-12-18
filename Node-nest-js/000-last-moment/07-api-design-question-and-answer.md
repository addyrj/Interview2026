# Api Design Q&A

## Cyient interview follow-ups

**Q. How do you debug an OData service?**

**A.** Reproduce the exact request and capture status and safe error details. Inspect the service metadata and run a minimal entity-set GET. Add query options one at a time and correlate the failure with server or provider logs. Verify the fix with the original request and a regression case. [OData walkthrough](../07-api-design/odata-debugging.md)

**Q. An OData filter returns HTTP 400. What do you check first?**

**A.** Compare the wire request with metadata. Check the field name, literal type, URL encoding, and whether the service supports the option. Test the smallest valid filter before adding projection or expansion. [OData walkthrough](../07-api-design/odata-debugging.md)

## Important scenario Q&A

**Q. A timeout causes clients to submit the same creation twice. What result should the API return?**

**A.** Scope an idempotency key to the actor and operation, store the first outcome atomically and return that result on retry. Test concurrent submissions.

## [173. REST API Design — Best Practices](../07-api-design/173-rest-api-design-best-practices.md)

**Q1. What makes an API "RESTful" vs just "using HTTP"?**

**A.** True REST (per Roy Fielding's definition) requires: resource-based URLs, standard HTTP verbs used correctly, statelessness, cacheability where applicable, a uniform interface, and (strictly) HATEOAS (hypermedia links). Most "RESTful" APIs in practice follow the resource/verb/status-code conventions but skip strict HATEOAS — this is sometimes called "pragmatic REST" rather than pure REST.

**Q2. Why should REST APIs be stateless?**

**A.** Statelessness means the server doesn't store any client context between requests — each request is self-contained (carries auth token, needed params). This allows horizontal scaling (any server instance can handle any request, since no server holds client-specific memory state), simplifies load balancing, and improves reliability (a server restart doesn't lose per-client state).

**Q3. What's the difference between 401 and 403 status codes?**

**A.** 401 Unauthorized** means the request lacks valid authentication (no token, or an expired/invalid token) — "we don't know who you are." **403 Forbidden** means the request IS authenticated, but the authenticated user lacks permission for this specific action — "we know who you are, but you can't do this."

**Q4. Should DELETE requests have a body?**

**A.** Generally no — DELETE should operate purely on the resource identified by the URL (`/orders/5`). While the HTTP spec technically allows a body, many servers/proxies/caches don't support or forward it reliably. If you need extra context for a delete (e.g., a reason), prefer a query param or a dedicated endpoint.

**Q5. How do you handle an action that doesn't map cleanly to CRUD, like "approve an order"?**

**A.** Model it as a state-changing sub-resource or action endpoint: e.g., `POST /orders/5/approve` (treating "approve" as creating an approval record/event) or `PATCH /orders/5` with `{ status: 'APPROVED' }`. The former is more explicit and auditable for complex business actions; the latter is simpler for straightforward status transitions. Avoid custom verbs directly as top-level resources (`POST /approveOrder`).

**Q. Tricky interview question**

```javascript
// What's the difference between PUT /orders/5 and PATCH /orders/5
// if both are called with body: { status: 'SHIPPED' }?
```

**A.** `PUT` means "replace the entire resource" — semantically, if other fields exist on the order (e.g., `items`, `total`) and they're NOT included in the body, a strict PUT implementation should treat them as removed/reset to default (full replacement). `PATCH` means "partially update" — only the fields provided (`status`) are changed; everything else on the resource stays untouched. In practice, many APIs implement PUT more leniently (merge-like), but the correct semantic distinction is: PUT = idempotent full replace, PATCH = partial modify.

## [174. RESTful Routes Convention](../07-api-design/174-restful-routes-convention.md)

**Q1. What are the 7 traditional RESTful actions (as popularized by Rails)?**

**A.** index (list), show (single item), new (render create form — HTML apps only), create (POST to save), edit (render update form — HTML apps only), update (PUT/PATCH to save changes), destroy (DELETE). JSON APIs typically implement only index, show, create, update, destroy since "new" and "edit" are about rendering HTML forms, which a JSON API's frontend (React/Vue) handles client-side.

**Q2. How do you represent a resource's sub-action that isn't a plain CRUD operation, e.g., "mark order as delivered"?**

**A.** Model it either as an update to the resource's state (`PATCH /orders/:id` with `{status: 'DELIVERED'}`) or as a nested action resource (`POST /orders/:id/deliveries`, treating "delivery" as a created record/event). The second is better when the action itself needs its own metadata (timestamp, delivered-by, location) and audit trail.

**Q3. Should route parameter names match the resource name, e.g., `:userId` vs generic `:id`?**

**A.** For nested routes, using descriptive names like `:userId` and `:postId` (rather than reusing generic `:id` for both) avoids ambiguity and makes middleware/handler code clearer, especially in deeply nested routes (`/users/:userId/posts/:postId/comments/:commentId`).

**Q4. Why is `PUT /products` (without an ID) generally invalid?**

**A.** PUT replaces a SPECIFIC resource at a known URI — it requires an identifier (`/products/5`). `PUT /products` (the collection, no ID) is ambiguous: should it replace the ENTIRE collection? Some APIs do support this for bulk-replace semantics, but it's non-standard and should be used carefully/documented explicitly if implemented.

**Q5. How do you keep nested routes from getting too deep (e.g., `/a/:id/b/:id/c/:id/d/:id`)?**

**A.** Best practice caps nesting at 1-2 levels. Beyond that, "promote" deeper resources to top-level with a filter query param instead: e.g., instead of `/users/:id/posts/:id/comments/:id/likes`, use `/likes?commentId=X`. This keeps URLs manageable and avoids coupling deeply unrelated resources into one URL chain.

**Q. Tricky interview question**

```javascript
// You have: GET /users/:id/posts/:postId/comments
// A client requests GET /users/5/posts/999/comments, but post 999 belongs to user 7, not user 5.
// What should the API return, and why?
```

**A.** It should return **404 Not Found** (treating the combination as "not found" in this scope), NOT the comments of post 999. The route implies a scoping relationship — comments must belong to a post that belongs to the specified user. The handler must explicitly verify `post.userId === req.params.id` before returning data; otherwise it's an authorization/data-leak bug (returning data that doesn't match the claimed hierarchy, or worse, leaking another user's data).

## [175. API Versioning (/api/v1/)](../07-api-design/175-api-versioning-api-v1.md)

**Q1. What are the three common ways to version an API, and their trade-offs?**

**A.** URI path** (`/api/v1/`): simple, visible, cacheable per-version, but "pollutes" the URL and implies the resource itself has versions (debatable semantically). **Header-based** (`Accept-Version` or custom header): keeps URLs clean, more RESTfully "correct" since the resource identity doesn't change, but harder to test manually (can't just click a link) and less visible/discoverable. **Query param** (`?version=2`): simple but easy to forget, and mixes version info with actual query filters — least recommended.

**Q2. How long should you support an old API version before removing it?**

**A.** Depends on the client base: public APIs with third-party integrations need months (sometimes years) of notice; internal APIs where you control all clients can deprecate much faster (days/weeks) since you can coordinate the migration directly. Always communicate a clear sunset date, monitor actual traffic on the old version, and don't remove it until traffic is near-zero or the deadline has definitively passed with adequate warning.

**Q3. Should the database schema also be versioned alongside the API?**

**A.** Not usually in lockstep — database schema evolution is typically handled via migrations that are backward-compatible at each step (additive columns, not immediately dropping old ones), independent of API version numbers. The API layer's job is to transform the SAME underlying data into whichever shape the requested version expects, as shown in the advanced example.

**Q4. What HTTP response headers communicate API deprecation to clients?**

**A.** `Deprecation: true` (or a date) signals the endpoint/version is deprecated. `Sunset: <date>` (RFC 8594) tells clients exactly when it will stop being available. Clients/SDKs can programmatically detect these and log warnings, prompting developers to migrate before the hard cutoff.

**Q5. Is it ever acceptable to NOT version an API at all?**

**A.** For very early-stage internal APIs with a single consumer you fully control (e.g., your own frontend, deployed together with the backend in the same release), strict versioning can be overkill — you can coordinate breaking changes via synchronized deploys. But the moment there are multiple independent clients (mobile apps users don't auto-update, third-party integrations), versioning becomes necessary.

**Q. Tricky interview question**

```javascript
// A mobile app's older version only reads res.body.price as a Number.
// The backend adds a NEW field res.body.discountedPrice without touching `price`.
// Does this require a new API version?
```

**A.** No.** This is an additive, backward-compatible change — the old `price` field is untouched, and old clients simply won't look at (and will safely ignore) the new `discountedPrice` field since JSON parsers don't error on unexpected extra fields. Versioning is needed only for changes that BREAK existing client assumptions: removing/renaming a field, changing a field's type, changing required request parameters, or changing status code behavior.

## [176. Pagination — Cursor vs Offset](../07-api-design/176-pagination-cursor-vs-offset.md)

**Q1. Why is `OFFSET` slow for large page numbers in SQL databases?**

**A.** `OFFSET N` doesn't jump directly to row N — the database must still scan through and discard the first N rows before it can start returning results. As N grows (deep pages), this scan cost grows linearly, making later pages progressively slower, even though the final result set size (LIMIT) stays constant.

**Q2. Can you jump to an arbitrary page (e.g., "go to page 50") with cursor pagination?**

**A.** Not directly — cursor pagination only supports "next" (and optionally "previous" with a reversed cursor), not arbitrary random access, because it's based on sequentially walking from a known anchor point. If arbitrary page-jumping is a hard UX requirement, offset pagination (or a hybrid/precomputed index) is necessary.

**Q3. What makes a good cursor field?**

**A.** It must be **unique** (no duplicates, so no items get skipped/repeated) and **sortable in a stable, monotonic order** matching the query's `ORDER BY` (e.g., auto-increment ID, MongoDB ObjectId [which is time-ordered], or a composite of timestamp + unique ID as tiebreaker). It should also ideally be indexed for fast range queries (`WHERE id > cursor`).

**Q4. How do "opaque" cursors (base64-encoded) improve API design over exposing raw IDs?**

**A.** Opaque cursors hide implementation details (which fields are used for sorting/pagination) from the client, so the backend can change its internal pagination logic (e.g., switch sort fields, add a tiebreaker) without breaking the API contract — clients just pass back whatever cursor string they were given, without parsing or depending on its internal structure.

**Q5. How would you implement "previous page" with cursor pagination?**

**A.** Maintain both a `before` and `after` cursor parameter. For "previous," reverse the sort order, query items before the cursor, limit, then reverse the result back to the original display order. Alternatively, store cursors for each page visited client-side (in app state) so "previous" just re-uses a cached cursor rather than needing true backward cursor queries.

**Q. Tricky interview question**

```javascript
// A user is on "page 2" (offset pagination, 20 items/page) of a product list sorted by newest first.
// While they're viewing page 2, 5 NEW products get inserted at the top of the list.
// What happens when they click "page 3"?
```

**A.** They will see **5 duplicate items** that they already saw on page 2 (or, depending on direction, skip 5 items they haven't seen yet) — because "page 3" is defined as "rows 41-60 right now," but 5 new rows shifted everything down by 5 positions since page 2 was loaded. This is the classic offset pagination instability problem. Cursor pagination avoids this entirely because "give me items after ID X" remains correct regardless of how many new items get inserted elsewhere in the list.

## [177. Filtering + Sorting + Searching](../07-api-design/177-filtering-and-sorting-and-searching.md)

**Q1. What's the difference between filtering and searching?**

**A.** Filtering** narrows results by EXACT or range criteria on structured fields (`category=electronics`, `price between X and Y`) — deterministic, boolean match. **Searching** finds results by relevance/similarity on text content (`q=running shoes`), often with fuzzy matching, typo tolerance, and ranked results by relevance score — typically needs a text index or dedicated search engine for good quality at scale.

**Q2. Why whitelist filter and sort fields instead of allowing any field from the query string?**

**A.** Security (prevent NoSQL/SQL injection via unexpected operators), predictability (avoid unindexed-field queries causing slow full scans), and API contract clarity (clients should only rely on documented, supported filters — not accidentally depend on internal/undocumented fields that might change).

**Q3. How would you implement a combined AND/OR filter, e.g., "brand is Dell OR HP, AND price < 50000"?**

**A.** Build the query object with explicit `$and`/`$or` (MongoDB) or `AND`/`OR` (SQL) clauses based on parsed query params: e.g., `{ $and: [{ $or: [{brand:'Dell'},{brand:'HP'}] }, { price: {$lt: 50000} }] }`. Alternatively, support comma-separated values for implicit OR within one field (`?brand=Dell,HP` → `$in`) and treat different query params as implicit AND, covering the common 90% case without needing a full query DSL.

**Q4. When should you move search to a dedicated engine like Elasticsearch instead of using your main database?**

**A.** When you need fuzzy/typo-tolerant matching, relevance ranking (TF-IDF/BM25 scoring), faceted search (aggregated filter counts), or search across millions of documents with sub-second latency. Elasticsearch is purpose-built for these; a general-purpose database's text search (`$text`, `LIKE`, basic full-text) works for simpler, smaller-scale needs but degrades in quality and speed at scale.

**Q5. How do you return applied filters/sort info back to the client, and why is it useful?**

**A.** Include a `meta` object in the response showing `appliedFilters`, `sort`, `page`, `limit`, `total`. This helps clients (especially SPAs) sync UI state (which filter chips are "active," total result count for "Showing 1-20 of 532") without needing to separately track what was sent, and helps catch bugs where a filter param was silently ignored (e.g., typo in query param name).

**Q. Tricky interview question**

```javascript
// GET /products?sort=password&limit=99999
// What's wrong with this request if the server blindly applies req.query to the sort/limit?
```

**A.** Two issues: (1) **Unsafe sort field** — sorting by `password` (or any sensitive/unintended field) might not leak the field's VALUE directly, but it can leak information through side channels (e.g., inferring password hash ordering, or just exposing internal schema fields that shouldn't be sortable). The fix is a sort-field whitelist. (2) **Unbounded limit** — `limit=99999` could force the server to fetch and serialize a huge number of records, causing memory spikes or DoS-like slowdowns. The fix is capping `limit` server-side (e.g., `Math.min(100, requestedLimit)`) regardless of what the client requests.

## [178. API Response Format Standard](../07-api-design/178-api-response-format-standard.md)

**Q1. What fields are commonly included in a standard success response envelope?**

**A.** `success` (boolean, or sometimes implied by status code alone), `data` (the actual payload), `meta` (optional: pagination, filters, timing info), sometimes `message` (human-readable confirmation like "Order created successfully"). Keep it minimal — avoid redundant fields that duplicate information already in HTTP headers/status codes.

**Q2. Should the HTTP status code alone be enough to determine success, or is a `success` field in the body also needed?**

**A.** The status code is the authoritative signal (2xx = success, 4xx/5xx = failure) and should always be correct. A `success` boolean field in the body is a convenience for clients that may not easily inspect the status code (e.g., some older HTTP libraries, GraphQL-style clients) and makes response parsing logic uniform regardless of how the response was received. Both together is common and safe practice.

**Q3. How do you handle an endpoint that can return EITHER a single object OR an array depending on query params (e.g., `?id=5` vs no param)?**

**A.** Best practice: avoid this ambiguity. Use separate conventions — `GET /products/:id` always returns a single object in `data`; `GET /products?id=5` (if supported as a filter) always returns an array in `data`, even if it only matches one item. Never let the SAME endpoint return different shapes based on input — this breaks client-side type assumptions.

**Q4. How should a standard response format interact with API versioning?**

**A.** The envelope structure itself (the "outer shape": `success`, `data`, `meta`) typically stays stable ACROSS versions — only the CONTENTS of `data` change between versions (different field names, nesting). This way, even clients handling multiple API versions can share generic envelope-parsing logic.

**Q5. What's the benefit of having `res.success()`/`res.paginated()` helper methods on the response object instead of writing `res.json({...})` manually in every handler?**

**A.** Centralizes the envelope shape in ONE place — if you need to add a field (e.g., `requestId` for tracing) to every response, you change it once in the helper rather than hunting through every route handler. It also reduces the chance of typos/inconsistency (e.g., forgetting `success: true` in some handler) across a large codebase with many contributors.

**Q. Tricky interview question**

```javascript
// Should `data` be `null` or omitted entirely when a DELETE succeeds with no content to return?
```

**A.** Best practice: for a `204 No Content` response, send NO body at all (`res.status(204).send()`) — per HTTP spec, a 204 response must not have a body, and most HTTP clients will error or ignore it if you try to attach JSON. If you want to confirm success with a body, use `200 OK` with `{ success: true, data: null }` instead of `204`. Mixing "204 status + a JSON body" is a spec violation that can cause inconsistent behavior across HTTP clients/proxies.

## [179. Error Response Format Standard](../07-api-design/179-error-response-format-standard.md)

**Q1. Why use a `code` field separate from the HTTP status code?**

**A.** HTTP status codes are coarse-grained (e.g., `400` covers MANY different validation failures). A `code` field like `EMAIL_ALREADY_EXISTS` vs `INVALID_PHONE_FORMAT` lets clients distinguish between different `400`-class errors programmatically and show the exact right message/action, which the status code alone can't convey.

**Q2. Should error codes be strings (`"USER_NOT_FOUND"`) or numbers (`4001`)?**

**A.** Strings are generally preferred — they're self-documenting (readable in logs, networking tools, docs without a lookup table), less likely to collide/need central registry management, and easier for new developers to understand at a glance. Numeric codes are more common in older/legacy systems or where extreme payload size matters (rare for JSON APIs).

**Q3. How do you avoid leaking sensitive information in error messages while still being helpful?**

**A.** Distinguish operational (expected, safe-to-share) errors from programming (unexpected, unsafe) errors. For operational errors (validation, not found, duplicate), the message can be specific and helpful since it doesn't reveal internals. For unexpected/programming errors (DB connection failure, null pointer bugs), always return a generic message ("Something went wrong") to the client while logging the FULL detailed error (stack trace, query, etc.) server-side only.

**Q4. How should a 422 Unprocessable Entity differ from a 400 Bad Request in error response design?**

**A.** `400` typically means the request itself is malformed (bad JSON, missing required param). `422` means the request is well-formed syntactically but fails semantic/business validation (e.g., valid JSON, but `age: -5` is semantically invalid). Many APIs use 400 for both to keep things simple, but strict REST design distinguishes them — the error response SHAPE stays the same either way; only the status code and specific `code`/`details` differ.

**Q5. How do you handle errors from a downstream service (e.g., a third-party payment gateway timeout) in your error format?**

**A.** Wrap/translate the downstream error into YOUR OWN standard shape rather than passing through the third party's raw error format — e.g., catch the payment gateway's specific error, map it to `{ code: 'PAYMENT_GATEWAY_TIMEOUT', message: 'Payment processing timed out, please retry', statusCode: 503 }`. This keeps your API's error contract consistent regardless of which downstream service failed, and avoids leaking third-party implementation details to your clients.

**Q. Tricky interview question**

```javascript
// A validation error occurs on TWO fields at once (email missing AND age invalid).
// Should the API return only the FIRST error found, or ALL errors at once?
```

**A.** Best practice is to return **ALL validation errors at once** (in the `details` array), not just the first one encountered. If the API only reports the first error, the client fixes it, resubmits, and then discovers the SECOND error — a frustrating "whack-a-mole" UX requiring multiple round trips. Collecting and returning all violations in one response (as validation libraries like Joi/Zod/express-validator do by default or with configuration) lets the client show/fix everything in one pass.

## [180. HATEOAS](../07-api-design/180-hateoas.md)

**Q1. What problem does HATEOAS actually solve in practice, if most APIs don't fully implement it?**

**A.** Even partial HATEOAS (conditional action links based on state) is valuable for: (1) reducing client-side business logic duplication (client doesn't need to independently know "orders can only be cancelled while status=PLACED" — it just checks if the link exists), (2) decoupling URL structure from client hardcoding, letting backend change paths without breaking clients that follow links, (3) self-documenting APIs where the response itself reveals available next actions.

**Q2. What is the Richardson Maturity Model, and where does HATEOAS fit?**

**A.** It's a model ranking REST API maturity in 4 levels: Level 0 (single URI, one HTTP method, essentially RPC-over-HTTP), Level 1 (multiple resource URIs), Level 2 (proper HTTP verbs + status codes — where MOST "RESTful" APIs sit today), Level 3 (HATEOAS — hypermedia-driven, fully discoverable). Most real-world APIs stop at Level 2; true Level 3 is rare because of the added complexity for marginal practical benefit in most use cases.

**Q3. How does HATEOAS relate to API versioning?**

**A.** In theory, a fully HATEOAS-driven client is MORE resilient to backend changes because it follows links rather than hardcoding URLs — so some non-breaking structural changes don't require a new version at all. However, it doesn't eliminate the need for versioning entirely — changes to the DATA SHAPE within a resource, or removed/renamed fields, still require versioning regardless of how discoverable the URLs are.

**Q4. What's a common format/standard for structuring HATEOAS links (`_links`)?**

**A.** HAL (Hypertext Application Language)** is a popular convention: `_links` object with `rel` names as keys, each holding `{ href, method, title }`. Other standards include JSON:API's `links` object and Siren. These standardize HOW links are structured so generic client libraries can parse them without API-specific knowledge.

**Q5. Does HATEOAS make an API harder or easier to test/consume for simple clients (e.g., a quick mobile app integration)?**

**A.** It can make SIMPLE, fixed-workflow clients slightly more complex initially (parsing/following links instead of just hitting known URLs), but it pays off for COMPLEX, evolving systems with many state-dependent actions (payment flows, order lifecycles) — where hardcoding every business rule client-side would be more error-prone and harder to keep in sync with backend logic changes.

**Q. Tricky interview question**

```javascript
// Does HATEOAS mean the client should hardcode NO URLs at all, not even the entry point?
```

**A.** Correct in the PURIST interpretation — true HATEOAS means the client only hardcodes ONE entry-point URL (e.g., the API root `/`), and discovers EVERY other URL by following links returned in responses, treating the API like a state machine navigated via hypermedia (similar to a human browsing a website by clicking links, never typing URLs directly). In practice, almost no production REST API implements this strictly — most "RESTful" APIs (including Razorpay, Stripe) use some HATEOAS-like link fields for discoverability/UX but still document and let clients rely on known URL patterns. Few real systems achieve "Level 3" of the Richardson Maturity Model (full HATEOAS).

## [181. GraphQL with Node.js](../07-api-design/181-graphql-with-nodejs.md)

**Q1. What's the fundamental architectural difference between REST and GraphQL?**

**A.** REST exposes MULTIPLE endpoints, each returning a FIXED shape determined by the server. GraphQL exposes a SINGLE endpoint where the CLIENT determines the response shape by specifying exactly which fields it wants, for potentially deeply nested/related data, in one query.

**Q2. What are Query, Mutation, and Subscription in GraphQL?**

**A.** Query** — read operations (like GET in REST). **Mutation** — write operations that change data (like POST/PUT/PATCH/DELETE in REST) — mutations execute sequentially (not in parallel) per GraphQL spec, unlike queries which can run in parallel. **Subscription** — real-time operations where the server pushes updates to the client over a persistent connection (typically WebSocket), used for live data (chat, notifications).

**Q3. What is over-fetching and under-fetching, and how does GraphQL address both?**

**A.** Over-fetching: a REST endpoint returns more fields than the client needs (wasted bandwidth). Under-fetching: a REST endpoint doesn't return enough related data, forcing additional requests. GraphQL addresses both because the client explicitly specifies the exact fields AND relationships needed in one query — nothing more, nothing less, and nested data comes back in the same request.

**Q4. What is the N+1 problem in GraphQL, and how is it typically solved?**

**A.** When a parent list (e.g., 100 users) each triggers a separate DB call for a nested field (e.g., each user's orders), you get 1 query for users + N queries for orders = N+1 queries, which doesn't scale. It's solved with **DataLoader** (or similar batching utilities), which collects all individual `.load(id)` calls made within the same tick and issues ONE batched query (`WHERE userId IN (...)`) instead of N separate ones.

**Q5. Why might you choose GraphQL over REST for a mobile app specifically?**

**A.** Mobile apps are especially sensitive to over-fetching (limited bandwidth/battery) and under-fetching (multiple round trips add latency, worse on unreliable mobile networks). GraphQL lets a mobile client request EXACTLY the fields it needs for a given screen in ONE request, minimizing both payload size and round trips — directly improving perceived performance and battery/data usage.

**Q. Tricky interview question**

```javascript
// query { users { name orders { total } } }
// If there are 100 users, how many times does the `orders` resolver function get CALLED
// (not how many DB queries run)?
```

**A.** The resolver function is called **100 times** — once per `User` object in the list, because GraphQL resolves each field of each object in the list independently by default. This is exactly why naive implementations cause the N+1 problem: 100 calls to the `orders` resolver could mean 100 separate DB queries. The FIX (DataLoader) doesn't reduce the number of resolver CALLS (still 100), but it batches them so all 100 calls collapse into ONE actual database query, executed once all 100 `.load()` calls have been queued within the same event loop tick.

## [182. Apollo Server](../07-api-design/182-apollo-server.md)

**Q1. What's the difference between `startStandaloneServer` and `expressMiddleware` in Apollo Server v4?**

**A.** `startStandaloneServer` spins up its OWN minimal HTTP server — quick for standalone GraphQL services or prototypes, but you can't easily add custom Express middleware (session handling, REST routes alongside it). `expressMiddleware` integrates Apollo Server INTO an existing Express app, letting you combine GraphQL with REST routes, custom middleware, and full control over the HTTP server setup.

**Q2. What is Apollo Federation and why would a large company use it?**

**A.** Federation lets you split a single large GraphQL schema into multiple independently deployable "subgraphs," each owned by a different team/service, then compose them via a Gateway into one unified graph for clients. This solves organizational scaling: without it, one team/schema becomes a bottleneck for a large company with many backend teams each owning different domains (users, orders, payments).

**Q3. How does Apollo Server handle errors differently from a raw try/catch in resolvers?**

**A.** Any error thrown (or rejected promise) inside a resolver is automatically caught by Apollo Server, formatted into the GraphQL spec's `errors` array in the response (alongside any partial `data` that WAS successfully resolved), and can be customized globally via the `formatError` function — centralizing error shaping instead of needing try/catch in every single resolver.

**Q4. Why is `context` created freshly per-request rather than once per server instance?**

**A.** Because context often holds request-specific data: the authenticated user, request-scoped DataLoader caches, tracing/request IDs. Sharing one context object across requests would leak data between different users' requests (a serious security bug) and break DataLoader's per-request caching guarantees.

**Q5. What built-in protections does Apollo Server offer against malicious/expensive queries?**

**A.** Apollo Server supports plugins/validation rules for query depth limiting, query complexity analysis (assigning a "cost" to each field and rejecting overly expensive queries), and (in Apollo Server's landscape) tools like `graphql-query-complexity` or `graphql-depth-limit` integrate as validation rules. It also supports disabling introspection and the GraphQL Playground in production to reduce attack surface/information leakage.

**Q. Tricky interview question**

```javascript
// Two different GraphQL requests hit the server concurrently.
// If `context` creates a new DataLoader instance each time, do requests ever share cached data?
```

**A.** No, and that's intentional.** Each request gets its OWN `context` (and thus its own fresh `DataLoader` instance), so caching is scoped strictly to a SINGLE request's lifetime. This is correct behavior — if DataLoader caches were shared ACROSS requests, one user's resolved data could leak into another user's response (a serious bug/security issue), or stale data could be served after an update. DataLoader's caching is meant only to deduplicate/batch calls WITHIN one request's resolution, not across requests.

## [183. GraphQL Schema + Resolvers](../07-api-design/183-graphql-schema-and-resolvers.md)

**Q1. What's the difference between `String` and `String!` in a GraphQL schema?**

**A.** `String` means the field is nullable — it can return a string value OR `null`. `String!` means NON-NULL — the field must always resolve to an actual string value; if the resolver returns `null`/`undefined`, GraphQL treats it as a schema-violation error and bubbles the null up to the nearest nullable ancestor.

**Q2. What are the four resolver function arguments, and what does each represent?**

**A.** `(parent, args, context, info)`. **parent** — the resolved value of the field's parent object (useful for nested fields needing data from the parent, like `order.userId`). **args** — the arguments passed to this field in the query (e.g., `{ id: "5" }` for `order(id: "5")`). **context** — shared, per-request data available to ALL resolvers (auth info, DataLoaders, DB connections). **info** — metadata about the execution state (field name, schema, query AST) — rarely used except for advanced tooling.

**Q3. When does a field NOT need an explicit resolver?**

**A.** When the field name on the schema type exactly matches a property name on the object returned by the PARENT resolver, GraphQL's default resolver automatically reads that property. E.g., if `Query.orders` returns `[{ id, total }]` and the schema has `type Order { id: ID! total: Float! }`, no explicit resolver is needed for `id` or `total` — only for fields requiring extra lookups/computation (like `user` needing a separate DB call).

**Q4. What is an Enum type used for in a GraphQL schema, and what's its benefit over using a plain String?**

**A.** An Enum restricts a field's possible values to a fixed, named set (e.g., `enum OrderStatus { PLACED SHIPPED DELIVERED }`). Unlike a plain `String`, GraphQL validates at the QUERY level that only these exact values are used as arguments/returned — catching typos (`"SHIPED"`) and invalid values before they ever reach a resolver, and giving clients auto-complete/documentation of valid options via introspection.

**Q5. How would you handle a field that's expensive to compute and rarely requested, like `User.totalLifetimeSpend`?**

**A.** Because GraphQL only calls a field's resolver IF the client actually requests that field in their query, expensive/rarely-needed fields are naturally "lazy" — if a client's query doesn't include `totalLifetimeSpend`, its resolver never runs at all. This is one of GraphQL's built-in efficiency benefits over REST, where a fixed endpoint response always computes ALL its fields regardless of whether the client needs them.

**Q. Tricky interview question**

```javascript
// type Order { user: User! }   (non-null)
// Resolver: user: (order) => usersDb.find(u => u.id === order.userId)
// If the matching user doesn't exist in usersDb, find() returns undefined.
// What happens to the ENTIRE query response?
```

**A.** GraphQL treats `undefined` the same as `null` for a non-nullable field — since `User!` promises the field can NEVER be null, this triggers a **null bubbling / error propagation**: GraphQL throws an error for this field, and because the field is non-nullable, the error propagates UP to the nearest NULLABLE ancestor field, nulling it out instead (or nulling the entire `data` object if everything up the chain is non-nullable). This is why schema nullability choices matter — an overly strict `!` on a field that CAN realistically be missing can cause much larger parts of a response to disappear than expected.

## [184. GraphQL Queries + Mutations](../07-api-design/184-graphql-queries-and-mutations.md)

**Q1. Why does the GraphQL spec require mutation top-level fields to execute sequentially but allow query fields to execute in any order (including parallel)?**

**A.** Because mutations have side effects — order matters for correctness (e.g., `deductStock` then `createOrder` must happen in that sequence, not reversed or interleaved unpredictably). Queries are pure reads with no side effects, so their resolution order doesn't affect correctness, allowing the engine to optimize by resolving independent query fields concurrently for better performance.

**Q2. What is the "userErrors" / "payload" pattern in GraphQL mutations, and why is it preferred over throwing errors for validation?**

**A.** Instead of throwing an exception (which gets reported in the generic top-level `errors` array, disconnected from which specific field/mutation caused it, and nulls out the mutation's result), the mutation returns a payload object containing BOTH the (possibly null) result AND a `userErrors` array with field-specific, structured error info. This lets the client map errors directly to form fields and keeps the response `data` fully intact and typed, rather than mixed into GraphQL's generic error-handling machinery meant for unexpected failures.

**Q3. Can a single GraphQL request contain BOTH queries and mutations?**

**A.** No — a single GraphQL OPERATION (document) must be either entirely a query, entirely a mutation, or entirely a subscription; you can't mix top-level Query and Mutation fields in one operation. However, a mutation's SELECTION SET (the `{ ... }` after the mutation field) can request nested read-like data as part of the mutation's response (e.g., `createOrder(...) { order { id total } }` — this IS reading the result, but it's part of the mutation's own return type, not a separate query).

**Q4. Why should clients use GraphQL variables instead of string-interpolating values directly into the query text?**

**A.** Variables (`mutation($id: ID!) { toggleTodo(id: $id) { done } }` with `variables: { id: "1" }`) avoid injection-style bugs, allow the GraphQL server to cache/parse the QUERY STRUCTURE once and reuse it across different variable values (better performance for repeated queries), and avoid manual escaping of special characters in string-interpolated values (quotes, newlines).

**Q5. How do you implement optimistic UI updates on the client for a mutation, and what GraphQL client feature supports this?**

**A.** Clients like Apollo Client support an `optimisticResponse` option — the UI immediately renders an assumed successful result (e.g., showing the new todo as added) BEFORE the server actually responds, then reconciles with the REAL response when it arrives (rolling back if the mutation actually failed). This improves perceived performance for actions where failure is rare, at the cost of needing careful rollback/reconciliation logic for the failure case.

**Q. Tricky interview question**

```javascript
// mutation {
//   a: toggleTodo(id: "1") { done }
//   b: toggleTodo(id: "1") { done }
// }
// Both fields toggle the SAME todo. What is the final value of todo.done, and why does field order matter here?
```

**A.** Because mutation fields execute **sequentially in the order written**, `a` runs first (flips `done` from, say, `false` to `true`), THEN `b` runs (flips it back to `false`). The final state is `false` — toggled twice, back to its original value. This determinism is a GraphQL spec guarantee specifically for mutations (unlike queries, which may resolve fields in any/parallel order since reads shouldn't have order-dependent side effects) — critical for writing mutations that depend on each other's results within the same request.

## [185. GraphQL Subscriptions](../07-api-design/185-graphql-subscriptions.md)

**Q1. Why do Subscriptions typically use WebSocket instead of plain HTTP?**

**A.** Plain HTTP request/response is fundamentally request-initiated — the client must ask, then the server responds once, then the connection (logically) ends. Subscriptions need the SERVER to push data to the client at arbitrary times, which requires a persistent, bidirectional connection — WebSocket (or alternatives like Server-Sent Events) provides this, unlike standard HTTP.

**Q2. What does the `subscribe` function need to return, and how does it differ from a normal resolver?**

**A.** A normal resolver returns a VALUE (or a Promise resolving to one). A subscription's `subscribe` function must return an **AsyncIterator** — an object that can be iterated with `for await...of`, yielding a new value each time an event occurs. GraphQL's execution engine consumes this iterator and pushes each yielded value to the client as a new subscription message.

**Q3. Why is filtering (e.g., by `orderId`) necessary in subscription resolvers?**

**A.** Without filtering, a published event broadcasts to EVERY client subscribed to that FIELD NAME, regardless of which specific entity (order, chat room, user) they care about — this can leak OTHER users' data to clients who shouldn't see it, and wastes bandwidth sending irrelevant updates. `withFilter` (or manual filtering inside the AsyncIterator) ensures only matching, authorized events reach each specific subscriber.

**Q4. How would you scale GraphQL subscriptions across multiple server instances behind a load balancer?**

**A.** Use a distributed PubSub backend (Redis Pub/Sub via `graphql-redis-subscriptions`, or a managed service) so that an event published by the server instance handling a mutation reaches ALL other instances, which then forward it to their own locally-connected WebSocket subscribers — the same cross-instance broadcast pattern used for scaling Socket.IO.

**Q5. What's an alternative to GraphQL Subscriptions for real-time features, and when might you prefer it?**

**A.** Plain WebSocket/Socket.IO (without GraphQL) or Server-Sent Events (SSE) are simpler alternatives when you don't need GraphQL's typed query language for the real-time channel itself — e.g., a simple "new notification" ping doesn't need a rich subscription schema. GraphQL Subscriptions are most valuable when the real-time payload itself benefits from GraphQL's type safety, nested field selection, and consistency with the rest of your existing GraphQL API/schema.

**Q. Tricky interview question**

```javascript
// A client subscribes to `orderStatusChanged(orderId: "5")`.
// Before the subscription connects, a mutation already changed order 5's status.
// Does the subscribing client receive that earlier change?
```

**A.** No.** Like Redis Pub/Sub (which `graphql-subscriptions`' PubSub is often built on or modeled after), GraphQL subscriptions are fire-and-forget — a client only receives events published WHILE it is actively subscribed. Any change that happened BEFORE the subscription connection was established is missed. If clients need the CURRENT state plus future updates, the typical pattern is: first run a Query to fetch current state, THEN start the Subscription for ongoing updates — two separate operations combined client-side.

## [186. REST vs GraphQL](../07-api-design/186-rest-vs-graphql.md)

**Q1. How does caching differ between REST and GraphQL, and why does it matter?**

**A.** REST benefits from HTTP's built-in caching semantics — each resource has its OWN URL, so browsers, CDNs, and proxies can cache `GET /products/5` using standard `Cache-Control`/`ETag` headers without any special effort. GraphQL typically uses a SINGLE endpoint (often via POST, which isn't cached by default), so caching requires application-level strategies: persisted queries (giving each unique query a cacheable ID), Apollo Client's normalized cache, or a dedicated GraphQL CDN (e.g., Apollo's GraphCDN). This is a genuine, non-trivial trade-off against GraphQL's flexibility.

**Q2. Does GraphQL make versioning unnecessary?**

**A.** It significantly REDUCES the need for versioning for ADDITIVE changes — clients request specific fields, so adding new fields/types doesn't break existing queries (unused new fields are simply never requested by old clients). However, it does NOT eliminate versioning entirely — removing or fundamentally changing the meaning/type of an EXISTING field still breaks clients using it; GraphQL best practice favors deprecating fields (`@deprecated` directive) and adding new ones rather than hard version-bumping the whole schema, but a true breaking change still needs careful migration.

**Q3. What's a key operational/learning-curve difference between the two?**

**A.** REST's mental model (resources + HTTP verbs + status codes) is widely understood, has mature tooling (Postman, Swagger/OpenAPI, simple curl debugging), and most engineers onboard quickly. GraphQL requires learning schema design, resolver patterns, the N+1 problem and DataLoader, and client-side query management (fragments, caching) — a real additional learning investment that pays off mainly for complex, relational, multi-client systems.

**Q4. Can GraphQL and REST coexist in the same system, and is this common in practice?**

**A.** Yes, and it's VERY common. Many production systems use REST for simple, cacheable, or file-related endpoints (public APIs, webhooks, file uploads/downloads) and GraphQL for complex internal dashboards or mobile apps needing flexible nested queries — choosing per use case rather than an all-or-nothing company-wide decision.

**Q5. How does error handling differ philosophically between REST and GraphQL?**

**A.** REST uses HTTP status codes as the PRIMARY signal of success/failure (404, 500, etc.), with the body providing details. GraphQL ALWAYS returns `200 OK` at the HTTP layer (even for most application errors), with success/failure communicated via the response body's `data` (present or null) and `errors` array — this is a deliberate design choice since a single GraphQL request can PARTIALLY succeed (some fields resolve, others error), which doesn't map cleanly to one single HTTP status code the way a REST request (success/fail as a whole) does.

**Q. Tricky interview question**

```javascript
// A junior engineer says: "GraphQL is always faster than REST because it avoids over-fetching."
// Is this universally true?
```

**A.** Not universally true.** GraphQL avoids OVER-FETCHING (unused fields) and UNDER-FETCHING (multiple round trips) for COMPLEX, NESTED data needs — but it introduces its OWN performance risks: the N+1 resolver problem if not mitigated with DataLoader, loss of HTTP-level caching (CDN/browser caching that REST gets "for free" via GET + URLs), and the overhead of query parsing/validation on every request (vs. a REST endpoint that's often a simpler, more directly-optimized code path). For a SIMPLE, flat-data endpoint, a well-cached REST GET can easily outperform an equivalent GraphQL query once you factor in caching layers. The "faster" claim depends entirely on the specific data shape, caching strategy, and resolver implementation quality.

## [187. gRPC with Node.js](../07-api-design/187-grpc-with-nodejs.md)

**Q1. Why is gRPC generally faster than REST/JSON for service-to-service calls?**

**A.** Protocol Buffers are a compact BINARY serialization format — smaller payload size and much faster parse/serialize than text-based JSON. HTTP/2 (which gRPC uses) supports multiplexing many concurrent calls over a SINGLE TCP connection (avoiding per-call connection setup overhead that can affect HTTP/1.1), and header compression (HPACK) reduces repeated metadata overhead across calls.

**Q2. What are the four types of gRPC calls?**

**A.** Unary** — single request, single response (like a normal function call). **Server streaming** — single request, server sends back a STREAM of responses over time (e.g., live order status updates). **Client streaming** — client sends a STREAM of requests, server responds once (e.g., uploading chunks of a large file, getting one final confirmation). **Bidirectional streaming** — both sides stream continuously and independently (e.g., a real-time chat/collaboration feature).

**Q3. What is a `.proto` file, and why must field numbers be stable once a message is in use?**

**A.** A `.proto` file defines the SCHEMA (services, RPC methods, message types with typed fields) using Protocol Buffers' IDL (Interface Definition Language). Field NUMBERS (not names) are what's actually encoded in the compact binary wire format — if you change a field's number after deployment, old binary data (encoded with the old number) will be misinterpreted by code expecting the new numbering, corrupting data silently. Field NAMES can be changed freely since they only affect generated code, not the wire format.

**Q4. How does gRPC handle errors, compared to REST's HTTP status codes?**

**A.** gRPC has its OWN set of status codes (`OK`, `NOT_FOUND`, `INVALID_ARGUMENT`, `UNAUTHENTICATED`, `INTERNAL`, etc.) separate from HTTP status codes, communicated via the call's status/trailers rather than the HTTP response code (though under the hood, gRPC still uses HTTP/2, often returning `200 OK` at the HTTP layer regardless of the gRPC-level outcome — similar philosophically to how GraphQL separates HTTP status from its own `errors` field).

**Q5. When would you choose gRPC over REST or GraphQL for a new system?**

**A.** Choose gRPC for internal, high-throughput, low-latency service-to-service communication within a microservices architecture, especially when you control BOTH ends (client and server) and want strict, strongly-typed contracts with code generation across multiple languages (gRPC has first-class support for many languages via the same `.proto` file). Avoid it for public-facing browser APIs (prefer REST/GraphQL, or gRPC-Web with a proxy if truly needed) due to limited native browser support.

**Q. Tricky interview question**

```javascript
// Why can't a web browser directly call a gRPC server the same way it calls a REST API with fetch()?
```

**A.** gRPC relies on **HTTP/2 trailers** (special metadata sent AFTER the response body, used to communicate the final call status) and raw binary framing that browser `fetch`/`XMLHttpRequest` APIs don't expose or fully support. Browsers' HTTP implementations are designed around REST/HTTP semantics, not gRPC's specific HTTP/2 usage pattern. The workaround is **gRPC-Web**, a browser-compatible protocol variant that gets translated to real gRPC by a proxy (commonly Envoy) sitting between the browser and the actual gRPC backend — the browser never talks "true" gRPC directly.

## [188. Protocol Buffers](../07-api-design/188-protocol-buffers.md)

**Q1. Why is Protobuf's binary encoding smaller than the equivalent JSON?**

**A.** Field NAMES (`"userId"`, `"userName"`) are never transmitted in the binary format — only small integer FIELD NUMBERS are encoded, with the schema mapping numbers back to names on both ends. Numeric values use variable-length integer encoding (varints) that's more compact than decimal text representation for most values, and there's no extra punctuation/whitespace/quoting overhead that JSON text requires.

**Q2. What does "forward and backward compatibility" mean for Protobuf schemas, and what changes are safe vs. unsafe?**

**A.** Safe (compatible) changes**: adding a new field with a NEW, unused field number; renaming a field (names don't affect the wire format); removing a field (as long as its number is never reused for something else later — best practice is to mark it `reserved`). **Unsafe (breaking) changes**: changing an existing field's NUMBER, changing a field's fundamental TYPE in an incompatible way (e.g., `string` to `int32`), or reusing a removed field's number for a different purpose.

**Q3. What is the difference between `proto2` and `proto3` regarding field presence/optionality?**

**A.** `proto2` had explicit `required`/`optional` keywords with clear presence tracking (you could always tell if a field was set vs. absent). `proto3` initially removed `required` (controversial — made evolving schemas safer but lost explicit optionality) and made all fields implicitly "optional" with default values when unset, UNTIL the `optional` keyword was reintroduced later (proto3.15+) to allow explicit presence tracking when genuinely needed.

**Q4. How does a `repeated` field in Protobuf map to JavaScript, and is empty vs. unset distinguishable?**

**A.** A `repeated` field decodes to a JavaScript array. An EMPTY array (`[]`) and an "unset" repeated field are generally indistinguishable in proto3 — both decode to an empty array, since repeated fields don't have a separate "unset" binary representation (there's just zero occurrences of that field number in the encoded bytes).

**Q5. Why would a team choose Protobuf + gRPC over a simpler alternative like MessagePack or just compressed JSON?**

**A.** Protobuf's biggest additional value over "just a smaller binary format" is the ENFORCED, CODE-GENERATED SCHEMA — the `.proto` file is the single source of truth that generates consistent, type-checked client/server code across MULTIPLE languages. MessagePack/compressed JSON save bytes too, but don't inherently provide this strong, generated-code contract or the built-in RPC service definitions that gRPC layers on top of Protobuf messages.

**Q. Tricky interview question**

```javascript
// You serialize a message with an OLD .proto schema (missing a newly-added field).
// A DIFFERENT service decodes it using a NEWER .proto schema that includes that new field.
// What happens to the new field in the decoded result?
```

**A.** The new field will have its **default value** (e.g., `0` for numbers, `""` for strings, empty list for repeated fields) — NOT an error, NOT a crash. This is Protobuf's deliberate **forward compatibility** design: binary data encoded with an older schema can be safely decoded by code using a newer schema (as long as field numbers of EXISTING fields were never reused/changed), because the decoder simply won't find bytes for field numbers that weren't present in the sender's encoding, and fills in defaults. This property is why Protobuf is considered safe for rolling deployments where different services may briefly run different schema versions.

## [189. WebSocket with Node.js (ws)](../07-api-design/189-websocket-with-nodejs-ws.md)

**Q1. How is WebSocket different from HTTP?**

**A.** HTTP is request-response — client always initiates, connection typically closes after response (or is reused via keep-alive but still request-response). WebSocket upgrades an HTTP connection into a persistent, full-duplex TCP connection — either side can send data at any time without the other side asking first. HTTP is for "give me X"; WebSocket is for continuous two-way streams like chat, live tracking, live dashboards.

**Q2. What is the WebSocket handshake?**

**A.** Client sends a normal HTTP GET request with headers `Upgrade: websocket`, `Connection: Upgrade`, and a `Sec-WebSocket-Key`. If the server supports WebSocket, it replies with `101 Switching Protocols` and a `Sec-WebSocket-Accept` header (a hash of the key, proving it understood the request). After this handshake, the same TCP socket is reused for WebSocket framing instead of HTTP.

**Q3. Why do you need a heartbeat (ping/pong) mechanism?**

**A.** TCP connections can die silently — network drop, phone sleep, NAT timeout — without either side sending a proper close frame. Without heartbeat, the server keeps a "dead" socket open indefinitely, wasting memory and miscounting active users. Ping/pong periodically checks liveness: server pings, client's WebSocket implementation auto-pongs; if no pong comes back within a timeout, the server terminates the connection.

**Q4. Can WebSocket and a REST API run on the same port?**

**A.** Yes. Both are built on top of HTTP's initial handshake, so you can create one `http.Server`, pass it to both Express (for REST routes) and `ws.Server({ server })` (for WebSocket upgrade requests). The server inspects whether a request has `Upgrade: websocket` header — if yes, `ws` handles it; otherwise Express's normal middleware chain handles it.

**Q5. When would you choose raw `ws` over Socket.io?**

**A.** Choose `ws` when you want a lightweight, standards-compliant WebSocket with full control and minimal overhead (e.g., microservice-to-microservice real-time link, or a simple notification channel) and don't need automatic reconnection, fallback transports, or rooms/namespaces. Choose Socket.io when you need those higher-level features out of the box (browser compatibility fallback, auto-reconnect, rooms, broadcasting helpers) at the cost of a slightly heavier protocol that isn't plain WebSocket on the wire.

**Q. Tricky interview question**

```javascript
const WebSocket = require('ws');
const wss = new WebSocket.Server({ port: 9000 });
let count = 0;

wss.on('connection', (socket) => {
  count++;
  console.log('Clients:', count);
  socket.on('close', () => {
    count--;
    console.log('Clients:', count);
  });
});
// If 3 clients connect then 1 disconnects abruptly (kills network, no close frame sent),
// does count go down immediately?
```

**A.** No, not immediately.** A clean `socket.close()` fires the `'close'` event right away. But if a client's network dies abruptly (phone goes into a tunnel, laptop lid closes), no close frame is sent — the server has no idea the client is gone until either (a) a `send()` to that socket fails, or (b) the ping/pong heartbeat mechanism detects it (typically 30-60s later) and calls `terminate()`, which then fires `'close'`. This is exactly why production WebSocket servers MUST implement heartbeat — without it, "zombie" connections stay counted and consume memory for a long time.

## [190. Socket.io — Complete Guide](../07-api-design/190-socket.io-complete-guide.md)

**Q1. What is the difference between `ws` and `socket.io`?**

**A.** `ws` is a thin, spec-compliant WebSocket implementation — raw frames, no extra features, smaller footprint. `socket.io` is a higher-level library built on top of WebSocket (with HTTP long-polling fallback) that adds automatic reconnection, rooms, namespaces, acknowledgements, and a named-event API. Socket.io's protocol is NOT plain WebSocket on the wire (it has its own handshake/packet format), so a `socket.io` server can't talk to a raw `ws` client and vice versa.

**Q2. What are rooms and namespaces in Socket.io?**

**A.** A **room** is an arbitrary string label you can add any connected socket to (`socket.join('room1')`) to broadcast to a subset of clients. A **namespace** is a separate communication channel at the connection level (e.g., `/chat`, `/admin`) — each namespace has its own set of connected sockets and events, useful for separating concerns like public chat vs admin dashboard over the same server.

**Q3. How does Socket.io handle reconnection?**

**A.** The client-side library automatically detects disconnection and retries connecting with exponential backoff (configurable via `reconnectionDelay`, `reconnectionAttempts`). On reconnect, it gets a **new** socket.id by default, so your app must re-run any "join room"/"register user" logic on the `'connect'` event — Socket.io does not automatically restore room membership.

**Q4. How do you authenticate a Socket.io connection?**

**A.** Use `io.use((socket, next) => {...})` middleware that runs before the connection is accepted, reading `socket.handshake.auth` (client sends via `io(url, { auth: { token } })`) or `socket.handshake.headers`. Verify the token (e.g., JWT) and call `next()` to accept or `next(new Error(...))` to reject. This runs once per connection, not per event.

**Q5. Difference between `socket.emit`, `socket.broadcast.emit`, `socket.to(room).emit`, and `io.emit`?**

**A.** `socket.emit` → only to that one client. `socket.broadcast.emit` → to all OTHER connected clients except the sender. `socket.to(room).emit` → to all clients in that room except the sender. `io.emit` or `io.to(room).emit` → to everyone (optionally scoped to room) INCLUDING the sender if they're in it.

**Q. Tricky interview question**

```javascript
io.on('connection', (socket) => {
  socket.join('room1');
  socket.emit('msg', 'to self');
  socket.to('room1').emit('msg', 'to room1 except self');
  io.to('room1').emit('msg', 'to room1 including self');
});
// If ONLY this one socket is in room1, how many 'msg' events does IT receive?
```

**A.** 2.** It receives the `socket.emit` ("to self") and the `io.to('room1').emit` ("to room1 including self") — that's 2 messages. The `socket.to('room1').emit(...)` line explicitly **excludes the sender itself**, even though the sender is in that room, so it does NOT receive that third message. This "to() excludes sender, io.to() includes everyone" distinction is one of the most commonly tested Socket.io interview traps.

## [191. Socket.io Rooms + Namespaces](../07-api-design/191-socket.io-rooms-and-namespaces.md)

**Q1. What's the default namespace in Socket.io?**

**A.** `/` — when you write `io.on('connection', ...)` without calling `.of()`, you're implicitly working with the default namespace. All clients that connect with just `io(url)` (no path) land here.

**Q2. Can a single client be connected to multiple namespaces at once?**

**A.** Yes. `io('http://host/chat')` and `io('http://host/admin')` from the same client create two logically separate Socket.io connections (often multiplexed over the same underlying transport/engine.io connection to save resources), each with its own socket.id, events, and middleware.

**Q3. How do you broadcast to everyone in a room except the sender vs including the sender?**

**A.** `socket.to(room).emit(event, data)` excludes the sender. `io.to(room).emit(event, data)` (or the namespace equivalent `nsObj.to(room).emit(...)`) includes every socket in that room, including the sender if it's a member.

**Q4. Are rooms shared between namespaces?**

**A.** No. Each namespace maintains its own independent room registry. A room named `order_123` in the `/customers` namespace is unrelated to a room with the same name in `/admin` or the default `/` namespace.

**Q5. When would you use namespaces instead of just rooms?**

**A.** Use namespaces when you need to separate entire FEATURES/concerns with different authentication, middleware, and event vocabularies (e.g., public chat vs internal admin tooling vs a separate IoT device channel). Use rooms when sockets share the same auth/feature context but you need to scope broadcasts to a dynamic subset (e.g., "everyone watching this specific order" within the customer-facing feature).

**Q. Tricky interview question**

```javascript
const ns1 = io.of('/a');
const ns2 = io.of('/b');

ns1.on('connection', (socket) => socket.join('team1'));
ns2.on('connection', (socket) => socket.join('team1'));

ns1.to('team1').emit('msg', 'hello from a');
```

**A.** Only sockets connected to namespace `/a` AND in room `team1` receive the message. Even though `ns2` also has sockets in a room literally named `'team1'`, **rooms are namespace-scoped** — `team1` under `/a` and `team1` under `/b` are entirely separate room registries internally. `ns1.to('team1').emit()` can never reach a socket connected only to `/b`, regardless of matching room names. This trips people up because the room *name* is identical, but Socket.io keeps a per-namespace room map.

## [192. Server-Sent Events (SSE)](../07-api-design/192-server-sent-events-sse.md)

**Q1. How is SSE different from WebSocket?**

**A.** SSE is one-directional (server → client only) and built directly on HTTP — no special upgrade handshake, works over plain `fetch`/HTTP infra, and browsers get free auto-reconnect via `EventSource`. WebSocket is full-duplex (both directions) and requires a protocol upgrade from HTTP to a different framing protocol. Use SSE when you only need server push; use WebSocket when the client also needs to push data on the same channel.

**Q2. Why doesn't SSE need special proxy/firewall configuration like WebSocket sometimes does?**

**A.** Because SSE is just a regular, very long-lived HTTP GET response with `Content-Type: text/event-stream` — it looks like ordinary HTTP traffic to proxies, load balancers, and firewalls, so it "just works" through most existing infrastructure, unlike WebSocket's protocol upgrade which some older/strict proxies refuse to pass through.

**Q3. How does automatic reconnection and resume work in SSE?**

**A.** The browser's native `EventSource` automatically retries the connection (default ~3 seconds, configurable server-side via a `retry:` field) if it drops. On retry, the browser sends a `Last-Event-ID` header with the ID of the last event it successfully received (set via the `id:` field in the event stream), letting the server resume sending from the correct point instead of restarting from scratch.

**Q4. What are the limitations of SSE?**

**A.** One-directional only — client can't send data back over the same connection (you'd need a separate regular HTTP POST for that). Limited to text data (no binary, unlike WebSocket). Browsers (not all other HTTP clients) have a per-domain concurrent connection limit (historically 6 for HTTP/1.1) that can be hit if you open many SSE streams to the same host — mitigated by HTTP/2 multiplexing.

**Q5. When would you pick SSE over polling or WebSocket?**

**A.** Pick SSE when you need real-time server push but never need the client to send data on that channel, when you want automatic reconnection "for free," and when your traffic needs to pass cleanly through standard HTTP infrastructure (CDNs, proxies) without special WebSocket support. Example: live order status, live notification feed, streaming AI model responses token-by-token.

**Q. Tricky interview question**

```javascript
// Client-side
const es = new EventSource('/stream');
es.onmessage = (e) => console.log('A:', e.data);
es.addEventListener('ping', (e) => console.log('B:', e.data));

// Server sends:
// data: hello\n\n
// event: ping\ndata: pong\n\n
```
What logs on the client console?

**A.**

```
A: hello
B: pong
```
**Explanation:** `onmessage` only fires for events with NO explicit `event:` field (they default to type `"message"`). The second block explicitly sets `event: ping`, so it does NOT trigger `onmessage` — it only triggers listeners registered for that specific named event type via `addEventListener('ping', ...)`. This is a common SSE gotcha: forgetting that named events bypass `onmessage` entirely.

## [193. API Documentation (Swagger/OpenAPI)](../07-api-design/193-api-documentation-swagger-openapi.md)

**Q1. What's the difference between Swagger and OpenAPI?**

**A.** "Swagger" was the original name of both the specification and the tooling. In 2015 the specification was donated to the Linux Foundation and renamed **OpenAPI Specification (OAS)**; "Swagger" now refers mainly to the tooling ecosystem (Swagger UI, Swagger Editor, swagger-jsdoc) that implements/consumes the OpenAPI spec. People still use the terms interchangeably in conversation.

**Q2. How can you generate the OpenAPI spec without hand-writing a huge YAML file?**

**A.** Use `swagger-jsdoc`, which scans JSDoc-style `@openapi` comment blocks placed directly above route handlers and compiles them into a spec object — keeping documentation physically next to the code it describes, reducing drift. Alternatively, some frameworks (like NestJS with `@nestjs/swagger`) generate the spec automatically from decorators on controllers/DTOs.

**Q3. What can you DO with an OpenAPI spec besides rendering docs?**

**A.** Generate client SDKs in multiple languages (via `openapi-generator`), validate incoming requests/outgoing responses against the schema at runtime (`express-openapi-validator`), import directly into Postman/Insomnia for testing, run contract tests in CI to catch breaking API changes, and generate mock servers for frontend development before the backend is ready.

**Q4. Should you expose Swagger UI in production?**

**A.** Generally no, or only behind authentication. It exposes your full API surface (including internal/admin routes if not carefully scoped) and the "Try it out" feature lets anyone fire real requests against production if the routes aren't protected elsewhere. Common practice: enable it only in `development`/`staging` environments, or protect `/api-docs` with the same auth as sensitive routes.

**Q5. How does OpenAPI help frontend/backend teams work in parallel?**

**A.** The backend team can write the OpenAPI spec first (API-first design) and generate a mock server from it immediately. The frontend team then builds against that mock using the exact documented shapes, while the backend team implements the real logic behind the same contract. When both are done, integration is smooth because both sides agreed on the contract upfront rather than discovering mismatches at integration time.

**Q. Tricky interview question**

**Question:** Your OpenAPI spec says a field `email` is `required: true` in the request body schema, but your Express handler doesn't actually validate it — a request without `email` still succeeds with a 201. Is this a documentation bug or a code bug?

**A.** Both — but it's a serious code bug primarily.** The spec's `required: true` is a *contract promise* to every API consumer that your server WILL reject requests missing `email`. If the actual code doesn't enforce it, consumers (and auto-generated client validators) will build logic assuming the server validates it, while in reality malformed data silently gets through. In interviews, the key insight expected is: **OpenAPI documents an intended contract, but does NOT automatically enforce it** — unless you explicitly wire in request validation middleware (e.g., `express-openapi-validator`) that validates incoming requests against the same spec, the spec and the real behavior can diverge dangerously.

## [194. Postman + Testing APIs](../07-api-design/194-postman-and-testing-apis.md)

**Q1. What is the difference between a Postman Collection and an Environment?**

**A.** A **Collection** is a saved, organized set of requests (the "what" — endpoints, methods, bodies). An **Environment** is a set of key-value variables (`baseUrl`, `token`, `apiKey`) that get substituted into collection requests using `{{variable}}` syntax, letting the SAME collection run against dev, staging, or production just by switching the active environment.

**Q2. How do you chain requests in Postman (e.g., use a login token in later requests)?**

**A.** In the "Tests" (or "Post-response") script of the login request, extract data from the response and save it to a variable: `pm.environment.set("token", pm.response.json().token)`. Later requests then reference `{{token}}` in their headers/body, and Postman substitutes the saved value automatically.

**Q3. What is Newman and why is it used?**

**A.** Newman is Postman's command-line collection runner. It takes an exported `collection.json` (and optionally an `environment.json`) and runs every request + its test scripts headlessly, printing pass/fail results and returning a non-zero exit code on failure — which makes it ideal for wiring Postman test suites into CI/CD pipelines so API regressions are caught automatically on every deploy.

**Q4. How do you write an assertion/test in Postman?**

**A.** In the request's "Tests" tab, use the `pm` API: `pm.test("description", () => { pm.expect(pm.response.code).to.eql(200); })`, or shorthand helpers like `pm.response.to.have.status(200)`. These run after the response arrives and show green/red pass/fail indicators in the Postman UI, and feed into Newman's CI reports the same way.

**Q5. Besides manual testing, what else is Postman used for?**

**A.** Automated regression testing (via Newman/CI), API documentation (Postman can publish collections as browsable docs, similar to Swagger), mock servers (simulate an API before the real backend exists, useful for frontend dev), monitoring (scheduled runs that alert if a production API starts failing), and importing OpenAPI specs directly to auto-generate a collection.

**Q. Tricky interview question**

**Question:** Your Postman collection has a "Login" request followed by a "Get Profile" request that uses `{{token}}`. In the **Collection Runner**, you run the whole collection, but "Get Profile" fails with 401 every time, even though running it manually right after Login works fine. Why?

**A.** The most common cause is an **environment/scope mismatch**: `pm.environment.set()` sets the variable on the currently selected **environment**, but if the Collection Runner is executed with a DIFFERENT environment selected (or no environment at all, falling back to **globals**), the token saved during the run never reaches "Get Profile" because it's looking it up in the wrong scope, or the variable was set only as a **local/collection** variable that doesn't persist between separate runner iterations correctly. The fix is to make sure the test script's variable scope (`pm.environment` vs `pm.collectionVariables` vs `pm.globals`) matches what's actually selected when the Collection Runner executes, and that order-of-execution (Login MUST run before Get Profile within that run) is respected — Collection Runner runs requests top-to-bottom by default, so folder/request ordering matters.
