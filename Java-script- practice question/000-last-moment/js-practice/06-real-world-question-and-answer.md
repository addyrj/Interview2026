# Real World Q&A

## Important scenario Q&A

**Q. A filter interface triggers network requests with every keystroke. What should the helper guarantee?**

**A.** Debounce requests, cancel or ignore obsolete results and clean up the timer when disposed. Test input bursts and a stale response that completes last.

## [Q181. Build Search with Debounce](../../js-practice/06-real-world/181-search-with-debounce.md)

**Q.**

Build a search-box feature: call the API only after the user stops typing for `delay` ms, and ignore stale (out-of-order) responses.

```javascript
const search = createSearch(fetchResults, render, 300);
input.addEventListener('input', e => search(e.target.value));
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: generic debounce helper
function debounce(fn, delay) {
  let timerId;                                   // holds pending timer
  return function (...args) {
    clearTimeout(timerId);                       // cancel previous call
    timerId = setTimeout(() => fn.apply(this, args), delay); // schedule new one
  };
}

// Step 2: search feature = debounce + stale response guard
function createSearch(fetchFn, onResult, delay) {
  let latestId = 0;                              // id of newest request
  return debounce(async (query) => {             // debounced handler
    const myId = ++latestId;                     // Step 3: tag this request
    const data = await fetchFn(query);           // call API
    if (myId !== latestId) return;               // Step 4: newer request exists -> drop
    onResult(data);                              // render only fresh data
  }, delay);
}

// ============================================
// TEST CASES
// ============================================

const sleep = (ms) => new Promise((r) => setTimeout(r, ms)); // wait helper
const fakeFetch = (q) => sleep(q === 're' ? 50 : 10).then(() => `results for ${q}`); // slow for 're'
const search = createSearch(fakeFetch, (d) => console.log(d), 20); // 20ms debounce

(async () => {
  search('r'); search('re'); search('rea');      // rapid typing
  await sleep(100);                              // Expected: results for rea
  search('re');                                  // fires after 20ms, slow API (50ms)
  await sleep(25);                               // 're' request is now in flight
  search('go');                                  // newer query
  await sleep(150);                              // Expected: results for go  ('re' dropped)
})();
```

Debounce collapses a burst of keystrokes into one call. The `latestId` counter lets slower old responses detect they are outdated and exit silently.
हिंदी: हर request को id मिलती है — सिर्फ latest id वाला response ही screen पर दिखता है।

## [Q182. Build Infinite Scroll Logic](../../js-practice/06-real-world/182-infinite-scroll-logic.md)

**Q.**

Build the core logic of infinite scroll: when the user scrolls near the bottom, load the next page — never load twice at once, and stop when no more data exists. Keep it DOM-free so it is testable.

```javascript
const scroller = createInfiniteScroll(fetchPage, appendItems);
window.addEventListener('scroll', () => scroller.onScroll({ scrollTop, clientHeight, scrollHeight }));
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function createInfiniteScroll(fetchPage, onAppend, threshold = 100) {
  let page = 1;                                  // Step 1: next page to load
  let loading = false;                           // guard against parallel loads
  let hasMore = true;                            // stops when server has no more

  async function loadMore() {
    if (loading || !hasMore) return;             // Step 2: ignore if busy / finished
    loading = true;                              // lock
    try {
      const items = await fetchPage(page);       // Step 3: fetch current page
      if (items.length === 0) hasMore = false;   // empty page -> end of data
      else { onAppend(items); page++; }          // append and advance page
    } finally {
      loading = false;                           // always unlock
    }
  }

  function onScroll({ scrollTop, clientHeight, scrollHeight }) {
    const nearBottom = scrollTop + clientHeight >= scrollHeight - threshold; // Step 4
    if (nearBottom) return loadMore();           // trigger load
  }

  return { onScroll, loadMore };                 // public API
}

// ============================================
// TEST CASES
// ============================================

const pages = { 1: ['a', 'b'], 2: ['c', 'd'], 3: [] }; // fake server data
const fetchPage = (p) => new Promise((r) => setTimeout(() => r(pages[p] || []), 10));
const s = createInfiniteScroll(fetchPage, (items) => console.log('append', items));

(async () => {
  await s.onScroll({ scrollTop: 0, clientHeight: 500, scrollHeight: 2000 });   // far from bottom -> nothing
  const p1 = s.onScroll({ scrollTop: 1450, clientHeight: 500, scrollHeight: 2000 }); // near bottom
  s.onScroll({ scrollTop: 1460, clientHeight: 500, scrollHeight: 2000 });       // ignored (loading)
  await p1;                                      // Expected: append [ 'a', 'b' ]
  await s.onScroll({ scrollTop: 1500, clientHeight: 500, scrollHeight: 2000 }); // Expected: append [ 'c', 'd' ]
  await s.onScroll({ scrollTop: 1500, clientHeight: 500, scrollHeight: 2000 }); // empty page -> hasMore=false
  await s.onScroll({ scrollTop: 1500, clientHeight: 500, scrollHeight: 2000 }); // nothing more happens
  console.log('done');                           // Expected: done
})();
```

The scroll check is pure math, so no DOM is needed. The `loading` flag prevents duplicate fetches while scroll events fire rapidly; `hasMore` stops useless calls.
हिंदी: Scroll का हिसाब सिर्फ math है; flag double fetch रोकता है और hasMore अंत पर रुकता है।

## [Q183. Build Retry API Call](../../js-practice/06-real-world/183-retry-api-call.md)

**Q.**

Build `fetchWithRetry(fn, { retries, delay })` that retries a failing API call with exponential backoff, but only for retryable errors (network / 5xx), not for 4xx.

```javascript
const data = await fetchWithRetry(() => getUser(1), { retries: 3, delay: 100 });
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

const sleep = (ms) => new Promise((r) => setTimeout(r, ms)); // Step 1: wait helper

const isRetryable = (err) => !err.status || err.status >= 500; // Step 2: network or 5xx only

async function fetchWithRetry(fn, { retries = 3, delay = 100 } = {}) {
  let lastError;                                 // remember last failure
  for (let attempt = 0; attempt <= retries; attempt++) { // Step 3: 1 try + N retries
    try {
      return await fn(attempt);                  // success -> return result
    } catch (err) {
      lastError = err;                           // save error
      if (!isRetryable(err) || attempt === retries) break; // Step 4: stop if not retryable / last
      await sleep(delay * 2 ** attempt);         // Step 5: exponential backoff
    }
  }
  throw lastError;                               // give up with last error
}

// ============================================
// TEST CASES
// ============================================

let calls = 0;                                   // count attempts
const flaky = async () => {
  calls++;                                       // track call
  if (calls < 3) throw Object.assign(new Error('Server down'), { status: 503 }); // fail twice
  return 'ok';                                   // third time works
};

const notFound = async () => { throw Object.assign(new Error('Not found'), { status: 404 }); };

(async () => {
  console.log(await fetchWithRetry(flaky, { retries: 3, delay: 10 })); // Expected: ok
  console.log('attempts:', calls);               // Expected: attempts: 3
  try { await fetchWithRetry(notFound, { retries: 3, delay: 10 }); }
  catch (e) { console.log(e.message); }          // Expected: Not found (no retries)
})();
```

Each failure waits longer (10, 20, 40ms...) so a struggling server gets breathing room. Non-retryable errors break out immediately, saving time.
हिंदी: हर बार delay दोगुना होता है, और 404 जैसे errors पर तुरंत रुक जाते हैं।

## [Q184. Build Request Queue](../../js-practice/06-real-world/184-request-queue.md)

**Q.**

Build a `RequestQueue(concurrency)` that accepts async tasks, runs at most `concurrency` at once, and returns a promise for each task's result (FIFO order).

```javascript
const q = new RequestQueue(2);
q.add(() => fetch('/a')); q.add(() => fetch('/b')); q.add(() => fetch('/c')); // c waits
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

class RequestQueue {
  constructor(concurrency = 2) {
    this.concurrency = concurrency;              // Step 1: max parallel tasks
    this.running = 0;                            // currently running count
    this.waiting = [];                           // FIFO list of pending jobs
  }

  add(task) {
    return new Promise((resolve, reject) => {    // Step 2: caller gets a promise
      this.waiting.push({ task, resolve, reject }); // store job
      this._next();                              // try to start
    });
  }

  _next() {
    while (this.running < this.concurrency && this.waiting.length) { // Step 3: free slot?
      const { task, resolve, reject } = this.waiting.shift(); // take oldest job
      this.running++;                            // occupy slot
      task()
        .then(resolve, reject)                   // pass result / error to caller
        .finally(() => { this.running--; this._next(); }); // Step 4: free slot, start next
    }
  }
}

// ============================================
// TEST CASES
// ============================================

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const job = (name, ms) => async () => {
  console.log('start', name);                    // log start
  await sleep(ms);                               // simulate request
  console.log('end', name);                      // log end
  return name.toUpperCase();                     // result
};

const q = new RequestQueue(2);
Promise.all([q.add(job('a', 30)), q.add(job('b', 10)), q.add(job('c', 10))])
  .then((r) => console.log(r));
// Expected:
// start a
// start b
// end b
// start c
// end c
// end a
// [ 'A', 'B', 'C' ]
```

`running` never exceeds `concurrency` because `_next` only starts jobs while a slot is free. Finishing a job frees a slot and pulls the next one automatically.
हिंदी: Task खत्म होते ही slot खाली होता है और अगला waiting task अपने आप शुरू हो जाता है।

## [Q185. Build Cache with TTL](../../js-practice/06-real-world/185-cache-with-ttl.md)

**Q.**

Build a `TTLCache` where each entry expires after `ttl` milliseconds. Support `set`, `get`, `has`, `delete`, `size`. Expired entries must behave as missing.

```javascript
const cache = new TTLCache(1000);
cache.set('user', { id: 1 });   // valid for 1 second
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

class TTLCache {
  constructor(defaultTtl, now = () => Date.now()) {
    this.defaultTtl = defaultTtl;                // Step 1: default lifetime in ms
    this.now = now;                              // injectable clock (easy to test)
    this.store = new Map();                      // key -> { value, expiresAt }
  }

  set(key, value, ttl = this.defaultTtl) {
    this.store.set(key, { value, expiresAt: this.now() + ttl }); // Step 2: save with expiry
    return this;                                 // allow chaining
  }

  get(key) {
    const entry = this.store.get(key);           // Step 3: look up
    if (!entry) return undefined;                // missing
    if (this.now() >= entry.expiresAt) {         // Step 4: expired?
      this.store.delete(key);                    // lazy cleanup
      return undefined;                          // behave as missing
    }
    return entry.value;                          // still fresh
  }

  has(key) { return this.get(key) !== undefined; } // reuse get logic
  delete(key) { return this.store.delete(key); }   // manual removal

  get size() {
    for (const key of [...this.store.keys()]) this.get(key); // purge expired first
    return this.store.size;                      // live entries only
  }
}

// ============================================
// TEST CASES
// ============================================

let time = 0;                                    // fake clock
const cache = new TTLCache(1000, () => time);    // 1s default TTL
cache.set('a', 1).set('b', 2, 500);              // b lives only 500ms

console.log(cache.get('a'));                     // Expected: 1
time = 600;                                      // advance 600ms
console.log(cache.get('b'));                     // Expected: undefined (expired)
console.log(cache.get('a'));                     // Expected: 1
time = 1000;                                     // advance to 1000ms
console.log(cache.has('a'), cache.size);         // Expected: false 0
```

Expiry is just a timestamp compare, so no timers are needed. Lazy deletion on access keeps it simple; the injected clock makes tests deterministic.
हिंदी: Timer की ज़रूरत नहीं — access पर timestamp compare करके expired entry हटा देते हैं।

## [Q186. Build Rate Limiter](../../js-practice/06-real-world/186-rate-limiter.md)

**Q.**

Build a `RateLimiter(limit, windowMs)` that allows at most `limit` requests per user in any sliding `windowMs` window. `allow(userId)` returns `true`/`false`.

```javascript
const limiter = new RateLimiter(3, 1000);
limiter.allow('u1'); // true (max 3 per second)
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

class RateLimiter {
  constructor(limit, windowMs, now = () => Date.now()) {
    this.limit = limit;                          // Step 1: max requests per window
    this.windowMs = windowMs;                    // window size
    this.now = now;                              // injectable clock
    this.hits = new Map();                       // userId -> [timestamps]
  }

  allow(userId) {
    const t = this.now();                        // Step 2: current time
    const list = (this.hits.get(userId) || [])   // existing timestamps
      .filter((ts) => t - ts < this.windowMs);   // Step 3: keep only inside window
    if (list.length >= this.limit) {             // Step 4: over limit?
      this.hits.set(userId, list);               // save cleaned list
      return false;                              // reject
    }
    list.push(t);                                // Step 5: record this request
    this.hits.set(userId, list);                 // save
    return true;                                 // accept
  }
}

// ============================================
// TEST CASES
// ============================================

let time = 0;                                    // fake clock
const limiter = new RateLimiter(3, 1000, () => time);

console.log(limiter.allow('u1'), limiter.allow('u1'), limiter.allow('u1')); // Expected: true true true
console.log(limiter.allow('u1'));                // Expected: false (4th in window)
console.log(limiter.allow('u2'));                // Expected: true (other user unaffected)
time = 1001;                                     // window slides past old hits
console.log(limiter.allow('u1'));                // Expected: true
```

Filtering timestamps makes the window slide smoothly instead of resetting at fixed boundaries. Each user has an independent list, so one noisy user does not block others.
हिंदी: Sliding window में पुराने timestamps हटते रहते हैं, इसलिए limit सही तरह से लागू होती है।

## [Q187. Build Event Bus](../../js-practice/06-real-world/187-event-bus.md)

**Q.**

Build a global `EventBus` so unrelated modules/components can communicate: `on`, `once`, `off`, `emit`. `on` should return an unsubscribe function.

```javascript
const unsub = bus.on('login', user => console.log(user));
bus.emit('login', { name: 'Adi' });
unsub();
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

class EventBus {
  constructor() {
    this.handlers = new Map();                   // Step 1: event -> Set(handlers)
  }

  on(event, handler) {
    if (!this.handlers.has(event)) this.handlers.set(event, new Set()); // Step 2: create set
    this.handlers.get(event).add(handler);       // register handler
    return () => this.off(event, handler);       // Step 3: return unsubscribe fn
  }

  once(event, handler) {
    const wrapper = (...args) => {               // wrapper removes itself after first call
      this.off(event, wrapper);                  // unsubscribe first
      handler(...args);                          // then run handler
    };
    return this.on(event, wrapper);              // register wrapper
  }

  off(event, handler) {
    this.handlers.get(event)?.delete(handler);   // remove handler if present
  }

  emit(event, ...args) {
    const set = this.handlers.get(event);        // Step 4: find handlers
    if (!set) return false;                      // nobody listening
    [...set].forEach((h) => h(...args));         // copy so off() inside handler is safe
    return true;                                 // delivered
  }
}

// ============================================
// TEST CASES
// ============================================

const bus = new EventBus();
const unsub = bus.on('login', (u) => console.log('A got', u.name)); // permanent listener
bus.once('login', (u) => console.log('B once', u.name));            // one-time listener

bus.emit('login', { name: 'Adi' });              // Expected: A got Adi  then  B once Adi
bus.emit('login', { name: 'Raj' });              // Expected: A got Raj
unsub();                                         // remove A
console.log(bus.emit('login', { name: 'Sam' })); // Expected: true (set exists, but no handlers run)
console.log(bus.emit('logout'));                 // Expected: false
```

A `Set` prevents duplicate handlers and gives O(1) removal. Returning an unsubscribe function makes cleanup (e.g. React `useEffect`) trivial.
हिंदी: Set से duplicate नहीं होते, और unsubscribe function से cleanup आसान हो जाता है।

## [Q188. Build State Manager](../../js-practice/06-real-world/188-state-manager.md)

**Q.**

Build a mini Redux: `createStore(reducer, initialState)` with `getState`, `dispatch(action)`, `subscribe(listener)` (returns unsubscribe). State must change only through reducers.

```javascript
const store = createStore(reducer, { count: 0 });
store.dispatch({ type: 'inc' });
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function createStore(reducer, initialState) {
  let state = initialState;                      // Step 1: private state (closure)
  const listeners = new Set();                   // subscribers

  const getState = () => state;                  // Step 2: read-only access

  const dispatch = (action) => {
    state = reducer(state, action);              // Step 3: compute NEW state
    listeners.forEach((l) => l(state));          // Step 4: notify everyone
    return action;                               // return action like Redux
  };

  const subscribe = (listener) => {
    listeners.add(listener);                     // Step 5: register
    return () => listeners.delete(listener);     // unsubscribe function
  };

  dispatch({ type: '@@INIT' });                  // let reducer set defaults
  return { getState, dispatch, subscribe };      // public API
}

// ============================================
// TEST CASES
// ============================================

function reducer(state = { count: 0 }, action) {
  switch (action.type) {
    case 'inc': return { ...state, count: state.count + 1 };            // new object, no mutation
    case 'add': return { ...state, count: state.count + action.payload };
    default: return state;                       // unknown action -> same state
  }
}

const store = createStore(reducer, { count: 0 });
const unsub = store.subscribe((s) => console.log('state ->', s.count)); // log on change

store.dispatch({ type: 'inc' });                 // Expected: state -> 1
store.dispatch({ type: 'add', payload: 5 });     // Expected: state -> 6
unsub();                                         // stop listening
store.dispatch({ type: 'inc' });                 // (no log)
console.log(store.getState());                   // Expected: { count: 7 }
```

The reducer is a pure function returning a new object, so changes are predictable and detectable by reference. Subscribers are notified after every dispatch.
हिंदी: Reducer हमेशा नया object लौटाता है, इसलिए state predictable रहती है।

## [Q189. Build Router (SPA)](../../js-practice/06-real-world/189-spa-router.md)

**Q.**

Build a client-side router: register routes with params (`/user/:id`), `navigate(path)` pushes history and runs the matching handler with `{ params, query }`, with a 404 fallback. Inject `history` so it is testable in Node.

```javascript
router.add('/user/:id', ({ params }) => render(params.id));
router.navigate('/user/42?tab=info');
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

class Router {
  constructor(history) {
    this.history = history;                      // Step 1: injected (window.history in browser)
    this.routes = [];                            // list of { regex, keys, handler }
    this.notFound = () => console.log('404');    // default fallback
  }

  add(pattern, handler) {
    const keys = [];                             // param names, e.g. ['id']
    const source = pattern.replace(/:(\w+)/g, (_, k) => { keys.push(k); return '([^/]+)'; }); // Step 2: :id -> capture group
    this.routes.push({ regex: new RegExp(`^${source}$`), keys, handler }); // store compiled route
    return this;                                 // chaining
  }

  navigate(url) {
    this.history.pushState({}, '', url);         // Step 3: change address bar (no reload)
    this.resolve(url);                           // run matching handler
  }

  resolve(url) {
    const [path, qs = ''] = url.split('?');      // Step 4: split path and query
    const query = Object.fromEntries(new URLSearchParams(qs)); // parse query string
    for (const { regex, keys, handler } of this.routes) {
      const m = path.match(regex);               // try each route
      if (m) {
        const params = Object.fromEntries(keys.map((k, i) => [k, m[i + 1]])); // Step 5: build params
        return handler({ params, query });       // call handler
      }
    }
    return this.notFound(path);                  // nothing matched
  }
}

// ============================================
// TEST CASES
// ============================================

const fakeHistory = { pushState: (s, t, url) => console.log('push', url) }; // stand-in for window.history
const router = new Router(fakeHistory);
router
  .add('/', () => console.log('home'))
  .add('/user/:id', ({ params, query }) => console.log('user', params.id, query))
  .add('/post/:pid/comment/:cid', ({ params }) => console.log(params));

router.navigate('/');                            // Expected: push /  then  home
router.navigate('/user/42?tab=info');            // Expected: push /user/42?tab=info  then  user 42 { tab: 'info' }
router.navigate('/post/7/comment/3');            // Expected: push ...  then  { pid: '7', cid: '3' }
router.navigate('/nope');                        // Expected: push /nope  then  404
// Browser wiring: window.addEventListener('popstate', () => router.resolve(location.pathname));
```

`pushState` changes the URL without a reload, and the router re-renders based on the matched pattern. `popstate` handles back/forward buttons.
हिंदी: pushState URL बदलता है बिना reload के, और regex से सही handler और params मिल जाते हैं।

## [Q190. Build Template Engine](../../js-practice/06-real-world/190-template-engine.md)

**Q.**

Build `render(template, data)` that replaces `{{ path }}` placeholders (supports nested paths like `user.name`), HTML-escapes values, and supports `{{{ raw }}}` for unescaped output. Missing values become empty string.

```javascript
render('Hi {{ user.name }}!', { user: { name: 'Adi' } }); // "Hi Adi!"
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

const escapeHtml = (s) =>
  String(s).replace(/[&<>"']/g, (c) => ({     // Step 1: escape dangerous characters
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  }[c]));

const getPath = (obj, path) =>
  path.split('.').reduce((o, k) => (o == null ? undefined : o[k]), obj); // Step 2: safe nested lookup

function render(template, data) {
  return template
    .replace(/\{\{\{\s*([\w.]+)\s*\}\}\}/g, (_, p) => { // Step 3: {{{ raw }}} first
      const v = getPath(data, p);                // lookup
      return v == null ? '' : String(v);         // no escaping
    })
    .replace(/\{\{\s*([\w.]+)\s*\}\}/g, (_, p) => { // Step 4: {{ escaped }}
      const v = getPath(data, p);                // lookup
      return v == null ? '' : escapeHtml(v);     // escape for safety
    });
}

// ============================================
// TEST CASES
// ============================================

const data = { user: { name: 'Adi', bio: '<b>dev</b>' }, count: 0 };
console.log(render('Hi {{ user.name }}!', data));        // Expected: Hi Adi!
console.log(render('Bio: {{ user.bio }}', data));        // Expected: Bio: &lt;b&gt;dev&lt;/b&gt;
console.log(render('Bio: {{{ user.bio }}}', data));      // Expected: Bio: <b>dev</b>
console.log(render('Count {{count}}, age [{{ user.age }}]', data)); // Expected: Count 0, age []
```

`replace` with a callback runs once per placeholder, so the lookup logic stays tiny. Escaping by default prevents XSS; raw output is an explicit opt-in.
हिंदी: Default में escape होता है ताकि XSS न हो; raw चाहिए तो {{{ }}} इस्तेमाल करो।

## [Q191. Build Lazy Loader](../../js-practice/06-real-world/191-lazy-loader.md)

**Q.**

Build a lazy loader: elements are loaded (e.g. `data-src` copied to `src`) only when they enter the viewport, and each element is loaded once. Inject the observer class so the logic runs in Node.

```javascript
const lazy = createLazyLoader(IntersectionObserver, (el) => { el.src = el.dataset.src; });
document.querySelectorAll('img[data-src]').forEach(lazy.watch);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function createLazyLoader(ObserverCtor, load, options = { rootMargin: '100px' }) {
  const observer = new ObserverCtor((entries, obs) => { // Step 1: callback gets visibility entries
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;         // Step 2: skip elements still off-screen
      load(entry.target);                        // Step 3: do the real loading
      obs.unobserve(entry.target);               // Step 4: never load again
    });
  }, options);

  return {
    watch: (el) => observer.observe(el),         // start watching an element
    disconnect: () => observer.disconnect(),     // stop everything (cleanup)
  };
}

// ============================================
// TEST CASES
// ============================================

// Fake IntersectionObserver so we can simulate scrolling in Node
class FakeObserver {
  constructor(cb) { this.cb = cb; this.targets = new Set(); }  // keep callback + targets
  observe(el) { this.targets.add(el); }          // track
  unobserve(el) { this.targets.delete(el); }     // untrack
  disconnect() { this.targets.clear(); }         // clear all
  trigger(el, isIntersecting) { this.cb([{ target: el, isIntersecting }], this); } // simulate scroll
}

let observerInstance;                            // capture the fake instance
class Capturing extends FakeObserver {
  constructor(cb, opts) { super(cb, opts); observerInstance = this; }
}

const loaded = [];                               // record loaded ids
const lazy = createLazyLoader(Capturing, (el) => loaded.push(el.id));
const a = { id: 'img-a' }, b = { id: 'img-b' };  // fake elements
lazy.watch(a); lazy.watch(b);

observerInstance.trigger(a, false);              // a not visible yet
console.log(loaded);                             // Expected: []
observerInstance.trigger(a, true);               // a scrolls into view
console.log(loaded);                             // Expected: [ 'img-a' ]
console.log(observerInstance.targets.size);      // Expected: 1 (a is unobserved, b remains)
```

The browser tells us when an element becomes visible, so no scroll listeners or layout math are needed. Unobserving after load avoids repeated work.
हिंदी: Browser खुद बताता है कि element दिख रहा है; load के बाद unobserve करने से दोबारा काम नहीं होता।

## [Q192. Build Image Preloader](../../js-practice/06-real-world/192-image-preloader.md)

**Q.**

Build `preloadImages(urls, ImageCtor)` that loads all images in advance and resolves with a result list `{ url, ok }` — a broken image must not reject the whole batch. Inject `ImageCtor` (`Image` in browsers) for Node testing.

```javascript
const results = await preloadImages(['a.png', 'b.png'], Image);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function preloadImage(url, ImageCtor) {
  return new Promise((resolve) => {              // never rejects -> batch stays safe
    const img = new ImageCtor();                 // Step 1: create image object
    img.onload = () => resolve({ url, ok: true });   // Step 2: success
    img.onerror = () => resolve({ url, ok: false }); // failure is data, not exception
    img.src = url;                               // Step 3: setting src starts the download
  });
}

function preloadImages(urls, ImageCtor) {
  return Promise.all(urls.map((u) => preloadImage(u, ImageCtor))); // Step 4: load in parallel
}

// ============================================
// TEST CASES
// ============================================

// Fake Image: "downloads" for 10ms, fails if url contains "bad"
class FakeImage {
  set src(url) {
    setTimeout(() => (url.includes('bad') ? this.onerror() : this.onload()), 10);
  }
}

preloadImages(['a.png', 'bad.png', 'c.png'], FakeImage).then((results) => {
  console.log(results);
  // Expected:
  // [ { url: 'a.png', ok: true }, { url: 'bad.png', ok: false }, { url: 'c.png', ok: true } ]
  console.log(results.filter((r) => r.ok).length); // Expected: 2
});
```

Browsers cache an image once downloaded, so later `<img>` tags show instantly. Resolving on error keeps `Promise.all` from failing fast.
हिंदी: एक बार download होने पर image cache हो जाती है, और error पर भी resolve करने से बाकी images नहीं रुकतीं।

## [Q193. Build Form Validator](../../js-practice/06-real-world/193-form-validator.md)

**Q.**

Build `validate(values, schema)` where schema maps each field to an array of rules (`required`, `minLength`, `email`, `matches`). Return an `errors` object (first error per field) and an `isValid` flag.

```javascript
validate({ email: 'x' }, { email: [required(), email()] });
// { isValid: false, errors: { email: 'Invalid email' } }
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: rule factories -> each returns (value, all) => message | null
const required = (msg = 'Required') => (v) => (v === undefined || v === null || String(v).trim() === '' ? msg : null);
const minLength = (n, msg) => (v) => (String(v ?? '').length < n ? msg || `Min ${n} characters` : null);
const email = (msg = 'Invalid email') => (v) => (/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v || '') ? null : msg);
const matches = (field, msg = 'Does not match') => (v, all) => (v === all[field] ? null : msg);

function validate(values, schema) {
  const errors = {};                             // Step 2: collect errors per field
  for (const field of Object.keys(schema)) {     // loop over fields in schema
    for (const rule of schema[field]) {          // Step 3: run rules in order
      const message = rule(values[field], values); // pass whole form for cross-field rules
      if (message) { errors[field] = message; break; } // keep first error only
    }
  }
  return { isValid: Object.keys(errors).length === 0, errors }; // Step 4: summary
}

// ============================================
// TEST CASES
// ============================================

const schema = {
  email: [required(), email()],
  password: [required(), minLength(6)],
  confirm: [matches('password', 'Passwords differ')],
};

console.log(validate({ email: '', password: '123', confirm: '1' }, schema));
// Expected: { isValid: false, errors: { email: 'Required', password: 'Min 6 characters', confirm: 'Passwords differ' } }

console.log(validate({ email: 'a@b.com', password: 'secret1', confirm: 'secret1' }, schema));
// Expected: { isValid: true, errors: {} }
```

Rules are small pure functions, so they are reusable and easy to test. Passing the whole `values` object enables cross-field checks like "confirm password".
हिंदी: Rules छोटे pure functions हैं, इसलिए reuse आसान है और पूरा form पास करने से confirm-password जैसी checks भी हो जाती हैं।

## [Q194. Build Data Fetcher Hook](../../js-practice/06-real-world/194-data-fetcher-hook.md)

**Q.**

Build a `useFetch(url)`-style data fetcher with `loading`, `data`, `error` states, request cancellation, and ignoring stale responses. First build the framework-free core `createFetcher`, then show the React hook that wraps it.

```javascript
const { data, loading, error } = useFetch('/api/users');
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function createFetcher(fetchFn) {
  let state = { data: null, loading: false, error: null }; // Step 1: current state
  let runId = 0;                                 // id of newest request
  const listeners = new Set();                   // subscribers (React setState etc.)

  const setState = (patch) => {
    state = { ...state, ...patch };              // Step 2: immutable update
    listeners.forEach((l) => l(state));          // notify
  };

  async function load(url) {
    const myId = ++runId;                        // Step 3: tag request
    setState({ loading: true, error: null });    // start loading
    try {
      const data = await fetchFn(url);           // call API
      if (myId === runId) setState({ data, loading: false }); // Step 4: only newest wins
    } catch (error) {
      if (myId === runId) setState({ error: error.message, loading: false }); // newest error only
    }
  }

  return {
    load,
    cancel: () => { runId++; },                  // Step 5: invalidate in-flight request (unmount)
    getState: () => state,
    subscribe: (l) => (listeners.add(l), () => listeners.delete(l)),
  };
}

// ============================================
// TEST CASES
// ============================================

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const api = async (url) => {
  await sleep(url === '/slow' ? 50 : 10);        // /slow is slower
  if (url === '/bad') throw new Error('500 Server Error');
  return `data from ${url}`;
};

const f = createFetcher(api);
f.subscribe((s) => !s.loading && console.log('settled:', JSON.stringify(s))); // log only finished states

(async () => {
  await f.load('/users');
  // Expected: settled: {"data":"data from /users","loading":false,"error":null}
  f.load('/slow');                               // older, slow request
  await f.load('/fast');                         // newer request finishes first
  await sleep(80);                               // /slow resolves later but is ignored
  console.log(f.getState().data);                // Expected: settled: {"data":"data from /fast","loading":false,"error":null}  then  data from /fast
  await f.load('/bad');
  console.log(f.getState().error);               // Expected: settled: {..."error":"500 Server Error"}  then  500 Server Error
})();
```

The `runId` check makes out-of-order responses harmless, and `cancel()` bumping it protects after unmount. Subscribers get a fresh state object each time, so React re-renders.
हिंदी: runId से पुराने responses ignore हो जाते हैं, और हर बार नया state object बनने से React re-render करता है।

## [Q195. Build Local Storage Wrapper](../../js-practice/06-real-world/195-local-storage-wrapper.md)

**Q.**

Build a safe `createStorage(storage, namespace)` wrapper over `localStorage`: auto JSON serialize/parse, key prefix, optional expiry (`ttl`), and no crashes if storage is full/unavailable or JSON is corrupt. Inject `storage` for Node testing.

```javascript
const store = createStorage(window.localStorage, 'app');
store.set('user', { id: 1 }, 60000);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function createStorage(storage, namespace = 'app', now = () => Date.now()) {
  const k = (key) => `${namespace}:${key}`;      // Step 1: prefix avoids key collisions

  return {
    set(key, value, ttl) {
      try {
        const record = { value, expiresAt: ttl ? now() + ttl : null }; // Step 2: wrap with expiry
        storage.setItem(k(key), JSON.stringify(record)); // serialize
        return true;                             // saved
      } catch { return false; }                  // quota exceeded / private mode
    },
    get(key, fallback = null) {
      try {
        const raw = storage.getItem(k(key));     // Step 3: read string
        if (raw === null) return fallback;       // missing
        const { value, expiresAt } = JSON.parse(raw); // parse (may throw if corrupt)
        if (expiresAt && now() >= expiresAt) {   // Step 4: expired?
          storage.removeItem(k(key));            // cleanup
          return fallback;
        }
        return value;                            // fresh value
      } catch { return fallback; }               // corrupt JSON -> fallback
    },
    remove(key) { storage.removeItem(k(key)); }, // delete one key
    clear() {                                    // delete only OUR namespace
      Object.keys(storage).filter((x) => x.startsWith(`${namespace}:`)).forEach((x) => storage.removeItem(x));
    },
  };
}

// ============================================
// TEST CASES
// ============================================

// Fake localStorage for Node
const fake = {
  setItem(key, v) { this[key] = String(v); },    // store as string like real one
  getItem(key) { return key in this ? this[key] : null; },
  removeItem(key) { delete this[key]; },
};

let time = 0;                                    // fake clock
const store = createStorage(fake, 'app', () => time);
store.set('user', { id: 1, name: 'Adi' });
console.log(store.get('user'));                  // Expected: { id: 1, name: 'Adi' }

store.set('token', 'abc', 1000);                 // expires in 1s
console.log(store.get('token'));                 // Expected: abc
time = 1500;                                     // 1.5s later
console.log(store.get('token', 'gone'));         // Expected: gone

fake['app:bad'] = '{not json';                   // corrupt data
console.log(store.get('bad', 'safe'));           // Expected: safe
store.clear();
console.log(store.get('user'));                  // Expected: null
```

JSON wrapping preserves types, the namespace stops collisions, and try/catch converts every failure into a harmless fallback. Expiry is checked lazily on read.
हिंदी: JSON से types बचते हैं, prefix से टकराव नहीं होता, और try/catch से app crash नहीं होता।

## [Q196. Build Cookie Manager](../../js-practice/06-real-world/196-cookie-manager.md)

**Q.**

Build `createCookieManager(doc)` with `set(name, value, { days, path })`, `get(name)`, `remove(name)`. Values must be URL-encoded. Inject `doc` (`document` in browsers) so it runs in Node with a fake.

```javascript
const cookies = createCookieManager(document);
cookies.set('theme', 'dark', { days: 7 });
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function createCookieManager(doc) {
  return {
    set(name, value, { days, path = '/' } = {}) {
      let str = `${encodeURIComponent(name)}=${encodeURIComponent(value)}`; // Step 1: encode name=value
      if (days) {
        const expires = new Date(Date.now() + days * 864e5).toUTCString();  // Step 2: days -> UTC date
        str += `; expires=${expires}`;           // add expiry
      }
      str += `; path=${path}`;                   // Step 3: scope of cookie
      doc.cookie = str;                          // Step 4: assigning ADDS/updates one cookie
    },
    get(name) {
      const pairs = doc.cookie ? doc.cookie.split('; ') : []; // Step 5: split all cookies
      for (const pair of pairs) {
        const idx = pair.indexOf('=');           // first '=' separates name/value
        if (decodeURIComponent(pair.slice(0, idx)) === name) {
          return decodeURIComponent(pair.slice(idx + 1)); // decode value
        }
      }
      return null;                               // not found
    },
    remove(name, path = '/') {
      doc.cookie = `${encodeURIComponent(name)}=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=${path}`; // past date deletes
    },
  };
}

// ============================================
// TEST CASES
// ============================================

// Fake document that mimics browser cookie behaviour
const fakeDoc = {
  jar: new Map(),                                // name -> value
  set cookie(str) {
    const [pair, ...attrs] = str.split('; ');    // first part = name=value
    const idx = pair.indexOf('=');
    const name = pair.slice(0, idx), value = pair.slice(idx + 1);
    const exp = attrs.find((a) => a.startsWith('expires='));
    const expired = exp && new Date(exp.slice(8)).getTime() < Date.now(); // past date = delete
    if (expired) this.jar.delete(name); else this.jar.set(name, value);
  },
  get cookie() {
    return [...this.jar].map(([n, v]) => `${n}=${v}`).join('; '); // "a=1; b=2"
  },
};

const cookies = createCookieManager(fakeDoc);
cookies.set('theme', 'dark', { days: 7 });
cookies.set('user name', 'Adi & Co');            // needs encoding
console.log(cookies.get('theme'));               // Expected: dark
console.log(cookies.get('user name'));           // Expected: Adi & Co
console.log(fakeDoc.cookie);                     // Expected: theme=dark; user%20name=Adi%20%26%20Co
cookies.remove('theme');
console.log(cookies.get('theme'));               // Expected: null
```

Encoding prevents `;` or `=` in values from breaking the cookie string. Deleting works by re-setting the same cookie with an expiry date in the past.
हिंदी: Encode करने से special characters नहीं टूटते, और पुरानी expiry date set करके cookie delete होती है।

## [Q197. Build URL Parser](../../js-practice/06-real-world/197-url-parser.md)

**Q.**

Write `parseUrl(url)` returning `{ protocol, hostname, port, pathname, query, hash }` (query as an object, repeated keys become arrays) — without using the `URL` class.

```javascript
parseUrl('https://a.com:8080/p/q?x=1&y=2#top');
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function parseQuery(qs) {
  const out = {};                                // result object
  if (!qs) return out;                           // empty query
  for (const part of qs.split('&')) {            // Step 1: each key=value
    if (!part) continue;                         // skip empty (a=1&&b=2)
    const [k, v = ''] = part.split('=');         // value optional
    const key = decodeURIComponent(k.replace(/\+/g, ' ')); // '+' means space
    const val = decodeURIComponent(v.replace(/\+/g, ' '));
    if (key in out) out[key] = [].concat(out[key], val);   // Step 2: repeated key -> array
    else out[key] = val;
  }
  return out;
}

function parseUrl(url) {
  const re = /^(\w+):\/\/([^/:?#]+)(?::(\d+))?([^?#]*)(?:\?([^#]*))?(?:#(.*))?$/; // Step 3: master regex
  const m = url.match(re);
  if (!m) return null;                           // invalid URL
  const [, protocol, hostname, port, pathname, query, hash] = m; // Step 4: destructure groups
  return {
    protocol: protocol + ':',
    hostname,
    port: port || '',
    pathname: pathname || '/',
    query: parseQuery(query),
    hash: hash ? '#' + hash : '',
  };
}

// ============================================
// TEST CASES
// ============================================

console.log(parseUrl('https://a.com:8080/p/q?x=1&y=hello+world#top'));
// Expected: { protocol: 'https:', hostname: 'a.com', port: '8080', pathname: '/p/q',
//             query: { x: '1', y: 'hello world' }, hash: '#top' }
console.log(parseUrl('http://site.org'));
// Expected: { protocol: 'http:', hostname: 'site.org', port: '', pathname: '/', query: {}, hash: '' }
console.log(parseUrl('https://a.com/s?tag=js&tag=node').query);
// Expected: { tag: [ 'js', 'node' ] }
console.log(parseUrl('not a url'));              // Expected: null
```

Each regex group matches one URL part, optional parts use `?`, and the query step handles decoding plus repeated keys. Returning `null` signals an invalid URL.
हिंदी: हर regex group URL का एक हिस्सा पकड़ता है, और query वाला step decoding व repeated keys संभालता है।

## [Q198. Build Query String Builder](../../js-practice/06-real-world/198-query-string-builder.md)

**Q.**

Write `buildQuery(params)` that converts an object to a query string: encode keys/values, skip `null`/`undefined`, repeat keys for arrays (`tag=a&tag=b`), and use bracket notation for nested objects (`user[name]=Adi`).

```javascript
buildQuery({ q: 'js tips', page: 2, tags: ['a', 'b'] }); // "q=js%20tips&page=2&tags=a&tags=b"
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function buildQuery(params) {
  const pairs = [];                              // Step 1: collects "k=v" strings

  function walk(key, value) {
    if (value === undefined || value === null) return; // Step 2: skip empty values
    if (Array.isArray(value)) {
      value.forEach((v) => walk(key, v));        // Step 3: arrays repeat the same key
    } else if (typeof value === 'object') {
      Object.keys(value).forEach((k) => walk(`${key}[${k}]`, value[k])); // Step 4: nested -> brackets
    } else {
      pairs.push(`${encodeURIComponent(key)}=${encodeURIComponent(value)}`); // Step 5: encode leaf
    }
  }

  Object.keys(params).forEach((k) => walk(k, params[k])); // start from top-level keys
  return pairs.join('&');                        // join all pairs
}

// ============================================
// TEST CASES
// ============================================

console.log(buildQuery({ q: 'js tips', page: 2, tags: ['a', 'b'] }));
// Expected: q=js%20tips&page=2&tags=a&tags=b
console.log(buildQuery({ user: { name: 'Adi', age: 25 }, skip: undefined, none: null }));
// Expected: user%5Bname%5D=Adi&user%5Bage%5D=25
console.log(buildQuery({ flag: false, zero: 0, text: 'a&b=c' }));
// Expected: flag=false&zero=0&text=a%26b%3Dc
console.log(buildQuery({}));                     // Expected: (empty string)
```

`encodeURIComponent` escapes `& = space` so values cannot break the string. Recursion handles any nesting depth, and falsy-but-valid values like `0`/`false` are kept.
हिंदी: encode करने से `&` और `=` जैसे characters string नहीं तोड़ते, और `0`/`false` भी सुरक्षित रहते हैं।

## [Q199. Build Deep Diff Utility](../../js-practice/06-real-world/199-deep-diff-utility.md)

**Q.**

Write `deepDiff(a, b)` that returns a list of changes between two objects/arrays: `{ path, type: 'added' | 'removed' | 'changed', from?, to? }`. Useful for audit logs and "what changed?" UIs.

```javascript
deepDiff({ a: 1, b: { c: 2 } }, { a: 1, b: { c: 3 }, d: 4 });
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

const isObj = (v) => v !== null && typeof v === 'object'; // Step 1: object or array

function deepDiff(a, b, path = '') {
  const changes = [];                            // Step 2: collected differences
  const keys = new Set([...Object.keys(a || {}), ...Object.keys(b || {})]); // union of keys

  for (const key of keys) {
    const p = path ? `${path}.${key}` : key;     // Step 3: build dotted path
    const inA = isObj(a) && key in a;            // key exists in old?
    const inB = isObj(b) && key in b;            // key exists in new?

    if (!inA) changes.push({ path: p, type: 'added', to: b[key] });       // only in new
    else if (!inB) changes.push({ path: p, type: 'removed', from: a[key] }); // only in old
    else if (isObj(a[key]) && isObj(b[key])) {
      changes.push(...deepDiff(a[key], b[key], p)); // Step 4: both objects -> go deeper
    } else if (!Object.is(a[key], b[key])) {
      changes.push({ path: p, type: 'changed', from: a[key], to: b[key] }); // Step 5: primitive differs
    }
  }
  return changes;                                // flat list of changes
}

// ============================================
// TEST CASES
// ============================================

const oldObj = { name: 'Adi', age: 24, address: { city: 'Delhi', pin: 110001 }, tags: ['js', 'react'] };
const newObj = { name: 'Adi', age: 25, address: { city: 'Pune' }, tags: ['js', 'node'], role: 'dev' };

console.log(deepDiff(oldObj, newObj));
// Expected (order):
// [
//   { path: 'age', type: 'changed', from: 24, to: 25 },
//   { path: 'address.city', type: 'changed', from: 'Delhi', to: 'Pune' },
//   { path: 'address.pin', type: 'removed', from: 110001 },
//   { path: 'tags.1', type: 'changed', from: 'react', to: 'node' },
//   { path: 'role', type: 'added', to: 'dev' }
// ]
console.log(deepDiff({ x: 1 }, { x: 1 }));       // Expected: []
console.log(deepDiff({ n: NaN }, { n: NaN }));   // Expected: [] (Object.is treats NaN equal)
```

Taking the union of keys finds additions and removals; recursion handles any depth; `Object.is` compares primitives correctly (including `NaN`). Arrays work because their indices are keys.
हिंदी: Keys का union लेने से added/removed मिलते हैं, और recursion से गहरे बदलाव भी पकड़े जाते हैं।

## [Q200. Build Undo/Redo System](../../js-practice/06-real-world/200-undo-redo-system.md)

**Q.**

Build a `History` class holding states with `push(state)`, `undo()`, `redo()`, `canUndo`, `canRedo`, `current`. A new `push` after an undo must discard the redo branch. Optional `limit` caps memory.

```javascript
const h = new History('');
h.push('a'); h.push('ab'); h.undo(); // current = 'a'
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

class History {
  constructor(initial, limit = 100) {
    this.states = [initial];                     // Step 1: timeline of states
    this.index = 0;                              // pointer to current state
    this.limit = limit;                          // max remembered states
  }

  get current() { return this.states[this.index]; } // Step 2: state at pointer
  get canUndo() { return this.index > 0; }           // anything behind?
  get canRedo() { return this.index < this.states.length - 1; } // anything ahead?

  push(state) {
    this.states = this.states.slice(0, this.index + 1); // Step 3: drop redo branch
    this.states.push(state);                     // add new state
    if (this.states.length > this.limit) this.states.shift(); // Step 4: forget oldest
    this.index = this.states.length - 1;         // move pointer to newest
  }

  undo() {
    if (this.canUndo) this.index--;              // Step 5: go back one step
    return this.current;
  }

  redo() {
    if (this.canRedo) this.index++;              // go forward one step
    return this.current;
  }
}

// ============================================
// TEST CASES
// ============================================

const h = new History('');
h.push('a'); h.push('ab'); h.push('abc');
console.log(h.current);                          // Expected: abc
console.log(h.undo(), h.undo());                 // Expected: ab a
console.log(h.redo());                           // Expected: ab
h.push('abX');                                   // new branch -> redo history discarded
console.log(h.canRedo, h.current);               // Expected: false abX
console.log(h.undo(), h.undo(), h.undo());       // Expected: "ab a " (3rd value is '' the initial state)
```

The pointer separates "past" (left) from "future" (right). Pushing after an undo slices off the future, exactly like text editors behave.
हिंदी: Pointer के बाएँ past और दाएँ future होता है; नया push करने पर future कट जाता है।
