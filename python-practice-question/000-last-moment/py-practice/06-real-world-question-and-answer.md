# Real World Q&A

## Important scenario Q&A

**Q. A function reads a dataset larger than memory. How do you redesign its interface?**

**A.** Stream records and propagate results in batches. Define invalid-row handling and verify peak memory plus total processed rows.

## [Q181. Build Search with Debounce (async)](../../py-practice/06-real-world/181-build-search-with-debounce-async.md)

**Q.**

Build an async debouncer for a search box: when `search(query)` is called repeatedly, only the LAST call (after `delay` seconds of silence) should hit the API; earlier pending calls are cancelled. Use `asyncio` with simulated I/O.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio                                           # Step 1: imports
from collections.abc import Awaitable, Callable
from typing import Any

class AsyncDebouncer:
    def __init__(self, fn: Callable[..., Awaitable[Any]], delay: float) -> None:
        self.fn = fn                                     # async function to protect
        self.delay = delay                               # quiet period in seconds
        self._task: asyncio.Task[Any] | None = None     # latest pending task

    def __call__(self, *args: Any) -> asyncio.Task[Any]:
        if self._task and not self._task.done():         # Step 2: a call is still waiting?
            self._task.cancel()                          # cancel it (the debounce)
        self._task = asyncio.create_task(self._run(*args))  # Step 3: schedule the new one
        return self._task                                # caller may await it

    async def _run(self, *args: Any) -> Any:
        await asyncio.sleep(self.delay)                  # Step 4: wait; cancellation lands here
        return await self.fn(*args)                      # quiet long enough -> real call

    def cancel(self) -> None:
        if self._task and not self._task.done():         # drop any pending call
            self._task.cancel()

# ============================================
# TEST CASES
# ============================================
calls: list[str] = []                                    # records real API hits

async def search_api(query: str) -> list[str]:
    await asyncio.sleep(0.01)                            # simulated network I/O
    calls.append(query)                                  # record the hit
    return [f"{query}-result-{i}" for i in range(2)]     # fake results

async def main() -> None:
    search = AsyncDebouncer(search_api, delay=0.05)      # 50ms debounce
    t1 = search("p")                                     # typed "p"
    await asyncio.sleep(0.01)                            # 10ms later (< 50ms)
    t2 = search("py")                                    # cancels t1
    await asyncio.sleep(0.01)
    t3 = search("pyt")                                   # cancels t2
    print(await t3)                                      # Expected: ['pyt-result-0', 'pyt-result-1']
    print(calls)                                         # Expected: ['pyt']
    print(t1.cancelled(), t2.cancelled(), t3.cancelled())  # Expected: True True False
    try:
        await t1                                         # awaiting a cancelled task raises
    except asyncio.CancelledError:
        print("t1 cancelled")                            # Expected: t1 cancelled
    search("later")                                      # a lone call goes through
    await asyncio.sleep(0.1)
    print(calls)                                         # Expected: ['pyt', 'later']
    search("x"); search.cancel()                         # explicit cancel
    await asyncio.sleep(0.1)
    print(calls)                                         # Expected: ['pyt', 'later']

asyncio.run(main())                                      # run the demo
```

`task.cancel()` injects `CancelledError` at the task's current `await`, so a call still sleeping never reaches the API. Because the sleep comes before the API call, cancelled queries cost nothing.
हिंदी: `cancel()` task के `await` पर `CancelledError` डालता है, इसलिए sleep में फँसी पुरानी calls API तक जाती ही नहीं।

## [Q182. Build Pagination Helper](../../py-practice/06-real-world/182-build-pagination-helper.md)

**Q.**

Build `paginate(data, page, per_page)` returning the page items plus metadata (total, total pages, has_next, has_prev). Validate inputs and handle empty data and out-of-range pages.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from dataclasses import dataclass                        # Step 1: result container
from math import ceil                                    # round pages up
from typing import Any

@dataclass(frozen=True)
class Page:
    items: list[Any]                                     # rows on this page
    page: int                                            # current page (1-based)
    per_page: int                                        # page size
    total: int                                           # total rows overall
    @property
    def pages(self) -> int:
        return max(1, ceil(self.total / self.per_page))  # at least 1 page, even if empty
    @property
    def has_next(self) -> bool:
        return self.page < self.pages                    # more pages after this?
    @property
    def has_prev(self) -> bool:
        return self.page > 1                             # pages before this?

def paginate(data: list[Any], page: int = 1, per_page: int = 10) -> Page:
    if page < 1 or per_page < 1:                         # Step 2: validate
        raise ValueError("page and per_page must be >= 1")
    start = (page - 1) * per_page                        # Step 3: first index of the page
    return Page(data[start:start + per_page], page, per_page, len(data))  # slicing is safe out of range

# ============================================
# TEST CASES
# ============================================
data = list(range(1, 24))                                # 23 items
p = paginate(data, page=3, per_page=10)
print(p.items, p.pages, p.has_next, p.has_prev)          # Expected: [21, 22, 23] 3 False True
p = paginate(data, page=1, per_page=10)
print(p.items, p.has_next, p.has_prev)                   # Expected: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10] True False
print(paginate(data, page=9).items)                      # Expected: []  (out of range -> empty, no crash)
print(paginate([], page=1).pages)                        # Expected: 1
try:
    paginate(data, page=0)                               # invalid page
except ValueError as e:
    print("ValueError:", e)                              # Expected: ValueError: page and per_page must be >= 1
```

Python slicing never raises on out-of-range indexes, so a page past the end simply returns `[]`. `ceil` (not `//`) makes a partial last page count; `frozen=True` keeps the result immutable.
हिंदी: Slicing out-of-range पर error नहीं देती; `ceil` से आखिरी अधूरा page भी गिना जाता है।

## [Q183. Build Retry API Call with Backoff](../../py-practice/06-real-world/183-build-retry-api-call-with-backoff.md)

**Q.**

Build an async `retry(fn, retries, base)` helper that calls a flaky API. On failure it waits `base * 2**attempt` seconds (exponential backoff) and tries again. After the last retry fails, it must re-raise the original error.

```python
await retry(call_api, retries=3, base=0.1)  # waits 0.1s, 0.2s, 0.4s between attempts
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio  # async tools
from typing import Awaitable, Callable, TypeVar  # type hints

T = TypeVar("T")  # generic return type

# Step 1: sleep is injectable so tests don't really wait
async def retry(fn: Callable[[], Awaitable[T]], retries: int = 3, base: float = 0.1,
                sleep: Callable[[float], Awaitable[None]] = asyncio.sleep) -> T:
    for attempt in range(retries + 1):  # first try + `retries` retries
        try:  # attempt the call
            return await fn()  # success -> return result
        except Exception:  # any failure
            if attempt == retries:  # no retries left
                raise  # surface the last error
            await sleep(base * 2 ** attempt)  # exponential backoff: 0.1, 0.2, 0.4

# ============================================
# TEST CASES
# ============================================
calls = {"n": 0}  # counts attempts
async def flaky() -> str:
    calls["n"] += 1  # count attempt
    if calls["n"] < 3:  # fail first two times
        raise ConnectionError("boom")  # simulated network error
    return "ok"  # third try works

async def always_fail() -> str:
    raise TimeoutError("down")  # never succeeds

async def main() -> None:
    delays: list[float] = []  # record backoff delays
    async def fake_sleep(d: float) -> None:
        delays.append(d)  # record instead of waiting
    print(await retry(flaky, 3, 0.1, fake_sleep), calls["n"], delays)  # Expected: ok 3 [0.1, 0.2]
    delays.clear()  # reset
    try:
        await retry(always_fail, 2, 0.1, fake_sleep)  # exhausts retries
    except TimeoutError as e:
        print("failed:", e, delays)  # Expected: failed: down [0.1, 0.2]
asyncio.run(main())  # run
```

The loop runs `retries + 1` times; the `try` returns on success, otherwise sleeps `base * 2**attempt`. On the final attempt a bare `raise` re-throws the original exception with its traceback.
हिंदी: Loop retries+1 बार चलता है; आखिरी attempt पर bare `raise` original error फेंक देता है।

## [Q184. Build Request Queue](../../py-practice/06-real-world/184-build-request-queue.md)

**Q.**

Build a `RequestQueue(concurrency)` that accepts async jobs and runs at most `concurrency` of them at the same time. Results must come back in the original order, and one failing job must not break the others.

```python
q = RequestQueue(concurrency=2)
results = await q.run([job1, job2, job3, ...])
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio  # async tools
from typing import Any, Awaitable, Callable  # type hints

class RequestQueue:
    def __init__(self, concurrency: int = 2) -> None:
        self.concurrency = concurrency  # max parallel workers
        self._q: asyncio.Queue = asyncio.Queue()  # pending jobs

    def add(self, fn: Callable[[], Awaitable[Any]]) -> asyncio.Future:
        fut: asyncio.Future = asyncio.get_running_loop().create_future()  # result handle
        self._q.put_nowait((fn, fut))  # enqueue job
        return fut  # caller awaits this

    async def _worker(self) -> None:
        while True:  # loop forever
            fn, fut = await self._q.get()  # wait for a job
            try:
                fut.set_result(await fn())  # run and store result
            except Exception as e:
                fut.set_exception(e)  # store the error
            finally:
                self._q.task_done()  # mark processed

    async def run(self, jobs: list[Callable[[], Awaitable[Any]]]) -> list[Any]:
        futs = [self.add(j) for j in jobs]  # enqueue all
        workers = [asyncio.create_task(self._worker()) for _ in range(self.concurrency)]  # start workers
        try:
            return await asyncio.gather(*futs, return_exceptions=True)  # results in order
        finally:
            for w in workers:
                w.cancel()  # stop workers

# ============================================
# TEST CASES
# ============================================
active = 0  # currently running
peak = 0  # max running at once
def make(i: int, delay: float):
    async def job() -> str:
        global active, peak
        active += 1  # start
        peak = max(peak, active)  # track peak
        await asyncio.sleep(delay)  # simulated I/O
        active -= 1  # end
        if i == 3:
            raise ValueError("bad job 3")  # one failure
        return f"job{i}"  # result
    return job

async def main() -> None:
    q = RequestQueue(concurrency=2)  # 2 at a time
    res = await q.run([make(i, 0.02) for i in range(5)])  # 5 jobs
    print(res)  # Expected: ['job0', 'job1', 'job2', ValueError('bad job 3'), 'job4']
    print("peak concurrency:", peak)  # Expected: peak concurrency: 2
asyncio.run(main())
```

Each job gets a Future, so `gather` returns results in submission order even though workers finish out of order. Only `concurrency` workers exist, so parallelism never exceeds the limit; errors are stored in the Future, not crashing the worker.
हिंदी: हर job का Future होता है, इसलिए results order में आते हैं और error से worker नहीं मरता।

## [Q185. Build Cache with TTL](../../py-practice/06-real-world/185-build-cache-with-ttl.md)

**Q.**

Build a `TTLCache(ttl)` with `set(key, value, ttl=None)` and `get(key, default)`. Entries must expire after their time-to-live. Make the clock injectable so it can be tested without sleeping.

```python
c = TTLCache(ttl=10)
c.set("a", 1)
c.get("a")   # 1 now, None after 10 seconds
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import time  # real clock
from typing import Any, Callable  # type hints

class TTLCache:
    def __init__(self, ttl: float, clock: Callable[[], float] = time.monotonic) -> None:
        self.ttl = ttl  # seconds an entry lives
        self.clock = clock  # injectable clock (testable)
        self._data: dict[Any, tuple[Any, float]] = {}  # key -> (value, expires_at)

    def set(self, key: Any, value: Any, ttl: float | None = None) -> None:
        self._data[key] = (value, self.clock() + (self.ttl if ttl is None else ttl))  # store expiry

    def get(self, key: Any, default: Any = None) -> Any:
        item = self._data.get(key)  # look up
        if item is None:
            return default  # missing
        value, expires = item  # unpack
        if self.clock() >= expires:  # expired?
            del self._data[key]  # lazy eviction
            return default  # treat as missing
        return value  # still fresh

    def __len__(self) -> int:
        now = self.clock()  # current time
        self._data = {k: v for k, v in self._data.items() if v[1] > now}  # purge expired
        return len(self._data)  # live count

# ============================================
# TEST CASES
# ============================================
t = [0.0]  # fake time
c = TTLCache(ttl=10, clock=lambda: t[0])  # cache with fake clock
c.set("a", 1)  # expires at 10
c.set("b", 2, ttl=3)  # expires at 3
print(c.get("a"), c.get("b"), len(c))  # Expected: 1 2 2
t[0] = 5  # advance 5s
print(c.get("a"), c.get("b", "gone"), len(c))  # Expected: 1 gone 1
t[0] = 10  # advance to expiry boundary
print(c.get("a", "gone"), len(c))  # Expected: gone 0
```

Each entry carries its own deadline, so per-key TTLs are free. Expired entries are removed lazily on access (O(1)), and `__len__` sweeps the rest. The injected clock makes time-based tests deterministic.
हिंदी: हर entry की अपनी deadline है; access पर expired entry हट जाती है, और fake clock से test आसान होता है।

## [Q186. Build Rate Limiter (Token Bucket)](../../py-practice/06-real-world/186-build-rate-limiter-token-bucket.md)

**Q.**

Implement a token bucket rate limiter: capacity `N` tokens (burst size), refilled at `rate` tokens/second. `allow()` returns `True` and spends a token if one is available, otherwise `False`.

```python
b = TokenBucket(capacity=3, rate=1)
[b.allow() for _ in range(5)]  # [True, True, True, False, False]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import time  # real clock
from typing import Callable  # type hints

class TokenBucket:
    def __init__(self, capacity: int, rate: float, clock: Callable[[], float] = time.monotonic) -> None:
        self.capacity = capacity  # max burst size
        self.rate = rate  # tokens added per second
        self.clock = clock  # injectable clock
        self.tokens = float(capacity)  # start full
        self.last = clock()  # last refill time

    def allow(self, cost: float = 1) -> bool:
        now = self.clock()  # current time
        self.tokens = min(self.capacity, self.tokens + (now - self.last) * self.rate)  # refill, capped
        self.last = now  # remember refill time
        if self.tokens >= cost:  # enough tokens?
            self.tokens -= cost  # spend them
            return True  # request allowed
        return False  # rate limited

# ============================================
# TEST CASES
# ============================================
t = [0.0]  # fake time
b = TokenBucket(capacity=3, rate=1, clock=lambda: t[0])  # 3 burst, 1 token/sec
print([b.allow() for _ in range(5)])  # Expected: [True, True, True, False, False]
t[0] = 2.0  # 2 seconds pass -> 2 tokens
print([b.allow() for _ in range(3)])  # Expected: [True, True, False]
t[0] = 100.0  # long idle -> capped at capacity
print([b.allow() for _ in range(4)])  # Expected: [True, True, True, False]
```

Refill is computed from elapsed time on each call, so no background thread is needed. `min(capacity, ...)` stops idle time from building an unlimited burst. O(1) time and memory per limiter.
हिंदी: हर call पर बीते समय से tokens निकलते हैं, `min(capacity)` से burst सीमित रहता है।

## [Q187. Build Event Bus](../../py-practice/06-real-world/187-build-event-bus.md)

**Q.**

Build an `EventBus` with `on(event, handler)`, `once(event, handler)`, `off(event, handler)` and `emit(event, *args)`. `on` must return an unsubscribe function, and handlers may safely unsubscribe themselves during `emit`.

```python
bus.on("greet", print)
bus.emit("greet", "hi")
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from collections import defaultdict  # auto-list dict
from typing import Any, Callable  # type hints

class EventBus:
    def __init__(self) -> None:
        self._handlers: dict[str, list[Callable[..., Any]]] = defaultdict(list)  # event -> handlers

    def on(self, event: str, handler: Callable[..., Any]) -> Callable[[], None]:
        self._handlers[event].append(handler)  # subscribe
        return lambda: self.off(event, handler)  # return an unsubscribe function

    def once(self, event: str, handler: Callable[..., Any]) -> None:
        def wrapper(*a: Any, **kw: Any) -> None:
            self.off(event, wrapper)  # remove itself first
            handler(*a, **kw)  # then run
        self.on(event, wrapper)  # subscribe wrapper

    def off(self, event: str, handler: Callable[..., Any]) -> None:
        if handler in self._handlers.get(event, []):
            self._handlers[event].remove(handler)  # unsubscribe

    def emit(self, event: str, *a: Any, **kw: Any) -> int:
        handlers = list(self._handlers.get(event, []))  # copy: safe if handlers unsubscribe
        for h in handlers:
            h(*a, **kw)  # call each
        return len(handlers)  # how many ran

# ============================================
# TEST CASES
# ============================================
bus = EventBus()  # create bus
off = bus.on("greet", lambda n: print("hello", n))  # permanent handler
bus.once("greet", lambda n: print("once", n))  # one-shot handler
print(bus.emit("greet", "Aditya"))  # Expected: hello Aditya / once Aditya / 2
print(bus.emit("greet", "Ravi"))  # Expected: hello Ravi / 1
off()  # unsubscribe
print(bus.emit("greet", "Neha"))  # Expected: 0
print(bus.emit("nobody"))  # Expected: 0
```

`on` returns a closure that remembers `(event, handler)` so callers can unsubscribe without keeping references. `once` wraps the handler so it removes itself before running. Copying the list stops "mutated during iteration" skips.
हिंदी: `on` unsubscribe function लौटाता है; `once` खुद को हटाकर चलता है; list की copy से iteration सुरक्षित रहता है।

## [Q188. Build State Manager](../../py-practice/06-real-world/188-build-state-manager.md)

**Q.**

Build a tiny Redux-style `Store(reducer, initial)` with `get_state()`, `dispatch(action)` and `subscribe(fn)`. State must never be mutated in place, and subscribers are notified only when the state actually changes.

```python
store.dispatch({"type": "inc"})   # subscribers get {'count': 1}
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Any, Callable  # type hints

class Store:
    def __init__(self, reducer: Callable[[Any, dict], Any], initial: Any) -> None:
        self._reducer = reducer  # pure function (state, action) -> new state
        self._state = initial  # current state
        self._subs: list[Callable[[Any], None]] = []  # subscribers

    def get_state(self) -> Any:
        return self._state  # read-only access

    def dispatch(self, action: dict) -> None:
        new = self._reducer(self._state, action)  # compute next state
        if new is not self._state:  # only notify on change
            self._state = new  # commit
            for s in list(self._subs):
                s(new)  # notify subscribers

    def subscribe(self, fn: Callable[[Any], None]) -> Callable[[], None]:
        self._subs.append(fn)  # add
        return lambda: self._subs.remove(fn)  # unsubscribe handle

def reducer(state: dict, action: dict) -> dict:
    match action["type"]:  # pattern match on action type
        case "inc":
            return {**state, "count": state["count"] + action.get("by", 1)}  # new dict, never mutate
        case "reset":
            return {**state, "count": 0}  # reset
        case _:
            return state  # unknown -> same object (no notify)

# ============================================
# TEST CASES
# ============================================
store = Store(reducer, {"count": 0})  # initial state
unsub = store.subscribe(lambda s: print("state ->", s))  # log changes
store.dispatch({"type": "inc"})  # Expected: state -> {'count': 1}
store.dispatch({"type": "inc", "by": 5})  # Expected: state -> {'count': 6}
store.dispatch({"type": "noop"})  # Expected: (no output)
unsub()  # stop listening
store.dispatch({"type": "reset"})  # Expected: (no output, unsubscribed)
print(store.get_state())  # Expected: {'count': 0}
```

The reducer builds a new dict with `{**state, ...}`, so old states stay valid (great for undo/time-travel). The `is not` identity check is a cheap "did anything change" test. `match/case` keeps action routing readable.
हिंदी: `{**state}` से नया dict बनता है, पुराना सुरक्षित रहता है; `is not` से बदलाव का सस्ता check होता है।

## [Q189. Build URL Router/Dispatcher](../../py-practice/06-real-world/189-build-url-router-dispatcher.md)

**Q.**

Build a `Router` with a `@route(method, path)` decorator that supports typed path params like `/users/{id:int}`. `dispatch(method, path)` must call the right handler with converted params, return `404 Not Found` for unknown paths and `405 Method Not Allowed` when the path exists but the method does not.

```python
@r.route("GET", "/users/{id:int}")
def get_user(id: int): ...
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import re  # regex
from typing import Any, Callable  # type hints

class Router:
    CONVERTERS = {"int": (r"\d+", int), "str": (r"[^/]+", str)}  # type -> (regex, cast)

    def __init__(self) -> None:
        self._routes: list[tuple[str, re.Pattern, dict[str, Callable], Callable]] = []  # registered routes

    def route(self, method: str, path: str):
        def deco(fn: Callable) -> Callable:
            casts: dict[str, Callable] = {}  # param -> cast fn
            def repl(m: re.Match) -> str:
                name, _, typ = m.group(1).partition(":")  # "id:int" -> id, int
                rx, cast = self.CONVERTERS[typ or "str"]  # pick converter
                casts[name] = cast  # remember cast
                return f"(?P<{name}>{rx})"  # named capture group
            pattern = re.compile("^" + re.sub(r"\{([^}]+)\}", repl, path) + "$")  # build full regex
            self._routes.append((method.upper(), pattern, casts, fn))  # register
            return fn  # keep function usable
        return deco

    def dispatch(self, method: str, path: str) -> Any:
        path_matched = False  # for 405 vs 404
        for m, pattern, casts, fn in self._routes:
            match = pattern.match(path)  # try path
            if not match:
                continue  # next route
            path_matched = True  # path exists
            if m != method.upper():
                continue  # wrong method
            kwargs = {k: casts[k](v) for k, v in match.groupdict().items()}  # cast params
            return fn(**kwargs)  # call handler
        return "405 Method Not Allowed" if path_matched else "404 Not Found"  # fallbacks

# ============================================
# TEST CASES
# ============================================
r = Router()  # create router
@r.route("GET", "/users/{id:int}")
def get_user(id: int) -> str:
    return f"user {id} ({type(id).__name__})"  # show cast type
@r.route("GET", "/posts/{slug}/comments/{n:int}")
def comments(slug: str, n: int) -> str:
    return f"{slug}#{n}"  # multi params
@r.route("POST", "/users")
def create() -> str:
    return "created"  # static route
print(r.dispatch("GET", "/users/42"))  # Expected: user 42 (int)
print(r.dispatch("GET", "/posts/hello/comments/7"))  # Expected: hello#7
print(r.dispatch("POST", "/users"))  # Expected: created
print(r.dispatch("GET", "/users/abc"))  # Expected: 404 Not Found
print(r.dispatch("GET", "/users"))  # Expected: 405 Method Not Allowed
```

`re.sub` rewrites `{id:int}` into `(?P<id>\d+)`, anchored with `^...$` so partial matches fail. `groupdict()` gives the captured strings, and the stored casts turn them into the right types before calling the handler.
हिंदी: `{id:int}` को `(?P<id>\d+)` regex बनाते हैं, `groupdict()` से values लेकर cast करते हैं और handler चलाते हैं।

## [Q190. Build Template Engine](../../py-practice/06-real-world/190-build-template-engine.md)

**Q.**

Build `render(template, ctx)` that replaces `{{ name }}` placeholders with values from `ctx`. Support dotted paths (`{{ user.name }}`), a small set of filters (`{{ name | upper }}`) and render missing variables as an empty string.

```python
render("Hello {{ name }}!", {"name": "Aditya"})  # 'Hello Aditya!'
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import re  # regex
from typing import Any, Callable  # type hints

FILTERS: dict[str, Callable[[Any], Any]] = {"upper": str.upper, "title": str.title, "len": len}  # allowed filters
TOKEN = re.compile(r"\{\{\s*([\w.]+)\s*(?:\|\s*(\w+))?\s*\}\}")  # {{ name.path | filter }}

def lookup(ctx: Any, path: str) -> Any:
    for part in path.split("."):  # walk dotted path
        ctx = ctx[part] if isinstance(ctx, dict) else getattr(ctx, part)  # dict key or attribute
    return ctx  # final value

def render(template: str, ctx: dict[str, Any]) -> str:
    def sub(m: re.Match) -> str:
        path, flt = m.groups()  # variable path + optional filter
        try:
            val = lookup(ctx, path)  # resolve value
        except (KeyError, AttributeError):
            return ""  # missing -> empty string
        if flt:
            val = FILTERS[flt](val)  # apply filter
        return str(val)  # always a string
    return TOKEN.sub(sub, template)  # replace every token

# ============================================
# TEST CASES
# ============================================
print(render("Hello {{ name }}!", {"name": "Aditya"}))  # Expected: Hello Aditya!
print(render("{{ user.name | upper }} has {{ user.langs | len }} langs", {"user": {"name": "ravi", "langs": ["py", "js"]}}))  # Expected: RAVI has 2 langs
print(render("Missing: [{{ nope }}]", {}))  # Expected: Missing: []
print(render("{{name|title}}", {"name": "john doe"}))  # Expected: John Doe
```

`TOKEN.sub(func, text)` calls `func` for every match, so one pass handles all placeholders. Filters come from a whitelist dict, so templates can never execute arbitrary code (never use `eval` here).
हिंदी: `re.sub` हर match पर function बुलाता है; filters whitelist में हैं, इसलिए `eval` की ज़रूरत नहीं।

## [Q191. Build Lazy Loader](../../py-practice/06-real-world/191-build-lazy-loader.md)

**Q.**

Build two lazy utilities: (1) `LazyModule("json")` that imports the module only on first attribute access, and (2) a `lazy_property` decorator that computes a value once, on first access, then caches it on the instance.

```python
json = LazyModule("json")   # nothing imported yet
json.dumps({})              # imports now
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import importlib  # dynamic imports
from typing import Any, Callable  # type hints

class LazyModule:
    def __init__(self, name: str) -> None:
        self._name = name  # module to import later
        self._mod: Any = None  # cache

    def __getattr__(self, attr: str) -> Any:  # only called when attribute not found normally
        if self._mod is None:
            print(f"[importing {self._name}]")  # show when import really happens
            self._mod = importlib.import_module(self._name)  # import on first use
        return getattr(self._mod, attr)  # delegate

def lazy_property(fn: Callable) -> property:
    name = "_lazy_" + fn.__name__  # cache attribute name
    @property
    def prop(self: Any) -> Any:
        if not hasattr(self, name):
            setattr(self, name, fn(self))  # compute once
        return getattr(self, name)  # cached
    return prop

class Report:
    @lazy_property
    def data(self) -> list[int]:
        print("[computing data]")  # visible side effect
        return [1, 2, 3]  # expensive work

# ============================================
# TEST CASES
# ============================================
json = LazyModule("json")  # nothing imported yet
print("created")  # Expected: created
print(json.dumps({"a": 1}))  # Expected: [importing json] then {"a": 1}
print(json.dumps([1]))  # Expected: [1]   (no second import message)
r = Report()  # no compute yet
print(r.data)  # Expected: [computing data] then [1, 2, 3]
print(r.data)  # Expected: [1, 2, 3]  (cached, no recompute)
```

`__getattr__` is only called when normal lookup fails, so `_name` and `_mod` (set in `__init__`) never recurse. The first call imports and stores the module; later calls reuse it. `lazy_property` stores the result on the instance.
हिंदी: `__getattr__` तभी चलता है जब attribute नहीं मिलता; पहली बार import/compute करके cache कर लेते हैं।

## [Q192. Build Config Loader (env + defaults)](../../py-practice/06-real-world/192-build-config-loader-env-defaults.md)

**Q.**

Build `load_config()` that returns a typed `Config` dataclass. Priority (low to high): defaults, then environment variables like `APP_PORT`, then explicit keyword overrides. Env strings must be cast to the field's type (including booleans), and a bad value must raise.

```python
load_config({"APP_PORT": "9000"}, workers=4)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import os  # env access
from dataclasses import dataclass, fields  # typed config
from typing import Any, Mapping  # type hints

@dataclass
class Config:
    host: str = "localhost"  # default
    port: int = 8000  # default
    debug: bool = False  # default
    workers: int = 1  # default

def to_bool(v: str) -> bool:
    return v.strip().lower() in {"1", "true", "yes", "on"}  # common truthy strings

def load_config(env: Mapping[str, str] = os.environ, prefix: str = "APP_", **overrides: Any) -> Config:
    cfg = Config()  # start from defaults
    for f in fields(Config):  # each field
        raw = env.get(prefix + f.name.upper())  # APP_PORT etc.
        if raw is not None:
            cast = to_bool if f.type is bool else f.type  # bool needs custom parse
            setattr(cfg, f.name, cast(raw))  # env overrides default
    for k, v in overrides.items():
        setattr(cfg, k, v)  # explicit args win over env
    return cfg  # final config

# ============================================
# TEST CASES
# ============================================
print(load_config({}))  # Expected: Config(host='localhost', port=8000, debug=False, workers=1)
print(load_config({"APP_PORT": "9000", "APP_DEBUG": "true"}))  # Expected: Config(host='localhost', port=9000, debug=True, workers=1)
print(load_config({"APP_PORT": "9000"}, port=1234, workers=4))  # Expected: Config(host='localhost', port=1234, debug=False, workers=4)
try:
    load_config({"APP_PORT": "abc"})  # bad value
except ValueError as e:
    print("ValueError:", e)  # Expected: ValueError: invalid literal for int() with base 10: 'abc'
```

`fields()` lets the loader be generic: add a field and it's automatically read from `APP_<NAME>`. Passing `env` as a parameter (default `os.environ`) makes it testable without touching real environment variables.
हिंदी: `fields()` से loader generic रहता है; `env` parameter होने से test में असली environment नहीं छूना पड़ता।

## [Q193. Build Form Validator](../../py-practice/06-real-world/193-build-form-validator.md)

**Q.**

Build a `validate(data, schema)` where `schema` maps each field to a list of rule functions. Each rule returns an error message or `None`. Return a dict of `field -> [all error messages]`; an empty dict means valid.

```python
validate({"email": "bad"}, {"email": [required, pattern(...)]})
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import re  # regex rules
from typing import Any, Callable  # type hints

Rule = Callable[[Any], str | None]  # returns error message or None

def required(v: Any) -> str | None:
    return "required" if v in (None, "", [], {}) else None  # empty check
def min_len(n: int) -> Rule:
    return lambda v: None if v is None or len(str(v)) >= n else f"min length {n}"  # length rule
def pattern(rx: str, msg: str) -> Rule:
    return lambda v: None if v is None or re.fullmatch(rx, str(v)) else msg  # regex rule
def between(lo: int, hi: int) -> Rule:
    def rule(v: Any) -> str | None:
        try:
            return None if lo <= int(v) <= hi else f"must be {lo}-{hi}"  # range
        except (TypeError, ValueError):
            return "must be a number"  # not numeric
    return rule

def validate(data: dict[str, Any], schema: dict[str, list[Rule]]) -> dict[str, list[str]]:
    errors: dict[str, list[str]] = {}  # field -> messages
    for field, rules in schema.items():  # each field
        msgs = [m for r in rules if (m := r(data.get(field))) is not None]  # collect all failures (walrus)
        if msgs:
            errors[field] = msgs  # record
    return errors  # empty dict == valid

# ============================================
# TEST CASES
# ============================================
schema = {
    "email": [required, pattern(r"[^@\s]+@[^@\s]+\.\w+", "invalid email")],  # email rules
    "password": [required, min_len(8)],  # password rules
    "age": [between(18, 99)],  # age rule
}
print(validate({"email": "a@b.com", "password": "secret123", "age": "25"}, schema))  # Expected: {}
print(validate({"email": "bad", "password": "123", "age": "5"}, schema))  # Expected: {'email': ['invalid email'], 'password': ['min length 8'], 'age': ['must be 18-99']}
print(validate({}, schema))  # Expected: {'email': ['required'], 'password': ['required'], 'age': ['must be a number']}
```

Rule factories (`min_len(8)`) return closures that capture their config, so rules are reusable and composable. The list comprehension with the walrus `:=` calls each rule once and keeps only real messages.
हिंदी: Rule factories closures लौटाते हैं; walrus `:=` से हर rule एक बार चलता है और सिर्फ असली errors बचती हैं।

## [Q194. Build Data Fetcher with Caching](../../py-practice/06-real-world/194-build-data-fetcher-with-caching.md)

**Q.**

Build an async `CachedFetcher(fetch, ttl)` whose `get(url)` returns cached data while fresh, and de-duplicates concurrent requests: if 5 callers ask for the same URL at once, only ONE network call is made.

```python
await asyncio.gather(*(f.get("/a") for _ in range(5)))   # network_calls == 1
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio  # async
import time  # clock
from typing import Any, Awaitable, Callable  # type hints

class CachedFetcher:
    def __init__(self, fetch: Callable[[str], Awaitable[Any]], ttl: float = 60, clock=time.monotonic) -> None:
        self.fetch, self.ttl, self.clock = fetch, ttl, clock  # config
        self._cache: dict[str, tuple[Any, float]] = {}  # url -> (data, expires)
        self._inflight: dict[str, asyncio.Task] = {}  # url -> running task

    async def get(self, url: str) -> Any:
        hit = self._cache.get(url)  # check cache
        if hit and hit[1] > self.clock():
            return hit[0]  # fresh -> no network
        if url not in self._inflight:  # nobody fetching yet
            self._inflight[url] = asyncio.create_task(self._load(url))  # start one fetch
        return await self._inflight[url]  # everyone shares the same task

    async def _load(self, url: str) -> Any:
        try:
            data = await self.fetch(url)  # real fetch
            self._cache[url] = (data, self.clock() + self.ttl)  # store
            return data  # result
        finally:
            self._inflight.pop(url, None)  # clear in-flight marker

# ============================================
# TEST CASES
# ============================================
network_calls = 0  # count real fetches
async def fake_fetch(url: str) -> dict:
    global network_calls
    network_calls += 1  # count
    await asyncio.sleep(0.02)  # simulated latency
    return {"url": url, "n": network_calls}  # fake response

async def main() -> None:
    t = [0.0]  # fake time
    f = CachedFetcher(fake_fetch, ttl=10, clock=lambda: t[0])  # fetcher
    r = await asyncio.gather(*(f.get("/a") for _ in range(5)))  # 5 concurrent same-url calls
    print(network_calls, r[0] == r[4])  # Expected: 1 True
    print(await f.get("/a"), network_calls)  # Expected: {'url': '/a', 'n': 1} 1   (cache hit)
    t[0] = 11  # expire
    print(await f.get("/a"), network_calls)  # Expected: {'url': '/a', 'n': 2} 2   (refetch)
asyncio.run(main())
```

There is no `await` between checking `_inflight` and inserting the task, so asyncio's single thread makes it race-free. All waiters await the same Task and get the same result; `finally` clears the marker so failures can be retried.
हिंदी: Check और insert के बीच `await` नहीं है, इसलिए race नहीं होता; सब callers एक ही Task से result लेते हैं।

## [Q195. Build Logger Wrapper](../../py-practice/06-real-world/195-build-logger-wrapper.md)

**Q.**

Build a `@logged()` decorator using the standard `logging` module. It logs the call (name, args), the return value with elapsed milliseconds, and on exceptions logs the traceback and re-raises. It must preserve the wrapped function's metadata.

```python
@logged()
def add(a, b): return a + b
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import functools  # wraps
import logging  # stdlib logging
import time  # timing
from typing import Any, Callable  # type hints

def logged(logger: logging.Logger | None = None, level: int = logging.INFO) -> Callable:
    def deco(fn: Callable) -> Callable:
        log = logger or logging.getLogger(fn.__module__)  # default: module logger
        @functools.wraps(fn)  # keep name/docstring
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            log.log(level, "-> %s args=%r kwargs=%r", fn.__name__, args, kwargs)  # entry
            start = time.perf_counter()  # start timer
            try:
                result = fn(*args, **kwargs)  # call
            except Exception:
                log.exception("!! %s raised", fn.__name__)  # error + traceback
                raise  # never swallow
            ms = (time.perf_counter() - start) * 1000  # elapsed ms
            log.log(level, "<- %s returned %r (%.1fms)", fn.__name__, result, ms)  # exit
            return result  # pass through
        return wrapper
    return deco

# ============================================
# TEST CASES
# ============================================
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")  # simple format
@logged()
def add(a: int, b: int) -> int:
    return a + b  # work
@logged()
def boom() -> None:
    raise ValueError("bad")  # failing function
print(add(2, b=3))  # Expected: INFO -> add args=(2,) kwargs={'b': 3} / INFO <- add returned 5 (0.0ms) / 5
try:
    boom()  # logs ERROR + traceback
except ValueError:
    print("caught")  # Expected: ERROR !! boom raised + traceback (timings/paths vary), then: caught
print(add.__name__)  # Expected: add
```

Logging uses lazy `%s` formatting, so strings are built only if the level is enabled. `log.exception` inside `except` attaches the traceback; the bare `raise` keeps the exception flowing to the caller. `wraps` keeps `add.__name__`.
हिंदी: `log.exception` traceback जोड़ता है, bare `raise` error आगे भेजता है, और `wraps` function का नाम सुरक्षित रखता है।

## [Q196. Build CSV to JSON Converter](../../py-practice/06-real-world/196-build-csv-to-json-converter.md)

**Q.**

Write `csv_to_json(text)` that converts CSV text (first row = headers) to a JSON array of objects. Handle quoted commas (`"Delhi, IN"`), infer ints/floats/booleans, and turn empty cells into `null`.

```python
csv_to_json('name,age\nAditya,25')   # [{"name": "Aditya", "age": 25}]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import csv  # csv parsing
import io  # in-memory file
import json  # output
from typing import Any  # type hints

def infer(v: str) -> Any:
    if v == "":
        return None  # empty -> null
    for cast in (int, float):  # try int then float
        try:
            return cast(v)  # numeric
        except ValueError:
            pass  # try next
    if v.lower() in ("true", "false"):
        return v.lower() == "true"  # boolean
    return v  # plain string

def csv_to_json(text: str, infer_types: bool = True, indent: int | None = 2) -> str:
    rows = csv.DictReader(io.StringIO(text))  # header row -> dict keys; handles quotes/commas
    data = [{k: infer(v) if infer_types else v for k, v in row.items()} for row in rows]  # convert values
    return json.dumps(data, indent=indent)  # serialize

# ============================================
# TEST CASES
# ============================================
text = 'name,age,city,active\nAditya,25,"Delhi, IN",true\nRavi,,Mumbai,false\n'  # sample CSV with quoted comma
print(csv_to_json(text, indent=None))  # Expected: [{"name": "Aditya", "age": 25, "city": "Delhi, IN", "active": true}, {"name": "Ravi", "age": null, "city": "Mumbai", "active": false}]
print(csv_to_json("a,b\n1,2.5", infer_types=False, indent=None))  # Expected: [{"a": "1", "b": "2.5"}]
```

`DictReader` maps each row to the header names and correctly parses quoted fields. `StringIO` lets us treat a string as a file. `infer` tries int, then float, then bool, falling back to the original string.
हिंदी: `DictReader` header से dict बनाता है; `StringIO` string को file जैसा बनाता है; `infer` types पहचानता है।

## [Q197. Build URL parser](../../py-practice/06-real-world/197-build-url-parser.md)

**Q.**

Build `parse_url(url)` that splits an absolute URL into scheme, user/password, host, port, path, query (as a dict) and fragment. Raise `ValueError` for invalid input.

```python
parse_url("https://user:pw@Example.com:8080/a/b?x=1&y=2#top")
# scheme='https', host='example.com', port=8080, path='/a/b', query={'x': '1', 'y': '2'}, fragment='top'
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import re                                            # regex for splitting the URL
from dataclasses import dataclass, field             # simple result container

URL_RE = re.compile(                                 # one regex = scheme://user:pw@host:port/path?query#frag
    r"^(?P<scheme>[a-zA-Z][a-zA-Z0-9+.-]*)://"       # scheme like https
    r"(?:(?P<user>[^:@/]*)(?::(?P<password>[^@/]*))?@)?"  # optional user:password@
    r"(?P<host>[^:/?#]*)"                            # host name
    r"(?::(?P<port>\d+))?"                           # optional :port
    r"(?P<path>/[^?#]*)?"                            # optional /path
    r"(?:\?(?P<query>[^#]*))?"                       # optional ?query
    r"(?:#(?P<fragment>.*))?$"                       # optional #fragment
)

@dataclass
class ParsedURL:
    scheme: str                                      # e.g. "https"
    host: str                                        # e.g. "example.com"
    port: int | None = None                          # None when not given
    path: str = "/"                                  # default path is "/"
    query: dict[str, str] = field(default_factory=dict)  # parsed ?a=1&b=2
    fragment: str = ""                               # text after '#'
    user: str | None = None                          # optional username
    password: str | None = None                      # optional password

def parse_url(url: str) -> ParsedURL:
    m = URL_RE.match(url)                            # try to match the whole string
    if not m:                                        # not a valid absolute URL
        raise ValueError(f"Invalid URL: {url!r}")    # fail loudly
    g = m.groupdict()                                # named groups -> dict
    query: dict[str, str] = {}                       # result query dict
    for pair in filter(None, (g["query"] or "").split("&")):  # skip empty pairs
        k, _, v = pair.partition("=")                # split on first '='
        query[k] = v                                 # last value wins (no decoding here)
    return ParsedURL(                                # build the result object
        scheme=g["scheme"].lower(),                  # schemes are case-insensitive
        host=g["host"].lower(),                      # hosts are case-insensitive
        port=int(g["port"]) if g["port"] else None,  # convert port to int
        path=g["path"] or "/",                       # default path
        query=query,                                 # parsed query
        fragment=g["fragment"] or "",                # fragment or empty
        user=g["user"],                              # may be None
        password=g["password"],                      # may be None
    )

# ============================================
# TEST CASES
# ============================================
u = parse_url("https://user:pw@Example.com:8080/a/b?x=1&y=2#top")
print(u.scheme, u.host, u.port, u.path)              # Expected: see below
print(u.query, u.fragment, u.user, u.password)
print(parse_url("http://example.com"))               # defaults: path "/", port None
try:
    parse_url("not a url")                           # no scheme -> error
except ValueError as e:
    print(e)

# --- Real output (Python 3.13) ---
# https example.com 8080 /a/b
# {'x': '1', 'y': '2'} top user pw
# ParsedURL(scheme='http', host='example.com', port=None, path='/', query={}, fragment='', user=None, password=None)
# Invalid URL: 'not a url'
```

The regex makes every part after the host optional, so `groupdict()` gives `None` for missing parts and we apply defaults (`/` path, `None` port). Host and scheme are lower-cased because they are case-insensitive. In production prefer `urllib.parse` (see alternative).
हिंदी: Regex हर हिस्से को optional रखता है, missing हिस्से पर default लगा देते हैं।

## [Q198. Build query string builder](../../py-practice/06-real-world/198-build-query-string-builder.md)

**Q.**

Build `build_query(params)` that turns a dict into a URL query string. Rules: percent-encode keys and values, skip `None`, repeat the key for list values, and render booleans as `true`/`false`.

```python
build_query({"q": "hello world", "tag": ["a", "b"], "x": None})
# 'q=hello%20world&tag=a&tag=b'
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from urllib.parse import quote                       # percent-encoding helper
from typing import Any                               # loose value type

def _enc(v: Any) -> str:
    return quote(str(v), safe="")                    # encode everything unsafe (space -> %20, & -> %26)

def build_query(params: dict[str, Any]) -> str:
    parts: list[str] = []                            # collect "key=value" pieces
    for key, value in params.items():                # walk every param
        if value is None:                            # skip None values entirely
            continue                                 # nothing to send
        if isinstance(value, bool):                  # booleans -> "true"/"false"
            value = "true" if value else "false"     # JS-style, not "True"
        if isinstance(value, (list, tuple)):         # repeated keys: tag=a&tag=b
            parts.extend(f"{_enc(key)}={_enc(v)}" for v in value)  # one pair per item
        else:                                        # normal scalar value
            parts.append(f"{_enc(key)}={_enc(value)}")  # encode key and value
    return "&".join(parts)                           # join with &

# ============================================
# TEST CASES
# ============================================
print(build_query({"q": "hello world", "page": 2}))          # Expected: q=hello%20world&page=2
print(build_query({"tag": ["a", "b"], "x": None}))           # Expected: tag=a&tag=b
print(build_query({"name": "a&b=c", "ok": True}))            # Expected: name=a%26b%3Dc&ok=true
print(repr(build_query({})))                                 # Expected: ''

# --- Real output (Python 3.13) ---
# q=hello%20world&page=2
# tag=a&tag=b
# name=a%26b%3Dc&ok=true
# ''
```

`quote(safe="")` encodes `&`, `=`, `/` and spaces so a value can never break the structure of the query. Checking `bool` before the generic branch matters because `True` would otherwise print as `True`.
हिंदी: `safe=""` से `&` और `=` भी encode होते हैं, इसलिए value query को तोड़ नहीं सकती।

## [Q199. Build deep diff utility](../../py-practice/06-real-world/199-build-deep-diff-utility.md)

**Q.**

Build `deep_diff(old, new)` that compares two nested structures (dicts and lists) and returns a list of changes: `added`, `removed`, `changed`, each with a dotted/indexed path.

```python
deep_diff({"a": {"b": 1}}, {"a": {"b": 2}, "c": 3})
# [{'op': 'changed', 'path': 'a.b', 'old': 1, 'new': 2}, {'op': 'added', 'path': 'c', 'new': 3}]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Any                               # loose value type

def deep_diff(old: Any, new: Any, path: str = "") -> list[dict[str, Any]]:
    changes: list[dict[str, Any]] = []               # list of change records
    if isinstance(old, dict) and isinstance(new, dict):  # both dicts -> compare keys
        for key in old.keys() | new.keys():          # union of all keys
            p = f"{path}.{key}" if path else str(key)  # dotted path to this key
            if key not in new:                       # key only in old
                changes.append({"op": "removed", "path": p, "old": old[key]})
            elif key not in old:                     # key only in new
                changes.append({"op": "added", "path": p, "new": new[key]})
            else:                                    # key in both -> recurse
                changes.extend(deep_diff(old[key], new[key], p))
    elif isinstance(old, list) and isinstance(new, list):  # both lists -> compare by index
        for i in range(max(len(old), len(new))):     # cover the longer list
            p = f"{path}[{i}]"                       # index path
            if i >= len(new):                        # list got shorter
                changes.append({"op": "removed", "path": p, "old": old[i]})
            elif i >= len(old):                      # list got longer
                changes.append({"op": "added", "path": p, "new": new[i]})
            else:                                    # same index -> recurse
                changes.extend(deep_diff(old[i], new[i], p))
    elif old != new or type(old) is not type(new):   # leaf values differ (1 vs True too)
        changes.append({"op": "changed", "path": path, "old": old, "new": new})
    return changes                                   # all collected changes

# ============================================
# TEST CASES
# ============================================
a = {"name": "Ann", "age": 30, "tags": ["x", "y"], "addr": {"city": "Pune", "zip": "1"}}
b = {"name": "Ann", "age": 31, "tags": ["x"], "addr": {"city": "Delhi"}, "vip": True}
for c in sorted(deep_diff(a, b), key=lambda c: c["path"]):  # sort: set order of keys varies
    print(c)
print(deep_diff({"a": 1}, {"a": 1}))                 # Expected: []
print(deep_diff({"a": 1}, {"a": True}))              # type change is detected

# --- Real output (Python 3.13) ---
# {'op': 'changed', 'path': 'addr.city', 'old': 'Pune', 'new': 'Delhi'}
# {'op': 'removed', 'path': 'addr.zip', 'old': '1'}
# {'op': 'changed', 'path': 'age', 'old': 30, 'new': 31}
# {'op': 'removed', 'path': 'tags[1]', 'old': 'y'}
# {'op': 'added', 'path': 'vip', 'new': True}
# []
# [{'op': 'changed', 'path': 'a', 'old': 1, 'new': True}]
```

Dict keys are compared via the union of both key sets: only in `old` = removed, only in `new` = added, in both = recurse. Using `type(old) is not type(new)` catches `1` vs `True`, which `==` treats as equal. Key order comes from a set, so the test sorts output.
हिंदी: Keys का union लेते हैं; सिर्फ old में = removed, सिर्फ new में = added, दोनों में = recurse।

## [Q200. Build undo/redo system](../../py-practice/06-real-world/200-build-undo-redo-system.md)

**Q.**

Build a `History` class with `push(state)`, `undo()`, `redo()`, `can_undo`, `can_redo`. A new `push` after an undo must discard the redo branch.

```python
h = History("")
h.push("a"); h.push("ab")
h.undo()   # 'a'
h.redo()   # 'ab'
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Generic, TypeVar                  # generic history container

T = TypeVar("T")                                     # type of the state we track

class History(Generic[T]):
    def __init__(self, initial: T) -> None:
        self._undo: list[T] = []                     # past states (stack)
        self._redo: list[T] = []                     # undone states (stack)
        self.current: T = initial                    # present state

    def push(self, state: T) -> None:
        self._undo.append(self.current)              # save present into undo stack
        self.current = state                         # move to the new state
        self._redo.clear()                           # new edit kills the redo branch

    def undo(self) -> T:
        if self._undo:                               # only if there is history
            self._redo.append(self.current)          # present becomes redo-able
            self.current = self._undo.pop()          # go back one step
        return self.current                          # return (possibly unchanged) state

    def redo(self) -> T:
        if self._redo:                               # only if something was undone
            self._undo.append(self.current)          # present goes back to undo stack
            self.current = self._redo.pop()          # re-apply the undone state
        return self.current                          # return state

    @property
    def can_undo(self) -> bool:
        return bool(self._undo)                      # True if undo has items

    @property
    def can_redo(self) -> bool:
        return bool(self._redo)                      # True if redo has items

# ============================================
# TEST CASES
# ============================================
h = History("")                                      # start with empty text
h.push("a"); h.push("ab"); h.push("abc")             # three edits
print(h.undo(), h.undo())                            # Expected: ab a
print(h.redo())                                      # Expected: ab
h.push("abX")                                        # new edit after undo
print(h.can_redo, h.current)                         # Expected: False abX
print(h.undo(), h.undo(), h.undo())                  # Expected: ab a  (then stays '' at the start)

# --- Real output (Python 3.13) ---
# ab a
# ab
# False abX
# ab a
```

`push` moves the current state onto the undo stack and clears redo. `undo` moves current to redo and pops from undo; `redo` does the reverse. Undo at the start of history is a safe no-op that returns the same state.
हिंदी: push पर redo clear, undo/redo में current state एक stack से दूसरे stack में जाती है।
