# Async Concurrency Q&A

## Important scenario Q&A

**Q. Async jobs finish, but cancellation leaves their connections open. What should change?**

**A.** Use async context managers or finally blocks and ensure spawned tasks are awaited or joined. Test cancellation while the dependency is waiting.

## [221. Concurrency vs Parallelism](../../python-notes/08-async-concurrency/221-concurrency-vs-parallelism.md)

**Q1. Concurrency vs parallelism in one line?**

**A.** Concurrency is dealing with many things at once (interleaving); parallelism is doing many things at once (simultaneous execution).

**Q2. Which tool for 1000 HTTP calls?**

**A.** asyncio with `httpx.AsyncClient` (or a thread pool for blocking `requests`). It is I/O-bound.

**Q3. Which tool for resizing 10,000 images?**

**A.** `ProcessPoolExecutor` or `multiprocessing.Pool`, because it is CPU-bound.

**Q4. Can concurrency exist without parallelism?**

**A.** Yes. Single core with a scheduler, or asyncio on one thread. Parallelism requires multiple execution units.

**Q5. What is the downside of multiple processes?**

**A.** Higher memory, slow startup, and data must be pickled to move between processes (no shared objects).

**Q. Tricky interview question**

**Q**: Is `asyncio` parallel? Can 100 threads run Python bytecode at the same time on a 16-core machine in CPython 3.13?

**A.**

```
asyncio: concurrent, NOT parallel (one thread, one task running at a time).
100 threads in standard CPython 3.13: concurrent, NOT parallel for Python code
(the GIL lets one thread run bytecode at a time), but their blocking I/O waits and
C extensions that release the GIL (hashlib, numpy) can overlap.
```
Free-threaded builds (`python3.13t`, experimental in 3.13) can run threads in parallel; the standard build cannot.

## [222. Threading — Complete Guide](../../python-notes/08-async-concurrency/222-threading.md)

**Q1. When should you use threads vs asyncio vs multiprocessing?**

**A.** Threads**: I/O-bound work in a codebase that can't use async/await (legacy code, sync libraries like `requests`, PIL). **asyncio**: I/O-bound work in async-capable code — better performance, less overhead than threads (no OS context switching). **multiprocessing**: CPU-bound work (data processing, image manipulation, ML inference) — bypasses GIL with separate processes. Rule of thumb: async for greenfield async-capable code, threads for sync I/O, multiprocessing for CPU.

**Q2. What is a race condition and how do you prevent it?**

**A.** A race condition occurs when two threads read and write shared state simultaneously — the final value depends on which thread runs first. Example: `x += 1` is not atomic (read, add, write — three steps). Prevention: `threading.Lock()` makes a critical section atomic. Use `with lock:` (context manager) so the lock is always released even if an exception occurs.

**Q3. What is `threading.local()` and when is it useful?**

**A.** `threading.local()` creates an object where each thread has its own independent copy of attributes. Setting `local.x = 1` in thread A doesn't affect thread B's `local.x`. Useful for: per-request context in multi-threaded web servers (user ID, request ID), per-thread DB connections in connection pools. Flask uses thread-local for `request` and `g` objects.

**Q4. What is the difference between `thread.join()` and `daemon=True`?**

**A.** `thread.join()` blocks the calling thread until the joined thread finishes — use it when you need the thread's work to complete before continuing. `daemon=True` makes a thread a background daemon — when all non-daemon threads finish, Python exits and kills daemon threads immediately (no waiting). Use daemon threads for background monitoring tasks that shouldn't prevent program exit.

**Q5. What is `ThreadPoolExecutor` and why prefer it over `Thread`?**

**A.** `ThreadPoolExecutor(max_workers=N)` manages a pool of N reusable threads — avoids the overhead of creating/destroying threads per task. `submit(fn, *args)` returns a `Future` you can inspect. `map(fn, iterable)` applies a function to all items concurrently and returns results in order. Used as a context manager (`with`): automatically waits for all tasks on exit. Cleaner, safer, and more performant than manually managing `Thread` objects.

**Q. Tricky interview question**

```python
import threading

results = []

def worker(i):
    results.append(i * 2)

threads = [threading.Thread(target=worker, args=(i,)) for i in range(5)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(sorted(results))
```
Question: Is this code thread-safe? What will `sorted(results)` print?

**A.** It might be thread-safe *in CPython* because Python's `list.append()` is atomic at the GIL level (it's a single bytecode). But this is an **implementation detail of CPython** — not guaranteed. In PyPy or future Python without GIL, it's a race condition. The **sorted result is always `[0, 2, 4, 6, 8]`** — values are correct even if order of insertion varies. Proper code should use a `Lock` around `append`.

## [223. Thread Class](../../python-notes/08-async-concurrency/223-thread-class.md)

**Q1. `start()` vs `run()`?**

**A.** `start()` creates a new OS thread which then calls `run()`. Calling `run()` directly just executes the function in the current thread.

**Q2. What is a daemon thread?**

**A.** A background thread that does not keep the program alive. When only daemon threads remain, Python exits and kills them abruptly (no cleanup), so do not use them for work that must finish.

**Q3. How do you get a return value from a thread?**

**A.** Store it on the object, put it in a `queue.Queue`, or use `ThreadPoolExecutor.submit()` which returns a `Future`.

**Q4. What happens when a thread raises an exception?**

**A.** It ends that thread only. The default `threading.excepthook` prints the traceback; the main thread keeps going. Override `threading.excepthook` to log it.

**Q5. Can you kill a thread?**

**A.** No public API. Use a cooperative flag (`threading.Event`) the thread checks, or use processes (which can be terminated).

**Q. Tricky interview question**

**Q**: What is the output?

```python
import threading

def show(i):
    print("run", i)

ts = [threading.Thread(target=show, args=(i,)) for i in range(2)]
for t in ts:
    t.start()
    t.join()
print(threading.active_count())
```

**A.**

```
run 0
run 1
1
```
Because `join()` is called inside the loop right after `start()`, each thread finishes before the next one starts, so the output is always ordered and there is no concurrency at all. Start all threads first, then join all of them in a second loop. After both finish only `MainThread` remains, so the count is 1.

## [224. Thread Synchronization](../../python-notes/08-async-concurrency/224-thread-synchronization.md)

**Q1. What is a race condition?**

**A.** A bug where the result depends on the timing of threads accessing shared data. Typical pattern: check-then-act or read-modify-write without protection.

**Q2. Is `list.append` thread-safe in CPython?**

**A.** Yes, as an implementation detail that single operations on built-in containers are atomic under the GIL. Compound operations (`if x not in lst: lst.append(x)`) are not.

**Q3. Lock vs Queue?**

**A.** A lock protects shared data; a queue avoids sharing by handing items from one thread to another. Prefer queues: "share memory by communicating".

**Q4. What is a deadlock and how do you avoid it?**

**A.** Threads wait for each other's locks forever. Use a consistent lock order, timeouts on `acquire`, fewer locks, or higher-level tools like queues.

**Q5. What does `Queue.join()` do?**

**A.** Blocks until every item put in the queue has been marked done with `task_done()`.

**Q. Tricky interview question**

**Q**: Two threads each run `for _ in range(100_000): n += 1` on a global `n` without a lock. What can the final value be, and does the answer change across Python versions?

**A.**

```
Anything from 100_000 to 200_000 is allowed by the language.
```
`n += 1` compiles to separate load/add/store steps, so updates can be lost. Whether you actually see lost updates depends on version and timing: in a quick test on Python 3.13 this tiny loop gave exactly 200000 every time, which is why the bug hides in tests and appears in production under different load. Never rely on it; use a `Lock` (or `itertools.count`/`queue` patterns). In free-threaded builds the bug shows up even more easily.

## [225. Lock + RLock](../../python-notes/08-async-concurrency/225-lock-rlock.md)

**Q1. Lock vs RLock?**

**A.** `Lock` is not owned by a thread and cannot be re-acquired even by the holder. `RLock` tracks the owner and a count, so the same thread can acquire it repeatedly. Use RLock for methods that call each other; otherwise prefer the simpler, faster Lock.

**Q2. Can a different thread release a `Lock`?**

**A.** Yes for `Lock` (it has no owner), which can be used as a simple signal. For `RLock` only the owner can release.

**Q3. What is a deadlock?**

**A.** Two or more threads each hold a lock the other needs. Fix with a fixed acquisition order, timeouts, or fewer locks.

**Q4. What does `acquire(blocking=False)` return?**

**A.** `True` if it got the lock immediately, otherwise `False` without waiting.

**Q5. Why use `with lock`?**

**A.** It guarantees release even on exceptions, which prevents permanently locked data.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import threading
r = threading.RLock()
r.acquire(); r.acquire()
r.release()
t = threading.Thread(target=lambda: print("got:", r.acquire(timeout=0.1)))
t.start(); t.join()
r.release()
t = threading.Thread(target=lambda: print("got:", r.acquire(timeout=0.1)))
t.start(); t.join()
```

**A.**

```
got: False
got: True
```
The main thread acquired the RLock twice but released once, so the count is still 1 and the other thread cannot get it. After the second release the lock is free and the other thread succeeds. An RLock must be released as many times as it was acquired.

## [226. Semaphore](../../python-notes/08-async-concurrency/226-semaphore.md)

**Q1. Semaphore vs Lock?**

**A.** A Lock admits one thread; a Semaphore admits N. A Lock released by any thread also works (plain Lock has no owner), but semantically it is "mutual exclusion", while a semaphore is "resource counting".

**Q2. Semaphore vs BoundedSemaphore?**

**A.** Bounded raises `ValueError` if released more times than acquired, catching bugs. Prefer it.

**Q3. How to limit 5 concurrent async HTTP calls?**

**A.** `asyncio.Semaphore(5)` with `async with sem:` around each call (or `httpx` connection limits).

**Q4. Can a semaphore deadlock?**

**A.** Yes, if permits are never returned (missing `finally`) or if a thread needs two semaphores and others hold them in the opposite order.

**Q5. What is a "binary semaphore"?**

**A.** `Semaphore(1)`: like a lock, but can be released by a different thread than the one that acquired.

**Q. Tricky interview question**

**Q**: What does this print and why?

```python
import threading
s = threading.Semaphore(0)
print(s.acquire(timeout=0.1))
s.release()
print(s.acquire(timeout=0.1))
print(s.acquire(blocking=False))
```

**A.**

```
False
True
False
```
Starting with 0 permits, the first `acquire` times out. After one `release` there is one permit, so the second acquire succeeds and uses it. The third finds none and fails immediately. Semaphore(0) is a valid way to build "wait until someone signals".

## [227. Event + Condition](../../python-notes/08-async-concurrency/227-event-condition.md)

**Q1. Event vs Condition?**

**A.** Event is a boolean flag with wait/set/clear, good for one-to-many signals. Condition guards arbitrary shared state with a lock and supports notify/notify_all, good for producer-consumer logic.

**Q2. Why must `wait()` be called inside `with cond`?**

**A.** `wait` atomically releases the lock while sleeping and re-acquires it on wake-up. Without holding the lock you get `RuntimeError`.

**Q3. `notify()` vs `notify_all()`?**

**A.** `notify(n=1)` wakes one waiter (or n); `notify_all()` wakes all. Use `notify_all` unless you are sure which waiter should run, since waiters may be waiting for different predicates.

**Q4. What are spurious wake-ups?**

**A.** A waiter may wake without the state it wanted being true. Always re-check the predicate: use `wait_for(predicate)`.

**Q5. Why use `stop.wait(0.01)` instead of `time.sleep(0.01)`?**

**A.** Both pause, but `Event.wait` returns immediately when set, giving instant shutdown.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import threading
e = threading.Event()
e.set()
print(e.wait(0.1))
e.clear()
print(e.wait(0.1))
c = threading.Condition()
with c:
    print(c.wait(0.1))
```

**A.**

```
True
False
False
```
`wait()` on a set Event returns `True` at once; after `clear()` it times out and returns `False`. `Condition.wait(timeout)` also returns `False` on timeout (there was no notify). Note: `Event.wait` returns the flag, `Condition.wait` returns `True` only if notified.

## [228. Thread Pool (ThreadPoolExecutor)](../../python-notes/08-async-concurrency/228-thread-pool-threadpoolexecutor.md)

**Q1. `map` vs `submit`?**

**A.** `map` applies one function to many inputs and yields results in input order. `submit` schedules a single call and returns a Future, giving finer control (callbacks, per-task error handling, `as_completed`).

**Q2. What is the default `max_workers`?**

**A.** Since Python 3.8: `min(32, os.cpu_count() + 4)`. Tune it based on how many concurrent calls the downstream service can take.

**Q3. What happens if a task raises?**

**A.** The exception is stored in the Future and re-raised by `result()`. With `map` it is raised when you reach that item in iteration.

**Q4. Can you cancel a running task?**

**A.** `future.cancel()` works only for tasks that have not started. A running thread cannot be stopped; use an `Event` the task checks.

**Q5. ThreadPoolExecutor vs asyncio?**

**A.** A pool fits blocking libraries and moderate parallelism (tens of threads). asyncio scales to thousands of connections but needs async libraries.

**Q. Tricky interview question**

**Q**: What is the output order?

```python
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

def f(n):
    time.sleep(n)
    return n

with ThreadPoolExecutor(3) as ex:
    print(list(ex.map(f, [0.3, 0.1, 0.2])))
    futs = [ex.submit(f, n) for n in (0.3, 0.1, 0.2)]
    print([x.result() for x in as_completed(futs)])
```

**A.**

```
[0.3, 0.1, 0.2]
[0.1, 0.2, 0.3]
```
`map` returns results in input order (it waits for the first even if later ones finish sooner). `as_completed` yields futures in completion order.

## [229. GIL — Global Interpreter Lock](../../python-notes/08-async-concurrency/229-gil.md)

**Q1. What is the GIL and why does CPython have it?**

**A.** The GIL is a mutex that ensures only one thread executes Python bytecode at a time in CPython. CPython uses reference counting for memory management — a simple, fast approach, but not thread-safe. Rather than adding fine-grained locks to every object (which would slow down single-threaded code), Guido chose the GIL as a pragmatic tradeoff. The GIL keeps CPython simple and fast for the most common case (single-threaded), at the cost of CPU parallelism in multi-threaded programs.

**Q2. Does the GIL affect I/O-bound programs?**

**A.** Minimal impact. The GIL is released during I/O operations (network, disk, DB queries). When a thread waits for I/O, it releases the GIL → other threads can run. Threading works well for I/O-bound tasks (web scraping, API calls, DB queries). `asyncio` is even more efficient for I/O because it avoids thread switching overhead entirely.

**Q3. How do you achieve true CPU parallelism in Python?**

**A.** Use `multiprocessing` — each process has its own Python interpreter and its own GIL. Processes can run truly in parallel across cores. Options: `multiprocessing.Pool.map()`, `concurrent.futures.ProcessPoolExecutor`, `celery` for distributed tasks. Trade-off: processes have higher overhead than threads (memory, startup time, serialization of data between processes).

**Q4. Is GIL being removed from Python?**

**A.** Python 3.13 introduced an experimental "free-threaded" (no-GIL) mode behind a compile flag. Python 3.14 is expected to make this more stable. The `nogil` CPython fork (by Sam Gross) demonstrates it's feasible. However, removing GIL requires all C extensions to be thread-safe — a massive ecosystem change. It will coexist with the GIL version for years.

**Q5. Does asyncio bypass the GIL?**

**A.** No — asyncio is single-threaded. There's no GIL contention because there's only one thread. asyncio provides concurrency (doing multiple I/O things at once) not parallelism (doing multiple CPU things at once). The event loop runs coroutines cooperatively — when one `await`s, another runs. For CPU parallelism in async code, use `loop.run_in_executor(ProcessPoolExecutor(), ...)`.

**Q. Tricky interview question**

```python
import threading

counter = 0

def increment():
    global counter
    for _ in range(1_000_000):
        counter += 1    # is this thread-safe?

t1 = threading.Thread(target=increment)
t2 = threading.Thread(target=increment)
t1.start(); t2.start()
t1.join(); t2.join()

print(counter)  # What will this print?
```

**A.** NOT 2,000,000** — it prints some value less than 2,000,000 (non-deterministic). Even with GIL, `counter += 1` is NOT atomic — it's `LOAD counter → ADD 1 → STORE` — 3 bytecode operations. GIL can switch threads between any two of these! Python 3.12 relaxed GIL behavior makes this even more pronounced. Use `threading.Lock()` to fix: `with lock: counter += 1`.

## [230. GIL — Impact on Threading](../../python-notes/08-async-concurrency/230-gil-impact-on-threading.md)

**Q1. What is the GIL?**

**A.** A mutex in CPython that allows only one thread to execute Python bytecode at a time, protecting reference counts and internal state.

**Q2. When do threads still help?**

**A.** For I/O-bound work (network, disk, `sleep`) and for C extensions that release the GIL (hashlib on big data, NumPy, Pillow, many DB drivers).

**Q3. How do you get true parallelism?**

**A.** `multiprocessing` / `ProcessPoolExecutor`, native extensions (Cython, Rust via PyO3, NumPy), or the experimental free-threaded Python build.

**Q4. What is the switch interval?**

**A.** `sys.getswitchinterval()`, default 5 ms: how long a thread may run before being asked to release the GIL when others are waiting.

**Q5. What is changing about the GIL?**

**A.** PEP 703: Python 3.13 ships an optional experimental free-threaded build (`python3.13t`); 3.14 officially supports it. The default build still has the GIL, and many packages need updates for free-threading.

**Q. Tricky interview question**

**Q**: A service runs 4 threads of a pure-Python CPU task on a 4-core server and is no faster than one thread. Which change gives a real speedup: more threads, `asyncio`, or `multiprocessing`? Why does `time.sleep` in threads still overlap?

**A.**

```
multiprocessing (or moving the hot loop to C / NumPy that releases the GIL).
More threads: no (GIL). asyncio: no (single thread, CPU work blocks the loop).
time.sleep releases the GIL while waiting, so sleeping threads overlap.
```
Each process has its own interpreter and its own GIL, so four processes can use four cores. Data crosses process boundaries by pickling, which adds overhead.

## [231. Multiprocessing in Python](../../python-notes/08-async-concurrency/231-multiprocessing-in-python.md)

**Q1. Multiprocessing vs multithreading in Python?**

**A.** Processes have separate memory and GILs, so they run CPU-bound code in parallel but cost more memory and need pickling. Threads share memory and are lighter but share one GIL.

**Q2. fork vs spawn vs forkserver?**

**A.** `fork` copies the parent (fast, Linux/Unix, unsafe with threads), `spawn` starts a fresh interpreter and re-imports the module (default on macOS/Windows), `forkserver` forks from a clean helper process (the Linux default from Python 3.14). Use `mp.get_context("spawn")` for portable behaviour.

**Q3. How do processes share data?**

**A.** `Queue`, `Pipe`, `Value`/`Array` (shared ctypes), `shared_memory.SharedMemory` (zero copy buffers), or a `Manager` (proxy objects, slower).

**Q4. Why is the `__main__` guard needed?**

**A.** Spawn imports your module in every child; without the guard the child would run the process-creation code again.

**Q5. How many processes should I start?**

**A.** About `os.cpu_count()` for CPU-bound work. More only adds overhead.

**Q. Tricky interview question**

**Q**: What does this print on macOS (spawn) and why?

```python
import multiprocessing as mp
total = 0
def add(n):
    global total
    total += n
if __name__ == "__main__":
    ps = [mp.Process(target=add, args=(i,)) for i in range(1, 4)]
    [p.start() for p in ps]; [p.join() for p in ps]
    print(total)
```

**A.**

```
0
```
Each child changes its own copy of `total`; the parent's variable is never touched. Return the values (Pool.map), or use `mp.Value`, a Queue or shared memory.

## [232. Process Class](../../python-notes/08-async-concurrency/232-process-class.md)

**Q1. How is `Process` different from `Thread`?**

**A.** A process has separate memory and its own GIL, can be killed, and runs truly in parallel, but starts slower and needs pickling to share data. A thread shares memory and is lighter but cannot be killed and shares the GIL.

**Q2. What does a daemon process do?**

**A.** With `daemon=True` it is terminated when the parent exits; a daemon process cannot create child processes.

**Q3. `terminate()` vs `kill()`?**

**A.** `terminate()` sends SIGTERM (can be handled); `kill()` sends SIGKILL (cannot). On Windows both call TerminateProcess.

**Q4. How do you get a return value from a Process?**

**A.** There is none. Use a `Queue`, `Pipe`, shared `Value`/`Array`, a `Manager`, or `Pool`/`ProcessPoolExecutor` which return values for you.

**Q5. What are zombie processes?**

**A.** Finished children whose exit status the parent has not collected. Calling `join()` (or `is_alive()`, `active_children()`) reaps them.

**Q. Tricky interview question**

**Q**: What are the values of `p.exitcode` after: (a) normal finish, (b) uncaught exception in the target, (c) `sys.exit(3)`, (d) `p.terminate()` on Linux/macOS?

**A.**

```
(a) 0   (b) 1   (c) 3   (d) -15
```
A negative exit code `-N` means the process was killed by signal N. `terminate()` sends SIGTERM (15); `kill()` sends SIGKILL (9) giving `-9`. While the process is still running, `exitcode` is `None`.

## [233. Process Pool (ProcessPoolExecutor)](../../python-notes/08-async-concurrency/233-process-pool-processpoolexecutor.md)

**Q1. When do you use `ProcessPoolExecutor` instead of `ThreadPoolExecutor`?**

**A.** Use processes for CPU-bound work (math, parsing, image processing, hashing) because each process has its own GIL. Use threads for I/O-bound work (HTTP, DB, files) because they are cheaper and share memory. Rule of thumb: waiting on something outside Python = threads; computing inside Python = processes.

**Q2. Why must the function be at module top level?**

**A.** Arguments and the function are sent to the worker by pickle. Pickle stores functions by import path (`module.name`), so lambdas, closures and nested functions cannot be found by the worker. With `spawn`, the worker also re-imports your main module, which is why the `__main__` guard is required.

**Q3. What is the default number of workers and how do you choose?**

**A.** `os.process_cpu_count()` on 3.13 (earlier: `os.cpu_count()`), capped to 61 on Windows. For pure CPU work use number of cores; more workers just add overhead. Pools in a web server multiply by the number of server workers.

**Q4. How are exceptions handled?**

**A.** An exception in the worker is pickled and re-raised by `future.result()` (or while iterating `map`). If a worker process dies abruptly (killed, segfault) the pool becomes broken and raises `BrokenProcessPool`; you must create a new pool.

**Q5. `map` vs `submit` + `as_completed`?**

**A.** `map` returns results in input order and is simplest. `submit` returns a `Future` per task; `as_completed` yields futures in finish order, which is better for progress bars, per-task error handling and timeouts. `map` also accepts `chunksize` to reduce pickling overhead for many tiny tasks.

**Q. Tricky interview question**

```python
# What will this output?
from concurrent.futures import ProcessPoolExecutor

def risky(n: int) -> int:
    if n == 2:
        raise ValueError("two")
    return n

if __name__ == "__main__":
    with ProcessPoolExecutor(1) as pool:
        it = pool.map(risky, [1, 2, 3])
        print(type(it).__name__)
        print(next(it))
        try:
            print(next(it))
        except ValueError as e:
            print("raised:", e)
        print(list(pool.map(risky, [1, 3])))
```

**A.** Output is `generator`, `1`, `raised: two`, `[1, 3]` (verified on 3.13). `pool.map` returns a generator, not a list. All tasks are submitted at once, but the exception from the second one is raised only when you *iterate to that item*, not when you call `map`. Results come in input order. Once an exception is raised by the generator, you cannot continue the same iterator, so start a new `map` call (the last line) for new work.

## [234. Queue + Pipe (IPC)](../../python-notes/08-async-concurrency/234-queue-pipe-ipc.md)

**Q1. Queue vs Pipe, which one when?**

**A.** Pipe connects exactly two endpoints and is faster; it is not safe if two processes read or write the same end at once. Queue is built on a pipe plus locks and a feeder thread, so many producers and consumers can share it safely. Use Pipe for 1-to-1, Queue for everything else.

**Q2. Why do we need sentinels?**

**A.** `get()` blocks forever when no data comes. Sending a special value (`None`) per consumer tells each one to exit its loop. With N workers, put N sentinels.

**Q3. How is `multiprocessing.Queue` different from `queue.Queue`?**

**A.** `queue.Queue` works only between threads of one process (shared memory). `multiprocessing.Queue` pickles items and works across processes. `multiprocessing.JoinableQueue` adds `task_done()` / `join()`. `multiprocessing.SimpleQueue` is a simpler lock-and-pipe version without the feeder thread.

**Q4. Is data shared through a Queue?**

**A.** No. It is copied (pickled and unpickled). Changes to the received object do not affect the sender. For big data (arrays, images) pass a name/path or use shared memory and send only the handle.

**Q5. What happens when the Queue is full?**

**A.** `Queue(maxsize=n)`: `put()` blocks until space is available (back-pressure). `put_nowait()` raises `queue.Full`. Unbounded queues (default) can eat all memory if the producer is faster than consumers.

**Q. Tricky interview question**

```python
# What will this output?
import time
from multiprocessing import Process, Queue

def child(q: "Queue[list[int]]") -> None:
    data = q.get()
    data.append(99)
    print("child sees", data)

if __name__ == "__main__":
    q: "Queue[list[int]]" = Queue()
    mine = [1, 2]
    q.put(mine)
    time.sleep(0.2)
    mine.append(3)
    p = Process(target=child, args=(q,)); p.start(); p.join()
    print("parent has", mine)
```

**A.** `child sees [1, 2, 99]` then `parent has [1, 2, 3]` (verified on 3.13). The queue sends a pickled COPY, so the child never sees `3` and the parent never sees `99`. Subtle point: `put()` returns immediately and a background feeder thread does the pickling. Without the `sleep`, the `append(3)` can happen before pickling and the child would see `[1, 2, 3, 99]`. It is a race, so never mutate an object after `put()`.

## [235. Shared Memory](../../python-notes/08-async-concurrency/235-shared-memory.md)

**Q1. How is `SharedMemory` different from sending data through a Queue?**

**A.** A Queue pickles and copies the data for each receiver. `SharedMemory` maps the same bytes into every process: no copy, no pickling. It is much faster for large data, but you must handle locking and cleanup yourself.

**Q2. Why do we need a lock with `Value`?**

**A.** `counter.value += 1` is not atomic: read, add, write. Two processes can read the same old value and both write old+1, losing one update. `Value(..., lock=True)` (default) gives `get_lock()` which you wrap around the update.

**Q3. `close()` vs `unlink()`?**

**A.** `close()` detaches the calling process from the block; every user must call it. `unlink()` asks the OS to delete the block once nobody needs it; call it once, from the owner. After unlink, existing attachments still work until closed, but new attaches by name fail. On POSIX, Python's resource tracker may warn about leaked blocks if you forget.

**Q4. Can you share a Python list or dict with shared memory?**

**A.** Not directly: only raw bytes and C types. `multiprocessing.shared_memory.ShareableList` shares a fixed-size list of simple values (int, float, str, bytes, bool, None). For arbitrary objects use `multiprocessing.Manager()` (slower, goes through a server process).

**Q5. Does a shared numpy array need a lock?**

**A.** If workers write to different slices, no. If two workers write the same element, or read while another writes it, yes: you need your own `Lock`, or design work so each worker owns its slice.

**Q. Tricky interview question**

```python
# What will this output?
from multiprocessing import Process, Value
total = 0
def child(v) -> None:
    global total
    total = 5
    v.value = 5
if __name__ == "__main__":
    v = Value("i", 0)
    p = Process(target=child, args=(v,)); p.start(); p.join()
    print(total, v.value)
```

**A.** `0 5` (verified on 3.13). The child changed its OWN copy of the global `total`; processes have separate memory, so the parent still sees `0`. `Value` lives in shared memory, so the parent sees `5`. This is the one-line explanation of why shared memory exists. (With `fork` the child starts with a copy of memory, with `spawn` it re-imports the module; either way the global is not shared.)

## [236. multiprocessing vs threading](../../python-notes/08-async-concurrency/236-multiprocessing-vs-threading.md)

**Q1. Does threading give any speedup in Python?**

**A.** Yes for I/O-bound work: a waiting thread releases the GIL, so many requests wait together. No for pure-Python CPU work: the GIL lets one thread run bytecode at a time, and thread switching adds small overhead. C extensions such as numpy, hashlib and zlib may release the GIL during heavy work, so threads can help there.

**Q2. Why are processes heavier than threads?**

**A.** Each process has its own interpreter and memory (copy-on-write with `fork`, a fresh import with `spawn`). Start-up takes tens to hundreds of milliseconds and uses tens of MB. Data must be pickled between processes. A thread starts in under a millisecond and shares everything.

**Q3. What are the three start methods?**

**A.** `fork` (copy the parent; fast but unsafe with threads), `spawn` (fresh interpreter; safe, slower, requires the `__main__` guard; default on macOS and Windows), `forkserver` (a clean server process forks children; default on Linux from 3.14). Set it with `mp.set_start_method()` or `mp.get_context("spawn")`.

**Q4. Why is thread safety an issue and process safety is not?**

**A.** Threads share memory, so two threads can change the same variable at once (race conditions), needing `Lock`. Processes do not share memory by default, so there is nothing to race on, until you add shared memory.

**Q5. What replaces the GIL problem in newer Python?**

**A.** PEP 703: an experimental free-threaded build (`python3.13t`, officially supported in 3.14) disables the GIL so threads can use all cores. Many C extensions need updates, and single-thread speed is somewhat lower, so most production code still uses processes for CPU.

**Q. Tricky interview question**

```python
# What will this output?
import threading, multiprocessing as mp
items: list[int] = []
def add() -> None:
    items.append(1)
if __name__ == "__main__":
    t = threading.Thread(target=add); t.start(); t.join()
    p = mp.Process(target=add); p.start(); p.join()
    print(items)
    print(mp.get_start_method())
```

**A.** `[1]` and then `spawn` (verified on macOS, Python 3.13). The thread appended to the shared list, so the list has one item. The process appended to its own copy of `items`, so the parent never sees it. The default start method is `spawn` on macOS and Windows, `fork` on Linux up to 3.13, and `forkserver` on Linux from 3.14. That is a version-dependent detail interviewers like: with `fork` the child starts with a copy of the parent's memory, with `spawn` it starts fresh.

## [237. asyncio — Complete Guide](../../python-notes/08-async-concurrency/237-asyncio.md)

**Q1. What is the difference between `asyncio.gather()` and `asyncio.create_task()`?**

**A.** `gather()` runs coroutines concurrently and waits for ALL to complete — returns a list of results in input order. `create_task()` schedules a coroutine and returns a Task immediately without waiting — fire-and-forget. You can `await` the task later. `gather()` is for "run these N things and get all results". `create_task()` is for "start this in the background, I'll check later or not at all".

**Q2. What is the difference between `async def` and regular `def` in FastAPI?**

**A.** `async def` runs in the event loop — if it does async I/O (await db, await redis), requests are handled concurrently (one thread). `def` (sync) runs in a thread pool — FastAPI creates a thread for each call — handles blocking I/O but with thread overhead. Key rule: use `async def` with async libraries (asyncpg, aiohttp, aioredis). Use `def` if you must use sync libraries (requests, psycopg2). Never use `time.sleep` or `requests.get` inside `async def`.

**Q3. What happens if you use `time.sleep()` inside an async function?**

**A.** It blocks the entire event loop — all other coroutines freeze until sleep completes. If you have 1000 concurrent requests and one does `time.sleep(1)`, ALL 1000 requests freeze for 1 second. Use `await asyncio.sleep()` instead — it releases control to the event loop so other coroutines can run.

**Q4. What is `asyncio.Semaphore` and when do you use it?**

**A.** A Semaphore limits the number of coroutines executing a section concurrently. `sem = asyncio.Semaphore(10)` → max 10 coroutines inside `async with sem` at once. Use for: rate limiting external API calls (don't hammer the API with 1000 concurrent requests), limiting DB connections, controlling memory usage for parallel downloads.

**Q5. How do you run blocking/sync code from async code without blocking the event loop?**

**A.** Use `loop.run_in_executor()`: `result = await loop.run_in_executor(None, sync_function, arg)`. `None` uses the default ThreadPoolExecutor. For CPU-bound: use `ProcessPoolExecutor`. This runs the sync function in a thread/process and the event loop remains responsive. FastAPI's `def` routes do this automatically.

**Q. Tricky interview question**

```python
import asyncio

async def task(name: str, delay: float) -> str:
    await asyncio.sleep(delay)
    print(f"{name} done")
    return name

async def main():
    results = await asyncio.gather(
        task("A", 3),
        task("B", 1),
        task("C", 2),
    )
    print(results)

asyncio.run(main())
```
What is the print order?

**A.** B done → C done → A done → ['A', 'B', 'C']**

- B finishes first (1s delay), then C (2s), then A (3s) — **print order follows completion**
- But `gather` preserves the **input order** in results: `['A', 'B', 'C']` not `['B', 'C', 'A']`
- All three start at the same time — total time is ~3s (the slowest one), not 1+2+3=6s

## [238. Event Loop in Python](../../python-notes/08-async-concurrency/238-event-loop-in-python.md)

**Q1. Is the event loop multi-threaded?**

**A.** No. One loop runs in one thread and runs one piece of Python code at a time. Concurrency comes from switching at `await` points, not from parallel execution. You can run one loop per thread, but loops are not thread-safe: use `loop.call_soon_threadsafe` or `asyncio.run_coroutine_threadsafe` to talk to a loop from another thread.

**Q2. What happens if one coroutine never awaits?**

**A.** It blocks the loop completely until it finishes, because the loop has no way to interrupt it. Long CPU loops should be moved to a process pool, and blocking I/O to a thread (`asyncio.to_thread`).

**Q3. How does the loop know when a socket is ready?**

**A.** It asks the operating system through a selector (`epoll` on Linux, `kqueue` on macOS, IOCP on Windows with the Proactor loop). The OS wakes the loop when data arrives, so no CPU is wasted polling.

**Q4. What is the difference between `call_soon`, `call_later` and `create_task`?**

**A.** `call_soon(fn)` runs a normal function on the next loop iteration, `call_later(s, fn)` runs it after `s` seconds, `create_task(coro)` wraps a coroutine in a Task and schedules its first step. Callbacks are plain functions; tasks can `await`.

**Q5. Why use `asyncio.run()` and not `loop.run_until_complete()`?**

**A.** `asyncio.run` creates a fresh loop, runs the coroutine, cancels leftover tasks, shuts down async generators and the default executor, and closes the loop. It is the recommended, safe high-level entry point (3.7+). In 3.11+ `asyncio.Runner` offers the same with reusable context.

**Q. Tricky interview question**

```python
# What will this output?
import asyncio
async def main() -> None:
    loop = asyncio.get_running_loop()
    async def coro() -> None:
        print("task")
    loop.call_soon(print, "callback")
    asyncio.create_task(coro())
    print("before await")
    await asyncio.sleep(0)
    print("after await")
asyncio.run(main())
```

**A.** `before await`, `callback`, `task`, `after await` (verified on 3.13). Nothing else runs until `main` reaches an `await`, because the loop is single-threaded and cooperative. So `before await` prints first. `await asyncio.sleep(0)` yields once to the loop; the loop then runs ready items in the order they were scheduled: the `call_soon` callback first, then the task's first step, and finally resumes `main`. Key idea: scheduling does not run the code; yielding does.

## [239. asyncio — Complete Guide](../../python-notes/08-async-concurrency/239-asyncio-complete.md)

**Q1. What is the event loop and how does it work?**

**A.** The event loop is a single thread that manages and schedules coroutines. It maintains a queue of coroutines and runs them one at a time. When a coroutine hits `await`, it registers an I/O callback and yields control back to the loop. The loop runs other coroutines. When the I/O completes, the loop resumes the waiting coroutine. This is cooperative multitasking — coroutines must explicitly yield (via `await`) to let others run. A blocking operation (no `await`) holds the loop and freezes all other coroutines.

**Q2. When should you use asyncio vs threading vs multiprocessing?**

**A.** asyncio**: I/O-bound, many concurrent connections, shared memory needed. Best for: web servers, DB queries, API calls, file I/O. **Threading**: I/O-bound but can't convert to async, or mixing sync/async code. The GIL is released during I/O — threads work well for downloads, file operations. FastAPI auto-runs sync routes in thread pool. **Multiprocessing**: CPU-bound work needing true parallelism (image processing, ML training, heavy computation). Each process has own GIL, own memory space — no sharing. Rule: asyncio first, threading for legacy sync code, multiprocessing for CPU work.

**Q3. What does `asyncio.create_task()` do differently from `await`?**

**A.** `await coroutine()` pauses current coroutine until the awaited one finishes — sequential. `task = asyncio.create_task(coroutine())` **starts the coroutine immediately** as a background task without waiting. Later: `result = await task` waits for it. Use `create_task` when: you want to start a task and do other work before getting the result; you want fire-and-forget (never await); you want to cancel tasks (`task.cancel()`). `gather` uses `create_task` internally — it's the building block for concurrent execution.

**Q4. How do you handle errors in asyncio.gather()?**

**A.** Default: if any coroutine raises, `gather` cancels remaining and raises the first exception. `return_exceptions=True`: exceptions are returned as values in the results list instead of raised — you check each result. Pattern: `results = await gather(*tasks, return_exceptions=True); errors = [r for r in results if isinstance(r, Exception)]`. For critical operations: let default behavior cancel all on failure. For independent operations (embed 1000 documents): use `return_exceptions=True` — one failure shouldn't cancel all 999 others.

**Q5. What is an async context manager (`async with`) and when do you need it?**

**A.** `async with` calls `__aenter__` and `__aexit__` which are coroutines (can `await`). Needed when: opening/closing async resources (DB session, HTTP session, Redis connection). `async with aiohttp.ClientSession() as session:` creates and properly closes the HTTP connection pool. `async with asyncpg.connect() as conn:` manages DB connection lifecycle. Use `@asynccontextmanager` decorator to create from a generator: `async def managed_resource(): r = await open_resource(); yield r; await r.close()`. FastAPI's `lifespan` is built on `@asynccontextmanager`.

**Q. Tricky interview question**

**Q**: What is the difference between `await asyncio.gather()` and sequential `await` calls?

**A.** Sequential awaits run one after another — total time = sum of all. `asyncio.gather()` starts all coroutines **concurrently** — total time = max (slowest one). For 3 DB queries each taking 100ms: sequential = 300ms, gather = ~100ms. However, they share the **same thread** (cooperative multitasking) — `gather` only helps for I/O-bound operations where coroutines spend time waiting. For CPU-bound work, use `run_in_executor()` with `ProcessPoolExecutor` instead.

## [240. Coroutines in Python](../../python-notes/08-async-concurrency/240-coroutines-in-python.md)

**Q1. What is the difference between a coroutine function and a coroutine object?**

**A.** `async def f` is the coroutine function. `f()` returns a coroutine object that holds the suspended state. The code only runs when the object is awaited or scheduled as a Task. `inspect.iscoroutinefunction` and `inspect.iscoroutine` test the two.

**Q2. Are coroutines the same as threads?**

**A.** No. Coroutines are cooperative and run on one thread; they switch only at `await`. Threads are preempted by the OS and can switch anywhere. Coroutines are much cheaper (about 1-2 KB each, so 100,000 are fine) and avoid most race conditions, but one blocking call stops all of them.

**Q3. How are coroutines related to generators?**

**A.** Historically coroutines were built from generators (`yield from`). Today `async def` / `await` is its own syntax, but the mechanism is similar: `send()` resumes, `await` suspends. An async generator (`async def` with `yield`) produces values one at a time and is consumed with `async for`.

**Q4. What does `await` actually do?**

**A.** It takes an awaitable (coroutine, Task or Future), runs it, and suspends the current coroutine until it finishes, giving the result or raising its exception. Awaiting a coroutine directly does NOT create concurrency: it runs it to completion before moving on. For concurrency use tasks.

**Q5. What is "coroutine was never awaited"?**

**A.** A `RuntimeWarning` when a coroutine object is garbage-collected without ever being started, usually because you forgot `await`. It is almost always a bug: the work silently did not happen.

**Q. Tricky interview question**

```python
# What will this output?
import asyncio
async def f() -> int:
    return 1
async def main() -> None:
    x = f()
    print(x == 1, type(x).__name__)
    print(await x)
    try:
        await x
    except RuntimeError as e:
        print("RuntimeError:", e)
asyncio.run(main())
```

**A.** `False coroutine`, `1`, `RuntimeError: cannot reuse already awaited coroutine` (verified on 3.13). `x` is a coroutine object, so `x == 1` is False. The first `await x` runs it and gives `1`. A coroutine is like a one-shot generator; after it finishes it cannot be awaited again (a Promise in JS can). The error message text can differ slightly between versions, but the exception type is the same.

## [241. Tasks in asyncio](../../python-notes/08-async-concurrency/241-tasks-in-asyncio.md)

**Q1. What is the difference between `await coro()` and `create_task(coro())`?**

**A.** `await coro()` runs the coroutine to completion before moving on (sequential). `create_task` schedules it to run concurrently and returns a Task right away; you await the Task later to get the result. Without `create_task` (or `gather`), you never get concurrency.

**Q2. When does a created task start running?**

**A.** At the next point where the current coroutine yields to the event loop (any `await` that actually suspends). It does not run during `create_task` itself. (3.12 added `eager_task_factory` as an opt-in for starting immediately.)

**Q3. How does cancellation work?**

**A.** `task.cancel()` schedules a `CancelledError` to be thrown into the task at its current `await`. The task can catch it to clean up, but must re-raise. Awaiting a cancelled task raises `CancelledError`; `task.cancelled()` tells you. Cancellation is a request, not a kill: code that never awaits cannot be cancelled.

**Q4. Why use `TaskGroup` instead of `gather`?**

**A.** `TaskGroup` (3.11+) gives structured concurrency: if one child fails, the rest are cancelled automatically, the `async with` block waits for all children, and errors arrive together as an `ExceptionGroup` (handled with `except*`). No task can leak out of the block.

**Q5. What is the difference between a Task and a Future?**

**A.** A Future is a low-level placeholder for a result that will be set later. A Task is a subclass that drives a coroutine and sets its own result. Application code uses Tasks; Futures appear mostly in library code and `run_in_executor`.

**Q. Tricky interview question**

```python
# What will this output?
import asyncio
async def job(n: int) -> None:
    print("start", n)
    await asyncio.sleep(0)
    print("end", n)
async def main() -> None:
    t = asyncio.create_task(job(1))
    print("created")
    await job(2)
    print("awaited 2")
    await t
asyncio.run(main())
```

**A.** `created`, `start 2`, `start 1`, `end 2`, `awaited 2`, `end 1` (verified on 3.13). `create_task` only schedules task 1; it does not start running until `main` yields. `await job(2)` runs job 2 inline, printing `start 2`. When job 2 hits `await asyncio.sleep(0)` it yields to the loop, so task 1 gets its first step (`start 1`). Then job 2 resumes (`end 2`), `main` continues (`awaited 2`), and finally `await t` lets task 1 finish (`end 1`).

## [242. asyncio.gather()](../../python-notes/08-async-concurrency/242-asyncio-gather.md)

**Q1. How is `gather` different from calling `create_task` several times?**

**A.** `gather` creates the tasks, waits for all of them and returns the ordered list of results in one call. With `create_task` you manage the tasks and awaits yourself. Internally `gather` uses tasks, so behaviour is concurrent in both.

**Q2. What happens to the other tasks when one raises in `gather`?**

**A.** With the default `return_exceptions=False`, the first exception is raised to the awaiter but the other tasks are not cancelled: they continue in the background and their results/errors are ignored (later errors may only produce log warnings). For all-or-nothing semantics use `asyncio.TaskGroup` (3.11+), which cancels the siblings.

**Q3. When do I use `return_exceptions=True`?**

**A.** When partial success is acceptable: batch jobs, fan-out to optional services, cleanup of many resources. Then loop over the results and check `isinstance(r, Exception)`. Note that `CancelledError` of the outer gather still propagates.

**Q4. Does `gather` run things in parallel?**

**A.** It runs them concurrently on one thread: when one awaits I/O, another runs. CPU-bound coroutines do not speed up. For real parallelism put CPU work in a process pool and gather the `run_in_executor` futures.

**Q5. Does the order of arguments matter?**

**A.** It decides the order of the returned list and the order the tasks are scheduled, but not completion time. The completion order is shown by `as_completed` or `asyncio.wait`.

**Q. Tricky interview question**

```python
# What will this output?
import asyncio
async def ok(n: int, d: float) -> int:
    await asyncio.sleep(d)
    return n
async def bad() -> int:
    raise KeyError("k")
async def main() -> None:
    print(await asyncio.gather(ok(1, 0.05), ok(2, 0.01)))
    print(await asyncio.gather(ok(1, 0.01), bad(), return_exceptions=True))
    g = asyncio.gather(ok(1, 0.01), bad())
    try:
        await g
    except KeyError as e:
        print("KeyError", e)
    print(await asyncio.gather())
asyncio.run(main())
```

**A.** `[1, 2]`, then `[1, KeyError('k')]`, then `KeyError 'k'`, then `[]` (verified on 3.13). The first result is `[1, 2]` even though task 2 finished first, because order follows the arguments. With `return_exceptions=True` the error is returned as a value inside the list. Without it, the first exception is raised from `await g`. Calling `gather()` with no arguments is allowed and gives an empty list immediately.

## [243. asyncio.wait()](../../python-notes/08-async-concurrency/243-asyncio-wait.md)

**Q1. `gather` vs `wait`, which one when?**

**A.** `gather` when you need all results in order (and a simple error model). `wait` when you need control: first completed, first exception, a timeout without exception, or the done/pending sets. `wait` never raises task errors and never cancels.

**Q2. What are the three `return_when` values?**

**A.** `ALL_COMPLETED` (default): return when all finish. `FIRST_COMPLETED`: return when any finishes (success, error or cancel). `FIRST_EXCEPTION`: return when any task raises, or when all finish if none raises.

**Q3. What happens on timeout?**

**A.** `wait` returns normally with whatever was finished in `done`, and the rest in `pending`. Nothing is cancelled and no `TimeoutError` is raised. That is different from `asyncio.wait_for` (3.11+: `asyncio.timeout()`), which cancels the awaited work and raises `TimeoutError`.

**Q4. How is `as_completed` different?**

**A.** `as_completed(tasks)` yields awaitables in the order they finish, so you can process each result right away. `wait(FIRST_COMPLETED)` in a loop does the same but gives you the sets and more control. In 3.13 `as_completed` also works as an async iterator (`async for fut in as_completed(...)`).

**Q5. How do you get the "first successful" result?**

**A.** Loop on `wait(pending, return_when=FIRST_COMPLETED)`: for each finished task, return `t.result()` if `t.exception()` is None; otherwise continue with the remaining `pending`. Finally, cancel the leftover tasks, as in the advanced example.

**Q. Tricky interview question**

```python
# What will this output?
import asyncio
async def ok() -> int:
    return 1
async def main() -> None:
    try:
        await asyncio.wait([ok()])
    except TypeError as e:
        print("TypeError:", e)
    t = asyncio.create_task(ok())
    done, pending = await asyncio.wait([t])
    print(len(done), len(pending))
asyncio.run(main())
```

**A.** `TypeError: Passing coroutines is forbidden, use tasks explicitly.` and then `1 0` (verified on 3.13). Python also prints a `RuntimeWarning: coroutine 'ok' was never awaited` to stderr for the rejected coroutine. In Python 3.10 and earlier, passing coroutines only gave a DeprecationWarning and they were wrapped into tasks automatically, which is why old tutorials still show it. Since 3.11 you must pass Tasks.

## [244. asyncio.create_task()](../../python-notes/08-async-concurrency/244-asyncio-create-task.md)

**Q1. What is the difference between `create_task`, `ensure_future` and `loop.create_task`?**

**A.** `asyncio.create_task(coro)` is the modern, recommended API (3.7+): it uses the running loop and accepts only coroutines. `ensure_future` accepts coroutines, futures and awaitables and is mostly for library code. `loop.create_task` is the lower-level method on a specific loop object.

**Q2. When does the task actually start?**

**A.** Not inside `create_task`. It starts on the next iteration of the loop, when the caller reaches an `await` that suspends. Python 3.12 added an opt-in "eager task factory" (`loop.set_task_factory(asyncio.eager_task_factory)`) that runs the first step immediately until the first real suspension.

**Q3. Why can a task disappear if I do not keep a reference?**

**A.** The event loop keeps only weak references to tasks (to avoid memory leaks). A task that is not referenced elsewhere can be garbage-collected while it is waiting. The documentation tells you to keep a reference, typically in a set with `add_done_callback(set.discard)`.

**Q4. What happens if a background task raises and nobody awaits it?**

**A.** The exception is stored in the task. When the task object is garbage-collected, asyncio logs "Task exception was never retrieved" (or calls the loop's exception handler). To handle it, await the task, call `task.exception()` in a done callback, or use a `TaskGroup`.

**Q5. What is `name=` for and how are contexts handled?**

**A.** `name` shows up in `repr(task)`, logs and debugging tools, so give meaningful names. Each task gets a copy of the current `contextvars` context, so request-scoped values (such as a request id) are visible inside the task, and changes inside the task do not leak back to the creator.

**Q. Tricky interview question**

```python
# What will this output?
import asyncio
async def job() -> None:
    await asyncio.sleep(0.1)
    print("job ran")
async def main() -> None:
    asyncio.create_task(job())
    await asyncio.sleep(0.01)
    print("main done")
asyncio.run(main())
print("end of script")
```

**A.** `main done`, `end of script` (verified on 3.13). `job ran` never prints. `main` returns after 0.01 s, while the task needs 0.1 s. When `asyncio.run` finishes `main`, it cancels all remaining tasks before closing the loop, so the task is cancelled during its `sleep`. The lesson: a task you create is not awaited automatically. Also, in an even shorter case (no `await` in `main`), such a task might get one loop step before cancellation, so do not rely on the timing; always await or track your tasks.

## [245. asyncio Queue](../../python-notes/08-async-concurrency/245-asyncio-queue.md)

**Q1. Why use a queue rather than calling the worker function directly?**

**A.** A queue decouples producers from consumers, lets you control how many workers run, smooths bursts, and provides back-pressure through `maxsize`. Direct calls or one task per request give no limit and the producer pays the cost of slow consumers.

**Q2. What is the difference between `get()` and `get_nowait()`?**

**A.** `await q.get()` waits until an item exists. `get_nowait()` returns at once or raises `QueueEmpty`. Same for `put()` (waits when full) and `put_nowait()` (raises `QueueFull`). Use the `_nowait` versions in request handlers that must not block.

**Q3. How do you stop consumers cleanly?**

**A.** Options: (1) `await q.join()` then cancel the worker tasks; (2) put one sentinel (`None`) per worker; (3) on Python 3.13+, `q.shutdown()` makes further `put` raise `QueueShutDown` and `get` raise it once the queue is empty (`shutdown(immediate=True)` drops queued items too). Always handle `CancelledError` and `finally: task_done()`.

**Q4. `asyncio.Queue` vs `queue.Queue` vs `multiprocessing.Queue`?**

**A.** `asyncio.Queue`: coroutines in one loop, awaitable methods, not thread-safe. `queue.Queue`: threads, blocking methods, thread-safe. `multiprocessing.Queue`: processes, pickles items. Mixing them up (for example `await queue.Queue().get()`) is a classic bug.

**Q5. Which priority does `PriorityQueue` use for ties?**

**A.** Items are compared directly; tuples compare element by element, so equal priorities compare the next element and may even raise `TypeError` if it is not comparable. Insert `(priority, counter, item)` with an `itertools.count()` for stable FIFO order within a priority.

**Q. Tricky interview question**

```python
# What will this output?
import asyncio
async def main() -> None:
    q: asyncio.Queue[int] = asyncio.Queue()
    q.put_nowait(1)
    await q.get()
    try:
        await asyncio.wait_for(q.join(), timeout=0.1)
    except TimeoutError:
        print("join hangs: task_done() was never called")
    q.task_done()
    await asyncio.wait_for(q.join(), timeout=0.1)
    print("join finished")
    try:
        q.task_done()
    except ValueError as e:
        print("ValueError:", e)
asyncio.run(main())
```

**A.** `join hangs: task_done() was never called`, `join finished`, `ValueError: task_done() called too many times` (verified on 3.13). The queue keeps a counter of unfinished items: `put` adds one and only `task_done()` removes one; `get()` does NOT. `join()` waits for the counter to reach 0, so after `get()` alone it hangs, and the timeout fires. After one `task_done()` it finishes. A second `task_done()` goes below zero, which raises `ValueError`.

## [246. Semaphore in asyncio](../../python-notes/08-async-concurrency/246-semaphore-in-asyncio.md)

**Q1. What is the difference between Lock and Semaphore?**

**A.** A `Lock` allows exactly one holder at a time (mutual exclusion). A `Semaphore(n)` allows up to n holders. `Semaphore(1)` behaves like a lock but without ownership: any task can release it. Use Lock to protect shared data, Semaphore to limit concurrency or a pool of resources.

**Q2. How does a semaphore differ from `gather` in controlling concurrency?**

**A.** `gather` has no limit: it starts everything it is given. A semaphore inside each coroutine makes the extra ones wait for a slot, so `gather` plus a semaphore gives "run all, but only N at a time". An alternative is a fixed number of worker tasks reading from an `asyncio.Queue`.

**Q3. What does `BoundedSemaphore` add?**

**A.** It raises `ValueError("BoundedSemaphore released too many times")` if you release more than you acquired, which exposes logic bugs. A plain `Semaphore` just increases its counter, silently allowing more concurrency than you intended.

**Q4. Is waiting for a semaphore fair?**

**A.** Waiters are woken in FIFO order, so the first to wait is the first to get the slot. Cancelling a waiting task removes it from the line without losing a slot, so timeouts such as `asyncio.wait_for(sem.acquire(), 1)` are safe.

**Q5. Does a semaphore make CPU-bound work parallel?**

**A.** No. It only limits how many coroutines are inside a section; it does not add threads or processes. The event loop still runs one coroutine at a time. It is a tool for protecting I/O resources, not for CPU speed.

**Q. Tricky interview question**

```python
# What will this output?
import asyncio
async def main() -> None:
    s = asyncio.Semaphore(1)
    s.release()
    s.release()
    await s.acquire()
    await s.acquire()
    print("two acquires worked, locked:", s.locked())
    await s.acquire()
    print("third acquire worked, locked:", s.locked())
asyncio.run(main())
```

**A.** `two acquires worked, locked: False`, then `third acquire worked, locked: True` (verified on 3.13). A plain `Semaphore(1)` starts with value 1, and each unmatched `release()` increases the counter, so after two releases it has 3 slots. Two acquires leave 1 slot (`locked()` is False); the third takes the last one. With `BoundedSemaphore(1)` the first extra `release()` would raise `ValueError`. That is why `BoundedSemaphore` is the safer default when you manage release by hand.

## [247. aiohttp — Async HTTP](../../python-notes/08-async-concurrency/247-aiohttp-async-http.md)

**Q1. Why use aiohttp instead of requests in async code?**

**A.** `requests` blocks the thread, which blocks the event loop and freezes all other coroutines. `aiohttp` awaits network I/O, so the loop keeps serving others.

**Q2. What does `ClientSession` do?**

**A.** It holds a connection pool, cookies and default headers/timeouts. Reusing one session keeps TCP/TLS connections alive (keep-alive), which is much faster than a new connection per request.

**Q3. How do you limit concurrency to avoid hammering a server?**

**A.** Use `asyncio.Semaphore(n)` around each request, or `aiohttp.TCPConnector(limit=n)` (default limit is 100 connections, `limit_per_host` default is unlimited).

**Q4. aiohttp vs httpx?**

**A.** httpx has both sync and async APIs, HTTP/2 support and a `requests`-like API, plus easy testing with ASGI transports. aiohttp is async-only, also gives a server and WebSocket support, and is very mature and fast. For FastAPI projects httpx is common; for crawlers aiohttp is common.

**Q5. How do you set a timeout?**

**A.** `ClientSession(timeout=ClientTimeout(total=10, connect=3))`, or per request with `timeout=`. Default total timeout is 5 minutes, which is too long for most APIs.

**Q. Tricky interview question**

```python
# What does this print? Is it concurrent?
import asyncio, aiohttp

async def get(s: aiohttp.ClientSession, u: str) -> int:
    async with s.get(u) as r:
        return r.status

async def main() -> None:
    async with aiohttp.ClientSession() as s:
        for u in ["http://x/1", "http://x/2", "http://x/3"]:
            print(await get(s, u))
```

**A.** It is NOT concurrent. `await` inside a plain `for` loop waits for each call to finish before starting the next, so three 200 ms calls take 600 ms. `async` does not mean parallel by itself. Use `await asyncio.gather(*(get(s, u) for u in urls))` (or `asyncio.TaskGroup`) to start all three together.

## [248. asyncpg — Async PostgreSQL](../../python-notes/08-async-concurrency/248-asyncpg-async-postgresql.md)

**Q1. Why is asyncpg faster than psycopg2/SQLAlchemy+psycopg2?**

**A.** It implements the PostgreSQL binary protocol directly in Cython, avoids libpq, and decodes values straight into Python types. It is typically several times faster in benchmarks. It is also natively async.

**Q2. What does `fetch`, `fetchrow`, `fetchval`, `execute` return?**

**A.** `fetch` -> list of Records; `fetchrow` -> one Record or `None`; `fetchval` -> first column of first row; `execute` -> status string like `'INSERT 0 1'`.

**Q3. How big should the pool be?**

**A.** Start small (10-20 per process). Postgres has a hard `max_connections` (default 100), and total = pool size x number of app processes. Use PgBouncer when you have many workers.

**Q4. What is the difference between asyncpg and SQLAlchemy async?**

**A.** asyncpg is a raw driver (you write SQL). SQLAlchemy async (`create_async_engine("postgresql+asyncpg://...")`) adds ORM and query building and can use asyncpg underneath.

**Q5. How do you handle `jsonb` columns?**

**A.** By default asyncpg returns `jsonb` as a string. Register a codec with `conn.set_type_codec("jsonb", encoder=json.dumps, decoder=json.loads, schema="pg_catalog")` (or use the `init=` callback of the pool).

**Q. Tricky interview question**

```python
# Does the INSERT survive? What is printed?
async def f(pool: asyncpg.Pool) -> None:
    async with pool.acquire() as conn:
        try:
            async with conn.transaction():
                await conn.execute("INSERT INTO t VALUES (1)")
                raise RuntimeError("oops")
        except RuntimeError:
            print("caught")
        print(await conn.fetchval("SELECT count(*) FROM t WHERE id = 1"))
```

**A.** It prints `caught`, then `0`. The exception leaves the `async with conn.transaction()` block, so asyncpg issues ROLLBACK before the exception reaches your `except`. The row was never committed. (Without the transaction block, asyncpg runs each `execute` in autocommit mode and the row WOULD stay.)

## [249. motor — Async MongoDB](../../python-notes/08-async-concurrency/249-motor-async-mongodb.md)

**Q1. Is Motor truly async?**

**A.** Motor 3.x runs the PyMongo driver in a thread pool and exposes awaitable wrappers (this is why it is thread-pool bounded). The new PyMongo `AsyncMongoClient` is natively async (no thread pool). For most apps both are fine.

**Q2. How do you fetch many documents?**

**A.** `async for d in col.find(q)` streams one by one (good for large results), or `await col.find(q).to_list(length=n)` loads up to n into memory.

**Q3. How do you do pagination?**

**A.** `skip(n).limit(m)` is simple but slow for large skips. Better: range pagination on an indexed field, e.g. `find({"_id": {"$gt": last_id}}).sort("_id", 1).limit(m)`.

**Q4. How do you run a transaction?**

**A.** `async with await client.start_session() as s: async with s.start_transaction(): await col.insert_one(doc, session=s)`. Transactions need a replica set (not a standalone mongod).

**Q5. Motor or Beanie/ODM?**

**A.** Motor is the low-level driver. Beanie is an ODM built on top of Motor using Pydantic models. Use Motor for control, Beanie for less boilerplate.

**Q. Tricky interview question**

```python
# What happens? (no mongod is running at this port)
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

async def main() -> None:
    client = AsyncIOMotorClient("mongodb://127.0.0.1:1")   # line A
    print("client created")                                # line B
    await client.demo.users.find_one({})                   # line C

asyncio.run(main())
```

**A.** Line B prints `client created`, because creating the client is lazy: it does not connect. The error appears at line C when the first real operation runs, after `serverSelectionTimeoutMS` (default 30 seconds!) it raises `ServerSelectionTimeoutError`. In production set a small `serverSelectionTimeoutMS` so failures show up quickly.

## [250. Concurrent.futures Module](../../python-notes/08-async-concurrency/250-concurrent-futures-module.md)

**Q1. ThreadPoolExecutor vs ProcessPoolExecutor?**

**A.** Threads share memory and are cheap, good for I/O-bound tasks (the GIL is released while waiting). Processes have separate memory and GIL, so they give real CPU parallelism, but arguments and results must be picklable and start-up cost is higher.

**Q2. What is a Future?**

**A.** A handle for a result that is not ready yet. Methods: `result(timeout)`, `exception()`, `done()`, `cancel()`, `add_done_callback(fn)`. A running job cannot be cancelled, only pending ones.

**Q3. What is the default `max_workers`?**

**A.** For threads: `min(32, cpu_count + 4)` (since 3.8). For processes: `cpu_count`. From Python 3.13 the count comes from `os.process_cpu_count()` (CPUs this process may use) instead of `os.cpu_count()`. Set it explicitly in production.

**Q4. `map` vs `submit`?**

**A.** `map` is simple, returns results in order, and raises the first exception when iterating. `submit` gives you a Future per job for finer control (as_completed, callbacks, per-job error handling).

**Q5. What happens when the `with` block ends?**

**A.** `shutdown(wait=True)` is called: no new jobs, and it waits for all submitted jobs. Use `shutdown(wait=False, cancel_futures=True)` (3.9+) to drop queued jobs.

**Q. Tricky interview question**

```python
# What is printed? (assume each call takes a different time)
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

def work(n: int) -> int:
    time.sleep(3 - n)          # work(0) takes 3s, work(2) takes 1s
    return n

with ThreadPoolExecutor(3) as ex:
    print(list(ex.map(work, [0, 1, 2])))
    futs = [ex.submit(work, n) for n in [0, 1, 2]]
    print([f.result() for f in as_completed(futs)])
```

**A.** First line: `[0, 1, 2]`. `map` always returns results in INPUT order, even though work(2) finishes first. Second line: `[2, 1, 0]`. `as_completed` yields futures in the order they FINISH, so the fastest job (n=2, 1 second) comes first. If you need input order, use `map` or keep a list of futures; if you want to react to the quickest result, use `as_completed`.

## [251. asyncio vs Threading vs Multiprocessing](../../python-notes/08-async-concurrency/251-asyncio-vs-threading-vs-multiprocessing.md)

**Q1. What is the GIL and why does it matter here?**

**A.** The Global Interpreter Lock lets only one thread execute Python bytecode at a time in a process. Threads therefore cannot speed up CPU-bound pure Python. It is released during I/O and by many C extensions (NumPy), so threads do help I/O. Processes each have their own GIL.

**Q2. When would you pick threads over asyncio for I/O?**

**A.** When the library is blocking and has no async version (boto3, older DB drivers, requests), or when you want a quick change without rewriting code in `async/await`.

**Q3. What are the costs of multiprocessing?**

**A.** Process start-up time, higher memory, and data must be pickled between processes (large objects are slow to send). Shared state needs `multiprocessing.Manager`, `shared_memory` or queues.

**Q4. Can asyncio use multiple cores?**

**A.** Not by itself: one loop = one thread = one core. Run several worker processes (`uvicorn --workers 4`, gunicorn) or offload CPU to a process pool.

**Q5. Is Python 3.13 free-threading a replacement for multiprocessing?**

**A.** Python 3.13 adds an experimental free-threaded build (PEP 703) where threads can run in parallel. It is optional and not the default; many C extensions are still being adapted, so multiprocessing remains the safe choice for CPU parallelism today.

**Q. Tricky interview question**

```python
# Is this concurrent? How long does it take?
import asyncio, time

async def main() -> None:
    t = time.perf_counter()
    await asyncio.gather(
        asyncio.sleep(1),
        asyncio.to_thread(time.sleep, 1),
        asyncio.sleep(1),
    )
    print(round(time.perf_counter() - t))

asyncio.run(main())
```

**A.** It prints `1`. All three run concurrently: two coroutines yield to the loop while sleeping, and the blocking `time.sleep(1)` runs in a worker thread via `asyncio.to_thread`, so the loop is not blocked. If you wrote `time.sleep(1)` directly inside a coroutine, the total would be about 2 seconds (the other sleeps would start late, and the loop would freeze for one second).

## [252. When to Use Each Approach](../../python-notes/08-async-concurrency/252-when-to-use-each-approach.md)

**Q1. Which approach for 1,000 concurrent HTTP calls?**

**A.** `asyncio` with `httpx.AsyncClient` (and a `Semaphore` to limit concurrency). 1,000 threads would cost GBs of stack memory; coroutines cost KBs.

**Q2. Which approach for resizing 10,000 images?**

**A.** `ProcessPoolExecutor`. It is CPU-bound, so each process gets its own GIL and uses a separate core. Pillow/numpy may release the GIL, but processes are the safe default.

**Q3. Why does the GIL not hurt I/O-bound threads?**

**A.** A thread releases the GIL while waiting for I/O (socket read, `sleep`, file read), so other threads can run during that time. The GIL only hurts when threads compete for CPU.

**Q4. How do you call blocking code from async code?**

**A.** `await asyncio.to_thread(func, *args)` (3.9+) or `loop.run_in_executor(None, func, *args)`. For CPU work pass a `ProcessPoolExecutor` as the first argument of `run_in_executor`.

**Q5. What changes in Python 3.13?**

**A.** An experimental free-threaded build (`python3.13t`, PEP 703) can disable the GIL, so threads may run Python code on many cores. It is not the default and many C extensions are not yet ready, so the three-way choice still applies in production.

**Q. Tricky interview question**

```python
# How long will this take, and why?
import asyncio, time

async def work(n: int) -> int:
    time.sleep(0.1)                  # NOTE: time.sleep, not asyncio.sleep
    return n

async def main() -> None:
    start = time.perf_counter()
    await asyncio.gather(work(1), work(2), work(3))
    print(round(time.perf_counter() - start, 1))

asyncio.run(main())

# Output:
# 0.3
```

**A.** About `0.3` seconds, not `0.1`. `gather` schedules three coroutines, but each one calls the blocking `time.sleep` without ever hitting an `await` that yields control, so the event loop can only run them one after another. Concurrency in asyncio only happens at `await` points. Replace it with `await asyncio.sleep(0.1)` to get `0.1`.

## [253. uvloop — Fast Event Loop](../../python-notes/08-async-concurrency/253-uvloop-fast-event-loop.md)

**Q1. What is uvloop?**

**A.** A fast drop-in event loop for asyncio built on libuv and Cython. It implements the `asyncio.AbstractEventLoop` interface, so existing code runs unchanged.

**Q2. How much faster is it?**

**A.** Its authors reported about 2 to 4 times faster than the default loop on echo-server benchmarks. Real apps see less because DB and business logic dominate. Always benchmark your own workload.

**Q3. How do you enable it with Uvicorn / FastAPI?**

**A.** Install `uvicorn[standard]` (it brings uvloop) and run `uvicorn main:app`. Or pass `--loop uvloop` explicitly. Gunicorn deployments use `-k uvicorn.workers.UvicornWorker` (or the `uvicorn-worker` package in newer setups).

**Q4. Which platforms support uvloop?**

**A.** Linux and macOS. It does not support Windows, so developers on Windows use the default loop locally.

**Q5. Why is `set_event_loop_policy` discouraged now?**

**A.** Python 3.14 deprecates the event-loop policy system; `asyncio.run(..., loop_factory=...)` (3.12+) and `uvloop.run()` are the supported, explicit ways.

**Q. Tricky interview question**

```python
# Does this change behaviour when uvloop is enabled? What does it print?
import asyncio, uvloop

async def main() -> None:
    results = await asyncio.gather(*(asyncio.sleep(0.01, i) for i in range(3)))
    print(results)

uvloop.run(main())
asyncio.run(main())

# Output:
# [0, 1, 2]
# [0, 1, 2]
```

**A.** Both print `[0, 1, 2]`. uvloop implements the same asyncio API contract, so program behaviour (ordering of `gather` results, cancellation, exceptions) is identical. Only speed and low-level details change. Code that touches loop internals (private attributes, `loop._selector`) or relies on `ProactorEventLoop` features can break.

## [254. Async Context Managers](../../python-notes/08-async-concurrency/254-async-context-managers.md)

**Q1. Difference between `with` and `async with`?**

**A.** `with` calls `__enter__` / `__exit__` (synchronous). `async with` calls `await __aenter__()` and `await __aexit__()`, so setup and cleanup can do network I/O without blocking.

**Q2. What are the arguments of `__aexit__`?**

**A.** `(exc_type, exc_value, traceback)`; all `None` when no exception. Return a truthy value to suppress the exception.

**Q3. How do you create one quickly?**

**A.** Use `@contextlib.asynccontextmanager` on an async generator function: code before `yield` is setup, after `yield` is cleanup, and wrap `yield` in `try/finally`.

**Q4. Can I combine several in one statement?**

**A.** Yes: `async with a() as x, b() as y:` (parentheses allowed in 3.10+). For a dynamic number use `contextlib.AsyncExitStack`.

**Q5. Name built-in async context managers.**

**A.** `asyncio.Lock`, `asyncio.Semaphore`, `asyncio.timeout()` (3.11+), `asyncio.TaskGroup` (3.11+), `aiohttp.ClientSession`, `asyncpg` `pool.acquire()` and `conn.transaction()`, and `httpx.AsyncClient`.

**Q. Tricky interview question**

```python
# What is printed?
import asyncio

class Quiet:
    async def __aenter__(self) -> "Quiet":
        return self
    async def __aexit__(self, et, ev, tb) -> bool:
        print("exit sees", et.__name__ if et else None)
        return True

async def main() -> None:
    async with Quiet():
        raise ValueError("lost?")
        print("never")
    print("after")

asyncio.run(main())
```

**A.** `exit sees ValueError` then `after`. The ValueError reaches `__aexit__`, which returns `True`, so Python suppresses it. The code after the `raise` inside the block (`print("never")`) is skipped, but execution continues after the `async with` block. No traceback is shown at all. This is why a context manager that returns `True` can hide real bugs.

## [255. Async Generators](../../python-notes/08-async-concurrency/255-async-generators.md)

**Q1. What makes a function an async generator?**

**A.** It is defined with `async def` and contains `yield`. Calling it returns an `async_generator` object (without running the body).

**Q2. Async generator vs returning a list from a coroutine?**

**A.** A list requires all items to be ready first (memory heavy, slow first byte). An async generator yields lazily, so memory is constant and the consumer starts working at once.

**Q3. How do `asend`, `athrow` and `aclose` work?**

**A.** They mirror generator `send/throw/close`: `asend(v)` resumes the generator and the `yield` expression evaluates to `v`; `athrow(exc)` raises inside; `aclose()` raises `GeneratorExit` at the paused `yield` so `finally` blocks run.

**Q4. Why use `contextlib.aclosing`?**

**A.** When you `break` out of `async for`, the generator is not closed immediately; cleanup is deferred to the event loop's asyncgen hooks. `aclosing` guarantees deterministic cleanup.

**Q5. Can an async generator be used with `asyncio.gather`?**

**A.** Not directly, since it is not awaitable. Wrap consumption in a coroutine (e.g. `async def collect(g): return [x async for x in g]`) and gather those.

**Q. Tricky interview question**

```python
# What is printed?
import asyncio

async def gen():
    yield 1
    yield 2

async def main() -> None:
    g = gen()
    print(type(g).__name__)
    print(await anext(g), await anext(g))
    try:
        await anext(g)
    except StopAsyncIteration:
        print("exhausted")
    g2 = gen()
    print([x async for x in g2], [x async for x in g2])

asyncio.run(main())
```

**A.** `async_generator`, then `1 2`, then `exhausted`, then `[1, 2] []`. Calling `gen()` returns an async generator object (no code runs yet). `anext` pulls one value at a time; after the last `yield` the next call raises `StopAsyncIteration`. An async generator is a one-shot iterator: the second comprehension over the same `g2` gets an empty list because it is already exhausted. Create a new generator by calling `gen()` again.

## [256. Async Iterators](../../python-notes/08-async-concurrency/256-async-iterators.md)

**Q1. Async iterable vs async iterator?**

**A.** An async iterable has `__aiter__`. An async iterator has both `__aiter__` and `__anext__` (and `__aiter__` returns self). `async for` needs an iterable; it calls `__aiter__` to get the iterator.

**Q2. Async generator vs class-based async iterator?**

**A.** A generator is shorter and handles state automatically. A class is better when you need extra methods, public attributes, restart logic or async context-manager support. Both work with `async for`.

**Q3. What do `aiter()` and `anext()` do?**

**A.** `aiter(x)` = `x.__aiter__()`; `anext(it)` = `await it.__anext__()`; `anext(it, default)` returns the default instead of raising `StopAsyncIteration`. Both were added in Python 3.10.

**Q4. How can you run many async iterators at once?**

**A.** Drain each in its own coroutine and `asyncio.gather` them, or merge into one with a queue. For example use `asyncio.TaskGroup` with one task per iterator.

**Q5. How do you stop an async iterator early?**

**A.** `break` out of the loop; if the class owns resources, give it an `aclose()` method (like async generators) and use `async with` or `contextlib.aclosing` for cleanup.

**Q. Tricky interview question**

```python
# What happens?
import asyncio

class Bad:
    async def __aiter__(self):
        return self
    async def __anext__(self):
        raise StopAsyncIteration

async def main() -> None:
    async for _ in Bad():
        pass

asyncio.run(main())
```

**A.** `TypeError: 'async for' received an object from __aiter__ that does not implement __anext__: coroutine` (plus a RuntimeWarning "coroutine 'Bad.__aiter__' was never awaited"). Because `__aiter__` was declared `async def`, calling it returns a coroutine object, not the iterator. Since Python 3.7 `__aiter__` must be a normal function; only `__anext__` is async. Fix by removing `async` from `__aiter__`.

## [257. anyio Library](../../python-notes/08-async-concurrency/257-anyio-library.md)

**Q1. What is structured concurrency?**

**A.** A rule that child tasks cannot outlive the block that created them. The parent waits for all children, errors propagate upward, and cancellation flows downward. It removes orphan tasks and lost exceptions.

**Q2. `anyio` vs `asyncio.TaskGroup`?**

**A.** `asyncio.TaskGroup` (3.11+) is the stdlib version for asyncio only. anyio offers the same idea on both asyncio and trio, plus extras (streams, cancel scopes, `to_thread`, async file API, `fail_after`).

**Q3. What is a CancelScope?**

**A.** A region of code that can be cancelled as a unit (by a deadline or by calling `cancel()`). `fail_after` and `move_on_after` are scopes with a deadline: `fail_after` raises `TimeoutError`, `move_on_after` just exits silently.

**Q4. What are memory object streams?**

**A.** In-process channels: `send_stream, receive_stream = create_memory_object_stream[T](max_buffer_size)`. They provide back-pressure when the buffer is full and end when the sender is closed.

**Q5. Why do FastAPI users care about anyio?**

**A.** Starlette/FastAPI run sync endpoints using `anyio.to_thread.run_sync`, whose thread limit (default 40) caps concurrent sync endpoints, and the `@pytest.mark.anyio` plugin is commonly used for async tests.

**Q. Tricky interview question**

```python
# How long does this take, and what is raised?
import anyio

async def bad() -> None:
    raise ValueError("boom")

async def main() -> None:
    async with anyio.create_task_group() as tg:
        tg.start_soon(bad)
        tg.start_soon(anyio.sleep, 5)

anyio.run(main)
```

**A.** It finishes almost instantly (not after 5 seconds) and raises `ExceptionGroup` containing the `ValueError("boom")`. When one child fails, the task group cancels its scope, which cancels the sleeping sibling, and then re-raises the error as an `ExceptionGroup` (anyio 4.x). That is structured concurrency: no child is left running, and no error is lost. With plain `asyncio.gather` the sleep would keep running in the background.

## [258. trio Library Basics](../../python-notes/08-async-concurrency/258-trio-library-basics.md)

**Q1. What is a nursery?**

**A.** A context manager (`open_nursery`) that owns child tasks. It waits for them all on exit; if one fails it cancels the rest and propagates the error.

**Q2. Trio vs asyncio?**

**A.** Trio is simpler and stricter (structured concurrency, consistent cancellation, no fire-and-forget); asyncio has a far bigger ecosystem (aiohttp, asyncpg, FastAPI/uvicorn). Modern asyncio (3.11+) adopted `TaskGroup` and `timeout()`, inspired by trio.

**Q3. Can I run FastAPI on trio?**

**A.** Not as a normal deployment: uvicorn uses asyncio. But anyio-based libraries (Starlette, httpx) can run on trio, and Hypercorn can serve ASGI apps on trio.

**Q4. What is `trio.Cancelled`?**

**A.** An exception injected at the next checkpoint (`await`) when a scope is cancelled. It derives from `BaseException`, so `except Exception` does not catch it. It must not be swallowed.

**Q5. What is a checkpoint?**

**A.** An `await` that lets trio check for cancellation and switch tasks (`trio.sleep(0)`, channel send/receive, I/O). Code with no checkpoint cannot be cancelled and blocks everyone, just like blocking code in asyncio.

**Q. Tricky interview question**

```python
# What is printed, and how long does it take?
import trio

async def main() -> None:
    with trio.move_on_after(1) as scope:
        async with trio.open_nursery() as n:
            n.start_soon(trio.sleep, 10)
            n.start_soon(trio.sleep, 20)
    print(scope.cancelled_caught)

trio.run(main)
```

**A.** It prints `True` after about 1 second. The cancel scope has a 1-second deadline. When it expires, trio cancels everything inside it: the nursery body and both child sleeps. `move_on_after` swallows the cancellation (no exception escapes) and `cancelled_caught` becomes `True`. This composability, where one timeout cleanly cancels a whole tree of tasks, is the main reason people choose trio.

## [259. Async Testing](../../python-notes/08-async-concurrency/259-async-testing.md)

**Q1. Strict vs auto mode in pytest-asyncio?**

**A.** In `strict` (default) only tests marked `@pytest.mark.asyncio` and fixtures from `@pytest_asyncio.fixture` are handled, so it coexists with other async plugins. In `auto` all async tests/fixtures are handled automatically, with no markers.

**Q2. How do you test a FastAPI async endpoint without running a server?**

**A.** `httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")`. Requests go straight into the ASGI app in memory.

**Q3. How do you mock an async function?**

**A.** `unittest.mock.AsyncMock`. `patch()` uses `AsyncMock` automatically when the target is an `async def`. Assert with `assert_awaited_once()` / `assert_awaited_with()`.

**Q4. What is the event loop scope?**

**A.** By default each test gets its own new loop (`function` scope). A session-scoped async fixture (e.g. a DB pool) needs a matching loop scope, e.g. `@pytest.mark.asyncio(loop_scope="session")` and `@pytest_asyncio.fixture(loop_scope="session")` (pytest-asyncio 0.24+).

**Q5. How do you avoid a hanging async test?**

**A.** Wrap awaits in `asyncio.timeout()` (3.11+) / `asyncio.wait_for` / `anyio.fail_after`, or use the `pytest-timeout` plugin.

**Q. Tricky interview question**

```python
# pytest.ini has: asyncio_mode = strict   -- what happens?
import asyncio
import pytest

async def test_unmarked() -> None:
    await asyncio.sleep(0)

@pytest.fixture
async def f() -> int:
    return 1

@pytest.mark.asyncio
async def test_fx(f: int) -> None:
    assert f == 1
```

**A.** Both fail, in different ways (verified with pytest 9 and pytest-asyncio 1.4). `test_unmarked` FAILS with "async def functions are not natively supported", since strict mode only handles tests marked `asyncio`. `test_fx` ERRORS at setup with "requested an async fixture 'f', with no plugin or hook that handled it", because the fixture was declared with plain `@pytest.fixture`. Fix: mark the first test, and use `@pytest_asyncio.fixture` for the second (or switch to `asyncio_mode = auto`, where both would work without markers).

## [260. Performance Comparison](../../python-notes/08-async-concurrency/260-performance-comparison.md)

**Q1. Why are 50 asyncio requests nearly as fast as 1 request?**

**A.** The time is spent waiting on the network, not computing. While one request waits, the event loop starts the others, so all 50 wait together: total ≈ slowest single request.

**Q2. Why are threads slightly slower than asyncio in the benchmark?**

**A.** Each thread costs memory and OS scheduling, and Python switches between threads under the GIL. asyncio switches only at `await` inside one thread, which is much cheaper. At 10,000 connections the gap becomes huge.

**Q3. Why did processes give only ~2.6x on 8 cores?**

**A.** Process start-up, pickling arguments/results and the machine's real core mix (performance vs efficiency cores) limit scaling. Longer jobs scale closer to the core count.

**Q4. How do you benchmark properly?**

**A.** Use `time.perf_counter()` or `timeit`, repeat runs, keep the same workload, test with realistic data, and measure p95/p99 latency in production for services, not only averages.

**Q5. Does async speed up a single request?**

**A.** No. It improves throughput (many requests at once), not the latency of one request. One slow query still takes the same time.

**Q. Tricky interview question**

```python
# Which is faster for 4 CPU-bound jobs? Rank them.
import asyncio
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

def cpu(n: int) -> int:
    return sum(i * i for i in range(n))

async def with_asyncio() -> None:
    await asyncio.gather(*(asyncio.to_thread(cpu, 3_000_000) for _ in range(4)))
```

**A.** Processes are fastest. Sequential, threads and `asyncio.to_thread` come out about equal (measured: 0.57 s, 0.54 s vs 0.27 s for processes with 4 jobs). `asyncio.to_thread` just uses a thread, so the GIL still allows only one thread to run Python bytecode at a time. Async concurrency does not give parallel CPU. For real parallelism: `loop.run_in_executor(ProcessPoolExecutor(), cpu, n)`. (On a free-threaded Python 3.13t build threads could also scale, but that build is experimental.)
