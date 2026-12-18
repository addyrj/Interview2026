# Interview Classics Q&A

## Important scenario Q&A

**Q. How would you explain mutable versus immutable using a real debugging case?**

**A.** Show which object was shared, which operation mutated it and why another caller observed the change. Verify with a fixture that unexpected aliasing is removed.

## [Q291. list vs tuple](../../py-practice/12-interview-classics/291-list-vs-tuple.md)

**Q.**

What are the differences between a `list` and a `tuple`? When do you choose each?

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import sys  # for getsizeof

lst = [1, 2, 3]  # Step 1: mutable list
tup = (1, 2, 3)  # Step 2: immutable tuple

lst.append(4)  # lists can grow
lst[0] = 99  # and items can change

# ============================================
# TEST CASES
# ============================================
print(lst)  # Expected: [99, 2, 3, 4]
try:
    tup[0] = 99  # try to modify the tuple
except TypeError as e:  # tuples reject item assignment
    print(e)  # Expected: 'tuple' object does not support item assignment

print(sys.getsizeof([1, 2, 3]), sys.getsizeof((1, 2, 3)))  # Expected: 88 64 (tuple smaller; exact sizes vary by build)

grid = {(0, 0): "origin", (1, 2): "point"}  # tuple as dict key
print(grid[(1, 2)])  # Expected: point
try:
    {[1, 2]: "x"}  # list as dict key
except TypeError as e:  # lists are unhashable
    print(e)  # Expected: unhashable type: 'list'

print(hash((1, 2)) == hash((1, 2)))  # Expected: True (hashable)
```

Immutability lets a tuple compute a stable hash, so it works as a dict key or set member; a list can change, so it can't. Tuples also signal "fixed record" (e.g. coordinates), lists signal "collection that grows".
हिंदी: Immutable = hashable; इसलिए fixed data के लिए tuple, बदलने वाले data के लिए list।

## [Q292. Mutable vs Immutable](../../py-practice/12-interview-classics/292-mutable-vs-immutable.md)

**Q.**

What is the difference between mutable and immutable types in Python? Show how it affects `id()` and function arguments.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
s = "hi"  # Step 1: immutable str
old_id = id(s)  # remember identity
s += "!"  # Step 2: creates a NEW string
same_str = id(s) == old_id  # compare identities

nums = [1, 2]  # Step 3: mutable list
old_list_id = id(nums)  # remember identity
nums += [3]  # Step 4: in-place extend
same_list = id(nums) == old_list_id  # compare identities


def add_item(items: list[int], n: int) -> None:  # Step 5: function that mutates its argument
    items.append(n)  # changes the caller's list


def add_one(x: int) -> int:  # Step 6: function on immutable
    x += 1  # rebinds local name only
    return x  # return new value


# ============================================
# TEST CASES
# ============================================
print(s, same_str)  # Expected: hi! False
print(nums, same_list)  # Expected: [1, 2, 3] True
data = [1]  # list to pass
add_item(data, 2)  # mutate in function
print(data)  # Expected: [1, 2]
n = 5  # int to pass
add_one(n)  # result discarded
print(n)  # Expected: 5 (unchanged)
d = {"a": 1}  # dict is mutable
d["b"] = 2  # in-place change
print(d)  # Expected: {'a': 1, 'b': 2}
```

`str +=` builds a new object and rebinds the name, while `list +=` calls `__iadd__` and mutates in place. So a function can change a passed list but never a passed int or str.
हिंदी: Mutable object function में बदलता है तो caller को भी दिखता है, immutable का नहीं।

## [Q293. Shallow vs Deep Copy](../../py-practice/12-interview-classics/293-shallow-vs-deep-copy.md)

**Q.**

What is the difference between assignment, shallow copy and deep copy? Show it with a nested list.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import copy  # stdlib copy module

original = [[1, 2], [3, 4]]  # Step 1: nested list

alias = original  # Step 2: same object
shallow = copy.copy(original)  # Step 3: new outer list, same inner lists
deep = copy.deepcopy(original)  # Step 4: fully independent copy

original[0].append(99)  # Step 5: mutate an INNER list

# ============================================
# TEST CASES
# ============================================
print(alias)  # Expected: [[1, 2, 99], [3, 4]]
print(shallow)  # Expected: [[1, 2, 99], [3, 4]]  (inner list shared)
print(deep)  # Expected: [[1, 2], [3, 4]]  (unaffected)
print(shallow is original, shallow[0] is original[0])  # Expected: False True
print(deep[0] is original[0])  # Expected: False

original.append([5])  # mutate the OUTER list
print(len(original), len(shallow), len(deep))  # Expected: 3 2 2
```

`copy.copy` creates a new outer list but copies only references to the inner lists. `deepcopy` walks the structure and clones each object (and handles cycles with a memo dict). `list[:]`, `.copy()` and `list()` are all shallow.
हिंदी: `[:]`, `.copy()`, `list()` सब shallow हैं — nested data के लिए `deepcopy` चाहिए।

## [Q294. is vs ==](../../py-practice/12-interview-classics/294-is-vs-equals.md)

**Q.**

What is the difference between `is` and `==`? When must you use `is`?

**A.**

```python
# ============================================
# SOLUTION
# ============================================
a = [1, 2, 3]  # Step 1: a list
b = [1, 2, 3]  # Step 2: another list with equal content
c = a  # Step 3: alias of a

# ============================================
# TEST CASES
# ============================================
print(a == b, a is b)  # Expected: True False (equal values, different objects)
print(a == c, a is c)  # Expected: True True
print(id(a) == id(c))  # Expected: True

x = None  # singleton
print(x is None)  # Expected: True (correct way to check None)

class AlwaysEqual:  # custom __eq__
    def __eq__(self, other: object) -> bool:
        return True  # claims equality with everything

print(AlwaysEqual() == None, AlwaysEqual() is None)  # Expected: True False (== can be overridden, is cannot)

m, n = 256, 256  # small ints are cached (-5..256)
print(m is n)  # Expected: True
big1 = int("1000")  # built at runtime
big2 = int("1000")  # another runtime int
print(big1 == big2, big1 is big2)  # Expected: True False
```

`is` compares object identity and cannot be overridden; `==` can be customised. CPython caches small ints and interns some strings, so `is` on numbers/strings may work by accident - never rely on it.
हिंदी: Value compare के लिए `==`; `is` सिर्फ None/True/False जैसे singletons के लिए।

## [Q295. *args and **kwargs](../../py-practice/12-interview-classics/295-args-and-kwargs.md)

**Q.**

What do `*args` and `**kwargs` mean? Write a function that accepts any positional and keyword arguments, and show how `*` / `**` also unpack on the call side.

```python
def report(*args, **kwargs):
    ...

report(1, 2, x=10, y=20)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

def report(first: int, *args: int, sep: str = "-", **kwargs: int) -> str:
    # first: normal param; args: extra positionals; sep: keyword-only (after *args); kwargs: rest
    print(type(args).__name__, args)          # args is always a tuple
    print(type(kwargs).__name__, kwargs)      # kwargs is always a dict
    parts = [first, *args]                    # build one list from first + extras
    return sep.join(map(str, parts))          # join them using the keyword-only separator


# ============================================
# TEST CASES
# ============================================

print(report(1, 2, 3, x=10, y=20))   # extras: (2, 3) and {'x': 10, 'y': 20}
print(report(1))                     # no extras: () and {}
print(report(1, 2, sep="+"))         # sep is keyword-only, so it is NOT swallowed by kwargs

nums = [4, 5, 6]                     # a list to unpack
opts = {"sep": "/", "z": 1}          # a dict to unpack
print(report(*nums, **opts))         # same as report(4, 5, 6, sep="/", z=1)

# Expected output:
# tuple (2, 3)
# dict {'x': 10, 'y': 20}
# 1-2-3
# tuple ()
# dict {}
# 1
# tuple (2,)
# dict {}
# 1+2
# tuple (5, 6)
# dict {'z': 1}
# 4/5/6
```

The names `args`/`kwargs` are only convention; the `*` and `**` do the work. Parameters after `*args` become keyword-only, which is why `sep` is never captured by `kwargs`. On the call side `*` unpacks any iterable and `**` unpacks a mapping.
हिंदी: नाम convention है, असली जादू `*` और `**` का है; `*args` के बाद वाले params keyword-only होते हैं।

## [Q296. Decorators — real use case](../../py-practice/12-interview-classics/296-decorators-real-use-case.md)

**Q.**

Explain decorators with a REAL use case. Write a `retry(times)` decorator that re-runs a flaky function, keeps its name/docstring, and works with arguments.

```python
# NOT RUN (question stub)
@retry(times=3)
def flaky_call() -> str:
    ...
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

import functools                                   # for wraps
from typing import Callable, Any                   # type hints


def retry(times: int) -> Callable:                 # decorator FACTORY: takes config
    def decorator(fn: Callable) -> Callable:       # real decorator: takes the function
        @functools.wraps(fn)                       # copy __name__, __doc__ onto wrapper
        def wrapper(*args: Any, **kwargs: Any) -> Any:  # accept any arguments
            last_exc: Exception | None = None      # remember the last failure
            for attempt in range(1, times + 1):    # try up to `times` times
                try:
                    return fn(*args, **kwargs)     # success: return immediately
                except Exception as exc:           # failure: store and retry
                    last_exc = exc                 # keep the exception
                    print(f"attempt {attempt} failed: {exc}")  # show progress
            raise last_exc                         # all attempts failed: re-raise
        return wrapper                             # replace fn with wrapper
    return decorator                               # @retry(3) returns this decorator


# ============================================
# TEST CASES
# ============================================

calls = {"n": 0}                                   # counter to simulate flakiness

@retry(times=3)
def flaky_call(name: str) -> str:
    """Fails twice, then succeeds."""
    calls["n"] += 1                                # count calls
    if calls["n"] < 3:                             # first two calls fail
        raise ConnectionError(f"boom {calls['n']}")
    return f"hello {name}"                         # third call works

print(flaky_call("ada"))                           # retried transparently
print(flaky_call.__name__, "|", flaky_call.__doc__)  # metadata preserved by wraps

# Expected output:
# attempt 1 failed: boom 1
# attempt 2 failed: boom 2
# hello ada
# flaky_call | Fails twice, then succeeds.
```

`@retry(times=3)` first CALLS `retry(3)`, which returns `decorator`; that is then applied to the function. The wrapper closes over `fn` and `times`, and `functools.wraps` keeps introspection (`__name__`, `__doc__`) intact.
हिंदी: `@retry(3)` पहले retry(3) call होता है, फिर उसका result function पर लगता है; `wraps` metadata बचाता है।

## [Q297. Generators vs iterators](../../py-practice/12-interview-classics/297-generators-vs-iterators.md)

**Q.**

What is the difference between an iterable, an iterator and a generator? Implement the same countdown as a class-based iterator and as a generator, and show what happens when you iterate twice.

```python
# NOT RUN (question stub)
for n in Countdown(3):
    print(n)          # 3 2 1
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

from collections.abc import Iterator, Iterable      # ABCs for hints


class Countdown:                                    # iterable AND iterator in one class
    def __init__(self, start: int) -> None:
        self.current = start                        # state lives on the object

    def __iter__(self) -> "Countdown":
        return self                                 # an iterator returns itself

    def __next__(self) -> int:
        if self.current <= 0:                       # nothing left
            raise StopIteration                     # signal the end
        value = self.current                        # value to hand out
        self.current -= 1                           # advance state
        return value                                # return current value


def countdown(start: int) -> Iterator[int]:         # same thing as a generator
    while start > 0:                                # loop until done
        yield start                                 # pause here, hand out value
        start -= 1                                  # resume here on next()


# ============================================
# TEST CASES
# ============================================

print(list(Countdown(3)))                           # class-based
print(list(countdown(3)))                           # generator-based

gen = countdown(2)                                  # create generator (nothing runs yet)
print(next(gen), next(gen))                         # manual stepping
try:
    next(gen)                                       # exhausted
except StopIteration:
    print("StopIteration")

print(list(gen))                                    # second pass over an exhausted generator

nums = [1, 2, 3]                                    # a LIST is iterable, not an iterator
print(iter(nums) is nums, iter(gen) is gen)         # list makes a NEW iterator, generator returns itself
print(sum(1 for _ in nums), sum(1 for _ in nums))   # lists can be looped repeatedly

# Expected output:
# [3, 2, 1]
# [3, 2, 1]
# 2 1
# StopIteration
# []
# False True
# 3 3
```

`for` calls `iter(obj)` once, then `next()` until `StopIteration`. A generator function returns a generator object whose frame is suspended at each `yield`, so it is lazy and uses O(1) memory, but it is exhausted after one pass.
हिंदी: `for` पहले `iter()` फिर बार-बार `next()` चलाता है; generator lazy है और एक ही बार चलता है।

## [Q298. The GIL](../../py-practice/12-interview-classics/298-the-gil.md)

**Q.**

What is the GIL? Prove with code that threads do NOT speed up CPU-bound work in CPython but DO speed up I/O-bound work, and show how to get real CPU parallelism.

```python
# NOT RUN (question stub)
# 4 CPU tasks in 4 threads: faster than sequential?  4 sleeping tasks in 4 threads?
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

import sys, time                                    # timing + build info
from concurrent.futures import ThreadPoolExecutor   # thread pool

def cpu(n: int) -> int:
    total = 0                                       # accumulator
    for i in range(n):                              # pure-Python loop holds the GIL
        total += i * i                              # CPU work
    return total

def timed(label: str, fn) -> float:
    start = time.perf_counter()                     # start clock
    fn()                                            # run the work
    took = time.perf_counter() - start              # elapsed seconds
    print(f"{label:<22} {took:.2f}s")               # show timing (varies per machine)
    return took

N = 3_000_000                                       # work per task

# ============================================
# TEST CASES
# ============================================

print("GIL enabled:", sys._is_gil_enabled())        # 3.13 API; True on the standard build
seq = timed("cpu sequential x4", lambda: [cpu(N) for _ in range(4)])
def threaded():
    with ThreadPoolExecutor(4) as ex:               # 4 threads
        list(ex.map(cpu, [N] * 4))                  # same 4 tasks
thr = timed("cpu 4 threads", threaded)

def io(_: int) -> None:
    time.sleep(0.2)                                 # sleeping releases the GIL
seq_io = timed("io sequential x4", lambda: [io(0) for _ in range(4)])
def threaded_io():
    with ThreadPoolExecutor(4) as ex:               # 4 threads
        list(ex.map(io, range(4)))                  # sleeps overlap
thr_io = timed("io 4 threads", threaded_io)

print("cpu threads no real speedup:", thr > seq * 0.7)  # no real speedup for CPU
print("io threads much faster:", thr_io < seq_io / 2)   # big speedup for I/O

# Expected output (timings VARY per machine; the ordering is what matters):
# GIL enabled: True
# cpu sequential x4      0.51s
# cpu 4 threads          0.48s      <- about the same as sequential
# io sequential x4       0.82s
# io 4 threads           0.21s      <- ~4x faster
# cpu threads no real speedup: True
# io threads much faster: True
```

The GIL protects CPython's reference counts and internals. A running thread gives the lock up on blocking I/O or after a switch interval, so waiting threads interleave, but two threads never run Python bytecode at the same instant. Python 3.13 has an optional free-threaded build (no GIL), but the default build still has it.
हिंदी: Threads I/O wait में overlap होते हैं, CPU loop में नहीं; CPU parallelism के लिए processes चाहिए।

## [Q299. Threading vs multiprocessing vs asyncio](../../py-practice/12-interview-classics/299-threading-vs-multiprocessing-vs-asyncio.md)

**Q.**

Run 5 simulated network calls (0.3s each) using threads, processes and asyncio, and explain when to pick each one.

```python
# NOT RUN (question stub)
# fetch("a"), fetch("b"), ... -> how long does each approach take?
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

import asyncio, time                                          # async + timing
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor  # pools

def fetch_sync(name: str) -> str:
    time.sleep(0.3)                                           # simulated blocking I/O
    return f"{name}:ok"                                       # fake response

async def fetch_async(name: str) -> str:
    await asyncio.sleep(0.3)                                  # simulated NON-blocking I/O
    return f"{name}:ok"                                       # fake response

async def run_asyncio(names: list[str]) -> list[str]:
    return await asyncio.gather(*(fetch_async(n) for n in names))  # all concurrently

def timed(label: str, fn) -> list[str]:
    start = time.perf_counter()                               # start clock
    result = fn()                                             # run strategy
    print(f"{label:<12} {time.perf_counter() - start:.1f}s {result}")  # timing varies
    return result

if __name__ == "__main__":                                    # needed for processes (spawn)
    names = ["a", "b", "c", "d", "e"]                         # 5 "requests"

    # ============================================
    # TEST CASES
    # ============================================

    timed("sequential", lambda: [fetch_sync(n) for n in names])        # baseline: ~1.5s

    def threads() -> list[str]:
        with ThreadPoolExecutor(5) as ex:                     # 5 threads
            return list(ex.map(fetch_sync, names))            # overlap the sleeps
    timed("threads", threads)

    def procs() -> list[str]:
        with ProcessPoolExecutor(5) as ex:                    # 5 processes
            return list(ex.map(fetch_sync, names))            # works, but heavy startup
    timed("processes", procs)

    timed("asyncio", lambda: asyncio.run(run_asyncio(names))) # 1 thread, 5 tasks

# Expected output (timings VARY; sequential ~1.5s, threads/asyncio ~0.3s, processes higher from startup cost):
# sequential   1.5s ['a:ok', 'b:ok', 'c:ok', 'd:ok', 'e:ok']
# threads      0.3s ['a:ok', 'b:ok', 'c:ok', 'd:ok', 'e:ok']
# processes    0.5s ['a:ok', 'b:ok', 'c:ok', 'd:ok', 'e:ok']
# asyncio      0.3s ['a:ok', 'b:ok', 'c:ok', 'd:ok', 'e:ok']
```

For waiting, all three overlap the sleeps, so they take ~0.3s instead of 1.5s. The difference is cost and scale: asyncio tasks are cheap (thousands fit), threads cost ~MBs each and need locks, processes are heavy but the only option for CPU-bound Python code.
हिंदी: Waiting में तीनों तेज़ हैं; फर्क cost और scale का है; CPU काम सिर्फ processes में parallel चलता है।

## [Q300. __init__ vs __new__](../../py-practice/12-interview-classics/300-init-vs-new.md)

**Q.**

What is the difference between `__new__` and `__init__`? In what order are they called, and when would you override `__new__`? Implement a Singleton with it.

```python
# NOT RUN (question stub)
a = Config()
b = Config()
print(a is b)     # want: True
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

class Config:
    _instance: "Config | None" = None               # cache for the one instance

    def __new__(cls, *args, **kwargs):
        print("__new__ called")                     # step 1: creation
        if cls._instance is None:                   # first time only
            cls._instance = super().__new__(cls)    # really allocate the object
        return cls._instance                        # always hand back the same object

    def __init__(self, name: str = "default") -> None:
        print("__init__ called")                    # step 2: initialisation
        self.name = name                            # NOTE: runs on EVERY Config(...) call


# ============================================
# TEST CASES
# ============================================

a = Config("first")                                 # __new__ then __init__
b = Config("second")                                # __new__ again, __init__ again
print(a is b)                                       # same object
print(a.name)                                       # __init__ overwrote the name

# Expected output:
# __new__ called
# __init__ called
# __new__ called
# __init__ called
# True
# second
```

`Config(...)` runs `type.__call__`, which calls `__new__` and, only if it returns an instance of `cls`, then calls `__init__` on it. Returning the cached object makes both variables point to one instance, but `__init__` still re-runs each time.
हिंदी: `Config()` पहले `__new__` चलाता है, फिर (अगर cls का instance मिला) `__init__`; singleton में `__init__` हर बार चलता है।

## [Q301. Instance vs class vs static methods](../../py-practice/12-interview-classics/301-instance-vs-class-vs-static-methods.md)

**Q.**

Explain instance methods, `@classmethod` and `@staticmethod`. Show what each receives, and give a real use for each (hint: alternative constructors).

```python
# NOT RUN (question stub)
class User: ...
User("ada", 30)                 # normal
User.from_string("ada-30")      # alternative constructor
User.is_adult(30)               # utility
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

class User:
    count = 0                                       # class-level counter

    def __init__(self, name: str, age: int) -> None:
        self.name = name                            # per-instance data
        self.age = age                              # per-instance data
        User.count += 1                             # shared across all instances

    def greet(self) -> str:                         # INSTANCE method: needs an object
        return f"Hi, {self.name}"                   # uses instance state

    @classmethod
    def from_string(cls, text: str) -> "User":      # CLASS method: gets the class
        name, age = text.split("-")                 # parse "ada-30"
        return cls(name, int(age))                  # cls (not User) so subclasses work

    @staticmethod
    def is_adult(age: int) -> bool:                 # STATIC method: no self / cls
        return age >= 18                            # pure utility, no state needed


class Admin(User):                                  # subclass to show cls behaviour
    pass


# ============================================
# TEST CASES
# ============================================

u = User("ada", 30)                                 # normal construction
print(u.greet())                                    # bound to u
print(User.greet(u))                                # same call written explicitly

v = User.from_string("bob-17")                      # alternative constructor
print(v.name, v.age)                                # parsed values
print(User.is_adult(v.age), u.is_adult(30))         # callable via class or instance

a = Admin.from_string("eve-40")                     # cls is Admin here
print(type(a).__name__, User.count)                 # right subclass, 3 users created

# Expected output:
# Hi, ada
# Hi, ada
# bob 17
# False True
# Admin 3
```

Functions in a class are descriptors: accessing them on an instance binds `self`; `@classmethod` binds the class instead; `@staticmethod` returns the raw function unchanged. Because `from_string` uses `cls(...)`, `Admin.from_string` builds an `Admin`, not a `User`.
हिंदी: Descriptor binding से `self`/`cls` मिलता है; `cls(...)` इस्तेमाल करने से subclass भी सही बनता है।

## [Q302. MRO (Method Resolution Order)](../../py-practice/12-interview-classics/302-mro.md)

**Q.**

What is the MRO? What does the following print, and how does Python decide the order?

```python
class A: ...
class B(A): ...
class C(A): ...
class D(B, C): ...
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
class A:  # Step 1: root of the diamond
    def hello(self) -> str:
        return "A"  # base implementation


class B(A):  # Step 2: left branch
    def hello(self) -> str:
        return "B>" + super().hello()  # delegate to next in MRO


class C(A):  # Step 3: right branch
    def hello(self) -> str:
        return "C>" + super().hello()  # delegate to next in MRO


class D(B, C):  # Step 4: diamond bottom
    def hello(self) -> str:
        return "D>" + super().hello()  # next in MRO is B


# ============================================
# TEST CASES
# ============================================
print([k.__name__ for k in D.__mro__])  # Expected: ['D', 'B', 'C', 'A', 'object']
print(D().hello())  # Expected: D>B>C>A  (A is called once, after both B and C)
print(D.mro() == list(D.__mro__))  # Expected: True
```

Impossible order: listing a base before its own subclass fails.

```python
try:
    class A: ...  # base
    class B(A): ...  # child of A
    class X(A, B): ...  # A before B is inconsistent
except TypeError as e:
    print(e)  # Expected: Cannot create a consistent method resolution order (MRO) for bases A, B
```

C3 merges the parents' linearizations so a class always comes before its bases and the order of the base list is respected. `super()` follows the MRO of the instance's class, not the class where it is written, so each class runs exactly once.
हिंदी: `super()` अगली class को MRO से चुनता है, सीधे parent से नहीं — इसलिए A सिर्फ एक बार चलता है।

## [Q303. Comprehension vs map/filter](../../py-practice/12-interview-classics/303-comprehension-vs-map-filter.md)

**Q.**

Square the even numbers of a list using (a) a list comprehension and (b) `map`/`filter`. Which is preferred and why?

**A.**

```python
# ============================================
# SOLUTION
# ============================================
nums = [1, 2, 3, 4, 5, 6]  # input data

comp = [n * n for n in nums if n % 2 == 0]  # Step 1: comprehension -> list
mf = map(lambda n: n * n, filter(lambda n: n % 2 == 0, nums))  # Step 2: lazy map/filter chain

# ============================================
# TEST CASES
# ============================================
print(comp)  # Expected: [4, 16, 36]
print(type(mf).__name__)  # Expected: map  (lazy, nothing computed yet)
print(list(mf))  # Expected: [4, 16, 36]
print(list(mf))  # Expected: []  (iterator is exhausted)

print(list(map(str, nums)))  # Expected: ['1', '2', '3', '4', '5', '6'] (map shines with a built-in)
print(list(map(lambda a, b: a + b, [1, 2], [10, 20])))  # Expected: [11, 22] (map over 2 iterables)
print(list(filter(None, [0, 1, "", "a", None])))  # Expected: [1, 'a'] (filter(None) drops falsy)
```

A comprehension is one readable expression and builds a list immediately. `map`/`filter` return one-shot iterators, so you must wrap them in `list()` and can't reuse them. Python style (PEP 8 culture) prefers comprehensions over `lambda` chains.
हिंदी: Lambda chain से comprehension साफ़ पढ़ी जाती है — इसलिए वही preferred है।

## [Q304. Pass by Object Reference](../../py-practice/12-interview-classics/304-pass-by-object-reference.md)

**Q.**

Is Python pass-by-value or pass-by-reference? Predict the output.

```python
def f(lst, n):
    lst.append(1)
    n += 1
    lst = [99]

a, k = [], 0
f(a, k)
print(a, k)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
def f(lst: list[int], n: int) -> None:
    lst.append(1)  # Step 1: mutates the SAME list the caller passed
    n += 1  # Step 2: int is immutable -> rebinds local n only
    lst = [99]  # Step 3: rebinds local name; caller's list untouched


a: list[int] = []  # caller's list
k = 0  # caller's int
f(a, k)  # call

# ============================================
# TEST CASES
# ============================================
print(a, k)  # Expected: [1] 0

def show_ids(x: list[int]) -> bool:
    return id(x) == id(a)  # same object inside the function?

print(show_ids(a))  # Expected: True (no copy made)

def reassign(x: list[int]) -> list[int]:
    x = x + [5]  # '+' builds a NEW list -> local rebinding
    return x  # return it so caller can use it

print(reassign(a), a)  # Expected: [1, 5] [1]

def extend(x: list[int]) -> None:
    x += [5]  # '+=' mutates in place
    
extend(a)  # call
print(a)  # Expected: [1, 5]
```

Arguments are names bound to the caller's objects. `append`/`+=` change the shared object; `=`/`+` rebind the local name to a new object. That's why `x += [5]` and `x = x + [5]` behave differently in a function.
हिंदी: `=` सिर्फ local नाम बदलता है, `.append` / `+=` असली object बदलता है।

## [Q305. The with Statement](../../py-practice/12-interview-classics/305-the-with-statement.md)

**Q.**

What does the `with` statement do? Show how it guarantees cleanup and how to build your own context manager two ways.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
class Managed:  # Step 1: class-based context manager
    def __enter__(self) -> "Managed":
        print("enter")  # setup runs first
        return self  # value bound by 'as'

    def __exit__(self, exc_type, exc, tb) -> bool:
        print("exit", exc_type.__name__ if exc_type else None)  # cleanup always runs
        return False  # False -> do not suppress exceptions


# ============================================
# TEST CASES
# ============================================
with Managed() as m:  # normal run
    print("body")  # Expected: enter / body / exit None

try:
    with Managed():  # body raises
        raise ValueError("boom")  # exception inside
except ValueError as e:
    print("caught", e)  # Expected: enter / exit ValueError / caught boom

import io  # in-memory file
with io.StringIO() as buf:  # built-in context managers close themselves
    buf.write("hi")  # use it
print(buf.closed)  # Expected: True
```

`with obj as x:` runs `obj.__enter__()`, binds the result, runs the body, then always calls `obj.__exit__(type, value, tb)`. If `__exit__` returns True the exception is suppressed; otherwise it propagates.
हिंदी: `__exit__` True लौटाए तो exception दब जाता है, वरना आगे बढ़ता है।

## [Q306. Dunder Methods You Must Know](../../py-practice/12-interview-classics/306-dunder-methods-you-must-know.md)

**Q.**

Build a small `Vector` class that works with `print`, `==`, `+`, `*`, `len`, indexing, iteration, `in`, `bool`, `hash` and calling like a function. Which dunder (magic) method powers each of these?

```python
# NOT RUN (question stub)
v = Vector(1, 2)
w = Vector(3, 4)
print(v + w)        # want: <4, 6>
print(2 * v)        # want: Vector(2, 4)
print(len(v), v[0], list(v), 2 in v)
print(bool(Vector(0, 0)), {v: "a"}[Vector(1, 2)])
```

**A.**

```python
from __future__ import annotations                       # allow "Vector" type hints inside the class
from collections.abc import Iterator                     # type for __iter__


class Vector:
    def __init__(self, *items: float) -> None:           # constructor (after __new__)
        self.items = tuple(items)                        # store immutably

    def __repr__(self) -> str:                           # for developers / REPL / debugging
        return f"Vector{self.items}"                     # unambiguous text

    def __str__(self) -> str:                            # for print() / str()
        return "<" + ", ".join(map(str, self.items)) + ">"  # friendly text

    def __eq__(self, other: object) -> bool:             # powers ==
        if not isinstance(other, Vector):                # different type?
            return NotImplemented                        # let Python try the other side
        return self.items == other.items                 # compare contents

    def __hash__(self) -> int:                           # needed because we defined __eq__
        return hash(self.items)                          # equal objects -> equal hash

    def __add__(self, other: Vector) -> Vector:          # powers v + w
        return Vector(*(a + b for a, b in zip(self.items, other.items)))  # element-wise add

    def __mul__(self, k: float) -> Vector:               # powers v * 2
        return Vector(*(a * k for a in self.items))      # scale every item

    __rmul__ = __mul__                                   # powers 2 * v (reflected operand)

    def __len__(self) -> int:                            # powers len(v)
        return len(self.items)                           # number of items

    def __getitem__(self, i: int) -> float:              # powers v[i] (and old-style iteration)
        return self.items[i]                             # delegate to the tuple

    def __iter__(self) -> Iterator[float]:               # powers for-loops / list(v)
        return iter(self.items)                          # tuple iterator

    def __contains__(self, x: float) -> bool:            # powers `x in v`
        return x in self.items                           # membership test

    def __bool__(self) -> bool:                          # powers bool(v) / if v:
        return any(self.items)                           # False if all zeros

    def __call__(self, scale: float) -> Vector:          # powers v(3): instance acts like a function
        return self * scale                              # reuse __mul__


# ============================================
# TEST CASES
# ============================================
v, w = Vector(1, 2), Vector(3, 4)                        # two sample vectors
print(v + w)                                             # __add__ then __str__
print(repr(2 * v))                                       # __rmul__ then __repr__
print(len(v), v[0], list(v), 2 in v)                     # __len__, __getitem__, __iter__, __contains__
print(bool(Vector(0, 0)), bool(v))                       # __bool__
print({v: "a"}[Vector(1, 2)])                            # __eq__ + __hash__ make it a dict key
print(v == Vector(1, 2), v == (1, 2))                    # NotImplemented -> falls back to False
print(v(10))                                             # __call__

# Expected output:
# <4, 6>
# Vector(2, 4)
# 2 1 [1, 2] True
# False True
# a
# True False
# <10, 20>
```

The interpreter translates syntax into calls on `type(obj)`: `+` -> `__add__`, and `2 * v` -> `int.__mul__` returns `NotImplemented`, so Python tries `Vector.__rmul__`. Defining `__eq__` sets `__hash__` to `None` unless you also define it, so both go together.
हिंदी: `__eq__` लिखो तो `__hash__` भी लिखो, वरना object unhashable हो जाता है; `NotImplemented` return करने से Python दूसरी तरफ try करता है।

## [Q307. Memory Management and Garbage Collection](../../py-practice/12-interview-classics/307-memory-management-and-garbage-collection.md)

**Q.**

How does CPython free memory? Show reference counting in action, show a reference cycle that refcounting alone cannot free, and show how the cyclic garbage collector and `weakref` help.

```python
# NOT RUN (question stub)
import sys
a = []
b = a
print(sys.getrefcount(a))   # what number, and why?
del b
```

**A.**

```python
import gc                                               # cyclic garbage collector control
import sys                                              # getrefcount
import weakref                                          # references that do not keep objects alive


class Node:
    def __init__(self, name: str) -> None:               # simple node
        self.name = name                                 # label
        self.other: "Node | None" = None                 # slot to build a cycle

    def __del__(self) -> None:                           # finalizer: runs just before memory is freed
        print(f"freed {self.name}")                      # proof of destruction


# 1) Reference counting
a: list = []                                             # refcount: 1 (name a) + 1 (getrefcount arg)
print(sys.getrefcount(a))                                # 2
b = a                                                    # another name -> +1
print(sys.getrefcount(a))                                # 3
del b                                                    # name removed -> -1
print(sys.getrefcount(a))                                # 2 again

# 2) Immediate free when the count reaches 0
x = Node("x")                                            # one reference
del x                                                    # count -> 0 -> __del__ runs RIGHT NOW

# 3) Reference cycle: refcount never reaches 0
gc.disable()                                             # stop automatic collection for the demo
m, n = Node("m"), Node("n")                              # two nodes
m.other, n.other = n, m                                  # m -> n -> m cycle
del m, n                                                 # names gone, but each still referenced by the other
print("after del (cycle still alive)")                   # nothing was freed yet
print("collected:", gc.collect())                        # cyclic GC finds and frees them
gc.enable()                                              # restore default behaviour

# Expected output:
# 2
# 3
# 2
# freed x
# after del (cycle still alive)
# freed m
# freed n
# collected: 9   (count varies by version: includes the nodes AND their __dict__s etc.)
```

`sys.getrefcount` shows one extra reference because passing `a` as an argument creates a temporary one. `x` hits zero on `del`, so `__del__` runs immediately; `m` and `n` keep each other at count 1, so only `gc.collect()` (which traces unreachable containers) frees them and returns the number of unreachable objects found (9 here, not 2, because instance dicts and other internals are counted; the exact number varies by version).
हिंदी: Cycle में दोनों objects एक-दूसरे को पकड़े रहते हैं इसलिए count 0 नहीं होता; `gc.collect()` unreachable cycle पहचान कर free करता है।

## [Q308. if __name__ == '__main__'](../../py-practice/12-interview-classics/308-if-name-equals-main.md)

**Q.**

What does `if __name__ == "__main__":` do, and why does it matter when a file is both run as a script and imported as a module? Show the value of `__name__` in both cases.

```python
# NOT RUN (question stub) -- file: tools.py
def add(a, b):
    return a + b

print("tools loaded")     # runs on import too!
print(add(1, 2))
```

**A.**

```python
# ============================================
# SOLUTION  (we create tools.py in a temp dir, then run it both ways)
# ============================================
import pathlib                                           # write files
import subprocess                                        # run python as a child process
import sys                                               # path to the current interpreter
import tempfile                                          # throw-away directory

SOURCE = '''
def add(a, b):
    return a + b                                         # reusable logic

print("__name__ is", __name__)                           # shows how we were loaded

if __name__ == "__main__":                               # only when run directly
    print("running as script:", add(1, 2))               # script behaviour
'''

with tempfile.TemporaryDirectory() as d:                 # temp dir cleaned up automatically
    pathlib.Path(d, "tools.py").write_text(SOURCE)       # create the module file

    run = subprocess.run([sys.executable, "tools.py"],   # python tools.py
                         cwd=d, capture_output=True, text=True)
    print(run.stdout, end="")                            # direct run output

    imp = subprocess.run([sys.executable, "-c", "import tools; print(tools.add(5, 5))"],
                         cwd=d, capture_output=True, text=True)  # import tools
    print(imp.stdout, end="")                            # import output

# Expected output:
# __name__ is __main__
# running as script: 3
# __name__ is tools
# 10
```

The interpreter runs the top-level code of every module it loads; only the entry-point module gets `__name__ = "__main__"`. On import, the `if` block is skipped, so `import tools` defines `add` without printing "running as script".
हिंदी: Import पर पूरा module एक बार चलता है, पर `if __name__ == "__main__"` वाला हिस्सा skip हो जाता है।

## [Q309. Python 2 vs 3 key differences](../../py-practice/12-interview-classics/309-python-2-vs-3-key-differences.md)

**Q.**

Name the key differences between Python 2 and Python 3 and show each one in code. (Python 2 is end-of-life since Jan 2020, but interviewers still ask this.)

Predict the output of each line:
```python
# NOT RUN (question view)
print(7 / 2)
print(7 // 2)
print(type("x"), type(b"x"))
print(range(3))
print({"a": 1}.keys())
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
# Step 1: print is a function (Py2: `print "hi"` statement)
print("hi")                              # needs parentheses in Python 3

# Step 2: true division vs floor division
print(7 / 2)                             # Py3: 3.5 (Py2 gave 3 for ints)
print(7 // 2)                            # floor division, same in both: 3

# Step 3: no int/long split, ints have unlimited size
print(type(10 ** 20))                    # <class 'int'> (Py2 had separate `long`)

# Step 4: str is Unicode, bytes is separate type
print(type("x"), type(b"x"))             # <class 'str'> <class 'bytes'>
print("héllo".encode("utf-8"))           # str -> bytes explicitly

# Step 5: range/map/dict.keys() are lazy in Py3
print(range(3), list(range(3)))          # range object, convert with list()
print({"a": 1}.keys())                   # dict_keys view, not a list
print(list(map(str, [1, 2])))            # map is an iterator, wrap in list()

# Step 6: no implicit ordering between different types
try:                                     # Py2 allowed 1 < "a"
    print(1 < "a")                       # Py3 raises TypeError
except TypeError as e:                   # catch to show message
    print("TypeError:", e)               # print the error text

# Step 7: new syntax: f-strings, unpacking, `raise ... from`
a, *rest = [1, 2, 3]                     # extended unpacking (Py3 only)
print(a, rest)                           # 1 [2, 3]
try:                                     # exception chaining example
    try:                                 # inner try
        1 / 0                            # raises ZeroDivisionError
    except ZeroDivisionError as e:       # catch with `as` (Py2 used a comma)
        raise ValueError("bad") from e   # chain explicitly
except ValueError as e:                  # outer catch
    print(repr(e.__cause__))             # ZeroDivisionError('division by zero')

# ============================================
# TEST CASES
# ============================================
# Real output from Python 3.13:
# hi
# 3.5
# 3
# <class 'int'>
# <class 'str'> <class 'bytes'>
# b'h\xc3\xa9llo'
# range(0, 3) [0, 1, 2]
# dict_keys(['a'])
# ['1', '2']
# TypeError: '<' not supported between instances of 'int' and 'str'
# 1 [2, 3]
# ZeroDivisionError('division by zero')
```

Py3 broke backward compatibility on purpose: text vs binary is explicit, `/` never silently truncates, and lazy iterators save memory. Other changes: `input()` replaces `raw_input()`, `xrange` became `range`, `unicode` became `str`.
हिंदी: Py3 ने जानबूझकर पुरानी गलतियाँ ठीक कीं — text और bytes अलग, और lazy iterators से memory बचती है।

## [Q310. Python vs JavaScript (for a JS developer)](../../py-practice/12-interview-classics/310-python-vs-javascript-for-a-js-developer.md)

**Q.**

You know JavaScript well. List the Python behaviours that differ most from JS (equality, truthiness, scoping, `this`/`self`, async model, type coercion) and demonstrate each with code.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio                                   # Python's event-loop library

# Step 1: no implicit type coercion (JS: 1 + "1" === "11")
try:                                             # JS would silently give "11"
    print(1 + "1")                               # Python raises
except TypeError as e:                           # catch the error
    print("TypeError:", e)                       # show message

# Step 2: == compares values, is compares identity (JS: === ~ ==, no `is`)
print([1, 2] == [1, 2])                          # True: same values (JS gives false for arrays)
print([1, 2] is [1, 2])                          # False: different objects

# Step 3: truthiness differs ([] and {} are falsy in Python, truthy in JS)
print(bool([]), bool({}), bool(0), bool(""), bool(None))   # False x5
print(bool("0"), bool([0]))                      # True True (non-empty)

# Step 4: single None instead of null/undefined
d = {"a": 1}                                     # sample dict
print(d.get("missing"))                          # None (no undefined); d["missing"] raises KeyError

# Step 5: integer division and exponent operators
print(7 // 2, 2 ** 10, -7 // 2)                  # 3 1024 -4 (floors, not truncates)

# Step 6: `self` is explicit, no implicit `this`
class Counter:                                   # simple class
    def __init__(self) -> None:                  # constructor (JS: constructor())
        self.n = 0                               # instance attribute (JS: this.n)
    def inc(self) -> int:                        # self passed explicitly
        self.n += 1                              # mutate state
        return self.n                            # return new value
c = Counter()                                    # no `new` keyword
print(c.inc(), c.inc())                          # 1 2
m = c.inc                                        # bound method keeps self (JS loses `this`)
print(m())                                       # 3

# Step 7: block scope does NOT exist (only function scope)
for i in range(3):                               # loop variable
    pass                                         # nothing
print(i)                                         # 2 -> `i` leaks out (JS `let` would not)

# Step 8: async needs an explicit loop; coroutines are lazy until awaited
async def fetch(x: int) -> int:                  # like `async function`
    await asyncio.sleep(0.01)                    # simulated I/O
    return x * 2                                 # result
async def main() -> list[int]:                   # top-level coroutine
    return await asyncio.gather(fetch(1), fetch(2))  # like Promise.all
print(asyncio.run(main()))                       # [2, 4]; start loop explicitly

# ============================================
# TEST CASES
# ============================================
# Real output from Python 3.13:
# TypeError: unsupported operand type(s) for +: 'int' and 'str'
# True
# False
# False False False False False
# True True
# None
# 3 1024 -4
# 1 2
# 3
# 2
# [2, 4]
```

Python favours explicit over implicit: no coercion, explicit `self`, explicit event loop. Function-level scope plus `nonlocal`/`global` replaces `let`/`const` block scope; there is no `const` at all (use UPPER_CASE by convention).
हिंदी: Python explicit को पसंद करता है — `self` खुद लिखो, loop खुद चलाओ, और block scope नहीं होता।
