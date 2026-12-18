# Basics Q&A

## Important scenario Q&A

**Q. A Node process is responsive until it loads a large JSON file. What explains the pause?**

**A.** Synchronous reads or parsing can monopolize the JS thread. Measure lag, test streaming or offloading and compare under concurrent requests.

## [01. What is Node.js?](../01-basics/01-what-is-nodejs.md)

**Q1. What is Node.js and how is it different from browser JavaScript?**

**A.** Node.js is a server-side JavaScript runtime built on V8 + libuv. Differences: (1) No DOM, window, document — Node has process, fs, http instead. (2) Node uses CommonJS (`require`/`module.exports`) by default (also supports ESM). (3) Node has direct file system access, network sockets, OS APIs. (4) Node runs in a controlled server environment; browser JS is sandboxed for security. (5) Node's Event Loop integrates with libuv for OS-level async I/O; browser has its own event loop via Web APIs.

**Q2. What is V8 and what role does it play in Node.js?**

**A.** V8 is Google's open-source JavaScript + WebAssembly engine, written in C++. Used in Chrome and Node.js. It: (1) parses JavaScript source code, (2) compiles it to machine code using JIT (Just-In-Time) compilation, (3) manages heap memory and garbage collection, (4) executes synchronous JavaScript. Node.js wraps V8 and adds: file system (libuv), networking, crypto, and other system APIs via C++ bindings. V8 does NOT handle async I/O — that's libuv's job.

**Q3. What is libuv?**

**A.** libuv is a C library that provides: (1) The Event Loop (the phase-based loop that picks callbacks), (2) A thread pool (4 threads by default) for fs, DNS, crypto operations, (3) Cross-platform async I/O abstraction (epoll on Linux, kqueue on macOS, IOCP on Windows). Node.js uses libuv to make async operations work across operating systems uniformly. Without libuv, Node.js would need separate implementations for each OS.

**Q4. When should you use Node.js vs other backends?**

**A.** Use Node.js for: (1) I/O-bound applications (APIs that call databases, external services — Node excels here), (2) Real-time apps (WebSockets, chat, live tracking), (3) Full-stack JavaScript teams (same language front+back), (4) Microservices (lightweight, fast startup). Prefer other runtimes for: (1) CPU-intensive work (video encoding, ML — Python, Go, Java are better), (2) Heavy computation (Go, Java, Rust are more efficient), (3) Teams already expert in another language.

**Q5. What is `process.env` and how do you use it?**

**A.** `process.env` is a Node.js global object containing all environment variables as strings. Used to store: database credentials, API keys, port numbers, feature flags — anything that changes between environments (dev/staging/prod). Best practice: use `dotenv` library to load `.env` file into `process.env` in development. In production: set env vars via OS, Docker `-e`, or deployment platform (Heroku config vars, AWS Parameter Store). Never commit `.env` files to git — they contain secrets.

**Q. Tricky interview question**

**Q: Is Node.js truly single-threaded? What about the thread pool?**

**A.** Node.js JavaScript execution is single-threaded — your code runs on one thread (the Event Loop thread). But Node.js is NOT fully single-threaded: **libuv** maintains a thread pool (default: 4 threads, configurable via `UV_THREADPOOL_SIZE=8`). This pool handles: (1) file system operations (fs), (2) DNS lookups, (3) `crypto` module operations, (4) user-created threads via `worker_threads`. So: your JavaScript code = single thread. I/O operations = delegated to thread pool. When I/O completes, the callback is queued back to the Event Loop (single thread). This is why Node.js can be "non-blocking" despite one JS thread.

## [02. How Node.js Works](../01-basics/02-how-nodejs-works.md)

**Q1. Does Node.js ever use multiple threads?**

**A.** Yes. JavaScript execution itself is single-threaded, but Node relies on libuv's thread pool (default 4, tunable via `UV_THREADPOOL_SIZE`) for fs, DNS lookups, crypto, and zlib, plus you can spawn explicit OS threads via `worker_threads` for CPU-heavy work.

**Q2. What exactly does the Event Loop do?**

**A.** It's a loop with distinct phases (timers → pending callbacks → poll → check → close callbacks) that continuously checks for completed async operations and runs their callbacks on the single JS thread, one at a time, to completion.

**Q3. What's the difference between the "call stack," "task queue," and "microtask queue"?**

**A.** The call stack runs synchronous JS code right now. The microtask queue (Promises, `queueMicrotask`) is drained completely after the current stack empties, before the Event Loop moves to the next phase. The macrotask/task queue (timers, I/O callbacks) is processed one task per Event Loop phase.

**Q4. Why does a single `setTimeout(fn, 0)` not always run exactly at 0ms?**

**A.** It's scheduled for the earliest moment the Event Loop reaches the "timers" phase, but the Event Loop must first finish the current phase and drain the microtask queue — so there's always some delay, often a few ms minimum.

**Q5. How does Node.js achieve high throughput with only one JS thread?**

**A.** By never blocking that thread on I/O. All I/O is delegated to libuv (via OS async APIs or the thread pool), and results come back as callbacks. Since most server work is I/O-bound (waiting on DB/network), the thread spends almost all its time doing useful JS work, not waiting.

**Q. Tricky interview question**

```javascript
console.log('A');

setTimeout(() => console.log('B'), 0);

fs.readFile(__filename, () => console.log('C'));

Promise.resolve().then(() => console.log('D'));

console.log('E');
```

**A.** Output is `A, E, D, B, C` (order of B/C can vary by OS, but D always comes before B and C). Reasoning: `A` and `E` are synchronous, so they run first. Microtasks (Promise `.then`) run before the next Event Loop phase, so `D` runs next. Then the Event Loop proceeds to the **timers** phase (`setTimeout` → `B`) before the **poll** phase where fs I/O callbacks (`C`) land — on most systems timers phase is visited before poll for a 0ms timer registered early, giving `B` before `C`, but this is not 100% guaranteed across all platforms.

## [03. Node.js vs Browser JavaScript](../01-basics/03-nodejs-vs-browser-javascript.md)

**Q1. Can you use `fetch()` in Node.js?**

**A.** Yes, since Node.js 18, `fetch` is available globally (built on `undici`) without any import — before that, you needed packages like `node-fetch` or `axios`. It behaves similarly to browser `fetch` but without CORS restrictions.

**Q2. Why doesn't Node.js have a DOM?**

**A.** Because Node.js runs on the server with no rendering surface — there's no "page" to represent as a DOM tree. DOM is a browser-specific concept for representing and manipulating HTML visually.

**Q3. What is `globalThis` and why was it introduced?**

**A.** `globalThis` is a standardized way (ES2020) to access the global object regardless of environment — `window` in browsers, `global` in Node, `self` in Web Workers. It lets library authors write environment-agnostic code without `typeof window !== 'undefined'` checks everywhere.

**Q4. Is CommonJS (`require`) available in the browser?**

**A.** Not natively. Browsers only understand ES Modules (`import`/`export`) or plain scripts. Tools like Webpack, Browserify, or esbuild transform `require()` calls into browser-compatible bundles.

**Q5. Why can Node.js access the file system but browser JS cannot?**

**A.** Security. If arbitrary websites could read your local files, every webpage could steal your documents, passwords, photos, etc. Browsers deliberately sandbox JS away from the OS. Node.js, by contrast, is meant to run trusted server-side code, so it's given full OS-level access by design.

**Q. Tricky interview question**

```javascript
// File: test.js, run with: node test.js
console.log(this);
```

**A.** In Node.js, at the top level of a CommonJS module, `this` refers to `module.exports` (an empty object `{}` initially) — NOT the global object, unlike a browser's top-level script where `this` refers to `window`. This is because Node wraps every module file in a function: `(function(exports, require, module, __filename, __dirname) { ... })`, and `this` inside that wrapper is bound to `module.exports`.

## [04. V8 Engine — How it Works](../01-basics/04-v8-engine-how-it-works.md)

**Q1. What are the two main compilation tiers in V8?**

**A.** Ignition** (baseline interpreter, compiles AST to bytecode quickly for fast startup) and **TurboFan** (optimizing JIT compiler that recompiles "hot" functions into highly optimized machine code based on observed types).

**Q2. What is a "hidden class" in V8?**

**A.** An internal, dynamically-created representation of an object's shape (property names, order, types) that lets V8 access properties via fast offset lookups instead of slow dictionary lookups — similar conceptually to a C++ struct layout.

**Q3. What triggers deoptimization in V8?**

**A.** When a previously-optimized function receives arguments/types or object shapes that violate assumptions TurboFan made (e.g., a function expecting numbers suddenly gets a string), V8 discards the optimized machine code and falls back to the bytecode interpreter, then re-profiles.

**Q4. Does V8 use garbage collection, and how?**

**A.** Yes — Orinoco, V8's GC, uses a generational approach: a small, fast "young generation" (Scavenger, frequent minor GCs for short-lived objects) and a larger "old generation" (Mark-Compact, less frequent major GCs for long-lived objects), with techniques like incremental and concurrent marking to minimize pause times.

**Q5. Why is V8 relevant to Node.js performance tuning?**

**A.** Because Node.js's JS execution speed IS V8's speed. Flags like `--max-old-space-size` (heap limit), `--trace-gc` (GC logging), writing monomorphic functions, and avoiding memory leaks (unreleased references) directly affect how well V8 optimizes and garbage-collects your Node.js application.

**Q. Tricky interview question**

```javascript
function Point(x, y) {
  this.x = x;
  this.y = y;
}

const p1 = new Point(1, 2);
const p2 = new Point(3, 4);
p2.z = 5; // adding an extra property only to p2

console.log('Which object is faster for V8 to access properties on?');
```

**A.** `p1` is faster. V8 uses **hidden classes** (internal shape maps) to optimize property access. `p1` and `p2` initially share the same hidden class (`{x, y}`). Once `p2.z = 5` is added, V8 creates a NEW hidden class just for `p2`, breaking the sharing — functions that process both `p1`-shaped and `p2`-shaped objects become polymorphic and lose some optimization. Keeping object shapes consistent (define all properties in the constructor) is a real V8 performance best practice.

## [05. Node.js Architecture](../01-basics/05-nodejs-architecture.md)

**Q1. What are the four main architectural layers of Node.js?**

**A.** (1) Your JavaScript application code, (2) Node.js core/bindings (built-in modules like `fs`, `http`, exposed via C++ bindings to V8), (3) V8 (executes JS, manages memory), (4) libuv (Event Loop, thread pool, async OS I/O abstraction).

**Q2. Is the libuv thread pool the same as `worker_threads`?**

**A.** No. The libuv thread pool (default 4 threads) is used internally by Node core APIs (fs, dns.lookup, crypto, zlib) and is NOT directly accessible from JS. `worker_threads` lets you spawn your own full OS threads, each with a separate V8 instance and Event Loop, for your own CPU-bound JS code.

**Q3. How does Node.js achieve cross-platform async I/O without separate code per OS?**

**A.** libuv abstracts the OS differences — it uses `epoll` on Linux, `kqueue` on macOS/BSD, and IOCP (I/O Completion Ports) on Windows internally, but exposes one unified API to Node.js, so Node core modules work identically everywhere.

**Q4. What is the role of C++ bindings in the architecture?**

**A.** They're the bridge between JS (running in V8) and native functionality (libuv, OS syscalls). Node core modules like `fs` are partly implemented in C++ for performance and OS access, exposed to JavaScript through V8's native binding API.

**Q5. Why is understanding this architecture important for production debugging?**

**A.** Because performance issues often trace to a specific layer — a slow endpoint might be Event Loop blocking (JS/V8 layer), thread pool saturation (libuv layer, fix with `UV_THREADPOOL_SIZE`), or OS-level socket limits (ulimit). Diagnosing correctly requires knowing which layer is responsible.

**Q. Tricky interview question**

```javascript
const crypto = require('crypto');
console.time('parallel-hashes');

for (let i = 0; i < 6; i++) {
  crypto.pbkdf2('x', 'salt', 100000, 64, 'sha512', () => {
    console.log(`Hash ${i} done at`, Date.now() - start);
  });
}
const start = Date.now();
```

**A.** With the default `UV_THREADPOOL_SIZE=4`, the first 4 `pbkdf2` calls start immediately in parallel across the 4 thread pool threads, but the 5th and 6th calls must WAIT until a thread frees up. So you'll see 4 callbacks finish around roughly the same time, then the remaining 2 finish later, in two more waves (if work takes similar time). Increasing `UV_THREADPOOL_SIZE` (e.g., `process.env.UV_THREADPOOL_SIZE = 8` set before any libuv call) would let more run truly in parallel.

## [06. Single Threaded — What it Means](../01-basics/06-single-threaded-what-it-means.md)

**Q1. If Node.js is single-threaded, how does it handle thousands of concurrent connections?**

**A.** The single thread doesn't block on I/O — it delegates I/O to libuv (OS async mechanisms or thread pool) and moves on to handle other requests, picking up results via the Event Loop when ready. Concurrency comes from never waiting, not from parallel execution of JS.

**Q2. Can race conditions happen in single-threaded Node.js code?**

**A.** Yes — not from true parallel memory access, but from interleaving: when an `async` function awaits, another callback can run and modify shared state before the first one resumes, causing "lost update" bugs (classic read-modify-write race across an await boundary).

**Q3. What does "blocking the Event Loop" mean and why is it bad?**

**A.** It means running long synchronous code on the main thread, preventing the Event Loop from processing any other callbacks (other requests, timers, I/O results) until it finishes — since there's only one thread, EVERYTHING else waits, causing latency spikes for all users.

**Q4. How can you achieve true parallelism in Node.js for CPU-heavy work?**

**A.** Use `worker_threads` to spawn separate OS threads, each with its own V8 instance and Event Loop, communicating via message passing (`postMessage`) or shared memory (`SharedArrayBuffer`). Alternatively, scale horizontally with the `cluster` module or multiple processes behind a load balancer.

**Q5. Does "single-threaded" apply to the entire Node.js process, including native modules?**

**A.** No — it applies to your JavaScript execution context. libuv's thread pool (4 threads by default) runs native C/C++ code for fs/dns/crypto/zlib, and native addons (N-API modules) can spawn their own threads. "Single-threaded" specifically describes where your JS callbacks run.

**Q. Tricky interview question**

```javascript
let value = 0;

async function increment() {
  const current = value;
  await Promise.resolve(); // yields control — another "increment" could interleave HERE
  value = current + 1;
}

Promise.all([increment(), increment(), increment()]).then(() => {
  console.log(value); // what does this print?
});
```

**A.** It prints `1`, not `3`. Even though Node.js is single-threaded, `await` yields control back to the Event Loop. All three `increment()` calls read `current = value` as `0` BEFORE any of them resumes to write `value = current + 1`. So all three end up writing `1`, overwriting each other — a classic "lost update" race condition that CAN happen in single-threaded async JS, because interleaving (not true parallelism) is still enough to cause it.

## [07. Non-Blocking I/O](../01-basics/07-non-blocking-io.md)

**Q1. What is the difference between blocking and non-blocking I/O?**

**A.** Blocking I/O: execution thread waits until the I/O operation completes — the thread is "blocked," doing nothing useful. `fs.readFileSync` is blocking. Non-blocking I/O: thread initiates the I/O operation, registers a callback, and immediately continues. libuv handles the actual I/O in background. When complete, the callback is queued. `fs.readFile(path, callback)` and `await fs.promises.readFile(path)` are non-blocking. Critical difference: with 1000 concurrent requests, blocking needs 1000 threads (1GB RAM); non-blocking handles all 1000 on 1 thread (~50MB RAM).

**Q2. What is the `UV_THREADPOOL_SIZE` environment variable?**

**A.** libuv's default thread pool is 4 threads. These handle: file I/O, DNS lookups, `crypto` module (bcrypt, hash), zlib compression. For apps with many concurrent heavy operations (many file reads, many bcrypt hashes, many DNS lookups), 4 threads can become a bottleneck. `UV_THREADPOOL_SIZE=16 node server.js` increases the pool. Max useful size ≈ number of CPU cores (more threads than cores = more context switching, not more throughput). Default of 4 is fine for most web APIs.

**Q3. When should you use `Promise.all` vs sequential `await`?**

**A.** Use `Promise.all` when operations are **independent** (don't depend on each other's results). All operations start simultaneously — total time = time of slowest operation. Use sequential `await` when operations **depend on each other**: `const user = await findUser(id)` → then `const orders = await findOrders(user.id)` (need user.id first). Also use sequential when you want to fail fast without starting subsequent operations. Use `Promise.allSettled` when you want all results even if some fail.

**Q4. What are Node.js Streams and how do they relate to non-blocking I/O?**

**A.** Streams are an abstraction for consuming/producing data in chunks (non-blocking, chunk by chunk) instead of loading everything into memory at once. Types: Readable (fs.createReadStream), Writable (fs.createWriteStream), Transform (zlib.createGzip). Key benefit: reading a 10GB file with `readFile` loads 10GB into RAM; `createReadStream` pipes 64KB chunks at a time — constant ~64KB RAM usage. Streams are inherently non-blocking: they emit `data` events as chunks arrive, and the Event Loop stays free between chunks. Express `res` object is a Writable stream — `stream.pipe(res)` is very efficient for file downloads.

**Q5. How do you detect if your Node.js app is blocking the Event Loop?**

**A.** Tools: (1) `clinic doctor` / `clinic flame` (npm clinic) — starts server, runs load test, shows flame graph of where time is spent. (2) `--prof` flag: `node --prof server.js` generates V8 profiling log. (3) `event-loop-lag` npm package — measures how many ms the Event Loop is delayed responding to a timer (anything >50ms is concerning). (4) `perf_hooks` built-in: `const { performance } = require('perf_hooks')`. Signs of blocking: response times suddenly very high under load, `event-loop-lag` > 50ms, flamegraph shows wide synchronous blocks.

**Q. Tricky interview question**

**Q: If Node.js is single-threaded, how does `fs.readFile` not block?**

**A.** `fs.readFile` delegates the actual file I/O to **libuv's thread pool** (4 threads by default). Here's the exact flow: (1) Your JS code calls `fs.readFile(path, callback)`. (2) Node.js hands this to libuv. (3) libuv assigns it to one of its 4 worker threads. (4) That thread does the actual OS-level blocking file read — but it's a libuv thread, NOT the Event Loop (JS) thread. (5) When the read completes, libuv puts the callback in the Event Loop's queue. (6) Event Loop (JS thread), when free, picks up the callback and executes it. So: your JS thread never blocks — the blocking happens in libuv's thread pool invisibly.

## [08. Blocking vs Non-Blocking Code](../01-basics/08-blocking-vs-non-blocking-code.md)

**Q1. What makes a function "blocking" in Node.js?**

**A.** A function is blocking if it performs its work synchronously on the main thread, occupying the single JS thread until the entire operation completes — e.g., `fs.readFileSync`, a CPU-heavy loop, or `JSON.parse` on a massive string.

**Q2. Is `await` blocking?**

**A.** No, not the thread. `await` pauses only the current `async` function until its Promise settles; the Event Loop is free to run other code (other requests, timers, callbacks) during that wait. It "feels" synchronous in your code's structure but is non-blocking at the thread level.

**Q3. Name Node.js APIs that come in both blocking and non-blocking variants.**

**A.** `fs.readFileSync` vs `fs.readFile`/`fs.promises.readFile`, `crypto.pbkdf2Sync` vs `crypto.pbkdf2`, `zlib.gzipSync` vs `zlib.gzip`. The `Sync` suffix is Node's convention for the blocking version.

**Q4. Why is `JSON.parse` considered a blocking operation even though it's "just parsing"?**

**A.** Because it runs entirely synchronously on the main thread — for small payloads this is negligible, but for very large JSON strings (megabytes), parsing can take enough time to noticeably stall the Event Loop for all concurrent requests.

**Q5. How do you detect if your Node.js app is blocking the Event Loop in production?**

**A.** Monitor Event Loop lag/delay with tools like `perf_hooks.monitorEventLoopDelay()`, APM tools (New Relic, Datadog), or the `clinic`/`0x` profilers; a healthy app should show sub-millisecond to low-millisecond Event Loop lag under load.

**Q. Tricky interview question**

```javascript
console.log('Start');

setTimeout(() => console.log('Timeout'), 0);

for (let i = 0; i < 3_000_000_000; i++) {} // heavy sync loop

console.log('End');
```

**A.** Output is `Start`, then a LONG pause (during the loop), then `End`, then finally `Timeout`. Even though `setTimeout` was scheduled with `0` delay, it's non-blocking — it just registers a callback. But the heavy `for` loop is blocking synchronous code; it must finish completely before the Event Loop gets a chance to process the timer callback, no matter how small the requested delay was.

## [09. Synchronous vs Asynchronous in Node](../01-basics/09-synchronous-vs-asynchronous-in-node.md)

**Q1. What problem did "callback hell" cause, and how did Promises fix it?**

**A.** Callback hell is deeply nested, hard-to-read code from chaining multiple async steps via nested callbacks. Promises fixed it by allowing flat `.then()` chaining and centralized `.catch()` error handling instead of nested callback-inside-callback-inside-callback.

**Q2. What's the difference between `Promise.all` and `Promise.allSettled`?**

**A.** `Promise.all` rejects immediately if ANY promise rejects (fails fast, loses other results). `Promise.allSettled` always waits for all promises and returns an array of `{status, value|reason}` for each — useful when you want results even if some fail.

**Q3. Can you have synchronous code inside an `async` function?**

**A.** Yes — any code without `await` inside an `async` function runs synchronously, in order, just like normal. Only `await` points introduce actual yielding back to the Event Loop.

**Q4. What happens if you don't handle a rejected Promise?**

**A.** It becomes an "unhandled promise rejection." In modern Node.js (v15+), this causes the process to crash (exit) by default, rather than just logging a warning — making error handling (`.catch()` or `try/catch` with `await`) mandatory in production code.

**Q5. Is `async/await` faster than Promises or callbacks?**

**A.** No — it has identical runtime performance since it compiles down to the same Promise-based mechanism; it's purely a readability/maintainability improvement, not a performance one.

**Q. Tricky interview question**

```javascript
async function getValue() {
  return 42;
}

const result = getValue();
console.log(result);
```

**A.** It prints `Promise { 42 }` (a resolved Promise object), NOT `42`. Every `async function` ALWAYS returns a Promise, even if the body returns a plain value — JavaScript automatically wraps it. To get `42`, you must either `await getValue()` inside another async function, or use `getValue().then(value => console.log(value))`.

## [10. Node.js Use Cases](../01-basics/10-nodejs-use-cases.md)

**Q1. Why is Node.js popular for microservices?**

**A.** Fast startup time (good for scaling/restarting containers), small memory footprint per instance, non-blocking I/O suits service-to-service network calls, and the huge npm ecosystem speeds up development of small, focused services.

**Q2. Is Node.js a good choice for a machine learning inference service?**

**A.** Generally no for the core model inference (CPU/GPU-bound, better served by Python with optimized C libraries, or dedicated inference servers) — but Node.js can be a great choice for the API/orchestration layer AROUND the ML service (handling requests, calling the inference service, aggregating results).

**Q3. What makes Node.js good for real-time applications?**

**A.** Its event-driven, non-blocking model naturally handles many concurrent, long-lived, mostly-idle connections (WebSockets) efficiently — each connection consumes little memory/CPU when idle, and events (new message, location update) are processed quickly without per-connection threads.

**Q4. Give an example of a BAD Node.js use case.**

**A.** A service doing heavy server-side image/video transcoding, large-scale data science computation, or cryptographic mining directly in request handlers — these are CPU-bound and would block Node's single thread, better suited to Go, Java, Python (with C extensions), or dedicated worker processes.

**Q5. Why do companies use Node.js for the "BFF" (Backend for Frontend) pattern?**

**A.** BFFs primarily aggregate and reshape data from multiple backend microservices for a specific frontend's needs — this is I/O-bound (lots of parallel network calls, little computation), exactly matching Node's strength, and using JavaScript end-to-end simplifies the team's skillset.

**Q. Tricky interview question**

**Q: Netflix famously adopted Node.js for their UI (not their video encoding). Why?**

**A.** Netflix's UI layer (API gateway/BFF) is I/O-bound — it aggregates data from many backend services to render the homepage. Node.js cut their startup time from ~40 minutes to under 1 minute and simplified their stack (same language front and back). However, Netflix's actual video ENCODING pipeline (CPU-intensive) uses other technologies (like Java/C++ based systems), because that workload doesn't match Node's I/O-bound strengths. This distinction — using Node for the orchestration/API layer, not the CPU-heavy core — is a key interview insight.

## [11. When NOT to Use Node.js](../01-basics/11-when-not-to-use-nodejs.md)

**Q1. Why is Node.js a poor choice for scientific computing (e.g., matrix multiplication at scale)?**

**A.** JavaScript lacks the mature, highly optimized numeric libraries that Python (NumPy/SciPy, backed by C/Fortran) or specialized tools (MATLAB, Julia) have, and sustained CPU-heavy loops block Node's single JS thread, with no built-in multi-core parallelism for raw computation.

**Q2. What's the risk of using Node.js for a service that does heavy synchronous encryption on every request?**

**A.** Operations like `crypto.pbkdf2Sync` or large synchronous hashing block the Event Loop, meaning ALL concurrent requests stall during each encryption operation — under load, this causes cascading latency across unrelated endpoints, not just the encryption one.

**Q3. Can Node.js use multiple CPU cores at all?**

**A.** Yes, but not automatically for a single piece of JS logic — via the `cluster` module (multiple worker processes sharing a port) or `worker_threads` (multiple threads within one process) you can utilize multiple cores, but this requires deliberate architecture, unlike runtimes with native OS-level threading built into their standard execution model.

**Q4. Would you use Node.js to build a real-time multiplayer game server with complex physics simulation?**

**A.** It depends — Node.js can handle the networking/matchmaking/state-sync (I/O-bound) well, but if the physics simulation is complex and CPU-heavy, that logic is often better in a language like C++ or Rust (sometimes compiled to WebAssembly and run inside Node, or as a separate service) to avoid blocking the game loop's responsiveness.

**Q5. What's a practical rule of thumb for deciding "Node.js or not"?**

**A.** Profile the dominant per-request cost. If it's mostly waiting on network/disk (I/O-bound), Node.js is an excellent fit. If it's mostly computing (CPU-bound) for a non-trivial duration on every request, either pick a different core runtime for that workload or isolate it into worker_threads/separate services so it doesn't compromise your Node.js API's responsiveness.

**Q. Tricky interview question**

**Q: A company builds their video transcoding SaaS entirely in Node.js, running FFmpeg commands via `child_process.exec` for each video. Is this a bad Node.js use case?**

**A.** Not necessarily bad — because the actual CPU-heavy transcoding happens in FFmpeg, a SEPARATE native process spawned via `child_process`, not inside Node's own JS thread. Node.js here is just the ORCHESTRATOR (accepting requests, managing job queues, spawning/monitoring FFmpeg processes, tracking progress) — which is an I/O-bound coordination task Node handles well. This is a common, valid pattern: use Node for orchestration, delegate true CPU work to specialized native tools or processes.

## [12. Node.js Versions (LTS vs Current)](../01-basics/12-nodejs-versions-lts-vs-current.md)

**Q1. What does LTS stand for and why does it matter?**

**A.** Long Term Support — it means that version will receive bug fixes and security patches for an extended period (~30 months total across Active + Maintenance phases), making it safe and predictable for production use, unlike Current releases.

**Q2. How often does Node.js release a new major version?**

**A.** Every 6 months — April and October each year, following a predictable, documented release cadence.

**Q3. What's the difference between "Active LTS" and "Maintenance LTS"?**

**A.** Active LTS (~12 months) still receives new backported features plus fixes/patches. Maintenance LTS (~18 months after that) only receives critical bug fixes and security patches — no new features — signaling it's time to plan an upgrade.

**Q4. How can you check if your current Node.js version is still supported?**

**A.** Check the official Node.js release schedule at nodejs.org, or run `node --version` and compare against the documented EOL dates; tools/libraries like `semver` can programmatically validate version ranges in CI/CD pipelines.

**Q5. Why shouldn't a company run a Current (non-LTS) release in production?**

**A.** Current releases have a much shorter total support window (6 months before EOL, since they never become LTS if odd-numbered), may contain less-battle-tested features, and risk breaking changes landing without the stability guarantees LTS provides.

**Q. Tricky interview question**

**Q: A team is starting a new production project today. Should they use the newest Node.js version released last month, or an older one?**

**A.** It depends on WHICH kind of "newest." If the newest release is an odd-numbered Current version (e.g., 23), avoid it for production — it will reach end-of-life without ever becoming LTS. If an even-numbered version just became Active LTS (e.g., 22), that IS the right production choice — newest AND most supported. The key interview insight: "newest" and "most stable/supported" are not always the same release in Node.js's schedule.

## [13. NVM — Node Version Manager](../01-basics/13-nvm-node-version-manager.md)

**Q1. What problem does nvm solve that a system package manager (apt/brew) doesn't?**

**A.** System package managers typically install ONE global Node.js version, requiring `sudo` to change, and make switching between projects needing different versions cumbersome. nvm installs versions per-user, side-by-side, switchable instantly without elevated permissions.

**Q2. What is a `.nvmrc` file used for?**

**A.** It's a plain text file in a project's root containing the required Node.js version (e.g., `20.11.0`). Running `nvm use` with no arguments inside that directory reads the file and switches to that version automatically — useful for team-wide consistency.

**Q3. Does `nvm use` change the Node version permanently?**

**A.** No — it only affects the CURRENT shell session's `PATH`. To make a version persist across new terminal sessions, you set it as the default with `nvm alias default <version>`, or rely on `.nvmrc` + shell hooks for automatic per-directory switching.

**Q4. What's the difference between nvm and tools like `n`, `fnm`, or Volta?**

**A.** They solve the same core problem (multiple Node version management) with different implementations — `fnm` and Volta are written in Rust and are notably faster at version switching than nvm's shell-script-based approach; Volta also manages per-project package manager versions (npm/yarn/pnpm) and auto-switches without manual commands.

**Q5. Can you use nvm in a CI/CD pipeline or production server?**

**A.** It's common in CI (to match the exact Node version from `.nvmrc`), but production deployments more often use Docker images pinned to a specific Node version (`FROM node:20-alpine`) directly, rather than invoking nvm inside the container, for simplicity and smaller image size.

**Q. Tricky interview question**

**Q: You run `npm install -g pm2` while on Node 18 via nvm. Later you `nvm use 20` and try `pm2 --version` — it fails with "command not found." Why?**

**A.** nvm installs each Node.js version with its OWN isolated `node_modules` and global package directory under `~/.nvm/versions/node/v18.x.x/lib/node_modules/`. Global packages are NOT shared across nvm-managed versions — each version has its own global package set. You must reinstall global tools (`npm install -g pm2`) separately under each Node version you plan to use them with, or rely on `npx` to avoid needing global installs at all.

## [14. npm vs yarn vs pnpm](../01-basics/14-npm-vs-yarn-vs-pnpm.md)

**Q1. What is a lockfile and why does every package manager generate one?**

**A.** A lockfile (`package-lock.json`, `yarn.lock`, `pnpm-lock.yaml`) records the EXACT resolved version of every dependency and sub-dependency, ensuring that `npm/yarn/pnpm install` produces an identical `node_modules` tree on every machine and in CI — without it, semver ranges (`^1.2.3`) could resolve to different versions over time.

**Q2. What is pnpm's main architectural advantage over npm/yarn?**

**A.** A single, global, content-addressable package store shared across ALL projects on your machine, linked into each project via symlinks/hard links — this saves significant disk space and speeds up installs when you work with multiple projects sharing common dependencies.

**Q3. What are "phantom dependencies" and which package manager best prevents them?**

**A.** Phantom dependencies occur when your code imports a package that works only because it was hoisted into `node_modules` by SOME OTHER dependency, without you declaring it yourself — a silent, fragile bug. pnpm's strict, non-flat `node_modules` structure prevents this by not exposing undeclared packages.

**Q4. What is Corepack and how does it relate to package manager choice?**

**A.** Corepack (bundled with Node.js 16.9+) lets a project pin its required package manager AND version via the `"packageManager"` field in `package.json` (e.g., `"packageManager": "pnpm@8.15.0"`); when enabled, it automatically uses the correct tool/version, preventing teammates from accidentally using a different manager.

**Q5. Can you mix npm, yarn, and pnpm lockfiles in the same project?**

**A.** No — you should pick exactly one and commit only its lockfile. Each tool resolves and structures dependencies slightly differently; having multiple lockfiles present leads to inconsistent `node_modules` states and hard-to-debug version mismatches between teammates/environments.

**Q. Tricky interview question**

**Q: Your project uses pnpm, but `require('some-package')` works even though it's not in your `package.json` dependencies, only a transitive dependency's dependency. In npm/yarn this "just works," but in pnpm it throws "Cannot find module." Why?**

**A.** pnpm deliberately creates a STRICT `node_modules` structure using symlinks — only packages you've explicitly declared in your own `package.json` are placed at the top level where `require()` can find them directly. Transitive dependencies are nested and not directly accessible, unlike npm/yarn's traditional flat hoisting which exposes everything to everyone ("phantom dependencies"). This is pnpm's INTENTIONAL design — it catches undeclared dependency usage that would otherwise be a silent, fragile bug waiting to break when the dependency tree shifts.

## [15. package.json — Complete Guide](../01-basics/15-package.json-complete-guide.md)

**Q1. What's the difference between `dependencies` and `devDependencies`?**

**A.** `dependencies` are required at runtime in production (e.g., `express`); `devDependencies` are only needed during development/testing/building (e.g., `jest`, `eslint`, `webpack`) and are typically excluded from production installs via `npm ci --omit=dev` or `NODE_ENV=production`.

**Q2. What does the `main` field do, and how does `exports` differ from it?**

**A.** `main` specifies the default entry file loaded when someone does `require('your-package')`. `exports` (newer, more powerful) can define MULTIPLE named entry points and restrict which internal files are importable from outside, giving package authors explicit control over their public API surface.

**Q3. What happens if you don't specify `"type"` in package.json?**

**A.** Node.js defaults to `"commonjs"` — `.js` files use `require()`/`module.exports`. Setting `"type": "module"` switches ALL `.js` files in that package to ES Module syntax (`import`/`export`) by default; you can override per-file using `.cjs`/`.mjs` extensions regardless of the `type` setting.

**Q4. Why is the `scripts` field important for team collaboration?**

**A.** It standardizes how to run common tasks (`start`, `test`, `build`, `lint`) across the whole team and CI/CD pipelines — anyone can run `npm run test` without needing to know or remember the underlying tool/command, and CI configs stay simple and portable.

**Q5. What is `npm ci` and how does it differ from `npm install` in relation to package.json/lockfile?**

**A.** `npm ci` installs EXACTLY what's in `package-lock.json`, deleting `node_modules` first, and FAILS if `package.json` and the lockfile are out of sync — it's faster and stricter, designed for CI/CD and reproducible production builds, whereas `npm install` may update the lockfile if versions have drifted.

**Q. Tricky interview question**

```javascript
// package.json has: "main": "index.js"
// but there's no index.js file in the project root, only "src/app.js"

const myLib = require('my-local-package'); // installed via `npm link` or file: path
```

**A.** If `main` points to a non-existent file and no `exports` field exists, Node.js will throw `MODULE_NOT_FOUND` when something tries to `require()` that package as a whole. The `main` field must point to an actual file that serves as the package's public entry point — this is a very common real-world bug when publishing/linking local packages where the entry file was moved or renamed without updating `package.json`.

## [16. package-lock.json — Why Important](../01-basics/16-package-lock.json-why-important.md)

**Q1. What's the difference between `npm install` and `npm ci`?**

**A.** `npm install` resolves and MAY update the lockfile if `package.json` has changed or ranges allow newer versions; it's forgiving and good for local development. `npm ci` requires an existing, in-sync lockfile, deletes `node_modules` first, and installs EXACTLY what's pinned — failing fast if anything is inconsistent; it's designed for CI/CD and production reproducibility.

**Q2. Does `package-lock.json` affect published npm packages?**

**A.** No — when you `npm publish` a package, the lockfile is NOT included in the published tarball; it only affects YOUR local development/CI reproducibility. Consumers of your package resolve YOUR package's dependencies according to THEIR OWN lockfile/resolution process.

**Q3. What are integrity hashes in `package-lock.json` for?**

**A.** Each package entry includes a cryptographic hash (e.g., `sha512-...`) of its exact tarball content. When installing, npm verifies the downloaded package matches this hash — protecting against corrupted downloads or (in theory) supply-chain tampering where a package's published content changes unexpectedly.

**Q4. If you delete `package-lock.json` and run `npm install` again, what happens?**

**A.** npm re-resolves the ENTIRE dependency tree from scratch based purely on the semver ranges in `package.json`, potentially picking up newer compatible versions of some packages than were previously locked — and generates a brand new lockfile. This can silently introduce behavior changes if any updated dependency has a bug or breaking change within its semver range.

**Q5. Why must `package-lock.json` always be committed to version control?**

**A.** It's the only artifact guaranteeing that every developer and every CI/deployment run gets the EXACT same dependency tree. Omitting it reintroduces the "non-deterministic install" problem the lockfile exists to solve, leading to subtle environment-specific bugs.

**Q. Tricky interview question**

**Q: Two developers both run `npm install` on the exact same `package.json` (with `"express": "^4.18.0"`), one week apart. Developer A gets `express@4.18.0`, Developer B gets `express@4.19.2`. Why, and how would `package-lock.json` have prevented this?**

**A.** The `^4.18.0` range allows any version `>=4.18.0 <5.0.0`. If a new compatible version (4.19.2) was published to npm between the two installs, and NEITHER developer had a `package-lock.json` committed (or it was gitignored/out of sync), `npm install` re-resolves the range fresh each time, picking up the newest matching version — causing drift. If `package-lock.json` had been committed after Developer A's first install, Developer B's `npm install` would read the lockfile and install the EXACT SAME `4.18.0`, regardless of newer releases.

## [17. node_modules — How it Works](../01-basics/17-nodemodules-how-it-works.md)

**Q1. What is Node's module resolution algorithm, in brief?**

**A.** For a non-core, non-relative `require('pkg')`, Node starts at the current file's directory, checks `./node_modules/pkg`, and if not found, moves up one directory level and repeats, continuing until it reaches the filesystem root or finds the package; built-in modules (`fs`, `http`) and relative/absolute paths (`./foo`, `/abs/path`) skip this algorithm entirely.

**Q2. Why can `node_modules` sometimes contain multiple copies of the same package?**

**A.** When different parts of the dependency tree require incompatible version ranges of the same package, npm/yarn nest separate copies inside each dependency's own `node_modules` to satisfy conflicting requirements, since a flat structure can only hold ONE version at the top level.

**Q3. Why shouldn't `node_modules` be committed to version control?**

**A.** It can be enormous (hundreds of MB to GBs), is fully reproducible from `package.json` + `package-lock.json` via `npm ci`, contains platform-specific compiled binaries (for native modules) that won't necessarily work across different OS/architectures, and would cause constant, noisy diffs/merge conflicts.

**Q4. What's inside the `.bin` folder in `node_modules`?**

**A.** Symlinks (or shim scripts on Windows) to the executable entry points of CLI-providing packages (e.g., `jest`, `eslint`, `webpack`) — this is how `npm run <script>` and `npx <tool>` find and execute locally-installed command-line tools without needing them installed globally.

**Q5. How does pnpm's `node_modules` structure differ from npm/yarn's, and why?**

**A.** pnpm uses symlinks pointing into a single global content-addressable store (`~/.pnpm-store`) rather than physically copying/duplicating package files into each project's `node_modules`. This saves disk space and also enforces strict dependency isolation — a package can only `require()` what it explicitly declared, preventing "phantom dependency" bugs that flat hoisting allows.

**Q. Tricky interview question**

**Q: Your project has `node_modules/lodash` at version `4.17.21`. A dependency, `some-lib`, needs `lodash@^3.0.0` (incompatible with 4.x). Where does `some-lib`'s `require('lodash')` actually resolve to?**

**A.** It resolves to a NESTED copy at `node_modules/some-lib/node_modules/lodash` (version 3.x), NOT the top-level `node_modules/lodash` (version 4.x). This is exactly how npm/yarn handle version conflicts — when the top-level hoisted version doesn't satisfy a nested dependency's required range, npm installs a SEPARATE copy inside that dependency's own `node_modules` folder, so `require()`'s upward-walking algorithm finds the nested one FIRST (since it checks the closest `node_modules` folder before walking further up).

## [18. npm scripts](../01-basics/18-npm-scripts.md)

**Q1. What's the difference between `npm start` and `npm run start`?**

**A.** They're functionally identical — `start` (along with `test`, `stop`, `restart`) is one of a few script names npm allows running WITHOUT the `run` keyword as a historical convenience/convention; all other custom script names require `npm run <name>`.

**Q2. How do pre/post hooks work in npm scripts?**

**A.** For any script named `foo`, npm automatically runs a script named `prefoo` (if defined) immediately before, and `postfoo` (if defined) immediately after — without you needing to call them explicitly in `foo`'s own command.

**Q3. How do you pass command-line arguments through an npm script to the underlying tool?**

**A.** Use `--` to separate npm's own arguments from the ones meant for the script: `npm run test -- --watch` passes `--watch` to whatever `test` actually runs (e.g., `jest --watch`).

**Q4. Why does `node_modules/.bin` not need to be referenced explicitly inside scripts?**

**A.** npm automatically prepends `node_modules/.bin` (and parent directories' `.bin` folders, for monorepos) to the `PATH` environment variable when executing a script, so locally-installed CLI tools (`eslint`, `jest`, `webpack`) can be called by name directly.

**Q5. What's a practical way to run multiple npm scripts in parallel (e.g., a frontend and backend dev server together)?**

**A.** Use a package like `concurrently` or `npm-run-all`: `"dev": "concurrently \"npm run dev:client\" \"npm run dev:server\""` — plain `&` works on Unix shells but isn't cross-platform reliable, and doesn't aggregate output/exit codes as cleanly.

**Q. Tricky interview question**

```json
{
  "scripts": {
    "clean": "rm -rf dist",
    "build": "npm run clean && tsc",
    "prebuild": "echo 'Preparing build...'"
  }
}
```
**Q: Running `npm run build` — what is the FULL execution order?**

**A.** `prebuild` runs FIRST automatically (npm's hook convention: `pre<script>` always runs before `<script>`), printing "Preparing build...". THEN `build` itself runs, which explicitly calls `npm run clean` (deleting `dist`) before running `tsc`. So the order is: `prebuild` → `clean` (via build's own command) → `tsc` (via build's own command). Note there's no `postbuild` defined here, so nothing runs after. This hook-chaining behavior is a common interview trap because it's implicit, not visible in the `build` script's command string itself.

## [19. npx — What + Why](../01-basics/19-npx-what-and-why.md)

**Q1. What's the main difference between `npm install -g <pkg>` and `npx <pkg>`?**

**A.** `npm install -g` permanently installs the package system-wide, requiring manual updates and risking version drift across projects/machines. `npx` runs the package on-demand — using a local project copy if present, otherwise downloading (and optionally caching) it temporarily without a persistent global install.

**Q2. Does `npx` always hit the network?**

**A.** No — it first checks if the command is available as a local project dependency (`node_modules/.bin`), then checks its own cache (`~/.npm/_npx`) for a previously downloaded copy; it only hits the npm registry if neither exists, or if you force an update/specific version.

**Q3. Why is `npx` preferred for one-off scaffolding tools like `create-react-app`?**

**A.** Because you typically only run such a tool ONCE per project (to generate the initial boilerplate) — installing it globally would be wasteful and risks running a stale cached version; `npx` ensures you always get the version you specify (or latest) fresh, without permanent install clutter.

**Q4. How do you run a specific version of a package with npx?**

**A.** Append `@<version>` to the package name: `npx cowsay@1.5.0 "hello"` — this overrides any local or cached version and fetches/uses exactly that version.

**Q5. Is it safe to run arbitrary packages via `npx` without reviewing them first?**

**A.** Not entirely — `npx` will execute a package's code immediately upon running it, similar to any npm install's install scripts. Running unfamiliar or untrusted packages via `npx` carries the same supply-chain risk as installing them normally; always verify the package name/source, especially for scripts run in CI/CD or with elevated permissions.

**Q. Tricky interview question**

**Q: A project has `eslint@8.57.0` in `devDependencies`. A developer runs `npx eslint@9.0.0 src/` from inside that project. Which version actually runs — 8.57.0 or 9.0.0?**

**A.** `9.0.0` runs — because the developer EXPLICITLY specified a version (`eslint@9.0.0`) in the `npx` command itself. Explicit version specifiers always override the local `node_modules/.bin` lookup; `npx` will download (or use a cached copy of) that exact specified version instead of using the project's pinned devDependency. Without the `@9.0.0` suffix, running plain `npx eslint src/` would have used the LOCAL 8.57.0 version from `node_modules/.bin` since it exists there.

## [20. Semantic Versioning (^, ~, *)](../01-basics/20-semantic-versioning.md)

**Q1. What do the three numbers in a SemVer version (e.g., `2.5.1`) represent?**

**A.** MAJOR.MINOR.PATCH — MAJOR increments for breaking/incompatible API changes, MINOR increments for new backward-compatible functionality, PATCH increments for backward-compatible bug fixes.

**Q2. What's the difference between `^1.2.3` and `~1.2.3`?**

**A.** `^1.2.3` allows any version up to (but not including) the next MAJOR version (e.g., up to `<2.0.0`) — so MINOR and PATCH updates are both allowed. `~1.2.3` is stricter, allowing only PATCH-level updates within the same MINOR version (e.g., up to `<1.3.0`).

**Q3. Why does caret (`^`) behave differently for `0.x.y` versions?**

**A.** Because SemVer convention treats any `0.MAJOR.MINOR` version as potentially unstable/experimental — for these, caret only allows PATCH updates (treating MINOR as the "breaking-change-prone" digit), since a MINOR bump in a pre-1.0 package is more likely to include real breaking changes.

**Q4. How do you lock a dependency to an EXACT version with no auto-updates at all?**

**A.** Omit the range symbol entirely in `package.json` (e.g., `"pkg": "4.18.2"`), or install with `npm install pkg --save-exact` — npm will never auto-upgrade it, even across patch releases, without an explicit manual bump.

**Q5. Is SemVer enforced by npm, or is it just a convention package authors follow?**

**A.** It's a convention, not an enforced rule. npm's tooling (version ranges, `npm update`) assumes authors follow SemVer correctly, but nothing technically prevents a package from publishing a breaking change under a MINOR or PATCH bump — which is why lockfiles, CI test suites, and careful changelog review remain essential even with "safe" version ranges.

**Q. Tricky interview question**

**Q: `package.json` has `"some-lib": "^0.4.2"`. A new version `0.5.0` is published. Does `npm install` pick it up automatically?**

**A.** NO. For `0.x` versions, npm's caret behaves specially: since the MAJOR version is `0` (meaning "unstable/pre-release" by SemVer convention), caret treats the MINOR digit as the significant one — `^0.4.2` only allows `0.4.x` patch updates (e.g., `0.4.3`, `0.4.9`), NOT `0.5.0`. This differs from `^4.2.0`, where caret allows `4.x.x` freely. This 0.x caret behavior is a classic SemVer interview trap.

## [21. Global vs Local Packages](../01-basics/21-global-vs-local-packages.md)

**Q1. Can `require()` load a globally-installed package directly?**

**A.** Not by default — Node's module resolution algorithm for `require()` only walks up through `node_modules` folders relative to the current file's directory; it does not automatically check the global npm installation directory unless you explicitly configure `NODE_PATH` to include it (rare and discouraged).

**Q2. What kinds of packages make sense to install globally?**

**A.** Standalone CLI tools used across many unrelated projects, independent of any single project's dependency tree — e.g., `npm` itself, `pm2` (production process manager), or editor/IDE tooling helpers. Any package your CODE actually imports (`require`/`import`) should be local.

**Q3. Why is it increasingly recommended to avoid global installs even for CLI tools?**

**A.** Global installs create a SINGLE shared version across all projects on your machine — if Project A needs `typescript@4.x` behavior and Project B needs `typescript@5.x`, a single global install can't satisfy both; local devDependencies + `npx` solve this by pinning per-project versions.

**Q4. Where does npm store globally-installed packages?**

**A.** In a system-wide location reported by `npm root -g` — commonly `/usr/local/lib/node_modules` on macOS/Linux (or wherever Node itself is installed, e.g., under nvm's version folder) and `%AppData%\npm\node_modules` on Windows.

**Q5. What command lists all currently installed global packages?**

**A.** `npm list -g --depth=0` — the `--depth=0` flag avoids recursively listing each global package's own nested dependencies, showing just the top-level globally installed tools.

**Q. Tricky interview question**

**Q: You run `npm install -g typescript` and then, inside a project with NO local typescript installed, you run `tsc --init`. It works. But your teammate's CI build runs `npx tsc --init` inside the same project and FAILS with "command not found" after checking local `node_modules/.bin` and not finding it cached either. Why the difference?**

**A.** Your `tsc` command worked because `-g` installed it into your system `PATH` directly — `tsc` is found as a global binary, independent of the project. Your teammate's `npx tsc` behaves differently: it checks the LOCAL project's `node_modules/.bin` first (not found, since typescript isn't a local dependency), then its OWN npx cache (likely empty in a fresh CI environment), and only THEN would attempt to download from the registry — if CI has no network access or the download step wasn't configured correctly, it fails. The fix: add `typescript` as a `devDependency` in `package.json` so it's available locally and reproducibly for everyone, including CI, rather than relying on anyone's global install.

## [22. Creating + Publishing npm Package](../01-basics/22-creating-and-publishing-npm-package.md)

**Q1. What's the difference between a scoped package (`@org/name`) and an unscoped one?**

**A.** Scoped packages are namespaced under an organization/user (`@myorg/my-package`), avoiding naming collisions on the public registry and allowing grouped private packages (private by default unless `--access public` is specified); unscoped packages (`my-package`) share one global namespace and must have a globally unique name.

**Q2. Can you republish or overwrite an already-published version?**

**A.** No — npm enforces immutability per version; once `1.0.0` is published, you cannot publish different code under that exact version number again. You must publish a NEW version number (patch/minor/major bump) for any change, even a tiny fix.

**Q3. What does the `files` field in `package.json` control?**

**A.** It's a whitelist of exactly which files/folders get included when the package is packed/published (via `npm pack` or `npm publish`) — anything not matching is excluded, protecting against accidentally publishing tests, secrets, or build artifacts. `.npmignore` works as a blacklist alternative/complement.

**Q4. What is the purpose of the `prepublishOnly` script?**

**A.** It's an npm lifecycle hook that runs automatically right before `npm publish` executes (and NOT during `npm install`, unlike the older/deprecated `prepublish` hook) — commonly used to run tests, linting, or build steps to ensure only validated code gets published.

**Q5. How do companies publish INTERNAL, non-public npm packages?**

**A.** By pointing npm at a private registry (self-hosted like Verdaccio/Artifactory, or managed like GitHub Packages/npm Enterprise) via a project or user-level `.npmrc` file specifying a custom `registry` URL and auth token, while using the exact same `npm publish`/`npm install` commands as the public registry.

**Q. Tricky interview question**

**Q: You publish `my-package@1.0.0`, then immediately realize you published broken code. You fix it and try `npm publish` again without bumping the version. What happens, and why is this actually a GOOD safety feature?**

**A.** `npm publish` fails with an error ("cannot publish over previously published version"). npm registry versions are IMMUTABLE by design once published — you can `npm unpublish` within a short window (72 hours, with restrictions, and it's discouraged since others may have already installed it), but you cannot silently overwrite a version. This is intentional: if overwriting were allowed, anyone who already installed `1.0.0` could get DIFFERENT code later without any version change, breaking reproducibility guarantees for the entire ecosystem (the same guarantee `package-lock.json` depends on). The correct fix is always to bump to `1.0.1` and publish that.

## [23. CommonJS (require/module.exports)](../01-basics/23-commonjs-require-module.exports.md)

**Q1. What's the difference between `exports` and `module.exports`?**

**A.** `exports` is a variable that initially points to the same object as `module.exports`. `require()` always returns `module.exports`, not `exports`. If you do `exports.foo = 1`, it mutates the shared object — visible via require. But if you do `exports = { foo: 1 }`, you rebind the local `exports` variable to a NEW object, while `module.exports` still points to the old one — so `require()` won't see `foo`. Safe rule: always assign to `module.exports` directly, use `exports.x =` only for adding properties.

**Q2. Is `require()` synchronous or asynchronous?**

**A.** Synchronous. `require()` blocks execution until the target file is fully read, compiled, and executed. This is why CommonJS is well suited to server-side Node (file reads are fast, local disk) but considered problematic for browsers (network loads would block the UI) — which is one reason ES Modules support async loading (`import()`).

**Q3. What does Node do on the first vs. second `require()` call for the same file?**

**A.** First call: Node resolves the path, reads the file, wraps it in the module function, executes it top-to-bottom, and stores the resulting `module.exports` in `require.cache` keyed by absolute file path. Second call (anywhere in the app): Node checks the cache, finds the entry, and returns the cached `module.exports` immediately — the file's code does NOT run again. This is why top-level `console.log` in a module only prints once no matter how many files require it.

**Q4. How does Node resolve `require('lodash')` vs `require('./utils')`?**

**A.** For bare names (no `./`, `../`, `/`), Node looks for a `node_modules` folder in the current directory, then walks up parent directories until found (or throws `MODULE_NOT_FOUND`) — checking `package.json` "main" field or `index.js`. For relative/absolute paths, Node resolves directly against the current file's directory, trying exact file, then `.js`/`.json`/`.node` extensions, then `index.js` if it's a directory. Core modules (`fs`, `path`, `http`) are checked first and bypass file-system lookup entirely.

**Q5. Can you clear the require cache? Why would you?**

**A.** Yes — `delete require.cache[require.resolve('./file')]` removes the cached entry, so the next `require()` re-executes the file fresh. Used in hot-reloading dev tools (like `nodemon` doesn't need this since it restarts the process, but custom plugin systems or CLI tools that reload config files at runtime do). Caution: stale references held by other modules won't automatically update — only new `require()` calls get the fresh module.

**Q. Tricky interview question**

```javascript
// counter.js
let count = 0;
module.exports = {
  increment: () => ++count,
  getCount: () => count,
};

// main.js
const counterA = require('./counter');
const counterB = require('./counter');

counterA.increment();
counterA.increment();
console.log(counterB.getCount()); // ?
```

**A.** `2`**. Because Node **caches** modules by resolved file path — `require('./counter')` in `counterA` and `counterB` both return the exact same cached object (same `count` closure). There's only one `counter.js` instance running in the whole process, so mutations through `counterA` are visible through `counterB`. This is the basis of Node's "singleton module" pattern.

## [24. ES Modules (import/export) in Node](../01-basics/24-es-modules-import-export-in-node.md)

**Q1. How do you enable ES Modules in a Node.js project?**

**A.** Two ways: (1) Add `"type": "module"` to the project's `package.json` — all `.js` files in that package are then treated as ESM. (2) Name individual files with the `.mjs` extension regardless of `package.json` settings — this always runs as ESM. Conversely, `.cjs` always forces CommonJS even inside a `"type": "module"` package, useful for mixed codebases during migration.

**Q2. What are the two types of exports in ESM — named vs. default?**

**A.** Named exports** (`export const x = 5`) can have multiple per file, imported with matching names in curly braces: `import { x } from './file.js'`. **Default export** (`export default function() {}`) is at most one per file, imported without braces and any local name: `import myFunc from './file.js'`. You can combine both in one file; a module can have many named exports plus one default export.

**Q3. Why can't CommonJS `require()` an ES Module directly?**

**A.** Because ESM loading is inherently asynchronous (the module graph is resolved before any execution), while `require()` is synchronous. Node cannot block synchronously to resolve an async module graph. The workaround is dynamic `import()`, which returns a Promise and must be awaited — meaning the consuming CommonJS code must be inside an `async` function.

**Q4. What does "live binding" mean in ES Modules, and how is it different from CommonJS?**

**A.** In ESM, an imported name is a direct reference to the exporting module's binding — if the exporter changes the value later, every importer sees the updated value automatically (shown in the tricky question above). In CommonJS, `module.exports` is a plain object — once destructured/accessed, you typically get the value AT THAT TIME; if the module later reassigns `module.exports.x`, old references in consumers that destructured it earlier won't auto-update (though accessing via the object reference, e.g., `config.x`, would reflect updates since objects are passed by reference).

**Q5. Can you use top-level `await` in CommonJS?**

**A.** No, not directly — CommonJS's module wrapper function is NOT `async`, so `await` at the top level throws a syntax error. The classic workaround is wrapping code in an async IIFE: `(async () => { const data = await fetchData(); })();`. ESM modules, by contrast, support top-level `await` natively because the module system itself loads modules asynchronously and can pause module graph resolution for pending awaits.

**Q. Tricky interview question**

```javascript
// counter.mjs
export let count = 0;
export function increment() {
  count++;
}

// main.mjs
import { count, increment } from './counter.mjs';
console.log(count);  // ?
increment();
console.log(count);  // ?
```

**A.** Prints **`0`** then **`1`**. This is the key difference from CommonJS: ESM exports are **live bindings**, not copied values. `count` in `main.mjs` is a live reference to the exporter's variable — when `increment()` mutates `count` inside `counter.mjs`, the imported `count` in `main.mjs` reflects the new value automatically. In CommonJS, `module.exports.count` would be a snapshot value at require-time and would NOT auto-update this way (you'd need a getter function to see live changes).

## [25. CommonJS vs ES Modules in Node](../01-basics/25-commonjs-vs-es-modules-in-node.md)

**Q1. What are the main syntactic and behavioral differences between CJS and ESM?**

**A.** Syntax: CJS uses `require()`/`module.exports`; ESM uses `import`/`export`. Loading: CJS is synchronous (blocks until file loaded); ESM is asynchronous (module graph resolved before execution). Scope: CJS has `__dirname`/`__filename`/`require` globals per file; ESM doesn't — use `import.meta.url` instead. Bindings: CJS exports are object references (not deep copies, but destructured primitives are snapshots); ESM exports are true live bindings. File resolution: CJS allows omitting extensions; ESM requires explicit extensions.

**Q2. How do you detect which module system a given `.js` file uses?**

**A.** Check the nearest `package.json` walking up from the file: if it has `"type": "module"`, all `.js`/`.mjs`-eligible files in that package tree are ESM; if `"type": "commonjs"` or the field is absent, they're CJS. This is overridden per-file by explicit extension: `.mjs` always forces ESM, `.cjs` always forces CJS regardless of `package.json`.

**Q3. Can a single npm package support both CJS and ESM consumers?**

**A.** Yes — via the `"exports"` field in `package.json` with conditional exports: `{"exports": {".": {"import": "./esm/index.js", "require": "./cjs/index.js"}}}`. Tools like `tsup`, `rollup`, or `tsc` with dual configs build both output formats, and the correct one is automatically chosen based on whether the consumer does `import` or `require()`. This is called a "dual package" and is the standard way modern npm libraries ship.

**Q4. Why does `require()` fail with `ERR_REQUIRE_ESM` for some packages?**

**A.** Because the package's `package.json` has `"type": "module"` and no CJS build/export condition — meaning the package ONLY ships ESM code. CJS's `require()` is synchronous and can't load ESM's async module graph. The fix: either switch your own file to ESM (`import`) or use a dynamic `await import()` inside an async function/wrapper, since dynamic import works from both module systems.

**Q5. What replaces `__dirname` and `__filename` in ES Modules?**

**A.** ESM provides `import.meta.url` (a `file://` URL string of the current module). To get a usable filesystem path, convert it: `import { fileURLToPath } from 'node:url'; const __filename = fileURLToPath(import.meta.url); const __dirname = path.dirname(__filename);`. This is a very common boilerplate snippet needed when migrating path-dependent CJS code to ESM.

**Q. Tricky interview question**

```javascript
// a.cjs
module.exports.value = 10;
setTimeout(() => { module.exports.value = 20; }, 100);

// b.cjs
const a = require('./a.cjs');
console.log(a.value); // ?
setTimeout(() => console.log(a.value), 200); // ?
```

**A.** Prints **`10`** then **`20`**. Even though CJS exports are often described as "copied, not live," this example still works because `a` is a reference to the SAME `module.exports` object — `require()` doesn't deep-clone the object, it returns the live object reference. What's NOT live in CJS is destructuring: `const { value } = require('./a.cjs')` WOULD capture `10` as a primitive snapshot and never see the update to `20`. The "copy" happens at destructure-time, not at require-time — a subtle but common interview trap.

## [26. __dirname + __filename](../01-basics/26-dirname-and-filename.md)

**Q1. What is the difference between `__dirname` and `process.cwd()`?**

**A.** `__dirname` is the absolute path of the folder containing the CURRENT FILE — fixed, based on the file's physical location on disk. `process.cwd()` is the directory from which the Node PROCESS was launched (the shell's current working directory when you ran `node ...`) — it can be anywhere and has nothing to do with where any particular file lives. They often coincide for simple scripts run from their own folder, but diverge in production (PM2, Docker, cron, systemd) or when files require each other across folders.

**Q2. Why doesn't `__dirname` exist in ES Modules?**

**A.** `__dirname`/`__filename`/`require`/`module`/`exports` are all part of Node's CommonJS module wrapper function — they're injected as function parameters when Node wraps a CJS file. ES Modules follow the official ECMAScript module spec, which defines no such globals (for portability with browsers, which also don't have filesystem concepts like these). ESM instead exposes `import.meta.url`, a browser-compatible way to get the current module's URL, which Node-specific code converts to a filesystem path via `fileURLToPath()`.

**Q3. How would you reliably load a JSON config file that sits next to your script, regardless of how the script is invoked?**

**A.** `const config = JSON.parse(fs.readFileSync(path.join(__dirname, 'config.json'), 'utf8'));` — anchoring to `__dirname` guarantees correctness whether the script runs via `node ./server.js`, `node /abs/path/server.js`, a symlinked binary, PM2, Docker `WORKDIR`, or a cron job with a different `cwd`. Never rely on bare relative paths with `fs` functions for files meant to travel with the script.

**Q4. Does `__dirname` change if the file is required from a different location?**

**A.** No. `__dirname` is baked in per-file at the time Node wraps and loads that module — it always reflects where the file itself lives on disk, regardless of which other file `require()`d it or from where. See the Tricky Question above for a concrete demonstration.

**Q5. How do you get `__dirname`-equivalent behavior inside an ESM file?**

**A.**

```js
import { fileURLToPath } from 'node:url';
import path from 'node:path';
const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
```
This is now such a common boilerplate that some projects centralize it in a shared utility module, or rely on newer Node versions exposing `import.meta.dirname` and `import.meta.filename` directly (added in Node 20.11+/21.2+) as a built-in shortcut, removing the need for manual conversion.

---

## 🔷 When to Use + When Not to Use
✅ Use when:
- Loading any file that lives alongside your script (templates, static assets, config, certs, migrations).
- Building CLI tools or libraries that may be invoked from any working directory.
- Writing Express `express.static()` or template engine `views` paths.

❌ Avoid when:
- You actually WANT a path relative to where the user launched the command (then `process.cwd()` is correct, e.g., CLI tools reading a user's project files in their current folder).
- Working in ESM without first deriving the equivalent via `import.meta.url` (plain `__dirname` will throw).

---

## 📊 Visual Diagram
```
__dirname vs process.cwd():
──────────────────────────────────────────────────────────

  Disk layout:
    /app/
      server.js        ← contains: console.log(__dirname)
      sub/
        helper.js

  Terminal:
    $ cd /home/user
    $ node /app/server.js

  Result:
    __dirname       = "/app"          ← where server.js FILE lives
    process.cwd()   = "/home/user"    ← where the COMMAND was run from

  __filename = "/app/server.js"       ← full path to the file itself
```

---

## 📝 Key Terms (English + Hindi)
| Term | Meaning | Hindi |
|------|---------|-------|
| __dirname | Folder of current file (CJS) | Current file का folder path |
| __filename | Full path of current file (CJS) | Current file का पूरा path |
| process.cwd() | Shell's launch directory | Process शुरू होने की directory |
| import.meta.url | Current module URL (ESM) | ESM में module का URL |
| fileURLToPath | Converts file:// URL to OS path | URL को OS path में बदलना |
| path.join | Joins path segments safely | Paths को सुरक्षित तरीके से जोड़ना |

---

## ⚡ 3-Line Summary
English: `__dirname` and `__filename` are CJS-only globals giving the absolute location of the current file, independent of where the process was launched (`process.cwd()`). They're essential for reliably loading files that live alongside a script, especially in production environments like PM2, Docker, or cron. ES Modules have no such globals natively — derive the equivalent from `import.meta.url` via `fileURLToPath()`.
Hindi: `__dirname` और `__filename` CJS-only globals हैं जो current file की absolute location देते हैं, process कहीं से भी launch हुआ हो (`process.cwd()` से independent)। Script के साथ रहने वाली files को reliably load करने के लिए ज़रूरी हैं, especially PM2, Docker, cron जैसे production environments में। ES Modules में ये natively नहीं होते — `import.meta.url` से `fileURLToPath()` का use करके equivalent derive करो।

---

## ➡️ Next Topic
**27. process Object — Complete Guide** — everything the global `process` object exposes: env, argv, exit codes, signals, and more.

**Q. Tricky interview question**

```javascript
// /app/moduleA.js
console.log(__dirname);

// /app/sub/moduleB.js
require('../moduleA.js');

// run: node /app/sub/moduleB.js
```

**A.** Prints **`/app`** — NOT `/app/sub`. `__dirname` always reflects the directory of the file it's WRITTEN in, not the file that required it, and not the directory the process was launched from. Even though `moduleB.js` (in `/app/sub`) is the one doing the requiring, `moduleA.js`'s own `__dirname` is always `/app` because that's where `moduleA.js` physically lives. This trips people up when they assume `__dirname` is somehow "inherited" from the caller — it's not; it's purely per-file, baked in at module-wrap time.

## [27. process Object — Complete Guide](../01-basics/27-process-object-complete-guide.md)

**Q1. What is the difference between `process.exit()` and `process.exitCode`?**

**A.** `process.exit(code)` immediately and forcefully terminates the process, abandoning any pending I/O or timers — risky because async operations in flight (file writes, DB commits) may not complete. `process.exitCode = code` just SETS the exit code the process will use when it exits NATURALLY (once the event loop has no more work) — this is the safer approach, letting Node finish pending callbacks before shutting down.

**Q2. What's the difference between `SIGTERM` and `SIGKILL`?**

**A.** `SIGTERM` is a polite termination request that a process CAN catch and handle (e.g., for graceful shutdown — closing DB connections, finishing requests) via `process.on('SIGTERM', handler)`. `SIGKILL` cannot be caught, ignored, or handled at all — the OS kills the process immediately, no cleanup possible. Orchestrators like Kubernetes send `SIGTERM` first, then `SIGKILL` after a grace period if the process hasn't exited — which is why implementing proper `SIGTERM` handling matters for zero-downtime deploys.

**Q3. What is `process.nextTick()` and how does it differ from `setImmediate()`?**

**A.** `process.nextTick(callback)` queues a callback to run at the END of the current operation, BEFORE the event loop continues to the next phase — it has the highest priority among async scheduling mechanisms, even before Promise microtasks. `setImmediate(callback)` schedules a callback to run in the "check" phase of the NEXT event loop iteration, after I/O callbacks. `nextTick` can starve the event loop if called recursively (added before every other phase); `setImmediate` doesn't have this risk since it waits for the next full loop iteration.

**Q4. Why is handling `unhandledRejection` important in production Node apps?**

**A.** If a Promise rejects and nothing calls `.catch()` on it, Node emits an `unhandledRejection` event on `process`. Without a handler, Node (since v15) treats this as a fatal error and crashes the process by default — matching `uncaughtException` behavior. Registering a handler lets you log the error with context (useful for debugging which Promise chain was missing a `.catch()`) before deliberately exiting, rather than crashing with a cryptic stack trace or (in older Node versions) silently leaking the rejected promise.

**Q5. How do you read configuration safely from `process.env`, considering types?**

**A.** All values in `process.env` are STRINGS, even if they look like numbers or booleans. `process.env.PORT` is `"3000"` (string), not `3000` (number) — code expecting a number must explicitly convert: `const port = Number(process.env.PORT) || 3000;`. For booleans: `process.env.DEBUG === 'true'` (string comparison), NOT `Boolean(process.env.DEBUG)` (which is truthy for ANY non-empty string, including `"false"`!). This is a very common source of subtle config bugs.

**Q. Tricky interview question**

```javascript
console.log('A');
process.nextTick(() => console.log('B'));
setTimeout(() => console.log('C'), 0);
Promise.resolve().then(() => console.log('D'));
console.log('E');
```

**A.** Output order is **`A`, `E`, `B`, `D`, `C`**. Synchronous code (`A`, `E`) runs first, top to bottom. Then `process.nextTick()` callbacks run BEFORE Promise microtasks in Node's queue ordering (`nextTick` queue is processed before the microtask/Promise queue, after each phase of the event loop). Then Promise `.then()` callbacks (`D`) run as microtasks. Finally, `setTimeout(..., 0)` (`C`) runs in the next event loop iteration's timers phase — macro-tasks always run after all available microtasks and nextTick callbacks are drained.

## [28. process.env — Environment Variables](../01-basics/28-process.env-environment-variables.md)

**Q1. What type are all values in `process.env`, and why does this matter?**

**A.** All values are STRINGS, regardless of how they look. `process.env.PORT` is `"3000"` not `3000`; `process.env.DEBUG` is `"false"` not `false`. This matters because naive type coercion (`Boolean("false")` → `true`) causes real bugs — always explicitly convert: `Number(x)` for numbers, `x === 'true'` for booleans.

**Q2. How do you validate that required environment variables are set before the app starts?**

**A.** At module load time (before the server starts listening), loop through a list of required keys and check `process.env[key]` is truthy; if any are missing, `throw` an error or call `process.exit(1)` immediately. This "fail fast" pattern catches misconfiguration at deploy/boot time rather than causing a confusing runtime error deep in a request handler hours later. Libraries like `envalid` or `joi` can formalize this with schema validation.

**Q3. What's the difference between setting an env var in the shell vs. in a `.env` file?**

**A.** Shell-exported variables (`export PORT=4000` or `PORT=4000 node app.js`) are set at the OS/shell process level and are inherited by the Node process automatically — no code needed. `.env` file variables are NOT automatically loaded by Node — you need a package like `dotenv` to read the file and manually copy its key-values INTO `process.env` at app startup. `.env` files are purely a developer convenience for local environments; real deployments typically use actual OS/platform-level environment variables or secret managers.

**Q4. Is it safe to log `process.env` for debugging?**

**A.** No — `process.env` typically contains secrets (API keys, DB passwords, JWT secrets). Logging the entire object (`console.log(process.env)`) risks leaking secrets into log files, error-tracking services (Sentry), or CI/CD console output, which may be less secure than the secrets themselves. Log only specific, non-sensitive keys you need to debug, and mask anything secret-like.

**Q5. How would you support different config per environment (dev/staging/production) cleanly?**

**A.** Centralize ALL `process.env` reads into a single `config.js` module (as shown in the Advanced example) that validates and exposes typed, well-named values. Set `NODE_ENV` to distinguish environments, and either (a) load different `.env.development`/`.env.production` files conditionally, or (b) rely on the deployment platform (Kubernetes ConfigMaps/Secrets, Docker Compose env files, CI/CD secret stores) to inject the right values per environment — the application code itself stays identical across all environments.

**Q. Tricky interview question**

```javascript
// run: node app.js  (no NODE_ENV set)
console.log(process.env.NODE_ENV);                  // ?
console.log(process.env.NODE_ENV === undefined);    // ?
console.log(typeof process.env.NODE_ENV);            // ?

process.env.NODE_ENV = 'production'; // mutate inside the running process
console.log(process.env.NODE_ENV);                  // ?
```

**A.** First three print **`undefined`**, **`true`**, **`"undefined"`** (note: `typeof undefined` is the STRING `"undefined"`). After the mutation, it prints **`"production"`**. The tricky part: `process.env` is a real, MUTABLE plain object inside the current process — you CAN assign to it at runtime, and that change is visible to any code in the same process reading `process.env.NODE_ENV` afterward (though it does NOT change the actual OS-level environment variable or affect other already-running processes — only this process's in-memory `process.env` object).

## [29. dotenv Package](../01-basics/29-dotenv-package.md)

**Q1. Does `dotenv` work in production?**

**A.** Technically yes — `require('dotenv').config()` is harmless even if no `.env` file exists (it just silently does nothing, or logs an error you can choose to ignore). But it's generally NOT the recommended way to manage secrets in production. Production environments typically inject secrets directly via the platform (Docker env files, Kubernetes Secrets, cloud provider parameter stores, CI/CD pipeline secrets) which is more secure and auditable than a flat text `.env` file sitting on a server's disk.

**Q2. What happens if you call `dotenv.config()` after a module that reads `process.env` has already loaded?**

**A.** That module already captured `undefined` (or whatever was previously set) for any variable it read at require-time, because `require()` executes the module's top-level code immediately and synchronously. Loading dotenv afterward doesn't retroactively fix values already read into local variables. The fix: always `require('dotenv').config()` as the FIRST line in your application's entry point, before requiring any other module.

**Q3. Does dotenv override existing `process.env` values by default?**

**A.** No — by default, if a key already exists in `process.env` (set by the OS/shell/platform BEFORE Node started), dotenv will NOT overwrite it with the `.env` file's value. This means real environment variables always take priority over `.env` file contents, which is the safe default for layering local dev convenience under real deployment configuration. Pass `{ override: true }` to `config()` to change this behavior if truly needed.

**Q4. What's the format of a `.env` file, and are there any gotchas?**

**A.** Simple `KEY=VALUE` lines, one per line, no `export`, no quotes needed for simple strings (though quotes are supported for values with spaces: `NAME="John Doe"`). Comments start with `#`. Gotchas: no built-in support for referencing other variables within the file (`${OTHER_VAR}`) unless you also use the companion `dotenv-expand` package; trailing whitespace/comments on the same line as a value can sometimes cause parsing surprises; and multiline values need explicit `\n` escaping or quoting.

**Q5. How would you manage different `.env` files for different environments (dev, test, staging)?**

**A.** Create separate files like `.env.development`, `.env.test`, `.env.production.local`, and load the right one based on `NODE_ENV`: `dotenv.config({ path: `.env.${process.env.NODE_ENV}` })`. Tools like `dotenv-flow` or Next.js's built-in env handling automate this cascading pattern (e.g., `.env`, then `.env.local` overrides, then `.env.[mode]` overrides) so you don't have to hand-roll the file-selection logic yourself for larger projects.

**Q. Tricky interview question**

```javascript
// .env file contains: PORT=5000

// Terminal:
// $ PORT=9000 node app.js

// app.js:
require('dotenv').config();
console.log(process.env.PORT); // ?
```

**A.** Prints **`9000`**, NOT `5000`. By default, `dotenv.config()` does **NOT override** environment variables that are already set in `process.env` before it runs. Since the shell set `PORT=9000` before launching Node, `process.env.PORT` already equals `"9000"` by the time `dotenv.config()` executes — dotenv sees the key already exists and skips it. This "existing env wins" behavior is intentional: it lets real deployment platforms (which set env vars directly) always take priority over a `.env` file, even if both happen to be present. (You CAN force override with `dotenv.config({ override: true })`, but this is rarely desired.)

## [30. Command Line Arguments (process.argv)](../01-basics/30-command-line-arguments-process.argv.md)

**Q1. What are the first two elements of `process.argv` always guaranteed to be?**

**A.** `process.argv[0]` is the absolute path to the Node.js executable that's running the script (e.g., `/usr/local/bin/node`). `process.argv[1]` is the absolute path to the script file being executed. Both are present regardless of how many (or how few) arguments the user supplies — which is why parsing logic almost always starts with `process.argv.slice(2)` to isolate just the user-provided arguments.

**Q2. How would you support both `--flag=value` and `--flag value` (space-separated) syntax?**

**A.** `--flag=value` is easy to parse by splitting on `=`. `--flag value` (space-separated) requires look-ahead logic: when you encounter a flag with NO `=`, check if the NEXT array element doesn't itself start with `-`/`--`, and if so, treat it as that flag's value and skip it in the next iteration. This gets complex fast — which is exactly why most production CLIs reach for `yargs`, `commander`, or `minimist` rather than hand-rolling a parser, since these libraries already handle both syntaxes, short-flag combining (`-abc` = `-a -b -c`), and more.

**Q3. Can you change what's in `process.argv` at runtime?**

**A.** Technically yes — `process.argv` is a regular mutable array, so you could push/splice/reassign elements. This is occasionally done in testing (mocking CLI input) or edge-case tooling, but it's unusual in normal application code since it doesn't reflect how the process was ACTUALLY launched and could confuse any other code reading it later expecting real launch arguments.

**Q4. What's the difference between `process.argv` and `process.env` for passing configuration?**

**A.** `process.argv` carries ONE-TIME, per-invocation arguments explicitly typed on the command line when launching — good for CLI tools, scripts, one-off commands (`node migrate.js --table=orders`). `process.env` carries environment-level configuration set BEFORE the process starts, often persistent across many invocations/sessions (DB URLs, API keys, feature flags) — better suited for long-running servers where config shouldn't be retyped every launch. Many apps use BOTH: env vars for persistent config, argv for one-off overrides/commands.

**Q5. Why do CLI tools often prefer a library like `yargs` over manually parsing `process.argv`?**

**A.** Manual parsing (as shown in the Advanced example) handles the simple cases but misses many real-world edge cases: short flag combining (`-abc`), flag aliases (`-v`/`--verbose`), type coercion with validation, auto-generated `--help`/usage text, required-flag enforcement with clear error messages, and nested sub-commands (`git commit -m "..."` style). Libraries like `yargs`, `commander`, and `minimist` have solved and tested all these edge cases, saving significant time and avoiding subtle parsing bugs in production CLI tools.

**Q. Tricky interview question**

```javascript
// run: node app.js --name="John Doe" active

// app.js:
console.log(process.argv.length);
console.log(process.argv[2]);
console.log(process.argv[3]);
```

**A.** Prints **`4`**, **`--name=John Doe`**, **`active`**. The shell strips the quotes around `"John Doe"` before Node ever sees the argument — by the time `process.argv` is populated, the value is the single string `--name=John Doe` (with the space preserved INSIDE the string, no quotes). This confuses people who expect to see literal quote characters in `process.argv` — quoting is a SHELL-level concept for grouping words with spaces into one argument; Node only ever sees the final, already-split array of strings, never the raw quote characters themselves.
