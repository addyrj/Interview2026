# Performance Q&A

## Important scenario Q&A

**Q. An optimization lowers CPU but increases memory without bound. How do you decide?**

**A.** Profile both under a sustained workload. Bound caches or batches and choose based on end-to-end latency, throughput and memory requirements.

## [401. Python Performance Issues](../../python-notes/14-performance/401-python-performance-issues.md)

**Q1. How do you find why a Python program is slow?**

**A.** Profile. `cProfile` for function-level time, `line_profiler` for line-level, `tracemalloc`/`memray` for memory, `py-spy` for a live process. Fix the biggest cost first.

**Q2. Why is `s += "x"` in a loop discouraged?**

**A.** Strings are immutable. Each `+=` can create a new string (O(n²) overall in the worst case). CPython has an in-place optimisation in some cases, but it is not guaranteed. Collect parts in a list and use `"".join(parts)`.

**Q3. What is an N+1 query problem?**

**A.** Running 1 query to fetch N rows and then N more queries to fetch related data. Fix with a JOIN, `IN (...)` batch query, or ORM eager loading.

**Q4. When do you use threads, processes, or asyncio?**

**A.** Asyncio or threads for I/O-bound; processes for CPU-bound; NumPy/C extensions for number crunching.

**Q5. What does `__slots__` do?**

**A.** It removes the per-instance `__dict__` and fixes the attribute set, saving memory (useful for millions of small objects) and slightly speeding attribute access. Downside: no arbitrary new attributes and some limits with multiple inheritance.

**Q. Tricky interview question**

**Q**: Does this make 4 threads 4x faster? Why or why not?

```python
import threading

def work():
    total = 0
    for i in range(50_000_000):
        total += i

threads = [threading.Thread(target=work) for _ in range(4)]
for t in threads: t.start()
for t in threads: t.join()
```

**A.** No. This is CPU-bound pure Python code, and in the default CPython build the GIL lets only one thread execute Python bytecode at a time, so 4 threads take about as long as (or longer than) running the function 4 times in a row. Use `multiprocessing` / `ProcessPoolExecutor` (separate interpreters), NumPy (releases the GIL in C code), or the experimental free-threaded build of 3.13+. Threads DO help for I/O-bound work (network, disk) because the GIL is released while waiting.

## [402. Profiling with cProfile](../../python-notes/14-performance/402-profiling-with-cprofile.md)

**Q1. What is the difference between `tottime` and `cumtime`?**

**A.** `tottime` is time spent inside the function only, not in functions it calls. `cumtime` includes sub-calls. A function with high `cumtime` but low `tottime` is just a coordinator; look at what it calls.

**Q2. cProfile vs profile module?**

**A.** `profile` is pure Python and slow; `cProfile` is a C extension with the same API and far lower overhead. Always use `cProfile`.

**Q3. Is cProfile a sampling profiler?**

**A.** No. It is deterministic: it hooks every call and return. Sampling profilers (py-spy, pyinstrument) look at the stack every few milliseconds and have lower overhead.

**Q4. How do you visualize the results?**

**A.** Save with `python -m cProfile -o out.prof app.py`, then open with `snakeviz out.prof` (flame/icicle chart) or convert with `gprof2dot`. `pstats` gives a text view.

**Q5. Does cProfile show line-level information?**

**A.** No, only per function. For lines use `line_profiler` (next topic).

**Q6. Can cProfile profile async code well?**

**A.** Partly. Time while a coroutine waits on `await` is attributed to the event loop, and coroutines look like many short calls. Prefer `pyinstrument` (supports async) or logging timestamps for I/O waits.

**Q. Tricky interview question**

**Q**: What does `1973/1` in the `ncalls` column mean?

```python
import cProfile, pstats

def fib(n: int) -> int:
    return n if n < 2 else fib(n - 1) + fib(n - 2)

with cProfile.Profile() as pr:
    fib(15)
pstats.Stats(pr).sort_stats(pstats.SortKey.CALLS).print_stats(2)
```

**A.** The first row prints `1973/1`. 1973 is the TOTAL number of calls to `fib` (including recursive ones). The `/1` is the count of PRIMITIVE calls: calls that were not made from inside another `fib` call. Only one outside call started the recursion. For a non-recursive function the two numbers are equal, so only one is shown. Also note `tottime` is the function's own time, while `cumtime` for a recursive function counts only the outermost call to avoid double counting.

## [403. Profiling with line_profiler](../../python-notes/14-performance/403-profiling-with-line-profiler.md)

**Q1. Difference between cProfile and line_profiler?**

**A.** cProfile is built in and works per function (calls and time). line_profiler is a package that works per line, but only for the functions you register.

**Q2. What does `kernprof -l -v` do?**

**A.** `-l` turns on line profiling and injects `@profile` into builtins, `-v` prints the result after the script ends. Without `-v` the result is saved in `script.py.lprof` to view later with `python -m line_profiler`.

**Q3. Why must you register functions explicitly?**

**A.** Tracing every line of every function would make the program unusably slow. Profiling only the suspect function keeps overhead small and the report readable.

**Q4. Which column should you read first?**

**A.** `% Time`. The `Time` units can differ (the header shows `Timer unit`), but percentages are easy to compare.

**Q5. A line shows 0.0 time but is clearly expensive (a C call). Why?**

**A.** Time of a call is attributed to the calling line, so a heavy `sum(out)` shows up on that line. Very small values are also below timer resolution.

**Q. Tricky interview question**

**Q**: Why is the Hits count of the `for` line 1001 and not 1000?

```python
for i in range(1000):   # Hits ?
    pass                # Hits ?
```

**A.** The `for` line is executed 1000 times to hand out values plus one extra time to discover the iterator is exhausted, so Hits = 1001. The body runs 1000 times. (We saw exactly this: `1001` for the loop line, `1000` for the `if`.) Same logic explains `while cond:` getting one more hit than its body.

## [404. Memory Profiling](../../python-notes/14-performance/404-memory-profiling.md)

**Q1. How do you find a memory leak in Python?**

**A.** Take `tracemalloc` snapshots before and after a workload and call `after.compare_to(before, "lineno")`. The top entries show lines whose allocations keep growing. Then look for global dicts/lists, caches without limits, lingering closures or circular references with `__del__`.

**Q2. `sys.getsizeof` vs `tracemalloc` vs `memory_profiler`?**

**A.** `getsizeof` = size of one object (shallow). `tracemalloc` = Python allocations with tracebacks (built in). `memory_profiler` = process RSS per line or over time (third party; it samples with psutil, so results are approximate).

**Q3. Does garbage collection fix leaks?**

**A.** Not if you still hold a reference. A global dict that keeps objects alive is a logical leak; the GC only frees unreachable objects (and cycles).

**Q4. How do you reduce memory for large data?**

**A.** Generators and chunked reading, `__slots__` for many small objects, `array`/NumPy for numbers, smaller dtypes in pandas, bounded caches (`functools.lru_cache(maxsize=...)`), and streaming responses.

**Q5. Why can memory stay high after freeing objects?**

**A.** CPython's allocator keeps freed arenas/pools for reuse, and the OS may not take pages back. Live-object accounting (tracemalloc) shows the true picture.

**Q. Tricky interview question**

**Q**: How many bytes does this list take, and why is it so small?

```python
import sys
big = [[0] * 1000 for _ in range(1000)]
print(sys.getsizeof(big))
print(sys.getsizeof(big) + sum(sys.getsizeof(r) for r in big))
a = []
sizes = set()
for i in range(20):
    a.append(i)
    sizes.add(sys.getsizeof(a))
print(sorted(sizes))
```

**A.**

```
8856
8064856
[88, 120, 184, 248]
```
`getsizeof` counts only the outer list: 1000 pointers (8 bytes each) plus header, not the 1000 inner lists (about 8 MB). The third line shows over-allocation: a list grows in jumps, not one slot at a time, so appends are amortized O(1) and the size takes only a few distinct values. Exact numbers differ across Python versions.

## [405. Optimizing Loops](../../python-notes/14-performance/405-optimizing-loops.md)

**Q1. Why is a list comprehension faster than a for loop with append?**

**A.** It uses the `LIST_APPEND` bytecode directly and avoids the attribute lookup and method call on every item. In our test it was about 25% faster (4.47 vs 5.81 ms). On 3.12+ comprehensions are also inlined (PEP 709).

**Q2. Why is `x in some_set` faster than `x in some_list`?**

**A.** A set uses hashing, so the check is O(1) on average; a list compares one by one, O(n). In the benchmark the gap was 600x+.

**Q3. When is `map()` better than a comprehension?**

**A.** When the function is a C-level builtin or a bound method (`map(str, data)`). With a lambda, a comprehension is usually as fast or faster and more readable.

**Q4. A generator expression or a list comprehension?**

**A.** Generator if you iterate once or the data is huge (low memory, supports early exit with `any`/`next`). List if you need indexing, `len`, or several passes.

**Q5. When do plain loops stop being enough?**

**A.** For big numeric arrays use NumPy/pandas (vectorized C loops, often 10-100x faster). For CPU-bound pure Python, use multiprocessing, Numba/Cython, or PyPy.

**Q6. What is "hoisting"?**

**A.** Moving work that does not change between iterations (a regex compile, `len()`, attribute lookups, a constant) out of the loop so it runs once.

**Q. Tricky interview question**

**Q**: What does this print, and why is it a bug?

```python
nums = [1, 2, 3, 4, 5, 6]
for n in nums:
    if n % 2 == 0:
        nums.remove(n)
print(nums)
```

**A.** It prints `[1, 3, 5]` (verified). It looks right only by luck of the data. The `for` loop uses an internal index. When `2` is removed, the list shifts left, so `3` moves to index 1 and the loop jumps to index 2 (value `4`): `3` was skipped. Skipping happens to be harmless for the odd numbers here, but with `[2, 4, 6]` the output would be `[4]` because `4` gets skipped. The safe pattern is a comprehension: `[n for n in nums if n % 2 != 0]`.

## [406. List Comprehension Performance](../../python-notes/14-performance/406-list-comprehension-performance.md)

**Q1. Why is a list comprehension faster than a `for` loop with `append`?**

**A.** It uses the `LIST_APPEND` bytecode and skips the attribute lookup and call of `list.append` on every iteration. The gain is typically 20-40%, not 10x.

**Q2. Is `map()` faster than a comprehension?**

**A.** Only when the function is a built-in or C function (`map(str, data)`). With a `lambda` or Python function, the comprehension is faster because it avoids a Python function call per item.

**Q3. When should I use a generator expression instead?**

**A.** When you iterate once or feed `sum`, `any`, `all`, `max`. It uses constant memory. If you need indexing, `len()`, or to iterate multiple times, build the list.

**Q4. Did Python 3.12 change comprehensions?**

**A.** Yes. PEP 709 inlines list, dict and set comprehensions, so no hidden function object is created per comprehension. It makes them up to about 2x faster for tiny comprehensions. Generator expressions are not inlined.

**Q5. Can a comprehension be slower than a loop?**

**A.** Yes. For huge outputs where memory pressure matters, or with side effects, or when you need an early `break`, a loop or generator is better. A comprehension cannot `break`.

**Q. Tricky interview question**

**Q**: What is the output?

```python
x = 10
squares = [x * x for x in range(3)]
print(x, squares)

funcs = [lambda: i for i in range(3)]
print([f() for f in funcs])

funcs2 = [lambda i=i: i for i in range(3)]
print([f() for f in funcs2])
```

**A.**

```
10 [0, 1, 4]
[2, 2, 2]
[0, 1, 2]
```
The comprehension has its own scope, so the loop variable `x` does not leak and the outer `x` stays 10 (in Python 3). The lambdas in `funcs` all share the same `i` and read it after the loop finished (late binding), so each returns 2. Using a default argument `i=i` captures the current value.

## [407. Generator vs List — Performance Complete Guide](../../python-notes/14-performance/407-generator-vs-list.md)

**Q1. What is lazy evaluation and why does it matter?**

**A.** Lazy evaluation means deferring computation until the result is needed. Generators are lazy — `(x**2 for x in range(1M))` doesn't compute any squares until you iterate. Benefits: (1) Memory efficiency — no 8MB list for 1M squares. (2) Speed for early exit — `next(x for x in huge_list if x > 5)` stops at first match, not scan all. (3) Composability — build pipelines of lazy transformations. (4) Infinite sequences — you can't store an infinite list. Eagerness (lists) is better when: random access needed, multiple passes needed, or data is small.

**Q2. What is the `yield from` statement?**

**A.** `yield from iterable` delegates to another iterable (including generators), yielding each value. Cleaner than `for x in sub_gen: yield x`. Example: `def flat(nested): for lst in nested: yield from lst`. Also propagates `.send()` and `.throw()` to the sub-generator, enabling bidirectional communication. Used in `asyncio` before `async/await` was introduced — `async def` functions are internally built on generators.

**Q3. How do generators improve performance in data processing pipelines?**

**A.** Chaining generators creates a lazy pipeline — data flows through all stages one item at a time without intermediate storage. `filter_errors(parse_logs(read_file(path)))` reads one log line, filters it, parses it, and yields it — no intermediate lists. Memory stays O(1) regardless of file size. Speed improves because: less memory allocation/GC, better CPU cache locality (processing one item through all stages), and early termination (if you only need first 100 errors, remaining file is unread). For large data sets, this can be 10-100x more memory efficient.

**Q4. What is the difference between an iterator and a generator?**

**A.** An **iterator** is any object implementing `__iter__()` (returns self) and `__next__()` (returns next value or raises StopIteration). A **generator** is a special iterator created by a generator function (uses `yield`) or generator expression. All generators are iterators, but not all iterators are generators. Custom iterators need a class with `__iter__` and `__next__`. Generators are syntactic sugar — Python auto-implements the iterator protocol. Use generators when possible (simpler code); write custom iterator classes when you need more control (caching, seeking, etc.).

**Q5. When should you NOT use a generator?**

**A.** Don't use generators when: (1) **Multiple passes needed** — generators exhaust after one pass; use a list. (2) **Random access needed** — `gen[50]` doesn't work; use a list. (3) **len() needed** — generators have no length. (4) **Small, frequently used data** — a list is simpler and just as efficient for <1000 items. (5) **Debugging** — generators are harder to inspect; a list lets you `print(data[5:10])`. (6) **Async contexts** — don't mix sync generators with async code; use `async def` with `async for` and `async_generator`.

**Q. Tricky interview question**

**Q**: What is the difference between `yield` and `return` in a function?

**A.** A function with `return` runs to completion and returns once. A function with `yield` becomes a **generator function** — calling it returns a generator object (doesn't run the body!). `next(gen)` runs until the next `yield`, pauses, and returns the yielded value. The function's local state (variables) is preserved between yields. When the function returns (or falls off the end), `StopIteration` is raised. Multiple `yield` statements in one function = multiple values produced.

## [408. NumPy for Performance](../../python-notes/14-performance/408-numpy-for-performance.md)

**Q1. Why is NumPy faster than Python lists?**

**A.** Contiguous typed memory, no per-element Python objects, and loops written in C (often with SIMD). A list stores pointers to boxed objects and runs interpreter bytecode per element.

**Q2. What is broadcasting?**

**A.** A rule that lets arrays of different shapes work together by virtually stretching size-1 or missing dimensions, without copying data. Shapes are compared from the right.

**Q3. View vs copy?**

**A.** Basic slicing returns a view (shared memory). Boolean masks and fancy indexing return copies. Use `.copy()` when you must not change the original.

**Q4. When is NumPy NOT faster?**

**A.** For tiny arrays (call overhead dominates), for code with branching per element that cannot be vectorized, and when you convert between lists and arrays repeatedly.

**Q5. How can you speed up code NumPy cannot vectorize?**

**A.** Use Numba `@njit`, Cython, or rewrite the hot loop in C/Rust. Also consider `float32` to halve memory and bandwidth.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import numpy as np
a = np.array([1, 2, 3])
b = a[:2]
b[0] = 100
print(a)
print(np.array([1, 2, 3]) + np.array([10]))
print(0.1 + 0.2 == 0.3, np.isclose(0.1 + 0.2, 0.3))
print(np.array([1, 2, 3], dtype=np.uint8) - 5)
```

**A.**

```
[100   2   3]
[11 12 13]
False True
[252 253 254]
```
Slicing gives a view, so changing `b` changes `a`. Shape (1,) broadcasts across (3,). Floats are inexact, so use `np.isclose`. The `uint8` subtraction wraps around (modulo 256) with NumPy 2.x when the Python int fits in the dtype; unsigned overflow is silent.

## [409. Cython Basics](../../python-notes/14-performance/409-cython-basics.md)

**Q1. What is Cython and how is it different from CPython?**

**A.** CPython is the standard interpreter. Cython is a compiler that translates Python-like code (with optional C types) to C, building an extension module that CPython imports. They are different things with similar names.

**Q2. `def` vs `cdef` vs `cpdef`?**

**A.** `def` is a normal Python-callable function. `cdef` is a C-only function (fast, not visible from Python). `cpdef` creates both: a fast C entry point and a Python wrapper.

**Q3. Why is Cython sometimes not faster?**

**A.** If variables stay untyped, or the code mostly calls Python functions and objects, the time is spent in the interpreter anyway. Use `cython -a` to produce an HTML report; yellow lines show Python interaction.

**Q4. What does `@cython.boundscheck(False)` do?**

**A.** It removes array index bounds checks for speed. If your index is wrong you get a crash or memory corruption instead of `IndexError`, so validate sizes first.

**Q5. Cython vs Numba?**

**A.** Numba JIT-compiles decorated functions at runtime (no compiler step, great for numeric NumPy code). Cython is ahead-of-time, supports more of the language and C libraries, but needs a build step.

**Q. Tricky interview question**

**Q**: A `.pyx` file defines `def fib_cy(int n)` using `cdef long a, b`, and also `cdef int hidden(int x)`. From Python, what do these print?

```python
import fibmod
print(fibmod.fib_cy(92))
print(fibmod.fib_cy(93))
print(hasattr(fibmod, "hidden"))
```

**A.**

```
7540113804746346429
-6246583658587674878
False
```
(Output verified on a 64-bit Mac; on platforms where C `long` is 32-bit, e.g. Windows, overflow starts much earlier.) `fib(93)` exceeds the 64-bit signed range, so the C `long` wraps around silently, unlike a Python `int` which would give `12200160415121876738`. `cdef` functions are pure C functions and are not visible to Python; only `def` and `cpdef` are.

## [410. Numba Basics](../../python-notes/14-performance/410-numba-basics.md)

**Q1. What does `@njit` mean and how is it different from `@jit`?**

**A.** `@njit` = `@jit(nopython=True)`: the whole function must compile without falling back to the Python interpreter. In current Numba `@jit` also defaults to nopython mode, but `@njit` is the explicit, recommended spelling because it fails loudly instead of silently running slowly.

**Q2. Why is the first call slow?**

**A.** Numba compiles lazily on the first call for the observed argument types. Use `cache=True` to store compiled code on disk, or give an explicit signature to compile at import time.

**Q3. Numba vs NumPy?**

**A.** NumPy is fast when you can express work as whole-array operations. Numba is for explicit loops and custom algorithms. They combine well: Numba functions take NumPy arrays.

**Q4. What is `prange` / `parallel=True`?**

**A.** It splits loop iterations over CPU threads. Iterations must be independent; reductions like `s += x` are recognized, but other shared writes cause races.

**Q5. Does Numba help with I/O-bound code?**

**A.** No. Use asyncio or threads for I/O. Numba only speeds CPU-bound numeric code.

**Q. Tricky interview question**

**Q**: What does this print?

```python
from numba import njit

@njit
def add(a, b):
    return a + b

print(add(1, 2), add(1.5, 2.5), add(1, 2.5))
print(len(add.signatures))
print(add(2**62, 2**62))
print(2**62 + 2**62)
```

**A.**

```
3 4.0 3.5
3
-9223372036854775808
9223372036854775808
```
Each new combination of argument types (int,int), (float,float), (int,float) triggers a separate compile, giving 3 signatures. Inside compiled code `int` is a 64-bit integer, so `2**62 + 2**62` wraps to the most negative int64, while normal Python integers never overflow.

## [411. C Extensions Basics](../../python-notes/14-performance/411-c-extensions-basics.md)

**Q1. `ctypes` vs C API vs Cython: when to use which?**

**A.** `ctypes` for calling an existing shared library quickly with no build step. The C API for full control (new types, GIL handling) at the cost of boilerplate and refcount bugs. Cython/pybind11/PyO3 for writing new fast code with far less boilerplate.

**Q2. What happens to the GIL when calling a C function?**

**A.** With `ctypes`, the GIL is released during the foreign call, so threads can run in parallel. With the C API, the GIL is held unless your C code uses `Py_BEGIN_ALLOW_THREADS`. Note that free-threaded 3.13 builds change this model.

**Q3. What is the stable ABI (`abi3`)?**

**A.** A restricted subset of the C API (`Py_LIMITED_API`) that lets one compiled wheel work across multiple Python versions, so you do not rebuild for each 3.x release.

**Q4. What is a wheel and why do extensions need one?**

**A.** A prebuilt package (`.whl`). Compiled extensions are platform- and version-specific, so projects publish wheels per OS/architecture to spare users from needing a compiler.

**Q5. Biggest risks of C extensions?**

**A.** Memory bugs (segfaults, leaks, wrong refcounts), platform-specific builds, and harder debugging. A crash in C kills the whole Python process; it is not a catchable exception.

**Q. Tricky interview question**

**Q**: On 64-bit macOS/Linux, what does this print?

```python
import ctypes, ctypes.util
libc = ctypes.CDLL(ctypes.util.find_library("c"))
print(libc.abs(-42))
print(libc.abs(2**40))
print(ctypes.sizeof(ctypes.c_int), ctypes.sizeof(ctypes.c_long))
```

**A.**

```
42
0
4 8
```
Without `argtypes`, ctypes passes a Python int as a C `int` (32 bits), so `2**40` is truncated to 0 before `abs` runs. `c_long` is 8 bytes on 64-bit macOS/Linux but 4 bytes on Windows, so use fixed-width types such as `c_int64` when the size matters.

## [412. PyPy for Performance](../../python-notes/14-performance/412-pypy-for-performance.md)

**Q1. Why is PyPy faster than CPython?**

**A.** A tracing JIT compiles hot loops to machine code, unboxes integers and floats, and removes interpreter dispatch overhead. CPython interprets bytecode (3.13 has only an experimental JIT).

**Q2. When is PyPy slower or not helpful?**

**A.** For short scripts (warm-up cost), for code dominated by C-extension calls (NumPy, pandas), and for I/O-bound programs where the interpreter is not the bottleneck.

**Q3. Does PyPy have a GIL?**

**A.** Yes. PyPy has a GIL too, so it does not give multi-core threading. Use multiprocessing for CPU parallelism there as well.

**Q4. PyPy vs Numba vs Cython?**

**A.** PyPy: zero code changes, general pure-Python code, but poor C-extension compatibility. Numba: numeric NumPy loops, decorator. Cython: ahead-of-time, typed code, full C-library access.

**Q5. How do you migrate a project to PyPy safely?**

**A.** Run the full test suite under PyPy in CI, check every dependency (especially C extensions), benchmark with warm-up on realistic data, and watch memory (PyPy can use more or less depending on the workload).

**Q. Tricky interview question**

**Q**: What does this print on CPython? Which lines could differ on PyPy?

```python
import sys

class A:
    def __del__(self):
        print("del")

A()
print("after")
print(hasattr(sys, "getrefcount"))
```

**A.**

```
del
after
True
```
On CPython the object is destroyed immediately (reference count drops to zero), so `del` prints first. PyPy uses a tracing garbage collector, so `__del__` may run later (or at exit), changing the order, and `sys.getrefcount` does not exist there. The lesson: never depend on timing of destructors; use `with` blocks. (CPython output verified; the PyPy behaviour is from its documented semantics and was not run here.)

## [413. Multiprocessing for CPU Tasks](../../python-notes/14-performance/413-multiprocessing-for-cpu-tasks.md)

**Q1. Threads vs processes for CPU-bound Python?**

**A.** Threads share one GIL, so there is no CPU speed-up. Processes each have their own GIL and run in parallel. Free-threaded Python (3.13t, experimental) is changing this, but processes are still the standard answer.

**Q2. `fork` vs `spawn`?**

**A.** `fork` copies the parent process quickly (Linux default up to 3.13) but is unsafe with threads and some libraries. `spawn` starts a fresh interpreter and re-imports your module (macOS/Windows default), so it is slower and requires the `__main__` guard and picklable arguments. `forkserver` is a safer middle path.

**Q3. How do processes share data?**

**A.** Message passing (`Queue`, `Pipe`, return values), `shared_memory.SharedMemory` for big arrays, or `Manager` objects. All have costs: pickling or synchronization.

**Q4. How many workers should I use?**

**A.** About `os.cpu_count()` for CPU-bound work (sometimes one fewer). More workers than cores adds overhead, not speed. Use `chunksize` to cut communication costs.

**Q5. `Pool` vs `ProcessPoolExecutor`?**

**A.** `Pool` has `map`, `imap`, `apply_async` and more options. `ProcessPoolExecutor` has the cleaner `concurrent.futures` API (`submit`, `as_completed`, exceptions via `future.result()`) and works well with `asyncio` through `run_in_executor`.

**Q. Tricky interview question**

**Q**: What does this print (macOS, Python 3.13)?

```python
import multiprocessing as mp

counter = 0

def inc(_):
    global counter
    counter += 1
    return counter

if __name__ == "__main__":
    with mp.Pool(2) as pool:
        pool.map(inc, range(4))
    print(counter)
    try:
        with mp.Pool(2) as pool:
            pool.map(lambda x: x, range(2))
    except Exception as e:
        print(type(e).__name__)
    print(mp.get_start_method())
```

**A.**

```
0
PicklingError
spawn
```
Each worker has its own copy of `counter`, so the parent's value stays 0. A lambda cannot be pickled by reference, so sending it fails with `PicklingError`. On macOS (and Windows) the default start method is `spawn`; on Linux with Python 3.13 it is `fork` (3.14 switches it to `forkserver`).

## [414. asyncio for IO Tasks](../../python-notes/14-performance/414-asyncio-for-io-tasks.md)

**Q1. asyncio vs threading vs multiprocessing?**

**A.** asyncio: many I/O waits, one thread, cooperative switching at `await`. Threading: I/O with blocking libraries, preemptive but limited by the GIL for CPU. Multiprocessing: CPU-bound work on several cores.

**Q2. What is the event loop?**

**A.** A scheduler that keeps a set of ready tasks and I/O waiters. It runs one task until it awaits, then picks the next ready task, using the OS selector (epoll/kqueue) to know which sockets are ready.

**Q3. `gather` vs `create_task` vs `TaskGroup`?**

**A.** `gather` runs awaitables together and returns results in order. `create_task` schedules one coroutine to run in the background. `TaskGroup` (3.11+) is structured concurrency: if one task fails, the others are cancelled and the errors are raised together as an `ExceptionGroup`.

**Q4. How do you limit concurrency?**

**A.** `asyncio.Semaphore(N)` around the work, or a queue with N worker tasks. This protects remote APIs and your own connection pool.

**Q5. How do you run blocking or CPU code from async code?**

**A.** `await asyncio.to_thread(func, ...)` for blocking I/O libraries, and `loop.run_in_executor(ProcessPoolExecutor, ...)` for CPU-heavy work.

**Q. Tricky interview question**

**Q**: What does this print (rounded to 1 decimal)?

```python
import asyncio, time

async def bad():
    time.sleep(0.2)

async def good():
    await asyncio.sleep(0.2)

async def main():
    t = time.perf_counter()
    await asyncio.gather(bad(), bad(), bad())
    print(round(time.perf_counter() - t, 1))
    t = time.perf_counter()
    await asyncio.gather(good(), good(), good())
    print(round(time.perf_counter() - t, 1))
    coro = good()
    print(type(coro).__name__)
    await coro

asyncio.run(main())
```

**A.**

```
0.6
0.2
coroutine
```
`time.sleep` blocks the whole loop, so the three "concurrent" `bad()` calls run one after another (0.6 s). `asyncio.sleep` yields control, so the three `good()` calls overlap (0.2 s). Calling an `async def` function returns a coroutine object; nothing runs until it is awaited.

## [415. Redis Caching in Python](../../python-notes/14-performance/415-redis-caching-in-python.md)

**Q1. What is the cache-aside pattern?**

**A.** The application checks the cache first; on a miss it loads from the database and writes the value to the cache. Writes go to the database and invalidate (delete) the cache key. It is the most common caching pattern.

**Q2. How do you prevent a cache stampede?**

**A.** Lock the rebuild with `SET key NX EX` so only one request recomputes, serve slightly stale data meanwhile, add random jitter to TTLs, or refresh hot keys before they expire.

**Q3. How do you choose a TTL?**

**A.** Based on how stale the data may be: seconds for trending lists, minutes for product pages, hours for static config. Also set `maxmemory` and an eviction policy (like `allkeys-lru`) so Redis never runs out of memory.

**Q4. Is Redis single-threaded and is `INCR` safe?**

**A.** Commands run one at a time on the main thread, so each command is atomic. `INCR` is therefore safe for counters even with many clients. A sequence of commands is atomic only inside a transaction or Lua script.

**Q5. Redis vs in-process `lru_cache`?**

**A.** `lru_cache` is per process, lost on restart and not shared across workers or servers. Redis is shared and survives app restarts, but adds network latency (about 0.2-1 ms) and serialization cost.

**Q. Tricky interview question**

**Q**: What does this print (with `decode_responses=True`)?

```python
import fakeredis, json
r = fakeredis.FakeRedis(decode_responses=True)
r.set("n", 1)
print(repr(r.get("n")))
r.set("t", "x", ex=100)
r.set("t", "y")
print(r.ttl("t"))
print(json.loads(json.dumps({1: "a"})))
print(r.ttl("nokey"))
```

**A.**

```
'1'
-1
{'1': 'a'}
-2
```
Redis stores everything as strings, so `1` comes back as `'1'`. A plain `SET` on an existing key removes its TTL (`-1` means "no expiry"), so re-setting a value without `ex=` makes it permanent. JSON turns integer dict keys into strings. `TTL` of a missing key is `-2`.

## [416. Database Query Optimization](../../python-notes/14-performance/416-database-query-optimization.md)

**Q1. What is the N+1 problem and how do you fix it?**

**A.** One query loads N parents and then one more query per parent loads its children: N+1 round trips. Fix it with a JOIN, eager loading (`selectinload`/`joinedload`), or a single aggregate query.

**Q2. How does an index speed up a query and what does it cost?**

**A.** A B-tree index finds rows in O(log n) instead of scanning O(n). It costs disk space and slows `INSERT/UPDATE/DELETE` because the index must be updated too. Index columns used in filters, joins and sorts, not everything.

**Q3. What is a composite index and does column order matter?**

**A.** An index on several columns, e.g. `(user_id, created_at)`. Order matters: it serves queries that filter on the leftmost column(s) (`user_id`, or `user_id` + `created_at`) but not `created_at` alone.

**Q4. Why is `OFFSET` slow for deep pages?**

**A.** The database must read and discard all skipped rows. Keyset pagination (`WHERE id > last_id ORDER BY id LIMIT n`) jumps directly using the index, so cost is constant. Its limitation is that you cannot jump to an arbitrary page number.

**Q5. How do you find what to optimize?**

**A.** Measure: slow query log, `EXPLAIN ANALYZE`, `pg_stat_statements`, APM tracing, and counting queries per request. Optimize the slowest or most frequent query first, then re-measure.

**Q. Tricky interview question**

**Q**: Table `t(id INTEGER PRIMARY KEY, user_id INTEGER, note TEXT)` has an index on `user_id`. What does SQLite's `EXPLAIN QUERY PLAN` show for each WHERE clause?

```python
for where in ["user_id = 42", "user_id + 0 = 42", "abs(user_id) = 42", "user_id IN (1, 2)"]:
    ...
```

**A.**

```
user_id = 42        -> SEARCH t USING INDEX i (user_id=?)
user_id + 0 = 42    -> SCAN t
abs(user_id) = 42   -> SCAN t
user_id IN (1, 2)   -> SEARCH t USING INDEX i (user_id=?)
```
An index can only be used when the indexed column appears "bare" in the condition. Applying arithmetic or a function to the column forces a full scan. `IN` with a list can still use the index. (The same rule applies in PostgreSQL and MySQL; there you can create an expression index such as `ON t (abs(user_id))`.)

## [417. Connection Pooling](../../python-notes/14-performance/417-connection-pooling.md)

**Q1. Why use a connection pool?**

**A.** Opening a connection is slow and expensive for the database. A pool reuses connections, cuts latency, limits the number of connections, and queues requests during spikes instead of crashing the database.

**Q2. What do `pool_size`, `max_overflow`, `pool_timeout` mean?**

**A.** `pool_size` is the number of connections kept open. `max_overflow` is how many extra temporary connections are allowed beyond it. `pool_timeout` is how long a request waits for a free connection before raising an error.

**Q3. What is `pool_pre_ping` and `pool_recycle`?**

**A.** `pool_pre_ping=True` issues a cheap test before handing out a connection and replaces it if the database closed it (after restarts or idle timeouts). `pool_recycle=N` closes connections older than N seconds to avoid server-side or firewall timeouts.

**Q4. Is a pool shared across worker processes?**

**A.** No. Each process (gunicorn worker, Celery worker) has its own pool; after `fork`, create engines in the child or call `engine.dispose()`. Use PgBouncer for a pool shared by all processes.

**Q5. What are symptoms of a connection leak?**

**A.** Requests hang and then raise `QueuePool limit ... reached, connection timed out`, while the database shows many idle connections. Fix by always using `with` blocks / `finally: close()` and by checking `engine.pool.status()`.

**Q. Tricky interview question**

**Q**: What does this print?

```python
engine = create_engine(f"sqlite:///{path}", pool_size=1, max_overflow=0, pool_timeout=0.2)
c1 = engine.connect()
try:
    engine.connect()
except Exception as e:
    print(type(e).__name__)
c1.close()
with engine.connect() as c2:
    print(c2.execute(text("SELECT 7")).scalar())
print(engine.pool.checkedout())
```

**A.**

```
TimeoutError
7
0
```
With one connection allowed and no overflow, the second `connect()` waits 0.2 s and raises `sqlalchemy.exc.TimeoutError` (not the built-in `TimeoutError`). After `c1.close()` the connection returns to the pool, so the next `connect()` works, and after the `with` block nothing is checked out. `close()` on a pooled connection does not close the socket; it returns it to the pool.

## [418. Lazy Evaluation](../../python-notes/14-performance/418-lazy-evaluation.md)

**Q1. Lazy vs eager evaluation?**

**A.** Eager computes everything immediately and stores it (list comprehension). Lazy computes each value when requested and usually stores nothing (generator). Lazy saves memory and supports infinite or very large streams; eager allows indexing, `len()` and repeated iteration.

**Q2. What is `functools.cached_property`?**

**A.** A decorator that runs the method once on first access and stores the result in the instance `__dict__`, so later accesses are plain attribute reads. Use it for expensive derived values. (It does not work on classes using `__slots__` without a `__dict__`.)

**Q3. Are `map`, `filter`, `zip`, `range`, `dict.items()` lazy in Python 3?**

**A.** `map`, `filter`, `zip` return one-shot lazy iterators. `range` is a lazy sequence that can be iterated repeatedly. `dict.items()` is a live view, not a copy. In Python 2 `map`/`filter`/`zip` returned lists.

**Q4. How do you lazily import a heavy module?**

**A.** Import inside the function that needs it, or use module `__getattr__` (PEP 562), or `importlib.util.LazyLoader`. Python 3.15 is expected to add explicit lazy imports (PEP 810); check your version before relying on it.

**Q5. What are the dangers of lazy evaluation?**

**A.** One-shot iterators, late binding of variables, errors appearing far from where the code was written (an exception surfaces when consumed), side effects that never run, and resources (files, DB cursors) closing before the generator is consumed.

**Q. Tricky interview question**

**Q**: What does this print?

```python
x = 1
g = (x * i for i in range(3))
x = 10
print(list(g))

y = [1, 2, 3]
g2 = (v for v in y)
y.append(4)
print(list(g2))

y2 = [1, 2, 3]
g3 = (v for v in y2)
y2 = [9]
print(list(g3))

m = map(print, ["a", "b"])
print("before")
list(m)
```

**A.**

```
[0, 10, 20]
[1, 2, 3, 4]
[1, 2, 3]
before
a
b
```
In a generator expression only the outermost iterable (`range(3)`, `y`, `y2`) is evaluated immediately; everything else, such as `x`, is looked up when the values are consumed, so `x = 10` is seen. `g2` keeps a reference to the same list, so the append is visible. Rebinding `y2` to a new list does not affect `g3`, which holds the old object. `map` does nothing until it is consumed, so "before" prints first.

## [419. __slots__ Optimization](../../python-notes/14-performance/419-slots-optimization.md)

**Q1. What does `__slots__` actually do?**

**A.** It replaces the per-instance `__dict__` with fixed-position storage. Python creates a descriptor on the class for each name. Instances become smaller and attribute access slightly faster, but you cannot add attributes not listed.

**Q2. When is `__slots__` worth it?**

**A.** When you create very many instances (100k+) of a small class. Measure first with `tracemalloc` or `sys.getsizeof`. For a few objects it only adds restrictions.

**Q3. What is the easiest way to use slots with dataclasses?**

**A.** `@dataclass(slots=True)` (Python 3.10+). It generates `__slots__` for you. Note that it creates a new class, so `super()` without arguments inside methods needs care, and default values work normally.

**Q4. Does `__slots__` inherit?**

**A.** Partially. A subclass without `__slots__` gets a `__dict__` again. A subclass that declares `__slots__` should list only new names. Multiple inheritance from two classes that both have non-empty slots raises a layout conflict TypeError.

**Q5. Does `__slots__` help pickling, weakrefs, or `vars(obj)`?**

**A.** No, it makes them harder: `vars(obj)` fails (no `__dict__`), weakrefs need `__weakref__` in slots, and old pickle protocols need `__getstate__`. Modern pickle (protocol 2+) handles slots automatically.

**Q. Tricky interview question**

```python
# What will this output?
class A:
    __slots__ = ("x",)                        # A has slots
class B(A):                                   # B forgets __slots__
    pass
b = B()
b.y = 1                                       # works?
print(hasattr(A(), "__dict__"), hasattr(b, "__dict__"))
try:
    class C:
        __slots__ = ("x",)
        x = 5                                 # class attr with same name
except ValueError as e:
    print(e)
```

**A.** First line: `False True`. `A` has slots so no `__dict__`, but `B` does not declare `__slots__`, so Python gives `B` a normal `__dict__`; `b.y = 1` therefore works and `hasattr(b, '__dict__')` is True. Second line: defining `C` raises `ValueError: 'x' in __slots__ conflicts with class variable` at class-creation time, because the slot descriptor and the class attribute `x` would clash.

## [420. String Concatenation Performance](../../python-notes/14-performance/420-string-concatenation-performance.md)

**Q1. Why is `"".join(list)` faster than `+=` in a loop?**

**A.** `join` computes the total length first, allocates one buffer and copies each piece once: O(n). Repeated `+=` can copy the growing string each time: O(n²) in the worst case.

**Q2. If CPython optimizes `+=`, why not rely on it?**

**A.** It only works when the string has a single reference, it is not in the language spec, PyPy and other implementations do not do it, and it silently stops working when code changes (e.g. another variable holds the string, or it is an attribute or a dict item).

**Q3. When would you use `io.StringIO` instead of `join`?**

**A.** When code writes in many places or passes a file-like object to an API (`csv.writer`, `print(..., file=buf)`, `json.dump`). It gives a file interface with fast appends.

**Q4. Is `+` between just two strings slow?**

**A.** No. A single concatenation is one copy. The problem is repeated concatenation in loops. For a few values, f-strings are the most readable.

**Q5. How do you avoid building the full string at all?**

**A.** Stream it: write chunks to a file or a `StreamingResponse` with a generator. Memory stays O(chunk) and users see data sooner.

**Q. Tricky interview question**

```python
# What will this output?
s = ""
for i in range(3):
    s += str(i)
t = s
s += "x"
print(s, t)
print("".join(["a", "b"]) is "ab")   # SyntaxWarning in 3.8+, do not use 'is' on strings
```

**A.** `012x 012`. When `t = s` is executed, the string has two references, so the CPython in-place trick cannot apply to the next `+=`; Python builds a new string and `t` keeps the old value. Strings are immutable, so `t` is never changed. The last line prints `False` in practice, because `join` creates a new object, and `is` compares identity, not equality (Python also emits a `SyntaxWarning`: use `==`).
