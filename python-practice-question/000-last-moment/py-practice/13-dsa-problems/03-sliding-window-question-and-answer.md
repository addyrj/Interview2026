# Sliding Window Q&A

## Important scenario Q&A

**Q. An answer uses the last seen position of a character before the current window. What update is safe?**

**A.** Advance the left boundary using the maximum of its current value and one past that position. Test a duplicate pattern such as abba.

## [D024. Max Sum Subarray of Size K](../../../py-practice/13-dsa-problems/03-sliding-window/D024-max-sum-subarray-of-size-k.md)

**Q.**

Given an integer array `nums` and an integer `k`, find the maximum sum of any contiguous subarray of length exactly `k`. Return `0` if `k` is invalid (`k <= 0` or `k > len(nums)`).

```
Input:  nums = [2,1,5,1,3,2], k = 3
Output: 9    (subarray [5,1,3])
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — sum every window
# O(n * k) time, O(1) space
# ============================================
def max_sum_brute(nums: list[int], k: int) -> int:
    if k <= 0 or k > len(nums):                          # invalid window size
        return 0                                         # by problem definition
    best = sum(nums[:k])                                 # start with the first window
    for i in range(1, len(nums) - k + 1):                # every other window start
        best = max(best, sum(nums[i:i + k]))             # re-sum k items each time
    return best                                          # largest sum seen


# ============================================
# APPROACH 2: Sliding window ✅ PREFERRED
# O(n) time, O(1) space
# ============================================
def max_sum_subarray(nums: list[int], k: int) -> int:
    if k <= 0 or k > len(nums):                          # invalid window size
        return 0                                         # by problem definition
    window = sum(nums[:k])                               # sum of the first window
    best = window                                        # best so far
    for i in range(k, len(nums)):                        # i = index entering the window
        window += nums[i] - nums[i - k]                  # add new element, drop the oldest
        best = max(best, window)                         # update the answer
    return best                                          # largest window sum


# ============================================
# APPROACH 3: Prefix sums
# O(n) time, O(n) space
# ============================================
def max_sum_prefix(nums: list[int], k: int) -> int:
    if k <= 0 or k > len(nums):                          # invalid window size
        return 0                                         # by problem definition
    prefix = [0]                                         # prefix[i] = sum of first i items
    for x in nums:                                       # build running totals
        prefix.append(prefix[-1] + x)                    # cumulative sum
    return max(prefix[i + k] - prefix[i] for i in range(len(nums) - k + 1))  # window = difference


# ============================================
# TEST CASES
# ============================================
print(max_sum_brute([2, 1, 5, 1, 3, 2], 3))              # 9
print(max_sum_subarray([2, 1, 5, 1, 3, 2], 3))           # 9
print(max_sum_prefix([2, 1, 5, 1, 3, 2], 3))             # 9
print(max_sum_subarray([2, 3, 4, 1, 5], 2))              # 7
print(max_sum_subarray([-1, -2, -3, -4], 2))             # -3  (negatives work)
print(max_sum_subarray([5], 1))                          # 5
print(max_sum_subarray([1, 2], 3))                       # 0   (k larger than array)
print(max_sum_subarray([1, 2, 3], 3))                    # 6   (k == n)
```

```
Brute force:    Time O(n*k) | Space O(1)
Sliding window: Time O(n)   | Space O(1)  ← preferred
Prefix sums:    Time O(n)   | Space O(n)
```

## [D025. Longest Substring Without Repeating Characters](../../../py-practice/13-dsa-problems/03-sliding-window/D025-longest-substring-without-repeating-characters.md)

**Q.**

Given a string `s`, return the length of the longest substring that contains no repeated characters.

```
Input:  s = "abcabcbb"
Output: 3    ("abc")
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — check every substring
# O(n^3) time (n^2 substrings, O(n) uniqueness check), O(min(n, k)) space
# ============================================
def longest_brute(s: str) -> int:
    best = 0                                             # longest valid length
    for i in range(len(s)):                              # start index
        for j in range(i, len(s)):                       # end index (inclusive)
            sub = s[i:j + 1]                             # candidate substring
            if len(set(sub)) == len(sub):                # all characters unique?
                best = max(best, j - i + 1)              # update best
    return best                                          # answer


# ============================================
# APPROACH 2: Sliding window with a set
# O(n) time, O(k) space (k = alphabet size)
# ============================================
def longest_set(s: str) -> int:
    seen: set[str] = set()                               # characters in the current window
    left = best = 0                                      # window start, best length
    for right, ch in enumerate(s):                       # grow window to the right
        while ch in seen:                                # duplicate inside window?
            seen.remove(s[left])                         # shrink from the left
            left += 1                                    # move start forward
        seen.add(ch)                                     # now ch is unique in the window
        best = max(best, right - left + 1)               # update best
    return best                                          # answer


# ============================================
# APPROACH 3: Sliding window with last-index map ✅ PREFERRED
# O(n) time, O(k) space, left pointer only moves forward
# ============================================
def length_of_longest_substring(s: str) -> int:
    last: dict[str, int] = {}                            # char -> most recent index
    left = best = 0                                      # window start, best length
    for right, ch in enumerate(s):                       # right end of the window
        if ch in last and last[ch] >= left:              # seen inside the current window?
            left = last[ch] + 1                          # jump just past the old copy
        last[ch] = right                                 # record latest position
        best = max(best, right - left + 1)               # update best
    return best                                          # answer


# ============================================
# TEST CASES
# ============================================
print(longest_brute("abcabcbb"))                         # 3
print(longest_set("abcabcbb"))                           # 3
print(length_of_longest_substring("abcabcbb"))           # 3
print(length_of_longest_substring("bbbbb"))              # 1
print(length_of_longest_substring("pwwkew"))             # 3   ("wke", not "pwke": must be contiguous)
print(length_of_longest_substring(""))                   # 0
print(length_of_longest_substring("abba"))               # 2   (tests the `>= left` check)
print(length_of_longest_substring("dvdf"))               # 3   ("vdf")
print(length_of_longest_substring("a b"))                # 3   (spaces count)
```

```
Brute force:     Time O(n^3) | Space O(k)
Set window:      Time O(n)   | Space O(k)    (each char added/removed once)
Last-index map:  Time O(n)   | Space O(k)  ← preferred (k = alphabet size)
```

## [D026. Minimum Size Subarray Sum](../../../py-practice/13-dsa-problems/03-sliding-window/D026-minimum-size-subarray-sum.md)

**Q.**

Given an array of **positive** integers `nums` and an integer `target`, return the minimal length of a contiguous subarray whose sum is `>= target`. Return `0` if none exists.

```
Input:  target = 7, nums = [2, 3, 1, 2, 4, 3]
Output: 2   (subarray [4, 3])
```

**A.**

```python
from bisect import bisect_left                 # binary search helper for the prefix-sum variant
from itertools import accumulate               # builds prefix sums


# ============================================
# APPROACH 1: Brute force — try every start, extend until sum >= target
# O(n^2) time, O(1) space
# ============================================
def min_subarray_brute(target: int, nums: list[int]) -> int:
    best = float("inf")                        # best length found so far
    for i in range(len(nums)):                 # every possible start index
        total = 0                              # running sum for this start
        for j in range(i, len(nums)):          # extend the end index
            total += nums[j]                   # add the new element
            if total >= target:                # window is now valid
                best = min(best, j - i + 1)    # record its length
                break                          # longer windows from i are worse
    return 0 if best == float("inf") else best # 0 when nothing qualified


# ============================================
# APPROACH 2: Sliding window — O(n) time, O(1) space  PREFERRED
# ============================================
def min_subarray_len(target: int, nums: list[int]) -> int:
    left = 0                                   # left edge of the window
    total = 0                                  # sum of current window
    best = len(nums) + 1                       # impossible length acts as "infinity"
    for right, value in enumerate(nums):       # grow the window one element at a time
        total += value                         # include nums[right]
        while total >= target:                 # while window is valid, try to shrink
            best = min(best, right - left + 1) # record current length
            total -= nums[left]                # drop the leftmost element
            left += 1                          # move left edge forward
    return 0 if best > len(nums) else best     # no valid window -> 0


# ============================================
# APPROACH 3: Prefix sums + binary search — O(n log n) time, O(n) space
# ============================================
def min_subarray_bisect(target: int, nums: list[int]) -> int:
    prefix = [0, *accumulate(nums)]            # prefix[i] = sum of first i numbers
    best = len(nums) + 1                       # "infinity" length
    for i in range(len(nums)):                 # each start index
        # smallest end where prefix[end] >= prefix[i] + target (prefix is increasing)
        end = bisect_left(prefix, prefix[i] + target, i + 1)
        if end <= len(nums):                   # a valid end exists
            best = min(best, end - i)          # candidate length
    return 0 if best > len(nums) else best     # no window -> 0


# ============================================
# TEST CASES
# ============================================
print(min_subarray_brute(7, [2, 3, 1, 2, 4, 3]))   # 2
print(min_subarray_len(7, [2, 3, 1, 2, 4, 3]))     # 2
print(min_subarray_bisect(7, [2, 3, 1, 2, 4, 3]))  # 2
print(min_subarray_len(4, [1, 4, 4]))              # 1
print(min_subarray_len(11, [1, 1, 1, 1, 1, 1, 1])) # 0
print(min_subarray_len(5, []))                     # 0
```

```
Brute force:     Time O(n^2)     | Space O(1)
Sliding window:  Time O(n)       | Space O(1)  <- preferred
Prefix + bisect: Time O(n log n) | Space O(n)
```

## [D027. Longest Repeating Character Replacement](../../../py-practice/13-dsa-problems/03-sliding-window/D027-longest-repeating-character-replacement.md)

**Q.**

Given an uppercase string `s` and an integer `k`, you may change at most `k` characters to any other uppercase letter. Return the length of the longest substring containing the same letter after those changes.

```
Input:  s = "AABABBA", k = 1
Output: 4      (change one 'A' in "ABBB"/"AABA" -> "BBBB"/"AAAA")
```

**A.**

```python
from collections import Counter  # frequency counter for window letters


# ============================================
# APPROACH 1: Brute force — every start, extend right
# O(n^2) time, O(1) space (at most 26 letters)
# ============================================
def char_replacement_brute(s: str, k: int) -> int:
    best = 0                                   # best window length so far
    for i in range(len(s)):                    # every possible start index
        counts: Counter[str] = Counter()       # letter counts for window s[i..j]
        max_freq = 0                           # most frequent letter count in window
        for j in range(i, len(s)):             # extend the window to the right
            counts[s[j]] += 1                  # add new char to counts
            max_freq = max(max_freq, counts[s[j]])  # update max frequency
            if (j - i + 1) - max_freq <= k:    # replacements needed <= k ?
                best = max(best, j - i + 1)    # window is valid, record length
            else:                              # needs more than k edits
                break                          # longer windows from i only get worse
    return best                                # longest valid window


# ============================================
# APPROACH 2: Sliding window — O(n) time, O(1) space  PREFERRED
# ============================================
def character_replacement(s: str, k: int) -> int:
    counts: dict[str, int] = {}                # letter -> count inside window
    left = 0                                   # left edge of the window
    max_freq = 0                               # highest count seen in any window (never decreased)
    best = 0                                   # answer

    for right, ch in enumerate(s):             # right edge moves one step each time
        counts[ch] = counts.get(ch, 0) + 1     # add s[right] to the window
        max_freq = max(max_freq, counts[ch])   # track the max frequency so far
        while (right - left + 1) - max_freq > k:  # too many replacements needed
            counts[s[left]] -= 1               # remove the left char from window
            left += 1                          # shrink from the left
        best = max(best, right - left + 1)     # window now valid, update answer
    return best                                # longest valid window length


# ============================================
# TEST CASES
# ============================================
for fn in (char_replacement_brute, character_replacement):  # run both approaches
    print(fn("ABAB", 2))      # 4
    print(fn("AABABBA", 1))   # 4
    print(fn("A", 0))         # 1
    print(fn("", 0))          # 0
    print(fn("ABCDE", 1))     # 2
```

```
Brute force:    Time O(n^2) | Space O(1)
Sliding window: Time O(n)   | Space O(1)  <- preferred (26 letters max)
```

## [D028. Permutation in String](../../../py-practice/13-dsa-problems/03-sliding-window/D028-permutation-in-string.md)

**Q.**

Given two strings `s1` and `s2`, return `True` if `s2` contains a permutation of `s1` (some contiguous substring of `s2` is an anagram of `s1`).

```
Input:  s1 = "ab", s2 = "eidbaooo"
Output: True    ("ba" is a permutation of "ab")
```

**A.**

```python
from collections import Counter  # letter frequency helper


# ============================================
# APPROACH 1: Brute force — sort every window
# O(n * m log m) time, O(m) space
# ============================================
def check_inclusion_brute(s1: str, s2: str) -> bool:
    m = len(s1)                                # window size
    target = sorted(s1)                        # sorted letters of s1
    for i in range(len(s2) - m + 1):           # every window start
        if sorted(s2[i:i + m]) == target:      # same letters when sorted -> anagram
            return True                        # found a permutation
    return False                               # none matched


# ============================================
# APPROACH 2: Fixed window + Counter compare — O(26*n) ~ O(n)
# ============================================
def check_inclusion_counter(s1: str, s2: str) -> bool:
    m = len(s1)                                # window size
    if m > len(s2):                            # s1 longer -> impossible
        return False                           # no window fits
    need = Counter(s1)                         # required letter counts
    window = Counter(s2[:m])                   # counts of the first window
    if window == need:                         # check first window
        return True                            # match at the start
    for i in range(m, len(s2)):                # slide one step at a time
        window[s2[i]] += 1                     # add the new right char
        left = s2[i - m]                       # char leaving the window
        window[left] -= 1                      # remove the left char
        if window[left] == 0:                  # drop zero entries so == works
            del window[left]                   # keep Counter comparison exact
        if window == need:                     # compare counts
            return True                        # permutation found
    return False                               # no window matched


# ============================================
# APPROACH 3: Sliding window with "matches" counter — O(n) time, O(1) space  PREFERRED
# ============================================
def check_inclusion(s1: str, s2: str) -> bool:
    m = len(s1)                                # window size
    if m > len(s2):                            # impossible case
        return False                           # s1 does not fit
    need = [0] * 26                            # s1 counts (a..z)
    win = [0] * 26                             # current window counts
    for a, b in zip(s1, s2[:m]):               # fill first window and need together
        need[ord(a) - 97] += 1                 # count char of s1
        win[ord(b) - 97] += 1                  # count char of first window
    matches = sum(x == y for x, y in zip(need, win))  # how many letters currently equal
    if matches == 26:                          # all 26 letters equal
        return True                            # match at the start
    for i in range(m, len(s2)):                # slide the window
        r = ord(s2[i]) - 97                    # index of char entering
        win[r] += 1                            # add it
        if win[r] == need[r]:                  # became equal
            matches += 1                       # one more matching letter
        elif win[r] == need[r] + 1:            # was equal, now off by one
            matches -= 1                       # one less matching letter
        l = ord(s2[i - m]) - 97                # index of char leaving
        win[l] -= 1                            # remove it
        if win[l] == need[l]:                  # became equal
            matches += 1                       # one more matching letter
        elif win[l] == need[l] - 1:            # was equal, now off by one
            matches -= 1                       # one less matching letter
        if matches == 26:                      # every letter matches
            return True                        # permutation found
    return False                               # not found


# ============================================
# TEST CASES
# ============================================
for fn in (check_inclusion_brute, check_inclusion_counter, check_inclusion):  # all approaches
    print(fn("ab", "eidbaooo"))   # True
    print(fn("ab", "eidboaoo"))   # False
    print(fn("abc", "ab"))        # False
    print(fn("a", "a"))           # True
```

```
Brute force:     Time O(n * m log m) | Space O(m)
Counter compare: Time O(26 * n)      | Space O(1)
Matches counter: Time O(n)           | Space O(1)  <- preferred
```

## [D029. Minimum Window Substring](../../../py-practice/13-dsa-problems/03-sliding-window/D029-minimum-window-substring.md)

**Q.**

Given strings `s` and `t`, return the shortest substring of `s` that contains every character of `t` (with multiplicity). If none exists, return `""`.

```
Input:  s = "ADOBECODEBANC", t = "ABC"
Output: "BANC"
```

**A.**

```python
from collections import Counter  # counts of required characters


# ============================================
# APPROACH 1: Brute force — try every substring
# O(n^2 * ...) time, check with Counter subtraction
# ============================================
def min_window_brute(s: str, t: str) -> str:
    need = Counter(t)                          # required counts
    best = ""                                  # best (shortest) window so far
    for i in range(len(s)):                    # every start index
        for j in range(i + len(t), len(s) + 1):  # every end (exclusive), at least len(t) long
            if best and j - i >= len(best):    # cannot beat current best
                break                          # longer ends are worse
            if not (need - Counter(s[i:j])):   # nothing missing -> window covers t
                best = s[i:j]                  # new shortest window
                break                          # first valid end is shortest for this start
    return best                                # shortest window or ""


# ============================================
# APPROACH 2: Sliding window with "formed" counter — O(n + m) time, O(m) space  PREFERRED
# ============================================
def min_window(s: str, t: str) -> str:
    if not t or len(t) > len(s):               # impossible cases
        return ""                              # nothing to return
    need = Counter(t)                          # required counts per char
    required = len(need)                       # number of distinct chars to satisfy
    have: dict[str, int] = {}                  # counts inside current window
    formed = 0                                 # distinct chars whose need is met
    best_len = float("inf")                    # length of best window
    best_l = 0                                 # start of best window
    left = 0                                   # left edge

    for right, ch in enumerate(s):             # expand the window
        have[ch] = have.get(ch, 0) + 1         # add s[right]
        if ch in need and have[ch] == need[ch]:  # this char just became satisfied
            formed += 1                        # one more satisfied char
        while formed == required:              # window is valid -> try shrinking
            if right - left + 1 < best_len:    # smaller than best?
                best_len = right - left + 1    # remember the length
                best_l = left                  # remember the start
            lc = s[left]                       # char about to leave
            have[lc] -= 1                      # remove it from window
            if lc in need and have[lc] < need[lc]:  # now missing a needed char
                formed -= 1                    # window invalid
            left += 1                          # shrink from the left
    return "" if best_len == float("inf") else s[best_l:best_l + int(best_len)]  # slice answer


# ============================================
# TEST CASES
# ============================================
for fn in (min_window_brute, min_window):  # run both approaches
    print(repr(fn("ADOBECODEBANC", "ABC")))  # 'BANC'
    print(repr(fn("a", "a")))                # 'a'
    print(repr(fn("a", "aa")))               # ''
    print(repr(fn("ab", "b")))               # 'b'
    print(repr(fn("aab", "aab")))            # 'aab'
```

```
Brute force:    Time O(n^2 * m) | Space O(m)
Sliding window: Time O(n + m)   | Space O(m)  <- preferred (each char enters/leaves once)
```

## [D030. Sliding Window Maximum](../../../py-practice/13-dsa-problems/03-sliding-window/D030-sliding-window-maximum.md)

**Q.**

Given an integer array `nums` and a window size `k`, the window slides one step at a time from the left to the right. Return the maximum of each window.

```
Input:  nums = [1,3,-1,-3,5,3,6,7], k = 3
Output: [3,3,5,5,6,7]
```

**A.**

```python
from collections import deque  # double-ended queue with O(1) pops at both ends
import heapq                   # heap for the alternative approach


# ============================================
# APPROACH 1: Brute force — max() of every window
# O(n * k) time, O(1) extra space
# ============================================
def max_sliding_window_brute(nums: list[int], k: int) -> list[int]:
    return [max(nums[i:i + k]) for i in range(len(nums) - k + 1)]  # max of each slice


# ============================================
# APPROACH 2: Monotonic deque — O(n) time, O(k) space  PREFERRED
# ============================================
def max_sliding_window(nums: list[int], k: int) -> list[int]:
    dq: deque[int] = deque()                   # indices, values decreasing front -> back
    result: list[int] = []                     # answers
    for i, x in enumerate(nums):               # process each element
        while dq and nums[dq[-1]] <= x:        # back elements smaller than x are useless
            dq.pop()                           # remove them forever
        dq.append(i)                           # add current index
        if dq[0] <= i - k:                     # front index slid out of the window
            dq.popleft()                       # remove it
        if i >= k - 1:                         # first full window reached
            result.append(nums[dq[0]])         # front is the max
    return result                              # list of window maxima


# ============================================
# APPROACH 3: Max-heap with lazy deletion — O(n log n)
# ============================================
def max_sliding_window_heap(nums: list[int], k: int) -> list[int]:
    heap: list[tuple[int, int]] = []           # (-value, index) because heapq is a min-heap
    result: list[int] = []                     # answers
    for i, x in enumerate(nums):               # process each element
        heapq.heappush(heap, (-x, i))          # push negative value for max behaviour
        while heap[0][1] <= i - k:             # top is outside the window
            heapq.heappop(heap)                # lazily discard it
        if i >= k - 1:                         # window is full
            result.append(-heap[0][0])         # top is the max (undo negation)
    return result                              # list of window maxima


# ============================================
# TEST CASES
# ============================================
for fn in (max_sliding_window_brute, max_sliding_window, max_sliding_window_heap):  # all approaches
    print(fn([1, 3, -1, -3, 5, 3, 6, 7], 3))  # [3, 3, 5, 5, 6, 7]
    print(fn([1], 1))                         # [1]
    print(fn([9, 11], 2))                     # [11]
    print(fn([4, 3, 2, 1], 2))                # [4, 3, 2]
    print(fn([1, -1], 1))                     # [1, -1]
```

```
Brute force: Time O(n*k)     | Space O(1)
Heap:        Time O(n log n) | Space O(n)
Deque:       Time O(n)       | Space O(k)  <- preferred (each index pushed/popped once)
```

## [D031. Fruit Into Baskets](../../../py-practice/13-dsa-problems/03-sliding-window/D031-fruit-into-baskets.md)

**Q.**

`fruits[i]` is the type of fruit on tree `i`. You have two baskets, each holding only one fruit type (unlimited quantity). Starting at any tree, pick exactly one fruit from each tree moving right, and stop when a fruit does not fit. Return the maximum number of fruits you can pick.

```
Input:  fruits = [1,2,3,2,2]
Output: 4      (pick 2,3,2,2)
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — every start, extend while <= 2 types
# O(n^2) time, O(1) space
# ============================================
def total_fruit_brute(fruits: list[int]) -> int:
    best = 0                                   # best count so far
    for i in range(len(fruits)):               # every starting tree
        types: set[int] = set()                # fruit types in baskets
        for j in range(i, len(fruits)):        # walk right
            types.add(fruits[j])               # try to pick this fruit
            if len(types) > 2:                 # third type -> must stop
                break                          # stop this start
            best = max(best, j - i + 1)        # update best count
    return best                                # maximum fruits


# ============================================
# APPROACH 2: Sliding window with count dict — O(n) time, O(1) space  PREFERRED
# ============================================
def total_fruit(fruits: list[int]) -> int:
    counts: dict[int, int] = {}                # fruit type -> count in window
    left = 0                                   # left edge of the window
    best = 0                                   # answer
    for right, f in enumerate(fruits):         # expand with each tree
        counts[f] = counts.get(f, 0) + 1       # pick fruit f
        while len(counts) > 2:                 # more than two types in baskets
            counts[fruits[left]] -= 1          # drop the leftmost fruit
            if counts[fruits[left]] == 0:      # type fully removed
                del counts[fruits[left]]       # remove the key so len() is right
            left += 1                          # shrink the window
        best = max(best, right - left + 1)     # update the answer
    return best                                # maximum fruits


# ============================================
# TEST CASES
# ============================================
for fn in (total_fruit_brute, total_fruit):  # run both approaches
    print(fn([1, 2, 1]))           # 3
    print(fn([0, 1, 2, 2]))        # 3
    print(fn([1, 2, 3, 2, 2]))     # 4
    print(fn([3, 3, 3, 1, 2, 1, 1, 2, 3, 3, 4]))  # 5
    print(fn([]))                  # 0
```

```
Brute force:    Time O(n^2) | Space O(1)
Sliding window: Time O(n)   | Space O(1)  <- preferred (dict holds at most 3 keys)
```
