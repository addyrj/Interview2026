# Arrays Strings Q&A

## Important scenario Q&A

**Q. An array solution sorts in place but callers rely on input order. How do you handle the trade-off?**

**A.** Sort a copy or choose a counting or lookup approach. State extra space and test input preservation as well as output.

## [D001. Two Sum](../../../py-practice/13-dsa-problems/01-arrays-strings/D001-two-sum.md)

**Q.**

Given a list of integers `nums` and an integer `target`, return the indices of the two numbers that add up to `target`. Exactly one solution exists and you may not use the same element twice.

```
Input:  nums = [2, 7, 11, 15], target = 9
Output: [0, 1]   (because nums[0] + nums[1] == 9)
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — check every pair
# O(n^2) time, O(1) space
# ============================================
def two_sum_brute(nums: list[int], target: int) -> list[int]:
    n = len(nums)                                  # list length
    for i in range(n):                             # first index
        for j in range(i + 1, n):                  # second index after i (no reuse)
            if nums[i] + nums[j] == target:        # pair sums to target
                return [i, j]                      # found
    return []                                      # no pair (not expected per problem)

# ============================================
# APPROACH 2: One-pass hash map ✅ PREFERRED
# O(n) time, O(n) space
# ============================================
def two_sum(nums: list[int], target: int) -> list[int]:
    seen: dict[int, int] = {}                      # value -> index of earlier numbers
    for i, num in enumerate(nums):                 # walk with index
        need = target - num                        # partner required
        if need in seen:                           # partner already seen?
            return [seen[need], i]                 # earlier index first, then current
        seen[num] = i                              # store AFTER check (no self-reuse)
    return []                                      # no pair found

# ============================================
# TEST CASES
# ============================================
print(two_sum_brute([2, 7, 11, 15], 9))   # [0, 1]
print(two_sum([2, 7, 11, 15], 9))         # [0, 1]
print(two_sum([3, 2, 4], 6))              # [1, 2]
print(two_sum([3, 3], 6))                 # [0, 1]   (duplicates work)
print(two_sum([-1, -2, -3, -4, -5], -8))  # [2, 4]   (negatives work)
print(two_sum([1, 2], 10))                # []       (no pair)
```

```
Brute force: Time O(n^2) | Space O(1)
Hash map:    Time O(n)   | Space O(n)  ← preferred
```

## [D002. Best Time to Buy and Sell Stock](../../../py-practice/13-dsa-problems/01-arrays-strings/D002-best-time-to-buy-and-sell-stock.md)

**Q.**

`prices[i]` is the stock price on day `i`. Choose one day to buy and a LATER day to sell to maximise profit. Return the max profit, or 0 if no profit is possible.

```
Input:  prices = [7, 1, 5, 3, 6, 4]
Output: 5   (buy at 1, sell at 6)
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — try every buy/sell pair
# O(n^2) time, O(1) space
# ============================================
def max_profit_brute(prices: list[int]) -> int:
    best = 0                                       # profit never below 0
    for i in range(len(prices)):                   # buy day
        for j in range(i + 1, len(prices)):        # sell day after buy
            best = max(best, prices[j] - prices[i])  # keep the larger profit
    return best                                    # final answer

# ============================================
# APPROACH 2: One pass, track min price ✅ PREFERRED
# O(n) time, O(1) space
# ============================================
def max_profit(prices: list[int]) -> int:
    min_price = float("inf")                       # cheapest price seen so far
    best = 0                                       # best profit so far
    for p in prices:                               # each day
        min_price = min(min_price, p)              # update cheapest buy day
        best = max(best, p - min_price)            # profit if sold today
    return best                                    # 0 if prices only fall

# ============================================
# TEST CASES
# ============================================
print(max_profit_brute([7, 1, 5, 3, 6, 4]))   # 5
print(max_profit([7, 1, 5, 3, 6, 4]))         # 5
print(max_profit([7, 6, 4, 3, 1]))            # 0  (falling prices)
print(max_profit([2]))                        # 0  (single day)
print(max_profit([]))                         # 0  (empty)
print(max_profit([1, 2, 3, 4, 5]))            # 4
```

```
Brute force: Time O(n^2) | Space O(1)
One pass:    Time O(n)   | Space O(1)  ← preferred
```

## [D003. Contains Duplicate](../../../py-practice/13-dsa-problems/01-arrays-strings/D003-contains-duplicate.md)

**Q.**

Given a list of integers `nums`, return `True` if any value appears at least twice, and `False` if all elements are distinct.

```
Input:  nums = [1, 2, 3, 1]
Output: True
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — compare every pair
# O(n^2) time, O(1) space
# ============================================
def contains_duplicate_brute(nums: list[int]) -> bool:
    for i in range(len(nums)):                     # first element
        for j in range(i + 1, len(nums)):          # every later element
            if nums[i] == nums[j]:                 # same value
                return True                        # duplicate found
    return False                                   # all distinct

# ============================================
# APPROACH 2: Sort, then check neighbours
# O(n log n) time, O(1) extra space if sorting in place
# ============================================
def contains_duplicate_sort(nums: list[int]) -> bool:
    s = sorted(nums)                               # sorted copy (keeps input intact)
    return any(a == b for a, b in zip(s, s[1:]))   # duplicates sit side by side

# ============================================
# APPROACH 3: Hash set, early exit ✅ PREFERRED
# O(n) time, O(n) space
# ============================================
def contains_duplicate(nums: list[int]) -> bool:
    seen: set[int] = set()                         # numbers seen so far
    for n in nums:                                 # scan once
        if n in seen:                              # O(1) membership
            return True                            # duplicate, stop early
        seen.add(n)                                # remember it
    return False                                   # no duplicate

# ============================================
# TEST CASES
# ============================================
print(contains_duplicate_brute([1, 2, 3, 1]))        # True
print(contains_duplicate_sort([1, 2, 3, 4]))         # False
print(contains_duplicate([1, 2, 3, 1]))              # True
print(contains_duplicate([1, 2, 3, 4]))              # False
print(contains_duplicate([]))                        # False
print(contains_duplicate([1, 1, 1, 3, 3, 4, 3, 2]))  # True
```

```
Brute force: Time O(n^2)     | Space O(1)
Sorting:     Time O(n log n) | Space O(n) here (sorted copy)
Hash set:    Time O(n)       | Space O(n)  ← preferred
```

## [D004. Product of Array Except Self](../../../py-practice/13-dsa-problems/01-arrays-strings/D004-product-of-array-except-self.md)

**Q.**

Given a list `nums`, return a list `answer` where `answer[i]` is the product of all elements of `nums` except `nums[i]`. Do it in O(n) WITHOUT using division.

```
Input:  nums = [1, 2, 3, 4]
Output: [24, 12, 8, 6]
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — multiply all others for each index
# O(n^2) time, O(1) extra space
# ============================================
def product_except_self_brute(nums: list[int]) -> list[int]:
    out: list[int] = []                            # result list
    for i in range(len(nums)):                     # for each index
        prod = 1                                   # running product
        for j in range(len(nums)):                 # all other elements
            if j != i:                             # skip itself
                prod *= nums[j]                    # multiply
        out.append(prod)                           # store
    return out                                     # result

# ============================================
# APPROACH 2: Prefix and suffix products ✅ PREFERRED
# O(n) time, O(1) extra space (output list not counted)
# ============================================
def product_except_self(nums: list[int]) -> list[int]:
    n = len(nums)                                  # length
    out = [1] * n                                  # out[i] will hold left product first
    left = 1                                       # product of elements left of i
    for i in range(n):                             # left-to-right pass
        out[i] = left                              # store product of everything left
        left *= nums[i]                            # include nums[i] for next index
    right = 1                                      # product of elements right of i
    for i in range(n - 1, -1, -1):                 # right-to-left pass
        out[i] *= right                            # multiply by everything right
        right *= nums[i]                           # include nums[i] for next index
    return out                                     # result

# ============================================
# TEST CASES
# ============================================
print(product_except_self_brute([1, 2, 3, 4]))     # [24, 12, 8, 6]
print(product_except_self([1, 2, 3, 4]))           # [24, 12, 8, 6]
print(product_except_self([-1, 1, 0, -3, 3]))      # [0, 0, 9, 0, 0]  (one zero)
print(product_except_self([0, 0, 2]))              # [0, 0, 0]        (two zeros)
print(product_except_self([5]))                    # [1]              (empty product)
print(product_except_self([2, 3]))                 # [3, 2]
```

```
Brute force: Time O(n^2) | Space O(1)
Prefix/suffix: Time O(n) | Space O(1) extra  ← preferred
```

## [D005. Maximum Subarray (Kadane)](../../../py-practice/13-dsa-problems/01-arrays-strings/D005-maximum-subarray-kadane.md)

**Q.**

Given an integer list `nums`, find the contiguous non-empty subarray with the largest sum and return that sum.

```
Input:  nums = [-2, 1, -3, 4, -1, 2, 1, -5, 4]
Output: 6   (subarray [4, -1, 2, 1])
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — every subarray sum
# O(n^2) time (running sum), O(1) space
# ============================================
def max_subarray_brute(nums: list[int]) -> int:
    best = nums[0]                                 # at least one element is required
    for i in range(len(nums)):                     # start index
        total = 0                                  # running sum from i
        for j in range(i, len(nums)):              # end index
            total += nums[j]                       # extend subarray
            best = max(best, total)                # track the maximum
    return best                                    # answer

# ============================================
# APPROACH 2: Kadane's algorithm ✅ PREFERRED
# O(n) time, O(1) space
# ============================================
def max_subarray(nums: list[int]) -> int:
    cur = best = nums[0]                           # best sum ending here / overall
    for x in nums[1:]:                             # remaining elements
        cur = max(x, cur + x)                      # extend or restart at x
        best = max(best, cur)                      # update global best
    return best                                    # answer

# ============================================
# TEST CASES
# ============================================
print(max_subarray_brute([-2, 1, -3, 4, -1, 2, 1, -5, 4]))  # 6
print(max_subarray([-2, 1, -3, 4, -1, 2, 1, -5, 4]))        # 6
print(max_subarray([1]))                                    # 1
print(max_subarray([5, 4, -1, 7, 8]))                       # 23
print(max_subarray([-3, -1, -2]))                           # -1  (all negative)
print(max_subarray([0, 0, 0]))                              # 0
```

```
Brute force: Time O(n^2) | Space O(1)
Kadane:      Time O(n)   | Space O(1)  ← preferred
```

## [D006. Merge Intervals](../../../py-practice/13-dsa-problems/01-arrays-strings/D006-merge-intervals.md)

**Q.**

Given a list of intervals `[start, end]`, merge all overlapping intervals and return the non-overlapping intervals that cover the same ranges.

```
Input:  intervals = [[1,3],[2,6],[8,10],[15,18]]
Output: [[1,6],[8,10],[15,18]]
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — repeatedly merge any overlapping pair
# O(n^2) per pass, may need several passes
# ============================================
def merge_brute(intervals: list[list[int]]) -> list[list[int]]:
    items = [list(i) for i in intervals]           # copy so input is not mutated
    merged = True                                  # loop until nothing merges
    while merged:                                  # another pass needed?
        merged = False                             # assume done
        for i in range(len(items)):                # first interval
            for j in range(i + 1, len(items)):     # second interval
                a, b = items[i], items[j]          # the pair
                if a[0] <= b[1] and b[0] <= a[1]:  # they overlap
                    items[i] = [min(a[0], b[0]), max(a[1], b[1])]  # union
                    items.pop(j)                   # remove the absorbed one
                    merged = True                  # run another pass
                    break                          # restart scan (list changed)
            if merged:                             # list changed
                break                              # restart outer loop
    return sorted(items)                           # sorted for stable output

# ============================================
# APPROACH 2: Sort + linear sweep ✅ PREFERRED
# O(n log n) time, O(n) space
# ============================================
def merge(intervals: list[list[int]]) -> list[list[int]]:
    out: list[list[int]] = []                      # merged result
    for start, end in sorted(intervals):           # sorted by start (then end)
        if out and start <= out[-1][1]:            # overlaps with last merged
            out[-1][1] = max(out[-1][1], end)      # extend its end
        else:                                      # gap -> new interval
            out.append([start, end])               # add new
    return out                                     # result

# ============================================
# TEST CASES
# ============================================
print(merge_brute([[1,3],[2,6],[8,10],[15,18]]))   # [[1, 6], [8, 10], [15, 18]]
print(merge([[1,3],[2,6],[8,10],[15,18]]))         # [[1, 6], [8, 10], [15, 18]]
print(merge([[1,4],[4,5]]))                        # [[1, 5]]   (touching merges)
print(merge([[1,4],[0,4]]))                        # [[0, 4]]   (unsorted input)
print(merge([[1,10],[2,3],[4,5]]))                 # [[1, 10]]  (contained)
print(merge([]))                                   # []
```

```
Brute force: Time O(n^2) or worse | Space O(n)
Sort+sweep:  Time O(n log n)      | Space O(n)  ← preferred
```

## [D007. Valid Anagram](../../../py-practice/13-dsa-problems/01-arrays-strings/D007-valid-anagram.md)

**Q.**

Given two strings `s` and `t`, return `True` if `t` is an anagram of `s` (same letters, same counts, any order), else `False`.

```
Input:  s = "anagram", t = "nagaram"
Output: True
```

**A.**

```python
from collections import Counter                    # frequency counter

# ============================================
# APPROACH 1: Brute force — remove each char of s from a copy of t
# O(n^2) time, O(n) space
# ============================================
def is_anagram_brute(s: str, t: str) -> bool:
    if len(s) != len(t):                           # different lengths can't match
        return False                               # quick exit
    rest = list(t)                                 # mutable copy of t
    for ch in s:                                   # each char of s
        if ch in rest:                             # still available in t?
            rest.remove(ch)                        # use it (O(n) removal)
        else:                                      # not available
            return False                           # not an anagram
    return not rest                                # everything consumed

# ============================================
# APPROACH 2: Sort both strings
# O(n log n) time, O(n) space
# ============================================
def is_anagram_sort(s: str, t: str) -> bool:
    return sorted(s) == sorted(t)                  # same letters in same order after sort

# ============================================
# APPROACH 3: Counter / frequency map ✅ PREFERRED
# O(n) time, O(k) space (k = alphabet size)
# ============================================
def is_anagram(s: str, t: str) -> bool:
    if len(s) != len(t):                           # lengths must match
        return False                               # early exit
    return Counter(s) == Counter(t)                # compare character counts

# ============================================
# TEST CASES
# ============================================
print(is_anagram_brute("anagram", "nagaram"))      # True
print(is_anagram_sort("rat", "car"))               # False
print(is_anagram("anagram", "nagaram"))            # True
print(is_anagram("rat", "car"))                    # False
print(is_anagram("", ""))                          # True
print(is_anagram("aab", "abb"))                    # False (same length, different counts)
print(is_anagram("ab", "abc"))                     # False (different length)
```

```
Brute force: Time O(n^2)     | Space O(n)
Sorting:     Time O(n log n) | Space O(n)
Counter:     Time O(n)       | Space O(1) for fixed alphabet (O(k) in general)  ← preferred
```

## [D008. Group Anagrams](../../../py-practice/13-dsa-problems/01-arrays-strings/D008-group-anagrams.md)

**Q.**

Given a list of strings, group the anagrams together. Groups and the order inside groups can be returned in any order.

```
Input:  strs = ["eat","tea","tan","ate","nat","bat"]
Output: [["eat","tea","ate"],["tan","nat"],["bat"]]
```

**A.**

```python
from collections import defaultdict                      # dict that auto-creates lists


# ============================================
# APPROACH 1: Brute force — compare every word with every group
# O(n^2 * k log k) time, O(n*k) space
# ============================================
def group_anagrams_brute(strs: list[str]) -> list[list[str]]:
    groups: list[list[str]] = []                         # result groups
    for word in strs:                                    # each word
        for g in groups:                                 # try existing groups
            if sorted(g[0]) == sorted(word):             # same letters as the group's first word?
                g.append(word)                           # join that group
                break                                    # stop searching
        else:                                            # no group matched
            groups.append([word])                        # start a new group
    return groups                                        # all groups


# ============================================
# APPROACH 2: Sorted word as key — O(n * k log k) time, O(n*k) space
# ============================================
def group_anagrams_sorted(strs: list[str]) -> list[list[str]]:
    buckets: dict[str, list[str]] = defaultdict(list)    # signature -> words
    for word in strs:                                    # each word
        buckets["".join(sorted(word))].append(word)      # sorted letters are the signature
    return list(buckets.values())                        # groups in first-seen order


# ============================================
# APPROACH 3: Count tuple as key ✅ PREFERRED (lowercase a-z)
# O(n * k) time, O(n*k) space
# ============================================
def group_anagrams(strs: list[str]) -> list[list[str]]:
    buckets: dict[tuple[int, ...], list[str]] = defaultdict(list)  # counts -> words
    for word in strs:                                    # each word
        counts = [0] * 26                                # one slot per letter
        for ch in word:                                  # count letters
            counts[ord(ch) - ord("a")] += 1              # a -> 0, b -> 1, ...
        buckets[tuple(counts)].append(word)              # lists are unhashable, tuples are fine
    return list(buckets.values())                        # groups


# ============================================
# TEST CASES
# ============================================
words = ["eat", "tea", "tan", "ate", "nat", "bat"]
print(group_anagrams_brute(words))                       # [['eat', 'tea', 'ate'], ['tan', 'nat'], ['bat']]
print(group_anagrams_sorted(words))                      # [['eat', 'tea', 'ate'], ['tan', 'nat'], ['bat']]
print(group_anagrams(words))                             # [['eat', 'tea', 'ate'], ['tan', 'nat'], ['bat']]
print(group_anagrams([""]))                              # [['']]
print(group_anagrams(["a"]))                             # [['a']]
print(group_anagrams([]))                                # []
```

```
Brute force: Time O(n^2 * k log k) | Space O(n*k)
Sorted key:  Time O(n * k log k)   | Space O(n*k)
Count key:   Time O(n * k)         | Space O(n*k)  ← preferred (k = max word length)
```

## [D009. Longest Common Prefix](../../../py-practice/13-dsa-problems/01-arrays-strings/D009-longest-common-prefix.md)

**Q.**

Return the longest common prefix string among an array of strings. If there is none, return `""`.

```
Input:  strs = ["flower","flow","flight"]
Output: "fl"
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — try every prefix length of the first word
# O(n * m^2) time (slicing + startswith), O(1) extra space
# ============================================
def lcp_brute(strs: list[str]) -> str:
    if not strs:                                         # no words at all
        return ""                                        # nothing in common
    best = ""                                            # longest valid prefix found
    for end in range(1, len(strs[0]) + 1):               # try lengths 1..len(first)
        cand = strs[0][:end]                             # candidate prefix
        if all(s.startswith(cand) for s in strs):        # does every word start with it?
            best = cand                                  # yes -> remember it
        else:                                            # first failure
            break                                        # longer ones will fail too
    return best                                          # answer


# ============================================
# APPROACH 2: Vertical scanning ✅ PREFERRED
# O(S) time (S = total chars), O(1) space
# ============================================
def longest_common_prefix(strs: list[str]) -> str:
    if not strs:                                         # empty input
        return ""                                        # nothing in common
    for i, ch in enumerate(strs[0]):                     # column i of the first word
        for s in strs[1:]:                               # compare with every other word
            if i == len(s) or s[i] != ch:                # word too short or mismatch
                return strs[0][:i]                       # prefix ends before column i
    return strs[0]                                       # first word is a prefix of all


# ============================================
# APPROACH 3: min/max trick — only compare lexicographic extremes
# O(S) time, O(1) space
# ============================================
def lcp_minmax(strs: list[str]) -> str:
    if not strs:                                         # empty input
        return ""                                        # nothing in common
    lo, hi = min(strs), max(strs)                        # smallest and largest alphabetically
    for i, (a, b) in enumerate(zip(lo, hi)):             # walk both together
        if a != b:                                       # first difference
            return lo[:i]                                # prefix before it
    return lo                                            # lo is a prefix of hi


# ============================================
# TEST CASES
# ============================================
print(lcp_brute(["flower", "flow", "flight"]))           # fl
print(longest_common_prefix(["flower", "flow", "flight"]))  # fl
print(lcp_minmax(["flower", "flow", "flight"]))          # fl
print(repr(longest_common_prefix(["dog", "racecar", "car"])))  # ''
print(longest_common_prefix(["a"]))                      # a
print(longest_common_prefix(["ab", "a"]))                # a
print(repr(longest_common_prefix([])))                   # ''
print(repr(longest_common_prefix(["", "abc"])))          # ''
```

```
Brute force:   Time O(n * m^2) | Space O(m)
Vertical scan: Time O(S)       | Space O(1)  ← preferred (S = sum of all lengths)
Min/Max trick: Time O(S)       | Space O(1)
```

## [D010. Rotate Array](../../../py-practice/13-dsa-problems/01-arrays-strings/D010-rotate-array.md)

**Q.**

Rotate an array to the right by `k` steps, **in place** (modify `nums`, return nothing). `k` may be larger than the length.

```
Input:  nums = [1,2,3,4,5,6,7], k = 3
Output: [5,6,7,1,2,3,4]
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — rotate one step at a time
# O(n * k) time, O(1) space
# ============================================
def rotate_brute(nums: list[int], k: int) -> None:
    n = len(nums)                                        # length
    if n == 0:                                           # nothing to rotate
        return                                           # done
    for _ in range(k % n):                               # repeat k (mod n) single steps
        last = nums.pop()                                # take the last item
        nums.insert(0, last)                             # put it in front (O(n))


# ============================================
# APPROACH 2: Extra array — place each item at (i + k) % n
# O(n) time, O(n) space
# ============================================
def rotate_extra(nums: list[int], k: int) -> None:
    n = len(nums)                                        # length
    if n == 0:                                           # empty list
        return                                           # nothing to do
    copy = nums[:]                                       # snapshot of original
    for i in range(n):                                   # each original index
        nums[(i + k) % n] = copy[i]                      # lands k places later (wraps around)


# ============================================
# APPROACH 3: Three reversals ✅ PREFERRED
# O(n) time, O(1) extra space
# ============================================
def _reverse(a: list[int], lo: int, hi: int) -> None:
    while lo < hi:                                       # until pointers meet
        a[lo], a[hi] = a[hi], a[lo]                      # swap ends
        lo += 1                                          # move left pointer in
        hi -= 1                                          # move right pointer in


def rotate(nums: list[int], k: int) -> None:
    n = len(nums)                                        # length
    if n == 0:                                           # empty list
        return                                           # nothing to do
    k %= n                                               # k can exceed n
    _reverse(nums, 0, n - 1)                             # [7,6,5,4,3,2,1]
    _reverse(nums, 0, k - 1)                             # [5,6,7,4,3,2,1]
    _reverse(nums, k, n - 1)                             # [5,6,7,1,2,3,4]


# ============================================
# TEST CASES
# ============================================
for fn in (rotate_brute, rotate_extra, rotate):          # same tests for every approach
    a = [1, 2, 3, 4, 5, 6, 7]                            # fresh input
    fn(a, 3)                                             # rotate right by 3
    print(fn.__name__, a)                                # [5, 6, 7, 1, 2, 3, 4]

b = [-1, -100, 3, 99]
rotate(b, 2)
print(b)                                                 # [3, 99, -1, -100]
c = [1, 2]
rotate(c, 5)                                             # k > n -> k % n == 1
print(c)                                                 # [2, 1]
d: list[int] = []
rotate(d, 3)
print(d)                                                 # []
e = [1, 2, 3]
rotate(e, 0)
print(e)                                                 # [1, 2, 3]
```

```
Brute force:     Time O(n*k) | Space O(1)
Extra array:     Time O(n)   | Space O(n)
Three reversals: Time O(n)   | Space O(1)  ← preferred
```

## [D011. Move Zeroes](../../../py-practice/13-dsa-problems/01-arrays-strings/D011-move-zeroes.md)

**Q.**

Move all `0`s in `nums` to the end while keeping the relative order of the non-zero elements. Do it in place.

```
Input:  nums = [0,1,0,3,12]
Output: [1,3,12,0,0]
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — extra list
# O(n) time, O(n) space (not in place)
# ============================================
def move_zeroes_extra(nums: list[int]) -> None:
    non_zero = [x for x in nums if x != 0]               # keep order of non-zeros
    zeros = [0] * (len(nums) - len(non_zero))            # as many zeros as were removed
    nums[:] = non_zero + zeros                           # overwrite the same list object


# ============================================
# APPROACH 2: Two pointers, overwrite then fill zeros
# O(n) time, O(1) space
# ============================================
def move_zeroes_fill(nums: list[int]) -> None:
    w = 0                                                # next slot for a non-zero value
    for x in nums:                                       # read pointer
        if x != 0:                                       # keep this value
            nums[w] = x                                  # write it forward
            w += 1                                       # advance write slot
    for i in range(w, len(nums)):                        # everything after w
        nums[i] = 0                                      # becomes zero


# ============================================
# APPROACH 3: Two pointers with swap ✅ PREFERRED (single pass, minimal writes when few zeros)
# O(n) time, O(1) space
# ============================================
def move_zeroes(nums: list[int]) -> None:
    w = 0                                                # boundary: nums[:w] are non-zeros
    for r in range(len(nums)):                           # read pointer
        if nums[r] != 0:                                 # found a non-zero
            nums[w], nums[r] = nums[r], nums[w]          # swap it into the boundary
            w += 1                                       # grow the non-zero region


# ============================================
# TEST CASES
# ============================================
for fn in (move_zeroes_extra, move_zeroes_fill, move_zeroes):  # every approach
    a = [0, 1, 0, 3, 12]                                 # fresh input
    fn(a)                                                # run it
    print(fn.__name__, a)                                # [1, 3, 12, 0, 0]

b = [0]
move_zeroes(b)
print(b)                                                 # [0]
c = [1, 2, 3]
move_zeroes(c)
print(c)                                                 # [1, 2, 3]
d = [0, 0, 1]
move_zeroes(d)
print(d)                                                 # [1, 0, 0]
e: list[int] = []
move_zeroes(e)
print(e)                                                 # []
```

```
Extra list:    Time O(n) | Space O(n)
Overwrite+fill:Time O(n) | Space O(1)
Swap pointers: Time O(n) | Space O(1)  ← preferred
```

## [D012. Spiral Matrix](../../../py-practice/13-dsa-problems/01-arrays-strings/D012-spiral-matrix.md)

**Q.**

Given an `m x n` matrix, return all elements in spiral order (clockwise, starting at the top-left).

```
Input:  matrix = [[1,2,3],[4,5,6],[7,8,9]]
Output: [1,2,3,6,9,8,7,4,5]
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — visited matrix + direction changes
# O(m*n) time, O(m*n) space
# ============================================
def spiral_visited(matrix: list[list[int]]) -> list[int]:
    if not matrix or not matrix[0]:                      # empty matrix
        return []                                        # nothing to walk
    m, n = len(matrix), len(matrix[0])                   # dimensions
    seen = [[False] * n for _ in range(m)]               # visited flags
    dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)]            # right, down, left, up
    r = c = d = 0                                        # position and direction index
    out: list[int] = []                                  # result
    for _ in range(m * n):                               # exactly m*n steps
        out.append(matrix[r][c])                         # take current cell
        seen[r][c] = True                                # mark it
        nr, nc = r + dirs[d][0], c + dirs[d][1]          # try to continue straight
        if not (0 <= nr < m and 0 <= nc < n) or seen[nr][nc]:  # wall or visited?
            d = (d + 1) % 4                              # turn clockwise
            nr, nc = r + dirs[d][0], c + dirs[d][1]      # step in the new direction
        r, c = nr, nc                                    # move
    return out                                           # spiral order


# ============================================
# APPROACH 2: Shrinking boundaries ✅ PREFERRED
# O(m*n) time, O(1) extra space (besides output)
# ============================================
def spiral_order(matrix: list[list[int]]) -> list[int]:
    if not matrix or not matrix[0]:                      # empty matrix
        return []                                        # nothing to walk
    top, bottom = 0, len(matrix) - 1                     # row boundaries
    left, right = 0, len(matrix[0]) - 1                  # column boundaries
    out: list[int] = []                                  # result
    while top <= bottom and left <= right:               # while a ring remains
        for c in range(left, right + 1):                 # top row, left -> right
            out.append(matrix[top][c])                   # take cell
        top += 1                                         # top row done
        for r in range(top, bottom + 1):                 # right column, top -> bottom
            out.append(matrix[r][right])                 # take cell
        right -= 1                                       # right column done
        if top <= bottom:                                # still a bottom row left?
            for c in range(right, left - 1, -1):         # bottom row, right -> left
                out.append(matrix[bottom][c])            # take cell
            bottom -= 1                                  # bottom row done
        if left <= right:                                # still a left column left?
            for r in range(bottom, top - 1, -1):         # left column, bottom -> top
                out.append(matrix[r][left])              # take cell
            left += 1                                    # left column done
    return out                                           # spiral order


# ============================================
# TEST CASES
# ============================================
m1 = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
m2 = [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]
print(spiral_visited(m1))                                # [1, 2, 3, 6, 9, 8, 7, 4, 5]
print(spiral_order(m1))                                  # [1, 2, 3, 6, 9, 8, 7, 4, 5]
print(spiral_order(m2))                                  # [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7]
print(spiral_visited(m2))                                # [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7]
print(spiral_order([[1, 2, 3]]))                         # [1, 2, 3]       (single row)
print(spiral_order([[1], [2], [3]]))                     # [1, 2, 3]       (single column)
print(spiral_order([[7]]))                               # [7]
print(spiral_order([]))                                  # []
```

```
Visited matrix: Time O(m*n) | Space O(m*n)
Boundaries:     Time O(m*n) | Space O(1) extra  ← preferred
```

## [D013. Set Matrix Zeroes](../../../py-practice/13-dsa-problems/01-arrays-strings/D013-set-matrix-zeroes.md)

**Q.**

Given an `m x n` matrix, if an element is `0`, set its entire row and column to `0`. Do it **in place**.

```
Input:  [[1,1,1],[1,0,1],[1,1,1]]
Output: [[1,0,1],[0,0,0],[1,0,1]]
```

**A.**

```python
from copy import deepcopy  # used only to reuse the same input in tests

# ============================================
# APPROACH 1: Brute force — extra row/col sets
# O(m*n) time, O(m+n) space
# ============================================
def set_zeroes_sets(matrix: list[list[int]]) -> None:
    rows: set[int] = set()  # rows that contain a zero
    cols: set[int] = set()  # columns that contain a zero
    for i, row in enumerate(matrix):  # scan every row
        for j, val in enumerate(row):  # scan every cell
            if val == 0:  # found a zero
                rows.add(i)  # remember its row
                cols.add(j)  # remember its column
    for i, row in enumerate(matrix):  # second pass: apply zeroes
        for j in range(len(row)):  # every column index
            if i in rows or j in cols:  # row or column was marked
                row[j] = 0  # zero the cell

# ============================================
# APPROACH 2: Optimal — first row/col as markers
# O(m*n) time, O(1) space ✅ PREFERRED
# ============================================
def set_zeroes(matrix: list[list[int]]) -> None:
    m, n = len(matrix), len(matrix[0])  # dimensions
    first_row_zero = any(matrix[0][j] == 0 for j in range(n))  # does row 0 need zeroing?
    first_col_zero = any(matrix[i][0] == 0 for i in range(m))  # does col 0 need zeroing?
    for i in range(1, m):  # skip row 0 and col 0 (they are the markers)
        for j in range(1, n):  # inner cells only
            if matrix[i][j] == 0:  # found a zero
                matrix[i][0] = 0  # mark its row in column 0
                matrix[0][j] = 0  # mark its column in row 0
    for i in range(1, m):  # apply markers to inner cells
        for j in range(1, n):  # inner cells only
            if matrix[i][0] == 0 or matrix[0][j] == 0:  # row or column marked
                matrix[i][j] = 0  # zero the cell
    if first_row_zero:  # handle first row last (it held markers)
        for j in range(n):  # whole first row
            matrix[0][j] = 0  # zero it
    if first_col_zero:  # handle first column last
        for i in range(m):  # whole first column
            matrix[i][0] = 0  # zero it

# ============================================
# TEST CASES
# ============================================
a = [[1, 1, 1], [1, 0, 1], [1, 1, 1]]  # classic example
b = [[0, 1, 2, 0], [3, 4, 5, 2], [1, 3, 1, 5]]  # zeroes in first row
c = [[1, 2], [0, 3]]  # zero in first column
for case in (a, b, c):  # run both approaches on each case
    x, y = deepcopy(case), deepcopy(case)  # independent copies
    set_zeroes_sets(x)  # brute force
    set_zeroes(y)  # optimal
    print(x == y)  # True
set_zeroes(a)  # mutate a in place
print(a)  # [[1, 0, 1], [0, 0, 0], [1, 0, 1]]
set_zeroes(b)  # mutate b in place
print(b)  # [[0, 0, 0, 0], [0, 4, 5, 0], [0, 3, 1, 0]]
set_zeroes(c)  # mutate c in place
print(c)  # [[0, 2], [0, 0]]
```

```
Sets approach: Time O(m*n) | Space O(m+n)
Marker approach: Time O(m*n) | Space O(1) ← preferred
```

## [D014. Trapping Rain Water](../../../py-practice/13-dsa-problems/01-arrays-strings/D014-trapping-rain-water.md)

**Q.**

Given `n` non-negative integers representing an elevation map (bar width 1), compute how much water it can trap after raining.

```
Input:  height = [0,1,0,2,1,0,1,3,2,1,2,1]
Output: 6
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — scan left and right for every bar
# O(n^2) time, O(1) space
# ============================================
def trap_brute(height: list[int]) -> int:
    total = 0  # accumulated water
    for i, h in enumerate(height):  # for every bar
        left_max = max(height[: i + 1])  # tallest bar from 0..i
        right_max = max(height[i:])  # tallest bar from i..end
        total += min(left_max, right_max) - h  # water above this bar
    return total  # total trapped water

# ============================================
# APPROACH 2: Prefix/suffix max arrays — O(n) time, O(n) space
# ============================================
def trap_prefix(height: list[int]) -> int:
    n = len(height)  # number of bars
    if n == 0:  # empty map traps nothing
        return 0  # nothing to compute
    left = [0] * n  # left[i] = tallest bar in 0..i
    right = [0] * n  # right[i] = tallest bar in i..n-1
    left[0] = height[0]  # base case
    for i in range(1, n):  # fill left to right
        left[i] = max(left[i - 1], height[i])  # running maximum
    right[-1] = height[-1]  # base case
    for i in range(n - 2, -1, -1):  # fill right to left
        right[i] = max(right[i + 1], height[i])  # running maximum
    return sum(min(left[i], right[i]) - height[i] for i in range(n))  # sum water per bar

# ============================================
# APPROACH 3: Two pointers — O(n) time, O(1) space ✅ PREFERRED
# ============================================
def trap(height: list[int]) -> int:
    l, r = 0, len(height) - 1  # pointers at both ends
    left_max = right_max = 0  # best wall seen from each side
    total = 0  # accumulated water
    while l < r:  # until pointers meet
        if height[l] < height[r]:  # left side is the limiting side
            left_max = max(left_max, height[l])  # update left wall
            total += left_max - height[l]  # water is bounded by left_max
            l += 1  # move left pointer inward
        else:  # right side is limiting (or equal)
            right_max = max(right_max, height[r])  # update right wall
            total += right_max - height[r]  # water is bounded by right_max
            r -= 1  # move right pointer inward
    return total  # total trapped water

# ============================================
# TEST CASES
# ============================================
print(trap_brute([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]))  # 6
print(trap_prefix([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]))  # 6
print(trap([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]))  # 6
print(trap([4, 2, 0, 3, 2, 5]))  # 9
print(trap([]))  # 0
print(trap([3]))  # 0
print(trap([1, 2, 3, 4]))  # 0
```

```
Brute force: Time O(n^2) | Space O(1)
Prefix max:  Time O(n)   | Space O(n)
Two pointers: Time O(n)  | Space O(1) ← preferred
```

## [D015. Longest Consecutive Sequence](../../../py-practice/13-dsa-problems/01-arrays-strings/D015-longest-consecutive-sequence.md)

**Q.**

Given an unsorted array of integers, return the length of the longest run of consecutive numbers (e.g. 3,4,5,6). Must run in O(n) time.

```
Input:  nums = [100, 4, 200, 1, 3, 2]
Output: 4          # 1, 2, 3, 4
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — sort, then scan runs
# O(n log n) time, O(n) space
# ============================================
def longest_consecutive_sort(nums: list[int]) -> int:
    if not nums:  # empty input
        return 0  # no sequence
    arr = sorted(set(nums))  # sort unique values
    best = cur = 1  # best run and current run length
    for i in range(1, len(arr)):  # compare each value with previous
        if arr[i] == arr[i - 1] + 1:  # consecutive
            cur += 1  # extend current run
        else:  # gap found
            cur = 1  # restart run
        best = max(best, cur)  # remember the longest
    return best  # longest run length

# ============================================
# APPROACH 2: Hash set, start only at run beginnings — O(n) time, O(n) space ✅ PREFERRED
# ============================================
def longest_consecutive(nums: list[int]) -> int:
    values = set(nums)  # O(1) membership checks, removes duplicates
    best = 0  # longest run found
    for n in values:  # iterate unique numbers
        if n - 1 not in values:  # n is the start of a run
            length = 1  # run contains n itself
            while n + length in values:  # keep walking upward
                length += 1  # extend run
            best = max(best, length)  # update answer
    return best  # longest run length

# ============================================
# TEST CASES
# ============================================
print(longest_consecutive_sort([100, 4, 200, 1, 3, 2]))  # 4
print(longest_consecutive([100, 4, 200, 1, 3, 2]))  # 4
print(longest_consecutive([0, 3, 7, 2, 5, 8, 4, 6, 0, 1]))  # 9
print(longest_consecutive([]))  # 0
print(longest_consecutive([5]))  # 1
print(longest_consecutive([1, 2, 0, 1]))  # 3
print(longest_consecutive([-1, -2, -3, 10]))  # 3
```

```
Sorting:  Time O(n log n) | Space O(n)
Hash set: Time O(n)       | Space O(n) ← preferred
```
