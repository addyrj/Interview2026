# Express Q&A

## Important scenario Q&A

**Q. An Express route returns a response and later logs headers already sent. What should change?**

**A.** Make each handler path return or delegate exactly once. Trace response commits and add tests for success, validation errors and late failures.

## [100. MVC Pattern in Express](../04-express/100-mvc-pattern-in-express.md)

**Q1. In the context of a JSON REST API (not server-rendered HTML), what does "View" mean in MVC?**

**A.** Since there's no HTML template rendering, "View" is reinterpreted as the SHAPE/STRUCTURE of the JSON response — i.e., how data is formatted before being sent via `res.json()`. Some architectures introduce a dedicated "serializer" or "presenter" layer for this (e.g., converting a DB document into a public-facing DTO, excluding sensitive fields like password hashes).

**Q2. What's the key responsibility boundary between Controller and Model?**

**A.** The Controller handles HTTP-specific concerns: reading `req`, validating/extracting input, choosing status codes, formatting the response. The Model handles DATA concerns: database queries, business rule validation, data transformation — it should have NO knowledge of `req`/`res` objects. This separation lets you test Model logic without spinning up an HTTP server, and swap out the HTTP layer (e.g., for a CLI tool) without touching Model code.

**Q3. Why is it considered bad practice for a Model method to accept and use the `res` object directly?**

**A.** It tightly couples data logic to the HTTP layer, destroying the Model's reusability and testability — you couldn't call that Model method from a background job, a CLI script, or a GraphQL resolver without dragging along an Express `res` object. Models should return data or throw errors; the Controller decides HOW to communicate the result over HTTP.

**Q4. How does MVC in Express differ from MVC in a framework like Ruby on Rails or Django?**

**A.** Rails/Django have MVC baked into the framework with strict conventions (auto-routing by naming convention, built-in ORM as the Model layer, template engines as View). Express is UNOPINIONATED — MVC is a PATTERN you impose yourself through folder structure (`routes/`, `controllers/`, `models/`) and discipline; Express doesn't enforce or auto-wire anything. This gives flexibility but requires more manual setup and team convention agreement.

**Q5. Where should request validation logic live in an MVC-structured Express app?**

**A.** Commonly, BASIC format/presence validation (is email present, is age a number) lives in a dedicated VALIDATION MIDDLEWARE layer (using `express-validator`/Joi/Zod) that runs BEFORE the controller — keeping the controller clean. BUSINESS RULE validation (is this email already taken, is this operation allowed given current state) often lives in the Model/Service layer, since it requires data access. The controller itself should ideally contain minimal logic — just orchestration.

**Q. Tricky interview question**

```javascript
// controllers/userController.js
exports.createUser = async (req, res) => {
  const user = await UserModel.create(req.body);
  res.status(201).json(user);
};

// models/userModel.js
exports.create = async (data) => {
  if (!data.email) throw new Error('Email required');   // sync throw inside async function
  return db.insert(data);
};

// What happens if 'Email required' is thrown, given the controller has NO try/catch?
```

**A.** The request HANGS (or crashes the process on unhandled rejection, depending on Node version/config) — because `createUser` is an `async` function and the error is thrown inside `UserModel.create` (also async), it becomes a REJECTED PROMISE. Since the controller's `await UserModel.create(...)` is not wrapped in try/catch, and Express doesn't automatically catch rejected promises from route handlers, the error is never passed to `next(err)` and the centralized error middleware never fires. The fix: wrap the controller logic in try/catch and call `next(err)`, or use an `asyncHandler` wrapper utility.

## [101. Controller + Service + Repository Pattern](../04-express/101-controller-and-service-and-repository-pattern.md)

**Q1. What's the core difference in responsibility between Service and Repository layers?**

**A.** The Repository is responsible ONLY for data access — CRUD operations against a specific data store, with NO business rules (e.g., `findById`, `insert`, `update`). The Service holds BUSINESS LOGIC — rules, validations that require data context, orchestration across multiple repositories, and side effects (sending emails, publishing events). The Service depends on the Repository (via its interface), never the other way around.

**Q2. Why is this pattern considered more testable than putting everything in a Model?**

**A.** Because the Service depends on the Repository through an abstraction (its public method signatures), tests can inject a FAKE/MOCK repository implementing the same interface but with simple canned responses — no real database connection needed. This makes business-logic tests fast, deterministic, and independent of database state/availability.

**Q3. How does this pattern make it easier to switch databases (e.g., MongoDB to PostgreSQL)?**

**A.** Since ALL database-specific code (query syntax, ORM calls) lives exclusively in the Repository layer, switching databases means rewriting ONLY the Repository implementations — the Service and Controller layers, which only call repository methods like `findById()`/`insert()`, remain completely untouched because they don't know or care which database is behind those calls.

**Q4. Where should a business rule like "a refund can't exceed the original payment amount" live?**

**A.** In the SERVICE layer — this is a business rule that requires combining data (payment amount) with logic (comparison) before deciding whether to proceed. It should NOT be in the Repository (which just executes queries) nor purely in the Controller (which shouldn't contain domain logic, only HTTP orchestration).

**Q5. Is this pattern overkill for a small CRUD app? When would you introduce it?**

**A.** For a very small app with simple CRUD and no real business rules, basic MVC (Controller + Model) is often sufficient — adding Service and Repository layers for trivial pass-through operations adds unnecessary indirection. Introduce this pattern when: (1) business logic grows complex enough to need isolated unit testing, (2) multiple data sources/repositories need to be orchestrated together, or (3) you anticipate needing to swap or mock the data layer (e.g., for testing or multi-database support).

**Q. Tricky interview question**

```javascript
// Service test using a MOCK repository (no real DB)
const mockRepo = {
  findByEmail: () => ({ id: 1, email: 'taken@example.com' }),  // simulate existing user
  insert: () => { throw new Error('Should never be called!'); },
};
const UserService = require('../services/userService');  // (imagine it's injectable)

// If UserService.registerUser({ email: 'taken@example.com' }) is called with mockRepo,
// what should happen, and why is this test valuable?
```

**A.** It should throw `'Email already registered'` (the business rule error) and NEVER call `mockRepo.insert()`. This test is valuable precisely BECAUSE it doesn't touch a real database — it verifies the Service's BUSINESS LOGIC (the uniqueness check) in complete isolation, running fast and deterministically. This is the core benefit of the Repository pattern: by depending on an INTERFACE (whatever shape the repository has) rather than a concrete DB client, tests can substitute a fake implementation, making business logic unit-testable without spinning up MongoDB/PostgreSQL.

## [102. Request Validation (express-validator / Joi / Zod)](../04-express/102-request-validation-express-validator-joi-zod.md)

**Q1. What's the architectural difference between `express-validator` and schema-based libraries like Joi/Zod?**

**A.** `express-validator` is MIDDLEWARE-CENTRIC — validation rules are expressed as a chain of Express middleware functions (`body('email').isEmail()`) that run IN the route definition itself, with errors collected via `validationResult(req)`. Joi/Zod are SCHEMA-CENTRIC — you define a schema object ONCE (reusable across routes/contexts, even outside Express), then call `.validate()`/`.parse()` on data explicitly. Schema-based approaches are often considered cleaner for complex nested validation and are framework-agnostic (reusable in non-Express contexts like a CLI tool or another framework).

**Q2. Why is Zod particularly popular in TypeScript projects specifically?**

**A.** Zod provides automatic TYPE INFERENCE — once you define a schema with `z.object({...})`, you can derive a TypeScript type from it via `z.infer<typeof schema>`, giving you a SINGLE SOURCE OF TRUTH for both runtime validation AND compile-time types. This eliminates the common problem of maintaining a TypeScript interface AND a separate validation schema that can drift out of sync.

**Q3. What does "sanitization" mean in request validation, and give an example?**

**A.** Sanitization TRANSFORMS input data to a safe/normalized form, distinct from just validating it's correct. Examples: `.trim()` removes whitespace, `.escape()` HTML-escapes strings to prevent XSS when later rendered, `.toLowerCase()` normalizes emails for consistent lookups, `.toInt()` converts a numeric string to an actual number. `express-validator` explicitly separates "validators" (checks) from "sanitizers" (transforms) but lets you chain both.

**Q4. How would you validate that a request body's data type matches EXACTLY, vs allowing type coercion?**

**A.** Zod by default is STRICT about types — `z.number()` rejects a string like `"25"` even if it looks numeric. To explicitly ALLOW coercion, use `z.coerce.number()`, which attempts `Number(value)` before validating. This distinction matters: for JSON bodies, strict typing usually makes sense (clients should send correct types); for QUERY STRINGS (always strings in HTTP), coercion is often necessary and expected.

**Q5. Where in the middleware chain should validation middleware be placed, and why?**

**A.** Validation middleware should run EARLY — right after body-parsing middleware (`express.json()`) but BEFORE any authentication/authorization or business logic that assumes well-formed data. This "fail fast" principle avoids wasting resources (DB calls, auth checks) on requests that are malformed anyway, and gives clients immediate, clear feedback about what's wrong with their request.

**Q. Tricky interview question**

```javascript
const schema = z.object({ age: z.number() });

app.post('/test', (req, res) => {
  const result = schema.safeParse(req.body);
  res.json({ success: result.success });
});

// Client sends: POST /test  Body: { "age": "25" }  (age as a STRING, not number)
// Does validation succeed or fail?
```

**A.** It FAILS (`success: false`). Even though `"25"` LOOKS like a valid age, Zod's `z.number()` performs STRICT type checking by default — it does NOT coerce a string to a number automatically. JSON itself preserves type information (unlike query strings), so `"25"` really is a string in the parsed JSON body, and Zod rejects it as a type mismatch. To accept and auto-convert string numbers, you'd need `z.coerce.number()` explicitly, which is commonly needed for QUERY STRING validation (where everything genuinely arrives as strings) but less expected for JSON bodies where clients should send proper types.

## [103. Response Methods (json, send, status, redirect)](../04-express/103-response-methods-json-send-status-redirect.md)

**Q1. What's the exact difference between `res.send()` and `res.json()`?**

**A.** `res.json(data)` ALWAYS JSON-stringifies its argument and sets `Content-Type: application/json`, regardless of the argument's type. `res.send(data)` is more generic: for a STRING it sets `text/html`; for a Buffer it sets `application/octet-stream`; for an object/array/boolean/number, it internally DELEGATES to `res.json()`. In practice, `res.json()` is preferred for APIs because it's explicit and unambiguous about intent.

**Q2. Why does `res.status(200)` not immediately send a response?**

**A.** `res.status(code)` only SETS the internal `res.statusCode` property and returns the `res` object itself to allow METHOD CHAINING (e.g., `res.status(404).json(...)`). The actual response is only sent/flushed when a TERMINAL method is called — `res.json()`, `res.send()`, `res.end()`, or `res.redirect()`. Calling `res.status()` alone leaves the request hanging if nothing terminal follows.

**Q3. What's the difference between `res.redirect(url)` and `res.redirect(301, url)`?**

**A.** `res.redirect(url)` defaults to a `302 Found` (temporary redirect) status code. `res.redirect(301, url)` explicitly uses `301 Moved Permanently`. The distinction matters for SEO and caching: browsers/search engines CACHE 301 redirects aggressively (treating the old URL as permanently gone), while 302 redirects are treated as temporary and re-checked on each visit. Use 301 for permanent URL changes, 302 for temporary ones (e.g., post-login redirects).

**Q4. How would you send a response with a specific HTTP status code but NO body?**

**A.** Use `res.sendStatus(code)` — e.g., `res.sendStatus(204)` sends status 204 with the STANDARD reason phrase text as the body ("No Content"). Alternatively, `res.status(204).end()` sends status 204 with a COMPLETELY EMPTY body (no text at all). The difference: `sendStatus()` includes the standard HTTP status text as plain text body; `.end()` sends nothing.

**Q5. Why is calling multiple terminal response methods for one request a bug, and what error does it produce?**

**A.** HTTP responses can only be sent ONCE per request — headers and body are flushed to the TCP socket as soon as a terminal method runs. Calling a second terminal method (e.g., `res.json()` twice) tries to modify/resend headers that have ALREADY been sent to the client, which Node's `http` module explicitly disallows, throwing `Error: Cannot set headers after they are sent to the client`. Always ensure exactly ONE terminal response call per code path, often by using `return` before each terminal call in conditional branches.

**Q. Tricky interview question**

```javascript
app.get('/test', (req, res) => {
  res.send('{"key":"value"}');   // a JSON-LOOKING STRING, not an object
});
// What Content-Type header does the client receive, and why does this matter?
```

**A.** The client receives `Content-Type: text/html`, NOT `application/json` — even though the string LOOKS like JSON. `res.send()` determines Content-Type based on the DATA TYPE passed, not its content: a JavaScript STRING always gets `text/html` by default (unless you already set Content-Type explicitly). To actually get `application/json`, you must either pass an actual OBJECT (`res.send({key:'value'})`, which internally calls `res.json()`), or use `res.json()` directly, or manually call `res.type('application/json')` before sending the string. This matters because many HTTP clients use the Content-Type header to decide HOW to parse the response body — a mismatched header can break client-side JSON parsing expectations.

## [104. HTTP Status Codes — Complete Guide](../04-express/104-http-status-codes-complete-guide.md)

**Q1. What's the difference between 400, 401, 403, and 404?**

**A.** 400 Bad Request** — the request itself is malformed/invalid (missing fields, wrong format). **401 Unauthorized** — authentication is missing or invalid (the server doesn't know WHO you are). **403 Forbidden** — the server knows who you are but you don't have PERMISSION for this action. **404 Not Found** — the requested resource simply doesn't exist (or the server wants to hide its existence for privacy/security).

**Q2. Why might an API use 422 instead of 400 for validation errors?**

**A.** 400 technically means the request is malformed at the HTTP/syntax level (e.g., broken JSON). 422 (Unprocessable Entity, from WebDAV, adopted broadly) means the request was syntactically VALID (well-formed JSON) but semantically incorrect per business rules (e.g., negative age, invalid enum value). Some API design styles (notably JSON:API) prefer 422 specifically for this distinction, though many APIs use 400 for both cases without issue — it's partly convention.

**Q3. What does 429 Too Many Requests typically pair with, and why?**

**A.** It typically pairs with a `Retry-After` header (seconds or a date) telling the client WHEN it's safe to retry. This lets well-behaved clients back off appropriately instead of hammering the server immediately, and it's a standard signal rate-limiting middleware (like `express-rate-limit`) sets automatically.

**Q4. What's the difference between 502, 503, and 504 in a server error context?**

**A.** 502 Bad Gateway** — a server acting as a proxy/gateway got an INVALID response from an upstream server. **503 Service Unavailable** — the server is temporarily unable to handle requests (e.g., overloaded, in maintenance) — often paired with `Retry-After`. **504 Gateway Timeout** — a proxy/gateway server did NOT get a response from the upstream server within its timeout window. These are common in microservice architectures where one service calls another.

**Q5. Should your API always return 500 for unexpected errors, or is there a better practice?**

**A.** 500 is the correct GENERIC fallback for truly unexpected server-side errors (bugs, uncaught exceptions) — but a well-designed API should use SPECIFIC codes (400/401/403/404/409/422/429) for all EXPECTED error conditions, reserving 500 only for genuinely unanticipated failures. Overusing 500 for everything (including client mistakes) makes monitoring/alerting noisy and unhelpful, since 500 spikes should mean "our code/infrastructure is broken," not "users are sending bad requests."

**Q. Tricky interview question**

```javascript
// A client sends a request, server redirects with 307, another with 302.
// What's the KEY difference between 301/302/307/308 redirects?
```

**A.** 301 (Moved Permanently)** and **302 (Found)** historically allowed browsers to CHANGE the method from POST to GET when following the redirect (a long-standing quirk), while **307 (Temporary Redirect)** and **308 (Permanent Redirect)** STRICTLY preserve the original HTTP method and body — introduced specifically to fix that ambiguity. So: 301 vs 308 are both "permanent" but 308 guarantees method preservation; 302 vs 307 are both "temporary" but 307 guarantees method preservation. For API redirects where preserving the method/body matters (e.g., redirecting a POST request), use 307/308, not 301/302.

## [105. CORS in Express](../04-express/105-cors-in-express.md)

**Q1. What problem does CORS solve, and who enforces it — the browser or the server?**

**A.** CORS solves the problem of controlling which websites' JavaScript can read responses from your API when the request originates from a DIFFERENT origin than your API. It's enforced ENTIRELY by the BROWSER — the server just sends HEADERS (`Access-Control-Allow-Origin`, etc.) indicating what's permitted, and the browser decides whether to expose the response to the page's JS based on those headers. Non-browser clients (curl, server-to-server calls, mobile apps) are NOT restricted by CORS at all.

**Q2. What triggers a CORS "preflight" OPTIONS request, and what doesn't?**

**A.** A preflight is triggered for "non-simple" requests: any method other than GET/HEAD/POST, a `Content-Type` other than `text/plain`/`multipart/form-data`/`application/x-www-form-urlencoded` (e.g., `application/json` triggers it), or custom headers (like `Authorization`, `X-Custom-Header`). "Simple" requests (basic GET/POST with standard headers) skip the preflight and go straight to the actual request.

**Q3. Why can't you combine `Access-Control-Allow-Origin: *` with credentialed requests?**

**A.** It's a deliberate security restriction in the CORS spec — allowing ANY origin to make authenticated (cookie/credential-bearing) requests would let ANY malicious website perform authenticated actions on behalf of a logged-in user, defeating the purpose of same-origin protections. Browsers enforce this at the spec level: a response with `*` and credentials included is simply rejected by the browser, regardless of server intent.

**Q4. Does setting up CORS correctly protect your API from unauthorized access by non-browser clients?**

**A.** No. CORS is a browser-only mechanism — tools like `curl`, Postman, server-to-server HTTP clients, or a malicious Node.js script calling your API directly completely ignore CORS headers (since there's no browser enforcing them). Real access control requires server-side authentication (API keys, JWT, OAuth) and authorization checks — CORS is purely about controlling which WEB PAGES' JavaScript can access your API, not a general security boundary.

**Q5. What does the `maxAge` option in CORS configuration do, and why would you tune it?**

**A.** `maxAge` tells the BROWSER how long (in seconds) it can CACHE the preflight (`OPTIONS`) response, avoiding repeated preflight round-trips for subsequent requests to the same endpoint with the same method/headers. Setting a longer `maxAge` (e.g., `86400` = 1 day) reduces latency and server load for frequently-called non-simple endpoints, at the cost of the browser potentially using a stale CORS policy if you change your allowed origins before the cache expires.

**Q. Tricky interview question**

```javascript
// Server has NO cors middleware at all.
// A malicious page at evil.com runs:
fetch('https://api.bank.com/transfer', { method: 'POST', credentials: 'include', body: '...' });
// Does the malicious transfer request actually REACH and execute on the bank's server?
```

**A.** YES, the request likely STILL REACHES the server and MAY execute (if the user has a valid session cookie for `bank.com`, which the browser automatically attaches due to `credentials: 'include'`) — CORS does NOT prevent the request from being SENT; it only prevents the malicious page's JavaScript from READING the response. This is exactly why CORS alone is NOT sufficient protection against CSRF (Cross-Site Request Forgery) — a state-changing action can still happen even if the attacker never sees the result. Proper defenses require CSRF tokens, `SameSite` cookie attributes, or requiring custom headers that simple cross-origin requests can't set without triggering a preflight that the server can then reject.

## [106. Helmet.js — Security Headers](../04-express/106-helmet.js-security-headers.md)

**Q1. Is Helmet a firewall or a comprehensive security solution?**

**A.** No — Helmet is simply a convenient bundle of middleware that sets security-related HTTP RESPONSE HEADERS. It helps mitigate specific, well-known browser-side attack vectors (clickjacking, MIME-sniffing, some XSS vectors via CSP) but does NOTHING for server-side vulnerabilities like SQL injection, broken authentication, insecure dependencies, or business logic flaws. It's ONE layer of defense-in-depth, not a complete security solution.

**Q2. What does `X-Content-Type-Options: nosniff` protect against specifically?**

**A.** It prevents browsers from "MIME-sniffing" a response's content type — i.e., GUESSING the actual file type based on content rather than trusting the declared `Content-Type` header. Without this header, an attacker could upload a file DECLARED as an image but containing executable JavaScript; some browsers might "sniff" and execute it as a script if the server's declared type is ambiguous. `nosniff` forces the browser to strictly respect the declared `Content-Type`.

**Q3. What is Content-Security-Policy (CSP) and how does it mitigate XSS?**

**A.** CSP is a header that tells the browser WHICH SOURCES are allowed to load/execute scripts, styles, images, etc. (e.g., `script-src 'self' https://trusted-cdn.com`). Even if an attacker manages to INJECT a malicious `<script>` tag into your page (via an XSS vulnerability), the browser will REFUSE to execute it if its source doesn't match the CSP allowlist — providing a strong secondary defense layer even when input sanitization has a gap.

**Q4. Why might `helmet()` with ALL defaults break a real production app, and how do you debug it?**

**A.** Helmet's default CSP is quite strict (`default-src 'self'`), which can block legitimate third-party resources your app actually needs (CDN scripts, embedded widgets, inline styles from CSS-in-JS libraries, analytics scripts). Symptoms are usually BLANK sections of the UI or browser console errors like "Refused to load the script... because it violates the following Content Security Policy directive." Debug by checking the browser console for CSP violation messages, then EXPLICITLY allowlisting the specific legitimate sources needed in your custom `contentSecurityPolicy` configuration.

**Q5. Should Helmet be registered before or after routes/static middleware, and why?**

**A.** Helmet should be registered FIRST, before `express.static()`, body parsers, and routes — because middleware runs in registration order, and you want security headers applied to EVERY response, including static file responses, error responses, and 404s. Registering it late means earlier-handled requests (e.g., ones served directly by `express.static()` before reaching Helmet) would miss these protective headers entirely.

**Q. Tricky interview question**

```javascript
const helmet = require('helmet');
const app = require('express')();

app.use(helmet());

app.get('/embed-test', (req, res) => res.send('Try to iframe me!'));

// A malicious site adds: <iframe src="http://localhost:3000/embed-test"></iframe>
// Does the page render inside that iframe?
```

**A.** No, it does NOT render. Helmet's default configuration includes `X-Frame-Options: SAMEORIGIN` (and modern versions also set the CSP directive `frame-ancestors 'self'`), which tells the BROWSER to refuse rendering this page inside a `<frame>`/`<iframe>` unless the EMBEDDING page is the SAME origin. Since the malicious site is a different origin, the browser blocks the frame content entirely (showing a blank frame or a browser-specific error), protecting users from "clickjacking" attacks where a hidden iframe tricks users into clicking something they didn't intend to.

## [107. Compression Middleware](../04-express/107-compression-middleware.md)

**Q1. Why does compression() need to be registered early in the middleware stack?**

**A.** Express middleware executes in the order it's registered via `app.use()`/route handlers. `compression()` works by monkey-patching `res.write` and `res.end` to pipe data through a zlib stream before it reaches the socket. If a route handler runs and calls `res.end()` before `compression()` wraps it, the response is already sent uncompressed. So it must be registered before any routes that should be compressed.

**Q2. What's the difference between gzip, deflate, and brotli?**

**A.** All are compression algorithms. **Deflate** is the raw DEFLATE algorithm (older, less used directly). **Gzip** wraps DEFLATE with a header/checksum — most widely supported, good balance of speed/ratio. **Brotli (`br`)** is newer (by Google), achieves 15-25% better compression ratio than gzip for text content but is slower to compress (though faster to decompress) — ideal for static assets that are compressed once and served many times (pre-compress at build time), less ideal for dynamic responses compressed on every request unless using a low quality setting.

**Q3. Should you compress responses on every request, or precompute compressed static assets?**

**A.** For **dynamic API responses** (JSON that changes per-request), compress on-the-fly with middleware — there's no way to precompute. For **static assets** (bundled CSS/JS, images that don't change), precompute `.gz`/`.br` files at build time and serve them directly (e.g., Nginx `gzip_static` or serving `.br` files with correct headers) — this avoids repeated CPU cost of compressing the same file on every request.

**Q4. Does compression help with already-encrypted/binary data like images or videos?**

**A.** No — JPEG, PNG, MP4, and ZIP files are already compressed/entropy-dense; running gzip/brotli on them yields negligible or even negative savings (adds overhead) while wasting CPU. The `compression` middleware's default filter already excludes most binary content-types, but it's good practice to explicitly filter them out.

**Q5. What is the `threshold` option and why does it matter for performance?**

**A.** `threshold` sets a minimum response size (bytes) below which compression is skipped (default 1024 bytes / 1KB). Compressing tiny responses (e.g., `{"ok":true}`) wastes CPU cycles for negligible network savings since the compression overhead (gzip header bytes, CPU time) can exceed the saved bytes. Setting a sensible threshold avoids this inefficiency on high-traffic small-payload endpoints.

**Q. Tricky interview question**

```javascript
const express = require('express');
const compression = require('compression');
const app = express();

app.get('/small', (req, res) => res.json({ ok: true })); // tiny response, no compression middleware yet
app.use(compression({ threshold: 0 }));
app.get('/big', (req, res) => res.json({ data: 'x'.repeat(5000) }));

app.listen(3000);
```
What is the `Content-Encoding` header for `/small` vs `/big`?

**A.** `/small` has **no `Content-Encoding` header** (not `gzip`, plain) because the route is registered BEFORE `app.use(compression())` — Express middleware runs in registration order, so `/small`'s handler executes and sends the response before the compression middleware is even attached to that request's response object. `/big` gets `Content-Encoding: gzip` because it's registered after compression middleware was applied, so the response-wrapping happens first. This demonstrates that middleware order in Express matters — compression (and most middleware) should be registered near the top of the stack, before route handlers.

## [108. Morgan — Request Logger](../04-express/108-morgan-request-logger.md)

**Q1. What's the difference between Morgan's predefined formats 'combined', 'common', 'dev', 'short', and 'tiny'?**

**A.** combined**: Apache-style, most verbose — includes remote address, user-agent, referrer; standard for production logs. **common**: similar to combined but without user-agent/referrer. **dev**: colored, concise, method+url+status+response-time — ideal for local development terminal. **short**: shorter than common, includes response time. **tiny**: minimal — method, url, status, content-length, response-time; lowest overhead.

**Q2. How do you create a custom log format in Morgan?**

**A.** Pass a format string with Morgan's built-in tokens (`:method`, `:url`, `:status`, `:response-time`, `:date[clf]`, etc.) directly as the first argument: `morgan(':method :url :status :response-time ms')`. You can also define custom tokens with `morgan.token(name, callback)` and reference them as `:name` in the format string, letting you log request-specific data like `req.user.id`.

**Q3. How do you log requests to a file instead of the console?**

**A.** Pass a `stream` option as the second argument: `morgan('combined', { stream: fs.createWriteStream('access.log', { flags: 'a' }) })`. The `flags: 'a'` appends rather than overwriting. For production, use a rotating file stream library (`rotating-file-stream`) to avoid one giant unbounded log file and to auto-compress/archive old logs.

**Q4. Can Morgan log only errors (4xx/5xx) and skip successful requests?**

**A.** Yes, using the `skip` option: `morgan('combined', { skip: (req, res) => res.statusCode < 400 })`. This is useful for reducing noise in console output while still capturing all requests in a separate full log file — a common pattern is dual logging: full access log to file, errors-only to console/alerting.

**Q5. Does Morgan impact performance in high-traffic production apps?**

**A.** Morgan itself is lightweight — formatting and writing a log line is fast. The real performance concern is the **output stream**: writing synchronously to a slow destination (e.g., a network-mounted disk, or stdout piped through many layers) can become a bottleneck under very high request rates. Best practice: write to local disk with buffered/async streams, use log rotation, and ship logs asynchronously to aggregators (filebeat, fluentd) rather than making the app itself push logs over network per-request.

**Q. Tricky interview question**

```javascript
const express = require('express');
const morgan = require('morgan');
const app = express();

app.use(morgan('dev'));
app.get('/slow', (req, res) => {
  setTimeout(() => res.json({ done: true }), 2000); // 2 second delay
});
app.listen(3000);
```
When does Morgan's log line for `/slow` actually get printed — when the request arrives, or when the response finishes?

**A.** Morgan logs AFTER the response finishes, not when the request arrives. Morgan hooks into the `res.on('finish', ...)` event internally — it records the start timestamp when the request comes in, but the actual `console.log` line (with method, status, and `:response-time`) is only emitted once `res.end()` is called and the response has fully flushed. For `/slow`, the log line appears ~2000ms after the request arrives, not immediately. This is a common point of confusion for developers who expect synchronous, immediate logging like a simple `console.log` at the top of a route.

## [109. Rate Limiting in Express](../04-express/109-rate-limiting-in-express.md)

**Q1. What's the difference between fixed window and sliding window rate limiting algorithms?**

**A.** Fixed window**: counts requests in discrete time blocks (e.g., 12:00-12:15). Simple but has a burst problem at window boundaries — a client could send `max` requests at 12:14:59 and another `max` at 12:15:01, doubling the effective rate briefly. **Sliding window** (or sliding window log/counter): continuously tracks the rolling time window, smoothing out the boundary burst issue, giving more accurate rate enforcement at the cost of slightly more computation/memory.

**Q2. Why is Redis commonly used as the rate limiter store instead of in-memory?**

**A.** In-memory counters (plain JS objects/Maps) live inside a single Node.js process. If the app runs multiple instances (horizontal scaling, PM2 cluster mode, Kubernetes pods) behind a load balancer, each instance has its OWN counter — a client's requests get distributed across instances, effectively multiplying their real limit by the number of instances. Redis provides a single shared, atomic counter all instances read/write to, enforcing the true global limit.

**Q3. How should you rate-limit a login endpoint differently from a general browsing endpoint?**

**A.** Login/auth endpoints need much stricter limits (e.g., 5 attempts per 10-15 minutes per IP/username) to prevent brute-force password guessing, since each attempt is a security-sensitive action. General browsing/read endpoints can have looser limits (hundreds per 15 min) since the risk is mostly about load, not security exploitation. Use separate `rateLimit()` instances with different `windowMs`/`max` per route group.

**Q4. What HTTP status code and headers should a rate-limited response include?**

**A.** Status `429 Too Many Requests`. Headers should include `Retry-After` (seconds until the client can retry) and ideally `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset` (or legacy `X-RateLimit-*` equivalents) so well-behaved clients can back off intelligently instead of blindly retrying.

**Q5. How would you rate-limit by API key instead of IP address?**

**A.** Use the `keyGenerator` option to extract the API key from the request (e.g., `req.headers['x-api-key']`) instead of defaulting to `req.ip`: `rateLimit({ keyGenerator: (req) => req.headers['x-api-key'] || req.ip })`. This allows different limits per API key/tier (e.g., free tier gets 100 req/day, paid tier gets 10,000 req/day) — often implemented by looking up the key's plan and dynamically setting `max` via a custom middleware wrapping the limiter.

**Q. Tricky interview question**

```javascript
const express = require('express');
const rateLimit = require('express-rate-limit');
const app = express();

const limiter = rateLimit({ windowMs: 60000, max: 2 });
app.use('/api', limiter);

app.get('/api/a', (req, res) => res.send('a'));
app.get('/api/b', (req, res) => res.send('b'));
app.listen(3000);
```
If a client calls `/api/a` twice then `/api/b` once within 60 seconds, what happens on the third call?

**A.** The third call (`/api/b`) gets **429 Too Many Requests**. The rate limiter is mounted on the `/api` path prefix, meaning the counter is shared across ALL routes under `/api`, not per individual route. So calling `/api/a` twice already consumes the full quota of `max: 2` for that client within the window — any subsequent request to any `/api/*` route, including a different endpoint like `/api/b`, is blocked until the window resets. This is a common misunderstanding — rate limits are scoped to where the middleware is mounted, not to each specific route unless separate limiter instances are applied per-route.

## [110. Cookie Parser](../04-express/110-cookie-parser.md)

**Q1. What's the difference between `req.cookies` and `req.signedCookies`?**

**A.** `req.cookies` contains all cookies parsed from the `Cookie` header, including signed ones (but with their signature suffix still attached as a raw string if not using the secret). `req.signedCookies` contains ONLY cookies that were set with `{ signed: true }` and successfully verified against the provided secret — unsigned cookies never appear here. A signed cookie that fails verification shows up as `false` in `req.signedCookies`, and its raw original value does NOT appear in `req.cookies` either (cookie-parser strips it out when a secret is configured).

**Q2. Why use signed cookies instead of just HttpOnly cookies?**

**A.** `httpOnly` only prevents client-side JavaScript from reading/writing the cookie (XSS protection) — but a user could still manually edit cookies via browser dev tools or a proxy tool (Postman, Burp Suite) since the cookie value is still plain text sent by the browser. Signing adds an HMAC signature so the SERVER can detect if the value was tampered with between being set and being sent back, even if the attacker can see/edit the raw cookie text.

**Q3. Why shouldn't you rely on cookie-parser's "signed" cookies as a substitute for JWT-based auth?**

**A.** Signed cookies only guarantee the cookie VALUE wasn't tampered with — they don't carry expiry/claims verification logic like JWT's `exp`, `iat`, `role` claims with structured verification (`jwt.verify`). For complex auth (access/refresh tokens, claims-based authorization), JWT or session-based auth with DB-backed sessions is more appropriate. Signed cookies are great for simple anti-tampering use cases like cart IDs or simple preference flags.

**Q4. How does `res.clearCookie()` actually "delete" a cookie, given HTTP is stateless?**

**A.** There's no real "delete" operation in HTTP — `res.clearCookie(name)` works by sending a `Set-Cookie` header with the same name but an expiry date in the past (and empty value). The browser, upon receiving this, removes the cookie from its store since it's already expired. Critically, the `path`, `domain`, and other options passed to `clearCookie` must match those used when the cookie was originally SET, or the browser treats it as a different cookie and won't clear the intended one.

**Q5. What security attributes should production cookies always set?**

**A.** `httpOnly: true` (blocks JS access, mitigates XSS token theft), `secure: true` (only sent over HTTPS), `sameSite: 'strict'` or `'lax'` (mitigates CSRF by restricting cross-site cookie sending), and a reasonable `maxAge`/`expires` (limits exposure window if stolen). For session/auth cookies specifically, all four should typically be set together in production.

**Q. Tricky interview question**

```javascript
const express = require('express');
const cookieParser = require('cookie-parser');
const app = express();

app.use(cookieParser('secret1'));

app.get('/set', (req, res) => {
  res.cookie('role', 'admin', { signed: true });
  res.send('set');
});

app.listen(3000);
// Later, server restarts with a DIFFERENT secret:
// app.use(cookieParser('secret2'));
```
If a client has the `role` cookie from before the restart, what does `req.signedCookies.role` return after the server restarts with `'secret2'`?

**A.** `false`. The cookie's HMAC signature was computed using `'secret1'`. After restart, `cookieParser('secret2')` tries to verify the signature using a different secret — the recomputed signature won't match the one stored in the cookie, so cookie-parser treats it as tampered and sets `req.signedCookies.role = false` (not `undefined` — `false` specifically signals "a signed cookie was present but failed verification," distinct from `undefined` meaning "no such cookie exists at all"). This highlights why rotating the cookie secret invalidates all previously issued signed cookies — a real operational consideration when changing secrets in production.

## [111. Session Management](../04-express/111-session-management.md)

**Q1. What is the fundamental difference between session-based auth and JWT-based auth?**

**A.** Session-based**: stateful — actual user data is stored server-side (memory/Redis/DB), client holds only a small opaque session ID in a cookie. Revocation is trivial (delete server-side record). Requires a lookup on every request. **JWT-based**: stateless — all claims live in the token itself, client carries the full payload, server verifies cryptographically without a DB lookup (faster, more scalable horizontally) but revocation is hard (needs blacklist/short expiry workarounds).

**Q2. Why is `connect-redis` (or similar) preferred over the default MemoryStore in production?**

**A.** MemoryStore keeps sessions in the Node.js process's RAM. It (a) leaks memory over time (no automatic cleanup in some configurations), (b) is lost entirely on server restart/crash, and (c) is NOT shared across multiple server instances — a user's session on server A would be invisible to server B, breaking load-balanced deployments. Redis provides a fast, shared, persistent (optionally) store solving all three issues.

**Q3. What's the purpose of `resave` and `saveUninitialized` options in express-session?**

**A.** `resave: false` prevents re-saving the session to the store on every request if it wasn't modified, reducing unnecessary store writes (important for performance with slow stores). `saveUninitialized: false` prevents creating/storing a session for requests that never write to `req.session` (e.g., anonymous visitors just browsing) — avoids filling the store with empty sessions for every visitor, saving memory/storage.

**Q4. What is session fixation and how do you prevent it?**

**A.** Session fixation is an attack where an attacker tricks a victim into using a session ID the attacker already knows (e.g., via a crafted link setting a cookie), then waits for the victim to log in, after which the attacker uses the same (now-authenticated) session ID to impersonate them. Prevention: call `req.session.regenerate()` immediately after successful login (and ideally after any privilege change), which issues a brand new session ID, invalidating any pre-set one the attacker might know.

**Q5. Can you scale a session-based auth system horizontally? How?**

**A.** Yes, but it requires either (a) a shared session store like Redis/MongoDB so any server instance can look up any session ID, or (b) "sticky sessions" at the load balancer level, routing a given client's requests always to the same server instance (fragile — that instance going down loses sessions). Shared external store (Redis) is the standard, robust solution — it decouples session data from any single server instance's memory.

**Q. Tricky interview question**

```javascript
const express = require('express');
const session = require('express-session');
const app = express();

app.use(session({ secret: 'x', resave: false, saveUninitialized: false, cookie: { maxAge: 60000 } }));

app.get('/read', (req, res) => {
  res.json({ hits: req.session.hits || 0 }); // only READS, never writes
});

app.listen(3000);
```
If a client calls `/read` 5 times in a row, does a `Set-Cookie` header get sent on each response, and does a session get created in the store?

**A.** No** `Set-Cookie` header is sent, and **no session is created** in the store, because `saveUninitialized: false` is set and the handler never WRITES to `req.session` (it only reads `req.session.hits`, which is `undefined`, defaulting to `0`). `express-session` only creates and persists a session (and sends the cookie) once something is actually assigned to `req.session` (marking it "modified"/initialized). This is an important interview point — many developers wrongly assume accessing `req.session` always creates a session; it only does so when you write to it (or when `saveUninitialized: true` is set, which creates a session on every request regardless of writes — wasteful for anonymous traffic).

## [112. Multer — File Uploads](../04-express/112-multer-file-uploads.md)

**Q1. What's the difference between `multer.diskStorage()` and `multer.memoryStorage()`?**

**A.** `diskStorage` writes uploaded files directly to a configured directory on the server's local filesystem, giving you `req.file.path`. `memoryStorage` keeps the entire file in RAM as a `Buffer`, giving you `req.file.buffer` — no disk I/O. Memory storage is preferred when immediately forwarding to cloud storage (S3) or when running in ephemeral/containerized environments; disk storage is simpler for apps that genuinely need local file persistence, but risks running out of disk space for large/many uploads and doesn't work well with horizontal scaling.

**Q2. What do `.single()`, `.array()`, and `.fields()` do differently in Multer?**

**A.** `.single(fieldname)` expects exactly one file under that field name, available as `req.file` (singular, not an array). `.array(fieldname, maxCount)` expects multiple files under the SAME field name, available as `req.files` (an array). `.fields([{name, maxCount}, ...])` handles multiple DIFFERENT field names each potentially with multiple files, available as `req.files` (an object keyed by field name, each value an array).

**Q3. How do you limit file upload size and reject files exceeding it?**

**A.** Pass `limits: { fileSize: <bytes> }` to `multer()`. If a file exceeds this, Multer throws a `MulterError` with `code === 'LIMIT_FILE_SIZE'`, which must be caught by Express's error-handling middleware (4-argument `(err, req, res, next)`) to return an appropriate `413 Payload Too Large` response instead of crashing or hanging.

**Q4. Why can't `express.json()` or `express.urlencoded()` parse file uploads?**

**A.** Those parsers handle `application/json` and `application/x-www-form-urlencoded` content types respectively — both are text-based encodings for simple key-value data. File uploads use `multipart/form-data`, a different encoding that splits the body into distinct "parts" separated by boundary markers, each part potentially containing binary data with its own headers (Content-Disposition, Content-Type). This requires specialized streaming parsing logic that Multer (built on the `busboy` library) provides.

**Q5. How would you validate that an uploaded "image" file is actually an image and not a renamed malicious file?**

**A.** Checking `file.mimetype` alone isn't fully trustworthy since it's derived from the client-provided `Content-Type` header, which can be spoofed. For stronger validation: (1) check the file's magic bytes/signature (e.g., using a library like `file-type` that inspects the actual binary header rather than trusting the claimed mimetype), (2) re-process the file through an image library (e.g., `sharp`) which would fail/throw on non-image binary data, effectively validating it, and (3) still enforce `fileFilter` + size limits as a first-pass, cheap rejection layer.

**Q. Tricky interview question**

```javascript
const express = require('express');
const multer = require('multer');
const app = express();
const upload = multer({ storage: multer.memoryStorage() });

app.post('/upload', upload.single('file'), (req, res) => {
  console.log(req.body); // what does this print if the client sends a text field 'caption' too?
  res.json({ ok: true });
});
app.listen(3000);
```
If the client sends a multipart form with a file field `file` AND a text field `caption=hello`, but you forgot to call `upload.single('file')` and used plain `express.json()` instead — what would `req.body` and `req.file` be?

**A.** With plain `express.json()` (which only parses `application/json` bodies), a `multipart/form-data` request would result in `req.body` being an **empty object `{}`** and `req.file`/`req.files` being `undefined` entirely — `express.json()` silently ignores content types it doesn't understand rather than throwing an error. This is a classic gotcha: developers see an empty body and assume the client didn't send data, when really the wrong body-parsing middleware was used. With Multer's `upload.single('file')` correctly applied, `req.body.caption` would correctly be `'hello'` (text fields parsed alongside the file) and `req.file` would contain the file's buffer/metadata.

## [113. Serving Static Files](../04-express/113-serving-static-files.md)

**Q1. Does `express.static()` return a 404 directly if a file isn't found?**

**A.** No — if the requested file doesn't exist in the configured directory, `express.static()` simply calls `next()`, passing control to the next middleware or route handler in the chain. It only sends a response (the file) when a match IS found. This is important because it lets you stack static serving with API routes or a custom 404 handler further down the chain.

**Q2. How do you set cache headers differently for different types of static files?**

**A.** Use the `setHeaders` option (a callback receiving `res` and `filePath`) to apply conditional logic, or mount multiple `express.static()` instances at different path prefixes each with their own `maxAge`/`immutable` options — e.g., long cache + immutable for hashed JS/CSS bundles, short/no-cache for `index.html` or frequently-changing assets.

**Q3. What security risk does `express.static()` protect against by default, and how?**

**A.** Directory traversal attacks — a malicious request like `GET /../../../etc/passwd` attempting to escape the configured static root and read arbitrary server files. `express.static()` (via the underlying `send` library) normalizes and validates the resolved path, rejecting any request that would resolve outside the configured root directory, returning a 403/404 instead.

**Q4. What's the difference between serving static files via Express vs. via a CDN/Nginx in production?**

**A.** Express serving static files consumes Node.js process resources (CPU, event loop) for every static request, competing with your actual application logic — fine for small apps/development, but inefficient at scale. In production, it's standard to offload static asset serving to a CDN (CloudFront, Cloudflare) or reverse proxy (Nginx) which is purpose-built for high-throughput static file serving, freeing the Node.js process to focus solely on dynamic API/business logic.

**Q5. How would you implement a Single Page Application (SPA) fallback route alongside `express.static()`?**

**A.** Serve the build output directory with `express.static()` for actual file matches (JS, CSS, images), then add a catch-all route (`app.get('*', ...)` placed AFTER all API routes and static middleware) that always responds with `index.html`. This ensures client-side routes like `/dashboard` or `/profile/123` (which don't correspond to real files) still load the SPA shell, letting the frontend router (React Router, Vue Router) take over and render the correct view.

**Q. Tricky interview question**

```javascript
const express = require('express');
const path = require('path');
const app = express();

app.use(express.static(path.join(__dirname, 'public')));
app.get('/about', (req, res) => res.send('About page from route handler'));

app.listen(3000);
// public/about.html exists on disk!
```
If a client requests `GET /about`, which response do they get — the static `about.html` file or the route handler's "About page from route handler" text?

**A.** It depends on exact matching — `express.static()` looks for a file matching the EXACT path `/about` (not `/about.html` unless `extensions` option is configured to try `.html`). By default, `express.static()` does NOT automatically append `.html` to bare paths (that requires setting `extensions: ['html']` in the static options). So `GET /about` with no extension would NOT match `public/about.html` by default — `express.static()` calls `next()` since no exact file `public/about` exists, and the request falls through to the route handler, returning "About page from route handler". If `extensions: ['html']` were configured, the static middleware (registered first) WOULD match and serve `about.html`, and the route handler would never run (middleware order — static is registered before the route).

## [114. Template Engines (EJS, Pug)](../04-express/114-template-engines-ejs-pug.md)

**Q1. What's the difference between a template engine (EJS/Pug) and a frontend framework (React/Vue)?**

**A.** Template engines render HTML entirely on the SERVER — the browser receives complete, static HTML for that request; any further interaction requires a full page reload or separate client-side JS. Frontend frameworks like React render (and re-render) in the BROWSER using a virtual DOM, enabling rich client-side interactivity (SPA behavior) without full page reloads, typically fetching data via API calls rather than receiving pre-rendered HTML. Template engines suit simpler, content-heavy, SEO-friendly pages; SPA frameworks suit highly interactive apps.

**Q2. Why does EJS have both `<%= %>` and `<%- %>` tags, and when would you use `<%- %>`?**

**A.** `<%= %>` escapes HTML special characters (`<`, `>`, `&`, `"`) in the output — safe default for any dynamic/user-controlled data, preventing XSS. `<%- %>` outputs raw, unescaped HTML — necessary when intentionally injecting trusted HTML content, most commonly for `include()`-ing partial templates (`<%- include('partials/header') %>`) where the "data" is actually pre-rendered trusted HTML from your own template files, not user input.

**Q3. What are "partials" in template engines and why are they useful?**

**A.** Partials are reusable template fragments (e.g., `header.ejs`, `footer.ejs`, `navbar.ejs`) that can be included inside other templates via `include()`. They let you avoid duplicating common markup (navigation, footers, meta tags) across dozens of pages — update the partial once, and every page using it reflects the change, similar to a React component but for server-rendered templates.

**Q4. Can you mix a template-engine-rendered frontend with a JSON REST API in the same Express app?**

**A.** Yes — it's common for the same Express app to serve `res.render()` HTML pages for traditional routes (`/dashboard`, `/profile`) while also exposing `res.json()` API endpoints (`/api/products`) consumed by a mobile app or AJAX calls from the same rendered pages. There's no conflict; `res.render` and `res.json` are just different response-sending methods on the same `res` object.

**Q5. What's a key performance/architecture trade-off of server-side template rendering vs. client-side rendering?**

**A.** Server-side rendering (template engines) does the HTML-generation work on the SERVER for every request — this means server CPU scales with traffic, and the response includes fully-formed content (good for SEO, fast initial paint, works on low-end devices without heavy JS). Client-side rendering (SPA) shifts rendering work to the BROWSER after an initial JS bundle download — server load is lighter (mostly serving JSON via API), but initial load can be slower (JS parse/execute time) and SEO requires extra effort (SSR frameworks like Next.js bridge this gap).

**Q. Tricky interview question**

```javascript
// views/test.ejs: <h1><%= name %></h1>
app.get('/test', (req, res) => {
  res.render('test', { name: '<script>alert("XSS")</script>' });
});
```
What actually gets sent to the browser — does the script execute?

**A.** The script does NOT execute. EJS's `<%= %>` tag automatically HTML-escapes the interpolated value, converting `<script>alert("XSS")</script>` into its escaped entity form: `&lt;script&gt;alert(&quot;XSS&quot;)&lt;/script&gt;`. When the browser renders this, it displays the LITERAL TEXT `<script>alert("XSS")</script>` on the page (visible as text, not executed as a script) rather than executing it. This is EJS's built-in XSS protection via its default escaping output tag. If the developer had instead used `<%- name %>` (the unescaped/raw output tag), the script WOULD execute, since the raw HTML (including the `<script>` tag) would be injected directly into the page — this is exactly why `<%- %>` should only ever be used for trusted, pre-sanitized HTML (like a partial include), never raw user input.

## [115. Express Error Handling — Best Practices](../04-express/115-express-error-handling-best-practices.md)

**Q1. How does Express recognize error-handling middleware differently from regular middleware?**

**A.** By the number of parameters in the middleware function signature — regular middleware/route handlers have `(req, res, next)` (3 params), while error-handling middleware has `(err, req, res, next)` (4 params, error FIRST). Express inspects the function's arity (`fn.length`) to decide whether to treat it as error-handling middleware. It's invoked only when `next(err)` is called somewhere earlier in the chain (passing a truthy first argument), skipping all regular middleware/routes in between and jumping straight to the next error-handling middleware.

**Q2. What's the difference between "operational" and "programmer" errors, and why does the distinction matter?**

**A.** Operational errors** are expected failure conditions that happen during normal operation — invalid user input, a resource not found, a failed payment due to insufficient funds, network timeout to a third-party service. These are "known unknowns" — anticipated, and should be communicated clearly to the client. **Programmer errors** are bugs — a `TypeError` from accessing a property on `undefined`, a typo, a logic error. These are unexpected and indicate the app is in an unknown/unsafe state. The distinction matters because operational errors get clean, specific client messages; programmer errors should be logged for developers and only a generic message shown to clients (to avoid leaking internals and because the exact state/cause is unknown).

**Q3. Why might you want to crash and restart the process after an uncaught exception rather than trying to "recover" and keep running?**

**A.** An uncaught exception means the application is in an UNKNOWN state — some operation failed mid-way, possibly leaving shared state (in-memory caches, open connections, partially-written data) inconsistent. Continuing to serve requests from this corrupted state risks subtle, hard-to-debug cascading failures or data corruption. The safer practice is to log the error, gracefully close existing connections, and exit the process, relying on a process manager (PM2, Kubernetes, systemd) to restart it fresh — restoring to a known-good state.

**Q4. How would you handle validation errors from a library like Joi or express-validator consistently with your custom error classes?**

**A.** Catch the library's validation error (often thrown or returned as a result object) in a middleware step, then wrap it into your own `AppError`/`ValidationError` class with a consistent `statusCode` (typically 400) and a clean, user-facing `message` (possibly aggregating multiple field errors into one response), then pass it to `next(err)` so it flows through the same centralized error-handling pipeline as every other error type — ensuring one consistent error response shape across the whole API regardless of error source.

**Q5. What's the risk of NOT having a catch-all 404 handler before the error-handling middleware?**

**A.** Without an explicit `app.all('*', ...)` or similar catch-all route, requests to undefined routes fall through to Express's default behavior, which sends a generic, unstyled HTML 404 page (or in API contexts, an inconsistent response not matching your JSON error format). Adding an explicit catch-all that calls `next(new NotFoundError(...))` ensures 404s also go through your centralized error handler, returning a consistent JSON shape like every other error in your API.

**Q. Tricky interview question**

```javascript
const express = require('express');
const app = express();

app.get('/crash', (req, res) => {
  setTimeout(() => {
    throw new Error('Thrown inside setTimeout!'); // NOT inside the request-response cycle anymore
  }, 100);
  res.send('Request received');
});

app.use((err, req, res, next) => {
  res.status(500).json({ error: err.message }); // will this ever run for /crash?
});

app.listen(3000);
```
Does the error-handling middleware catch the error thrown inside `setTimeout`?

**A.** No.** Express's error-handling middleware only catches errors that occur synchronously within a route handler, or that are explicitly passed via `next(err)`. An error thrown inside a `setTimeout` callback happens on a LATER tick of the event loop, completely outside of Express's request-handling call stack — by the time the timeout fires, Express has already finished processing and responding to the request ("Request received" was already sent). This throw becomes an **uncaught exception** at the process level, which (without a `process.on('uncaughtException')` handler) crashes the entire Node.js process. This demonstrates why asynchronous code running outside the direct request lifecycle (timers, event emitters, background jobs) needs its own explicit error handling — Express's middleware chain simply cannot catch it.

## [84. What is Express.js](../04-express/84-what-is-express.js.md)

**Q1. What is Express.js and what problem does it solve compared to raw Node.js `http`?**

**A.** Express is a minimal web framework built on Node's `http` module, providing declarative routing (`app.get/post/...`), a middleware pipeline for reusable request processing, and convenient response helpers (`res.json`, `res.send`). It solves the problem of raw `http` requiring manual URL/method matching (if-else chains), manual body parsing, and no structured way to compose reusable request-handling logic across many routes.

**Q2. Is Express a replacement for Node's `http` module?**

**A.** No — Express is built ON TOP of `http`. `app.listen()` internally calls `http.createServer(app).listen()`. The `app` object itself is a function compatible with `http.createServer`'s expected request-listener signature, enriched with routing and middleware dispatch logic.

**Q3. What are the core building blocks of an Express application?**

**A.** (1) **Routing** — `app.get/post/put/delete/patch(path, handler)` to match specific method+path combinations. (2) **Middleware** — `app.use(fn)` for functions that run in the request pipeline, modifying req/res or short-circuiting. (3) **Routers** — `express.Router()` for modular, mountable route groups. (4) **Built-in middleware** — `express.json()`, `express.urlencoded()`, `express.static()`. (5) **Error handling** — 4-parameter middleware for centralized error responses.

**Q4. Why is Express described as "minimal" or "unopinionated"?**

**A.** Unlike frameworks like NestJS (which enforces a specific architecture with decorators, modules, dependency injection), Express doesn't dictate project structure, ORM choice, validation library, or testing approach — it only provides routing and middleware primitives. Developers/teams decide everything else, which offers flexibility but also means more decisions and less built-in structure for large teams (a tradeoff addressed by frameworks built ON TOP of Express, like NestJS's Express adapter).

**Q5. Name 3 commonly used third-party Express middleware packages and what they do.**

**A.** (1) `cors` — handles Cross-Origin Resource Sharing headers/preflight. (2) `helmet` — sets various security-related HTTP headers to protect against common vulnerabilities. (3) `morgan` — HTTP request logging (access logs). Others commonly seen: `multer` (file uploads), `express-rate-limit` (rate limiting), `express-validator` (input validation).

**Q. Tricky interview question**

```javascript
const express = require('express');
const app = express();

app.get('/a', (req, res) => {
  console.log('route /a');
  // forgot to call res.send() or res.json()!
});

app.listen(3000);
// What happens when you hit GET /a?
```

**A.** The request HANGS indefinitely — the client never receives a response, and eventually times out (either client-side timeout or none at all, depending on client config). This is because Express doesn't automatically send ANY response — YOUR handler is responsible for calling `res.send()`, `res.json()`, `res.end()`, or similar. Forgetting to end the response is one of the most common beginner mistakes, and it's exactly analogous to forgetting to call `next()` in middleware — the request-response cycle must be explicitly completed.

## [85. Express vs Fastify vs Koa vs Hapi](../04-express/85-express-vs-fastify-vs-koa-vs-hapi.md)

**Q1. What are the key differentiators between Express, Fastify, Koa, and Hapi?**

**A.** Express — minimal, oldest, huge ecosystem, callback-style `(req, res, next)` middleware, no built-in validation. Fastify — performance-focused, JSON Schema-driven validation AND fast serialization, plugin encapsulation model. Koa — tiny core, async/await-native `(ctx, next)` middleware (no callback soup), routing not built-in. Hapi — configuration-driven routes, built-in Joi validation, auth strategies, and caching, less reliant on third-party middleware.

**Q2. Why is Fastify generally considered faster than Express for raw throughput?**

**A.** Fastify compiles JSON Schema definitions AHEAD OF TIME into highly optimized serialization functions, reducing the CPU cost of converting JS objects to JSON responses — a significant overhead source at high request rates. It also has a leaner internal routing/middleware (hooks) implementation with less per-request overhead than Express's more general-purpose middleware chain design.

**Q3. What problem does Koa's `async (ctx, next)` middleware signature solve compared to Express's `(req, res, next)`?**

**A.** Express's `next()`-based callback style predates widespread async/await adoption, making error handling in async code awkward (you must manually catch and call `next(err)`). Koa's middleware is `async` by design — you simply `await next()` and can use normal `try/catch` for error handling, resulting in cleaner, more linear-looking async code without callback-style control flow.

**Q4. Why might an enterprise team prefer Hapi over Express?**

**A.** Hapi provides built-in, declarative request validation (via Joi), authentication strategies, caching, and route configuration as first-class framework features — reducing the need to pull in and configure many separate third-party packages (each with its own update/security-maintenance burden). This appeals to enterprise teams prioritizing consistency, auditability, and reduced third-party dependency surface area over Express's "assemble it yourself" flexibility.

**Q5. If you were choosing a framework for a brand-new high-throughput public API today, what factors would you weigh beyond raw benchmarks?**

**A.** (1) Team's existing familiarity (migration/learning cost). (2) Ecosystem availability for specific needs (auth, ORMs, observability integrations). (3) Built-in validation/serialization needs (Fastify/Hapi reduce boilerplate here). (4) Actual profiling of where YOUR latency comes from (often DB/network, not framework). (5) Long-term maintenance and community/security-update track record. Raw synthetic benchmark numbers should be one input among several, not the deciding factor alone.

**Q. Tricky interview question**

**Q: A team claims "Fastify is always faster than Express for any API." Is this claim accurate?**

**A.** Not entirely. Fastify is generally faster in RAW ROUTING + SERIALIZATION benchmarks (its JSON Schema compilation for request/response gives real measurable gains, especially for routes that return deeply-structured objects frequently). BUT: (1) if your app's latency is dominated by database queries, external API calls, or heavy business logic, framework overhead is often a tiny fraction of total response time — switching frameworks won't meaningfully help. (2) Express with well-optimized middleware (minimal middleware count, efficient body-parsing limits) can perform very competitively for typical CRUD APIs. (3) Migration cost (rewriting middleware, retraining the team, losing access to Express-specific packages) often outweighs the raw framework-level speed gain unless you're operating at extreme scale where every millisecond of overhead matters (e.g., ultra-high-throughput, low-latency trading/ad-tech systems).

## [86. Creating Express Server](../04-express/86-creating-express-server.md)

**Q1. What does `express()` actually return, and what does it wrap?**

**A.** `express()` returns an `app` function/object (technically a function that can be passed to `http.createServer()`). It wraps Node's core `http` module, adding routing (`app.get/post/put/delete`), a middleware pipeline (`app.use`), and response helper methods (`res.json`, `res.send`, `res.status`). `app.listen()` internally calls `http.createServer(app).listen()`.

**Q2. How is Express different from the raw `http` module?**

**A.** Raw `http` requires manual URL/method parsing (`req.url`, `req.method`), manual body buffering/parsing, and manual header/status-code setting for every response. Express provides declarative routing, automatic body-parsing middleware (`express.json()`), chainable response methods, and a composable middleware system — drastically reducing boilerplate.

**Q3. What's the difference between `app.listen()` and using `http.createServer(app).listen()`?**

**A.** They're functionally equivalent — `app.listen()` is a convenience shortcut that internally creates an `http.Server` with `app` as the request handler and calls `.listen()` on it. You'd use the explicit `http.createServer(app)` form when you need the raw server instance before listening — e.g., to attach a WebSocket server (`socket.io`), set custom timeouts, or support HTTPS (`https.createServer`).

**Q4. Can multiple `app.listen()` calls run on the same port?**

**A.** No — only one process can bind to a given port at a time (unless using `SO_REUSEPORT` via cluster module). Calling `listen()` twice on the same port throws `EADDRINUSE`. In production, you typically run multiple Node processes (via `cluster` or PM2) each listening on the same port with `SO_REUSEPORT`, or run them on different ports behind a load balancer.

**Q5. Why would you create the server with `http.createServer(app)` explicitly instead of `app.listen()`?**

**A.** You need the raw `http.Server` object to: attach `socket.io` (`new Server(httpServer)`), configure `keepAliveTimeout`/`headersTimeout` for production tuning, use HTTPS (`https.createServer(options, app)`), or handle the `'upgrade'` event for WebSockets. `app.listen()` hides the server instance, so anything needing direct server-level config needs the explicit form.

**Q. Tricky interview question**

```javascript
const express = require('express');
const app = express();

app.get('/', (req, res) => res.send('A'));
app.get('/', (req, res) => res.send('B'));

app.listen(3000);
// What does GET / return?
```

**A.** It returns `'A'`. Express matches routes in the order they are registered and invokes the FIRST matching handler. Since the first handler calls `res.send('A')` and doesn't call `next()`, the request-response cycle ends there — the second `app.get('/')` handler never runs. This is a common source of bugs when routes overlap.

## [87. Request + Response Objects](../04-express/87-request-and-response-objects.md)

**Q1. What is the difference between `req.params`, `req.query`, and `req.body`?**

**A.** `req.params` holds named URL segments from the route pattern (e.g., `/users/:id` → `req.params.id`). `req.query` holds the parsed query string (`?page=2&sort=asc` → `{ page: '2', sort: 'asc' }`) — all values are strings. `req.body` holds the parsed request body (JSON/form data), populated only if a body-parsing middleware like `express.json()` ran first; otherwise it's `undefined`.

**Q2. What's the difference between `res.send()`, `res.json()`, and `res.end()`?**

**A.** `res.json(obj)` JSON-stringifies the argument and sets `Content-Type: application/json`. `res.send(data)` is more generic — it auto-detects type (string → `text/html`, object → calls `res.json` internally, Buffer → `application/octet-stream`). `res.end([data])` is the lowest-level, from core Node `http` — it just ends the response with optional raw data, no content-type magic, no object serialization.

**Q3. How do you read a specific request header, and how do you set a response header?**

**A.** Read: `req.get('Header-Name')` or `req.headers['header-name']` (headers are lowercased by Node). Set: `res.set('Header-Name', 'value')` or `res.header(...)` (alias). You can also pass headers as an object: `res.set({ 'X-A': '1', 'X-B': '2' })`.

**Q4. Why does `req.query.page > 1` sometimes behave unexpectedly?**

**A.** `req.query` values are always strings (query strings have no type info). JS coerces `"2" > 1` to `true` via numeric coercion, which works for simple comparisons, but breaks down for things like `"10" > "9"` as strings (`false`, since string comparison is lexicographic) — but `"10" > 9` is numeric coercion (`true`). To avoid confusing bugs, always explicitly `parseInt`/`Number()` query values before comparing.

**Q5. Can you attach custom properties to `req` in middleware, and is that safe?**

**A.** Yes — this is a very common Express pattern (e.g., `req.user = decodedToken`, `req.requestId = uuid()`). It's safe because `req` is a fresh object per request (not shared across requests), so there's no risk of leaking data between different users' requests, unlike module-level global variables. Always ensure the middleware that sets it runs before any handler that reads it.

**Q. Tricky interview question**

```javascript
app.get('/test', (req, res) => {
  res.status(404);
  res.json({ error: 'not found' });
  console.log(res.statusCode);  // what prints?
});
```

**A.** It prints `404`. `res.status(404)` sets `res.statusCode` and returns `res` (for chaining), it does NOT send the response immediately. `res.json()` is the terminal call that actually flushes headers and body to the client. Since `res.status()` already set `statusCode` before `res.json()` ran, `res.statusCode` is `404` by the time we log it — the response is sent with 404 once `res.json()` executes.

## [88. Routes — Complete Guide](../04-express/88-routes-complete-guide.md)

**Q1. In what order does Express match routes when multiple routes could match a request?**

**A.** Express checks routes in the exact order they were registered (top to bottom in the code), not by specificity. The first route whose method AND path pattern match the request wins (unless its handler calls `next()` to continue down the stack). This means route ORDER matters — more specific/literal routes should be registered before dynamic ones (`:param` or wildcards).

**Q2. What's the difference between `app.get('/users/:id', ...)` and `app.all('/users/:id', ...)`?**

**A.** `app.get()` only matches HTTP GET requests to that path. `app.all()` matches EVERY HTTP method (GET, POST, PUT, DELETE, etc.) for that path — commonly used for cross-cutting concerns like logging or auth checks that should apply regardless of the verb used.

**Q3. How do you define multiple HTTP methods for the same path without repeating the path string?**

**A.** Use `app.route(path)` which returns a route object you can chain: `app.route('/products/:id').get(fn1).put(fn2).delete(fn3)`. This avoids repeating `/products/:id` for each method and groups related handlers together.

**Q4. How do optional route parameters work, and give an example?**

**A.** Append `?` after the parameter name: `app.get('/products/:category?', handler)`. This makes `:category` optional — both `/products` and `/products/shoes` match this route. Inside the handler, `req.params.category` will be `undefined` if not provided.

**Q5. How would you capture an arbitrary-depth path segment, like for a file server route?**

**A.** Use a named wildcard parameter (Express 5 syntax): `app.get('/files/*splat', handler)` — `req.params.splat` captures everything after `/files/` as an array of segments (or string depending on version). In Express 4, the equivalent was `app.get('/files/*', handler)` with `req.params[0]` holding the captured segment. This is commonly used for static file serving or catch-all proxy routes.

**Q. Tricky interview question**

```javascript
const express = require('express');
const app = express();

app.get('/users/:id', (req, res) => res.send(`ID route: ${req.params.id}`));
app.get('/users/new', (req, res) => res.send('New user form'));

app.listen(3000);
// GET /users/new → what is sent?
```

**A.** It sends `"ID route: new"`. Even though `/users/new` looks like it should match the more specific second route, Express matches routes in REGISTRATION ORDER, not specificity order. Since `/users/:id` is registered first and `:id` matches any segment (including the literal string "new"), that route wins. The fix is to register `/users/new` BEFORE `/users/:id`.

## [89. Route Parameters + Query Strings](../04-express/89-route-parameters-and-query-strings.md)

**Q1. What's the fundamental difference between route params and query strings, and when do you use each?**

**A.** Route params (`:id`) identify a SPECIFIC resource and are typically REQUIRED for the route to make sense (`/users/:id` without an id doesn't identify any user). Query strings are for OPTIONAL filtering, sorting, pagination — data that modifies HOW you fetch something, not WHAT you're fetching. Rule of thumb: if removing it breaks the concept of the route, it's a param; if it's optional/for filtering, it's a query string.

**Q2. Why are all values in `req.query` and `req.params` strings, even for numeric-looking data?**

**A.** HTTP URLs are plain text — there's no type information in a URL (`?page=2` is literally the three characters `'2'`). Express/Node has no way to know if you meant a number, boolean, or string, so it always gives you strings. You must explicitly convert with `Number()`, `parseInt()`, or `=== 'true'` for booleans.

**Q3. How does Express handle the SAME query key appearing multiple times (e.g., `?tag=a&tag=b`)?**

**A.** Express (via the `qs` library) converts repeated keys into an array automatically: `req.query.tag` becomes `['a', 'b']`. But if the key appears only ONCE, it stays a plain string, not a single-element array. This inconsistency means you should always normalize: `const tags = [].concat(req.query.tag || [])`.

**Q4. Can you add constraints directly in a route pattern, like requiring a param to be numeric?**

**A.** Yes, Express supports inline regex per param: `app.get('/orders/:id(\\d+)', handler)` only matches if `:id` consists purely of digits. This is less common in modern code (validation middleware or libraries like `express-validator`/Zod are preferred for readability and reusable error messages), but it's a quick way to prevent a route from matching invalid formats at the routing layer itself.

**Q5. How would you parse a nested query string like `?price[min]=100&price[max]=500`?**

**A.** Express's default query parser (`qs`) handles this automatically — `req.query.price` becomes `{ min: '100', max: '500' }` without any extra code. This is different from Node's built-in `querystring` module, which does NOT support nested objects — Express uses `qs` specifically because it's more feature-rich (nested objects, arrays, etc.).

**Q. Tricky interview question**

```javascript
// Route: app.get('/search', handler)
// Request: GET /search?tags=node&tags=express&tags=js
app.get('/search', (req, res) => {
  console.log(typeof req.query.tags, req.query.tags);
});
// What prints if the SAME query key appears once vs multiple times?
```

**A.** If `tags` appears once (`?tags=node`), `req.query.tags` is the string `'node'` (`typeof` → `'string'`). If it appears MULTIPLE times (`?tags=node&tags=express&tags=js`), Express's underlying `qs` parser automatically converts it into an ARRAY: `['node', 'express', 'js']` (`typeof` → `'object'`). This inconsistency is a classic gotcha — always normalize with `Array.isArray(req.query.tags) ? req.query.tags : [req.query.tags]` before processing.

## [90. HTTP Methods (GET, POST, PUT, PATCH, DELETE)](../04-express/90-http-methods-get-post-put-patch-delete.md)

**Q1. What does "idempotent" mean in the context of HTTP methods, and which methods are idempotent?**

**A.** An idempotent operation produces the SAME result no matter how many times it's repeated with the same input. GET, PUT, DELETE, HEAD, and OPTIONS are idempotent by specification. POST and PATCH are generally NOT idempotent (POST creates a new resource each time; PATCH *can* be idempotent depending on the operation, e.g., "set field to X" is idempotent, but "increment counter by 1" is not).

**Q2. What's the difference between PUT and PATCH?**

**A.** PUT replaces the ENTIRE resource with the data provided — any field not included is typically removed/reset. PATCH applies a PARTIAL update — only the fields included in the request body change; everything else stays as-is. PUT requires clients to send the complete representation; PATCH lets clients send only what changed.

**Q3. Why is GET considered "safe," and what does that mean practically?**

**A.** "Safe" means the method must NOT change server state — it's purely for retrieval. Practically, this means browsers can prefetch GET requests, crawlers can follow GET links freely, proxies/CDNs can cache GET responses, and retrying a failed GET request is always safe. This is why actions like "delete" or "logout" should NEVER be implemented as GET endpoints (clicking a link or crawler prefetch could trigger them).

**Q4. What status codes are conventionally returned for each method on success?**

**A.** GET → 200 OK. POST → 201 Created (with a `Location` header pointing to the new resource, ideally). PUT → 200 OK (if returning updated resource) or 204 No Content. PATCH → 200 OK or 204 No Content. DELETE → 204 No Content (most common, since there's nothing to return) or 200 if returning a confirmation body.

**Q5. How do idempotency keys solve the duplicate-POST problem in payment systems?**

**A.** The client generates a unique key (e.g., UUID) per logical operation and sends it in a header like `Idempotency-Key`. The server stores the key along with the result of the FIRST successful request. If the same key arrives again (due to retry after timeout/network failure), the server returns the CACHED result instead of re-executing the operation — preventing duplicate charges/orders even though the underlying method (POST) is not idempotent by default.

**Q. Tricky interview question**

```javascript
// Client makes this request TWICE due to network retry:
// POST /api/orders  Body: { item: 'Pizza', qty: 2 }

// What's different about calling this endpoint twice vs calling
// DELETE /api/orders/5 twice?
```

**A.** `POST` is NOT idempotent — calling it twice (e.g., due to a network timeout causing a client retry) creates TWO separate orders, which is a real bug source in e-commerce (duplicate orders/charges). `DELETE /api/orders/5` IS idempotent — calling it twice results in the same end state (order 5 is gone either way); the second call might return 404 or still 204, but no additional side effect occurs. This is exactly why payment/order creation APIs use **idempotency keys** (a client-generated unique ID sent in a header) — the server checks if it already processed that key and returns the cached result instead of creating a duplicate.

## [91. Middleware in Express.js](../04-express/91-middleware.md)

**Q1. What is middleware in Express.js and what can it do?**

**A.** Middleware is a function with `(req, res, next)` signature that runs in the request-response cycle. It can: (1) Execute any code, (2) Modify `req` and `res` objects (add `req.user`, set headers), (3) End the request-response cycle (send a response), (4) Call `next()` to pass control to the next middleware. If `next()` is not called and no response is sent, the request hangs. Common uses: authentication, logging, body parsing, rate limiting, CORS, error handling.

**Q2. What is the difference between `app.use()` and `app.get()`?**

**A.** `app.use(path, fn)` — matches ALL HTTP methods (GET, POST, PUT, DELETE, etc.) and path prefix matching (e.g., `/api` matches `/api/users`, `/api/orders`). If no path given, matches all routes. Used for middleware (auth, logging, etc.). `app.get(path, fn)` — matches only GET requests with exact path matching. Used for defining specific routes. Key difference: `app.use('/api', fn)` runs for `GET /api/users`; `app.get('/api', fn)` does NOT run for `GET /api/users` (exact match only).

**Q3. What is the order of middleware execution in Express?**

**A.** Middleware runs in the ORDER it's registered with `app.use()`. First-registered = first-executed. This matters: (1) `express.json()` must be before any route that needs `req.body`, (2) `cors()` + `helmet()` should be first for security, (3) Error handler middleware MUST be last (must have 4 params), (4) Logging middleware early so it logs all requests including those that fail auth. Wrong order = subtle bugs (undefined req.body, CORS errors, etc.).

**Q4. How do you create a custom authentication middleware?**

**A.** Extract token from `Authorization: Bearer <token>` header, verify with `jwt.verify(token, secret)`. If valid: attach decoded user to `req.user = decoded`, call `next()`. If invalid/missing: send `res.status(401).json({ error: '...' })` WITHOUT calling `next()`. Then add to protected routes: `app.get('/protected', authenticate, handler)` or protect all routes in a router with `router.use(authenticate)`. Never call both `next()` and `res.json()` — one or the other.

**Q5. What is the error handling middleware signature and why does it need 4 params?**

**A.** Error handling middleware: `(err, req, res, next)` — exactly 4 parameters. The first param `err` is the Error object passed from `next(err)` or thrown in async code (with express-async-errors). Express specifically checks for 4-param functions to identify error handlers. With only 3 params, Express treats it as regular middleware and skips it when errors occur. Must be registered LAST (`app.use` after all routes). For async errors: use `try/catch` + `next(err)`, or `express-async-errors` package which auto-wraps async route handlers.

**Q. Tricky interview question**

**Q: What happens if you call `next()` AND `res.json()` in a middleware?**

```javascript
app.use((req, res, next) => {
  next();               // pass to next middleware
  res.json({ ok: true }); // also send response
});
```

**A.** This causes "Cannot set headers after they are sent to the client" error — because if the next middleware also sends a response, you'd be trying to send two responses. Node.js throws this error. The fix: always `return next()` or `return res.json()`, never both. Pattern: `if (error) return res.status(400).json({...}); next();`

## [92. Middleware Chain](../04-express/92-middleware-chain.md)

**Q1. What determines when a middleware chain stops executing?**

**A.** The chain stops when: (1) a middleware sends a terminal response (`res.send/json/end/redirect`) without calling `next()`, or (2) no further matching layers exist in the stack, falling through to Express's default 404 handler. Calling `next()` continues the chain; calling `next(err)` skips to the nearest error-handling middleware instead of the next regular one.

**Q2. What happens if a middleware neither calls `next()` nor sends a response?**

**A.** The request hangs indefinitely — the client's connection stays open until it times out. This is one of the most common Express bugs for beginners. Every middleware MUST either call `next()` or terminate the response.

**Q3. How does `next(err)` differ from just calling `next()`?**

**A.** `next()` with no argument moves to the next REGULAR middleware/route in the stack. `next(err)` (passing any truthy value, conventionally an Error) tells Express to SKIP all remaining regular middleware/routes and jump directly to the nearest error-handling middleware (the one with 4 parameters: `(err, req, res, next)`).

**Q4. Why do async middleware functions need explicit try/catch + next(err), unlike sync ones?**

**A.** Express's error handling was designed before `async/await` existed — it only catches SYNCHRONOUS throws automatically within a middleware function. If an `async` function throws (i.e., its returned Promise rejects), Express has no built-in mechanism to catch that rejection, so the error is silently swallowed and the request hangs. You must manually catch and call `next(err)`, or use a wrapper utility/package like `express-async-errors` that patches this behavior.

**Q5. Can the SAME middleware function run multiple times for one request?**

**A.** Yes, if it's registered in multiple places in the stack that both match the request (e.g., once globally via `app.use(logger)` and once again inside `router.use(logger)` for a sub-router that's also hit). Each registration is a separate "layer" Express checks independently — it doesn't deduplicate functions, so re-registering the same function runs it again.

**Q. Tricky interview question**

```javascript
app.use((req, res, next) => {
  console.log('A');
  next();
  console.log('B');   // what happens with this line?
});

app.get('/', (req, res) => {
  console.log('C');
  res.send('done');
});
```

**A.** Output is `A`, `C`, `B` — in that order. Calling `next()` does NOT return control back synchronously after the rest of the chain finishes; it SYNCHRONOUSLY invokes the next middleware immediately (like a direct function call), and only after that entire call stack unwinds does execution resume after the `next()` line. So `next()` runs the whole rest of the chain (which logs `C`) BEFORE returning to log `B`. This confuses developers who expect `next()` to behave like an async "continue" — it's actually a synchronous function call under the hood (unless wrapped in something async).

## [93. Built-in Middleware](../04-express/93-built-in-middleware.md)

**Q1. What is the difference between `express.json()` and `express.urlencoded()`?**

**A.** `express.json()` parses request bodies with `Content-Type: application/json` (used by modern REST APIs / fetch / axios). `express.urlencoded()` parses `Content-Type: application/x-www-form-urlencoded` bodies (traditional HTML `<form>` submissions). Both populate `req.body`, but they handle different content types and will simply skip parsing (leaving `req.body` as `{}` or undefined) if the `Content-Type` header doesn't match what they expect.

**Q2. What does the `extended` option in `express.urlencoded({ extended: true })` control?**

**A.** It controls which library parses the URL-encoded data. `extended: false` uses Node's built-in `querystring` library (simple key-value pairs only, no nested objects/arrays). `extended: true` uses the `qs` library, which supports rich nested objects and arrays in form data (e.g., `user[name]=Rahul&user[age]=25` becomes `{ user: { name: 'Rahul', age: '25' } }`).

**Q3. How does `express.static()` decide whether to serve a file or call `next()`?**

**A.** It checks if the requested URL path corresponds to an actual file inside the configured root directory. If the file EXISTS, it streams it as the response (setting appropriate headers like `Content-Type`, `ETag`, `Last-Modified`) and the chain ends there. If the file does NOT exist, it calls `next()`, allowing subsequent middleware/routes to handle the request (so it can safely coexist with API routes without causing 404s for non-static paths).

**Q4. Why would you use `express.raw()` instead of `express.json()` for webhook endpoints?**

**A.** Many webhook providers (Razorpay, Stripe, GitHub) sign the payload with an HMAC signature computed over the EXACT raw bytes of the request body. If Express parses the body into a JS object first (losing exact formatting/whitespace) and you then re-stringify it to verify the signature, the signature check will likely fail due to formatting differences. `express.raw()` preserves the body as an untouched `Buffer`, letting you verify the signature against the exact bytes received before parsing it into JSON yourself.

**Q5. Can you have multiple `express.static()` calls with different roots? How does Express resolve conflicts?**

**A.** Yes — you can register multiple `express.static()` middleware, each pointing to a different directory (e.g., one for `public/`, one for `uploads/`). Express checks them in REGISTRATION ORDER; the first one that finds a matching file serves it. If none match, the request falls through to subsequent middleware/routes. This is useful for layering a "theme" directory over a "default assets" directory, for example.

**Q. Tricky interview question**

```javascript
const express = require('express');
const app = express();
app.use(express.static('public'));  // public/data.json exists on disk

app.get('/data.json', (req, res) => {
  res.json({ fromRoute: true });
});

app.listen(3000);
// GET /data.json → does it return the file or the route's JSON?
```

**A.** It returns the STATIC FILE from `public/data.json`, NOT the route handler's response. This is because `express.static()` is registered FIRST in the middleware chain — if it finds a matching file, it serves it directly and ENDS the request-response cycle (it never calls `next()` in that case). The `app.get('/data.json', ...)` route registered afterward never even gets a chance to run. Reordering so the route is registered BEFORE `express.static()` would make the route win instead.

## [94. Third-party Middleware](../04-express/94-third-party-middleware.md)

**Q1. How do third-party middleware packages integrate with Express without any special API?**

**A.** They follow the exact same `(req, res, next)` function signature that Express expects for any middleware. Most packages export a FACTORY function that takes configuration options and RETURNS the actual middleware function (e.g., `cors(options)` returns `(req, res, next) => {...}`). Once returned, you register it with `app.use()` exactly like custom middleware — Express has no idea whether a function came from your code or an npm package.

**Q2. What does `helmet()` actually do, and why is it important?**

**A.** `helmet()` sets around 15 HTTP response headers that mitigate common web vulnerabilities: `X-Content-Type-Options: nosniff` (prevents MIME sniffing attacks), `X-Frame-Options: DENY` (prevents clickjacking via iframes), `Strict-Transport-Security` (forces HTTPS), `Content-Security-Policy` (restricts script/resource sources), and more. It's a single line that applies security best practices that would otherwise require deep security knowledge to configure manually.

**Q3. Why can't you use `cors({ origin: '*', credentials: true })` together?**

**A.** The CORS specification explicitly disallows the wildcard origin (`*`) when credentials (cookies, HTTP auth) are involved, as a security measure — allowing any origin to send authenticated requests would be a major CSRF/security risk. Browsers will reject such a response even if the server sends it. You must specify an explicit origin or a dynamic origin-checking function when `credentials: true`.

**Q4. What's the difference between `morgan('dev')` and `morgan('combined')`?**

**A.** `'dev'` format is concise and colorized, meant for LOCAL DEVELOPMENT (e.g., `GET /users 200 12.3 ms - 340`). `'combined'` format is the Apache-style standard log format used widely in PRODUCTION (includes remote IP, user-agent, referrer, timestamp) — suitable for log aggregation tools and compliance/audit requirements.

**Q5. How would you apply rate limiting differently to different route groups?**

**A.** Create multiple `rateLimit()` instances with different configs and apply them to different path prefixes: `app.use('/api', generalLimiter)` for a loose global limit, and `app.use('/api/auth/login', strictLoginLimiter)` for a much tighter limit on sensitive endpoints (e.g., 10 attempts per 15 min) to prevent brute-force attacks, while general API browsing has a higher ceiling (e.g., 1000 requests per 15 min).

**Q. Tricky interview question**

```javascript
const express = require('express');
const compression = require('compression');
const app = express();

app.use(compression());
app.use(express.static('public'));   // public/large-image.jpg (already compressed JPEG)

app.listen(3000);
// Does compression() actually shrink the image file response?
```

**A.** No, not meaningfully. `compression()` applies gzip/deflate, which works great on TEXT-based content (HTML, CSS, JS, JSON) because repetitive text compresses well. But JPEG/PNG images are ALREADY compressed binary formats — running gzip on them typically yields negligible or even negative savings (output can be slightly LARGER due to gzip overhead), while wasting CPU cycles trying to compress incompressible data. Production setups often exclude already-compressed file types (images, videos, zip files) from the compression middleware's scope using the `filter` option.

## [95. Custom Middleware](../04-express/95-custom-middleware.md)

**Q1. What's the "factory middleware" pattern, and why is it useful?**

**A.** It's a function that takes CONFIGURATION arguments and RETURNS the actual `(req, res, next)` middleware function, using a closure to remember the config. Example: `requireRole('admin')` returns a middleware tailored to check for the 'admin' role specifically. This lets you write ONE reusable middleware implementation and parameterize it per-route instead of duplicating near-identical logic.

**Q2. How do you share data computed in one custom middleware with a LATER middleware or route handler?**

**A.** Attach it as a property on the `req` object (e.g., `req.tenant = {...}`, `req.user = {...}`). Since `req` is passed by reference through the entire chain for that SINGLE request, any middleware/handler later in the chain can read those properties. This is the standard Express pattern for passing computed context downstream.

**Q3. What's the risk of placing an expensive custom middleware (e.g., a DB call) with `app.use()` globally?**

**A.** It runs on EVERY request to the server, even for routes that don't need that data — wasting DB connections/CPU and adding latency to unrelated endpoints (like health checks or static assets). Best practice: scope expensive middleware to only the specific routes/routers that actually need it, using `router.use()` on a sub-router or passing it directly as a route-specific middleware argument.

**Q4. Can custom middleware be async? What do you need to be careful about?**

**A.** Yes, middleware functions can be `async` — Express just calls them, it doesn't care about the return value, only whether `next()` was called. The catch: if an async middleware throws (its promise rejects) without being wrapped in try/catch, Express does NOT automatically catch it — the request will hang. You must wrap the logic in try/catch and call `next(err)` on failure, or use a helper wrapper utility.

**Q5. How would you write custom middleware that only applies to a SUBSET of routes without repeating it in every `app.get()` call?**

**A.** Use `app.use(path, middleware)` to scope it by a path PREFIX (e.g., `app.use('/api/admin', requireAdmin)` applies to all routes under `/api/admin/*`), or mount it on a dedicated `express.Router()` instance via `router.use(middleware)` and only use that router for the relevant feature's routes. Both avoid repeating the middleware reference on every individual route definition.

**Q. Tricky interview question**

```javascript
const makeCounter = () => {
  let count = 0;
  return (req, res, next) => {
    count++;
    req.requestNumber = count;
    next();
  };
};

const app = require('express')();
app.use(makeCounter());   // called ONCE here

app.get('/', (req, res) => res.json({ n: req.requestNumber }));
app.listen(3000);
// If you call GET / three times, what sequence of n values do you get?
```

**A.** `1`, `2`, `3` — the counter correctly increments across requests. This works because `makeCounter()` is called ONCE at startup, creating ONE closure over `count`. The returned middleware function is registered once, but Express invokes that SAME function instance for every incoming request — so `count` persists in memory between requests (it's a classic JS closure, shared across calls). This is different from creating a NEW middleware instance per request (which would reset `count` to 0 every time) — a subtle but important distinction interviewers like to probe.

## [96. Error Handling Middleware](../04-express/96-error-handling-middleware.md)

**Q1. How does Express distinguish error-handling middleware from regular middleware?**

**A.** By counting the function's declared parameters — Express checks `fn.length`. A function with exactly 4 parameters `(err, req, res, next)` is treated as an error handler; one with 2-3 parameters `(req, res, next)` is treated as regular middleware. This is a plain JavaScript function-arity check, not a special flag or decorator.

**Q2. Does Express automatically catch errors thrown inside `async` route handlers?**

**A.** No. Express's built-in automatic error catching only works for SYNCHRONOUS throws inside regular (non-async) middleware/route handlers. For `async` functions, a thrown error becomes a REJECTED PROMISE, which Express (as of v4) does not automatically inspect. You must explicitly catch it (try/catch + `next(err)`) or use a wrapper utility (`asyncHandler`) or the `express-async-errors` package which monkey-patches Express to handle this automatically.

**Q3. Where must error-handling middleware be registered relative to routes, and why?**

**A.** It must be registered AFTER all routes and regular middleware, because Express walks its middleware stack top-to-bottom. If the error handler were registered FIRST, no subsequent route's errors would ever reach it (since Express is already past that point in the stack when the error occurs later). It should typically be the LAST `app.use()` call in your file/app setup.

**Q4. How do you differentiate "operational" errors (expected, like bad input) from "programming" errors (bugs) in your error handler?**

**A.** Common pattern: create a custom `AppError` class that extends `Error` and sets a flag like `this.isOperational = true`. In the central error-handling middleware, check `if (err.isOperational)` — if true, it's safe to expose `err.message` to the client with the appropriate status code. If false (meaning it's an unexpected bug, e.g., a `TypeError` from a coding mistake), log the full error internally (for debugging) but return a GENERIC message to the client to avoid leaking implementation details or stack traces.

**Q5. Can you have multiple error-handling middleware functions, and what's a practical use case?**

**A.** Yes. Each error-handling middleware can call `next(err)` to forward the error to the NEXT error-handling middleware in the stack, similar to how regular middleware chains. A practical use: one early error handler logs the error to an external service (Sentry/Datadog) and calls `next(err)`; a later one is purely responsible for shaping the JSON response sent to the client. This separates "observability" concerns from "response formatting" concerns.

**Q. Tricky interview question**

```javascript
app.use((err, req, res, next) => {
  console.log('Handler 1');
  next(err);   // passes the error FORWARD
});

app.use((err, req, res, next) => {
  console.log('Handler 2');
  res.status(500).json({ error: err.message });
});

// Request causes an error — what logs, and why have TWO error handlers?
```

**A.** Both `Handler 1` and `Handler 2` log, in that order. Express supports CHAINING multiple error-handling middleware — calling `next(err)` from WITHIN an error handler passes the error to the NEXT error-handling middleware in the stack (not back to regular middleware). This pattern is used to separate concerns: e.g., Handler 1 could be dedicated to LOGGING the error (to Sentry/Datadog) and then forwarding it, while Handler 2 is dedicated to FORMATTING the client-facing response. This keeps logging and response-formatting logic decoupled.

## [97. express.json() + express.urlencoded()](../04-express/97-express.json-and-express.urlencoded.md)

**Q1. Do `express.json()` and `express.urlencoded()` require a separate `body-parser` package?**

**A.** No, not since Express 4.16 (released 2017) — this functionality was merged directly into Express core. The standalone `body-parser` npm package still exists and both internally use the same underlying parsing logic, but you don't need to `npm install body-parser` separately anymore; `express.json()` and `express.urlencoded()` are available directly on the `express` object.

**Q2. What happens if the `Content-Type` header doesn't match what the middleware expects?**

**A.** The middleware simply SKIPS parsing and calls `next()` without populating `req.body` (it stays as `{}` by default, Express's initial value). It does NOT throw an error for a mismatched Content-Type — this is intentional, since multiple body-parsing middleware can coexist, each only acting on its specific content type, letting requests "fall through" to the right one.

**Q3. What's the difference between `extended: true` and `extended: false` in `express.urlencoded()`?**

**A.** `extended: false` uses Node's built-in `querystring` module — it can ONLY parse simple flat key-value pairs (no nested objects or arrays). `extended: true` uses the `qs` library, which supports RICH data structures: nested objects (`user[name]=X`) and arrays (`tags[]=a&tags[]=b`). Modern apps almost always use `extended: true` for flexibility, though it's slightly slower for very simple payloads.

**Q4. What happens when a client sends malformed JSON with `express.json()` active?**

**A.** `express.json()` internally calls `JSON.parse()` on the buffered body. If that throws a `SyntaxError`, the middleware catches it and calls `next(err)` with an error object that has `err.type === 'entity.parse.failed'` and `err.status === 400`. Your centralized error-handling middleware should check for this to return a clean "Invalid JSON" response instead of a generic 500.

**Q5. How would you set a different body-size limit for one specific route versus the global default?**

**A.** Call `express.json({ limit: '...' })` again directly as a route-specific middleware argument: `app.post('/bulk-upload', express.json({ limit: '10mb' }), handler)`. The route-specific instance OVERRIDES the global one for THAT route only (both run, but the more specific one re-parses with its own limit — actually, since the global one already parsed the body if its limit wasn't exceeded, best practice is to NOT apply the global json() to that route's path, or raise the global limit deliberately and rely on route-specific validation elsewhere).

**Q. Tricky interview question**

```javascript
const express = require('express');
const app = express();
app.use(express.json());

app.post('/data', (req, res) => {
  res.json({ body: req.body });
});

app.listen(3000);
// Client sends POST /data with NO Content-Type header and raw JSON text in the body.
// What does req.body contain?
```

**A.** `req.body` will be `{}` (empty object), NOT the parsed JSON. `express.json()` ONLY parses the body if the `Content-Type` header matches `application/json` (its default `type` option). Without that header (or with a mismatched one, like the default `text/plain` many HTTP clients send), `express.json()` skips parsing entirely and calls `next()` without touching `req.body`, leaving it as the default empty object Express initializes. This is a very common gotcha when testing APIs with tools that don't set headers correctly, or when a client forgets to set `Content-Type: application/json` explicitly.

## [98. express.static()](../04-express/98-express.static.md)

**Q1. What happens when `express.static()` can't find a matching file for the request path?**

**A.** It calls `next()`, passing control to the next middleware/route in the chain — it does NOT immediately send a 404. This design allows `express.static()` to safely coexist with API routes: if a URL doesn't correspond to a static file, the request simply continues down the chain to be handled by your actual routes (or eventually your fallback 404 handler).

**Q2. How do `ETag` and `Last-Modified` headers enable efficient caching with `express.static()`?**

**A.** On first request, the server sends `ETag` (a hash/fingerprint of file content) and `Last-Modified` (file's modification timestamp) headers along with the file. On SUBSEQUENT requests, the browser sends `If-None-Match` (with the cached ETag) or `If-Modified-Since` headers. If the file hasn't changed, the server responds `304 Not Modified` with NO body — the browser uses its cached copy, saving bandwidth and server processing.

**Q3. How do you mount static files under a URL prefix different from the actual folder name?**

**A.** Pass a path as the first argument to `app.use()`: `app.use('/assets', express.static('public'))`. Now files in the `public/` folder are accessible under `/assets/...` in the URL (e.g., `public/logo.png` → `GET /assets/logo.png`), decoupling the URL structure from your actual disk layout.

**Q4. What's a security risk of calling `express.static()` with too broad a root directory, and how do you avoid it?**

**A.** If you point it at your project root (`.`) instead of a dedicated public folder, you risk exposing sensitive files like `.env` (secrets), `package.json`, server source code, or `node_modules` to anyone who guesses the URL. Always use a DEDICATED directory (e.g., `public/`) that contains ONLY files meant for public access, and never put secrets or source code inside it.

**Q5. Can `express.static()` handle range requests, and why does that matter?**

**A.** Yes — it supports the `Range` HTTP header, which lets clients request PARTIAL content (e.g., bytes 1000-2000 of a video file). This is essential for video/audio streaming and allows browsers to seek within a media file without downloading the entire thing first, and supports resumable downloads if a connection drops midway.

**Q. Tricky interview question**

```javascript
const express = require('express');
const app = express();

app.use(express.static('public'));   // public/report.pdf exists

app.get('/report.pdf', (req, res) => {
  res.json({ message: 'This is the API route, not the file!' });
});

app.listen(3000);
// GET /report.pdf → file or JSON response?
```

**A.** The FILE (`public/report.pdf`) is served, NOT the JSON response. Because `express.static()` is registered BEFORE the `/report.pdf` route, and it finds a matching file on disk, it immediately serves that file and ends the response — it never calls `next()` in that case, so the later route handler never executes. To make the API route win instead, you'd need to register `app.get('/report.pdf', ...)` BEFORE `app.use(express.static('public'))`.

## [99. Router — Express Router](../04-express/99-router-express-router.md)

**Q1. What is `express.Router()` and how does it relate to the main `app` object?**

**A.** `express.Router()` creates an independent, mountable instance that behaves like a mini Express app — it supports `.get()`, `.post()`, `.use()`, and its own middleware stack. It does NOT have `.listen()` since it's not meant to run standalone; it must be "mounted" onto a real app (or another router) via `app.use(path, router)`. This enables modular route organization.

**Q2. What is `req.baseUrl` and how does it relate to a mounted router?**

**A.** `req.baseUrl` is the path prefix at which the current router (or app) was mounted. If you do `app.use('/api/users', router)` and a request comes to `/api/users/5`, then inside the router, `req.baseUrl` is `'/api/users'` and `req.path` is `'/5'` (relative to the mount point), while `req.originalUrl` remains the FULL original path `/api/users/5`.

**Q3. What does `{ mergeParams: true }` do when creating a nested router?**

**A.** By default, a nested/child router does NOT have access to route parameters defined in its PARENT router's mount path. `mergeParams: true` makes the child router inherit `req.params` from the parent, enabling patterns like `/users/:userId/orders` where the orders router needs `:userId` from the users router that mounted it.

**Q4. Can you mount the same router instance at multiple paths?**

**A.** Yes — a router is just an object; you can call `app.use(path1, router)` and `app.use(path2, router)` with the SAME router reference. It will respond identically under both mount points (relative paths inside it stay the same), though `req.baseUrl`/`req.originalUrl` will differ based on which mount point was actually hit.

**Q5. How does router-level middleware (`router.use()`) differ in scope from app-level middleware (`app.use()`)?**

**A.** `router.use()` middleware only runs for requests that are routed to THAT specific router (i.e., ones matching its mount path AND its own internal routes). `app.use()` at the top-level app runs for all requests reaching the main app, regardless of which router eventually handles them (if it's registered before the router mount). This lets you apply middleware (like auth) scoped to only a specific feature's routes without affecting the rest of the app.

**Q. Tricky interview question**

```javascript
const express = require('express');
const app = express();

const router = express.Router();
router.get('/profile', (req, res) => res.send('Profile'));

app.use('/api/users', router);
app.use('/api/admin', router);   // SAME router mounted TWICE at different paths!

app.listen(3000);
// What happens on GET /api/users/profile AND GET /api/admin/profile?
```

**A.** Both requests succeed and return `"Profile"`. A single router instance can be mounted at MULTIPLE different paths in the main app — Express doesn't restrict a router to one mount point. Inside the router, `req.path` would show `/profile` either way (relative to its mount point), but the FULL original URL (`req.originalUrl` or `req.baseUrl`) would differ (`/api/users/profile` vs `/api/admin/profile`). This is a lesser-known but valid pattern — e.g., mounting an "admin" router both under `/api/admin` and under a legacy `/internal` path during a migration.
