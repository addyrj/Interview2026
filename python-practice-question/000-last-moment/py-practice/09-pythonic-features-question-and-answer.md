# Pythonic Features Q&A

## Important scenario Q&A

**Q. A sorting key calls an expensive computation multiple times outside the sort. How do you simplify it?**

**A.** Compute required keys within the sort or precompute them once when reused. Measure representative data and preserve tie behavior.

## [Q241. Comprehensions — 10 Examples](../../py-practice/09-pythonic-features/241-comprehensions-10-examples.md)

**Q.**

Show 10 useful comprehension patterns: list, filter, if/else, nested, dict, set, generator, flatten, transpose and dict inversion.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
nums = [1, 2, 3, 4, 5, 6]                                   # sample data

print([n * n for n in nums])                                # 1. map          -> [1, 4, 9, 16, 25, 36]
print([n for n in nums if n % 2 == 0])                      # 2. filter       -> [2, 4, 6]
print(["even" if n % 2 == 0 else "odd" for n in nums])      # 3. if/else (BEFORE for) -> ['odd', 'even', 'odd', 'even', 'odd', 'even']
print([(x, y) for x in (1, 2) for y in "ab"])               # 4. nested loops -> [(1, 'a'), (1, 'b'), (2, 'a'), (2, 'b')]
print({n: n ** 2 for n in nums[:3]})                        # 5. dict comp    -> {1: 1, 2: 4, 3: 9}
print({n % 3 for n in nums})                                # 6. set comp     -> {0, 1, 2}
print(sum(n * n for n in nums))                             # 7. generator expr (no list built) -> 91
matrix = [[1, 2, 3], [4, 5, 6]]                             # sample 2x3 matrix
print([v for row in matrix for v in row])                   # 8. flatten      -> [1, 2, 3, 4, 5, 6]
print([[row[i] for row in matrix] for i in range(3)])       # 9. transpose    -> [[1, 4], [2, 5], [3, 6]]
print({v: k for k, v in {"a": 1, "b": 2}.items()})          # 10. invert dict -> {1: 'a', 2: 'b'}

# ============================================
# TEST CASES
# ============================================
words = ["apple", "Bob", "cat"]                             # sample words
print([w.upper() for w in words if len(w) > 2])             # Expected: ['APPLE', 'BOB', 'CAT']
print([c for c in "hello" if c not in "aeiou"])             # Expected: ['h', 'l', 'l']
print(list(zip(*matrix)))                                   # Expected: [(1, 4), (2, 5), (3, 6)]
```

`if` at the END filters items; `if/else` at the START chooses the value. Loops read left-to-right in the same order as nested `for` statements. Since Python 3, the loop variable does NOT leak out of the comprehension.
हिंदी: सिर्फ `if` आख़िर में (filter), `if/else` शुरू में (value चुनना) — loop variable बाहर leak नहीं होता।

## [Q242. Unpacking — 10 Examples](../../py-practice/09-pythonic-features/242-unpacking-10-examples.md)

**Q.**

Show 10 unpacking patterns: tuple, swap, star-rest, middle, nested, in function calls, dict merge, in loops, ignoring values and star in literals.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
a, b = (1, 2)                                   # 1. basic tuple unpacking
print(a, b)                                     # Expected: 1 2

a, b = b, a                                     # 2. swap without temp variable
print(a, b)                                     # Expected: 2 1

first, *rest = [1, 2, 3, 4]                     # 3. star collects the rest
print(first, rest)                              # Expected: 1 [2, 3, 4]

head, *mid, tail = "abcde"                      # 4. star in the middle (works on strings)
print(head, mid, tail)                          # Expected: a ['b', 'c', 'd'] e

(x, y), z = (1, 2), 3                           # 5. nested unpacking
print(x, y, z)                                  # Expected: 1 2 3

def add(p: int, q: int, r: int) -> int:         # 6. function taking 3 args
    return p + q + r                            # return the sum
print(add(*[1, 2, 3]))                          # Expected: 6  (* spreads a list into args)
print(add(**{"p": 1, "q": 2, "r": 3}))          # Expected: 6  (** spreads a dict into kwargs)

d = {**{"a": 1, "b": 2}, **{"b": 9, "c": 3}}    # 7. merge dicts (later wins)
print(d)                                        # Expected: {'a': 1, 'b': 9, 'c': 3}

for i, (name, age) in enumerate([("A", 20), ("B", 30)]):  # 8. unpack inside a for loop
    print(i, name, age)                         # Expected: 0 A 20  then  1 B 30

_, keep, *_ = [10, 20, 30, 40]                  # 9. `_` means "ignore this"
print(keep)                                     # Expected: 20

print([*range(3), *"ab"])                       # 10. star inside a literal -> Expected: [0, 1, 2, 'a', 'b']

# ============================================
# TEST CASES
# ============================================
*init, last = (1, 2, 3)                         # star always produces a LIST
print(init, last)                               # Expected: [1, 2] 3
only, *empty = [7]                              # star can capture nothing
print(only, empty)                              # Expected: 7 []
```

Python iterates the right side and matches items to targets by position; one starred target absorbs the leftover items as a list. The number of non-starred targets must fit, otherwise `ValueError`.
हिंदी: Right side को iterate करके position से match होता है — star बचे हुए items को list बना देता है।

## [Q243. Advanced f-strings](../../py-practice/09-pythonic-features/243-advanced-f-strings.md)

**Q.**

Show advanced f-string features: format specs (width, precision, thousands, percent), alignment, `!r`, the `=` debug specifier, nested fields, datetime formatting and (3.12+) reusing quotes inside the expression.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from datetime import datetime                        # for date formatting

pi = 3.14159265                                      # float sample
n = 1234567                                          # int sample
name = "Ana"                                         # string sample

print(f"{pi:.2f}")                                   # Expected: 3.14        (2 decimals)
print(f"{n:,}")                                      # Expected: 1,234,567   (thousands sep)
print(f"{0.256:.1%}")                                # Expected: 25.6%       (percent)
print(f"{n:_}")                                      # Expected: 1_234_567   (underscore sep)
print(f"[{name:>6}]")                                # Expected: [   Ana]    (right-align, width 6)
print(f"[{name:<6}]")                                # Expected: [Ana   ]    (left-align)
print(f"[{name:^7}]")                                # Expected: [  Ana  ]   (center)
print(f"[{name:*^9}]")                               # Expected: [***Ana***] (fill char)
print(f"{255:#x} {255:08b} {255:o}")                 # Expected: 0xff 11111111 377
print(f"{name!r}")                                   # Expected: 'Ana'       (repr)
x = 42                                               # variable for debug demo
print(f"{x=} {x * 2=}")                              # Expected: x=42 x * 2=84

width, prec = 10, 3                                  # nested field values
print(f"[{pi:{width}.{prec}f}]")                     # Expected: [     3.142] (spec itself uses fields)

dt = datetime(2026, 11, 12, 9, 5)                    # fixed date for stable output
print(f"{dt:%Y-%m-%d %H:%M}")                        # Expected: 2026-11-12 09:05

# ============================================
# TEST CASES
# ============================================
d = {"k": "v"}                                       # dict sample
print(f"{d["k"]}")                                   # Expected: v  (3.12+: same quotes allowed)
print(f"{'yes' if x > 40 else 'no'}")                # Expected: yes (any expression works)
print(f"{{literal}} {x}")                            # Expected: {literal} 42 (double braces escape)
```

The spec mini-language is `[[fill]align][sign][#][0][width][,|_][.precision][type]`. f-strings are evaluated at runtime and call `format(value, spec)`. Python 3.12 (PEP 701) lets you reuse quotes, nest f-strings and span lines inside `{}`.
हिंदी: spec = fill, align, width, `,`, `.precision`, type — Python 3.12 से अंदर वही quotes भी चल जाते हैं।

## [Q244. Walrus Operator (:=)](../../py-practice/09-pythonic-features/244-walrus-operator.md)

**Q.**

What is the walrus operator `:=`? Show it in `if`, `while` and comprehensions, and explain when NOT to use it.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import re                                           # for regex demo

# 1. In an if: use the match without calling twice
text = "order-1234 shipped"                         # sample text
if (m := re.search(r"\d+", text)) is not None:      # assign AND test in one go
    print(m.group())                                # Expected: 1234

# 2. In a while: read chunks until empty
data = iter(["a", "b", "c", ""])                    # fake stream; "" means end
while (chunk := next(data)) != "":                  # assign then compare
    print(chunk, end=" ")                           # Expected: a b c
print()                                             # newline

# 3. In a comprehension: compute once, reuse in filter AND output
def slow_sq(n: int) -> int:                         # pretend expensive function
    return n * n                                    # square it
res = [y for n in range(6) if (y := slow_sq(n)) > 5]  # call slow_sq once per item
print(res)                                          # Expected: [9, 16, 25]

# ============================================
# TEST CASES
# ============================================
if (n := len("hello")) > 3:                         # n stays available after the if
    print(f"long ({n})")                           # Expected: long (5)
print(n)                                            # Expected: 5
print((x := 10) + x)                                # Expected: 20
```

`(name := expr)` evaluates `expr`, binds it to `name` in the CURRENT scope, then yields the value. The walrus needs parentheses in most places and cannot be used as a bare statement.
हिंदी: `(name := expr)` expr चलाकर name में रखता है और वही value लौटाता है — अकेले statement में नहीं चलता।

## [Q245. match/case (Structural Pattern Matching)](../../py-practice/09-pythonic-features/245-match-case-structural-pattern-matching.md)

**Q.**

Use `match/case` (Python 3.10+) to handle: literals, `|` alternatives, sequence patterns, dict (mapping) patterns, class patterns, guards (`if`), and a wildcard default.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from dataclasses import dataclass                    # for class patterns

@dataclass                                           # auto __init__ + __match_args__
class Point:                                         # simple 2D point
    x: int                                           # x coordinate
    y: int                                           # y coordinate

def describe(obj: object) -> str:                    # classify any object
    match obj:                                       # Step 1: subject to match
        case 0 | 1:                                  # literal alternatives with |
            return "zero or one"                     # matched 0 or 1
        case int(n) if n < 0:                        # class pattern + guard
            return f"negative {n}"                   # n is bound by the pattern
        case str() as s:                             # any str, bind to s
            return f"string {s!r}"                   # report it
        case [x]:                                    # sequence of exactly 1 item
            return f"one item {x}"                   # bind that item
        case [first, *rest]:                         # sequence with >= 1 items
            return f"first={first} rest={rest}"      # star collects rest
        case {"type": "user", "name": name}:         # mapping pattern (extra keys ok)
            return f"user {name}"                    # bind name from dict
        case Point(x=0, y=0):                        # class pattern with keywords
            return "origin"                          # point at 0,0
        case Point(x, y):                            # positional via __match_args__
            return f"point {x},{y}"                  # bind x and y
        case _:                                      # wildcard = default
            return "unknown"                         # nothing matched

# ============================================
# TEST CASES
# ============================================
print(describe(1))                                   # Expected: zero or one
print(describe(-5))                                  # Expected: negative -5
print(describe("hi"))                                # Expected: string 'hi'
print(describe([9]))                                 # Expected: one item 9
print(describe([1, 2, 3]))                           # Expected: first=1 rest=[2, 3]
print(describe({"type": "user", "name": "Ana"}))     # Expected: user Ana
print(describe(Point(0, 0)))                         # Expected: origin
print(describe(Point(3, 4)))                         # Expected: point 3,4
print(describe(3.5))                                 # Expected: unknown
```

Cases are tried top-to-bottom; the first matching pattern (and passing guard) wins. A bare name captures; dotted names/literals compare. `str`/`bytes` are NOT treated as sequences, so `"hi"` never hits `[first, *rest]`.
हिंदी: ऊपर से नीचे पहला match जीतता है — plain name capture करता है, तुलना नहीं।

## [Q246. dataclasses — 5 Examples](../../py-practice/09-pythonic-features/246-dataclasses-5-examples.md)

**Q.**

Show 5 `@dataclass` features: basic auto methods, defaults with `field(default_factory=...)`, `frozen=True`, `__post_init__`, and `order=True` / `asdict`.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from dataclasses import dataclass, field, asdict      # Step 1: imports

@dataclass                                            # Example 1: basic
class User:                                           # simple record
    name: str                                         # required field
    age: int = 0                                      # field with default

u = User("Ana", 30)                                   # __init__ generated
print(u)                                              # Expected: User(name='Ana', age=30)
print(u == User("Ana", 30))                           # Expected: True  (__eq__ compares fields)

@dataclass                                            # Example 2: mutable default
class Team:                                           # team has a list of members
    members: list[str] = field(default_factory=list)  # NEW list per instance
t1, t2 = Team(), Team()                               # two teams
t1.members.append("x")                                # mutate only t1
print(t1.members, t2.members)                         # Expected: ['x'] []

@dataclass(frozen=True)                               # Example 3: immutable (and hashable)
class Point:                                          # frozen point
    x: int                                            # x
    y: int                                            # y
p = Point(1, 2)                                       # create
try:                                                  # try to mutate
    p.x = 5                                           # not allowed
except Exception as e:                                # FrozenInstanceError
    print(type(e).__name__)                           # Expected: FrozenInstanceError
print({p: "ok"})                                      # Expected: {Point(x=1, y=2): 'ok'} (hashable)

@dataclass                                            # Example 4: __post_init__
class Rect:                                           # rectangle
    w: int                                            # width
    h: int                                            # height
    area: int = field(init=False)                     # computed, not an init arg
    def __post_init__(self) -> None:                  # runs after __init__
        self.area = self.w * self.h                   # derive area
print(Rect(3, 4))                                     # Expected: Rect(w=3, h=4, area=12)

@dataclass(order=True)                                # Example 5: ordering + asdict
class Ver:                                            # version tuple
    major: int                                        # compared first
    minor: int                                        # compared second
print(Ver(1, 2) < Ver(1, 10))                         # Expected: True
print(asdict(u))                                      # Expected: {'name': 'Ana', 'age': 30}

# ============================================
# TEST CASES
# ============================================
print(sorted([Ver(2, 0), Ver(1, 5), Ver(1, 1)]))      # Expected: [Ver(major=1, minor=1), Ver(major=1, minor=5), Ver(major=2, minor=0)]
```

The decorator reads `__annotations__` and writes methods onto the class. `frozen=True` blocks `__setattr__` and (with `eq=True`) adds `__hash__`. `order=True` compares fields as a tuple in declaration order.
हिंदी: Decorator annotations पढ़कर methods जोड़ता है — `frozen` से immutable + hashable, `order` से तुलना।

## [Q247. typing: Protocol, TypedDict, Literal](../../py-practice/09-pythonic-features/247-typing-protocol-typeddict-literal.md)

**Q.**

Explain and demo `Protocol` (structural typing / duck typing), `TypedDict` (typed dict shapes) and `Literal` (restrict to exact values). Do they enforce anything at runtime?

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Literal, NotRequired, Protocol, TypedDict, get_args, runtime_checkable  # imports

@runtime_checkable                                    # allows isinstance() on the Protocol
class Speaker(Protocol):                              # Step 1: structural interface
    def speak(self) -> str: ...                       # any class with speak() -> str fits

class Dog:                                            # NOT inheriting from Speaker
    def speak(self) -> str:                           # has the right method
        return "woof"                                 # dog sound

class Rock:                                           # has no speak()
    pass                                              # nothing here

def talk(s: Speaker) -> str:                          # accepts anything Speaker-shaped
    return s.speak()                                  # call the protocol method

class UserDict(TypedDict):                            # Step 2: dict shape
    id: int                                           # required key
    name: str                                         # required key
    email: NotRequired[str]                           # optional key (3.11+)

Mode = Literal["r", "w", "a"]                         # Step 3: only these 3 strings

def open_file(path: str, mode: Mode) -> str:         # type checker rejects other modes
    return f"{path}:{mode}"                           # just echo for the demo

# ============================================
# TEST CASES
# ============================================
print(talk(Dog()))                                    # Expected: woof
print(isinstance(Dog(), Speaker))                     # Expected: True  (has speak)
print(isinstance(Rock(), Speaker))                    # Expected: False (no speak)

u: UserDict = {"id": 1, "name": "Ana"}                # valid shape (email optional)
print(u, type(u))                                     # Expected: {'id': 1, 'name': 'Ana'} <class 'dict'>
print(UserDict.__required_keys__)                     # Expected: frozenset({'id', 'name'}) (set order may vary)

print(open_file("a.txt", "r"))                        # Expected: a.txt:r
print(get_args(Mode))                                 # Expected: ('r', 'w', 'a')
print(open_file("a.txt", "x"))                        # Expected: a.txt:x  <- runs fine! mypy would flag it
```

Python ignores annotations at runtime, so the wrong `"x"` mode still runs; only the static checker complains. `Protocol` matches by method names (no inheritance), and `TypedDict` instances are plain `dict`s at runtime.
हिंदी: Annotations runtime पर ignore होते हैं — गलती mypy/pyright पकड़ता है, Python नहीं।

## [Q248. enum — 5 Use Cases](../../py-practice/09-pythonic-features/248-enum-5-use-cases.md)

**Q.**

Show 5 uses of `enum`: basic `Enum`, `auto()`, `IntEnum`, `StrEnum` (3.11+) for JSON/API values, and `Flag` for combinable permissions.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from enum import Enum, Flag, IntEnum, StrEnum, auto   # Step 1: imports

class Color(Enum):                                    # Use case 1: basic Enum
    RED = 1                                           # member with value 1
    GREEN = 2                                         # member with value 2

print(Color.RED, Color.RED.name, Color.RED.value)     # Expected: Color.RED RED 1
print(Color(2), Color["GREEN"])                       # Expected: Color.GREEN Color.GREEN
print(list(Color))                                    # Expected: [<Color.RED: 1>, <Color.GREEN: 2>]

class Status(Enum):                                   # Use case 2: auto() values
    NEW = auto()                                      # becomes 1
    DONE = auto()                                     # becomes 2
print(Status.DONE.value)                              # Expected: 2

class Prio(IntEnum):                                  # Use case 3: behaves like int
    LOW = 1                                           # low priority
    HIGH = 3                                          # high priority
print(Prio.HIGH > Prio.LOW, Prio.HIGH + 1)            # Expected: True 4

class Role(StrEnum):                                  # Use case 4: behaves like str
    ADMIN = "admin"                                   # string value
    USER = "user"                                     # string value
print(Role.ADMIN == "admin", f"role={Role.USER}")     # Expected: True role=user

class Perm(Flag):                                     # Use case 5: combinable bit flags
    R = auto()                                        # read  (1)
    W = auto()                                        # write (2)
    X = auto()                                        # exec  (4)
rw = Perm.R | Perm.W                                  # combine with |
print(rw, Perm.W in rw, Perm.X in rw)                 # Expected: Perm.R|W True False

# ============================================
# TEST CASES
# ============================================
print(Color.RED == 1)                                 # Expected: False (plain Enum != int)
print(Prio.LOW == 1)                                  # Expected: True  (IntEnum == int)
print(Color.RED is Color(1))                          # Expected: True  (singletons)
try:                                                  # invalid lookup
    Color(99)                                         # not a member
except ValueError as e:                               # raised
    print(e)                                          # Expected: 99 is not a valid Color
```

Each member is a singleton instance created once at class definition, so `is` works and members are hashable. Plain `Enum` does NOT equal its raw value; `IntEnum`/`StrEnum` do because they inherit from `int`/`str`.
हिंदी: हर member एक singleton है — plain Enum raw value के बराबर नहीं, IntEnum/StrEnum बराबर हैं।

## [Q249. pathlib — 5 Use Cases](../../py-practice/09-pythonic-features/249-pathlib-5-use-cases.md)

**Q.**

Show 5 everyday `pathlib.Path` use cases: build paths with `/`, read/write files, inspect name/suffix/parent, glob files, and create/delete directories.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import tempfile                                       # safe temp dir so nothing is left behind
from pathlib import Path                              # Step 1: import Path

with tempfile.TemporaryDirectory() as tmp:            # auto-deleted on exit
    base = Path(tmp)                                  # Use case 1: wrap a directory

    f = base / "notes" / "todo.txt"                   # build path with the / operator
    f.parent.mkdir(parents=True, exist_ok=True)       # Use case 5: make dirs (like mkdir -p)

    f.write_text("buy milk\nlearn python\n")          # Use case 2: write a text file
    print(f.read_text().splitlines())                 # Expected: ['buy milk', 'learn python']

    print(f.name, f.stem, f.suffix, f.parent.name)    # Use case 3: Expected: todo.txt todo .txt notes
    print(f.exists(), f.is_file(), f.is_dir())        # Expected: True True False

    (base / "notes" / "a.py").touch()                 # create empty files
    (base / "notes" / "b.py").touch()                 # another one
    names = sorted(p.name for p in (base / "notes").glob("*.py"))  # Use case 4: glob
    print(names)                                      # Expected: ['a.py', 'b.py']

    all_files = sorted(p.name for p in base.rglob("*") if p.is_file())  # recursive search
    print(all_files)                                  # Expected: ['a.py', 'b.py', 'todo.txt']

    # ============================================
    # TEST CASES
    # ============================================
    print(f.with_suffix(".md").name)                  # Expected: todo.md
    print(f.relative_to(base))                        # Expected: notes/todo.txt (notes\todo.txt on Windows)
    f.unlink()                                        # delete the file
    print(f.exists())                                 # Expected: False
```

`Path` overloads `/` so joins are OS-independent, and methods like `read_text`, `glob`, `mkdir` replace many `os`/`open` calls. `exist_ok=True` + `parents=True` makes `mkdir` idempotent.
हिंदी: `/` operator OS के हिसाब से सही separator लगाता है — `mkdir(parents=True, exist_ok=True)` बार-बार safe है।

## [Q250. itertools — 10 Examples](../../py-practice/09-pythonic-features/250-itertools-10-examples.md)

**Q.**

Show 10 `itertools` tools: `count`, `cycle`, `chain`, `islice`, `product`, `permutations`, `combinations`, `groupby`, `accumulate`, `pairwise` (and `batched` in 3.12+).

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import itertools as it                                # Step 1: import with short alias

print(list(it.islice(it.count(10, 5), 3)))            # 1. count (infinite) + islice -> [10, 15, 20]
print(list(it.islice(it.cycle("AB"), 5)))             # 2. cycle repeats forever     -> ['A', 'B', 'A', 'B', 'A']
print(list(it.chain([1, 2], (3,), "ab")))             # 3. chain joins iterables     -> [1, 2, 3, 'a', 'b']
print(list(it.islice(range(100), 2, 8, 2)))           # 4. slice any iterable        -> [2, 4, 6]
print(list(it.product("AB", [1, 2])))                 # 5. cartesian product         -> [('A', 1), ('A', 2), ('B', 1), ('B', 2)]
print(list(it.permutations([1, 2, 3], 2)))            # 6. ordered pairs             -> [(1, 2), (1, 3), (2, 1), (2, 3), (3, 1), (3, 2)]
print(list(it.combinations([1, 2, 3], 2)))            # 7. unordered pairs           -> [(1, 2), (1, 3), (2, 3)]

data = sorted(["apple", "avocado", "banana", "blueberry", "cherry"])  # groupby needs SORTED input
print({k: list(g) for k, g in it.groupby(data, key=lambda s: s[0])})  # 8. group by first letter
# -> {'a': ['apple', 'avocado'], 'b': ['banana', 'blueberry'], 'c': ['cherry']}

print(list(it.accumulate([1, 2, 3, 4])))              # 9. running total             -> [1, 3, 6, 10]
print(list(it.pairwise([1, 4, 9, 16])))               # 10. adjacent pairs (3.10+)   -> [(1, 4), (4, 9), (9, 16)]

# ============================================
# TEST CASES
# ============================================
print(list(it.batched(range(7), 3)))                  # Expected: [(0, 1, 2), (3, 4, 5), (6,)] (3.12+)
print(list(it.zip_longest([1, 2, 3], "a", fillvalue="-")))  # Expected: [(1, 'a'), (2, '-'), (3, '-')]
print(list(it.starmap(pow, [(2, 3), (3, 2)])))        # Expected: [8, 9]
print(list(it.takewhile(lambda x: x < 3, [1, 2, 5, 1])))  # Expected: [1, 2] (stops at first failure)
```

Each function returns a lazy iterator, so infinite sources like `count`/`cycle` are safe when paired with `islice`. `groupby` only groups CONSECUTIVE equal keys, which is why the data is sorted first.
हिंदी: सब lazy हैं — `groupby` सिर्फ लगातार वाले keys group करता है, इसलिए पहले sort करो।

## [Q251. functools — 5 Use Cases](../../py-practice/09-pythonic-features/251-functools-5-use-cases.md)

**Q.**

Show 5 `functools` tools: `lru_cache`/`cache`, `partial`, `reduce`, `wraps`, and `singledispatch` (plus `cached_property`).

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from functools import cache, partial, reduce, singledispatch, wraps, cached_property  # imports

calls = 0                                             # count real computations

@cache                                                # Use case 1: memoize (unbounded)
def fib(n: int) -> int:                               # slow recursive fib becomes fast
    global calls                                      # modify module counter
    calls += 1                                        # count a real call
    return n if n < 2 else fib(n - 1) + fib(n - 2)    # classic recursion
print(fib(30), calls)                                 # Expected: 832040 31  (only 31 computations)
print(fib.cache_info())                               # Expected: CacheInfo(hits=28, misses=31, maxsize=None, currsize=31)

power = partial(pow, exp=2)                           # Use case 2: pre-fill keyword arg
print(power(5))                                       # Expected: 25

print(reduce(lambda a, b: a * b, [1, 2, 3, 4], 1))    # Use case 3: fold -> Expected: 24

def logged(fn):                                       # Use case 4: decorator that keeps metadata
    @wraps(fn)                                        # copy __name__ and __doc__ from fn
    def wrapper(*a, **k):                             # wrapper accepts anything
        return fn(*a, **k)                            # call original
    return wrapper                                    # return wrapper
@logged                                               # apply decorator
def hello() -> None:                                  # target function
    """Say hi."""                                     # docstring to preserve
print(hello.__name__, hello.__doc__)                  # Expected: hello Say hi.

@singledispatch                                       # Use case 5: dispatch on arg type
def show(x: object) -> str:                           # default implementation
    return f"object {x}"                              # fallback
@show.register                                        # register for int (from annotation)
def _(x: int) -> str:                                 # int version
    return f"int {x}"                                 # int output
@show.register                                        # register for list
def _(x: list) -> str:                                # list version
    return f"list of {len(x)}"                        # list output

# ============================================
# TEST CASES
# ============================================
print(show(5), "|", show([1, 2]), "|", show("s"))     # Expected: int 5 | list of 2 | object s

class Circle:                                         # cached_property demo
    def __init__(self, r: float) -> None:             # store radius
        self.r = r                                    # radius
    @cached_property                                  # computed once, then stored on instance
    def area(self) -> float:                          # expensive property
        print("computing")                            # shows it runs once
        return 3.14 * self.r ** 2                     # area formula
c = Circle(2)                                         # create
print(c.area, c.area)                                 # Expected: computing  then  12.56 12.56
```

`cache` stores results by arguments, turning exponential `fib` into linear (31 calls for n=30). `wraps` copies metadata so debugging/introspection still sees the real function. `cached_property` stores the value in the instance `__dict__`.
हिंदी: `cache` पुराने results याद रखता है — `wraps` function का नाम/docstring बचाता है।

## [Q252. collections — 5 Use Cases](../../py-practice/09-pythonic-features/252-collections-5-use-cases.md)

**Q.**

Show 5 `collections` tools: `Counter`, `defaultdict`, `deque`, `namedtuple`, and `ChainMap` (also `OrderedDict`).

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from collections import ChainMap, Counter, defaultdict, deque, namedtuple  # Step 1: imports

c = Counter("mississippi")                            # Use case 1: count items
print(c)                                              # Expected: Counter({'i': 4, 's': 4, 'p': 2, 'm': 1})
print(c.most_common(2))                               # Expected: [('i', 4), ('s', 4)]
print(c["z"])                                         # Expected: 0  (missing -> 0, no KeyError)

groups: defaultdict[int, list[str]] = defaultdict(list)  # Use case 2: default = empty list
for w in ["a", "bb", "cc", "d"]:                      # group words by length
    groups[len(w)].append(w)                          # no key check needed
print(dict(groups))                                   # Expected: {1: ['a', 'd'], 2: ['bb', 'cc']}

dq: deque[int] = deque([1, 2, 3], maxlen=3)           # Use case 3: O(1) at both ends, bounded
dq.append(4)                                          # right add -> drops 1 from left
dq.appendleft(0)                                      # left add  -> drops 4 from right
print(dq)                                             # Expected: deque([0, 2, 3], maxlen=3)
print(dq.popleft(), dq.pop())                         # Expected: 0 3

Point = namedtuple("Point", ["x", "y"])               # Use case 4: tuple with field names
p = Point(1, 2)                                       # create
print(p, p.x, p[1], p._asdict())                      # Expected: Point(x=1, y=2) 1 2 {'x': 1, 'y': 2}

defaults = {"theme": "light", "lang": "en"}           # Use case 5: layered config
user = {"theme": "dark"}                              # overrides
cfg = ChainMap(user, defaults)                        # lookup: user first, then defaults
print(cfg["theme"], cfg["lang"])                      # Expected: dark en

# ============================================
# TEST CASES
# ============================================
print(Counter("aab") + Counter("bc"))                 # Expected: Counter({'b': 2, 'a': 2, 'c': 1})
print(Counter("aab") - Counter("a"))                  # Expected: Counter({'a': 1, 'b': 1})
d = defaultdict(int)                                  # default int -> 0
d["x"] += 1                                           # works without initialising
print(dict(d))                                        # Expected: {'x': 1}
```

`defaultdict` calls its factory on a missing key; `deque` is a doubly-linked block list so both ends are O(1) (a list's `pop(0)` is O(n)); `ChainMap` searches maps in order without copying them.
हिंदी: defaultdict missing key पर factory चलाता है — deque दोनों सिरों पर O(1) है, list का `pop(0)` O(n)।

## [Q253. contextlib — 3 Examples](../../py-practice/09-pythonic-features/253-contextlib-3-examples.md)

**Q.**

Show 3 practical uses of the `contextlib` module: (1) `@contextmanager` to write a context manager as a generator, (2) `suppress` to ignore specific exceptions, (3) `ExitStack` to manage a dynamic number of resources.

```python
# Goal: no __enter__/__exit__ class boilerplate.
# with tag("b"):  -> <b> ... </b>
# with suppress(KeyError): ...
# with ExitStack() as stack: open N things, all closed automatically
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from contextlib import contextmanager, suppress, ExitStack  # import the 3 tools
from collections.abc import Iterator                        # type hint for generators

# --- Example 1: @contextmanager ---
@contextmanager                                  # turns the generator into a context manager
def tag(name: str) -> Iterator[None]:
    print(f"<{name}>")                           # runs on __enter__
    try:
        yield                                    # body of the with-block runs here
    finally:
        print(f"</{name}>")                      # always runs on exit, even on error

# --- Example 2: suppress ---
def safe_get(d: dict[str, int], key: str) -> int | None:
    result = None                                # default when the key is missing
    with suppress(KeyError):                     # swallow ONLY KeyError
        result = d[key]                          # raises KeyError if missing -> ignored
    return result                                # None if suppressed

# --- Example 3: ExitStack ---
@contextmanager
def resource(name: str) -> Iterator[str]:
    print(f"open {name}")                        # acquire
    try:
        yield name                               # hand resource to the caller
    finally:
        print(f"close {name}")                   # release

# ============================================
# TEST CASES
# ============================================
with tag("b"):                                   # test 1
    print("hello")                               # body

print(safe_get({"a": 1}, "a"))                   # key exists
print(safe_get({"a": 1}, "z"))                   # key missing

with ExitStack() as stack:                       # test 3: N resources, decided at runtime
    names = [stack.enter_context(resource(n)) for n in ("a", "b", "c")]  # enter each one
    print("using", names)                        # all three are open here

# Output:
# <b>
# hello
# </b>
# 1
# None
# open a
# open b
# open c
# using ['a', 'b', 'c']
# close c
# close b
# close a
```

`@contextmanager` wraps the generator: `__enter__` runs it to the `yield`, `__exit__` resumes it (throwing the exception in if one occurred). `suppress(E)` is just `try/except E: pass` as a `with`. `ExitStack` keeps a stack of exit callbacks and unwinds them in LIFO order (c, b, a).
हिंदी: ExitStack जितने resources खोले उन्हें उल्टे क्रम (LIFO) में अपने-आप बंद करता है।

## [Q254. Generator Tricks](../../py-practice/09-pythonic-features/254-generator-tricks.md)

**Q.**

Show 4 useful generator tricks: (1) `yield from` delegation, (2) a lazy infinite generator with `itertools.islice`, (3) `send()` to make a running-average coroutine, (4) getting a generator's return value.

```python
def flatten(nested):
    ...                      # yield from?
# list(flatten([1, [2, [3, 4]], 5])) -> [1, 2, 3, 4, 5]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from collections.abc import Generator, Iterator  # type hints
from itertools import islice                     # take first N from an infinite stream

# --- 1. yield from: recursive flatten ---
def flatten(nested: list) -> Iterator[int]:
    for item in nested:                          # walk each element
        if isinstance(item, list):               # nested list?
            yield from flatten(item)             # delegate to the recursive generator
        else:
            yield item                           # plain value

# --- 2. lazy infinite generator ---
def naturals(start: int = 1) -> Iterator[int]:
    n = start                                    # current value
    while True:                                  # infinite loop is safe: it is lazy
        yield n                                  # hand out one value, pause here
        n += 1                                   # resume here on next()

# --- 3. send(): running average coroutine ---
def averager() -> Generator[float, float, None]:
    total, count = 0.0, 0                        # state lives inside the generator
    avg = 0.0                                    # value handed back to the caller
    while True:
        value = yield avg                        # yield current avg, receive next value
        total += value                           # update running total
        count += 1                               # update count
        avg = total / count                      # recompute average

# --- 4. return value via yield from ---
def inner() -> Generator[int, None, str]:
    yield 1                                      # one value
    yield 2                                      # another value
    return "done"                                # becomes StopIteration.value

def outer() -> Generator[int, None, None]:
    result = yield from inner()                  # result captures inner's return
    print("inner returned:", result)             # prove we got it

# ============================================
# TEST CASES
# ============================================
print(list(flatten([1, [2, [3, 4]], 5])))        # recursive flatten
print(list(islice(naturals(), 5)))               # first 5 of infinite stream
a = averager()                                   # create the coroutine
next(a)                                          # prime it: run to first yield
print(a.send(10), a.send(20), a.send(30))        # running averages
print(list(outer()))                             # drains outer, prints return value

# Output:
# [1, 2, 3, 4, 5]
# [1, 2, 3, 4, 5]
# 10.0 15.0 20.0
# inner returned: done
# [1, 2]
```

`yield` suspends the function and preserves its frame, so state (`n`, `total`) survives between calls. `send(x)` resumes the generator and makes the paused `yield` expression evaluate to `x`. `yield from` forwards values and `send()` calls to the sub-generator and evaluates to its `return` value.
हिंदी: `send(x)` से paused `yield` expression की value `x` बन जाती है — इसलिए generator state संभाल कर रखता है।

## [Q255. Decorator Tricks](../../py-practice/09-pythonic-features/255-decorator-tricks.md)

**Q.**

Show 3 decorator tricks: (1) a decorator that works both with and without arguments (`@log` and `@log(prefix=">>")`), (2) a decorator that keeps state (call counter), (3) a class-based decorator.

```python
# NOT RUN (question stub; log is defined in the solution)
@log
def add(a, b): return a + b

@log(prefix=">>")
def mul(a, b): return a * b
# both forms must work
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import functools                                 # wraps
from collections.abc import Callable             # type hint
from typing import Any                           # type hint

# --- 1. optional-argument decorator ---
def log(func: Callable | None = None, *, prefix: str = "LOG"):
    def decorator(f: Callable) -> Callable:      # the real decorator
        @functools.wraps(f)                      # keep f's name and docstring
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            print(f"{prefix}: calling {f.__name__}{args}")  # log before the call
            return f(*args, **kwargs)            # call the original
        return wrapper
    if func is not None:                         # used as @log (no parentheses)
        return decorator(func)                   # func was passed directly
    return decorator                             # used as @log(prefix=...) -> return decorator

# --- 2. stateful decorator via function attribute ---
def count_calls(f: Callable) -> Callable:
    @functools.wraps(f)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.calls += 1                       # increment the counter
        return f(*args, **kwargs)                # call the original
    wrapper.calls = 0                            # initial state stored on the wrapper
    return wrapper

# --- 3. class-based decorator ---
class CountClass:
    def __init__(self, f: Callable) -> None:
        functools.update_wrapper(self, f)        # copy __name__, __doc__ onto the instance
        self.f = f                               # store the function
        self.calls = 0                           # state
    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        self.calls += 1                          # count
        return self.f(*args, **kwargs)           # delegate

# ============================================
# TEST CASES
# ============================================
@log
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b

@log(prefix=">>")
def mul(a: int, b: int) -> int:
    return a * b

@count_calls
def hi() -> str:
    return "hi"

@CountClass
def bye() -> str:
    return "bye"

print(add(1, 2), add.__name__, add.__doc__)      # name/doc preserved by wraps
print(mul(3, 4))                                 # prefixed version
hi(); hi()                                       # two calls
print(hi.calls)                                  # counter value
bye(); bye(); bye()                              # three calls
print(bye.calls, bye.__name__)                   # class-based counter

# Output:
# LOG: calling add(1, 2)
# 3 add Add two numbers.
# >>: calling mul(3, 4)
# 12
# 2
# 3 bye
```

`@log` passes the function as `func`; `@log(prefix=...)` first calls `log(prefix=...)` (func is `None`) and returns `decorator`, which Python then applies to the function. Functions are objects, so `wrapper.calls` stores state. A class with `__call__` is also a valid decorator.
हिंदी: `@log` में func सीधे मिलता है, `@log(prefix=..)` में पहले decorator वापस आता है — इसी फ़र्क से दोनों forms चलते हैं।

## [Q256. zip / dict Tricks](../../py-practice/09-pythonic-features/256-zip-dict-tricks.md)

**Q.**

Show 6 handy `zip` and `dict` tricks: build a dict from two lists, transpose a matrix, `strict=True`, `dict.get`/`setdefault`/`defaultdict`, merge with `|`, and invert a dict.

```python
keys = ["a", "b", "c"]
vals = [1, 2, 3]
# -> {'a': 1, 'b': 2, 'c': 3}
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from collections import defaultdict              # auto-creating dict

keys = ["a", "b", "c"]                           # sample keys
vals = [1, 2, 3]                                 # sample values

d = dict(zip(keys, vals))                        # 1. two lists -> dict
print(d)

matrix = [[1, 2, 3], [4, 5, 6]]                  # 2x3 matrix
print(list(zip(*matrix)))                        # 2. transpose: * unpacks rows into zip

try:
    list(zip([1, 2, 3], [1, 2], strict=True))    # 3. strict=True raises on length mismatch
except ValueError as e:
    print(e)                                     # error message

print(d.get("z", 0))                             # 4a. get with default, no KeyError

groups: dict[str, list[int]] = defaultdict(list) # 4b. missing key -> empty list
for word, n in [("x", 1), ("y", 2), ("x", 3)]:   # group numbers by letter
    groups[word].append(n)                       # no "if key not in" needed
print(dict(groups))

print({"a": 1, "b": 2} | {"b": 20, "c": 3})      # 5. merge: right side wins on conflict

print({v: k for k, v in d.items()})              # 6. invert (values must be unique/hashable)

# Output:
# {'a': 1, 'b': 2, 'c': 3}
# [(1, 4), (2, 5), (3, 6)]
# zip() argument 2 is shorter than argument 1
# 0
# {'x': [1, 3], 'y': [2]}
# {'a': 1, 'b': 20, 'c': 3}
# {1: 'a', 2: 'b', 3: 'c'}
```

`zip(*matrix)` unpacks each row as a separate argument, so `zip` takes column tuples. `defaultdict(list)` calls `list()` for any missing key, avoiding `setdefault` boilerplate. `a | b` creates a new dict where later keys overwrite earlier ones.
हिंदी: `zip(*matrix)` rows को अलग-अलग arguments बना देता है, इसलिए columns मिलते हैं (transpose)।

## [Q257. String Method Tricks](../../py-practice/09-pythonic-features/257-string-method-tricks.md)

**Q.**

Show 8 string-method tricks that interviewers like: `join` vs `+`, `split` with `maxsplit`, `partition`, `removeprefix/removesuffix` (3.9+), `str.translate`, `casefold`, `startswith` with a tuple, and `zfill`/`center`.

```python
s = "  Hello, World  "
# strip, split, partition, startswith(("a","b")) ... ?
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
s = "  Hello, World  "                            # sample with spaces

print(repr(s.strip()))                           # 1. strip both ends

print(", ".join(["a", "b", "c"]))                # 2. join: fast way to build strings

print("a=b=c".split("=", 1))                     # 3. maxsplit=1 -> split at first "=" only

print("key=value=x".partition("="))              # 4. always returns a 3-tuple (head, sep, tail)

print("test_file.py".removesuffix(".py"))        # 5. removesuffix (3.9+), not strip(".py")!

table = str.maketrans("aeiou", "12345")          # 6. translate: char -> char mapping
print("education".translate(table))              # fast multi-char replace

print("Straße".casefold() == "STRASSE".casefold())  # 7. casefold: aggressive lowercase for compare

print("image.png".endswith((".png", ".jpg")))    # 8. tuple of options, no "or" chain

print("7".zfill(3), "hi".center(6, "*"))         # 9. zero-pad and centre

# Output:
# 'Hello, World'
# a, b, c
# ['a', 'b=c']
# ('key', '=', 'value=x')
# test_file
# 2d5c1t34n
# True
# True
# 007 **hi**
```

`partition` never raises (missing separator gives `(s, '', '')`), unlike `split` unpacking. `casefold` handles Unicode like German ß -> "ss", which `lower()` does not. `startswith`/`endswith` accept a tuple, so one call checks many options.
हिंदी: `casefold()` Unicode में भी सही compare करता है (ß → ss), जबकि `lower()` नहीं।

## [Q258. sorted() key Tricks](../../py-practice/09-pythonic-features/258-sorted-key-tricks.md)

**Q.**

Show 6 `sorted()` / `key=` tricks: sort by length, case-insensitive, multi-key with tuples, descending on one field and ascending on another, `itemgetter/attrgetter`, and `cmp_to_key`.

```python
people = [("Ana", 30), ("Bob", 25), ("Cid", 30)]
# Sort by age DESC, then name ASC -> ?
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from operator import itemgetter, attrgetter      # fast key helpers
from functools import cmp_to_key                 # adapt old-style comparators
from dataclasses import dataclass                # simple object for attrgetter

words = ["banana", "Apple", "cherry", "fig"]     # sample words
print(sorted(words, key=len))                    # 1. by length
print(sorted(words, key=str.lower))              # 2. case-insensitive (str.lower as key)

people = [("Ana", 30), ("Bob", 25), ("Cid", 30)] # (name, age)
print(sorted(people, key=lambda p: (-p[1], p[0])))  # 3. age DESC (negate), name ASC

print(sorted(people, key=itemgetter(1)))         # 4. itemgetter: sort by index 1 (stable)

@dataclass
class User:
    name: str                                    # name field
    score: int                                   # score field

users = [User("x", 5), User("y", 9), User("z", 1)]  # sample users
print([u.name for u in sorted(users, key=attrgetter("score"), reverse=True)])  # 5. attrgetter + reverse

def compare(a: str, b: str) -> int:
    return (a + b > b + a) - (a + b < b + a)     # a before b if a+b is "bigger" (descending below)

nums = ["3", "30", "34", "5", "9"]               # largest-number problem
print("".join(sorted(nums, key=cmp_to_key(compare), reverse=True)))  # 6. custom comparator

# Output:
# ['fig', 'Apple', 'banana', 'cherry']
# ['Apple', 'banana', 'cherry', 'fig']
# [('Ana', 30), ('Cid', 30), ('Bob', 25)]
# [('Bob', 25), ('Ana', 30), ('Cid', 30)]
# ['y', 'x', 'z']
# 9534330
```

Negating a number flips its order inside a tuple key, so you can mix ASC and DESC. `itemgetter`/`attrgetter` are C-level and faster than lambdas. `cmp_to_key` wraps a two-argument comparator into a key for the rare cases a key can't express.
हिंदी: Number पर minus लगाने से उसका order उल्टा हो जाता है — tuple key में ASC + DESC mix करने की यही trick है।

## [Q259. *args / **kwargs Tricks](../../py-practice/09-pythonic-features/259-args-kwargs-tricks.md)

**Q.**

Show 6 `*args` / `**kwargs` tricks: variadic functions, keyword-only args, positional-only args (`/`), unpacking when calling, merging dicts into a call, and forwarding arguments in a wrapper.

```python
def f(a, b, *args, key=None, **kwargs): ...
# f(1, 2, 3, 4, key="x", z=9)  -> a=1, b=2, args=(3, 4), key='x', kwargs={'z': 9}
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
def f(a, b, *args, key=None, **kwargs):          # full signature
    print(a, b, args, key, kwargs)               # show what each name received

f(1, 2, 3, 4, key="x", z=9)                      # 1. extras go to args, named extras to kwargs

def only_kw(x: int, *, scale: int = 1) -> int:   # 2. after bare *, scale is keyword-only
    return x * scale                             # use it

print(only_kw(5, scale=3))                       # must name scale

def pos_only(a: int, b: int, /) -> int:          # 3. before /, args are positional-only
    return a + b                                 # sum

print(pos_only(1, 2))                            # ok; pos_only(a=1, b=2) would fail

nums = [1, 2, 3]                                 # a list to unpack
print(*nums)                                     # 4. * at call site spreads items as arguments

defaults = {"a": 1, "b": 2}                      # base config
overrides = {"b": 20, "c": 3}                    # overrides
print({**defaults, **overrides})                 # 5. ** merges dicts, later wins

def wrapper(*args, **kwargs):                    # 6. forward everything untouched
    return sum_three(*args, **kwargs)            # pass through unchanged

def sum_three(x: int, y: int, z: int = 0) -> int:
    return x + y + z                             # target function

print(wrapper(1, 2), wrapper(1, y=2, z=3))       # works for any call style

# Output:
# 1 2 (3, 4) x {'z': 9}
# 15
# 3
# 1 2 3
# {'a': 1, 'b': 20, 'c': 3}
# 3 6
```

Python binds positional args first, collects leftovers into the `*args` tuple, then binds keywords; unknown keywords land in `**kwargs`. A bare `*` forces everything after it to be named, which makes APIs self-documenting and safe to extend. `*args, **kwargs` forwarding is how decorators wrap any function.
हिंदी: Wrapper में `*args, **kwargs` आगे pass करने से कोई भी function बिना signature जाने wrap हो जाता है।

## [Q260. Exception Groups and add_note (3.11+)](../../py-practice/09-pythonic-features/260-exception-groups-add-note.md)

**Q.**

Python 3.11 added `ExceptionGroup`, `except*`, and `BaseException.add_note()`. Show how to raise several errors at once, handle them by type, and attach extra context to an exception.

```python
# NOT RUN (question stub; it just raises)
raise ExceptionGroup("batch failed", [ValueError("bad"), TypeError("wrong")])
# How do you catch ValueError and TypeError separately?
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
def run() -> None:
    try:
        raise ExceptionGroup(                    # bundle several errors
            "batch failed",                      # group message
            [ValueError("bad value"), TypeError("wrong type"), ValueError("another")],
        )
    except* ValueError as eg:                    # matches only the ValueErrors
        print("ValueErrors:", [str(e) for e in eg.exceptions])  # eg is an ExceptionGroup
    except* TypeError as eg:                     # matches the TypeError (runs too!)
        print("TypeErrors:", [str(e) for e in eg.exceptions])   # both clauses run

run()                                            # no error escapes: all were handled

# add_note: attach context to an exception
try:
    try:
        int("abc")                               # raises ValueError
    except ValueError as e:
        e.add_note("while parsing user age")     # add context without wrapping
        e.add_note("row 42")                     # notes accumulate in a list
        raise                                    # re-raise the same exception
except ValueError as e:
    print(e.__notes__)                           # notes are stored in __notes__

# Unhandled leftovers propagate
try:
    try:
        raise ExceptionGroup("g", [ValueError("v"), KeyError("k")])
    except* ValueError:                          # handles only ValueError
        print("handled ValueError")
except ExceptionGroup as rest:                   # KeyError remains in a new group
    print(type(rest).__name__, [type(x).__name__ for x in rest.exceptions])

# Output:
# ValueErrors: ['bad value', 'another']
# TypeErrors: ['wrong type']
# ['while parsing user age', 'row 42']
# handled ValueError
# ExceptionGroup ['KeyError']
```

`except*` splits the group: matching exceptions go to that clause, the rest keep propagating (re-wrapped in an `ExceptionGroup`). Unlike normal `except`, several `except*` clauses can run for one group. `add_note` stores strings in `__notes__`, which are printed under the traceback.
हिंदी: normal `except` में सिर्फ एक clause चलता है, पर `except*` में group के हिसाब से कई clauses चल सकते हैं।
