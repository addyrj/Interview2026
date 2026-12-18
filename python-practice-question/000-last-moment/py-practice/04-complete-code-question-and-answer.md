# Complete Code Q&A

## Important scenario Q&A

**Q. You're completing a context manager for a client. Where does cleanup go?**

**A.** Close the resource on exit even after an exception and preserve the original error. Test normal, failed and partial initialization paths.

## [Q141. Complete Debounce Decorator](../../py-practice/04-complete-code/141-complete-debounce-decorator.md)

**Q.**

Fill in the blanks (`____`) so that the decorated function runs only once, `delay` seconds after the LAST call.

```python
import threading
from functools import wraps
from typing import Any, Callable


def debounce(delay: float) -> Callable:
    def decorator(fn: Callable) -> Callable:
        timer: threading.Timer | None = None      # holds the pending timer

        @wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> None:
            ____ timer                             # BLANK 1: allow rebinding outer variable
            if timer is not None:
                timer.____()                       # BLANK 2: cancel the previous pending call
            timer = threading.Timer(delay, ____, args, kwargs)  # BLANK 3: what should run later?
            timer.start()                          # start the new countdown
        return wrapper
    return decorator
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import threading                                   # Timer runs fn later in a thread
import time                                        # used only in the tests
from functools import wraps                        # keep fn's name/docstring
from typing import Any, Callable


def debounce(delay: float) -> Callable:            # decorator factory: takes the delay in seconds
    def decorator(fn: Callable) -> Callable:       # receives the real function
        timer: threading.Timer | None = None       # Step 1: pending timer lives in the closure

        @wraps(fn)                                 # Step 2: preserve metadata
        def wrapper(*args: Any, **kwargs: Any) -> None:
            nonlocal timer                         # BLANK 1: rebind the closure variable
            if timer is not None:                  # a call is already waiting?
                timer.cancel()                     # BLANK 2: drop it
            timer = threading.Timer(delay, fn, args, kwargs)  # BLANK 3: schedule fn itself
            timer.start()                          # Step 3: start the new countdown
        return wrapper                             # return the debounced version
    return decorator                               # return the decorator


# ============================================
# TEST CASES
# ============================================
@debounce(0.1)                                     # wait 100 ms of silence
def log(msg: str) -> None:
    print("run:", msg)                             # show which call actually ran

log("a")                                           # timer set
log("b")                                           # 'a' cancelled
log("c")                                           # 'b' cancelled
time.sleep(0.3)                                    # wait for the timer to fire
# Expected: run: c

log("d")                                           # a fresh burst
time.sleep(0.3)                                    # let it fire
# Expected: run: d
print(log.__name__)                                # Expected: log  (thanks to @wraps)
```

`nonlocal` lets the wrapper reassign `timer`; `cancel()` kills the previous pending call, and `Timer(delay, fn, args, kwargs)` runs `fn` once after the delay. Only the last timer is never cancelled.
हिंदी: `nonlocal` से closure का timer बदलता है, `cancel()` पुरानी call रोकता है — आखिरी timer ही चलता है।

## [Q142. Complete Throttle Decorator](../../py-practice/04-complete-code/142-complete-throttle-decorator.md)

**Q.**

Fill in the blanks so the decorated function runs at most once per `interval` seconds (leading edge: first call runs immediately, calls inside the window are ignored).

```python
import time
from functools import wraps
from typing import Any, Callable


def throttle(interval: float) -> Callable:
    def decorator(fn: Callable) -> Callable:
        last_call = float("-inf")                  # time of last real call

        @wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            ____ last_call                         # BLANK 1
            now = time.____()                      # BLANK 2: clock that never goes backwards
            if now - last_call ____ interval:      # BLANK 3: comparison operator
                last_call = now
                return fn(*args, **kwargs)
            return None                            # ignored call
        return wrapper
    return decorator
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import time                                        # monotonic clock + sleep
from functools import wraps                        # keep metadata
from typing import Any, Callable


def throttle(interval: float) -> Callable:         # factory: interval in seconds
    def decorator(fn: Callable) -> Callable:       # receives the function
        last_call = float("-inf")                  # Step 1: nothing has run yet

        @wraps(fn)                                 # Step 2: preserve metadata
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            nonlocal last_call                     # BLANK 1: we rebind last_call
            now = time.monotonic()                 # BLANK 2: monotonic is immune to clock changes
            if now - last_call >= interval:        # BLANK 3: window has passed?
                last_call = now                    # Step 3: record this run
                return fn(*args, **kwargs)         # run the real function
            return None                            # inside the window -> ignored
        return wrapper
    return decorator


# ============================================
# TEST CASES
# ============================================
calls: list[str] = []                              # collect which calls ran

@throttle(0.1)                                     # at most one run per 100 ms
def track(x: str) -> None:
    calls.append(x)                                # record the argument

track("a")                                         # runs (first call)
track("b")                                         # ignored (too soon)
track("c")                                         # ignored (too soon)
time.sleep(0.15)                                   # window passes
track("d")                                         # runs again
print(calls)                                       # Expected: ['a', 'd']
```

`last_call` starts at `-inf`, so the first call always passes. Each allowed call updates it; calls closer than `interval` return `None`. `time.monotonic()` avoids bugs when the system clock is adjusted.
हिंदी: पहली call हमेशा चलती है, फिर interval से पहले की calls skip होती हैं — `monotonic` घड़ी बदलने से safe है।

## [Q143. Complete Memoize Decorator](../../py-practice/04-complete-code/143-complete-memoize-decorator.md)

**Q.**

Fill in the blanks so repeated calls with the same arguments return the cached result.

```python
from functools import wraps
from typing import Any, Callable


def memoize(fn: Callable) -> Callable:
    cache: dict[Any, Any] = {}                     # key -> result

    @wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        key = (args, ____(sorted(kwargs.items())))  # BLANK 1: make kwargs hashable
        if key ____ cache:                          # BLANK 2: cache miss test
            cache[key] = ____(*args, **kwargs)      # BLANK 3: compute and store
        return cache[key]

    wrapper.cache = cache                          # expose the cache
    return wrapper
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from functools import wraps                        # keep metadata
from typing import Any, Callable


def memoize(fn: Callable) -> Callable:             # decorator
    cache: dict[Any, Any] = {}                     # Step 1: private cache

    @wraps(fn)                                     # Step 2: preserve name/docstring
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        key = (args, tuple(sorted(kwargs.items())))  # BLANK 1: hashable key (order of kwargs ignored)
        if key not in cache:                       # BLANK 2: miss -> compute
            cache[key] = fn(*args, **kwargs)       # BLANK 3: call real function, store
        return cache[key]                          # Step 3: return cached value

    wrapper.cache = cache                          # expose for inspection/clearing
    return wrapper


# ============================================
# TEST CASES
# ============================================
calls = 0                                          # count real executions

@memoize
def fib(n: int) -> int:
    global calls                                   # modify the module counter
    calls += 1                                     # one real execution
    return n if n < 2 else fib(n - 1) + fib(n - 2)  # recursive calls hit the cache

print(fib(30))                                     # Expected: 832040
print(calls)                                       # Expected: 31  (not 1.6 million)
print(fib(30), calls)                              # Expected: 832040 31  (all cached)

@memoize
def area(w: int, h: int = 1) -> int:
    return w * h                                   # simple function with kwargs

area(2, h=3); area(2, h=3)                         # same key twice
print(len(area.cache))                             # Expected: 1
```

The wrapper builds a hashable key, returns the stored value on a hit, and otherwise computes and stores it. Recursive `fib` calls go through the wrapper, so each `n` is computed exactly once.
हिंदी: Key बनाकर dict में देखते हैं — मिली तो वही result, नहीं तो compute करके store करते हैं।

## [Q144. Complete Curry Function](../../py-practice/04-complete-code/144-complete-curry-function.md)

**Q.**

Fill in the blanks so `curry(add3)(1)(2)(3)`, `curry(add3)(1, 2)(3)` and `curry(add3)(1)(2, 3)` all return `6`.

```python
import inspect
from typing import Any, Callable


def curry(fn: Callable) -> Callable:
    arity = len(inspect.____(fn).parameters)       # BLANK 1: read fn's signature

    def curried(*args: Any) -> Any:
        if len(args) ____ arity:                   # BLANK 2: enough arguments yet?
            return fn(*args)                       # call the real function
        return lambda *more: curried(*args, ____)  # BLANK 3: collect the next arguments
    return curried
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import inspect                                     # to read the parameter count
from typing import Any, Callable


def curry(fn: Callable) -> Callable:               # takes a normal function
    arity = len(inspect.signature(fn).parameters)  # BLANK 1: number of required parameters

    def curried(*args: Any) -> Any:                # collects arguments so far
        if len(args) >= arity:                     # BLANK 2: enough arguments?
            return fn(*args)                       # Step 1: yes -> call original
        return lambda *more: curried(*args, *more)  # BLANK 3: Step 2: no -> wait for more
    return curried                                 # return the curried version


# ============================================
# TEST CASES
# ============================================
def add3(a: int, b: int, c: int) -> int:
    return a + b + c                               # simple 3-argument function

c = curry(add3)                                    # curried version
print(c(1)(2)(3))                                  # Expected: 6
print(c(1, 2)(3))                                  # Expected: 6
print(c(1)(2, 3))                                  # Expected: 6
print(c(1, 2, 3))                                  # Expected: 6

add10 = c(10)                                      # partially applied, reusable
print(add10(1)(2), add10(5, 5))                    # Expected: 13 20
```

`inspect.signature` tells how many arguments are needed. Until that many arrive, `curried` returns a lambda that merges new arguments with the old ones (closure keeps `args`). Intermediate functions are reusable.
हिंदी: Closure पुराने args याद रखता है, नए args जोड़ता है और पूरे होते ही original function चलाता है।

## [Q145. Complete Generator Function](../../py-practice/04-complete-code/145-complete-generator-function.md)

**Q.**

Complete `batched(iterable, n)` as a generator that yields lists of at most `n` items, lazily (works on infinite iterables).

```python
from typing import Iterable, Iterator


def batched(iterable: Iterable, n: int) -> Iterator[list]:
    batch: list = []                               # current batch
    for item in iterable:
        batch.append(item)                         # add item
        if len(batch) == n:                        # batch full?
            ____ batch                             # BLANK 1: hand it to the caller
            batch = ____                           # BLANK 2: start a new batch
    if ____:                                       # BLANK 3: leftover items?
        yield batch
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from itertools import count, islice                # used in the infinite-stream test
from typing import Iterable, Iterator


def batched(iterable: Iterable, n: int) -> Iterator[list]:  # generator function
    batch: list = []                               # Step 1: current batch
    for item in iterable:                          # Step 2: pull items lazily
        batch.append(item)                         # add to the batch
        if len(batch) == n:                        # full?
            yield batch                            # BLANK 1: emit and pause here
            batch = []                             # BLANK 2: fresh list (do not reuse the emitted one)
    if batch:                                      # BLANK 3: Step 3: emit the partial last batch
        yield batch


# ============================================
# TEST CASES
# ============================================
print(list(batched([1, 2, 3, 4, 5], 2)))           # Expected: [[1, 2], [3, 4], [5]]
print(list(batched("abcdef", 3)))                  # Expected: [['a', 'b', 'c'], ['d', 'e', 'f']]
print(list(batched([], 3)))                        # Expected: []

gen = batched(count(1), 3)                         # infinite source: 1, 2, 3, ...
print(list(islice(gen, 2)))                        # Expected: [[1, 2, 3], [4, 5, 6]]
print(next(batched(range(10), 4)))                 # Expected: [0, 1, 2, 3]
```

Each `yield` suspends the function and keeps its local state (`batch`). Resetting `batch = []` after yielding matters because the caller still holds the old list. The final `if batch` flushes the remainder.
हिंदी: `yield` function को pause करता है और local state सुरक्षित रखता है; आख़िर में बचा हुआ batch भी भेजना ज़रूरी है।

## [Q146. Complete Context Manager](../../py-practice/04-complete-code/146-complete-context-manager.md)

**Q.**

Complete the `Transaction` context manager: it prints `commit` when the block succeeds, `rollback` when it raises, and swallows only `ValueError`.

```python
from types import TracebackType


class Transaction:
    def ____(self) -> "Transaction":               # BLANK 1: called on entering `with`
        print("begin")
        return self

    def ____(                                      # BLANK 2: called on leaving `with`
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> bool:
        if exc_type is None:
            print("commit")
        else:
            print("rollback")
        return ____                                # BLANK 3: True only for ValueError
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from types import TracebackType                    # type for the traceback argument


class Transaction:
    def __enter__(self) -> "Transaction":          # BLANK 1: setup
        print("begin")                             # Step 1: start of the block
        return self                                # value bound by `as`

    def __exit__(                                  # BLANK 2: cleanup, always runs
        self,
        exc_type: type[BaseException] | None,      # exception class or None
        exc: BaseException | None,                 # exception instance or None
        tb: TracebackType | None,                  # traceback or None
    ) -> bool:
        if exc_type is None:                       # Step 2: no error
            print("commit")                        # success path
        else:
            print("rollback")                      # failure path
        return exc_type is not None and issubclass(exc_type, ValueError)  # BLANK 3: suppress ValueError only


# ============================================
# TEST CASES
# ============================================
with Transaction():                                # normal block
    print("work")                                  # Expected: begin / work / commit

with Transaction():                                # ValueError is swallowed
    raise ValueError("bad")                        # Expected: begin / rollback (no traceback)
print("after ValueError")                          # Expected: after ValueError

try:
    with Transaction():                            # KeyError is NOT swallowed
        raise KeyError("k")                        # Expected: begin / rollback
except KeyError as e:
    print("caught", e)                             # Expected: caught 'k'
```

`__exit__` receives the exception details, so it can pick commit or rollback. Returning `True` suppresses the exception; returning `False`/`None` lets it propagate, which is why `KeyError` still reaches the outer `try`.
हिंदी: `__exit__` को exception की जानकारी मिलती है — True लौटाने पर दबता है, वरना आगे जाता है।

## [Q147. Complete Iterator Class](../../py-practice/04-complete-code/147-complete-iterator-class.md)

**Q.**

Complete `Countdown` so `for n in Countdown(3)` prints 3, 2, 1 and the object can be iterated again.

```python
class Countdown:
    def __init__(self, start: int) -> None:
        self.start = start

    def __iter__(self) -> "____":                  # BLANK 1: iterator protocol: return what?
        self.current = self.start                  # reset so it is re-iterable
        return ____                                # BLANK 2

    def __next__(self) -> int:
        if self.current <= 0:
            raise ____                             # BLANK 3: signal "no more items"
        value = self.current
        self.current -= 1
        return value
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
class Countdown:
    def __init__(self, start: int) -> None:        # Step 1: store the starting number
        self.start = start                         # immutable config
        self.current = start                       # mutable iteration state

    def __iter__(self) -> "Countdown":             # BLANK 1: returns an iterator (itself)
        self.current = self.start                  # reset: allows a second loop
        return self                                # BLANK 2: self has __next__

    def __next__(self) -> int:                     # Step 2: produce the next value
        if self.current <= 0:                      # exhausted?
            raise StopIteration                    # BLANK 3: tells `for` to stop
        value = self.current                       # remember current value
        self.current -= 1                          # advance state
        return value                               # hand it out


# ============================================
# TEST CASES
# ============================================
print(list(Countdown(3)))                          # Expected: [3, 2, 1]
c = Countdown(2)                                   # one object
print(list(c), list(c))                            # Expected: [2, 1] [2, 1]  (re-iterable thanks to reset)
print(list(Countdown(0)))                          # Expected: []

it = iter(Countdown(1))                            # manual protocol use
print(next(it))                                    # Expected: 1
try:
    next(it)                                       # exhausted
except StopIteration:
    print("done")                                  # Expected: done
```

`for` calls `iter(obj)` once, then `next()` repeatedly until `StopIteration`. Resetting `current` in `__iter__` makes the object restartable, but two simultaneous loops would share state.
हिंदी: `for` पहले `iter()` फिर बार-बार `next()` बुलाता है; `StopIteration` पर रुक जाता है।

## [Q148. Complete Dataclass](../../py-practice/04-complete-code/148-complete-dataclass.md)

**Q.**

Complete the dataclass so instances are comparable by `price`, have a safe default list for `tags`, and validate `price >= 0`.

```python
from dataclasses import ____, field                # BLANK 1: the decorator


@____(order=True)                                  # BLANK 2: decorator generating __init__/__repr__/__eq__/<
class Product:
    price: float                                   # first field -> used for ordering
    name: str = field(compare=False)               # excluded from comparisons
    tags: list[str] = field(____=list)             # BLANK 3: safe mutable default

    def ____(self) -> None:                        # BLANK 4: hook that runs after __init__
        if self.price < 0:
            raise ValueError("price must be >= 0")
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from dataclasses import dataclass, field           # BLANK 1: tools we need


@dataclass(order=True)                             # BLANK 2: also generates <, <=, >, >=
class Product:
    price: float                                   # compared first (field order matters)
    name: str = field(compare=False)               # ignored by ==, <, ...
    tags: list[str] = field(default_factory=list)  # BLANK 3: new list per instance

    def __post_init__(self) -> None:               # BLANK 4: runs right after generated __init__
        if self.price < 0:                         # Step 1: validate
            raise ValueError("price must be >= 0") # reject bad data


# ============================================
# TEST CASES
# ============================================
a = Product(5.0, "pen")                            # tags defaults to []
b = Product(9.5, "book", ["paper"])                # explicit tags
print(a)                                           # Expected: Product(price=5.0, name='pen', tags=[])
print(a < b)                                       # Expected: True
print(Product(5.0, "pen") == Product(5.0, "ink"))  # Expected: True  (name excluded from compare)
print(sorted([b, a])[0].name)                      # Expected: pen

a.tags.append("x")                                 # mutate only a's list
print(Product(1.0, "z").tags)                      # Expected: []  (not shared)

try:
    Product(-1, "bad")                             # triggers __post_init__
except ValueError as e:
    print(e)                                       # Expected: price must be >= 0
```

The decorator writes the boilerplate; `order=True` compares fields as tuples in declaration order, skipping `compare=False`. `default_factory=list` builds a fresh list per instance; `__post_init__` validates.
हिंदी: Decorator boilerplate लिखता है, `default_factory` हर object को नई list देता है, `__post_init__` में validation होती है।

## [Q149. Complete Abstract Base Class](../../py-practice/04-complete-code/149-complete-abstract-base-class.md)

**Q.**

Complete `Shape` as an abstract base class so it cannot be instantiated and subclasses MUST implement `area()`.

```python
from ____ import ABC, ____                         # BLANK 1: module + the decorator name


class Shape(____):                                 # BLANK 2: base class
    @____                                          # BLANK 3: mark the method abstract
    def area(self) -> float: ...

    def describe(self) -> str:                     # concrete method shared by all
        return f"{type(self).__name__} with area {self.area():.2f}"
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import math                                        # for pi
from abc import ABC, abstractmethod                # BLANK 1: abc module


class Shape(ABC):                                  # BLANK 2: ABC makes the abstract check work
    @abstractmethod                                # BLANK 3: subclasses must override
    def area(self) -> float: ...                   # no body needed

    def describe(self) -> str:                     # concrete method reuses the abstract one
        return f"{type(self).__name__} with area {self.area():.2f}"


class Circle(Shape):                               # concrete subclass
    def __init__(self, r: float) -> None:
        self.r = r                                 # radius

    def area(self) -> float:                       # implements the abstract method
        return math.pi * self.r ** 2


class Rect(Shape):                                 # another concrete subclass
    def __init__(self, w: float, h: float) -> None:
        self.w, self.h = w, h                      # sides

    def area(self) -> float:
        return self.w * self.h


class Broken(Shape):                               # forgets to implement area()
    pass


# ============================================
# TEST CASES
# ============================================
print(Circle(1).describe())                        # Expected: Circle with area 3.14
print(Rect(2, 3).describe())                       # Expected: Rect with area 6.00

for cls in (Shape, Broken):                        # both are still abstract
    try:
        cls()                                      # instantiation fails
    except TypeError as e:
        print(e)
# Expected: Can't instantiate abstract class Shape without an implementation for abstract method 'area'
# Expected: Can't instantiate abstract class Broken without an implementation for abstract method 'area'
print(isinstance(Rect(1, 1), Shape))               # Expected: True
```

`ABCMeta` records abstract method names in `__abstractmethods__`; `object.__new__` refuses to create an instance while that set is non-empty. Error arises at instantiation, not at class definition.
हिंदी: `ABCMeta` abstract methods की list रखता है — खाली न हो तो object बनाते समय `TypeError` आता है।

## [Q150. Complete LRU Cache](../../py-practice/04-complete-code/150-complete-lru-cache.md)

**Q.**

Complete the LRU (Least Recently Used) cache with O(1) `get` and `put`. When full, evict the least recently used key.

```python
from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity: int) -> None:
        self.capacity = capacity
        self.data: OrderedDict[int, int] = OrderedDict()

    def get(self, key: int) -> int:
        if key not in self.data:
            return -1
        self.data.____(key)                        # BLANK 1: mark as most recently used
        return self.data[key]

    def put(self, key: int, value: int) -> None:
        if key in self.data:
            self.data.move_to_end(key)             # refresh
        self.data[key] = value
        if len(self.data) ____ self.capacity:      # BLANK 2: over capacity?
            self.data.____(last=____)              # BLANK 3, 4: pop the OLDEST item
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from collections import OrderedDict                # dict that supports reordering


class LRUCache:
    def __init__(self, capacity: int) -> None:     # Step 1: set the size limit
        self.capacity = capacity                   # max number of entries
        self.data: OrderedDict[int, int] = OrderedDict()  # oldest first, newest last

    def get(self, key: int) -> int:                # Step 2: read
        if key not in self.data:                   # miss
            return -1                              # conventional "not found"
        self.data.move_to_end(key)                 # BLANK 1: now the most recently used
        return self.data[key]                      # return the value

    def put(self, key: int, value: int) -> None:   # Step 3: write
        if key in self.data:                       # existing key
            self.data.move_to_end(key)             # refresh its position
        self.data[key] = value                     # insert or update
        if len(self.data) > self.capacity:         # BLANK 2: too many entries?
            self.data.popitem(last=False)          # BLANK 3/4: evict the oldest (front)


# ============================================
# TEST CASES
# ============================================
c = LRUCache(2)                                    # capacity 2
c.put(1, 1)                                        # {1}
c.put(2, 2)                                        # {1, 2}
print(c.get(1))                                    # Expected: 1   (order now 2, 1)
c.put(3, 3)                                        # evicts key 2
print(c.get(2))                                    # Expected: -1
c.put(4, 4)                                        # evicts key 1
print(c.get(1), c.get(3), c.get(4))                # Expected: -1 3 4
print(list(c.data))                                # Expected: [3, 4]
```

Every access moves the key to the end, so the first key is always the least recently used. `popitem(last=False)` removes it in O(1). All operations are O(1) average.
हिंदी: हर access key को end में ले जाता है, इसलिए front हमेशा सबसे पुराना होता है — `popitem(last=False)` उसे हटाता है।

## [Q151. Complete Binary Search](../../py-practice/04-complete-code/151-complete-binary-search.md)

**Q.**

Fill in the blanks so `binary_search(nums, target)` returns the index of `target` in a sorted list, or `-1`.

```python
def binary_search(nums: list[int], target: int) -> int:
    lo, hi = 0, ____                               # BLANK 1: last valid index
    while lo ____ hi:                              # BLANK 2: loop condition
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[mid] < target:
            lo = ____                              # BLANK 3: discard the left half
        else:
            hi = ____                              # BLANK 4: discard the right half
    return -1
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
def binary_search(nums: list[int], target: int) -> int:
    lo, hi = 0, len(nums) - 1                      # BLANK 1: inclusive range [lo, hi]
    while lo <= hi:                                # BLANK 2: <= so a 1-element range is checked
        mid = (lo + hi) // 2                       # Step 1: middle index (no overflow in Python)
        if nums[mid] == target:                    # Step 2: found
            return mid                             # return its index
        if nums[mid] < target:                     # target is on the right
            lo = mid + 1                           # BLANK 3: skip mid and everything left
        else:                                      # target is on the left
            hi = mid - 1                           # BLANK 4: skip mid and everything right
    return -1                                      # Step 3: range empty -> not present


# ============================================
# TEST CASES
# ============================================
nums = [1, 3, 5, 7, 9, 11]                         # must be sorted
print(binary_search(nums, 7))                      # Expected: 3
print(binary_search(nums, 1))                      # Expected: 0
print(binary_search(nums, 11))                     # Expected: 5
print(binary_search(nums, 4))                      # Expected: -1
print(binary_search([], 1))                        # Expected: -1
print(binary_search([5], 5))                       # Expected: 0
```

The search range `[lo, hi]` always contains the target if it exists. Each step halves it (`mid +/- 1` guarantees progress), so at most ~log2(n) iterations. `<=` ensures the last single element is tested.
हिंदी: हर step में range आधी होती है; `mid ± 1` से progress पक्का होता है और `<=` आख़िरी element भी जाँचता है।

## [Q152. Complete Merge Sort](../../py-practice/04-complete-code/152-complete-merge-sort.md)

**Q.**

Fill in the blanks to complete a stable merge sort (returns a new sorted list).

```python
def merge_sort(a: list[int]) -> list[int]:
    if len(a) ____ 1:                              # BLANK 1: base case
        return a
    mid = len(a) // 2
    left = merge_sort(a[:____])                    # BLANK 2: left half
    right = merge_sort(a[____:])                   # BLANK 3: right half
    return merge(left, right)


def merge(l: list[int], r: list[int]) -> list[int]:
    out: list[int] = []
    i = j = 0
    while i < len(l) and j < len(r):
        if l[i] ____ r[j]:                         # BLANK 4: <= keeps the sort stable
            out.append(l[i]); i += 1
        else:
            out.append(r[j]); j += 1
    return out + ____ + ____                       # BLANK 5, 6: leftovers
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
def merge_sort(a: list[int]) -> list[int]:         # returns a NEW sorted list
    if len(a) <= 1:                                # BLANK 1: 0 or 1 element is already sorted
        return a                                   # nothing to do
    mid = len(a) // 2                              # Step 1: split point
    left = merge_sort(a[:mid])                     # BLANK 2: sort the left half
    right = merge_sort(a[mid:])                    # BLANK 3: sort the right half
    return merge(left, right)                      # Step 2: combine


def merge(l: list[int], r: list[int]) -> list[int]:  # merge two SORTED lists
    out: list[int] = []                            # result
    i = j = 0                                      # read positions in l and r
    while i < len(l) and j < len(r):               # both have items
        if l[i] <= r[j]:                           # BLANK 4: on ties take left first (stable)
            out.append(l[i]); i += 1               # take from left
        else:
            out.append(r[j]); j += 1               # take from right
    return out + l[i:] + r[j:]                     # BLANK 5/6: one of these is empty, other is the rest


# ============================================
# TEST CASES
# ============================================
print(merge_sort([5, 2, 9, 1, 5, 6]))              # Expected: [1, 2, 5, 5, 6, 9]
print(merge_sort([]))                              # Expected: []
print(merge_sort([3]))                             # Expected: [3]
print(merge_sort([4, 3, 2, 1]))                    # Expected: [1, 2, 3, 4]
data = [3, 1, 2]
print(merge_sort(data), data)                      # Expected: [1, 2, 3] [3, 1, 2]  (input untouched)
```

Lists of length 0/1 are sorted; merging two sorted lists by always taking the smaller head yields a sorted list. Depth is log n and each level does O(n) work. `<=` keeps equal items in original order.
हिंदी: Base case पर list पहले से sorted है; दो sorted lists का merge हमेशा छोटा head लेकर sorted बनता है।

## [Q153. Complete Linked List](../../py-practice/04-complete-code/153-complete-linked-list.md)

**Q.**

Complete a singly linked list with `append`, `prepend`, iteration and `reverse()`.

```python
from __future__ import annotations
from typing import Iterator


class Node:
    def __init__(self, val: int, next: Node | None = None) -> None:
        self.val, self.next = val, next


class LinkedList:
    def __init__(self) -> None:
        self.head: Node | None = None

    def prepend(self, val: int) -> None:
        self.head = Node(val, ____)                # BLANK 1: link to the old head

    def append(self, val: int) -> None:
        if self.head is None:
            self.head = Node(val); return
        cur = self.head
        while cur.____ is not None:                # BLANK 2: walk to the last node
            cur = cur.next
        cur.next = Node(val)

    def __iter__(self) -> Iterator[int]:
        cur = self.head
        while cur:
            ____ cur.val                           # BLANK 3: produce the value
            cur = cur.next

    def reverse(self) -> None:
        prev = None
        cur = self.head
        while cur:
            cur.next, prev, cur = ____, cur, cur.next  # BLANK 4: flip the pointer
        self.head = prev
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from __future__ import annotations                 # allow Node | None before Node is defined
from typing import Iterator


class Node:
    def __init__(self, val: int, next: Node | None = None) -> None:
        self.val, self.next = val, next            # payload and pointer


class LinkedList:
    def __init__(self) -> None:
        self.head: Node | None = None              # empty list

    def prepend(self, val: int) -> None:           # O(1)
        self.head = Node(val, self.head)           # BLANK 1: new node points at the old head

    def append(self, val: int) -> None:            # O(n)
        if self.head is None:                      # empty list
            self.head = Node(val)                  # new node becomes head
            return
        cur = self.head                            # start at head
        while cur.next is not None:                # BLANK 2: stop at the LAST node
            cur = cur.next                         # advance
        cur.next = Node(val)                       # attach at the end

    def __iter__(self) -> Iterator[int]:           # makes list(ll) / for-loops work
        cur = self.head
        while cur:                                 # until we fall off the end
            yield cur.val                          # BLANK 3: emit the value
            cur = cur.next                         # move on

    def reverse(self) -> None:                     # O(n) time, O(1) space
        prev = None                                # reversed part starts empty
        cur = self.head
        while cur:
            cur.next, prev, cur = prev, cur, cur.next  # BLANK 4: flip pointer, step forward
        self.head = prev                           # prev is the new head


# ============================================
# TEST CASES
# ============================================
ll = LinkedList()
ll.append(2); ll.append(3)                         # 2 -> 3
ll.prepend(1)                                      # 1 -> 2 -> 3
print(list(ll))                                    # Expected: [1, 2, 3]
ll.reverse()                                       # 3 -> 2 -> 1
print(list(ll))                                    # Expected: [3, 2, 1]
print(list(LinkedList()))                          # Expected: []
one = LinkedList(); one.append(7); one.reverse()   # single node
print(list(one))                                   # Expected: [7]
```

`prepend` just re-points the head. `reverse` keeps `prev` (already reversed part) and `cur`; the tuple assignment evaluates the right side first, so `cur.next` is saved before being overwritten.
हिंदी: Tuple assignment पहले right side evaluate करता है, इसलिए `cur.next` खोए बिना pointer पलट जाता है।

## [Q154. Complete Stack Class](../../py-practice/04-complete-code/154-complete-stack-class.md)

**Q.**

Complete a generic `Stack` (LIFO) with `push`, `pop`, `peek`, `is_empty`, `len()` and a friendly error on empty pop.

```python
from typing import Generic, TypeVar

T = TypeVar("T")


class Stack(Generic[T]):
    def __init__(self) -> None:
        self._items: list[T] = []

    def push(self, item: T) -> None:
        self._items.____(item)                     # BLANK 1: add to the top

    def pop(self) -> T:
        if self.is_empty():
            raise IndexError("pop from empty stack")
        return self._items.____()                  # BLANK 2: remove from the top

    def peek(self) -> T:
        return self._items[____]                   # BLANK 3: look at the top without removing

    def is_empty(self) -> bool:
        return not self._items

    def ____(self) -> int:                         # BLANK 4: makes len(stack) work
        return len(self._items)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Generic, TypeVar                # generic container typing

T = TypeVar("T")                                   # element type


class Stack(Generic[T]):
    def __init__(self) -> None:
        self._items: list[T] = []                  # Step 1: end of the list = top of the stack

    def push(self, item: T) -> None:               # O(1)
        self._items.append(item)                   # BLANK 1: add on top

    def pop(self) -> T:                            # O(1)
        if self.is_empty():                        # guard: nothing to remove
            raise IndexError("pop from empty stack")  # clear message
        return self._items.pop()                   # BLANK 2: remove and return the top

    def peek(self) -> T:                           # O(1)
        if self.is_empty():                        # guard
            raise IndexError("peek from empty stack")
        return self._items[-1]                     # BLANK 3: last element = top

    def is_empty(self) -> bool:
        return not self._items                     # empty list is falsy

    def __len__(self) -> int:                      # BLANK 4: enables len(s) and truthiness
        return len(self._items)


# ============================================
# TEST CASES
# ============================================
s: Stack[int] = Stack()
s.push(1); s.push(2); s.push(3)                    # stack: 1 2 3 (top = 3)
print(s.peek())                                    # Expected: 3
print(s.pop(), s.pop())                            # Expected: 3 2
print(len(s), s.is_empty())                        # Expected: 1 False
s.pop()                                            # now empty
print(s.is_empty())                                # Expected: True
try:
    s.pop()                                        # pop on empty
except IndexError as e:
    print(e)                                       # Expected: pop from empty stack
```

The list's right end is the top, so push/pop are amortised O(1). Guarding against empty gives a clear `IndexError`, and `__len__` lets `len(s)` and `if s:` work naturally.
हिंदी: List का आख़िरी सिरा ही top है, इसलिए push/pop तेज़ हैं; `__len__` से `len(s)` काम करता है।

## [Q155. Complete Queue Class](../../py-practice/04-complete-code/155-complete-queue-class.md)

**Q.**

Fill in the blanks (`____`) to finish a FIFO `Queue` class backed by `collections.deque`.

```python
from collections import deque
from typing import Generic, TypeVar

T = TypeVar("T")

class Queue(Generic[T]):
    def __init__(self) -> None:
        self._items: deque[T] = ____()          # blank 1: create empty deque

    def enqueue(self, item: T) -> None:
        self._items.____(item)                  # blank 2: add at the back

    def dequeue(self) -> T:
        if not self._items:
            raise IndexError("dequeue from empty queue")
        return self._items.____()               # blank 3: remove from the FRONT in O(1)

    def peek(self) -> T:
        return self._items[____]                # blank 4: index of the front item

    def __len__(self) -> int:
        return ____(self._items)                # blank 5: number of items
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from collections import deque            # Step 1: deque = O(1) append/popleft
from typing import Generic, TypeVar      # Step 2: typing helpers for a generic class

T = TypeVar("T")                         # Step 3: type variable for item type

class Queue(Generic[T]):                 # Step 4: generic FIFO queue
    def __init__(self) -> None:          # Step 5: constructor
        self._items: deque[T] = deque()  # Blank 1 -> deque  (empty storage)

    def enqueue(self, item: T) -> None:  # Step 6: push to the back
        self._items.append(item)         # Blank 2 -> append

    def dequeue(self) -> T:              # Step 7: pop from the front
        if not self._items:              # guard: empty queue
            raise IndexError("dequeue from empty queue")  # clear error message
        return self._items.popleft()     # Blank 3 -> popleft (O(1))

    def peek(self) -> T:                 # Step 8: look at the front without removing
        return self._items[0]            # Blank 4 -> 0 (front index)

    def __len__(self) -> int:            # Step 9: len(q) support
        return len(self._items)          # Blank 5 -> len

    def __bool__(self) -> bool:          # bonus: `if q:` is False when empty
        return bool(self._items)         # delegate to deque truthiness

# ============================================
# TEST CASES
# ============================================
q: Queue[int] = Queue()                  # create an empty int queue
q.enqueue(1)                             # queue: [1]
q.enqueue(2)                             # queue: [1, 2]
q.enqueue(3)                             # queue: [1, 2, 3]
print(q.dequeue())                       # Expected: 1
print(q.peek())                          # Expected: 2
print(len(q))                            # Expected: 2
q.dequeue()                              # remove 2
q.dequeue()                              # remove 3
print(bool(q))                           # Expected: False
try:                                     # dequeue from empty
    q.dequeue()                          # raises IndexError
except IndexError as e:                  # catch it
    print(e)                             # Expected: dequeue from empty queue
```

`deque.append` adds at the right and `popleft` removes from the left, both O(1), so first-in is first-out. `list.pop(0)` shifts every element, making it O(n). `__len__` and `__bool__` make the queue behave like a built-in container.
हिंदी: `append` पीछे जोड़ता है और `popleft` आगे से निकालता है — दोनों O(1)।

## [Q156. Complete Pub/Sub System](../../py-practice/04-complete-code/156-complete-pub-sub-system.md)

**Q.**

Fill in the blanks (`____`) to finish a `PubSub` class with `subscribe` (returns an unsubscribe function), `publish`, and `unsubscribe`.

```python
from collections import defaultdict
from typing import Any, Callable

Handler = Callable[[Any], None]

class PubSub:
    def __init__(self) -> None:
        self._topics: dict[str, list[Handler]] = defaultdict(____)   # blank 1: default factory

    def subscribe(self, topic: str, handler: Handler) -> Callable[[], None]:
        self._topics[topic].____(handler)                            # blank 2: register handler
        return lambda: self.unsubscribe(topic, ____)                 # blank 3: which handler to remove

    def unsubscribe(self, topic: str, handler: Handler) -> None:
        if handler in self._topics[topic]:
            self._topics[topic].____(handler)                        # blank 4: remove it

    def publish(self, topic: str, data: Any) -> int:
        for handler in ____(self._topics[topic]):                    # blank 5: iterate over a COPY
            handler(data)
        return len(self._topics[topic])
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from collections import defaultdict       # Step 1: auto-create list per topic
from typing import Any, Callable          # Step 2: type hints

Handler = Callable[[Any], None]           # Step 3: alias for a handler type

class PubSub:                             # Step 4: the message bus
    def __init__(self) -> None:           # constructor
        self._topics: dict[str, list[Handler]] = defaultdict(list)  # Blank 1 -> list

    def subscribe(self, topic: str, handler: Handler) -> Callable[[], None]:  # Step 5
        self._topics[topic].append(handler)                    # Blank 2 -> append
        return lambda: self.unsubscribe(topic, handler)        # Blank 3 -> handler

    def unsubscribe(self, topic: str, handler: Handler) -> None:  # Step 6
        if handler in self._topics[topic]:                     # only remove if present
            self._topics[topic].remove(handler)                # Blank 4 -> remove

    def publish(self, topic: str, data: Any) -> int:           # Step 7: notify everyone
        for handler in list(self._topics[topic]):              # Blank 5 -> list (a copy!)
            handler(data)                                      # call each subscriber
        return len(self._topics[topic])                        # how many are still subscribed

# ============================================
# TEST CASES
# ============================================
bus = PubSub()                                       # create the bus
received: list[str] = []                             # collect messages here
unsub_a = bus.subscribe("news", lambda d: received.append(f"A:{d}"))  # subscriber A
bus.subscribe("news", lambda d: received.append(f"B:{d}"))            # subscriber B
bus.publish("news", "hello")                         # both get it
print(received)                                      # Expected: ['A:hello', 'B:hello']
unsub_a()                                            # A unsubscribes
bus.publish("news", "bye")                           # only B gets it
print(received)                                      # Expected: ['A:hello', 'B:hello', 'B:bye']
print(bus.publish("other", 1))                       # Expected: 0  (no subscribers)

# Self-unsubscribing handler works because we iterate over a copy:
bus2 = PubSub()                                      # new bus
calls: list[int] = []                                # record calls
def once(d: int) -> None:                            # handler that removes itself
    calls.append(d)                                  # record
    bus2.unsubscribe("t", once)                      # mutate list during publish
bus2.subscribe("t", once)                            # subscribe
bus2.subscribe("t", lambda d: calls.append(d * 10))  # second handler must still run
bus2.publish("t", 1)                                 # publish once
print(calls)                                         # Expected: [1, 10]
```

`defaultdict(list)` gives each topic its own handler list on first use. `subscribe` returns a closure that remembers `topic` and `handler`, giving a ready-made unsubscribe. Iterating over `list(...)` (a copy) stops a handler that unsubscribes itself from skipping the next one.
हिंदी: Copy पर loop करने से handler के बीच में unsubscribe होने पर भी कोई subscriber skip नहीं होता।

## [Q157. Complete Retry Logic](../../py-practice/04-complete-code/157-complete-retry-logic.md)

**Q.**

Fill in the blanks (`____`) to finish a `retry(times, delay, exceptions)` decorator with exponential backoff. It must keep the wrapped function's name and re-raise the last error.

```python
import functools
import time

def retry(times: int = 3, delay: float = 0.01, exceptions: tuple[type[BaseException], ...] = (Exception,)):
    def decorator(fn):
        @functools.____(fn)                            # blank 1: keep fn's metadata
        def wrapper(*args, **kwargs):
            wait = delay
            for attempt in range(1, times + 1):
                try:
                    return fn(*args, ____)             # blank 2: forward keyword args
                except ____ as exc:                    # blank 3: only retry these errors
                    if attempt == times:
                        ____                           # blank 4: re-raise last error
                    time.sleep(wait)
                    wait ____ 2                        # blank 5: double the wait (backoff)
        return wrapper
    return decorator
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import functools                            # Step 1: for wraps
import time                                 # Step 2: for sleep

def retry(times: int = 3, delay: float = 0.01,
          exceptions: tuple[type[BaseException], ...] = (Exception,)):  # Step 3: config
    def decorator(fn):                      # Step 4: receives the function
        @functools.wraps(fn)                # Blank 1 -> wraps (keeps __name__, __doc__)
        def wrapper(*args, **kwargs):       # Step 5: the replacement function
            wait = delay                    # current backoff delay
            for attempt in range(1, times + 1):          # attempts 1..times
                try:                        # try the call
                    return fn(*args, **kwargs)           # Blank 2 -> **kwargs
                except exceptions as exc:   # Blank 3 -> exceptions (tuple works in except)
                    if attempt == times:    # last attempt failed?
                        raise               # Blank 4 -> raise (keeps original traceback)
                    time.sleep(wait)        # wait before the next try
                    wait *= 2               # Blank 5 -> *= (exponential backoff)
        return wrapper                      # return the wrapper
    return decorator                        # return the decorator

# ============================================
# TEST CASES
# ============================================
calls = {"n": 0}                            # counts how often flaky() runs

@retry(times=3, delay=0.001, exceptions=(ValueError,))   # retry on ValueError only
def flaky() -> str:                         # fails twice, then works
    """Flaky function."""                   # docstring to check wraps
    calls["n"] += 1                         # count the call
    if calls["n"] < 3:                      # first two calls fail
        raise ValueError("boom")            # transient error
    return "ok"                             # third call succeeds

print(flaky())                              # Expected: ok
print(calls["n"])                           # Expected: 3
print(flaky.__name__, flaky.__doc__)        # Expected: flaky Flaky function.

@retry(times=2, delay=0.001)                # always-failing function
def always_fails() -> None:                 # never succeeds
    raise RuntimeError("nope")              # raise every time

try:                                        # run it
    always_fails()                          # 2 attempts, then raises
except RuntimeError as e:                   # last error is re-raised
    print("gave up:", e)                    # Expected: gave up: nope

@retry(times=3, delay=0.001, exceptions=(ValueError,))   # only ValueError is retried
def wrong_type() -> None:                   # raises another type
    raise KeyError("x")                     # not retried
try:                                        # run it
    wrong_type()                            # raises immediately
except KeyError:                            # KeyError escapes at once
    print("KeyError not retried")           # Expected: KeyError not retried
```

The loop calls `fn` up to `times` times; a success returns immediately, a failure sleeps then retries. A bare `raise` on the last attempt re-throws the original error with its traceback. `functools.wraps` copies name and docstring so debugging and introspection still work.
हिंदी: आख़िरी attempt पर bare `raise` original error वापस फेंकता है, और `wraps` function का नाम बचा लेता है।

## [Q158. Complete Pipe Function](../../py-practice/04-complete-code/158-complete-pipe-function.md)

**Q.**

Fill in the blanks (`____`) so `pipe(f, g, h)(x)` computes `h(g(f(x)))` (left to right).

```python
from functools import ____                      # blank 1: the fold helper
from typing import Callable, Any

def pipe(*funcs: Callable[[Any], Any]) -> Callable[[Any], Any]:
    def piped(value: Any) -> Any:
        return reduce(lambda acc, fn: ____(acc), funcs, ____)   # blanks 2, 3
    return piped

add1 = lambda x: x + 1
double = lambda x: x * 2
print(pipe(add1, double)(5))     # should print 12
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from functools import reduce                 # Blank 1 -> reduce
from typing import Callable, Any             # Step 1: type hints

def pipe(*funcs: Callable[[Any], Any]) -> Callable[[Any], Any]:   # Step 2: take any functions
    def piped(value: Any) -> Any:            # Step 3: returned function takes the start value
        return reduce(lambda acc, fn: fn(acc), funcs, value)      # Blanks 2,3 -> fn(acc), value
    return piped                             # Step 4: return the pipeline

# ============================================
# TEST CASES
# ============================================
add1 = lambda x: x + 1                       # +1
double = lambda x: x * 2                     # *2
square = lambda x: x ** 2                    # squared
print(pipe(add1, double)(5))                 # Expected: 12   ((5+1)*2)
print(pipe(double, add1)(5))                 # Expected: 11   ((5*2)+1) — order matters
print(pipe(add1, double, square)(1))         # Expected: 16   (((1+1)*2)**2)
print(pipe()(7))                             # Expected: 7    (no functions = identity)
print(pipe(str.strip, str.upper, len)("  hi "))   # Expected: 2
```

`reduce` folds the list of functions: start with `value`, then apply each function to the running result (`acc`). With no functions, `reduce` returns the initial value, so `pipe()` is the identity function.
हिंदी: `reduce` initial value से शुरू करके हर function को पिछले result पर apply करता है।

## [Q159. Complete Async Gather Wrapper](../../py-practice/04-complete-code/159-complete-async-gather-wrapper.md)

**Q.**

Fill in the blanks (`____`) to finish `gather_limited`, which runs coroutines concurrently (max N at a time) and returns results in the SAME order as the input.

```python
import asyncio
from collections.abc import Awaitable

async def gather_limited(coros: list[Awaitable], limit: int) -> list:
    sem = asyncio.____(limit)                   # blank 1: limits concurrency

    async def run(coro: Awaitable):
        async ____ sem:                         # blank 2: acquire/release the semaphore
            return ____ coro                    # blank 3: wait for the result

    return await asyncio.____(*(run(c) for c in coros))   # blank 4: run all concurrently, keep order
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio                                   # Step 1: event loop tools
from collections.abc import Awaitable            # Step 2: type hint

async def gather_limited(coros: list[Awaitable], limit: int) -> list:  # Step 3
    sem = asyncio.Semaphore(limit)               # Blank 1 -> Semaphore

    async def run(coro: Awaitable):              # Step 4: wrapper that respects the limit
        async with sem:                          # Blank 2 -> with (async context manager)
            return await coro                    # Blank 3 -> await

    return await asyncio.gather(*(run(c) for c in coros))   # Blank 4 -> gather (keeps order)

# ============================================
# TEST CASES
# ============================================
running = 0                                      # how many tasks run right now
peak = 0                                         # highest concurrency seen

async def job(i: int, delay: float) -> int:      # simulated I/O task
    global running, peak                         # share counters
    running += 1                                 # task started
    peak = max(peak, running)                    # track the maximum
    await asyncio.sleep(delay)                   # simulated I/O wait
    running -= 1                                 # task finished
    return i * 10                                # result depends on the input

async def main() -> None:                        # test driver
    delays = [0.03, 0.01, 0.02, 0.01, 0.01]      # different speeds: finish order != input order
    coros = [job(i, d) for i, d in enumerate(delays)]   # create coroutine objects
    results = await gather_limited(coros, limit=2)      # at most 2 at once
    print(results)                               # Expected: [0, 10, 20, 30, 40]  (input order)
    print(peak)                                  # Expected: 2  (never above the limit)

asyncio.run(main())                              # run the test
```

Each wrapped coroutine must acquire the semaphore before running, so only `limit` of them execute at once. `gather` collects results by position, not by finish time, so order matches the input. Coroutines are lazy: nothing runs until `gather` schedules them.
हिंदी: Semaphore एक साथ चलने वाले tasks की संख्या रोकता है, और `gather` result को input की position से लौटाता है।

## [Q160. Complete a Class with __getitem__ and __len__](../../py-practice/04-complete-code/160-complete-class-with-getitem-and-len.md)

**Q.**

Fill in the blanks (`____`) so `Playlist` supports `len()`, indexing, slicing, `in`, and `for` loops, using only `__len__` and `__getitem__`.

```python
class Playlist:
    def __init__(self, *songs: str) -> None:
        self._songs = list(songs)

    def ____(self) -> int:                      # blank 1: len(p)
        return len(self._songs)

    def ____(self, index):                      # blank 2: p[i] and p[a:b]
        if isinstance(index, ____):             # blank 3: slice object?
            return Playlist(*self._songs[index])
        return self._songs[index]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
class Playlist:                                   # Step 1: custom sequence-like class
    def __init__(self, *songs: str) -> None:      # Step 2: take any number of songs
        self._songs = list(songs)                 # store them privately

    def __len__(self) -> int:                     # Blank 1 -> __len__
        return len(self._songs)                   # delegate to the list

    def __getitem__(self, index):                 # Blank 2 -> __getitem__
        if isinstance(index, slice):              # Blank 3 -> slice (p[1:3] passes a slice)
            return Playlist(*self._songs[index])  # return a new Playlist, not a plain list
        return self._songs[index]                 # int index (negative works, IndexError ends loops)

    def __repr__(self) -> str:                    # nice printing
        return f"Playlist({', '.join(map(repr, self._songs))})"   # readable form

# ============================================
# TEST CASES
# ============================================
p = Playlist("a", "b", "c", "d")                  # build a playlist
print(len(p))                                     # Expected: 4
print(p[0], p[-1])                                # Expected: a d
print(p[1:3])                                     # Expected: Playlist('b', 'c')
print("c" in p)                                   # Expected: True   (falls back to __getitem__ loop)
print([s.upper() for s in p])                     # Expected: ['A', 'B', 'C', 'D']
print(list(reversed(p)))                          # Expected: ['d', 'c', 'b', 'a']  (uses __len__ + __getitem__)
try:                                              # out of range index
    p[10]                                         # list raises IndexError
except IndexError as e:                           # catch it
    print(e)                                      # Expected: list index out of range
```

`len()` calls `__len__`; `p[x]` calls `__getitem__(x)`, passing a `slice` object for `p[a:b]`. With no `__iter__`, Python iterates by calling `__getitem__(0), (1), ...` until `IndexError`, and `reversed()` uses `__len__` too.
हिंदी: `__iter__` न हो तो Python 0,1,2... index से `__getitem__` बुलाकर IndexError तक loop चलाता है।
