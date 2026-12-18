# Async Challenges Q&A

## Important scenario Q&A

**Q. Concurrent tasks must stop when one required fetch fails. How do you verify cancellation?**

**A.** Use structured task ownership and make cleanup cancellation-safe. Verify remaining tasks stop and the failing error reaches the caller.

**Q. An async mapper consumes its entire input before yielding one result. How would you make it bounded?**

**A.** Pull input incrementally and cap queued or active work. Define result ordering and cancel remaining tasks when the consumer stops.

## [Q201. Run coroutines sequentially](../../py-practice/07-async-challenges/201-run-coroutines-sequentially.md)

**Q.**

Write `run_sequential(*coros)` that runs coroutines one after another and returns results in order. Show that total time is the sum of the delays.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio                                       # event loop + sleep
import time                                          # to measure elapsed time

async def fetch(name: str, delay: float) -> str:
    await asyncio.sleep(delay)                       # simulated I/O
    return f"{name} done"                            # result

async def run_sequential(*coros) -> list[str]:
    results: list[str] = []                          # collect in order
    for coro in coros:                               # one at a time
        results.append(await coro)                   # wait for it before starting next
    return results                                   # ordered results

async def main() -> None:
    start = time.perf_counter()                      # start timer
    res = await run_sequential(fetch("A", 0.2), fetch("B", 0.1), fetch("C", 0.1))
    print(res)                                       # Expected: ['A done', 'B done', 'C done']
    print(f"{time.perf_counter() - start:.1f}s")     # Expected: ~0.4s (0.2+0.1+0.1; varies slightly)

asyncio.run(main())                                  # run the program

# --- Real output (Python 3.13) ---
# ['A done', 'B done', 'C done']
# 0.4s
```

Each `await coro` suspends the caller until that coroutine finishes, so the next one doesn't start until then. 0.2 + 0.1 + 0.1 = ~0.4s. Note: coroutine objects created up-front don't start running until awaited.
हिंदी: हर `await` पूरा होने तक रुकता है, इसलिए time जुड़ता जाता है।

## [Q202. Run coroutines in parallel](../../py-practice/07-async-challenges/202-run-coroutines-in-parallel.md)

**Q.**

Run several coroutines concurrently and get all results in input order. Show that total time equals the slowest one, not the sum.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio                                       # event loop + gather
import time                                          # timing

async def fetch(name: str, delay: float) -> str:
    await asyncio.sleep(delay)                       # simulated I/O
    return f"{name} done"                            # result

async def main() -> None:
    start = time.perf_counter()                      # start timer
    results = await asyncio.gather(                  # run all at the same time
        fetch("A", 0.2), fetch("B", 0.1), fetch("C", 0.1),
    )
    print(results)                                   # Expected: ['A done', 'B done', 'C done'] (input order)
    print(f"{time.perf_counter() - start:.1f}s")     # Expected: ~0.2s (the slowest one)

asyncio.run(main())

# --- Real output (Python 3.13) ---
# ['A done', 'B done', 'C done']
# 0.2s
```

gather wraps each coroutine in a Task, all start in the same loop iteration, and while one sleeps the others run. Result order follows input order, not completion order. Total ~0.2s vs 0.4s sequentially.
हिंदी: सब tasks साथ शुरू होते हैं; result का order input जैसा ही रहता है।

## [Q203. Limit concurrent coroutines (Semaphore)](../../py-practice/07-async-challenges/203-limit-concurrent-coroutines-semaphore.md)

**Q.**

You have 10 jobs but may only run 3 at the same time (e.g. API rate limit). Use `asyncio.Semaphore` and prove the peak concurrency is 3.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio                                       # asyncio

active = 0                                           # currently running workers
peak = 0                                             # highest concurrency seen

async def worker(i: int, sem: asyncio.Semaphore) -> int:
    global active, peak                              # shared counters
    async with sem:                                  # wait for a free slot, release on exit
        active += 1                                  # we are now running
        peak = max(peak, active)                     # track the maximum
        await asyncio.sleep(0.05)                    # simulated I/O
        active -= 1                                  # finished
    return i * 10                                    # result

async def main() -> None:
    sem = asyncio.Semaphore(3)                       # at most 3 at once (create inside the loop)
    results = await asyncio.gather(*(worker(i, sem) for i in range(10)))
    print(results)                                   # Expected: [0, 10, 20, ..., 90]
    print("peak concurrency:", peak)                 # Expected: 3

asyncio.run(main())

# --- Real output (Python 3.13) ---
# [0, 10, 20, 30, 40, 50, 60, 70, 80, 90]
# peak concurrency: 3
```

All 10 tasks are created at once, but only 3 can pass `async with sem`. When one finishes it frees a permit and the next waiter proceeds. The `peak` counter proves the limit. Create the Semaphore inside the running loop (inside `main`).
हिंदी: 10 tasks बनते हैं पर permit सिर्फ 3 हैं; एक खत्म होते ही अगला चलता है।

## [Q204. Retry a failed coroutine](../../py-practice/07-async-challenges/204-retry-a-failed-coroutine.md)

**Q.**

Write `retry(factory, attempts=3)` that re-runs an async operation when it raises, with exponential backoff, and re-raises the last error when attempts are exhausted.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio                                       # asyncio
from collections.abc import Awaitable, Callable      # types

async def retry[T](factory: Callable[[], Awaitable[T]], attempts: int = 3, delay: float = 0.01) -> T:
    for i in range(1, attempts + 1):                 # try up to `attempts` times
        try:
            return await factory()                   # fresh coroutine each time
        except Exception as e:                       # catch ordinary errors only (not CancelledError)
            print(f"attempt {i} failed: {e}")        # log the failure
            if i == attempts:                        # out of attempts
                raise                                # re-raise the last error
            await asyncio.sleep(delay * 2 ** (i - 1))  # exponential backoff

calls = 0                                            # how many times flaky() ran

async def flaky() -> str:
    global calls                                     # shared counter
    calls += 1                                       # count this call
    await asyncio.sleep(0)                           # yield to the loop
    if calls < 3:                                    # fail the first two times
        raise ConnectionError(f"boom #{calls}")      # simulated network error
    return "ok"                                      # third time succeeds

async def main() -> None:
    print(await retry(flaky))                        # Expected: attempt 1/2 failed lines, then ok
    async def always_fail() -> None:
        raise TimeoutError("down")                   # never works
    try:
        await retry(always_fail, attempts=2)         # exhausts attempts
    except TimeoutError as e:
        print("gave up:", e)                         # Expected: gave up: down

asyncio.run(main())

# --- Real output (Python 3.13) ---
# attempt 1 failed: boom #1
# attempt 2 failed: boom #2
# ok
# attempt 1 failed: down
# attempt 2 failed: down
# gave up: down
```

On each failure we log, then sleep `delay * 2**(i-1)`; on the last attempt a bare `raise` propagates the original exception. We catch `Exception`, not `BaseException`, so `CancelledError` is never swallowed.
हिंदी: आखिरी attempt पर bare `raise` से original error बाहर जाता है।

## [Q205. Timeout a coroutine](../../py-practice/07-async-challenges/205-timeout-a-coroutine.md)

**Q.**

A coroutine takes 1 second but you only want to wait 0.1s. Cancel it and handle the timeout using `asyncio.timeout` and `asyncio.wait_for`.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio                                       # asyncio

async def slow() -> str:
    await asyncio.sleep(1)                           # takes 1 second
    return "finished"                                # never reached when timed out

async def main() -> None:
    try:
        async with asyncio.timeout(0.1):             # 3.11+: cancel the block after 0.1s
            await slow()                             # too slow
    except TimeoutError:                             # asyncio.timeout raises builtin TimeoutError
        print("timed out (context manager)")         # Expected
    try:
        print(await asyncio.wait_for(slow(), timeout=0.1))  # older API, same idea
    except TimeoutError:                             # 3.11+: wait_for also raises TimeoutError
        print("timed out (wait_for)")                # Expected
    print(await asyncio.wait_for(asyncio.sleep(0.01, "fast"), 1))  # Expected: fast

asyncio.run(main())

# --- Real output (Python 3.13) ---
# timed out (context manager)
# timed out (wait_for)
# fast
```

On timeout the inner await receives `CancelledError`, which the timeout context converts into the builtin `TimeoutError` (since 3.11 it is the same as `asyncio.TimeoutError`). `asyncio.wait` with a timeout is different: it doesn't raise or cancel anything.
हिंदी: Timeout पर अंदर का काम cancel होता है और बाहर `TimeoutError` मिलता है।

## [Q206. Cancel a task](../../py-practice/07-async-challenges/206-cancel-a-task.md)

**Q.**

Start a long-running task, cancel it after a short time, run cleanup logic inside the task, and handle the `CancelledError` correctly.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio                                       # asyncio

async def worker() -> None:
    try:
        print("worker: started")                     # begins running
        await asyncio.sleep(10)                      # long job
    except asyncio.CancelledError:                   # cancel() injects this at the await
        print("worker: cleaning up")                 # do cleanup here
        raise                                        # ALWAYS re-raise so the task ends as cancelled
    finally:
        print("worker: finally")                     # runs in all cases

async def main() -> None:
    task = asyncio.create_task(worker())             # start the task
    await asyncio.sleep(0.05)                        # let it start
    task.cancel()                                    # request cancellation
    try:
        await task                                   # awaiting a cancelled task raises
    except asyncio.CancelledError:
        print("main: task was cancelled")            # Expected
    print(task.cancelled(), task.done())             # Expected: True True

asyncio.run(main())

# --- Real output (Python 3.13) ---
# worker: started
# worker: cleaning up
# worker: finally
# main: task was cancelled
# True True
```

Cancellation is cooperative: it only takes effect at an `await`. Swallowing `CancelledError` leaves the task looking 'done' normally and breaks `timeout()`/TaskGroup logic. Awaiting a cancelled task raises `CancelledError` in the awaiter.
हिंदी: Cancel सिर्फ `await` पर असर करता है; `CancelledError` को निगलना नहीं चाहिए।

## [Q207. Chain async operations](../../py-practice/07-async-challenges/207-chain-async-operations.md)

**Q.**

Call three async functions where each depends on the previous result (user -> orders -> total). Then write a reusable `chain(value, *steps)` helper.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio                                       # asyncio

async def get_user(uid: int) -> dict:
    await asyncio.sleep(0.01)                        # simulated DB call
    return {"id": uid, "name": "Ann"}                # user row

async def get_orders(user: dict) -> list[str]:
    await asyncio.sleep(0.01)                        # simulated API call
    return [f"order-1-{user['name']}", f"order-2-{user['name']}"]  # depends on step 1

async def total_price(orders: list[str]) -> int:
    await asyncio.sleep(0.01)                        # simulated pricing service
    return len(orders) * 50                          # depends on step 2

async def main() -> None:
    user = await get_user(1)                         # step 1
    orders = await get_orders(user)                  # step 2 uses step 1's result
    total = await total_price(orders)                # step 3 uses step 2's result
    print(user, orders, total)                       # Expected: see below
    # Chain with a helper: each step receives the previous result
    async def chain(value, *steps):
        for step in steps:                           # run steps in order
            value = await step(value)                # feed output into next step
        return value                                 # final result
    print(await chain(1, get_user, get_orders, total_price))  # Expected: 100

asyncio.run(main())

# --- Real output (Python 3.13) ---
# {'id': 1, 'name': 'Ann'} ['order-1-Ann', 'order-2-Ann'] 100
# 100
```

Dependencies force sequential order: `get_orders` needs `user`, `total_price` needs `orders`. The helper generalises this as a loop that feeds each output into the next awaited step.
हिंदी: Dependency है इसलिए एक के बाद एक; helper loop में output अगले step को देता है।

## [Q208. Handle multiple async errors (gather / TaskGroup)](../../py-practice/07-async-challenges/208-handle-multiple-async-errors-gather-taskgroup.md)

**Q.**

Three tasks run together and two of them fail. Show how `gather` (default), `gather(return_exceptions=True)` and `TaskGroup` with `except*` each behave.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio                                       # asyncio

async def ok(n: int) -> int:
    await asyncio.sleep(0.01)                        # simulated I/O
    return n                                         # success

async def bad(msg: str) -> int:
    await asyncio.sleep(0.02)                        # simulated I/O
    raise ValueError(msg)                            # failure

async def main() -> None:
    # 1) gather default: first exception propagates, others keep running
    try:
        await asyncio.gather(ok(1), bad("e1"), bad("e2"))
    except ValueError as e:
        print("gather:", e)                          # Expected: gather: e1
    # 2) return_exceptions=True: collect everything
    res = await asyncio.gather(ok(1), bad("e1"), bad("e2"), return_exceptions=True)
    print(res)                                       # Expected: [1, ValueError('e1'), ValueError('e2')]
    # 3) TaskGroup: cancels siblings, raises ALL errors as an ExceptionGroup
    try:
        async with asyncio.TaskGroup() as tg:
            tg.create_task(bad("e1")); tg.create_task(bad("e2")); tg.create_task(ok(3))
    except* ValueError as eg:                        # except* matches inside the group
        print("taskgroup:", [str(e) for e in eg.exceptions])  # Expected: ['e1', 'e2']

asyncio.run(main())

# --- Real output (Python 3.13) ---
# gather: e1
# [1, ValueError('e1'), ValueError('e2')]
# taskgroup: ['e1', 'e2']
```

With default gather the other tasks are NOT cancelled and their later errors are not reported. TaskGroup (3.11+) cancels remaining tasks when one fails and bundles all failures; `except*` matches by type inside the group.
हिंदी: TaskGroup बाकी tasks cancel करता है और सारे errors `ExceptionGroup` में देता है।

## [Q209. Async reduce](../../py-practice/07-async-challenges/209-async-reduce.md)

**Q.**

Implement `async_reduce(fn, items, initial)` where the reducer `fn(acc, item)` is an async function. Items must be processed in order.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio                                       # asyncio
from collections.abc import Awaitable, Callable, Iterable  # types

async def async_reduce[T, A](
    fn: Callable[[A, T], Awaitable[A]], items: Iterable[T], initial: A
) -> A:
    acc = initial                                    # running accumulator
    for item in items:                               # strictly in order
        acc = await fn(acc, item)                    # next step needs previous result
    return acc                                       # final value

async def add_slowly(acc: int, x: int) -> int:
    await asyncio.sleep(0.01)                        # simulated I/O
    return acc + x                                   # new accumulator

async def main() -> None:
    print(await async_reduce(add_slowly, [1, 2, 3, 4], 0))   # Expected: 10
    async def join(acc: str, x: str) -> str:
        await asyncio.sleep(0)                       # yield to loop
        return acc + x                               # concatenate
    print(await async_reduce(join, "abc", ""))       # Expected: abc

asyncio.run(main())

# --- Real output (Python 3.13) ---
# 10
# abc
```

Each step needs the previous accumulator, so the work can't be parallelised. If the per-item async work is independent, fetch everything with `gather` first and then reduce synchronously (alternative).
हिंदी: Accumulator पिछले step पर निर्भर है, इसलिए parallel नहीं हो सकता।

## [Q210. Async map with limit](../../py-practice/07-async-challenges/210-async-map-with-limit.md)

**Q.**

Implement `async_map(fn, items, limit)` that applies an async function to every item with at most `limit` running at once, and returns results in the original order.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio                                       # asyncio
from collections.abc import Awaitable, Callable, Iterable  # types

async def async_map[T, R](fn: Callable[[T], Awaitable[R]], items: Iterable[T], limit: int = 3) -> list[R]:
    sem = asyncio.Semaphore(limit)                   # cap concurrency

    async def run(item: T) -> R:
        async with sem:                              # wait for a free slot
            return await fn(item)                    # run the real work

    return await asyncio.gather(*(run(i) for i in items))  # gather keeps input order

active = peak = 0                                    # concurrency tracking

async def slow_square(n: int) -> int:
    global active, peak                              # shared counters
    active += 1; peak = max(peak, active)            # entering
    await asyncio.sleep(0.05 - n * 0.002)            # later items finish sooner
    active -= 1                                      # leaving
    return n * n

async def main() -> None:
    print(await async_map(slow_square, range(8), limit=3))  # Expected: [0, 1, 4, 9, 16, 25, 36, 49]
    print("peak:", peak)                             # Expected: peak: 3

asyncio.run(main())

# --- Real output (Python 3.13) ---
# [0, 1, 4, 9, 16, 25, 36, 49]
# peak: 3
```

All items become tasks immediately but only `limit` can enter the semaphore. Items later in the list finish faster in the demo, yet results are still in input order. `peak` proves the cap (3).
हिंदी: कई tasks बनते हैं पर अंदर सिर्फ `limit` चलते हैं; order फिर भी सही रहता है।

## [Q211. Waterfall async execution](../../py-practice/07-async-challenges/211-waterfall-async-execution.md)

**Q.**

Write `waterfall(steps, initial)` that runs async (or sync) steps one after another, passing each result into the next step, and returns the last result.

```python
await waterfall([get_user, get_orders, total])   # get_orders(user), total(orders)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

import asyncio                                    # asyncio library
import inspect                                    # to detect awaitable results
from collections.abc import Awaitable, Callable   # type hints for callables
from typing import Any                            # generic value type

Step = Callable[[Any], Any]                       # a step takes previous result, returns value/awaitable


async def waterfall(steps: list[Step], initial: Any = None) -> Any:
    result = initial                              # start with the seed value
    for step in steps:                            # run steps strictly one after another
        result = step(result)                     # call step with previous result
        if inspect.isawaitable(result):           # step may be sync OR async
            result = await result                 # wait for it before moving on
    return result                                 # final output of the last step


# ---------- TEST CASES ----------
async def get_user(_: Any) -> dict:               # step 1: fetch user
    await asyncio.sleep(0.01)                     # simulated network I/O
    return {"id": 1, "name": "Aditya"}            # return user dict


async def get_orders(user: dict) -> list[int]:    # step 2: needs user from step 1
    await asyncio.sleep(0.01)                     # simulated network I/O
    return [user["id"] * 10, user["id"] * 20]     # fake order ids


def total(orders: list[int]) -> int:              # step 3: plain sync function
    return sum(orders)                            # sum order ids


async def main() -> None:
    print(await waterfall([get_user, get_orders, total]))  # chain of 3 steps
    print(await waterfall([lambda x: x + 1, lambda x: x * 2], 5))  # sync-only steps
    print(await waterfall([], "seed"))            # no steps -> seed returned


asyncio.run(main())                               # run the demo

# ============================================
# OUTPUT (real run, Python 3.13):
# ============================================

# 30
# 12
# seed
```

A plain `for` loop with `await` inside keeps order strict. `inspect.isawaitable` lets sync and async steps mix. Do NOT use `gather` here — it would start everything at once and the data dependency breaks.
हिंदी: for loop + await = एक के बाद एक; gather यहाँ गलत है क्योंकि अगला step पिछले result पर depend करता है।

## [Q212. Race with fallback](../../py-practice/07-async-challenges/212-race-with-fallback.md)

**Q.**

A primary API is sometimes slow or down. Write `with_fallback(primary, fallback, timeout)` that returns the primary result if it answers in time, otherwise uses the fallback.

```python
await with_fallback(primary_api, cache_lookup, timeout=0.5)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

import asyncio                                    # asyncio library
from collections.abc import Awaitable, Callable   # type hints

Fetcher = Callable[[], Awaitable[str]]            # zero-arg async function


async def with_fallback(primary: Fetcher, fallback: Fetcher, timeout: float) -> str:
    try:
        return await asyncio.wait_for(primary(), timeout)  # give primary `timeout` seconds
    except (asyncio.TimeoutError, ConnectionError):         # slow OR failed primary
        return await fallback()                             # use the fallback instead


# ---------- TEST CASES ----------
async def slow_primary() -> str:
    await asyncio.sleep(1)                        # too slow
    return "primary"                              # never reached in time


async def fast_primary() -> str:
    await asyncio.sleep(0.01)                     # quick
    return "primary"


async def broken_primary() -> str:
    raise ConnectionError("down")                 # primary is down


async def fallback() -> str:
    await asyncio.sleep(0.01)                     # cache/replica is quick
    return "fallback"


async def main() -> None:
    print(await with_fallback(fast_primary, fallback, 0.1))    # primary wins
    print(await with_fallback(slow_primary, fallback, 0.1))    # timeout -> fallback
    print(await with_fallback(broken_primary, fallback, 0.1))  # error -> fallback


asyncio.run(main())                               # run demo

# ============================================
# OUTPUT (real run, Python 3.13):
# ============================================

# primary
# fallback
# fallback
```

`wait_for` raises `TimeoutError` and cancels the slow coroutine, so no work is leaked. The alternative "hedging" starts the fallback only after a short delay and cancels whichever task loses.
हिंदी: wait_for timeout पर slow call cancel कर देता है, फिर except में fallback call होता है।

## [Q213. Polling with async/await](../../py-practice/07-async-challenges/213-polling-with-async-await.md)

**Q.**

Write `poll(check, done, interval, max_attempts)` that repeatedly calls an async `check()` until `done(result)` is True. Raise `TimeoutError` if it never finishes.

```python
await poll(job_status, lambda r: r['status'] == 'done', interval=1)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

import asyncio                                    # asyncio library
from collections.abc import Awaitable, Callable   # type hints
from typing import Any                            # generic value


async def poll(
    check: Callable[[], Awaitable[Any]],          # async function to call repeatedly
    done: Callable[[Any], bool],                  # predicate: is the result final?
    interval: float = 0.1,                        # seconds between attempts
    max_attempts: int = 10,                       # safety limit
) -> Any:
    for attempt in range(1, max_attempts + 1):    # bounded loop (never infinite)
        result = await check()                    # call the API
        if done(result):                          # finished?
            return result                         # return final result
        await asyncio.sleep(interval)             # non-blocking wait before retry
    raise TimeoutError(f"not done after {max_attempts} attempts")  # give up


# ---------- TEST CASES ----------
state = {"calls": 0}                              # fake server state


async def job_status() -> dict:
    state["calls"] += 1                           # count calls
    await asyncio.sleep(0)                        # yield to loop (simulated I/O)
    status = "done" if state["calls"] >= 3 else "pending"  # finishes on 3rd call
    return {"status": status, "calls": state["calls"]}


async def main() -> None:
    print(await poll(job_status, lambda r: r["status"] == "done", interval=0.01))  # succeeds
    try:
        await poll(job_status, lambda r: False, interval=0.01, max_attempts=3)  # never done
    except TimeoutError as e:
        print("TimeoutError:", e)                 # gave up


asyncio.run(main())                               # run demo

# ============================================
# OUTPUT (real run, Python 3.13):
# ============================================

# {'status': 'done', 'calls': 3}
# TimeoutError: not done after 3 attempts
```

`asyncio.sleep` yields to the event loop, so other tasks keep running while you wait (never use `time.sleep`). The bounded `for` loop guarantees termination; the async-generator version lets the caller decide when to stop.
हिंदी: asyncio.sleep loop को free छोड़ता है; time.sleep पूरा event loop block कर देगा।

## [Q214. Debounce an async function](../../py-practice/07-async-challenges/214-debounce-an-async-function.md)

**Q.**

Implement `@debounce(delay)` for an `async def`. If it is called several times within `delay` seconds, only the LAST call should actually run, and every caller should get that result.

```python
@debounce(0.3)
async def search(q): ...
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

import asyncio                                    # asyncio library
import functools                                  # wraps
from collections.abc import Awaitable, Callable   # type hints
from typing import Any                            # generic


def debounce(delay: float) -> Callable:
    def decorator(fn: Callable[..., Awaitable[Any]]) -> Callable[..., asyncio.Future]:
        timer: asyncio.Task | None = None         # pending delayed call
        shared: asyncio.Future | None = None      # future shared by callers in this window

        async def run(fut: asyncio.Future, a: tuple, kw: dict) -> None:
            await asyncio.sleep(delay)            # wait for quiet period
            try:
                fut.set_result(await fn(*a, **kw))  # run the real function
            except Exception as e:                # propagate errors to waiters
                fut.set_exception(e)              # store the error

        @functools.wraps(fn)                      # keep name/docstring
        def wrapper(*a: Any, **kw: Any) -> asyncio.Future:
            nonlocal timer, shared                # we update both
            if timer is not None and not timer.done():  # a call is still waiting
                timer.cancel()                    # drop the older call (reset the timer)
            else:
                shared = asyncio.get_running_loop().create_future()  # new window -> new future
            timer = asyncio.create_task(run(shared, a, kw))  # schedule latest call
            return shared                         # everyone awaits the same result

        return wrapper
    return decorator


# ---------- TEST CASES ----------
calls: list[str] = []                             # records real executions


@debounce(0.05)
async def search(q: str) -> str:
    calls.append(q)                               # note real call
    return f"results for {q}"                     # fake result


async def main() -> None:
    f1 = search("p")                              # typed 'p'
    await asyncio.sleep(0.01)                     # 10 ms later
    f2 = search("py")                             # typed 'py'
    await asyncio.sleep(0.01)                     # 10 ms later
    f3 = search("pyt")                            # typed 'pyt'
    print(await f3, f1 is f3, f2 is f3)           # one shared result
    print("real calls:", calls)                   # only the last query ran
    await asyncio.sleep(0.1)                      # long pause -> new window
    print(await search("pytest"), calls)          # a second real call


asyncio.run(main())                               # run demo

# ============================================
# OUTPUT (real run, Python 3.13):
# ============================================

# results for pyt True True
# real calls: ['pyt']
# results for pytest ['pyt', 'pytest']
```

The wrapper keeps one `Task` (the timer). A new call does `timer.cancel()` so the old `sleep` never finishes. A shared `Future` lets all earlier callers `await` the final result instead of getting `CancelledError`.
हिंदी: Task cancel = पुराना call खत्म; shared Future से सब callers को last result मिलता है।

## [Q215. Memoize an async function](../../py-practice/07-async-challenges/215-memoize-an-async-function.md)

**Q.**

Write `@async_memoize` for coroutine functions so repeated calls with the same arguments reuse the result. Concurrent calls with the same key must trigger only ONE real call.

```python
@async_memoize
async def fetch_user(uid): ...
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

import asyncio                                    # asyncio library
import functools                                  # wraps
from collections.abc import Awaitable, Callable   # type hints
from typing import Any                            # generic


def async_memoize(fn: Callable[..., Awaitable[Any]]) -> Callable[..., Awaitable[Any]]:
    cache: dict[tuple, asyncio.Task] = {}         # key -> Task (NOT the raw result)

    @functools.wraps(fn)                          # keep metadata
    async def wrapper(*args: Any) -> Any:
        if args not in cache:                     # first time we see these args
            cache[args] = asyncio.ensure_future(fn(*args))  # start once, store the task
        return await cache[args]                  # concurrent callers share the same task

    wrapper.cache = cache                         # expose for inspection/tests
    return wrapper


# ---------- TEST CASES ----------
hits = 0                                          # counts real calls


@async_memoize
async def fetch_user(uid: int) -> dict:
    global hits                                   # update counter
    hits += 1                                     # real call happened
    await asyncio.sleep(0.05)                     # simulated network
    return {"id": uid}                            # fake user


async def main() -> None:
    r = await asyncio.gather(fetch_user(1), fetch_user(1), fetch_user(1))  # concurrent, same key
    print(r, "hits =", hits)                      # only ONE real call
    await fetch_user(1)                           # later call -> cached
    await fetch_user(2)                           # new key -> real call
    print("hits =", hits)                         # 2


asyncio.run(main())                               # run demo

# ============================================
# OUTPUT (real run, Python 3.13):
# ============================================

# [{'id': 1}, {'id': 1}, {'id': 1}] hits = 1
# hits = 2
```

`functools.lru_cache` on an `async def` caches the coroutine object, which can only be awaited once. Storing `asyncio.ensure_future(fn(...))` gives a reusable awaitable. The alternative also evicts failed tasks so errors are not cached forever.
हिंदी: lru_cache coroutine object cache करता है जो दोबारा await नहीं हो सकता — इसलिए Task cache करो।

## [Q216. Producer-consumer with asyncio.Queue](../../py-practice/07-async-challenges/216-producer-consumer-with-asyncio-queue.md)

**Q.**

Build a producer that puts 6 jobs on an `asyncio.Queue(maxsize=2)` and 2 consumer workers that process them. Shut the workers down cleanly when all work is done.

```python
q = asyncio.Queue(maxsize=2)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

import asyncio                                    # asyncio library

SENTINEL = None                                   # "no more work" marker


async def producer(q: asyncio.Queue, n: int) -> None:
    for i in range(n):                            # make n jobs
        await q.put(i)                            # blocks if queue is full (back-pressure)
        await asyncio.sleep(0.001)                # simulated production time


async def consumer(name: str, q: asyncio.Queue, out: list) -> None:
    while True:                                   # keep working until told to stop
        item = await q.get()                      # wait for a job
        if item is SENTINEL:                      # stop signal
            q.task_done()                         # mark sentinel as handled
            break                                 # leave the loop
        await asyncio.sleep(0.01)                 # simulated processing
        out.append((name, item * item))           # store result
        q.task_done()                             # mark job as handled


async def main() -> None:
    q: asyncio.Queue = asyncio.Queue(maxsize=2)   # bounded queue
    out: list = []                                # collected results
    consumers = [asyncio.create_task(consumer(f"c{i}", q, out)) for i in range(2)]  # 2 workers
    await producer(q, 6)                          # produce 6 jobs
    for _ in consumers:                           # one sentinel per consumer
        await q.put(SENTINEL)                     # tell each worker to stop
    await asyncio.gather(*consumers)              # wait for workers to exit
    print(sorted(r for _, r in out))              # squares of 0..5
    print("workers used:", sorted({n for n, _ in out}))  # both workers did work


asyncio.run(main())                               # run demo

# ============================================
# OUTPUT (real run, Python 3.13, which and how work is split between workers can vary; results are sorted):
# ============================================

# [0, 1, 4, 9, 16, 25]
# workers used: ['c0', 'c1']
```

`put()` waits when the queue is full, so a fast producer cannot flood memory. Each consumer loops on `get()` until it sees the sentinel `None`. Python 3.13 adds `Queue.shutdown()`, which removes the need for sentinels (see alternative).
हिंदी: भरी queue पर put() रुक जाता है; हर consumer को एक sentinel भेजो; 3.13 में shutdown() भी है।

## [Q217. Batch API calls](../../py-practice/07-async-challenges/217-batch-api-calls.md)

**Q.**

You have 7 ids to fetch from an API that tolerates only 3 parallel requests. Write `batch_calls(items, fetch, batch_size)` that runs each batch in parallel, batches one after another, and keeps the result order.

```python
await batch_calls(list(range(1, 8)), fetch, batch_size=3)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

import asyncio                                    # asyncio library
from collections.abc import Awaitable, Callable   # type hints
from typing import Any                            # generic


async def batch_calls(
    items: list[int],                             # all ids to fetch
    fetch: Callable[[int], Awaitable[Any]],       # async call for one id
    batch_size: int = 3,                          # max parallel calls at a time
) -> list[Any]:
    results: list[Any] = []                       # keeps original order
    for i in range(0, len(items), batch_size):    # walk in slices of batch_size
        chunk = items[i : i + batch_size]         # current batch
        results += await asyncio.gather(*(fetch(x) for x in chunk))  # batch runs in parallel
    return results                                # batches ran one after another


# ---------- TEST CASES ----------
active = 0                                        # currently running calls
peak = 0                                          # max concurrency seen


async def fetch(x: int) -> int:
    global active, peak                           # shared counters
    active += 1                                   # call started
    peak = max(peak, active)                      # record peak
    await asyncio.sleep(0.05)                     # simulated API latency
    active -= 1                                   # call finished
    return x * 10                                 # fake response


async def main() -> None:
    res = await batch_calls(list(range(1, 8)), fetch, batch_size=3)  # 7 ids -> 3 batches
    print(res)                                    # order preserved
    print("peak concurrency:", peak)              # never above 3


asyncio.run(main())                               # run demo

# ============================================
# OUTPUT (real run, Python 3.13):
# ============================================

# [10, 20, 30, 40, 50, 60, 70]
# peak concurrency: 3
```

Slicing with `range(0, n, size)` gives fixed batches. `gather` returns results in input order, so order is preserved. The measured peak concurrency is 3, never more. A `Semaphore` gives a sliding window with no idle gaps.
हिंदी: gather result का order input जैसा ही रखता है; peak concurrency हमेशा batch_size तक रहती है।

## [Q218. Cache API responses](../../py-practice/07-async-challenges/218-cache-api-responses.md)

**Q.**

Write an `AsyncTTLCache` with `get(key, loader)`. Fresh entries are returned from memory, expired ones reload, and simultaneous misses for the same key must share ONE API call.

```python
cache = AsyncTTLCache(ttl=60)
await cache.get('user:1', fetch_user)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

import asyncio                                    # asyncio library
import time                                       # monotonic clock
from collections.abc import Awaitable, Callable   # type hints
from typing import Any                            # generic


class AsyncTTLCache:
    def __init__(self, ttl: float) -> None:
        self.ttl = ttl                            # seconds an entry stays fresh
        self._data: dict[str, tuple[float, Any]] = {}  # key -> (expires_at, value)
        self._inflight: dict[str, asyncio.Task] = {}   # key -> running request

    async def get(self, key: str, loader: Callable[[], Awaitable[Any]]) -> Any:
        hit = self._data.get(key)                 # look in cache
        if hit and hit[0] > time.monotonic():     # present and not expired
            return hit[1]                         # cache hit
        if key not in self._inflight:             # nobody is loading this key yet
            self._inflight[key] = asyncio.create_task(self._load(key, loader))  # start one load
        return await self._inflight[key]          # everyone shares the same request

    async def _load(self, key: str, loader: Callable[[], Awaitable[Any]]) -> Any:
        try:
            value = await loader()                # real API call
            self._data[key] = (time.monotonic() + self.ttl, value)  # store with expiry
            return value                          # hand value back
        finally:
            self._inflight.pop(key, None)         # request finished (success or error)


# ---------- TEST CASES ----------
calls = 0                                         # real API call counter


async def api() -> str:
    global calls                                  # update counter
    calls += 1                                    # real call
    await asyncio.sleep(0.02)                     # simulated latency
    return f"data#{calls}"                        # unique per real call


async def main() -> None:
    cache = AsyncTTLCache(ttl=0.1)                # 100 ms TTL
    print(await asyncio.gather(*(cache.get("u", api) for _ in range(3))))  # 3 callers, 1 request
    print(await cache.get("u", api), "calls =", calls)  # fresh -> cache hit
    await asyncio.sleep(0.15)                     # let TTL expire
    print(await cache.get("u", api), "calls =", calls)  # expired -> reload


asyncio.run(main())                               # run demo

# ============================================
# OUTPUT (real run, Python 3.13):
# ============================================

# ['data#1', 'data#1', 'data#1']
# data#1 calls = 1
# data#2 calls = 2
```

`monotonic()` is immune to wall-clock changes. The `_inflight` dict makes 3 simultaneous callers await the same task (1 real call). The `finally` removes the in-flight entry even on error, so failures are not cached.
हिंदी: monotonic clock TTL के लिए safe है; _inflight dict से stampede रुकता है।

## [Q219. Cancel an in-flight HTTP request](../../py-practice/07-async-challenges/219-cancel-an-in-flight-http-request.md)

**Q. How do you cancel an in-flight async HTTP request safely?**

**A.** Run the request in an asyncio task, cancel it when the caller no longer needs it, and await cancellation so cleanup can finish. Use an async client context manager to close resources.

## [Q220. Stream large data with async generators](../../py-practice/07-async-challenges/220-stream-large-data-with-async-generators.md)

**Q.**

Stream 1,000,000 bytes in 64 KB chunks without ever holding all of it in memory. Write an async generator `read_chunks` and consume it with `async for`.

```python
async for chunk in read_chunks(1_000_000, 64_000):
    process(chunk)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

import asyncio                                    # asyncio library
from collections.abc import AsyncIterator         # type hint


async def read_chunks(total: int, size: int) -> AsyncIterator[bytes]:
    sent = 0                                      # bytes produced so far
    while sent < total:                           # until all data is streamed
        n = min(size, total - sent)               # last chunk may be smaller
        await asyncio.sleep(0)                    # simulated network read (yields to loop)
        yield b"x" * n                            # produce ONE chunk, then pause
        sent += n                                 # advance


async def main() -> None:
    size = 0                                      # running total
    chunks = 0                                    # chunk counter
    async for chunk in read_chunks(1_000_000, 64_000):  # pull chunks lazily
        size += len(chunk)                        # process chunk (only 64 KB in memory at once)
        chunks += 1                               # count it
    print(size, chunks)                           # 1000000 bytes in 16 chunks

    gen = read_chunks(10, 4)                      # manual iteration
    print(await anext(gen), await anext(gen))     # first two chunks (3.10+ anext)
    await gen.aclose()                            # stop early, run generator cleanup


asyncio.run(main())                               # run demo

# ============================================
# OUTPUT (real run, Python 3.13):
# ============================================

# 1000000 16
# b'xxxx' b'xxxx'
```

The generator pauses at each `yield`, so memory stays at one chunk (64 KB) regardless of total size. Use `async for` (or `anext()`), and `aclose()` / `contextlib.aclosing` so cleanup in `finally` runs if you stop early.
हिंदी: हर yield पर generator रुकता है; जल्दी रुकना हो तो aclose()/aclosing से cleanup पक्का करो।
