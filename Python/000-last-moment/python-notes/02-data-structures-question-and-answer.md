# Data Structures Q&A

## Important scenario Q&A

**Q. A list scan dominates checking millions of IDs. What data structure changes that?**

**A.** Consider a set for repeated membership checks. Measure build time and memory alongside lookup time, and preserve ordering separately if required.

## [051. List — Complete Guide](../../python-notes/02-data-structures/051-list-complete.md)

**Q1. What is the time complexity of common list operations?**

**A.** Append: O(1) amortized. Pop from end: O(1). Insert/delete at arbitrary index: O(n) — shifts all elements. Index access: O(1). `in` operator: O(n) — linear scan. Sort: O(n log n) — Timsort. `len()`: O(1) — stored separately.

**Q2. What is the difference between `list.sort()` and `sorted()`?**

**A.** `list.sort()` sorts in-place (modifies the original list), returns `None`. `sorted(iterable)` returns a new sorted list (original unchanged), works on any iterable (tuple, generator, dict keys). Prefer `sorted()` when you need the original preserved. Both accept `key` and `reverse` params. Both use Timsort: O(n log n), stable (equal elements maintain relative order).

**Q3. What is a shallow copy vs deep copy for lists?**

**A.** Shallow copy (`lst.copy()`, `lst[:]`, `list(lst)`): creates a new list object, but nested objects (inner lists, dicts) still reference the same objects. Mutating a nested object affects both copies. Deep copy (`copy.deepcopy(lst)`): recursively copies all nested objects — completely independent. Use deep copy when working with nested structures that you need to modify independently.

**Q4. How do you efficiently check if an element exists in a list?**

**A.** `item in my_list` — O(n) linear scan. For frequent lookups, convert to a set: `item in set(my_list)` — O(1) average. Trade-off: converting costs O(n) time and memory. If you're doing many lookups on the same data, maintaining a set alongside the list is efficient. For sorted lists, use `bisect.bisect_left` for O(log n) binary search.

**Q5. What is list unpacking and how do you use `*` in it?**

**A.** `a, b, c = [1, 2, 3]` unpacks exactly 3 elements. `first, *rest = [1, 2, 3, 4, 5]` — `first=1`, `rest=[2,3,4,5]`. `*start, last = [1,2,3,4,5]` — `start=[1,2,3,4]`, `last=5`. `a, *_, b = [1,2,3,4,5]` — `a=1`, `_=[2,3,4]`, `b=5` (discard middle with `_`). Also used for function calls: `func(*lst)` unpacks list as positional args.

**Q. Tricky interview question**

```python
a = [1, 2, 3]
b = a
b.append(4)
print(a)
```

**A.** `[1, 2, 3, 4]`. `b = a` doesn't copy — both variables point to the same list object. Use `b = a.copy()` or `b = a[:]` for a shallow copy.

## [052. List Methods (append, extend, insert, remove, pop, sort, reverse)](../../python-notes/02-data-structures/052-list-methods.md)

**Q1. What is the difference between `append` and `extend`?**

**A.** `append(x)` adds `x` as ONE element (even if x is a list). `extend(iterable)` adds each element of the iterable individually. `lst.append([1, 2])` makes a nested list; `lst.extend([1, 2])` adds two items.

**Q2. What is the difference between `remove`, `pop` and `del`?**

**A.** `remove(value)` deletes the first item equal to value (ValueError if absent). `pop(index)` deletes by position AND returns the item (default last). `del lst[i]` deletes by position or slice and returns nothing.

**Q3. What is the difference between `sort()` and `sorted()`?**

**A.** `list.sort()` sorts in place and returns `None`; only works on lists. `sorted(iterable)` returns a new sorted list from any iterable and leaves the original unchanged. Both are stable and use Timsort (O(n log n)) and accept `key=` and `reverse=`.

**Q4. What are the time complexities of common list operations?**

**A.** Index access O(1); `append`/`pop()` O(1) amortized; `insert`, `pop(0)`, `remove`, `in`, `index`, `count` O(n); `sort` O(n log n). For queue behaviour use `collections.deque` where both ends are O(1).

**Q5. Is `list.copy()` a deep copy?**

**A.** No, it is shallow. The outer list is new but inner objects are shared. Use `copy.deepcopy(lst)` for nested structures. `lst[:]` and `list(lst)` are also shallow copies.

**Q. Tricky interview question**

```python
a = [1, 2, 3]
b = a.append(4)
c = a + [5]
a += [6]
print(a, b, c)
```

**A.** `[1, 2, 3, 4, 6] None [1, 2, 3, 4, 5]`. `append` returns `None` so `b` is `None`. `a + [5]` creates a NEW list `c` (a is unchanged at that point). `a += [6]` mutates `a` in place (like `extend`). Follow-up: with a tuple `t += (1,)` creates a new tuple because tuples are immutable.

## [053. List Comprehension](../../python-notes/02-data-structures/053-list-comprehension.md)

**Q1. What is the syntax of a list comprehension and what does each part do?**

**A.** `[expr for item in iterable if cond]`. The `for` iterates, the optional `if` filters items, and `expr` transforms each kept item. A ternary `[a if c else b for ...]` is allowed in the expression part and is different from the filter `if`.

**Q2. Are list comprehensions faster than for loops?**

**A.** Usually yes (roughly 10 to 30 percent), because the append is done by a specialized bytecode instead of a method lookup and call each iteration. They are also more readable when simple. The gain is small, so choose them for clarity first.

**Q3. What is the difference between a list comprehension and a generator expression?**

**A.** `[x*x for x in data]` builds the whole list in memory immediately. `(x*x for x in data)` is lazy, yields one value at a time and uses constant memory, but can be iterated only once. Use generators for big data and when passing to `sum`, `any`, `all`, `max`.

**Q4. Does the loop variable leak out of a comprehension?**

**A.** Not in Python 3. A comprehension has its own scope, so `[x for x in range(3)]` leaves no `x` behind. In Python 2 it leaked. (A `for` loop statement still leaks its variable.)

**Q5. How do you flatten a list of lists?**

**A.** `[v for row in matrix for v in row]` (outer loop first, inner loop second, same as nested for loops). Alternatives: `itertools.chain.from_iterable(matrix)` which is lazy and fast, or `sum(matrix, [])` which is slow (O(n^2)) and not recommended.

**Q. Tricky interview question**

```python
rows = [[0] * 3] * 3
rows[0][0] = 1
print(rows)

rows2 = [[0] * 3 for _ in range(3)]
rows2[0][0] = 1
print(rows2)
```

**A.** First prints `[[1, 0, 0], [1, 0, 0], [1, 0, 0]]`: `[x] * 3` repeats the SAME inner list object three times, so changing one row changes all. Second prints `[[1, 0, 0], [0, 0, 0], [0, 0, 0]]`: the comprehension runs `[0] * 3` freshly for each row, creating three separate lists. Always build 2D grids with a comprehension.

## [054. List Slicing](../../python-notes/02-data-structures/054-list-slicing.md)

**Q1. What is the syntax and rule for `a[start:stop:step]`?**

**A.** `start` inclusive, `stop` exclusive, `step` the stride (default 1). Negative values count from the end. Omitted values default by direction. With negative step, start is higher than stop.

**Q2. Does slicing copy the list?**

**A.** Yes, it creates a new list, but a SHALLOW copy: the new list holds references to the same inner objects. Use `copy.deepcopy` for nested mutable data.

**Q3. How do you reverse a list?**

**A.** `a[::-1]` returns a reversed copy. `a.reverse()` reverses in place and returns `None`. `reversed(a)` gives a lazy iterator.

**Q4. Why does `a[10:20]` not raise `IndexError`?**

**A.** Slice bounds are clamped to the list length, so out-of-range slices return an empty or shortened list. Only single-index access `a[10]` raises.

**Q5. What is the time complexity of slicing?**

**A.** O(k) where k is the number of items in the result, because it copies references. For huge data where you only iterate, use `itertools.islice` (no copy) or a `memoryview` for bytes.

**Q. Tricky interview question**

**Q**: What is the output?

```python
a = [0, 1, 2, 3, 4, 5]
a[1:3] = [9]
print(a)
b = a[::-2]
print(b)
a[len(a):] = [7, 8]
print(a)
print([1, 2, 3][::-1][0:2], "python"[-3:-1])
```

**A.**

```
[0, 9, 3, 4, 5]
[5, 3, 0]
[0, 9, 3, 4, 5, 7, 8]
[3, 2] ho
```
Replacing two items with one shrinks the list. `[::-2]` starts at the end and takes every second item backwards. Assigning at `[len(a):]` appends (an empty slice at the end), like `extend`. `"python"[-3:-1]` is indexes -3 and -2: "ho".

## [055. Tuple — Complete Guide](../../python-notes/02-data-structures/055-tuple-complete.md)

**Q1. When should you use a tuple vs a list?**

**A.** Tuple**: data that shouldn't change (coordinates, RGB color, database row, function return values), dict keys or set elements, named tuples for records. Signals to reader: "this data is fixed." **List**: mutable sequences, homogeneous items, order matters and changes (shopping cart, log entries, results). Rule: tuples are "records" (different fields), lists are "sequences" (same type). Example: `(name, age, email)` = tuple (a person record). `[name1, name2, name3]` = list (many names).

**Q2. Is a tuple with a list inside it hashable?**

**A.** No. `hash((1, [2, 3]))` raises `TypeError: unhashable type: 'list'`. For a tuple to be hashable, ALL elements must be hashable. Since `list` is mutable (and thus unhashable), any tuple containing a list is unhashable. Fix: use nested tuples instead: `hash((1, (2, 3)))` works. `frozenset` is also hashable — can be inside a tuple as dict key.

**Q3. What is tuple unpacking and how does `*` work in it?**

**A.** Tuple unpacking assigns tuple elements to variables: `x, y = (1, 2)`. `*var` captures multiple elements as a list: `first, *rest = (1,2,3,4)` → `rest=[2,3,4]`. Can be in middle: `a, *mid, z = (1,2,3,4,5)` → `mid=[2,3,4]`. Works with any iterable, not just tuples. Use `_` for values you don't need: `x, _ = (10, 20)`. Nested unpacking: `(a, b), c = (1,2), 3`.

**Q4. What are the advantages of `typing.NamedTuple` over `collections.namedtuple`?**

**A.** `NamedTuple` class syntax supports: (1) Type annotations: `latitude: float`. (2) Default values: `altitude: float = 0.0`. (3) Methods and docstrings (add like regular class). (4) Better IDE support (autocomplete, type checking). (5) `__init_subclass__`. Both are still immutable tuples under the hood. For simple read-only data: use `NamedTuple`. For full-featured objects: use `dataclass`. `NamedTuple` is also indexable (backward compat with tuple APIs).

**Q5. How does Python implement tuple optimization for small literal tuples?**

**A.** Python constant-folds literal tuples of constants at compile time — `(1, 2, 3)` is compiled to a single LOAD_CONST bytecode that loads the pre-built tuple. Lists `[1, 2, 3]` require BUILD_LIST bytecode at runtime. Python also interns ("caches") small tuples — accessing `(1, 2)` twice may return the same object. This is why tuple creation is ~3x faster than list creation. `timeit.timeit("(1,2,3)")` vs `timeit.timeit("[1,2,3]")` shows the difference clearly.

**Q. Tricky interview question**

**Q**: `t = (1, 2, 3)` and `l = [1, 2, 3]`. Both have same data — what's the actual difference?

**A.** (1) **Mutability**: `t[0] = 99` raises TypeError; `l[0] = 99` works. (2) **Hash**: `hash(t)` works; `hash(l)` raises TypeError — tuples can be dict keys. (3) **Memory**: tuple ~33% less memory than equivalent list. (4) **Speed**: tuple creation ~3x faster (Python can intern tuples). (5) **Methods**: list has `append`, `insert`, `remove`, `sort` — tuple only has `count` and `index`. (6) **Semantics**: use list for homogeneous mutable sequences; use tuple for heterogeneous records (like a DB row: `(id, name, age)`).

## [056. Tuple vs List](../../python-notes/02-data-structures/056-tuple-vs-list.md)

**Q1. What is the main difference between a tuple and a list?**

**A.** Mutability. A list can change after creation (append, remove, item assignment). A tuple cannot change its structure (no add/remove/replace of items). Because of this, a tuple is hashable (when its items are) and can be a dict key or set member, uses less memory, and is slightly faster. Use tuple for fixed records, list for collections that grow or change.

**Q2. Why is tuple faster and smaller than list?**

**A.** A list is a dynamic array: it over-allocates spare slots so `append` is cheap, and it stores extra bookkeeping. A tuple has a fixed size, so Python allocates exactly what is needed, and constant tuples like `(1, 2, 3)` are even built once at compile time. Smaller objects also mean better cache behaviour. The gain is small per object but real when you hold millions of them.

**Q3. Can a tuple be a dictionary key?**

**A.** Yes, if every item inside is hashable. `{(1, 2): "a"}` works. `{(1, [2]): "a"}` fails with `TypeError` because the list inside is unhashable. This is why coordinates, composite keys such as `(user_id, date)`, and cache keys are commonly tuples.

**Q4. Is a tuple truly immutable?**

**A.** The tuple itself is: you cannot add, remove or rebind its slots. But if an item is a mutable object (like a list), that object can still be changed through the tuple. So immutability is shallow. For deep immutability, use only immutable items or a frozen dataclass / frozenset.

**Q5. When would you choose a tuple over a list in a FastAPI project?**

**A.** For constants (allowed HTTP methods, roles, status codes), for function return values with a fixed shape (`return user, token`), for composite cache keys, and in Pydantic models for fixed-length fields like `tuple[float, float]` coordinates. Use lists for query results, request bodies containing many items, and anything built up in loops.

**Q. Tricky interview question**

**Q**: "Is `t = (1, 2, [3, 4])` hashable? And what happens with `t[2] += [5]`?"

**A.** `t` is NOT hashable, because `hash()` of a tuple hashes every item and a list is unhashable, so `hash(t)` raises `TypeError`. For `t[2] += [5]`: Python first runs `list.__iadd__`, which extends the list in place (success), and then tries to assign the result back to `t[2]`, which fails with `TypeError`. So you get an error AND the list is already changed to `[3, 4, 5]`. Lesson: immutability is shallow.

## [057. Named Tuple](../../python-notes/02-data-structures/057-named-tuple.md)

**Q1. What is a namedtuple and why use it?**

**A.** A tuple subclass whose positions have names. It gives readable access (`p.x`), keeps tuple features (indexing, unpacking, immutability, hashability) and costs about the same memory as a tuple, much less than a normal class with `__dict__`. It is ideal for small read-only records returned from functions or parsed from files.

**Q2. `collections.namedtuple` vs `typing.NamedTuple`?**

**A.** Both create the same kind of object. `namedtuple("P", ["x","y"])` is the older factory function, no type hints. `class P(NamedTuple): x: int` uses class syntax, supports type annotations, default values, docstrings and methods in a clean way. Prefer `typing.NamedTuple` in modern typed code.

**Q3. namedtuple vs dataclass?**

**A.** namedtuple is immutable, indexable, unpackable, hashable and compares equal to plain tuples; it is lighter. A dataclass is a normal class: mutable by default (or `frozen=True`), no indexing, supports inheritance, `__post_init__`, `field(default_factory=...)`. Choose namedtuple for tiny immutable records; dataclass when you need behaviour or mutability.

**Q4. How do you "change" a field of a namedtuple?**

**A.** You cannot change it in place. Use `p._replace(x=10)`, which returns a new instance with that field changed. Original stays the same. This is the same idea as `dataclasses.replace()` for frozen dataclasses.

**Q5. How to convert a namedtuple to dict and back?**

**A.** `p._asdict()` gives a dict (ordered by field order). `Point(**d)` rebuilds from a dict. `Point._make(iterable)` rebuilds from any iterable. In FastAPI, you can return `p._asdict()` and it becomes a JSON object.

**Q. Tricky interview question**

**Q**: "Are `Point(1, 2) == (1, 2)` and `Point(1, 2) == Vector(1, 2)` both True, if both are namedtuples with fields x, y?"

**A.** Both are True. A named tuple inherits tuple's `__eq__`, which compares only the values by position, not the class name or field names. So `Point(1, 2) == Vector(1, 2)` is `True` even though they are different types. This can create surprising bugs (a `Celsius(30)` equal to a `Fahrenheit(30)`). If types must matter, use a `@dataclass(frozen=True)`, which compares classes too.

## [058. Dictionary — Complete Guide](../../python-notes/02-data-structures/058-dictionary-complete.md)

**Q1. What makes a valid dict key?**

**A.** Any hashable (immutable) object. Valid: `str`, `int`, `float`, `bool`, `tuple` (of hashable items), `frozenset`. Invalid: `list`, `dict`, `set` — they're mutable, so their hash could change. Rule: if `hash(obj)` doesn't raise `TypeError`, it can be a dict key. Custom objects are hashable by default (uses `id()`), unless you define `__eq__` without `__hash__`.

**Q2. What is the time complexity of dict operations?**

**A.** Lookup `d[key]`: O(1) average, O(n) worst case (hash collision — very rare). Insert `d[key] = val`: O(1) average. Delete `del d[key]`: O(1) average. `key in d`: O(1). Iteration: O(n). Python dicts are implemented as open-addressing hash tables — memory overhead ~50% above actual data. For very large dicts, memory can be a concern.

**Q3. What is `defaultdict` and when should you use it?**

**A.** `defaultdict(factory)` is a dict subclass that calls `factory()` to create a default value for missing keys instead of raising `KeyError`. `defaultdict(list)`: missing key → `[]`. `defaultdict(int)`: missing key → `0`. Use it for: grouping (accumulate items by category), counting (word frequency), building adjacency lists (graphs). Alternative: `d.setdefault(key, []).append(val)` works but is slightly less clean.

**Q4. How do you sort a dictionary by value?**

**A.** `sorted(d.items(), key=lambda item: item[1])` returns a sorted list of `(key, value)` tuples. For descending: add `reverse=True`. To get a sorted dict: `dict(sorted(d.items(), key=lambda item: item[1]))`. Python 3.7+ dicts maintain insertion order, so the resulting dict is ordered by value. For most-common pattern: use `Counter.most_common(n)`.

**Q5. What is the `|` dict merge operator (Python 3.9+)?**

**A.** `d1 | d2` creates a new dict merging d1 and d2 — d2 values win on key conflict. `d1 |= d2` updates d1 in-place. Pre-3.9: `{**d1, **d2}` (same semantics). The `|` operator works on any dict-like object, while `**` unpacking requires actual dicts. Use `|` for readability when merging configs, headers, defaults: `headers = default_headers | request_headers`.

**Q. Tricky interview question**

```python
d = {}
d[1] = "one"
d[1.0] = "ONE"
d[True] = "TRUE"
print(len(d))
print(d)
```

**A.** `len(d) == 1`, `d == {1: "TRUE"}`. In Python: `1 == 1.0 == True` (all equal as numbers) and `hash(1) == hash(1.0) == hash(True)` — so they're the same key! Python dictionaries use hash + equality to identify keys. The last value `"TRUE"` overwrites all previous values for that key.

## [059. Dictionary Methods (get, keys, values, items, update, pop, setdefault)](../../python-notes/02-data-structures/059-dictionary-methods.md)

**Q1. What is the difference between `d[key]` and `d.get(key)`?**

**A.** `d[key]` raises `KeyError` if the key is missing. `d.get(key)` returns `None` (or your default) and never raises. Use `[]` when the key must exist (a missing key is a bug you want to see), and `get` for optional data such as optional JSON fields or headers.

**Q2. What do `keys()`, `values()`, `items()` return?**

**A.** Dynamic view objects, not lists. They are iterable, support `len` and `in`, and reflect later changes to the dict. `keys()` and `items()` also behave like sets (you can do `d1.keys() & d2.keys()`). Wrap in `list()` if you need a snapshot or indexing.

**Q3. How does `update()` work and what are the other ways to merge dicts?**

**A.** `d.update(other)` modifies `d` in place; same keys are overwritten by `other`. Other ways: `{**a, **b}` (new dict), `a | b` (new dict, Python 3.9+), `a |= b` (in place). Later dict wins on conflicts. All of these are shallow: nested dicts are not merged deeply.

**Q4. What is the difference between `pop`, `popitem` and `del`?**

**A.** `pop(k[, default])` removes key k and returns its value. `popitem()` removes and returns the last inserted `(key, value)` pair (LIFO since 3.7), raising `KeyError` on an empty dict. `del d[k]` removes the key and returns nothing, raising `KeyError` if missing.

**Q5. What does `setdefault` do and when is it useful?**

**A.** `d.setdefault(k, v)` returns `d[k]` if it exists; otherwise sets `d[k] = v` and returns `v`. It is useful for grouping: `d.setdefault(key, []).append(x)`. For heavy grouping, `collections.defaultdict(list)` is cleaner and faster because it does not build a new default every call.

**Q. Tricky interview question**

**Q**: "What is the difference between `d.get(k, f())` and `d.setdefault(k, f())`? When is `f()` called?"

**A.** In BOTH, `f()` is evaluated eagerly, before the method runs, even if the key exists. So an expensive default like `get(k, load_from_db())` runs the DB call every time. The difference: `get` only returns the default and does not store it, while `setdefault` also stores it in the dict. To avoid wasted work use `if k not in d: d[k] = f()`, or `defaultdict(f)` (which calls `f` lazily only for missing keys).

## [060. Dictionary Comprehension](../../python-notes/02-data-structures/060-dictionary-comprehension.md)

**Q1. What is the syntax of a dict comprehension?**

**A.** `{key_expr: value_expr for item in iterable if condition}`. The `if` is optional. You can also use several `for` clauses (nested loops). It returns a new dict; the original data is not modified.

**Q2. How do you invert a dictionary, and what is the risk?**

**A.** `{v: k for k, v in d.items()}`. The risk: values may repeat or be unhashable. If two keys share a value, only the last one survives. Lists as values raise `TypeError: unhashable type`. For repeated values group them: `defaultdict(list)` and append keys.

**Q3. Dict comprehension vs `dict()` + loop: which is better?**

**A.** Comprehension is shorter, usually faster (it avoids repeated method lookups) and shows intent. A normal loop is better when you need `try/except`, many branches, logging or side effects. Never use a comprehension just for side effects.

**Q4. How do you build a dict from two lists?**

**A.** `dict(zip(keys, values))` is the simplest; `{k: v for k, v in zip(keys, values)}` is the comprehension form, useful when you also want to filter or transform. `zip` stops at the shorter list.

**Q5. Is there a scope difference with comprehensions?**

**A.** Yes. A comprehension has its own scope (since Python 3), so the loop variables `k, v` do not leak into the surrounding code. The outermost iterable is evaluated in the enclosing scope. This avoids the old bug where loop variables overwrote outer names.

**Q. Tricky interview question**

**Q**: "What does `{x: y for x in range(2) for y in range(2)}` return?"

**A.** `{0: 1, 1: 1}`. The loops run as nested: for x=0 the pairs (0,0) then (0,1) are stored, the second overwrites the first so `0: 1`; same for x=1 → `1: 1`. Because dict keys are unique, a later pair with the same key replaces the earlier one, so only 2 entries remain, not 4. Always check that your key is unique.

## [061. defaultdict](../../python-notes/02-data-structures/061-defaultdict.md)

**Q1. What is defaultdict and how is it different from dict?**

**A.** `defaultdict` is a dict subclass with a `default_factory`. On `d[missing]`, it calls the factory with no arguments, stores the result under that key and returns it. A normal dict raises `KeyError`. Everything else (ordering, methods, JSON conversion) is the same as dict.

**Q2. How does it work internally?**

**A.** Normal `dict.__getitem__` calls `__missing__(key)` when a key is not found. A normal dict does not define it, so `KeyError` is raised. `defaultdict` defines `__missing__`, which runs `default_factory()`, stores it, and returns it. If `default_factory` is `None`, it raises `KeyError`.

**Q3. Which factories are common?**

**A.** `list` (grouping), `int` (counting, default 0), `float` (sums, 0.0), `set` (unique collection), `dict` (two-level maps), `lambda: value` (custom default), and a recursive function for infinite nesting. Any no-argument callable works.

**Q4. defaultdict vs `dict.setdefault` vs `Counter`?**

**A.** `setdefault(k, [])` creates a new empty list every call even if the key exists (wasted work) and is more verbose. `defaultdict(list)` creates only when needed. For pure counting, `Counter` is better since it has `most_common()` and arithmetic. Use defaultdict for grouping and custom aggregation.

**Q5. Does `d.get(key)` or `key in d` trigger the factory?**

**A.** No. Only `d[key]` does. So you can safely check with `in` or `get`. This is also the usual source of bugs: a read like `if d[key]:` silently inserts the key and grows the dict.

**Q. Tricky interview question**

**Q**: "`d = defaultdict(list)`. After `d['a']` and `d.get('b')`, what does `len(d)` return? Also, does `'c' in d` create 'c'?"

**A.** `len(d)` is `1`. Subscript `d['a']` calls `__missing__` and inserts `'a': []`. `d.get('b')` does not call `__missing__`; it returns `None` and inserts nothing. `'c' in d` is a membership test and also does not create the key; it returns `False`. Only `d[key]` (`__getitem__`) triggers the default factory.

## [062. OrderedDict](../../python-notes/02-data-structures/062-ordereddict.md)

**Q1. Is OrderedDict still useful after Python 3.7?**

**A.** Yes, but for niche cases: `move_to_end`, `popitem(last=False)`, order-sensitive equality, and explicit signalling that order is part of the logic. For simple "keep insertion order", plain `dict` is enough and faster.

**Q2. How would you implement an LRU cache?**

**A.** Use an OrderedDict: on `get`, call `move_to_end(key)`; on `put`, insert/update and `move_to_end`; if `len > capacity`, `popitem(last=False)` to evict the oldest. All operations are O(1). In practice use `functools.lru_cache` for function results.

**Q3. What does `popitem(last=False)` do?**

**A.** It removes and returns the first (oldest) key-value pair. With `last=True` (default) it removes the newest pair. Plain `dict.popitem()` can only remove the newest.

**Q4. How does equality work for OrderedDict?**

**A.** OrderedDict vs OrderedDict: equal only if items and order match. OrderedDict vs plain dict: order is ignored. This asymmetry can surprise you, so be careful when comparing mixed types.

**Q5. Does changing an existing key's value change its position?**

**A.** No. The key keeps its original position. To reposition it, call `move_to_end(key)` or delete and re-insert it. This is the same for plain dict and OrderedDict.

**Q. Tricky interview question**

**Q**: "Plain dicts keep insertion order now. So what is the difference between `dict` and `OrderedDict`?"

**A.** Four differences. (1) `OrderedDict.__eq__` with another OrderedDict is order-sensitive, plain dict equality is not. (2) `OrderedDict` has `move_to_end()` and `popitem(last=False)`, which plain dict lacks (`dict.popitem()` is LIFO only). (3) OrderedDict is designed for frequent reordering (linked list inside), so it is good for LRU caches. (4) Plain dict uses less memory and is faster for normal use. So use OrderedDict only when you need reordering or order-aware equality.

## [063. Counter](../../python-notes/02-data-structures/063-counter.md)

**Q1. What is Counter and what does it return for a missing key?**

**A.** Counter is a dict subclass for counting hashable objects. For a missing key, it returns `0` instead of raising `KeyError` (but it does not insert the key). It can be created from an iterable, a mapping or keyword arguments.

**Q2. How do you find the k most frequent elements?**

**A.** `Counter(nums).most_common(k)` gives `(item, count)` pairs. For just the items: `[x for x, _ in Counter(nums).most_common(k)]`. This is a classic interview problem ("Top K Frequent Elements") solved in 2 lines in Python.

**Q3. What is the difference between `update` in Counter and in dict?**

**A.** `dict.update` replaces values for existing keys. `Counter.update` ADDS the counts. `Counter.subtract` reduces counts and allows zero and negative results. Use `c[key] = n` to set an exact value.

**Q4. What do `+`, `-`, `&`, `|` do on Counters?**

**A.** `+` adds counts; `-` subtracts and keeps only positive results; `&` keeps the minimum count of each item (intersection); `|` keeps the maximum (union). These operations drop zero and negative counts from the result.

**Q5. Counter vs defaultdict(int)?**

**A.** Both count. Counter accepts an iterable in its constructor, has `most_common`, `elements`, `total` and arithmetic, and returns 0 for missing keys without inserting them. `defaultdict(int)` inserts the key on read and has no helpers, but is more general for custom aggregation. For pure counting use Counter.

**Q. Tricky interview question**

**Q**: "`Counter('aabb').most_common()` returns `[('a', 2), ('b', 2)]`. How are ties ordered, and what is the time complexity of `most_common(k)`?"

**A.** For equal counts, items keep the order in which they were first inserted (Python 3.7+), because `most_common` uses a stable sort / `heapq.nlargest`. Complexity: `most_common()` with no argument sorts all `n` unique items: O(n log n). `most_common(k)` uses `heapq.nlargest`, which is about O(n log k), so asking for a small top-k is cheaper. Counting itself is O(N) for N items.

## [064. ChainMap](../../python-notes/02-data-structures/064-chainmap.md)

**Q1. What is ChainMap and why not just merge dicts?**

**A.** ChainMap links dicts into a single view with lookups going layer by layer. Merging with `{**a, **b}` makes a copy, which is O(n), loses layer info, and goes stale if sources change. ChainMap is O(1) to create, live, and keeps the originals intact.

**Q2. How do reads and writes differ in ChainMap?**

**A.** Reads search all maps in order and return the first match. Writes, deletes, `pop`, and `update` affect only the first map. This is intentional: lower layers (defaults) stay read-only in effect.

**Q3. What is the time complexity of lookup?**

**A.** O(m) where m is the number of layers, since it tries each dict in order (each lookup in a dict is O(1)). With a handful of layers this is fine. Iteration and `len` build a merged view of keys, so they cost O(total keys).

**Q4. What are `new_child()` and `parents` used for?**

**A.** `new_child(m)` returns a new ChainMap with `m` (or a fresh `{}`) as the new first layer: perfect to simulate a nested scope. `parents` returns a ChainMap of everything except the first layer, simulating "leave the scope".

**Q5. What happens with iteration order and duplicates?**

**A.** Iteration yields each key once. Order is from the LAST map to the first (due to how it merges), so do not rely on it. When you need a stable plain dict, convert with `dict(cm)`, where the first layer's value wins for duplicate keys.

**Q. Tricky interview question**

**Q**: "`a = {'x': 1}; b = {'x': 2}; cm = ChainMap(a, b); cm['x'] = 5; del cm['x']; print(cm['x'])` — what is printed?"

**A.** `2`. The write `cm['x'] = 5` changes only `a` (the first map). `del cm['x']` removes `x` from `a` (first map only). After that, `a` is empty, so lookup falls through to `b`, where `x` is `2`. So deleting the top value "reveals" the lower layer's value. That is the shadowing behaviour of layered scopes.

## [065. Set — Complete Guide](../../python-notes/02-data-structures/065-set-complete.md)

**Q1. What is the time complexity of set operations?**

**A.** Add, remove, `in`: O(1) average (hash table). Set union `|`: O(len(s1) + len(s2)). Intersection `&`: O(min(len(s1), len(s2))). Difference `-`: O(len(s1)). Iteration: O(n). Worst case for add/remove/in: O(n) (hash collisions — extremely rare in practice).

**Q2. When should you use a set vs a list?**

**A.** Use a set when: (1) you need O(1) membership testing (`in` operator), (2) you need unique elements automatically, (3) you need set operations (union/intersection/difference). Use a list when: (1) order matters, (2) duplicates are valid, (3) you need index access, (4) elements must be unhashable (lists, dicts). Rule of thumb: "Do I need uniqueness or fast lookup?" → set. "Do I need sequence?" → list.

**Q3. What is a frozenset and what are its use cases?**

**A.** `frozenset` is an immutable version of `set` — same operations (|, &, -, ^, `in`) but cannot add/remove elements. Use cases: (1) dict key (mutable set can't be a key), (2) element of another set, (3) when you want set operations on data that shouldn't change, (4) passing sets to functions that shouldn't modify them. `frozenset(["tag1", "tag2"])` is how you store "sets as data."

**Q4. How do you find the intersection of multiple sets?**

**A.** `set.intersection(*others)` or `s1 & s2 & s3`. For a list of sets: `sets = [{1,2,3},{2,3,4},{3,4,5}]; result = sets[0].intersection(*sets[1:])` → `{3}`. Or: `from functools import reduce; import operator; reduce(operator.and_, sets)` → `{3}`.

**Q5. What is the difference between `remove()` and `discard()` for sets?**

**A.** `remove(elem)`: removes the element, raises `KeyError` if not present. `discard(elem)`: removes the element, does NOTHING if not present (no error). Use `discard()` when unsure if element exists — avoids try/except. Use `remove()` when the element MUST be present (its absence is a bug you want to catch).

**Q. Tricky interview question**

```python
a = {1, 2, 3}
b = a
b.add(4)
print(a)
```

**A.** `{1, 2, 3, 4}` — same object reference as lists and dicts. `b = a` doesn't copy. Use `b = a.copy()` for independent copy.

Also: `a = {True, 1, 1.0}` → `{True}`. Why? `True == 1 == 1.0` and `hash(True) == hash(1) == hash(1.0)` — they're all the same key. First one in wins (True was first).

## [066. Set Methods (add, remove, discard, union, intersection, difference)](../../python-notes/02-data-structures/066-set-methods.md)

**Q1. What is the difference between `remove()`, `discard()` and `pop()`?**

**A.** `remove(x)` deletes x and raises `KeyError` if it is absent. `discard(x)` deletes x if present and does nothing otherwise. `pop()` removes and returns an arbitrary element, raising `KeyError` on an empty set. Use `discard` when absence is fine, `remove` when absence is a bug.

**Q2. What is the time complexity of set operations?**

**A.** `add`, `remove`, `discard` and `in` are O(1) on average (hash table). `union`, `intersection`, `difference` are O(len(a) + len(b)) (intersection is O(min) in practice). Compare with a list where `in` is O(n), which is why converting a list to a set for repeated lookups is a standard optimization.

**Q3. Operator vs method form: which should I use?**

**A.** Operators (`| & - ^`) need both sides to be sets. Methods (`union`, `intersection`...) accept any iterable, e.g. a list or a generator, and can take several arguments. In-place versions: `update`, `intersection_update`, `difference_update`, `symmetric_difference_update` (or `|= &= -= ^=`).

**Q4. How do you remove duplicates from a list and keep order?**

**A.** `list(dict.fromkeys(items))` is the shortest (dicts keep insertion order). Or loop with a `seen` set as in the advanced example. `list(set(items))` removes duplicates but the order is arbitrary.

**Q5. How does a set check if two lists share an element fast?**

**A.** Convert one to a set and test the other: `not set(a).isdisjoint(b)` is O(len(a) + len(b)). The nested loop version is O(n*m). `isdisjoint` stops as soon as it finds a common element.

**Q. Tricky interview question**

**Q**: "What is the difference between `a.union(b)` and `a.update(b)`, and what is `{1,2,3} - {2}` vs `{1,2,3}.remove(2)`?"

**A.** `union` returns a NEW set and leaves `a` unchanged; `update` changes `a` in place and returns `None`. Same pattern: `a - b` / `difference` returns a new set, `difference_update` mutates. `{1,2,3} - {2}` creates a new set `{1, 3}` and the original stays `{1, 2, 3}`, while `.remove(2)` changes the original and returns `None`. A common bug is `a = a.update(b)`, which sets `a` to `None`.

## [067. Set Comprehension](../../python-notes/02-data-structures/067-set-comprehension.md)

**Q1. What is the syntax difference between list, set and dict comprehension?**

**A.** List: `[x for x in it]`. Set: `{x for x in it}` (curly braces, single expression). Dict: `{k: v for ...}` (curly braces with a colon). Tuple parentheses `(x for x in it)` make a generator, not a tuple.

**Q2. Set comprehension vs `set(list_comp)`?**

**A.** Same result. `{...}` is one pass and avoids creating an intermediate list, so it is slightly faster and uses less memory. `set(x for x in ...)` with a generator is almost the same. Prefer the set comprehension for clarity.

**Q3. Can a set comprehension have conditions and nested loops?**

**A.** Yes: `{(x, y) for x in a for y in b if x != y}`. Items must be hashable. For readability, keep it to one or two clauses; use a normal loop for complex logic.

**Q4. Why does the order differ between runs?**

**A.** Sets are hash tables; positions depend on hash values. Strings use randomized hashing per process (PYTHONHASHSEED), so the iteration order of a string set can differ between runs. Ints are stable, but order is still not guaranteed. Use `sorted()` for deterministic output.

**Q5. How would you find unique items that appear in two lists using comprehension?**

**A.** `{x for x in a if x in set_b}` where `set_b = set(b)` for O(1) checks. Or simply `set(a) & set(b)`. Always convert the lookup list to a set first, otherwise `x in list_b` makes it O(n*m).

**Q. Tricky interview question**

**Q**: "What does `{i % 3 for i in range(10)}` contain, and how many times is the expression evaluated?"

**A.** It contains `{0, 1, 2}`. The expression `i % 3` is evaluated 10 times, once for every `i`, even though only 3 unique results are kept. The set only removes duplicates AFTER evaluation, so an expensive expression (like a database call) is not skipped for repeated inputs. To avoid repeated work, de-duplicate the inputs first: `{f(x) for x in set(data)}`.

## [068. frozenset](../../python-notes/02-data-structures/068-frozenset.md)

**Q1. What is the difference between set and frozenset?**

**A.** Both store unique unordered items with O(1) membership. `set` is mutable (add/remove) and unhashable. `frozenset` is immutable and hashable, so it can be a dict key or a set element. Both support union, intersection, difference.

**Q2. Why can't a set contain another set?**

**A.** Set elements must be hashable. A `set` is mutable, so its hash could change; Python refuses (`unhashable type: 'set'`). Use `frozenset` for the inner sets.

**Q3. What type does `frozenset | set` return?**

**A.** The type of the left operand. `frozenset({1}) | {2}` -> `frozenset`; `{2} | frozenset({1})` -> `set`.

**Q4. Is frozenset ordered? How is its hash computed?**

**A.** No, it is unordered. Its hash is order-independent (computed from the hashes of elements using a commutative mix), so `frozenset({1,2})` and `frozenset({2,1})` have equal hashes.

**Q5. When would you use frozenset in a backend?**

**A.** Constant permission/scope lists, cache keys for filter combinations (`lru_cache` needs hashable args), graph-search visited states, and dict keys for "unordered pairs" like `frozenset({user_a, user_b})`.

**Q. Tricky interview question**

```python
a = {1, 2}
b = frozenset({1, 2})
print(a == b)
print(type(a | b), type(b | a))
d = {a: 1}
```

**A.** `a == b` is `True` (set and frozenset compare by value). `a | b` returns the type of the LEFT operand: `set`; `b | a` returns `frozenset`. So output is `True <class 'set'> <class 'frozenset'>`. The last line raises `TypeError: unhashable type: 'set'` because `a` is a plain set. Equal value does not make a plain set hashable.

## [069. String — Complete Guide](../../python-notes/02-data-structures/069-string-complete-guide.md)

**Q1. Are Python strings mutable?**

**A.** No. `s[0] = "x"` raises `TypeError`. Methods like `replace`, `upper` return new strings. This allows hashing, interning, and thread safety.

**Q2. What is the difference between `str` and `bytes`?**

**A.** `str` is text (Unicode code points); `bytes` is raw 8-bit data. Convert with `encode()` (str -> bytes) and `decode()` (bytes -> str). Always specify encoding, usually UTF-8.

**Q3. Why is `"".join(list)` faster than `+=` in a loop?**

**A.** `join` computes the total size once and copies each piece once: O(n). Repeated `+=` can copy the growing string every iteration: O(n^2) in the worst case (CPython sometimes optimizes it, but do not rely on that).

**Q4. What is the difference between `lower()` and `casefold()`?**

**A.** `casefold()` is more aggressive and meant for caseless comparison across languages (`"ß"` -> `"ss"`). Use it to compare user input; `lower()` for display.

**Q5. How do you reverse a string?**

**A.** `s[::-1]` (slice with step -1). For grapheme-correct reversal of combined characters you need a library, because combining marks are separate code points.

**Q. Tricky interview question**

```python
a = "hello"
b = "hello"
c = "hel" + "lo"
d = "".join(["hel", "lo"])
print(a is b, a is c, a is d, a == d)
```

**A.** Typically `True True False True`. Identical literals are interned/shared (`a is b`). `"hel" + "lo"` is folded at compile time into `"hello"`, so also the same object. `join` builds the string at runtime, so it is a different object (`is` False) but equal in value. Lesson: use `==` for strings, never `is`. (The `is` results are a CPython implementation detail.)

## [070. String Methods (split, join, strip, replace, find, format, encode)](../../python-notes/02-data-structures/070-string-methods.md)

**Q1. Difference between `find()` and `index()`?**

**A.** Both return the first match position. If not found, `find` returns -1, `index` raises `ValueError`. Use `find` when absence is normal, `index` when absence is a bug.

**Q2. Difference between `split()` and `partition()`?**

**A.** `split` returns a list of all parts. `partition(sep)` splits only at the first separator and always returns a 3-tuple `(before, sep, after)`; if not found it returns `(s, "", "")`. `partition` is safer for `key=value` parsing.

**Q3. How do you check whether a string is a number?**

**A.** `isdigit()` only handles non-negative digit characters (`"-5".isdigit()` is False, `"²".isdigit()` is True). The robust way is try/except: `float(s)` or `int(s)`.

**Q4. What does `strip()` do with arguments?**

**A.** It removes any characters in the given set from both ends, not a substring. `"xxhixx".strip("x")` -> `hi`. Use `removeprefix` / `removesuffix` for exact text.

**Q5. Why must you `encode()` before hashing or sending over sockets?**

**A.** Hash functions (hashlib, hmac) and sockets work with `bytes`, not `str`. `hashlib.sha256("hi".encode()).hexdigest()` is the correct pattern.

**Q. Tricky interview question**

```python
s = "banana"
print(s.replace("a", "o", 2))
print(s.find("na"), s.rfind("na"), s.count("ana"))
print("a,b,,c".split(","))
print("  x ".split(" "))
```

**A.**

```
bonona
2 4 1
['a', 'b', '', 'c']
['', '', 'x', '']
```
`replace(old, new, 2)` replaces only the first 2. `find` gives the first index (2), `rfind` the last (4). `count("ana")` counts NON-overlapping matches: "banana" has "ana" at 1 and 3 (overlap), so only 1. `split(",")` keeps empty strings; `split(" ")` on `"  x "` yields empties at the edges.

## [071. f-strings — Complete Guide](../../python-notes/02-data-structures/071-f-strings.md)

**Q1. Why are f-strings faster than `.format()` and `%`?**

**A.** The expression parts are compiled into bytecode and joined with a single BUILD_STRING; there is no runtime parsing of a format string or method call overhead.

**Q2. Are f-strings evaluated lazily?**

**A.** No. They are evaluated immediately where they appear. For templates evaluated later, use `str.format` or `string.Template`.

**Q3. How do you print a literal `{`?**

**A.** Double it: `f"{{"` prints `{`.

**Q4. What does `f"{x=}"` do?**

**A.** Prints the expression text, `=`, and the repr of the value: `x=25`. Great for quick debugging (3.8+).

**Q5. Should you use f-strings in logging calls?**

**A.** Prefer `logger.info("user=%s", uid)`. The f-string is built even if the log level is disabled; lazy `%s` formatting skips the work. For structured logging, pass `extra=`.

**Q. Tricky interview question**

```python
x = 10
s = f"{x}"
x = 20
print(s)

funcs = [lambda: f"{i}" for i in range(3)]
print([f() for f in funcs])

width = 6
print(f"{'ab':>{width}}|")
```

**A.** `10` — an f-string is evaluated immediately, producing a plain string; later changes to `x` do not affect it. The lambdas give `['2', '2', '2']` because they look up `i` lazily at call time (late binding), and after the loop `i == 2`. Third prints `    ab|` (width from nested `{width}`).

## [072. String Formatting](../../python-notes/02-data-structures/072-string-formatting.md)

**Q1. Which formatting method is best and why?**

**A.** f-strings (3.6+). They are the most readable, evaluate expressions inline, and are the fastest because they compile to simple string-building bytecode. Use `.format()` when the template is stored separately (config, i18n) and filled later. Use `%` mostly in `logging` calls (lazy formatting) and when reading legacy code.

**Q2. How do you format a float to 2 decimals with thousand separators?**

**A.** `f"{x:,.2f}"`. In `,.2f`: `,` adds separators, `.2` sets two decimal places, `f` means fixed-point. For Indian grouping (12,34,567) the standard format spec does not support it; use `locale` or the `babel` library.

**Q3. What is the format spec mini-language order?**

**A.** `[[fill]align][sign][#][0][width][grouping][.precision][type]`. Example `*^+12,.2f`: fill `*`, align center, sign always, width 12, comma grouping, 2 decimals, fixed type. Dates use their own spec (`%Y-%m-%d`) through `datetime.__format__`.

**Q4. What is `!r` and `{x=}` in an f-string?**

**A.** `!r` applies `repr()` instead of `str()`, great for debugging because it shows quotes and escape sequences. `{x=}` (3.8+) prints both the expression text and its repr, like `x=5`, which is a quick debugging aid. `!s` and `!a` are the `str` and `ascii` conversions.

**Q5. Why use `logger.info("x=%s", x)` instead of an f-string in logging?**

**A.** With `%s` arguments, logging builds the message only if the record passes the level filter, so disabled log levels cost almost nothing. An f-string is built always, even if INFO is disabled. It also lets log systems group messages by template. In production hot paths this matters.

**Q. Tricky interview question**

**Q**: "What does `f'{0.1 + 0.2 == 0.3}'` print, and what do `f'{2.5:.0f}'` and `f'{3.5:.0f}'` print?"

**A.** The first prints `False`, because `0.1 + 0.2` is `0.30000000000000004` in binary floating point. The next two print `2` and `4`: format rounding uses round-half-to-even ("banker's rounding") on the exact binary value, so `2.5` goes to `2` and `3.5` goes to `4`. That surprises people expecting `3`. For money use `Decimal` with an explicit rounding mode such as `ROUND_HALF_UP`.

## [073. String Slicing](../../python-notes/02-data-structures/073-string-slicing.md)

**Q1. What does `s[::-1]` do and how does it work?**

**A.** It returns the reversed string. `start` and `stop` are omitted, `step=-1` means walk from the last character to the first. When step is negative the defaults flip: start becomes the last index, stop becomes "before the first". Time complexity O(n), it creates a new string.

**Q2. Does slicing copy the data? Does it change the original?**

**A.** Slicing a str, tuple, or list creates a NEW object (a shallow copy for lists). The original is never changed. For `bytes`, use `memoryview` if you want a zero-copy slice. Because strings are immutable, you can never modify a string via slice assignment.

**Q3. Why does `s[100]` raise an error but `s[100:200]` does not?**

**A.** Single indexing needs one exact valid position, so invalid means IndexError. A slice is a range request; Python clips the range to valid bounds, so an out-of-range slice just gives an empty result. This is by design to make slicing code safe.

**Q4. What is the difference between `s[:]` and `s`?**

**A.** For strings (immutable) CPython may return the same object, so `s[:] is s` is usually True. For lists, `l[:]` creates a shallow copy, so `l[:] is l` is False. That is why `l[:]` is a common idiom to copy a list.

**Q5. What is a `slice` object?**

**A.** `slice(start, stop, step)` is a built-in object. `s[1:4]` is internally `s.__getitem__(slice(1, 4, None))`. You can store it in a variable and reuse it, e.g. for fixed-width file parsing: `NAME = slice(0, 10)`. `slice.indices(length)` gives the resolved bounds.

**Q. Tricky interview question**

```python
# What will this output?
s = "abcdef"
print(s[::-2])
print(s[-1:-4:-1])
print(s[10])
```

**A.** `s[::-2]` starts from the end and jumps 2 backwards: `fdb`. `s[-1:-4:-1]` goes from index -1 down to (not including) -4: `fed`. `s[10]` is a single-index access, NOT a slice, so it raises `IndexError: string index out of range`. Slices never raise IndexError, plain indexing does. (The first two lines print before the error.)

## [074. Multiline Strings](../../python-notes/02-data-structures/074-multiline-strings.md)

**Q1. How do you remove the leading newline in a triple-quoted string?**

**A.** Put a backslash right after the opening quotes (`"""\`), or call `.strip()` / `.lstrip("\n")`. The backslash-newline is a line continuation inside the literal, so no `\n` is stored.

**Q2. What is the difference between a docstring and a comment?**

**A.** A comment (`#`) is ignored by the interpreter. A docstring is a string literal that is the first statement in a module/class/function; Python stores it in `__doc__`. Tools like `help()`, Sphinx and FastAPI's Swagger read it at runtime.

**Q3. What does a raw string do?**

**A.** Prefix `r` stops Python from processing escape sequences, so `r"\n"` is two characters: backslash and n. Used for regex patterns and Windows paths. A raw string cannot end with an odd number of backslashes.

**Q4. How do you keep long text indented in code but without indentation in the value?**

**A.** Use `textwrap.dedent(text)`, which removes the common leading whitespace from all lines. With f-strings, be careful: dedent runs after the substitution, so inserted values with newlines can break the common indent.

**Q5. Can you use triple quotes inside f-strings, and what about `{}`?**

**A.** Yes, `f"""..."""` works. Literal braces must be doubled: `{{` and `}}`. Since Python 3.12 you can also reuse the same quote type and use backslashes inside the `{}` expression part.

**Q. Tricky interview question**

```python
# What will this output?
a = """
"""
b = """\
"""
print(len(a), len(b))
x = ("ab"
     "cd"
     , "ef")
print(x)
```

**A.** `1 0` — `a` contains exactly one newline character, `b` has a backslash right after the quotes which cancels the newline, so it is empty. Second print: `('abcd', 'ef')`. Adjacent string literals are joined at compile time, and the comma makes a tuple. A forgotten comma between list items silently joins strings — a famous bug.

## [075. bytes + bytearray](../../python-notes/02-data-structures/075-bytes-bytearray.md)

**Q1. What is the difference between `bytes` and `bytearray`?**

**A.** `bytes` is immutable and hashable, safe to use as a dict key or to share. `bytearray` is mutable (append, slice assignment, in-place edit) and not hashable. Use `bytes` for fixed data, `bytearray` for buffers you build up or modify.

**Q2. What is the difference between `str` and `bytes`?**

**A.** `str` is a sequence of Unicode characters (text). `bytes` is a sequence of integers 0-255 (binary). They are never implicitly converted. Convert with `str.encode(encoding)` and `bytes.decode(encoding)`. Always specify `utf-8` explicitly.

**Q3. What happens if you decode with the wrong encoding?**

**A.** You get `UnicodeDecodeError` or garbled text (mojibake). Handle it with `errors="replace"` / `errors="ignore"` only when losing data is acceptable. For binary files (images, PDFs) never decode at all.

**Q4. Why does `hmac.compare_digest` exist? Why not `==`?**

**A.** `==` stops at the first different byte, so response time leaks how many bytes matched — an attacker can guess a signature byte by byte (timing attack). `compare_digest` always takes the same time.

**Q5. What is `memoryview`?**

**A.** A zero-copy window over a bytes-like object. Slicing `bytes` copies data; slicing a `memoryview` does not. Useful for large buffers, socket I/O and parsing binary protocols. Writing is possible only if the source is mutable (like `bytearray`).

**Q. Tricky interview question**

```python
# What will this output?
b = b"abc"
print(b[0], b[0:1])
print(len("é"), len("é".encode("utf-8")))
print(bytes(3) == b"\x00\x00\x00", bytes([3]))
```

**A.** `97 b'a'` — indexing bytes gives an INT, slicing gives bytes (differs from str, where both give str). Second line: `1 2` — one character takes two bytes in UTF-8. Third: `True b'\x03'` — `bytes(3)` means "3 zero bytes", but `bytes([3])` means "one byte with value 3". Same-looking call, very different meaning.

## [076. Array Module](../../python-notes/02-data-structures/076-array-module.md)

**Q1. What is the difference between `list` and `array.array`?**

**A.** A list holds pointers to any Python objects (mixed types, flexible, more memory). An array holds raw numbers of one type code (compact, fixed type, faster to dump to binary). Lists are the default; use arrays when you have large amounts of plain numeric data and memory matters.

**Q2. Array vs NumPy array — when to choose which?**

**A.** `array.array` is built in, light, good for storage and binary I/O, but has no vector math (no `a + b` element-wise, no matrix ops). NumPy gives fast vectorized math, multi-dimensions, and a huge ecosystem, but is an external dependency. For math or ML use NumPy; for simple compact storage use `array`.

**Q3. What does a type code mean? Name a few.**

**A.** A one-letter code for the C type: `"b"` signed char (1 byte), `"B"` unsigned char, `"h"` short (2), `"i"` int (usually 4), `"l"` long, `"q"` long long (8), `"f"` float (4), `"d"` double (8). `itemsize` tells the byte size on your machine.

**Q4. Does an array save memory for 3 items?**

**A.** Not much; the array object has fixed overhead. The savings show up with large counts, since each item costs only `itemsize` bytes versus around 36 bytes (pointer plus int object) in a list.

**Q5. How do you save an array to disk and read it back?**

**A.** `arr.tofile(f)` writes raw bytes to a binary file; `arr.fromfile(f, n)` reads `n` items. Or use `tobytes()` / `frombytes()`. Be careful about endianness if files move between machines (`arr.byteswap()` swaps byte order).

**Q. Tricky interview question**

```python
# What will this output?
from array import array
a = array("i", [1, 2, 3])
b = a[:]
b[0] = 99
print(a, b)
print(array("i", [1, 2]) == [1, 2])
print(array("i", [1, 2]) == array("l", [1, 2]))
```

**A.** `array('i', [1, 2, 3]) array('i', [99, 2, 3])` — slicing an array makes a new independent array. Second line is `False`: an array never equals a list even with the same numbers. Third line is `True`: arrays compare by their values, not by type code, so `"i"` and `"l"` arrays with equal numbers are equal.

## [077. heapq Module](../../python-notes/02-data-structures/077-heapq-module.md)

**Q1. What is the time complexity of heap operations?**

**A.** `heappush` O(log n), `heappop` O(log n), peek `h[0]` O(1), `heapify` O(n), `nlargest(k)` O(n log k). Building by pushing n items one by one is O(n log n), so prefer `heapify` for existing data.

**Q2. How do you make a max-heap with `heapq`?**

**A.** `heapq` is min-heap only. Store negated values (`-x`) and negate again on pop. For objects, store tuples like `(-score, item)`, or give the class a reversed `__lt__`.

**Q3. How do you find the K largest elements in a huge stream?**

**A.** Keep a MIN-heap of size K. For each number, if it is larger than `heap[0]`, replace the root. Memory is O(K) and time is O(n log K). The root is always the K-th largest so far. This is the classic "Top K frequent / largest" interview answer.

**Q4. What is the difference between `heapq.nlargest(k, data)` and `sorted(data)[-k:]`?**

**A.** `nlargest` is O(n log k) and uses O(k) memory, better when k is small. Sorting is O(n log n). If k is close to n, `sorted` is simpler and about as fast. For k = 1 use `max()`.

**Q5. How is `heapq` different from `queue.PriorityQueue`?**

**A.** `heapq` is a set of functions on a list: no locking, very fast, single-threaded. `queue.PriorityQueue` wraps heapq with thread-safe locks (use with threads). `asyncio.PriorityQueue` is for coroutines. All three are min-first.

**Q. Tricky interview question**

```python
# What will this output?
import heapq
h = [3, 1, 2]
heapq.heappush(h, 0)
print(h)
print(heapq.nlargest(2, [1, 5, 3]))
print(heapq.heappop([5, 1, 3]))
```

**A.** The first line is `[0, 3, 2, 1]`. The list `[3, 1, 2]` was never heapified, so `heappush` just adds 0 at the end and sifts it up: the parent of index 3 is index 1 (value 1), so 0 swaps with 1; then the parent at index 0 (value 3) swaps with 0. The rest was never fixed, so the result is NOT a valid heap (3 sits above its child 1). Second line: `[5, 3]`. Third line: `5` — `heappop` assumes the list is already a heap, it returns the first item (5), not the smallest. Always call `heapify` first on existing data.

## [078. bisect Module](../../python-notes/02-data-structures/078-bisect-module.md)

**Q1. What is the difference between `bisect_left` and `bisect_right`?**

**A.** Both give the insertion point for sorted order. With duplicates, `bisect_left` returns the position BEFORE equal items and `bisect_right` (same as `bisect`) returns the position AFTER them. For a value not in the list they return the same index.

**Q2. What is the time complexity of `bisect` and `insort`?**

**A.** `bisect_*` is O(log n). `insort` is O(log n) to find the spot but O(n) to insert because the list shifts elements. Overall `insort` is O(n). A balanced tree or `sortedcontainers.SortedList` gives O(log n) inserts.

**Q3. How do you check if a value exists using `bisect`?**

**A.** `i = bisect_left(a, x)`; the value exists if `i < len(a) and a[i] == x`. This is O(log n), versus `x in a` which is O(n) for lists.

**Q4. How do you use `bisect` with objects or tuples?**

**A.** From Python 3.10, pass `key=`: `bisect_left(records, 30, key=lambda r: r[1])` (the key is applied to list items, not the search value). In older versions keep a parallel list of keys and search that.

**Q5. Why use `bisect` for grade or tax slabs?**

**A.** Put the boundaries in a sorted list and the results in a parallel list (one longer). `results[bisect_right(bounds, value)]` replaces a long if/elif chain, is easy to change (data not code) and runs in O(log n).

**Q. Tricky interview question**

```python
# What will this output?
import bisect
a = [1, 2, 2, 2, 3]
print(bisect.bisect_left(a, 2), bisect.bisect_right(a, 2))
print(bisect.bisect_right(a, 2) - bisect.bisect_left(a, 2))
print(bisect.bisect([1, 3], 3))
```

**A.** `1 4`, then `3`, then `2`. `bisect_left` returns the first spot where 2 can go (index 1), `bisect_right` the spot after the last 2 (index 4). The difference is how many times 2 appears (3). `bisect` is an alias of `bisect_right`, so for an existing 3 in `[1, 3]` it returns 2 (after the 3), not 1.

## [079. collections Module — Complete Guide](../../python-notes/02-data-structures/079-collections-module.md)

**Q1. What is the time complexity of `deque` operations vs `list`?**

**A.** `deque`: append/pop from right O(1), appendleft/popleft O(1), middle access O(n). `list`: append/pop from right O(1), insert/pop from left O(n) (shifts all), index access O(1). Use `deque` when you need: FIFO queue (BFS), sliding window, bounded buffer. Use `list` when you need: index access, sorting, slicing. Rule: "queue behavior" → deque; "array behavior" → list.

**Q2. How does `namedtuple` compare to `dataclass`?**

**A.** `namedtuple`: immutable (like tuple), hashable, accessible by index AND name, very memory efficient, no methods. `dataclass`: mutable by default (use `frozen=True` for immutable), not hashable by default, can have methods, supports type hints with defaults natively, `__post_init__` for validation. Use `namedtuple` for: simple data containers with no logic, when you need tuple unpacking or indexing. Use `dataclass` for: data with methods, validation, default factories. In Python 3.7+: prefer `dataclass` for new code — more features.

**Q3. What are the use cases for `OrderedDict` in Python 3.7+?**

**A.** Since Python 3.7+ dicts maintain insertion order, `OrderedDict` is rarely needed for just ordering. Still valuable for: (1) `move_to_end(key, last=True/False)` — move any key to front/end in O(1). Critical for LRU cache. (2) `popitem(last=False)` — remove first (oldest) item in O(1). (3) Equality with order: `OrderedDict([('a',1),('b',2)]) != OrderedDict([('b',2),('a',1)])` but regular dicts compare equal. Use `OrderedDict` when you need `move_to_end()` — mainly for LRU cache implementation.

**Q4. How does `Counter.most_common()` work and what is its time complexity?**

**A.** `counter.most_common(n)` returns the n most common elements as `[(element, count), ...]` sorted by count descending. Time: O(n log k) where k is number of unique elements (uses `heapq.nlargest`). `most_common()` with no argument returns ALL elements sorted: O(k log k). For "find top 3 words in document": `Counter(words.split()).most_common(3)`. `most_common` uses a heap — much faster than sorting when n << k (only need top 3 out of 10000 words).

**Q5. What is `Counter.elements()` and `Counter.subtract()`?**

**A.** `counter.elements()` yields each element repeated by its count: `Counter({'a': 3, 'b': 1}).elements()` → `['a', 'a', 'a', 'b']`. Useful for: reconstructing the original sequence, creating test data, dealing cards (`Counter({'A':4,'K':4,...}).elements()`). `counter.subtract(iterable_or_counter)` subtracts counts in-place (unlike `-` which drops negatives): `c = Counter(a=4, b=2); c.subtract(a=1, b=3)` → `Counter({'a': 3, 'b': -1})`. Negative counts allowed with `subtract`, not with `-`.

**Q. Tricky interview question**

**Q**: When would you use `Counter` vs `defaultdict(int)` for counting?

**A.** Both count. `Counter` has extras: `.most_common(n)`, arithmetic (`c1 + c2`, `c1 - c2`), returns `0` for missing keys (not error), and `update()` to add more counts. `defaultdict(int)` is simpler — just a dict that creates `0` for missing keys. Use `Counter` when: you need most common items, want to add/subtract counts, or want set operations. Use `defaultdict(int)` when: you just need counting without the extras — slightly simpler to reason about.

## [080. Choosing Right Data Structure](../../python-notes/02-data-structures/080-choosing-right-data-structure.md)

**Q1. Give the time complexity of `in` for list, set, dict, deque.**

**A.** list O(n), deque O(n), set O(1) average, dict O(1) average (on keys). Hash-based structures need hashable items, and worst case O(n) happens only with many hash collisions.

**Q2. When do you use a tuple instead of a list?**

**A.** When the data is a fixed record that must not change (coordinates, a DB row, function return of several values), or when you need a hashable value (dict key, set member). Tuples are also slightly smaller and faster to create. Lists are for collections that grow and change.

**Q3. Which structure for a queue and which for a stack?**

**A.** Queue (FIFO): `collections.deque` with `append` and `popleft`, both O(1). Stack (LIFO): a plain `list` with `append` and `pop` is fine (O(1) at the end). Never use `list.pop(0)` for queues. For threads use `queue.Queue`.

**Q4. How do you get the top 3 highest salaries from 1 million records?**

**A.** `heapq.nlargest(3, salaries)` — O(n log 3) and tiny memory. Sorting everything is O(n log n) and wastes memory. For the single largest use `max()`.

**Q5. A list vs array vs NumPy array for 10 million floats?**

**A.** A list stores 10 million pointers and float objects (hundreds of MB). `array("d")` stores 80 MB of raw doubles. NumPy also stores 80 MB and adds fast vector math. For analysis or ML use NumPy; for simple compact storage use `array`.

**Q. Tricky interview question**

```python
# What will this output?
d = {}
d[1] = "int"
d[1.0] = "float"
d[True] = "bool"
print(d, len(d))
s = {[1, 2]}
```

**A.** `{1: 'bool'} 1` — `1`, `1.0` and `True` are equal and have the same hash, so they are the SAME key; the key stays `1` (first inserted) while the value is overwritten by the last assignment. The last line raises `TypeError: unhashable type: 'list'` because lists are mutable and cannot be set members or dict keys; use a tuple `(1, 2)` instead.
