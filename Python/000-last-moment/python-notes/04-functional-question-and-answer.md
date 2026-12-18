# Functional Q&A

## Important scenario Q&A

**Q. A lazy data pipeline emits different values on a second pass. What should callers know?**

**A.** An iterator may be consumed once. Expose a fresh iterator factory when callers need multiple passes, and test exhaustion explicitly.

## [116. Functional Programming in Python — Complete Guide](../../python-notes/04-functional/116-functional-programming.md)

**Q1. When should you use `map()`/`filter()` vs list comprehensions?**

**A.** In Python, list comprehensions are almost always preferred for readability: `[x**2 for x in nums]` vs `list(map(lambda x: x**2, nums))`. Use `map()` when: passing an already-defined function (not lambda): `list(map(str, numbers))` cleaner than `[str(n) for n in numbers]`. Use `filter(None, iterable)` to remove falsy values — concise. Use `reduce()` for custom fold operations not covered by `sum/max/min/all/any`. General rule: if you'd write a lambda, use comprehension instead.

**Q2. What is a pure function and why does it matter?**

**A.** A pure function always returns the same output for the same input AND has no side effects (doesn't modify external state, doesn't print, doesn't write to DB). Benefits: (1) **Testable** — `assert pure_fn(5) == 10` works deterministically. (2) **Cacheable** — `@lru_cache` only works reliably with pure functions. (3) **Parallelizable** — no shared state = safe to run concurrently. (4) **Debuggable** — can test in isolation, no setup needed. FastAPI route handlers aren't pure (they have side effects), but business logic functions should be pure when possible.

**Q3. What is `functools.wraps` and when must you use it?**

**A.** When writing a decorator, the wrapper function replaces the original — `func.__name__`, `func.__doc__`, etc. change to the wrapper's name. `@functools.wraps(func)` copies all the metadata from `func` to the wrapper. Without it: `help(my_decorated_func)` shows wrapper's docstring; `my_func.__name__` returns `"wrapper"`. Required when: writing decorators for FastAPI/Flask route handlers (frameworks use `__name__` for routing), logging, debugging. Rule: always use `@wraps(func)` inside every decorator.

**Q4. What is currying vs partial application?**

**A.** Partial application**: fix some arguments, return function expecting the rest. `partial(add, 5)` → function expecting one more argument. `partial(add, 5)(3)` = `add(5, 3)` = 8. **Currying**: transform a function taking N args into a chain of functions each taking 1 arg. `curry(add)(5)(3)` = 8. Python doesn't have built-in currying — use `partial` for partial application. `functools.partial` is the standard tool. Difference: partial application can fix multiple args at once; currying is always one-at-a-time.

**Q5. What is `reduce()` and when is it appropriate?**

**A.** `reduce(function, iterable, initial)` applies function cumulatively: `reduce(lambda acc, x: acc + x, [1,2,3,4], 0)` = ((0+1)+2)+3)+4) = 10. Use it for: custom fold operations not covered by `sum/max/min/any/all`, flattening, building data structures, composing values. Avoid when: built-ins exist (`sum`, `max`, `min`, `all`, `any`, `str.join`). In Python 2 it was built-in; Python 3 moved to `functools` (less prominent). Comprehensions or explicit loops are often clearer. Use `reduce` only when the fold operation is non-trivial.

**Q. Tricky interview question**

**Q**: What does `@lru_cache(maxsize=128)` actually cache and what happens at maxsize?

**A.** `lru_cache` caches the **return value** mapped from the **function arguments** (as a dict key). When `maxsize=128` is reached, it evicts the **Least Recently Used** entry (the one not accessed for the longest time). `maxsize=None` (or `@cache`): unlimited, never evicts. The "LRU" part is the eviction policy — recently accessed items stay in cache. Cache key: all function arguments must be hashable. `cache_info()` shows hits (returned from cache), misses (computed fresh), maxsize, and currsize.

## [117. map() Function](../../python-notes/04-functional/117-map-function.md)

**Q1. What does `map` return in Python 3?**

**A.** A lazy `map` object (an iterator). In Python 2 it returned a list. Items are computed one at a time when requested, and the object can be iterated only once.

**Q2. `map` vs list comprehension: which is better?**

**A.** Comprehensions are usually more readable, especially with conditions or lambdas (`[x*2 for x in a if x > 0]`). `map` is concise when the function already exists (`map(int, data)`) and is lazy, whereas a list comprehension builds the full list; use a generator expression `(f(x) for x in a)` for lazy comprehension. Speed: `map` with a built-in function is slightly faster; with a lambda it is slower.

**Q3. How does `map` behave with multiple iterables of different lengths?**

**A.** It stops at the shortest one and silently drops extra items. In Python 3.14+, `strict=True` raises `ValueError` on mismatch; on 3.13 use `zip(..., strict=True)` (3.10+) with `starmap`.

**Q4. What is the difference between `map` and `starmap`?**

**A.** `map(f, iterable)` passes each item as ONE argument. `itertools.starmap(f, iterable)` unpacks each item as arguments: `starmap(pow, [(2,3)])` equals `pow(2, 3)`.

**Q5. How would you run `map` in parallel?**

**A.** For I/O-bound work use `ThreadPoolExecutor().map(func, items)`. For CPU-bound work use `ProcessPoolExecutor().map` or `multiprocessing.Pool.map`. They keep result order, and the function must be picklable for processes.

**Q. Tricky interview question**

```python
# What will this output?
funcs = map(lambda i: (lambda: i), range(3))
print([f() for f in funcs])

m = map(lambda x: print("called", x) or x, [1, 2, 3])
print("created")
print(next(m))

print(list(map(int, "123")))
print(list(map(lambda x, y: (x, y), "ab", [1, 2, 3])))
```

**A.** `[0, 1, 2]`, then `created`, then `called 1` and `1`, then `[1, 2, 3]`, then `[('a', 1), ('b', 2)]`. In the first line each lambda gets its own `i` as an argument of the outer lambda, so there is no late-binding problem (unlike `[lambda: i for i in range(3)]`, which gives `[2, 2, 2]`). `map` is lazy: "called" is not printed when `m` is created, only when `next(m)` asks for the first item, and only that one item is processed. `map(int, "123")` iterates over the string characters. With unequal lengths, `map` stops at the shortest iterable (here 2 items).

## [118. filter() Function](../../python-notes/04-functional/118-filter-function.md)

**Q1. What does `filter` return and why is that useful?**

**A.** A lazy iterator of the original items for which the predicate is truthy. Lazy means constant memory and the ability to stop early (for example `next(filter(...), None)` to find the first match).

**Q2. `filter` vs list comprehension?**

**A.** Comprehensions with `if` are generally more readable and let you transform at the same time (`[f(x) for x in a if cond(x)]`). Use `filter` with an existing named predicate or when you want laziness (or use a generator expression). Performance is similar; `filter` with a built-in function is slightly faster.

**Q3. What does `filter(None, items)` do and when is it dangerous?**

**A.** It removes all falsy items: `0`, `0.0`, `""`, `None`, `[]`, `{}`, `False`. It is dangerous when `0` or an empty string is a valid value. Use an explicit predicate then.

**Q4. How do you find the first matching item efficiently?**

**A.** `next(filter(pred, items), default)` or `next((x for x in items if pred(x)), default)`. It stops at the first match and does not scan the rest.

**Q5. How can you split items into matching and non-matching groups?**

**A.** Use `filter` and `itertools.filterfalse` (iterates twice, so the source must be re-iterable), or loop once and append to two lists. For streaming data, use `itertools.tee` or a single loop.

**Q. Tricky interview question**

```python
# What will this output?
data = [0, 1, 2, 3]
f = filter(lambda x: x, data)
data.append(0)
data.append(4)
print(list(f))

g = filter(lambda x: x > 1, [1, 2, 3])
print(2 in g, 2 in g, list(g))

print(list(filter(lambda x: print(x) or x > 1, [1, 2])))
```

**A.** `[1, 2, 3, 4]`, then `True False []`, then `1`, `2`, `[2]`. `filter` is lazy and keeps a reference to the list, not a copy, so items appended before consumption are included (`0` is dropped, `4` is kept). `in` on an iterator consumes it: the first `2 in g` reads `1`, then `2` and returns True; the second `2 in g` reads `3`, reaches the end and returns False, so `list(g)` is empty. In the last line the predicate runs only when `list` consumes the filter, so `1` and `2` are printed first and then the result `[2]`.

## [119. reduce() Function](../../python-notes/04-functional/119-reduce-function.md)

**Q1. Why is `reduce` in `functools` and not a built-in?**

**A.** In Python 3, Guido van Rossum moved it out of the built-ins because most uses are clearer with an explicit loop or with `sum`, `max`, `min`, `any`, `all`. It is still available via `from functools import reduce`.

**Q2. What does the initial value do?**

**A.** It is the starting accumulator and also the result for an empty iterable. Without it, the first item is the start and an empty iterable raises `TypeError`. It also decides the result type (e.g. `[]`, `{}`, `0`).

**Q3. How do `reduce` and `itertools.accumulate` differ?**

**A.** `reduce` returns only the final value; `accumulate` is lazy and yields every intermediate value (running totals): `list(accumulate([1,2,3]))` is `[1, 3, 6]`.

**Q4. Is `reduce` ever better than a loop?**

**A.** For short, well-known folds like merging dicts, composing functions or `operator.and_` over conditions, it is concise. Anything with branches or side effects is clearer as a `for` loop. Avoid `reduce(lambda a, b: a + b, strings)` because repeated concatenation is O(n^2); use `"".join`.

**Q5. Does `reduce` work on a parallel/associative basis?**

**A.** No, it is strictly left to right and sequential. If your operation is associative (sum, max), you can split data into chunks, reduce each in parallel (multiprocessing), then reduce the partial results: the idea behind MapReduce.

**Q. Tricky interview question**

```python
# What will this output?
from functools import reduce

print(reduce(lambda a, b: a + b, [[1], [2], [3]]))
print(reduce(lambda a, b: a + [b], [1, 2, 3], []))
print(reduce(lambda a, b: a - b, [10, 2, 3], 100))
print(reduce(lambda a, b: b, [1, 2, 3]))
print(reduce(lambda a, b: a, ["x"], "init"))
```

**A.** `[1, 2, 3]`, `[1, 2, 3]`, `85`, `3`, `init`. The first adds lists (concatenation), the second builds a list by appending each item to the initial `[]`. The third computes `((100-10)-2)-3 = 85`. The fourth returns the last item because the function always returns `b`. The fifth returns the initial value: the function returns the accumulator and ignores the item. Also remember that a mutable initial value (like `[]`) is created once per call, which is fine here, but reusing the same list object across calls would share state.

## [120. zip() + enumerate()](../../python-notes/04-functional/120-zip-enumerate.md)

**Q1. What does `zip(*matrix)` do?**

**A.** The `*` unpacks the rows as separate arguments, so `zip` pairs the first items of every row, then the second items, and so on. It transposes the matrix: `list(zip(*[[1, 2], [3, 4]]))` gives `[(1, 3), (2, 4)]`.

**Q2. What happens when the iterables have different lengths?**

**A.** Default `zip` stops at the shortest and drops the rest silently. `zip(..., strict=True)` (Python 3.10+) raises `ValueError`. `itertools.zip_longest` pads with `fillvalue` (default `None`).

**Q3. Is `zip` in Python 3 a list?**

**A.** No. In Python 2 it returned a list; in Python 3 it returns a lazy iterator, so it uses O(1) memory and can be used with infinite iterators, but it can be consumed only once.

**Q4. What is the `start` argument of `enumerate` for?**

**A.** It sets the first counter value (default 0). Use `start=1` for human-facing numbering like line numbers or leaderboard ranks. It does not skip items.

**Q5. How do you iterate a dict with an index?**

**A.** `for i, (k, v) in enumerate(d.items()):`. Note the parentheses around `(k, v)` because `d.items()` yields tuples, and `enumerate` wraps them again.

**Q. Tricky interview question**

```python
# What will this output?
a = [1, 2, 3]
z = zip(a, a)
print(list(z))
print(list(z))
for i, x in enumerate("ab", 10):
    print(i, x)
print(dict(zip("aab", [1, 2, 3])))
```

**A.** First `list(z)` gives `[(1, 1), (2, 2), (3, 3)]`, the second gives `[]` because a zip object is a one-shot iterator. The enumerate loop prints `10 a` and `11 b` (the second positional argument is `start`). The dict is `{'a': 2, 'b': 3}`: the key `'a'` appears twice and the later value wins.

## [121. sorted() + key parameter](../../python-notes/04-functional/121-sorted-key-parameter.md)

**Q1. Difference between `sorted()` and `list.sort()`?**

**A.** `sorted()` works on any iterable and returns a new list. `list.sort()` works only on lists, sorts in place and returns `None`. In-place saves memory; `sorted` keeps the original.

**Q2. What algorithm does Python use and what is its complexity?**

**A.** Timsort (merge sort + insertion sort hybrid). O(n log n) worst case, O(n) for already-sorted data, and it is stable. It needs up to O(n) extra memory.

**Q3. What does "stable" mean and why does it matter?**

**A.** Items with equal keys keep their original relative order. This allows multi-column sorts: sort by the secondary key first, then by the primary key.

**Q4. How do you sort descending by one field and ascending by another?**

**A.** Negate numeric fields in a tuple key: `key=lambda r: (-r.score, r.name)`. For strings, do two stable passes (name ascending first, then score with `reverse=True`).

**Q5. How many times is the key function called?**

**A.** Exactly once per item (the results are cached during the sort). That is why `key` is faster than the old `cmp` approach, which was called for every comparison.

**Q. Tricky interview question**

```python
# What will this output?
words = ["bb", "a", "cc", "d"]
print(sorted(words, key=len, reverse=True))
print(sorted(words, key=lambda w: -len(w)))
print(sorted("hello"))
print(sorted([(1, "b"), (1, "a"), (0, "z")]))
```

**A.** `['bb', 'cc', 'a', 'd']` for both of the first two lines. With `reverse=True`, equal items still keep their ORIGINAL order (stability is preserved), so `bb` comes before `cc` and `a` before `d`. `sorted("hello")` returns a list of characters: `['e', 'h', 'l', 'l', 'o']`. The last line is `[(0, 'z'), (1, 'a'), (1, 'b')]` because tuples compare left to right.

## [122. List Comprehension vs map/filter](../../python-notes/04-functional/122-list-comprehension-vs-map-filter.md)

**Q1. Which is faster, comprehension or `map`?**

**A.** With a lambda, the comprehension is usually faster because it avoids a function call per item. With a built-in or C function (`map(int, xs)`, `map(str.strip, xs)`), `map` is often equal or slightly faster. Pick for readability first; measure with `timeit` if it matters.

**Q2. Why does Guido prefer comprehensions?**

**A.** They are more readable, handle filter and transform in one place, and don't need `lambda`. He once proposed removing `map`/`filter`/`reduce`; comprehensions replaced most use cases.

**Q3. What is the memory difference?**

**A.** A list comprehension builds the full list immediately (O(n) memory). `map`/`filter` and generator expressions are lazy and use O(1) memory until consumed.

**Q4. Does a comprehension variable leak in Python 3?**

**A.** No. It has its own scope. In Python 2, list comprehension variables leaked into the enclosing scope. In 3.12+ (PEP 709) comprehensions are inlined for speed but the variable is still isolated.

**Q5. What does `filter(None, data)` do?**

**A.** It removes every item whose truth value is False: `0`, `0.0`, `""`, `None`, `[]`, `{}`. Be careful: it also removes legitimate zeros.

**Q. Tricky interview question**

```python
# What will this output?
funcs = [lambda: i for i in range(3)]
print([f() for f in funcs])
m = map(lambda x: x + 1, [1, 2, 3])
print(2 in m, list(m))
print([i for i in range(3)], end=" ")
```

**A.** `[2, 2, 2]`: each lambda looks up `i` when it is CALLED, and by then the comprehension finished with `i = 2` (late binding; fix with `lambda i=i: i`). Second line: `True [3, 4]`. The `in` test consumes the map up to 2 (the value `2` is produced by the first item 1+1), so the remaining items are `[3, 4]`. The last line prints `[0, 1, 2] ` (no newline). Note that `i` is NOT visible after the comprehension in Python 3.

## [123. Generator Expressions](../../python-notes/04-functional/123-generator-expressions.md)

**Q1. Difference between a list comprehension and a generator expression?**

**A.** `[...]` builds the entire list now (O(n) memory, reusable, supports `len` and indexing). `(...)` builds a lazy one-shot iterator (O(1) memory, no `len`, no indexing). Generators are better for big or streaming data.

**Q2. When is a generator expression slower?**

**A.** For small data, a list comprehension is a bit faster because there is no generator pause/resume overhead. Use generators for memory, early exit and pipelines, not for raw speed on tiny lists.

**Q3. Why can we write `sum(x for x in data)` without extra parentheses?**

**A.** When a generator expression is the only argument of a call, the call's parentheses double as the genexp's. With other arguments you must write `sum((x for x in data), 10)`.

**Q4. How do you get a generator expression's values?**

**A.** Iterate with `for`, call `next()`, or pass it to a consumer like `list`, `sum`, `any`, `"".join`. Use `next(g, default)` to avoid `StopIteration`.

**Q5. Can you use `try/except` or multiple statements inside one?**

**A.** No. A generator expression holds a single expression. For anything more, write a generator function with `yield`.

**Q. Tricky interview question**

```python
# What will this output?
x = 10
g = (x * i for i in range(3))
x = 100
print(list(g))
a = [1, 2, 3]
g2 = (v for v in a)
a = [9, 9]
print(list(g2))
print(sum((i for i in range(3)), 10))
```

**A.** `[0, 100, 200]`. The first iterable (`range(3)`) is evaluated immediately, but the name `x` in the body is looked up when each value is produced, so it sees `100`. For `g2`, the first iterable `a` (the list `[1, 2, 3]`) is bound at creation, so rebinding `a` afterwards doesn't matter: output is `[1, 2, 3]`. The last line is `13`, because `10` is the start value passed to `sum`.

## [124. Closures — Complete Guide](../../python-notes/04-functional/124-closures.md)

**Q1. What is a closure? What three conditions must be true?**

**A.** A closure is an inner function that captures variables from its enclosing scope. Three conditions: (1) There is a nested function (function inside a function). (2) The inner function references a variable from the outer function. (3) The outer function returns the inner function. Python stores captured variables in `__closure__` cell objects on the inner function.

**Q2. What is the difference between `global` and `nonlocal`?**

**A.** `global` modifies a module-level variable from inside a function. `nonlocal` modifies an enclosing function's variable from an inner function. `nonlocal` only goes one step out at a time — for deeply nested functions, Python searches outward until it finds the name. Neither `global` nor `nonlocal` is needed for just **reading** a variable — only for **assigning** to it inside a narrower scope.

**Q3. How are closures related to decorators?**

**A.** Decorators ARE closures. A decorator is a function that takes a function as argument, defines an inner `wrapper` function that calls the original function (capturing it in its closure), and returns the `wrapper`. The `@functools.wraps(func)` is needed because without it, `wrapper.__name__` and `wrapper.__doc__` would be "wrapper" instead of the original function's name.

**Q4. What is a free variable?**

**A.** A free variable is a variable that's used in a function but defined in an enclosing scope (not as a local variable and not as a global). You can inspect them: `func.__code__.co_freevars` lists free variable names; `func.__closure__` lists the corresponding cell objects.

**Q5. How would you implement a memoization cache using closures (without `functools.lru_cache`)?**

**A.** `def memoize(func): cache = {}; def wrapper(*args): return cache.setdefault(args, func(*args)); return wrapper`. `cache` is a free variable shared across all calls to `wrapper`. The key insight: `cache` is defined in `memoize`'s scope, captured by `wrapper`, and persists as long as `wrapper` is referenced.

**Q. Tricky interview question**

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

**A.** 20**. The closure captures the **variable** (the cell object), not the value at the time `inner` was defined. When `x = 20` runs, it updates the cell. When `inner()` is called, it reads the current cell value: `20`. This is the same mechanism that causes the loop late-binding pitfall.

## [125. Decorators — Complete Guide](../../python-notes/04-functional/125-decorators.md)

**Q1. What is `functools.wraps` and why is it important?**

**A.** `@functools.wraps(func)` copies `__name__`, `__doc__`, `__module__`, `__qualname__`, `__dict__`, and `__annotations__` from the original function to the wrapper. Without it, all decorated functions would appear as `wrapper` in logs, stack traces, and `help()` — making debugging very hard. It also sets `__wrapped__` pointing to the original function, allowing unwrapping.

**Q2. What is the difference between a decorator with arguments and without?**

**A.** Without arguments: `@timer` → Python calls `timer(func)`. With arguments: `@retry(3)` → Python first calls `retry(3)` which RETURNS a decorator, then that decorator is called with `func`. So decorators with arguments need 3 levels: args wrapper → decorator → wrapper.

**Q3. What is the difference between decorator applied at class level vs function level?**

**A.** Class decorator: `@singleton class MyClass:` — replaces the class itself. Called once when class is defined. Function decorator: `@timer def func():` — called once per function definition, returns a wrapper called at each invocation. Class decorators can track instances, modify class attributes, register classes.

**Q4. How do you apply multiple decorators? What is the order of execution?**

**A.** Applied bottom-up (closest to function first). `@A @B def f():` = `A(B(f))`. Execution order: A's before → B's before → f() → B's after → A's after. Think of it like nested function calls — innermost runs first on the way in, last on the way out.

**Q5. How would you implement a memoization decorator?**

**A.**

```python
import functools
def memoize(func):
    cache = {}                          # captured in closure
    @functools.wraps(func)
    def wrapper(*args):
        if args not in cache:
            cache[args] = func(*args)   # compute and cache
        return cache[args]
    wrapper.cache = cache               # expose cache for inspection
    return wrapper
# Python built-in: @functools.lru_cache(maxsize=None)
```

**Q. Tricky interview question**

```python
# What will this print?
import functools

def decorator_a(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print("A before")
        result = func(*args, **kwargs)
        print("A after")
        return result
    return wrapper

def decorator_b(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print("B before")
        result = func(*args, **kwargs)
        print("B after")
        return result
    return wrapper

@decorator_a
@decorator_b
def say_hello():
    print("Hello!")

say_hello()
```

**A.** Decorators apply **bottom-up** but **execute top-down**.
`@decorator_a @decorator_b` = `decorator_a(decorator_b(say_hello))`.
Output:
```
A before
B before
Hello!
B after
A after
```
The outermost decorator (`A`) runs first before, last after — like an onion.

## [126. Decorator with Arguments](../../python-notes/04-functional/126-decorator-with-arguments.md)

**Q1. Why do decorators with arguments need three nested functions?**

**A.** One for the arguments (`retry(times)`), one to receive the function (`decorator(func)`) and one to run on each call (`wrapper`). `@retry(3)` evaluates to a decorator first, then that decorator is applied to the function.

**Q2. How can a decorator work both as `@deco` and `@deco(arg=1)`?**

**A.** Accept an optional first parameter `func=None` and keyword-only options. If `func` is callable, decorate directly; otherwise return the decorator. (Shown in the advanced example.)

**Q3. What is `@wraps` and why use it?**

**A.** `functools.wraps(func)` copies `__name__`, `__doc__`, `__module__`, `__wrapped__` and others from the original function to the wrapper. Without it, debugging, logging, `help()` and FastAPI's signature inspection break.

**Q4. Can a class be used as a decorator with arguments?**

**A.** Yes. `__init__` takes the arguments and `__call__(self, func)` returns the wrapper. Class-based decorators are handy when you need state.

**Q5. When does the decorator code run?**

**A.** The outer layers run at import/definition time, once. Only `wrapper` runs on each call. Expensive setup belongs in the outer layers.

**Q. Tricky interview question**

```python
# What will this output?
def deco(n):
    print("A", n)
    def inner(f):
        print("B", f.__name__)
        def wrapper(*a):
            print("C")
            return f(*a)
        return wrapper
    return inner

@deco(1)
def foo():
    print("D")

print("E")
foo()
```

**A.** `A 1`, `B foo`, `E`, `C`, `D`. Decoration happens at DEFINITION time: `deco(1)` runs (prints A), then `inner(foo)` runs (prints B). Nothing else prints until `E`. Calling `foo()` runs the wrapper (C) and then the original (D). Layers 1 and 2 run once; layer 3 runs on every call.

## [127. Functools Module](../../python-notes/04-functional/127-functools-module.md)

**Q1. What is the difference between `cache` and `lru_cache`?**

**A.** `@cache` (3.9+) is `lru_cache(maxsize=None)`: unbounded, a little faster. `@lru_cache(maxsize=N)` evicts the least recently used entry after N items, which prevents memory growth in long-running servers.

**Q2. What does `partial` return?**

**A.** A `partial` object, a callable that remembers the function plus fixed positional and keyword arguments. Later arguments are appended; keyword arguments can be overridden.

**Q3. What does `singledispatch` do?**

**A.** It dispatches on the type of the FIRST argument, so one function name has different implementations per type. It is Python's answer to overloading. Use `singledispatchmethod` for methods.

**Q4. What does `total_ordering` need?**

**A.** A class that defines `__eq__` and at least one of `__lt__`, `__le__`, `__gt__`, `__ge__`. The decorator fills in the rest. It is slightly slower than hand-written methods; `dataclass(order=True)` is an alternative.

**Q5. `cached_property` versus `property`?**

**A.** `property` runs the getter on each access. `cached_property` runs it once, stores the result in the instance `__dict__`, and later reads the stored value. It needs a writable `__dict__` (no `__slots__`).

**Q. Tricky interview question**

```python
# What will this output?
from functools import partial, reduce
add = partial(lambda a, b, c: a + b + c, 1)
print(add(2, 3))
print(reduce(lambda a, b: a - b, [10, 2, 3]))
print(reduce(lambda a, b: a + b, [], 0))
print(partial(int, base=2)("101"))
```

**A.** `6`; then `5` (since `(10 - 2) - 3`, reduce folds from the left); then `0` (the initializer is returned for an empty sequence, without it a `TypeError` is raised); finally `5` (`int("101", base=2)`).

## [128. functools.wraps](../../python-notes/04-functional/128-functools-wraps.md)

**Q1. What exactly does `functools.wraps` copy?**

**A.** `__module__`, `__name__`, `__qualname__`, `__doc__`, `__annotations__` (and `__type_params__` in 3.12+). It updates the wrapper's `__dict__` with the original's, and sets `__wrapped__`.

**Q2. Is `wraps` required for a decorator to work?**

**A.** No, the decorator works without it, but introspection, debugging, documentation tools and frameworks like FastAPI behave wrongly. It is considered mandatory in production code.

**Q3. What is `__wrapped__` useful for?**

**A.** It points to the original function. `inspect.signature` follows it, `functools.lru_cache` exposes it, and tests can bypass a decorator by calling `f.__wrapped__(...)`.

**Q4. Is `wraps` itself a decorator with arguments?**

**A.** Yes. `wraps(func)` returns `partial(update_wrapper, wrapped=func, ...)`, which is then applied to the wrapper. It is a small, real-life instance of the factory pattern.

**Q5. Does `wraps` fix `inspect.getsource` or the traceback line numbers?**

**A.** `inspect.getsource` follows `__wrapped__` so it shows the original source. Tracebacks still show the wrapper's frames because the real code objects don't change.

**Q. Tricky interview question**

```python
# What will this output?
from functools import wraps
def deco(f):
    @wraps(f)
    def w(*a, **k):
        return f(*a, **k)
    return w

@deco
def foo(x: int) -> int:
    "docs"
    return x

print(foo.__name__, foo.__doc__)
print(foo.__wrapped__ is foo)
print(foo.__code__.co_name)
```

**A.** `foo docs`; then `False` (`__wrapped__` is the original function, `foo` is the wrapper); then `w`, because `__code__` is NOT copied: the code object still belongs to the wrapper, so `wraps` changes labels, not the actual code that runs.

## [129. functools.lru_cache](../../python-notes/04-functional/129-functools-lru-cache.md)

**Q1. What does LRU mean and how is it done in O(1)?**

**A.** Least Recently Used: when full, evict the entry unused for the longest time. CPython's C implementation uses a dict plus a circular doubly-linked list, so lookup, move-to-front and eviction are all O(1).

**Q2. What is the difference between `lru_cache` and `cache`?**

**A.** `cache` (3.9+) is `lru_cache(maxsize=None)`: no eviction, slightly faster, can grow forever. `lru_cache(maxsize=N)` is bounded. Use `cache` for small fixed input sets (like Fibonacci), `lru_cache(maxsize=N)` for servers.

**Q3. Is `lru_cache` thread-safe?**

**A.** The cache data structure is protected, so it won't be corrupted. But the wrapped function may run more than once concurrently for the same key (two threads can both miss and compute). It is not designed for asyncio coroutines: it would cache the coroutine object, not the awaited result.

**Q4. How do I invalidate or inspect the cache?**

**A.** `f.cache_clear()` empties it; `f.cache_info()` returns `CacheInfo(hits, misses, maxsize, currsize)`; `f.cache_parameters()` (3.9+) shows settings. There is no per-key delete, so use a TTL bucket argument if you need expiry.

**Q5. Can you cache an `async def`?**

**A.** Not with `lru_cache`: it would store the coroutine object, which can be awaited only once. Use a library like `async-lru` / `aiocache`, or cache the result with your own dict.

**Q. Tricky interview question**

```python
# What will this output?
from functools import lru_cache

@lru_cache(maxsize=None)
def add(a, b):
    print("run")
    return a + b

add(1, 2)
add(1, 2)
add(a=1, b=2)
add(2, 1)
print(add.cache_info().misses)
```

**A.** Output is `run` three times, then `3`. `add(1, 2)` runs once and the second identical call is a hit. But `add(a=1, b=2)` is a DIFFERENT cache key (keyword arguments are cached separately from positional ones), so it runs again; `add(2, 1)` is also a different key. That makes 3 misses.

## [130. functools.partial](../../python-notes/04-functional/130-functools-partial.md)

**Q1. What is the difference between `partial` and a lambda?**

**A.** Both freeze arguments. `partial` evaluates presets immediately (no late binding), has inspectable `.func/.args/.keywords`, is picklable and has a clear repr. A lambda is more flexible (can compute things) but late-binds variables and is anonymous.

**Q2. What is currying and is `partial` currying?**

**A.** Currying turns `f(a, b, c)` into `f(a)(b)(c)`. `partial` is partial application: fix some arguments now, the rest later in one call. They are related but not identical.

**Q3. What is `partialmethod`?**

**A.** A `partial` for methods in a class body. Normal `partial` objects are not descriptors, so they don't receive `self`. `partialmethod` binds correctly.

**Q4. Does `partial` keep the original function's name?**

**A.** No: the partial object has no `__name__` or `__doc__` by default (use `p.func.__name__`). Use `functools.update_wrapper(p, f)` if tools need them.

**Q5. Where is `partial` common in async code?**

**A.** `loop.run_in_executor(None, partial(blocking_fn, arg, flag=True))` because `run_in_executor` accepts only positional args. `asyncio.to_thread` accepts args directly.

**Q. Tricky interview question**

```python
# What will this output?
from functools import partial
def f(a, b, c=0):
    return a, b, c

p = partial(f, 1, c=5)
print(p(2))
print(p(2, c=9))
q = partial(p, 7)
print(q())
print(partial(f, 1, 2)(3))
```

**A.** `(1, 2, 5)`; then `(1, 2, 9)` because a new keyword overrides the stored one; then `(1, 7, 5)`: `partial(p, 7)` flattens into `f(1, 7, c=5)` (nested partials are merged); and finally `(1, 2, 3)`: the third positional argument fills `c`.

## [131. functools.reduce](../../python-notes/04-functional/131-functools-reduce.md)

**Q1. Why was `reduce` moved out of built-ins in Python 3?**

**A.** Guido preferred explicit loops and built-ins like `sum`; he found complex `reduce` calls hard to read. It still lives in `functools` for the cases where a real fold is clearest.

**Q2. Does `reduce` fold from the left or the right?**

**A.** From the left: `f(f(f(a, b), c), d)`. Python has no `reduceRight`; reverse the sequence if you need a right fold (careful with non-commutative operations).

**Q3. What happens with one item and no initial value?**

**A.** It returns that single item without calling the function. With an initial value and an empty iterable, it returns the initial value.

**Q4. Is `reduce` faster than a loop?**

**A.** Not really. With a lambda it calls a Python function per item, so it's often slower than a loop or a built-in like `sum`. `reduce(operator.add, ...)` is faster than a lambda but `sum()` still wins.

**Q5. How do you implement `compose` or `pipeline` with it?**

**A.** `reduce(lambda acc, fn: fn(acc), funcs, value)` feeds the value through each function in order. This is one of the strongest legitimate uses.

**Q. Tricky interview question**

```python
# What will this output?
from functools import reduce
print(reduce(lambda a, b: a - b, [10, 2, 3]))
print(reduce(lambda a, b: a / b, [8, 2, 2]))
print(reduce(lambda a, b: a + b, [[1], [2], [3]]))
print(reduce(lambda a, b: a + b, ["a", "b"], 5))
```

**A.** `5` (`(10-2)-3`). `2.0` (`(8/2)/2`, true division returns a float). `[1, 2, 3]` (list `+` concatenates). The last line raises `TypeError: unsupported operand type(s) for +: 'int' and 'str'` because the initial value `5` is combined with `"a"` first.

## [132. Immutability in Python](../../python-notes/04-functional/132-immutability-in-python.md)

**Q1. Which built-in types are immutable?**

**A.** `int`, `float`, `complex`, `bool`, `str`, `bytes`, `tuple`, `frozenset`, `range`, `NoneType`. Mutable: `list`, `dict`, `set`, `bytearray`, and most user-defined objects.

**Q2. Why must dict keys be hashable and how does it relate to immutability?**

**A.** A key's hash must stay the same for its lifetime, or lookups would break. Immutable objects (with immutable contents) have stable hashes. Tuples containing lists are not hashable.

**Q3. What is the difference between `is` and `==` for immutables?**

**A.** `==` compares values; `is` compares identity. Small ints (-5..256) and some strings are cached/interned by CPython, so `is` may give True, but it is an implementation detail. Use `==` for values and `is` only for `None`.

**Q4. How do you make a custom class immutable?**

**A.** `@dataclass(frozen=True)`, `typing.NamedTuple`, or override `__setattr__`/use properties without setters and `__slots__`. Frozen is shallow: mutable fields inside can still change.

**Q5. What are the benefits and the cost?**

**A.** Benefits: thread safety, hashability, easy caching, fewer bugs, simple undo/history. Cost: each change creates a new object (extra memory/time). Use immutable by default and mutable where performance needs it.

**Q. Tricky interview question**

```python
# What will this output?
t = (1, [2, 3])
try:
    t[1] += [4]
except TypeError as e:
    print("error")
print(t)
a = "abc"
b = "abc"
print(a is b, id(a) == id(b))
```

**A.** It prints `error` AND `(1, [2, 3, 4])`. `t[1] += [4]` first runs `list.__iadd__`, which extends the list in place (this succeeds), and then tries to assign the result back to `t[1]`, which fails because tuples don't support item assignment. So the exception is raised but the change already happened. The last line is usually `True True` because CPython interns identical short string literals, but that is an implementation detail: never rely on `is` for strings.

## [133. Pure Functions](../../python-notes/04-functional/133-pure-functions.md)

**Q1. What two conditions make a function pure?**

**A.** (1) Deterministic: the return value depends only on the arguments. (2) No side effects: it doesn't modify anything outside itself (globals, arguments, files, network, database, console).

**Q2. Is a function that reads a global constant pure?**

**A.** Practically yes, if the constant never changes (e.g. `PI`). Strictly it depends on external state, so the safest style is to pass values as arguments or use immutable constants.

**Q3. Why do pure functions help testing and concurrency?**

**A.** No setup, mocks or teardown are needed: call with inputs, assert outputs. Because they share no mutable state, they cannot race, so they run safely in threads/processes and can be cached with `lru_cache`.

**Q4. Can a program be 100 percent pure?**

**A.** No, a useful program must do I/O. The standard approach is "functional core, imperative shell": pure logic in the middle, impure I/O at the edges.

**Q5. Is `sorted(list)` pure but `list.sort()` not?**

**A.** Yes. `sorted` returns a new list and leaves the input unchanged; `list.sort()` mutates in place and returns `None`. Same for `[*a, x]` versus `a.append(x)`.

**Q. Tricky interview question**

```python
# Which of these functions is pure?
def f1(x): return x * 2
def f2(x): print(x); return x
def f3(lst): return sorted(lst)
def f4(lst): lst.sort(); return lst
def f5(x, cache={}): cache[x] = 1; return x
import random
def f6(x): return x + random.randint(0, 0)
print(f1(2), f3([3, 1]), f6(1))
```

**A.** `f1` and `f3` are pure. `f2` prints (side effect). `f4` mutates its argument. `f5` mutates a shared default dict. `f6` calls `random`, which is hidden state: it always returns `x` here, but it is still impure because it uses a global random generator (the PURITY comes from the dependency on hidden state, not from the particular value returned). Output: `4 [1, 3] 1`.

## [134. Higher Order Functions](../../python-notes/04-functional/134-higher-order-functions.md)

**Q1. What makes a function "higher order"?**

**A.** It either accepts a function as a parameter or returns a function (or both). Python allows this because functions are first-class objects.

**Q2. Are decorators higher order functions?**

**A.** Yes. A decorator takes a function and returns a new function. `@retry(3)` is a HOF returning a HOF.

**Q3. `map`/`filter` or list comprehension?**

**A.** Comprehensions are usually clearer and faster for simple cases. Use `map` when you already have a named function, like `map(str.strip, lines)`.

**Q4. What does `reduce` do and where is it?**

**A.** It folds a sequence into one value using a two-argument function. It lives in `functools`, not builtins, since Python 3.

**Q5. What is the difference between `sorted(key=f)` and a JS comparator?**

**A.** `key` computes one value per item once, then compares values. A comparator compares two items each time. Python's way is simpler and faster; use `functools.cmp_to_key` if you truly need a comparator.

**Q. Tricky interview question**

**Q**: What is the output?

```python
def make():
    return [lambda x: x * i for i in range(3)]

print([f(10) for f in make()])
print(list(filter(None, [0, 1, "", "a", None, [], [0]])))
print(sorted([3, -5, 1], key=abs))
```

**A.**

```
[20, 20, 20]
[1, 'a', [0]]
[1, 3, -5]
```
The lambdas look up `i` when called, not when created, so all see `i = 2` (late binding). `filter(None, ...)` keeps only truthy items. `sorted(key=abs)` sorts by absolute value but returns the original numbers.

## [135. Currying in Python](../../python-notes/04-functional/135-currying-in-python.md)

**Q1. What is currying?**

**A.** Converting a function of n arguments into n nested functions of one argument each, so `f(a, b, c)` becomes `f(a)(b)(c)`.

**Q2. How is currying different from partial application?**

**A.** Currying always yields single-argument steps. Partial application fixes some arguments and returns a function taking the rest, in any grouping. `functools.partial` is partial application.

**Q3. Does Python have built-in currying?**

**A.** No. Use closures, `functools.partial`, or third-party `toolz.curry`. You can also write a small decorator using `inspect.signature`.

**Q4. Why is currying useful?**

**A.** It creates specialised functions from general ones (fixed tax rate, fixed model), improves reuse, and fits pipelines like `map(tax_for_mumbai, prices)`.

**Q5. What is a drawback of currying in Python?**

**A.** It is unusual in Python code, so teammates find it harder to read, stack traces are deeper, and keyword arguments do not fit the one-argument chain well. Often `partial` or a small class is clearer.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from functools import partial

def f(a, b, c=0):
    return (a, b, c)

g = partial(f, 1)
h = partial(g, c=5)
print(g(2), h(2))
print(g.func is f, h.func is f)
try:
    partial(f, a=1)(2)
except TypeError as e:
    print("TypeError:", e)
```

**A.**

```
(1, 2, 0) (1, 2, 5)
True True
TypeError: f() got multiple values for argument 'a'
```
Nesting `partial` flattens: `h` holds `f` directly (not `g`) with the merged arguments. The last call fails because `a=1` is fixed as a keyword, and then the positional `2` also fills `a`. Positional arguments fill from the left, so fixing a keyword for an early parameter breaks positional calls.
