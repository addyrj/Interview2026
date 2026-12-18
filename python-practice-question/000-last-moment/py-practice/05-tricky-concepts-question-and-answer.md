# Tricky Concepts Q&A

## Important scenario Q&A

**Q. A nested dictionary copy changes an original record during a test. Why?**

**A.** A shallow copy preserves references to nested mutable data. Copy selected branches or use a suitable deep copy, then test aliasing explicitly.

## [Q161. Explain Closures with Example](../../py-practice/05-tricky-concepts/161-explain-closures-with-example.md)

**Q.**

What is a closure in Python? Show a counter built with a closure, how to modify the captured variable, and how to inspect what is captured.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
def make_counter(start: int = 0):             # Step 1: outer function (enclosing scope)
    count = start                             # Step 2: free variable that will be captured

    def increment(step: int = 1) -> int:      # Step 3: inner function = the closure
        nonlocal count                        # Step 4: rebind the OUTER variable (not a new local)
        count += step                         # Step 5: update captured state
        return count                          # Step 6: return the new value

    return increment                          # Step 7: return the function; make_counter is done

# ============================================
# TEST CASES
# ============================================
c1 = make_counter()                           # independent closure #1
c2 = make_counter(100)                        # independent closure #2 with its own state
print(c1(), c1(), c1(5))                      # Expected: 1 2 7
print(c2())                                   # Expected: 101   (c1 and c2 do not share state)
print(c1.__code__.co_freevars)                # Expected: ('count',)   (names captured from outside)
print(c1.__closure__[0].cell_contents)        # Expected: 7   (the live value inside the cell)
print(c2.__closure__[0].cell_contents)        # Expected: 101
```

Python stores captured variables in "cells" attached to the inner function (`__closure__`), so they outlive the outer call. Each call to `make_counter` creates new cells, so closures are independent. Without `nonlocal`, `count += step` would try to create a local and raise `UnboundLocalError`.
हिंदी: Captured variable "cell" में रहता है, और `nonlocal` के बिना `count += step` UnboundLocalError देता है।

## [Q162. Explain Descriptors with Example](../../py-practice/05-tricky-concepts/162-explain-descriptors-with-example.md)

**Q.**

What is a descriptor in Python? Build a reusable validated attribute (`Positive`) and explain the difference between data and non-data descriptors.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
class Positive:                                   # Step 1: a data descriptor (has __set__)
    def __set_name__(self, owner, name: str) -> None:   # Step 2: called once at class creation
        self.private = "_" + name                 # store values under "_price" etc. in the instance

    def __get__(self, obj, objtype=None):         # Step 3: runs on obj.attr / Class.attr
        if obj is None:                           # accessed on the class itself
            return self                           # return the descriptor
        return getattr(obj, self.private)         # read from the instance's own storage

    def __set__(self, obj, value) -> None:        # Step 4: runs on obj.attr = value
        if value <= 0:                            # validation lives in ONE place
            raise ValueError("must be positive")  # reject bad input
        setattr(obj, self.private, value)         # store per instance

class Product:                                    # Step 5: use the descriptor
    price = Positive()                            # class attribute, shared by all instances
    qty = Positive()                              # reuse for another field

    def __init__(self, price: float, qty: int) -> None:   # constructor
        self.price = price                        # triggers Positive.__set__
        self.qty = qty                            # triggers Positive.__set__

# ============================================
# TEST CASES
# ============================================
p = Product(9.5, 3)                               # valid values
print(p.price, p.qty)                             # Expected: 9.5 3
try:                                              # invalid assignment
    p.price = -1                                  # calls __set__ -> raises
except ValueError as e:                           # catch it
    print("error:", e)                            # Expected: error: must be positive
print(p.__dict__)                                 # Expected: {'_price': 9.5, '_qty': 3}
print(type(Product.price).__name__)               # Expected: Positive  (__get__ with obj=None)

# Data vs non-data: a non-data descriptor (only __get__) can be shadowed by the instance dict
class Const:                                      # non-data descriptor
    def __get__(self, obj, objtype=None):         # only __get__
        return 42                                 # always 42
class A:                                          # holder
    x = Const()                                   # class attribute
a = A()                                           # instance
print(a.x)                                        # Expected: 42
a.x = 7                                           # allowed: goes into the instance __dict__
print(a.x)                                        # Expected: 7   (instance dict wins over non-data)
```

Attribute lookup checks the class for a data descriptor first, then the instance `__dict__`, then non-data descriptors/class attributes. `Positive` defines `__set__`, so it always intercepts assignment. Functions are non-data descriptors, which is how `obj.method` becomes a bound method.
हिंदी: Lookup में data descriptor सबसे ऊपर है, फिर instance `__dict__`, फिर non-data descriptor।

## [Q163. Explain MRO with Example](../../py-practice/05-tricky-concepts/163-explain-mro-with-example.md)

**Q.**

What is the Method Resolution Order (MRO)? Show how it resolves the diamond problem and how `super()` follows it.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
class A:                                      # Step 1: top of the diamond
    def hello(self) -> list[str]:             # base implementation
        return ["A"]                          # end of the chain

class B(A):                                   # Step 2: left branch
    def hello(self) -> list[str]:             # overrides A
        return ["B"] + super().hello()        # super() = NEXT class in MRO, not necessarily A

class C(A):                                   # Step 3: right branch
    def hello(self) -> list[str]:             # overrides A
        return ["C"] + super().hello()        # cooperative call

class D(B, C):                                # Step 4: bottom of the diamond
    def hello(self) -> list[str]:             # overrides both
        return ["D"] + super().hello()        # starts the chain

# ============================================
# TEST CASES
# ============================================
print([k.__name__ for k in D.__mro__])        # Expected: ['D', 'B', 'C', 'A', 'object']
print(D().hello())                            # Expected: ['D', 'B', 'C', 'A']  (A runs once, after C)
print([k.__name__ for k in B.__mro__])        # Expected: ['B', 'A', 'object']  (B alone has no C)

# Inconsistent order -> TypeError at class creation
class X: ...                                  # simple class
class Y(X): ...                               # Y before X is needed
try:                                          # try to create a class that contradicts the order
    class Z(X, Y): ...                        # X listed before its own subclass Y
except TypeError as e:                        # C3 cannot linearize
    print("TypeError:", str(e).splitlines()[0])   # Expected: TypeError: Cannot create a consistent method resolution order (MRO) for bases X, Y
```

C3 merges the parents' MROs so every class appears before its bases and the order of bases in `class D(B, C)` is kept. That puts `C` between `B` and `A`, so `B`'s `super()` calls `C`, not `A`. `super()` means "next in the MRO of `type(self)`".
हिंदी: `super()` का मतलब parent नहीं, बल्कि MRO में अगली class है — इसीलिए B के बाद C चलता है।

## [Q164. Explain the GIL with Example](../../py-practice/05-tricky-concepts/164-explain-the-gil-with-example.md)

**Q.**

What is the GIL? Show with code that threads do not speed up CPU-bound work but do help I/O-bound work, and what to use instead.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import time                                         # Step 1: measure time
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor   # Step 2: pools

def cpu_task(n: int) -> int:                        # Step 3: CPU-bound work (holds the GIL)
    total = 0                                       # accumulator
    for i in range(n):                              # pure-Python loop
        total += i * i                              # arithmetic only
    return total                                    # result

def io_task(_: int) -> None:                        # Step 4: I/O-bound work (releases the GIL)
    time.sleep(0.2)                                 # simulated network wait

def timed(label: str, fn) -> float:                 # Step 5: tiny timing helper
    start = time.perf_counter()                     # start clock
    fn()                                            # run the experiment
    elapsed = time.perf_counter() - start           # elapsed seconds
    print(f"{label}: {elapsed:.2f}s")               # print it
    return elapsed                                  # return for comparison

def run_cpu(pool_cls, workers: int = 4, n: int = 3_000_000) -> None:   # 4 CPU jobs
    with pool_cls(max_workers=workers) as pool:     # create the pool
        list(pool.map(cpu_task, [n] * 4))           # run 4 jobs and wait

def run_io(workers: int) -> None:                   # 4 sleeping jobs
    with ThreadPoolExecutor(max_workers=workers) as pool:   # threads
        list(pool.map(io_task, range(4)))           # run and wait

if __name__ == "__main__":                          # needed for multiprocessing on macOS/Windows
    # ============================================
    # TEST CASES  (timings vary per machine; relative order is what matters)
    # ============================================
    # One real run (multi-core Mac, Python 3.13.3; YOUR numbers will differ):
    #   CPU sequential: 0.53s | CPU 4 threads : 0.56s | CPU 4 procs   : 0.21s
    #   IO  1 thread  : 0.83s | IO  4 threads : 0.21s
    seq = timed("CPU sequential", lambda: run_cpu(ThreadPoolExecutor, workers=1))   # 1 thread
    thr = timed("CPU 4 threads ", lambda: run_cpu(ThreadPoolExecutor, workers=4))   # no gain
    prc = timed("CPU 4 procs   ", lambda: run_cpu(ProcessPoolExecutor, workers=4))  # real parallelism
    io1 = timed("IO  1 thread  ", lambda: run_io(1))                                # 4 x 0.2s
    io4 = timed("IO  4 threads ", lambda: run_io(4))                                # ~0.2s
    print("threads ~= sequential for CPU:", thr > seq * 0.7)   # Expected: True
    print("processes faster for CPU:", prc < seq)              # Expected: True (needs several cores)
    print("threads faster for IO:", io4 < io1 / 2)             # Expected: True
```

CPU-bound threads fight over the GIL, so 4 threads take about as long as 1. `time.sleep` (and socket reads, file I/O) release the GIL, so I/O threads overlap. Processes each have their own interpreter and GIL, so they run truly in parallel.
हिंदी: Processes के पास अपना-अपना GIL होता है, इसलिए CPU काम के लिए `multiprocessing` चुनो।

## [Q165. Explain Generators](../../py-practice/05-tricky-concepts/165-explain-generators.md)

**Q.**

What is a generator? Show lazy evaluation, memory savings, `yield from`, and what happens when a generator is exhausted.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import sys                                        # Step 1: to compare object sizes
from collections.abc import Iterator              # Step 2: type hint

def countdown(n: int) -> Iterator[int]:           # Step 3: generator function (contains yield)
    print("start")                                # runs only on the FIRST next()
    while n > 0:                                  # loop while there is work
        yield n                                   # pause here, hand n to the caller
        n -= 1                                    # resumes here on the next next()
    print("done")                                 # runs when the loop ends, before StopIteration

def chain(*iterables) -> Iterator:                # Step 4: delegate to sub-iterators
    for it in iterables:                          # each source
        yield from it                             # yield every item from it (3.3+)

# ============================================
# TEST CASES
# ============================================
g = countdown(3)                                  # nothing runs yet (lazy)
print(type(g).__name__)                           # Expected: generator
print(next(g))                                    # Expected: start  then  3
print(next(g))                                    # Expected: 2
print(list(g))                                    # Expected: done  then  [1]  (consumes the rest)
print(list(g))                                    # Expected: []   (exhausted: generators are one-shot)
try:                                              # next() on an exhausted generator
    next(g)                                       # raises StopIteration
except StopIteration:                             # caught
    print("StopIteration")                        # Expected: StopIteration

print(list(chain([1, 2], "ab", range(2))))        # Expected: [1, 2, 'a', 'b', 0, 1]

big_list = [i * i for i in range(1_000_000)]      # materialises 1M ints in memory
big_gen = (i * i for i in range(1_000_000))       # generator expression: constant memory
print(sys.getsizeof(big_list) > 100 * sys.getsizeof(big_gen))   # Expected: True (list ~8 MB, generator ~200 bytes)
print(sum(big_gen))                               # Expected: 333332833333500000
```

Calling a generator function returns a generator object without running the body; each `next()` runs until the next `yield`. When the body ends, `StopIteration` is raised, and the generator cannot be restarted. Because values are produced on demand, memory stays constant.
हिंदी: Generator function call करने पर body नहीं चलती; हर `next()` अगले `yield` तक चलाता है, और ख़त्म होने पर StopIteration आता है।

## [Q166. Explain Decorators (with Arguments)](../../py-practice/05-tricky-concepts/166-explain-decorators-with-arguments.md)

**Q.**

Explain how decorators work and how to write one that takes arguments (like `@repeat(3)`). Why are there three nested functions?

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import functools                                   # Step 1: for wraps
from typing import Callable                        # Step 2: type hint

def repeat(times: int):                            # Level 1: takes the decorator's ARGUMENTS
    def decorator(fn: Callable):                   # Level 2: takes the FUNCTION being decorated
        @functools.wraps(fn)                       # keep name/docstring of fn
        def wrapper(*args, **kwargs):              # Level 3: replaces fn at call time
            result = None                          # holds the last result
            for _ in range(times):                 # call fn `times` times
                result = fn(*args, **kwargs)       # forward all arguments
            return result                          # return the last result
        return wrapper                             # decorator returns the wrapper
    return decorator                               # repeat() returns the decorator

# ============================================
# TEST CASES
# ============================================
@repeat(3)                                         # same as greet = repeat(3)(greet)
def greet(name: str) -> str:                       # function to decorate
    """Say hi."""                                  # docstring (kept by wraps)
    print(f"hi {name}")                            # side effect
    return name.upper()                            # return value

print(greet("ada"))                                # Expected: hi ada (x3) then ADA
print(greet.__name__, greet.__doc__)               # Expected: greet Say hi.

# Decorators stack bottom-up on definition, and run outer-first on call
def tag(name: str):                                # simple decorator factory
    def deco(fn):                                  # receives function
        @functools.wraps(fn)                       # keep metadata
        def w(*a, **k):                            # wrapper
            return f"<{name}>{fn(*a, **k)}</{name}>"   # wrap the result in a tag
        return w                                   # return wrapper
    return deco                                    # return decorator

@tag("b")                                          # applied second (outer)
@tag("i")                                          # applied first (inner)
def text() -> str:                                 # base function
    return "x"                                     # plain text
print(text())                                      # Expected: <b><i>x</i></b>
```

Python evaluates `repeat(3)` first, getting `decorator`, then applies it to the function. The wrapper closes over `times` and `fn`. `functools.wraps` copies `__name__`, `__doc__` and sets `__wrapped__`, so introspection and debugging still work.
हिंदी: `repeat(3)` पहले चलता है, उसका returned decorator function पर लगता है, और wrapper `times` को closure में याद रखता है।

## [Q167. Explain Context Managers](../../py-practice/05-tricky-concepts/167-explain-context-managers.md)

**Q.**

How does the `with` statement work? Write a context manager as a class and with `contextlib.contextmanager`, and show how `__exit__` can suppress exceptions.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import time                                        # Step 1: for a timer example

class Timer:                                       # Step 2: class-based context manager
    def __enter__(self) -> "Timer":                # runs when entering `with`
        self.start = time.perf_counter()           # record the start time
        print("enter")                             # show the order
        return self                                # value bound by `as t`

    def __exit__(self, exc_type, exc, tb) -> bool: # runs on leaving `with` (always)
        self.elapsed = time.perf_counter() - self.start   # compute duration
        print("exit", exc_type.__name__ if exc_type else None)   # which error (if any)
        return exc_type is ZeroDivisionError       # True = SUPPRESS the exception, False = propagate

# ============================================
# TEST CASES
# ============================================
with Timer() as t:                                 # normal run
    print("body")                                  # Expected order: enter, body, exit None
print(t.elapsed >= 0)                              # Expected: True

with Timer():                                      # ZeroDivisionError is suppressed by __exit__
    1 / 0                                          # raises inside the block
print("continued after suppressed error")          # Expected: exit ZeroDivisionError, then this line

try:                                               # other exceptions still propagate
    with Timer():                                  # ValueError is not suppressed
        raise ValueError("bad")                    # raised inside the block
except ValueError as e:                            # caught outside
    print("caught", e)                             # Expected: exit ValueError, then: caught bad
```

`__exit__` receives the exception type, value and traceback (all `None` on success). Returning a truthy value tells Python the error was handled and must not propagate; returning `False`/`None` lets it continue. Cleanup in `__exit__` runs in both cases.
हिंदी: `__exit__` में True return करने पर exception दब जाता है, वरना वह आगे जाता है।

## [Q168. Explain Metaclasses](../../py-practice/05-tricky-concepts/168-explain-metaclasses.md)

**Q.**

What is a metaclass? Show that classes are objects created by `type`, write a metaclass that enforces a rule, and mention simpler alternatives.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
# Part 1: a class is just an instance of `type`
Dog = type("Dog", (), {"sound": "woof", "speak": lambda self: self.sound})  # Step 1: build a class by hand
print(Dog().speak())                           # Expected: woof

class RequireDoc(type):                        # Step 2: a metaclass inherits from type
    registry: list[str] = []                   # collects every class it creates

    def __new__(mcls, name, bases, namespace):     # Step 3: runs when a class statement executes
        if name != "Base" and not namespace.get("__doc__"):   # enforce a docstring
            raise TypeError(f"{name} needs a docstring")      # reject at definition time
        cls = super().__new__(mcls, name, bases, namespace)   # build the real class
        mcls.registry.append(name)             # register it (plugin pattern)
        return cls                             # return the new class

    def __call__(cls, *args, **kwargs):        # Step 4: runs on Class(...) instantiation
        print(f"creating {cls.__name__}")      # hook into instance creation
        return super().__call__(*args, **kwargs)   # normal construction

class Base(metaclass=RequireDoc):              # Step 5: use the metaclass
    pass                                       # Base is exempt from the rule

class Good(Base):                              # subclass inherits the metaclass
    """I have a docstring."""                  # satisfies the rule

# ============================================
# TEST CASES
# ============================================
print(type(Good), type(Base))                  # Expected: <class '__main__.RequireDoc'> <class '__main__.RequireDoc'>
print(type(RequireDoc))                        # Expected: <class 'type'>
print(RequireDoc.registry)                     # Expected: ['Base', 'Good']
Good()                                         # Expected: creating Good
try:                                           # defining a class without a docstring
    class Bad(Base):                           # no docstring here
        pass                                   # body is empty
except TypeError as e:                         # error at class-definition time
    print(e)                                   # Expected: Bad needs a docstring
```

Executing a `class` statement calls `metaclass(name, bases, namespace)`; the default metaclass is `type`. Overriding `__new__` lets you inspect or change the namespace before the class exists, and `__call__` controls instance creation. Subclasses inherit the metaclass automatically.
हिंदी: `class` statement असल में `metaclass(name, bases, namespace)` call करता है — `__new__` में हम उसे बदल या रोक सकते हैं।

## [Q169. Explain __slots__](../../py-practice/05-tricky-concepts/169-explain-slots.md)

**Q.**

What does `__slots__` do? Show what changes versus a normal class (memory, dynamic attributes) and the inheritance gotcha.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import sys                                   # Step 1: for getsizeof

class Plain:                                 # Step 2: normal class (has __dict__)
    def __init__(self, x: int, y: int) -> None:
        self.x = x                           # stored in per-instance dict
        self.y = y

class Slim:                                  # Step 3: slotted class
    __slots__ = ("x", "y")                   # only these attributes allowed
    def __init__(self, x: int, y: int) -> None:
        self.x = x                           # stored in a fixed slot
        self.y = y

# ============================================
# TEST CASES
# ============================================
p, s = Plain(1, 2), Slim(1, 2)               # create both
print(hasattr(p, "__dict__"), hasattr(s, "__dict__"))  # Expected: True False
p.z = 3                                      # dynamic attribute: fine
print(p.z)                                   # Expected: 3
try:
    s.z = 3                                  # not in __slots__
except AttributeError as e:
    print("AttributeError:", e)              # Expected: AttributeError: 'Slim' object has no attribute 'z' and no __dict__ for setting new attributes
print(sys.getsizeof(p) + sys.getsizeof(p.__dict__), sys.getsizeof(s))  # Expected (3.13.3 64-bit; varies by version): 344 48
```

Normal instances carry a dict (hash table) for attributes; slots store values in fixed offsets inside the object itself. That saves memory (big win with millions of objects) and slightly speeds attribute access, but you lose dynamic attributes.
हिंदी: Slots में values object के अंदर fixed जगह पर रहती हैं, dict नहीं बनता — इसलिए memory बचती है।

## [Q170. Explain Weak References](../../py-practice/05-tricky-concepts/170-explain-weak-references.md)

**Q.**

What is a weak reference in Python? Show how it behaves when the object dies, and give a real use case (cache).

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import weakref                               # Step 1: weakref module

class Node:                                  # Step 2: normal class (supports weakrefs)
    def __init__(self, name: str) -> None:
        self.name = name                     # some data

n = Node("a")                                # Step 3: strong reference
r = weakref.ref(n)                           # weak reference (doesn't count)

# ============================================
# TEST CASES
# ============================================
print(r() is n)                              # Expected: True   (calling r() gives the object)
del n                                        # drop the only strong ref -> refcount 0 -> freed
print(r())                                   # Expected: None   (object is gone)
```

CPython frees an object the moment its strong reference count hits zero; weak references are not counted, so they just get cleared. Always call `r()` and check for `None` before use.
हिंदी: Refcount 0 होते ही CPython object हटा देता है; weakref गिनती में नहीं आता, इसलिए `None` मिलता है।

## [Q171. Explain Iterators vs Iterables](../../py-practice/05-tricky-concepts/171-explain-iterators-vs-iterables.md)

**Q.**

What is the difference between an iterable and an iterator? Why can you loop over a list many times but a generator only once?

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from collections.abc import Iterable, Iterator   # Step 1: ABCs for isinstance checks

nums = [1, 2, 3]                             # list = iterable (not iterator)
print(isinstance(nums, Iterable), isinstance(nums, Iterator))  # Expected: True False
it = iter(nums)                              # Step 2: ask the iterable for an iterator
print(isinstance(it, Iterator), iter(it) is it)  # Expected: True True (iterator returns itself)
print(next(it), next(it), next(it))          # Expected: 1 2 3
try:
    next(it)                                 # Step 3: exhausted
except StopIteration:
    print("StopIteration")                   # Expected: StopIteration
print(list(it))                              # Expected: [] (iterator stays exhausted)
print(list(nums), list(nums))                # Expected: [1, 2, 3] [1, 2, 3] (new iterator every time)

# ============================================
# TEST CASES — custom classes
# ============================================
class Countdown:                             # ITERABLE: __iter__ builds a new iterator each time
    def __init__(self, start: int) -> None:
        self.start = start                   # remember start
    def __iter__(self) -> Iterator[int]:
        n = self.start                       # fresh state per iteration
        while n > 0:
            yield n                          # generator = iterator
            n -= 1                           # count down

class CountdownIter:                         # ITERATOR: holds its own state
    def __init__(self, start: int) -> None:
        self.n = start                       # state lives in the object
    def __iter__(self):
        return self                          # iterator returns itself
    def __next__(self) -> int:
        if self.n <= 0:
            raise StopIteration              # signal the end
        self.n -= 1                          # advance
        return self.n + 1                    # return previous value

c = Countdown(3)                             # iterable
print(list(c), list(c))                      # Expected: [3, 2, 1] [3, 2, 1] (reusable)
ci = CountdownIter(3)                        # iterator
print(list(ci), list(ci))                    # Expected: [3, 2, 1] [] (one-shot)
```

`for x in obj` calls `iter(obj)` once, then `next()` repeatedly until `StopIteration`. A container returns a new iterator every time, so it is reusable; an iterator carries position state, so it is single-use.
हिंदी: `for` पहले `iter()` बुलाता है फिर `next()`; container हर बार नया iterator बनाता है, iterator खुद state रखता है।

## [Q172. Explain async/await Internals](../../py-practice/05-tricky-concepts/172-explain-async-await-internals.md)

**Q.**

How do `async def` and `await` work under the hood? What is a coroutine object, and what actually runs it?

**A.**

```python
# ============================================
# SOLUTION — drive a coroutine by hand (no event loop)
# ============================================
class Awaitable:                             # Step 1: custom awaitable
    def __await__(self):                     # must return an iterator
        print("  suspending")                # runs on first send()
        yield                                # Step 2: suspension point -> control goes to the driver
        print("  resumed")                   # runs on second send()
        return "done"                        # becomes the value of `await`

async def coro() -> str:                     # Step 3: coroutine function
    print("start")                           # nothing runs at call time
    result = await Awaitable()               # delegate (like `yield from`)
    return result                            # final result

# ============================================
# TEST CASES
# ============================================
c = coro()                                   # creates coroutine object, runs NOTHING yet
print(type(c).__name__)                      # Expected: coroutine
c.send(None)                                 # start it: Expected prints: start / suspending
try:
    c.send(None)                             # resume: Expected prints: resumed
except StopIteration as e:                   # return value travels inside StopIteration
    print("returned:", e.value)              # Expected: returned: done
```

Coroutines are built on generator machinery: `await x` ≈ `yield from x.__await__()`. A bare `yield` suspends the whole await chain up to the event loop, which later resumes it with `send()`; the `return` value arrives via `StopIteration.value`.
हिंदी: `await` असल में `yield from` जैसा है; event loop ही `send()` से coroutine को आगे बढ़ाता है, return value `StopIteration` में आती है।

## [Q173. Explain the asyncio Event Loop](../../py-practice/05-tricky-concepts/173-explain-the-asyncio-event-loop.md)

**Q.**

How does the asyncio event loop schedule tasks and callbacks? What is the exact print order below, and what happens if a coroutine blocks?

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio                               # Step 1: asyncio

async def worker(name: str, delay: float) -> str:
    print(f"{name} start")                   # runs when the loop gives it a turn
    await asyncio.sleep(delay)               # suspend: loop runs others / waits on timer
    print(f"{name} end")                     # resumed after delay
    return name                              # result

async def main() -> None:
    loop = asyncio.get_running_loop()        # Step 2: the running loop
    print(type(loop).__name__ != "", loop.is_running())   # Expected: True True
    loop.call_soon(print, "call_soon callback")           # ready queue, runs next iteration
    loop.call_later(0.02, print, "call_later 0.02")       # timer heap, fires at +20ms
    t1 = asyncio.create_task(worker("A", 0.03))           # scheduled (not started yet)
    t2 = asyncio.create_task(worker("B", 0.01))           # scheduled
    print("main before await")               # still synchronous inside main
    res = await asyncio.gather(t1, t2)       # main suspends -> loop runs the ready queue
    print(res)                               # results in input order

# ============================================
# TEST CASES
# ============================================
asyncio.run(main())                          # creates loop, runs main, closes loop
# Expected output:
# True True
# main before await
# call_soon callback
# A start
# B start
# B end
# call_later 0.02
# A end
# ['A', 'B']
```

Each loop iteration: run all ready callbacks in FIFO order, then wait (selector) for I/O or the nearest timer. `call_soon` was queued before the tasks, so it runs first; timers fire by deadline (10ms, 20ms, 30ms), not by creation order.
हिंदी: Loop पहले ready queue चलाता है, फिर timers/I/O का इंतज़ार करता है; timer deadline के हिसाब से चलते हैं।

## [Q174. Explain is, == and Interning](../../py-practice/05-tricky-concepts/174-explain-is-equals-and-interning.md)

**Q.**

What is the difference between `is` and `==`? When do two equal strings/ints share identity (interning, small-int cache)? What does this print?

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import sys                                   # for sys.intern

a = [1, 2]                                   # Step 1: two equal lists
b = [1, 2]                                   # separate object
c = a                                        # alias of a
print(a == b, a is b, a is c)                # Expected: True False True

x = 256                                      # Step 2: small int cache (-5..256)
y = 256
print(x is y)                                # Expected: True
big1 = int("1000")                           # built at runtime -> new objects
big2 = int("1000")
print(big1 == big2, big1 is big2)            # Expected: True False

s1 = "hello"                                 # Step 3: identifier-like literals are interned
s2 = "hello"
print(s1 is s2)                              # Expected: True
p1 = "".join(["he", "llo"])                  # built at runtime -> not interned automatically
print(p1 == s1, p1 is s1)                    # Expected: True False
print(sys.intern(p1) is s1)                  # Expected: True (explicit interning)

# ============================================
# TEST CASES
# ============================================
class Odd:                                   # custom __eq__ can lie
    def __eq__(self, other: object) -> bool:
        return True                          # equal to everything
o = Odd()                                    # instance
print(o == 1, o == "x", o is None, o == None)  # Expected: True True False True
```

`is` is a pointer comparison and cannot be overridden; `==` runs `__eq__`, which a class can customize. Small-int caching and string interning are CPython implementation details (not guaranteed by the language) — never rely on them.
हिंदी: `is` pointer compare करता है, override नहीं होता; interning CPython की implementation detail है, इस पर भरोसा मत करो।

## [Q175. Explain Mutability and Hashability](../../py-practice/05-tricky-concepts/175-explain-mutability-and-hashability.md)

**Q.**

Why can a tuple be a dict key but a list cannot? Why is `(1, [2, 3])` unhashable? What happens if you define `__eq__` without `__hash__`?

**A.**

```python
# ============================================
# SOLUTION
# ============================================
t = (1, 2, 3)                                # Step 1: immutable tuple
d = {t: "ok"}                                # usable as key
print(d[(1, 2, 3)], hash(t) == hash((1, 2, 3)))  # Expected: ok True
try:
    {[1, 2]: "x"}                            # Step 2: list key
except TypeError as e:
    print("TypeError:", e)                   # Expected: TypeError: unhashable type: 'list'
t2 = (1, [2, 3])                             # tuple holding a mutable item
try:
    hash(t2)                                 # hash needs hash of every item
except TypeError as e:
    print("TypeError:", e)                   # Expected: TypeError: unhashable type: 'list'
t2[1].append(4)                              # tuple is "immutable" but its list item isn't
print(t2)                                    # Expected: (1, [2, 3, 4])

# ============================================
# TEST CASES — mutation vs rebinding, __eq__/__hash__
# ============================================
lst = [1]                                    # list: += mutates in place
before = id(lst)
lst += [2]
print(id(lst) == before)                     # Expected: True
tup = (1,)                                   # tuple: += builds a new object
before = id(tup)
tup += (2,)
print(id(tup) == before, tup)                # Expected: False (1, 2)

class P:                                     # defines __eq__ only
    def __init__(self, v: int) -> None:
        self.v = v                           # state
    def __eq__(self, o: object) -> bool:
        return isinstance(o, P) and self.v == o.v   # value equality
print(P.__hash__)                            # Expected: None  (Python sets __hash__ = None)
try:
    {P(1)}                                   # not hashable now
except TypeError as e:
    print("TypeError:", e)                   # Expected: TypeError: unhashable type: 'P'

class H(P):                                  # add __hash__ consistent with __eq__
    def __hash__(self) -> int:
        return hash(self.v)                  # equal objects -> equal hash
print(len({H(1), H(1)}))                     # Expected: 1
```

Sets/dicts find items by hash, so a key's hash must never change while stored — hence mutable containers refuse to hash. Defining `__eq__` alone sets `__hash__` to `None`; equal objects must also have equal hashes.
हिंदी: Hash बदल जाए तो dict में key खो जाती है, इसलिए mutable unhashable हैं; सिर्फ `__eq__` लिखने से `__hash__` None हो जाता है।

## [Q176. Explain Copy Semantics (Shallow / Deep)](../../py-practice/05-tricky-concepts/176-explain-copy-semantics-shallow-deep.md)

**Q.**

Explain assignment vs shallow copy vs deep copy. What does the code print after mutating a nested list?

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import copy                                  # Step 1: copy module

orig = [[1, 2], [3, 4]]                      # nested list
alias = orig                                 # Step 2: same object, new name
shallow = orig.copy()                        # outer list copied, inner lists shared
deep = copy.deepcopy(orig)                   # everything copied
orig[0].append(99)                           # mutate an INNER list

# ============================================
# TEST CASES
# ============================================
print(alias)                                 # Expected: [[1, 2, 99], [3, 4]]
print(shallow)                               # Expected: [[1, 2, 99], [3, 4]]  (shares inner list)
print(deep)                                  # Expected: [[1, 2], [3, 4]]      (independent)
orig.append([5])                             # mutate the OUTER list
print(len(shallow), len(alias), len(deep))   # Expected: 2 3 2
print(shallow[0] is orig[0], deep[0] is orig[0])  # Expected: True False
```

`list.copy()`, `[:]`, `dict.copy()`, `copy.copy()` are all shallow: new outer object, same inner references. `deepcopy` walks the structure (with a memo dict, so cycles are fine) and builds new objects; classes can customize it via `__deepcopy__`.
हिंदी: Shallow में inner objects वही रहते हैं; `deepcopy` memo से cycles भी संभाल लेता है।

## [Q177. Explain Name Mangling](../../py-practice/05-tricky-concepts/177-explain-name-mangling.md)

**Q.**

What does a double-underscore attribute like `self.__balance` really do? Is it private? What does the subclass example print?

**A.**

```python
# ============================================
# SOLUTION
# ============================================
class Account:
    def __init__(self) -> None:
        self.__balance = 100                 # stored as _Account__balance
        self._hint = "single underscore"     # only a convention, no rewriting
        self.__dunder__ = "no mangling"      # ends with __ -> NOT mangled
    def get(self) -> int:
        return self.__balance                # compiled as self._Account__balance

# ============================================
# TEST CASES
# ============================================
acc = Account()                              # create
print(acc.get())                             # Expected: 100
try:
    print(acc.__balance)                     # outside the class: no mangling applied -> name not found
except AttributeError as e:
    print("AttributeError:", e)              # Expected: AttributeError: 'Account' object has no attribute '__balance'
print(acc._Account__balance)                 # Expected: 100  (still reachable)
print(sorted(k for k in vars(acc)))          # Expected: ['_Account__balance', '__dunder__', '_hint']

class Base:
    def __init__(self) -> None:
        self.__secret = "base"               # _Base__secret
    def reveal(self) -> str:
        return self.__secret                 # _Base__secret
class Child(Base):
    def __init__(self) -> None:
        super().__init__()                   # sets _Base__secret
        self.__secret = "child"              # separate _Child__secret
c = Child()
print(c.reveal(), c._Child__secret, c._Base__secret)  # Expected: base child base
```

The compiler rewrites `__x` to `_Class__x` only for code lexically inside the class, using the enclosing class name. So parent and child each get their own attribute, avoiding accidental overrides; anyone can still access `obj._Class__x`.
हिंदी: Compiler सिर्फ class के अंदर लिखे code में नाम बदलता है, इसलिए parent और child के attributes अलग रहते हैं।

## [Q178. Explain __getattr__ vs __getattribute__](../../py-practice/05-tricky-concepts/178-explain-getattr-vs-getattribute.md)

**Q.**

What is the difference between `__getattr__` and `__getattribute__`? What prints when you access `d.real` and `d.missing`?

**A.**

```python
# ============================================
# SOLUTION
# ============================================
class Demo:
    def __init__(self) -> None:
        self.real = 1                        # normal instance attribute
    def __getattr__(self, name: str) -> str:
        print(f"__getattr__({name!r})")      # fallback only
        return f"fallback-{name}"            # value for missing names
    def __getattribute__(self, name: str):
        print(f"__getattribute__({name!r})") # runs for every lookup
        return super().__getattribute__(name)  # delegate (do NOT use self.x here)

# ============================================
# TEST CASES
# ============================================
d = Demo()                                   # create
print(d.real)                                # Expected: __getattribute__('real') then 1
print(d.missing)                             # Expected: __getattribute__('missing') -> __getattr__('missing') -> fallback-missing
```

Attribute access calls `type(obj).__getattribute__`; if it raises `AttributeError`, Python then calls `__getattr__`. Inside `__getattribute__` always delegate to `super()` (or `object`), otherwise `self.x` re-enters it and recurses forever.
हिंदी: पहले `__getattribute__`, वहाँ `AttributeError` आए तो `__getattr__`; `__getattribute__` में `self.x` लिखा तो infinite recursion।

## [Q179. Explain Comprehension Scoping](../../py-practice/05-tricky-concepts/179-explain-comprehension-scoping.md)

**Q.**

Do comprehension variables leak into the surrounding scope? What happens in a class body, and what do the lambda-in-comprehension examples print?

**A.**

```python
# ============================================
# SOLUTION
# ============================================
x = "global"                                 # Step 1: outer x
res = [x for x in range(3)]                  # comprehension x is local to it
print(res, x)                                # Expected: [0, 1, 2] global

for i in range(3):                           # Step 2: a plain for loop DOES leak
    pass
print(i)                                     # Expected: 2

class K:                                     # Step 3: class-body scope rule
    base = 10                                # class variable
    try:
        vals = [base + n for n in range(2)]  # `base` is not visible inside the comprehension
    except NameError as e:
        print("NameError:", e)               # Expected: NameError: name 'base' is not defined
    vals2 = [n for n in range(base - 8)]     # outermost iterable IS evaluated in class scope
print(K.vals2)                               # Expected: [0, 1]

# ============================================
# TEST CASES
# ============================================
print("walrus:", end=" ")                    # walrus binds in the ENCLOSING scope
print([y := 7 for _ in range(1)], y)         # Expected: walrus: [7] 7
data = [1, 2, 3]
total = [t for t in data]                    # t stays inside
try:
    print(t)                                 # not defined here
except NameError as e:
    print("NameError:", e)                   # Expected: NameError: name 't' is not defined
```

Comprehensions are compiled as their own function-like scope (inlined since 3.12 by PEP 709, with the same visible behaviour). Only the first `for` iterable is evaluated in the outer scope; the rest runs inside, so class variables are invisible there.
हिंदी: सिर्फ पहला iterable बाहर के scope में evaluate होता है, बाकी अंदर — इसलिए class variable नहीं मिलता।

## [Q180. Explain * and ** Unpacking Tricks](../../py-practice/05-tricky-concepts/180-explain-star-and-double-star-unpacking-tricks.md)

**Q.**

Show the different uses of `*` and `**`: star-assignment, building collections, merging dicts, calling functions, and keyword-only/positional-only markers.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
first, *mid, last = [1, 2, 3, 4, 5]          # Step 1: star-assignment collects the middle
print(first, mid, last)                      # Expected: 1 [2, 3, 4] 5
a, *b = "xyz"                                # works on any iterable; star target is always a list
print(a, b)                                  # Expected: x ['y', 'z']
print([*range(3), *"ab"])                    # Step 2: build lists   -> Expected: [0, 1, 2, 'a', 'b']
print({*[1, 2], *[2, 3]})                    # build sets            -> Expected: {1, 2, 3}
d1 = {"a": 1, "b": 2}
d2 = {"b": 20, "c": 3}
print({**d1, **d2})                          # Step 3: merge dicts, later wins -> Expected: {'a': 1, 'b': 20, 'c': 3}
print(d1 | d2)                               # 3.9+ operator, same result      -> Expected: {'a': 1, 'b': 20, 'c': 3}

def f(a: int, b: int, *rest: int, key: str = "k", **extra: int) -> str:
    return f"{a} {b} {rest} {key} {extra}"   # shows how args are split
print(f(*[1, 2, 3, 4], **{"key": "z", "x": 9}))  # Step 4: Expected: 1 2 (3, 4) z {'x': 9}

def only_kw(*, x: int) -> int:               # everything after bare * is keyword-only
    return x
print(only_kw(**{"x": 1}))                   # Expected: 1
def pos_only(a: int, /, b: int) -> int:      # everything before / is positional-only
    return a + b

# ============================================
# TEST CASES
# ============================================
print(pos_only(1, b=2))                      # Expected: 3
try:
    pos_only(a=1, b=2)                       # a given by keyword -> not allowed
except TypeError as e:
    print("TypeError:", e)                   # Expected: TypeError: pos_only() got some positional-only arguments passed as keyword arguments: 'a'
```

Unpacking in a call expands before the call happens; in a signature, `*args`/`**kwargs` collect extras into a tuple/dict. In a dict merge, later keys override earlier ones, and duplicate keyword arguments in a call raise `TypeError`.
हिंदी: Call में unpacking पहले होती है, signature में extras tuple/dict में जमा होते हैं; दोहराया keyword error देता है।
