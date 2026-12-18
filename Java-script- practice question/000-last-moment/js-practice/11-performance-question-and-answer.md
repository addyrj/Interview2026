# Performance Q&A

## Important scenario Q&A

**Q. A list renderer repeatedly sorts identical data. How do you know whether caching helps?**

**A.** Profile the real render workload, then key cached results by meaningful data changes. Check both runtime and retained memory before keeping it.

## [Q276. Measure Function Performance](../../js-practice/11-performance/276-measure-function-performance.md)

**Q.**

Write a `measure(fn, runs)` helper that runs a function many times and reports average time using `performance.now()`.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Warm up so JIT compiles the function
// Step 2: Time N runs with performance.now()
// Step 3: Return average per run

function measure(fn, runs = 1000) {
  for (let i = 0; i < 10; i++) fn();           // warm-up runs (not timed)
  const start = performance.now();             // high-res start (ms, fractional)
  for (let i = 0; i < runs; i++) fn();         // timed runs
  const total = performance.now() - start;     // total elapsed ms
  return { total, avg: total / runs };         // average per call
}

const slow = () => { let s = 0; for (let i = 0; i < 1e5; i++) s += i; return s; }; // heavy loop
const fast = () => 1 + 1;                      // trivial work

// ============================================
// TEST CASES
// ============================================

const a = measure(slow, 100);                  // measure slow
const b = measure(fast, 100);                  // measure fast
console.log(typeof a.avg);                     // Expected: number
console.log(a.avg > b.avg);                    // Expected: true (slow takes longer)
console.log(`slow avg: ${a.avg.toFixed(4)} ms`); // Expected: varies by machine
console.log(performance.now() > 0);            // Expected: true
```

`performance.now()` has sub-millisecond precision and never goes backwards. Warm-up avoids measuring cold JIT, and averaging smooths out noise.
हिंदी: Warm-up से JIT गर्म हो जाता है और average से random उतार-चढ़ाव कम हो जाता है।

## [Q277. Memoization Optimization](../../js-practice/11-performance/277-memoization-optimization.md)

**Q.**

Optimize recursive `fib(n)` from exponential to linear using memoization, and count function calls to prove it.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Count calls in the naive version
// Step 2: Add a cache Map keyed by n
// Step 3: Compare call counts

let naiveCalls = 0;                               // counter for naive
function fibNaive(n) {
  naiveCalls++;                                   // count each call
  return n < 2 ? n : fibNaive(n - 1) + fibNaive(n - 2); // exponential recursion
}

let memoCalls = 0;                                // counter for memo
function fibMemo(n, cache = new Map()) {
  memoCalls++;                                    // count each call
  if (n < 2) return n;                            // base case
  if (cache.has(n)) return cache.get(n);          // cache hit: O(1)
  const v = fibMemo(n - 1, cache) + fibMemo(n - 2, cache); // compute once
  cache.set(n, v);                                // store result
  return v;                                       // return value
}

// ============================================
// TEST CASES
// ============================================

console.log(fibNaive(20), naiveCalls);            // Expected: 6765 21891
console.log(fibMemo(20), memoCalls);              // Expected: 6765 39
console.log(fibMemo(50));                         // Expected: 12586269025
```

Naive fib recomputes the same subproblems O(2^n) times. With a cache each n is computed once, giving O(n) time at the cost of O(n) memory.
हिंदी: Cache से हर n सिर्फ एक बार compute होता है, इसलिए O(2^n) से O(n) हो जाता है।

## [Q278. Lazy Evaluation](../../js-practice/11-performance/278-lazy-evaluation.md)

**Q.**

Get the first 3 even squares from an infinite sequence without computing the whole list, using generators.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Infinite generator of naturals
// Step 2: Lazy map / filter / take helpers
// Step 3: Pull only what you need

function* naturals() {
  let n = 1;                                   // start
  while (true) yield n++;                      // infinite stream
}

function* map(it, fn) { for (const x of it) yield fn(x); }          // lazy map
function* filter(it, fn) { for (const x of it) if (fn(x)) yield x; } // lazy filter
function* take(it, n) {
  if (n <= 0) return;                          // nothing requested
  let i = 0;                                   // counter
  for (const x of it) {
    yield x;                                   // pass value
    if (++i >= n) return;                      // stop pulling after n items
  }
}

let calls = 0;                                 // count how many squares computed
const result = [...take(
  filter(map(naturals(), (x) => { calls++; return x * x; }), (x) => x % 2 === 0), // squares, keep evens
  3                                            // first 3 only
)];

// ============================================
// TEST CASES
// ============================================

console.log(result);                           // Expected: [ 4, 16, 36 ]
console.log(calls);                            // Expected: 6 (only up to n=6, not infinite)

const eager = Array.from({ length: 1000 }, (_, i) => i).map((x) => x * x); // eager builds all 1000
console.log(eager.length);                     // Expected: 1000
```

Each generator pauses at `yield`, so work happens only when the consumer asks for the next value. `take` stops the pipeline early.
हिंदी: Generator हर yield पर रुक जाता है, इसलिए बाकी values की गणना होती ही नहीं।

## [Q279. Object Pooling](../../js-practice/11-performance/279-object-pooling.md)

**Q.**

Implement an `ObjectPool` that reuses particle objects instead of creating and garbage-collecting thousands of them.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Pool holds free objects and a factory
// Step 2: acquire() reuses a free one or creates new
// Step 3: release() resets and returns to pool

class ObjectPool {
  constructor(create, reset, size = 0) {
    this.create = create;                          // how to build one
    this.reset = reset;                            // how to clean one
    this.free = Array.from({ length: size }, create); // pre-allocate
    this.created = size;                           // total ever created
  }
  acquire() {
    if (this.free.length) return this.free.pop();  // reuse existing
    this.created++;                                // pool empty → allocate
    return this.create();                          // new object
  }
  release(obj) {
    this.reset(obj);                               // wipe state
    this.free.push(obj);                           // make available again
  }
}

const pool = new ObjectPool(
  () => ({ x: 0, y: 0, alive: false }),            // factory
  (p) => { p.x = 0; p.y = 0; p.alive = false; },   // reset
  2                                                // pre-create 2
);

// ============================================
// TEST CASES
// ============================================

const p1 = pool.acquire();                         // reused #1
p1.x = 10; p1.alive = true;                        // use it
pool.release(p1);                                  // return it
const p2 = pool.acquire();                         // should be the same object
console.log(p1 === p2);                            // Expected: true
console.log(p2.x, p2.alive);                       // Expected: 0 false
for (let i = 0; i < 5; i++) pool.acquire();        // exhaust pool
console.log(pool.created);                         // Expected: 6 (2 pre-made + 4 new)
```

Allocated objects stay alive and are reset instead of becoming garbage, so the GC has less to collect. Created count only grows when demand exceeds the pool.
हिंदी: Objects कचरा बनने के बजाय reuse होते हैं, इसलिए GC का काम कम हो जाता है।

## [Q280. Virtualization Concept](../../js-practice/11-performance/280-virtualization-concept.md)

**Q.**

Given 100,000 rows of height 30px in a 300px viewport, compute which rows to render for a given `scrollTop` (windowing logic).

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: startIndex = floor(scrollTop / rowHeight)
// Step 2: visibleCount = ceil(viewport / rowHeight)
// Step 3: add overscan buffer and clamp to bounds

function getVisibleRange({ scrollTop, viewportHeight, rowHeight, total, overscan = 2 }) {
  const first = Math.floor(scrollTop / rowHeight);           // first row at top edge
  const visible = Math.ceil(viewportHeight / rowHeight);     // rows that fit on screen
  const start = Math.max(0, first - overscan);               // buffer above
  const end = Math.min(total - 1, first + visible + overscan); // buffer below
  return {
    start,                                                   // first row to render
    end,                                                     // last row to render
    offsetTop: start * rowHeight,                            // spacer height above
    totalHeight: total * rowHeight,                          // full scroll height
  };
}

const cfg = { viewportHeight: 300, rowHeight: 30, total: 100000 }; // config

// ============================================
// TEST CASES
// ============================================

console.log(getVisibleRange({ ...cfg, scrollTop: 0 }));
// Expected: { start: 0, end: 12, offsetTop: 0, totalHeight: 3000000 }
const r = getVisibleRange({ ...cfg, scrollTop: 3000 });      // scrolled 100 rows
console.log(r.start, r.end);                                 // Expected: 98 112
console.log(r.end - r.start + 1);                            // Expected: 15 (DOM nodes, not 100000)
console.log(getVisibleRange({ ...cfg, scrollTop: 2999999 }).end); // Expected: 99999
```

Position math (scrollTop / rowHeight) tells which rows intersect the viewport, so DOM size stays constant (~15 nodes). A spacer of `offsetTop` plus the full height keeps the scrollbar accurate.
हिंदी: DOM में हमेशा बस थोड़े nodes रहते हैं, पर scrollbar पूरी list जैसा ही दिखता है।

## [Q281. Efficient DOM Updates](../../js-practice/11-performance/281-efficient-dom-updates.md)

**Q.**

Update a list of items in the DOM by touching only the nodes whose text actually changed (a mini diff). Use a tiny fake DOM so it runs in Node.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Mock DOM node that counts writes
// Step 2: Compare new value with current before writing
// Step 3: Add/remove only extra or missing nodes

let domWrites = 0;                                  // counts expensive operations

class FakeNode {
  constructor(text) { this._text = text; domWrites++; } // creating = a write
  set textContent(v) { this._text = v; domWrites++; }   // each write counted
  get textContent() { return this._text; }              // reading is free here
}

function update(nodes, items) {
  items.forEach((item, i) => {
    if (!nodes[i]) nodes[i] = new FakeNode(item);       // new item → create node
    else if (nodes[i].textContent !== item) nodes[i].textContent = item; // changed → update
    // unchanged → skip (no DOM touch)
  });
  nodes.length = items.length;                          // drop removed items
}

const nodes = [];                                       // our "list" of DOM nodes

// ============================================
// TEST CASES
// ============================================

update(nodes, ['a', 'b', 'c']);                         // initial render: 3 creates
console.log(domWrites);                                 // Expected: 3
update(nodes, ['a', 'X', 'c']);                         // only index 1 changed
console.log(domWrites);                                 // Expected: 4
update(nodes, ['a', 'X', 'c']);                         // identical → no writes
console.log(domWrites);                                 // Expected: 4
update(nodes, ['a', 'X']);                              // removal → no text writes
console.log(nodes.map((n) => n.textContent));           // Expected: [ 'a', 'X' ]
```

Comparing plain JS values is cheap while DOM writes can trigger style/layout work. Skipping unchanged nodes cuts the write count to the minimum.
हिंदी: JS में compare सस्ता है और DOM write महंगा, इसलिए पहले compare करते हैं।

## [Q282. Avoid Memory Leaks](../../js-practice/11-performance/282-avoid-memory-leaks.md)

**Q.**

Show three common leak sources (forgotten listeners, timers, growing caches) and how to clean each one.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Listener leak → remove or use AbortController
// Step 2: Timer leak → clearInterval
// Step 3: Cache leak → bound the size

const { EventEmitter } = require('events');        // Node emitter as our "DOM target"
const bus = new EventEmitter();                     // long-lived object

function mountLeaky() {
  bus.on('data', () => {});                         // never removed → leaks each mount
}

function mountClean() {
  const handler = () => {};                         // named reference
  bus.on('data', handler);                          // subscribe
  return () => bus.off('data', handler);            // cleanup function
}

// Bounded cache: evict oldest when over limit
function boundedSet(map, key, val, max = 3) {
  map.set(key, val);                                // insert
  if (map.size > max) map.delete(map.keys().next().value); // delete oldest key
}

// ============================================
// TEST CASES
// ============================================

for (let i = 0; i < 3; i++) mountLeaky();           // 3 leaked listeners
console.log(bus.listenerCount('data'));             // Expected: 3
const unmount = mountClean();                       // add one
console.log(bus.listenerCount('data'));             // Expected: 4
unmount();                                          // cleanup
console.log(bus.listenerCount('data'));             // Expected: 3 (clean one removed)

const timer = setInterval(() => {}, 1000);          // repeating timer
clearInterval(timer);                               // ✅ stop it so process can exit
const cache = new Map();                            // cache
for (let i = 1; i <= 5; i++) boundedSet(cache, i, i); // insert 5, max 3
console.log([...cache.keys()]);                     // Expected: [ 3, 4, 5 ]
```

Removing the listener/timer drops the last reference so the callback and its closure become collectable. Bounding the cache stops unbounded growth.
हिंदी: Reference हटते ही callback और उसका closure GC से साफ हो जाते हैं।

## [Q283. WeakMap for Cache](../../js-practice/11-performance/283-weakmap-for-cache.md)

**Q.**

Cache an expensive per-object computation so the cache entry disappears automatically when the object is garbage collected.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Create a WeakMap keyed by the object
// Step 2: Return cached result if present
// Step 3: Otherwise compute, store and return

const cache = new WeakMap();                    // object -> result (weak keys)
let computeCount = 0;                           // how many real computations ran

function expensive(obj) {
  if (cache.has(obj)) return cache.get(obj);    // cache hit
  computeCount++;                               // cache miss → real work
  const result = Object.keys(obj).length * 100; // pretend expensive computation
  cache.set(obj, result);                       // store by object identity
  return result;
}

// ============================================
// TEST CASES
// ============================================

const user = { a: 1, b: 2 };                    // key object
console.log(expensive(user));                   // Expected: 200
console.log(expensive(user));                   // Expected: 200 (cached)
console.log(computeCount);                      // Expected: 1
console.log(expensive({ a: 1, b: 2 }));         // Expected: 200 (different object → recompute)
console.log(computeCount);                      // Expected: 2
try { cache.set('str', 1); } catch (e) { console.log(e.constructor.name); } // Expected: TypeError (keys must be objects)
console.log(typeof cache.size);                 // Expected: undefined (not enumerable/sized)
```

Keys are compared by identity and referenced weakly, so once `user` is unreachable the engine can drop both key and cached value. A normal Map would keep it alive forever.
हिंदी: Normal Map object को पकड़े रखता है, WeakMap नहीं, इसलिए memory leak नहीं होता।

## [Q284. RequestAnimationFrame](../../js-practice/11-performance/284-request-animation-frame.md)

**Q.**

Use `requestAnimationFrame` to coalesce many rapid updates into one render per frame. (Node has no rAF, so we polyfill it with a 16ms timer.)

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Polyfill rAF for Node (browser has it built in)
// Step 2: Schedule at most one render per frame
// Step 3: Latest value wins

const raf = globalThis.requestAnimationFrame || ((cb) => setTimeout(() => cb(Date.now()), 16)); // ~60fps

let pending = false;                         // is a frame already scheduled?
let latest = null;                           // most recent value
let renders = 0;                             // how many renders happened

function scheduleRender(value) {
  latest = value;                            // always keep newest value
  if (pending) return;                       // already scheduled → coalesce
  pending = true;                            // mark scheduled
  raf(() => {                                // run once, next frame
    pending = false;                         // allow next schedule
    renders++;                               // count render
    console.log('render', latest);           // draw using latest value
  });
}

// ============================================
// TEST CASES
// ============================================

for (let i = 1; i <= 100; i++) scheduleRender(i); // 100 rapid updates (e.g. mousemove)
setTimeout(() => {                           // check after a frame passed
  console.log(renders);                      // Expected: 1
}, 50);
// Expected console order:
// render 100
// 1
```

Only the first call schedules a frame; later calls just overwrite `latest`. The single callback renders the final state, avoiding 99 wasted renders.
हिंदी: पहली call frame schedule करती है, बाकी सिर्फ latest value बदलती हैं, render एक ही बार होता है।

## [Q285. Web Workers for CPU Tasks](../../js-practice/11-performance/285-web-workers-for-cpu-tasks.md)

**Q.**

Offload a CPU-heavy task (count primes up to 200,000) to a worker so the main thread stays responsive. Use Node's `worker_threads` (same idea as browser Web Workers).

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Worker code computes and posts the result
// Step 2: Main thread wraps worker in a Promise
// Step 3: Main thread keeps running while waiting

const { Worker } = require('worker_threads');     // Node's worker API

const workerCode = `
  const { parentPort, workerData } = require('worker_threads'); // worker side
  let count = 0;                                   // prime counter
  for (let n = 2; n <= workerData; n++) {          // heavy loop
    let isPrime = true;                            // assume prime
    for (let d = 2; d * d <= n; d++) {             // trial division
      if (n % d === 0) { isPrime = false; break; } // composite
    }
    if (isPrime) count++;                          // tally prime
  }
  parentPort.postMessage(count);                   // send result to main
`;

function countPrimes(limit) {
  return new Promise((resolve, reject) => {
    const w = new Worker(workerCode, { eval: true, workerData: limit }); // spawn thread
    w.on('message', resolve);                      // result arrives
    w.on('error', reject);                         // worker crashed
  });
}

// ============================================
// TEST CASES
// ============================================

countPrimes(200000).then((n) => console.log('primes:', n)); // Expected (later): primes: 17984
console.log('main thread free');                    // Expected (first): main thread free
setTimeout(() => console.log('timer ran'), 0);     // Expected: timer ran (before primes, not blocked)
```

The loop runs in a separate thread with its own event loop, so the main thread's call stack stays free. Data is copied via `postMessage` (structured clone).
हिंदी: भारी loop दूसरे thread में चलता है, main thread अपना काम करता रहता है।

## [Q286. Efficient Event Listeners](../../js-practice/11-performance/286-efficient-event-listeners.md)

**Q.**

Handle clicks on 1,000 list items using ONE delegated listener instead of 1,000, and show how `once` and `AbortController` keep listeners tidy. (Uses Node's EventTarget plus a tiny fake event.)

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: One listener on the parent
// Step 2: Read which child was hit from event.detail (stand-in for event.target)
// Step 3: Clean up with once / AbortController

const { getEventListeners } = require('events');   // Node helper to count listeners

const list = new EventTarget();                    // stand-in for <ul>
const clicked = [];                                // records handled ids

list.addEventListener('click', (e) => {            // ONE delegated handler
  const id = e.detail.id;                          // which "li" was clicked (browser: e.target.closest('li'))
  clicked.push(id);                                // handle it
});

for (let i = 1; i <= 1000; i++) {                  // 1000 "items" need no own listener
  if (i === 7 || i === 500) list.dispatchEvent(new CustomEvent('click', { detail: { id: i } })); // simulate clicks
}

// once: auto-removed after first call
const btn = new EventTarget();                     // stand-in for a button
let onceCount = 0;                                 // counter
btn.addEventListener('go', () => onceCount++, { once: true }); // fires once only

// AbortController: remove many at once
const ac = new AbortController();                  // controller
btn.addEventListener('a', () => {}, { signal: ac.signal }); // tied to signal
btn.addEventListener('b', () => {}, { signal: ac.signal }); // tied to signal

// ============================================
// TEST CASES
// ============================================

console.log(getEventListeners(list, 'click').length); // Expected: 1
console.log(clicked);                                 // Expected: [ 7, 500 ]
btn.dispatchEvent(new Event('go'));                   // first dispatch
btn.dispatchEvent(new Event('go'));                   // second dispatch ignored
console.log(onceCount);                               // Expected: 1
console.log(getEventListeners(btn, 'a').length);      // Expected: 1
ac.abort();                                           // remove both
console.log(getEventListeners(btn, 'a').length);      // Expected: 0
```

Events bubble up, so a single parent handler sees events from every child, including ones added later. `once` and `signal` guarantee removal without keeping references.
हिंदी: Event ऊपर bubble होता है, इसलिए parent का एक listener सभी children को संभाल लेता है।

## [Q287. Batch DOM Updates](../../js-practice/11-performance/287-batch-dom-updates.md)

**Q.**

Insert 1,000 items into the page with one live-DOM insertion instead of 1,000, using a DocumentFragment. (A mock DOM counts live insertions so it runs in Node.)

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Mock DOM that counts live-tree insertions
// Step 2: Naive: append each item to the live container
// Step 3: Batched: append to a fragment, then once to the container

class MockNode {
  constructor(live = false) { this.children = []; this.live = live; } // live = attached to page
  appendChild(child) {
    this.children.push(child);                       // add child
    if (this.live) MockNode.liveInserts++;           // count only real-document mutations
    return child;
  }
}
MockNode.liveInserts = 0;                            // static counter

const container = new MockNode(true);                // pretend it's in the document

// Naive: 1000 live mutations
for (let i = 0; i < 1000; i++) container.appendChild(new MockNode()); // each triggers layout

const naive = MockNode.liveInserts;                  // record count
MockNode.liveInserts = 0;                            // reset
const container2 = new MockNode(true);               // fresh live container

// Batched: build in fragment first
const fragment = new MockNode(false);                // off-screen (document.createDocumentFragment())
for (let i = 0; i < 1000; i++) fragment.appendChild(new MockNode()); // free, not live
container2.appendChild(fragment);                    // ONE live mutation

// ============================================
// TEST CASES
// ============================================

console.log(naive);                                  // Expected: 1000
console.log(MockNode.liveInserts);                   // Expected: 1
console.log(container2.children[0].children.length); // Expected: 1000
```

Changes to a detached fragment don't touch the rendered tree, so no layout is triggered until the single attach. The browser then reflows once.
हिंदी: Fragment पर बदलाव screen को छूते नहीं, इसलिए reflow सिर्फ एक बार होता है।

## [Q288. Minimize Reflow/Repaint](../../js-practice/11-performance/288-minimize-reflow-repaint.md)

**Q.**

Show layout thrashing (interleaved read/write) versus batching reads then writes. A mock element counts forced layouts so it runs in Node.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Mock layout engine with a dirty flag
// Step 2: Thrash: read → write → read → write ...
// Step 3: Batch: all reads, then all writes

let layouts = 0;                                    // forced synchronous layouts
let dirty = false;                                  // styles changed since last layout?

class MockEl {
  constructor() { this._h = 10; }
  get offsetHeight() {                              // READ (like real DOM)
    if (dirty) { layouts++; dirty = false; }        // dirty + read → forced reflow
    return this._h;
  }
  setHeight(h) { this._h = h; dirty = true; }       // WRITE invalidates layout
}

const els = Array.from({ length: 100 }, () => new MockEl()); // 100 elements

// ❌ Thrashing: read then write inside the loop
els.forEach((el) => el.setHeight(el.offsetHeight + 1)); // each read after a write forces layout
const thrash = layouts;                             // record
layouts = 0; dirty = false;                         // reset

// ✅ Batched: reads first, writes after
const heights = els.map((el) => el.offsetHeight);   // all reads (1 layout max)
els.forEach((el, i) => el.setHeight(heights[i] + 1)); // all writes, no reads between

// ============================================
// TEST CASES
// ============================================

console.log(thrash);                                // Expected: 99
console.log(layouts);                               // Expected: 0 (reads happened before any dirty write)
console.log(els[0]._h);                             // Expected: 12 (incremented in both passes)
```

The browser lazily batches style changes and only recomputes layout when you read geometry. Reads after writes force that work every iteration; grouping avoids it.
हिंदी: Browser layout को टालता रहता है, पर geometry read करते ही उसे तुरंत गणना करनी पड़ती है।

## [Q289. Efficient Array Operations](../../js-practice/11-performance/289-efficient-array-operations.md)

**Q.**

Make three common array tasks faster: (1) membership checks, (2) chained map/filter on big data, (3) removing duplicates. Compare approaches by result and complexity.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: includes (O(n) each) vs Set (O(1) each)
// Step 2: map+filter (2 passes) vs reduce (1 pass)
// Step 3: dedupe via Set

const big = Array.from({ length: 20000 }, (_, i) => i);   // 0..19999
const queries = [5, 19999, 25000];                        // lookups

// (1) Membership
const slowHits = queries.filter((q) => big.includes(q));  // scans array each time: O(n*m)
const set = new Set(big);                                 // build once: O(n)
const fastHits = queries.filter((q) => set.has(q));       // O(1) each

// (2) Chained vs single pass
const chained = big.map((x) => x * 2).filter((x) => x % 3 === 0); // 2 passes + temp array
const single = big.reduce((acc, x) => {                   // 1 pass, no temp array
  const d = x * 2;                                        // transform
  if (d % 3 === 0) acc.push(d);                           // filter
  return acc;
}, []);

// (3) Dedupe
const dupes = [3, 1, 3, 2, 1];                            // has duplicates
const unique = [...new Set(dupes)];                       // O(n), keeps first-seen order

// ============================================
// TEST CASES
// ============================================

console.log(slowHits, fastHits);                          // Expected: [ 5, 19999 ] [ 5, 19999 ]
console.log(chained.length, single.length);               // Expected: 6667 6667
console.log(unique);                                      // Expected: [ 3, 1, 2 ]
console.log(JSON.stringify(chained) === JSON.stringify(single)); // Expected: true
```

Hash lookups avoid scanning, and a single pass avoids allocating an intermediate array. Same results, less work (timing varies by machine).
हिंदी: Hash lookup से scan बचता है और एक pass से बीच का temporary array नहीं बनता।

## [Q290. String Concatenation Optimization](../../js-practice/11-performance/290-string-concatenation-optimization.md)

**Q.**

Build a large string from 100,000 pieces. Compare `+=`, `Array.join` and template literals, and explain which to use.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Build with +=
// Step 2: Build with array + join
// Step 3: Verify identical output and time both

const N = 100000;                                  // number of pieces

function viaPlus() {
  let s = '';                                      // start empty
  for (let i = 0; i < N; i++) s += 'x';            // repeated concatenation
  return s;                                        // final string
}

function viaJoin() {
  const parts = [];                                // collect pieces
  for (let i = 0; i < N; i++) parts.push('x');     // O(1) push
  return parts.join('');                           // single allocation at the end
}

function viaRepeat() {
  return 'x'.repeat(N);                            // best when pattern is simple
}

function time(fn) {
  const t = performance.now();                     // start
  const r = fn();                                  // run
  return { r, ms: performance.now() - t };         // result + elapsed
}

// ============================================
// TEST CASES
// ============================================

const a = time(viaPlus), b = time(viaJoin), c = time(viaRepeat); // run all
console.log(a.r.length, b.r.length, c.r.length);   // Expected: 100000 100000 100000
console.log(a.r === b.r && b.r === c.r);           // Expected: true
console.log(`+= ${a.ms.toFixed(2)}ms, join ${b.ms.toFixed(2)}ms`); // Expected: varies by engine/machine
const name = 'Ada', n = 3;                         // template literal demo
console.log(`${name} has ${n} items`);             // Expected: Ada has 3 items
```

`join` computes the final size once and allocates once, while naive `+=` could copy repeatedly in engines without rope optimization. V8 optimizes `+=` well, so measure before micro-optimizing.
हिंदी: join एक बार में final string बनाता है, पर आजकल V8 में += भी तेज़ है, इसलिए पहले measure करो।
