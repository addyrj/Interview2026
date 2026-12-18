# Performance Q&A

## Important scenario Q&A

**Q. A Python optimization works on 100 records but slows down at a million. What do you compare?**

**A.** Profile representative sizes and memory. Check if repeated allocation, conversion or cache overhead grows faster than the original approach.

## [Q276. Measure Function Performance (timeit)](../../py-practice/11-performance/276-measure-function-performance-timeit.md)

**Q.**

Which is faster for squaring numbers 0..999: a `for` loop with `append`, or a list comprehension? Measure it correctly with `timeit` (not with a single `time.time()` call) and report the relative result.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import timeit  # Step 1: stdlib benchmarking tool


def loop_version() -> list[int]:
    out: list[int] = []  # result list
    for i in range(1000):  # plain loop
        out.append(i * i)  # append each square
    return out  # return list


def comp_version() -> list[int]:
    return [i * i for i in range(1000)]  # list comprehension


def best_time(fn, number: int = 2000, repeat: int = 5) -> float:
    runs = timeit.repeat(fn, number=number, repeat=repeat)  # Step 2: several runs
    return min(runs) / number  # Step 3: min of runs, seconds per call


# ============================================
# TEST CASES
# ============================================
assert loop_version() == comp_version()  # same result first - then compare speed
t_loop = best_time(loop_version)  # time the loop
t_comp = best_time(comp_version)  # time the comprehension
print(f"loop: {t_loop * 1e6:.1f} us, comp: {t_comp * 1e6:.1f} us")
# Output varies by machine. Measured on my runs: loop: 35-45 us, comp: 32-38 us
print(f"ratio loop/comp = {t_loop / t_comp:.2f}")  # Varies: ~1.1x on 3.13 (comp usually a bit faster; can flip on a noisy machine)
```

`repeat` runs the batch several times; background noise only ever makes a run slower, so `min` is the best estimate. Dividing by `number` gives per-call time. Always check results are equal before comparing speed.
हिंदी: Noise सिर्फ समय बढ़ाता है, इसलिए min सबसे सही है; और speed से पहले दोनों का result बराबर जाँचें।

## [Q277. Profile with cProfile](../../py-practice/11-performance/277-profile-with-cprofile.md)

**Q.**

`main()` calls `slow_part()` 3 times and `fast_part()` 50 times. Use `cProfile` + `pstats` to find which function is the real bottleneck, and read call counts and cumulative time programmatically.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import cProfile  # Step 1: deterministic profiler
import io  # capture the text report
import pstats  # Step 2: analyse results


def slow_part() -> int:
    return sum(i * i for i in range(200_000))  # heavy work


def fast_part() -> int:
    return sum(range(100))  # light work


def main() -> None:
    for _ in range(3):  # slow function: few calls
        slow_part()  # ...but expensive
    for _ in range(50):  # fast function: many calls
        fast_part()  # ...but cheap


prof = cProfile.Profile()  # Step 3: create profiler
prof.enable()  # start recording
main()  # run the code under test
prof.disable()  # stop recording

stats = pstats.Stats(prof)  # wrap the data
by_name = {k[2]: v for k, v in stats.stats.items()}  # func name -> (cc, nc, tt, ct, callers)

# ============================================
# TEST CASES
# ============================================
print(by_name["slow_part"][1], by_name["fast_part"][1])  # Expected: 3 50   (ncalls)
print(by_name["slow_part"][3] > 100 * by_name["fast_part"][3])  # Expected: True (cumtime dominated by slow_part)
buf = io.StringIO()  # buffer for the printed table
pstats.Stats(prof, stream=buf).sort_stats("cumulative").print_stats(3)  # top 3 by cumtime
print("cumulative" in buf.getvalue())  # Expected: True
# Typical table (times and paths vary): main ~0.09s, slow_part ~0.09s (3 calls), fast_part ~0.00003s (50 calls)
```

The profiler hooks every call/return, so counts are exact and times are per function. `slow_part` has fewer calls but ~1000x more cumulative time, so it is the bottleneck. In 3.13 the generator expression also shows as its own entry (600003 calls total).
हिंदी: कम बार चलने के बावजूद `slow_part` का कुल समय सबसे ज़्यादा है, इसलिए bottleneck वही है।

## [Q278. Memoization with lru_cache](../../py-practice/11-performance/278-memoization-with-lru-cache.md)

**Q.**

Recursive `fib(35)` is painfully slow. Speed it up with `functools.lru_cache`, show the cache statistics, and explain the limits (hashable arguments, memory growth).

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import timeit  # Step 1: to measure the speedup
from functools import lru_cache  # Step 2: the cache decorator


def fib_slow(n: int) -> int:
    return n if n < 2 else fib_slow(n - 1) + fib_slow(n - 2)  # exponential recursion


@lru_cache(maxsize=None)  # Step 3: unlimited cache (3.9+: same as @cache)
def fib_fast(n: int) -> int:
    return n if n < 2 else fib_fast(n - 1) + fib_fast(n - 2)  # each n computed once


# ============================================
# TEST CASES
# ============================================
print(fib_slow(25), fib_fast(25))  # Expected: 75025 75025
print(fib_fast(80))  # Expected: 23416728348467685  (fib_slow(80) would take years)
print(fib_fast.cache_info())  # Expected: CacheInfo(hits=78, misses=81, maxsize=None, currsize=81)
t_slow = timeit.timeit(lambda: fib_slow(25), number=1)  # time slow version once
fib_fast.cache_clear()  # empty cache so the test is fair
t_fast = timeit.timeit(lambda: fib_fast(25), number=1)  # time cached version
print(t_slow / t_fast > 100)  # Expected: True  (measured: ~8 ms vs ~8 us, about 1000x; varies)
```

The first call for each `n` computes and stores the result; later calls are dict lookups. `fib(25)` drops from ~250k calls to 26 computations. `cache_info()` shows hits/misses.
हिंदी: हर `n` एक बार compute होता है और बाद में dict से मिलता है, इसलिए 2^n काम घटकर n रह जाता है।

## [Q279. Generators vs Lists](../../py-practice/11-performance/279-generators-vs-lists.md)

**Q.**

You need the sum of squares of 1,000,000 numbers. Compare a list comprehension with a generator expression in terms of memory and early exit. Which is better and why?

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import sys  # Step 1: for getsizeof
import timeit  # Step 2: for timing

N = 1_000_000  # Step 3: number of items

squares_list = [i * i for i in range(N)]  # Step 4: list comp -> all items built now
squares_gen = (i * i for i in range(N))  # Step 5: generator expr -> nothing computed yet

# ============================================
# TEST CASES
# ============================================
print(sys.getsizeof(squares_list) > 8_000_000)  # Expected: True (list pointer array ~8.4 MB)
print(sys.getsizeof(squares_gen))  # Expected: 200 (constant, independent of N; may differ by build)
print(sum(squares_gen))  # Expected: 333332833333500000

nums = list(range(N))  # data for the early-exit demo
t_gen = timeit.timeit(lambda: any(x == 3 for x in nums), number=100)  # generator stops at 4th item
t_list = timeit.timeit(lambda: any([x == 3 for x in nums]), number=100)  # list builds all 1M first
print(t_gen < t_list)  # Expected: True (timings vary, ordering is stable)
```

`sys.getsizeof` of a generator only measures the generator object (frame + state), not data, so it stays tiny. With `any()` the generator stops at the first match, while the list comprehension must finish first.
हिंदी: Generator lazy है — जितना चाहिए उतना ही compute करता है, और जल्दी रुक सकता है।

## [Q280. __slots__ for Memory](../../py-practice/11-performance/280-slots-for-memory.md)

**Q.**

You create 100,000 small `Point` objects. How can `__slots__` reduce memory, and what do you give up?

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import sys  # for getsizeof
import tracemalloc  # to measure real allocations


class PointDict:  # regular class -> has __dict__
    def __init__(self, x: int, y: int) -> None:
        self.x = x  # stored in instance __dict__
        self.y = y  # stored in instance __dict__


class PointSlots:  # slotted class
    __slots__ = ("x", "y")  # Step 1: declare fixed attributes

    def __init__(self, x: int, y: int) -> None:
        self.x = x  # stored in a slot
        self.y = y  # stored in a slot


def measure(cls: type) -> int:  # Step 2: bytes allocated for 100k instances
    tracemalloc.start()  # begin tracing
    objs = [cls(1, 2) for _ in range(100_000)]  # create objects (kept alive)
    current, _peak = tracemalloc.get_traced_memory()  # current traced bytes
    tracemalloc.stop()  # stop tracing
    return current // 1000 if objs else 0  # KB


# ============================================
# TEST CASES
# ============================================
d, s = PointDict(1, 2), PointSlots(1, 2)  # one of each
print(sys.getsizeof(d) + sys.getsizeof(d.__dict__))  # Expected: 344 (object + dict; may differ by build)
print(sys.getsizeof(s))  # Expected: 48
print(hasattr(s, "__dict__"))  # Expected: False
print(measure(PointDict), measure(PointSlots))  # Expected: ~9604 ~5600 (KB; varies) -> slots smaller
try:
    s.z = 3  # adding an unlisted attribute
except AttributeError as e:  # slots forbid it
    print(type(e).__name__)  # Expected: AttributeError
```

Without `__dict__` each instance is just a fixed-size struct holding pointers to values. The saving is per object, so it matters for millions of instances. Trade-off: no dynamic attributes, no weakrefs unless `__weakref__` is listed.
हिंदी: Fixed slots = छोटा object, पर dynamic attribute या weakref नहीं मिलेगा।

## [Q281. list vs deque vs set Lookups](../../py-practice/11-performance/281-list-vs-deque-vs-set-lookups.md)

**Q.**

You must check `x in container` many times on 10,000 items. Compare `list`, `deque` and `set`. Which is fastest for membership, and when is `deque` the right choice instead of `list`?

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import timeit                                   # Step 1: timing helper from stdlib
from collections import deque                   # Step 2: double-ended queue

N = 10_000                                      # Step 3: container size
data_list = list(range(N))                      # list of 0..9999
data_deque = deque(data_list)                   # same items in a deque
data_set = set(data_list)                       # same items in a set
target = N - 1                                  # worst case for scans: last element

def bench(container) -> float:                  # time 1000 membership checks
    return timeit.timeit(lambda: target in container, number=1000)  # run and return seconds

t_list = bench(data_list)                       # O(n) scan
t_deque = bench(data_deque)                     # O(n) scan (a bit slower than list)
t_set = bench(data_set)                         # O(1) hash lookup

# ============================================
# TEST CASES
# ============================================
print(t_set < t_list)                           # Expected: True
print(t_set < t_deque)                          # Expected: True
print(t_list / t_set > 100)                     # Expected: True  (measured ~1000x; timings vary by machine)
```

A set stores items in a hash table, so `in` jumps straight to a bucket; list and deque compare element by element. Measured here: list ~0.04s, deque ~0.06s, set ~0.00004s for 1000 checks.
हिंदी: Set hash से सीधे item ढूँढता है, list/deque एक-एक करके देखते हैं।

## [Q282. String Concatenation vs join](../../py-practice/11-performance/282-string-concatenation-vs-join.md)

**Q.**

Why is `"".join(parts)` recommended over repeated `s += part` when building a big string? Show a case where `+=` becomes dramatically slower.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import timeit                                   # Step 1: timing helper

class Buffer:                                   # Step 2: holder where += cannot be optimised
    def __init__(self) -> None:                 # constructor
        self.s = ""                             # string stored as an attribute

def concat_attr(n: int) -> str:                 # Step 3: slow: += on an attribute
    b = Buffer()                                # fresh buffer
    for _ in range(n):                          # n appends
        b.s += "xxxxx"                          # copies the whole string every time
    return b.s                                  # final string

def concat_join(n: int) -> str:                 # Step 4: fast: collect then join once
    parts = ["xxxxx" for _ in range(n)]         # build list of pieces
    return "".join(parts)                       # single allocation

# ============================================
# TEST CASES
# ============================================
print(concat_attr(1000) == concat_join(1000))   # Expected: True  (same result)
t_slow = timeit.timeit(lambda: concat_attr(20_000), number=3)  # time += version
t_fast = timeit.timeit(lambda: concat_join(20_000), number=3)  # time join version
print(t_fast < t_slow)                          # Expected: True
print(t_slow / t_fast > 10)                     # Expected: True  (measured ~100x+; varies by machine)
```

`join` computes the total length once and copies each piece once. `b.s += x` creates a new string each loop (the refcount is > 1, so CPython cannot resize in place), giving O(n²) copying. Measured at n=100,000: attribute `+=` ~8s vs join ~0.01s for 5 runs.
हिंदी: join एक बार allocate करके सब copy करता है, attribute पर `+=` हर बार पूरा string copy करता है।

## [Q283. NumPy Vectorization](../../py-practice/11-performance/283-numpy-vectorization.md)

**Q.**

Compute the sum of squares of 1,000,000 numbers. Compare a pure-Python loop with a NumPy vectorized version. Why is NumPy faster?

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import timeit                                   # Step 1: timing helper
import numpy as np                              # Step 2: pip install numpy

N = 1_000_000                                   # Step 3: number of items
py_list = list(range(N))                        # plain Python list of ints
arr = np.arange(N, dtype=np.int64)              # NumPy array (int64 avoids overflow here)

def py_sum_squares() -> int:                    # Step 4: pure Python loop
    total = 0                                   # accumulator
    for x in py_list:                           # one bytecode loop iteration per item
        total += x * x                          # Python int multiply + add
    return total                                # result

def np_sum_squares() -> int:                    # Step 5: vectorized
    return int(np.sum(arr * arr))               # whole-array multiply, then C-level sum

# ============================================
# TEST CASES
# ============================================
print(py_sum_squares() == np_sum_squares())     # Expected: True
print(np_sum_squares())                         # Expected: 333332833333500000
t_py = timeit.timeit(py_sum_squares, number=5)  # time Python loop
t_np = timeit.timeit(np_sum_squares, number=5)  # time NumPy
print(t_np < t_py)                              # Expected: True
print(t_py / t_np > 10)                         # Expected: True  (measured well above 10x; varies by machine)
```

`arr * arr` and `np.sum` run tight C loops on raw 8-byte integers (often with SIMD), while the Python loop boxes every int and executes bytecode per item. Gain is largest for big arrays; for tiny arrays NumPy call overhead can make it slower.
हिंदी: NumPy raw numbers पर C में काम करता है, Python हर number को object बनाकर चलाता है।

## [Q284. Multiprocessing for CPU-bound Work](../../py-practice/11-performance/284-multiprocessing-for-cpu-bound-work.md)

**Q.**

Run a CPU-heavy function on 4 inputs. Why don't threads speed it up in CPython, and how does `ProcessPoolExecutor` fix it?

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import time                                     # Step 1: for timing
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor  # Step 2: pools

def cpu_task(n: int) -> int:                    # Step 3: pure-Python CPU work (must be top-level to pickle)
    total = 0                                   # accumulator
    for i in range(n):                          # busy loop
        total += i * i                          # arithmetic only, no I/O
    return total                                # result

def timed(fn):                                  # helper: run fn and return (result, seconds)
    start = time.perf_counter()                 # start clock
    result = fn()                               # run the work
    return result, time.perf_counter() - start  # elapsed seconds

if __name__ == "__main__":                      # Step 4: REQUIRED guard (spawn start method on macOS/Windows)
    inputs = [3_000_000] * 4                    # four equal chunks of work

    serial, t_serial = timed(lambda: [cpu_task(n) for n in inputs])  # baseline

    with ThreadPoolExecutor(max_workers=4) as tp:                    # threads (GIL-bound)
        threaded, t_thread = timed(lambda: list(tp.map(cpu_task, inputs)))

    with ProcessPoolExecutor(max_workers=4) as pp:                   # processes (parallel)
        pp.map(cpu_task, [10])                                       # warm-up: pay process start cost first
        processed, t_proc = timed(lambda: list(pp.map(cpu_task, inputs)))

    # ============================================
    # TEST CASES
    # ============================================
    print(serial == threaded == processed)      # Expected: True  (same answers)
    print(t_proc < t_serial)                    # Expected: True  (needs >1 CPU core)
    print(t_thread > t_serial * 0.7)            # Expected: True  (threads give no real speedup)
    # Measured on an 8-core Mac: serial ~0.8s, threads ~0.8s, processes ~0.2s (varies)
```

Each worker process runs its own interpreter, so 4 tasks execute on 4 cores at once. Arguments/results are pickled between processes, so it pays off only when each task is heavy enough. Python 3.13 also has an experimental free-threaded build, but default builds still have the GIL.
हिंदी: हर process का अपना GIL होता है, इसलिए CPU काम सच में parallel चलता है।

## [Q285. Threading for I/O-bound Work](../../py-practice/11-performance/285-threading-for-io-bound-work.md)

**Q.**

Fetch 10 "URLs" where each call waits 0.2 seconds (simulated with `time.sleep`). Sequentially it takes ~2s. Make it take ~0.2s with threads. Why does it work despite the GIL?

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import time                                     # Step 1: sleep + timing
from concurrent.futures import ThreadPoolExecutor  # Step 2: thread pool

def fake_fetch(url_id: int) -> str:             # Step 3: simulated blocking I/O call
    time.sleep(0.2)                             # releases the GIL while waiting
    return f"page-{url_id}"                     # pretend response body

ids = list(range(10))                           # ten "URLs"

start = time.perf_counter()                     # Step 4: sequential baseline
seq = [fake_fetch(i) for i in ids]              # one after another
t_seq = time.perf_counter() - start             # ~2.0s

start = time.perf_counter()                     # Step 5: threaded version
with ThreadPoolExecutor(max_workers=10) as pool:  # 10 threads
    par = list(pool.map(fake_fetch, ids))       # results keep input order
t_par = time.perf_counter() - start             # ~0.2s

# ============================================
# TEST CASES
# ============================================
print(seq == par)                               # Expected: True
print(par[:3])                                  # Expected: ['page-0', 'page-1', 'page-2']
print(t_seq > 1.8)                              # Expected: True  (about 2.0s)
print(t_par < 0.6)                              # Expected: True  (about 0.2s; timings vary)
```

`time.sleep` (like socket reads and file I/O) drops the GIL, so all 10 waits happen concurrently. `pool.map` returns results in input order even if threads finish out of order. Threads are heavier than coroutines (~MBs of stack each), so use asyncio for thousands of connections.
हिंदी: Wait के दौरान GIL छूटता है, इसलिए 10 calls साथ-साथ इंतज़ार करती हैं।

## [Q286. asyncio for Many Connections](../../py-practice/11-performance/286-asyncio-for-many-connections.md)

**Q.**

Handle 1,000 simulated network calls (each waits 0.2s). Use asyncio so total time is about 0.2s, not 200s. Also limit concurrency to protect a server.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio                                  # Step 1: event loop library
import time                                     # timing

async def fake_call(i: int) -> int:             # Step 2: simulated async I/O
    await asyncio.sleep(0.2)                    # yields to the event loop while "waiting"
    return i * 2                                # pretend response

async def main() -> None:                       # Step 3: orchestrate all calls
    start = time.perf_counter()                 # start clock
    results = await asyncio.gather(*(fake_call(i) for i in range(1000)))  # run 1000 at once
    elapsed = time.perf_counter() - start       # total time

    # ============================================
    # TEST CASES
    # ============================================
    print(len(results))                         # Expected: 1000
    print(results[:5])                          # Expected: [0, 2, 4, 6, 8]
    print(elapsed < 1.0)                        # Expected: True  (about 0.2s; varies)

asyncio.run(main())                             # Step 4: start the event loop
```

Each coroutine is a tiny object (not an OS thread), so 1,000 of them are cheap, and `asyncio.sleep` suspends without blocking the loop. A single blocking call like `time.sleep` would freeze ALL of them.
हिंदी: Coroutine हल्का होता है; blocking call (time.sleep) पूरा loop रोक देता है।

## [Q287. Local Variable Caching](../../py-practice/11-performance/287-local-variable-caching.md)

**Q.**

Inside a hot loop you call `math.sqrt` and `out.append`. How can binding them to local names help, and how big is the gain on Python 3.13?

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import math  # module with sqrt
import timeit  # for timing


def slow(n: int) -> list[float]:
    out: list[float] = []  # result list
    for i in range(n):  # hot loop
        out.append(math.sqrt(i))  # global + 2 attribute lookups every iteration
    return out  # return results


def fast(n: int) -> list[float]:
    out: list[float] = []  # result list
    append = out.append  # Step 1: cache bound method in a local
    sqrt = math.sqrt  # Step 2: cache function in a local
    for i in range(n):  # hot loop
        append(sqrt(i))  # only local lookups
    return out  # return results


# ============================================
# TEST CASES
# ============================================
print(slow(5) == fast(5))  # Expected: True (same result)
t_slow = timeit.timeit(lambda: slow(100_000), number=20)  # time slow version
t_fast = timeit.timeit(lambda: fast(100_000), number=20)  # time fast version
print(t_fast < t_slow)  # Expected: True on a typical run (gain ~10-30%; timings vary)
```

`math.sqrt` does a global lookup plus an attribute lookup each iteration; a local is a direct slot read. Python 3.11+ specializes these lookups, so gains shrank - measure before applying; it only matters in very hot loops.
हिंदी: Python 3.11+ में gain कम हो गया है, इसलिए पहले measure करो, फिर optimize।

## [Q288. Efficient Dict/Set Operations](../../py-practice/11-performance/288-efficient-dict-set-operations.md)

**Q.**

Count word frequencies and test membership efficiently. Compare manual dict counting, `defaultdict`, `Counter`, and `in list` vs `in set`.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import timeit  # timing
from collections import Counter, defaultdict  # efficient counters

words = ["a", "b", "a", "c"] * 50_000  # 200k words


def manual() -> dict[str, int]:
    d: dict[str, int] = {}  # plain dict
    for w in words:  # loop in Python
        if w in d:  # check key
            d[w] += 1  # increment
        else:
            d[w] = 1  # first time
    return d  # result


def with_defaultdict() -> dict[str, int]:
    d: defaultdict[str, int] = defaultdict(int)  # missing key -> 0
    for w in words:  # still a Python loop
        d[w] += 1  # no key check needed
    return d  # result


def with_counter() -> Counter[str]:
    return Counter(words)  # counting loop runs in C


# ============================================
# TEST CASES
# ============================================
print(dict(with_counter()))  # Expected: {'a': 100000, 'b': 50000, 'c': 50000}
print(manual() == dict(with_defaultdict()) == dict(with_counter()))  # Expected: True
for f in (manual, with_defaultdict, with_counter):  # time each
    print(f.__name__, round(timeit.timeit(f, number=10), 3))  # Expected order: manual > defaultdict > Counter (times vary)

lst = list(range(10_000))  # list data
st = set(lst)  # set data
print(timeit.timeit(lambda: 9999 in lst, number=1000) > timeit.timeit(lambda: 9999 in st, number=1000))  # Expected: True
```

`manual` hashes each key twice (check and write); `defaultdict` once; `Counter` uses a C helper. A set hashes the item and jumps to its bucket, while a list scans up to n items.
हिंदी: Hash से सीधे bucket पर पहुँचते हैं, list में एक-एक करके ढूँढना पड़ता है।

## [Q289. Memory Tracing with tracemalloc](../../py-practice/11-performance/289-memory-tracing-with-tracemalloc.md)

**Q.**

How do you find which line of code allocates the most memory, and compare the memory of two approaches, using `tracemalloc`?

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import tracemalloc  # stdlib memory tracer


def build_list() -> list[int]:
    return [i for i in range(200_000)]  # allocates a big list of ints


def build_gen_sum() -> int:
    return sum(i for i in range(200_000))  # constant memory


def peak_kb(fn) -> int:  # Step 1: measure peak memory of a function
    tracemalloc.start()  # Step 2: begin tracing
    fn()  # Step 3: run workload
    _current, peak = tracemalloc.get_traced_memory()  # Step 4: (current, peak) bytes
    tracemalloc.stop()  # Step 5: stop tracing
    return peak // 1024  # KB


# ============================================
# TEST CASES
# ============================================
print(peak_kb(build_list) > 1000)  # Expected: True (list of 200k ints uses MBs)
print(peak_kb(build_gen_sum) < 10)  # Expected: True (generator uses almost nothing)

tracemalloc.start()  # trace for the snapshot demo
data = build_list()  # keep result alive so it shows in the snapshot
snap = tracemalloc.take_snapshot()  # Step 6: snapshot of live allocations
top = snap.statistics("lineno")[0]  # Step 7: biggest allocating line
print(top.traceback[0].lineno, top.size // 1024 > 1000)  # Expected: 8 True (line of the list comp inside build_list in this snippet)
tracemalloc.stop()  # always stop tracing
```

`tracemalloc` hooks Python's allocator, so it sees Python objects (not C-extension raw memory like some NumPy buffers). `get_traced_memory` gives current and peak; `take_snapshot().statistics("lineno")` ranks lines by size.
हिंदी: Peak memory और line-wise ranking दोनों मिलते हैं — leak ढूँढने में काम आता है।

## [Q290. Avoiding Common Slow Patterns](../../py-practice/11-performance/290-avoiding-common-slow-patterns.md)

**Q.**

Name and fix common slow Python patterns: `list.insert(0, x)` in a loop, `in list` checks, `+=` string building, and manual loops where a built-in exists.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import timeit  # timing
from collections import deque  # O(1) at both ends


def insert_front_list() -> list[int]:
    x: list[int] = []  # plain list
    for i in range(20_000):  # loop
        x.insert(0, i)  # O(n) each: shifts every element
    return x  # result


def insert_front_deque() -> list[int]:
    x: deque[int] = deque()  # deque
    for i in range(20_000):  # loop
        x.appendleft(i)  # O(1) each
    return list(x)  # same result as a list


def fast_sum_squares(n: int) -> int:
    return sum(i * i for i in range(n))  # built-in sum, no manual accumulator


# ============================================
# TEST CASES
# ============================================
print(insert_front_list() == insert_front_deque())  # Expected: True
t_list = timeit.timeit(insert_front_list, number=3)  # time list version
t_deque = timeit.timeit(insert_front_deque, number=3)  # time deque version
print(t_deque < t_list)  # Expected: True (list insert(0) is much slower; timings vary)
print(fast_sum_squares(4))  # Expected: 14

data = list(range(5000))  # list of 5000
lookups = list(range(4000, 6000))  # items to check
as_set = set(data)  # set for O(1) lookups
slow = timeit.timeit(lambda: [x in data for x in lookups], number=3)  # O(n) each
fast = timeit.timeit(lambda: [x in as_set for x in lookups], number=3)  # O(1) each
print(fast < slow)  # Expected: True
```

`list.insert(0, x)` moves all existing items, so n inserts cost O(n²); a deque links blocks and appends left in O(1). `in list` is a linear scan, `in set` is a hash lookup.
हिंदी: सही structure चुनने से O(n²) सीधे O(n) हो जाता है।
