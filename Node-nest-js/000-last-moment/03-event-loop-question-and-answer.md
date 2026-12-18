# Event Loop Q&A

## Important scenario Q&A

**Q. A recurring callback causes timers and requests to stall. What do you measure first?**

**A.** Observe event-loop delay and capture a CPU profile. Replace repeated immediate scheduling with bounded work that yields appropriately.

## [66. Event Loop — Complete Guide](../03-event-loop/66-event-loop.md)

**Q1. What is the Event Loop and why does Node.js need it?**

**A.** The Event Loop is a mechanism that makes Node.js non-blocking despite being single-threaded. It monitors: the call stack (sync code), callback queues (timers, I/O callbacks), and microtask queues (nextTick, Promises). When the call stack is empty, it picks the next callback to execute. Node.js needs it because instead of blocking while waiting for I/O (like threads do), it registers a callback and continues. The Event Loop picks up the callback when I/O completes.

**Q2. What are the 6 phases of the Event Loop?**

**A.** (1) Timers: runs `setTimeout` + `setInterval` callbacks. (2) Pending Callbacks: I/O callbacks deferred from previous iteration. (3) Idle/Prepare: internal use. (4) Poll: retrieves new I/O events, executes callbacks — blocks here waiting if nothing else is pending. (5) Check: runs `setImmediate` callbacks. (6) Close Callbacks: socket/stream close events. Between phases: microtasks run (process.nextTick first, then Promises).

**Q3. What is the order of execution: setTimeout, setImmediate, nextTick, Promise?**

**A.** Order: (1) `process.nextTick` — microtask, highest priority, runs between any two phases. (2) `Promise.then` — microtask, runs after all nextTick callbacks. (3) `setTimeout(fn, 0)` — Timers phase. (4) `setImmediate` — Check phase. Note: setImmediate vs setTimeout order in main script is non-deterministic, but inside an I/O callback, setImmediate ALWAYS runs first.

**Q4. What does "blocking the Event Loop" mean? How do you avoid it?**

**A.** Blocking means running synchronous CPU-heavy code that takes long enough to delay the Event Loop from processing other callbacks. During this time, ALL other requests wait. Common causes: `JSON.parse` on huge objects, regex backtracking, crypto operations, `fs.readFileSync` in request handlers. Fixes: (1) Async I/O APIs (`fs.readFile` not `fs.readFileSync`), (2) Worker Threads for CPU-heavy work, (3) Break up large loops with `setImmediate`.

**Q5. Why does process.nextTick run before Promise callbacks?**

**A.** Both are microtasks but `process.nextTick` has its own queue that's processed first, then the Promise microtask queue. This is by design in Node.js — `nextTick` was introduced before Promises and was given higher priority. Practical implication: if you schedule both `process.nextTick` and `Promise.resolve().then`, nextTick always runs first. Be careful with recursive `process.nextTick` calls — they can starve I/O callbacks (nextTick queue must drain completely before moving forward).

**Q. Tricky interview question**

**What is the output of this code? Explain why:**

```javascript
setTimeout(() => console.log('timeout'), 0);
setImmediate(() => console.log('immediate'));
Promise.resolve().then(() => console.log('promise'));
process.nextTick(() => console.log('nextTick'));
console.log('sync');
```

**A.**

```
sync
nextTick
promise
immediate  (or timeout — ORDER NOT GUARANTEED in main script)
timeout    (or immediate)
```

**Explanation:** (1) `sync` — synchronous, runs first always. (2) `nextTick` — microtask, runs before any Event Loop phase. (3) `promise` — microtask (Promise), runs after nextTick, before phases. (4) `immediate` and `timeout` — their order is **not guaranteed** in the main script (outside I/O callbacks). It depends on how fast the OS timer fires. **However**: Inside an I/O callback (like `fs.readFile`), `setImmediate` ALWAYS comes before `setTimeout(0)` because we've already passed the Timers phase.

## [67. Event Loop Phases — Deep Dive](../03-event-loop/67-event-loop-phases.md)

**Q1. What is the POLL phase and why is it the most important?**

**A.** The POLL phase (phase 4) is where Node.js spends most of its time. It: (1) retrieves completed I/O events from the OS (epoll/kqueue/IOCP), (2) executes their callbacks (file reads, network responses, database responses), (3) blocks and waits if poll queue is empty and no timers are due — this is how Node.js waits for new I/O without busy-waiting. Most of your application code runs in the POLL phase (db query callbacks, HTTP request handlers, file operation callbacks). It's the heart of Node.js's non-blocking model.

**Q2. What happens between phases?**

**A.** Between each phase, Node.js drains the **microtask queues** completely: (1) First: all `process.nextTick()` callbacks (in the order queued). (2) Then: all `Promise.then()` callbacks. If a nextTick or Promise callback schedules more nextTick/Promise callbacks, those also run before moving to the next phase. This means microtasks always run "at the end of the current operation, before the next phase." The critical implication: an infinite loop of `process.nextTick` callbacks starves the Event Loop — I/O callbacks never get to run.

**Q3. What is the difference between `process.nextTick` and `Promise.then` timing?**

**A.** Both are microtasks running between phases, but `process.nextTick` has its own queue processed FIRST, before the Promise microtask queue. This is historical (nextTick predates Promises in Node.js) and preserved for backwards compatibility. Example: if you schedule both `process.nextTick(fn1)` and `Promise.resolve().then(fn2)`, `fn1` always runs before `fn2`. If `fn1` itself calls `process.nextTick(fn3)`, then `fn3` also runs before `fn2` (nextTick queue drains completely first).

**Q4. When would you use `setImmediate` vs `setTimeout(fn, 0)`?**

**A.** Use `setImmediate` when: (1) you want to run code after current I/O callbacks complete (same iteration), (2) breaking up CPU work in chunks where I/O should interleave, (3) performance matters (CHECK phase is directly after POLL). Use `setTimeout(fn, 0)` when: (1) compatibility (all environments have setTimeout, not all have setImmediate), (2) you want browser-compatible code, (3) the exact phase doesn't matter, just "next async slot." Key rule: inside I/O callbacks, use `setImmediate` — it's unambiguous. In main script: either works, but `setImmediate` is cleaner if you specifically want "after I/O."

**Q5. What is timer resolution and why does `setTimeout(fn, 0)` not fire at exactly 0ms?**

**A.** `setTimeout(fn, 0)` sets a minimum delay of 0ms, but the actual minimum in Node.js is typically 1ms (spec says minimum 4ms in browsers). The TIMERS phase only runs callbacks whose threshold HAS PASSED — not exactly when it passes. If Node.js is busy processing I/O callbacks when the timer fires, the timer callback waits until the POLL phase completes and the loop returns to TIMERS. Additionally, OS timer resolution varies (~1-10ms). So `setTimeout(fn, 0)` might actually fire anywhere from 1-15ms after being scheduled. For precise timing, use `process.hrtime()` for measurement and accept scheduling imprecision.

**Q. Tricky interview question**

**Q: Why does `setImmediate` always run before `setTimeout(fn, 0)` inside an I/O callback?**

**A.** When inside an I/O callback, you're currently in the **POLL** phase (phase 4). The Event Loop has already passed the **TIMERS** phase (phase 1) for this iteration. After POLL, the Loop goes to **CHECK** phase (phase 5) where `setImmediate` callbacks run — WITHOUT looping back to TIMERS first. `setTimeout(fn, 0)` must wait for the next iteration's TIMERS phase. So the sequence inside an I/O callback: current POLL → microtasks → CHECK (setImmediate runs!) → CLOSE → back to TIMERS (setTimeout runs). This is why inside I/O, `setImmediate` is guaranteed to run before `setTimeout(fn, 0)`.

## [68. Phase 1 — Timers](../03-event-loop/68-phase-1-timers.md)

**Q1. Is `setTimeout(fn, 1000)` guaranteed to run exactly after 1000ms?**

**A.** No. It's a **minimum** delay. The actual firing time depends on: (1) whether the event loop is busy with synchronous code or blocked operations when the timer expires, (2) how many other timers/microtasks need to run first, (3) OS-level timer resolution (not perfectly precise). The callback runs "no earlier than" the specified delay, possibly later.

**Q2. What determines the order multiple `setTimeout` calls run in?**

**A.** Primarily by expiry time (shorter delay runs first). If two timers have the SAME delay and were registered in the same tick, they run in the order they were registered (FIFO) — Node maintains them in a sorted internal list.

**Q3. What's the difference between `setTimeout` and `setInterval`?**

**A.** `setTimeout(fn, delay)` runs `fn` ONCE after the delay. `setInterval(fn, delay)` runs `fn` REPEATEDLY every `delay` ms until `clearInterval()` is called. Internally, `setInterval` re-schedules itself in the Timers phase after each execution — if the previous execution takes longer than the interval, the next one is delayed (no overlapping runs by default).

**Q4. Why might a `setTimeout(fn, 0)` sometimes take longer than 1ms to actually fire?**

**A.** Because even with `0` or very small delays, the callback can only run in the Timers phase, which only happens after: (a) current synchronous code finishes, (b) all pending microtasks (nextTick, Promises) drain, (c) the event loop actually cycles back to the Timers phase. If there's other work queued (I/O callbacks, other timers), the 0ms timer waits its turn.

**Q5. How do you cancel a scheduled timer, and why is it important to do so?**

**A.** Use `clearTimeout(timerId)` or `clearInterval(timerId)`, where `timerId` is the value returned by `setTimeout`/`setInterval`. It's important because: (1) prevents unnecessary callback execution after the operation it was guarding is already done, (2) prevents memory leaks from closures held by the timer, (3) with `setInterval`, forgetting to clear it keeps the process alive forever (Node won't exit) unless you call `.unref()` on it.

**Q. Tricky interview question**

```javascript
setTimeout(() => console.log('A'), 100);
setTimeout(() => console.log('B'), 100);
setTimeout(() => console.log('C'), 50);
console.log('D');
```

**A.** Output: `D`, `C`, `A`, `B`. Explanation: `D` runs first (sync code). Then the Timers phase checks the timer list sorted by expiry — `C` (50ms) expires first, so it runs. `A` and `B` both have 100ms delay and were registered in that order — when both expire, Node runs them in **registration order** (FIFO for timers with equal expiry), so `A` before `B`.

## [69. Phase 2 — Pending Callbacks](../03-event-loop/69-phase-2-pending-callbacks.md)

**Q1. What runs in the Pending Callbacks phase?**

**A.** I/O callbacks deferred from the previous loop iteration — most notably certain low-level TCP error callbacks (like `ECONNREFUSED`) that libuv chooses to execute at a predictable point rather than immediately. It's a smaller, often-overlooked phase compared to Timers, Poll, and Check.

**Q2. How is Pending Callbacks different from the Poll phase?**

**A.** Poll phase handles NEW I/O events — actively retrieving new completed I/O operations and executing their callbacks (and it's where the event loop can "block" waiting for I/O if nothing else is queued). Pending Callbacks specifically handles a smaller category of DEFERRED callbacks (mostly error-related) carried over from the prior iteration. Poll is the main workhorse phase; Pending Callbacks is a narrower, specialized one.

**Q3. Why doesn't libuv just run the error callback immediately when the error occurs?**

**A.** To maintain predictable, consistent ordering guarantees within the event loop's phase-based execution model. Running error callbacks immediately (interrupting whatever phase is currently executing) would break the event loop's deterministic phase-by-phase execution and make reasoning about callback order much harder for both Node internals and application developers.

**Q4. Do application developers usually need to think about this phase directly?**

**A.** Rarely. Most developers just attach `.on('error', ...)` handlers and don't need to reason about WHICH phase the callback executes in. Understanding this phase mainly matters for: (1) deep debugging of event loop timing issues, (2) interview questions about the full 6-phase model, (3) understanding libuv/Node internals for contributing to core or writing native addons.

**Q5. What happens if a socket's error event has no listener?**

**A.** Node treats it as an uncaught exception and crashes the process (unless a global `process.on('uncaughtException')` handler is present, which is generally discouraged as the primary error-handling strategy). This is why EVERY socket/stream that can error must have an `'error'` listener attached — it's one of Node's strictest conventions.

**Q. Tricky interview question**

```javascript
const net = require('net');
console.log('A');
const socket = net.createConnection({ port: 54321 }); // nothing listening
socket.on('error', () => console.log('B'));
setTimeout(() => console.log('C'), 0);
console.log('D');
```

**A.** Output: `A`, `D`, then `B` and `C` in an order that can vary slightly by platform/timing but is typically `C` (timer, Phase 1) before `B` (pending callback / error, later phase) — because Timers phase (Phase 1) comes before Pending Callbacks (Phase 2) in the event loop cycle, assuming both become ready in roughly the same iteration. In practice, the exact interleaving of connection-refused errors vs timers is not something application code should depend on — the key interview point is recognizing `A`/`D` (sync) always come first, and `B`/`C` are both deferred.

## [70. Phase 3 — Idle + Prepare](../03-event-loop/70-phase-3-idle-and-prepare.md)

**Q1. What do the Idle and Prepare phases do?**

**A.** They're internal libuv bookkeeping phases between Pending Callbacks and Poll. Prepare calculates things like how long the Poll phase should block waiting for I/O (based on the nearest timer). Idle is a largely vestigial phase historically used for idle-handle callbacks. Neither is exposed to JavaScript — no API lets you schedule work specifically in these phases.

**Q2. Why does Node.js even mention Idle/Prepare if they're not usable?**

**A.** Because they're part of libuv's actual internal event loop implementation (the C library Node is built on) — understanding the complete picture helps explain behaviors like "how does Poll know not to block forever when a timer is about to fire" (answer: Prepare phase calculates the poll timeout). It's foundational knowledge for deep Node.js/systems interviews even though it's not actionable application code.

**Q3. What's the closest practical alternative if you want "run when idle" behavior?**

**A.** `setImmediate()` is the closest practical tool — it runs in the Check phase, after the current Poll phase's I/O callbacks, giving you a "run soon, after current I/O" semantic. For true CPU-idle detection, you'd need OS-level profiling, not an Event Loop phase hook.

**Q4. Does the order Prepare → Poll matter for understanding setTimeout accuracy?**

**A.** Yes — Prepare's calculation of the Poll timeout is WHY `setTimeout` callbacks fire reasonably close to their scheduled time even when Poll could otherwise block indefinitely waiting for I/O. If Prepare didn't calculate "wake up by X ms to check the next timer," long I/O waits could unpredictably delay timers far beyond the busy-loop blocking that normally causes trouble.

**Q5. In an event loop diagram, where do Idle/Prepare sit?**

**A.** Between Pending Callbacks (Phase 2) and Poll (Phase 4) — so the full order is: Timers → Pending Callbacks → Idle/Prepare → Poll → Check → Close Callbacks, looping back to Timers.

**Q. Tricky interview question**

**Q: Interviewer asks: "Can you write code that runs specifically in the Idle phase?"**

**A.** No — this is a trick question. Idle and Prepare are internal libuv mechanisms with NO corresponding public Node.js API (unlike Timers → `setTimeout`, Poll → I/O APis like `fs.readFile`, Check → `setImmediate`). The correct answer demonstrates you understand the full 6-phase model's internals AND know which phases are actually programmable from JavaScript. Saying "you can't, and here's why" shows deeper understanding than trying to force an answer.

## [71. Phase 4 — Poll](../03-event-loop/71-phase-4-poll.md)

**Q1. What happens in the Poll phase?**

**A.** Two things: (1) It calculates how long to block waiting for I/O (based on pending timers and setImmediate callbacks), (2) it processes the poll queue — running callbacks for completed I/O operations (file reads, network data, etc.). It's where most "real work" callbacks actually execute in a typical Node.js server.

**Q2. Why can a single-threaded Node.js process handle thousands of concurrent connections efficiently?**

**A.** Because the Poll phase uses OS-level efficient I/O notification mechanisms (`epoll` on Linux, `kqueue` on macOS/BSD, `IOCP` on Windows) instead of busy-waiting. The OS itself tracks thousands of file descriptors/sockets and wakes Node up ONLY when something is actually ready, consuming near-zero CPU while idle — this is fundamentally different from thread-per-connection models.

**Q3. Inside an I/O callback, why does `setImmediate` always run before `setTimeout(0)`?**

**A.** Because Check (where setImmediate runs) is the very next phase after Poll, while Timers (where setTimeout runs) requires looping all the way back to Phase 1 on the next iteration. So scheduling from inside a Poll callback guarantees setImmediate fires first — this guarantee does NOT hold in the main module script (outside any I/O callback), where the order is less deterministic.

**Q4. What determines how long Poll phase blocks for?**

**A.** (1) If `setImmediate()` callbacks are already queued, Poll doesn't block at all (processes immediately, timeout=0). (2) If there are pending timers, Poll blocks only up to the time remaining until the nearest timer. (3) If neither, Poll can block indefinitely, waiting purely for I/O (fully "sleeping" via OS primitives) — until actual I/O arrives.

**Q5. What's a real symptom of "the Poll phase is starved" in production, and how do you detect it?**

**A.** If synchronous or microtask work (e.g., runaway `process.nextTick` recursion, or long-running sync CPU code) keeps the event loop busy, Poll never gets a chance to process incoming connections or I/O completions — requests pile up, latency spikes, health checks start timing out. Detect it with event-loop-lag monitoring tools (`perf_hooks` `monitorEventLoopDelay()`, or APM tools like New Relic/Datadog that track event loop lag metrics).

**Q. Tricky interview question**

```javascript
const fs = require('fs');

fs.readFile(__filename, () => {
  console.log('poll callback');
  setTimeout(() => console.log('timeout inside poll'), 0);
  setImmediate(() => console.log('immediate inside poll'));
});
```

**A.** Output: `poll callback`, then `immediate inside poll`, then `timeout inside poll`. Explanation: Once inside the Poll-phase callback, scheduling a `setImmediate` means it will run in the very NEXT phase (Check), which comes right after Poll. But `setTimeout(0)` must wait for the loop to cycle all the way back to the TIMERS phase (Phase 1) on the NEXT full iteration. So inside any I/O/poll callback, `setImmediate` always wins over `setTimeout(0)` — this is the one place the ordering IS guaranteed (unlike in the main script).

## [72. Phase 5 — Check (setImmediate)](../03-event-loop/72-phase-5-check-setimmediate.md)

**Q1. What is `setImmediate()` and when does it run?**

**A.** `setImmediate()` schedules a callback to run in the **Check phase**, which is the phase immediately after Poll in each event loop iteration. It's designed for "run this after I/O processing in this iteration, but don't wait for a full timer cycle."

**Q2. Why is `setImmediate` preferred over `setTimeout(0)` inside I/O callbacks?**

**A.** Inside an I/O (Poll-phase) callback, `setImmediate` is GUARANTEED to run before any `setTimeout(0)`, because Check is the very next phase after Poll, while `setTimeout` requires looping all the way back to Timers (Phase 1) on the next full iteration. This determinism makes `setImmediate` the right tool when you specifically need "run right after this I/O work."

**Q3. How does `setImmediate` help avoid blocking the event loop during heavy synchronous processing?**

**A.** By breaking a large task into chunks and calling `setImmediate(processNextChunk)` after each chunk, you yield control back to the event loop between chunks. This lets other pending I/O (incoming requests, timers) get processed, instead of running the entire task in one long synchronous block that would starve everything else.

**Q4. What's the difference between `setImmediate` and `process.nextTick`?**

**A.** `process.nextTick` is a MICROTASK — it runs before ANY event loop phase, immediately after the current operation completes (even before Promises). `setImmediate` is a MACROTASK tied to a specific phase (Check) — it runs after the Poll phase completes, as part of the normal phase cycle. nextTick has much higher priority and can starve the event loop if used recursively; setImmediate cannot (it always waits its turn in the Check phase queue).

**Q5. Can you cancel a `setImmediate` callback?**

**A.** Yes — `setImmediate()` returns an `Immediate` object; pass it to `clearImmediate(immediateObj)` to cancel it before it runs, similar to `clearTimeout`. This is useful for cleanup if the pending work becomes irrelevant (e.g., the associated request was aborted).

**Q. Tricky interview question**

```javascript
setImmediate(() => {
  console.log('immediate 1');
  setImmediate(() => console.log('immediate 2 (nested)'));
});
setImmediate(() => console.log('immediate 3'));
```

**A.** Output: `immediate 1`, `immediate 3`, `immediate 2 (nested)`. Explanation: Both top-level `setImmediate` calls (1 and 3) are queued for the SAME Check phase iteration and run in registration order. But the NESTED `setImmediate` (scheduled from inside "immediate 1"'s callback) gets queued for the NEXT loop iteration's Check phase — it doesn't run in the current batch, because the current Check phase's queue was already captured before "immediate 1" started executing.

## [73. Phase 6 — Close Callbacks](../03-event-loop/73-phase-6-close-callbacks.md)

**Q1. What runs in the Close Callbacks phase?**

**A.** Callbacks registered via `.on('close', ...)` on sockets, servers, or other handles — particularly those that were closed abruptly (via `.destroy()`). It's the LAST phase in each event loop iteration, after Timers, Pending Callbacks, Poll, and Check.

**Q2. What's the difference between the `'end'` and `'close'` events on a socket?**

**A.** `'end'` fires when the readable side of the connection has no more data (the other end sent a FIN packet) — you can still write data after this. `'close'` fires when the socket is FULLY and permanently closed (both directions done) — no further interaction is possible. `'close'` always fires after `'end'` (if `'end'` fired at all).

**Q3. Why is it important to listen for `'close'` events in production code?**

**A.** To clean up associated resources — intervals, timeouts, file handles, database connections, in-memory tracking structures — that were tied to that specific connection's lifetime. Forgetting this is one of the most common causes of memory/resource leaks in long-running Node.js servers (e.g., SSE/streaming endpoints where clients disconnect but server-side timers keep running).

**Q4. Does `'close'` always indicate an error?**

**A.** No. The `'close'` event callback receives a boolean `hadError` argument. A graceful disconnect (`socket.end()` on both sides) results in `hadError === false`. An abrupt disconnect due to a transmission error (e.g., connection reset) results in `hadError === true`. Always check this argument rather than assuming closure implies failure.

**Q5. How does the event loop decide whether to continue to another iteration after Close Callbacks, or exit the process?**

**A.** After Phase 6 completes, Node checks if there's any remaining work: pending timers, active handles/sockets (not `.unref()`'d), or pending I/O. If none exist, the process exits naturally. If work remains, the loop goes back to Phase 1 (Timers) and continues. This is why a Node.js server with an active `server.listen()` never exits — the listening socket is an active handle keeping the loop alive.

**Q. Tricky interview question**

```javascript
const net = require('net');
const server = net.createServer((socket) => {
  socket.end('bye');  // graceful close — sends data then closes
});
server.listen(8095, () => {
  const client = net.createConnection({ port: 8095 });
  client.on('data', (d) => console.log('data:', d.toString()));
  client.on('end', () => console.log('end event'));
  client.on('close', () => console.log('close event'));
});
```

**A.** Output order: `data: bye`, `end event`, `close event`. Explanation: `'data'` fires when bytes arrive. `'end'` fires when the OTHER side signals no more data is coming (FIN packet, via `socket.end()`). `'close'` fires LAST, after the socket is FULLY closed on both sides (TCP connection fully torn down) — and its callback execution is associated with the Close Callbacks phase. The key distinction: `'end'` means "no more incoming data," `'close'` means "the socket resource is completely gone."

## [74. Microtasks — process.nextTick](../03-event-loop/74-microtasks-process.nexttick.md)

**Q1. What is `process.nextTick()` and when does it execute?**

**A.** It schedules a callback to run at the end of the current operation, before the event loop continues to any phase and even before Promise callbacks. It has the HIGHEST priority of any async scheduling mechanism in Node.js.

**Q2. Why does Node.js provide `process.nextTick()` when Promises already exist?**

**A.** `process.nextTick` predates Promises in Node.js and is used internally by Node core (EventEmitter, streams, error handling) to guarantee consistent async behavior and to defer operations just enough to let synchronous setup code finish. It's lower-level and has higher scheduling priority than Promise microtasks, useful when you need the absolute earliest possible async execution point.

**Q3. What's the danger of recursive `process.nextTick()` calls?**

**A.** Since Node fully drains the nextTick queue (including newly added items during draining) before moving to ANY event loop phase, infinite or long recursive nextTick chains will starve I/O entirely — your server accepts connections but never processes their callbacks, timers never fire, and the process appears "frozen" despite still running.

**Q4. Give a real use case for `process.nextTick()`.**

**A.** Ensuring an EventEmitter-based API always emits events asynchronously, even for operations that could complete synchronously (e.g., in a constructor) — this gives calling code a reliable window to attach listeners before the event fires, avoiding the "sometimes sync, sometimes async" (Zalgo) bug class.

**Q5. What's the execution order of: sync code, `process.nextTick`, `Promise.then`, `setTimeout`, `setImmediate`?**

**A.** sync code → `process.nextTick` (fully drained) → `Promise.then` (fully drained) → Timers phase (`setTimeout`) → Poll phase (I/O) → Check phase (`setImmediate`) → Close Callbacks. nextTick and Promise microtasks both run BETWEEN every phase transition, not just once at the start.

**Q. Tricky interview question**

```javascript
process.nextTick(() => {
  console.log('nextTick 1');
  process.nextTick(() => console.log('nextTick 2 (nested)'));
});
Promise.resolve().then(() => console.log('promise 1'));
console.log('sync');
```

**A.** Output: `sync`, `nextTick 1`, `nextTick 2 (nested)`, `promise 1`. Explanation: sync code runs first. Then Node drains the ENTIRE nextTick queue, including nested ones scheduled DURING draining — `nextTick 1` runs, and the nested `nextTick 2` it schedules gets added to the SAME queue being drained, so it also runs before moving on. ONLY after the nextTick queue is completely empty does the Promise microtask queue get processed (`promise 1`).

## [75. Microtasks — Promise callbacks](../03-event-loop/75-microtasks-promise-callbacks.md)

**Q1. What is the microtask queue, and is it a Node.js-specific concept?**

**A.** No — it's a standard JavaScript engine (V8) concept used for scheduling Promise `.then()`/`.catch()`/`.finally()` callbacks and `await` continuations. It exists in browsers too. Node.js layers its own `process.nextTick` queue ON TOP, giving nextTick even higher priority than the standard microtask queue.

**Q2. What's the priority order between `process.nextTick` and Promise microtasks?**

**A.** `process.nextTick` queue drains FIRST, completely, before the Promise microtask queue is even touched. This is Node-specific behavior — `process.nextTick` isn't part of the ECMAScript spec; it's a Node addition that predates widespread Promise use and was given top priority.

**Q3. Why do ALL microtasks run before the NEXT macrotask/phase, not just one?**

**A.** Because the event loop's design drains the ENTIRE microtask queue (including newly queued microtasks added during draining) before considering moving to the next phase. This ensures Promise chains (`.then().then().then()`) resolve "atomically" relative to macrotasks — you never see a `setTimeout` callback interleave in the MIDDLE of a synchronously-resolving promise chain.

**Q4. Can an infinite Promise chain cause the same starvation problem as recursive `process.nextTick`?**

**A.** Yes. If a `.then()` callback keeps returning an already-resolved Promise that re-queues itself, the microtask queue never empties, so the event loop never reaches any phase (Timers, Poll, I/O) — effectively freezing the server to all external I/O, similar to recursive `nextTick` starvation.

**Q5. How does `async`/`await` relate to the microtask queue?**

**A.** `async`/`await` is syntactic sugar over Promises. Every `await` expression suspends the function and schedules its continuation as a microtask once the awaited value resolves. So reasoning about `await` timing is identical to reasoning about `.then()` timing — both go through the same microtask queue.

**Q. Tricky interview question**

```javascript
console.log('1');
setTimeout(() => console.log('2'), 0);
Promise.resolve().then(() => console.log('3'));
process.nextTick(() => console.log('4'));
Promise.resolve().then(() => console.log('5'));
console.log('6');
```

**A.** Output: `1`, `6`, `4`, `3`, `5`, `2`. Explanation: sync code (`1`, `6`) runs first. Then `process.nextTick` (`4`) — Node's own highest-priority queue, drained before the Promise microtask queue. Then the Promise microtask queue drains IN ORDER of scheduling (`3` then `5`) — both were already resolved, queued one after another. Finally, `setTimeout` (`2`) runs in the Timers phase, only after BOTH the nextTick and Promise microtask queues are completely empty.

## [76. process.nextTick vs setImmediate](../03-event-loop/76-process.nexttick-vs-setimmediate.md)

**Q1. What's the fundamental difference between `process.nextTick` and `setImmediate`?**

**A.** `process.nextTick` is NOT tied to any event loop phase — it runs in a dedicated queue drained before the event loop even considers moving between phases (higher priority than Promise microtasks too). `setImmediate` IS tied to a specific phase — the Check phase, which runs right after Poll. nextTick is "immediately, same tick"; setImmediate is "soon, in the next appropriate phase."

**Q2. Which one should you use to avoid starving the event loop for repeated/looping work?**

**A.** `setImmediate`. Since it's phase-based, each call allows the event loop to cycle through Poll (processing I/O) before running the next scheduled callback. `process.nextTick` used recursively never lets the loop reach Poll at all — guaranteed starvation with enough iterations.

**Q3. Inside an I/O callback, which runs first — `setImmediate` or `process.nextTick`?**

**A.** `process.nextTick` always wins, even inside an I/O callback, because nextTick's queue is checked before EVERY phase transition, including the transition from Poll to Check. setImmediate has to wait for the Check phase to actually begin.

**Q4. Why does Node recommend `setImmediate` over `process.nextTick` for most general "defer this" use cases?**

**A.** Because `setImmediate` respects the event loop's phase cycle, making it safer for general-purpose deferral (won't starve I/O even if called repeatedly/recursively). `process.nextTick` is reserved for cases needing guaranteed pre-phase execution (like ensuring EventEmitter listeners get attached before an emit) — it's a more specialized, higher-risk tool.

**Q5. Does `setImmediate` or `process.nextTick` run first in the very FIRST tick of a Node.js program (top-level, no I/O yet)?**

**A.** `process.nextTick` runs first — its queue is checked and drained before the event loop even performs its first phase iteration, whereas `setImmediate`'s callback must wait for the Check phase of that first iteration to actually be reached.

**Q. Tricky interview question**

```javascript
const fs = require('fs');

process.nextTick(() => console.log('nextTick (top level)'));
setImmediate(() => console.log('setImmediate (top level)'));

fs.readFile(__filename, () => {
  setImmediate(() => console.log('setImmediate (inside I/O)'));
  process.nextTick(() => console.log('nextTick (inside I/O)'));
});
```

**A.** Output: `nextTick (top level)`, `setImmediate (top level)`, `nextTick (inside I/O)`, `setImmediate (inside I/O)`. Explanation: top-level `nextTick` always runs before the first event loop phase, so it's first. Top-level `setImmediate` runs in the first Check phase. By the time the I/O callback fires (Poll phase, same or later iteration), scheduling a NEW `nextTick` and `setImmediate` from inside it — nextTick (highest priority, runs before the NEXT phase transition) still beats setImmediate (which must wait for THIS iteration's Check phase, happening right after this Poll callback).

## [77. process.nextTick vs Promise](../03-event-loop/77-process.nexttick-vs-promise.md)

**Q1. Which runs first if both are scheduled: `process.nextTick` or `Promise.then`?**

**A.** `process.nextTick` always runs first. Node fully drains the `nextTick` queue before even looking at the Promise microtask queue — this is true every single time, regardless of the order they were scheduled in code.

**Q2. Is `process.nextTick` part of the Promise/microtask spec?**

**A.** No. `process.nextTick` is a Node.js-specific API, implemented as its own separate queue outside the ECMAScript microtask spec. Promise `.then()`/`await` continuations use the standard JS engine (V8) microtask queue, which is shared with browser environments. Node just happens to check its OWN nextTick queue with even higher priority.

**Q3. If a Promise `.then()` callback calls `process.nextTick()`, when does that nextTick callback run relative to OTHER pending Promise microtasks?**

**A.** It runs IMMEDIATELY — before any further Promise microtasks continue. Because after each operation, Node always re-checks the nextTick queue first. So a nextTick scheduled from inside a `.then()` "cuts back in line" ahead of sibling/subsequent Promise callbacks.

**Q4. Why might overusing `process.nextTick` be considered bad practice in modern code?**

**A.** It's a lower-level, Node-specific primitive originally designed for Node core's internal consistency needs. Promises/`async-await` are the standard, more composable, more readable, and cross-platform-consistent way to handle async flow today. Using `nextTick` everywhere instead of Promises reintroduces callback-style code and the associated readability/error-handling downsides, without real benefit for typical application logic.

**Q5. Give a scenario where you'd deliberately choose `process.nextTick` over a Promise.**

**A.** When writing a library/SDK that needs to guarantee a callback runs with absolute priority — e.g., normalizing/attaching metadata to an object before ANY user-code Promise handler can observe it (as in the Razorpay SDK example), or ensuring EventEmitter listener setup completes before an event fires. These are edge cases requiring precise "beats everything else" timing, not typical application-level async logic.

**Q. Tricky interview question**

```javascript
async function main() {
  console.log('A');
  await null;
  console.log('B');
}

main();
process.nextTick(() => console.log('C'));
console.log('D');
```

**A.** Output: `A`, `D`, `C`, `B`. Explanation: `main()` runs synchronously until `await null` — so `A` logs immediately. `await null` suspends the function, scheduling its continuation (`console.log('B')`) as a PROMISE MICROTASK. Then `process.nextTick(...)` is registered. Then `console.log('D')` runs synchronously. Now the sync code is done: Node checks nextTick queue first → `C` logs. THEN the Promise microtask queue (from the `await`) runs → `B` logs. nextTick beats the await-continuation because nextTick's queue is always checked first.

## [78. setTimeout vs setImmediate](../03-event-loop/78-settimeout-vs-setimmediate.md)

**Q1. Is `setTimeout(fn, 0)` guaranteed to run before `setImmediate(fn2)`?**

**A.** No, not in general. In the main script (top-level), their relative order is NOT guaranteed and can vary between runs. However, INSIDE an I/O callback (like `fs.readFile`'s callback), `setImmediate` is ALWAYS guaranteed to run before `setTimeout(fn, 0)`.

**Q2. Why does this inconsistency exist at the top level?**

**A.** Because at the top level, there's no established "current phase" — the event loop hasn't started iterating yet. The actual race depends on how much real time has elapsed during Node's process startup before the loop begins its first Timers-phase check, which can vary slightly from run to run due to OS scheduling and system load.

**Q3. What's the practical recommendation when you need deterministic ordering?**

**A.** If you're inside an I/O callback and want deterministic "run right after this I/O" behavior, use `setImmediate`. If you need an actual time-based delay, use `setTimeout` with an appropriate delay value. Never rely on `setTimeout(0)` vs `setImmediate` ordering at the top level — restructure your code (nesting, explicit chaining) if order matters there.

**Q4. How does `setImmediate` help with "starvation-free" chunked processing compared to a plain loop?**

**A.** Calling `setImmediate(nextChunk)` after processing each chunk yields control back to the event loop, letting it process the Poll phase (handle pending I/O like incoming HTTP requests) before running the next chunk — avoiding a single long synchronous loop that would block everything. `setTimeout(fn, 0)` could do something similar, but setImmediate is marginally faster and more semantically correct for this "after current I/O" use case.

**Q5. Does calling `setImmediate` or `setTimeout` incur any measurable performance cost difference?**

**A.** Both are extremely lightweight — the difference is in SCHEDULING SEMANTICS (which phase, and ordering guarantees), not raw performance cost. Neither should be chosen based on "which is faster" in isolation; choose based on which phase-timing behavior your use case actually needs.

**Q. Tricky interview question**

**Q: Why is the order of `setTimeout(fn, 0)` and `setImmediate(fn2)` guaranteed inside an I/O callback, but not in the main module script?**

**A.** Inside an I/O callback, we're executing within the Poll phase. From there, the NEXT phase in the cycle is always Check (where `setImmediate` runs) — `setTimeout`'s Timers phase is the FIRST phase of the NEXT full iteration, which comes strictly after Check. So the ordering is structurally guaranteed by the phase sequence itself.

In the main script (before the event loop has even started its first iteration), there's no "current phase" reference point — Node has to actually START the loop, and depending on how much time has passed during process initialization (which can vary slightly), the Timers phase's "has 0ms/1ms elapsed yet?" check might pass or fail by the time the loop begins, making the race between the two non-deterministic.

## [79. Event Loop — Tricky Questions](../03-event-loop/79-event-loop-tricky-questions.md)

**Q1. What's the universal checklist for solving any Event Loop ordering question?**

**A.** (1) Run all sync code first, in order. (2) Drain `process.nextTick` queue fully (including anything newly added). (3) Drain Promise microtask queue fully (including chains). (4) Proceed through phases: Timers → Pending → Idle/Prepare → Poll → Check → Close. (5) Repeat steps 2-3 between EVERY phase transition and after EVERY callback execution.

**Q2. Why does an `await` on an ALREADY-RESOLVED value still defer execution to a microtask?**

**A.** Because `await` ALWAYS suspends the async function and schedules the continuation as a microtask, regardless of whether the awaited value/promise is already resolved — this is a deliberate spec design choice to ensure consistent async behavior (no "sometimes synchronous" surprises), similar in spirit to why `process.nextTick` exists.

**Q3. If a `setTimeout` callback schedules a `process.nextTick`, when does that nextTick run relative to a DIFFERENT setTimeout callback scheduled for the same delay?**

**A.** The nextTick scheduled inside the first setTimeout callback runs IMMEDIATELY after that callback finishes — before the event loop even considers running the second setTimeout callback (even if they have the same delay and are "next in line" in the Timers phase). nextTick queue is checked after every single callback execution, not just at phase boundaries.

**Q4. In Express, why does the ORDER of `next()` calls matter so much for predicting nextTick/Promise timing?**

**A.** Because `next()` is a SYNCHRONOUS function call (unless explicitly wrapped in a promise/setTimeout) — calling it immediately transfers control to the next middleware/handler as part of the SAME call stack. Any `nextTick`/Promise scheduled BEFORE `next()` is called will NOT run until the entire synchronous chain of subsequent middleware/handlers (that were triggered by this `next()`) completes first.

**Q5. What's the fastest way to build intuition for these questions without just memorizing examples?**

**A.** Write small Node scripts yourself, predict the output on paper FIRST, then run `node file.js` and compare. Focus especially on: (1) nested scheduling (callback-within-callback), (2) Promise chains with multiple `.then()`, (3) the Express-style "synchronous middleware chain" pattern. Repetition with VARIATION builds the pattern-recognition interviewers are testing for.

**Q. Tricky interview question**

```javascript
async function foo() {
  console.log('1');
  await bar();
  console.log('2');
}
async function bar() {
  console.log('3');
}
console.log('4');
foo();
console.log('5');
```

**A.** Output: `4`, `1`, `3`, `5`, `2`. Explanation: `4` logs (sync). `foo()` is called — runs synchronously until the first `await`: logs `1`, then calls `bar()` which is ALSO async but has no `await` inside, so it runs fully synchronously, logging `3`, and returns a resolved promise. Back in `foo`, we hit `await bar()` — this SUSPENDS `foo`, scheduling the rest (`console.log('2')`) as a microtask, even though `bar()`'s promise is already resolved. Control returns to the caller, so `5` logs (sync, outside foo). Finally, the microtask queue runs the suspended continuation: `2`.

## [80. Blocking the Event Loop — How to Avoid](../03-event-loop/80-blocking-the-event-loop-how-to-avoid.md)

**Q1. What does "blocking the event loop" mean, and why is it uniquely dangerous in Node.js?**

**A.** It means running synchronous code long enough to prevent the single JS thread from processing ANY other callback — timers, I/O, other requests — until it finishes. It's uniquely dangerous in Node because, unlike thread-per-request servers, ALL clients share the SAME single thread, so one slow synchronous operation affects EVERY connected user, not just the one who triggered it.

**Q2. Name 4 common causes of event loop blocking in production Node.js apps.**

**A.** (1) Using `*Sync` variants of fs/crypto/zlib functions in request handlers. (2) Large `JSON.parse`/`JSON.stringify` calls on big payloads. (3) Complex regular expressions with catastrophic backtracking on user input. (4) Tight synchronous loops doing heavy computation (image processing, data transformation, cryptographic hashing) directly in the main thread.

**Q3. How do you detect event loop blocking/lag in a running production service?**

**A.** Use Node's built-in `perf_hooks.monitorEventLoopDelay()` to track event loop lag metrics and alert when it exceeds a threshold. Also monitor p99/p999 latency on SIMPLE, fast endpoints under load — if they spike unexpectedly, something else in the process is blocking. Profiling tools like `clinic.js`, `0x`, or `--prof` + `--prof-process` help pinpoint the exact blocking code via flame graphs.

**Q4. What are the main strategies to fix/avoid event loop blocking?**

**A.** (1) Always use async I/O APIs, never `*Sync` variants in request paths. (2) Offload genuinely CPU-bound work to `worker_threads` (keeps it off the main event loop thread) or a separate process/microservice. (3) Break up unavoidable large synchronous loops into chunks, yielding control with `setImmediate` between chunks. (4) Use streaming APIs instead of loading entire large payloads into memory and processing them in one synchronous pass.

**Q5. Why doesn't adding more `setTimeout`/`setImmediate` calls automatically fix a CPU-bound blocking problem?**

**A.** Because scheduling something for a later phase doesn't make the WORK itself any less CPU-intensive — when that scheduled callback eventually runs, it STILL executes synchronously on the same single thread and blocks just as much during its execution. `setImmediate`/`setTimeout` only help by BREAKING work into smaller chunks (each chunk short enough not to cause noticeable blocking) with yields in between — the total work doesn't decrease, but it's spread out to avoid long unbroken blocking stretches.

**Q. Tricky interview question**

```javascript
const http = require('http');
let counter = 0;

http.createServer((req, res) => {
  if (req.url === '/count') {
    counter++;
    res.end(`Counter: ${counter}`);
  }
  if (req.url === '/block') {
    const start = Date.now();
    while (Date.now() - start < 5000) {}  // block for 5s
    res.end('blocked');
  }
}).listen(3000);

// Two curl requests fired nearly simultaneously:
// curl localhost:3000/block &
// curl localhost:3000/count
```

**A.** The `/count` request will NOT get a response until the `/block` request finishes (~5 seconds later), even though `/count`'s own logic takes microseconds. This is the clearest demonstration of event-loop blocking: because Node is single-threaded, the busy-wait loop in `/block` occupies the ONLY thread available to process ANY request, including completely unrelated ones. In a multi-threaded server model (like Apache with worker processes), `/count` would respond instantly regardless of `/block`'s state.

## [81. libuv — What it Does](../03-event-loop/81-libuv-what-it-does.md)

**Q1. What is libuv and why does Node.js need it?**

**A.** libuv is the C library providing Node.js's actual event loop implementation, cross-platform async I/O abstraction (using epoll on Linux, kqueue on macOS/BSD, IOCP on Windows), and a thread pool for operations that can't be made async at the OS level. Node needs it because JavaScript itself has no I/O or threading capabilities — libuv is the bridge between JS's single-threaded execution model and the underlying OS's async/concurrent capabilities.

**Q2. Which operations use libuv's thread pool, and which don't?**

**A.** USE the thread pool: file system operations (`fs.*`), some `crypto` functions (`pbkdf2`, `scrypt`, `randomBytes` for large sizes), `dns.lookup()` (uses `getaddrinfo`), and `zlib` compression. DO NOT use the thread pool: network I/O (TCP/UDP sockets via `net`/`http`), which uses the OS's native async mechanism directly (epoll/kqueue/IOCP) — no threads needed.

**Q3. What is the default size of libuv's thread pool, and how do you change it?**

**A.** Default is 4 threads. You change it by setting the `UV_THREADPOOL_SIZE` environment variable BEFORE starting the Node process (e.g., `UV_THREADPOOL_SIZE=8 node app.js`) — it cannot be changed at runtime after libuv has initialized. Max is typically 1024 on most platforms.

**Q4. How does libuv make network I/O so efficient compared to file I/O in Node.js?**

**A.** Network I/O uses the OS's native event-notification APIs (epoll/kqueue/IOCP), which can monitor THOUSANDS of sockets simultaneously with a SINGLE thread, waking up only when data is actually ready — extremely efficient, no thread-per-connection needed. File I/O, in contrast, typically lacks a comparable OS-level async API on most platforms, so libuv must fake asynchrony by dispatching the blocking syscall to a worker thread in its pool — less scalable, limited by pool size.

**Q5. Does increasing `UV_THREADPOOL_SIZE` help with CPU-bound JavaScript computation (like a big synchronous loop in application code)?**

**A.** No. The thread pool is used by libuv for specific NATIVE operations (fs, some crypto, dns, zlib) — it does NOT run your plain JavaScript code in parallel. A synchronous JS loop still blocks the SINGLE main event loop thread regardless of thread pool size. For CPU-bound JS computation, use `worker_threads` instead, which runs actual separate V8 instances with their own event loops.

**Q. Tricky interview question**

```javascript
// UV_THREADPOOL_SIZE=2 node tricky-libuv.js
const crypto = require('crypto');
const start = Date.now();

for (let i = 1; i <= 4; i++) {
  crypto.pbkdf2('x', 'y', 100000, 512, 'sha512', () => {
    console.log(`Task ${i} done at +${Date.now() - start}ms`);
  });
}
```

**A.** With `UV_THREADPOOL_SIZE=2`, tasks 1 and 2 complete first (roughly together, since only 2 threads are available), THEN tasks 3 and 4 complete (roughly double the time of 1/2), because they had to wait for threads to free up. This demonstrates that the thread pool is a SHARED, LIMITED resource (default size 4, configurable via `UV_THREADPOOL_SIZE`) — CPU-bound operations dispatched to it don't magically parallelize beyond the pool's thread count.

## [82. Thread Pool in Node.js](../03-event-loop/82-thread-pool-in-nodejs.md)

**Q1. What is the default size of the libuv thread pool, and what determines whether an operation uses it?**

**A.** Default size is 4 threads. Whether an operation uses it depends on whether the underlying OS provides a native non-blocking (async) API for that operation. If yes (network sockets) — no thread pool needed, uses epoll/kqueue/IOCP. If no (file system reads/writes, some crypto like pbkdf2/scrypt, `dns.lookup`'s getaddrinfo call, zlib) — libuv dispatches it to the thread pool to simulate async behavior.

**Q2. How do you resize the thread pool, and what are the constraints?**

**A.** Set the `UV_THREADPOOL_SIZE` environment variable BEFORE starting the Node process (e.g., `UV_THREADPOOL_SIZE=8 node app.js`). It cannot be changed after the process starts — libuv initializes the pool very early, on first use. Maximum practical size is typically 1024 on most platforms, though going too high can cause excessive context-switching overhead and diminishing returns.

**Q3. What's the symptom of thread pool saturation in a running application?**

**A.** Operations that use the thread pool (file I/O, certain crypto calls, DNS lookups) start queueing — their completion times increase disproportionately as concurrency rises, in multiples related to the pool size (e.g., with 4 threads, the 5th-8th concurrent operations wait roughly as long as the first 4 took, forming visible "batches" in timing measurements).

**Q4. Does increasing the thread pool size always improve performance?**

**A.** Not necessarily. It helps ONLY if your workload is actually bottlenecked on thread-pool-bound operations (fs/crypto/dns/zlib) running at high concurrency. If your bottleneck is elsewhere (network I/O, database latency, CPU-bound pure JS code), increasing `UV_THREADPOOL_SIZE` won't help — and setting it excessively high can waste memory/OS resources on idle threads.

**Q5. How is the libuv thread pool different from `worker_threads`?**

**A.** The libuv thread pool is INTERNAL to Node/libuv — it only runs specific native C++ operations (fs, crypto, dns, zlib) that Node core dispatches to it; you can't submit arbitrary JS work to it directly. `worker_threads` is a PUBLIC API that lets YOU run entire separate JS execution contexts (each with its own V8 instance and event loop) in parallel — ideal for CPU-bound custom computation that the thread pool was never designed to handle.

**Q. Tricky interview question**

```javascript
// Does this use the thread pool?
const net = require('net');
net.createServer((socket) => {
  socket.on('data', (data) => socket.write(data));
}).listen(8080);

// What about this?
const dns = require('dns');
dns.lookup('google.com', () => {});

const dnsPromises = require('dns').promises;
dnsPromises.resolve4('google.com').then(() => {});
```

**A.** The `net.createServer` TCP server does NOT use the thread pool — network I/O uses epoll/kqueue/IOCP directly via the event loop's Poll phase, no threads needed. `dns.lookup()` DOES use the thread pool, because it calls the OS's `getaddrinfo()`, which is a blocking syscall with no async variant. However, `dns.promises.resolve4()` (and all `resolve*` methods) do NOT use the thread pool — they use the c-ares library for pure async DNS queries over the network, bypassing both `/etc/hosts` and the thread pool entirely. This is a classic "gotcha" distinguishing `lookup` from `resolve*`.

## [83. CPU Intensive Tasks — How to Handle](../03-event-loop/83-cpu-intensive-tasks-how-to-handle.md)

**Q1. What are the main options for handling CPU-intensive work in Node.js, and when would you use each?**

**A.** (1) `worker_threads` — for moderate CPU-heavy JS computation that needs to run without blocking the main thread; low overhead, can share memory via `SharedArrayBuffer`. (2) `child_process` — for spawning separate OS processes, useful for running other languages/tools or needing full process isolation; higher overhead than workers. (3) `cluster` — for scaling REQUEST THROUGHPUT across CPU cores by running multiple Node processes behind the same port; doesn't speed up individual tasks. (4) External services/job queues (e.g., BullMQ + separate worker service) — for very heavy or specialized workloads that shouldn't live in the API process at all.

**Q2. Why can't you just "add more code" to make a CPU-bound function run faster on Node's single thread?**

**A.** JavaScript on the main thread is fundamentally single-threaded — no matter how the code is structured, a CPU-bound computation occupies the ONE available thread for its full duration. The only ways to truly speed it up are: (a) algorithmic improvements (better Big-O), (b) parallelizing ACROSS multiple threads/processes (worker_threads/cluster/child_process), or (c) offloading to more suitable technology (e.g., a compiled language via FFI/native addons, or a dedicated compute service).

**Q3. What's the difference in overhead between `worker_threads` and `child_process`?**

**A.** `worker_threads` are lighter-weight — they run within the SAME OS process, sharing some resources, with faster startup and the ability to share memory directly via `SharedArrayBuffer` (zero-copy). `child_process` spawns a COMPLETELY separate OS process with its own memory space — higher startup overhead, communication only via serialized IPC messages (no shared memory), but offers stronger isolation and the ability to run non-Node executables/scripts.

**Q4. How would you design a system to handle thousands of CPU-intensive PDF generation requests without degrading your main API's responsiveness?**

**A.** Use a producer-consumer pattern: the main API process quickly validates the request, pushes a job onto a queue (in-memory via a worker pool for moderate load, or a persistent queue like BullMQ/Redis/RabbitMQ for high/durable load), and immediately responds (e.g., `202 Accepted` with a job ID). A separate pool of `worker_threads` (or entirely separate worker service instances) consumes jobs from the queue, processes them, and the client polls or gets notified (webhook/websocket) when done. This decouples heavy computation from the request-response cycle entirely.

**Q5. Can `worker_threads` share memory directly, and why would that matter for performance?**

**A.** Yes, via `SharedArrayBuffer` — this allows ZERO-COPY sharing of binary data between the main thread and worker threads, avoiding the overhead of serializing/deserializing (structured clone) large payloads through `postMessage()`. This matters significantly for performance when passing large buffers (e.g., image data, large arrays) between threads repeatedly — regular message passing would otherwise copy the entire payload each time.

**Q. Tricky interview question**

**Q: You have a Node.js API server with 4 CPU cores. A single endpoint does a 2-second CPU-bound computation. Will running the app under `cluster` with 4 worker processes make a SINGLE request to that endpoint finish faster?**

**A.** No. `cluster` creates 4 SEPARATE Node.js processes, each independently single-threaded. A SINGLE request still gets routed to ONE of those processes and runs on that process's ONE thread — the 2-second computation still takes 2 seconds, blocking that process's event loop for that duration. What `cluster` DOES improve: if 4 DIFFERENT requests arrive simultaneously, each can be handled by a DIFFERENT worker process in parallel, so your TOTAL THROUGHPUT (requests/second) improves roughly 4x — but any INDIVIDUAL heavy request isn't sped up. To actually speed up ONE heavy computation, you'd need to parallelize the ALGORITHM itself (e.g., split the work across multiple `worker_threads` and combine results) — a fundamentally different problem from `cluster`'s scaling.
