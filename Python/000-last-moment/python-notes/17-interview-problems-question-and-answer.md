# Interview Problems Q&A

## Important scenario Q&A

**Q. How do you explain a Python exercise that passes samples but times out on large input?**

**A.** State the bottleneck, estimate worst-case complexity and use a data structure or algorithm that removes repeated work. Test a large shape.

## [451. Python Coding Problems — Complete Interview Guide](../../python-notes/17-interview-problems/451-coding-problems.md)

**Q. How would you solve Reverse a String?**

**A.**

```python
# Multiple approaches:
s = "Hello, World!"

# 1. Slice (most Pythonic):
reversed_s = s[::-1]   # "!dlroW ,olleH"

# 2. reversed() + join:
reversed_s = "".join(reversed(s))

# 3. Manual loop (for learning):
def reverse_string(s: str) -> str:
    result = []
    for i in range(len(s) - 1, -1, -1):
        result.append(s[i])
    return "".join(result)

# Time: O(n), Space: O(n)
```

**Q. How would you solve Check Palindrome?**

**A.**

```python
def is_palindrome(s: str) -> bool:
    """Check if string is a palindrome (ignoring case and non-alphanumeric)."""
    # Clean string: lowercase, alphanumeric only
    cleaned = "".join(c.lower() for c in s if c.isalnum())
    return cleaned == cleaned[::-1]

# Test:
print(is_palindrome("A man, a plan, a canal: Panama"))  # True
print(is_palindrome("race a car"))                        # False

# Two-pointer approach (O(1) space):
def is_palindrome_two_pointer(s: str) -> bool:
    cleaned = [c.lower() for c in s if c.isalnum()]
    left, right = 0, len(cleaned) - 1
    while left < right:
        if cleaned[left] != cleaned[right]:
            return False
        left += 1
        right -= 1
    return True
# Time: O(n), Space: O(n) for cleaned
```

**Q. How would you solve FizzBuzz?**

**A.**

```python
# Classic with Pythonic twist:
def fizzbuzz(n: int) -> list[str]:
    result = []
    for i in range(1, n + 1):
        if i % 15 == 0:       # check 15 first!
            result.append("FizzBuzz")
        elif i % 3 == 0:
            result.append("Fizz")
        elif i % 5 == 0:
            result.append("Buzz")
        else:
            result.append(str(i))
    return result

# One-liner (Pythonic but less readable):
print([
    "FizzBuzz" if i % 15 == 0 else
    "Fizz" if i % 3 == 0 else
    "Buzz" if i % 5 == 0 else
    str(i)
    for i in range(1, 101)
])
```

**Q. How would you solve Two Sum?**

**A.**

```python
from typing import Optional

def two_sum(nums: list[int], target: int) -> Optional[tuple[int, int]]:
    """Return indices of two numbers that add up to target."""
    seen = {}   # value → index
    for i, num in enumerate(nums):
        complement = target - num
        if complement in seen:
            return (seen[complement], i)
        seen[num] = i
    return None

# Test:
print(two_sum([2, 7, 11, 15], 9))   # (0, 1) — 2+7=9

# Time: O(n), Space: O(n)
# Brute force: O(n²) — two nested loops, never use this
```

**Q. How would you solve Fibonacci (multiple ways)?**

**A.**

```python
# 1. Recursive (elegant but O(2^n) — terrible):
def fib_recursive(n: int) -> int:
    if n <= 1:
        return n
    return fib_recursive(n-1) + fib_recursive(n-2)

# 2. With memoization (O(n) time, O(n) space):
from functools import lru_cache

@lru_cache(maxsize=None)
def fib_memo(n: int) -> int:
    if n <= 1:
        return n
    return fib_memo(n-1) + fib_memo(n-2)

# 3. Bottom-up DP (O(n) time, O(1) space — best):
def fib_dp(n: int) -> int:
    if n <= 1:
        return n
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b

# 4. Generator (lazy, infinite):
def fibonacci_gen():
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b

# Get first 10:
fib = fibonacci_gen()
first_10 = [next(fib) for _ in range(10)]
print(first_10)   # [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
```

**Q. How would you solve Find Duplicates?**

**A.**

```python
from collections import Counter

def find_duplicates(lst: list) -> list:
    """Return elements that appear more than once."""
    count = Counter(lst)
    return [item for item, cnt in count.items() if cnt > 1]

# Alternative — O(n) with set:
def find_duplicates_set(lst: list) -> list:
    seen = set()
    duplicates = set()
    for item in lst:
        if item in seen:
            duplicates.add(item)
        else:
            seen.add(item)
    return list(duplicates)

print(find_duplicates([1, 2, 3, 2, 4, 3, 5]))   # [2, 3]
```

**Q. How would you solve Anagram Check?**

**A.**

```python
from collections import Counter

def are_anagrams(s1: str, s2: str) -> bool:
    """Check if two strings are anagrams."""
    return Counter(s1.lower()) == Counter(s2.lower())

# Alternative — sorted:
def are_anagrams_sorted(s1: str, s2: str) -> bool:
    return sorted(s1.lower()) == sorted(s2.lower())   # O(n log n)

print(are_anagrams("listen", "silent"))   # True
print(are_anagrams("hello", "world"))     # False
```

**Q. How would you solve LRU Cache?**

**A.**

```python
from collections import OrderedDict
from typing import Optional

class LRUCache:
    """Least Recently Used cache with O(1) get and put."""
    
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = OrderedDict()  # insertion-ordered dict
    
    def get(self, key: int) -> int:
        if key not in self.cache:
            return -1
        self.cache.move_to_end(key)  # mark as recently used
        return self.cache[key]
    
    def put(self, key: int, value: int) -> None:
        if key in self.cache:
            self.cache.move_to_end(key)
        self.cache[key] = value
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)  # remove least recently used (first item)

# Test:
cache = LRUCache(2)
cache.put(1, 1)
cache.put(2, 2)
print(cache.get(1))    # 1
cache.put(3, 3)        # evicts key 2 (least recently used)
print(cache.get(2))    # -1 (evicted)
print(cache.get(3))    # 3

# Python has built-in: @functools.lru_cache(maxsize=128)
```

**Q. How would you solve Flatten Nested List?**

**A.**

```python
from typing import Any

def flatten(lst: list) -> list:
    """Flatten arbitrarily nested list."""
    result = []
    for item in lst:
        if isinstance(item, list):
            result.extend(flatten(item))   # recurse
        else:
            result.append(item)
    return result

print(flatten([1, [2, 3], [4, [5, 6]], 7]))   # [1, 2, 3, 4, 5, 6, 7]

# Generator version (memory efficient):
def flatten_gen(lst: list):
    for item in lst:
        if isinstance(item, list):
            yield from flatten_gen(item)   # delegate to sub-generator
        else:
            yield item

# itertools approach (one level only):
from itertools import chain
one_level = list(chain.from_iterable([[1,2],[3,4],[5,6]]))  # [1,2,3,4,5,6]
```

**Q. How would you solve Group Anagrams?**

**A.**

```python
from collections import defaultdict

def group_anagrams(words: list[str]) -> list[list[str]]:
    """Group words that are anagrams of each other."""
    groups = defaultdict(list)
    for word in words:
        key = tuple(sorted(word))   # canonical form
        groups[key].append(word)
    return list(groups.values())

print(group_anagrams(["eat","tea","tan","ate","nat","bat"]))
# [["eat","tea","ate"],["tan","nat"],["bat"]]
# Time: O(n × k log k) where k = max word length
```

**Q. How would you solve Valid Parentheses?**

**A.**

```python
def is_valid_parens(s: str) -> bool:
    """Check if brackets are balanced."""
    stack = []
    matching = {')': '(', ']': '[', '}': '{'}
    
    for char in s:
        if char in '([{':
            stack.append(char)
        elif char in ')]}':
            if not stack or stack[-1] != matching[char]:
                return False
            stack.pop()
    
    return len(stack) == 0

print(is_valid_parens("()[]{}"))   # True
print(is_valid_parens("([)]"))     # False
print(is_valid_parens("{[]}"))     # True
```

**Q. How would you solve Find Most Common Element?**

**A.**

```python
from collections import Counter

def most_common(lst: list) -> any:
    """Return the most frequently occurring element."""
    return Counter(lst).most_common(1)[0][0]

print(most_common([1, 2, 3, 2, 4, 2, 5]))   # 2

# Top k most common:
def top_k_common(lst: list, k: int) -> list:
    return [item for item, count in Counter(lst).most_common(k)]

print(top_k_common([1,1,2,2,2,3], 2))   # [2, 1]
```

**Q. How would you solve Binary Search?**

**A.**

```python
def binary_search(arr: list[int], target: int) -> int:
    """Return index of target in sorted array, or -1."""
    left, right = 0, len(arr) - 1
    
    while left <= right:
        mid = left + (right - left) // 2   # avoid overflow
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    
    return -1

print(binary_search([1, 3, 5, 7, 9, 11], 7))   # 3
print(binary_search([1, 3, 5, 7, 9, 11], 4))   # -1
# Time: O(log n), Space: O(1)

# Python built-in:
import bisect
arr = [1, 3, 5, 7, 9]
idx = bisect.bisect_left(arr, 5)   # returns 2
```

**Q. How would you solve Build REST API (FastAPI)?**

**A.**

```python
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional
import uuid

app = FastAPI()

# In-memory store (replace with DB in production):
items_db: dict[str, dict] = {}

class ItemCreate(BaseModel):
    name: str
    price: float
    description: Optional[str] = None

class ItemResponse(BaseModel):
    id: str
    name: str
    price: float
    description: Optional[str] = None

@app.post("/items", response_model=ItemResponse, status_code=201)
async def create_item(item: ItemCreate) -> ItemResponse:
    item_id = str(uuid.uuid4())
    item_data = {"id": item_id, **item.model_dump()}
    items_db[item_id] = item_data
    return item_data

@app.get("/items/{item_id}", response_model=ItemResponse)
async def get_item(item_id: str) -> ItemResponse:
    item = items_db.get(item_id)
    if not item:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    return item

@app.get("/items", response_model=list[ItemResponse])
async def list_items(skip: int = 0, limit: int = 10) -> list[ItemResponse]:
    items = list(items_db.values())
    return items[skip: skip + limit]

@app.put("/items/{item_id}", response_model=ItemResponse)
async def update_item(item_id: str, item: ItemCreate) -> ItemResponse:
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    item_data = {"id": item_id, **item.model_dump()}
    items_db[item_id] = item_data
    return item_data

@app.delete("/items/{item_id}", status_code=204)
async def delete_item(item_id: str) -> None:
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    del items_db[item_id]
```

## [452. Check Palindrome](../../python-notes/17-interview-problems/452-check-palindrome/notes.md)

**Q1. Time and space complexity of the slice version?**

**A.** O(n) time and O(n) space, since it creates a cleaned copy and a reversed copy.

**Q2. How do you get O(1) extra space?**

**A.** Two pointers moving inward from both ends, skipping non-alphanumeric characters, comparing case-insensitively.

**Q3. How would you check an integer palindrome without converting to string?**

**A.** Build the reverse by repeatedly taking `n % 10` and `n //= 10`, then compare with the original. Negative numbers return `False`.

**Q4. What about Unicode (accents, Devanagari)?**

**A.** Use `str.casefold()` instead of `lower()` and normalise with `unicodedata.normalize("NFC", s)`; combining characters can make visually equal strings differ.

**Q5. Can you find the longest palindromic substring?**

**A.** Yes, expand around each centre (2n-1 centres) in O(n^2) time and O(1) space; Manacher's algorithm does it in O(n).

**Q. Tricky interview question**

**Q**: What is the output?

```python
s = "Aba"
print(s == s[::-1], s.lower() == s.lower()[::-1], "A man" == "A man"[::-1])
```

**A.** `False True False`. `"Aba"` reversed is `"abA"`, which differs from `"Aba"` by case; after lowercasing both sides match. `"A man"` reversed is `"nam A"`, so it is not a palindrome unless spaces are removed and case is folded (even then, `"aman"` reversed is `"nama"`).

## [453. FizzBuzz](../../python-notes/17-interview-problems/453-fizzbuzz/notes.md)

**Q1. Why must 15 be checked first?**

**A.** Any multiple of 15 is also a multiple of 3 and 5, so `i % 3` would match first and `FizzBuzz` would never print.

**Q2. How do you avoid checking 15 explicitly?**

**A.** Build the output by concatenating `"Fizz"` if divisible by 3 and `"Buzz"` if divisible by 5; use the number if the result is empty.

**Q3. How do you make it extensible to more rules?**

**A.** Use a dict or list of `(divisor, word)` pairs and join the matching words, as in `fizzbuzz_rules`.

**Q4. What is the time and space complexity?**

**A.** O(n) time. Space is O(n) for a list or O(1) with a generator.

**Q5. Can you print without a loop?**

**A.** Yes, with a list comprehension or `map`, but a plain loop is clearer; interviewers care about correctness and clarity, not cleverness.

**Q. Tricky interview question**

**Q**: What is the output?

```python
print(["Fizz" * (i % 3 == 0) + "Buzz" * (i % 5 == 0) or i for i in range(13, 16)])
```

**A.** `[13, 14, 'FizzBuzz']`. For 13 both pieces are empty strings, so `"" or 13` gives `13` (an int, not a str). For 15 both multiplications give their words and the join is `"FizzBuzz"`. Note the mixed types in the list.

## [454. Fibonacci Series](../../python-notes/17-interview-problems/454-fibonacci-series/notes.md)

**Q1. Why is naive recursive Fibonacci slow?**

**A.** It solves the same subproblems repeatedly, so the call tree has about 2^n nodes (precisely O(phi^n), about 1.618^n).

**Q2. Time and space complexity of each approach?**

**A.** Naive O(2^n) time, O(n) stack. Memoized O(n) time, O(n) space. Iterative O(n) time, O(1) space. Fast doubling O(log n) time.

**Q3. How do you hit `RecursionError` and fix it?**

**A.** Memoized recursion for `n` above about 1000 exceeds the recursion limit. Use the iterative version (or `sys.setrecursionlimit`, which is risky).

**Q4. What is the difference between memoization and tabulation?**

**A.** Memoization is top-down: recurse and cache results. Tabulation is bottom-up: fill a table (or two variables) from the base cases, which is the iterative version.

**Q5. How would you produce Fibonacci numbers lazily?**

**A.** A generator with `yield`; callers use `itertools.islice(fib_gen(), 10)` to take the first ten.

**Q. Tricky interview question**

**Q**: How many function calls does naive `fib(20)` make, and how many entries does the cache of the memoized `fib(30)` hold?

```python
calls = 0
def fn(n):
    global calls
    calls += 1
    return n if n < 2 else fn(n - 1) + fn(n - 2)
fn(20)
print(calls)
```

**A.** `21891` calls for naive `fib(20)` (the count is `2 * fib(21) - 1`), versus only 21 distinct subproblems that memoization solves once each. The memoized `fib(30)` stores 31 results (n = 0..30). This is the exponential-versus-linear gap.

## [455. Factorial (recursive + iterative)](../../python-notes/17-interview-problems/455-factorial-recursive-iterative/notes.md)

**Q1. Why is `0! = 1`?**

**A.** It is the empty product and it keeps formulas such as `C(n, 0) = n! / (0! n!) = 1` consistent: there is exactly one way to arrange zero items.

**Q2. Recursive vs iterative: which is better in Python?**

**A.** Iterative. Python does not optimise tail calls and has a recursion limit of 1000 by default, so deep recursion fails and costs extra memory per frame.

**Q3. Time and space complexity?**

**A.** O(n) multiplications. Space is O(n) stack for recursion and O(1) extra for iteration (the result itself grows with about n log n bits).

**Q4. Can you raise the recursion limit?**

**A.** `sys.setrecursionlimit(10_000)` works but risks crashing the interpreter on a real stack overflow. Prefer iteration.

**Q5. How would you compute `n!` modulo a number for huge n?**

**A.** Multiply in a loop and take `% mod` at each step, so numbers stay small: `result = result * i % mod`.

**Q. Tricky interview question**

**Q**: What happens here?

```python
import math
print(math.factorial(0))
print(math.factorial(5))
try:
    math.factorial(3.0)
except Exception as e:
    print(type(e).__name__, e)
try:
    math.factorial(-1)
except ValueError as e:
    print(e)
```

**A.**

```
1
120
TypeError 'float' object cannot be interpreted as an integer
factorial() not defined for negative values
```
`0!` is 1 by definition. Since Python 3.10 floats (even `3.0`) are rejected with `TypeError`; negative integers raise `ValueError`. (Exact message wording can differ between Python versions.)

## [456. Find Duplicates in List](../../python-notes/17-interview-problems/456-find-duplicates-in-list/notes.md)

**Q1. What is the most efficient way to check if a list has duplicates?**

**A.** `len(items) != len(set(items))`, O(n) time and O(n) space, or stop early with a `seen` set and return at the first repeat.

**Q2. How can you find duplicates without extra memory?**

**A.** Sort the list in place and compare neighbours: O(n log n) time, O(1) extra space (but it changes the original order).

**Q3. How do you remove duplicates but keep order?**

**A.** `list(dict.fromkeys(items))` (dicts preserve insertion order since Python 3.7).

**Q4. How do you find duplicate rows in a list of dicts?**

**A.** Convert each dict to a hashable key such as `tuple(sorted(d.items()))` and count with `Counter`.

**Q5. How does this relate to databases?**

**A.** `SELECT email, COUNT(*) FROM users GROUP BY email HAVING COUNT(*) > 1` finds duplicates, and a `UNIQUE` constraint prevents them.

**Q. Tricky interview question**

**Q**: What is the output?

```python
a = [1, 2, 2, 3, 3, 3]
print(len(a) != len(set(a)))
print(set([1, 1.0, True]))
print([x for x in a if a.count(x) > 1])
```

**A.**

```
True
{1}
[2, 2, 3, 3, 3]
```
`1`, `1.0` and `True` are equal and share the same hash, so a set keeps only one of them. The list comprehension returns every occurrence of repeated values, not each duplicate once, and is O(n^2).

## [457. Flatten Nested List](../../python-notes/17-interview-problems/457-flatten-nested-list/notes.md)

**Q1. Recursion vs explicit stack: which is better?**

**A.** Recursion is shorter and clearer, but limited by Python's recursion limit (about 1000). The explicit stack has no such limit and is safe for deep or untrusted data.

**Q2. Why use a generator?**

**A.** It yields values lazily, using O(depth) memory, and the caller can stop early (for example `next()` or `itertools.islice`).

**Q3. How do you flatten only one level?**

**A.** `[x for sub in data for x in sub]` or `itertools.chain.from_iterable(data)`.

**Q4. Time and space complexity?**

**A.** O(N) time where N is the total number of elements and nested lists. Space is O(N) for the output list plus O(depth) for the stack.

**Q5. How would you flatten a nested dict?**

**A.** Recurse over `items()` and join keys with a separator (`{"a": {"b": 1}}` -> `{"a.b": 1}`), the same pattern as flattening lists.

**Q. Tricky interview question**

**Q**: What is the output?

```python
def flat(x):
    for i in x:
        try:
            iter(i)
            yield from flat(i)
        except TypeError:
            yield i

try:
    print(list(flat(["ab"])))
except RecursionError:
    print("RecursionError")
```

**A.** `RecursionError`. A string is iterable, and iterating over `"ab"` gives `"a"`, and iterating over `"a"` gives `"a"` again, so the recursion never reaches a non-iterable leaf. Exclude `str` and `bytes` (or check `isinstance(i, list)`).

## [458. Group Anagrams](../../python-notes/17-interview-problems/458-group-anagrams/notes.md)

**Q1. Time and space complexity of the sorted-key solution?**

**A.** O(n x k log k) time (n words of length k, sorting each) and O(n x k) space for the groups.

**Q2. Can you do better than sorting?**

**A.** Yes. A 26-count tuple key gives O(n x k) time, but it only works for a fixed alphabet.

**Q3. Why `defaultdict(list)` instead of a plain dict?**

**A.** It creates an empty list on first access of a missing key, so you avoid the `if key not in d` check.

**Q4. Does the output order matter?**

**A.** Since Python 3.7 dicts keep insertion order, so groups appear in order of first occurrence. If an interviewer says "any order", sort or normalise in tests.

**Q5. How do you handle Unicode words?**

**A.** Normalise first (`unicodedata.normalize("NFC", w).casefold()`) and use the sorted-string key; the fixed 26-slot array breaks for non-ASCII input.

**Q. Tricky interview question**

**Q**: What is the output?

```python
d = {}
try:
    d[["a"]] = 1
except TypeError as e:
    print(e)
d[tuple(["a"])] = 1
print(d)
print(sorted("eat") == sorted("tea"), "".join(sorted("eat")))
```

**A.**

```
unhashable type: 'list'
{('a',): 1}
True aet
```
Mutable lists cannot be dictionary keys because their hash could change; tuples are immutable and hashable. `sorted("eat")` returns the list `['a', 'e', 't']`, so you join it back into a string to build a key.

## [459. Two Sum Problem](../../python-notes/17-interview-problems/459-two-sum-problem/notes.md)

**Q1. What are the time and space complexities of each approach?**

**A.** Brute force O(n^2) time, O(1) space. Hash map O(n) time, O(n) space. Sort + two pointers O(n log n) time, O(1) extra space but it loses original indices unless you keep them.

**Q2. Why does the hash map approach handle duplicates like `[3, 3]`?**

**A.** When the second 3 arrives, the first 3 is already stored, so the complement 3 is found before the second one is inserted.

**Q3. How do you return the values instead of indices?**

**A.** Return `(need, value)` instead of the indices; with sorted input, two pointers needs no extra memory.

**Q4. What if the array is sorted?**

**A.** Use two pointers from both ends: sum too small, move left up; too large, move right down. O(n) time and O(1) space.

**Q5. How do you extend this to 3Sum?**

**A.** Sort, fix one element, and run two-pointer two-sum on the rest, skipping duplicates: O(n^2).

**Q. Tricky interview question**

**Q**: What is the output?

```python
nums = [3, 3]
print(nums.index(3))
print({v: i for i, v in enumerate(nums)})
print([(i, j) for i in range(2) for j in range(2) if nums[i] + nums[j] == 6 and i != j])
```

**A.**

```
0
{3: 1}
[(0, 1), (1, 0)]
```
`list.index` returns the first match only. A dict comprehension overwrites the earlier key, leaving index 1. Without `j > i` the nested loop counts each pair twice, once per order. The one-pass hash map approach returns `(0, 1)` correctly.

## [460. Valid Parentheses](../../python-notes/17-interview-problems/460-valid-parentheses/notes.md)

**Q1. Why a stack and not a counter?**

**A.** Brackets nest, so the latest opener must close first (LIFO). A counter cannot tell `(]` from `()`.

**Q2. Time and space complexity?**

**A.** O(n) time (one pass) and O(n) space in the worst case, for example `"((((("`.

**Q3. Can we do it in O(1) space?**

**A.** Only for a single bracket type (one counter). With several types you need the stack.

**Q4. What about an empty string?**

**A.** Valid. Nothing is unmatched.

**Q5. How would you extend it to HTML tags?**

**A.** Push tag names instead of characters and compare the closing tag name with the stack top.

**Q. Tricky interview question**

**Q**: What is the output?

```python
def is_valid(s):
    stack = []
    pairs = {")": "(", "]": "[", "}": "{"}
    for ch in s:
        if ch in pairs:
            if not stack or stack.pop() != pairs[ch]:
                return False
        else:
            stack.append(ch)
    return not stack

print(is_valid("a(b)c"), is_valid("()"), is_valid("(("))
```

**A.**

```
False True False
```
Letters like `a` and `b` go to the `else` branch and are pushed as if they were openers. When `)` arrives it pops `b`, which is not `(`, so the result is `False`. The fix is `elif ch in OPENERS:` so that other characters are ignored (see `main.py`).

## [461. Merge Two Sorted Lists](../../python-notes/17-interview-problems/461-merge-two-sorted-lists/notes.md)

**Q1. Time and space complexity?**

**A.** O(n + m) time. Plain list version uses O(n + m) space for the output. Linked list version uses O(1) extra space because it relinks nodes.

**Q2. Why a dummy head node?**

**A.** It removes the special case for the first node, so the loop body is the same every time.

**Q3. How do you merge k sorted lists?**

**A.** Use a min-heap of the k current heads (`heapq.merge`), O(N log k).

**Q4. Is the merge stable?**

**A.** Yes when you use `<=` and take from the first list on ties.

**Q5. When is `sorted(a + b)` acceptable?**

**A.** For small inputs. Python's Timsort detects the two sorted runs and merges them in about O(n) anyway, but the explicit merge is what the interviewer wants to see.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from heapq import merge

m = merge([1, 3], [2, 4])
print(list(m), list(m))
print(sorted([3, 1] + [2]) == list(merge([1, 3], [2])))
print(list(merge([3, 1], [2, 4])))
```

**A.**

```
[1, 2, 3, 4] []
True
[2, 3, 1, 4]
```
`merge` returns an iterator, so the second `list(m)` is empty. The result is correct only when each input is sorted. With the unsorted input `[3, 1]` the algorithm still runs but the output order is wrong.

## [462. Binary Search](../../python-notes/17-interview-problems/462-binary-search/notes.md)

**Q1. Time and space complexity?**

**A.** O(log n) time. O(1) space for the iterative version, O(log n) stack for the recursive one.

**Q2. Why `mid = lo + (hi - lo) // 2`?**

**A.** In fixed-size integer languages `lo + hi` can overflow. In Python it cannot, but it shows you know the risk.

**Q3. How do you find the first occurrence of a duplicate?**

**A.** Use `lower_bound` / `bisect_left`, then check `nums[i] == target`.

**Q4. What does binary search need from the data?**

**A.** Sorted order and O(1) random access (arrays, not linked lists).

**Q5. Can you binary search on an answer, not an array?**

**A.** Yes. If a yes/no check is monotonic (for example "can we ship in D days with capacity X?"), search on X.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from bisect import bisect_left, bisect_right

a = [1, 2, 2, 2, 3]
print(bisect_left(a, 2), bisect_right(a, 2))
print(bisect_left(a, 10), bisect_right(a, 0))
print(bisect_left([3, 1, 2], 2))
```

**A.**

```
1 4
5 0
2
```
`bisect_left` gives the first insert position, `bisect_right` the one after the last equal item. Missing values give `len(a)` or `0`. The last line is a trap: the list is not sorted, so Python does not raise an error, it just returns a meaningless index.

## [463. Bubble Sort](../../python-notes/17-interview-problems/463-bubble-sort/notes.md)

**Q1. What is the time complexity?**

**A.** Worst and average O(n^2). Best case O(n) with the early-exit flag on sorted input.

**Q2. Is it stable? In place?**

**A.** Yes, stable (with strict `>`) and in place with O(1) extra space.

**Q3. Why is it rarely used?**

**A.** It does O(n^2) swaps and comparisons. Even insertion sort is faster on average.

**Q4. What sort does Python use?**

**A.** Timsort: a hybrid of merge sort and insertion sort, O(n log n) worst case, O(n) on nearly sorted data, and stable.

**Q5. How many passes does reversed `[5, 4, 3, 2, 1]` need?**

**A.** n - 1 = 4 passes and 10 swaps (see the advanced example).

**Q. Tricky interview question**

**Q**: What is the output?

```python
a = [3, 1, 2]
b = a.sort()
print(a, b)
c = sorted(a, reverse=True)
print(a, c)
```

**A.**

```
[1, 2, 3] None
[1, 2, 3] [3, 2, 1]
```
`list.sort()` sorts in place and returns `None`, so `b` is `None`. `sorted()` returns a new list and leaves the original alone. This is the most common sort bug in real code (`a = a.sort()` destroys the data).

## [464. Quick Sort](../../python-notes/17-interview-problems/464-quick-sort/notes.md)

**Q1. Time complexity?**

**A.** Average O(n log n), worst O(n^2) when pivots are always the smallest or largest item.

**Q2. Is it stable?**

**A.** The in-place version is not stable. The list-comprehension version keeps equal items together but is not guaranteed to be stable in general.

**Q3. Space complexity?**

**A.** In-place with smaller-side recursion: O(log n) stack. The simple version: O(n) extra lists.

**Q4. Quick sort vs merge sort?**

**A.** Merge sort is always O(n log n) and stable but needs O(n) extra space. Quick sort is in place and usually faster in practice but has a bad worst case.

**Q5. What is quickselect?**

**A.** Partition like quick sort but recurse only into the side containing the k-th item. Average O(n).

**Q. Tricky interview question**

**Q**: What is the output?

```python
def qs(a):
    if len(a) <= 1:
        return a
    p = a[0]
    return qs([x for x in a[1:] if x < p]) + [p] + qs([x for x in a[1:] if x >= p])

print(qs([3, 1, 3, 2]))
import sys
try:
    qs(list(range(2000)))
except RecursionError:
    print("RecursionError")
```

**A.**

```
[1, 2, 3, 3]
RecursionError
```
The first pivot choice is correct for duplicates (`>=` keeps them). But the first element as pivot on already sorted input recurses 2000 levels deep, which crosses Python's default limit of 1000, so it raises `RecursionError`. A random pivot avoids this.

## [465. Merge Sort](../../python-notes/17-interview-problems/465-merge-sort/notes.md)

**Q1. Time and space complexity?**

**A.** O(n log n) in best, average and worst case. O(n) extra space for the merge buffers.

**Q2. Why is it stable?**

**A.** When items are equal, the merge takes from the left half first (`<=`), keeping the original order.

**Q3. Merge sort vs quick sort?**

**A.** Merge sort: guaranteed O(n log n), stable, extra space. Quick sort: in place, usually faster, worst case O(n^2), not stable.

**Q4. What is an inversion?**

**A.** A pair `i < j` with `a[i] > a[j]`. Merge sort counts them in O(n log n); brute force is O(n^2).

**Q5. Why is it good for linked lists?**

**A.** Merging relinks nodes with O(1) extra space, and it does not need random access.

**Q. Tricky interview question**

**Q**: What is the output?

```python
data = [("b", 2), ("a", 1), ("c", 2), ("d", 1)]
print(sorted(data, key=lambda t: t[1]))
print(sorted(data, key=lambda t: t[1], reverse=True))
```

**A.**

```
[('a', 1), ('d', 1), ('b', 2), ('c', 2)]
[('b', 2), ('c', 2), ('a', 1), ('d', 1)]
```
Python's sort is stable. Even with `reverse=True`, equal items keep their original relative order (`b` before `c`, `a` before `d`). `reverse=True` is not the same as reversing the stable result.

## [466. Find Missing Number](../../python-notes/17-interview-problems/466-find-missing-number/notes.md)

**Q1. Which approach is best?**

**A.** Sum or XOR: O(n) time, O(1) space. Sorting is O(n log n). A set is O(n) space but very readable.

**Q2. Why does XOR work?**

**A.** `a ^ a = 0` and `a ^ 0 = a`, and XOR is commutative. All present numbers cancel with their partners from `0..n`.

**Q3. Can the sum method overflow?**

**A.** Not in Python. In fixed-width integer languages it can, so XOR is safer there.

**Q4. What if two numbers are missing?**

**A.** Use the sum and the sum of squares, or XOR with a split by a set bit, or a set difference.

**Q5. What if the list is sorted?**

**A.** Use binary search on `nums[i] == i` for O(log n).

**Q. Tricky interview question**

**Q**: What is the output?

```python
nums = [0, 1, 3]
n = len(nums)
print(n * (n + 1) / 2 - sum(nums))
print(n * (n + 1) // 2 - sum(nums))
print(0 ^ 1 ^ 3 ^ 0 ^ 1 ^ 2 ^ 3)
```

**A.**

```
2.0
2
2
```
`/` always gives a float, even when the result is whole. `//` stays an integer. The XOR line is the XOR of the list `[0, 1, 3]` and the full range `0..3`; everything cancels except `2`.

## [467. Count Word Frequency](../../python-notes/17-interview-problems/467-count-word-frequency/notes.md)

**Q1. Time complexity of counting words?**

**A.** O(n) for n words, because each dict update is O(1) on average.

**Q2. `Counter.most_common(k)` complexity?**

**A.** It uses `heapq.nlargest` for small k, so about O(n log k). With no argument it sorts everything: O(n log n).

**Q3. dict vs defaultdict vs Counter?**

**A.** `dict.get(w, 0) + 1` is plain. `defaultdict(int)` removes the `get`. `Counter` adds `most_common`, arithmetic and takes an iterable directly.

**Q4. How do you count words in a huge file?**

**A.** Read line by line and update one Counter, so memory depends on unique words, not file size.

**Q5. How do you make it case-insensitive?**

**A.** Use `text.lower()`, or `str.casefold()` for non-English text.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from collections import Counter, defaultdict

d = defaultdict(int)
print(d["x"], len(d))
c = Counter()
print(c["x"], len(c))
print(Counter("aabbbc").most_common(2))
print(Counter("ab") == Counter("ba"))
```

**A.**

```
0 1
0 0
[('b', 3), ('a', 2)]
True
```
Reading a missing key from `defaultdict` creates the key (length becomes 1). `Counter` returns 0 without creating it (length stays 0). Counters ignore order, so `Counter("ab") == Counter("ba")` is `True`; that is the anagram check.

## [468. Remove Duplicates](../../python-notes/17-interview-problems/468-remove-duplicates/notes.md)

**Q1. Time and space complexity?**

**A.** O(n) time and O(n) space with a set or dict. O(1) space for the sorted two-pointer version.

**Q2. How do you keep order?**

**A.** `dict.fromkeys(items)` (guaranteed order since Python 3.7) or a loop with a `seen` set.

**Q3. How do you dedupe a list of dicts?**

**A.** Use a key, for example `dedupe_by(rows, key=lambda r: r["id"])`, or convert each dict to a tuple of items if values are hashable.

**Q4. Does `set` keep the first or last duplicate?**

**A.** The first inserted object is kept; later equal items are ignored.

**Q5. How do you remove duplicates in pandas?**

**A.** `df.drop_duplicates(subset=["email"])`.

**Q. Tricky interview question**

**Q**: What is the output?

```python
print(list(dict.fromkeys("banana")))
print({1, 1.0, True})
print(len({(1, 2), (1, 2), [1, 2].__class__}))
a = [1, 1, 2]
print(set(a) == {1, 2}, list(set(a)) == [1, 2])
```

**A.**

```
['b', 'a', 'n']
{1}
2
True True
```
`1 == 1.0 == True` and they have the same hash, so the set keeps only the first one (`1`). The tuple `(1, 2)` appears twice, so the set has one tuple plus the `list` class: size 2. The last `True` is a coincidence for small ints (they hash to themselves); never rely on set order.

## [469. Matrix Rotation](../../python-notes/17-interview-problems/469-matrix-rotation/notes.md)

**Q1. Time and space complexity?**

**A.** O(n*m) time. New-matrix version uses O(n*m) space, in-place square version uses O(1).

**Q2. Where does the item at `(r, c)` go after a clockwise rotation of an N x N matrix?**

**A.** To `(c, N - 1 - r)`.

**Q3. How do you rotate counter-clockwise in place?**

**A.** Transpose, then reverse the order of the rows (or reverse each row first, then transpose).

**Q4. Why does `zip(*m)` work?**

**A.** `*m` unpacks the rows as separate arguments, and `zip` groups the first items, then the second items, and so on, which are the columns.

**Q5. Can you rotate a non-square matrix in place?**

**A.** Not with the swap method, because the shape changes. Create a new matrix.

**Q. Tricky interview question**

**Q**: What is the output?

```python
m = [[1, 2], [3, 4]]
print(list(zip(*m)))
print(list(zip(*m[::-1])))
m2 = [[0] * 2] * 2
m2[0][0] = 9
print(m2)
```

**A.**

```
[(1, 3), (2, 4)]
[(3, 1), (4, 2)]
[[9, 0], [9, 0]]
```
`zip(*m)` transposes and yields tuples. Reversing the rows first gives the clockwise rotation. The last line shows that `[[0] * 2] * 2` repeats the same inner list, so changing one row changes both.

## [470. Pascal's Triangle](../../python-notes/17-interview-problems/470-pascals-triangle/notes.md)

**Q1. Time and space complexity of the full triangle?**

**A.** O(n^2) time and O(n^2) space. A single row needs O(k) space if you keep only the previous row.

**Q2. How is Pascal's triangle linked to combinations?**

**A.** Cell `(n, k)` equals `C(n, k) = n! / (k! (n - k)!)`.

**Q3. What is the sum of row n?**

**A.** `2^n`.

**Q4. How do you get row k directly in O(k) time?**

**A.** Use `C(k, i + 1) = C(k, i) * (k - i) // (i + 1)` to walk across the row.

**Q5. Which DP idea does this show?**

**A.** Each cell depends only on the previous row, so you can drop older rows to save space.

**Q. Tricky interview question**

**Q**: What is the output?

```python
from math import comb

row = [1]
for _ in range(3):
    row = [1] + [a + b for a, b in zip(row, row[1:])] + [1]
print(row)
print([comb(3, k) for k in range(4)] == row)
print(comb(5, 7), comb(0, 0))
```

**A.**

```
[1, 3, 3, 1]
True
0 1
```
Row 3 is `[1, 3, 3, 1]`, which equals the binomial coefficients `C(3, k)`. `comb(5, 7)` is `0` (you cannot choose 7 from 5, and Python returns 0 instead of raising), and `comb(0, 0)` is `1`.

## [471. Implement Stack](../../python-notes/17-interview-problems/471-implement-stack/notes.md)

**Q1. What are the time complexities?**

**A.** `push`, `pop`, `peek`, `is_empty` are all O(1) (amortized for `list.append`).

**Q2. Why is `list.append` "amortized" O(1)?**

**A.** The list sometimes resizes, which costs O(n), but spread over many appends the average is O(1).

**Q3. List vs deque vs linked list for a stack?**

**A.** List is simplest and fastest in practice. `deque` has true O(1) at both ends. A linked list has no resize but uses more memory per item.

**Q4. How do you get the minimum in O(1)?**

**A.** Keep a second stack of running minimums (`MinStack`).

**Q5. Name classic stack problems.**

**A.** Valid parentheses, evaluating postfix expressions, next greater element, DFS, undo/redo, browser history.

**Q. Tricky interview question**

**Q**: What is the output?

```python
stack = [1, 2, 3]
print(stack.pop(), stack)
print(stack[-1], stack.pop(0), stack)
try:
    [].pop()
except IndexError as e:
    print(e)
print(bool([]), bool([0]))
```

**A.**

```
3 [1, 2]
2 1 [2]
pop from empty list
False True
```
`pop()` removes from the end. In the second line the arguments are evaluated left to right: `stack[-1]` is `2`, then `pop(0)` removes `1`, then `stack` prints `[2]`. An empty list is falsy, but `[0]` is truthy because it has an item.

## [472. Implement Queue](../../python-notes/17-interview-problems/472-implement-queue/notes.md)

**Q1. Why is `list.pop(0)` slow?**

**A.** Removing index 0 shifts all remaining elements one place left: O(n). `deque` is a doubly-linked list of blocks, so both ends are O(1).

**Q2. Implement a queue using two stacks.**

**A.** Push to `inbox`. On dequeue, if `outbox` is empty, pop everything from `inbox` into `outbox` (this reverses order). Pop from `outbox`. Each element moves at most once, so amortized O(1). See `QueueWithTwoStacks` in main.py.

**Q3. What is a circular queue and why use it?**

**A.** A fixed array with `head` and `size`; the tail index is `(head + size) % capacity`. No allocation, constant memory, natural back-pressure. Used in network buffers and logging.

**Q4. Difference between `queue.Queue`, `asyncio.Queue`, `multiprocessing.Queue`?**

**A.** `queue.Queue` is thread-safe and blocking; `asyncio.Queue` is for coroutines in a single event loop (not thread-safe); `multiprocessing.Queue` pickles items across processes.

**Q5. How would you implement a priority queue?**

**A.** `heapq` with `(priority, counter, item)` tuples; the counter keeps FIFO order for equal priorities and avoids comparing items. (See topic 077.)

**Q. Tricky interview question**

```python
from collections import deque
d = deque([1, 2, 3], maxlen=3)
d.append(4)
print(list(d))
d.appendleft(0)
print(list(d))
```

**A.** `[2, 3, 4]` then `[0, 2, 3]`. With `maxlen`, a full deque silently discards from the opposite end: appending on the right drops the leftmost item, `appendleft` drops the rightmost. That makes `deque(maxlen=N)` a perfect "last N items" buffer, but it is also a silent data-loss trap.

## [473. Implement Linked List](../../python-notes/17-interview-problems/473-implement-linked-list/notes.md)

**Q1. Array vs linked list?**

**A.** Array: O(1) index access, O(n) insert in the middle, cache friendly. Linked list: O(1) insert/delete at a known node, O(n) access, extra memory per pointer. In Python, list is usually faster in practice due to cache locality.

**Q2. How do you find the middle node?**

**A.** Slow/fast pointers: when fast reaches the end, slow is at the middle. One pass, O(1) space.

**Q3. How does Floyd's cycle detection work?**

**A.** Fast moves 2 steps, slow 1. Inside a loop the gap changes by 1 each iteration, so they must meet. O(n) time, O(1) space (a set of visited ids is O(n) space).

**Q4. Why add a tail pointer?**

**A.** It makes `append` O(1). The cost: you must update it on delete of the last node.

**Q5. Singly vs doubly linked list?**

**A.** Doubly has `prev` too: O(1) delete of a given node and backward walk, at the cost of more memory. LRU caches use a doubly linked list (topic 474).

**Q. Tricky interview question**

```python
class Node:
    def __init__(self, v): self.v, self.next = v, None

a = Node(1); b = Node(2); a.next = b
b = Node(3)
print(a.next.v)
```

**A.** `2`. `b = Node(3)` rebinds the name `b`; it does not change the object that `a.next` still points to. Python variables are references (labels), not boxes. To change the list you must assign to `a.next`.

## [474. Implement LRU Cache](../../python-notes/17-interview-problems/474-implement-lru-cache/notes.md)

**Q1. Why a doubly (not singly) linked list?**

**A.** To unlink a node in O(1) you need its `prev`. With a singly list you would have to search for it: O(n).

**Q2. Why sentinel head and tail nodes?**

**A.** They remove special cases for empty list/first/last node, so `_remove` and `_add_front` have no `None` checks.

**Q3. What is the time and space complexity?**

**A.** `get` and `put` are O(1); space is O(capacity).

**Q4. LRU vs LFU vs FIFO?**

**A.** FIFO evicts oldest inserted; LRU evicts least recently used; LFU evicts least frequently used (needs counters, better for stable hot sets, worse at adapting).

**Q5. How do you make it thread-safe and add expiry?**

**A.** Wrap `get/put` in a `threading.Lock` (or use asyncio single-thread). For TTL store an expiry timestamp per key and check it lazily on `get` (see `TTLCache` in main.py), using `time.monotonic()`.

**Q. Tricky interview question**

```python
from functools import lru_cache

@lru_cache(maxsize=2)
def f(x: int) -> int:
    print("compute", x)
    return x * 2

f(1); f(2); f(1); f(3); f(2)
print(f.cache_info().hits, f.cache_info().misses)
```

**A.** Prints `compute 1`, `compute 2`, `compute 3`, `compute 2`, then `1 4`. f(1) miss, f(2) miss, f(1) hit (1 becomes recent), f(3) miss and evicts 2, f(2) miss again. Hits 1, misses 4.

## [475. Implement Trie](../../python-notes/17-interview-problems/475-implement-trie/notes.md)

**Q1. Time and space complexity?**

**A.** insert/search/starts_with are O(L). Space is O(total characters) in the worst case, less when prefixes are shared.

**Q2. Trie vs hash set?**

**A.** Hash set: O(L) exact lookup (hashing the string), no prefix queries. Trie: exact and prefix queries, sorted traversal, but more memory per character.

**Q3. How do you reduce trie memory?**

**A.** Compress chains into a radix/Patricia tree, use `__slots__`, or store children in arrays for small alphabets.

**Q4. How to rank autocomplete results?**

**A.** Store a frequency/score at word-end nodes, and use a heap (`heapq.nlargest`) while collecting, or cache the top-k at each node.

**Q5. How would you implement delete?**

**A.** Recursively walk down, unset `is_end`, then on the way back prune any child with no children and no `is_end`. See `Trie.delete` in main.py.

**Q. Tricky interview question**

```python
root: dict = {}
for w in ("a", "ab"):
    node = root
    for ch in w:
        node = node.setdefault(ch, {})
    node["$"] = True
print(root)
```

**A.** `{'a': {'$': True, 'b': {'$': True}}}`. "a" is both a complete word and a prefix of "ab", so node `a` has the end marker and a child `b`. This is why `is_end` must be a separate flag, not "has no children".

## [476. Implement Decorator](../../python-notes/17-interview-problems/476-implement-decorator/notes.md)

**Q1. What does `@d` do?**

**A.** It is exactly `func = d(func)`, executed once right after `def`.

**Q2. Why `functools.wraps`?**

**A.** It copies `__name__`, `__doc__`, `__module__`, `__wrapped__` etc. from the original to the wrapper so debugging, docs, `inspect.signature` and FastAPI introspection keep working.

**Q3. How do you write a decorator with arguments?**

**A.** Three layers: factory(args) -> decorator(func) -> wrapper(*a, **k). `@retry(3)` calls the factory first.

**Q4. Order of stacked decorators?**

**A.** `@A @B def f` is `f = A(B(f))`: B wraps first (innermost), A runs first at call time.

**Q5. Class-based decorator vs function-based?**

**A.** A class with `__init__(func)` and `__call__` can keep state easily (e.g. call counter). Use `functools.update_wrapper(self, func)`. Instance-method decorating needs `__get__`, so function-based is simpler.

**Q. Tricky interview question**

```python
def deco(f):
    print("decorating", f.__name__)
    def wrapper(*a, **k):
        print("calling")
        return f(*a, **k)
    return wrapper

@deco
def hello(): pass

print("defined")
hello(); hello()
```

**A.** `decorating hello`, `defined`, `calling`, `calling`. The decorator body runs once when the function is defined (import time); the wrapper runs on every call. Decorators with side effects therefore run at import time.

## [477. Implement Context Manager](../../python-notes/17-interview-problems/477-implement-context-manager/notes.md)

**Q1. What happens if `__enter__` raises?**

**A.** `__exit__` is NOT called (the with block never started). Only after a successful `__enter__` is `__exit__` guaranteed.

**Q2. What are the three arguments of `__exit__`?**

**A.** Exception type, value, traceback; all `None` if no exception occurred.

**Q3. `with a, b:` order?**

**A.** Enter a then b; exit b then a (LIFO). Use `contextlib.ExitStack` when the number of managers is dynamic.

**Q4. Class-based vs `@contextmanager`?**

**A.** `@contextmanager` is shorter for simple cases. Class-based is better when you need reusable state, reentrancy or a specific `__exit__` return behavior.

**Q5. How does `with` relate to `try/finally`?**

**A.** `with` is roughly try/except/finally in one construct: enter, body, and `__exit__` as the finally block that also receives the exception info.

**Q. Tricky interview question**

```python
class A:
    def __enter__(self): print("enter"); return self
    def __exit__(self, *exc): print("exit"); return True

with A():
    print("body")
    raise ValueError("boom")
print("after")
```

**A.** `enter`, `body`, `exit`, `after`. `__exit__` returned `True`, so the ValueError is silently swallowed and execution continues after the block. This is how `contextlib.suppress` works, and why returning `True` carelessly hides bugs.

## [478. Implement Iterator](../../python-notes/17-interview-problems/478-implement-iterator/notes.md)

**Q1. Iterable vs iterator?**

**A.** Iterable has `__iter__` returning an iterator; iterator has `__next__` and `__iter__` (returns self). A list is iterable, not an iterator; `iter(list)` is an iterator.

**Q2. What does a `for` loop really do?**

**A.** `it = iter(obj)`, then `while True: try: x = next(it) except StopIteration: break`.

**Q3. How do you make an infinite iterator safely?**

**A.** `__next__` never raises; the consumer stops with `break` or `itertools.islice`.

**Q4. Iterator class vs generator?**

**A.** A generator function is a shorter way to build an iterator. Use a class when you need extra methods, `__len__`, or complex state.

**Q5. How does `iter(callable, sentinel)` work?**

**A.** It calls `callable()` repeatedly until it returns `sentinel`, e.g. `iter(lambda: f.read(1024), b"")` to read a file in chunks.

**Q. Tricky interview question**

```python
nums = [1, 2, 3]
it = iter(nums)
print(sum(it))
print(sum(it))
print(list(zip(nums, nums)))
```

**A.** `6`, `0`, `[(1, 1), (2, 2), (3, 3)]`. `sum(it)` exhausts the iterator, so the second sum has nothing left. The list `nums` itself is an iterable and can be iterated again and again.

## [479. Implement Generator](../../python-notes/17-interview-problems/479-implement-generator/notes.md)

**Q1. Generator vs list comprehension?**

**A.** List comprehension builds everything now (memory O(n)); a generator expression is lazy (memory O(1)) but single-use and has no `len()` or indexing.

**Q2. What does `yield from` do?**

**A.** Delegates to a sub-iterable, forwarding values (and `send`/`throw`), and returns the sub-generator's `return` value. Cleaner than a manual `for ... yield` loop.

**Q3. How is a generator different from a normal function?**

**A.** A call returns a generator object without running the body; local state is preserved between yields, and execution resumes after the last yield.

**Q4. How do you clean up resources in a generator?**

**A.** Use `try/finally` around the yield. `close()` raises `GeneratorExit` at the paused yield, so `finally` runs. Garbage collection also closes it.

**Q5. What are async generators?**

**A.** `async def` with `yield`; consumed by `async for`. Used for streaming I/O such as LLM tokens or paginated async APIs.

**Q. Tricky interview question**

```python
def g():
    x = yield 1
    print("got", x)
    y = yield 2
    print("got", y)

it = g()
print(next(it))
print(it.send("A"))
print(next(it, "end"))
```

**A.** `1`, then `got A` and `2`, then `got None` and `end`. `send("A")` makes the first `yield` evaluate to "A". The final `next()` sends `None`, so `y` is `None`; the body then ends and `next(it, "end")` returns the default.

## [480. Implement Singleton](../../python-notes/17-interview-problems/480-implement-singleton/notes.md)

**Q1. Easiest singleton in Python?**

**A.** A module-level instance (modules are cached in `sys.modules`), or `@lru_cache` on a factory function.

**Q2. Metaclass vs `__new__` vs decorator?**

**A.** Metaclass: real class, works with subclasses, `__init__` runs once. `__new__`: simple but `__init__` re-runs. Decorator: replaces the class with a function, so `isinstance` and subclassing break.

**Q3. Is a singleton thread-safe by default?**

**A.** No. Use a lock with double-checked locking, or create the instance eagerly at import.

**Q4. Why is singleton considered an anti-pattern by some?**

**A.** Hidden global state, hard to test, tight coupling. Dependency injection gives the same sharing with explicit wiring.

**Q5. Does gunicorn with 4 workers share the singleton?**

**A.** No. Each worker process has its own copy. For shared state use Redis, a database, or a message broker.

**Q. Tricky interview question**

```python
class S:
    _inst = None
    def __new__(cls):
        if cls._inst is None:
            cls._inst = super().__new__(cls)
        return cls._inst
    def __init__(self):
        print("init")
        self.count = 0

a = S(); a.count = 5
b = S()
print(a is b, b.count)
```

**A.** prints `init` twice, then `True 0`. It IS a singleton, but `__init__` runs on every `S()` call and resets `count` to 0, even for `a`. Fix by initialising only once (flag) or using a metaclass.

## [481. Build REST API (FastAPI)](../../python-notes/17-interview-problems/481-build-rest-api-fastapi/notes.md)

**Q1. PUT vs PATCH?**

**A.** PUT replaces the whole resource (idempotent); PATCH changes only the sent fields.

**Q2. Which status codes for CRUD?**

**A.** POST 201 (+ `Location`), GET 200, PUT/PATCH 200, DELETE 204, not found 404, validation 422, conflict 409, unauthenticated 401, forbidden 403.

**Q3. What is idempotency?**

**A.** Repeating a request has the same effect as doing it once. GET, PUT, DELETE are idempotent; POST is not (use an idempotency key for payments).

**Q4. Offset vs cursor pagination?**

**A.** Offset is simple but slow and unstable on large/changing data; cursor (keyset) pagination uses "after id X", stays fast and consistent.

**Q5. `def` or `async def` for routes?**

**A.** Use `async def` with async libraries (httpx, asyncpg). A plain `def` runs in a threadpool, which is right for blocking code. Never call blocking code inside `async def`.

**Q. Tricky interview question**

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI()

@app.get("/items/me")
def me() -> dict: return {"who": "me"}

@app.get("/items/{item_id}")
def item(item_id: str) -> dict: return {"who": item_id}

print(TestClient(app).get("/items/me").json())
```

**A.** `{'who': 'me'}`. Routes match in definition order, so the fixed path `/items/me` must be declared BEFORE `/items/{item_id}`; reversed, `me` would be captured as an item_id.

## [482. Build Auth System (FastAPI+JWT)](../../python-notes/17-interview-problems/482-build-auth-system-fastapi-jwt/notes.md)

**Q1. Authentication vs authorization?**

**A.** Authentication = who are you (401 when failing). Authorization = what may you do (403 when failing).

**Q2. JWT vs server sessions?**

**A.** JWT is stateless and scales across servers, but cannot be revoked easily before expiry (use short expiry, refresh tokens, or a denylist). Sessions are revocable but need shared storage (Redis).

**Q3. What are the three parts of a JWT?**

**A.** Header (algorithm), payload (claims such as `sub`, `exp`), signature (HMAC/RSA over header.payload). Format: `xxxxx.yyyyy.zzzzz`.

**Q4. Why a refresh token?**

**A.** Keeps access tokens short-lived. A stolen access token expires quickly; the refresh token is stored more safely, rotated, and revocable server-side.

**Q5. How do you prevent user enumeration and brute force?**

**A.** Same error message for bad username and bad password, rate-limit login attempts, lockout/backoff, and constant-time comparison (done inside `verify`).

**Q. Tricky interview question**

```python
import base64, json
payload = {"sub": "bob", "role": "user"}
part = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip("=")
print(json.loads(base64.urlsafe_b64decode(part + "==")))
```

**A.** `{'sub': 'bob', 'role': 'user'}`. Anyone can read a JWT payload by base64-decoding it; no key needed. The signature only prevents tampering, not reading. Changing `role` to `admin` would break the signature and be rejected, but secrets must never be put inside a JWT.

## [483. Build File Upload API](../../python-notes/17-interview-problems/483-build-file-upload-api/notes.md)

**Q1. `bytes` vs `UploadFile` parameter?**

**A.** `bytes` loads the whole file into memory. `UploadFile` is a spooled temp file with async methods; large files go to disk, so it is the right choice.

**Q2. How do you enforce a size limit?**

**A.** Count bytes while streaming chunks and return 413 when over the limit (as in main.py); also set the limit at nginx/ASGI server level, and pre-check `Content-Length` (which can be faked, so keep the streaming check).

**Q3. How do you stop path traversal?**

**A.** Never use the client name for the storage path; generate ids, validate ids with a strict pattern (`isalnum`), and resolve paths inside a fixed directory.

**Q4. Where should production files be stored?**

**A.** Object storage (S3/GCS) with metadata in the database; use presigned URLs so large uploads bypass your API servers; local disk does not survive scaling to multiple instances.

**Q5. Why is `async def` with a blocking file write a problem?**

**A.** `out.write()` on a normal file blocks the event loop. For big files use `aiofiles` or run the writing in a threadpool (`run_in_threadpool`), or use a plain `def` route.

**Q. Tricky interview question**

```python
from fastapi import FastAPI, UploadFile
from fastapi.testclient import TestClient

app = FastAPI()

@app.post("/size")
async def size(file: UploadFile) -> dict[str, int]:
    a = len(await file.read())
    b = len(await file.read())
    return {"first": a, "second": b}

r = TestClient(app).post("/size", files={"file": ("x.bin", b"12345", "application/octet-stream")})
print(r.json())
```

**A.** `{'first': 5, 'second': 0}`. Reading advances the file position; the second `read()` starts at the end and returns empty bytes. Call `await file.seek(0)` to read again (for example after validating the header).

## [484. Build WebSocket Chat](../../python-notes/17-interview-problems/484-build-websocket-chat/notes.md)

**Q1. WebSocket vs HTTP polling vs SSE?**

**A.** Polling repeats HTTP requests (wasteful). SSE is one-way server-to-client over HTTP. WebSocket is full duplex on one connection; best for chat and games.

**Q2. How do you authenticate a WebSocket?**

**A.** Browsers cannot set custom headers on `new WebSocket()`, so send a short-lived token in the query string or a cookie, verify before `accept()`.

**Q3. How do you scale chat to many servers?**

**A.** Sticky sessions are not enough; use a pub/sub backbone (Redis, Kafka, NATS) so any server can deliver to any room.

**Q4. What if one client is slow?**

**A.** `await ws.send_json` blocks the broadcast loop. Use a per-connection send queue with a size limit and drop or disconnect slow clients.

**Q5. How do you detect dead connections?**

**A.** Ping/pong heartbeats with a timeout; Uvicorn does this by default (`--ws-ping-interval`).

**Q. Tricky interview question**

Your chat works with 1 uvicorn worker, but with `--workers 4` half the messages are "lost". Why?

```python
manager = ConnectionManager()  # module level object
# uvicorn app:app --workers 4  -> 4 separate processes, 4 separate managers
```

**A.** Each worker process has its own `manager`. A user connected to worker 1 is invisible to worker 3, so a broadcast only reaches sockets on the same worker. Fix with Redis pub/sub: every worker publishes messages and subscribes to the channel, then forwards to its local sockets.

## [485. Build Background Job System](../../python-notes/17-interview-problems/485-build-background-job-system/notes.md)

**Q1. BackgroundTasks vs Celery?**

**A.** BackgroundTasks run in the web process after the response: simple but lost on crash, no retries. Celery uses a broker and separate workers: durable, retries, scheduling.

**Q2. What does idempotent mean for jobs?**

**A.** Running it twice gives the same final result (e.g. dedupe on payment id), because retries and redelivery can run a job more than once.

**Q3. Why exponential backoff?**

**A.** Gives a failing dependency time to recover and avoids a retry storm; add jitter so clients do not retry in sync.

**Q4. At-most-once vs at-least-once?**

**A.** At-most-once may lose jobs, at-least-once may duplicate them. Most queues are at-least-once, so design idempotent handlers.

**Q5. How to stop workers gracefully?**

**A.** `await queue.join()` for pending jobs, then cancel worker tasks and `gather(..., return_exceptions=True)`.

**Q. Tricky interview question**

```python
import asyncio
async def main():
    q = asyncio.Queue()
    q.put_nowait(1)
    await q.join()
    print("done")
asyncio.run(main())
```

**A.** It hangs forever. `join()` waits until `task_done()` has been called once per item, and no worker ever consumed the item. Add a consumer that calls `task_done()`.

## [486. Build Caching Layer](../../python-notes/17-interview-problems/486-build-caching-layer/notes.md)

**Q1. What are cache-aside, write-through and write-back?**

**A.** Cache-aside: app reads cache, on miss loads DB and fills cache. Write-through: write cache and DB together. Write-back: write cache first, DB later (fast, risk of loss).

**Q2. How do you avoid stale data?**

**A.** TTL, explicit invalidation on update, versioned keys.

**Q3. LRU vs LFU?**

**A.** LRU evicts least recently used; LFU evicts least frequently used. LRU is simpler and good for most workloads.

**Q4. What is a cache stampede?**

**A.** Many requests recompute the same expired key at once. Use locks, request coalescing or early refresh.

**Q5. In-process cache vs Redis?**

**A.** In-process is fastest but per-process and lost on restart; Redis is shared across servers and survives restarts but adds a network hop.

**Q. Tricky interview question**

```python
from functools import lru_cache
@lru_cache(maxsize=None)
def f(x): return x
print(f([1]))
```

**A.** `TypeError: unhashable type: 'list'`. `lru_cache` builds its key from the arguments, so they must be hashable. Also note in `main.py` the `_MISSING` sentinel: without it, a cached `None` would be treated as a miss.

## [487. Build Rate Limiter](../../python-notes/17-interview-problems/487-build-rate-limiter/notes.md)

**Q1. Token bucket vs leaky bucket?**

**A.** Token bucket permits bursts up to capacity then a steady rate. Leaky bucket outputs at a constant rate (smooths traffic).

**Q2. Fixed vs sliding window?**

**A.** Fixed is cheap but has boundary bursts. Sliding log is exact but stores timestamps; sliding counter approximates with less memory.

**Q3. Distributed rate limiting?**

**A.** Central store (Redis) with atomic ops; accept small inaccuracy or use per-node quotas.

**Q4. What status code and headers?**

**A.** 429 with `Retry-After`; many APIs also send `X-RateLimit-Limit/Remaining/Reset`.

**Q5. What to key on?**

**A.** API key or user id when known, IP as fallback (NAT shares IPs), maybe per endpoint.

**Q. Tricky interview question**

A fixed window allows 100 requests per minute. Can a client send 200 requests in 2 seconds?

**A.** Yes. 100 requests at 12:00:59 and 100 more at 12:01:00 fall in different windows. This boundary burst is why sliding window or token bucket are preferred over a simple fixed window counter.

## [488. Build Email Service](../../python-notes/17-interview-problems/488-build-email-service/notes.md)

**Q1. SMTP port 25, 465, 587?**

**A.** 587 is submission with STARTTLS (recommended), 465 is implicit TLS, 25 is server-to-server and often blocked.

**Q2. Why a Protocol/transport abstraction?**

**A.** Swap SMTP for SES or a fake in tests without changing business code.

**Q3. What are SPF, DKIM, DMARC?**

**A.** DNS-based records proving the sender is authorised and the content is untampered; without them mail lands in spam.

**Q4. Which errors to retry?**

**A.** Temporary ones (connection drop, 4xx). Do not retry permanent failures (invalid mailbox, 5xx).

**Q5. How to make sending idempotent?**

**A.** Store a message id/dedupe key before sending so a retried job does not mail the user twice.

**Q. Tricky interview question**

```python
from string import Template
print(Template("Hi $name").substitute({}))
```

**A.** `KeyError: 'name'`. `substitute` is strict; `safe_substitute` leaves the placeholder untouched. The service uses strict `substitute` so a forgotten variable fails loudly instead of emailing "Hi $name" to a customer.

## [489. Build PDF Generator](../../python-notes/17-interview-problems/489-build-pdf-generator/notes.md)

**Q1. reportlab vs WeasyPrint?**

**A.** reportlab gives precise programmatic layout; WeasyPrint converts HTML/CSS so designers can own the template.

**Q2. Why generate in a background job?**

**A.** Big reports are slow and CPU heavy; run in a worker and notify/download later.

**Q3. How do you serve a large PDF?**

**A.** `StreamingResponse` or object storage (S3) with a pre-signed URL.

**Q4. How to test PDF output?**

**A.** Check header `%PDF-`, extract text with `pypdf`, or snapshot-compare rendered pages.

**Q5. What is Content-Disposition?**

**A.** Header telling the browser to download (`attachment`) or show inline, and the filename.

**Q. Tricky interview question**

```python
buf = io.BytesIO()
doc.build(story)
print(len(buf.read()))
```

**A.** `0`. After writing, the buffer position is at the end, so `read()` returns nothing. Use `buf.getvalue()` or `buf.seek(0)` first.

## [490. Build CSV Import/Export](../../python-notes/17-interview-problems/490-build-csv-import-export/notes.md)

**Q1. Why streaming export?**

**A.** Memory stays constant and the user starts receiving bytes immediately.

**Q2. Import all-or-nothing or partial?**

**A.** Depends on the business. Partial with an error report is friendlier; all-or-nothing is safer for money data. Use a DB transaction either way.

**Q3. How to import 1M rows fast?**

**A.** Batch inserts (`executemany` / `COPY`), chunked reading, run as a background job with progress.

**Q4. Why `utf-8-sig`?**

**A.** Excel adds a BOM; plain `utf-8` leaves `﻿` glued to the first header name.

**Q5. CSV vs JSON?**

**A.** CSV is flat, compact and spreadsheet-friendly; JSON handles nesting and types.

**Q. Tricky interview question**

```python
import csv, io
r = csv.DictReader(io.StringIO("a,b\n1,2\n"))
print(list(r)); print(list(r))
```

**A.** `[{'a': '1', 'b': '2'}]` then `[]`. A reader is an iterator; after one pass it is exhausted. Also every value is a string.

## [491. Async Concurrent Requests](../../python-notes/17-interview-problems/491-async-concurrent-requests/notes.md)

**Q1. gather vs TaskGroup?**

**A.** TaskGroup (3.11+) cancels siblings when one fails and groups errors in `ExceptionGroup`; gather is older and looser.

**Q2. Is asyncio parallel?**

**A.** No, it is concurrent on one thread. Great for I/O; CPU work needs processes.

**Q3. Why Semaphore?**

**A.** To cap in-flight requests and respect rate limits.

**Q4. How to run blocking code in async app?**

**A.** `await asyncio.to_thread(func, ...)` or a threadpool.

**Q5. What does `asyncio.TimeoutError` equal now?**

**A.** Since 3.11 it is an alias of built-in `TimeoutError`.

**Q. Tricky interview question**

```python
async def main():
    await asyncio.gather(asyncio.sleep(1), asyncio.sleep(1), asyncio.sleep(1))
```
How long does it take?

**A.** about 1 second, not 3. All three sleeps wait at the same time. But if one raised an exception, `gather` (without `return_exceptions`) re-raises it at once while the others keep running in the background.

## [492. Multiprocessing Example](../../python-notes/17-interview-problems/492-multiprocessing-example/notes.md)

**Q1. What is the GIL?**

**A.** A lock in CPython allowing one thread to execute bytecode at a time. Python 3.13 has an experimental free-threaded build, but it is not the default.

**Q2. Threads vs processes vs asyncio?**

**A.** asyncio and threads for I/O waiting; processes for CPU work.

**Q3. fork vs spawn?**

**A.** fork copies the parent (fast, unsafe with threads); spawn starts a fresh interpreter (safe, slower, needs the main guard).

**Q4. How do processes share data?**

**A.** Queue/Pipe, `shared_memory`, `Manager`, files, or a database. Data is copied (pickled) otherwise.

**Q5. How many workers?**

**A.** About `os.cpu_count()` for CPU-bound work.

**Q. Tricky interview question**

```python
import multiprocessing as mp
counter = 0
def inc():
    global counter
    counter += 1
if __name__ == "__main__":
    ps = [mp.Process(target=inc) for _ in range(4)]
    [p.start() for p in ps]; [p.join() for p in ps]
    print(counter)
```

**A.** `0`. Each process has its own copy of `counter`; changes in children are invisible to the parent. Use `mp.Value`, `mp.Queue` or return values from a pool.

Version note: since Python 3.14 the default start method on Linux changes from `fork` to `forkserver`; macOS/Windows already use `spawn`. Write code that works under spawn.

## [493. Threading Example](../../python-notes/17-interview-problems/493-threading-example/notes.md)

**Q1. Does the GIL make threads useless?**

**A.** No. It is released during blocking I/O, so threads still speed up I/O-bound work.

**Q2. Lock vs RLock vs Semaphore?**

**A.** Lock: one owner. RLock: same thread can re-acquire. Semaphore: allows N holders.

**Q3. Daemon threads?**

**A.** They die when the main thread exits without cleanup; do not use for work that must finish.

**Q4. Why queue.Queue?**

**A.** It is thread-safe, supports blocking get/put and a max size for back-pressure.

**Q5. Threads vs asyncio?**

**A.** Threads work with blocking libraries but cost memory and need locks; asyncio is lighter and scales to thousands of waits but needs async libraries.

**Q. Tricky interview question**

```python
import threading
n = 0
def f():
    global n
    for _ in range(1_000_000): n += 1
ts = [threading.Thread(target=f) for _ in range(2)]
[t.start() for t in ts]; [t.join() for t in ts]
print(n)
```

**A.** Not guaranteed to be `2000000`. It is a data race; the result may be lower and differs per run and per Python version (3.13's changes to the eval loop made it less visible in some builds, but it is still not safe). The GIL protects the interpreter's internals, not your logic. Add a Lock.

## [494. Custom Exception Hierarchy](../../python-notes/17-interview-problems/494-custom-exception-hierarchy/notes.md)

**Q1. Why inherit from Exception, not BaseException?**

**A.** BaseException includes `KeyboardInterrupt`, `SystemExit`, `GeneratorExit`, which normal code should not swallow.

**Q2. `raise from` vs implicit chaining?**

**A.** `from e` sets `__cause__` explicitly ("direct cause of"); inside an except block without it, Python sets `__context__` ("during handling of"). `from None` hides the context.

**Q3. Where to define status codes?**

**A.** On the exception class for simple APIs, or in the handler mapping for strict layering.

**Q4. What is `ExceptionGroup`?**

**A.** 3.11+ container for multiple errors, caught with `except*` (used by TaskGroup).

**Q5. EAFP vs LBYL?**

**A.** Python prefers trying and catching (EAFP) over checking first (LBYL).

**Q. Tricky interview question**

```python
try:
    raise ValueError("a")
except (KeyError, ValueError) as e:
    pass
print(e)
```

**A.** `NameError: name 'e' is not defined`. At the end of an `except ... as e` block Python deletes `e` to avoid reference cycles. Copy it to another variable if you need it later. Also: order of `except` clauses matters, put children before parents, or the child clause never runs.

## [495. Dataclass Example](../../python-notes/17-interview-problems/495-dataclass-example/notes.md)

**Q1. dataclass vs namedtuple vs Pydantic?**

**A.** namedtuple: immutable tuple. dataclass: mutable by default, light, no validation. Pydantic: parsing and validation, slower, great at API boundaries.

**Q2. What does `slots=True` do?**

**A.** Uses `__slots__`: less memory, faster attribute access, no arbitrary new attributes (3.10+). Note: it creates a new class, so `super()` without arguments in methods works but zero-arg tricks can surprise.

**Q3. `field(default_factory=...)` why?**

**A.** A default is evaluated once at class creation; a factory is called per instance, avoiding shared mutable state.

**Q4. `__post_init__` use?**

**A.** Validation, derived fields, normalisation right after init.

**Q5. Inheritance with defaults?**

**A.** Parent defaults force child fields to have defaults too; use `kw_only=True` to avoid the ordering problem.

**Q. Tricky interview question**

```python
from dataclasses import dataclass
@dataclass
class P:
    x: int
p = P(1)
print({p})
```

**A.** `TypeError: unhashable type: 'P'`. With the default `eq=True` and `frozen=False`, dataclass sets `__hash__` to `None`. Use `frozen=True` (hashable) or `unsafe_hash=True`. The `Money` class in main.py is frozen so it can be a dict key.

## [496. Pydantic Validation Example](../../python-notes/17-interview-problems/496-pydantic-validation-example/notes.md)

**Q1. Validation vs serialization in Pydantic?**

**A.** Validation turns input into typed objects (`model_validate`); serialization turns objects into dict/JSON (`model_dump`, `model_dump_json`).

**Q2. Lax vs strict mode?**

**A.** Lax coerces compatible types (`"29"` to 29); strict requires exact types. Set per model with `ConfigDict(strict=True)` or per field.

**Q3. `field_validator` vs `model_validator`?**

**A.** Field validators check/transform one field; model validators (`mode="before"` or `"after"`) see multiple fields, e.g. password match.

**Q4. How do you reject unknown keys?**

**A.** `ConfigDict(extra="forbid")`; default is `ignore`.

**Q5. Mutable defaults like `[]`?**

**A.** Pydantic copies defaults safely, but `Field(default_factory=list)` is the clearer, preferred style.

**Q. Tricky interview question**

```python
from pydantic import BaseModel

class M(BaseModel):
    n: int

print(M(n="5").n, M(n=5.0).n)
try:
    M(n=5.5)
except Exception as e:
    print(type(e).__name__)
```

**A.** Prints `5 5` then `ValidationError`. Lax mode coerces `"5"` and the whole float `5.0` to int, but refuses `5.5` because it would lose data. Use `strict=True` (model or Field) to forbid even `"5"`.

## [497. SQLAlchemy Query Example](../../python-notes/17-interview-problems/497-sqlalchemy-query-example/notes.md)

**Q1. What is the N+1 problem?**

**A.** One query for parents plus one per parent for children. Fix with `selectinload`, `joinedload` or an explicit join.

**Q2. Core vs ORM?**

**A.** Core builds SQL expressions and returns rows; ORM adds mapped classes, identity map and unit of work on top.

**Q3. `selectinload` vs `joinedload`?**

**A.** `joinedload` uses one JOIN (can duplicate parent rows, good for many-to-one); `selectinload` runs a second `IN (...)` query (better for collections).

**Q4. What does a Session do?**

**A.** Tracks objects, batches changes, manages the transaction; `commit` flushes and commits, `rollback` undoes.

**Q5. How do you prevent SQL injection?**

**A.** Always use bound parameters, which SQLAlchemy does for expressions and `text()` with `:name`.

**Q. Tricky interview question**

```python
rows = s.execute(select(Customer.name)).all()
names = s.scalars(select(Customer.name)).all()
print(rows[0], names[0])
```

**A.** `('Asha',) Asha`. `execute` returns `Row` tuples even for one column; `scalars` unwraps the first column. Forgetting this gives `('Asha',)` where a string was expected.

## [498. FastAPI Dependency Example](../../python-notes/17-interview-problems/498-fastapi-dependency-example/notes.md)

**Q1. What is `Depends` and why use it?**

**A.** FastAPI's injection marker. It shares logic (auth, DB, pagination), is documented in OpenAPI and is overridable for tests.

**Q2. How does cleanup work in a yield dependency?**

**A.** Code after `yield` runs after the response is sent; wrap in `try/finally` so it runs even on errors.

**Q3. How do you test with a fake DB?**

**A.** `app.dependency_overrides[get_db] = lambda: FakeDB()`, then clear it.

**Q4. Class vs function dependencies?**

**A.** Both are callables. A class's `__init__` parameters become query/header params, giving an object like `Pagination`.

**Q5. Router-level vs parameter dependencies?**

**A.** Router/decorator `dependencies=[...]` run for side effects (checks) without injecting a value; parameter dependencies inject a value.

**Q. Tricky interview question**

```python
def get_n() -> int:
    print("called")
    return 1

@app.get("/x")
def x(a: int = Depends(get_n), b: int = Depends(get_n)) -> int:
    return a + b
```

**A.** "called" prints once per request and the response is `2`. FastAPI caches a dependency's result within one request (`use_cache=True`). Use `Depends(get_n, use_cache=False)` to call it each time.

## [499. Pytest Test Suite](../../python-notes/17-interview-problems/499-pytest-test-suite/notes.md)

**Q1. pytest vs unittest?**

**A.** pytest uses plain `assert`, fixtures, parametrization and plugins; unittest needs classes and `self.assertX`. pytest also runs unittest tests.

**Q2. What are fixture scopes?**

**A.** `function` (default), `class`, `module`, `package`, `session`. Wider scope = faster but riskier shared state.

**Q3. Mock vs monkeypatch?**

**A.** `Mock` builds fake objects and records calls; `monkeypatch` temporarily replaces attributes/env vars and undoes it automatically.

**Q4. What is `conftest.py`?**

**A.** A special file whose fixtures are auto-available to tests in its directory tree, no import needed.

**Q5. How to test async code?**

**A.** Use `pytest-asyncio` or `anyio` marker, or for FastAPI use sync `TestClient` which runs the app for you.

**Q. Tricky interview question**

```python
@pytest.fixture
def items():
    return []

def test_a(items):
    items.append(1)
    assert items == [1]

def test_b(items):
    assert items == []
```

**A.** Both pass. Default fixture scope is `function`, so each test gets a new list. With `scope="module"` or `"session"`, `test_b` would see `[1]` and fail, a classic hidden coupling.

## [500. Output Questions + Tricky Code](../../python-notes/17-interview-problems/500-output-questions-tricky-code/notes.md)

**Q1. Why does `[lambda: i for i in range(3)]` give all 2s?**

**A.** Closures capture the variable, not its value; the lookup happens at call time after the loop ended.

**Q2. `is` vs `==`?**

**A.** `==` compares values; `is` compares object identity. Small-int/string interning makes `is` appear to work by accident.

**Q3. Why does a mutable default persist?**

**A.** Defaults are evaluated once when `def` runs and stored on the function object.

**Q4. Shallow vs deep copy?**

**A.** Shallow copies the outer container only (inner objects shared); `copy.deepcopy` recursively copies (q18).

**Q5. What gets printed for `try: return 1 finally: return 2`?**

**A.** `2`; `finally` runs last and its return wins.

**Q. Tricky interview question**

```python
a = [1, 2, 3]
b = a
b += [4]
c = a
c = c + [5]
print(a, b, c)
```

**A.** `[1, 2, 3, 4] [1, 2, 3, 4] [1, 2, 3, 4, 5]`. `+=` on a list is in-place (`__iadd__`), so `a` and `b` change together; `c + [5]` builds a new list and rebinds `c`.
