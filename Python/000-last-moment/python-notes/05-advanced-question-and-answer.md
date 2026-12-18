# Advanced Q&A

## Important scenario Q&A

**Q. A descriptor or property runs an expensive lookup during logging. How would you diagnose it?**

**A.** Trace attribute access and inspect what representation calls. Keep diagnostic paths cheap and add a test guarding against unexpected I/O.

## [136. Iterators — Complete Guide](../../python-notes/05-advanced/136-iterators-complete-guide.md)

**Q1. What methods make an object an iterator?**

**A.** `__iter__()` (returning itself) and `__next__()` (returning the next value or raising `StopIteration`).

**Q2. How does `for` end without an error?**

**A.** The loop catches `StopIteration` internally and exits cleanly.

**Q3. Why use iterators instead of lists?**

**A.** Memory (constant instead of O(n)), laziness (compute only what you need) and ability to model infinite streams.

**Q4. Are iterators reusable?**

**A.** No. Once exhausted they stay exhausted. Call `iter()` on the original iterable again for a fresh one, or use `itertools.tee`.

**Q5. Name useful `itertools` functions.**

**A.** `count`, `cycle`, `islice`, `chain`, `groupby`, `tee`, `product`, `permutations`, and `batched` (3.12+).

**Q. Tricky interview question**

**Q**: What is the output?

```python
it = iter([1, 2, 3, 4])
print(2 in it)
print(list(it))
data = iter("abc")
print(list(zip(data, data)))
```

**A.**

```
True
[3, 4]
[('a', 'b')]
```
`2 in it` consumes the iterator up to and including `2`, so only `[3, 4]` remains. In `zip(data, data)` both arguments are the same iterator, so values are taken alternately: `a` and `b` form a pair, then `c` is taken but `data` has nothing for the second slot, so it is dropped (and `c` is lost).

## [137. Iterables vs Iterators](../../python-notes/05-advanced/137-iterables-vs-iterators.md)

**Q1. What is the difference between an iterable and an iterator?**

**A.** An iterable has `__iter__` returning an iterator; an iterator has `__next__` (and `__iter__` returning itself) and keeps the position.

**Q2. Is a list an iterator?**

**A.** No. `next([1, 2])` raises `TypeError`. You need `iter([1, 2])` first.

**Q3. Is a generator iterable or iterator?**

**A.** Both. A generator is an iterator (it has `__next__`) and, since `iter(gen) is gen`, it is also iterable.

**Q4. Why can a file be read only once with `for`?**

**A.** A file object is an iterator with an internal file pointer. After the end, nothing is left unless you `seek(0)` or reopen it.

**Q5. How do you check them in code?**

**A.** `isinstance(x, collections.abc.Iterable)` and `isinstance(x, collections.abc.Iterator)`.

**Q. Tricky interview question**

**Q**: What is the output?

```python
nums = [1, 2, 3]
it = iter(nums)
nums.append(4)
print(list(it))

d = {"a": 1}
it2 = iter(d)
try:
    d["b"] = 2
    next(it2)
except RuntimeError as e:
    print("RuntimeError:", e)

print(list(map(str, range(2))) == list(map(str, range(2))))
```

**A.**

```
[1, 2, 3, 4]
RuntimeError: dictionary changed size during iteration
True
```
A list iterator reads the live list, so the appended `4` is seen. A dict iterator detects a size change and raises `RuntimeError`. Each `map(...)` call makes its own fresh iterator, so comparing two separate lists is `True`.

## [138. __iter__ + __next__](../../python-notes/05-advanced/138-iter-and-next.md)

**Q1. What is the iterator protocol?**

**A.** A class implements `__iter__()` returning an iterator and `__next__()` returning the next value or raising `StopIteration`.

**Q2. Should `__iter__` of an iterator return `self`?**

**A.** Yes. That lets iterators be used wherever iterables are expected, such as in `for` loops.

**Q3. Can a class have only `__getitem__` and still be iterable?**

**A.** Yes, the legacy protocol: Python calls `__getitem__(0)`, `(1)`, ... until `IndexError`. Prefer `__iter__` in new code.

**Q4. Class iterator or generator?**

**A.** Use a generator for simplicity. Use a class when you need extra methods, public state (like `api_calls`), reset ability or a reusable iterable with separate iterators.

**Q5. What happens if `__next__` never stops?**

**A.** The loop is infinite. Guard with `itertools.islice` or a counter.

**Q. Tricky interview question**

**Q**: What is the output?

```python
class Gen:
    def __iter__(self):
        print("iter called")
        return iter([1, 2])

g = Gen()
print(list(g))
print(list(g))
print(sum(g))

def stopper():
    raise StopIteration

class Weird:
    def __iter__(self): return self
    def __next__(self): return stopper()

print(list(Weird()))
```

**A.**

```
iter called
[1, 2]
iter called
[1, 2]
iter called
3
[]
```
`__iter__` runs once per loop or conversion, so every pass prints. `Weird.__next__` raises `StopIteration` through a helper function, which also ends iteration, so `list()` returns `[]`. (Inside a generator this would become `RuntimeError` since PEP 479.)

## [139. Generators — Complete Guide](../../python-notes/05-advanced/139-generators.md)

**Q1. What is the difference between a generator and a list?**

**A.** A list stores all values in memory at once (eager). A generator produces values one at a time on demand (lazy). List: O(n) memory, O(1) random access. Generator: O(1) memory, forward-only (no random access, can't rewind). Use generators for large/infinite data; lists when you need random access or reuse values.

**Q2. What is `yield from`?**

**A.** `yield from iterable` is equivalent to `for item in iterable: yield item` but more efficient (C-level loop, no Python overhead). It also properly forwards `.send()`, `.throw()`, and `.close()` to the sub-generator — critical for coroutine delegation. Used to compose generators and build generator pipelines.

**Q3. What is a generator expression vs list comprehension?**

**A.** `[x**2 for x in range(n)]` — list comprehension → creates a list immediately, O(n) memory. `(x**2 for x in range(n))` — generator expression → creates a generator object, O(1) memory, lazy. Use `()` instead of `[]`. Pass generator expressions directly to functions: `sum(x**2 for x in range(n))` — no need for `[]`.

**Q4. How does `send()` work with generators?**

**A.** `send(value)` resumes the generator AND passes `value` as the result of the `yield` expression inside the generator. First call must be `next()` or `send(None)` — you can't send a value to a generator that hasn't started yet. This bidirectional communication was the basis for Python's coroutines before `async/await`.

**Q5. How are generators related to `async/await` in Python?**

**A.** Python's `async/await` is built on generators. An `async def` function is a coroutine — which is a generator-based state machine under the hood. `await expr` is equivalent to `yield from expr` in a coroutine context. The event loop calls `send()` on coroutines to resume them after I/O completes. `asyncio` is the framework that manages the event loop.

**Q. Tricky interview question**

```python
# What will this print?
def gen():
    print("start")
    x = yield 1          # yield AND receive a sent value!
    print(f"got: {x}")
    yield 2

g = gen()
print(next(g))           # A
print(g.send("hello"))   # B
```

**A.**

- `next(g)` → runs until `yield 1` → prints "start", returns `1` → **A prints: start, then 1**
- `g.send("hello")` → resumes, assigns `"hello"` to `x` → runs until `yield 2` → prints "got: hello", returns `2` → **B prints: got: hello, then 2**

`send()` is a two-way channel: you can both receive from and send values into a generator. This is how coroutines worked before `async/await`.

## [140. yield Statement](../../python-notes/05-advanced/140-yield-statement.md)

**Q1. What is the difference between `return` and `yield`?**

**A.** `return` ends the function and discards its state. `yield` pauses it, keeps the state and can be resumed.

**Q2. What does calling a generator function return?**

**A.** A generator object. No code runs until `next()` (or a loop) asks for a value.

**Q3. How do you send a value into a generator?**

**A.** With `gen.send(value)`; the paused `yield` expression evaluates to that value. Call `next(gen)` once first to prime it.

**Q4. What happens on `gen.close()`?**

**A.** `GeneratorExit` is raised at the paused `yield`, so `finally` blocks run. Catching it and yielding again causes a `RuntimeError`.

**Q5. What is a generator expression?**

**A.** `(x * x for x in data)`: a one-line generator. It is lazy, unlike a list comprehension `[x * x for x in data]`.

**Q. Tricky interview question**

**Q**: What is the output?

```python
def g():
    x = yield 1
    print("got", x)
    y = yield 2
    print("got", y)

it = g()
print(next(it))
print(it.send("A"))
try:
    it.send("B")
except StopIteration:
    print("stop")

def h():
    yield
print(list(h()))
```

**A.**

```
1
got A
2
got B
stop
[None]
```
`yield 1` pauses; `send("A")` resumes and `x` becomes `"A"`, then runs to `yield 2`. The next `send("B")` makes `y = "B"`, prints it and the function ends, raising `StopIteration`. A bare `yield` produces `None`.

## [141. yield from](../../python-notes/05-advanced/141-yield-from.md)

**Q1. What is the difference between `yield from gen` and `for x in gen: yield x`?**

**A.** `yield from` also forwards `send()`, `throw()` and `close()`, and returns the sub-generator's `return` value. The loop does none of that and is slower.

**Q2. What can follow `yield from`?**

**A.** Any iterable: list, tuple, string, dict, generator, `range`, etc.

**Q3. How do you get the return value of a sub-generator?**

**A.** `result = yield from sub()`. Outside a generator, catch `StopIteration` and read `.value`.

**Q4. Where is `yield from` used historically?**

**A.** In `asyncio` coroutines before Python 3.5 (`@asyncio.coroutine`). Modern code uses `async`/`await`.

**Q5. Does `yield from` work in async generators?**

**A.** No, it is a `SyntaxError` there. Use `async for` with `yield`.

**Q. Tricky interview question**

**Q**: What is the output?

```python
def inner():
    x = yield 1
    print("inner got", x)
    return "R"

def outer():
    r = yield from inner()
    print("outer got", r)
    yield "last"

g = outer()
print(next(g))
print(g.send("hello"))
print(list(outer()))
```

**A.**

```
1
inner got hello
outer got R
last
inner got None
outer got R
[1, 'last']
```
`send("hello")` goes straight through `yield from` into `inner`. When `inner` returns `"R"`, `outer` receives it as the value of `yield from`. In `list(outer())` no value is sent, so `x` is `None`, and `list` collects `1` and `"last"`.

## [142. Generator Pipeline](../../python-notes/05-advanced/142-generator-pipeline.md)

**Q1. Why are generator pipelines memory efficient?**

**A.** Each stage holds one item at a time. No intermediate list exists, so memory is O(1) per stage instead of O(n).

**Q2. When does the work actually happen?**

**A.** When the final consumer (a `for` loop, `sum`, `list`, `next`) pulls values. Building the chain does no work.

**Q3. How can you stop a pipeline early?**

**A.** `break` from the loop, use `itertools.islice`, or call `.close()`. Upstream stages are then never asked for more.

**Q4. How do you debug a pipeline?**

**A.** Test each stage separately with a small list. Add a pass-through `peek` stage that prints and yields the same item.

**Q5. Pipeline of generators or `asyncio` queues?**

**A.** Generators are single-threaded and synchronous: simple and fast for CPU/file work. For network I/O and concurrency use async generators or queues.

**Q. Tricky interview question**

**Q**: What is the output?

```python
def a():
    for i in range(3):
        print("a", i)
        yield i

def b(src):
    for x in src:
        print("b", x)
        yield x * 10

p = b(a())
print("start")
print(next(p))
print(next(p))
```

**A.**

```
start
a 0
b 0
0
a 1
b 1
10
```
Nothing prints until the first `next(p)`. Each `next` pulls exactly one item through both stages, so the trace lines interleave per item, not stage by stage. The second `next` continues exactly where each generator was paused.

## [143. Coroutines Basics](../../python-notes/05-advanced/143-coroutines-basics.md)

**Q1. What is the difference between a coroutine and a generator?**

**A.** A generator mainly produces values (`yield`). A coroutine consumes values and cooperates with a scheduler (`send`, `await`). Technically generator-based coroutines are generators used for input.

**Q2. What does `async def` return when called?**

**A.** A coroutine object. It runs only when awaited, wrapped in a task, or passed to `asyncio.run`.

**Q3. Coroutines vs threads?**

**A.** Coroutines are cooperative (they switch only at `await`), very cheap, and run in a single thread, so there are no data races between awaits. Threads are preemptive and heavier. Coroutines do not speed up CPU-bound work.

**Q4. What is `await` doing?**

**A.** It pauses the current coroutine until the awaited object finishes, letting the event loop run other tasks meanwhile.

**Q5. Are old `@asyncio.coroutine` and `yield from` coroutines still used?**

**A.** No. `@asyncio.coroutine` was removed in Python 3.11. Use `async def` and `await`.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import asyncio

async def work(n):
    print("start", n)
    await asyncio.sleep(0)
    print("end", n)

async def main():
    await asyncio.gather(work(1), work(2))

asyncio.run(main())

def co():
    x = yield 1
    print("x =", x)

c = co()
print(next(c))
try:
    c.send(5)
except StopIteration:
    print("done")
```

**A.**

```
start 1
start 2
end 1
end 2
1
x = 5
done
```
Both coroutines start before either ends, because `await asyncio.sleep(0)` hands control back to the event loop. It is concurrency in one thread, not parallelism. In the generator part, `next` runs to `yield 1`, `send(5)` makes `x = 5`, and the function then ends, raising `StopIteration`.

## [144. Context Managers — Complete Guide](../../python-notes/05-advanced/144-context-managers.md)

**Q1. What are the three parameters passed to `__exit__`?**

**A.** `(exc_type, exc_val, exc_tb)` — the exception class, the exception instance, and the traceback object. If no exception occurred, all three are `None`. You can inspect `exc_type` to decide whether to suppress, log, or transform the exception. `return True` suppresses; `return False` or `return None` propagates.

**Q2. What is the difference between `@contextmanager` and the class-based approach?**

**A.** Both are equivalent. `@contextmanager` is simpler: code before `yield` = `__enter__`, code after `yield` = `__exit__`. Class-based is better when the context manager has complex state, multiple methods, or needs to be subclassed. `@contextmanager` can't suppress exceptions by not re-raising them in the `except` block (silently consuming the exception); a class `__exit__` returns `True` to suppress explicitly.

**Q3. What is `ExitStack` and when would you use it?**

**A.** `contextlib.ExitStack` is a context manager that manages a dynamic stack of context managers. Use it when: (1) you don't know at write time how many context managers you'll need, (2) you want to conditionally add context managers, (3) you want to register cleanup callbacks. `stack.enter_context(cm)` calls `cm.__enter__()` and registers `cm.__exit__()` for cleanup.

**Q4. What is the difference between `contextmanager` and `asynccontextmanager`?**

**A.** `@contextmanager` uses a regular generator (`yield`), works with synchronous `with` statements. `@asynccontextmanager` uses an async generator (`async def` + `yield`), works with `async with` statements. Async context managers call `__aenter__` and `__aexit__` (note the `a`). Use async for I/O-bound resources: DB connections, HTTP sessions, Redis.

**Q5. How does FastAPI's `lifespan` work?**

**A.** FastAPI 0.93+ accepts a `lifespan` async context manager function. Code before `yield` runs at startup (after `app = FastAPI(lifespan=...)` and before the first request). `yield` marks the running state. Code after `yield` runs at shutdown. This replaced the older `@app.on_event("startup")` / `@app.on_event("shutdown")` decorators and is the recommended approach.

**Q. Tricky interview question**

```python
from contextlib import contextmanager

@contextmanager
def managed():
    print("enter")
    try:
        yield
    except ValueError:
        print("caught ValueError")
        # No re-raise!

with managed():
    print("inside")
    raise ValueError("oops")

print("after with")
```

**A.**

```
enter
inside
caught ValueError
after with        ← prints! Exception was suppressed
```
The `@contextmanager` function caught the `ValueError` and didn't re-raise it — equivalent to `__exit__` returning `True`. Code after the `with` block continues normally. This is a subtle difference from the class-based approach where you must explicitly `return True` to suppress.

## [145. with Statement](../../python-notes/05-advanced/145-with-statement.md)

**Q1. What does `with` guarantee?**

**A.** That `__exit__` is called when the block ends, whether it ends normally, by `return`/`break`/`continue`, or by an exception.

**Q2. What are the arguments of `__exit__`?**

**A.** `exc_type`, `exc_value`, `traceback`. All three are `None` when there was no exception.

**Q3. How do you handle two resources in one statement?**

**A.** `with A() as a, B() as b:`. They exit in reverse order. Python 3.10+ allows parentheses around the list for multi-line layout.

**Q4. Is `with` only for files?**

**A.** No. Locks, DB sessions and transactions, temp directories, HTTP clients, mocks (`unittest.mock.patch`), timers and decimal precision (`decimal.localcontext`).

**Q5. Difference from `try/finally`?**

**A.** `with` packages setup and cleanup inside the object so you do not repeat it; it also passes exception details to `__exit__` and can suppress the error.

**Q. Tricky interview question**

**Q**: What is the output?

```python
class M:
    def __enter__(self):
        print("enter")
        return self
    def __exit__(self, t, v, tb):
        print("exit", t.__name__ if t else None)
        return True

def f():
    with M():
        return "from block"
    return "after"

print(f())
with M():
    1 / 0
print("end")
```

**A.**

```
enter
exit None
from block
enter
exit ZeroDivisionError
end
```
`return` inside `with` still runs `__exit__` (with no exception) before the function returns. Since `__exit__` returns `True`, the `ZeroDivisionError` is swallowed and execution continues to `print("end")`.

## [146. Custom Context Manager](../../python-notes/05-advanced/146-custom-context-manager.md)

**Q1. What must a class have to be a context manager?**

**A.** `__enter__(self)` and `__exit__(self, exc_type, exc, tb)`. For `async with` it needs `__aenter__` and `__aexit__`.

**Q2. What does `as x` bind to?**

**A.** The return value of `__enter__`, which is often `self` but can be anything (a connection, a cursor, a path).

**Q3. How do you re-raise a different error from `__exit__`?**

**A.** Raise the new exception inside `__exit__` (use `raise New(...) from exc` to keep the chain).

**Q4. Is `__exit__` called if `__enter__` fails?**

**A.** No. Only if `__enter__` returned normally.

**Q5. Class or `@contextmanager`?**

**A.** A class when you need reusable state, several methods or reentrancy control. `@contextmanager` for short setup/cleanup flows (next topic).

**Q. Tricky interview question**

**Q**: What is the output?

```python
class C:
    def __init__(self):
        print("init")
    def __enter__(self):
        print("enter")
        raise RuntimeError("fail")
    def __exit__(self, *a):
        print("exit")

try:
    with C():
        print("body")
except RuntimeError:
    print("caught")

class D:
    def __enter__(self): return 42
    def __exit__(self, *a): return False

with D() as x, D() as y:
    print(x + y)
```

**A.**

```
init
enter
caught
84
```
If `__enter__` itself raises, the block never starts and `__exit__` is NOT called. The `as` name gets whatever `__enter__` returns (`42`), not the manager object, so `x + y` is `84`.

## [147. contextlib Module](../../python-notes/05-advanced/147-contextlib-module.md)

**Q1. How does `@contextmanager` work?**

**A.** It wraps a generator in a class with `__enter__` (runs until `yield`) and `__exit__` (resumes after the yield, throwing the block's exception into it if one occurred).

**Q2. What is `ExitStack` for?**

**A.** To manage a dynamic number of context managers or cleanup callbacks, with guaranteed reverse-order exit, and to transfer ownership with `pop_all()`.

**Q3. What is the difference between `suppress` and `try/except/pass`?**

**A.** Same effect for the listed exceptions; `suppress` is shorter and clearly signals intent. Code after the failing line inside the block is skipped in both.

**Q4. What are `closing` and `aclosing` for?**

**A.** They call `.close()` or `await .aclose()` for objects that have those methods but are not context managers themselves. `aclosing` needs Python 3.10+.

**Q5. Can a context manager also be used as a decorator?**

**A.** Yes. Managers made with `@contextmanager` (and subclasses of `ContextDecorator`) work as `@tracked()` decorators, a new instance of the context is created for every call.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from contextlib import contextmanager

@contextmanager
def m():
    print("A")
    try:
        yield 1
    except ZeroDivisionError:
        print("handled")
    print("B")

with m() as v:
    print("v =", v)
    1 / 0
print("end")

m2 = m()
print(type(m2).__name__)
```

**A.**

```
A
v = 1
handled
B
end
_GeneratorContextManager
```
The `ZeroDivisionError` is thrown into the generator at `yield`. It is caught, so `m()` finishes normally and the error is swallowed (the generator did not re-raise). Because it was handled, `with` continues after the block. Without the `except`, the error would propagate. `m()` returns a `_GeneratorContextManager` object.

## [148. Decorators — Deep Dive](../../python-notes/05-advanced/148-decorators-deep-dive.md)

**Q1. What is a decorator and what does `@deco` really do?**

**A.** A decorator is a callable that takes a function and returns a replacement. `@deco` above `def f` equals `f = deco(f)` executed right after the function is created.

**Q2. Why do we use `functools.wraps`?**

**A.** Without it the wrapper replaces `__name__`, `__doc__`, `__module__` and the signature of the original. That breaks debugging, `help()`, pytest and FastAPI's introspection. `wraps` copies them and also sets `__wrapped__` so `inspect.signature` can follow it.

**Q3. How do you write a decorator that takes arguments?**

**A.** Add one more level: an outer function receives the arguments and returns the real decorator, which returns the wrapper. Three nested functions in total.

**Q4. How do you support both `@retry` and `@retry(attempts=5)`?**

**A.** Make the first parameter optional (`_func=None`) and the rest keyword-only. If `_func` is given, you were called without parentheses, so decorate immediately; otherwise return the decorator.

**Q5. How do you type a decorator so the type checker keeps the signature?**

**A.** Use `ParamSpec` and `TypeVar`: `def deco(func: Callable[P, R]) -> Callable[P, R]` and `*args: P.args, **kwargs: P.kwargs` in the wrapper (typing module, Python 3.10+).

**Q. Tricky interview question**

```python
# What will this output?
def reg(f):
    print("registering", f.__name__)
    return f

@reg
def one():
    pass

print("after def")
one()
one()
```

**A.** It prints `registering one` and then `after def`; the two `one()` calls print nothing. A decorator runs once, at definition (import) time, not on every call. Only the code inside `wrapper` runs on each call. This is why decorators that register routes (like `@app.get`) work at import time, and why heavy work placed directly in the decorator body slows application startup.

## [149. Class-based Decorators](../../python-notes/05-advanced/149-class-based-decorators.md)

**Q1. Why use a class instead of a function for a decorator?**

**A.** When the decorator needs readable state (counters, caches), extra methods (`reset`, `stats`) or configuration. Instance attributes are easier to read and test than closure variables with `nonlocal`.

**Q2. How do `__init__` and `__call__` split work in a decorator without arguments?**

**A.** `__init__` receives the function at decoration time and sets up state. `__call__` runs on every call of the decorated name and forwards to the stored function.

**Q3. How does it change when the decorator takes arguments?**

**A.** `__init__` receives the arguments (`ttl=60`). Then `__call__` receives the function once and returns a wrapper function. Later calls go to the wrapper, not to `__call__` of the class.

**Q4. Why does a class-based decorator break on methods?**

**A.** Functions are descriptors: `obj.method` triggers `function.__get__` which binds `self`. A plain class instance has no `__get__`, so `self` is never passed. Define `__get__` returning `MethodType(self, obj)`.

**Q5. Which is faster, class-based or function-based?**

**A.** Function wrappers are slightly faster, since a call on an instance goes through `__call__` lookup. The difference is tiny; choose by clarity, not speed.

**Q. Tricky interview question**

```python
# What will this output?
class Count:
    def __init__(self, f):
        self.f = f
        self.n = 0
    def __call__(self, *a):
        self.n += 1
        return self.f(*a)

@Count
def a(): pass

@Count
def b(): pass

a(); a(); b()
print(a.n, b.n)
print(type(a), callable(a))
```

**A.** `2 1` and then `<class '__main__.Count'> True`. Every `@Count` creates a new `Count` instance, so `a` and `b` have separate counters. `a` is no longer a function; it is a `Count` object, but `callable(a)` is still `True` because the class defines `__call__`.

## [150. Stacked Decorators](../../python-notes/05-advanced/150-stacked-decorators.md)

**Q1. In what order are stacked decorators applied and executed?**

**A.** Applied bottom to top (`f = A(B(f))`, so `B` first). On a call, the outermost wrapper (top decorator) starts first, then the next one, then the real function; the return path is the reverse.

**Q2. Why does order matter for caching and auth?**

**A.** If the cache is outside auth, a cached response is served without any permission check. Put security outermost, then rate limiting/timing, then cache next to the function.

**Q3. How can you reach the original function under many decorators?**

**A.** If every wrapper used `functools.wraps`, `__wrapped__` chains down; `inspect.unwrap(f)` walks all the way to the original.

**Q4. Where must `@app.get` go in FastAPI?**

**A.** At the top. It registers the function object that exists at that line. A decorator placed above it wraps the return value of the router decorator and is never used by the routing table.

**Q5. How do you combine many decorators into one reusable decorator?**

**A.** Write a helper that applies them in a loop, for example `def combine(*decos): return lambda f: functools.reduce(lambda acc, d: d(acc), reversed(decos), f)`; then `@combine(auth, timed)`.

**Q. Tricky interview question**

```python
# What will this output?
def a(f):
    def w(): return "A(" + f() + ")"
    return w

def b(f):
    def w(): return "B(" + f() + ")"
    return w

@a
@b
def f(): return "x"

@b
@a
def g(): return "x"

print(f(), g())
```

**A.** `A(B(x)) B(A(x))`. `@a @b def f` equals `f = a(b(f))`, so `b` wraps first and `a` becomes outermost, giving `A(B(x))`. For `g` the order is reversed, so the result is `B(A(x))`. Order of decorators changes behaviour, not just style.

## [151. Descriptor Protocol](../../python-notes/05-advanced/151-descriptor-protocol.md)

**Q1. What is the descriptor protocol?**

**A.** Any object defining `__get__`, `__set__` or `__delete__` and stored as a class attribute. Python calls these hooks on attribute access of instances.

**Q2. Data descriptor vs non-data descriptor?**

**A.** A data descriptor defines `__set__` or `__delete__` and overrides the instance dictionary. A non-data descriptor defines only `__get__`, so the instance dictionary can shadow it. Functions are non-data descriptors, which is why you can override a method on one instance.

**Q3. What does `__set_name__` do?**

**A.** Called once when the class is created. It tells the descriptor its attribute name, so one class can serve many fields without repeating the name as a string.

**Q4. Why is `obj` None in `__get__` sometimes?**

**A.** When the attribute is accessed on the class (`Product.price`). Return `self` so tools like help and ORMs can inspect the descriptor.

**Q5. Which Python features are built on descriptors?**

**A.** `property`, `classmethod`, `staticmethod`, regular functions (method binding), `functools.cached_property`, `__slots__` members, and ORM fields like SQLAlchemy `InstrumentedAttribute`.

**Q. Tricky interview question**

```python
# What will this output?
class Data:
    def __get__(self, o, t=None): return "descriptor"
    def __set__(self, o, v): print("set called")

class NonData:
    def __get__(self, o, t=None): return "descriptor"

class A:
    d = Data()
    n = NonData()

a = A()
a.__dict__["d"] = "instance"
a.__dict__["n"] = "instance"
print(a.d, a.n)
a.d = 1
print(a.__dict__["d"])
```

**A.** `descriptor instance`, then `set called`, then `instance`. A data descriptor (has `__set__`) beats the instance dictionary, so `a.d` gives `"descriptor"`. A non-data descriptor loses to the instance dictionary, so `a.n` gives `"instance"`. The assignment `a.d = 1` calls `Data.__set__` which only prints, so the dictionary value stays `"instance"`.

## [152. __get__ __set__ __delete__](../../python-notes/05-advanced/152-get-set-delete.md)

**Q1. What arguments does `__get__` receive and why is `obj` sometimes None?**

**A.** `(self, obj, objtype)`. `obj` is the instance, or `None` when the attribute is accessed on the class. `objtype` is the class. Return `self` for the class case.

**Q2. Is the instance dict updated automatically by `__set__`?**

**A.** No. Python only calls your `__set__`. You must store the value yourself, usually in `obj.__dict__` or under a private name.

**Q3. What happens if a data descriptor defines only `__set__`?**

**A.** Writes go through your logic, but reads are not intercepted: Python falls back to the instance dictionary (and then class attribute). Define `__get__` as well for predictable behaviour.

**Q4. Why does a data descriptor beat the instance dictionary?**

**A.** The attribute lookup algorithm checks the class for a data descriptor first, before the instance `__dict__`. That is what makes validated fields and properties impossible to bypass by normal assignment.

**Q5. How do I make an attribute truly read-only with descriptors?**

**A.** Implement `__get__` and a `__set__` that raises `AttributeError`. A descriptor with only `__get__` can still be shadowed by the instance dict.

**Q. Tricky interview question**

```python
# What will this output?
class Counter:
    def __init__(self):
        self.n = 0
    def __get__(self, o, t=None):
        self.n += 1
        return self.n

class M:
    c = Counter()

m = M()
print(m.c, m.c, M().c)
```

**A.** `1 2 3`. The descriptor object is created once and lives on the class, so it is shared by all instances. Every attribute read calls `__get__`, which increments the same `self.n`. Even a brand new `M()` instance continues the count. This shows why per-instance data must never be stored on `self` of the descriptor.

## [153. Property vs Descriptor](../../python-notes/05-advanced/153-property-vs-descriptor.md)

**Q1. How is `property` related to descriptors?**

**A.** `property` is a built-in class implementing `__get__`, `__set__` and `__delete__`. `@property` creates an instance of it and stores it on the class. So every property is a data descriptor.

**Q2. When do you choose a custom descriptor over property?**

**A.** When the same validation or conversion logic is needed on several attributes or classes (money, positive numbers, typed fields), or when you need `__set_name__` to learn the field name automatically.

**Q3. What is the difference between `property` and `functools.cached_property`?**

**A.** `property` runs the function on every access and can have a setter. `cached_property` runs once, stores the result in the instance `__dict__`, and later reads bypass the descriptor (non-data descriptor). It needs a writable `__dict__` (so not usable with `__slots__` without `__dict__`).

**Q4. Is a property slower than a plain attribute?**

**A.** Yes, a property read calls a Python function, which is slower than a dictionary lookup (measured: property read slower than plain attribute read). For hot loops use a plain attribute or cache the value.

**Q5. Can a property be read-only?**

**A.** Yes, define only the getter. Assigning raises `AttributeError: property 'x' of 'A' object has no setter` in Python 3.11+.

**Q. Tricky interview question**

```python
# What will this output?
class A:
    def __init__(self):
        self._x = 0

    @property
    def x(self):
        return self._x

a = A()
a.__dict__["x"] = 99
print(a.x)
```

**A.** `0`. `property` is a data descriptor (it defines `__set__`), so it has higher priority than the instance dictionary. Writing `"x"` directly into `a.__dict__` is ignored on reads. If the property were replaced by a non-data descriptor such as `functools.cached_property` (which only defines `__get__`), the instance dictionary entry would win and `a.x` would be `99`. That is exactly how `cached_property` caches its value.

## [154. Slots vs Dict](../../python-notes/05-advanced/154-slots-vs-dict.md)

**Q1. What does `__slots__` do and what are the trade-offs?**

**A.** It replaces the per-instance `__dict__` with fixed storage. Pros: less memory, typo protection, slightly faster creation. Cons: no dynamic attributes, no weakrefs by default, multiple-inheritance limits, and every subclass must repeat it.

**Q2. Does `__slots__` always make attribute access faster?**

**A.** Not significantly. Access is a descriptor read of a fixed offset instead of a dictionary lookup, but modern CPython caches attribute lookups, and in Python 3.13 the measured difference was close to zero. The main win is memory.

**Q3. Can slotted classes be pickled and used with dataclasses?**

**A.** Yes. Pickle works (protocol 2+ handles slots) and `@dataclass(slots=True)` (Python 3.10+) generates `__slots__` for you. Note that `slots=True` builds a new class object, so references to the original class taken inside the class body can point to the old one.

**Q4. How to still allow dynamic attributes with slots?**

**A.** Add `"__dict__"` to `__slots__`. You keep the fixed slots for the known names and get a dictionary for extra ones, losing most of the memory benefit.

**Q5. When is it NOT worth it?**

**A.** When you create few objects, when you need `weakref`, multiple inheritance or dynamic attributes, or when Pydantic/ORM models are used (they manage their own storage).

**Q. Tricky interview question**

```python
# What will this output?
class A:
    __slots__ = ("x",)

a = A()
try:
    print(a.x)
except AttributeError as e:
    print(e)

class M1: __slots__ = ("a",)
class M2: __slots__ = ("b",)
try:
    class M3(M1, M2): pass
except TypeError as e:
    print(e)
```

**A.** First `'A' object has no attribute 'x'`: a slot that was never assigned is empty, reading it raises `AttributeError` (not `None`). Second `multiple bases have instance lay-out conflict`: two parents that both define non-empty `__slots__` cannot be combined because each wants its own memory layout. Only one parent may have non-empty slots.

## [155. Memory Management in Python](../../python-notes/05-advanced/155-memory-management-in-python.md)

**Q1. How does Python manage memory?**

**A.** A private heap holds all objects. The allocator (pymalloc for objects up to 512 bytes, malloc otherwise) provides memory. Objects are freed by reference counting when the count hits zero, and a cyclic garbage collector clears reference cycles.

**Q2. Why does Python not return memory to the OS immediately after `del`?**

**A.** Freed blocks go back to pymalloc's pools for reuse. Only completely empty arenas are released to the OS, and fragmentation can keep partially used arenas alive. So `top` / RSS may stay high even after you delete objects.

**Q3. What is the difference between `sys.getsizeof` and the real memory used?**

**A.** `getsizeof` returns only the object's own size, not what it references. A list of 1000 strings reports just the pointer array. Use a recursive helper, `pympler.asizeof`, or `tracemalloc` for the full picture.

**Q4. Why is a list comprehension inside `sum()` worse than a generator?**

**A.** The comprehension builds the whole list first (O(n) memory). A generator expression produces one value at a time (O(1) memory). On a million items, the list version peaked at many tens of MiB while the generator stayed tiny in my run.

**Q5. Is the small-int cache or string interning part of the Python language?**

**A.** No, they are CPython implementation details. Always compare values with `==`; use `is` only for `None`, `True`, `False` and sentinels.

**Q. Tricky interview question**

```python
# What will this output?
a = [1]
b = a
b += [2]
print(a, b)

c = [1]
d = c
d = d + [2]
print(c, d)
```

**A.** `[1, 2] [1, 2]` then `[1] [1, 2]`. For lists, `+=` calls `__iadd__`, which extends the SAME object in place, so `a` also changes. `d = d + [2]` builds a NEW list and rebinds `d`, so `c` is unchanged. For immutable types such as ints, tuples and strings `+=` always creates a new object.

## [156. Reference Counting](../../python-notes/05-advanced/156-reference-counting.md)

**Q1. How does reference counting work and what are its limits?**

**A.** Each object stores a counter of references. Creating a reference increments it, removing one decrements it, and at zero the object is freed at once. The limit is cycles: objects referencing each other never reach zero, so Python also has a cyclic garbage collector. Counting also costs a little on every assignment and is a reason for the GIL.

**Q2. Why does `sys.getrefcount` return one more than expected?**

**A.** Passing the object as an argument creates a temporary reference during the call.

**Q3. What is an immortal object (Python 3.12+)?**

**A.** Objects such as `None`, `True`, `False` and small ints get a special fixed refcount; increments and decrements are skipped for them (PEP 683). This helps multi-core scaling and copy-on-write memory sharing after `fork`.

**Q4. How can you hold an object without increasing its count?**

**A.** With `weakref.ref`, `WeakValueDictionary` or `WeakSet`. When the last strong reference disappears, the weak reference becomes dead (`None`) automatically. Useful for caches and observer lists.

**Q5. Does `del x` delete the object?**

**A.** No. It removes the name `x` and decrements the object's count. The object is destroyed only if that was the last reference.

**Q. Tricky interview question**

```python
# What will this output?
import sys
x = []
print(sys.getrefcount(x))
def f(a):
    return sys.getrefcount(a)
print(f(x))
y = x
print(sys.getrefcount(x))
d = {"k": x}
print(sys.getrefcount(x))
```

**A.** `2`, `3`, `3`, `4`. The first call counts the name `x` plus the temporary argument. Inside `f`, the parameter `a` is one more reference (the exact number can differ between versions). After `y = x` the count of the object is 3 (x, y, argument) and putting it into a dict raises it to 4. Remember: assignment never copies; it adds a reference.

## [157. Garbage Collection](../../python-notes/05-advanced/157-garbage-collection.md)

**Q1. Why does Python need a garbage collector if it has reference counting?**

**A.** Counting cannot free reference cycles. The cyclic GC detects groups of objects that reference each other but are unreachable from roots and frees them.

**Q2. What are generations in Python's GC?**

**A.** Three lists (0, 1, 2) of tracked objects. Most objects die young, so generation 0 is scanned often (cheap), survivors are promoted and scanned less often. Default thresholds are `(2000, 10, 10)`.

**Q3. Which objects does the cyclic GC track?**

**A.** Only containers that can participate in cycles (lists, dicts, sets, instances, functions). Ints, floats and strings never form cycles, so they are not tracked; simple tuples and empty dicts can also become untracked as an optimization.

**Q4. Can objects with `__del__` be collected in cycles?**

**A.** Yes since Python 3.4 (PEP 442). Before that they ended up in `gc.garbage` uncollected. Still, avoid `__del__`.

**Q5. How would you reduce GC pauses in a big service?**

**A.** Create fewer cyclic structures (use weakrefs), raise thresholds via `gc.set_threshold`, call `gc.freeze()` after startup (especially before fork), and avoid creating millions of tracked containers; for example use tuples/arrays or `__slots__` classes.

**Q. Tricky interview question**

```python
# What will this output?
import gc, weakref
gc.disable()

class A:
    pass

a = A()
a.me = a                      # self-reference
r = weakref.ref(a)
del a
print(r() is None)
gc.collect()
print(r() is None)
```

**A.** `False` then `True`. The object points to itself, so its refcount stays at 1 after `del a`; it is alive, and the weak reference still returns it. Only `gc.collect()` finds that nothing outside the cycle reaches it and frees it, after which the weak reference returns `None`. (With the GC enabled, a collection might happen between the lines, so the demo disables it.)

## [158. gc Module](../../python-notes/05-advanced/158-gc-module.md)

**Q1. If CPython has reference counting, why does it need a GC?**

**A.** Reference counting cannot free cycles (A -> B -> A). The cyclic GC detects unreachable groups of container objects and frees them.

**Q2. What are the three generations?**

**A.** Young objects start in generation 0. Survivors move to 1, then 2. Younger generations are scanned often because most objects die young. Thresholds come from `gc.get_threshold()`.

**Q3. When would you call `gc.disable()`?**

**A.** In pre-fork servers (with `gc.freeze()`), short latency-critical sections, or benchmarks. Re-enable afterwards, or collect manually at safe points.

**Q4. Which objects are not tracked?**

**A.** Atomic types that cannot contain references, such as `int`, `str`, `float`, and tuples containing only such values (a tuple may be untracked lazily). Check with `gc.is_tracked()`.

**Q5. Does the GC behaviour differ across versions?**

**A.** Yes. 3.12 and earlier use threshold0 = 700, 3.13 reports 2000. Python 3.14 introduces an incremental collector with only two generations (young and old), so verify with `gc.get_threshold()` on your own version.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import gc

class A:
    def __del__(self) -> None:
        print("A freed")

a = A()
a.me = a          # self-cycle
del a
print("after del")
print(gc.collect() > 0)
```

**A.**

```
after del
A freed
True
```
`del a` only removes the name; the self-reference keeps the refcount at 1, so nothing is printed yet. `gc.collect()` finds the cycle and runs `__del__` (since Python 3.4 objects with `__del__` in cycles are collected safely). Without the collect, it would be freed at some later automatic collection.

## [159. Memory Profiling](../../python-notes/05-advanced/159-memory-profiling.md)

**Q1. How do you find a memory leak in a Python service?**

**A.** Start `tracemalloc`, take a snapshot, run traffic, take another, and call `compare_to(old, "lineno")`. The top growing line is usually a cache, a list that is only appended, or a global registry.

**Q2. Difference between `sys.getsizeof` and `tracemalloc`?**

**A.** `getsizeof` returns the shallow size of one object. `tracemalloc` tracks all allocations made by Python with their source lines and gives current/peak totals.

**Q3. What is `memory_profiler`?**

**A.** A third-party package: decorate a function with `@profile` and run `python -m memory_profiler file.py` for per-line memory usage.

**Q4. Why does memory not return to the OS after `del`?**

**A.** Python's allocator (pymalloc) keeps freed arenas and the OS may keep pages resident. The memory is reusable by Python even if RSS looks high.

**Q5. How can you cut memory use of many small objects?**

**A.** Use `__slots__`, dataclasses with `slots=True`, tuples or arrays instead of dicts, generators instead of lists, and `array`/NumPy for numeric data.

**Q. Tricky interview question**

**Q**: What is the output?

```python
import sys
big = [list(range(100_000)) for _ in range(3)]
print(sys.getsizeof(big) < 200)
print(sys.getsizeof([]) < sys.getsizeof([1]))
l = []
sizes = []
for i in range(6):
    l.append(i)
    sizes.append(sys.getsizeof(l))
print(sizes)
```

**A.**

```
True
True
[88, 88, 88, 88, 120, 120]
```
`getsizeof` is shallow, so the three big inner lists are not counted: `big` itself is under 200 bytes. Lists over-allocate as they grow, so the size jumps in steps (exact numbers depend on Python version).

## [160. Weak References](../../python-notes/05-advanced/160-weak-references.md)

**Q1. What is the difference between a strong and a weak reference?**

**A.** A strong reference increases the reference count and keeps the object alive. A weak reference does not. When only weak references remain the object is freed and the weak reference returns `None`.

**Q2. Which types cannot be weakly referenced?**

**A.** Built-in `int`, `str`, `tuple`, `list`, `dict`, `set` instances. User classes work, classes using `__slots__` need `"__weakref__"` in the slots, and subclasses of `list`/`dict` work.

**Q3. When would you use `WeakValueDictionary` over a normal dict cache?**

**A.** When the cache must not extend an object's lifetime, for example sharing heavy objects (models, DB sessions, parsed documents) while somebody uses them. Entries disappear on their own, so there is no manual eviction.

**Q4. Do weak references fix reference cycles?**

**A.** Not directly. The cycle collector (`gc`) frees cycles. But a weak back-pointer (child to parent) avoids creating the cycle in the first place, so memory is freed immediately by reference counting.

**Q5. What is `weakref.finalize` and why prefer it over `__del__`?**

**A.** `finalize(obj, func, *args)` runs `func` when `obj` dies, or at interpreter exit. It does not depend on the object, avoids `__del__` pitfalls (resurrection, ordering problems) and can be cancelled or called early.

**Q. Tricky interview question**

```python
# What will this output?
import weakref
class A: pass
a = A()
r = weakref.ref(a)
b = r()
del a
print(r() is None)
del b
print(r() is None)
print(weakref.ref(A())())
```

**A.** `False`, `True`, `None` (verified on Python 3.13). Calling `r()` created a new strong reference `b`, so deleting `a` did not free the object. After `del b` the count reached zero and the object was freed. The last line creates a temporary `A()` that dies right after the weak reference is built, so the call gives `None`.

## [161. Metaclasses — Deep Dive](../../python-notes/05-advanced/161-metaclasses-deep-dive.md)

**Q1. What is the type of a class? What is the type of `type`?**

**A.** The type of a normal class is `type` (its metaclass). `type(type)` is `type`, so `type` is its own metaclass. Everything is an object, and every class is an instance of `type` or of a subclass of it.

**Q2. Metaclass `__new__` vs `__init__`?**

**A.** `__new__` creates the class object and can change the name, bases or namespace before creation. `__init__` receives the finished class and can only modify it. Use `__new__` when you must alter the namespace.

**Q3. When is a metaclass really needed?**

**A.** When you must change how instances are created at class level (`__call__`), customise the namespace (`__prepare__`, for example ordered or special dicts), or when a framework must read the class body. For registration or validation, `__init_subclass__` is usually enough.

**Q4. How does a metaclass singleton work?**

**A.** Override `__call__` on the metaclass. Check a dict of instances per class, create once with `super().__call__`, and return the stored object afterwards. Unlike the `__new__` singleton, `__init__` is not re-run.

**Q5. What is a "metaclass conflict"?**

**A.** When a class inherits from classes with different, unrelated metaclasses, Python cannot choose one. Fix it with a metaclass that inherits from both.

**Q. Tricky interview question**

```python
# What will this output? (order matters)
class M(type):
    def __call__(cls, *a, **k):
        print("M.__call__"); return super().__call__(*a, **k)
    def __new__(m, n, b, d):
        print("M.__new__"); return super().__new__(m, n, b, d)
    def __init__(c, n, b, d):
        print("M.__init__"); super().__init__(n, b, d)
class A(metaclass=M):
    def __new__(cls):
        print("A.__new__"); return super().__new__(cls)
    def __init__(self): print("A.__init__")
print("--")
A()
```

**A.**

```
M.__new__
M.__init__
--
M.__call__
A.__new__
A.__init__
```
`M.__new__` and `M.__init__` run once when the class `A` is defined (before the `--`). `A()` goes through `M.__call__` first, which then runs `A.__new__` and `A.__init__`.

## [162. __new__ vs __init__](../../python-notes/05-advanced/162-new-vs-init.md)

**Q1. Which runs first, `__new__` or `__init__`?**

**A.** `__new__`. It creates the instance; `__init__` then initialises it, only if `__new__` returned an instance of the class.

**Q2. Why can't `__init__` change an immutable object?**

**A.** Because the value is fixed during creation. For `int`, `str`, `tuple`, `float`, `frozenset` the data is set by their `__new__`, so a subclass must override `__new__`.

**Q3. How do you implement a singleton with `__new__`?**

**A.** Store the instance in a class attribute, create it only when it is `None`, and always return it. Guard `__init__` because it runs on each call.

**Q4. Does unpickling call `__init__`?**

**A.** No. It calls `__new__` (through `copyreg`/`object.__reduce_ex__`) and then restores `__dict__`. Do not put required setup only in `__init__` if objects are pickled or copied.

**Q5. Can `__new__` return an object of a different class?**

**A.** Yes. Then `__init__` of the original class is skipped (unless the object is an instance of the class). This is how some factory patterns work, but it surprises readers, so use it carefully.

**Q. Tricky interview question**

```python
# What will this output?
class A:
    def __new__(cls): print("new"); return object.__new__(B)
    def __init__(self): print("A init")
class B(A):
    def __init__(self): print("B init")
x = A()
print(type(x).__name__)

class C:
    def __new__(cls): print("C new"); return object.__new__(D)
    def __init__(self): print("C init")
class D: pass
y = C()
print(type(y).__name__)
```

**A.** `new`, `B init`, `B`, `C new`, `D`. For `A()`, `__new__` returns a `B` object. `B` is a subclass of `A`, so Python calls `__init__` on that object, which is `B.__init__`, not `A.__init__`. For `C()`, `D` is not a `C`, so `__init__` is skipped.

## [163. Abstract Syntax Tree (AST)](../../python-notes/05-advanced/163-abstract-syntax-tree-ast.md)

**Q1. What is the difference between `ast.parse` and `compile`?**

**A.** `ast.parse` only builds the tree. `compile` turns source text (or a tree) into a code object that `exec` can run. You can pass an AST to `compile`.

**Q2. Why is `ast.literal_eval` safer than `eval`?**

**A.** It accepts only literal structures. It cannot call functions or read names, so it cannot run code. It can still be slow or use much memory on huge nested input, so limit input size.

**Q3. NodeVisitor vs NodeTransformer?**

**A.** `NodeVisitor` only reads. `NodeTransformer` returns replacement nodes from `visit_X` methods (return `None` to delete). You must call `fix_missing_locations` after transforming.

**Q4. How does pytest show nice assertion messages?**

**A.** It rewrites the AST of test modules at import time, so each `assert a == b` is expanded to code that records sub-expression values. Bytecode is cached in `.pyc`.

**Q5. What changes between Python versions?**

**A.** Node classes change. For example `ast.Num`, `ast.Str` were deprecated in favour of `ast.Constant` (removed in 3.14). `ast.unparse` appeared in 3.9, and the tree of a version may differ. Do not depend on exact dump text across versions.

**Q. Tricky interview question**

```python
# What will this output?
import ast
print(ast.dump(ast.parse("a = -1").body[0].value))
print(ast.literal_eval("-1"))
try:
    print(ast.literal_eval("1+2"))
except ValueError:
    print("ValueError")
print(ast.literal_eval("1+2j"))
```

**A.**

```
UnaryOp(op=USub(), operand=Constant(value=1))
-1
ValueError
(1+2j)
```
`-1` is not a single constant in the tree: it is a unary minus applied to `1`. `literal_eval` allows unary minus and the special form `number + imaginary` to write complex numbers, but not general arithmetic, so `1+2` is rejected and `1+2j` is accepted.

## [164. Bytecode Compilation](../../python-notes/05-advanced/164-bytecode-compilation.md)

**Q1. Is Python interpreted or compiled?**

**A.** Both. CPython compiles source to bytecode, then the virtual machine interprets the bytecode. There is no separate "compile" step for you to run.

**Q2. Where are `.pyc` files stored and how does Python know they are fresh?**

**A.** In `__pycache__/`, named like `mod.cpython-313.pyc`. The header holds a magic number for the Python version and either the source modification time and size or a hash. If it does not match, the file is recompiled.

**Q3. Does a `.pyc` make my code run faster?**

**A.** No. It only speeds up loading (skips parsing and compiling). Execution speed is the same.

**Q4. Is bytecode portable across Python versions?**

**A.** No. The magic number changes between versions, and the instruction set changes (for example 3.11 added specialising adaptive instructions). It is portable across operating systems for the same version.

**Q5. What is a code object?**

**A.** An immutable object (`types.CodeType`) holding bytecode plus metadata: constants, names, local variable names, line table, flags. Every function has one at `fn.__code__`.

**Q. Tricky interview question**

```python
# What will this output?
def f(): return 2**10
print(f.__code__.co_consts)
c = compile("a=1\nb=a+1", "s", "exec")
print(c.co_names, c.co_consts)
def g():
    x = 5
    return x
print(g.__code__.co_varnames, g.__code__.co_names)
```

**A.**

```
(None, 1024)
('a', 'b') (1, None)
('x',) ()
```
`2**10` is folded to `1024` at compile time. At module level, `a` and `b` are global names, so they live in `co_names`; `1` and the final `None` are constants. Inside a function, `x` is a local variable and lives in `co_varnames`, so `co_names` is empty. `None` appears in the constants of `f` because a function without a docstring keeps `None` at position 0 (this layout can vary by version).

## [165. dis Module](../../python-notes/05-advanced/165-dis-module.md)

**Q1. What does `dis.dis` show and why use it?**

**A.** The bytecode instructions of a function, class, module or source string. Use it to understand what the interpreter does, compare two implementations, and explain behaviour such as closures or optimisations.

**Q2. What is a stack-based VM?**

**A.** Instructions push and pop values on an evaluation stack. `a + b` loads `a`, loads `b`, then `BINARY_OP` pops both and pushes the sum.

**Q3. What is constant folding? Show with `dis`.**

**A.** The compiler computes constant expressions at compile time. `86400` replaces `24 * 60 * 60`, so the function contains one `RETURN_CONST 86400` and no multiplication.

**Q4. What does the specialising adaptive interpreter (3.11+) change?**

**A.** Hot instructions are rewritten at runtime to faster, type-specific forms, for example `BINARY_OP` to an int-add variant. `dis.dis(fn, adaptive=True)` shows them.

**Q5. How would you find out why a loop is slower than `sum()`?**

**A.** Use `dis` to see the extra instructions per iteration (load, add, store, jump), then confirm with `timeit`. The builtin runs the loop in C.

**Q. Tricky interview question**

```python
# What does the bytecode of this contain?
import dis
dis.dis("x = 1 if True else 2")
```

**A.** there is no conditional jump at all.
```
LOAD_CONST   1 (1)
STORE_NAME   0 (x)
RETURN_CONST 2 (None)
```
The compiler knows `True` is always true, so it removes the dead `else` branch and the test. Bytecode is not a literal translation of your source: constant folding and dead-branch elimination happen first.

## [166. Introspection in Python](../../python-notes/05-advanced/166-introspection-in-python.md)

**Q1. Difference between `type()` and `isinstance()`?**

**A.** `type(x)` returns the exact class. `isinstance(x, C)` is true for `C` and all its subclasses, and accepts a tuple of classes. Prefer `isinstance`.

**Q2. How do you list all methods of an object?**

**A.** `[n for n in dir(obj) if callable(getattr(obj, n))]`, or `inspect.getmembers(obj, inspect.isroutine)`.

**Q3. What does `callable()` check?**

**A.** Whether the object can be called with `()`: functions, classes, lambdas and instances whose class defines `__call__`.

**Q4. What is duck typing and how does introspection relate?**

**A.** Python cares about behaviour, not declared type. `hasattr(x, "read")` or try/except is the duck-typing check. For static contracts use `typing.Protocol`.

**Q5. What is the MRO and how can you see it?**

**A.** The method resolution order is the list of classes Python searches for attributes, computed by C3 linearisation. See it with `C.__mro__` or `C.mro()`.

**Q. Tricky interview question**

```python
# What will this output?
class A:
    x = 1
a = A(); a.y = 2
print(hasattr(A, 'y'), hasattr(a, 'x'), 'x' in vars(a),
      isinstance(A, type), isinstance(type, type),
      isinstance(object, type), isinstance(type, object))
```

**A.** `False True False True True True True`. `y` is on the instance only. `x` lives on the class but is reachable through the instance, so `hasattr(a, "x")` is True while `vars(a)` shows only `y`. A class is an instance of `type`, `type` is an instance of itself, and `object` is an instance of `type`, while `type` is also a subclass of `object`, so both circular statements hold.

## [167. inspect Module](../../python-notes/05-advanced/167-inspect-module.md)

**Q1. How does FastAPI know which parameters are query parameters?**

**A.** It calls `inspect.signature(endpoint)`, then for each parameter checks the annotation and default: names found in the path template are path params, `Depends(...)` defaults are dependencies, Pydantic models are body, and simple types are query params.

**Q2. `inspect.signature` vs `f.__code__.co_varnames`?**

**A.** `co_varnames` includes local variables too and has no defaults, kinds or annotations. `signature` gives only parameters with full details and follows `__wrapped__`.

**Q3. How do you check without calling that a call would be valid?**

**A.** `sig.bind(*args, **kwargs)` raises `TypeError` for missing or extra arguments. `bind_partial` allows missing ones.

**Q4. What are Parameter kinds?**

**A.** `POSITIONAL_ONLY` (before `/`), `POSITIONAL_OR_KEYWORD`, `VAR_POSITIONAL` (`*args`), `KEYWORD_ONLY` (after `*`), `VAR_KEYWORD` (`**kwargs`).

**Q5. What is a frame?**

**A.** An object for one function call on the stack: it has `f_locals`, `f_globals`, `f_code`, `f_lineno` and `f_back` (the caller). Debuggers, tracebacks and logging use it.

**Q. Tricky interview question**

```python
# What will this output?
import inspect, functools
def deco(f):
    def w(*a, **k): return f(*a, **k)
    return w
def deco2(f):
    @functools.wraps(f)
    def w(*a, **k): return f(*a, **k)
    return w
@deco
def f(a: int, b: int = 2): ...
@deco2
def g(a: int, b: int = 2): ...
print(inspect.signature(f)); print(inspect.signature(g))
print(f.__name__, g.__name__)
```

**A.**

```
(*a, **k)
(a: int, b: int = 2)
w g
```
`wraps` copies `__name__`, `__doc__`, `__wrapped__` etc. and `signature` follows `__wrapped__` to the original function. Without it you see the wrapper's `(*a, **k)`, and FastAPI would then think the endpoint takes arbitrary args and break parameter parsing.

## [168. getattr/setattr/hasattr/delattr](../../python-notes/05-advanced/168-getattr-setattr-hasattr-delattr.md)

**Q1. What is the difference between `getattr(o, "x")` and `o.__dict__["x"]`?**

**A.** `getattr` follows the full lookup (class, parents, descriptors, properties, `__getattr__`). `__dict__["x"]` reads only that object's own dict and raises `KeyError` for class attributes or methods.

**Q2. How do `__getattr__` and `__getattribute__` differ?**

**A.** `__getattribute__` runs for every attribute access. `__getattr__` runs only when normal lookup raised `AttributeError`. Override `__getattr__` for fallbacks (lazy loading, proxies).

**Q3. How do you call a method by name?**

**A.** `getattr(obj, name)(*args)`. Validate the name or use a dispatch dict to avoid exposing internals.

**Q4. Why is `setattr` with user-controlled names risky?**

**A.** It allows overwriting internals or security flags (mass assignment). Always whitelist fields.

**Q5. What does `setattr` do on a class using `__slots__`?**

**A.** It works only for names declared in `__slots__`; other names raise `AttributeError`.

**Q. Tricky interview question**

```python
# What will this output?
def expensive():
    print("called"); return 0
class O: x = 1
print(getattr(O, 'x', expensive()))
class P:
    @property
    def boom(self): raise KeyError("k")
try: print(hasattr(P(), 'boom'))
except KeyError as e: print("KeyError propagates", e)
class Q:
    @property
    def boom(self): raise AttributeError("a")
print(hasattr(Q(), 'boom'))
o = O(); setattr(o, "1x", 5); print(o.__dict__, getattr(o, "1x"))
```

**A.**

```
called
1
KeyError propagates 'k'
False
{'1x': 5} 5
```
The default argument is computed before the call, so "called" prints although `x` exists. `hasattr` converts only `AttributeError` into `False`; a `KeyError` escapes; an `AttributeError` raised inside a property makes `hasattr` say False even though the property exists. `setattr` accepts any string, even names that are not valid identifiers (`"1x"`), reachable only through `getattr`/`__dict__`.

## [169. vars() + dir()](../../python-notes/05-advanced/169-vars-and-dir.md)

**Q1. What is the difference between `vars()` and `dir()`?**

**A.** `vars(obj)` is the object's own `__dict__` (a mapping of name to value). `dir(obj)` is a sorted list of names (no values) including class and inherited attributes.

**Q2. Is `vars(obj)` a copy?**

**A.** No, it is the same dict as `obj.__dict__`. Changing it changes the object (except for `locals()` inside functions).

**Q3. How can you customise `dir()`?**

**A.** Define `__dir__` returning an iterable of names. `dir` will sort it. Libraries use this to advertise dynamic attributes created through `__getattr__`.

**Q4. Why does `vars()` fail on an object with `__slots__`?**

**A.** Slot classes have no instance `__dict__`; values live in fixed slots. Use `{s: getattr(o, s) for s in o.__slots__}`. `dir()` still lists the slot names.

**Q5. What does `dir()` with no argument return?**

**A.** A sorted list of names in the current local scope (module names at top level, local names in a function).

**Q. Tricky interview question**

```python
# What will this output?
class A:
    a = 1
    def __init__(s): s.b = 2
print('a' in vars(A()), 'a' in dir(A()), len(vars(A())))
print(vars() is globals())
def f():
    z = 1
    return vars()
print(f())
class K:
    q = 5
    print(sorted(k for k in vars() if not k.startswith("__")))
```

**A.** `False True 1`, then `True`, then `{'z': 1}`, then `['q']`. `a` is a class attribute, so it is in `dir` but not in the instance `vars`. At module level `vars()` is the globals dict. Inside a function it returns the local variables. Inside a class body it returns the namespace being built, so `q` is visible.

## [170. __dict__ attribute](../../python-notes/05-advanced/170-dict-attribute.md)

**Q1. Where are instance attributes stored?**

**A.** In the instance's `__dict__` (unless the class uses `__slots__`). Methods and class attributes live in the class's `__dict__`.

**Q2. Attribute lookup order?**

**A.** Data descriptor on the type, then the instance `__dict__`, then non-data descriptors and other class attributes through the MRO, then `__getattr__`.

**Q3. What does `__slots__` do and what are the trade-offs?**

**A.** It replaces the per-instance dict with fixed slots: smaller objects and slightly faster access, but no arbitrary new attributes, no default `__dict__`/`__weakref__` unless declared, and care with inheritance.

**Q4. Why is `Class.__dict__` a `mappingproxy`?**

**A.** To stop you bypassing Python's type caches and descriptor rules by editing the class dict directly. Use `setattr(Class, name, value)` so caches are invalidated.

**Q5. How do `pickle` and `copy` use `__dict__`?**

**A.** By default they create a new object without calling `__init__` and then update its `__dict__` with the saved state (customisable through `__getstate__`/`__setstate__`).

**Q. Tricky interview question**

```python
# What will this output?
class A: items = []
a, b = A(), A()
a.items.append(1)
print(b.items, a.__dict__, A.__dict__['items'])
a.items = a.items + [2]
print(a.__dict__, b.items)
a.items += [3]
print(a.__dict__, A.items)
```

**A.**

```
[1] {} [1]
{'items': [1, 2]} [1]
{'items': [1, 2, 3]} [1]
```
`a.items.append(1)` mutates the shared class list; the instance dict stays empty. `a.items + [2]` builds a NEW list, and the assignment stores it in the instance dict (shadowing the class attribute). After that, `a.items += [3]` extends the instance's own list in place, so the class list `A.items` still has only `[1]`.
