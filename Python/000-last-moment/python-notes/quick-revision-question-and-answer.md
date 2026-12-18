# Quick Revision Q&A

## Important scenario Q&A

**Q. A callback uses old state because a closure captured the wrong binding. How do you verify the fix?**

**A.** Construct multiple callbacks in one fixture, invoke them after the loop and compare the results. Bind the intended value deliberately.

## [---](../../python-notes/quick-revision/top-50-python-qa.md)

**Q1. What is the difference between `==` and `is`?**

**A.** `==` checks value equality — `[1,2] == [1,2]` is `True`. `is` checks identity (same object in memory) — `[1,2] is [1,2]` is `False`. `is` is for `None`, `True`, `False` comparisons: `if x is None:` (not `if x == None:`).

**Q2. What are mutable vs immutable types? Give examples.**

**A.** Immutable: `int`, `float`, `str`, `tuple`, `frozenset`, `bytes` — can't be changed after creation. Mutable: `list`, `dict`, `set`, `bytearray` — can be changed in place. Immutable objects are hashable (can be dict keys). Mutable objects passed to functions can be modified (shared reference).

**Q3. What is the difference between `*args` and `**kwargs`?**

**A.** `*args` collects extra positional arguments into a tuple: `def f(*args): # args = (1, 2, 3)`. `**kwargs` collects extra keyword arguments into a dict: `def f(**kwargs): # kwargs = {'a': 1}`. Order: regular args → `*args` → keyword-only args → `**kwargs`.

**Q4. What is a list comprehension vs generator expression?**

**A.** `[x**2 for x in range(n)]` — list comprehension: creates a list immediately, O(n) memory. `(x**2 for x in range(n))` — generator expression: lazy, O(1) memory. Use `[]` when you need random access or multiple iterations; use `()` for large data or single-pass processing.

**Q5. What is the difference between `deepcopy` and `copy`?**

**A.** `copy.copy()` (shallow copy): creates new object but nested objects are still references. `copy.deepcopy()` (deep copy): recursively copies all nested objects. For `[[1,2],[3,4]]`: shallow copy → inner lists are still shared; deep copy → inner lists are new independent lists.

**Q6. What are Python's built-in data types?**

**A.** Numeric: `int`, `float`, `complex`. Sequence: `str`, `list`, `tuple`, `range`. Mapping: `dict`. Set: `set`, `frozenset`. Boolean: `bool`. Binary: `bytes`, `bytearray`. None: `NoneType`. Plus: `type`, `function`, `module`, `generator`, etc.

**Q7. What is duck typing?**

**A.** "If it walks like a duck and quacks like a duck, it is a duck." Python doesn't check the type — it checks if the object supports the required operations. `for x in obj` works if `obj` has `__iter__` — whether it's a list, tuple, generator, custom class, doesn't matter. Enables more flexible, reusable code.

**Q8. What is the walrus operator `:=` (Python 3.8+)?**

**A.** Assignment expression — assigns and returns a value in one step. Use in `while` loops and comprehensions: `while chunk := f.read(8192): process(chunk)`. In comprehension: `[y for x in data if (y := transform(x)) > 0]` — avoids calling `transform(x)` twice.

**Q9. What is `__all__` in a Python module?**

**A.** `__all__ = ["func1", "ClassA"]` defines what names are exported when someone does `from module import *`. Without `__all__`, `import *` imports all names that don't start with `_`. Best practice: always define `__all__` in public modules to explicitly control the public API.

**Q10. What is the difference between `classmethod`, `staticmethod`, and regular method?**

**A.** Regular method: first arg is `self` (instance). `@classmethod`: first arg is `cls` (class itself) — can create instances (`cls()`), can be overridden in subclasses. `@staticmethod`: no implicit first arg — just a function in the class namespace. Use `classmethod` for factory methods; `staticmethod` for utility functions that logically belong to the class.

**Q11. What is MRO (Method Resolution Order)?**

**A.** The order Python searches classes when looking up a method in inheritance. Python uses C3 linearization algorithm. `ClassName.__mro__` shows the order. In multiple inheritance: `class C(A, B)` — MRO is C → A → B → object. This prevents the "diamond problem."

**Q12. What is `__init__` vs `__new__`?**

**A.** `__new__(cls)` is called first — creates and returns a new instance. `__init__(self)` is called second — initializes the instance. Override `__new__` for: Singleton pattern, subclassing immutable types (`int`, `str`), instance caching/pooling. For most classes, only `__init__` is needed.

**Q13. What are abstract classes?**

**A.** `from abc import ABC, abstractmethod`. A class with `@abstractmethod` can't be instantiated — you must subclass it and implement all abstract methods. Use for defining interfaces/contracts: `class Shape(ABC): @abstractmethod def area(self): ...`. Subclass that doesn't implement `area` → `TypeError` on instantiation.

**Q14. What is the difference between `__str__` and `__repr__`?**

**A.** `__str__`: human-readable, called by `print()` and `str()` — e.g., `"₹500.00"`. `__repr__`: developer-readable, called by `repr()` and REPL — should be unambiguous, ideally `eval(repr(obj)) == obj` — e.g., `"Money(500.0, 'INR')"`. Always define `__repr__`; define `__str__` for user-facing output. `__str__` falls back to `__repr__` if not defined.

**Q15. What is a dataclass?**

**A.** `@dataclass` auto-generates `__init__`, `__repr__`, `__eq__` from type-annotated class attributes. `@dataclass(frozen=True)` also generates `__hash__`. Reduces boilerplate. `field(default_factory=list)` for mutable defaults. Pydantic `BaseModel` is like `@dataclass` + validation.

**Q16. What is `super()` and when should you use it?**

**A.** `super()` returns a proxy to the parent class. `super().__init__()` calls the parent's `__init__`. In multiple inheritance, `super()` follows MRO — it doesn't always call the direct parent. Always use `super()` instead of `ParentClass.__init__(self)` to properly support multiple inheritance.

**Q17. What is the Descriptor Protocol?**

**A.** An object is a descriptor if it defines `__get__`, `__set__`, or `__delete__`. When a class attribute is a descriptor, accessing it calls `__get__`. Python's `property`, `classmethod`, `staticmethod` are implemented as descriptors. `@property` is syntactic sugar for creating a descriptor for a computed attribute.

**Q18. What is a closure?**

**A.** An inner function that captures variables from its enclosing scope — even after the outer function returns. Three conditions: (1) nested function, (2) inner function uses outer variable, (3) outer function returns inner function. Captured variables stored in `__closure__` cells. Foundation of decorators.

**Q19. What is a decorator?**

**A.** A function that takes a function and returns a modified function. Applied with `@decorator` syntax. Standard pattern: define `wrapper(*args, **kwargs)` inside, call `func(*args, **kwargs)`, add before/after logic, return `wrapper`. Always use `@functools.wraps(func)` to preserve `func.__name__` and `__doc__`.

**Q20. What is `functools.partial`?**

**A.** Creates a new function with some arguments pre-filled: `double = partial(multiply, factor=2)`. Avoids lambda for simple cases, creates cleaner APIs. Useful for: click handlers, callback registration, `sorted(key=partial(operator.itemgetter, 'name'))`.

**Q21. What does `map`, `filter`, `reduce` do?**

**A.** `map(func, iterable)` → lazy iterator of `func(item)` for each item. `filter(func, iterable)` → lazy iterator of items where `func(item)` is truthy. `reduce(func, iterable)` → single value by applying `func(accumulator, item)` left to right (from `functools`). In modern Python, prefer list comprehensions/generator expressions over `map`/`filter` for readability.

**Q22. What is the difference between `sorted()` and `list.sort()`?**

**A.** `sorted(iterable, key=..., reverse=...)` → returns NEW sorted list (works on any iterable). `list.sort(key=..., reverse=...)` → sorts in-place, returns `None`. Both use Timsort — O(n log n) stable sort. `key` function is called once per element for comparison (Schwartzian transform). Example: `sorted(users, key=lambda u: u.age)`.

**Q23. What is `itertools` and name 5 important functions?**

**A.** `itertools` provides lazy iterators for combinatorial operations: `chain(*iterables)` — flatten multiple iterables. `islice(iterable, n)` — take first n items lazily. `groupby(iterable, key)` — group consecutive items. `combinations(iterable, r)` — all r-length combinations. `product(*iterables)` — Cartesian product. All are lazy (memory efficient).

**Q24. What is `functools.lru_cache`?**

**A.** Decorator that caches function results based on arguments. `@lru_cache(maxsize=128)` — LRU cache with 128 entries. `@cache` (Python 3.9+) — unbounded cache. Works only with hashable arguments. `func.cache_info()` returns hits, misses, maxsize, currsize. `func.cache_clear()` empties the cache.

**Q25. What is the iterator protocol?**

**A.** An object is iterable if it has `__iter__()` which returns an iterator. An iterator has `__next__()` that returns next value or raises `StopIteration`. `for` loop calls `iter(obj)` then repeatedly calls `next()` until `StopIteration`. Every iterator is iterable (`__iter__` returns `self`).

**Q26. What is `yield from`?**

**A.** `yield from iterable` delegates to a sub-generator: yields each item from the sub-generator. Equivalent to `for item in iterable: yield item` but more efficient (C-level loop). Also properly forwards `.send()`, `.throw()`, `.close()` to the sub-generator. Used for generator composition and tree traversal.

**Q27. What is a generator expression vs list comprehension performance?**

**A.** `list(x**2 for x in range(1_000_000))` and `[x**2 for x in range(1_000_000)]` produce the same result but at different times. Generator expression: O(1) memory — computes lazily. List comprehension: O(n) memory — computes all at once. When passing to `sum()`, `min()`, `max()`: use generator expression (no need to build intermediate list): `sum(x**2 for x in data)`.

**Q28. What is the difference between `return` and `yield`?**

**A.** `return` ends the function completely, destroys the frame. `yield` pauses execution, saves the entire frame (local variables, instruction pointer), sends a value to the caller. On the next `next()` call, execution resumes from after the `yield`. A function with any `yield` statement becomes a generator function — calling it returns a generator object without running any code.

**Q29. What is the GIL?**

**A.** Global Interpreter Lock — a mutex that allows only one thread to execute Python bytecode at a time in CPython. Reason: CPython's memory management (reference counting) is not thread-safe without a lock. Effect: Python threads can't run Python code in parallel on multiple cores. Workaround: use `multiprocessing` for CPU-bound, or `asyncio` for I/O-bound.

**Q30. When are threads effective despite the GIL?**

**A.** When threads are waiting for I/O (network, file, DB), the GIL is released during the wait. So 10 threads doing network requests concurrently DO run effectively in parallel from a wall-clock time perspective. The GIL blocks CPU-bound Python code, not C-level I/O operations.

**Q31. What is an event loop in asyncio?**

**A.** The event loop is the core of asyncio — it manages and runs coroutines and I/O callbacks. It continuously checks: (1) are any I/O operations ready? (2) are any tasks scheduled to run? It runs tasks that are ready and suspends tasks waiting for I/O. `asyncio.run(main())` creates an event loop and runs `main()` until it completes.

**Q32. What is the difference between `asyncio.gather()` and `asyncio.create_task()`?**

**A.** `create_task(coro)` schedules a coroutine to run, returns a `Task` immediately (fire and forget or track later). `gather(*coroutines)` creates tasks AND waits for all of them, returns results in input order (not completion order). Use `create_task` when you want tasks to run in background; use `gather` when you need all results before proceeding.

**Q33. What is `async with` and `async for`?**

**A.** `async with` uses `__aenter__` and `__aexit__` — async context manager (for resources that require async I/O to set up/tear down, e.g., DB connections). `async for` uses `__aiter__` and `__anext__` — async iterable (for data that arrives asynchronously, e.g., streaming WebSocket messages, async DB cursor).

**Q34. Why can't you use `time.sleep()` in an async function?**

**A.** `time.sleep()` blocks the thread — the event loop can't run other coroutines during the sleep. Use `await asyncio.sleep(seconds)` which yields control back to the event loop during the pause. Rule: never call blocking I/O, `time.sleep()`, `requests.get()`, or other synchronous blocking code directly in an `async def` function.

**Q35. What is `asyncio.Semaphore` and when to use it?**

**A.** `Semaphore(n)` allows at most `n` coroutines to execute a section simultaneously. Use it to limit concurrent requests to an external API (rate limiting), limit DB connection pool usage, prevent overwhelming a service. `async with sem: await make_request()` — if `n` slots are taken, the coroutine waits.

**Q36. When to use threads vs asyncio vs multiprocessing?**

**A.** **asyncio**: I/O-bound, async-compatible code (best for new code). **threads**: I/O-bound, can't use async (legacy sync libraries). **multiprocessing**: CPU-bound (image processing, ML inference, data crunching). Never: threads for CPU-bound (GIL), asyncio for CPU-heavy work (blocks the event loop).

**Q37. What is FastAPI's dependency injection system?**

**A.** `Depends(callable)` declares a dependency. FastAPI calls the callable, injects the return value into the route function parameter. Dependencies can depend on other dependencies (nested). Same dependency is called only ONCE per request (caching, controlled by `use_cache=True` default). Use `yield` for cleanup-based dependencies (DB sessions, locks).

**Q38. What is the difference between Pydantic v1 and v2?**

**A.** V2 is 5-50x faster (Rust core). Key API changes: `@validator` → `@field_validator` (must be `@classmethod`), `.dict()` → `.model_dump()`, `.json()` → `.model_dump_json()`, `parse_obj()` → `model_validate()`, `class Config` → `model_config = ConfigDict(...)`, `orm_mode = True` → `from_attributes = True`.

**Q39. What does `response_model` do in FastAPI?**

**A.** `@app.get("/path", response_model=SomeModel)` filters the route's return value through `SomeModel`. Fields not in `SomeModel` are excluded (security: prevents leaking `hashed_password`). Fields in `SomeModel` but not in the return value use defaults. Also auto-generates OpenAPI response schema.

**Q40. What is FastAPI's `lifespan`?**

**A.** `@asynccontextmanager async def lifespan(app):` — code before `yield` runs on startup, code after `yield` runs on shutdown. Used for: creating DB connection pools, connecting to Redis, loading ML models. Passed as `FastAPI(lifespan=lifespan)`. Replaces deprecated `@app.on_event("startup")`.

**Q41. What are Pydantic validators — `field_validator` vs `model_validator`?**

**A.** `@field_validator("field_name") @classmethod def validate_field(cls, v): ...` — validates one field, receives its value, must return the (possibly transformed) value. `@model_validator(mode="after") def validate_model(self): ...` — runs after all fields are set, receives the whole model, used for cross-field validation.

**Q42. How does FastAPI handle validation errors automatically?**

**A.** FastAPI catches Pydantic's `ValidationError` and returns `422 Unprocessable Entity` with a JSON body listing all validation errors — `[{"loc": ["body", "email"], "msg": "value is not a valid email", "type": "value_error.email"}]`. No manual try/except needed. For custom errors, raise `HTTPException(status_code=..., detail=...)`.

**Q43. What is `BackgroundTasks` in FastAPI?**

**A.** `from fastapi import BackgroundTasks`. Add tasks with `background_tasks.add_task(func, *args)`. They run after the response is sent to the client — useful for sending emails, logging, cache invalidation. Not for long tasks (no retry, no persistence). Use Celery/RQ/BullMQ for reliable background jobs.

**Q44. What is a pytest fixture and what scopes are available?**

**A.** Fixtures are functions decorated with `@pytest.fixture` that provide setup (and optional teardown via `yield`) for tests. Scopes: `function` (default — new per test), `class`, `module` (once per file), `session` (once per run). Tests request fixtures by parameter name — pytest injects them automatically.

**Q45. How do you mock a function in pytest?**

**A.** `from unittest.mock import patch, MagicMock`. As context manager: `with patch("module.function") as mock: mock.return_value = {...}`. As decorator: `@patch("module.function")`. For async: `AsyncMock`. `mock.assert_called_once()`, `mock.assert_called_with(arg1, arg2)`, `mock.call_count` for verification.

**Q46. What is `dependency_overrides` in FastAPI tests?**

**A.** `app.dependency_overrides[original_dep] = fake_dep` replaces a dependency for all tests. Allows testing routes without real DB connections, auth tokens, etc. Always `app.dependency_overrides.clear()` in teardown. The `TestClient` from `fastapi.testclient` wraps the app and runs the ASGI interface synchronously.

**Q47. What is `@pytest.mark.parametrize`?**

**A.** Runs the same test function multiple times with different arguments. `@pytest.mark.parametrize("input,expected", [(1,1), (2,4), (3,9)])` — each tuple is one test case. Pytest reports each case separately. Use it instead of copy-pasting test functions for boundary conditions.

**Q48. What is `__slots__`?**

**A.** `__slots__ = ['x', 'y']` prevents creation of `__dict__` per instance — uses a fixed C-level array instead. Benefits: 30-50% less memory per instance, slightly faster attribute access. Downsides: can't add new attributes dynamically, can't use `__dict__`, inheritance with non-slots classes is tricky. Best for: data-heavy classes with millions of instances.

**Q49. What is `functools.cache` vs `functools.lru_cache`?**

**A.** `@lru_cache(maxsize=128)` — bounded LRU cache, evicts least-recently-used when full. `@cache` (Python 3.9+) — unbounded cache, never evicts. Both require hashable arguments. `@cache` is simpler and faster (no LRU bookkeeping). Use `@lru_cache` when unbounded growth would be a problem.

**Q50. What are Python 3.10+ structural pattern matching (`match`/`case`) use cases?**

**A.** `match command: case "quit": ... case ("go", direction): ... case _: ...` — matches values, sequences, mappings, class instances. More readable than chains of `elif`. Use cases: command parsing, handling HTTP status codes, processing AST nodes, discriminated unions. Not a drop-in for `if/elif` — use when the structure of data drives behavior.

## [Tricky Output Questions — Interview Ready](../../python-notes/quick-revision/tricky-output-questions.md)

**Q. 1. Mutable default argument**

```python
def add_item(item: int, bucket: list[int] = []) -> list[int]:
    bucket.append(item)  # mutates the default list
    return bucket  # returns it

print(add_item(1))
print(add_item(2))
```

**A.** `[1]` then `[1, 2]`. The default is evaluated once at definition time and shared by every call. Fix: `bucket=None` and create the list inside.  
**हिंदी:** default value function बनते समय एक बार बनती है, इसलिए हर call में वही list शेयर होती है। · *Source: 01-basics/002-python-vs-javascript.md*

**Q. 2. bool is an int**

```python
print(True == 1)
print(True is 1)       # SyntaxWarning, but runs
print(isinstance(True, int))
print({True: "a", 1: "b", 1.0: "c"})
print(sum([True, True, False]))
```

**A.** `True`, `False`, `True`, `{True: 'c'}`, `2`. `True`, `1`, `1.0` hash and compare equal, so they are one key: the first key stays, the last value wins.  
**हिंदी:** bool, int का subclass है; `True`, `1`, `1.0` एक ही dict key बन जाते हैं। · *Source: 01-basics/017-bool-boolean.md*

**Q. 3. `items or [1]` with an empty list**

```python
def f(items=None):
    items = items or [1]
    return items

print(f([]))
print(f(None))
print(None is None, None == None)
print(bool(None), type(None).__name__)
```

**A.** `[1]`, `[1]`, `True True`, `False NoneType`. An empty list is falsy, so `[] or [1]` picks `[1]` even though the caller passed `[]`. Use `if items is None:`.  
**हिंदी:** खाली list falsy है, इसलिए `or` default चुन लेता है; `is None` से जाँचो। · *Source: 01-basics/018-none-nonetype.md*

**Q. 4. Chained `in`**

```python
print("a" in "abc" in "xabcx")
```

**A.** `True`. It means `("a" in "abc") and ("abc" in "xabcx")`. `in`, `is`, `<`, `==` all chain.  
**हिंदी:** comparison operators chain होते हैं: `a in b in c` का मतलब `(a in b) and (b in c)` है। · *Source: 01-basics/033-membership-operators.md*

**Q. 5. Precedence and `or` result**

```python
print(not 1 + 1 == 2 and 3 > 2 or 0)
```

**A.** Prints `0` (an int, not `False`). `not True` is `False`, `False and ...` short-circuits, then `False or 0` returns the last evaluated operand.  
**हिंदी:** `or` आख़िरी evaluate हुआ operand लौटाता है, इसलिए `False` की जगह `0` छपता है। · *Source: 01-basics/034-operator-precedence.md*

**Q. 6. zip with iterators**

```python
a = iter([1, 2, 3])
b = iter("ab")
print(list(zip(a, b)))
print(next(a))
```

**A.** `[(1, 'a'), (2, 'b')]`, then `next(a)` raises `StopIteration`. `zip` pulled `3` from `a` before it found `b` exhausted, so `3` is lost. Put the shortest first or use `strict=True`.  
**हिंदी:** zip पहले `a` से `3` निकाल लेता है, फिर `b` खत्म दिखता है; वह `3` हमेशा के लिए गया। · *Source: 01-basics/043-zip.md*

**Q. 7. Lambda in a loop (late binding)**

```python
funcs = []
for i in range(3):
    funcs.append(lambda: i)

print([f() for f in funcs])
```

**A.** `[2, 2, 2]`. Lambdas capture the variable `i`, not its value. Fix: `lambda i=i: i`.  
**हिंदी:** lambda variable को पकड़ता है, value को नहीं; इसलिए सब में आख़िरी `i` दिखता है। Fix: `i=i`। · *Source: 01-basics/044-functions.md*

**Q. 8. Grid with `[[0] * 3] * 3`**

```python
rows = [[0] * 3] * 3
rows[0][0] = 1
print(rows)

rows2 = [[0] * 3 for _ in range(3)]
rows2[0][0] = 1
print(rows2)
```

**A.** First: `[[1, 0, 0], [1, 0, 0], [1, 0, 0]]`. Second (comprehension): only the first row changes. `[x] * 3` repeats the SAME inner list.  
**हिंदी:** `[x] * 3` एक ही inner list को तीन बार दोहराता है; grid हमेशा comprehension से बनाओ। · *Source: 02-data-structures/053-list-comprehension.md*

**Q. 9. Dict keys `1`, `1.0`, `True`**

```python
d = {}
d[1] = "one"
d[1.0] = "ONE"
d[True] = "TRUE"
print(len(d))
print(d)
```

**A.** `len(d) == 1` and `d == {1: 'TRUE'}`. Equal hash and equal value means the same key; the last value overwrites.  
**हिंदी:** `1`, `1.0` और `True` का hash और equality एक जैसा है, इसलिए तीनों एक ही key हैं। · *Source: 02-data-structures/058-dictionary-complete.md*

**Q. 10. `append` returns None, `+=` vs `+`**

```python
a = [1, 2, 3]
b = a.append(4)
c = a + [5]
a += [6]
print(a, b, c)
```

**A.** `[1, 2, 3, 4, 6] None [1, 2, 3, 4, 5]`. `a + [5]` makes a new list; `a += [6]` mutates in place.  
**हिंदी:** `append` का return `None` होता है; list पर `+=` उसी object को बदलता है, `+` नई list बनाता है। · *Source: 02-data-structures/052-list-methods.md*

**Q. 11. Closure captures the variable**

```python
def outer():
    x = 10
    def inner():
        print(x)        # reads 'x' from outer scope
    x = 20              # MUTATES 'x' AFTER inner is defined
    return inner

f = outer()
f()     # What does this print?
```

**A.** `20`. The closure holds the variable (cell), not the value at definition time.  
**हिंदी:** closure variable को पकड़ता है, value को नहीं; call के समय का मौजूदा मान दिखता है। · *Source: 04-functional/124-closures.md*

**Q. 12. When does a decorator run?**

```python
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

**A.** Prints `registering one` then `after def`; the two `one()` calls print nothing. The decorator body runs once, at definition (import) time.  
**हिंदी:** decorator definition (import) के समय एक बार चलता है, हर call पर नहीं। · *Source: 05-advanced/148-decorators-deep-dive.md*

**Q. 13. List iterator vs dict iterator**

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

**A.** `[1, 2, 3, 4]`, `RuntimeError: dictionary changed size during iteration`, `True`. A list iterator reads the live list; a dict iterator detects a size change.  
**हिंदी:** list iterator live list पढ़ता है; dict iterate करते समय size बदले तो RuntimeError आती है। · *Source: 05-advanced/137-iterables-vs-iterators.md*

**Q. 14. property beats the instance dict**

```python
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

**A.** `0`. `property` is a data descriptor, so it wins over `__dict__`. A non-data descriptor such as `cached_property` would lose to the dict entry.  
**हिंदी:** property data descriptor है, इसलिए `__dict__` में लिखी value उसे नहीं हरा सकती। · *Source: 05-advanced/153-property-vs-descriptor.md*

**Q. 15. `return` inside `finally`**

```python
def f() -> str:
    try:
        return "try"
    finally:
        print("cleanup")

def g() -> str:
    for _ in range(1):
        try:
            raise ValueError("x")
        finally:
            return "swallowed"

print(f())
print(g())
```

**A.** `cleanup`, `try`, `swallowed`. `finally` runs before the function returns; a `return` in `finally` silently discards the in-flight exception (Python 3.14 warns via PEP 765).  
**हिंदी:** `finally` में `return` लिखा तो चल रही exception चुपचाप गायब हो जाती है। · *Source: 09-error-handling/267-suppressing-exceptions.md*

**Q. 16. `raise ... from` vs implicit chaining**

```python
try:
    try:
        1 / 0
    except ZeroDivisionError as e:
        raise ValueError("bad") from e
except ValueError as v:
    print(type(v.__cause__).__name__, type(v.__context__).__name__)
    print(v.__cause__ is v.__context__)

try:
    try:
        1 / 0
    except ZeroDivisionError:
        raise ValueError("bad")
except ValueError as v:
    print(v.__cause__, type(v.__context__).__name__, v.__suppress_context__)
```

**A.** `ZeroDivisionError ZeroDivisionError True`, then `None ZeroDivisionError False`. With `from e`, `__cause__` is set; without it only `__context__` is set.  
**हिंदी:** `from e` लगाने पर `__cause__` भरता है; बिना `from` के सिर्फ `__context__` भरता है। · *Source: 09-error-handling/266-exception-chaining-raise-from.md*

**Q. 17. Bound method vs patched class**

```python
class P:
    def show(self):
        return "P"
p = P()
f = p.show
P.show = lambda self: "patched"
print(f(), p.show())
p.show = lambda: "instance"
print(p.show(), P().show())
```

**A.** `P patched` then `instance patched`. `f = p.show` keeps the ORIGINAL function; the instance attribute wins over the class one.  
**हिंदी:** `p.show` पहले से bound हो चुका है, इसलिए बाद में class patch करने पर `f()` पुराना ही चलता है। · *Source: 03-oop/085-instance-methods.md*

**Q. 18. `__eq__` priority for subclasses**

```python
class X:
    def __eq__(self, other: object) -> bool:
        print("X.__eq__")
        return True

class Y(X):
    def __eq__(self, other: object) -> bool:
        print("Y.__eq__")
        return False

print(X() == Y())
print(Y() == X())
print(X() == 1)
print(X() != 1)
```

**A.** `Y.__eq__ False`, `Y.__eq__ False`, `X.__eq__ True`, `X.__eq__ False`. A right operand that is a subclass and overrides the reflected method is tried FIRST.  
**हिंदी:** right side का subclass अपना `__eq__` override करे तो Python उसे पहले आज़माता है। · *Source: 03-oop/105-eq-lt-gt.md*

**Q. 19. `__slots__` and subclasses**

```python
class A:
    __slots__ = ("x",)

class B(A):
    pass

b = B()
b.x = 1
b.y = 2
print(b.y, hasattr(b, "__dict__"))
a = A()
try:
    a.y = 2
except AttributeError:
    print("A blocked")
```

**A.** `2 True`, then `A blocked`. A subclass that skips `__slots__` gets a normal `__dict__`, so slots are not enforced for it.  
**हिंदी:** subclass ने `__slots__` नहीं लिखा तो उसे `__dict__` मिल जाता है, इसलिए पाबंदी हट जाती है। · *Source: 03-oop/108-slots.md*

**Q. 20. Two threads, `counter += 1`**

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

**A.** NOT 2,000,000: some smaller, non-deterministic value. `+=` is LOAD, ADD, STORE and threads can switch in between. Fix with `threading.Lock()`.  
**हिंदी:** GIL के बावजूद `counter += 1` atomic नहीं है; Lock से बचाओ। · *Source: 08-async-concurrency/229-gil.md*

**Q. 21. Global changed in a child process**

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

**A.** `0`. Each child changes its own copy. Use `Pool.map` return values, `mp.Value`, a Queue or shared memory.  
**हिंदी:** child process अपनी copy बदलता है, parent का `total` नहीं बदलता। · *Source: 08-async-concurrency/231-multiprocessing-in-python.md*

**Q. 22. Order in the event loop**

```python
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

**A.** `before await`, `callback`, `task`, `after await`. Nothing runs until `main` yields; then ready items run in scheduling order.  
**हिंदी:** `await` पर रुकने से ही loop दूसरे काम चलाता है; schedule करने भर से code नहीं चलता। · *Source: 08-async-concurrency/238-event-loop-in-python.md*

**Q. 23. create_task ordering**

```python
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

**A.** `created`, `start 2`, `start 1`, `end 2`, `awaited 2`, `end 1`. `create_task` only schedules; task 1 gets its first step when job 2 yields.  
**हिंदी:** `create_task` सिर्फ schedule करता है; task तभी चलता है जब main yield करे। · *Source: 08-async-concurrency/241-tasks-in-asyncio.md*

**Q. 24. async def vs def with blocking sleep**

```python
@app.get("/a")
async def a(): await asyncio.sleep(0.2)
@app.get("/b")
async def b(): time.sleep(0.2)
@app.get("/c")
def c(): time.sleep(0.2)
```

**A.** `/a` ~0.20 s, `/b` ~2.05 s, `/c` ~0.23 s. Blocking inside `async def` freezes the loop; plain `def` runs in the threadpool (40 threads by default).  
**हिंदी:** `async def` में blocking `time.sleep` loop रोकता है, जबकि `def` threadpool में चलता है। · *Source: 11-fastapi/298-fastapi-performance.md*

**Q. 25. Route order**

```python
@app.get("/orders/{order_id}")
def get_order(order_id: int): return {"order_id": order_id}

@app.get("/orders/me")
def me(): return {"order": "mine"}
```

**A.** Both requests give `422`. The first route matches any string, validation fails, and FastAPI does not fall back. Declare `/orders/me` first.  
**हिंदी:** पहला dynamic route हर string पकड़ लेता है; fixed path पहले declare करो। · *Source: 11-fastapi/300-path-parameters.md*

**Q. 26. Status code of a decorator**

```python
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

app = FastAPI()

@app.get("/a", status_code=201)
def a():
    return {"x": 1}

@app.get("/b", status_code=201)
def b():
    raise HTTPException(status_code=404, detail="no")

@app.get("/c")
def c(n: int):
    return {"n": n}

cl = TestClient(app)
print(cl.get("/a").status_code, cl.get("/b").status_code, cl.get("/c?n=abc").status_code)
```

**A.** `201 404 422`. The decorator code is for a normal return; a raised `HTTPException` overrides it; `n=abc` fails validation before the function runs.  
**हिंदी:** decorator का status code सिर्फ सामान्य return पर लगता है; HTTPException उसे बदल देती है। · *Source: 11-fastapi/307-status-codes-in-fastapi.md*

**Q. 27. Lax int coercion in Pydantic v2**

```python
class A(BaseModel):
    n: int

for v in ("12", 12.0, 12.5, True):
    try: print(A(n=v).n)
    except ValidationError as e: print("error")
```

**A.** `12`, `12`, `error`, `1`. `"12"` and `12.0` convert, `12.5` loses data so it is rejected, `True` becomes `1`. With `strict=True` all four are rejected.  
**हिंदी:** lax mode में जानकारी न खोए तो convert होता है (`12.5` reject); strict mode में सब reject। · *Source: 11-fastapi/305-pydantic-v1-vs-v2.md*

**Q. 28. Query bool and int parsing**

```python
@app.get("/s")
def s(flag: bool = False, n: int = 1):
    return {"flag": flag, "n": n}

# 1) GET /s?flag=yes
# 2) GET /s?flag=maybe
# 3) GET /s?n=1.0
# 4) GET /s?n=1.5
```

**A.** `flag=yes` gives 200 with `True`; `flag=maybe` gives 422; `n=1.0` gives 200 with `1`; `n=1.5` gives 422.  
**हिंदी:** `yes`, `true`, `on`, `1` bool में `True` बनते हैं; `1.5` int के लिए reject होता है। · *Source: 11-fastapi/301-query-parameters.md*
