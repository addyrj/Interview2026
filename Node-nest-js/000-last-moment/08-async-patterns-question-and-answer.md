# Async Patterns Q&A

## Important scenario Q&A

**Q. A background queue starts growing while workers are all online. What makes the cause visible?**

**A.** Measure arrival rate, service time, age and retry count. Bound retries and check downstream capacity before raising concurrency.

## [195. Callbacks in Node.js](../08-async-patterns/195-callbacks-in-nodejs.md)

**Q1. What is a callback function in Node.js?**

**A.** A function passed as an argument to another function, intended to be invoked after that function completes its work — commonly used to handle the result of an asynchronous operation (file I/O, network requests, timers) without blocking the main thread.

**Q2. What is the "error-first callback" convention?**

**A.** A Node.js core convention where every callback's first parameter is reserved for an error object (`null` if there was no error), and subsequent parameters carry the actual result data: `callback(err, data)`. This lets every caller handle errors consistently with `if (err) { ... }` before using the data.

**Q3. Are callbacks synchronous or asynchronous?**

**A.** Callbacks themselves can be either — it depends on how the function calling them is implemented. `Array.prototype.map`'s callback runs synchronously. `fs.readFile`'s callback runs asynchronously (after I/O completes, via the Event Loop). The term "callback" just describes the pattern (a function passed to be called later); synchronicity is a property of the specific API, not the pattern itself.

**Q4. What problems arise from deeply nested callbacks?**

**A.** Deeply nested callbacks create "callback hell" — code that grows rightward with each dependent async step, becomes hard to read, hard to handle errors consistently across all branches, and hard to compose/reuse. This was the primary motivation for Promises and later `async`/`await`.

**Q5. Can you call a callback multiple times? What happens if you do?**

**A.** Technically yes, nothing stops you in plain JS, but it's almost always a bug. If a callback represents "this operation finished," calling it twice usually means downstream logic (like sending a response, charging money, sending an email) runs twice. Well-designed async functions should guarantee their callback fires exactly once — guard with flags or use Promises, which natively guarantee a `.then()` handler runs at most once per settled promise.

**Q. Tricky interview question**

```javascript
function getData(callback) {
  console.log('A');
  setTimeout(() => {
    console.log('B');
    callback();
  }, 0);
  console.log('C');
}

getData(() => console.log('D'));
console.log('E');
```
What is the output order?

**A.**

```
A
C
E
B
D
```
**Explanation:** `getData` runs synchronously up to `console.log('C')` — the `setTimeout` callback is deferred, not executed immediately, even with a 0ms delay (it still goes through the Timers phase of the Event Loop after the current synchronous code finishes). So: `A`, `C` run inside `getData` (sync), then control returns to the caller, which logs `E` (also sync, still before any timer fires). Only once the call stack is fully empty does the Event Loop process the timer, logging `B`, then finally invoking the passed callback, logging `D`.

## [196. Callback Hell — Real Examples](../08-async-patterns/196-callback-hell-real-examples.md)

**Q1. What exactly is "callback hell"?**

**A.** It's the pattern where chaining multiple dependent async operations via callbacks causes code to nest deeper and deeper (each step inside the previous step's callback), creating a rightward-growing "pyramid" shape. It makes code hard to read top-to-bottom, duplicates error-handling logic at every level, and makes it easy to introduce bugs like forgetting a `return` after handling an error.

**Q2. Why does forgetting `return` after an error response cause a crash in Express?**

**A.** Because without `return`, execution falls through to later code in the same callback scope, which may call `res.json()`/`res.send()` again on a response that's already been sent. Node's HTTP module throws `ERR_HTTP_HEADERS_SENT` because you can't set headers twice on one response.

**Q3. How do Promises solve callback hell?**

**A.** Promises let you `.then()` chain async steps in a flat, linear structure instead of nesting, and centralize error handling with a single `.catch()` at the end of the chain instead of duplicating `if (err)` checks at every level. `async`/`await` goes further, letting you write async code that reads like synchronous code with one `try/catch` wrapping the whole flow.

**Q4. How would you run two independent async steps in parallel using only callbacks (no Promises)?**

**A.** Manually track completion with a counter: call both async functions immediately, each incrementing a shared counter in its callback and checking if both have completed before calling the final callback — this is essentially what libraries like `async.parallel()` do internally. It's error-prone to hand-roll, which is one more reason Promises (`Promise.all`) are preferred.

**Q5. Give a real symptom of callback hell causing a production bug.**

**A.** A payment-processing chain where an inventory-check step fails but the developer forgot to `return` after calling the error callback — execution falls through and the payment-charging step still runs, charging a customer for an item that's actually out of stock. This exact class of bug (missing `return`, silent fallthrough) is extremely common in deeply nested callback code and is one of the strongest practical arguments for async/await with try/catch.

**Q. Tricky interview question**

```javascript
function step1(cb) { setTimeout(() => cb(null, 'A'), 100); }
function step2(cb) { setTimeout(() => cb(new Error('fail')), 50); }
function step3(cb) { setTimeout(() => cb(null, 'C'), 10); }

step1((err, a) => {
  step2((err, b) => {
    if (err) {
      console.log('error caught:', err.message);
      // notice: NO return here!
    }
    step3((err, c) => {
      console.log('step3 result:', c);
    });
  });
});
```
What does this log?

**A.**

```
error caught: fail
step3 result: C
```
**Explanation:** Even though `step2` fails, the code logs the error but does NOT `return` after handling it — so execution continues and calls `step3` anyway, which succeeds independently and logs its result. This is exactly the kind of silent bug callback hell produces: an error in the middle of a chain doesn't automatically stop later unrelated steps unless you explicitly `return` after every error check. In a real system, this could mean a payment step failing but a "send confirmation email" step still firing.

## [197. Promises in Node.js](../08-async-patterns/197-promises-in-nodejs.md)

**Q1. What are the three states of a Promise?**

**A.** Pending** (initial state, operation not yet complete), **Fulfilled** (operation succeeded, has a resolved value), **Rejected** (operation failed, has a rejection reason). Once a promise moves from pending to fulfilled or rejected, it's "settled" and can never change state again — this immutability is a core guarantee of the Promise spec.

**Q2. What's the difference between `.then(a, b)` and `.then(a).catch(b)`?**

**A.** `.then(onFulfilled, onRejected)` attaches the rejection handler to the SAME promise that `onFulfilled` is attached to — so it only catches a rejection of the original promise, NOT an error thrown inside `onFulfilled` itself. `.then(a).catch(b)` attaches `.catch()` to the promise returned by `.then(a)`, so it catches both the original rejection AND any error thrown inside `a`. `.catch()` chaining is generally safer/preferred.

**Q3. What happens if you throw an error inside a `.then()` callback?**

**A.** It's automatically converted into a rejected promise — the chain's next `.catch()` (or `.then(null, onRejected)`) will catch it, just like an explicit `reject()` call. This is one of Promise's biggest advantages over callbacks: thrown errors anywhere in the chain are automatically funneled to error handlers downstream.

**Q4. How do `Promise.all`, `Promise.race`, `Promise.allSettled`, and `Promise.any` differ?**

**A.** `Promise.all` resolves when ALL promises resolve (rejects immediately if ANY rejects). `Promise.race` settles as soon as the FIRST promise settles (resolve or reject). `Promise.allSettled` waits for ALL promises to settle regardless of outcome, returning an array of `{status, value/reason}` objects — never rejects itself. `Promise.any` resolves as soon as ANY promise resolves (rejects only if ALL reject).

**Q5. Is the function passed to `new Promise(...)` executed synchronously or asynchronously?**

**A.** Synchronously** — the executor function runs immediately when `new Promise()` is called, before the constructor even returns. Only the `.then()`/`.catch()` callbacks are deferred to the microtask queue. This surprises people who assume everything inside a Promise is automatically async — it's not; you have to explicitly do async work (like `setTimeout` or I/O) inside the executor for it to actually be asynchronous.

**Q. Tricky interview question**

```javascript
console.log('1');

Promise.resolve('2').then((val) => console.log(val));

Promise.resolve('3').then((val) => {
  console.log(val);
  return Promise.resolve('4');
}).then((val) => console.log(val));

console.log('5');
```
What is the output order?

**A.**

```
1
5
2
3
4
```
**Explanation:** `1` and `5` are synchronous, run first. Both `Promise.resolve()` calls queue their `.then()` callbacks as microtasks. Microtasks run in the order they were QUEUED once the synchronous code finishes: the first `.then` (`'2'`) was queued before the second chain's first `.then` (`'3'`), so `2` logs before `3`. After logging `3`, a NEW promise (`Promise.resolve('4')`) is returned and chained — this adds a new microtask that resolves on the NEXT microtask cycle, so `4` logs last, after `2` and `3` have already been processed.

## [198. async/await in Node.js](../08-async-patterns/198-async-await-in-nodejs.md)

**Q1. What does marking a function `async` actually change about it?**

**A.** It guarantees the function ALWAYS returns a Promise — if you `return` a plain value, it's automatically wrapped in a resolved Promise; if you `throw`, the returned Promise is automatically rejected with that error. It also enables the use of the `await` keyword inside that function's body.

**Q2. Does `await` block the entire Node.js process?**

**A.** No. `await` only pauses execution WITHIN the current async function — it yields control back to the Event Loop, which continues processing other callbacks, timers, and incoming requests on the same thread. Only the code inside that specific async function waits; everything else in the application keeps running concurrently.

**Q3. How do you handle errors in async/await code?**

**A.** Wrap `await` calls in a standard `try/catch` block — if the awaited promise rejects, `await` throws that rejection as a catchable exception. This replaces having to check `err` after every single callback or chain multiple `.catch()`s — one `try/catch` can cover several sequential `await`s.

**Q4. What's wrong with using `await` inside `Array.prototype.forEach`?**

**A.** `forEach`'s callback return value is ignored — it doesn't wait for promises returned inside it, so if you put `await` inside a `forEach` callback, each iteration fires its async work but `forEach` itself doesn't wait between iterations, and the overall `forEach` call completes before any of the awaited work finishes. Use `for...of` for true sequential awaiting, or `Promise.all(arr.map(async item => ...))` for parallel awaiting with a result array.

**Q5. How would you run several async operations in parallel using async/await, and what if you need ALL results even if some fail?**

**A.** Use `const results = await Promise.all([p1, p2, p3])` when you need everything to succeed (it rejects as soon as any one fails). If you need results from all of them regardless of individual failures, use `const results = await Promise.allSettled([p1, p2, p3])`, which never rejects and gives you a `{status, value|reason}` object per promise.

**Q. Tricky interview question**

```javascript
async function getValue() {
  return 42;  // NOT explicitly a Promise
}

async function run() {
  const result = getValue();  // notice: missing 'await' here!
  console.log(result);
  const awaited = await getValue();
  console.log(awaited);
}

run();
```
What is logged?

**A.**

```
Promise { 42 }
42
```
**Explanation:** `getValue()` is an `async` function, so calling it ALWAYS returns a Promise, even though the function body just does `return 42` with no explicit Promise wrapping. Without `await`, `result` holds the Promise object itself (logged as `Promise { 42 }` in Node's console), not the unwrapped value. Only `await getValue()` unwraps it to the actual value `42`. This is a very common beginner mistake: forgetting that EVERY `async` function's return value is implicitly wrapped in a Promise, and you must `await` (or `.then()`) it to get the real value.

## [199. Error Handling — try/catch](../08-async-patterns/199-error-handling-try-catch.md)

**Q1. What's the difference between `throw` and `reject()`?**

**A.** `throw` is used in synchronous code (or inside an `async` function body) to signal an error — it immediately halts normal execution flow and is caught by the nearest `try/catch`. `reject()` is the Promise-specific way to signal failure when manually constructing a `new Promise((resolve, reject) => ...)`. Inside an `async` function, a `throw` automatically becomes a rejected promise — they're unified at that boundary.

**Q2. Why doesn't `try/catch` catch errors from callback-based async functions?**

**A.** Because the callback executes LATER, asynchronously, after the `try` block has already finished running (the call stack for that `try` is gone by the time the callback fires). `try/catch` only catches synchronous throws (or `await`ed promise rejections) that happen WHILE that `try` block's code is actively executing. Callback-based errors must be handled via the error-first callback pattern (`if (err) {...}`), not `try/catch`.

**Q3. What is `unhandledRejection` and why should you listen for it?**

**A.** It's a `process`-level event Node.js emits when a Promise rejects but nothing (`.catch()` or `try/catch`) ever handles that rejection. Listening to `process.on('unhandledRejection', handler)` lets you log/alert on these otherwise-silent failures. In modern Node.js, unhandled rejections can even crash the process by default (`--unhandled-rejections=strict`), so catching them matters for production stability.

**Q4. How do custom Error classes (extending `Error`) help with error handling?**

**A.** They let you attach structured metadata (status codes, error codes, "is this retryable" flags, which field failed validation) directly to the error object, and let `catch` blocks use `instanceof` checks to handle different failure types differently — e.g., returning 400 for validation errors vs 502 for upstream gateway failures — instead of parsing error message strings.

**Q5. What's the role of Express's 4-argument error-handling middleware?**

**A.** Express specifically recognizes middleware functions with the signature `(err, req, res, next)` as ERROR handlers, distinct from normal `(req, res, next)` middleware. Calling `next(err)` anywhere in the request chain skips all remaining normal middleware and jumps straight to the nearest matching error-handling middleware, centralizing error-to-HTTP-response translation in one place instead of duplicating it in every route.

**Q. Tricky interview question**

```javascript
async function risky() {
  try {
    throw new Error('inner error');
  } finally {
    return 'finally value';  // notice: return inside finally!
  }
}

risky().then(console.log).catch(console.error);
```
What is logged?

**A.**

```
finally value
```
**Explanation:** This is a famous JS gotcha — a `return` statement inside a `finally` block OVERRIDES any pending exception (or return value) from the `try`/`catch`. Even though `try` threw an error that would normally propagate and reject the promise, the `finally` block's explicit `return` SWALLOWS that error entirely and makes the function resolve successfully with `'finally value'` instead. This is considered bad practice precisely because it can silently hide real errors — interviewers use this to test whether you understand `finally`'s override behavior.

## [200. Promise.all + Promise.allSettled](../08-async-patterns/200-promise.all-and-promise.allsettled.md)

**Q1. What's the key behavioral difference between `Promise.all` and `Promise.allSettled`?**

**A.** `Promise.all` rejects as soon as ANY input promise rejects, discarding visibility into the others (fail-fast). `Promise.allSettled` ALWAYS resolves once every promise has settled, giving you a full array of per-promise outcomes (`fulfilled` with `value`, or `rejected` with `reason`) — it never itself rejects.

**Q2. Does `Promise.all` preserve the order of results?**

**A.** Yes — the resulting array's order matches the INPUT array's order, not the order in which the promises actually resolved. So `Promise.all([slowOne, fastOne])` gives `[slowOneResult, fastOneResult]` even if `fastOne` finishes first internally.

**Q3. If one promise in `Promise.all` rejects, do the others stop running?**

**A.** No. JavaScript promises cannot be cancelled once started. The other promises continue their underlying async work to completion (and any side effects they cause, like API calls, still happen) — `Promise.all` simply stops waiting for them and settles immediately with the rejection, ignoring their eventual results.

**Q4. When would you choose `Promise.race` over `Promise.all`/`allSettled`?**

**A.** `Promise.race` settles as soon as the FIRST promise settles (whether fulfilled or rejected) — useful for implementing timeouts (`Promise.race([actualOperation(), timeoutPromise(5000)])`) or "fastest wins" scenarios like querying multiple redundant servers and using whichever responds first.

**Q5. How do you implement a global timeout for an async operation using these Promise combinators?**

**A.** Create a promise that rejects after N milliseconds via `setTimeout`, then race it against the real operation: `const result = await Promise.race([realOperation(), new Promise((_, reject) => setTimeout(() => reject(new Error('Timeout')), 5000))])`. If `realOperation` doesn't settle within 5 seconds, the timeout promise wins the race and the overall `await` throws a timeout error.

**Q. Tricky interview question**

```javascript
const p1 = new Promise((res) => setTimeout(() => res('A'), 100));
const p2 = new Promise((_, rej) => setTimeout(() => rej('B failed'), 50));
const p3 = new Promise((res) => setTimeout(() => res('C'), 200));

Promise.all([p1, p2, p3])
  .then((results) => console.log('all:', results))
  .catch((err) => console.log('caught:', err));

// Does p3's setTimeout callback still fire even though Promise.all already rejected?
```

**A.** Yes — `p3`'s `setTimeout` still fires after 200ms and resolves `p3` internally, even though `Promise.all` already rejected at the 50ms mark with `"caught: B failed"`.** `Promise.all` rejecting does NOT cancel or stop the other promises' underlying work — JavaScript has no built-in mechanism to "cancel" a Promise. `p1` and `p3` continue running to completion regardless; `Promise.all` simply ignores their eventual results because it already settled (rejected) at `p2`'s failure point. This is a key gotcha: `Promise.all` failing fast does NOT mean the other operations stop — if they have side effects (like an API call or DB write), those side effects still happen even though you've "moved on" from that `Promise.all` call.

## [201. Async Iterators in Node](../08-async-patterns/201-async-iterators-in-node.md)

**Q1. What is the difference between a regular iterator and an async iterator?**

**A.** A regular iterator's `next()` method returns `{value, done}` synchronously. An async iterator's `next()` returns a `Promise<{value, done}>` — the value/done status isn't known until that promise resolves. Regular iterables are consumed with `for...of`; async iterables need `for await...of` to properly await each `next()` call.

**Q2. How do you create a custom async iterable?**

**A.** Either write an `async function*` (async generator function) — the easiest way, where `yield` produces each value — or manually implement `[Symbol.asyncIterator]()` on an object, returning an object with a `next()` method that returns a Promise resolving to `{value, done}`.

**Q3. Why are async iterators memory-efficient for pagination compared to fetching everything upfront?**

**A.** Because each `next()` call only fetches/produces ONE item (or one page) at a time, on demand — the consumer processes it and then the next item is requested. Unlike `Promise.all` or loading an entire dataset into an array first, memory usage stays bounded to roughly one page/item's worth of data, regardless of how large the total dataset is.

**Q4. Are Node.js Readable streams async-iterable?**

**A.** Yes — since Node.js 10+, `Readable` streams implement `Symbol.asyncIterator`, so you can write `for await (const chunk of readableStream) { ... }` directly instead of manually attaching `'data'`/`'end'` event listeners, making stream consumption read like simple sequential code.

**Q5. What happens if you `break` out of a `for await...of` loop early?**

**A.** JavaScript calls the underlying async iterator's `.return()` method (if it has one), signaling the generator/iterator to clean up — any `finally` block inside an async generator still executing at a `yield` point will run before the generator is fully closed. This ensures resources (DB connections, file handles, cursors) tied to the generator are properly released even on early exit.

**Q. Tricky interview question**

```javascript
async function* gen() {
  try {
    yield 1;
    yield 2;
    yield 3;
  } finally {
    console.log('cleanup ran');
  }
}

async function main() {
  for await (const val of gen()) {
    console.log(val);
    if (val === 2) break;  // early exit
  }
}
main();
```
What is logged?

**A.**

```
1
2
cleanup ran
```
**Explanation:** When a `for await...of` loop exits early via `break`, JavaScript automatically calls the generator's `.return()` method, which causes the generator function to behave as if a `return` statement executed at the current `yield` point — this triggers any pending `finally` block inside the generator BEFORE the loop fully exits. So `3` is never yielded/logged (we broke before reaching it), but `'cleanup ran'` still prints because the `finally` block runs as part of properly closing the generator — this cleanup guarantee is why generators are safe to use for resources needing teardown (like closing a DB cursor or file handle).

## [202. Event-Driven Pattern](../08-async-patterns/202-event-driven-pattern.md)

**Q1. What is `EventEmitter` and why is it central to Node.js?**

**A.** `EventEmitter` is Node's core class (from the `events` module) implementing the publish-subscribe pattern: `.on()` registers listeners, `.emit()` triggers them. It's central because Node's I/O-heavy, async-first design relies heavily on events to signal when things happen (data arrived, request received, stream ended) — HTTP servers, streams, child processes, and many other core APIs all extend `EventEmitter`.

**Q2. What happens if you emit an `'error'` event with no listeners attached?**

**A.** Node.js treats `'error'` as a special event — if nothing is listening for it when it's emitted, Node throws the error and CRASHES the process (unlike any other event name, where emitting with no listeners is simply a no-op). This is a deliberate safety mechanism forcing developers to explicitly handle errors on any EventEmitter-based object.

**Q3. Is `emitter.emit()` synchronous or asynchronous?**

**A.** Synchronous. All registered listeners for that event are called immediately, one after another, in the order they were registered, and `emit()` doesn't return until every listener has finished running (unless a listener itself kicks off separate async work, which `emit()` doesn't wait for).

**Q4. What's the difference between `.on()` and `.once()`?**

**A.** `.on(event, handler)` registers a listener that runs EVERY time the event is emitted. `.once(event, handler)` registers a listener that runs only on the FIRST emission of that event, then automatically removes itself — useful for one-time setup reactions like "the first time this connects."

**Q5. How do you prevent memory leaks with EventEmitter?**

**A.** Always remove listeners you no longer need via `.off()`/`.removeListener()`, especially in long-running processes or when creating new emitter instances repeatedly (e.g., per-request) without cleanup. Node's default max-listener warning (10 per event) is a safety net that surfaces potential leaks — you can raise it with `setMaxListeners()` if genuinely needed, but it's usually a signal to review your cleanup logic instead.

**Q. Tricky interview question**

```javascript
const EventEmitter = require('events');
const emitter = new EventEmitter();

emitter.on('data', (val) => console.log('Listener 1:', val));
emitter.emit('data', 'first');

emitter.on('data', (val) => console.log('Listener 2:', val));
emitter.emit('data', 'second');
```
What is logged?

**A.**

```
Listener 1: first
Listener 1: second
Listener 2: second
```
**Explanation:** The first `emit('data', 'first')` call only triggers listeners registered BEFORE it ran — only "Listener 1" exists at that point. "Listener 2" is registered AFTER the first emit already happened, so it never sees `'first'`. The second `emit('data', 'second')` call now has BOTH listeners registered, so both fire. This demonstrates that `EventEmitter` doesn't "replay" past events to newly added listeners — a listener only reacts to events emitted AFTER it was registered, never before.

## [203. Observer Pattern in Node](../08-async-patterns/203-observer-pattern-in-node.md)

**Q1. How does Node's `EventEmitter` relate to the classic Observer design pattern?**

**A.** `EventEmitter` IS a generalized, built-in implementation of the Observer pattern — `.on(event, fn)` is "subscribe," `.emit(event, data)` is "notify all subscribers," and `.off(event, fn)` is "unsubscribe." Instead of implementing subscribe/notify/unsubscribe by hand for every subject class, Node.js developers simply extend `EventEmitter`.

**Q2. What's the key benefit of the Observer pattern over direct method calls between components?**

**A.** Decoupling — the subject (emitter) doesn't need compile-time or runtime knowledge of which specific observers exist; it just announces "this happened." New observers can subscribe without the subject's code changing at all, which is critical for extensible, plugin-style, or event-sourced architectures.

**Q3. What's a real risk of the Observer pattern if observers aren't properly cleaned up?**

**A.** Memory/listener leaks — if short-lived objects (e.g., per-request handlers) subscribe to a long-lived, application-wide emitter but never unsubscribe, the list of listeners grows unbounded over the application's lifetime, consuming memory and potentially causing stale/dead observers to still run on every future event.

**Q4. Does one observer throwing an error affect other observers of the same event?**

**A.** With Node's `EventEmitter`, yes — since `emit()` calls listeners synchronously in registration order with no internal error isolation, an uncaught exception in one listener stops the remaining listeners (for that same `emit()` call) from running. Each listener should handle its own errors internally (try/catch) to avoid affecting sibling observers.

**Q5. Give an example of where the Observer pattern is a better fit than a Promise-based approach.**

**A.** When MULTIPLE, independent, and potentially dynamically-changing consumers need to react to the SAME event repeatedly over the lifetime of an object (e.g., "every time this stock's price changes, notify all currently-subscribed dashboards"). Promises represent a SINGLE eventual value and settle once — they're not designed for repeated, ongoing, one-to-many notifications, which is exactly what EventEmitter/Observer excels at.

**Q. Tricky interview question**

```javascript
const EventEmitter = require('events');
const subject = new EventEmitter();

subject.on('update', () => { throw new Error('Observer 1 failed'); });
subject.on('update', () => console.log('Observer 2 ran'));

try {
  subject.emit('update');
} catch (err) {
  console.log('Caught:', err.message);
}
```
What is logged? Does "Observer 2 ran" print?

**A.**

```
Caught: Observer 1 failed
```
**"Observer 2 ran" does NOT print.** Because `emit()` calls listeners SYNCHRONOUSLY and in order, an uncaught `throw` inside Observer 1's callback propagates straight up through `emit()` itself (since there's no internal try/catch wrapping each listener call) — this immediately stops the `emit()` call from proceeding to Observer 2. The outer `try/catch` around `subject.emit('update')` catches the error, but by then Observer 2 was never reached. This is an important interview point: **one misbehaving observer can silently prevent other observers from running** in the same event emission — which is why production code should wrap observer bodies in their OWN try/catch, not rely on the emitter's caller to catch and continue.

## [204. Queue Pattern in Node](../08-async-patterns/204-queue-pattern-in-node.md)

**Q1. What's the difference between an in-process concurrency queue and a cross-process job queue?**

**A.** An in-process concurrency queue (e.g., `p-limit`) just throttles how many async operations run simultaneously WITHIN the same running Node.js process — useful for batch API calls. A cross-process job queue (BullMQ, RabbitMQ, SQS) persists jobs in a durable external store (Redis, a message broker) so separate worker processes — potentially on different machines — can consume and process them independently, surviving even if the producer process crashes.

**Q2. Why return `202 Accepted` instead of `200 OK` after enqueuing a job?**

**A.** `202 Accepted` specifically communicates "the request has been accepted for processing, but processing is not complete" — it's the semantically correct HTTP status for async/queued work, distinguishing it from `200 OK` which implies the requested action is already fully done.

**Q3. How do retries and backoff work in a job queue, and why do they matter?**

**A.** When a job's processing function throws, the queue can automatically re-attempt it up to a configured number of times (`attempts`), waiting an increasing delay between attempts (`backoff`, often exponential) to avoid hammering a struggling downstream service. This handles transient failures (brief network blips, temporary rate limits) gracefully without losing work, while eventually giving up (and often moving to a "dead letter" queue) if the failure persists.

**Q4. What happens to jobs if the worker process crashes mid-processing?**

**A.** It depends on the queue system's guarantees, but most production job queues (BullMQ, RabbitMQ with acknowledgements, SQS) only remove a job from the queue once the worker explicitly ACKNOWLEDGES successful completion. If the worker crashes before acknowledging, the job becomes visible again (after a timeout) and another worker instance can pick it up — this "at-least-once" delivery guarantee means your job processing logic should ideally be idempotent (safe to run more than once).

**Q5. When would you choose an in-process queue (like `p-limit`) over a full job queue system (like BullMQ)?**

**A.** Use an in-process concurrency limiter when the work is short-lived, doesn't need to survive a process restart, and completes within the lifetime of the current request/script (e.g., throttling 1,000 outbound API calls during a single data-sync script). Use a full job queue system when work needs to be durable (survive crashes/restarts), processed by separate worker processes/machines, retried reliably, or decoupled entirely from the request/response cycle (background jobs, scheduled tasks, fan-out processing).

**Q. Tricky interview question**

**Question:** Your worker processes jobs with `concurrency: 5`. A particular job calls an external API that occasionally takes 30 seconds to respond (vs the usual 200ms). What happens to the OTHER jobs in the queue while this slow job is running?

**A.** With `concurrency: 5`, the worker can process up to 5 jobs **simultaneously** — the slow job occupies ONE of those 5 concurrent "slots," but the other 4 slots continue picking up and processing new jobs from the queue independently. The slow job does NOT block the entire worker (that would only happen if it were doing synchronous, CPU-blocking work on the Event Loop itself, or if concurrency were set to 1). However, if MANY jobs happen to be slow simultaneously, all 5 slots could eventually be occupied by slow jobs, effectively stalling new job pickup until one frees up — this is why monitoring queue depth and worker slot utilization matters in production, and why setting a reasonable job-level timeout (so a stuck job doesn't hold a slot forever) is a common safeguard.

## [205. Worker Threads for CPU Tasks](../08-async-patterns/205-worker-threads-for-cpu-tasks.md)

**Q1. Why can't you just use async/await or Promises to avoid blocking the Event Loop with CPU-heavy work?**

**A.** Because async/await and Promises only provide concurrency for I/O-bound operations — they don't make SYNCHRONOUS CPU computation (like a tight loop, recursive Fibonacci, or JSON parsing a huge string) run in the background. The code inside an `await`ed function still executes synchronously on the SAME main thread when it actually runs; if that code is CPU-heavy, it blocks the Event Loop regardless of `async`/`await` syntax. Worker Threads are needed for genuine parallelism of CPU-bound work.

**Q2. How do the main thread and a worker thread communicate?**

**A.** Via message passing — `worker.postMessage(data)` sends data from main to worker (received via `parentPort.on('message', ...)` inside the worker file), and `parentPort.postMessage(result)` sends data back (received via `worker.on('message', ...)` on the main thread). Data is structured-cloned (copied), not shared by reference, unless you explicitly use `SharedArrayBuffer`.

**Q3. What's the difference between Worker Threads and the Cluster module?**

**A.** Worker Threads run multiple threads WITHIN a single process, sharing the same process memory space (though JS values aren't shared by default — only via explicit mechanisms), ideal for CPU-bound parallelism within one app instance. The Cluster module forks multiple SEPARATE OS processes, each with its own memory space and its own V8 instance, typically used to utilize multiple CPU cores for handling MORE CONCURRENT HTTP CONNECTIONS (not necessarily CPU-heavy work) via load balancing across processes.

**Q4. Why is maintaining a worker pool better than spawning a new worker per task?**

**A.** Spawning a thread has real overhead — creating a new V8 instance, initializing the JS runtime inside it takes measurable time (often tens of milliseconds) and memory. A pool pre-spawns a fixed number of workers once and reuses them for many tasks over time, amortizing that startup cost and avoiding the risk of unbounded resource usage if many requests arrive simultaneously.

**Q5. Can Worker Threads directly share JavaScript objects/variables with the main thread?**

**A.** No — by default, data passed via `postMessage` is structured-cloned (deep-copied), meaning changes in one thread don't automatically appear in the other. For genuinely shared, mutable binary data across threads, Node.js supports `SharedArrayBuffer` combined with `Atomics` for safe concurrent access, but regular JS objects/closures are never implicitly shared between threads.

**Q. Tricky interview question**

**Question:** You spawn a Worker Thread to compute something CPU-heavy. While it's running, you make an HTTP request from the MAIN thread to an external API. Does the worker's CPU-heavy computation delay that HTTP request's response?

**A.** No.** Because the worker runs on a genuinely separate OS thread with its own V8 instance and its own Event Loop, its CPU-bound computation does NOT occupy the main thread's Event Loop at all. The main thread remains completely free to process the HTTP request's async I/O (sending the request, awaiting the response) concurrently with the worker's computation. This is the entire point of Worker Threads — true parallelism for CPU work, running alongside (not blocking) the main thread's normal async I/O handling. Contrast this with running the same heavy computation directly ON the main thread: THAT would block the Event Loop, delaying every other operation, including that HTTP request, until the computation finished.

## [206. Cluster for Multi-Core](../08-async-patterns/206-cluster-for-multi-core.md)

**Q1. Why does a single Node.js process fail to use all CPU cores on a machine?**

**A.** Node.js's JavaScript execution (the Event Loop and your JS code) runs on a single main thread by design — even though libuv's internal thread pool handles some I/O operations in the background, your actual application logic only executes on that one thread, which the OS schedules onto exactly one CPU core at a time. To use multiple cores for your application logic, you need multiple OS processes (cluster) or threads (worker_threads).

**Q2. How does the `cluster` module let multiple processes listen on the same port?**

**A.** The primary (master) process actually creates the listening socket and, instead of handling connections itself, distributes incoming connections to worker processes (via internal IPC and file descriptor passing) — from the outside, it looks like one server on one port, but internally the primary is load-balancing across N independent worker processes, each running its own copy of your server code.

**Q3. Do clustered workers share memory or state?**

**A.** No — each worker is a fully separate OS process with its own isolated memory space. In-memory variables, caches, or session stores in one worker are NOT visible to other workers. Any state that needs to be consistent across all workers (sessions, rate-limit counters, caches) must live in an external shared store like Redis or a database.

**Q4. What's the difference between using `cluster` directly vs using PM2's cluster mode?**

**A.** `cluster` is Node's low-level core module requiring you to hand-write the fork/restart/shutdown logic yourself. PM2 (a popular process manager) wraps this same underlying mechanism but adds production-grade features out of the box: automatic restarts on crash, zero-downtime reloads, log aggregation, monitoring, and a simple CLI (`pm2 start app.js -i max`) — most production teams use PM2 (or similar tools/Kubernetes-level orchestration) rather than hand-rolling cluster bootstrap code.

**Q5. Does clustering help with a single request that needs heavy CPU computation?**

**A.** Not directly — clustering increases how many CONCURRENT requests your server can handle in parallel (each worker handles its own requests on its own core), but it doesn't split ONE request's computation across multiple workers. For a single CPU-heavy task within one request, you'd combine clustering (for overall throughput) with Worker Threads (to offload that specific task within a worker so it doesn't block that worker's Event Loop).

**Q. Tricky interview question**

**Question:** You have an 8-core machine running a clustered Node.js app with 8 workers. A single incoming request triggers a CPU-heavy synchronous computation taking 2 seconds. How many OTHER requests can be affected during those 2 seconds?

**A.** Only requests routed to **that SAME worker process** are blocked for those 2 seconds — the other 7 worker processes, each with their own independent Event Loop, continue handling their own assigned requests completely unaffected. This is the key benefit of clustering: it CONTAINS the blast radius of one worker's blocking operation to roughly `1/N` of your total capacity (here, 1/8), rather than the whole server freezing as it would with a single, non-clustered process. However, it's still NOT a fix for CPU-heavy code — within that one affected worker, every request routed to it during those 2 seconds still has to wait; the real fix for genuinely CPU-heavy per-request work is Worker Threads INSIDE each worker process, combined with clustering for overall throughput.

## [207. PM2 — Process Manager](../08-async-patterns/207-pm2-process-manager.md)

**Q1. What problem does PM2 solve that plain `node app.js` doesn't?**

**A.** Plain `node app.js` has no automatic crash recovery (if it crashes, it stays down), no built-in multi-core utilization (requires hand-writing `cluster` module code), no log management, and no zero-downtime deployment mechanism. PM2 wraps all of this into simple CLI commands (`pm2 start`, `-i max`, `pm2 reload`, `pm2 logs`), making it a standard tool for running Node.js in production.

**Q2. What's the difference between `pm2 restart` and `pm2 reload`?**

**A.** `pm2 restart` stops and starts instances (potentially with a brief gap where that instance isn't serving). `pm2 reload` is specifically designed for ZERO-downtime restarts in cluster mode — it starts new instances before stopping old ones, one at a time, ensuring there's always at least one instance available to serve traffic throughout the entire deployment.

**Q3. How does `instances: 'max'` relate to the `cluster` module?**

**A.** Under the hood, PM2's cluster mode (`exec_mode: 'cluster'`, `instances: 'max'`) uses Node's native `cluster` module exactly as you would by hand — it forks one worker per CPU core, all listening on the same port, load-balanced by the primary process. PM2 just automates the fork/restart/monitoring logic so you don't write that bootstrap code yourself.

**Q4. Why is `max_memory_restart` useful in production?**

**A.** It automatically restarts an instance if it exceeds a configured memory threshold (e.g., `500M`), acting as a safety net against memory leaks — rather than letting a leaking process slowly consume all available RAM (potentially crashing the whole machine or triggering an OOM-kill of unrelated processes), PM2 proactively restarts just that one instance, limiting the damage.

**Q5. What commands would you use to make PM2-managed apps survive a server reboot?**

**A.** Run `pm2 save` to persist the current list of running apps/configuration, then `pm2 startup` (run once per machine) to generate and install a system startup script (systemd/init.d, depending on OS) that automatically runs `pm2 resurrect` on boot, restoring all previously-saved apps without manual intervention.

**Q. Tricky interview question**

**Question:** You run `pm2 start app.js -i max` on an 8-core machine, then `pm2 reload app`. During the reload, is there ANY moment where zero instances are handling requests (i.e., actual downtime)?

**A.** No, that's the entire point of `pm2 reload` (as opposed to `pm2 restart`).** `reload` performs a ROLLING restart: it starts a replacement instance, waits for it to be ready (listening), THEN stops exactly one of the old instances — repeating this one-at-a-time for all 8 instances. At every moment during this process, at least 7 (and briefly 9, during the brief overlap of starting the new one before stopping the old one) instances are actively serving traffic. Contrast this with `pm2 restart`, which stops then starts each instance WITHOUT that overlap guarantee in older PM2 behavior for fork mode — in cluster mode specifically, `reload` is the command that guarantees true zero-downtime, which is why it's the recommended command for production deploys, not `restart`.
