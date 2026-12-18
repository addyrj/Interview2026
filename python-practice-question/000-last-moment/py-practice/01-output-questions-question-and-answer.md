# Output Questions Q&A

## Important scenario Q&A

**Q. A generator expression gives different results when printed twice. What does the output demonstrate?**

**A.** The first pass consumes the iterator and the second has no remaining values. Materialize it once or return a fresh iterator when repeatability is required.

## [Q001. Mutable Default Argument Output](../../py-practice/01-output-questions/001-mutable-default-argument-output.md)

**Q.**

What will the following code print?

```python
def add_item(item, bucket=[]):
    bucket.append(item)
    return bucket

print(add_item(1))
print(add_item(2))
print(add_item(3, []))
print(add_item(4))
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
# Step 1: `def` executes -> the default [] is created once and stored on the function object
def add_item(item, bucket=[]):          # bucket's default list lives in add_item.__defaults__
    bucket.append(item)                 # mutates the SAME shared list when bucket is not passed
    return bucket                       # returns the shared list itself (not a copy)

# ============================================
# TEST CASES
# ============================================
print(add_item(1))                      # Expected: [1]         (shared list: [1])
print(add_item(2))                      # Expected: [1, 2]      (same shared list, now [1, 2])
print(add_item(3, []))                  # Expected: [3]         (caller passed a fresh list, shared one untouched)
print(add_item(4))                      # Expected: [1, 2, 4]   (shared list again, 3 never went in)
print(add_item.__defaults__)            # Expected: ([1, 2, 4],) (proof: default object was mutated)
```

The default `[]` is created at function-definition time and kept in `__defaults__`. Every call without `bucket` reuses that exact object, so `append` keeps growing it. Passing your own list bypasses the default, which is why `3` never lands in the shared one.
हिंदी: def चलते ही default बन जाता है; बाद की हर call वही object use करती है।

## [Q002. Late Binding Closure in Loop Output](../../py-practice/01-output-questions/002-late-binding-closure-in-loop-output.md)

**Q.**

What will the following code print?

```python
funcs = []
for i in range(3):
    funcs.append(lambda: i)

print([f() for f in funcs])
i = 10
print([f() for f in funcs])
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
# Step 1: every lambda refers to the same module-level name `i`
funcs = []                              # holds the three lambdas
for i in range(3):                      # i takes 0, 1, 2 (and stays 2 after the loop)
    funcs.append(lambda: i)             # lambda does NOT copy i; it reads i when called

# Step 2: calls happen after the loop, when i == 2
print([f() for f in funcs])             # Expected: [2, 2, 2]

# Step 3: rebinding i changes what every lambda sees
i = 10                                  # change the shared variable
print([f() for f in funcs])             # Expected: [10, 10, 10]
```

Python resolves `i` at call time through the enclosing scope (here the module globals), not at lambda-creation time. The loop leaves `i == 2`, so all three return 2; reassigning `i = 10` changes all of them at once.
हिंदी: Name की lookup call के समय होती है, बनाते समय नहीं — इसलिए सब एक जैसा देते हैं।

## [Q003. is vs == Output](../../py-practice/01-output-questions/003-is-vs-equals-output.md)

**Q.**

What will the following code print?

```python
a = [1, 2, 3]
b = [1, 2, 3]
c = a

print(a == b, a is b, a is c)

class AlwaysEqual:
    def __eq__(self, other):
        return True

x = AlwaysEqual()
print(x == 42, x is None, x == None)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
# Step 1: two separate lists with equal contents
a = [1, 2, 3]                           # object #1
b = [1, 2, 3]                           # object #2 (equal value, different identity)
c = a                                   # c is another name for object #1

print(a == b, a is b, a is c)           # Expected: True False True

# Step 2: a class whose __eq__ always says "equal"
class AlwaysEqual:                      # custom class overriding equality
    def __eq__(self, other):            # == calls this method
        return True                     # claims equality with anything

x = AlwaysEqual()                       # create one instance
print(x == 42, x is None, x == None)    # Expected: True False True
# x == 42   -> __eq__ -> True
# x is None -> identity check, x is not the None singleton -> False
# x == None -> __eq__ -> True  (this is why PEP 8 says use `is None`)
```

`a == b` compares contents via `list.__eq__`, but they are two objects so `a is b` is False; `c` is just a second label for `a`. `is` compares `id()`s and can't be overridden, so `is None` is the only reliable None check.
हिंदी: `==` को class बदल सकती है, `is` को नहीं — इसलिए None के लिए हमेशा `is None`।

## [Q004. Small Integer Caching (-5 to 256) Output](../../py-practice/01-output-questions/004-small-integer-caching-output.md)

**Q.**

What will the following code print?

```python
a = int("256")
b = int("256")
print(a is b)

c = int("257")
d = int("257")
print(c is d, c == d)

print(int("-5") is int("-5"))
print(int("-6") is int("-6"))
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
# Step 1: int("256") is computed at runtime; 256 is inside the cached range
a = int("256")                          # returns the cached 256 object
b = int("256")                          # returns the SAME cached object
print(a is b)                           # Expected: True

# Step 2: 257 is outside the cache, so each call builds a new int
c = int("257")                          # new int object
d = int("257")                          # another new int object
print(c is d, c == d)                   # Expected: False True  (different objects, equal values)

# Step 3: the lower boundary is -5
print(int("-5") is int("-5"))           # Expected: True   (-5 is cached)
print(int("-6") is int("-6"))           # Expected: False  (-6 is not cached)
```

CPython keeps a static array of small-int objects for -5..256 and returns them instead of allocating. Using `int("...")` forces runtime creation; with literals in one file the compiler may merge equal constants, making `257 is 257` True in a script but False in some REPL lines — an implementation detail.
हिंदी: यह सिर्फ CPython की optimisation है — इस पर कभी भरोसा मत करो, `==` use करो।

## [Q005. List Multiplication Aliasing ([[0]]*3) Output](../../py-practice/01-output-questions/005-list-multiplication-aliasing-output.md)

**Q.**

What will the following code print?

```python
grid = [[0]] * 3
grid[0][0] = 9
print(grid)

grid2 = [[0] for _ in range(3)]
grid2[0][0] = 9
print(grid2)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
# Step 1: multiplication copies references, not objects
grid = [[0]] * 3                        # outer list holds 3 references to ONE inner list
print(grid[0] is grid[1])               # Expected: True  (same object)
grid[0][0] = 9                          # mutate through row 0 -> affects the shared inner list
print(grid)                             # Expected: [[9], [9], [9]]

# Step 2: a comprehension runs [0] three times -> three separate lists
grid2 = [[0] for _ in range(3)]         # each iteration creates a fresh inner list
grid2[0][0] = 9                         # mutate only row 0
print(grid2)                            # Expected: [[9], [0], [0]]
```

`*` on a list builds a new outer list whose elements are the same object repeated. `[0]` in the comprehension is evaluated on every iteration, producing independent lists. Ints inside are immutable, so `[0] * 3` is safe; nested lists are not.
हिंदी: हर row अलग चाहिए तो comprehension use करो, `*` नहीं।

## [Q006. Shallow Copy vs deepcopy Output](../../py-practice/01-output-questions/006-shallow-copy-vs-deepcopy-output.md)

**Q.**

What will the following code print?

```python
import copy

orig = [1, [2, 3], {"k": [4]}]
shallow = orig.copy()
deep = copy.deepcopy(orig)

orig[1].append(99)
orig[0] = 100
orig[2]["k"].append(5)

print(orig)
print(shallow)
print(deep)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import copy                             # standard library copy module

# Step 1: build a nested structure
orig = [1, [2, 3], {"k": [4]}]          # int, inner list, dict holding a list

# Step 2: make a shallow and a deep copy
shallow = orig.copy()                   # new outer list, SAME inner list and dict
deep = copy.deepcopy(orig)              # fully independent clone

# Step 3: mutate the original in three ways
orig[1].append(99)                      # mutate the shared inner list in place
orig[0] = 100                           # rebind slot 0 of the OUTER list only
orig[2]["k"].append(5)                  # mutate a list nested two levels deep

print(orig)                             # Expected: [100, [2, 3, 99], {'k': [4, 5]}]
print(shallow)                          # Expected: [1, [2, 3, 99], {'k': [4, 5]}]
print(deep)                             # Expected: [1, [2, 3], {'k': [4]}]
print(shallow[1] is orig[1], deep[1] is orig[1])  # Expected: True False
```

The shallow copy has its own outer list (so `orig[0] = 100` isn't seen) but its slots point to the same inner list and dict (so in-place changes are seen). `deepcopy` clones every level, so `deep` never changes.
हिंदी: Outer बदलाव दिखता नहीं, पर inner in-place बदलाव shallow copy में भी दिखता है।

## [Q007. String Immutability + Interning Output](../../py-practice/01-output-questions/007-string-immutability-interning-output.md)

**Q.**

What will the following code print?

```python
import sys

s = "hello"
try:
    s[0] = "J"
except TypeError as e:
    print(e)

t = s
s += " world"
print(s, t)

x = "".join(["hel", "lo"])
y = "hello"
print(x == y, x is y, sys.intern(x) is y)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import sys                              # sys.intern lets us intern manually

# Step 1: item assignment is not allowed on str
s = "hello"                             # create a string
try:
    s[0] = "J"                          # attempt to mutate in place
except TypeError as e:                  # str has no __setitem__
    print(e)                            # Expected: 'str' object does not support item assignment

# Step 2: += rebinds the name to a NEW string; the old one is untouched
t = s                                   # t points to "hello"
s += " world"                           # builds "hello world" and rebinds s
print(s, t)                             # Expected: hello world hello

# Step 3: equal value vs same object
x = "".join(["hel", "lo"])              # built at runtime -> a new string object
y = "hello"                             # literal, interned by the compiler
print(x == y, x is y, sys.intern(x) is y)  # Expected: True False True
```

`str` defines no `__setitem__`, so item assignment raises TypeError, and `+=` creates a fresh string while `t` keeps the old one. Identifier-like literals are interned, but runtime-built strings are not unless you call `sys.intern`.
हिंदी: Runtime पर बना string अलग object होता है; `sys.intern` से वही shared object मिलता है।

## [Q008. Tuple with Mutable Element and += Output](../../py-practice/01-output-questions/008-tuple-mutable-element-augmented-assignment-output.md)

**Q.**

What will the following code print? Does the tuple change even though an error is raised?

```python
t = (1, [2, 3])
try:
    t[1] += [4]
except TypeError as e:
    print("TypeError:", e)
print(t)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
# Step 1: tuple is immutable, but the list inside it is a normal mutable list
t = (1, [2, 3])                         # tuple holding an int and a list

# Step 2: t[1] += [4] is roughly: tmp = t[1]; tmp = tmp.__iadd__([4]); t[1] = tmp
try:
    t[1] += [4]                         # __iadd__ extends the list in place, THEN t[1] = ... raises
except TypeError as e:                  # tuple has no item assignment
    print("TypeError:", e)              # Expected: TypeError: 'tuple' object does not support item assignment

# Step 3: the in-place extend already happened before the error
print(t)                                # Expected: (1, [2, 3, 4])
```

Augmented assignment on a subscript loads the item, calls `__iadd__` (which mutates the list and returns it), then stores it back via `__setitem__`. The tuple rejects the store, but the list was already extended, so you get both an error and a changed value.
हिंदी: Error के बावजूद list बदल चुकी होती है — यही इस सवाल की trick है।

## [Q009. += vs + on Lists Output](../../py-practice/01-output-questions/009-plus-equals-vs-plus-on-lists-output.md)

**Q.**

What will the following code print?

```python
a = [1, 2]
b = a
a += [3]
print(a, b, a is b)

a = [1, 2]
b = a
a = a + [3]
print(a, b, a is b)

c = [1, 2]
c += "xy"
print(c)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
# Step 1: += mutates in place, so alias b sees the change
a = [1, 2]                              # original list
b = b_alias = a                         # b (and b_alias) point to the same list
a += [3]                                # list.__iadd__ -> same as a.extend([3])
print(a, b, a is b)                     # Expected: [1, 2, 3] [1, 2, 3] True

# Step 2: + creates a new list and rebinds a; b keeps the old one
a = [1, 2]                              # reset
b = a                                   # alias again
a = a + [3]                             # list.__add__ builds a brand-new list
print(a, b, a is b)                     # Expected: [1, 2, 3] [1, 2] False

# Step 3: += accepts any iterable, + does not
c = [1, 2]                              # fresh list
c += "xy"                               # extend with each character of the string
print(c)                                # Expected: [1, 2, 'x', 'y']
try:
    c = [1, 2] + "xy"                   # + requires both sides to be lists
except TypeError as e:                  # raises
    print(e)                            # Expected: can only concatenate list (not "str") to list
```

For mutable types `+=` maps to `__iadd__`, which mutates and returns `self`, so aliases see the change. `+` maps to `__add__`, which returns a new object, leaving aliases untouched. Immutable types (int, str, tuple) have no `__iadd__`, so `+=` falls back to `+`.
हिंदी: Alias वाली list में `+=` का असर सब जगह दिखता है, `+` का नहीं।

## [Q010. sorted() vs list.sort() Return Value Output](../../py-practice/01-output-questions/010-sorted-vs-list-sort-return-value-output.md)

**Q.**

What will the following code print?

```python
nums = [3, 1, 2]
r = nums.sort()
print(r, nums)

nums = [3, 1, 2]
r = sorted(nums)
print(r, nums)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
# Step 1: list.sort() mutates and returns None
nums = [3, 1, 2]                        # unsorted list
r = nums.sort()                         # sorts nums in place, returns None
print(r, nums)                          # Expected: None [1, 2, 3]

# Step 2: sorted() returns a new list
nums = [3, 1, 2]                        # reset to unsorted
r = sorted(nums)                        # new sorted list, nums untouched
print(r, nums)                          # Expected: [1, 2, 3] [3, 1, 2]

# Step 3: sorted() works on any iterable and always returns a list
print(sorted("cab"))                    # Expected: ['a', 'b', 'c']
print(sorted({3: "a", 1: "b"}))         # Expected: [1, 3]   (sorts the dict keys)
print(sorted((3, 1, 2), reverse=True))  # Expected: [3, 2, 1]
```

Python's convention: methods that mutate in place return `None` so you don't confuse them with copies. `sorted()` consumes any iterable, builds a list, and sorts it with the same stable Timsort.
हिंदी: In-place method None लौटाते हैं — इसलिए `x = lst.sort()` करने पर x None होगा।

## [Q011. Dict Ordering and update Output](../../py-practice/01-output-questions/011-dict-ordering-and-update-output.md)

**Q.**

What will the following code print?

```python
d = {"b": 1, "a": 2}
d["c"] = 3
d["b"] = 10
print(d)

del d["a"]
d["a"] = 0
print(d)

print({"x": 1, "y": 2} == {"y": 2, "x": 1})
print(list({"x": 1, "y": 2}) == list({"y": 2, "x": 1}))
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
# Step 1: new keys append; updating an existing key keeps its slot
d = {"b": 1, "a": 2}                    # order: b, a
d["c"] = 3                              # new key goes to the end
d["b"] = 10                             # existing key: value changes, position stays first
print(d)                                # Expected: {'b': 10, 'a': 2, 'c': 3}

# Step 2: delete + re-insert moves the key to the end
del d["a"]                              # remove 'a'
d["a"] = 0                              # insert again -> treated as a new key
print(d)                                # Expected: {'b': 10, 'c': 3, 'a': 0}

# Step 3: dict equality ignores order, list of keys does not
print({"x": 1, "y": 2} == {"y": 2, "x": 1})                      # Expected: True
print(list({"x": 1, "y": 2}) == list({"y": 2, "x": 1}))          # Expected: False
```

Dicts store entries in an array in insertion order; a key's slot is created when it is first inserted. Overwriting changes only the value, while delete-then-insert creates a new slot at the end. Dict `==` compares key/value pairs, not order (use `OrderedDict` for order-sensitive equality).
हिंदी: `==` order नहीं देखता, लेकिन `list(d)` में order दिखता है।

## [Q012. Dict Keys 1, 1.0, True Collision Output](../../py-practice/01-output-questions/012-dict-keys-1-1.0-true-collision-output.md)

**Q.**

What will the following code print?

```python
d = {}
d[1] = "int"
d[1.0] = "float"
d[True] = "bool"
print(d, len(d))

d2 = {0: "a", False: "b", 0.0: "c"}
print(d2)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
# Step 1: show the hash/equality facts that cause the collision
print(hash(1) == hash(1.0) == hash(True))   # Expected: True  (equal hashes)
print(1 == 1.0 == True)                     # Expected: True  (equal values)

# Step 2: inserting "different" keys that are really the same key
d = {}                                  # empty dict
d[1] = "int"                            # creates key 1 (the int object)
d[1.0] = "float"                        # equal key exists -> only the VALUE is replaced
d[True] = "bool"                        # same again; the stored key object stays 1
print(d, len(d))                        # Expected: {1: 'bool'} 1

# Step 3: same rule in a dict literal (0 == False == 0.0)
d2 = {0: "a", False: "b", 0.0: "c"}     # first key object 0 kept, last value kept
print(d2)                               # Expected: {0: 'c'}
```

Lookup compares hashes first, then `==`. `True` is a subclass of `int`, and `hash(1.0) == hash(1)`, so all three hit the same slot. On a collision of equal keys, Python keeps the ORIGINAL key object but overwrites the value.
हिंदी: पहली key का object रहता है, value आखिरी वाली हो जाती है।

## [Q013. Set Operations Output](../../py-practice/01-output-questions/013-set-operations-output.md)

**Q.**

What will the following code print?

```python
a = {1, 2, 3, 4}
b = {3, 4, 5}

print(a | b, a & b, a - b, a ^ b)
print(a <= b, {1, 2} < a)
print(type({}), type({1}), type(set()))
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
# Step 1: two sets with some overlap
a = {1, 2, 3, 4}                        # first set
b = {3, 4, 5}                           # second set

# Step 2: the four set operators (small ints print in sorted-looking order in CPython)
print(a | b, a & b, a - b, a ^ b)       # Expected: {1, 2, 3, 4, 5} {3, 4} {1, 2} {1, 2, 5}
# | everything in either; & only in both; - in a but not b; ^ in exactly one of them

# Step 3: subset checks
print(a <= b, {1, 2} < a)               # Expected: False True  (a is not within b; {1,2} is a proper subset of a)

# Step 4: the empty-literal trap
print(type({}), type({1}), type(set())) # Expected: <class 'dict'> <class 'set'> <class 'set'>
```

Sets are hash tables of unique, hashable elements, so these operations run in roughly O(len) time. Set display order is arbitrary (here it looks sorted only because small ints hash to themselves); never depend on it. `{}` was dict syntax before sets existed.
हिंदी: Set का order भरोसेमंद नहीं है; सिर्फ membership और operations पर ध्यान दो।

## [Q014. bool is int (True + True) Output](../../py-practice/01-output-questions/014-bool-is-int-true-plus-true-output.md)

**Q.**

What will the following code print?

```python
print(True + True, True * 10, sum([True, False, True]))
print(isinstance(True, int), [10, 20][True])
print(type(True + 1), type(True & False), type(True & 1))
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
# Step 1: arithmetic treats True as 1
print(True + True, True * 10, sum([True, False, True]))   # Expected: 2 10 2
# sum() of booleans counts the Trues -> handy for counting matches

# Step 2: bool is a real subclass of int
print(isinstance(True, int), [10, 20][True])              # Expected: True 20
# True works as list index 1 because it IS the int 1

# Step 3: result types
print(type(True + 1), type(True & False), type(True & 1)) # Expected: <class 'int'> <class 'bool'> <class 'int'>
# + promotes to int; & between two bools returns bool; bool & int returns int
```

`class bool(int)` — its MRO is `(bool, int, object)`, so it inherits all int arithmetic. `bool` only overrides `&`, `|`, `^` (and repr) to keep results as bool when both operands are bool. This is also why `1`, `1.0` and `True` collide as dict keys.
हिंदी: `bool`, `int` की subclass है — इसलिए int के सारे operations काम करते हैं।

## [Q015. Chained comparisons output](../../py-practice/01-output-questions/015-chained-comparisons-output.md)

**Q.**

What will the following code print?

```python
x = 5
print(1 < x < 10)       # (a)
print(3 > 2 > 5)        # (b)
print(1 < 3 > 2)        # (c)
print((1 < 2) < 3)      # (d)

def f(n):
    print("f", n)       # side effect so we can see evaluation
    return n

print(f(0) < f(5) < f(3))  # (e) how many times is f called?
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
x = 5                          # Step 1: plain variable
print(1 < x < 10)              # Step 2: (1 < 5) and (5 < 10) -> True
print(3 > 2 > 5)               # Step 3: (3 > 2) and (2 > 5) -> True and False -> False
print(1 < 3 > 2)               # Step 4: (1 < 3) and (3 > 2) -> True (no need for ordering!)
print((1 < 2) < 3)             # Step 5: brackets break the chain: True < 3 -> 1 < 3 -> True

def f(n: int) -> int:          # Helper that logs each call
    print("f", n)              # Show when it is evaluated
    return n                   # Return the same value

print(f(0) < f(5) < f(3))      # Step 6: f(0), f(5) evaluated; 0<5 True; then f(3); 5<3 False

# ============================================
# TEST CASES
# ============================================
# Expected output (real run, Python 3.13):
# True
# False
# True
# True
# f 0
# f 5
# f 3
# False
```

Python rewrites `a op1 b op2 c` as `a op1 b and b op2 c` with `b` evaluated once; it short-circuits when the first comparison is False. Brackets create a normal boolean-vs-int comparison (`True` is `1`).
हिंदी: Chain बीच में टूट जाए तो आगे के operands evaluate नहीं होते; brackets लगाते ही chain खत्म।

## [Q016. Short-circuit and/or return values output](../../py-practice/01-output-questions/016-short-circuit-and-or-return-values-output.md)

**Q.**

What will the following code print?

```python
print(0 or "" or None)     # (a)
print(0 or "hi")           # (b)
print(1 and 2)             # (c)
print(0 and 2)             # (d)
print([] or {})            # (e)
print(None or 0)           # (f)

def g():
    print("g called")      # side effect
    return 1

print(0 and g())           # (g)
print(1 or g())            # (h)
print(0 or g())            # (i)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
print(0 or "" or None)     # (a) all falsy -> returns the LAST operand: None
print(0 or "hi")           # (b) first truthy operand: "hi"
print(1 and 2)             # (c) all truthy -> returns the LAST operand: 2
print(0 and 2)             # (d) first falsy operand: 0

print([] or {})            # (e) both falsy -> last operand: {}
print(None or 0)           # (f) both falsy -> last operand: 0

def g() -> int:            # Function with a visible side effect
    print("g called")      # Shows if g is executed
    return 1               # Truthy return value

print(0 and g())           # (g) 0 is falsy -> g() never runs -> 0
print(1 or g())            # (h) 1 is truthy -> g() never runs -> 1
print(0 or g())            # (i) must evaluate g(): prints "g called", then 1

# ============================================
# TEST CASES
# ============================================
# Expected output (real run, Python 3.13):
# None
# hi
# 2
# 0
# {}
# 0
# 0
# 1
# g called
# 1
```

Python evaluates operands left to right and returns the operand that decided the result; the rest is skipped. That is why `x or default` works as a default-value idiom.
हिंदी: Result वही operand है जिस पर फैसला हुआ — आगे का code चलता ही नहीं।

## [Q017. Truthy/falsy values output](../../py-practice/01-output-questions/017-truthy-falsy-values-output.md)

**Q.**

What will the following code print?

```python
print([bool(v) for v in [0, 0.0, "", [], {}, set(), (), None, False, 0j]])   # (a)
print([bool(v) for v in ["0", " ", [0], [[]], "False", -1, float("nan")]])    # (b)

class E:
    def __len__(self): return 0                     # only __len__

class B:
    def __bool__(self): return False                # __bool__ AND __len__
    def __len__(self): return 5

print(bool(E()), bool(B()), bool(range(0)), bool(range(1)))                  # (c)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
falsy = [0, 0.0, "", [], {}, set(), (), None, False, 0j]          # Step 1: all the falsy kinds
print([bool(v) for v in falsy])                                    # (a) ten False values

tricky = ["0", " ", [0], [[]], "False", -1, float("nan")]         # Step 2: look falsy, but are not
print([bool(v) for v in tricky])                                   # (b) seven True values

class E:                                                           # Step 3: only __len__ defined
    def __len__(self) -> int:                                      # len 0 -> falsy
        return 0                                                   # Empty

class B:                                                           # Step 4: __bool__ wins over __len__
    def __bool__(self) -> bool:                                    # Checked first
        return False                                               # Falsy even though len is 5
    def __len__(self) -> int:                                      # Ignored for truthiness
        return 5                                                   # Non-empty

print(bool(E()), bool(B()), bool(range(0)), bool(range(1)))       # (c)

# ============================================
# TEST CASES
# ============================================
# Expected output (real run, Python 3.13):
# [False, False, False, False, False, False, False, False, False, False]
# [True, True, True, True, True, True, True]
# False False False True
```

`bool(x)` calls `x.__bool__()` if present, otherwise `len(x) != 0`, otherwise True. Non-empty strings (even `"0"`), lists containing falsy items, and NaN are all truthy.
हिंदी: Truthiness container के अंदर की value से नहीं, उसके खाली होने से तय होती है।

## [Q018. NaN comparison output](../../py-practice/01-output-questions/018-nan-comparison-output.md)

**Q.**

What will the following code print?

```python
import math

nan = float("nan")
print(nan == nan, nan != nan)                  # (a)
print(nan in [nan])                            # (b)
print([nan] == [float("nan")])                 # (c)
print(max(1, nan), max(nan, 1))                # (d)
print(len({float("nan"), float("nan")}))       # (e)
print(math.isnan(nan))                         # (f)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import math                                        # For isnan

nan = float("nan")                                 # Step 1: one NaN object
print(nan == nan, nan != nan)                      # (a) False True (IEEE rule)
print(nan in [nan])                                # (b) True: `in` checks identity first
print([nan] == [float("nan")])                     # (c) False: different objects, == is False
print(max(1, nan), max(nan, 1))                    # (d) 1 nan: comparisons with nan are all False
print(len({float("nan"), float("nan")}))           # (e) 2: two distinct NaN objects, never equal
print(math.isnan(nan))                             # (f) True: the correct check

# ============================================
# TEST CASES
# ============================================
# Expected output (real run, Python 3.13):
# False True
# True
# False
# 1 nan
# 2
# True
```

`==` on NaN is always False, `<`/`>` too. `in`, `list ==` and dict lookup use `x is y or x == y`, so only the identical object matches. `max` keeps the first value unless a later one is strictly greater, so the order of arguments changes the answer.
हिंदी: NaN check के लिए हमेशा `math.isnan()` use करें, `==` नहीं।

## [Q019. Float precision (0.1 + 0.2) output](../../py-practice/01-output-questions/019-float-precision-0-1-plus-0-2-output.md)

**Q.**

What will the following code print?

```python
print(0.1 + 0.2)               # (a)
print(0.1 + 0.2 == 0.3)        # (b)
print(sum([0.1] * 10) == 1.0)  # (c)
print(1.1 + 2.2)               # (d)
print(round(2.675, 2))         # (e)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
print(0.1 + 0.2)               # (a) 0.30000000000000004 (representation error)
print(0.1 + 0.2 == 0.3)        # (b) False
print(sum([0.1] * 10) == 1.0)  # (c) True here (errors happened to cancel; do not rely on it)
print(1.1 + 2.2)               # (d) 3.3000000000000003
print(round(2.675, 2))         # (e) 2.67 (2.675 is stored as 2.67499999...)

# ============================================
# TEST CASES
# ============================================
# Expected output (real run, Python 3.13):
# 0.30000000000000004
# False
# True
# 3.3000000000000003
# 2.67
```

`0.1 = 0x1.999999999999ap-4` is rounded to the nearest double, so the sum lands one bit above 0.3's double. Correct printing shows the shortest string that round-trips, exposing the error.
हिंदी: Error Python का bug नहीं, हर language के float में यही होता है।

## [Q020. Integer division and modulo with negatives output](../../py-practice/01-output-questions/020-integer-division-and-modulo-with-negatives-output.md)

**Q.**

What will the following code print?

```python
print(7 // 2, -7 // 2, 7 // -2, -7 // -2)    # (a)
print(7 % 3, -7 % 3, 7 % -3, -7 % -3)        # (b)
print(divmod(-7, 2), int(-7 / 2))            # (c)
print(-7.5 // 2, -7.5 % 2)                   # (d)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
print(7 // 2, -7 // 2, 7 // -2, -7 // -2)   # (a) 3 -4 -4 3  (-3.5 floors to -4)
print(7 % 3, -7 % 3, 7 % -3, -7 % -3)       # (b) 1 2 -2 -1  (sign follows the divisor)
print(divmod(-7, 2), int(-7 / 2))           # (c) (-4, 1) -3  (int() truncates toward zero)
print(-7.5 // 2, -7.5 % 2)                  # (d) -4.0 0.5   (floats follow the same rule)

# Identity check for every case: a == (a // b) * b + a % b
a, b = -7, 3                                # Sample numbers
print((a // b) * b + a % b == a)            # True

# ============================================
# TEST CASES
# ============================================
# Expected output (real run, Python 3.13):
# 3 -4 -4 3
# 1 2 -2 -1
# (-4, 1) -3
# -4.0 0.5
# True
```

Python defines `//` as floor division and `%` as the remainder that keeps `a == (a // b) * b + a % b`. So `-7 // 2 = -4` and `-7 % 2 = 1`. C/Java truncate toward zero, which gives `-3` and `-1`.
हिंदी: C/Java में `-7 % 3 = -1` होता है, Python में `2` — यही अंतर interview में पूछा जाता है।

## [Q021. round() banker's rounding output](../../py-practice/01-output-questions/021-round-bankers-rounding-output.md)

**Q.**

What will the following code print?

```python
print(round(0.5), round(1.5), round(2.5), round(3.5))   # (a)
print(round(-0.5), round(-2.5))                         # (b)
print(round(2.675, 2), round(0.125, 2))                 # (c)
print(round(1250, -2), round(1350, -2))                 # (d)
print(type(round(2.5)), type(round(2.5, 0)))            # (e)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
print(round(0.5), round(1.5), round(2.5), round(3.5))   # (a) 0 2 2 4 (ties go to even)
print(round(-0.5), round(-2.5))                         # (b) 0 -2 (also even; -0.5 gives 0)
print(round(2.675, 2), round(0.125, 2))                 # (c) 2.67 0.12
                                                        #     2.675 is really 2.67499..., 0.125 is an exact tie -> even
print(round(1250, -2), round(1350, -2))                 # (d) 1200 1400 (ties to even hundred)
print(type(round(2.5)), type(round(2.5, 0)))            # (e) int float (ndigits given -> same type)

# ============================================
# TEST CASES
# ============================================
# Expected output (real run, Python 3.13):
# 0 2 2 4
# 0 -2
# 2.67 0.12
# 1200 1400
# <class 'int'> <class 'float'>
```

Python 3 follows IEEE round-half-to-even to avoid statistical bias when rounding many values. `round(x)` returns an int, while `round(x, n)` keeps x's type. Floats such as 2.675 are not exact ties, so the stored value decides.
हिंदी: Python 2 में 2.5 → 3 था; Python 3 में 2 — यह बदलाव मशहूर interview सवाल है।

## [Q022. String multiplication and slicing output](../../py-practice/01-output-questions/022-string-multiplication-and-slicing-output.md)

**Q.**

What will the following code print?

```python
s = "abc"
print(s * 3, s * 0 == "", s * -1 == "")             # (a)
print("ab" * 2 + "c", ("a" + "b") * 2)              # (b)
print("hello"[1:4], "hello"[::-1], "hello"[::2])    # (c)
print("hello"[-3:], "hello"[:-1], "hello"[::-2])    # (d)
print("hello"[3:1:-1])                              # (e)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
s = "abc"                                              # Step 1: base string
print(s * 3, s * 0 == "", s * -1 == "")                # (a) abcabcabc True True
print("ab" * 2 + "c", ("a" + "b") * 2)                 # (b) ababc abab (* binds before +)
print("hello"[1:4], "hello"[::-1], "hello"[::2])       # (c) ell olleh hlo
print("hello"[-3:], "hello"[:-1], "hello"[::-2])       # (d) llo hell olh
print("hello"[3:1:-1])                                 # (e) ll (indexes 3, 2; stop 1 excluded)

# ============================================
# TEST CASES
# ============================================
# Expected output (real run, Python 3.13):
# abcabcabc True True
# ababc abab
# ell olleh hlo
# llo hell olh
# ll
```

`*` has higher precedence than `+`, so `"ab" * 2 + "c"` is `"abab" + "c"`. Slices pick indexes `start, start+step, ...` until `stop` (exclusive); with a negative step defaults flip to start at the end.
हिंदी: Slicing नई string बनाती है, original नहीं बदलती (strings immutable हैं)।

## [Q023. Slicing out of range output](../../py-practice/01-output-questions/023-slicing-out-of-range-output.md)

**Q.**

What will the following code print?

```python
l = [1, 2, 3]
print(l[5:], l[1:100], l[-100:2])        # (a)
print(l[2:1], l[:0])                     # (b)
print(l[5::-1], l[-10::-1], l[:5:-1])    # (c)
try:
    print(l[5])                          # (d)
except IndexError as e:
    print(e)
l[5:] = [9]                              # (e) slice assignment out of range
print(l)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
l = [1, 2, 3]                                   # Step 1: three elements
print(l[5:], l[1:100], l[-100:2])               # (a) [] [2, 3] [1, 2] (bounds clamped to 0..len)
print(l[2:1], l[:0])                            # (b) [] [] (start >= stop with step +1 is empty)
print(l[5::-1], l[-10::-1], l[:5:-1])           # (c) [3, 2, 1] [] [] (start clamped to last index; -10 clamps before 0)
try:
    print(l[5])                                 # (d) single index -> IndexError
except IndexError as e:
    print(e)                                    # list index out of range
l[5:] = [9]                                     # (e) start clamped to len -> appends
print(l)                                        # [1, 2, 3, 9]

# ============================================
# TEST CASES
# ============================================
# Expected output (real run, Python 3.13):
# [] [2, 3] [1, 2]
# [] []
# [3, 2, 1] [] []
# list index out of range
# [1, 2, 3, 9]
```

`slice.indices(len)` clamps start/stop into the valid range before copying, so there is nothing to fail. Slice assignment with an out-of-range start also clamps, so it appends at the end.
हिंदी: इसी वजह से `s[10:]` safe है, और `l[5:] = [9]` सीधे end में जुड़ जाता है।

## [Q024. List comprehension variable scope output](../../py-practice/01-output-questions/024-list-comprehension-variable-scope-output.md)

**Q.**

What will the following code print?

```python
x = "outer"
r = [x for x in range(3)]                     # (a)
print(x, r)

for i in range(3):                            # (b)
    pass
print(i)

fs = [lambda: n for n in range(3)]            # (c)
print([f() for f in fs])

class C:
    xs = [1, 2, 3]
    ys = [x * 2 for x in xs]                  # (d)
    try:
        zs = [x * k for x in xs for k in xs]  # (e)
    except NameError as e:
        print("NameError:", e)
print(C.ys)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
x = "outer"                                   # Step 1: outer variable
r = [x for x in range(3)]                     # Step 2: inner x lives only inside the comprehension
print(x, r)                                   # (a) outer [0, 1, 2]

for i in range(3):                            # Step 3: plain for loop shares the enclosing scope
    pass                                      # Do nothing
print(i)                                      # (b) 2 (i leaked)

fs = [lambda: n for n in range(3)]            # Step 4: lambdas capture the variable n, not its value
print([f() for f in fs])                      # (c) [2, 2, 2] (late binding)

class C:                                      # Step 5: class body scope
    xs = [1, 2, 3]                            # Class variable
    ys = [x * 2 for x in xs]                  # (d) OK: first iterable `xs` is evaluated in class scope
    try:
        zs = [x * k for x in xs for k in xs] # (e) inner `xs` is looked up inside comprehension scope
    except NameError as e:                    # NameError: name 'xs' is not defined
        print("NameError:", e)                # Printed during class creation
print(C.ys)                                   # [2, 4, 6]

# ============================================
# TEST CASES
# ============================================
# Expected output (real run, Python 3.13):
# outer [0, 1, 2]
# 2
# [2, 2, 2]
# NameError: name 'xs' is not defined
# [2, 4, 6]
```

Since Python 3 a comprehension is its own function-like scope (3.12+ inlines it, but scoping rules are unchanged), so its variable stays private. Class scope is skipped by nested scopes, so only the outermost iterable is resolved in the class body.
हिंदी: Class body के variables nested scope को नहीं दिखते — यह भी एक famous gotcha है।

## [Q025. Generator exhaustion output](../../py-practice/01-output-questions/025-generator-exhaustion-output.md)

**Q.**

What will the following code print?

```python
g = (i for i in range(3))
print(list(g), list(g), sum(g))         # (a)

def gen():
    yield 1
    yield 2

gg = gen()
print(next(gg), next(gg))               # (b)
try:
    next(gg)                            # (c)
except StopIteration:
    print("StopIteration")
print(list(gg))                         # (d)

lst = [1, 2, 3]
it = iter(lst)
print(list(it), list(it), list(iter(lst)))   # (e)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
g = (i for i in range(3))                    # Step 1: generator expression
print(list(g), list(g), sum(g))              # (a) [0, 1, 2] [] 0 (second use is already exhausted)

def gen():                                   # Step 2: generator function
    yield 1                                  # First value
    yield 2                                  # Second value

gg = gen()                                   # Create generator object
print(next(gg), next(gg))                    # (b) 1 2
try:
    next(gg)                                 # (c) nothing left -> StopIteration
except StopIteration:
    print("StopIteration")                   # Printed
print(list(gg))                              # (d) [] (stays exhausted)

lst = [1, 2, 3]                              # Step 3: list is an iterable, not an iterator
it = iter(lst)                               # One iterator object
print(list(it), list(it), list(iter(lst)))   # (e) [1, 2, 3] [] [1, 2, 3]

# ============================================
# TEST CASES
# ============================================
# Expected output (real run, Python 3.13):
# [0, 1, 2] [] 0
# 1 2
# StopIteration
# []
# [1, 2, 3] [] [1, 2, 3]
```

A generator is its own iterator (`iter(g) is g`) and keeps a single position. When it finishes it raises StopIteration forever; `list()`, `sum()` and `for` handle that quietly. `map`/`filter`/`zip` objects behave the same way.
हिंदी: दूसरी बार चाहिए तो generator दोबारा बनाइए या `list()` में store कर लीजिए।

## [Q026. Generator expression laziness output](../../py-practice/01-output-questions/026-generator-expression-laziness-output.md)

**Q.**

What will the following code print?

```python
def noisy(n):
    print("compute", n)           # visible side effect
    return n * n

ge = (noisy(i) for i in range(3))
print("created")                  # (a)
print(next(ge))                   # (b)
print("after first")
print(list(ge))                   # (c)

lc = [noisy(i) for i in range(2)]
print("lc done")                  # (d)

n = 3
ge2 = (i * n for i in range(2))
n = 10
print(list(ge2))                  # (e)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
def noisy(n: int) -> int:                 # Step 1: function that logs each call
    print("compute", n)                   # Shows WHEN it runs
    return n * n                          # Square

ge = (noisy(i) for i in range(3))         # Step 2: nothing computed yet
print("created")                          # (a) created
print(next(ge))                           # (b) compute 0, then 0
print("after first")                      # after first
print(list(ge))                           # (c) compute 1, compute 2, then [1, 4]

lc = [noisy(i) for i in range(2)]         # Step 3: list comp runs everything NOW
print("lc done")                          # (d) compute 0, compute 1, then lc done

n = 3                                     # Step 4: late evaluation of free variables
ge2 = (i * n for i in range(2))           # `n` is NOT read yet (only range(2) is)
n = 10                                    # Changed before consumption
print(list(ge2))                          # (e) [0, 10]

# ============================================
# TEST CASES
# ============================================
# Expected output (real run, Python 3.13):
# created
# compute 0
# 0
# after first
# compute 1
# compute 2
# [1, 4]
# compute 0
# compute 1
# lc done
# [0, 10]
```

Calling `next()` resumes the generator until the next yield, so work is interleaved with the consumer. Only the first `for` iterable is evaluated eagerly; `n` is looked up on each step, so it sees the latest value (10).
हिंदी: Memory भी बचती है — million items की जगह एक बार में एक ही item बनता है।

## [Q027. yield and send() output](../../py-practice/01-output-questions/027-yield-and-send-output.md)

**Q.**

What will the following code print?

```python
def acc():
    total = 0
    while True:
        v = yield total          # yield is an expression
        print("got", v)
        if v is None:
            continue
        total += v

a = acc()
print(next(a))                   # (a)
print(a.send(5))                 # (b)
print(a.send(10))                # (c)
print(next(a))                   # (d)

b = acc()
try:
    b.send(1)                    # (e)
except TypeError as e:
    print(e)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
def acc():                              # Step 1: running-total coroutine
    total = 0                           # State kept between sends
    while True:                         # Loop forever
        v = yield total                 # Pause: emit total, receive the sent value into v
        print("got", v)                 # Show what we received
        if v is None:                   # next() sends None
            continue                    # Ignore it
        total += v                      # Add the sent number

a = acc()                               # Step 2: create (no code has run yet)
print(next(a))                          # (a) runs to first yield -> 0
print(a.send(5))                        # (b) prints "got 5", then 5
print(a.send(10))                       # (c) prints "got 10", then 15
print(next(a))                          # (d) prints "got None", then 15

b = acc()                               # Step 3: fresh generator
try:
    b.send(1)                           # (e) not started: no yield to receive the value
except TypeError as e:
    print(e)                            # can't send non-None value to a just-started generator

# ============================================
# TEST CASES
# ============================================
# Expected output (real run, Python 3.13):
# 0
# got 5
# 5
# got 10
# 15
# got None
# 15
# can't send non-None value to a just-started generator
```

The first `next()` ("priming") runs up to the first `yield`; only then can a value be received. Each `send` delivers the value, runs the body until the next `yield`, and returns that yielded value.
हिंदी: पहले `next()` से generator को "prime" करना ज़रूरी है, फिर `send()`।

## [Q028. Class vs instance variable output](../../py-practice/01-output-questions/028-class-vs-instance-variable-output.md)

**Q.**

What will the following code print?

```python
class D:
    count = 0                         # class variable
    items = []                        # class variable (mutable)

a, b = D(), D()
a.count = 5
print(a.count, b.count, D.count)      # (a)

D.count = 9
print(a.count, b.count, D.count)      # (b)

a.items.append(1)
print(b.items, D.items, a.items is b.items)   # (c)

a.items = [2]
print(a.items, b.items, D.items)      # (d)
print(a.__dict__, b.__dict__)         # (e)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
class D:                                   # Step 1: class with shared attributes
    count = 0                              # Shared immutable int
    items = []                             # Shared mutable list

a, b = D(), D()                            # Two instances
a.count = 5                                # Step 2: creates a.count in a's own __dict__
print(a.count, b.count, D.count)           # (a) 5 0 0

D.count = 9                                # Step 3: change the class attribute
print(a.count, b.count, D.count)           # (b) 5 9 9 (a still shadows with its own 5)

a.items.append(1)                          # Step 4: mutation (no assignment) -> shared list changes
print(b.items, D.items, a.items is b.items)   # (c) [1] [1] True

a.items = [2]                              # Step 5: assignment creates instance attribute
print(a.items, b.items, D.items)           # (d) [2] [1] [1]
print(a.__dict__, b.__dict__)              # (e) {'count': 5, 'items': [2]} {}

# ============================================
# TEST CASES
# ============================================
# Expected output (real run, Python 3.13):
# 5 0 0
# 5 9 9
# [1] [1] True
# [2] [1] [1]
# {'count': 5, 'items': [2]} {}
```

Attribute lookup follows instance `__dict__` then class (then bases). Assignment never writes to the class through an instance. In-place mutation (`append`) does not assign, so it hits the shared object.
हिंदी: `self.n += 1` भी असल में read + assign है — इसलिए instance attribute बन जाता है।

## [Q029. Class attribute mutation via instance output](../../py-practice/01-output-questions/029-class-attribute-mutation-via-instance-output.md)

**Q.**

What will this print?

```python
class Counter:
    count: int = 0      # class attribute (immutable int)
    items: list = []    # class attribute (mutable list)

a = Counter()
b = Counter()
a.count += 1
a.items.append("x")
print(a.count, b.count, Counter.count)
print(a.items, b.items, Counter.items)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
class Counter:
    count: int = 0            # class attribute (int, immutable)
    items: list = []          # class attribute (list, mutable)

a = Counter()                 # first instance
b = Counter()                 # second instance
# Step 1: a.count += 1  ==  a.count = a.count + 1
#   read finds Counter.count (0), write creates a.count = 1 on the INSTANCE
a.count += 1
# Step 2: append mutates the one shared list, no assignment happens
a.items.append("x")

# ============================================
# TEST CASES
# ============================================
print(a.count, b.count, Counter.count)  # Expected: 1 0 0
print(a.items, b.items, Counter.items)  # Expected: ['x'] ['x'] ['x']
print("count" in a.__dict__, "items" in a.__dict__)  # Expected: True False
Counter.count = 10            # change the class attribute
print(a.count, b.count)       # Expected: 1 10  (a shadows it, b follows class)
a.items = ["own"]             # plain assignment -> new instance attribute
print(a.items, b.items)       # Expected: ['own'] ['x']
```

Attribute lookup order is instance `__dict__` first, then the class. `+=` on an int is read + rebind, so it lands on the instance; `list.append` is a method call on the shared object, so no rebind occurs.
हिंदी: `+=` int पर नया instance attribute बनाता है, `append` class की shared list को ही बदलता है।

## [Q030. __init__ vs __new__ call order output](../../py-practice/01-output-questions/030-init-vs-new-call-order-output.md)

**Q.**

What will this print, and when is `__init__` skipped?

```python
class Demo:
    def __new__(cls, *args, **kwargs):
        print("__new__", args)
        return super().__new__(cls)
    def __init__(self, name: str) -> None:
        print("__init__", name)

Demo("a")
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
class Demo:
    def __new__(cls, *args, **kwargs):
        print("__new__", args)             # Step 1: runs first, before the object exists
        instance = super().__new__(cls)    # Step 2: actually allocate the object
        return instance                    # Step 3: instance of cls -> Python calls __init__
    def __init__(self, name: str) -> None:
        print("__init__", name)            # Step 4: runs second on the new object
        self.name = name                   # store state

class Other:
    def __init__(self) -> None:
        print("Other.__init__ (never runs)")  # not called by Weird()

class Weird:
    def __new__(cls):
        print("Weird.__new__")             # runs
        return Other()                     # returns a NON-Weird object
    def __init__(self) -> None:
        print("Weird.__init__ (never runs)")  # skipped: result is not a Weird

# ============================================
# TEST CASES
# ============================================
d = Demo("a")
# Expected:
# __new__ ('a',)
# __init__ a
print(type(d).__name__)   # Expected: Demo
w = Weird()
# Expected:
# Weird.__new__
# Other.__init__ (never runs)
print(type(w).__name__)   # Expected: Other
```

`Demo("a")` calls `type.__call__`, which runs `__new__` then, if the result is an instance of `Demo`, `__init__` with the same arguments. In `Weird`, `Other()` is returned, so `Weird.__init__` is skipped (and `Other()` ran its own `__init__` when called).
हिंदी: Result उसी class का instance न हो तो उस class का `__init__` नहीं चलता।

## [Q031. Inheritance and super() output](../../py-practice/01-output-questions/031-inheritance-and-super-output.md)

**Q.**

What will this print? What happens in `Cat` when `super().__init__` is forgotten?

```python
class Animal:
    def __init__(self, name):
        print("Animal.__init__")
        self.name = name

class Dog(Animal):
    def __init__(self, name, breed):
        print("Dog.__init__ start")
        super().__init__(name)
        self.breed = breed
        print("Dog.__init__ end")

Dog("Rex", "Lab")
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
class Animal:
    def __init__(self, name: str) -> None:
        print("Animal.__init__")      # parent initializer
        self.name = name              # sets name
    def speak(self) -> str:
        return "..."                  # default sound

class Dog(Animal):
    def __init__(self, name: str, breed: str) -> None:
        print("Dog.__init__ start")   # Step 1
        super().__init__(name)        # Step 2: jumps to Animal.__init__
        self.breed = breed            # Step 3: child state
        print("Dog.__init__ end")     # Step 4
    def speak(self) -> str:
        return super().speak() + " Woof"  # extend parent's behaviour

class Cat(Animal):
    def __init__(self, name: str) -> None:
        print("Cat.__init__")         # forgets super().__init__ -> no self.name

# ============================================
# TEST CASES
# ============================================
d = Dog("Rex", "Lab")
# Expected:
# Dog.__init__ start
# Animal.__init__
# Dog.__init__ end
print(d.speak(), d.name, d.breed)  # Expected: ... Woof Rex Lab
c = Cat("Tom")                     # Expected: Cat.__init__
try:
    print(c.name)                  # name was never set
except AttributeError as e:
    print("AttributeError:", e)    # Expected: AttributeError: 'Cat' object has no attribute 'name'
print(Dog.__mro__)  # Expected: (<class '__main__.Dog'>, <class '__main__.Animal'>, <class 'object'>)
```

`super()` looks at `type(self).__mro__` and starts after the current class. `Dog.speak` overrides `Animal.speak` but reuses it through `super()`. `Cat` skipped the call, so `name` never exists.
हिंदी: `super()` MRO में अगली class पर जाता है — Cat ने call नहीं किया इसलिए `name` नहीं बना।

## [Q032. Diamond problem MRO output](../../py-practice/01-output-questions/032-diamond-problem-mro-output.md)

**Q.**

Which `hello()` runs, and what is `D`'s MRO?

```python
class A:
    def hello(self): return "A"
class B(A):
    def hello(self): return "B"
class C(A):
    def hello(self): return "C"
class D(B, C):
    pass

print(D().hello())
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
class A:
    def hello(self) -> str:
        return "A"                  # root of the diamond
class B(A):
    def hello(self) -> str:
        return "B"                  # left branch
class C(A):
    def hello(self) -> str:
        return "C"                  # right branch
class D(B, C):                      # B listed first -> B wins
    pass

# ============================================
# TEST CASES
# ============================================
print(D().hello())                          # Expected: B
print([k.__name__ for k in D.__mro__])      # Expected: ['D', 'B', 'C', 'A', 'object']
print([k.__name__ for k in D.mro()])        # Expected: ['D', 'B', 'C', 'A', 'object']

class E(C, B):                              # swap the bases
    pass
print(E().hello(), [k.__name__ for k in E.__mro__])
# Expected: C ['E', 'C', 'B', 'A', 'object']

try:
    class Bad(A, B):                        # A before its own subclass B
        pass
except TypeError as e:
    print("TypeError:", e)
# Expected: TypeError: Cannot create a consistent method resolution order (MRO) for bases A, B
```

C3 merges the parents' MROs so A (shared base) comes only after both B and C. Lookup walks that list and stops at the first class defining `hello`. An impossible ordering (`A, B`) raises `TypeError`.
हिंदी: Shared base A सबसे आख़िर में आता है, इसलिए B (पहला base) जीतता है।

## [Q033. Multiple inheritance super() chain output](../../py-practice/01-output-questions/033-multiple-inheritance-super-chain-output.md)

**Q.**

What does this print? Is `C` ever skipped?

```python
class A:
    def __init__(self):
        print("A start"); super().__init__(); print("A end")
class B(A):
    def __init__(self):
        print("B start"); super().__init__(); print("B end")
class C(A):
    def __init__(self):
        print("C start"); super().__init__(); print("C end")
class D(B, C):
    def __init__(self):
        print("D start"); super().__init__(); print("D end")

D()
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
class A:
    def __init__(self) -> None:
        print("A start")          # reached last (before object)
        super().__init__()        # next is object
        print("A end")
class B(A):
    def __init__(self) -> None:
        print("B start")
        super().__init__()        # next in D's MRO after B is C, not A
        print("B end")
class C(A):
    def __init__(self) -> None:
        print("C start")
        super().__init__()        # next after C is A
        print("C end")
class D(B, C):
    def __init__(self) -> None:
        print("D start")
        super().__init__()        # next after D is B
        print("D end")

# ============================================
# TEST CASES
# ============================================
D()
# Expected:
# D start
# B start
# C start
# A start
# A end
# C end
# B end
# D end
print([k.__name__ for k in D.__mro__])  # Expected: ['D', 'B', 'C', 'A', 'object']
```

The MRO is D, B, C, A, object; each `super()` moves one step right, so the "start" lines go down the MRO and the "end" lines unwind in reverse. A runs exactly once, not twice.
हिंदी: Start lines MRO के order में, end lines उल्टे order में — A सिर्फ़ एक बार चलता है।

## [Q034. __eq__ without __hash__ output](../../py-practice/01-output-questions/034-eq-without-hash-output.md)

**Q.**

What happens when you define `__eq__` but not `__hash__` and then use the object in a set?

```python
class P:
    def __init__(self, x):
        self.x = x
    def __eq__(self, other):
        return isinstance(other, P) and self.x == other.x

print(P(1) == P(1))
s = {P(1)}
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
class P:
    def __init__(self, x: int) -> None:
        self.x = x                                   # store value
    def __eq__(self, other: object) -> bool:
        return isinstance(other, P) and self.x == other.x  # value equality

class Q:
    def __init__(self, x: int) -> None:
        self.x = x
    def __eq__(self, other: object) -> bool:
        return isinstance(other, Q) and self.x == other.x
    def __hash__(self) -> int:
        return hash(self.x)                          # equal objects -> equal hash

# ============================================
# TEST CASES
# ============================================
print(P(1) == P(1))          # Expected: True
print(P.__hash__)            # Expected: None
try:
    hash(P(1))               # unhashable
except TypeError as e:
    print("TypeError:", e)   # Expected: TypeError: unhashable type: 'P'
try:
    s = {P(1)}               # sets need hash()
except TypeError as e:
    print("TypeError:", e)   # Expected: TypeError: unhashable type: 'P'
print(len({Q(1), Q(1), Q(2)}))  # Expected: 2
print(Q(1) in {Q(1)})           # Expected: True
```

Python's data model: if a class overrides `__eq__` without `__hash__`, its `__hash__` is implicitly set to `None`. Sets/dicts hash first and then compare, so `Q` needs both to deduplicate correctly.
हिंदी: Hash पहले, equality बाद में — इसलिए दोनों methods consistent होने चाहिए।

## [Q035. __repr__ vs __str__ output](../../py-practice/01-output-questions/035-repr-vs-str-output.md)

**Q.**

What does each line print?

```python
class Point:
    def __init__(self, x, y): self.x, self.y = x, y
    def __repr__(self): return f"Point(x={self.x}, y={self.y})"
    def __str__(self):  return f"({self.x}, {self.y})"

p = Point(1, 2)
print(p)
print([p])
print(f"{p} {p!r}")
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
class Point:
    def __init__(self, x: int, y: int) -> None:
        self.x, self.y = x, y                   # store coordinates
    def __repr__(self) -> str:
        return f"Point(x={self.x}, y={self.y})" # developer-oriented
    def __str__(self) -> str:
        return f"({self.x}, {self.y})"          # user-oriented

p = Point(1, 2)                                 # build an object

# ============================================
# TEST CASES
# ============================================
print(p)                 # Expected: (1, 2)
print(str(p))            # Expected: (1, 2)
print(repr(p))           # Expected: Point(x=1, y=2)
print([p])               # Expected: [Point(x=1, y=2)]   (containers use repr)
print(f"{p} {p!r}")      # Expected: (1, 2) Point(x=1, y=2)
print("%s %r" % (p, p))  # Expected: (1, 2) Point(x=1, y=2)
print({"k": p})          # Expected: {'k': Point(x=1, y=2)}

class OnlyRepr:
    def __repr__(self) -> str:
        return "OnlyRepr()"                     # str() falls back to this
print(OnlyRepr(), [OnlyRepr()])  # Expected: OnlyRepr() [OnlyRepr()]

class OnlyStr:
    def __str__(self) -> str:
        return "pretty"                         # repr() does NOT fall back to this
o = OnlyStr()
print(o)                 # Expected: pretty
print([o])               # Expected: [<__main__.OnlyStr object at 0x...>]  (address varies)
```

`str()` calls `__str__`, which defaults to `__repr__` if missing; the reverse is not true. `list.__repr__` calls `repr()` on each element.
हिंदी: `__str__` न हो तो `__repr__` चलता है, लेकिन `__repr__` न हो तो default `<object at 0x..>` मिलता है।

## [Q036. Property setter output](../../py-practice/01-output-questions/036-property-setter-output.md)

**Q.**

What is printed, in order?

```python
class Temp:
    def __init__(self, c):
        print("init")
        self.celsius = c
    @property
    def celsius(self):
        print("get")
        return self._c
    @celsius.setter
    def celsius(self, v):
        print("set", v)
        self._c = v

t = Temp(20)
print(t.celsius)
t.celsius = 30
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
class Temp:
    def __init__(self, c: float) -> None:
        print("init")                 # Step 1
        self.celsius = c              # Step 2: goes through the SETTER, not a plain assign
    @property
    def celsius(self) -> float:
        print("get")                  # runs on every read
        return self._c                # backing field
    @celsius.setter
    def celsius(self, v: float) -> None:
        print("set", v)               # runs on every write
        if v < -273.15:               # validation lives here
            raise ValueError("below absolute zero")
        self._c = v                   # store in backing field

# ============================================
# TEST CASES
# ============================================
t = Temp(20)               # Expected: init, set 20
print(t.celsius)           # Expected: get, then 20
t.celsius = 30             # Expected: set 30
print(t.celsius)           # Expected: get, then 30
try:
    t.celsius = -300       # Expected: set -300
except ValueError as e:
    print("ValueError:", e)  # Expected: ValueError: below absolute zero
print(t.celsius)           # Expected: get, then 30 (old value kept)

class RO:
    @property
    def v(self) -> int:
        return 1                         # no setter defined
try:
    RO().v = 2                           # write to read-only property
except AttributeError as e:
    print("AttributeError:", e)          # Expected: AttributeError: property 'v' of 'RO' object has no setter
```

`property` is a data descriptor stored on the class, so it takes priority over the instance `__dict__`. Without a setter, assignment raises `AttributeError`. The setter runs even in `__init__`, so validation always applies.
हिंदी: Property class पर रहती है और instance से ऊपर priority पाती है, इसलिए validation हमेशा चलती है।

## [Q037. @staticmethod vs @classmethod output](../../py-practice/01-output-questions/037-staticmethod-vs-classmethod-output.md)

**Q.**

What does this print? Which class does `cls` refer to?

```python
class Pizza:
    base = "thin"
    def __init__(self, size): self.size = size
    @classmethod
    def big(cls):
        print("cls =", cls.__name__)
        return cls(16)
    @staticmethod
    def area(r): return round(3.14159 * r * r, 2)

class Veg(Pizza):
    base = "thick"

v = Veg.big()
print(type(v).__name__, Pizza.area(2))
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
class Pizza:
    base = "thin"                          # class attribute
    def __init__(self, size: int) -> None:
        self.size = size                   # instance state
    def info(self) -> str:
        return f"instance {self.size} {self.base}"  # needs self
    @classmethod
    def big(cls) -> "Pizza":
        print("classmethod cls =", cls.__name__)    # shows which class called it
        return cls(16)                     # factory: builds the right subclass
    @staticmethod
    def area(r: float) -> float:
        return round(3.14159 * r * r, 2)   # no self/cls needed

class Veg(Pizza):
    base = "thick"                         # override class attribute

# ============================================
# TEST CASES
# ============================================
v = Veg.big()                    # Expected: classmethod cls = Veg
print(type(v).__name__, v.info())  # Expected: Veg instance 16 thick
print(Pizza.area(2), v.area(2))  # Expected: 12.57 12.57
print(Pizza.big().size)          # Expected: classmethod cls = Pizza, then 16
print(Pizza.info(Pizza(8)))      # Expected: instance 8 thin
try:
    Pizza.info()                 # plain method called on class, no instance
except TypeError as e:
    print("TypeError:", e)       # Expected: TypeError: Pizza.info() missing 1 required positional argument: 'self'
```

`Veg.big()` binds `cls` to `Veg`, so `cls(16)` builds a `Veg` — a plain `Pizza(16)` would not. Static methods are never bound, so they work the same via class or instance.
हिंदी: `cls(...)` से subclass का object बनता है, इसलिए classmethod alternative constructors के लिए बेस्ट है।

## [Q038. Decorator stacking order output](../../py-practice/01-output-questions/038-decorator-stacking-order-output.md)

**Q.**

What does this print, and in what order?

```python
def bold(fn):
    print("decorating with bold")
    def w():
        print("bold wrapper running")
        return "<b>" + fn() + "</b>"
    return w

def italic(fn):
    print("decorating with italic")
    def w():
        print("italic wrapper running")
        return "<i>" + fn() + "</i>"
    return w

@bold
@italic
def hi(): return "hi"

print(hi())
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Callable

def bold(fn: Callable[[], str]) -> Callable[[], str]:
    print("decorating with bold")            # runs at definition time
    def w() -> str:
        print("bold wrapper running")        # runs at call time
        return "<b>" + fn() + "</b>"         # wraps the inner result
    return w

def italic(fn: Callable[[], str]) -> Callable[[], str]:
    print("decorating with italic")          # runs at definition time
    def w() -> str:
        print("italic wrapper running")      # runs at call time
        return "<i>" + fn() + "</i>"
    return w

@bold                  # applied second  -> outermost
@italic                # applied first   -> innermost
def hi() -> str:
    return "hi"        # original function

# ============================================
# TEST CASES
# ============================================
# Expected at definition time (before any call):
# decorating with italic
# decorating with bold
print("--- call")
# Expected: --- call
print(hi())
# Expected:
# bold wrapper running
# italic wrapper running
# <b><i>hi</i></b>
```

`@bold @italic def hi` equals `hi = bold(italic(hi))`: italic runs first and returns a wrapper, which bold then wraps. Calling `hi()` enters the outermost wrapper first, then goes inward.
हिंदी: `hi = bold(italic(hi))` — अंदर वाला पहले decorate होता है, बाहर वाला पहले execute होता है।

## [Q039. Decorator without functools.wraps output](../../py-practice/01-output-questions/039-decorator-without-functools-wraps-output.md)

**Q.**

What do `add.__name__` and `add.__doc__` print vs the `functools.wraps` version?

```python
import functools

def log(fn):
    def wrapper(*a, **k):
        """wrapper doc"""
        return fn(*a, **k)
    return wrapper

def log2(fn):
    @functools.wraps(fn)
    def wrapper(*a, **k):
        return fn(*a, **k)
    return wrapper

@log
def add(a, b):
    """Add two numbers."""
    return a + b

@log2
def mul(a, b):
    """Multiply two numbers."""
    return a * b

print(add.__name__, add.__doc__)
print(mul.__name__, mul.__doc__)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import functools                        # provides wraps
import inspect                          # to inspect signatures

def log(fn):
    def wrapper(*a, **k):               # NO wraps -> metadata is wrapper's
        """wrapper doc"""
        return fn(*a, **k)              # call the original
    return wrapper

def log2(fn):
    @functools.wraps(fn)                # copy __name__, __doc__, __wrapped__ etc.
    def wrapper(*a, **k):
        return fn(*a, **k)              # call the original
    return wrapper

@log
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b

@log2
def mul(a: int, b: int) -> int:
    """Multiply two numbers."""
    return a * b

# ============================================
# TEST CASES
# ============================================
print(add.__name__, "|", add.__doc__)   # Expected: wrapper | wrapper doc
print(mul.__name__, "|", mul.__doc__)   # Expected: mul | Multiply two numbers.
print(hasattr(add, "__wrapped__"), mul.__wrapped__.__name__)  # Expected: False mul
print(inspect.signature(add), inspect.signature(mul))
# Expected: (*a, **k) (a: int, b: int) -> int
```

`@log` means `add = log(add)`, so `add` IS `wrapper`. `functools.wraps` copies `__module__`, `__name__`, `__qualname__`, `__doc__`, `__dict__` (and annotations) and sets `__wrapped__`, which `inspect.signature` follows.
हिंदी: `wraps` metadata copy करता है और `__wrapped__` जोड़ता है जिससे `inspect` सही signature दिखाता है।

## [Q040. global vs nonlocal output](../../py-practice/01-output-questions/040-global-vs-nonlocal-output.md)

**Q.**

What does this print, and why does `bad()` fail?

```python
x = 0
def g():
    global x
    x += 1

def outer():
    n = 0
    def inc():
        nonlocal n
        n += 1
    inc(); inc()
    return n

g(); g()
print(x, outer())

def bad():
    x += 1
bad()
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
x = 0                              # module-level variable

def g() -> None:
    global x                       # bind name x to the module scope
    x += 1                         # modifies the global

def outer() -> int:
    n = 0                          # enclosing-function variable
    def inc() -> None:
        nonlocal n                 # bind n to outer's n
        n += 1                     # modifies outer's n
    inc(); inc()                   # call twice
    return n                       # returns 2

def bad() -> None:
    try:
        x += 1                     # assignment makes x LOCAL -> read before assign fails
    except UnboundLocalError as e:
        print("UnboundLocalError:", e)

# ============================================
# TEST CASES
# ============================================
g(); g()                           # global x becomes 2
print(x, outer())                  # Expected: 2 2
bad()
# Expected: UnboundLocalError: cannot access local variable 'x' where it is not associated with a value

def outer2() -> int:
    n = 0
    def inc() -> None:
        n = 5                      # creates a NEW local n, outer's n untouched
    inc()
    return n
print(outer2())                    # Expected: 0

try:
    exec("nonlocal q")             # nonlocal needs an enclosing function
except SyntaxError as e:
    print("SyntaxError:", e.msg)   # Expected: SyntaxError: nonlocal declaration not allowed at module level
```

The compiler decides scope per function: any assignment to a name (without `global`/`nonlocal`) makes it local for the whole function body, so reading it earlier raises `UnboundLocalError`. The 3.13 message is "cannot access local variable ... where it is not associated with a value".
हिंदी: पूरा function compile होते समय तय हो जाता है कि नाम local है — इसलिए assign से पहले read करने पर error आता है।

## [Q041. LEGB scope output](../../py-practice/01-output-questions/041-legb-scope-output.md)

**Q.**

What does this print? Pay attention to the class body.

```python
x = "global"
def outer():
    x = "enclosing"
    def inner():
        print(x)
    inner()
    class K:
        x = "class"
        def m(self): return x
        y = x
    print(K().m(), K.y)
outer()
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
x = "global"                          # G: module scope
def outer() -> None:
    x = "enclosing"                   # E: enclosing function scope
    def inner() -> None:
        print(x)                      # no local x -> finds E
    inner()                           # prints enclosing
    class K:
        x = "class"                   # class-body local
        def m(self) -> str:
            return x                  # methods skip class scope -> finds E
        y = x                         # class body itself sees class x
        z = [x for _ in range(1)]     # comprehension in class body skips class scope too
    print(K().m(), K.y, K.z)

# ============================================
# TEST CASES
# ============================================
outer()
# Expected:
# enclosing
# enclosing class ['enclosing']

print(len)                            # B: built-in. Expected: <built-in function len>
len = "shadowed"                      # G now hides the builtin
print(len)                            # Expected: shadowed
del len                               # remove the shadow
print(len)                            # Expected: <built-in function len>

def f() -> None:
    try:
        print(a)                      # `a` is assigned below -> local for the whole function
    except UnboundLocalError as e:
        print("UnboundLocalError:", e)
    a = 1
a = "module"
f()
# Expected: UnboundLocalError: cannot access local variable 'a' where it is not associated with a value
```

Method bodies and comprehensions are separate function scopes that look outward through enclosing FUNCTION scopes, skipping class bodies. (PEP 709 inlines comprehensions in 3.12+, but class-body scope is still skipped; the result above was run on 3.13.)
हिंदी: Class body सिर्फ़ अपने code के लिए scope है — methods और comprehension उसे नहीं देखते।

## [Q042. try/except/else/finally order output](../../py-practice/01-output-questions/042-try-except-else-finally-order-output.md)

**Q.**

What does `run("ok")`, `run("err")` and `run("ret")` print?

```python
def run(mode):
    try:
        print("try")
        if mode == "err": raise ValueError("boom")
        if mode == "ret": return "from try"
    except ValueError:
        print("except")
        return "from except"
    else:
        print("else")
        return "from else"
    finally:
        print("finally")

for m in ("ok", "err", "ret"):
    print("->", run(m))
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
def run(mode: str) -> str:
    try:
        print("try")                      # always first
        if mode == "err":
            raise ValueError("boom")      # jumps to except
        if mode == "ret":
            return "from try"             # returns, but finally still runs; else is skipped
    except ValueError:
        print("except")                   # only on ValueError
        return "from except"
    else:
        print("else")                     # only when try completed normally
        return "from else"
    finally:
        print("finally")                  # runs before the function actually returns

# ============================================
# TEST CASES
# ============================================
for m in ("ok", "err", "ret"):
    print("->", run(m))
# Expected:
# try
# else
# finally
# -> from else
# try
# except
# finally
# -> from except
# try
# finally
# -> from try

def e2() -> None:
    try:
        raise KeyError("k")               # not a ValueError -> no handler matches
    except ValueError:
        print("no match")
    else:
        print("else")
    finally:
        print("finally runs, then KeyError propagates")
try:
    e2()
except KeyError as e:
    print("caught", repr(e))
# Expected:
# finally runs, then KeyError propagates
# caught KeyError('k')
```

The return value is computed first, then `finally` executes, then the function returns. `else` is skipped when `try` exits via `return` or an exception. Exceptions raised inside `else` are NOT caught by the sibling `except`.
हिंदी: Return value पहले तय होती है, फिर `finally` चलता है, तब function वाकई return करता है।

## [Q043. finally Overriding return Output](../../py-practice/01-output-questions/043-finally-overriding-return-output.md)

**Q.**

What will the following code print?

```python
def f() -> int:
    try:
        return 1
    finally:
        return 2

def g() -> str:
    try:
        raise ValueError("boom")
    finally:
        return "swallowed"

def h() -> list:
    x = [1]
    try:
        return x
    finally:
        x.append(2)

def k() -> int:
    n = 1
    try:
        return n
    finally:
        n = 99

print(f())
print(g())
print(h())
print(k())
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

def f() -> int:
    try:
        return 1              # Step 1: return value 1 is computed and parked
    finally:
        return 2              # Step 2: finally runs and its return REPLACES the parked 1

def g() -> str:
    try:
        raise ValueError("boom")  # Step 1: exception is pending
    finally:
        return "swallowed"    # Step 2: return inside finally cancels the exception

def h() -> list:
    x = [1]                   # a mutable list
    try:
        return x              # Step 1: the reference to the list is parked
    finally:
        x.append(2)           # Step 2: mutates the SAME object -> caller sees [1, 2]

def k() -> int:
    n = 1                     # an immutable int
    try:
        return n              # Step 1: value 1 is parked (already evaluated)
    finally:
        n = 99                # Step 2: rebinding the name does not change the parked value

# ============================================
# TEST CASES
# ============================================
print(f())   # Expected: 2
print(g())   # Expected: swallowed   (no ValueError escapes)
print(h())   # Expected: [1, 2]
print(k())   # Expected: 1
```

The return value of `try` is evaluated first, then `finally` runs, and only then the function exits. A `return` in `finally` overrides everything; a mutation in `finally` is visible (same object), but rebinding a name is not. Python 3.14 emits a SyntaxWarning for `return` in `finally` (PEP 765); 3.13 stays silent.
हिंदी: `try` की value पहले तय होती है, फिर `finally` चलता है; mutate करो तो दिखता है, rebind करो तो नहीं।

## [Q044. Exception Chaining (raise from) Output](../../py-practice/01-output-questions/044-exception-chaining-raise-from-output.md)

**Q.**

What do the three `print` lines output?

```python
try:
    try:
        int("abc")
    except ValueError as e:
        raise RuntimeError("wrapped") from e
except RuntimeError as err:
    print(repr(err), "|", repr(err.__cause__), "|", err.__suppress_context__)

try:
    try:
        1 / 0
    except ZeroDivisionError:
        raise KeyError("k")
except KeyError as err:
    print(repr(err.__context__), "|", err.__cause__, "|", err.__suppress_context__)

try:
    try:
        1 / 0
    except ZeroDivisionError:
        raise KeyError("k") from None
except KeyError as err:
    print(repr(err.__context__), "|", err.__cause__, "|", err.__suppress_context__)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import sys                                    # to print tracebacks to stdout
import traceback                              # to show the chained traceback text

# Case 1: explicit chaining
try:
    try:
        int("abc")                            # Step 1: raises ValueError
    except ValueError as e:
        raise RuntimeError("wrapped") from e  # Step 2: sets __cause__ = e (and suppress_context=True)
except RuntimeError as err:
    print(repr(err), "|", repr(err.__cause__), "|", err.__suppress_context__)

# Case 2: implicit chaining
try:
    try:
        1 / 0                                 # Step 1: raises ZeroDivisionError
    except ZeroDivisionError:
        raise KeyError("k")                   # Step 2: only __context__ is set automatically
except KeyError as err:
    print(repr(err.__context__), "|", err.__cause__, "|", err.__suppress_context__)

# Case 3: suppress with from None
try:
    try:
        1 / 0
    except ZeroDivisionError:
        raise KeyError("k") from None         # Step 3: __cause__ None, __suppress_context__ True
except KeyError as err:
    print(repr(err.__context__), "|", err.__cause__, "|", err.__suppress_context__)

# ============================================
# TEST CASES (real output, Python 3.13)
# ============================================
# Line 1: RuntimeError('wrapped') | ValueError("invalid literal for int() with base 10: 'abc'") | True
# Line 2: ZeroDivisionError('division by zero') | None | False
# Line 3: ZeroDivisionError('division by zero') | None | True
```

`from e` stores `__cause__` and flips `__suppress_context__` to True, so the traceback says "direct cause of". Without `from`, Python still stores `__context__` and prints "During handling of the above exception...". `from None` keeps `__context__` but hides it from the traceback.
हिंदी: `from` cause set करता है, बिना `from` के context अपने-आप जुड़ता है, `from None` display बंद करता है।

## [Q045. with Statement and __exit__ Suppression Output](../../py-practice/01-output-questions/045-with-statement-exit-suppression-output.md)

**Q.**

What will this code print?

```python
class Quiet:
    def __enter__(self):
        print("enter")
        return self
    def __exit__(self, et, ev, tb):
        print("exit", et.__name__ if et else None)
        return et is ValueError          # True only for ValueError

with Quiet():
    print("body")
    raise ValueError("hidden")
    print("never")
print("after 1")

try:
    with Quiet():
        raise KeyError("shown")
except KeyError as e:
    print("caught", repr(e))
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from types import TracebackType               # for type hints

class Quiet:
    def __enter__(self) -> "Quiet":
        print("enter")                        # Step 1: runs when entering the with block
        return self                           # value bound to `as` target
    def __exit__(self, et: type[BaseException] | None,
                 ev: BaseException | None,
                 tb: TracebackType | None) -> bool:
        print("exit", et.__name__ if et else None)  # Step 3: always runs, gets exception info
        return et is ValueError               # Step 4: True -> suppress, False -> re-raise

with Quiet():
    print("body")                             # Step 2: body runs
    raise ValueError("hidden")                # exception -> goes to __exit__, gets suppressed
    print("never")                            # skipped: body stops at the raise
print("after 1")                              # runs because ValueError was suppressed

try:
    with Quiet():
        raise KeyError("shown")               # __exit__ returns False -> KeyError propagates
except KeyError as e:
    print("caught", repr(e))                  # outer handler sees it

# ============================================
# TEST CASES (real output, Python 3.13)
# ============================================
# enter
# body
# exit ValueError
# after 1
# enter
# exit KeyError
# caught KeyError('shown')
```

`with` calls `__exit__(type, value, tb)` even on error; its return value decides the fate of the exception. Falsy/None means re-raise (the default), truthy means swallow and continue after the `with`. A suppressed `return` or error in the body means code after the `raise` never runs.
हिंदी: `with` error पर भी `__exit__` बुलाता है; return value तय करती है कि exception दबेगा या आगे जाएगा।

## [Q046. *args/**kwargs Unpacking Output](../../py-practice/01-output-questions/046-args-kwargs-unpacking-output.md)

**Q.**

What will this code print?

```python
def show(*args, **kwargs):
    print(args, kwargs)

nums = [1, 2, 3]
d = {"x": 1, "y": 2}

show(1, 2, a=3)
show(*nums, **d)
show(*"ab", *[3], **{"k": 1}, z=2)
print([*nums, *"hi"])
print({**d, "y": 20, "z": 3})

def f(a, b=2, *rest, c, d=4, **kw):
    return a, b, rest, c, d, kw

print(f(1, c=3))
print(f(1, 2, 3, 4, c=5, e=6))

try:
    show(**{"a": 1}, **{"a": 2})
except TypeError as e:
    print("TypeError:", e)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

def show(*args: int, **kwargs: int) -> None:
    print(args, kwargs)                       # args is a tuple, kwargs is a dict

nums = [1, 2, 3]                              # list to unpack
d = {"x": 1, "y": 2}                          # dict to unpack

show(1, 2, a=3)                               # Step 1: plain call -> packed
show(*nums, **d)                              # Step 2: unpack list + dict into the call
show(*"ab", *[3], **{"k": 1}, z=2)            # Step 3: multiple unpackings allowed; str unpacks to chars
print([*nums, *"hi"])                         # Step 4: unpack inside a list literal
print({**d, "y": 20, "z": 3})                 # Step 5: dict merge, later keys win

def f(a, b=2, *rest, c, d=4, **kw):           # c is keyword-only (after *rest)
    return a, b, rest, c, d, kw               # return everything to inspect

print(f(1, c=3))                              # Step 6: defaults fill b, d
print(f(1, 2, 3, 4, c=5, e=6))                # Step 7: 3,4 -> rest; e -> kw

try:
    show(**{"a": 1}, **{"a": 2})              # Step 8: duplicate key across ** unpackings
except TypeError as e:
    print("TypeError:", e)                    # error, NOT a silent override

# ============================================
# TEST CASES (real output, Python 3.13)
# ============================================
# (1, 2) {'a': 3}
# (1, 2, 3) {'x': 1, 'y': 2}
# ('a', 'b', 3) {'k': 1, 'z': 2}
# [1, 2, 3, 'h', 'i']
# {'x': 1, 'y': 20, 'z': 3}
# (1, 2, (), 3, 4, {})
# (1, 2, (3, 4), 5, 4, {'e': 6})
# TypeError: __main__.show() got multiple values for keyword argument 'a'
#   (message prefix like "__main__.show()" vs "show()" varies by Python version)
```

`*` unpacks any iterable (strings too) into positionals; `**` unpacks a mapping into keywords, and a duplicate key raises `TypeError` in calls. In dict literals `{**a, **b}` the later value wins instead. Parameters after `*rest` are keyword-only, so `c` must be passed by name.
हिंदी: Call में duplicate keyword = error, dict literal में बाद वाली value जीतती है; `*rest` के बाद वाले parameters सिर्फ नाम से मिलते हैं।

## [Q047. zip with Unequal Lengths Output](../../py-practice/01-output-questions/047-zip-unequal-lengths-output.md)

**Q.**

What will this code print?

```python
a = [1, 2, 3]
b = ["x", "y"]

print(list(zip(a, b)))

it = iter(a)
print(list(zip(it, b)))
print(list(it))

it = iter(a)
print(list(zip(b, it)))
print(list(it))

try:
    print(list(zip(a, b, strict=True)))
except ValueError as e:
    print("ValueError:", e)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from itertools import zip_longest             # pads the shorter input

a = [1, 2, 3]                                 # 3 items
b = ["x", "y"]                                # 2 items

print(list(zip(a, b)))                        # Step 1: stops at 2 pairs, 3 is dropped

it = iter(a)                                  # one-shot iterator over a
print(list(zip(it, b)))                       # Step 2: zip pulls 3 from `it` BEFORE finding b exhausted
print(list(it))                               # 3 was consumed and lost -> empty

it = iter(a)                                  # fresh iterator
print(list(zip(b, it)))                       # Step 3: b is exhausted first, so `it` is not touched again
print(list(it))                               # 3 is still available

try:
    print(list(zip(a, b, strict=True)))       # Step 4: 3.10+ strict=True raises on length mismatch
except ValueError as e:
    print("ValueError:", e)                   # message names the shorter argument

print(list(zip_longest(a, b, fillvalue="-"))) # Step 5: pad instead of truncate

# ============================================
# TEST CASES (real output, Python 3.13)
# ============================================
# [(1, 'x'), (2, 'y')]
# [(1, 'x'), (2, 'y')]
# []
# [('x', 1), ('y', 2)]
# [3]
# ValueError: zip() argument 2 is shorter than argument 1
# [(1, 'x'), (2, 'y'), (3, '-')]
```

Each `zip` step calls `next()` on every input in order and stops at the first `StopIteration`. In `zip(it, b)` the iterator `it` yields 3 first, then `b` is exhausted, so 3 is gone. Put the shorter/known-length iterable first, or use `strict=True`.
हिंदी: `zip` हर step पर क्रम से `next()` बुलाता है — इसलिए `zip(it, b)` में 3 खो जाता है।

## [Q048. enumerate and reversed Output](../../py-practice/01-output-questions/048-enumerate-and-reversed-output.md)

**Q.**

What will this code print?

```python
s = ["a", "b", "c"]

print(list(enumerate(s, start=1)))
print(list(reversed(s)))
print(list(enumerate(reversed(s))))
print(list(reversed(list(enumerate(s)))))

try:
    reversed(enumerate(s))
except TypeError as e:
    print("TypeError:", e)

r = reversed(s)
print(list(r), list(r))
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
s = ["a", "b", "c"]                           # a plain list (a sequence)

print(list(enumerate(s, start=1)))            # Step 1: indices start at 1

print(list(reversed(s)))                      # Step 2: reverse iterator over the list

print(list(enumerate(reversed(s))))           # Step 3: index counts the NEW order (0 is 'c')

print(list(reversed(list(enumerate(s)))))     # Step 4: keep ORIGINAL indexes, reversed order

try:
    reversed(enumerate(s))                    # Step 5: enumerate object is not a sequence
except TypeError as e:
    print("TypeError:", e)                    # cannot reverse an iterator

r = reversed(s)                               # Step 6: reversed() returns a one-shot iterator
print(list(r), list(r))                       # second list() is empty: already exhausted

n = len(s)                                    # keep original indexes without building a list
print([(n - 1 - i, v) for i, v in enumerate(reversed(s))])  # same as Step 4

# ============================================
# TEST CASES (real output, Python 3.13)
# ============================================
# [(1, 'a'), (2, 'b'), (3, 'c')]
# ['c', 'b', 'a']
# [(0, 'c'), (1, 'b'), (2, 'a')]
# [(2, 'c'), (1, 'b'), (0, 'a')]
# TypeError: 'enumerate' object is not reversible
# ['c', 'b', 'a'] []
# [(2, 'c'), (1, 'b'), (0, 'a')]
```

`enumerate(reversed(s))` numbers items in the new order, while `reversed(list(enumerate(s)))` keeps the original index with each item. `reversed()` raises `TypeError` for sets and iterators, and dicts are reversible only since 3.8 (by key insertion order).
हिंदी: `enumerate(reversed(s))` नए order में गिनता है, `reversed(list(enumerate(s)))` पुराने index रखता है।

## [Q049. any/all with Empty Iterables Output](../../py-practice/01-output-questions/049-any-all-empty-iterables-output.md)

**Q.**

What will this code print?

```python
print(any([]), all([]))
print(any([0, "", None]), all([1, "a", True]))
print(any([[]]), all([[]]))
print(all(x > 5 for x in []))

def noisy():
    for i in [0, 1, 2]:
        print("check", i)
        yield i

print(any(noisy()))
print(all(noisy()))
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

print(any([]), all([]))                       # Step 1: empty -> False True (vacuous truth)
print(any([0, "", None]), all([1, "a", True]))  # Step 2: all falsy -> any False; all truthy -> all True
print(any([[]]), all([[]]))                   # Step 3: the item is [] (falsy) -> False False
print(all(x > 5 for x in []))                 # Step 4: no elements to fail -> True

def noisy():
    for i in [0, 1, 2]:                       # yields 0, 1, 2
        print("check", i)                     # shows how far evaluation goes
        yield i                               # lazily produce next value

print(any(noisy()))                           # Step 5: stops at first truthy (1) -> never checks 2
print(all(noisy()))                           # Step 6: stops at first falsy (0) -> only checks 0

# ============================================
# TEST CASES (real output, Python 3.13)
# ============================================
# False True
# False True
# False False
# True
# check 0
# check 1
# True
# check 0
# False
```

`any` returns True on the first truthy item, `all` returns False on the first falsy item; with no items there is nothing to trigger either, so the defaults are `False` and `True`. `[[]]` has one item, an empty list, which is falsy. Generators are consumed only as far as needed.
हिंदी: `any` पहला truthy मिलते ही रुकता है, `all` पहला falsy मिलते ही; खाली हो तो default False / True।

## [Q050. for/while else Clause Output](../../py-practice/01-output-questions/050-for-while-else-clause-output.md)

**Q.**

What will this code print?

```python
for i in range(3):
    print("i", i)
else:
    print("for-else ran")

for i in range(3):
    if i == 1:
        break
else:
    print("never printed")
print("after break")

n = 0
while n < 2:
    n += 1
else:
    print("while-else ran, n =", n)

for i in []:
    pass
else:
    print("empty loop still runs else")

for i in range(3):
    if i == 1:
        continue
else:
    print("continue does not skip else")
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

for i in range(3):                            # Step 1: loop runs 0, 1, 2
    print("i", i)                             # prints each value
else:
    print("for-else ran")                     # no break happened -> else runs

for i in range(3):                            # Step 2: loop with a break
    if i == 1:
        break                                 # break skips the else block
else:
    print("never printed")                    # skipped
print("after break")                          # normal code continues

n = 0                                         # Step 3: while-else works the same way
while n < 2:
    n += 1                                    # condition becomes False after 2 rounds
else:
    print("while-else ran, n =", n)           # condition ended the loop -> else runs

for i in []:                                  # Step 4: zero iterations
    pass
else:
    print("empty loop still runs else")       # no break -> else runs

for i in range(3):                            # Step 5: continue is not a break
    if i == 1:
        continue
else:
    print("continue does not skip else")      # runs

# ============================================
# TEST CASES (real output, Python 3.13)
# ============================================
# i 0
# i 1
# i 2
# for-else ran
# after break
# while-else ran, n = 2
# empty loop still runs else
# continue does not skip else
```

`else` is attached to the loop and runs when the iterator is exhausted (or the `while` condition turns False). Only `break` jumps past it; a `return` or exception leaves the function entirely, so the else does not run either.
हिंदी: `else` loop के पूरा होने पर चलता है; सिर्फ `break` (या `return`/exception) इसे skip करता है।
