# Implement Build Q&A

## Important scenario Q&A

**Q. How would you implement a bounded recent-items cache?**

**A.** Combine keyed lookup with recency order and define capacity zero behavior. Test updating an existing key, eviction and repeated reads.

## [Q051. Reverse a String](../../py-practice/02-implement-build/051-reverse-a-string.md)

**Q.**

Implement `reverse_string(s: str) -> str` that returns the string reversed, without using `s[::-1]` or `reversed()` in the main solution.

```python
reverse_string("hello")   # "olleh"
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

def reverse_string(s: str) -> str:
    chars = list(s)                           # Step 1: strings are immutable -> use a list
    left, right = 0, len(chars) - 1           # Step 2: two pointers at both ends
    while left < right:                       # Step 3: stop when pointers meet
        chars[left], chars[right] = chars[right], chars[left]  # swap without temp variable
        left += 1                             # move left pointer inward
        right -= 1                            # move right pointer inward
    return "".join(chars)                     # Step 4: build the new string

# ============================================
# TEST CASES
# ============================================
print(reverse_string("hello"))        # Expected: olleh
print(repr(reverse_string("")))       # Expected: ''
print(reverse_string("a"))            # Expected: a
print(reverse_string("Python 3.13"))  # Expected: 31.3 nohtyP
```

Swapping the outer pair, then the next pair inward, reverses the sequence in O(n) time with O(n) extra space (the list). Empty and one-character strings skip the loop and return unchanged.
हिंदी: बाहर से अंदर की ओर जोड़ी-जोड़ी swap करने से string उलट जाती है — O(n) time।

## [Q052. Reverse Words in a Sentence](../../py-practice/02-implement-build/052-reverse-words-in-a-sentence.md)

**Q.**

Implement `reverse_words(sentence: str) -> str` that reverses the order of words and collapses extra spaces.

```python
reverse_words("the sky is blue")      # "blue is sky the"
reverse_words("  hello   world  ")    # "world hello"
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

def reverse_words(sentence: str) -> str:
    words = sentence.split()                  # Step 1: split on any whitespace, no empty strings
    left, right = 0, len(words) - 1           # Step 2: two pointers over the word list
    while left < right:                       # Step 3: until pointers meet
        words[left], words[right] = words[right], words[left]  # swap words
        left += 1                             # move left inward
        right -= 1                            # move right inward
    return " ".join(words)                    # Step 4: single spaces between words

# ============================================
# TEST CASES
# ============================================
print(reverse_words("the sky is blue"))       # Expected: blue is sky the
print(reverse_words("  hello   world  "))     # Expected: world hello
print(reverse_words("single"))                # Expected: single
print(repr(reverse_words("")))                # Expected: ''
```

`split()` normalizes spacing, so leading/trailing/multiple spaces vanish. Reversing the list reverses word order; `join` rebuilds with one space. Time and space are O(n).
हिंदी: `split()` spacing ठीक करता है, list उलटने से words का order उलटता है।

## [Q053. Check Palindrome](../../py-practice/02-implement-build/053-check-palindrome.md)

**Q.**

Implement `is_palindrome(s: str) -> bool` that ignores case and non-alphanumeric characters.

```python
is_palindrome("A man, a plan, a canal: Panama")   # True
is_palindrome("hello")                            # False
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

def is_palindrome(s: str) -> bool:
    cleaned = [c.lower() for c in s if c.isalnum()]  # Step 1: keep alnum chars, lowercase them
    left, right = 0, len(cleaned) - 1                # Step 2: two pointers
    while left < right:                              # Step 3: compare inward
        if cleaned[left] != cleaned[right]:          # mismatch -> not a palindrome
            return False                             # early exit
        left += 1                                    # move left pointer
        right -= 1                                   # move right pointer
    return True                                      # Step 4: all pairs matched

# ============================================
# TEST CASES
# ============================================
print(is_palindrome("racecar"))                          # Expected: True
print(is_palindrome("A man, a plan, a canal: Panama"))   # Expected: True
print(is_palindrome("hello"))                            # Expected: False
print(is_palindrome(""))                                 # Expected: True
print(is_palindrome("No 'x' in Nixon"))                  # Expected: True
```

A palindrome reads the same forwards and backwards, so each mirrored pair must match. Cleaning first makes spaces/punctuation/case irrelevant; empty strings count as palindromes. O(n) time, O(n) space for the cleaned list.
हिंदी: Palindrome में हर mirrored जोड़ी बराबर होनी चाहिए; empty string भी palindrome मानी जाती है।

## [Q054. Count Vowels in a String](../../py-practice/02-implement-build/054-count-vowels-in-a-string.md)

**Q.**

Implement `count_vowels(s: str) -> int` that counts vowels (a, e, i, o, u) case-insensitively.

```python
count_vowels("Hello World")   # 3
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

def count_vowels(s: str) -> int:
    count = 0                                 # Step 1: running total
    for ch in s.lower():                      # Step 2: lowercase once so 'A' counts too
        if ch in "aeiou":                     # Step 3: membership test against the vowels
            count += 1                        # Step 4: increment on a match
    return count                              # Step 5: final answer

# ============================================
# TEST CASES
# ============================================
print(count_vowels("Hello World"))    # Expected: 3
print(count_vowels("rhythm"))         # Expected: 0
print(count_vowels("AEIOU"))          # Expected: 5
print(count_vowels(""))               # Expected: 0
```

Every character is checked exactly once, so it is O(n) time and O(1) space. Lowercasing first avoids listing uppercase vowels separately.
हिंदी: हर character एक बार check होता है — O(n) time, extra memory नहीं।

## [Q055. Remove Duplicates from List (Keep Order)](../../py-practice/02-implement-build/055-remove-duplicates-from-list-keep-order.md)

**Q.**

Implement `dedupe(items: list) -> list` that removes duplicates but keeps the first occurrence order.

```python
dedupe([3, 1, 3, 2, 1, 4])   # [3, 1, 2, 4]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

def dedupe(items: list) -> list:
    seen = set()                              # Step 1: items already added
    result = []                               # Step 2: ordered output
    for item in items:                        # Step 3: walk in original order
        if item not in seen:                  # first time we see it?
            seen.add(item)                    # remember it
            result.append(item)               # keep it
    return result                             # Step 4: duplicates removed, order kept

# ============================================
# TEST CASES
# ============================================
print(dedupe([3, 1, 3, 2, 1, 4]))             # Expected: [3, 1, 2, 4]
print(dedupe([]))                             # Expected: []
print(dedupe(["a", "b", "a"]))                # Expected: ['a', 'b']
print(dedupe([1, True, 1.0, 2]))              # Expected: [1, 2]  (1 == True == 1.0 and same hash)
```

Set membership is O(1), so the whole pass is O(n) instead of O(n^2) for `item not in result`. Items must be hashable. Values equal under `==` with equal hashes (1, True, 1.0) are treated as the same.
हिंदी: set lookup O(1) है, इसलिए पूरा काम O(n); items hashable होने चाहिए।

## [Q056. Find Max in List Without max()](../../py-practice/02-implement-build/056-find-max-in-list-without-max.md)

**Q.**

Implement `find_max(nums: list[int]) -> int` without using the built-in `max()`. Raise `ValueError` for an empty list.

```python
find_max([3, 9, 2, 7])    # 9
find_max([-5, -1, -8])    # -1
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

def find_max(nums: list[int]) -> int:
    if not nums:                              # Step 1: guard the empty case
        raise ValueError("find_max() arg is an empty list")  # same idea as built-in max()
    best = nums[0]                            # Step 2: first element is the initial best
    for n in nums[1:]:                        # Step 3: scan the remaining items
        if n > best:                          # found a larger value?
            best = n                          # update the best
    return best                               # Step 4: largest value seen

# ============================================
# TEST CASES
# ============================================
print(find_max([3, 9, 2, 7]))                 # Expected: 9
print(find_max([-5, -1, -8]))                 # Expected: -1
print(find_max([42]))                         # Expected: 42
try:
    find_max([])                              # empty input
except ValueError as e:
    print("ValueError:", e)                   # Expected: ValueError: find_max() arg is an empty list
```

Each element is compared once, giving O(n) time and O(1) space. Seeding with `nums[0]` (not 0 or `-inf` hard-coded) works for all-negative lists and any comparable type.
हिंदी: हर element एक बार compare होता है — O(n) time, O(1) space।

## [Q057. Find Min in List Without min()](../../py-practice/02-implement-build/057-find-min-in-list-without-min.md)

**Q.**

Write `find_min(nums)` that returns the smallest number in a list **without** using `min()`.
Raise `ValueError` for an empty list (just like `min([])` does).

```python
find_min([4, 2, 9, -1, 7])  # -1
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

def find_min(nums: list[float]) -> float:
    if not nums:                                        # Step 1: guard against empty list
        raise ValueError("find_min() arg is an empty list")  # same behaviour as min([])
    smallest = nums[0]                                  # Step 2: start with the first element
    for n in nums[1:]:                                  # Step 3: scan the remaining elements
        if n < smallest:                                # Step 4: found something smaller?
            smallest = n                                # Step 5: update the champion
    return smallest                                     # Step 6: return the final champion

# ============================================
# TEST CASES
# ============================================

print(find_min([4, 2, 9, -1, 7]))   # Expected: -1
print(find_min([5]))                # Expected: 5
print(find_min([3.5, 3.4]))         # Expected: 3.4
try:
    find_min([])                    # empty list -> error
except ValueError as e:
    print(e)                        # Expected: find_min() arg is an empty list
```

`smallest` always holds the minimum of the elements seen so far, so after the last element it is the global minimum. Starting from `nums[0]` (not `0`) makes it work for all-positive lists too.
हिंदी: `smallest` हमेशा अब तक का सबसे छोटा रखता है, इसलिए आखिर में वही answer होता है।

## [Q058. Flatten a Nested List](../../py-practice/02-implement-build/058-flatten-a-nested-list.md)

**Q.**

Flatten a list of lists **one level** deep: `[[1, 2], [3], [], [4, 5]]` -> `[1, 2, 3, 4, 5]`.
(Arbitrary depth is the next question, Q059.)

**A.**

```python
# ============================================
# SOLUTION
# ============================================

def flatten(nested: list[list]) -> list:
    out = []                        # Step 1: result list
    for sub in nested:              # Step 2: visit each sub-list
        for x in sub:               # Step 3: visit each item inside it
            out.append(x)           # Step 4: add the item to the result
    return out                      # Step 5: return the flat list

# ============================================
# TEST CASES
# ============================================

print(flatten([[1, 2], [3], [], [4, 5]]))   # Expected: [1, 2, 3, 4, 5]
print(flatten([]))                          # Expected: []
print(flatten([[1, [2, 3]], [4]]))          # Expected: [1, [2, 3], 4]  (only ONE level removed)
```

The outer loop picks each sub-list, the inner loop copies its elements in order. Empty sub-lists simply contribute nothing. Inner nesting stays untouched because we never look inside the items.
हिंदी: बाहर वाला loop sub-list देता है, अंदर वाला उसके items — खाली list कुछ नहीं जोड़ती।

## [Q059. Deep Flatten a List](../../py-practice/02-implement-build/059-deep-flatten-a-list.md)

**Q.**

Flatten a list of **any depth**: `[1, [2, [3, [4, [5]]]], [], [[6]]]` -> `[1, 2, 3, 4, 5, 6]`.
Strings must NOT be split into characters.

**A.**

```python
# ============================================
# SOLUTION
# ============================================

from typing import Iterable  # type hint for any iterable input

def deep_flatten(items: Iterable) -> list:
    out = []                                        # Step 1: result list
    for it in items:                                # Step 2: visit each element
        if isinstance(it, (list, tuple)):           # Step 3: nested container? (NOT str)
            out.extend(deep_flatten(it))            # Step 4: recurse and splice results in
        else:
            out.append(it)                          # Step 5: plain value -> keep it
    return out                                      # Step 6: return flat list

# ============================================
# TEST CASES
# ============================================

print(deep_flatten([1, [2, [3, [4, [5]]]], [], [[6]]]))  # Expected: [1, 2, 3, 4, 5, 6]
print(deep_flatten(["ab", [("c",), "d"]]))               # Expected: ['ab', 'c', 'd']  (strings stay whole)
deep: list = []                                          # build a 2000-level nested list
for _ in range(2000):
    deep = [deep]                                        # wrap again and again
try:
    deep_flatten(deep)                                   # recursion depth > ~1000
except RecursionError:
    print("RecursionError")                              # Expected: RecursionError
```

Each call handles one level and delegates deeper levels to itself; `extend` splices the returned flat list. The base case is any non-list/tuple value. Python's recursion limit (~1000) is the weakness.
हिंदी: हर call एक level संभालती है, गहरी nesting के लिए खुद को बुलाती है — limit लगभग 1000 है।

## [Q060. Chunk List into Groups](../../py-practice/02-implement-build/060-chunk-list-into-groups.md)

**Q.**

Write `chunk(items, size)` that splits a sequence into groups of `size`. The last group may be shorter.

```python
chunk([1, 2, 3, 4, 5, 6, 7], 3)  # [[1, 2, 3], [4, 5, 6], [7]]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

from typing import Sequence  # type hint for lists, strings, tuples

def chunk(items: Sequence, size: int) -> list[list]:
    if size <= 0:                                           # Step 1: validate size
        raise ValueError("size must be > 0")                # size 0 would loop forever / error
    return [list(items[i:i + size])                         # Step 3: slice one chunk -> list
            for i in range(0, len(items), size)]            # Step 2: start index of each chunk

# ============================================
# TEST CASES
# ============================================

print(chunk([1, 2, 3, 4, 5, 6, 7], 3))   # Expected: [[1, 2, 3], [4, 5, 6], [7]]
print(chunk([], 3))                      # Expected: []
print(chunk("abcde", 2))                 # Expected: [['a', 'b'], ['c', 'd'], ['e']]
try:
    chunk([1], 0)                        # invalid size
except ValueError as e:
    print(e)                             # Expected: size must be > 0
```

`range(0, n, size)` yields 0, size, 2*size... and each slice takes up to `size` items. Out-of-range slice ends are silently clipped, which handles the remainder chunk.
हिंदी: Slice की end index list से बड़ी हो तो भी error नहीं आता, बस जितना बचा है उतना मिलता है।

## [Q061. Zip Two Lists Together Manually](../../py-practice/02-implement-build/061-zip-two-lists-together-manually.md)

**Q.**

Implement `my_zip(a, b)` without using `zip()`. It should pair items by index and stop at the shorter list.

```python
my_zip([1, 2, 3], ["a", "b", "c"])  # [(1, 'a'), (2, 'b'), (3, 'c')]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

from typing import Sequence  # type hint for indexable inputs

def my_zip(a: Sequence, b: Sequence) -> list[tuple]:
    out = []                                    # Step 1: result list of pairs
    for i in range(min(len(a), len(b))):        # Step 2: stop at the shorter sequence
        out.append((a[i], b[i]))                # Step 3: pair items at the same index
    return out                                  # Step 4: return the pairs

# ============================================
# TEST CASES
# ============================================

print(my_zip([1, 2, 3], ["a", "b", "c"]))   # Expected: [(1, 'a'), (2, 'b'), (3, 'c')]
print(my_zip([1, 2, 3], ["a"]))             # Expected: [(1, 'a')]
print(my_zip([], [1]))                      # Expected: []
```

`min(len(a), len(b))` guarantees both indexes are valid. Each tuple groups the i-th items, matching `list(zip(a, b))`. This version needs indexable inputs, not generators.
हिंदी: `min` से length लेने पर कोई index बाहर नहीं जाता, इसलिए error नहीं आता।

## [Q062. Find Intersection of Lists](../../py-practice/02-implement-build/062-find-intersection-of-lists.md)

**Q.**

Return the items present in BOTH lists, without duplicates, keeping the order of the first list.

```python
intersection([1, 2, 2, 3, 4], [2, 4, 4, 5])  # [2, 4]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

def intersection(a: list, b: list) -> list:
    in_b = set(b)                              # Step 1: O(1) lookup structure for b
    seen: set = set()                          # Step 2: remember what we already output
    out = []                                   # Step 3: ordered result
    for x in a:                                # Step 4: scan a in order
        if x in in_b and x not in seen:        # Step 5: common AND not yet added
            seen.add(x)                        # Step 6: mark as added
            out.append(x)                      # Step 7: keep it
    return out                                 # Step 8: return result

# ============================================
# TEST CASES
# ============================================

print(intersection([1, 2, 2, 3, 4], [2, 4, 4, 5]))  # Expected: [2, 4]
print(intersection([1], [2]))                       # Expected: []
print(intersection([], [1]))                        # Expected: []
```

`x in set` is O(1), so the whole thing is O(n + m) instead of O(n * m). The `seen` set stops duplicates from `a` being repeated. Items must be hashable.
हिंदी: Set lookup O(1) है इसलिए कुल समय O(n+m) रहता है।

## [Q063. Find Difference of Lists](../../py-practice/02-implement-build/063-find-difference-of-lists.md)

**Q.**

Return the items of list `a` that are NOT in list `b` (order preserved).

```python
difference([1, 2, 2, 3, 4], [2, 5])  # [1, 3, 4]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

def difference(a: list, b: list) -> list:
    remove = set(b)                     # Step 1: fast membership structure
    out = []                            # Step 2: result list
    for x in a:                         # Step 3: scan a (keeps order and duplicates of a)
        if x not in remove:             # Step 4: not present in b?
            out.append(x)               # Step 5: keep it
    return out                          # Step 6: return result

# ============================================
# TEST CASES
# ============================================

print(difference([1, 2, 2, 3, 4], [2, 5]))   # Expected: [1, 3, 4]
print(difference([1], [1]))                  # Expected: []
print(difference([], [1]))                   # Expected: []
```

Membership in a set is O(1), so one pass over `a` suffices. Order of `a` is kept because we iterate the list, not the set. This is `a - b`, not symmetric difference.
हिंदी: `a` के order में चलते हैं इसलिए order बचा रहता है; यह सिर्फ `a - b` है।

## [Q064. Group List by Key](../../py-practice/02-implement-build/064-group-list-by-key.md)

**Q.**

Implement `group_by(items, key)` that returns a dict mapping `key(item)` to the list of items having that key.

```python
group_by(["apple", "bob", "cat", "dodo", "egg"], len)
# {5: ['apple'], 3: ['bob', 'cat', 'egg'], 4: ['dodo']}
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

from typing import Callable, Iterable  # type hints
from operator import itemgetter        # fast key function for dicts

def group_by(items: Iterable, key: Callable) -> dict:
    groups: dict = {}                              # Step 1: key -> list of items
    for it in items:                               # Step 2: visit every item
        groups.setdefault(key(it), []).append(it)  # Step 3: create list if missing, then append
    return groups                                  # Step 4: return the groups

# ============================================
# TEST CASES
# ============================================

print(group_by(["apple", "bob", "cat", "dodo", "egg"], len))
# Expected: {5: ['apple'], 3: ['bob', 'cat', 'egg'], 4: ['dodo']}
people = [{"n": "A", "city": "X"}, {"n": "B", "city": "Y"}, {"n": "C", "city": "X"}]
print(group_by(people, itemgetter("city")))
# Expected: {'X': [{'n': 'A', 'city': 'X'}, {'n': 'C', 'city': 'X'}], 'Y': [{'n': 'B', 'city': 'Y'}]}
print(group_by([1, 2, 3, 4], lambda n: n % 2 == 0))   # Expected: {False: [1, 3], True: [2, 4]}
```

`setdefault(k, [])` returns the existing list or inserts a new one, so we can always `.append`. Dict keeps first-seen key order and items keep their input order. One pass: O(n).
हिंदी: `setdefault` list देता है (या बनाता है), इसलिए हर बार सीधे append कर सकते हैं।

## [Q065. Sort List of Dicts by Multiple Keys](../../py-practice/02-implement-build/065-sort-list-of-dicts-by-multiple-keys.md)

**Q.**

Given employees as dicts, sort by `dept` ascending, then `age` ascending. Then show how to sort `dept` ascending but `sal` DESCENDING.

```python
users = [
    {"name": "Ann", "dept": "IT", "age": 30, "sal": 5},
    {"name": "Bob", "dept": "HR", "age": 25, "sal": 7},
    {"name": "Cy",  "dept": "IT", "age": 25, "sal": 9},
    {"name": "Di",  "dept": "IT", "age": 30, "sal": 8},
]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

from operator import itemgetter  # itemgetter("a", "b") returns a tuple key

users = [
    {"name": "Ann", "dept": "IT", "age": 30, "sal": 5},   # sample data
    {"name": "Bob", "dept": "HR", "age": 25, "sal": 7},
    {"name": "Cy",  "dept": "IT", "age": 25, "sal": 9},
    {"name": "Di",  "dept": "IT", "age": 30, "sal": 8},
]

def sort_by_keys(rows: list[dict], *keys: str) -> list[dict]:
    return sorted(rows, key=itemgetter(*keys))   # Step 1: tuple key (dept, age, ...) - ascending for all

# ============================================
# TEST CASES
# ============================================

print([r["name"] for r in sort_by_keys(users, "dept", "age")])
# Expected: ['Bob', 'Cy', 'Ann', 'Di']   (HR first; in IT, age 25 before 30; Ann/Di tie keeps input order - stable)

# Mixed direction: dept ASC, sal DESC -> negate the number
print([r["name"] for r in sorted(users, key=lambda r: (r["dept"], -r["sal"]))])
# Expected: ['Bob', 'Cy', 'Di', 'Ann']
print(sort_by_keys([], "dept"))                  # Expected: []
```

Tuples compare lexicographically, so the second key only matters when the first ties. `sorted` is stable, so fully equal keys keep their original order (Ann before Di).
हिंदी: Tuple lexicographic compare होता है और `sorted` stable है — बराबर वालों का order नहीं बदलता।

## [Q066. Count Occurrences in a List](../../py-practice/02-implement-build/066-count-occurrences-in-a-list.md)

**Q.**

Write `count_items(items)` that returns a dict of `{item: how_many_times}` without using `Counter`.

```python
count_items("banana")  # {'b': 1, 'a': 3, 'n': 2}
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

from typing import Hashable, Iterable  # items must be hashable (dict keys)

def count_items(items: Iterable[Hashable]) -> dict:
    counts: dict = {}                           # Step 1: item -> count
    for it in items:                            # Step 2: visit every item
        counts[it] = counts.get(it, 0) + 1      # Step 3: current count (default 0) + 1
    return counts                               # Step 4: return the tally

# ============================================
# TEST CASES
# ============================================

print(count_items("banana"))     # Expected: {'b': 1, 'a': 3, 'n': 2}  (first-seen order)
print(count_items([]))           # Expected: {}
print(count_items([1, 1.0, True]))   # Expected: {1: 3}  (1 == 1.0 == True and same hash -> one key!)
```

Each item maps to its running total; `get` supplies 0 the first time. One pass, O(n). Items are keyed by hash/equality, so `1`, `1.0`, `True` merge.
हिंदी: एक ही pass में गिनती हो जाती है; `1`, `1.0`, `True` एक ही key माने जाते हैं।

## [Q067. Find Duplicates in a List](../../py-practice/02-implement-build/067-find-duplicates-in-a-list.md)

**Q.**

Return the values that appear more than once, each listed only once.

```python
find_duplicates([1, 2, 3, 2, 1, 4, 2])  # [2, 1]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

from typing import Hashable, Iterable  # items must be hashable

def find_duplicates(items: Iterable[Hashable]) -> list:
    seen: set = set()                         # Step 1: values met so far
    dups: list = []                           # Step 2: duplicates found (each once)
    for it in items:                          # Step 3: scan in order
        if it in seen and it not in dups:     # Step 4: seen before AND not yet reported
            dups.append(it)                   # Step 5: report it once
        seen.add(it)                          # Step 6: remember this value
    return dups                               # Step 7: return the duplicates

# ============================================
# TEST CASES
# ============================================

print(find_duplicates([1, 2, 3, 2, 1, 4, 2]))   # Expected: [2, 1]  (order of 2nd occurrence)
print(find_duplicates([1, 2]))                  # Expected: []
print(find_duplicates([]))                      # Expected: []
```

The first time a value is seen it only goes into `seen`; any later time it is a duplicate. `it not in dups` avoids reporting a value three times (it scans a list, so use the dict trick below for big inputs).
हिंदी: पहली बार `seen` में जाता है, दोबारा दिखे तो duplicate — `dups` में सिर्फ एक बार जोड़ते हैं।

## [Q068. Remove Falsy Values](../../py-practice/02-implement-build/068-remove-falsy-values.md)

**Q.**

Write `remove_falsy(items)` that drops every falsy value (`0`, `0.0`, `False`, `""`, `None`, `[]`, `{}`) and keeps the rest.

**A.**

```python
# ============================================
# SOLUTION
# ============================================

from typing import Iterable  # type hint

def remove_falsy(items: Iterable) -> list:
    return [x for x in items if x]      # Step 1: keep only truthy values (bool(x) is True)

# ============================================
# TEST CASES
# ============================================

print(remove_falsy([0, 1, False, 2, "", 3, None, "a", [], {}, 0.0, float("nan")]))
# Expected: [1, 2, 3, 'a', nan]   <- NaN is TRUTHY, so it stays!
print(remove_falsy(["", None, 0]))   # Expected: []
print(remove_falsy([" ", [0]]))      # Expected: [' ', [0]]  (non-empty containers/strings are truthy)
```

`if x` calls `bool(x)`, which is False for zero numbers, empty containers/strings and `None`. NaN, `" "` and `[0]` are truthy. Falsy values are a language rule, not "empty-looking" values.
हिंदी: `if x` अंदर से `bool(x)` चलाता है; NaN और `" "` truthy होते हैं।

## [Q069. Get Unique Values](../../py-practice/02-implement-build/069-get-unique-values.md)

**Q.**

Return the unique values of a list. Show the order-preserving version, and handle unhashable items (like lists).

```python
unique([3, 1, 3, 2, 1])  # [3, 1, 2]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

from typing import Hashable, Iterable  # items must be hashable

def unique(items: Iterable[Hashable]) -> list:
    seen: set = set()               # Step 1: values already output
    out: list = []                  # Step 2: ordered unique values
    for it in items:                # Step 3: scan in order
        if it not in seen:          # Step 4: first time we see it?
            seen.add(it)            # Step 5: remember it
            out.append(it)          # Step 6: keep it
    return out                      # Step 7: return the result

# ============================================
# TEST CASES
# ============================================

print(unique([3, 1, 3, 2, 1]))          # Expected: [3, 1, 2]
print(unique([]))                       # Expected: []
print(unique("hello"))                  # Expected: ['h', 'e', 'l', 'o']
print(unique([1, 1.0, True, 0, False])) # Expected: [1, 0]  (1 == 1.0 == True, 0 == False)
```

`seen` gives O(1) "have I seen this" checks and the list preserves first-seen order. Equality/hash rules decide what counts as "the same" value.
हिंदी: `seen` से जाँच O(1) होती है और list से order बचा रहता है।

## [Q070. List Rotation](../../py-practice/02-implement-build/070-list-rotation.md)

**Q.**

Write `rotate(items, k)` that rotates a list right by `k` steps (negative `k` rotates left). `k` can exceed the length.

```python
rotate([1, 2, 3, 4, 5], 2)   # [4, 5, 1, 2, 3]
rotate([1, 2, 3, 4, 5], -1)  # [2, 3, 4, 5, 1]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================

def rotate(items: list, k: int) -> list:
    if not items:                                   # Step 1: empty list -> nothing to rotate (avoid % 0)
        return []                                   # return an empty list
    k %= len(items)                                 # Step 2: normalise k (7 -> 1 for len 3; -1 -> len-1)
    return items[-k:] + items[:-k] if k else items[:]  # Step 3: tail + head; k == 0 needs a special case

# ============================================
# TEST CASES
# ============================================

print(rotate([1, 2, 3, 4, 5], 2))    # Expected: [4, 5, 1, 2, 3]
print(rotate([1, 2, 3, 4, 5], -1))   # Expected: [2, 3, 4, 5, 1]
print(rotate([1, 2, 3], 0))          # Expected: [1, 2, 3]
print(rotate([1, 2, 3], 7))          # Expected: [3, 1, 2]   (7 % 3 == 1)
print(rotate([], 3))                 # Expected: []
```

Rotating right by k moves the last k items to the front. Modulo makes huge or negative `k` equivalent to a value in `[0, len)`. The `k == 0` branch is needed because `items[-0:]` is the WHOLE list.
हिंदी: Rotate right का मतलब आखिरी k items आगे आते हैं; `k == 0` अलग से संभालना ज़रूरी है।

## [Q071. Deep clone a dict](../../py-practice/02-implement-build/071-deep-clone-a-dict.md)

**Q.**

Write `deep_clone(obj)` that returns a fully independent copy of a nested dict (dicts, lists, sets, tuples inside). Changing the clone must never change the original. Bonus: it must not crash on a self-referencing dict.

```python
src = {"a": 1, "b": [1, 2, {"c": 3}]}
clone = deep_clone(src)
clone["b"][2]["c"] = 99
print(src["b"][2]["c"])  # must still be 3
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import copy                                            # used later to compare with the stdlib
import json                                            # used to show the JSON-roundtrip trap
from typing import Any                                 # type hint for "any value"

def deep_clone(obj: Any, _memo: dict[int, Any] | None = None) -> Any:
    memo = {} if _memo is None else _memo              # Step 1: memo maps id(original) -> clone (cycle guard)
    if id(obj) in memo:                                # Step 2: already cloned this object? reuse it
        return memo[id(obj)]                           # return the same clone (keeps the cycle intact)
    if isinstance(obj, dict):                          # Step 3: dict -> build a new dict
        new: Any = {}                                  # create empty dict first
        memo[id(obj)] = new                            # register BEFORE recursing so cycles resolve
        for k, v in obj.items():                       # walk every key/value
            new[deep_clone(k, memo)] = deep_clone(v, memo)  # clone both key and value
        return new                                     # return the finished clone
    if isinstance(obj, list):                          # Step 4: list -> new list
        new = []                                       # empty list
        memo[id(obj)] = new                            # register for cycle safety
        new.extend(deep_clone(i, memo) for i in obj)   # clone each element
        return new                                     # return clone
    if isinstance(obj, set):                           # Step 5: set -> new set of cloned items
        return {deep_clone(i, memo) for i in obj}      # items must be hashable so they are usually immutable
    if isinstance(obj, tuple):                         # Step 6: tuple may hide mutable items
        return tuple(deep_clone(i, memo) for i in obj) # rebuild tuple from cloned items
    return obj                                         # Step 7: int/str/None... are immutable, share them

# ============================================
# TEST CASES
# ============================================
src = {"a": 1, "b": [1, 2, {"c": 3}], "d": {"e": (1, [2])}}  # nested sample
c = deep_clone(src)                                    # clone it
print(c == src, c is src, c["b"] is src["b"], c["b"][2] is src["b"][2])  # Expected: True False False False
c["b"][2]["c"] = 99                                    # mutate deep inside the clone
print(src["b"][2]["c"])                                # Expected: 3  (original untouched)

cyc: dict = {"name": "loop"}                           # self-referencing dict
cyc["self"] = cyc                                      # cyc -> cyc
cc = deep_clone(cyc)                                   # must not recurse forever
print(cc["self"] is cc, cc is cyc)                     # Expected: True False

print(copy.deepcopy(src) == src)                       # Expected: True  (stdlib gives the same result)
print(json.loads(json.dumps(src)))                     # Expected: {'a': 1, 'b': [1, 2, {'c': 3}], 'd': {'e': [1, [2]]}}  <- tuple became list!
```

Every container type is rebuilt recursively, so no inner object is shared; immutable leaves (int, str, None) are safe to share. Registering the new container in `memo` before recursing is what makes cycles terminate.
हिंदी: हर container नया बनता है और memo cycles को रोकता है; immutable values share करना safe है।

## [Q072. Deep merge two dicts](../../py-practice/02-implement-build/072-deep-merge-two-dicts.md)

**Q.**

Write `deep_merge(a, b)` that merges `b` into `a` recursively. When both values are dicts, merge them; otherwise the value from `b` wins. Do NOT mutate the inputs.

```python
a = {"n": {"x": 1, "y": 2}}
b = {"n": {"y": 20, "z": 30}}
print(deep_merge(a, b))  # {'n': {'x': 1, 'y': 20, 'z': 30}}
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from functools import reduce                           # used for merging many dicts

def deep_merge(a: dict, b: dict) -> dict:
    out = dict(a)                                      # Step 1: shallow copy of a so inputs stay untouched
    for k, v in b.items():                             # Step 2: go through every key of b
        if k in out and isinstance(out[k], dict) and isinstance(v, dict):  # Step 3: both sides dicts?
            out[k] = deep_merge(out[k], v)             # recurse and store merged child
        else:                                          # Step 4: otherwise b's value wins
            out[k] = v                                 # overwrite / add the key
    return out                                         # Step 5: return the merged dict

def merge_all(*dicts: dict) -> dict:
    return reduce(deep_merge, dicts, {})               # fold many dicts left-to-right (later wins)

# ============================================
# TEST CASES
# ============================================
d1 = {"a": 1, "n": {"x": 1, "y": 2}, "l": [1]}         # base config
d2 = {"b": 2, "n": {"y": 20, "z": 30}, "l": [2]}       # overrides
print(deep_merge(d1, d2))                              # Expected: {'a': 1, 'n': {'x': 1, 'y': 20, 'z': 30}, 'l': [2], 'b': 2}
print(d1)                                              # Expected: {'a': 1, 'n': {'x': 1, 'y': 2}, 'l': [1]}  (unchanged)
print(d1 | d2)                                         # Expected: {'a': 1, 'n': {'y': 20, 'z': 30}, 'l': [2], 'b': 2}  <- 'x' lost!
print(deep_merge({"a": {"b": 1}}, {"a": 5}))           # Expected: {'a': 5}
print(deep_merge({"a": 5}, {"a": {"b": 1}}))           # Expected: {'a': {'b': 1}}
print(merge_all({"a": {"x": 1}}, {"a": {"y": 2}}, {"a": {"x": 9}}))  # Expected: {'a': {'x': 9, 'y': 2}}
```

Only when both values are dicts do we recurse; any other combination is a plain override, so lists and scalars from `b` replace those in `a`. Copying `a` first (and building new dicts on recursion) keeps inputs unmodified.
हिंदी: दोनों तरफ dict हो तभी recursion, वरना b की value जीतती है।

## [Q073. Flatten a nested dict](../../py-practice/02-implement-build/073-flatten-a-nested-dict.md)

**Q.**

Write `flatten_dict(d, sep=".")` that turns nested dicts into a single-level dict with joined keys. Leave lists and empty dicts as leaf values.

```python
flatten_dict({"a": 1, "b": {"c": 2, "d": {"e": 3}}})
# {'a': 1, 'b.c': 2, 'b.d.e': 3}
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
def flatten_dict(d: dict, parent: str = "", sep: str = ".") -> dict:
    out: dict = {}                                     # Step 1: result dict
    for k, v in d.items():                             # Step 2: walk each key/value
        key = f"{parent}{sep}{k}" if parent else str(k)  # Step 3: build full dotted path
        if isinstance(v, dict) and v:                  # Step 4: non-empty dict -> go deeper
            out.update(flatten_dict(v, key, sep))      # merge the flattened child into result
        else:                                          # Step 5: leaf (scalar, list, empty dict)
            out[key] = v                               # store under the full path
    return out                                         # Step 6: return flat dict

def unflatten(flat: dict, sep: str = ".") -> dict:     # bonus: the reverse operation
    out: dict = {}                                     # result
    for k, v in flat.items():                          # each dotted key
        cur = out                                      # start at the root
        *parts, last = k.split(sep)                    # split path; last part holds the value
        for p in parts:                                # create intermediate dicts
            cur = cur.setdefault(p, {})                # reuse existing or make a new one
        cur[last] = v                                  # set the leaf value
    return out                                         # return nested dict

# ============================================
# TEST CASES
# ============================================
nested = {"a": 1, "b": {"c": 2, "d": {"e": 3}}, "f": {}, "g": [1, {"h": 2}]}  # sample
print(flatten_dict(nested))                            # Expected: {'a': 1, 'b.c': 2, 'b.d.e': 3, 'f': {}, 'g': [1, {'h': 2}]}
print(flatten_dict(nested, sep="/"))                   # Expected: {'a': 1, 'b/c': 2, 'b/d/e': 3, 'f': {}, 'g': [1, {'h': 2}]}
print(unflatten({"a.b": 1, "a.c": 2, "d": 3}))         # Expected: {'a': {'b': 1, 'c': 2}, 'd': 3}
```

The path prefix is passed down each recursive call, so a leaf knows its full address. Empty dicts and lists are kept as leaves so no data silently disappears.
हिंदी: Recursion के साथ path आगे बढ़ता है, leaf पर पहुँचकर full key बन जाती है।

## [Q074. Get value by dotted path string](../../py-practice/02-implement-build/074-get-value-by-dotted-path-string.md)

**Q.**

Write `get_path(obj, "a.b.0.c", default=None)` that safely walks nested dicts and lists using a dotted string. If any step is missing, return `default` instead of raising.

```python
get_path({"user": {"tags": ["a", "b"]}}, "user.tags.1")  # 'b'
get_path({"user": {}}, "user.phone.home", "none")        # 'none'
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Any                                 # type hint

def get_path(obj: Any, path: str, default: Any = None, sep: str = ".") -> Any:
    cur = obj                                          # Step 1: start at the root object
    for part in path.split(sep):                       # Step 2: take each path segment
        if isinstance(cur, dict) and part in cur:      # Step 3a: dict and key exists
            cur = cur[part]                            # go one level deeper
        elif (isinstance(cur, (list, tuple))           # Step 3b: list/tuple and part is an int index
              and part.lstrip("-").isdigit()           # allow negative indexes like "-1"
              and -len(cur) <= int(part) < len(cur)):  # index must be in range
            cur = cur[int(part)]                       # go one level deeper
        else:                                          # Step 4: anything else = path broken
            return default                             # give back the fallback
    return cur                                         # Step 5: reached the end, return the value

# ============================================
# TEST CASES
# ============================================
data = {"user": {"name": "Asha", "tags": ["a", "b"], "address": {"city": "Pune", "zip": None}}}  # sample
print(get_path(data, "user.name"))                     # Expected: Asha
print(get_path(data, "user.tags.1"))                   # Expected: b
print(get_path(data, "user.address.city"))             # Expected: Pune
print(get_path(data, "user.address.zip", "n/a"))       # Expected: None  (key EXISTS, value is None, so no default)
print(get_path(data, "user.phone.home", "none"))       # Expected: none
print(get_path(data, "user.tags.5", "oob"))            # Expected: oob   (index out of range)
```

Each loop iteration narrows `cur`; we check "does this step exist?" with `in` / range checks instead of try/except. A key that exists with value `None` is returned as `None`, not replaced by `default`.
हिंदी: हर step पर check होता है कि key/index मौजूद है; नहीं तो default वापस।

## [Q075. Omit keys from dict](../../py-practice/02-implement-build/075-omit-keys-from-dict.md)

**Q.**

Write `omit(d, keys)` that returns a NEW dict without the given keys. Missing keys must be ignored and the original dict must stay unchanged.

```python
omit({"id": 1, "name": "A", "password": "x"}, ["password"])  # {'id': 1, 'name': 'A'}
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
def omit(d: dict, keys: list[str]) -> dict:
    drop = set(keys)                                   # Step 1: set -> O(1) membership checks
    return {k: v for k, v in d.items() if k not in drop}  # Step 2: keep only keys not in drop

def omit_nested(d: dict, keys: list[str]) -> dict:     # bonus: removes the keys at every depth
    drop = set(keys)                                   # keys to remove
    return {
        k: (omit_nested(v, keys) if isinstance(v, dict) else v)  # recurse into child dicts
        for k, v in d.items() if k not in drop         # skip dropped keys at this level
    }

# ============================================
# TEST CASES
# ============================================
u = {"id": 1, "name": "A", "password": "x", "token": "t"}  # sample user
print(omit(u, ["password", "token"]))                  # Expected: {'id': 1, 'name': 'A'}
print(u)                                               # Expected: {'id': 1, 'name': 'A', 'password': 'x', 'token': 't'}  (unchanged)
print(omit(u, ["nope"]))                               # Expected: {'id': 1, 'name': 'A', 'password': 'x', 'token': 't'}  (missing key ignored)
print(omit_nested({"a": 1, "p": 2, "n": {"p": 3, "b": 4}}, ["p"]))  # Expected: {'a': 1, 'n': {'b': 4}}
```

The comprehension never touches the source dict, it only reads it, so no mutation occurs. Keys that don't exist are simply never matched, so no `KeyError`.
हिंदी: Comprehension सिर्फ पढ़ता है, इसलिए original safe रहता है और missing key पर error नहीं आता।

## [Q076. Pick keys from dict](../../py-practice/02-implement-build/076-pick-keys-from-dict.md)

**Q.**

Write `pick(d, keys)` that returns a new dict containing only the requested keys that exist in `d`. Missing keys are skipped (no error), and the output follows the order of `keys`.

```python
pick({"id": 1, "name": "A", "email": "a@x.com"}, ["id", "name"])  # {'id': 1, 'name': 'A'}
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
def pick(d: dict, keys: list[str]) -> dict:
    return {k: d[k] for k in keys if k in d}           # Step 1: loop over wanted keys, Step 2: skip the missing ones

# ============================================
# TEST CASES
# ============================================
u = {"id": 1, "name": "A", "email": "a@x.com", "age": None}  # sample
print(pick(u, ["id", "name"]))                         # Expected: {'id': 1, 'name': 'A'}
print(pick(u, ["name", "ghost", "age"]))               # Expected: {'name': 'A', 'age': None}  (None kept, 'ghost' skipped)
print(pick(u, ["name", "id"]))                         # Expected: {'name': 'A', 'id': 1}  (follows the order of keys)
print(pick({}, ["a"]))                                 # Expected: {}
```

Looping over `keys` makes the cost O(len(keys)) instead of O(len(d)), and `k in d` guards against `KeyError`. Values like `None` or `0` are kept because we test key presence, not truthiness.
हिंदी: `k in d` से missing key skip होती है, और None/0 जैसी values भी रखी जाती हैं।

## [Q077. Check if dict is (deeply) empty](../../py-practice/02-implement-build/077-check-if-dict-is-deeply-empty.md)

**Q.**

Write `is_deeply_empty(obj)` that returns `True` if a dict contains no real data at any depth — only empty dicts, empty lists or `None`. Values like `0` and `""` count as real data.

```python
is_deeply_empty({"a": {}, "b": {"c": {}}})  # True
is_deeply_empty({"a": {"b": 0}})            # False
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Any                                 # type hint

def is_deeply_empty(obj: Any) -> bool:
    if isinstance(obj, dict):                          # Step 1: dict -> check all its values
        return all(is_deeply_empty(v) for v in obj.values())  # all() of empty dict is True
    if isinstance(obj, (list, tuple, set)):            # Step 2: other containers -> check all items
        return all(is_deeply_empty(v) for v in obj)    # empty list -> True
    return obj is None                                 # Step 3: leaf counts as empty only if None

# ============================================
# TEST CASES
# ============================================
print(is_deeply_empty({}))                             # Expected: True
print(is_deeply_empty({"a": {}, "b": {"c": {}}}))      # Expected: True
print(is_deeply_empty({"a": {"b": None}, "c": []}))    # Expected: True
print(is_deeply_empty({"a": {"b": 0}}))                # Expected: False  (0 is real data)
print(is_deeply_empty({"a": {"b": ""}}))               # Expected: False  (empty string is real data)
print(is_deeply_empty({"a": [{}, {"x": {}}]}))         # Expected: True
print(not {"a": {}})                                   # Expected: False  <- plain truthiness is fooled
```

`all()` on an empty iterable returns `True`, so `{}` and `[]` are naturally "empty" and the recursion needs no special case. One non-empty leaf anywhere makes `all()` return `False` and bubbles up.
हिंदी: खाली container पर `all()` True देता है, इसलिए base case अपने आप बन जाता है।

## [Q078. Deep equal comparison](../../py-practice/02-implement-build/078-deep-equal-comparison.md)

**Q.**

Write `deep_equal(a, b)` that compares nested dicts/lists/tuples/sets by value. Unlike `==`, it should be strict about types (`1` vs `1.0`, `[1, 2]` vs `(1, 2)`, `True` vs `1`) and treat `NaN` as equal to `NaN`.

```python
deep_equal({"a": [1, {"b": 2}]}, {"a": [1, {"b": 2}]})  # True
deep_equal(1, 1.0)                                       # False (strict)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Any                                 # type hint

def deep_equal(a: Any, b: Any) -> bool:
    if a is b:                                         # Step 1: same object -> equal (fast path)
        return True                                    # also makes the same NaN object equal to itself
    if type(a) is not type(b):                         # Step 2: strict type check (int != float != bool)
        return False                                   # 1 vs 1.0, list vs tuple all fail here
    if isinstance(a, dict):                            # Step 3: dicts -> same keys, equal values
        return a.keys() == b.keys() and all(deep_equal(a[k], b[k]) for k in a)  # key order is ignored
    if isinstance(a, (list, tuple)):                   # Step 4: sequences -> same length, pairwise equal
        return len(a) == len(b) and all(deep_equal(x, y) for x, y in zip(a, b))  # order matters
    if isinstance(a, set):                             # Step 5: sets -> plain set equality (items hashable)
        return a == b
    if isinstance(a, float) and a != a and b != b:     # Step 6: both NaN -> treat as equal
        return True
    return a == b                                      # Step 7: leaves compared with ==

# ============================================
# TEST CASES
# ============================================
print(deep_equal({"a": [1, {"b": 2}]}, {"a": [1, {"b": 2}]}))  # Expected: True
print(deep_equal({"a": [1, 2]}, {"a": [1, 3]}))        # Expected: False
print(deep_equal({"a": 1, "b": 2}, {"b": 2, "a": 1}))  # Expected: True  (dict key order ignored)
print(deep_equal(1, 1.0), 1 == 1.0)                    # Expected: False True
print(deep_equal([1, 2], (1, 2)), [1, 2] == (1, 2))    # Expected: False False
print(deep_equal(True, 1), True == 1)                  # Expected: False True
print(deep_equal({"a": 1}, {"a": 1, "b": 2}))          # Expected: False
print(deep_equal(float("nan"), float("nan")), float("nan") == float("nan"))  # Expected: True False
```

The type check rejects look-alike values before any comparison, then each container kind is compared the right way (dict by keys, list by position, set by membership). NaN is special-cased because `nan != nan` by IEEE 754.
हिंदी: पहले type मिलाओ, फिर container के हिसाब से compare करो; NaN के लिए अलग case।

## [Q079. Count key occurrences in nested dicts](../../py-practice/02-implement-build/079-count-key-occurrences-in-nested-dicts.md)

**Q.**

Write `count_keys(obj)` that returns a `Counter` of how many times each key appears anywhere inside nested dicts (also looking through lists of dicts).

```python
doc = {"id": 1, "user": {"id": 2, "tags": [{"id": 3}]}}
count_keys(doc)["id"]  # 3
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from collections import Counter                        # counting helper
from typing import Any                                 # type hint

def count_keys(obj: Any, counter: Counter | None = None) -> Counter:
    counter = Counter() if counter is None else counter  # Step 1: create the shared counter once
    if isinstance(obj, dict):                          # Step 2: dict -> count its keys
        for k, v in obj.items():                       # each key/value pair
            counter[k] += 1                            # count this key
            count_keys(v, counter)                     # then look inside the value
    elif isinstance(obj, (list, tuple)):               # Step 3: list/tuple -> look at each element
        for item in obj:                               # iterate items
            count_keys(item, counter)                  # recurse (may be a dict)
    return counter                                     # Step 4: scalars add nothing

# ============================================
# TEST CASES
# ============================================
doc = {"id": 1, "user": {"id": 2, "tags": [{"id": 3, "name": "x"}, {"name": "y"}]}, "name": "root"}  # sample
r = count_keys(doc)                                    # count everything
print(r)                                               # Expected: Counter({'id': 3, 'name': 3, 'user': 1, 'tags': 1})
print(r["id"], r["name"], r["zzz"])                    # Expected: 3 3 0  (missing key -> 0, no KeyError)
```

One `Counter` is passed through every recursive call, so all levels add to the same tally. Lists are traversed too, otherwise dicts inside lists would be missed.
हिंदी: एक ही Counter सब calls में जाता है, और lists के अंदर के dicts भी गिने जाते हैं।

## [Q080. Transform dict keys (snake_case to camelCase)](../../py-practice/02-implement-build/080-transform-dict-keys-snake-to-camel.md)

**Q.**

Write `camelize(obj)` that converts every key of a nested dict (including dicts inside lists) from `snake_case` to `camelCase`. Values must stay unchanged.

```python
camelize({"user_name": "a", "home_address": {"zip_code": 1}})
# {'userName': 'a', 'homeAddress': {'zipCode': 1}}
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Any                                 # type hint

def to_camel(s: str) -> str:
    first, *rest = s.split("_")                        # Step 1: first word + remaining words
    return first + "".join(w.capitalize() for w in rest)  # Step 2: capitalize the rest and join

def camelize(obj: Any) -> Any:
    if isinstance(obj, dict):                          # Step 3: dict -> convert keys, recurse into values
        return {to_camel(k) if isinstance(k, str) else k: camelize(v) for k, v in obj.items()}  # non-str keys untouched
    if isinstance(obj, list):                          # Step 4: list -> convert each element
        return [camelize(i) for i in obj]
    return obj                                         # Step 5: scalars unchanged

# ============================================
# TEST CASES
# ============================================
sample = {"user_name": "a", "home_address": {"zip_code": 1, "_private": 2},
          "items_list": [{"item_id": 1}], "already": 1, "a_b_c_d": 2}  # nested sample
print(camelize(sample))                                # Expected: {'userName': 'a', 'homeAddress': {'zipCode': 1, 'Private': 2}, 'itemsList': [{'itemId': 1}], 'already': 1, 'aBCD': 2}
print(to_camel("user_name"), to_camel("_private"), to_camel("a__b"))  # Expected: userName Private aB
print(to_camel("user_id2"), to_camel("HTTP_status"))   # Expected: userId2 HTTPStatus
```

`split("_")` gives the words; `capitalize()` upper-cases the first letter and lower-cases the rest of each word. The recursion rebuilds the dict so only keys change — values and non-string keys pass through.
हिंदी: split + capitalize से key बदलती है, recursion से nested dicts/lists भी बदल जाते हैं।

## [Q081. Implement debounce](../../py-practice/02-implement-build/081-implement-debounce.md)

**Q.**

Implement `debounce(fn, delay)` (delay in seconds). The wrapped function must run only after `delay` seconds have passed since the LAST call; every new call resets the timer. Add a `.cancel()` method.

```python
search = debounce(call_api, 0.3)
search("p"); search("py"); search("pyt")
# call_api("pyt") runs once, 0.3s after the last call
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import functools                                       # wraps keeps fn's name/docstring
import threading                                       # Timer runs fn after a delay
import time                                            # sleep for the demo
from typing import Any, Callable                       # type hints

def debounce(fn: Callable[..., Any], delay: float) -> Callable[..., None]:
    timer: threading.Timer | None = None               # Step 1: the pending timer (None = nothing scheduled)
    lock = threading.Lock()                            # protects `timer` across threads

    @functools.wraps(fn)                               # Step 2: copy metadata from fn
    def wrapper(*args: Any, **kwargs: Any) -> None:
        nonlocal timer                                 # we rebind the outer `timer`
        with lock:                                     # one thread at a time
            if timer is not None:                      # Step 3: a call is already waiting?
                timer.cancel()                         # drop it — it will never fire
            timer = threading.Timer(delay, fn, args=args, kwargs=kwargs)  # Step 4: schedule the new call
            timer.start()                              # start the countdown

    def cancel() -> None:                              # Step 5: manual cancel
        nonlocal timer
        with lock:
            if timer is not None:
                timer.cancel()                         # stop the pending call
                timer = None

    wrapper.cancel = cancel  # type: ignore[attr-defined]  # attach cancel() to the wrapper
    return wrapper                                     # Step 6: return the debounced function

# ============================================
# TEST CASES
# ============================================
log = debounce(lambda msg: print("fired:", msg), 0.2)  # 200 ms debounce
log("a"); log("b"); log("c")                           # three rapid calls
print("before delay")                                  # Expected: before delay   (nothing fired yet)
time.sleep(0.4)                                        # Expected: fired: c       (only the last call)
log("d"); time.sleep(0.1); log("e"); time.sleep(0.4)   # Expected: fired: e       ('d' was reset by 'e')
log("x"); log.cancel(); time.sleep(0.4)                # Expected: (nothing)      cancelled
print("done")                                          # Expected: done
```

Each call cancels the previous `Timer` and creates a new one, so only the final call's timer is allowed to finish. `args`/`kwargs` are captured per call, and the lock avoids two threads racing on `timer`. Note: `fn` runs in the Timer's thread.
हिंदी: हर call पिछला Timer रोकती है और नया बनाती है; fn अलग thread में चलता है।

## [Q082. Implement throttle](../../py-practice/02-implement-build/082-implement-throttle.md)

**Q.**

Implement `throttle(fn, interval)` (seconds). The wrapped function runs immediately on the first call, then calls made within `interval` seconds are ignored. After the interval, the next call runs again.

```python
t = throttle(print_msg, 0.2)
t("a"); t("b"); t("c")   # only 'a' runs
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import functools                                       # keep metadata
import threading                                       # lock + Timer (for trailing variant)
import time                                            # monotonic clock + sleep
from typing import Any, Callable                       # type hints

def throttle(fn: Callable[..., Any], interval: float) -> Callable[..., Any]:
    last = float("-inf")                               # Step 1: time of last executed call (never yet)
    lock = threading.Lock()                            # make check-and-set atomic

    @functools.wraps(fn)                               # copy name/docstring
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        nonlocal last                                  # we update the outer `last`
        with lock:                                     # Step 2: one thread decides at a time
            now = time.monotonic()                     # monotonic = unaffected by system clock changes
            if now - last < interval:                  # Step 3: still inside the cool-down window?
                return None                            # ignore this call
            last = now                                 # Step 4: record this execution time
        return fn(*args, **kwargs)                     # Step 5: run outside the lock, return its result
    return wrapper                                     # Step 6: return throttled function

# ============================================
# TEST CASES
# ============================================
t = throttle(lambda m: print("ran:", m) or m, 0.2)     # prints and returns m
print(t("a"))                                          # Expected: ran: a  then  a
print(t("b"))                                          # Expected: None   (within 0.2s)
print(t("c"))                                          # Expected: None
time.sleep(0.25)                                       # wait past the interval
print(t("d"))                                          # Expected: ran: d  then  d
print(t("e"))                                          # Expected: None

calls: list[int] = []                                  # record what runs
th = throttle(calls.append, 0.12)                      # 120 ms throttle
for i in range(5):                                     # 5 calls, 50 ms apart (~250 ms total)
    th(i); time.sleep(0.05)
print("throttle calls:", calls)                        # Expected: throttle calls: [0, 3]  (timing-dependent)
```

`last` stores when we last executed; each call compares `now - last` to the interval and returns early if it's too soon. `time.monotonic()` never goes backwards, so clock adjustments can't break it.
हिंदी: आखिरी run का समय याद रखो; interval से पहले आई calls को skip कर दो।

## [Q083. Implement memoize decorator](../../py-practice/02-implement-build/083-implement-memoize-decorator.md)

**Q.**

Write a `@memoize` decorator that caches a function's results by its arguments (positional and keyword). Calling again with the same arguments must return the cached value without re-running the function.

```python
@memoize
def fib(n): return n if n < 2 else fib(n - 1) + fib(n - 2)
fib(30)  # fast — each n computed once
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import functools                                       # wraps + stdlib caches
from typing import Any, Callable                       # type hints

def memoize(fn: Callable[..., Any]) -> Callable[..., Any]:
    cache: dict = {}                                   # Step 1: key -> result store

    @functools.wraps(fn)                               # Step 2: keep fn.__name__ etc.
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        key = (args, tuple(sorted(kwargs.items())))    # Step 3: hashable key; sorted so f(a=1,b=2) == f(b=2,a=1)
        if key not in cache:                           # Step 4: first time with these arguments?
            cache[key] = fn(*args, **kwargs)           # compute and store
        return cache[key]                              # Step 5: return stored value

    wrapper.cache = cache  # type: ignore[attr-defined]  # expose cache for inspection/clearing
    return wrapper                                     # Step 6: return decorated function

# ============================================
# TEST CASES
# ============================================
calls = 0                                              # counts real executions

@memoize
def fib(n: int) -> int:
    global calls                                       # update module-level counter
    calls += 1                                         # one real execution
    return n if n < 2 else fib(n - 1) + fib(n - 2)     # recursive calls also hit the cache

print(fib(30), calls)                                  # Expected: 832040 31   (31 calls instead of ~2.7 million)
print(fib(30), calls)                                  # Expected: 832040 31   (second call: pure cache hit)
print(len(fib.cache), fib.__name__)                    # Expected: 31 fib

@memoize
def add(a: int, b: int = 0) -> int:
    return a + b                                       # simple function with a keyword arg
print(add(1, b=2), add(1, b=2), len(add.cache))        # Expected: 3 3 1
try:
    add([1], 2)                                        # list is unhashable
except TypeError as e:
    print("TypeError:", e)                             # Expected: TypeError: unhashable type: 'list'
```

The wrapper builds a hashable key from the arguments and only calls `fn` on a cache miss. Because the recursive `fib` calls the memoized name, every sub-problem is computed once, turning O(2^n) into O(n).
हिंदी: Key से cache check होता है; miss पर ही असली function चलता है, इसलिए fib O(n) हो जाता है।

## [Q084. Implement curry](../../py-practice/02-implement-build/084-implement-curry.md)

**Q.**

Implement `curry(fn)` that turns `fn(a, b, c)` into a function callable as `f(a)(b)(c)`, `f(a, b)(c)` or `f(a)(b, c)`. Once enough arguments are collected, call the original function.

```python
@curry
def add3(a, b, c): return a + b + c
add3(1)(2)(3)   # 6
add3(1, 2)(3)   # 6
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import inspect                                         # read the function's parameter count
from typing import Any, Callable                       # type hints

def curry(fn: Callable[..., Any], arity: int | None = None) -> Callable[..., Any]:
    n = len(inspect.signature(fn).parameters) if arity is None else arity  # Step 1: how many args we need

    def curried(*args: Any) -> Any:
        if len(args) >= n:                             # Step 2: enough arguments collected?
            return fn(*args)                           # call the original function
        return lambda *more: curried(*args, *more)     # Step 3: else wait for more, remembering `args`
    return curried                                     # Step 4: return the curried function

# ============================================
# TEST CASES
# ============================================
@curry
def add3(a: int, b: int, c: int) -> int:
    return a + b + c                                   # plain 3-argument function

print(add3(1)(2)(3))                                   # Expected: 6
print(add3(1, 2)(3))                                   # Expected: 6
print(add3(1)(2, 3))                                   # Expected: 6
print(add3(1, 2, 3))                                   # Expected: 6
add10 = add3(10)                                       # partially applied: a=10
print(add10(1)(1))                                     # Expected: 12
print(curry(lambda *a: sum(a), 4)(1)(2)(3)(4))         # Expected: 10  (variadic functions need an explicit arity)
print(curry(max, 2)(3)(9))                             # Expected: 9
```

Each call either has enough arguments (run `fn`) or returns a closure that carries the arguments collected so far. The closure keeps `args` alive, so `add3(10)` can be reused many times.
हिंदी: Closure पुराने arguments याद रखता है; पूरे होने पर original function चलता है।

## [Q085. Implement Compose](../../py-practice/02-implement-build/085-implement-compose.md)

**Q.**

Implement `compose(*fns)` that returns a new function applying the given functions **right to left**.
`compose(f, g, h)(x)` must equal `f(g(h(x)))`. With no functions it should return the input unchanged.

```python
add1 = lambda x: x + 1
double = lambda x: x * 2
compose(add1, double)(5)   # add1(double(5)) -> 11
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Callable  # type hint for callables


def compose(*fns: Callable) -> Callable:  # accept any number of functions
    def composed(x):  # Step 1: the new function takes the initial value
        for fn in reversed(fns):  # Step 2: walk functions right -> left
            x = fn(x)  # Step 3: feed previous result into next function
        return x  # Step 4: with zero fns the loop is skipped -> identity
    return composed  # Step 5: return the combined function


# ============================================
# TEST CASES
# ============================================
add1 = lambda x: x + 1  # simple helper
double = lambda x: x * 2  # simple helper
square = lambda x: x ** 2  # simple helper

print(compose(add1, double)(5))  # Expected: 11   (double first: 10, then add1: 11)
print(compose(double, add1)(5))  # Expected: 12   (add1 first: 6, then double: 12)
print(compose()(7))  # Expected: 7    (identity)
print(compose(str, square, add1)(3))  # Expected: 16   (as str: add1 -> 4, square -> 16)
print(compose(str.upper, str.strip)("  hi  "))  # Expected: HI
```

`reversed(fns)` gives right-to-left order, and each result is passed as the argument to the next call. The closure `composed` remembers `fns`, so we build the pipeline once and reuse it.
हिंदी: reversed से order उल्टा होता है, और हर function का output अगले का input बनता है।

## [Q086. Implement Pipe](../../py-practice/02-implement-build/086-implement-pipe.md)

**Q.**

Implement `pipe(*fns)` that returns a function applying the given functions **left to right**.
`pipe(f, g, h)(x)` must equal `h(g(f(x)))`. With no functions it returns the input unchanged.

```python
pipe(add1, double)(5)   # double(add1(5)) -> 12
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Callable  # type hint for callables


def pipe(*fns: Callable) -> Callable:  # accept any number of functions
    def piped(x):  # Step 1: new function takes the initial value
        for fn in fns:  # Step 2: walk functions left -> right
            x = fn(x)  # Step 3: output of one is input of the next
        return x  # Step 4: no fns -> returns x (identity)
    return piped  # Step 5: return the pipeline


# ============================================
# TEST CASES
# ============================================
add1 = lambda x: x + 1  # helper
double = lambda x: x * 2  # helper

print(pipe(add1, double)(5))  # Expected: 12   (add1 -> 6, double -> 12)
print(pipe(double, add1)(5))  # Expected: 11   (double -> 10, add1 -> 11)
print(pipe()(7))  # Expected: 7
print(pipe(str.strip, str.split, len)("  a b c  "))  # Expected: 3
```

Each function receives exactly the previous function's result, so the loop is a manual fold over the function list. The returned closure keeps `fns`, so the pipeline is reusable.
हिंदी: Loop हर function का result अगले function को देता है — closure में fns सुरक्षित रहते हैं।

## [Q087. Implement Once Decorator](../../py-practice/02-implement-build/087-implement-once-decorator.md)

**Q.**

Write a `@once` decorator so the decorated function runs only on its **first** call. Later calls skip the function and return the **first result**. Keep `__name__`/docstring intact.

```python
@once
def init_db(name): ...
init_db("pg")     # runs
init_db("mysql")  # does NOT run, returns first result
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from functools import wraps  # keep original metadata
from typing import Any, Callable  # type hints


def once(fn: Callable) -> Callable:  # decorator receives the function
    called = False  # Step 1: closure flag
    result: Any = None  # Step 2: closure storage for first result

    @wraps(fn)  # Step 3: copy __name__, __doc__
    def wrapper(*args, **kwargs):  # accept any arguments
        nonlocal called, result  # Step 4: we rebind closure variables
        if not called:  # first call only
            called = True  # mark as done
            result = fn(*args, **kwargs)  # run and store result
        return result  # always return the first result
    return wrapper  # return the wrapped function


# ============================================
# TEST CASES
# ============================================
@once
def init_db(name: str) -> str:  # sample function
    print(f"connecting to {name}")  # side effect we want only once
    return f"conn:{name}"  # value to cache


print(init_db("pg"))  # Expected: connecting to pg  then  conn:pg
print(init_db("mysql"))  # Expected: conn:pg   (no "connecting" line, args ignored)
print(init_db.__name__)  # Expected: init_db

@once
def boom():  # function that raises
    print("boom call")  # shows it ran
    raise ValueError("x")  # fails on first call


try:
    boom()  # Expected: boom call
except ValueError:
    print("raised")  # Expected: raised
print(boom())  # Expected: None  (flag already set, so it is NOT retried)
```

The closure variables `called` and `result` live as long as the wrapper does, so they remember state between calls. `nonlocal` is needed because we assign to them.
Note: the flag is set before calling, so a failing first call is not retried.
हिंदी: closure में flag और result याद रहते हैं; assign करने के लिए nonlocal ज़रूरी है।

## [Q088. Implement Partial Application](../../py-practice/02-implement-build/088-implement-partial-application.md)

**Q.**

Implement `my_partial(fn, *pre_args, **pre_kwargs)` like `functools.partial`: it returns a new function with some arguments pre-filled. Call-time keyword arguments must override the pre-filled ones.

```python
square = my_partial(power, exp=2)
square(5)   # power(5, exp=2) -> 25
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Callable  # type hint


def my_partial(fn: Callable, *pre_args, **pre_kwargs) -> Callable:  # capture the fixed args
    def wrapper(*args, **kwargs):  # Step 1: receive the remaining args
        merged = {**pre_kwargs, **kwargs}  # Step 2: call-time kwargs override stored ones
        return fn(*pre_args, *args, **merged)  # Step 3: stored positionals come first
    return wrapper  # Step 4: return the specialised function


# ============================================
# TEST CASES
# ============================================
def power(base: int, exp: int) -> int:  # sample function
    return base ** exp  # base raised to exp


square = my_partial(power, exp=2)  # fix keyword arg
cube = my_partial(power, exp=3)  # fix keyword arg
two_to = my_partial(power, 2)  # fix positional arg (base)

print(square(5))  # Expected: 25
print(cube(2))  # Expected: 8
print(two_to(10))  # Expected: 1024
print(my_partial(power, 3, exp=2)())  # Expected: 9
print(my_partial(power, exp=2)(5, exp=3))  # Expected: 125  (override wins)
```

The closure stores `pre_args` and `pre_kwargs`; at call time they are combined with the new arguments. Pre-args are placed first (like `functools.partial`), and the dict merge order lets new kwargs override old ones.
हिंदी: पुराने args पहले, नए kwargs पुराने को override करते हैं।

## [Q089. Implement Retry Decorator with Backoff](../../py-practice/02-implement-build/089-implement-retry-decorator-with-backoff.md)

**Q.**

Write `@retry(max_attempts, base_delay, backoff, exceptions)` that re-runs a failing function, sleeping longer after each failure (exponential backoff). Only listed exception types are retried; after the last attempt the original exception is re-raised.

```python
@retry(max_attempts=4, base_delay=0.1)
def flaky(): ...   # delays: 0.1s, 0.2s, 0.4s
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import functools  # for wraps
import time  # for sleep
from typing import Callable  # type hint


def retry(max_attempts: int = 3, base_delay: float = 0.1, backoff: float = 2.0,
          exceptions: tuple[type[BaseException], ...] = (Exception,)) -> Callable:  # Step 1: factory with settings
    def decorator(fn: Callable) -> Callable:  # Step 2: real decorator
        @functools.wraps(fn)  # keep metadata
        def wrapper(*args, **kwargs):  # Step 3: wrapper runs the loop
            delay = base_delay  # current wait time
            for attempt in range(1, max_attempts + 1):  # attempts 1..max
                try:
                    return fn(*args, **kwargs)  # success -> return immediately
                except exceptions as e:  # only retry the listed errors
                    if attempt == max_attempts:  # out of attempts
                        raise  # re-raise the original error
                    print(f"attempt {attempt} failed: {e}; sleeping {delay:.2f}s")  # log
                    time.sleep(delay)  # wait before retrying
                    delay *= backoff  # exponential growth
        return wrapper  # return wrapped function
    return decorator  # return decorator


# ============================================
# TEST CASES
# ============================================
calls = {"n": 0}  # count invocations


@retry(max_attempts=4, base_delay=0.1)
def flaky() -> str:  # fails twice, then succeeds
    calls["n"] += 1  # count the call
    if calls["n"] < 3:  # first two calls fail
        raise ConnectionError(f"fail #{calls['n']}")  # simulated failure
    return "ok"  # third call works


print(flaky())
# Expected: attempt 1 failed: fail #1; sleeping 0.10s
#           attempt 2 failed: fail #2; sleeping 0.20s
#           ok
print(calls["n"])  # Expected: 3  (total time ~0.3s)


@retry(max_attempts=2, base_delay=0.01)
def always_fail():  # never works
    raise ValueError("nope")  # always raises


try:
    always_fail()  # Expected: attempt 1 failed: nope; sleeping 0.01s
except ValueError as e:
    print("gave up:", e)  # Expected: gave up: nope


@retry(max_attempts=3, base_delay=0.01, exceptions=(ConnectionError,))
def wrong_type():  # KeyError is not in the retry list
    raise KeyError("k")  # raised on first attempt


try:
    wrong_type()  # no retries, no log line
except KeyError as e:
    print("not retried:", e)  # Expected: not retried: 'k'
```

Three layers: factory -> decorator -> wrapper; the loop catches only `exceptions` and re-raises on the last attempt so callers see the real error. `delay *= backoff` gives 0.1, 0.2, 0.4...
Production: add jitter (`random.uniform`) so clients don't retry in sync.
हिंदी: तीन layers — factory, decorator, wrapper; सिर्फ चुने हुए errors retry होते हैं।

## [Q090. Implement Timer/Sleep Utility Decorator](../../py-practice/02-implement-build/090-implement-timer-sleep-utility-decorator.md)

**Q.**

Write a `@timer` decorator that prints how long a function took, even if it raises. Then write a `@sleep_for(seconds)` decorator that delays each call. Make timer work for async functions too.

```python
@timer
def slow(n): time.sleep(0.2); return n * 2
slow(21)   # prints "slow took 0.20s", returns 42
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import functools  # wraps
import time  # perf_counter, sleep
from typing import Callable  # type hint


def timer(fn: Callable) -> Callable:  # decorator takes the function
    @functools.wraps(fn)  # keep name/docstring
    def wrapper(*args, **kwargs):  # accept any arguments
        start = time.perf_counter()  # Step 1: start the clock
        try:
            return fn(*args, **kwargs)  # Step 2: run the function
        finally:  # Step 3: runs on success AND on exception
            elapsed = time.perf_counter() - start  # elapsed seconds
            print(f"{fn.__name__} took {elapsed:.2f}s")  # report
    return wrapper  # return wrapped function


def sleep_for(seconds: float) -> Callable:  # factory with an argument
    def deco(fn: Callable) -> Callable:  # the real decorator
        @functools.wraps(fn)
        def w(*a, **k):
            time.sleep(seconds)  # delay before each call
            return fn(*a, **k)  # then run
        return w
    return deco


# ============================================
# TEST CASES
# ============================================
@timer
def slow(n: int) -> int:  # sample function
    time.sleep(0.2)  # simulate work
    return n * 2  # result


print(slow(21))  # Expected: slow took 0.20s  then  42   (timings vary slightly)
print(slow.__name__)  # Expected: slow


@sleep_for(0.1)
def hi() -> str:  # delayed function
    return "hi"  # value


s = time.perf_counter()  # measure
print(hi(), round(time.perf_counter() - s, 1))  # Expected: hi 0.1
```

`perf_counter` is monotonic (unaffected by system clock changes) and `finally` guarantees the report even when the function raises. `@wraps` keeps `__name__` so logs show the real function.
हिंदी: perf_counter सही माप देता है और finally हर हाल में चलता है।

## [Q091. Implement asyncio.gather](../../py-practice/02-implement-build/091-implement-asyncio-gather.md)

**Q.**

Implement `my_gather(*aws, return_exceptions=False)` that runs awaitables **concurrently** and returns results **in input order**. If one fails (and `return_exceptions=False`) the error propagates and the others are cancelled.

```python
await my_gather(work("a", 0.3), work("b", 0.1), work("c", 0.2))  # ['a', 'b', 'c'] in ~0.3s
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio  # event loop + tasks
from typing import Any, Awaitable  # type hints


async def my_gather(*aws: Awaitable, return_exceptions: bool = False) -> list[Any]:
    tasks = [asyncio.ensure_future(a) for a in aws]  # Step 1: schedule ALL now (concurrent start)
    results: list[Any] = []  # Step 2: ordered results
    try:
        for t in tasks:  # Step 3: await in input order
            if return_exceptions:  # collect errors as values
                try:
                    results.append(await t)  # normal result
                except Exception as e:
                    results.append(e)  # store the exception object
            else:
                results.append(await t)  # first error propagates
    except BaseException:  # error or outer cancellation
        for t in tasks:
            t.cancel()  # Step 4: stop the siblings
        raise  # re-raise to the caller
    return results  # Step 5: ordered list


# ============================================
# TEST CASES
# ============================================
async def work(name: str, delay: float, fail: bool = False) -> str:  # simulated I/O
    await asyncio.sleep(delay)  # pretend network wait
    if fail:
        raise ValueError(f"{name} failed")  # simulated error
    return name  # result


async def main() -> None:
    loop = asyncio.get_running_loop()  # for timing
    t = loop.time()  # start
    print(await my_gather(work("a", 0.3), work("b", 0.1), work("c", 0.2)))  # Expected: ['a', 'b', 'c']
    print(round(loop.time() - t, 1))  # Expected: 0.3  (not 0.6)
    print(await my_gather())  # Expected: []
    print(await my_gather(work("a", 0.1), work("b", 0.05, True), return_exceptions=True))
    # Expected: ['a', ValueError('b failed')]
    try:
        await my_gather(work("a", 0.1), work("b", 0.05, True))
    except ValueError as e:
        print("raised:", e)  # Expected: raised: b failed


asyncio.run(main())
```

`ensure_future` starts every coroutine before the first `await`, so sleeps overlap; awaiting tasks in list order preserves result order regardless of finish order.
The `except` block cancels the remaining tasks so nothing leaks.
हिंदी: Tasks एक साथ शुरू होते हैं, इसलिए कुल समय सबसे धीमे task जितना लगता है।

## [Q092. Implement Race (First Completed)](../../py-practice/02-implement-build/092-implement-race-first-completed.md)

**Q.**

Implement `race(*aws)` that returns the result (or raises the error) of whichever awaitable finishes **first**, and **cancels the losers**. Like `Promise.race`.

```python
await race(job("slow", 0.3), job("fast", 0.1), job("mid", 0.2))  # 'fast'
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio  # event loop utilities
from typing import Any, Awaitable  # type hints


async def race(*aws: Awaitable) -> Any:
    tasks = [asyncio.ensure_future(a) for a in aws]  # Step 1: start all concurrently
    try:
        done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)  # Step 2: wait for first
        winner = next(iter(done))  # Step 3: pick the finished task
        return winner.result()  # Step 4: value, or raises its exception
    finally:  # Step 5: always clean up
        for t in tasks:
            if not t.done():
                t.cancel()  # cancel losers
        await asyncio.gather(*tasks, return_exceptions=True)  # let cancellation finish


# ============================================
# TEST CASES
# ============================================
async def job(name: str, delay: float, fail: bool = False) -> str:  # simulated I/O
    try:
        await asyncio.sleep(delay)  # pretend work
    except asyncio.CancelledError:
        print(f"{name} cancelled")  # show cleanup happens
        raise  # always re-raise CancelledError
    if fail:
        raise RuntimeError(f"{name} failed")  # simulated failure
    return name  # result


async def main() -> None:
    print(await race(job("slow", 0.3), job("fast", 0.1), job("mid", 0.2)))
    # Expected: slow cancelled / mid cancelled (order may vary), then: fast
    try:
        await race(job("slow", 0.3), job("bad", 0.05, True))  # first to finish is a failure
    except RuntimeError as e:
        print("race error:", e)  # Expected: slow cancelled  then  race error: bad failed
    try:
        await race()  # nothing to race
    except Exception as e:
        print(type(e).__name__, e)  # Expected: ValueError Set of Tasks/Futures is empty.


asyncio.run(main())
```

`asyncio.wait` returns on the first completion, success or failure, just like `Promise.race`. The `finally` cancels the still-running tasks and awaits them so no "Task was destroyed" warnings appear.
हिंदी: पहला खत्म होते ही वापस आता है; finally में बाकी को cancel किया जाता है।

## [Q093. Implement All-Settled](../../py-practice/02-implement-build/093-implement-all-settled.md)

**Q.**

Implement `all_settled(*aws)` that waits for **every** awaitable to finish and returns a list of dicts: `{"status": "fulfilled", "value": ...}` or `{"status": "rejected", "reason": ...}`. It must never raise because of a failing awaitable. Like `Promise.allSettled`.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio  # concurrency
from typing import Any, Awaitable  # type hints


async def all_settled(*aws: Awaitable) -> list[dict[str, Any]]:
    async def settle(aw: Awaitable) -> dict[str, Any]:  # Step 1: wrapper that never raises
        try:
            return {"status": "fulfilled", "value": await aw}  # success -> data
        except Exception as e:  # failure -> data
            return {"status": "rejected", "reason": e}  # keep the exception object
    return await asyncio.gather(*(settle(a) for a in aws))  # Step 2: run all concurrently, keep order


# ============================================
# TEST CASES
# ============================================
async def job(name: str, delay: float, fail: bool = False) -> str:  # simulated I/O
    await asyncio.sleep(delay)  # pretend work
    if fail:
        raise ValueError(f"{name} failed")  # simulated error
    return name  # result


async def main() -> None:
    res = await all_settled(job("a", 0.2), job("b", 0.1, True), job("c", 0.05))
    for r in res:  # order follows the input, not the finish time
        print(r)
    # Expected: {'status': 'fulfilled', 'value': 'a'}
    #           {'status': 'rejected', 'reason': ValueError('b failed')}
    #           {'status': 'fulfilled', 'value': 'c'}
    print(await all_settled())  # Expected: []


asyncio.run(main())
```

Each wrapper converts an exception into a normal return value, so `gather` never sees a failure and always waits for everyone. Results keep input order.
Note: we catch `Exception`, not `BaseException`, so cancellation still works.
हिंदी: हर error को value बना दिया जाता है, इसलिए gather बीच में नहीं रुकता।

## [Q094. Implement Any (First Success)](../../py-practice/02-implement-build/094-implement-any-first-success.md)

**Q.**

Implement `any_success(*aws)` that returns the result of the **first awaitable that succeeds**, ignoring failures. If **all** fail, raise an `AggregateError` containing every error. Cancel the leftovers. Like `Promise.any`.

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio  # concurrency
from typing import Any, Awaitable  # type hints


class AggregateError(Exception):  # holds all the failures
    def __init__(self, errors: list[BaseException]) -> None:
        super().__init__(f"All {len(errors)} awaitables failed")  # message
        self.errors = errors  # keep the individual errors


async def any_success(*aws: Awaitable) -> Any:
    tasks = [asyncio.ensure_future(a) for a in aws]  # Step 1: start everything
    errors: list[BaseException] = []  # Step 2: failures so far
    try:
        for fut in asyncio.as_completed(tasks):  # Step 3: yields in finish order
            try:
                return await fut  # first success wins
            except Exception as e:
                errors.append(e)  # failure -> keep waiting
        raise AggregateError(errors)  # Step 4: everyone failed (or no input)
    finally:
        for t in tasks:
            t.cancel()  # Step 5: cancel leftovers
        await asyncio.gather(*tasks, return_exceptions=True)  # drain them


# ============================================
# TEST CASES
# ============================================
async def job(name: str, delay: float, fail: bool = False) -> str:  # simulated I/O
    await asyncio.sleep(delay)  # pretend work
    if fail:
        raise ValueError(f"{name} failed")  # simulated error
    return name  # result


async def main() -> None:
    print(await any_success(job("a", 0.05, True), job("b", 0.2), job("c", 0.3)))  # Expected: b
    try:
        await any_success(job("x", 0.05, True), job("y", 0.1, True))
    except AggregateError as e:
        print(e, [str(x) for x in e.errors])  # Expected: All 2 awaitables failed ['x failed', 'y failed']
    try:
        await any_success()  # no input at all
    except AggregateError as e:
        print(e)  # Expected: All 0 awaitables failed


asyncio.run(main())
```

`as_completed` hands back futures as they finish, so a fast failure doesn't block a slower success. Only when the loop ends without a return do we know every task failed.
हिंदी: तेज़ failure धीमे success को नहीं रोकता — सब fail हों तभी aggregate error।

## [Q095. Implement Async Worker Pool](../../py-practice/02-implement-build/095-implement-async-worker-pool.md)

**Q.**

Implement `worker_pool(jobs, size)` that runs a list of async job factories with at most `size` running at the same time, returning results in input order. A failing job must not stop the others (store the exception as its result).

```python
res = await worker_pool(jobs, size=2)   # 6 jobs of 0.1s -> ~0.3s total
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import asyncio  # queue + tasks
from typing import Any, Awaitable, Callable  # type hints


async def worker_pool(jobs: list[Callable[[], Awaitable[Any]]], size: int) -> list[Any]:
    queue: asyncio.Queue[tuple[int, Callable[[], Awaitable[Any]]]] = asyncio.Queue()  # Step 1: job queue
    for i, job in enumerate(jobs):
        queue.put_nowait((i, job))  # remember the index to keep order
    results: list[Any] = [None] * len(jobs)  # Step 2: slots for ordered results

    async def worker(wid: int) -> None:  # Step 3: one worker loop
        while True:
            try:
                idx, job = queue.get_nowait()  # take the next job
            except asyncio.QueueEmpty:
                return  # nothing left -> worker exits
            try:
                results[idx] = await job()  # run it
            except Exception as e:
                results[idx] = e  # failure is stored, pool continues
            print(f"worker {wid} finished job {idx}")  # progress log

    await asyncio.gather(*(worker(w) for w in range(min(size, len(jobs)))))  # Step 4: start N workers
    return results  # Step 5: ordered results


# ============================================
# TEST CASES
# ============================================
def make_job(n: int, delay: float) -> Callable[[], Awaitable[int]]:  # job factory
    async def job() -> int:
        await asyncio.sleep(delay)  # simulated I/O
        if n == 3:
            raise ValueError("job 3 bad")  # one bad job
        return n * 10  # result
    return job


async def main() -> None:
    loop = asyncio.get_running_loop(); t = loop.time()  # timing
    res = await worker_pool([make_job(i, 0.1) for i in range(6)], size=2)
    # Expected log: worker 0 finished job 0 / worker 1 finished job 1 / ... (2 at a time)
    print(res)  # Expected: [0, 10, 20, ValueError('job 3 bad'), 40, 50]
    print(round(loop.time() - t, 1))  # Expected: 0.3  (6 jobs / 2 workers * 0.1s)
    print(await worker_pool([], 3))  # Expected: []


asyncio.run(main())
```

Only `size` workers exist, each awaiting one job at a time, so concurrency never exceeds `size`. Storing each result by its index keeps order, and catching `Exception` stops one failure from killing the pool.
हिंदी: Workers की संख्या ही concurrency limit है; index से order बना रहता है।

## [Q096. Implement Event Emitter](../../py-practice/02-implement-build/096-implement-event-emitter.md)

**Q.**

Implement an `EventEmitter` class with `on(event, fn)`, `off(event, fn)`, `once(event, fn)` and `emit(event, *args)`. `emit` returns `True` if any listener ran. A `once` listener must run only one time, even if it is removed during `emit`.

```python
em.on("greet", greet); em.emit("greet", "Ada")   # hello Ada
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from collections import defaultdict  # auto-creating lists
from typing import Any, Callable  # type hints


class EventEmitter:
    def __init__(self) -> None:
        self._listeners: dict[str, list[Callable[..., Any]]] = defaultdict(list)  # Step 1: event -> callbacks

    def on(self, event: str, fn: Callable[..., Any]) -> "EventEmitter":
        self._listeners[event].append(fn)  # Step 2: register
        return self  # allow chaining: em.on(...).on(...)

    def off(self, event: str, fn: Callable[..., Any]) -> None:
        if fn in self._listeners.get(event, []):  # only if registered
            self._listeners[event].remove(fn)  # Step 3: unregister

    def once(self, event: str, fn: Callable[..., Any]) -> None:
        def wrapper(*args: Any, **kwargs: Any) -> Any:  # Step 4: self-removing wrapper
            self.off(event, wrapper)  # remove first
            return fn(*args, **kwargs)  # then run original
        self.on(event, wrapper)  # register the wrapper

    def emit(self, event: str, *args: Any, **kwargs: Any) -> bool:
        listeners = list(self._listeners.get(event, []))  # Step 5: COPY so removals are safe
        for fn in listeners:
            fn(*args, **kwargs)  # call each listener
        return bool(listeners)  # True if anyone listened


# ============================================
# TEST CASES
# ============================================
em = EventEmitter()  # create emitter


def greet(name: str) -> None:  # normal listener
    print(f"hello {name}")  # output


em.on("greet", greet)  # permanent listener
em.once("greet", lambda n: print(f"first time only: {n}"))  # one-shot listener
print(em.emit("greet", "Ada"))  # Expected: hello Ada / first time only: Ada / True
print(em.emit("greet", "Bob"))  # Expected: hello Bob / True
em.off("greet", greet)  # remove listener
print(em.emit("greet", "Cy"))  # Expected: False
print(em.emit("nothing"))  # Expected: False
```

A dict of lists maps each event to its callbacks. `emit` iterates over a **copy**, so `once` wrappers can remove themselves without skipping other listeners.
हिंदी: emit में list की copy पर loop करते हैं, ताकि बीच में हटाने से कोई listener skip न हो।

## [Q097. Implement Pub/Sub](../../py-practice/02-implement-build/097-implement-pub-sub.md)

**Q.**

Implement a `PubSub` class: `subscribe(topic, handler)` returns an **unsubscribe function**, and `publish(topic, message)` delivers the message to all current subscribers and returns how many received it. Publishers and subscribers must not know each other.

```python
unsub = bus.subscribe("news", handler)
bus.publish("news", "hello")   # handler called
unsub()                        # stop receiving
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from collections import defaultdict  # auto-creating dicts
from typing import Any, Callable  # type hints


class PubSub:
    def __init__(self) -> None:
        self._topics: dict[str, dict[int, Callable[[Any], None]]] = defaultdict(dict)  # Step 1: topic -> {id: handler}
        self._next_id = 0  # Step 2: unique id counter

    def subscribe(self, topic: str, handler: Callable[[Any], None]) -> Callable[[], None]:
        sub_id = self._next_id  # Step 3: allocate id
        self._next_id += 1  # bump counter
        self._topics[topic][sub_id] = handler  # store handler

        def unsubscribe() -> None:  # Step 4: closure remembers topic + id
            self._topics[topic].pop(sub_id, None)  # safe even if called twice
        return unsubscribe  # hand it back to the subscriber

    def publish(self, topic: str, message: Any) -> int:
        handlers = list(self._topics.get(topic, {}).values())  # Step 5: snapshot before calling
        for h in handlers:
            h(message)  # deliver
        return len(handlers)  # number of receivers


# ============================================
# TEST CASES
# ============================================
bus = PubSub()  # create bus
unsub_a = bus.subscribe("news", lambda m: print("A got", m))  # subscriber A
bus.subscribe("news", lambda m: print("B got", m))  # subscriber B
bus.subscribe("sport", lambda m: print("C got", m))  # different topic
print(bus.publish("news", "hello"))  # Expected: A got hello / B got hello / 2
unsub_a()  # A unsubscribes
print(bus.publish("news", "again"))  # Expected: B got again / 1
print(bus.publish("weather", "rain"))  # Expected: 0
unsub_a()  # calling twice is harmless
```

Topics map to `{id: handler}`, so each subscription is independent and removable in O(1). Returning an `unsubscribe` closure avoids having to pass the handler around.
हिंदी: हर subscription का अपना id है, इसलिए unsubscribe सुरक्षित और तेज़ है।

## [Q098. Implement Observable](../../py-practice/02-implement-build/098-implement-observable.md)

**Q.**

Implement a minimal RxJS-style `Observable`: `Observable(subscribe_fn)` where `subscribe_fn(next, error, complete)` pushes values. Provide `.subscribe(next, error, complete)` returning a subscription with `.unsubscribe()`, plus `.map()` and `.filter()` operators. After `error`/`complete`/unsubscribe, no more values may be delivered.

```python
from_iterable([1,2,3,4,5]).filter(odd).map(x10).subscribe(print)   # 10, 30, 50
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Any, Callable, Generic, TypeVar  # typing helpers

T = TypeVar("T")  # value type


class Subscription:
    def __init__(self, unsubscribe: Callable[[], None]) -> None:
        self._unsubscribe = unsubscribe  # store teardown
    def unsubscribe(self) -> None:
        self._unsubscribe()  # run teardown


class Observable(Generic[T]):
    def __init__(self, subscribe_fn) -> None:
        self._subscribe_fn = subscribe_fn  # Step 1: describes HOW to produce values (lazy)

    def subscribe(self, next_fn: Callable[[T], None],
                  error_fn: Callable[[Exception], None] = lambda e: None,
                  complete_fn: Callable[[], None] = lambda: None) -> Subscription:
        closed = False  # Step 2: once True, nothing more is delivered

        def next_(v: T) -> None:
            if not closed:  # ignore values after close
                next_fn(v)

        def error_(e: Exception) -> None:
            nonlocal closed
            if not closed:
                closed = True  # error ends the stream
                error_fn(e)

        def complete_() -> None:
            nonlocal closed
            if not closed:
                closed = True  # complete ends the stream
                complete_fn()

        teardown = self._subscribe_fn(next_, error_, complete_)  # Step 3: START producing now

        def unsub() -> None:
            nonlocal closed
            closed = True  # stop delivering
            if teardown:
                teardown()  # release resources
        return Subscription(unsub)  # Step 4: handle for the caller

    def map(self, fn: Callable[[T], Any]) -> "Observable[Any]":
        return Observable(lambda n, e, c: self.subscribe(lambda v: n(fn(v)), e, c).unsubscribe)  # Step 5: new Observable

    def filter(self, pred: Callable[[T], bool]) -> "Observable[T]":
        return Observable(lambda n, e, c: self.subscribe(lambda v: n(v) if pred(v) else None, e, c).unsubscribe)


def from_iterable(items) -> Observable:  # helper source
    def sub(next_, error, complete):
        for x in items:
            next_(x)  # push each value
        complete()  # then finish
        return None  # nothing to tear down
    return Observable(sub)


# ============================================
# TEST CASES
# ============================================
obs = from_iterable([1, 2, 3, 4, 5]).filter(lambda x: x % 2 == 1).map(lambda x: x * 10)
obs.subscribe(lambda v: print("value", v), complete_fn=lambda: print("done"))
# Expected: value 10 / value 30 / value 50 / done

def boom(next_, error, complete):  # source that errors
    next_(1); error(ValueError("bad")); next_(2); complete()  # 2 and complete must be ignored


Observable(boom).subscribe(print, lambda e: print("error:", e), lambda: print("complete"))
# Expected: 1 / error: bad   (no 2, no complete)
```

Nothing runs until `subscribe`, which calls `subscribe_fn` with guarded callbacks. The `closed` flag enforces the Rx contract: no values after error, complete or unsubscribe.
हिंदी: closed flag गारंटी देता है कि error/complete/unsubscribe के बाद कोई value नहीं आएगी।

## [Q099. Implement LRU Cache](../../py-practice/02-implement-build/099-implement-lru-cache.md)

**Q.**

Implement `LRUCache(capacity)` with `get(key)` and `put(key, value)`, both in O(1).
When the cache is full, `put` must evict the **least recently used** key. `get` on a missing key returns `-1`.

```python
cache = LRUCache(2)
cache.put(1, 1); cache.put(2, 2)
cache.get(1)      # 1
cache.put(3, 3)   # evicts key 2
cache.get(2)      # -1
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from collections import OrderedDict  # dict that remembers order + has move_to_end

class LRUCache:  # LRU cache with fixed capacity
    def __init__(self, capacity: int) -> None:  # constructor
        self.capacity = capacity  # Step 1: max number of items allowed
        self.data: OrderedDict[int, int] = OrderedDict()  # order = oldest -> newest

    def get(self, key: int) -> int:  # read a value
        if key not in self.data:  # Step 2: missing key
            return -1  # sentinel for a cache miss
        self.data.move_to_end(key)  # mark as most recently used
        return self.data[key]  # return the stored value

    def put(self, key: int, value: int) -> None:  # write a value
        if key in self.data:  # Step 3: key already exists
            self.data.move_to_end(key)  # refresh its recency
        self.data[key] = value  # insert or update the value
        if len(self.data) > self.capacity:  # Step 4: over capacity?
            self.data.popitem(last=False)  # evict the least recently used (front)

# ============================================
# TEST CASES
# ============================================
cache = LRUCache(2)  # capacity 2
cache.put(1, 1)  # cache: {1}
cache.put(2, 2)  # cache: {1, 2}
print(cache.get(1))  # Expected: 1
cache.put(3, 3)  # evicts key 2 (1 was just used)
print(cache.get(2))  # Expected: -1
cache.put(4, 4)  # evicts key 1
print(cache.get(1))  # Expected: -1
print(cache.get(3))  # Expected: 3
print(cache.get(4))  # Expected: 4
print(list(cache.data))  # Expected: [3, 4]  (oldest -> newest)
```

`OrderedDict` is a hash map plus a doubly linked list internally, so lookup, `move_to_end` and `popitem(last=False)` are all O(1). The front of the order is always the LRU key.
हिंदी: OrderedDict में hash map और linked list दोनों हैं, इसलिए सब कुछ O(1) में होता है।

## [Q100. Implement Stack](../../py-practice/02-implement-build/100-implement-stack.md)

**Q.**

Implement a `Stack` class (LIFO) with `push`, `pop`, `peek`, `is_empty` and `len()`.
`pop`/`peek` on an empty stack should raise `IndexError` with a clear message.

```python
s = Stack()
s.push(1); s.push(2)
s.pop()   # 2  (last in, first out)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Generic, TypeVar  # for a typed generic container

T = TypeVar("T")  # element type

class Stack(Generic[T]):  # LIFO stack
    def __init__(self) -> None:  # constructor
        self._items: list[T] = []  # Step 1: list end = top of stack

    def push(self, item: T) -> None:  # add to the top
        self._items.append(item)  # Step 2: O(1) amortized

    def pop(self) -> T:  # remove + return the top
        if not self._items:  # Step 3: empty check
            raise IndexError("pop from empty stack")  # clear error message
        return self._items.pop()  # O(1)

    def peek(self) -> T:  # look at top without removing
        if not self._items:  # empty check
            raise IndexError("peek from empty stack")  # clear error
        return self._items[-1]  # last element is the top

    def is_empty(self) -> bool:  # emptiness test
        return not self._items  # True when no items

    def __len__(self) -> int:  # makes len(stack) work
        return len(self._items)  # size of the list

    def __repr__(self) -> str:  # debug-friendly output
        return f"Stack({self._items})"  # show contents bottom -> top

# ============================================
# TEST CASES
# ============================================
s: Stack[int] = Stack()  # new empty stack
s.push(1); s.push(2); s.push(3)  # push three values
print(s)  # Expected: Stack([1, 2, 3])
print(s.pop())  # Expected: 3
print(s.peek())  # Expected: 2
print(len(s))  # Expected: 2
print(s.is_empty())  # Expected: False
s.pop(); s.pop()  # empty it
print(s.is_empty())  # Expected: True
try:  # popping an empty stack
    s.pop()  # should raise
except IndexError as e:  # catch it
    print(e)  # Expected: pop from empty stack
```

`list.append` and `list.pop()` both work on the end, so push and pop are O(1) amortized. Guarding with an explicit check gives a friendlier error than the raw list message.
हिंदी: list का end पर append/pop तेज़ है, इसलिए list ही stack के लिए सही है।

## [Q101. Implement Queue](../../py-practice/02-implement-build/101-implement-queue.md)

**Q.**

Implement a `Queue` class (FIFO) with `enqueue`, `dequeue`, `peek`, `is_empty` and `len()`, where both `enqueue` and `dequeue` are O(1).

```python
q = Queue()
q.enqueue("a"); q.enqueue("b")
q.dequeue()   # "a"  (first in, first out)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from collections import deque  # O(1) operations at both ends
from typing import Generic, TypeVar  # typed generic container

T = TypeVar("T")  # element type

class Queue(Generic[T]):  # FIFO queue
    def __init__(self) -> None:  # constructor
        self._items: deque[T] = deque()  # Step 1: deque as backing store

    def enqueue(self, item: T) -> None:  # add to the back
        self._items.append(item)  # Step 2: O(1)

    def dequeue(self) -> T:  # remove from the front
        if not self._items:  # Step 3: empty check
            raise IndexError("dequeue from empty queue")  # clear error
        return self._items.popleft()  # O(1) (list.pop(0) would be O(n))

    def peek(self) -> T:  # front item without removing
        if not self._items:  # empty check
            raise IndexError("peek from empty queue")  # clear error
        return self._items[0]  # index 0 is the front

    def is_empty(self) -> bool:  # emptiness test
        return not self._items  # True when empty

    def __len__(self) -> int:  # len(queue)
        return len(self._items)  # number of items

    def __repr__(self) -> str:  # debug output
        return f"Queue({list(self._items)})"  # front -> back

# ============================================
# TEST CASES
# ============================================
q: Queue[str] = Queue()  # new empty queue
q.enqueue("a"); q.enqueue("b"); q.enqueue("c")  # add three
print(q)  # Expected: Queue(['a', 'b', 'c'])
print(q.dequeue())  # Expected: a
print(q.peek())  # Expected: b
print(len(q))  # Expected: 2
print(q.is_empty())  # Expected: False
q.dequeue(); q.dequeue()  # drain it
try:  # dequeue from empty
    q.dequeue()  # should raise
except IndexError as e:  # catch
    print(e)  # Expected: dequeue from empty queue
```

`deque` is a doubly linked block list: `append` and `popleft` are O(1). A list shifts every element on `pop(0)`, making each dequeue O(n).
हिंदी: deque दोनों सिरों पर O(1) है, list का pop(0) सारे elements खिसकाता है।

## [Q102. Implement Linked List](../../py-practice/02-implement-build/102-implement-linked-list.md)

**Q.**

Implement a singly `LinkedList` with `append`, `prepend`, `delete(value)`, `reverse()`, iteration, `len()` and a readable `repr`.

```python
ll = LinkedList()
ll.append(1); ll.append(2); ll.prepend(0)
print(ll)   # 0 -> 1 -> 2 -> None
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from __future__ import annotations  # allow Node | None forward references
from typing import Iterator  # for __iter__ type hint

class Node:  # one list node
    def __init__(self, value: int, next: Node | None = None) -> None:
        self.value = value  # Step 1: data stored in the node
        self.next = next  # pointer to the next node (or None)

class LinkedList:  # singly linked list
    def __init__(self) -> None:
        self.head: Node | None = None  # first node
        self.size = 0  # number of nodes

    def append(self, value: int) -> None:  # add at tail, O(n)
        node = Node(value)  # new node
        if self.head is None:  # empty list
            self.head = node  # node becomes head
        else:
            cur = self.head  # start at head
            while cur.next:  # walk to the last node
                cur = cur.next  # advance
            cur.next = node  # attach at the end
        self.size += 1  # update count

    def prepend(self, value: int) -> None:  # add at head, O(1)
        self.head = Node(value, self.head)  # new node points to old head
        self.size += 1  # update count

    def delete(self, value: int) -> bool:  # remove first match
        dummy = Node(0, self.head)  # Step 2: dummy node removes head special case
        prev, cur = dummy, self.head  # track previous + current
        while cur:  # scan the list
            if cur.value == value:  # found it
                prev.next = cur.next  # unlink the node
                self.head = dummy.next  # refresh head (it may have changed)
                self.size -= 1  # update count
                return True  # deleted
            prev, cur = cur, cur.next  # advance both pointers
        return False  # value not present

    def reverse(self) -> None:  # reverse in place, O(n)
        prev: Node | None = None  # reversed part starts empty
        cur = self.head  # start at head
        while cur:  # visit each node
            cur.next, prev, cur = prev, cur, cur.next  # flip pointer, move forward
        self.head = prev  # old tail is the new head

    def __iter__(self) -> Iterator[int]:  # iterate over values
        cur = self.head  # start at head
        while cur:  # until the end
            yield cur.value  # produce value
            cur = cur.next  # advance

    def __len__(self) -> int:  # len(ll)
        return self.size  # stored count

    def __repr__(self) -> str:  # readable output
        return " -> ".join(map(str, self)) + " -> None"  # 0 -> 1 -> None

# ============================================
# TEST CASES
# ============================================
ll = LinkedList()  # empty list
ll.append(1); ll.append(2); ll.append(3); ll.prepend(0)  # build list
print(ll)  # Expected: 0 -> 1 -> 2 -> 3 -> None
print(ll.delete(2), ll.delete(99))  # Expected: True False
print(ll)  # Expected: 0 -> 1 -> 3 -> None
ll.reverse()  # reverse in place
print(ll)  # Expected: 3 -> 1 -> 0 -> None
print(len(ll), list(ll))  # Expected: 3 [3, 1, 0]
ll.delete(3)  # delete the head node
print(ll)  # Expected: 1 -> 0 -> None
```

Every operation just rewires `next` pointers. The dummy node in `delete` makes removing the head the same as removing any other node; the tuple assignment in `reverse` flips one pointer per step.
हिंदी: सब कुछ `next` pointers बदलने का खेल है — dummy node से head delete भी आसान हो जाता है।

## [Q103. Implement Binary Search](../../py-practice/02-implement-build/103-implement-binary-search.md)

**Q.**

Write `binary_search(arr, target)` for a **sorted** list. Return the index of `target`, or `-1` if absent. Time must be O(log n).

```python
binary_search([1, 3, 5, 7, 9, 11], 7)   # 3
binary_search([1, 3, 5, 7, 9, 11], 4)   # -1
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
def binary_search(arr: list[int], target: int) -> int:  # iterative version
    lo, hi = 0, len(arr) - 1  # Step 1: inclusive search bounds
    while lo <= hi:  # Step 2: loop while range is non-empty (<= matters!)
        mid = lo + (hi - lo) // 2  # middle index (overflow-safe habit)
        if arr[mid] == target:  # found it
            return mid  # return the index
        if arr[mid] < target:  # target is in the right half
            lo = mid + 1  # drop left half including mid
        else:  # target is in the left half
            hi = mid - 1  # drop right half including mid
    return -1  # Step 3: range empty -> not found

# ============================================
# TEST CASES
# ============================================
print(binary_search([1, 3, 5, 7, 9, 11], 7))  # Expected: 3
print(binary_search([1, 3, 5, 7, 9, 11], 1))  # Expected: 0
print(binary_search([1, 3, 5, 7, 9, 11], 11))  # Expected: 5
print(binary_search([1, 3, 5, 7, 9, 11], 4))  # Expected: -1
print(binary_search([], 4))  # Expected: -1
print(binary_search([5], 5))  # Expected: 0
```

Each iteration halves `[lo, hi]`, so at most log2(n) steps. `mid +/- 1` guarantees progress because `mid` was already checked.
हिंदी: हर step में range आधी होती है, और mid +/- 1 से loop कभी अटकता नहीं।

## [Q104. Implement Bubble Sort](../../py-practice/02-implement-build/104-implement-bubble-sort.md)

**Q.**

Implement `bubble_sort(arr)` that returns a new sorted list (ascending) without mutating the input. Add the early-exit optimization for already-sorted input.

```python
bubble_sort([5, 2, 9, 1, 5, 6])   # [1, 2, 5, 5, 6, 9]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
def bubble_sort(arr: list[int]) -> list[int]:  # returns a sorted copy
    a = arr[:]  # Step 1: copy so the input is not mutated
    n = len(a)  # number of elements
    for i in range(n - 1):  # Step 2: at most n-1 passes
        swapped = False  # track whether this pass changed anything
        for j in range(n - 1 - i):  # last i items are already in place
            if a[j] > a[j + 1]:  # neighbours out of order?
                a[j], a[j + 1] = a[j + 1], a[j]  # swap with tuple assignment
                swapped = True  # remember we swapped
        if not swapped:  # Step 3: no swaps -> already sorted
            break  # early exit
    return a  # sorted copy

# ============================================
# TEST CASES
# ============================================
print(bubble_sort([5, 2, 9, 1, 5, 6]))  # Expected: [1, 2, 5, 5, 6, 9]
print(bubble_sort([]))  # Expected: []
print(bubble_sort([1]))  # Expected: [1]
print(bubble_sort([3, 2, 1]))  # Expected: [1, 2, 3]
print(bubble_sort([1, 2, 3]))  # Expected: [1, 2, 3]  (one pass, early exit)
orig = [3, 1, 2]  # original list
bubble_sort(orig)  # sort a copy
print(orig)  # Expected: [3, 1, 2]  (unchanged)
```

Each pass fixes the largest unsorted item at the end, so the inner range shrinks by one. The `swapped` flag stops early when a full pass makes no swaps.
हिंदी: हर pass में एक बड़ा element अपनी जगह पहुँचता है, और swap न हो तो loop जल्दी रुक जाता है।

## [Q105. Implement Quick Sort](../../py-practice/02-implement-build/105-implement-quick-sort.md)

**Q.**

Implement `quick_sort(arr)` returning a new sorted list. Handle duplicates correctly and explain average vs worst-case complexity.

```python
quick_sort([3, 6, 8, 10, 1, 2, 1])   # [1, 1, 2, 3, 6, 8, 10]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
def quick_sort(arr: list[int]) -> list[int]:  # returns a new sorted list
    if len(arr) <= 1:  # Step 1: base case (0 or 1 item is sorted)
        return arr[:]  # return a copy
    pivot = arr[len(arr) // 2]  # Step 2: middle element as pivot (good on sorted input)
    less = [x for x in arr if x < pivot]  # everything smaller than pivot
    equal = [x for x in arr if x == pivot]  # all copies of pivot (handles duplicates)
    greater = [x for x in arr if x > pivot]  # everything larger than pivot
    return quick_sort(less) + equal + quick_sort(greater)  # Step 3: sort sides, concatenate

# ============================================
# TEST CASES
# ============================================
import random  # for a random stress test
print(quick_sort([3, 6, 8, 10, 1, 2, 1]))  # Expected: [1, 1, 2, 3, 6, 8, 10]
print(quick_sort([]))  # Expected: []
print(quick_sort([5]))  # Expected: [5]
print(quick_sort([2, 2, 2]))  # Expected: [2, 2, 2]
print(quick_sort([5, 4, 3, 2, 1]))  # Expected: [1, 2, 3, 4, 5]
data = random.sample(range(1000), 200)  # 200 random unique numbers
print(quick_sort(data) == sorted(data))  # Expected: True
```

After partitioning, every item in `less` is smaller than every item in `greater`, so sorted(less) + equal + sorted(greater) is fully sorted. The `equal` bucket guarantees progress even with many duplicates.
हिंदी: partition के बाद बायाँ हिस्सा हमेशा छोटा और दायाँ बड़ा होता है, इसलिए जोड़ने पर list sorted बनती है।

## [Q106. Implement Merge Sort](../../py-practice/02-implement-build/106-implement-merge-sort.md)

**Q.**

Implement `merge_sort(arr)` returning a new sorted list. It must be stable and run in O(n log n) in all cases.

```python
merge_sort([38, 27, 43, 3, 9, 82, 10])   # [3, 9, 10, 27, 38, 43, 82]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
def merge_sort(arr: list[int]) -> list[int]:  # returns a new sorted list
    if len(arr) <= 1:  # Step 1: base case
        return arr[:]  # already sorted
    mid = len(arr) // 2  # Step 2: split point
    left = merge_sort(arr[:mid])  # sort left half
    right = merge_sort(arr[mid:])  # sort right half
    return merge(left, right)  # Step 3: combine

def merge(left: list[int], right: list[int]) -> list[int]:  # merge two sorted lists
    out: list[int] = []  # result list
    i = j = 0  # one pointer per list
    while i < len(left) and j < len(right):  # both have items
        if left[i] <= right[j]:  # <= keeps equal items in original order (stable)
            out.append(left[i]); i += 1  # take from left
        else:
            out.append(right[j]); j += 1  # take from right
    out.extend(left[i:])  # leftovers from left (if any)
    out.extend(right[j:])  # leftovers from right (if any)
    return out  # merged sorted list

# ============================================
# TEST CASES
# ============================================
import random  # for a stress test
print(merge_sort([38, 27, 43, 3, 9, 82, 10]))  # Expected: [3, 9, 10, 27, 38, 43, 82]
print(merge_sort([]))  # Expected: []
print(merge_sort([1]))  # Expected: [1]
print(merge_sort([2, 1]))  # Expected: [1, 2]
print(merge_sort([5, 5, 1, 1]))  # Expected: [1, 1, 5, 5]
d = random.sample(range(1000), 300)  # random data
print(merge_sort(d) == sorted(d))  # Expected: True
```

Merging two sorted lists needs only one linear pass, and halving gives log n levels, so total O(n log n). Using `<=` takes the left item first on ties, which preserves stability.
हिंदी: दो sorted lists को एक pass में merge कर सकते हैं, और log n levels होते हैं।

## [Q107. Implement map()](../../py-practice/02-implement-build/107-implement-map.md)

**Q.**

Implement your own `my_map(fn, iterable)` that behaves like built-in `map`: it must be **lazy** (return an iterator, not a list). Bonus: support multiple iterables.

```python
list(my_map(lambda x: x * 2, [1, 2, 3]))   # [2, 4, 6]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Callable, Iterable, Iterator, TypeVar  # type hints

T = TypeVar("T")  # input item type
R = TypeVar("R")  # output item type

def my_map(fn: Callable[[T], R], iterable: Iterable[T]) -> Iterator[R]:  # lazy map
    for item in iterable:  # Step 1: walk the input one item at a time
        yield fn(item)  # Step 2: apply fn and yield (generator => lazy)

# ============================================
# TEST CASES
# ============================================
print(list(my_map(lambda x: x * 2, [1, 2, 3])))  # Expected: [2, 4, 6]
print(list(my_map(str.upper, "abc")))  # Expected: ['A', 'B', 'C']
m = my_map(abs, [-1, -2])  # create the iterator (nothing computed yet)
print(type(m).__name__)  # Expected: generator
print(next(m), next(m))  # Expected: 1 2
try:  # asking for a third item
    next(m)  # nothing left
except StopIteration:  # generator is exhausted
    print("exhausted")  # Expected: exhausted
print(list(my_map(lambda x: x, [])))  # Expected: []

# Multiple iterables (stops at the shortest, like the built-in)
def my_map_multi(fn, *iterables):  # n-ary version
    for args in zip(*iterables):  # zip stops at the shortest input
        yield fn(*args)  # call fn with one item from each

print(list(my_map_multi(lambda a, b: a + b, [1, 2, 3], [10, 20])))  # Expected: [11, 22]
print(list(map(lambda a, b: a + b, [1, 2, 3], [10, 20])))  # Expected: [11, 22]  (built-in, same)
```

A generator runs only when asked for the next value, so work is deferred and memory stays O(1). It also works on infinite iterables.
हिंदी: generator तभी चलता है जब next माँगा जाए, इसलिए memory कम लगती है और infinite input भी चलता है।

## [Q108. Implement filter()](../../py-practice/02-implement-build/108-implement-filter.md)

**Q.**

Implement `my_filter(fn, iterable)` like the built-in `filter`: lazy, keeps items for which `fn(item)` is truthy, and when `fn` is `None` it keeps truthy items.

```python
list(my_filter(lambda x: x % 2 == 0, range(10)))   # [0, 2, 4, 6, 8]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Callable, Iterable, Iterator, TypeVar  # type hints

T = TypeVar("T")  # item type

def my_filter(fn: Callable[[T], object] | None, iterable: Iterable[T]) -> Iterator[T]:  # lazy filter
    for item in iterable:  # Step 1: walk the input
        if (item if fn is None else fn(item)):  # Step 2: truthiness of item or fn(item)
            yield item  # Step 3: yield the ORIGINAL item (not fn's result)

# ============================================
# TEST CASES
# ============================================
print(list(my_filter(lambda x: x % 2 == 0, range(10))))  # Expected: [0, 2, 4, 6, 8]
print(list(my_filter(None, [0, 1, "", "a", None, [], [0]])))  # Expected: [1, 'a', [0]]
print(list(my_filter(str.isalpha, "a1b2")))  # Expected: ['a', 'b']
print(list(my_filter(lambda x: True, [])))  # Expected: []
print(list(filter(None, [0, 1, "", "a"])))  # Expected: [1, 'a']  (built-in, same)
print([x for x in range(10) if x % 2 == 0])  # Expected: [0, 2, 4, 6, 8]  (comprehension equivalent)
print(list(my_filter(lambda x: x > 0, (n for n in [-1, 2, -3, 4]))))  # Expected: [2, 4]  (works on generators)
```

`if` tests truthiness, exactly like the built-in. We yield the original item, so the predicate's return value is only used to decide, never to transform.
हिंदी: `if` truthiness देखता है, और हम predicate का result नहीं बल्कि original item yield करते हैं।

## [Q109. Implement reduce()](../../py-practice/02-implement-build/109-implement-reduce.md)

**Q.**

Implement `my_reduce(fn, iterable, initial=<missing>)` like `functools.reduce`. With no initial value, the first item seeds the accumulator; an empty iterable with no initial raises `TypeError`. An initial value of `0`/`None` must still be respected.

```python
my_reduce(lambda a, b: a + b, [1, 2, 3, 4])      # 10
my_reduce(lambda a, b: a + b, [1, 2, 3, 4], 10)  # 20
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
_MISSING = object()  # Step 1: unique sentinel (cannot clash with any real value)

def my_reduce(fn, iterable, initial=_MISSING):  # fold iterable into one value
    it = iter(iterable)  # Step 2: iterator so we can pull the first item manually
    if initial is _MISSING:  # no initial value supplied
        try:
            acc = next(it)  # first item becomes the accumulator
        except StopIteration:  # empty iterable and no initial
            raise TypeError("reduce() of empty iterable with no initial value") from None  # same error as stdlib
    else:
        acc = initial  # use the given initial (even if it is 0 or None)
    for item in it:  # Step 3: fold the remaining items
        acc = fn(acc, item)  # combine accumulator with next item
    return acc  # final folded value

# ============================================
# TEST CASES
# ============================================
print(my_reduce(lambda a, b: a + b, [1, 2, 3, 4]))  # Expected: 10
print(my_reduce(lambda a, b: a + b, [1, 2, 3, 4], 10))  # Expected: 20
print(my_reduce(lambda a, b: a * b, range(1, 6)))  # Expected: 120
print(my_reduce(max, [3, 9, 2]))  # Expected: 9
print(my_reduce(lambda a, b: a + b, [], 0))  # Expected: 0
print(my_reduce(lambda a, b: a + b, [7]))  # Expected: 7  (single item, fn never called)
try:  # empty and no initial
    my_reduce(lambda a, b: a + b, [])  # should raise
except TypeError as e:
    print(e)  # Expected: reduce() of empty iterable with no initial value
print(my_reduce(lambda acc, w: {**acc, w: acc.get(w, 0) + 1}, "abca", {}))  # Expected: {'a': 2, 'b': 1, 'c': 1}
```

The accumulator starts from the initial value or the first item, then each item is folded in. `is _MISSING` (not truthiness) correctly accepts `0`, `None` and `[]` as real initial values.
हिंदी: sentinel से पता चलता है कि user ने initial दिया या नहीं — 0 और None भी valid initial हैं।

## [Q110. Implement zip()](../../py-practice/02-implement-build/110-implement-zip.md)

**Q.**

Implement `my_zip(*iterables)` that lazily yields tuples pairing items by position and stops at the shortest input. It must work with any iterable (including generators), not only lists.

```python
list(my_zip([1, 2, 3], "ab"))   # [(1, 'a'), (2, 'b')]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Any, Iterable, Iterator  # type hints

def my_zip(*iterables: Iterable[Any]) -> Iterator[tuple]:  # lazy zip
    iterators = [iter(it) for it in iterables]  # Step 1: make each input an iterator
    if not iterators:  # zip() with no arguments yields nothing
        return  # end generator immediately
    while True:  # Step 2: loop until the shortest input ends
        row = []  # items for the current tuple
        for it in iterators:  # take one item from each iterator
            try:
                row.append(next(it))  # pull the next item
            except StopIteration:  # this input is exhausted
                return  # stop the whole zip
        yield tuple(row)  # Step 3: emit one tuple

# ============================================
# TEST CASES
# ============================================
print(list(my_zip([1, 2, 3], "ab")))  # Expected: [(1, 'a'), (2, 'b')]
print(list(my_zip([1, 2], "ab", (True, False))))  # Expected: [(1, 'a', True), (2, 'b', False)]
print(list(my_zip()))  # Expected: []
print(list(my_zip([1, 2, 3])))  # Expected: [(1,), (2,), (3,)]
print(list(my_zip([], [1])))  # Expected: []
print(dict(my_zip("abc", range(3))))  # Expected: {'a': 0, 'b': 1, 'c': 2}
print(list(zip([1, 2, 3], "ab")))  # Expected: [(1, 'a'), (2, 'b')]  (built-in, same)
try:  # Python 3.10+: strict=True raises on unequal lengths
    list(zip([1, 2, 3], "ab", strict=True))  # built-in only (our version has no strict)
except ValueError as e:
    print(e)  # Expected: zip() argument 2 is shorter than argument 1
```

Using `iter()` first makes it work for generators and files too (no indexing or `len`). The first exhausted iterator ends the loop, giving "shortest wins" behaviour.
हिंदी: iter() से generators पर भी चलता है, और पहला खत्म हुआ iterator पूरा zip रोक देता है।

## [Q111. Implement enumerate()](../../py-practice/02-implement-build/111-implement-enumerate.md)

**Q.**

Implement `my_enumerate(iterable, start=0)` that lazily yields `(index, item)` pairs. It must work on generators too, not only on lists.

```python
list(my_enumerate("abc"))            # [(0, 'a'), (1, 'b'), (2, 'c')]
list(my_enumerate(["x", "y"], 1))    # [(1, 'x'), (2, 'y')]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Iterable, Iterator, TypeVar  # type hints

T = TypeVar("T")  # item type

def my_enumerate(iterable: Iterable[T], start: int = 0) -> Iterator[tuple[int, T]]:  # lazy enumerate
    index = start  # Step 1: counter begins at `start`
    for item in iterable:  # Step 2: walk items one by one
        yield index, item  # Step 3: yield the (index, item) pair
        index += 1  # advance the counter

# ============================================
# TEST CASES
# ============================================
print(list(my_enumerate("abc")))  # Expected: [(0, 'a'), (1, 'b'), (2, 'c')]
print(list(my_enumerate(["x", "y"], start=1)))  # Expected: [(1, 'x'), (2, 'y')]
print(list(my_enumerate([])))  # Expected: []
print(dict(my_enumerate("ab", 10)))  # Expected: {10: 'a', 11: 'b'}
print(list(enumerate("abc")))  # Expected: [(0, 'a'), (1, 'b'), (2, 'c')]  (built-in, same)
for i, ch in my_enumerate("hi"):  # typical usage with unpacking
    print(i, ch)  # Expected: 0 h  then  1 i

def gen():  # generator has no len() or indexing
    yield "p"; yield "q"
print(list(my_enumerate(gen())))  # Expected: [(0, 'p'), (1, 'q')]
```

A generator keeps its local `index` between yields, so no list is ever built. Because it only uses `for`, it works with any iterable, including generators and files.
हिंदी: generator अपना index याद रखता है, इसलिए list बनाने की ज़रूरत नहीं और हर iterable चलता है।

## [Q112. Implement range()](../../py-practice/02-implement-build/112-implement-range.md)

**Q.**

Implement a `MyRange(*args)` class that behaves like `range`: supports `(stop)`, `(start, stop)`, `(start, stop, step)` including negative steps, `len()`, indexing, `in`, and can be iterated many times. `step == 0` must raise `ValueError`.

```python
list(MyRange(0, 10, 3))   # [0, 3, 6, 9]
list(MyRange(5, 0, -2))   # [5, 3, 1]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Iterator  # type hint

class MyRange:  # lazy sequence like range
    def __init__(self, *args: int) -> None:  # parse 1, 2 or 3 arguments
        if len(args) == 1:  # range(stop)
            self.start, self.stop, self.step = 0, args[0], 1  # defaults
        elif len(args) == 2:  # range(start, stop)
            self.start, self.stop, self.step = args[0], args[1], 1  # step defaults to 1
        elif len(args) == 3:  # range(start, stop, step)
            self.start, self.stop, self.step = args  # unpack all three
        else:  # anything else is invalid
            raise TypeError(f"range expected 1 to 3 arguments, got {len(args)}")  # same idea as stdlib
        if self.step == 0:  # step 0 would loop forever
            raise ValueError("range() arg 3 must not be zero")  # same message as stdlib

    def __iter__(self) -> Iterator[int]:  # fresh generator each time -> re-iterable
        cur = self.start  # start value
        while (cur < self.stop) if self.step > 0 else (cur > self.stop):  # direction depends on step sign
            yield cur  # produce value
            cur += self.step  # move by step

    def __len__(self) -> int:  # number of items, O(1)
        if self.step > 0:  # counting up
            return max(0, (self.stop - self.start + self.step - 1) // self.step)  # ceil division
        return max(0, (self.start - self.stop - self.step - 1) // -self.step)  # counting down

    def __getitem__(self, i: int) -> int:  # r[i] in O(1)
        n = len(self)  # size
        if i < 0:  # support negative index
            i += n  # wrap around
        if not 0 <= i < n:  # bounds check
            raise IndexError("range object index out of range")  # same as stdlib
        return self.start + i * self.step  # computed, not stored

    def __contains__(self, x: int) -> bool:  # `x in r` in O(1)
        if self.step > 0:  # ascending: start <= x < stop
            ok = self.start <= x < self.stop
        else:  # descending: stop < x <= start
            ok = self.stop < x <= self.start
        return ok and (x - self.start) % self.step == 0  # must land exactly on a step

# ============================================
# TEST CASES
# ============================================
print(list(MyRange(5)))  # Expected: [0, 1, 2, 3, 4]
print(list(MyRange(2, 6)))  # Expected: [2, 3, 4, 5]
print(list(MyRange(0, 10, 3)))  # Expected: [0, 3, 6, 9]
print(list(MyRange(5, 0, -2)))  # Expected: [5, 3, 1]
print(list(MyRange(3, 3)))  # Expected: []
print(len(MyRange(0, 10, 3)), len(MyRange(5, 0, -2)), len(MyRange(5, 1)))  # Expected: 4 3 0
print(MyRange(10)[3], MyRange(10)[-1])  # Expected: 3 9
print(7 in MyRange(1, 10, 3), 8 in MyRange(1, 10, 3))  # Expected: True False
try:  # zero step
    MyRange(1, 5, 0)  # should raise
except ValueError as e:
    print(e)  # Expected: range() arg 3 must not be zero
print(list(range(0, 10, 3)), len(range(5, 0, -2)))  # Expected: [0, 3, 6, 9] 3  (built-in, same)
r = MyRange(3)  # one object
print(list(r), list(r))  # Expected: [0, 1, 2] [0, 1, 2]  (re-iterable)
```

Only three integers are stored, so memory is O(1) and `len`, indexing and `in` are computed with arithmetic. `__iter__` creates a new generator per call, so the object can be looped over repeatedly (unlike a generator).
हिंदी: सिर्फ 3 numbers store होते हैं, बाकी सब गणित से निकलता है, और हर loop को नया generator मिलता है।

## [Q113. Implement sorted() with key](../../py-practice/02-implement-build/113-implement-sorted-with-key.md)

**Q.**

Implement `my_sorted(iterable, key=None, reverse=False)` that behaves like built-in `sorted()`: returns a NEW list, calls `key` once per element, and is **stable** (equal keys keep original order). Do not use `sorted()` / `list.sort()`.

```python
my_sorted(["banana", "kiwi", "apple", "fig", "cherry"], key=len)
# ['fig', 'kiwi', 'apple', 'banana', 'cherry']
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Any, Callable, Iterable            # type hints

def my_sorted(iterable: Iterable, key: Callable[[Any], Any] | None = None, reverse: bool = False) -> list:
    items = list(iterable)                        # Step 1: copy input, never mutate original
    keys = [key(x) if key else x for x in items]  # Step 2: call key() exactly once per element
    pairs = list(zip(keys, items))                # Step 3: decorate -> (key, value)

    def before(a: Any, b: Any) -> bool:           # should b jump ahead of a?
        return b > a if reverse else b < a        # strict comparison keeps sort stable

    def merge_sort(arr: list) -> list:            # Step 4: stable merge sort on pairs
        if len(arr) <= 1:                         # base case
            return arr                            # already sorted
        mid = len(arr) // 2                       # split point
        left, right = merge_sort(arr[:mid]), merge_sort(arr[mid:])  # sort halves
        out, i, j = [], 0, 0                      # merge state
        while i < len(left) and j < len(right):   # both halves have items
            if before(left[i][0], right[j][0]):   # right strictly earlier?
                out.append(right[j]); j += 1      # take right
            else:
                out.append(left[i]); i += 1       # ties go left -> stable
        return out + left[i:] + right[j:]         # append leftovers

    return [v for _, v in merge_sort(pairs)]      # Step 5: undecorate

# ============================================
# TEST CASES
# ============================================
words = ["banana", "kiwi", "apple", "fig", "cherry"]
people = [("Ann", 30), ("Bob", 25), ("Cy", 30)]
print(my_sorted([3, 1, 2]))                                      # Expected: [1, 2, 3]
print(my_sorted(words, key=len))                                 # Expected: ['fig', 'kiwi', 'apple', 'banana', 'cherry']
print(my_sorted(words, key=len, reverse=True))                   # Expected: ['banana', 'cherry', 'apple', 'kiwi', 'fig']
print(my_sorted("hello"))                                        # Expected: ['e', 'h', 'l', 'l', 'o']
print(my_sorted(people, key=lambda p: p[1]))                     # Expected: [('Bob', 25), ('Ann', 30), ('Cy', 30)]
print(my_sorted(people, key=lambda p: p[1], reverse=True))       # Expected: [('Ann', 30), ('Cy', 30), ('Bob', 25)]  (Ann before Cy: stable, same as sorted())
print(my_sorted([]))                                             # Expected: []
assert my_sorted(words, key=len) == sorted(words, key=len)       # matches built-in
```

Computing keys once (like CPython) avoids repeated key() calls, and merging with a strict `<` takes from the left on ties, so equal keys keep their input order. Sorting only the key means values never need to be comparable.
हिंदी: key सिर्फ एक बार निकलती है और tie पर left वाला पहले आता है, इसलिए sort stable रहता है।

## [Q114. Implement itertools.chain](../../py-practice/02-implement-build/114-implement-itertools-chain.md)

**Q.**

Implement `chain(*iterables)` that lazily yields every item of the first iterable, then the second, and so on. Also implement `chain_from_iterable(iterables)`.

```python
list(chain([1, 2], (3, 4), "ab"))   # [1, 2, 3, 4, 'a', 'b']
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Iterable, Iterator, TypeVar        # type hints
T = TypeVar("T")                                      # generic item type

def chain(*iterables: Iterable[T]) -> Iterator[T]:
    for it in iterables:          # Step 1: go through each iterable in order
        for item in it:           # Step 2: pull items lazily one by one
            yield item            # Step 3: hand item to the caller

def chain_from_iterable(iterables: Iterable[Iterable[T]]) -> Iterator[T]:
    for it in iterables:          # outer iterable may itself be lazy/infinite
        yield from it             # delegate to the inner iterable

# ============================================
# TEST CASES
# ============================================
print(list(chain([1, 2], (3, 4), "ab")))             # Expected: [1, 2, 3, 4, 'a', 'b']
print(list(chain()))                                 # Expected: []
print(list(chain_from_iterable([[1], [2, 3], []])))  # Expected: [1, 2, 3]
g = chain([1, 2], [3])                               # create generator
print(next(g), next(g), next(g))                     # Expected: 1 2 3
try:
    next(g)                                          # exhausted
except StopIteration:
    print("StopIteration")                           # Expected: StopIteration

def nums():
    print("producing")                               # side effect shows laziness
    yield 1
c = chain(nums())                                    # nothing runs yet
print("created, nothing printed yet")                # Expected: created, nothing printed yet
print(list(c))                                       # Expected: producing  then  [1]
import itertools                                     # compare with the real one
print(list(itertools.chain([1, 2], (3, 4), "ab")) == list(chain([1, 2], (3, 4), "ab")))  # Expected: True
```

`yield` turns the function into a generator, so each item is produced only when requested and no intermediate list is built. `chain_from_iterable` accepts a lazy outer iterable, so it even works with infinite streams.
हिंदी: `yield` से function generator बनता है, इसलिए memory में बड़ी list नहीं बनती।

## [Q115. Implement itertools.groupby](../../py-practice/02-implement-build/115-implement-itertools-groupby.md)

**Q.**

Implement `groupby(iterable, key=None)` that yields `(key, group)` for each run of **consecutive** items sharing the same key. (Unlike the real one, yours may return lists for groups.)

```python
[(k, list(g)) for k, g in groupby("AAABBA")]
# [('A', ['A','A','A']), ('B', ['B','B']), ('A', ['A'])]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from typing import Any, Callable, Iterable, Iterator   # type hints

_SENTINEL = object()                                  # unique "no key yet" marker

def groupby(iterable: Iterable, key: Callable[[Any], Any] | None = None) -> Iterator[tuple[Any, list]]:
    key = key or (lambda x: x)                        # Step 1: default key = identity
    current_key: Any = _SENTINEL                      # key of the group being built
    group: list = []                                  # items of current group
    for item in iterable:                             # Step 2: single pass over input
        k = key(item)                                 # compute key once
        if current_key is _SENTINEL or k != current_key:  # Step 3: key changed -> new group
            if group:                                 # emit the finished group
                yield current_key, group              # (key, items)
            current_key, group = k, []                # reset for the new group
        group.append(item)                            # Step 4: add item to current group
    if group:                                         # Step 5: emit the last group
        yield current_key, group                      # (key, items)

# ============================================
# TEST CASES
# ============================================
print([(k, g) for k, g in groupby("AAABBA")])
# Expected: [('A', ['A', 'A', 'A']), ('B', ['B', 'B']), ('A', ['A'])]
print([(k, len(g)) for k, g in groupby([1, 1, 2, 3, 3, 3])])     # Expected: [(1, 2), (2, 1), (3, 3)]
print([(k, g) for k, g in groupby(["apple", "avocado", "banana", "blueberry", "cherry"], key=lambda w: w[0])])
# Expected: [('a', ['apple', 'avocado']), ('b', ['banana', 'blueberry']), ('c', ['cherry'])]
print(list(groupby([])))                                         # Expected: []
import itertools                                                 # compare with the real one
data = [1, 1, 2, 3, 3, 3]
print([(k, list(g)) for k, g in itertools.groupby(data)] == list(groupby(data)))  # Expected: True
```

We only compare each item's key with the previous one, so it is O(n) with one pass. A sentinel (not `None`) marks "no group yet", because `None` can be a valid key.
हिंदी: हर item की key पिछली से compare होती है; बदलते ही नया group शुरू होता है।

## [Q116. Implement json.dumps (basic)](../../py-practice/02-implement-build/116-implement-json-dumps-basic.md)

**Q.**

Implement a basic `dumps(obj)` that serialises `None, bool, int, float, str, list/tuple, dict` to a JSON string (same output as `json.dumps` defaults). Raise `TypeError` for unsupported types.

```python
dumps({"name": "Ann", "ok": True, "x": None})
# '{"name": "Ann", "ok": true, "x": null}'
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import json                                            # only used to compare in tests
from typing import Any                                 # type hints

_ESCAPES = {'"': '\\"', "\\": "\\\\", "\n": "\\n", "\r": "\\r", "\t": "\\t"}  # chars needing escape

def _quote(s: str) -> str:
    out = []                                           # build escaped chars
    for ch in s:                                       # check each char
        if ch in _ESCAPES:                             # known escape
            out.append(_ESCAPES[ch])                   # use escape sequence
        elif ord(ch) < 0x20:                           # other control char
            out.append(f"\\u{ord(ch):04x}")            # \u00XX form
        elif ord(ch) > 126:                            # non-ASCII (ensure_ascii=True default)
            code = ord(ch)                             # code point
            if code > 0xFFFF:                          # needs a surrogate pair
                code -= 0x10000                        # shift
                out.append(f"\\u{0xD800 + (code >> 10):04x}\\u{0xDC00 + (code & 0x3FF):04x}")  # pair
            else:
                out.append(f"\\u{code:04x}")           # BMP char
        else:
            out.append(ch)                             # plain char
    return '"' + "".join(out) + '"'                    # wrap in quotes

def dumps(obj: Any) -> str:
    if obj is None:                                    # Step 1: None -> null
        return "null"
    if obj is True:                                    # Step 2: bool BEFORE int (bool is an int)
        return "true"
    if obj is False:
        return "false"
    if isinstance(obj, (int, float)):                  # Step 3: numbers
        if isinstance(obj, float) and (obj != obj or obj in (float("inf"), float("-inf"))):  # NaN/Inf
            raise ValueError("NaN/Infinity not allowed")  # strict JSON (real json allows by default)
        return repr(obj)                               # repr is round-trip safe
    if isinstance(obj, str):                           # Step 4: strings
        return _quote(obj)
    if isinstance(obj, (list, tuple)):                 # Step 5: arrays
        return "[" + ", ".join(dumps(x) for x in obj) + "]"
    if isinstance(obj, dict):                          # Step 6: objects
        items = []                                     # "key": value pairs
        for k, v in obj.items():                       # insertion order
            if not isinstance(k, str):                 # (real json coerces int keys to str)
                raise TypeError(f"keys must be str, got {type(k).__name__}")
            items.append(f"{_quote(k)}: {dumps(v)}")   # one pair
        return "{" + ", ".join(items) + "}"
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")  # unsupported

# ============================================
# TEST CASES
# ============================================
print(dumps({"name": "Ann", "age": 30, "tags": ["a", "b"], "ok": True, "x": None}))
# Expected: {"name": "Ann", "age": 30, "tags": ["a", "b"], "ok": true, "x": null}
print(dumps([1, 2.5, "hi\n\"q\"", [], {}]))     # Expected: [1, 2.5, "hi\n\"q\"", [], {}]
print(dumps("héllo 😀"))                        # Expected: "héllo 😀"
print(dumps(True), dumps(0), dumps(None), dumps((1, 2)))  # Expected: true 0 null [1, 2]
try:
    dumps({1, 2})                               # sets are not JSON
except TypeError as e:
    print("TypeError:", e)                      # Expected: TypeError: Object of type set is not JSON serializable
assert dumps({"a": [1, 2.5, None, True]}) == json.dumps({"a": [1, 2.5, None, True]})  # matches stdlib
```

Each branch handles one JSON type and containers recurse, so any nesting depth works. Strings are escaped per the JSON spec (quotes, backslash, control chars, non-ASCII as `\uXXXX`) just like the stdlib default.
हिंदी: हर type की अपनी branch है और list/dict अंदर recursion करते हैं।

## [Q117. Implement json.loads (basic)](../../py-practice/02-implement-build/117-implement-json-loads-basic.md)

**Q.**

Implement a basic `loads(text)` JSON parser (objects, arrays, strings with escapes, numbers, `true/false/null`) using recursive descent. Raise an error on invalid input.

```python
loads('{"a": [1, 2.5], "b": null}')   # {'a': [1, 2.5], 'b': None}
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import json                                             # only used to compare in tests
from typing import Any                                  # type hints

class JSONError(ValueError):                            # our parse error
    pass

class Parser:
    def __init__(self, text: str) -> None:
        self.s = text                                   # input text
        self.i = 0                                      # current position

    def ws(self) -> None:
        while self.i < len(self.s) and self.s[self.i] in " \t\n\r":  # skip whitespace
            self.i += 1

    def expect(self, lit: str) -> None:
        if not self.s.startswith(lit, self.i):          # literal must match here
            raise JSONError(f"Expected {lit!r} at {self.i}")
        self.i += len(lit)                              # consume it

    def value(self) -> Any:
        self.ws()                                       # ignore leading spaces
        if self.i >= len(self.s):                       # nothing left
            raise JSONError("Unexpected end")
        c = self.s[self.i]                              # look at next char
        if c == "{": return self.obj()                  # object
        if c == "[": return self.arr()                  # array
        if c == '"': return self.string()               # string
        if c == "t": self.expect("true"); return True   # literals
        if c == "f": self.expect("false"); return False
        if c == "n": self.expect("null"); return None
        return self.number()                            # otherwise a number

    def obj(self) -> dict:
        self.i += 1; result: dict = {}; self.ws()       # skip '{'
        if self.s[self.i:self.i + 1] == "}":            # empty object
            self.i += 1; return result
        while True:
            self.ws(); key = self.string(); self.ws()   # key must be a string
            self.expect(":")                            # colon separator
            result[key] = self.value()                  # parse value recursively
            self.ws()
            if self.s[self.i:self.i + 1] == ",":        # more pairs follow
                self.i += 1; continue
            self.expect("}"); return result             # end of object

    def arr(self) -> list:
        self.i += 1; result: list = []; self.ws()       # skip '['
        if self.s[self.i:self.i + 1] == "]":            # empty array
            self.i += 1; return result
        while True:
            result.append(self.value()); self.ws()      # parse element
            if self.s[self.i:self.i + 1] == ",":        # more elements follow
                self.i += 1; continue
            self.expect("]"); return result             # end of array

    def string(self) -> str:
        self.expect('"'); out: list[str] = []           # opening quote
        esc = {'"': '"', "\\": "\\", "/": "/", "b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t"}
        while self.i < len(self.s):
            c = self.s[self.i]; self.i += 1             # take char
            if c == '"':                                # closing quote
                return "".join(out)
            if c == "\\":                               # escape sequence
                n = self.s[self.i]; self.i += 1
                if n == "u":                            # \uXXXX
                    out.append(chr(int(self.s[self.i:self.i + 4], 16))); self.i += 4
                else:
                    out.append(esc[n])                  # simple escape
            else:
                out.append(c)                           # normal char
        raise JSONError("Unterminated string")

    def number(self) -> int | float:
        start = self.i
        while self.i < len(self.s) and self.s[self.i] in "+-0123456789.eE":  # number chars
            self.i += 1
        text = self.s[start:self.i]                     # slice the number
        if not text:
            raise JSONError(f"Unexpected char {self.s[start]!r} at {start}")
        return float(text) if any(ch in text for ch in ".eE") else int(text)  # int or float

def loads(text: str) -> Any:
    p = Parser(text)                                    # new parser
    result = p.value(); p.ws()                          # parse top-level value
    if p.i != len(text):                                # trailing garbage?
        raise JSONError(f"Extra data at {p.i}")
    return result

# ============================================
# TEST CASES
# ============================================
print(loads('{"a": [1, 2.5, -3e2], "b": {"c": null}, "d": "x\\ny \\u00e9"}'))
# Expected: {'a': [1, 2.5, -300.0], 'b': {'c': None}, 'd': 'x\ny é'}
print(loads("[]"), loads("{}"), loads(" true "), loads('"hi"'), loads("42"))  # Expected: [] {} True hi 42
for bad in ['{"a": }', "[1, 2", "tru", '{"a" 1}', "[1] x"]:
    try:
        loads(bad)                                      # invalid JSON
    except (JSONError, IndexError) as e:
        print(type(e).__name__, e)
# Expected (in order):
# JSONError Unexpected char '}' at 6
# JSONError Expected ']' at 5
# JSONError Expected 'true' at 0
# JSONError Expected ':' at 5
# JSONError Extra data at 4
assert loads('{"k": [1, {"z": false}]}') == json.loads('{"k": [1, {"z": false}]}')  # matches stdlib
```

Each grammar rule (value, object, array, string, number) is one method, and objects/arrays call `value()` recursively. The index only moves forward, so parsing is O(n). Simplified: no leading-zero or number-format validation.
हिंदी: हर JSON rule का अलग method है और nested structure recursion से parse होता है।

## [Q118. Implement immutable dict](../../py-practice/02-implement-build/118-implement-immutable-dict.md)

**Q.**

Implement `FrozenDict`: a read-only mapping that behaves like a dict for reading, rejects any modification, is hashable (usable as a dict key), and supports a `.set(k, v)` that returns a NEW FrozenDict.

```python
fd = FrozenDict(a=1, b=2)
fd["c"] = 3   # TypeError
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
from collections.abc import Mapping                     # read-only dict interface
from typing import Any, Iterator                        # type hints

class FrozenDict(Mapping):
    __slots__ = ("_data", "_hash")                      # no instance __dict__ -> fewer back doors

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        object.__setattr__(self, "_data", dict(*args, **kwargs))  # private copy of the data
        object.__setattr__(self, "_hash", None)         # lazy hash cache

    def __getitem__(self, key: Any) -> Any:
        return self._data[key]                          # read access

    def __iter__(self) -> Iterator:
        return iter(self._data)                         # iterate keys

    def __len__(self) -> int:
        return len(self._data)                          # size

    def __hash__(self) -> int:
        if self._hash is None:                          # compute once
            object.__setattr__(self, "_hash", hash(frozenset(self._data.items())))
        return self._hash                               # usable as dict key / set member

    def __setattr__(self, name: str, value: Any) -> None:
        raise AttributeError("FrozenDict is immutable") # block attribute writes

    def __repr__(self) -> str:
        return f"FrozenDict({self._data!r})"            # readable repr

    def set(self, key: Any, value: Any) -> "FrozenDict":
        return FrozenDict({**self._data, key: value})   # "modify" = return a new copy

# ============================================
# TEST CASES
# ============================================
fd = FrozenDict(a=1, b=2)
print(fd, fd["a"], len(fd), list(fd))     # Expected: FrozenDict({'a': 1, 'b': 2}) 1 2 ['a', 'b']
try:
    fd["c"] = 3                           # no __setitem__
except TypeError as e:
    print("TypeError:", e)                # Expected: TypeError: 'FrozenDict' object does not support item assignment
try:
    fd.x = 1                              # blocked by __setattr__
except AttributeError as e:
    print("AttributeError:", e)           # Expected: AttributeError: FrozenDict is immutable
print(fd.set("c", 3), fd)                 # Expected: FrozenDict({'a': 1, 'b': 2, 'c': 3}) FrozenDict({'a': 1, 'b': 2})
print(fd == {"a": 1, "b": 2})             # Expected: True  (Mapping provides __eq__)
print({fd: "works as key"}[FrozenDict(a=1, b=2)])   # Expected: works as key
print(hash(fd) == hash(FrozenDict(b=2, a=1)))       # Expected: True  (order-independent)
```

`Mapping` supplies `get`, `items`, `==` etc. from just `__getitem__/__iter__/__len__`, and with no `__setitem__` writes fail naturally. `frozenset(items)` gives an order-independent hash, equal dicts hash equally.
हिंदी: `Mapping` सिर्फ read methods देता है, इसलिए write अपने-आप fail होता है।

## [Q119. Implement a context manager class](../../py-practice/02-implement-build/119-implement-a-context-manager-class.md)

**Q.**

Write a `Timer` class usable with `with Timer("x") as t:` that prints on enter/exit, records `elapsed`, always runs cleanup (even on error), and suppresses only `ValueError`.

```python
with Timer("job") as t:
    do_work()
print(t.elapsed)
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
import time                                              # for perf_counter
from types import TracebackType                          # type hint

class Timer:
    def __init__(self, label: str) -> None:
        self.label = label                               # name for printing
        self.elapsed = 0.0                               # filled on exit

    def __enter__(self) -> "Timer":
        print(f"[{self.label}] enter")                   # Step 1: setup
        self._start = time.perf_counter()                # start clock
        return self                                      # value bound by 'as'

    def __exit__(self, exc_type: type[BaseException] | None, exc: BaseException | None,
                 tb: TracebackType | None) -> bool:
        self.elapsed = time.perf_counter() - self._start # Step 2: always runs, even on error
        print(f"[{self.label}] exit, exc={exc_type.__name__ if exc_type else None}")
        return exc_type is ValueError                    # Step 3: True = suppress ValueError only

# ============================================
# TEST CASES
# ============================================
with Timer("ok") as t:
    total = sum(range(1000))                             # normal body
    print("inside", total)
print("elapsed >= 0:", t.elapsed >= 0)
# Expected:
# [ok] enter
# inside 499500
# [ok] exit, exc=None
# elapsed >= 0: True

with Timer("suppressed"):
    raise ValueError("boom")                             # swallowed by __exit__
print("after suppressed")
# Expected: [suppressed] enter / [suppressed] exit, exc=ValueError / after suppressed

try:
    with Timer("propagates"):
        raise KeyError("k")                              # not suppressed
except KeyError as e:
    print("caught outside:", repr(e))
# Expected: [propagates] enter / [propagates] exit, exc=KeyError / caught outside: KeyError('k')
```

`with` calls `__enter__`, runs the body, then ALWAYS calls `__exit__` with the exception details (or `None, None, None`). A truthy return from `__exit__` swallows the exception; falsy lets it propagate.
हिंदी: `with` body के बाद हमेशा `__exit__` बुलाता है — error हो या न हो।

## [Q120. Implement an iterator class (Fibonacci)](../../py-practice/02-implement-build/120-implement-an-iterator-class-fibonacci.md)

**Q.**

Write a `Fibonacci(limit=None)` iterator class that yields Fibonacci numbers (0, 1, 1, 2, ...) using `__iter__` and `__next__`. With a limit it stops after that many items; without one it is infinite.

```python
list(Fibonacci(10))   # [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
```

**A.**

```python
# ============================================
# SOLUTION
# ============================================
class Fibonacci:
    def __init__(self, limit: int | None = None) -> None:
        self.limit = limit                               # Step 1: max count (None = infinite)
        self.a, self.b, self.count = 0, 1, 0             # state: F(n), F(n+1), items produced

    def __iter__(self) -> "Fibonacci":
        return self                                      # Step 2: iterator returns itself

    def __next__(self) -> int:
        if self.limit is not None and self.count >= self.limit:  # Step 3: finished?
            raise StopIteration                          # signal the end
        value = self.a                                   # current value
        self.a, self.b = self.b, self.a + self.b         # advance state
        self.count += 1                                  # track count
        return value                                     # give it out

# ============================================
# TEST CASES
# ============================================
import itertools                                         # for islice on the infinite version
print(list(Fibonacci(10)))                               # Expected: [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
print(list(Fibonacci(0)))                                # Expected: []
print(list(itertools.islice(Fibonacci(), 8)))            # Expected: [0, 1, 1, 2, 3, 5, 8, 13]
fib = Fibonacci(3)
print(next(fib), next(fib), next(fib))                   # Expected: 0 1 1
try:
    next(fib)                                            # exhausted
except StopIteration:
    print("StopIteration")                               # Expected: StopIteration
print(list(fib))                                         # Expected: []  (an iterator is single-use)
print(sum(Fibonacci(10)))                                # Expected: 88
```

`for`/`list()` call `iter(obj)` once, then `next()` until `StopIteration`. Because `__iter__` returns `self`, the object is a one-shot iterator — once exhausted it stays empty.
हिंदी: `for` loop बार-बार `__next__` बुलाता है जब तक `StopIteration` न आए।
