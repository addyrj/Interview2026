# Dynamic Programming Q&A

## Important scenario Q&A

**Q. A dynamic program overwrites states it still needs in the current iteration. What can fix it?**

**A.** Draw dependencies before compressing storage. Use a second row or correct traversal direction, then compare against a simple reference implementation.

## [D072. Climbing Stairs](../../../py-practice/13-dsa-problems/08-dynamic-programming/D072-climbing-stairs.md)

**Q.**

You climb a staircase of `n` steps, taking 1 or 2 steps at a time. In how many distinct ways can you reach the top?

```
Input:  n = 3   Output: 3   (1+1+1, 1+2, 2+1)
Input:  n = 5   Output: 8
```

**A.**

```python
from functools import lru_cache              # memoization decorator


# ============================================
# APPROACH 1: Brute force — plain recursion
# O(2^n) time, O(n) stack
# ============================================
def climb_brute(n: int) -> int:
    if n <= 2:                               # base: 1 step -> 1 way, 2 steps -> 2 ways
        return n                             # n itself
    return climb_brute(n - 1) + climb_brute(n - 2)   # last move was 1 step or 2 steps


# ============================================
# APPROACH 2: Bottom-up with two variables ✅ PREFERRED
# O(n) time, O(1) space
# ============================================
def climb_stairs(n: int) -> int:
    if n <= 2:                               # tiny cases
        return n                             # 1 -> 1, 2 -> 2
    prev, curr = 1, 2                        # ways(1), ways(2)
    for _ in range(3, n + 1):                # build up to n
        prev, curr = curr, prev + curr       # slide the window
    return curr                              # ways(n)


# ============================================
# TEST CASES
# ============================================
print(climb_brute(5))                        # Expected: 8
print(climb_stairs(1))                       # Expected: 1
print(climb_stairs(2))                       # Expected: 2
print(climb_stairs(3))                       # Expected: 3
print(climb_stairs(5))                       # Expected: 8
print(climb_stairs(45))                      # Expected: 1836311903
print(climb_stairs(100))                     # Expected: 573147844013817084101  (Python ints never overflow)
```

```
Brute force: Time O(2^n) | Space O(n)
Two vars:    Time O(n)   | Space O(1) ← preferred
```

## [D073. House Robber](../../../py-practice/13-dsa-problems/08-dynamic-programming/D073-house-robber.md)

**Q.**

Houses in a row hold `nums[i]` money. You cannot rob two adjacent houses. Return the maximum amount you can rob.

```
Input:  nums = [1,2,3,1]     Output: 4   (rob houses 0 and 2)
Input:  nums = [2,7,9,3,1]   Output: 12  (2 + 9 + 1)
```

**A.**

```python
from functools import lru_cache              # memoization decorator


# ============================================
# APPROACH 1: Brute force — recursion over take / skip
# O(2^n) time, O(n) stack
# ============================================
def rob_brute(nums: list[int]) -> int:
    def go(i: int) -> int:                   # best loot from houses i..end
        if i >= len(nums):                   # no houses left
            return 0                         # nothing to rob
        return max(go(i + 1), nums[i] + go(i + 2))   # skip i, or rob i and skip i+1

    return go(0)                             # start from the first house


# ============================================
# APPROACH 2: Two rolling variables ✅ PREFERRED
# O(n) time, O(1) space
# ============================================
def rob(nums: list[int]) -> int:
    take, skip = 0, 0                        # best if last house robbed / not robbed
    for x in nums:                           # each house
        take, skip = skip + x, max(take, skip)   # rob x (needs previous skipped) / skip x
    return max(take, skip)                   # best overall


# ============================================
# TEST CASES
# ============================================
print(rob_brute([2, 7, 9, 3, 1]))            # Expected: 12
print(rob([1, 2, 3, 1]))                     # Expected: 4
print(rob([2, 7, 9, 3, 1]))                  # Expected: 12
print(rob([5]))                              # Expected: 5
print(rob([]))                               # Expected: 0
print(rob([2, 1, 1, 2]))                     # Expected: 4  (greedy "take bigger" would give 3)
```

```
Brute force: Time O(2^n) | Space O(n)
Rolling:     Time O(n)   | Space O(1) ← preferred
```

## [D074. Coin Change](../../../py-practice/13-dsa-problems/08-dynamic-programming/D074-coin-change.md)

**Q.**

Given coin denominations and a target `amount`, return the fewest coins needed to make that amount (unlimited coins of each type), or `-1` if impossible.

```
Input:  coins = [1,2,5], amount = 11   Output: 3   (5+5+1)
Input:  coins = [2],     amount = 3    Output: -1
```

**A.**

```python
from functools import lru_cache              # memoization decorator


# ============================================
# APPROACH 1: Brute force — recursion trying every coin
# O(S^amount) time (S = number of coins), O(amount) stack
# ============================================
def coin_change_brute(coins: list[int], amount: int) -> int:
    def go(rem: int) -> int:                 # fewest coins for remaining amount, inf if impossible
        if rem == 0:                         # exact match
            return 0                         # no more coins needed
        if rem < 0:                          # overshoot
            return float("inf")              # invalid path
        return 1 + min((go(rem - c) for c in coins), default=float("inf"))   # use one coin, recurse

    res = go(amount)                         # solve
    return -1 if res == float("inf") else res   # translate impossible


# ============================================
# APPROACH 2: Bottom-up DP ✅ PREFERRED
# O(amount * S) time, O(amount) space
# ============================================
def coin_change(coins: list[int], amount: int) -> int:
    INF = amount + 1                         # larger than any real answer
    dp = [0] + [INF] * amount                # dp[0] = 0, others unreachable
    for a in range(1, amount + 1):           # every amount up to target
        for c in coins:                      # every coin
            if c <= a:                       # coin fits
                dp[a] = min(dp[a], dp[a - c] + 1)   # use coin c on top of best for a-c
    return dp[amount] if dp[amount] != INF else -1   # -1 if unreachable


# ============================================
# TEST CASES
# ============================================
print(coin_change_brute([1, 2, 5], 11))      # Expected: 3
print(coin_change([1, 2, 5], 11))            # Expected: 3
print(coin_change([2], 3))                   # Expected: -1
print(coin_change([1], 0))                   # Expected: 0
print(coin_change([186, 419, 83, 408], 6249))   # Expected: 20
print(coin_change([1, 3, 4], 6))             # Expected: 2  (3+3; greedy 4+1+1 = 3 coins)
```

```
Brute force: Time O(S^amount) | Space O(amount)
Bottom-up:   Time O(amount*S) | Space O(amount) ← preferred
```

## [D075. Longest Increasing Subsequence](../../../py-practice/13-dsa-problems/08-dynamic-programming/D075-longest-increasing-subsequence.md)

**Q.**

Given an integer array, return the length of the longest strictly increasing subsequence (elements keep their order but need not be contiguous).

```
Input:  nums = [10,9,2,5,3,7,101,18]   Output: 4   (e.g. 2,3,7,101)
Input:  nums = [0,1,0,3,2,3]           Output: 4
```

**A.**

```python
from bisect import bisect_left               # binary search for the insertion point


# ============================================
# APPROACH 1: Brute force — recursion: skip or take each element
# O(2^n) time, O(n) stack
# ============================================
def lis_brute(nums: list[int]) -> int:
    def go(i: int, prev: float) -> int:      # best length from index i given previous chosen value
        if i == len(nums):                   # end of array
            return 0                         # nothing more to add
        best = go(i + 1, prev)               # option 1: skip nums[i]
        if nums[i] > prev:                   # option 2: take it if it keeps strictly increasing
            best = max(best, 1 + go(i + 1, nums[i]))   # take nums[i]
        return best                          # better of the two

    return go(0, float("-inf"))              # nothing chosen yet


# ============================================
# APPROACH 2: O(n^2) DP (the standard stepping stone)
# O(n^2) time, O(n) space
# ============================================
def lis_dp(nums: list[int]) -> int:
    if not nums:                             # empty input
        return 0                             # no subsequence
    dp = [1] * len(nums)                     # every element alone has length 1
    for i in range(len(nums)):               # end index
        for j in range(i):                   # earlier index
            if nums[j] < nums[i]:            # can extend that subsequence
                dp[i] = max(dp[i], dp[j] + 1)   # best extension
    return max(dp)                           # best end anywhere


# ============================================
# APPROACH 3: Patience sorting with bisect ✅ PREFERRED
# O(n log n) time, O(n) space
# ============================================
def length_of_lis(nums: list[int]) -> int:
    tails: list[int] = []                    # tails[k] = smallest tail of an increasing subseq of length k+1
    for x in nums:                           # each number
        i = bisect_left(tails, x)            # first tail >= x (strict increase => bisect_left)
        if i == len(tails):                  # x is bigger than all tails
            tails.append(x)                  # LIS grows by one
        else:                                # x can improve an existing length
            tails[i] = x                     # smaller tail keeps more future options
    return len(tails)                        # tails length = LIS length (tails itself is NOT the LIS)


# ============================================
# TEST CASES
# ============================================
print(lis_brute([10, 9, 2, 5, 3, 7, 101, 18]))   # Expected: 4
print(lis_dp([10, 9, 2, 5, 3, 7, 101, 18]))      # Expected: 4
print(length_of_lis([10, 9, 2, 5, 3, 7, 101, 18]))   # Expected: 4
print(length_of_lis([0, 1, 0, 3, 2, 3]))     # Expected: 4
print(length_of_lis([7, 7, 7, 7]))           # Expected: 1  (strictly increasing)
print(length_of_lis([]))                     # Expected: 0
```

```
Brute force: Time O(2^n)    | Space O(n)
DP:          Time O(n^2)    | Space O(n)
Bisect:      Time O(n log n)| Space O(n) ← preferred
```

## [D076. Longest Common Subsequence](../../../py-practice/13-dsa-problems/08-dynamic-programming/D076-longest-common-subsequence.md)

**Q.**

Given two strings, return the length of their longest common subsequence (characters in order, not necessarily contiguous). Return 0 if none.

```
Input:  text1 = "abcde", text2 = "ace"   Output: 3   ("ace")
Input:  text1 = "abc",   text2 = "def"   Output: 0
```

**A.**

```python
from functools import lru_cache              # memoization decorator


# ============================================
# APPROACH 1: Brute force — plain recursion on suffixes
# O(2^(m+n)) time, O(m+n) stack
# ============================================
def lcs_brute(a: str, b: str) -> int:
    def go(i: int, j: int) -> int:           # LCS of a[i:] and b[j:]
        if i == len(a) or j == len(b):       # one string exhausted
            return 0                         # nothing common
        if a[i] == b[j]:                     # characters match
            return 1 + go(i + 1, j + 1)      # take it and move both
        return max(go(i + 1, j), go(i, j + 1))   # skip one char from either string

    return go(0, 0)                          # whole strings


# ============================================
# APPROACH 2: Bottom-up 2D table ✅ PREFERRED
# O(m*n) time, O(m*n) space
# ============================================
def longest_common_subsequence(a: str, b: str) -> int:
    m, n = len(a), len(b)                    # lengths
    dp = [[0] * (n + 1) for _ in range(m + 1)]   # padding row/col of zeros
    for i in range(1, m + 1):                # prefix length of a
        for j in range(1, n + 1):            # prefix length of b
            if a[i - 1] == b[j - 1]:         # last chars equal
                dp[i][j] = dp[i - 1][j - 1] + 1   # extend diagonal
            else:                            # chars differ
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])   # drop a char from a or b
    return dp[m][n]                          # answer in the corner


# ============================================
# TEST CASES
# ============================================
print(lcs_brute("abcde", "ace"))             # Expected: 3
print(longest_common_subsequence("abcde", "ace"))   # Expected: 3
print(longest_common_subsequence("abc", "abc"))     # Expected: 3
print(longest_common_subsequence("abc", "def"))     # Expected: 0
print(longest_common_subsequence("", "abc"))        # Expected: 0
print(longest_common_subsequence("AGGTAB", "GXTXAYB"))   # Expected: 4  ("GTAB")
```

```
Brute force: Time O(2^(m+n)) | Space O(m+n)
2D DP:       Time O(m*n)     | Space O(m*n) ← preferred (O(min(m,n)) with rolling rows)
```

## [D077. Edit Distance](../../../py-practice/13-dsa-problems/08-dynamic-programming/D077-edit-distance.md)

**Q.**

Given two words, return the minimum number of operations (insert, delete, replace one character) needed to convert `word1` into `word2`.

```
Input:  word1 = "horse", word2 = "ros"          Output: 3
Input:  word1 = "intention", word2 = "execution" Output: 5
```

**A.**

```python
from functools import lru_cache              # memoization decorator


# ============================================
# APPROACH 1: Brute force — recursion trying all three edits
# O(3^(m+n)) time, O(m+n) stack
# ============================================
def edit_brute(a: str, b: str) -> int:
    def go(i: int, j: int) -> int:           # edits to turn a[i:] into b[j:]
        if i == len(a):                      # a used up
            return len(b) - j                # insert the rest of b
        if j == len(b):                      # b used up
            return len(a) - i                # delete the rest of a
        if a[i] == b[j]:                     # equal chars
            return go(i + 1, j + 1)          # no edit needed
        return 1 + min(go(i, j + 1),         # insert b[j]
                       go(i + 1, j),         # delete a[i]
                       go(i + 1, j + 1))     # replace a[i] by b[j]

    return go(0, 0)                          # whole words


# ============================================
# APPROACH 2: Bottom-up DP table ✅ PREFERRED
# O(m*n) time, O(m*n) space
# ============================================
def min_distance(a: str, b: str) -> int:
    m, n = len(a), len(b)                    # lengths
    dp = [[0] * (n + 1) for _ in range(m + 1)]   # (m+1) x (n+1) table
    for i in range(m + 1):                   # converting a[:i] to empty string
        dp[i][0] = i                         # i deletions
    for j in range(n + 1):                   # converting empty string to b[:j]
        dp[0][j] = j                         # j insertions
    for i in range(1, m + 1):                # each prefix of a
        for j in range(1, n + 1):            # each prefix of b
            if a[i - 1] == b[j - 1]:         # last chars match
                dp[i][j] = dp[i - 1][j - 1]  # free
            else:                            # need one edit
                dp[i][j] = 1 + min(dp[i - 1][j],      # delete from a
                                   dp[i][j - 1],      # insert into a
                                   dp[i - 1][j - 1])  # replace
    return dp[m][n]                          # answer in the corner


# ============================================
# TEST CASES
# ============================================
print(edit_brute("horse", "ros"))            # Expected: 3
print(min_distance("horse", "ros"))          # Expected: 3
print(min_distance("intention", "execution"))   # Expected: 5
print(min_distance("", "abc"))               # Expected: 3
print(min_distance("abc", ""))               # Expected: 3
print(min_distance("same", "same"))          # Expected: 0
```

```
Brute force: Time O(3^(m+n)) | Space O(m+n)
2D DP:       Time O(m*n)     | Space O(m*n) ← preferred (O(n) with two rows)
```

## [D078. 0/1 Knapsack](../../../py-practice/13-dsa-problems/08-dynamic-programming/D078-0-1-knapsack.md)

**Q.**

Given `n` items with `weights[i]` and `values[i]` and a knapsack of capacity `W`, choose a subset (each item at most once) with total weight at most `W` and maximum total value. Return that maximum value.

```
Input:  weights = [1,3,4,5], values = [1,4,5,7], W = 7
Output: 9   (take weights 3 and 4 -> values 4 + 5)
```

**A.**

```python
from functools import lru_cache              # memoization decorator


# ============================================
# APPROACH 1: Brute force — recursion: take or skip every item
# O(2^n) time, O(n) stack
# ============================================
def knapsack_brute(weights: list[int], values: list[int], cap: int) -> int:
    def go(i: int, left: int) -> int:        # best value from items i.. with `left` capacity
        if i == len(weights):                # no items left
            return 0                         # no value
        best = go(i + 1, left)               # option 1: skip item i
        if weights[i] <= left:               # option 2: take it if it fits
            best = max(best, values[i] + go(i + 1, left - weights[i]))   # take item i
        return best                          # better option

    return go(0, cap)                        # start with all items and full capacity


# ============================================
# APPROACH 2: 1D DP, capacity iterated downwards ✅ PREFERRED
# O(n * W) time, O(W) space
# ============================================
def knapsack(weights: list[int], values: list[int], cap: int) -> int:
    dp = [0] * (cap + 1)                     # dp[w] = best value using capacity w
    for wt, val in zip(weights, values):     # each item once
        for w in range(cap, wt - 1, -1):     # DOWNWARD: dp[w - wt] still reflects "item not yet used"
            dp[w] = max(dp[w], dp[w - wt] + val)   # skip vs take
    return dp[cap]                           # best value within capacity


# ============================================
# TEST CASES
# ============================================
wts, vals = [1, 3, 4, 5], [1, 4, 5, 7]       # sample items
print(knapsack_brute(wts, vals, 7))          # Expected: 9
print(knapsack(wts, vals, 7))                # Expected: 9
print(knapsack(wts, vals, 0))                # Expected: 0
print(knapsack(wts, vals, 100))              # Expected: 17  (take everything)
print(knapsack([10], [100], 5))              # Expected: 0   (item too heavy)
print(knapsack([2, 3, 4], [3, 4, 5], 5))     # Expected: 7   (items 0 and 1)
```

```
Brute force: Time O(2^n)  | Space O(n)
1D DP:       Time O(n*W)  | Space O(W) ← preferred (pseudo-polynomial in W)
```

## [D079. Unique Paths](../../../py-practice/13-dsa-problems/08-dynamic-programming/D079-unique-paths.md)

**Q.**

A robot sits at the top-left of an `m x n` grid and can only move right or down. Count the unique paths to the bottom-right corner.

```
Input:  m = 3, n = 7
Output: 28
```

**A.**

```python
from functools import lru_cache  # memoization for the brute-force recursion
from math import comb            # binomial coefficient for the math solution


# ============================================
# APPROACH 1: Brute force recursion — O(2^(m+n)) time
# ============================================
def unique_paths_brute(m: int, n: int) -> int:
    if m == 1 or n == 1:  # single row/column -> only one path
        return 1  # base case
    return unique_paths_brute(m - 1, n) + unique_paths_brute(m, n - 1)  # came from above + from left


# ============================================
# APPROACH 2: 1D DP — O(m*n) time, O(n) space ✅ PREFERRED
# ============================================
def unique_paths(m: int, n: int) -> int:
    row = [1] * n  # first row: every cell has exactly 1 path
    for _ in range(1, m):  # process remaining rows
        for j in range(1, n):  # first column stays 1
            row[j] += row[j - 1]  # row[j] (above) + row[j-1] (left)
    return row[-1]  # bottom-right cell


# ============================================
# APPROACH 3: Math — O(min(m,n)) time, O(1) space
# Choose which (m-1) of the (m+n-2) moves are "down"
# ============================================
def unique_paths_math(m: int, n: int) -> int:
    return comb(m + n - 2, m - 1)  # C(total moves, down moves)


# Memoized top-down variant (same idea as brute force, but cached)
@lru_cache(maxsize=None)  # cache results so each (m, n) is computed once
def unique_paths_memo(m: int, n: int) -> int:
    if m == 1 or n == 1:  # base case
        return 1  # only one path along an edge
    return unique_paths_memo(m - 1, n) + unique_paths_memo(m, n - 1)  # sum of both sources


# ============================================
# TEST CASES
# ============================================
print(unique_paths_brute(3, 7))   # 28
print(unique_paths(3, 7))         # 28
print(unique_paths_math(3, 7))    # 28
print(unique_paths_memo(3, 7))    # 28
print(unique_paths(3, 2))         # 3
print(unique_paths(1, 1))         # 1
print(unique_paths(7, 3))         # 28
print(unique_paths(23, 12))       # 193536720
```

```
Brute force: Time O(2^(m+n)) | Space O(m+n) — recursion stack
1D DP:       Time O(m*n)     | Space O(n)   ← preferred
Math:        Time O(min(m,n))| Space O(1)
```

## [D080. Word Break](../../../py-practice/13-dsa-problems/08-dynamic-programming/D080-word-break.md)

**Q.**

Given a string `s` and a dictionary `wordDict`, return `True` if `s` can be split into a sequence of one or more dictionary words (words may be reused).

```
Input:  s = "leetcode", wordDict = ["leet", "code"]
Output: True
```

**A.**

```python
from functools import lru_cache  # cache for the top-down version


# ============================================
# APPROACH 1: Brute force recursion — O(2^n) time
# ============================================
def word_break_brute(s: str, word_dict: list[str]) -> bool:
    words = set(word_dict)  # O(1) membership checks

    def can(start: int) -> bool:
        if start == len(s):  # consumed the whole string
            return True  # success
        for end in range(start + 1, len(s) + 1):  # try every prefix from start
            if s[start:end] in words and can(end):  # prefix is a word and the rest works
                return True  # found a valid split
        return False  # no prefix leads to success

    return can(0)  # start from index 0


# ============================================
# APPROACH 2: Bottom-up DP — O(n * L) time, O(n) space ✅ PREFERRED
# L = longest word length (limits the inner loop)
# ============================================
def word_break(s: str, word_dict: list[str]) -> bool:
    words = set(word_dict)  # fast lookup
    max_len = max(map(len, words), default=0)  # longest word bounds the slice size
    dp = [False] * (len(s) + 1)  # dp[i]: s[:i] can be segmented
    dp[0] = True  # empty prefix is always valid
    for i in range(1, len(s) + 1):  # for each end position
        for j in range(max(0, i - max_len), i):  # only starts within max_len
            if dp[j] and s[j:i] in words:  # valid prefix + word in between
                dp[i] = True  # s[:i] is segmentable
                break  # no need to look further
    return dp[-1]  # can the whole string be segmented?


# ============================================
# APPROACH 3: Memoized recursion — O(n^2) time
# ============================================
def word_break_memo(s: str, word_dict: list[str]) -> bool:
    words = frozenset(word_dict)  # immutable set

    @lru_cache(maxsize=None)  # remember results per start index
    def can(start: int) -> bool:
        if start == len(s):  # reached the end
            return True  # fully segmented
        return any(  # any prefix that works
            s[start:end] in words and can(end)  # word + rest segmentable
            for end in range(start + 1, len(s) + 1)  # all candidate ends
        )

    return can(0)  # answer for whole string


# ============================================
# TEST CASES
# ============================================
print(word_break_brute("leetcode", ["leet", "code"]))                         # True
print(word_break("leetcode", ["leet", "code"]))                               # True
print(word_break("applepenapple", ["apple", "pen"]))                          # True
print(word_break("catsandog", ["cats", "dog", "sand", "and", "cat"]))         # False
print(word_break_memo("catsandog", ["cats", "dog", "sand", "and", "cat"]))    # False
print(word_break("a" * 30 + "b", ["a", "aa"]))                                 # False
print(word_break_memo("abcd", ["a", "abc", "b", "cd"]))                       # True
```

```
Brute force: Time O(2^n)   | Space O(n) — recursion depth
Bottom-up:   Time O(n * L) | Space O(n)   ← preferred (slice cost adds a factor of L)
Memoized:    Time O(n^2)   | Space O(n)
```

## [D081. Partition Equal Subset Sum](../../../py-practice/13-dsa-problems/08-dynamic-programming/D081-partition-equal-subset-sum.md)

**Q.**

Given an array of positive integers, return `True` if it can be split into two subsets with equal sum.

```
Input:  nums = [1, 5, 11, 5]
Output: True   ([1, 5, 5] and [11])
```

**A.**

```python
from functools import lru_cache  # memoization for top-down version


# ============================================
# APPROACH 1: Brute force — include/exclude each item, O(2^n)
# ============================================
def can_partition_brute(nums: list[int]) -> bool:
    total = sum(nums)  # total sum
    if total % 2:  # odd total can never split equally
        return False  # impossible

    def go(i: int, remaining: int) -> bool:
        if remaining == 0:  # reached target exactly
            return True  # found a subset
        if i == len(nums) or remaining < 0:  # out of items or overshoot
            return False  # dead end
        return go(i + 1, remaining - nums[i]) or go(i + 1, remaining)  # take it or skip it

    return go(0, total // 2)  # need a subset summing to half


# ============================================
# APPROACH 2: 1D DP — O(n * target) time, O(target) space ✅ PREFERRED
# ============================================
def can_partition(nums: list[int]) -> bool:
    total = sum(nums)  # total sum
    if total % 2:  # odd -> impossible
        return False  # early exit
    target = total // 2  # each half must equal this
    dp = [False] * (target + 1)  # dp[s]: some subset sums to s
    dp[0] = True  # empty subset sums to 0
    for num in nums:  # consider each number once
        for s in range(target, num - 1, -1):  # go backwards so num is used at most once
            dp[s] = dp[s] or dp[s - num]  # either already reachable or reachable via num
        if dp[target]:  # early stop once target is reachable
            return True  # partition exists
    return dp[target]  # final answer


# ============================================
# APPROACH 3: Bitset trick — big int as set of reachable sums
# ============================================
def can_partition_bitset(nums: list[int]) -> bool:
    total = sum(nums)  # total sum
    if total % 2:  # odd -> impossible
        return False  # early exit
    bits = 1  # bit 0 set: sum 0 reachable
    for num in nums:  # for each number
        bits |= bits << num  # shift = "add num to every reachable sum"
    return bool(bits >> (total // 2) & 1)  # is bit target set?


@lru_cache(maxsize=None)  # memo helper used only for demonstration of top-down
def _reach(nums: tuple[int, ...], i: int, remaining: int) -> bool:
    if remaining == 0:  # exact hit
        return True  # success
    if i == len(nums) or remaining < 0:  # no items left / overshoot
        return False  # fail
    return _reach(nums, i + 1, remaining - nums[i]) or _reach(nums, i + 1, remaining)  # take / skip


# ============================================
# TEST CASES
# ============================================
print(can_partition_brute([1, 5, 11, 5]))     # True
print(can_partition([1, 5, 11, 5]))           # True
print(can_partition_bitset([1, 5, 11, 5]))    # True
print(can_partition([1, 2, 3, 5]))            # False
print(can_partition([1]))                     # False
print(can_partition([2, 2, 1, 1]))            # True
print(_reach((3, 3, 3, 4, 5), 0, 9))          # True
```

```
Brute force: Time O(2^n)        | Space O(n)
1D DP:       Time O(n * target) | Space O(target)   ← preferred
Bitset:      Time O(n * target / 64 effectively) | Space O(target) bits
```

## [D082. Maximum Product Subarray](../../../py-practice/13-dsa-problems/08-dynamic-programming/D082-maximum-product-subarray.md)

**Q.**

Given an integer array, find the contiguous subarray with the largest product and return that product.

```
Input:  nums = [2, 3, -2, 4]
Output: 6   ([2, 3])
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — every subarray, O(n^2)
# ============================================
def max_product_brute(nums: list[int]) -> int:
    best = nums[0]  # at least one element must be chosen
    for i in range(len(nums)):  # subarray start
        prod = 1  # running product for this start
        for j in range(i, len(nums)):  # subarray end
            prod *= nums[j]  # extend subarray
            best = max(best, prod)  # update global best
    return best  # largest product seen


# ============================================
# APPROACH 2: Track max & min ending here — O(n) time, O(1) space ✅ PREFERRED
# ============================================
def max_product(nums: list[int]) -> int:
    cur_max = cur_min = best = nums[0]  # products of subarrays ending at index 0
    for x in nums[1:]:  # process remaining numbers
        candidates = (x, cur_max * x, cur_min * x)  # start fresh, extend max, extend min
        cur_max, cur_min = max(candidates), min(candidates)  # new max and min ending here
        best = max(best, cur_max)  # update global answer
    return best  # maximum product found


# ============================================
# APPROACH 3: Prefix / suffix products — O(n) time, O(1) space
# Zeros reset the running product
# ============================================
def max_product_prefix_suffix(nums: list[int]) -> int:
    best = nums[0]  # global best
    prefix = suffix = 1  # running products from left and from right
    n = len(nums)  # length
    for i in range(n):  # walk both directions at once
        prefix = (prefix or 1) * nums[i]  # restart after a zero
        suffix = (suffix or 1) * nums[n - 1 - i]  # same from the right
        best = max(best, prefix, suffix)  # update best
    return best  # answer


# ============================================
# TEST CASES
# ============================================
print(max_product_brute([2, 3, -2, 4]))            # 6
print(max_product([2, 3, -2, 4]))                  # 6
print(max_product_prefix_suffix([2, 3, -2, 4]))    # 6
print(max_product([-2, 0, -1]))                    # 0
print(max_product([-2, 3, -4]))                    # 24
print(max_product([-2]))                           # -2
print(max_product([0, 2]))                         # 2
print(max_product_prefix_suffix([-2, 0, -1]))      # 0
```

```
Brute force:   Time O(n^2) | Space O(1)
Max/Min track: Time O(n)   | Space O(1)   ← preferred
Prefix/Suffix: Time O(n)   | Space O(1)
```

## [D083. Decode Ways](../../../py-practice/13-dsa-problems/08-dynamic-programming/D083-decode-ways.md)

**Q.**

A message of digits is encoded with `'A' = 1, 'B' = 2, ... 'Z' = 26`. Given a digit string `s`, return the number of ways to decode it. Leading zeros are invalid (`"06"` cannot be decoded, `"0"` alone cannot be decoded).

```
Input:  s = "226"
Output: 3    ("BZ" = 2,26 | "VF" = 22,6 | "BBF" = 2,2,6)
```

**A.**

```python
from functools import lru_cache  # memoization decorator for the alternative

# ============================================
# APPROACH 1: Brute force recursion — O(2^n) time, O(n) stack
# ============================================
def num_decodings_brute(s: str) -> int:
    def go(i: int) -> int:                       # ways to decode s[i:]
        if i == len(s):                          # consumed everything -> 1 valid way
            return 1                             # base case success
        if s[i] == "0":                          # a leading zero can never start a code
            return 0                             # dead end
        ways = go(i + 1)                         # take one digit
        if i + 1 < len(s) and int(s[i:i + 2]) <= 26:  # two digits valid (first is non-zero)
            ways += go(i + 2)                    # take two digits
        return ways                              # total ways from here
    return go(0)                                 # start from index 0

# ============================================
# APPROACH 2: Bottom-up DP with O(1) space — O(n) time ✅ PREFERRED
# ============================================
def num_decodings(s: str) -> int:
    if not s or s[0] == "0":                     # empty or leading zero -> impossible
        return 0                                 # no valid decoding
    prev2, prev1 = 1, 1                          # dp[i-2] (empty prefix) and dp[i-1] (first char)
    for i in range(1, len(s)):                   # process from the 2nd char onwards
        cur = 0                                  # ways for prefix of length i+1
        if s[i] != "0":                          # single digit 1-9 is valid
            cur += prev1                         # extend every way of the prefix i
        if 10 <= int(s[i - 1:i + 1]) <= 26:      # last two digits form 10..26
            cur += prev2                         # extend every way of the prefix i-1
        prev2, prev1 = prev1, cur                # slide the window forward
    return prev1                                 # ways for the whole string

# ============================================
# ALTERNATIVE: Pythonic top-down memo with lru_cache — O(n) time, O(n) space
# ============================================
def num_decodings_memo(s: str) -> int:
    @lru_cache(maxsize=None)                     # cache results per index
    def go(i: int) -> int:                       # ways to decode s[i:]
        if i == len(s):                          # reached the end
            return 1                             # one valid decoding
        if s[i] == "0":                          # cannot start with 0
            return 0                             # invalid
        total = go(i + 1)                        # single digit branch
        if s[i:i + 2] in {str(n) for n in range(10, 27)}:  # two-digit branch if 10..26
            total += go(i + 2)                   # add two-digit ways
        return total                             # result for index i
    return go(0)                                 # answer from the start

# ============================================
# TEST CASES
# ============================================
print(num_decodings_brute("226"))   # 3
print(num_decodings("226"))         # 3
print(num_decodings_memo("226"))    # 3
print(num_decodings("12"))          # 2
print(num_decodings("06"))          # 0
print(num_decodings("10"))          # 1
print(num_decodings("2101"))        # 1
print(num_decodings("100"))         # 0
print(num_decodings("1" * 40))      # 165580141
```

```
Brute force: Time O(2^n) | Space O(n) — recursion stack
Memo / DP:   Time O(n)   | Space O(n) memo
Rolling DP:  Time O(n)   | Space O(1) ← preferred
```
