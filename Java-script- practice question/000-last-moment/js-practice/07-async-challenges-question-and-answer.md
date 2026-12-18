# Async Challenges Q&A

## Important scenario Q&A

**Q. One async map item fails, but the user needs other results too. What do you return?**

**A.** Run items with bounded concurrency and return an outcome per input. Preserve input ordering if callers depend on it and test two different failures.

**Q. A Promise-based worker must preserve result order without serializing execution. How would you test it?**

**A.** Give work an input index, run a bounded number concurrently and store outcomes by index. Use delayed fixtures that finish in a different order.

## [Q201. Run Promises Sequentially](../../js-practice/07-async-challenges/201-sequential-promises.md)

**Q.**

Given an array of async tasks (functions that return Promises), run them one by one — each starts only after the previous one finishes. Collect all results in order.

```javascript
const tasks = [
  () => fetchUser(1),
  () => fetchUser(2),
  () => fetchUser(3)
];
runSequentially(tasks).then(results => console.log(results));
// [user1, user2, user3] — in order, each waits for previous
```

**A.**

```javascript
// ============================================
// SOLUTION 1: for...of with await (clearest)
// ============================================

async function runSequentially(tasks) {
  const results = [];
  
  for (const task of tasks) {          // Step 1: iterate tasks one by one
    const result = await task();       // Step 2: wait for each to complete
    results.push(result);              // Step 3: collect result
  }
  
  return results;                      // Step 4: return all results in order
}

// ============================================
// SOLUTION 2: reduce (functional style)
// ============================================

function runSequentiallyReduce(tasks) {
  return tasks.reduce(
    (chain, task) => chain.then(results =>
      task().then(result => [...results, result])
    ),
    Promise.resolve([])  // start with resolved empty array
  );
}

// ============================================
// TEST CASES
// ============================================

// Mock async task:
const createTask = (id, delay) => () => new Promise(resolve => {
  setTimeout(() => {
    console.log(`Task ${id} done`);
    resolve(`result_${id}`);
  }, delay);
});

const tasks = [
  createTask(1, 300),  // 300ms
  createTask(2, 100),  // 100ms — starts AFTER task 1
  createTask(3, 200),  // 200ms — starts AFTER task 2
];

// Sequential:
console.time('sequential');
runSequentially(tasks).then(results => {
  console.timeEnd('sequential');  // ~600ms total (300+100+200)
  console.log(results);           // ['result_1', 'result_2', 'result_3']
});

// Contrast with parallel:
console.time('parallel');
Promise.all(tasks.map(t => t())).then(results => {
  console.timeEnd('parallel');  // ~300ms total (all run simultaneously)
  console.log(results);         // ['result_1', 'result_2', 'result_3']
});
```

`await` inside `for...of` pauses the loop until each promise resolves. `forEach` does NOT work — it doesn't wait for async callbacks. `reduce` builds a promise chain where each `.then()` triggers the next task.
हिंदी: `for...of` + `await` loop को pause करता है; `forEach` async के साथ काम नहीं करता।

## [Q202. Run Promises in Parallel](../../js-practice/07-async-challenges/202-parallel-promises.md)

**Q.**

Given an array of async tasks (functions that return Promises), start ALL of them at the same time and collect the results in the ORIGINAL order (not completion order).

```javascript
runInParallel([() => taskA(), () => taskB(), () => taskC()])
  .then(results => console.log(results));
// [A, B, C] — same order as input, total time = slowest task
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: call every task immediately via map (all timers start now)
// Step 2: Promise.all waits until every promise is fulfilled
// Step 3: results array keeps the input order

function runInParallel(tasks) {                       // takes an array of functions
  return Promise.all(tasks.map(task => task()));      // start all, wait for all
}

// ============================================
// TEST CASES
// ============================================

// Fake async task: finishes after `delay` ms
const createTask = (id, delay) => () => new Promise(resolve => { // returns a task fn
  setTimeout(() => {                                  // simulate async work
    console.log(`Task ${id} done`);                   // log completion order
    resolve(`result_${id}`);                          // resolve with a value
  }, delay);                                          // wait `delay` ms
});

const tasks = [createTask(1, 300), createTask(2, 100), createTask(3, 200)]; // 3 tasks

const start = Date.now();                             // remember start time
runInParallel(tasks).then(results => {                // run all together
  const took = Math.round((Date.now() - start) / 100) * 100; // round to nearest 100ms
  console.log(results);                               // Expected: [ 'result_1', 'result_2', 'result_3' ]
  console.log(`~${took}ms`);                          // Expected: ~300ms (not 600ms)
});
// Console order:
// Task 2 done
// Task 3 done
// Task 1 done
// [ 'result_1', 'result_2', 'result_3' ]
// ~300ms
```

`tasks.map(task => task())` invokes every function right away, so all timers run together. `Promise.all` resolves when the slowest finishes and returns values by index, not by finish time.
हिंदी: सारे tasks साथ चलते हैं, इसलिए कुल समय सबसे धीमे task के बराबर होता है।

## [Q203. Limit Concurrent Promises](../../js-practice/07-async-challenges/203-limit-concurrent-promises.md)

**Q.**

Run an array of async tasks but never have more than `limit` running at the same time. As soon as one finishes, start the next. Return results in input order.

```javascript
runWithLimit(tasks, 2).then(console.log);
// at most 2 tasks active at any moment
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: keep a shared `next` index and a results array
// Step 2: each worker repeatedly takes the next task and awaits it
// Step 3: start `limit` workers and wait for all of them

async function runWithLimit(tasks, limit) {
  const results = new Array(tasks.length);            // pre-sized, keeps input order
  let next = 0;                                       // index of the next task to start

  async function worker() {                           // one worker = one "slot"
    while (next < tasks.length) {                     // until tasks are exhausted
      const index = next++;                           // claim an index (sync, so no race)
      results[index] = await tasks[index]();          // run it and store by index
    }
  }

  const workers = Array.from(                         // build `limit` workers
    { length: Math.min(limit, tasks.length) },        // never more than tasks
    worker                                            // each starts immediately
  );
  await Promise.all(workers);                         // wait for every worker to drain
  return results;                                     // ordered results
}

// ============================================
// TEST CASES
// ============================================

let running = 0;                                      // currently active tasks
let maxRunning = 0;                                   // peak concurrency seen

const createTask = (id, delay) => async () => {       // fake task
  running++;                                          // one more active
  maxRunning = Math.max(maxRunning, running);         // track the peak
  await new Promise(r => setTimeout(r, delay));       // simulate work
  running--;                                          // finished
  return `r${id}`;                                    // return value
};

const tasks = [300, 100, 250, 100, 100].map((d, i) => createTask(i + 1, d)); // 5 tasks

runWithLimit(tasks, 2).then(results => {
  console.log(results);                               // Expected: [ 'r1', 'r2', 'r3', 'r4', 'r5' ]
  console.log('max concurrent:', maxRunning);         // Expected: max concurrent: 2
});
```

`next++` runs synchronously so two workers can never claim the same task. A finished worker immediately loops and pulls the next one, so exactly `limit` slots stay busy.
हिंदी: `next++` synchronous है इसलिए दो workers एक ही task नहीं उठाते; slot खाली होते ही नया task चलता है।

## [Q204. Retry a Failed Promise](../../js-practice/07-async-challenges/204-retry-failed-promise.md)

**Q.**

Write `retry(fn, retries, delay)` that calls an async function. If it rejects, wait `delay` ms and try again, up to `retries` extra times. If all attempts fail, reject with the last error.

```javascript
retry(() => fetchData(), 3, 100).then(console.log).catch(console.error);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: loop from attempt 0 up to `retries` (total = retries + 1 calls)
// Step 2: try fn(); return on success
// Step 3: on failure, rethrow if last attempt, else sleep and loop

const sleep = ms => new Promise(r => setTimeout(r, ms)); // tiny delay helper

async function retry(fn, retries = 3, delay = 100) {
  let lastError;                                      // remember the latest failure
  for (let attempt = 0; attempt <= retries; attempt++) { // 1 try + `retries` retries
    try {
      return await fn(attempt);                       // success -> return immediately
    } catch (err) {
      lastError = err;                                // store error
      if (attempt < retries) await sleep(delay);      // wait before next attempt
    }
  }
  throw lastError;                                    // all attempts failed
}

// ============================================
// TEST CASES
// ============================================

// Flaky function: fails twice, succeeds on the 3rd call
let calls = 0;                                        // counts invocations
const flaky = async () => {
  calls++;                                            // count this call
  console.log(`call ${calls}`);                       // show each attempt
  if (calls < 3) throw new Error('boom');             // fail first two times
  return 'success';                                   // then succeed
};

(async () => {
  console.log(await retry(flaky, 3, 50));             // Expected: call 1, call 2, call 3, success

  try {
    await retry(async () => { throw new Error('always fails'); }, 2, 10); // never succeeds
  } catch (e) {
    console.log('gave up:', e.message);               // Expected: gave up: always fails
  }
})();
// Console order:
// call 1
// call 2
// call 3
// success
// gave up: always fails
```

`return await` inside `try` makes rejections land in `catch`. We only sleep between attempts, never after the last one, and rethrow the final error so callers can handle it.
हिंदी: `try/catch` हर failure पकड़ता है; आखिरी attempt के बाद error बाहर फेंक दिया जाता है।

## [Q205. Timeout a Promise](../../js-practice/07-async-challenges/205-timeout-a-promise.md)

**Q.**

Write `withTimeout(promise, ms)` that rejects with a `Timeout` error if the promise does not settle within `ms` milliseconds. If it settles in time, return its result.

```javascript
withTimeout(slowApi(), 200).catch(e => console.log(e.message));
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: create a timer promise that rejects after `ms`
// Step 2: race it against the real promise
// Step 3: clear the timer in finally to avoid leaks

function withTimeout(promise, ms) {
  let timerId;                                        // hold the timer so we can clear it
  const timeout = new Promise((_, reject) => {        // never resolves, only rejects
    timerId = setTimeout(
      () => reject(new Error(`Timeout after ${ms}ms`)), // reject when time is up
      ms
    );
  });
  return Promise.race([promise, timeout])             // first to settle wins
    .finally(() => clearTimeout(timerId));            // cleanup either way
}

// ============================================
// TEST CASES
// ============================================

const sleep = (ms, value) => new Promise(r => setTimeout(() => r(value), ms)); // fake API

(async () => {
  console.log(await withTimeout(sleep(50, 'fast'), 200)); // Expected: fast

  try {
    await withTimeout(sleep(500, 'slow'), 100);       // too slow
  } catch (e) {
    console.log(e.message);                           // Expected: Timeout after 100ms
  }

  try {
    await withTimeout(Promise.reject(new Error('api down')), 100); // real error passes through
  } catch (e) {
    console.log(e.message);                           // Expected: api down
  }
})();
// Console order:
// fast
// Timeout after 100ms
// api down
```

`Promise.race` settles with whichever promise settles first, success or failure. `finally` clears the timer so a fast result does not leave a pending timeout keeping the process alive.
हिंदी: `race` में जो पहले settle हो वही result है; `finally` में timer साफ करना ज़रूरी है।

## [Q206. Cancel a Promise](../../js-practice/07-async-challenges/206-cancel-a-promise.md)

**Q.**

Native promises cannot be cancelled. Build `makeCancellable(promise)` that returns `{ promise, cancel }`. After `cancel()`, the wrapped promise must reject with a `Cancelled` error and ignore the original result.

```javascript
const { promise, cancel } = makeCancellable(slowTask());
cancel(); // promise now rejects with Cancelled
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: wrap original in a new promise
// Step 2: keep a `cancelled` flag + the wrapper's reject function
// Step 3: cancel() flips flag and rejects immediately

function makeCancellable(promise) {
  let cancelled = false;                              // has cancel() been called?
  let rejectWrapper;                                  // reject fn of the wrapper

  const wrapped = new Promise((resolve, reject) => {
    rejectWrapper = reject;                           // expose reject for cancel()
    promise.then(
      value => { if (!cancelled) resolve(value); },   // ignore value if cancelled
      error => { if (!cancelled) reject(error); }     // ignore error if cancelled
    );
  });

  return {
    promise: wrapped,                                 // use this instead of original
    cancel() {
      cancelled = true;                               // mark as cancelled
      rejectWrapper(new Error('Cancelled'));          // settle wrapper right away
    }
  };
}

// ============================================
// TEST CASES
// ============================================

const sleep = (ms, v) => new Promise(r => setTimeout(() => r(v), ms)); // fake task

(async () => {
  const a = makeCancellable(sleep(100, 'done'));      // will not be cancelled
  console.log(await a.promise);                       // Expected: done

  const b = makeCancellable(sleep(100, 'never seen')); // will be cancelled
  setTimeout(() => b.cancel(), 20);                   // cancel after 20ms
  try {
    await b.promise;
  } catch (e) {
    console.log(e.message);                           // Expected: Cancelled
  }

  // AbortSignal-aware sleep: really stops the timer
  const abortableSleep = (ms, signal) => new Promise((resolve, reject) => {
    const id = setTimeout(resolve, ms, 'ok');         // normal completion
    signal.addEventListener('abort', () => {          // on abort:
      clearTimeout(id);                               // stop the work itself
      reject(new Error('Aborted'));                   // reject caller
    }, { once: true });
  });
  const ctrl = new AbortController();                 // controller to cancel
  setTimeout(() => ctrl.abort(), 20);                 // abort after 20ms
  await abortableSleep(1000, ctrl.signal).catch(e => console.log(e.message)); // Expected: Aborted
})();
// Console order:
// done
// Cancelled
// Aborted
```

A promise settles only once, so the first `reject` from `cancel()` wins and later resolves are ignored. The flag stops late values from leaking into your code, but the original work still runs.
हिंदी: Promise एक ही बार settle होता है, इसलिए cancel का reject पहले आकर बाकी result दबा देता है।

## [Q207. Chain Async Operations](../../js-practice/07-async-challenges/207-chain-async-operations.md)

**Q.**

Three async calls depend on each other: `getUser(id)` -> `getPosts(user)` -> `getComments(post)`. Chain them so each uses the previous result, and return a final summary.

```javascript
getUserSummary(1).then(console.log);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: getUser -> returns user
// Step 2: getPosts(user) -> returns posts
// Step 3: getComments(first post) -> returns comments, then build summary

const sleep = (ms, v) => new Promise(r => setTimeout(() => r(v), ms)); // fake latency

const getUser = id => sleep(30, { id, name: 'Aditya' });              // fake user API
const getPosts = user => sleep(30, [{ id: 10, userId: user.id, title: 'Hello' }]); // fake posts API
const getComments = post => sleep(30, ['Nice!', 'Great post']);       // fake comments API

// Version A: async/await (reads top to bottom)
async function getUserSummary(id) {
  const user = await getUser(id);                     // wait for user
  const posts = await getPosts(user);                 // uses user
  const comments = await getComments(posts[0]);       // uses first post
  return `${user.name} wrote "${posts[0].title}" with ${comments.length} comments`; // summary
}

// Version B: .then chain (return the inner promise to keep chaining flat)
function getUserSummaryThen(id) {
  let user, posts;                                    // keep earlier values in scope
  return getUser(id)
    .then(u => { user = u; return getPosts(u); })     // returning promise flattens chain
    .then(p => { posts = p; return getComments(p[0]); })
    .then(c => `${user.name} wrote "${posts[0].title}" with ${c.length} comments`);
}

// ============================================
// TEST CASES
// ============================================

(async () => {
  console.log(await getUserSummary(1));               // Expected: Aditya wrote "Hello" with 2 comments
  console.log(await getUserSummaryThen(1));           // Expected: Aditya wrote "Hello" with 2 comments
})();
// Console order:
// Aditya wrote "Hello" with 2 comments
// Aditya wrote "Hello" with 2 comments
```

Returning a promise from `.then` makes the next `.then` wait for it. `await` does the same thing with synchronous-looking code, so values from earlier steps stay in scope.
हिंदी: `.then` में promise return करने से chain अगले step का इंतज़ार करती है।

## [Q208. Handle Multiple Async Errors](../../js-practice/07-async-challenges/208-handle-multiple-async-errors.md)

**Q.**

Run several async tasks in parallel where some may fail. Return `{ results, errors }` so successful values are kept and every error is reported — without one failure aborting the rest.

```javascript
collect([ok1, fail1, ok2, fail2]).then(console.log);
// { results: [...], errors: [...] }
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: start all tasks with allSettled (never rejects)
// Step 2: split outcomes into results and errors
// Step 3: keep the original index so you know WHICH task failed

async function collect(tasks) {
  const settled = await Promise.allSettled(tasks.map(t => t())); // wait for every task
  const results = [];                                 // successful values
  const errors = [];                                  // failures with index
  settled.forEach((s, index) => {                     // inspect each outcome
    if (s.status === 'fulfilled') results.push(s.value);            // success
    else errors.push({ index, message: s.reason.message });         // failure
  });
  return { results, errors };                         // both reported together
}

// ============================================
// TEST CASES
// ============================================

const ok = (v, ms) => () => new Promise(r => setTimeout(() => r(v), ms));          // succeeds
const fail = (msg, ms) => () => new Promise((_, rej) => setTimeout(() => rej(new Error(msg)), ms)); // fails

(async () => {
  const out = await collect([ok('A', 30), fail('E1', 10), ok('B', 20), fail('E2', 40)]);
  console.log(out);
  // Expected: {
  //   results: [ 'A', 'B' ],
  //   errors: [ { index: 1, message: 'E1' }, { index: 3, message: 'E2' } ]
  // }

  // Promise.all contrast: only the FIRST error is seen
  try {
    await Promise.all([ok('A', 30)(), fail('E1', 10)(), fail('E2', 40)()]);
  } catch (e) {
    console.log('all():', e.message);                 // Expected: all(): E1
  }

  // Promise.any: all failed -> AggregateError holds every reason
  try {
    await Promise.any([fail('X', 10)(), fail('Y', 20)()]);
  } catch (e) {
    console.log(e.constructor.name, e.errors.map(x => x.message)); // Expected: AggregateError [ 'X', 'Y' ]
  }
})();
```

`allSettled` always fulfils with `{status, value|reason}` objects, so nothing is lost. We then partition them, keeping the index to map errors back to tasks.
हिंदी: `allSettled` कभी reject नहीं होता, इसलिए सारे success और error एक साथ मिल जाते हैं।

## [Q209. Async Reduce](../../js-practice/07-async-challenges/209-async-reduce.md)

**Q.**

Implement `asyncReduce(array, asyncFn, initial)` — like `Array.reduce`, but the reducer is async. Each step must wait for the previous accumulator.

```javascript
await asyncReduce([1, 2, 3], async (acc, n) => acc + n, 0); // 6
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: start with the initial accumulator
// Step 2: for each item, await the async reducer
// Step 3: return the final accumulator

async function asyncReduce(array, fn, initial) {
  let acc = initial;                                  // running accumulator
  for (let i = 0; i < array.length; i++) {            // go in order
    acc = await fn(acc, array[i], i, array);          // wait before moving on
  }
  return acc;                                         // final value
}

// ============================================
// TEST CASES
// ============================================

const sleep = ms => new Promise(r => setTimeout(r, ms)); // fake latency

(async () => {
  // Test 1: simple sum with async work
  const sum = await asyncReduce([1, 2, 3, 4], async (acc, n) => {
    await sleep(10);                                  // pretend to call an API
    return acc + n;                                   // new accumulator
  }, 0);
  console.log(sum);                                   // Expected: 10

  // Test 2: build object, order matters
  const order = [];                                   // track call order
  const obj = await asyncReduce(['a', 'b', 'c'], async (acc, key, i) => {
    await sleep(30 - i * 10);                       // later items are FASTER
    order.push(key);                                  // still processed in order
    return { ...acc, [key]: i };
  }, {});
  console.log(obj, order);                            // Expected: { a: 0, b: 1, c: 2 } [ 'a', 'b', 'c' ]

  // Test 3: empty array returns initial
  console.log(await asyncReduce([], async (a, x) => a + x, 'init')); // Expected: init
})();
```

Each loop iteration awaits the reducer before touching the next element, so the accumulator is always a real value, never a promise. Order is guaranteed even when later items are faster.
हिंदी: हर iteration पर `await` होने से accumulator हमेशा असली value रहता है और क्रम बना रहता है।

## [Q210. Async Map with Limit](../../js-practice/07-async-challenges/210-async-map-with-limit.md)

**Q.**

Implement `mapLimit(array, limit, asyncFn)` — like `Promise.all(array.map(fn))` but with at most `limit` calls in flight. Results must be in input order. If any call rejects, reject the whole thing.

```javascript
await mapLimit([1, 2, 3, 4, 5], 2, async n => n * 2); // [2, 4, 6, 8, 10]
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: allocate results array and shared cursor
// Step 2: worker loops: take index, await fn, store result
// Step 3: run `limit` workers; any rejection propagates via Promise.all

async function mapLimit(array, limit, fn) {
  const results = new Array(array.length);            // output keeps input order
  let cursor = 0;                                     // next index to process

  async function worker() {
    while (cursor < array.length) {                   // while work remains
      const i = cursor++;                             // claim an index
      results[i] = await fn(array[i], i);             // map and store at same index
    }
  }

  const count = Math.min(limit, array.length);        // no idle workers
  await Promise.all(Array.from({ length: count }, worker)); // wait for all workers
  return results;                                     // ordered results
}

// ============================================
// TEST CASES
// ============================================

let active = 0, peak = 0;                             // concurrency tracking
const slowDouble = async n => {
  active++; peak = Math.max(peak, active);            // record peak concurrency
  await new Promise(r => setTimeout(r, 50 - n * 5));  // bigger n finishes faster
  active--;
  return n * 2;                                       // mapped value
};

(async () => {
  const out = await mapLimit([1, 2, 3, 4, 5, 6], 3, slowDouble);
  console.log(out);                                   // Expected: [ 2, 4, 6, 8, 10, 12 ]
  console.log('peak:', peak);                         // Expected: peak: 3

  console.log(await mapLimit([], 3, slowDouble));     // Expected: []

  try {
    await mapLimit([1, 2, 3], 2, async n => {
      if (n === 2) throw new Error('bad item');       // item 2 fails
      return n;
    });
  } catch (e) {
    console.log(e.message);                           // Expected: bad item
  }
})();
```

Workers pull items on demand, so concurrency never exceeds `limit` while slots are refilled instantly. Writing to `results[i]` guarantees output order regardless of finish order.
हिंदी: Index पर लिखने से output का क्रम input जैसा रहता है, चाहे कोई भी task पहले खत्म हो।

## [Q211. Waterfall Async Execution](../../js-practice/07-async-challenges/211-waterfall-async-execution.md)

**Q.**

Implement `waterfall(tasks, initial)`: run async functions in order, passing each function's result as the input to the next. Return the final value. If any task throws, stop immediately.

```javascript
await waterfall([double, addTen, toString], 5); // "20"
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: start with the initial value
// Step 2: await each task with the previous result
// Step 3: return the last result (a throw stops the loop)

async function waterfall(tasks, initial) {
  let value = initial;                                // value flowing through the chain
  for (const task of tasks) {                         // strict order
    value = await task(value);                        // feed previous output as input
  }
  return value;                                       // final output
}

// ============================================
// TEST CASES
// ============================================

const sleep = ms => new Promise(r => setTimeout(r, ms)); // fake latency

const double = async n => { await sleep(10); return n * 2; };        // 5 -> 10
const addTen = async n => { await sleep(10); return n + 10; };       // 10 -> 20
const toStr = async n => `${n}`;                                      // 20 -> "20"

(async () => {
  console.log(await waterfall([double, addTen, toStr], 5));   // Expected: 20
  console.log(typeof await waterfall([double, addTen, toStr], 5)); // Expected: string

  console.log(await waterfall([], 'untouched'));              // Expected: untouched

  const log = [];                                             // track which steps ran
  try {
    await waterfall([
      async x => { log.push('s1'); return x; },               // runs
      async () => { throw new Error('step 2 failed'); },      // throws
      async x => { log.push('s3'); return x; }                // never runs
    ], 1);
  } catch (e) {
    console.log(e.message, log);                              // Expected: step 2 failed [ 's1' ]
  }
})();
```

Each `await` resolves before the next call, so inputs are always concrete values. A thrown error exits the async function, so later steps never run.
हिंदी: Error आते ही function बाहर निकल जाता है, इसलिए आगे के steps नहीं चलते।

## [Q212. Race with Fallback](../../js-practice/07-async-challenges/212-race-with-fallback.md)

**Q.**

Call a primary source. If it fails OR takes longer than `ms`, use a fallback source instead. Return whichever valid data arrives (primary preferred).

```javascript
await fetchWithFallback(primaryApi, backupApi, 200);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: wrap primary in a timeout that rejects after `ms`
// Step 2: on any failure (error or timeout) call fallback
// Step 3: clear the timer once primary settles

async function fetchWithFallback(primary, fallback, ms) {
  let timerId;                                        // so we can clear it
  const timeout = new Promise((_, reject) => {
    timerId = setTimeout(() => reject(new Error('timeout')), ms); // slow primary -> reject
  });
  try {
    return await Promise.race([primary(), timeout]);  // primary wins if fast and OK
  } catch (err) {
    console.log(`primary failed (${err.message}), using fallback`); // log why
    return fallback();                                // use backup source
  } finally {
    clearTimeout(timerId);                            // always cleanup
  }
}

// ============================================
// TEST CASES
// ============================================

const source = (value, ms, shouldFail = false) => () => new Promise((resolve, reject) =>
  setTimeout(() => shouldFail ? reject(new Error('api error')) : resolve(value), ms)
);

(async () => {
  console.log(await fetchWithFallback(source('primary', 50), source('backup', 10), 200));
  // Expected: primary

  console.log(await fetchWithFallback(source('primary', 500), source('backup', 10), 100));
  // Expected: primary failed (timeout), using fallback
  //           backup

  console.log(await fetchWithFallback(source('primary', 20, true), source('backup', 10), 100));
  // Expected: primary failed (api error), using fallback
  //           backup
})();
```

`Promise.race` rejects on a slow primary (timer) or on a primary error, and both land in `catch`, where the fallback runs. `finally` clears the timer so nothing leaks.
हिंदी: Timeout या error दोनों `catch` में जाते हैं, वहीं fallback call होता है।

## [Q213. Polling with Async/Await](../../js-practice/07-async-challenges/213-polling-with-async-await.md)

**Q.**

Write `poll(fn, { interval, maxAttempts, until })` that calls an async function repeatedly (waiting `interval` ms between calls) until `until(result)` is true. Reject if `maxAttempts` is exceeded.

```javascript
await poll(checkJobStatus, { interval: 100, maxAttempts: 5, until: r => r.status === 'done' });
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: loop up to maxAttempts
// Step 2: call fn and test the stop condition
// Step 3: sleep between attempts, throw when attempts run out

const sleep = ms => new Promise(r => setTimeout(r, ms)); // delay helper

async function poll(fn, { interval = 100, maxAttempts = 5, until = Boolean } = {}) {
  for (let attempt = 1; attempt <= maxAttempts; attempt++) { // bounded loop
    const result = await fn(attempt);                 // wait for this call to finish
    if (until(result)) return result;                 // condition met -> done
    if (attempt < maxAttempts) await sleep(interval); // pause before next poll
  }
  throw new Error(`Polling gave up after ${maxAttempts} attempts`); // never satisfied
}

// ============================================
// TEST CASES
// ============================================

// Fake job: becomes "done" on the 3rd check
const jobStatus = async n => {
  console.log(`check #${n}`);                         // visible poll count
  return { status: n >= 3 ? 'done' : 'pending' };     // pending, pending, done
};

(async () => {
  const r = await poll(jobStatus, { interval: 20, maxAttempts: 5, until: x => x.status === 'done' });
  console.log(r);                                     // Expected: check #1, check #2, check #3, then { status: 'done' }

  try {
    await poll(async () => ({ status: 'pending' }), {
      interval: 10, maxAttempts: 2, until: x => x.status === 'done'
    });
  } catch (e) {
    console.log(e.message);                           // Expected: Polling gave up after 2 attempts
  }
})();
// Console order:
// check #1
// check #2
// check #3
// { status: 'done' }
// Polling gave up after 2 attempts
```

Awaiting `fn` before sleeping means polls never pile up if the server is slow. `maxAttempts` guarantees termination, and the `until` callback keeps the helper reusable.
हिंदी: `await` की वजह से requests overlap नहीं होते, और `maxAttempts` loop को खत्म होने की गारंटी देता है।

## [Q214. Debounce an Async Function](../../js-practice/07-async-challenges/214-debounce-async-function.md)

**Q.**

Create `debounceAsync(fn, wait)`. Rapid calls should run `fn` only once (with the LAST arguments) after `wait` ms of silence. Every caller must get a promise that resolves with that single result.

```javascript
const search = debounceAsync(apiSearch, 100);
search('a'); search('ab'); search('abc'); // apiSearch runs once with 'abc'
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: on every call, reset the timer
// Step 2: remember each caller's resolve/reject
// Step 3: when timer fires, run fn once and settle everyone

function debounceAsync(fn, wait) {
  let timerId = null;                                 // active timer
  let pending = [];                                   // waiting callers { resolve, reject }

  return function (...args) {
    return new Promise((resolve, reject) => {
      pending.push({ resolve, reject });              // register this caller
      clearTimeout(timerId);                          // cancel previous timer
      timerId = setTimeout(async () => {              // start a fresh countdown
        const callers = pending;                      // snapshot waiting callers
        pending = [];                                 // reset for next burst
        try {
          const result = await fn.apply(this, args);  // run once with LAST args
          callers.forEach(c => c.resolve(result));    // everyone gets the result
        } catch (err) {
          callers.forEach(c => c.reject(err));        // everyone gets the error
        }
      }, wait);
    });
  };
}

// ============================================
// TEST CASES
// ============================================

let apiCalls = 0;                                     // how many times API really ran
const apiSearch = async q => {
  apiCalls++;                                         // count real calls
  await new Promise(r => setTimeout(r, 10));          // fake latency
  return `result:${q}`;
};

(async () => {
  const search = debounceAsync(apiSearch, 50);        // 50ms debounce

  const results = await Promise.all([search('a'), search('ab'), search('abc')]); // burst
  console.log(results);                               // Expected: [ 'result:abc', 'result:abc', 'result:abc' ]
  console.log('api calls:', apiCalls);                // Expected: api calls: 1

  await new Promise(r => setTimeout(r, 80));          // wait out the debounce window
  console.log(await search('xyz'));                   // Expected: result:xyz
  console.log('api calls:', apiCalls);                // Expected: api calls: 2
})();
```

Each call restarts the timer, so only the final one fires. Saving every `resolve/reject` means earlier callers are not left with a promise that never settles.
हिंदी: हर call timer reset करता है, और सारे pending promises एक ही result से resolve होते हैं।

## [Q215. Memoize an Async Function](../../js-practice/07-async-challenges/215-memoize-async-function.md)

**Q.**

Write `memoizeAsync(fn)` that caches results by arguments. Concurrent calls with the same arguments must share ONE in-flight request, and failed calls must NOT be cached.

```javascript
const getUser = memoizeAsync(fetchUser);
await Promise.all([getUser(1), getUser(1)]); // fetchUser called once
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: build a cache key from the arguments
// Step 2: if key exists return the cached promise
// Step 3: otherwise call fn, store promise, remove it on failure

function memoizeAsync(fn) {
  const cache = new Map();                            // key -> promise

  return function (...args) {
    const key = JSON.stringify(args);                 // simple key from arguments
    if (cache.has(key)) return cache.get(key);        // reuse (in-flight OR settled) promise

    const promise = fn.apply(this, args)              // start the real call
      .catch(err => {
        cache.delete(key);                            // do NOT cache failures
        throw err;                                    // keep rejection for callers
      });

    cache.set(key, promise);                          // store immediately (before it resolves)
    return promise;
  };
}

// ============================================
// TEST CASES
// ============================================

let calls = 0;                                        // real call counter
const fetchUser = async id => {
  calls++;                                            // count real executions
  await new Promise(r => setTimeout(r, 30));          // fake latency
  if (id === 99) throw new Error('not found');        // simulate failure
  return { id };
};

(async () => {
  const getUser = memoizeAsync(fetchUser);

  const [a, b] = await Promise.all([getUser(1), getUser(1)]); // concurrent, same args
  console.log(a === b, calls);                        // Expected: true 1

  await getUser(1);                                   // later call, from cache
  console.log(calls);                                 // Expected: 1

  await getUser(2);                                   // different args -> new call
  console.log(calls);                                 // Expected: 2

  await getUser(99).catch(e => console.log(e.message)); // Expected: not found
  await getUser(99).catch(e => console.log(e.message)); // Expected: not found
  console.log(calls);                                 // Expected: 4 (failure retried, not cached)
})();
```

Storing the promise synchronously means a second call made while the first is pending finds it in the cache. The `catch` removes failed entries so the next call can retry.
हिंदी: Promise तुरंत store होता है इसलिए दूसरा call वही promise पाता है; fail होने पर entry हट जाती है।

## [Q216. Queue Async Tasks](../../js-practice/07-async-challenges/216-queue-async-tasks.md)

**Q.**

Build an `AsyncQueue` class. `add(task)` returns a promise for that task's result. Tasks run in FIFO order with a configurable `concurrency`. Tasks may be added at any time, even while others run.

```javascript
const q = new AsyncQueue(1);
q.add(() => job('A')).then(console.log);
q.add(() => job('B')).then(console.log);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: store tasks with their resolve/reject in a FIFO array
// Step 2: _next() starts tasks while there is free capacity
// Step 3: when a task ends, decrement running and call _next() again

class AsyncQueue {
  constructor(concurrency = 1) {
    this.concurrency = concurrency;                   // max parallel tasks
    this.running = 0;                                 // tasks currently running
    this.queue = [];                                  // waiting tasks (FIFO)
  }

  add(task) {
    return new Promise((resolve, reject) => {         // caller gets a promise
      this.queue.push({ task, resolve, reject });     // enqueue
      this._next();                                   // try to start immediately
    });
  }

  _next() {
    while (this.running < this.concurrency && this.queue.length) { // free slot + work
      const { task, resolve, reject } = this.queue.shift();        // oldest task first
      this.running++;                                 // occupy a slot
      task()
        .then(resolve, reject)                        // pass result/error to caller
        .finally(() => {
          this.running--;                             // free the slot
          this._next();                               // pull next task
        });
    }
  }
}

// ============================================
// TEST CASES
// ============================================

const job = (name, ms) => () => new Promise(resolve => {
  console.log(`start ${name}`);                       // when it begins
  setTimeout(() => { console.log(`end ${name}`); resolve(name); }, ms); // when it ends
});

(async () => {
  const q = new AsyncQueue(1);                        // one at a time
  const results = await Promise.all([
    q.add(job('A', 60)),
    q.add(job('B', 20)),
    q.add(job('C', 10)),
  ]);
  console.log(results);                               // Expected: [ 'A', 'B', 'C' ]
})();
// Console order:
// start A
// end A
// start B
// end B
// start C
// end C
// [ 'A', 'B', 'C' ]
```

`running` caps concurrency and `_next()` is called both on `add` and after every finish, so the queue drains itself. Wrapping each task in a promise lets callers `await` their own result.
हिंदी: हर task खत्म होते ही `_next()` चलता है, इसलिए queue अपने आप खाली होती रहती है।

## [Q217. Batch API Calls](../../js-practice/07-async-challenges/217-batch-api-calls.md)

**Q.**

You have 10 ids and an API that accepts at most 4 ids per request. Split the ids into batches, call the API once per batch (batches in order), and return one flat result array in the original order.

```javascript
await batchFetch([1,2,3,4,5,6,7,8,9,10], 4, fetchUsersByIds);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: split ids into chunks of `size`
// Step 2: call the batch API for each chunk (sequentially)
// Step 3: flatten into a single ordered array

function chunk(array, size) {
  const chunks = [];                                  // result chunks
  for (let i = 0; i < array.length; i += size) {      // jump by `size`
    chunks.push(array.slice(i, i + size));            // take one chunk
  }
  return chunks;
}

async function batchFetch(ids, size, fetchBatch) {
  const results = [];                                 // flat output
  for (const group of chunk(ids, size)) {             // one request per chunk
    const data = await fetchBatch(group);             // wait for this batch
    results.push(...data);                            // append in order
  }
  return results;
}

// ============================================
// TEST CASES
// ============================================

let requests = 0;                                     // number of API calls made
const fetchUsersByIds = async ids => {
  requests++;                                         // count the request
  console.log(`request ${requests}:`, ids);           // show the batch
  await new Promise(r => setTimeout(r, 10));          // fake latency
  return ids.map(id => ({ id }));                     // fake users
};

(async () => {
  const users = await batchFetch([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 4, fetchUsersByIds);
  // Expected logs:
  // request 1: [ 1, 2, 3, 4 ]
  // request 2: [ 5, 6, 7, 8 ]
  // request 3: [ 9, 10 ]
  console.log(users.length, users[9]);                // Expected: 10 { id: 10 }
  console.log('requests:', requests);                 // Expected: requests: 3

  console.log(await batchFetch([], 4, fetchUsersByIds)); // Expected: []
})();
```

`slice` makes consistent chunks (the last one may be smaller). Sequential awaiting keeps order and limits load; 10 ids become 3 requests instead of 10.
हिंदी: 10 ids के लिए 10 की जगह सिर्फ 3 requests लगती हैं, और order बना रहता है।

## [Q218. Cache API Responses](../../js-practice/07-async-challenges/218-cache-api-responses.md)

**Q.**

Build `createCachedFetcher(fetchFn, ttl)`. Repeated requests for the same URL within `ttl` ms return the cached response without hitting the network. After expiry, fetch again. Expose a `clear()` method.

```javascript
const get = createCachedFetcher(api, 100);
await get('/users'); await get('/users'); // 1 network call
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Map url -> { promise, expiresAt }
// Step 2: valid hit -> return cached promise
// Step 3: miss/expired -> fetch, store; on error remove entry

function createCachedFetcher(fetchFn, ttl) {
  const cache = new Map();                            // url -> entry

  async function get(url) {
    const entry = cache.get(url);                     // look up
    if (entry && Date.now() < entry.expiresAt) {      // fresh?
      return entry.promise;                           // serve from cache
    }
    const promise = fetchFn(url);                     // start network call
    cache.set(url, { promise, expiresAt: Date.now() + ttl }); // store immediately
    try {
      return await promise;                           // wait for result
    } catch (err) {
      cache.delete(url);                              // never cache errors
      throw err;
    }
  }

  get.clear = () => cache.clear();                    // manual invalidation
  return get;
}

// ============================================
// TEST CASES
// ============================================

let network = 0;                                      // real network hits
const api = async url => {
  network++;                                          // count hit
  await new Promise(r => setTimeout(r, 10));          // fake latency
  if (url === '/bad') throw new Error('500');         // simulate server error
  return { url, hit: network };                       // response includes hit number
};

const sleep = ms => new Promise(r => setTimeout(r, ms)); // wait helper

(async () => {
  const get = createCachedFetcher(api, 100);          // 100ms TTL

  console.log(await get('/users'));                   // Expected: { url: '/users', hit: 1 }
  console.log(await get('/users'));                   // Expected: { url: '/users', hit: 1 } (cached)
  console.log('network:', network);                   // Expected: network: 1

  await sleep(150);                                   // let TTL expire
  console.log(await get('/users'));                   // Expected: { url: '/users', hit: 2 }

  get.clear();                                        // manual invalidate
  console.log(await get('/users'));                   // Expected: { url: '/users', hit: 3 }

  await get('/bad').catch(e => console.log(e.message)); // Expected: 500
  await get('/bad').catch(e => console.log(e.message)); // Expected: 500 (errors not cached)
  console.log('network:', network);                   // Expected: network: 5
})();
```

Caching the promise dedupes concurrent requests and TTL bounds staleness. Deleting entries on error prevents a temporary failure from being served repeatedly.
हिंदी: TTL से पुराना data नहीं मिलता, और error cache में नहीं रखा जाता।

## [Q219. Abort a Fetch Request](../../js-practice/07-async-challenges/219-abort-fetch-request.md)

**Q.**

Use `AbortController` to cancel an in-flight `fetch`. Show (1) manual abort, (2) automatic abort after a timeout, and (3) how to tell an abort apart from a real network error.

```javascript
const controller = new AbortController();
fetch(url, { signal: controller.signal });
controller.abort(); // rejects with AbortError
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: start a local server that responds slowly (so abort is testable)
// Step 2: fetch with a signal; abort manually / via timeout
// Step 3: check err.name === 'AbortError'

const http = require('http');                         // Node core module

async function fetchJson(url, { signal } = {}) {
  try {
    const res = await fetch(url, { signal });         // signal links fetch to controller
    return await res.json();                          // parse body
  } catch (err) {
    if (err.name === 'AbortError') return 'aborted';  // manual abort
    if (err.name === 'TimeoutError') return 'timed out'; // AbortSignal.timeout
    throw err;                                        // real network errors bubble up
  }
}

// ============================================
// TEST CASES
// ============================================

const server = http.createServer((req, res) => {     // slow server: replies after 300ms
  setTimeout(() => {
    res.setHeader('Content-Type', 'application/json');
    res.end(JSON.stringify({ ok: true }));            // tiny JSON body
  }, 300);
});

server.listen(0, async () => {                        // port 0 = any free port
  const url = `http://127.0.0.1:${server.address().port}/`; // build URL

  // Test 1: no abort -> normal result
  console.log(await fetchJson(url));                  // Expected: { ok: true }

  // Test 2: manual abort after 50ms
  const controller = new AbortController();           // create controller
  setTimeout(() => controller.abort(), 50);           // cancel quickly
  console.log(await fetchJson(url, { signal: controller.signal })); // Expected: aborted

  // Test 3: built-in timeout signal (Node 18+)
  console.log(await fetchJson(url, { signal: AbortSignal.timeout(50) })); // Expected: timed out

  // Test 4: abort before sending
  const early = new AbortController();
  early.abort();                                      // already aborted
  console.log(await fetchJson(url, { signal: early.signal })); // Expected: aborted

  server.closeAllConnections?.();                     // drop leftover sockets
  server.close();                                     // let Node exit
});
```

The signal is a one-way channel: `abort()` fires an event that fetch listens to, rejecting its promise and closing the connection. `AbortSignal.timeout(ms)` is a signal that aborts itself with `TimeoutError`.
हिंदी: `abort()` signal पर event भेजता है, जिससे fetch reject होकर connection बंद कर देता है।

## [Q220. Stream Large Data](../../js-practice/07-async-challenges/220-stream-large-data.md)

**Q.**

Process a huge dataset without loading it all into memory. Use an async generator and a `ReadableStream` to read data chunk by chunk, count lines and sum numbers as they arrive.

```javascript
for await (const chunk of stream) process(chunk); // memory stays small
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: producer = async generator that yields chunks (fake large source)
// Step 2: wrap it in a ReadableStream (like fetch().body)
// Step 3: consume with for await, handling lines that span chunk borders

async function* produce(totalLines, chunkSize) {
  let text = '';                                      // build the full text lazily below
  for (let n = 1; n <= totalLines; n++) text += `${n}\n`; // one number per line
  for (let i = 0; i < text.length; i += chunkSize) {  // cut into fixed-size pieces
    await new Promise(r => setTimeout(r, 1));         // simulate network delay
    yield text.slice(i, i + chunkSize);               // chunk may cut a line in half!
  }
}

function toStream(asyncIterable) {
  const iterator = asyncIterable[Symbol.asyncIterator](); // get iterator
  return new ReadableStream({
    async pull(controller) {                          // called when consumer wants more
      const { value, done } = await iterator.next();  // next chunk
      if (done) controller.close();                   // no more data
      else controller.enqueue(value);                 // push chunk downstream
    }
  });
}

async function summarize(stream) {
  let leftover = '';                                  // partial line carried across chunks
  let lines = 0, sum = 0, chunks = 0;                 // running totals
  const handle = line => {                            // process one complete line
    if (line === '') return;                          // skip blanks
    lines++; sum += Number(line);                     // update totals
  };
  for await (const chunk of stream) {                 // consume incrementally
    chunks++;
    const parts = (leftover + chunk).split('\n');     // join leftover + split lines
    leftover = parts.pop();                           // last part may be incomplete
    parts.forEach(handle);                            // handle complete lines
  }
  handle(leftover);                                   // flush the final partial line
  return { lines, sum, chunks };
}

// ============================================
// TEST CASES
// ============================================

(async () => {
  const stream = toStream(produce(1000, 100));       // 1000 lines in 100-char chunks
  const result = await summarize(stream);
  console.log(result.lines, result.sum);              // Expected: 1000 500500
  console.log(result.chunks > 1);                     // Expected: true (streamed, not one blob)

  const small = await summarize(toStream(produce(5, 3)));
  console.log(small.lines, small.sum);                // Expected: 5 15
})();
```

`pull` is called only when the consumer is ready, giving natural backpressure. Carrying `leftover` handles lines split across chunk boundaries, which is the classic streaming bug.
हिंदी: `leftover` अधूरी line को अगले chunk से जोड़ता है, और `pull` से backpressure अपने आप मिलता है।
