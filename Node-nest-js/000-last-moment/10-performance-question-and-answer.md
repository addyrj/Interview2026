# Performance Q&A

## Important scenario Q&A

**Q. Heap usage grows steadily between deploys. How do you isolate retained objects?**

**A.** Compare heap snapshots under repeated operations and examine retaining paths. Close leaked timers, listeners or caches, then repeat the same workload.

## [216. Node.js Performance Issues](../10-performance/216-nodejs-performance-issues.md)

**Q1. What are the 5 most common categories of Node.js performance problems?**

**A.** (1) Event loop blocking (sync/CPU-heavy code in request handlers), (2) memory leaks (growing RAM, eventual OOM crash), (3) inefficient database access (N+1 queries, missing indexes, no connection pooling), (4) too many small I/O operations instead of batching/caching, (5) not utilizing multiple CPU cores (single process on a multi-core machine).

**Q2. How do you measure event loop lag in production?**

**A.** Use `perf_hooks.monitorEventLoopDelay()` (built into Node) to get a histogram of actual vs expected event loop delay, or third-party APM tools (New Relic, Datadog, Clinic.js `clinic doctor`) that visualize event loop lag over time alongside CPU/memory metrics.

**Q3. Why doesn't adding more CPU cores automatically make a single Node process faster?**

**A.** A single Node.js process is single-threaded for JS execution (regardless of how many CPU cores the machine has) — Node uses one core for your JS code by default (libuv's thread pool handles some async I/O separately, but your JS logic itself runs on one thread). To use multiple cores, you must explicitly fork multiple processes (via `cluster` module or PM2 `-i max`) or offload CPU work to `worker_threads`.

**Q4. What's the difference between a CPU-bound and I/O-bound performance problem, and why does the fix differ?**

**A.** I/O-bound (DB queries, network calls, file reads) means the thread is WAITING, not computing — Node handles this efficiently via its non-blocking async I/O model; fixes focus on reducing round-trips, adding caching, batching queries. CPU-bound (heavy computation, large JSON parsing, image processing, crypto) means the thread is ACTIVELY BUSY computing and blocks everything else; fixes focus on offloading to worker threads, horizontal scaling (clustering), or algorithmic optimization.

**Q5. What profiling tools would you use to diagnose a production Node.js performance issue?**

**A.** `node --prof` + `--prof-process` for a CPU profile, Chrome DevTools' `--inspect` flag for live CPU/memory profiling, `clinic.js` (`clinic doctor`, `clinic flame`) for visual flame graphs identifying hot functions, `0x` for flame graphs, and APM tools (New Relic, Datadog, AppDynamics) for continuous production monitoring with alerting on latency/memory trends.

**Q. Tricky interview question**

```javascript
app.get('/slow', (req, res) => {
  const data = JSON.parse(fs.readFileSync('./huge-50mb-file.json')); // sync read + parse
  res.json({ count: data.length });
});
// ❓ Why does THIS single endpoint slow down ALL other unrelated endpoints
// on the same server, even ones with zero shared code?
```

**A.** Because Node.js runs JavaScript on a **single thread** sharing one event loop across the ENTIRE process. `fs.readFileSync()` (synchronous file read) and `JSON.parse()` on a 50MB file are both **blocking, CPU/IO-bound synchronous operations** that occupy the one JS thread completely. While this code runs, the event loop cannot process ANY other callback — not other requests, not timers, not other routes — regardless of whether they share code. The fix: use `fs.promises.readFile()` (non-blocking I/O) and, if `JSON.parse()` itself is the bottleneck on huge files, move it to a worker thread since `JSON.parse` has no async variant.

## [217. Memory Leaks — How to Find + Fix](../10-performance/217-memory-leaks-how-to-find-and-fix.md)

**Q1. What are the most common causes of memory leaks in Node.js?**

**A.** (1) Event listeners added but never removed (`EventEmitter.on()` without matching `removeListener`), (2) global/module-level arrays, objects, or Maps used as unbounded caches, (3) `setInterval`/`setTimeout` that are never cleared, keeping their closures (and any data they reference) alive forever, (4) closures capturing large objects/buffers longer than needed, (5) detached DOM-like references in server-rendering contexts, (6) unclosed database connections/streams piling up.

**Q2. How do you take and analyze a heap snapshot in Node.js?**

**A.** Run the app with `node --inspect app.js`, open `chrome://inspect` in Chrome, click "inspect" to open DevTools, go to the Memory tab, and take a heap snapshot. Take 2-3 snapshots over time while exercising the suspected leaky code path, then use the "Comparison" view between snapshots — objects whose count keeps growing between snapshots (not stabilizing) are the leak source. The "Retainers" panel shows WHAT is holding a reference to the leaking object.

**Q3. What's the difference between `rss`, `heapUsed`, and `heapTotal` in `process.memoryUsage()`?**

**A.** `rss` (Resident Set Size) is the total memory allocated to the Node process by the OS, including the V8 heap, buffers, and native code — the number to watch for OOM risk. `heapUsed` is the amount of the V8 JS heap currently in use. `heapTotal` is the total size V8 has allocated for the heap (may be larger than `heapUsed` since V8 pre-allocates). `external` is memory used by C++ objects bound to JS (like Buffers).

**Q4. Why does `EventEmitter` warn "MaxListenersExceededWarning" and how does it relate to leaks?**

**A.** By default, `EventEmitter` warns when more than 10 listeners are added for a single event — this is a safety net specifically designed to catch the common leak pattern of adding listeners in a loop/per-request without removal. It's not a hard limit (`setMaxListeners()` can raise it), but seeing this warning is almost always a sign of a real leak that should be investigated, not silenced by just raising the limit.

**Q5. How would you set up ongoing production monitoring to catch memory leaks before they cause an outage?**

**A.** Track `process.memoryUsage().rss` over time via an APM tool (New Relic, Datadog) or a custom metric pushed to Prometheus/Grafana, and alert when RSS shows a sustained upward trend without plateauing after garbage collection. Also configure a safety-net process manager (PM2, Kubernetes liveness probes) to automatically restart a process if memory exceeds a hard threshold, buying time to investigate without a full outage.

**Q. Tricky interview question**

```javascript
function createLogger() {
  const logs = [];
  return function log(message) {
    logs.push(message); // closure captures `logs`
    if (logs.length > 1000000) console.log('Too many logs!');
  };
}
const log = createLogger();
setInterval(() => log('heartbeat'), 10);
// ❓ Is this a memory leak? Why or why not?
```

**A.** Yes, this IS a memory leak.** The closure returned by `createLogger()` holds a reference to the `logs` array via closure scope. Since `log()` is called every 10ms forever (via `setInterval` that's never cleared) and ALWAYS pushes to `logs` without ever removing old entries, the array grows unbounded — exactly like the `requestLog` example above, just hidden inside a closure instead of a module-level variable. The JS garbage collector CANNOT free `logs` because the returned `log` function (referenced by the still-running `setInterval`) keeps a live reference to it forever. Fix: bound the array size (shift old entries) or avoid accumulating state that's never needed again.

## [218. CPU Profiling in Node](../10-performance/218-cpu-profiling-in-node.md)

**Q1. What's the difference between `node --prof` and `node --inspect`?**

**A.** `--prof` is a lightweight, sampling-based V8 profiler that writes a raw log file you process afterward with `--prof-process` — good for quick CLI-based profiling, including in production with low overhead. `--inspect` opens a WebSocket debugging port that Chrome DevTools connects to for LIVE, interactive profiling (CPU profiler, heap snapshots, breakpoints) — richer visualization (flame graphs) but requires Chrome and is typically used in development/staging.

**Q2. What is a flame graph and how do you read it?**

**A.** A flame graph visualizes the call stack over time: the X-axis represents elapsed time (or relative CPU time), Y-axis represents stack depth (bottom = entry point, top = deepest nested calls), and the WIDTH of each block shows how much time was spent in that function. Wide blocks are hot spots worth investigating; tall narrow stacks are usually fine. Tools like `clinic flame` or Chrome DevTools' Performance tab generate these automatically from a CPU profile.

**Q3. What's the difference between "self time" and "total time" in a CPU profile?**

**A.** "Self time" is time spent executing that function's OWN code, excluding any functions it calls. "Total time" includes self time PLUS all time spent in functions it calls (its entire subtree). A function can have low self-time but high total-time if it mostly delegates to slow children — the real bottleneck is usually the function with the highest SELF time.

**Q4. How do tools like `clinic.js` or `0x` improve on raw `--prof` output?**

**A.** They wrap Node's built-in profiler and automatically generate interactive, visual flame graphs (HTML files you open in a browser) instead of requiring manual parsing of raw `profile.txt` text output. `clinic doctor` additionally correlates CPU, memory, event loop delay, and I/O metrics together to suggest likely problem categories (CPU-bound vs I/O-bound vs event-loop blocked) automatically.

**Q5. Can you profile CPU usage in production safely, and what are the tradeoffs?**

**A.** Yes — sampling profilers (like `--prof` or `inspector.Session` programmatic profiling) have relatively low overhead (a few percent CPU) and are generally safe for short profiling windows in production. The tradeoff: profiling adds SOME overhead while active, so it's best done for short, targeted windows (seconds to a few minutes) during investigation, not continuously, and ideally gated behind an admin-only endpoint or feature flag, never exposed publicly.

**Q. Tricky interview question**

**Q: Your CPU profile shows 40% of time in `(garbage collector)`. What does this mean and how do you fix it?**

**A.** High GC time means your code is allocating a LOT of short-lived objects, forcing V8's garbage collector to work overtime scanning and reclaiming memory — this steals CPU time away from your actual application logic. Common causes: creating new objects/arrays inside hot loops (e.g., `.map()` chains creating intermediate arrays repeatedly), excessive string concatenation, or JSON parsing/stringifying large objects frequently. Fix: reduce allocations in hot paths — reuse objects/buffers, avoid unnecessary intermediate arrays, use streaming instead of building full in-memory structures, and consider object pooling for very hot code paths.

## [219. Heap Snapshots](../10-performance/219-heap-snapshots.md)

**Q1. What's the difference between `process.memoryUsage()` and a heap snapshot?**

**A.** `process.memoryUsage()` gives aggregate NUMBERS (RSS, heapUsed, heapTotal) — useful for noticing a leak trend exists, but gives zero detail on WHAT is leaking. A heap snapshot gives the full OBJECT GRAPH — every live object, its type, size, and reference chain — letting you pinpoint the exact leaking object and what's retaining it.

**Q2. What is the "Comparison" view in Chrome DevTools' Memory tab used for?**

**A.** It shows the DELTA between two heap snapshots — objects newly allocated (and not freed) between snapshot A and snapshot B, sorted by count or size. This isolates genuinely leaking/growing object types from the normal "background noise" of objects that are always present, making it far easier to spot the real leak than browsing a single snapshot's full list.

**Q3. What does the "Retainers" panel show, and why is it the key to fixing a leak?**

**A.** For a selected object, Retainers shows the chain of references FROM GC roots (global scope, active closures, etc.) down to that object — i.e., exactly WHY the garbage collector can't free it. Following this chain typically leads straight to the leaking variable (a module-level array, an un-removed listener, an active timer's closure) — this is the "why" that raw memory numbers can never show.

**Q4. Is `v8.writeHeapSnapshot()` safe to call in production?**

**A.** It works but PAUSES the event loop while serializing the heap to disk — on a large heap this can take noticeable time (hundreds of ms to several seconds), causing a latency spike for in-flight requests. It's best used sparingly, during low-traffic windows, or on a dedicated diagnostic/canary instance rather than continuously on the main production fleet.

**Q5. How do "shallow size" and "retained size" differ in a heap snapshot's object listing?**

**A.** "Shallow size" is the memory the object itself occupies directly (its own properties, not what it references). "Retained size" is the TOTAL memory that would be freed if that object were garbage collected — including everything it exclusively keeps alive (like a Map holding thousands of entries: the Map's shallow size is small, but its retained size includes every entry). Retained size is usually the more important number when hunting for the biggest memory offenders.

**Q. Tricky interview question**

**Q: You take a heap snapshot and see 50,000 `(closure)` objects retained by a single `Timeout` object. What does this tell you, and how do you fix it?**

**A.** This is the classic signature of a **timer leak**: a single `setInterval`/`setTimeout` callback (shown as a `Timeout` object in the snapshot) is holding a closure that itself references 50,000 other objects — meaning each tick of that interval is likely ACCUMULATING data into some structure (array, Map) captured in its closure scope, rather than processing and releasing it. The `Timeout` is the root "Retainer" keeping the entire chain alive, and since the interval was never cleared (`clearInterval`), nothing can ever be garbage collected. Fix: identify what's being accumulated inside that interval's callback, bound or clear it per tick, and ensure `clearInterval()` is called when the work is truly done.

## [220. Caching Strategies](../10-performance/220-caching-strategies.md)

**Q1. What is the "cache-aside" pattern?**

**A.** The application code is responsible for managing the cache: on a read, check the cache first; if missing (miss), fetch from the real source, store the result in the cache, then return it. On a write, update the real source and either invalidate or update the corresponding cache entry. This is the most common and flexible caching pattern, used directly in app code (as opposed to "read-through"/"write-through" patterns often built into caching libraries/proxies).

**Q2. What's the difference between cache invalidation and TTL expiry?**

**A.** TTL (time-to-live) is a PASSIVE mechanism — the cached entry automatically expires after a fixed duration regardless of whether the underlying data actually changed. Invalidation is ACTIVE — explicitly deleting/updating a cache entry the moment the underlying data changes. Relying only on TTL means users can see stale data for up to the full TTL window after a real update; combining both (TTL as a safety net + invalidation for correctness on known changes) is the standard best practice.

**Q3. What is a "cache stampede" and how do you prevent it?**

**A.** A stampede happens when a popular cache key expires (or is evicted) and MANY concurrent requests simultaneously experience a cache miss, all hitting the expensive underlying source (DB/API) at once — potentially overloading it. Prevention: use a distributed lock (`SET key val NX EX ttl` in Redis) so only one request repopulates the cache while others wait briefly or serve slightly stale data; or stagger TTLs with jitter so keys don't all expire at the exact same moment.

**Q4. When would you use HTTP/CDN caching versus application-level (Redis) caching?**

**A.** HTTP/CDN caching (`Cache-Control` headers) works best for truly static or rarely-changing public content (images, JS bundles, public API responses that don't vary per user) — it's cached at the EDGE, closest to the user, reducing even network round-trip to your server. Application-level (Redis) caching works for dynamic, per-user, or computed data that still needs server-side logic/auth but benefits from avoiding redundant expensive backend work (DB queries, aggregations).

**Q5. How do you decide what TTL to use for a given cached resource?**

**A.** Balance staleness tolerance against load reduction: data that rarely changes and isn't critical to be instantly fresh (restaurant listings, product catalogs) can have longer TTLs (minutes to hours). Data that changes frequently or must reflect near-real-time state (stock availability, account balance) needs very short TTLs or should rely primarily on active invalidation rather than TTL alone. Also consider: how expensive is a cache miss (DB load) versus how harmful is serving stale data for that specific use case.

**Q. Tricky interview question**

**Q: You cache a user's cart total with a 10-minute TTL. The user adds an item to their cart, but the displayed total doesn't update for several minutes. What went wrong, and what's the fix?**

**A.** This is a classic **cache invalidation bug** — the code likely only relies on TTL expiry and never explicitly invalidates the cache when the underlying data (cart) actually changes. TTL-only caching is fine for data that's okay to be briefly stale (like a restaurant listing), but WRONG for data the user just actively modified and expects to see updated immediately. Fix: on every cart mutation (add/remove item), explicitly call `redis.del('cart:' + userId)` (or update the cache directly — write-through) so the NEXT read is forced to recompute fresh data, rather than waiting out the full TTL window.

## [221. Database Query Optimization](../10-performance/221-database-query-optimization.md)

**Q1. What does `EXPLAIN ANALYZE` show and why is it the first step in query optimization?**

**A.** It shows the database's ACTUAL execution plan for a query — which indexes (if any) were used, whether it did a sequential/full table scan, estimated vs actual row counts, and real timing per step. It's essential because guessing why a query is slow is unreliable; `EXPLAIN ANALYZE` gives concrete evidence of exactly where time is being spent (e.g., "Seq Scan on orders (cost=0.00..45000.00 rows=10000000) actual time=1200ms").

**Q2. What's the difference between a single-column index and a composite (multi-column) index?**

**A.** A single-column index speeds up queries filtering/sorting by just that one column. A composite index on `(user_id, created_at)` speeds up queries that filter by `user_id` AND sort/filter by `created_at` TOGETHER, matching that exact column order — the database can use the leftmost columns of a composite index even if only those are used, but it generally can't efficiently use just the SECOND column alone without the first.

**Q3. Why does `SELECT *` hurt performance even if the query itself uses an index correctly?**

**A.** `SELECT *` fetches every column's data, including large or unused ones (JSON blobs, text fields), increasing network transfer, memory on both DB and app side, and serialization/deserialization time — even if finding the ROWS was fast via an index, transferring unnecessary COLUMN data still adds real latency and resource cost, especially at scale.

**Q4. How does the N+1 query problem relate to query optimization, and what's the standard fix?**

**A.** N+1 happens when code fetches a list of N items with one query, then loops to fetch a related item PER entry with N additional queries (total N+1 queries instead of a constant few). Fix: use the ORM's eager-loading feature (`include` in Sequelize, `.populate()` in Mongoose) to generate a single JOIN/batched query, or manually batch with `WHERE id IN (...)` — turning N+1 round-trips into 1-2.

**Q5. Why is OFFSET-based pagination a performance problem at scale, and what replaces it?**

**A.** `OFFSET n` forces the database to still scan and discard the first `n` rows before returning the requested page — as `n` grows (deep pages), this gets linearly slower, becoming a serious bottleneck on large tables (e.g., `OFFSET 500000` might take seconds). Keyset (cursor-based) pagination — `WHERE id > lastSeenId ORDER BY id LIMIT 20` — uses the index to jump directly to the right starting point regardless of how "deep" the page is, giving constant-time performance.

**Q. Tricky interview question**

```sql
-- Table `orders` has 10 million rows and an index on `user_id`.
SELECT * FROM orders WHERE user_id = 123 AND status != 'cancelled';
-- ❓ Does the index on user_id get used efficiently here?
```

**A.** The index on `user_id` DOES get used to quickly find the subset of rows for `user_id = 123` — that part is efficient. However, `status != 'cancelled'` is a **negation filter**, which databases generally CANNOT use an index to accelerate (indexes are efficient for equality/range lookups, not "not equal to" conditions) — so after using the `user_id` index to narrow down candidate rows, the database still has to scan THOSE rows and check the `status` condition one by one. For a user with few orders this is fine, but if you frequently filter on `status`, consider a composite index `(user_id, status)` or restructure the query to use `status IN ('placed', 'confirmed', 'delivered')` (a positive list) instead of `!=`, which composite indexes can leverage more effectively.

## [222. N+1 Query Problem](../10-performance/222-n-and-1-query-problem.md)

**Q1. What exactly makes a pattern "N+1" rather than just "a few extra queries"?**

**A.** The defining trait is that the NUMBER of queries scales linearly with the size of the initial result set — 1 query for the list, plus N more (one per item), where N is the list's length. This means performance degrades proportionally as data grows: 10 items = 11 queries, 10,000 items = 10,001 queries — unlike a fixed, constant number of queries regardless of list size.

**Q2. Does `Promise.all()` fix the N+1 problem?**

**A.** No — it only parallelizes the N queries (runs them concurrently instead of sequentially), reducing WALL-CLOCK time somewhat, but the actual QUERY COUNT hitting the database remains N+1. Under real production load with many concurrent requests, this still means N times more connections/queries hitting the DB than necessary, which can overwhelm connection pools even if each individual request feels "faster."

**Q3. How does DataLoader solve N+1 specifically in GraphQL?**

**A.** GraphQL field resolvers are called independently per object in a result set (e.g., `order.restaurant` resolver runs once per order), naturally creating N+1 patterns. DataLoader batches all `.load(id)` calls made within the same event loop tick into a single batch function call with all collected IDs, then dedupes and caches results — turning what looks like N independent resolver calls into exactly 1 batched query behind the scenes.

**Q4. Can N+1 happen with a single SQL query (not just in application code)?**

**A.** Yes, in rare cases a SQL query with a correlated subquery that re-executes for every outer row can behave like N+1 at the database engine level even without application-level looping. But the overwhelmingly common case is application-level: ORM code looping over a result set and issuing a query per item, which is what "N+1" almost always refers to in interviews and real debugging.

**Q5. How do you proactively catch N+1 bugs before they reach production?**

**A.** Enable query logging in development/test environments (ORM debug flags) and write a test/assertion that checks the TOTAL query count for a given endpoint stays constant regardless of how many records are in the test dataset (e.g., assert fewer than 5 queries whether returning 10 or 100 orders). Tools like `n+1-detector` libraries, or APM tracing (New Relic, Datadog) that groups and counts similar queries per request, also surface this automatically in staging/production.

**Q. Tricky interview question**

```javascript
async function getPostsWithComments() {
  const posts = await Post.find().limit(10);
  const postsWithComments = await Promise.all(
    posts.map(post => Comment.find({ postId: post._id }))
  );
  return postsWithComments;
}
// ❓ Is this N+1? Is using Promise.all() enough to fix it?
```

**A.** Yes, this is still N+1 — Promise.all() does NOT fix it, it only parallelizes it.** The code still issues 1 query for posts + 10 separate queries for comments (one per post) = 11 total database round-trips. `Promise.all()` makes those 10 comment queries run CONCURRENTLY instead of sequentially, which is faster than doing them one after another, but it's still 10 separate network round-trips and 10 separate query executions on the database — not the same as ONE batched query. The real fix: `Comment.find({ postId: { $in: posts.map(p => p._id) } })` — a SINGLE query fetching all comments for all 10 posts at once, then group them by `postId` in memory. This is a very common interview trap: candidates think `Promise.all` "solves" N+1 because it's faster, but it doesn't reduce the actual QUERY COUNT, which is what matters for database load at scale.

## [223. Connection Pool Optimization](../10-performance/223-connection-pool-optimization.md)

**Q1. Why is opening a new database connection per request a bad practice?**

**A.** Each new connection requires a TCP handshake, authentication, and session initialization — taking tens of milliseconds, often MORE than the actual query execution time for simple queries. Under concurrent load, this overhead multiplies and can exceed the database's maximum connection limit, causing new connections to be rejected and the app to fail entirely.

**Q2. What happens when a connection pool is exhausted (all connections busy)?**

**A.** New requests for a connection are queued and wait up to `connectionTimeoutMillis`. If a connection frees up within that window, the waiting request proceeds. If not, it throws a timeout error. A consistently non-zero `waitingCount` (or frequent timeout errors) signals the pool is undersized for current load OR that queries are holding connections too long.

**Q3. How should you size the connection pool across multiple app instances?**

**A.** Calculate: (database's `max_connections` limit − reserved connections for admin/other services) ÷ (number of app instances) = safe max pool size per instance. Never configure each instance's pool assuming it has the FULL database connection budget to itself — in a horizontally scaled deployment, all instances share the same database connection limit.

**Q4. Why must a database transaction use a single checked-out connection (`pool.connect()`) rather than `pool.query()` for each statement?**

**A.** `pool.query()` may use a DIFFERENT connection from the pool for each call — transactions require all statements (`BEGIN`, intermediate statements, `COMMIT`/`ROLLBACK`) to run on the SAME underlying database session/connection, since transaction state (locks, uncommitted changes) is tied to that specific connection. Using `pool.connect()` to check out one client and running all transaction statements on it (then calling `client.release()`) ensures correctness.

**Q5. What is PgBouncer and when would you use it in addition to your app's own connection pool?**

**A.** PgBouncer is a lightweight external connection pooler/multiplexer that sits between many app instances and the actual Postgres server. It can accept thousands of lightweight client connections while maintaining a much smaller pool of real connections to Postgres, multiplexing many logical app connections onto few actual DB connections. It's used when you have many app instances (microservices, serverless functions with high concurrency) that would otherwise collectively exceed the database's hard connection limit even with modest per-instance pool sizes.

**Q. Tricky interview question**

**Q: Your app has `max: 20` in its connection pool config, but under load you see `pool.waitingCount` consistently above 0 and response times are slow. Is simply increasing `max` to 100 the right fix?**

**A.** Not necessarily — it depends on WHY connections are being held for a long time.** If queries are genuinely fast but there's simply more concurrent demand than 20 connections can serve, increasing `max` (within the database's total connection limit, divided safely across all app instances) can help. BUT if `waitingCount` is high because individual queries/transactions are SLOW (locking, unindexed queries, long-running transactions holding connections), increasing pool size just means MORE slow queries run concurrently, potentially overwhelming the database's actual CPU/IO capacity rather than fixing the real bottleneck. The correct diagnostic order: first check if query latency itself is high (fix the queries/add indexes), THEN consider whether pool size is the genuine constraint. Blindly cranking up `max` can also push you over the database's global `max_connections` limit when combined with other app instances, causing outages instead of fixing them.

## [224. Compression (gzip/brotli)](../10-performance/224-compression-gzip-brotli.md)

**Q1. What's the difference between gzip and brotli?**

**A.** Both are HTTP content compression algorithms. gzip (based on DEFLATE) is older, universally supported by virtually all clients. Brotli (developed by Google) generally achieves 15-25% better compression ratios for text content (JSON, HTML, CSS, JS) at similar or better speed, but has slightly less universal client support (though all modern browsers support it). Many production setups serve brotli when the client's `Accept-Encoding` header indicates support, falling back to gzip otherwise.

**Q2. Why shouldn't you compress every response regardless of size or type?**

**A.** Compressing very small responses (a few hundred bytes) adds CPU overhead for negligible network savings — the compression header/metadata overhead can even make tiny payloads LARGER after "compression." Compressing already-compressed binary formats (JPEG, PNG, MP4, ZIP) wastes CPU for zero or even negative benefit since those formats have little remaining redundancy to exploit. Good practice: set a size `threshold` (skip tiny responses) and `filter` out binary media types.

**Q3. How does the `Accept-Encoding` / `Content-Encoding` negotiation work?**

**A.** The CLIENT sends `Accept-Encoding: gzip, br` (or similar) listing formats it can decompress, in priority order. The SERVER picks a format it supports from that list, compresses the response, and sets `Content-Encoding: gzip` (or `br`) in the response so the client knows which decompression algorithm to apply. If the client doesn't send `Accept-Encoding` at all, or the server doesn't support any listed format, the response is sent uncompressed.

**Q4. Where is the "best" layer to perform compression — application code, reverse proxy, or CDN?**

**A.** For static assets (JS/CSS bundles, HTML), pre-compressing at BUILD time or letting a reverse proxy (nginx) / CDN handle it is usually most efficient — they're often more optimized for this and can cache the compressed result, avoiding re-compression per request. For DYNAMIC API responses (JSON that changes per request/user), application-level compression (Express's `compression` middleware) is necessary since there's nothing to pre-compute/cache. Avoid double-compressing the same response at multiple layers — pick one layer per content type.

**Q5. What's the tradeoff of a higher compression level, and how would you choose one for a high-traffic API?**

**A.** Higher levels (7-9) achieve smaller output size but take more CPU time and longer to compress — for high-traffic APIs where many requests are compressed per second, this CPU cost multiplies across the fleet and can become a bottleneck itself. Lower-to-mid levels (4-6) offer a good balance: meaningfully smaller payloads with much less CPU overhead than max level. The right choice depends on measuring actual CPU usage and response size under realistic load — benchmark multiple levels with your real payload shapes before deciding.

**Q. Tricky interview question**

**Q: Your API response size dropped from 400KB to 45KB after enabling gzip, but overall P99 latency got slightly WORSE under very high concurrent load. What happened?**

**A.** Compression trades **network transfer time** for **CPU time** — the server now spends extra CPU cycles compressing every response before sending it. Under VERY HIGH concurrent load where CPU is already the bottleneck (many simultaneous requests competing for the same CPU cores), adding compression work to every request can increase CPU contention and INCREASE latency, even though each individual response is now smaller over the wire. This is especially likely if using a high compression level (8-9) or if the server is already CPU-bound from other work. Fixes: lower the compression level (e.g., to 4-6), offload compression to a reverse proxy/CDN layer with more spare capacity, or ensure the app is horizontally scaled (more instances/cores) rather than relying on a single bottlenecked instance to both serve AND compress at peak load.

## [225. HTTP/2 in Node.js](../10-performance/225-http-2-in-nodejs.md)

**Q1. What is multiplexing in HTTP/2 and what problem does it solve?**

**A.** Multiplexing allows multiple independent request/response "streams" to be interleaved over a SINGLE TCP connection simultaneously — a slow response on one stream doesn't block other streams from completing. This solves HTTP/1.1's limitations: browsers capping concurrent connections per domain (~6), and head-of-line blocking where one slow request could delay others queued behind it on the same connection.

**Q2. What is HPACK and why does it matter?**

**A.** HPACK is HTTP/2's header compression algorithm. It maintains a shared compression context between client and server across the connection's lifetime, so repeated header fields (cookies, authorization tokens, user-agent strings that are identical across many requests) are sent as small references instead of full text every time — significantly reducing overhead for APIs/pages making many requests with similar headers.

**Q3. Why has server push become less commonly used despite being part of the HTTP/2 spec?**

**A.** Server push lets the server proactively send resources before the client asks, but in practice it caused issues: servers often pushed resources the client ALREADY had cached (wasting bandwidth), and it was hard for servers to know precisely what the client needs. Chrome removed server push support, and most modern approaches prefer `<link rel="preload">` resource hints (client-driven, cache-aware) over server push for similar goals.

**Q4. How do most production Node.js deployments actually implement HTTP/2?**

**A.** Most terminate HTTP/2 at the edge — a CDN, load balancer, or reverse proxy (nginx) that speaks HTTP/2 to clients but forwards requests to the Node.js app over plain HTTP/1.1 internally. This is simpler to operate since the Node/Express app code doesn't need to change at all, and the proxy layer is typically well-optimized for protocol negotiation. True end-to-end HTTP/2 (Node app speaking HTTP/2 directly to clients) is less common and used mainly when there's no intermediary proxy layer.

**Q5. Does HTTP/2 require TLS/HTTPS?**

**A.** Not technically per the spec (an unencrypted variant called `h2c` exists), but in practice, ALL major browsers only support HTTP/2 over TLS — they refuse to negotiate HTTP/2 over plaintext connections. So for any browser-facing HTTP/2 deployment, TLS is effectively mandatory. `h2c` is sometimes used for server-to-server communication where TLS isn't needed for that specific hop.

**Q. Tricky interview question**

**Q: Does HTTP/2 make individual requests FASTER, or does it mainly help when making MANY requests?**

**A.** HTTP/2's main benefit is for scenarios with MANY concurrent requests to the same origin — multiplexing eliminates the HTTP/1.1 connection-limit bottleneck and head-of-line blocking, and HPACK reduces repeated header overhead across many requests. For a SINGLE isolated request, HTTP/2 doesn't inherently make the actual data transfer or server processing faster — the improvement comes from better utilization of one connection across MANY requests, not from speeding up any one request's core transfer. This is why HTTP/2's biggest wins show up on pages/APIs that fetch dozens of resources (typical web pages with many assets), and why a simple single-request API benchmark might show negligible difference between HTTP/1.1 and HTTP/2.

## [226. Cluster Mode — Multi Core](../10-performance/226-cluster-mode-multi-core.md)

**Q1. What does `cluster.isPrimary` (formerly `cluster.isMaster`) check, and why does the code branch on it?**

**A.** It's `true` only in the ORIGINAL process that starts the app; `false` in each forked worker. The primary process's job is purely to fork and manage workers (and in some setups handle inter-worker communication), not to serve actual requests — the `if (cluster.isPrimary) { fork workers } else { run the app }` branch ensures the primary doesn't duplicate the app's server logic, while each worker runs the FULL app independently.

**Q2. How does the cluster module distribute incoming connections to workers?**

**A.** On most platforms (Linux), the primary process listens on the port and uses a round-robin algorithm by default to hand off incoming connections to available workers. On Windows and some configurations, the OS kernel itself handles distribution directly to workers that share the listening socket. Either way, the net effect is incoming traffic spread roughly evenly across all worker processes.

**Q3. Why can't workers share in-memory variables, and what's the correct way to share state?**

**A.** Each worker is a completely SEPARATE OS process with its own isolated memory space — forking doesn't share JS heap/variables (unlike `worker_threads`, which CAN share memory via `SharedArrayBuffer`). Any state that needs to be consistent across all workers (sessions, caches, rate limit counters) must live in an external shared store like Redis or a database, which all workers can read/write independently.

**Q4. What's the difference between the `cluster` module and `pm2`'s cluster mode?**

**A.** `cluster` is Node's built-in low-level API requiring you to write the forking/restart/shutdown logic yourself. PM2 is a process manager built ON TOP of similar OS-level forking that provides this as a simple CLI flag (`pm2 start app.js -i max`), plus additional production features out of the box: automatic restarts, zero-downtime reloads, log aggregation, and monitoring — PM2 is generally preferred for production unless you need very custom cluster behavior that PM2 doesn't expose.

**Q5. Does clustering help with memory-bound problems, or only CPU-bound ones?**

**A.** Clustering primarily helps with CPU-bound bottlenecks (utilizing multiple cores for JS execution) and with handling more CONCURRENT connections (since each worker has its own event loop capacity). It does NOT reduce per-request memory usage — in fact, running 8 workers means 8x the baseline memory footprint of your app (each worker loads its own copy of modules, caches, etc.), so clustering trades memory for CPU/concurrency scaling, and machines need enough RAM to support N full copies of the app.

**Q. Tricky interview question**

**Q: You run `cluster` with 8 workers, each with its own in-memory rate limiter (`Map` tracking request counts per IP). A client making 100 requests/second seems to bypass your "max 50 requests/second" rate limit. Why?**

**A.** Because each of the 8 workers has its OWN SEPARATE in-memory `Map` — the load balancer distributes the client's 100 requests roughly evenly across the 8 workers (about 12-13 requests per worker), and EACH worker independently thinks the client has only made ~12 requests, well under its own local 50/second limit. The rate limiter never sees the TRUE total across all workers combined. Fix: use a SHARED rate limiter backed by Redis (e.g., with `INCR` + `EXPIRE` commands, or a library like `rate-limiter-flexible` with a Redis store) so all workers check and update the SAME counter, correctly enforcing the limit across the entire cluster, not per-worker.

## [227. PM2 Cluster Mode](../10-performance/227-pm2-cluster-mode.md)

**Q1. What's the difference between PM2's "cluster mode" and "fork mode"?**

**A.** Cluster mode** (`exec_mode: 'cluster'`) uses Node's underlying cluster capability — multiple instances share the same port with load balancing, ideal for stateless HTTP servers wanting multi-core utilization. **Fork mode** (default, `exec_mode: 'fork'`) simply runs a SEPARATE independent process per instance, each needing its own port if it's a server — typically used for non-server scripts, workers, or cron-job-style processes rather than load-balanced web servers.

**Q2. How does `pm2 reload` achieve zero-downtime deployment?**

**A.** It restarts instances ONE AT A TIME (not all at once) — stopping instance 1, starting its replacement with the new code, waiting for it to be ready, THEN moving to instance 2, and so on. Throughout the process, at least N-1 of N instances remain online and serving traffic, so from the client's perspective there's no window where the entire service is down.

**Q3. What does `max_memory_restart` do, and when is it useful?**

**A.** It automatically restarts an instance if its memory usage exceeds the specified threshold (e.g., `'500M'`). This is a pragmatic safety net for memory leaks — rather than letting a leaking instance eventually OOM-crash unpredictably (potentially taking down in-flight requests abruptly), PM2 proactively restarts it at a controlled threshold, limiting the leak's blast radius while the actual root cause is being fixed in code.

**Q4. Why is `pm2 save` + `pm2 startup` important for production servers?**

**A.** `pm2 save` persists the current list of running apps/configuration to disk. `pm2 startup` generates an OS-level startup script (systemd on Linux, etc.) so that if the SERVER itself reboots (OS update, hardware restart), PM2 and all its managed apps automatically come back up without manual intervention — essential for production reliability.

**Q5. How do you decide between PM2 cluster mode versus deploying with Kubernetes/container orchestration for scaling?**

**A.** PM2 cluster mode scales within a SINGLE machine across its CPU cores — great for maximizing utilization of one server/VM, simple to set up, good for small-to-medium deployments or as a complement within each container. Kubernetes/container orchestration scales ACROSS MULTIPLE machines/pods, handling cluster-wide load balancing, auto-scaling based on demand, and multi-region deployment — necessary at larger scale. Many production setups actually use BOTH: PM2 cluster mode inside each container/pod (utilizing that pod's CPU allocation), with Kubernetes managing how many pods/containers exist across the broader infrastructure.

**Q. Tricky interview question**

**Q: You deploy a new version with `pm2 reload my-api`, but users briefly see errors during the deployment anyway. What's a likely cause?**

**A.** A common cause is that the NEW instance starts accepting connections and is marked "online" by PM2 BEFORE the app has actually finished its startup work (e.g., connecting to the database, warming a cache) — so early requests routed to it fail or time out while it's still initializing. The fix: use `wait_ready: true` in the PM2 config combined with the app explicitly calling `process.send('ready')` only once it's TRULY ready to serve traffic (DB connected, caches warmed) — PM2 then waits for this signal before considering the reload of that instance complete and moving to the next one, instead of assuming readiness the instant the process starts. Another cause: the OLD instance being killed too quickly without letting its in-flight requests finish — tuning `kill_timeout` to allow enough time for graceful connection draining helps here too.

## [228. Load Balancing with Node](../10-performance/228-load-balancing-with-node.md)

**Q1. What's the difference between round-robin, least-connections, and IP hash load balancing algorithms?**

**A.** Round-robin** cycles through instances in fixed order, giving each an equal share of NEW requests regardless of current load. **Least-connections** sends each new request to whichever instance currently has the fewest active connections — adapts better when request durations vary. **IP hash** routes based on a hash of the client's IP, ensuring the same client always reaches the same instance (a simple form of session affinity/sticky sessions), useful when you haven't externalized session state but want some consistency.

**Q2. Why is making your app "stateless" important for effective load balancing?**

**A.** If any instance can handle ANY request (no dependency on which specific instance served a previous request from the same user), the load balancer can distribute traffic freely and evenly, and any instance can fail/restart without affecting OTHER users' sessions on other instances. Stateless apps (session/cache data externalized to Redis, no local in-memory user-specific state) are a prerequisite for reliable horizontal scaling and graceful failure handling.

**Q3. What's the difference between a "liveness" check and a "readiness" check (common in Kubernetes/cloud environments)?**

**A.** Liveness** answers "is this process still running and not deadlocked?" — a failing liveness check typically causes the orchestrator to KILL and restart the instance. **Readiness** answers "is this instance currently able to serve real traffic?" (e.g., DB connection established, cache warmed) — a failing readiness check just REMOVES the instance from the load balancer's rotation temporarily, without killing it, until it becomes ready again. Conflating the two can cause unnecessary restarts for transient readiness issues (like a brief DB blip) that would have self-resolved.

**Q4. How does connection draining work during a deployment, and why does it matter?**

**A.** When an instance is being taken out of rotation (deployment, scale-down), "draining" means the load balancer stops sending NEW requests to it immediately, but allows requests ALREADY in flight to that instance to complete normally before it's terminated. Without draining, in-flight requests would be abruptly cut off mid-response, causing errors for users whose requests happened to be in progress at the exact moment of termination.

**Q5. How do PM2 cluster mode, nginx load balancing, and cloud load balancers (AWS ALB) relate to each other — are they redundant?**

**A.** They operate at different layers and often combine: PM2 cluster mode balances across CPU CORES within ONE machine. nginx (or a cloud ALB) balances across MULTIPLE machines/containers, each of which might internally be running PM2 cluster mode across its own cores. A typical large-scale architecture: Cloud Load Balancer → multiple VMs/containers → each running PM2 with N cluster workers (N = that machine's core count) → shared Redis/DB for cross-instance state. Each layer solves a different scaling dimension (vertical core utilization vs horizontal machine scaling), not redundant but complementary.

**Q. Tricky interview question**

**Q: Your load balancer uses round-robin across 3 instances, but one instance is on a much slower/older machine than the other two. What problem does round-robin cause here, and what's a better algorithm?**

**A.** Round-robin sends an EQUAL SHARE of requests to every instance regardless of its actual capacity or current load — the slower machine gets the same request volume as the faster ones, causing it to fall behind, queue up requests, and potentially become a bottleneck or even fail health checks under load while the faster instances sit comparatively underutilized. A better algorithm here is **least-connections** (route to whichever instance currently has the fewest active/in-flight requests) or a **weighted** algorithm (explicitly configure the slower machine to receive a smaller proportional share, e.g., `weight=1` for the slow one vs `weight=3` for faster ones in nginx config) — both adapt to actual capacity/load rather than blindly distributing evenly by request COUNT alone.

## [229. Horizontal Scaling Node Apps](../10-performance/229-horizontal-scaling-node-apps.md)

**Q1. What is the difference between horizontal and vertical scaling?**

**A.** Vertical scaling = making a single machine/process bigger (more CPU/RAM on the same server). Horizontal scaling = running more copies (instances/processes/machines) of the app and distributing load across them. Node.js favors horizontal scaling because a single process can't use multiple CPU cores for JS execution; vertical scaling alone wastes extra cores. Horizontal scaling also improves fault tolerance (one instance crashing doesn't take down the whole app) and has virtually no upper limit, while vertical scaling eventually hits hardware ceilings and cost.

**Q2. Why must an app be stateless to scale horizontally?**

**A.** If request data (sessions, user carts, uploaded file buffers, rate-limit counters) is stored only in one instance's memory, then a later request routed to a DIFFERENT instance by the load balancer won't see that data — causing bugs like "I'm logged in on one request but logged out on the next." Stateless means all such data lives in an external shared store (Redis, database, S3) that every instance can read/write, so any instance can correctly handle any request.

**Q3. How does the `cluster` module achieve horizontal scaling on one machine?**

**A.** `cluster` forks multiple worker processes, each with its own V8 instance and event loop, all sharing the same server port. The OS (or Node's internal round-robin on Linux) distributes incoming connections among the workers. This lets a single machine use all its CPU cores, since each worker runs independently and can execute JS truly in parallel across cores — true horizontal scaling, just confined to one box.

**Q4. What role does a load balancer play in horizontal scaling?**

**A.** The load balancer (Nginx, HAProxy, AWS ALB, Kubernetes Service) sits in front of all instances and: (1) distributes incoming requests across healthy instances (round robin, least connections, etc.), (2) performs health checks and removes unhealthy/crashed instances from rotation, (3) allows adding/removing instances transparently to clients, (4) can do SSL termination and request routing. Without it, clients would need to know about and choose between individual instances themselves.

**Q5. What are the challenges introduced by horizontal scaling that a single-instance app doesn't face?**

**A.** Challenges include: (1) session/state management — must externalize to Redis/DB, (2) sticky connections for WebSockets — need sticky sessions or a pub/sub broker (Redis adapter for Socket.IO), (3) distributed locking for critical sections (two instances racing on the same resource), (4) log aggregation — logs are now spread across many instances, need centralized logging (ELK, Datadog), (5) deployment coordination — rolling updates without downtime, (6) cache consistency across instances.

**Q. Tricky interview question**

```javascript
// Two instances (A and B) of this app run behind a round-robin load balancer.
let requestCount = 0;   // in-memory counter

app.get('/count', (req, res) => {
  requestCount++;
  res.json({ count: requestCount });
});

// Client sends 10 requests. What values can /count return?
```

**A.** Since `requestCount` lives in each instance's own memory, and the load balancer alternates requests between A and B, each instance only sees its own half of traffic. Instance A might report counts 1,2,3,4,5 and instance B also reports 1,2,3,4,5 — NOT a global count of 1-10. This demonstrates why in-memory state is broken under horizontal scaling; a correct global counter needs Redis `INCR` (atomic, shared across instances).

## [230. Stateless Node.js Apps](../10-performance/230-stateless-nodejs-apps.md)

**Q1. What makes an app "stateless" vs "stateful"?**

**A.** A stateless app keeps no client/request-specific data in its own process memory between requests — all such data is in externally shared stores (DB, Redis) or passed in the request itself (JWT). A stateful app relies on local memory (variables, Maps, in-process session stores) to remember things between requests, which breaks when multiple instances or restarts are involved, since that memory isn't shared or durable.

**Q2. Why is JWT considered a "stateless" authentication mechanism?**

**A.** Because the token itself is self-contained and cryptographically signed — the server can verify who the user is (and their claims/roles) purely by checking the signature, without looking anything up in a session store. This means ANY server instance, without shared state, can authenticate the request as long as it has the signing secret/public key. Compare to session-cookie auth, which traditionally required a server-side session store lookup (unless that store is also externalized).

**Q3. Can a stateless app still use caching? How?**

**A.** Yes — caching in a stateless app must use a SHARED cache (Redis, Memcached, CDN) rather than process-local variables, so cache hits/misses behave consistently regardless of which instance serves the request. Process-local caching (e.g., an in-memory LRU cache) can still be used as a secondary "L1 cache" for performance, but the authoritative/shared cache should be external, and the app must behave correctly even if the local cache is empty (cold instance).

**Q4. What are common things developers forget to externalize when converting a stateful app to stateless?**

**A.** Common misses: (1) session data, (2) rate-limiting counters, (3) WebSocket connection registries (which user is connected to which socket), (4) file upload progress/chunks for resumable uploads, (5) feature-flag or A/B test assignment cached locally, (6) in-memory job queues or schedulers (two instances might both think they own a cron job). Each needs an external, shared equivalent (Redis, DB, message queue) to work correctly across multiple instances.

**Q5. How does statelessness relate to the "disposability" principle in the Twelve-Factor App methodology?**

**A.** Disposability means instances should be able to start fast and be killed/replaced at any time without any damage or data loss. This is only possible if the app is stateless — if an instance held unique, unreplicated data in memory, killing it would lose that data. Statelessness is the prerequisite that makes disposability (and therefore auto-scaling, rolling deploys, and self-healing orchestration like Kubernetes) safe.

**Q. Tricky interview question**

```javascript
// App uses JWT for auth (stateless) but also keeps a local Map to track "logged in users"
const loggedInUsers = new Map();  // local to this process

app.post('/login', (req, res) => {
  const token = createToken(req.body.userId);
  loggedInUsers.set(req.body.userId, true);   // <-- tracked locally
  res.json({ token });
});

app.get('/is-online/:userId', (req, res) => {
  res.json({ online: loggedInUsers.has(req.params.userId) });
});
// Deployed with 3 instances behind a load balancer. User logs in, then immediately
// calls /is-online. Sometimes it returns false. Why?
```

**A.** The login request and the `/is-online` request can land on DIFFERENT instances (round-robin load balancing). `loggedInUsers` is local in-process memory — only the instance that handled `/login` knows about it. This is a classic stateful bug hiding inside an otherwise "stateless" JWT-based app; the fix is to track online status in Redis (e.g., `SET online:<userId> true EX 300`) so every instance sees consistent data.
