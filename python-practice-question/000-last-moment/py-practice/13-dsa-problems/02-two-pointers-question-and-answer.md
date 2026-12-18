# Two Pointers Q&A

## Important scenario Q&A

**Q. Your two-pointer solution skips a valid pair with equal values. Which invariant matters?**

**A.** Move a pointer only when the ordering proves its current endpoint cannot be used. Test equal values at distinct indices and an empty input.

## [D016. Valid Palindrome](../../../py-practice/13-dsa-problems/02-two-pointers/D016-valid-palindrome.md)

**Q.**

A phrase is a palindrome if, after lowercasing and removing all non-alphanumeric characters, it reads the same forwards and backwards. Given a string `s`, return `True` if it is a palindrome.

```
Input:  "A man, a plan, a canal: Panama"
Output: True
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — clean then compare with reverse
# O(n) time, O(n) space
# ============================================
def is_palindrome_clean(s: str) -> bool:
    cleaned = [c.lower() for c in s if c.isalnum()]  # keep only letters/digits, lowercase
    return cleaned == cleaned[::-1]  # equals its reverse?

# ============================================
# APPROACH 2: Two pointers in place — O(n) time, O(1) space ✅ PREFERRED
# ============================================
def is_palindrome(s: str) -> bool:
    l, r = 0, len(s) - 1  # pointers at both ends
    while l < r:  # until they cross
        while l < r and not s[l].isalnum():  # skip junk on the left
            l += 1  # move left pointer
        while l < r and not s[r].isalnum():  # skip junk on the right
            r -= 1  # move right pointer
        if s[l].lower() != s[r].lower():  # compare case-insensitively
            return False  # mismatch -> not a palindrome
        l += 1  # move inward
        r -= 1  # move inward
    return True  # all pairs matched

# ============================================
# TEST CASES
# ============================================
print(is_palindrome_clean("A man, a plan, a canal: Panama"))  # True
print(is_palindrome("A man, a plan, a canal: Panama"))  # True
print(is_palindrome("race a car"))  # False
print(is_palindrome(" "))  # True
print(is_palindrome(""))  # True
print(is_palindrome("0P"))  # False
print(is_palindrome(".,"))  # True
```

```
Clean + reverse: Time O(n) | Space O(n)
Two pointers:    Time O(n) | Space O(1) ← preferred
```

## [D017. Two Sum II (sorted)](../../../py-practice/13-dsa-problems/02-two-pointers/D017-two-sum-ii-sorted.md)

**Q.**

Given a **1-indexed sorted** array `numbers` and a `target`, return the 1-based indices `[i, j]` (i < j) of the two numbers that add up to `target`. Exactly one solution exists. Use O(1) extra space.

```
Input:  numbers = [2, 7, 11, 15], target = 9
Output: [1, 2]
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — check every pair
# O(n^2) time, O(1) space
# ============================================
def two_sum_brute(numbers: list[int], target: int) -> list[int]:
    n = len(numbers)  # array length
    for i in range(n):  # first element
        for j in range(i + 1, n):  # second element after it
            if numbers[i] + numbers[j] == target:  # found the pair
                return [i + 1, j + 1]  # convert to 1-based indices
    return []  # no answer (never happens per problem)

# ============================================
# APPROACH 2: Two pointers — O(n) time, O(1) space ✅ PREFERRED
# ============================================
def two_sum(numbers: list[int], target: int) -> list[int]:
    l, r = 0, len(numbers) - 1  # pointers at both ends
    while l < r:  # until they meet
        s = numbers[l] + numbers[r]  # current sum
        if s == target:  # found the pair
            return [l + 1, r + 1]  # 1-based indices
        if s < target:  # sum too small
            l += 1  # need a bigger left value
        else:  # sum too big
            r -= 1  # need a smaller right value
    return []  # no answer (never happens per problem)

# ============================================
# TEST CASES
# ============================================
print(two_sum_brute([2, 7, 11, 15], 9))  # [1, 2]
print(two_sum([2, 7, 11, 15], 9))  # [1, 2]
print(two_sum([2, 3, 4], 6))  # [1, 3]
print(two_sum([-1, 0], -1))  # [1, 2]
print(two_sum([1, 2, 3, 4, 4, 9, 56, 90], 8))  # [4, 5]
print(two_sum([5, 25, 75], 100))  # [2, 3]
```

```
Brute force:  Time O(n^2)   | Space O(1)
Two pointers: Time O(n)     | Space O(1) ← preferred
Binary search per element: Time O(n log n) | Space O(1)
```

## [D018. 3Sum](../../../py-practice/13-dsa-problems/02-two-pointers/D018-3sum.md)

**Q.**

Given an integer array `nums`, return all **unique** triplets `[a, b, c]` such that `a + b + c == 0`.

```
Input:  nums = [-1, 0, 1, 2, -1, -4]
Output: [[-1, -1, 2], [-1, 0, 1]]
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — all triples + set to dedupe
# O(n^3) time, O(k) space
# ============================================
def three_sum_brute(nums: list[int]) -> list[list[int]]:
    n = len(nums)  # array length
    found: set[tuple[int, int, int]] = set()  # unique sorted triplets
    for i in range(n):  # first element
        for j in range(i + 1, n):  # second element
            for k in range(j + 1, n):  # third element
                if nums[i] + nums[j] + nums[k] == 0:  # triplet sums to zero
                    found.add(tuple(sorted((nums[i], nums[j], nums[k]))))  # store canonical form
    return sorted([list(t) for t in found])  # deterministic output order

# ============================================
# APPROACH 2: Sort + two pointers — O(n^2) time, O(1) extra space ✅ PREFERRED
# ============================================
def three_sum(nums: list[int]) -> list[list[int]]:
    nums = sorted(nums)  # sort a copy (needed for two pointers)
    res: list[list[int]] = []  # collected triplets
    n = len(nums)  # array length
    for i in range(n - 2):  # fix the smallest element
        if nums[i] > 0:  # smallest is positive -> sum can never be 0
            break  # stop early
        if i > 0 and nums[i] == nums[i - 1]:  # same value as previous fixed element
            continue  # skip duplicate
        l, r = i + 1, n - 1  # two pointers over the rest
        while l < r:  # search the pair
            s = nums[i] + nums[l] + nums[r]  # current sum
            if s < 0:  # too small
                l += 1  # need a larger value
            elif s > 0:  # too big
                r -= 1  # need a smaller value
            else:  # found a triplet
                res.append([nums[i], nums[l], nums[r]])  # record it
                l += 1  # move left inward
                r -= 1  # move right inward
                while l < r and nums[l] == nums[l - 1]:  # skip duplicate left values
                    l += 1  # advance past duplicates
                while l < r and nums[r] == nums[r + 1]:  # skip duplicate right values
                    r -= 1  # retreat past duplicates
    return res  # all unique triplets

# ============================================
# TEST CASES
# ============================================
print(three_sum_brute([-1, 0, 1, 2, -1, -4]))  # [[-1, -1, 2], [-1, 0, 1]]
print(three_sum([-1, 0, 1, 2, -1, -4]))  # [[-1, -1, 2], [-1, 0, 1]]
print(three_sum([0, 1, 1]))  # []
print(three_sum([0, 0, 0, 0]))  # [[0, 0, 0]]
print(three_sum([]))  # []
print(three_sum([-2, 0, 0, 2, 2]))  # [[-2, 0, 2]]
```

```
Brute force: Time O(n^3)  | Space O(k)
Sort + 2ptr: Time O(n^2)  | Space O(1) extra (ignoring output/sort) ← preferred
```

## [D019. Container With Most Water](../../../py-practice/13-dsa-problems/02-two-pointers/D019-container-with-most-water.md)

**Q.**

Given `height[i]` as vertical lines at positions `i`, pick two lines that, with the x-axis, form a container holding the most water. Return that maximum area.

```
Input:  height = [1, 8, 6, 2, 5, 4, 8, 3, 7]
Output: 49          # lines at index 1 and 8: min(8,7) * 7
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — every pair
# O(n^2) time, O(1) space
# ============================================
def max_area_brute(height: list[int]) -> int:
    best = 0  # best area found
    n = len(height)  # number of lines
    for i in range(n):  # left line
        for j in range(i + 1, n):  # right line
            best = max(best, min(height[i], height[j]) * (j - i))  # area of this pair
    return best  # maximum area

# ============================================
# APPROACH 2: Two pointers — O(n) time, O(1) space ✅ PREFERRED
# ============================================
def max_area(height: list[int]) -> int:
    l, r = 0, len(height) - 1  # start with the widest container
    best = 0  # best area so far
    while l < r:  # until the pointers meet
        best = max(best, min(height[l], height[r]) * (r - l))  # area of current pair
        if height[l] < height[r]:  # left line is shorter
            l += 1  # try a taller left line
        else:  # right line is shorter or equal
            r -= 1  # try a taller right line
    return best  # maximum area

# ============================================
# TEST CASES
# ============================================
print(max_area_brute([1, 8, 6, 2, 5, 4, 8, 3, 7]))  # 49
print(max_area([1, 8, 6, 2, 5, 4, 8, 3, 7]))  # 49
print(max_area([1, 1]))  # 1
print(max_area([4, 3, 2, 1, 4]))  # 16
print(max_area([1, 2, 1]))  # 2
print(max_area([5]))  # 0
```

```
Brute force:  Time O(n^2) | Space O(1)
Two pointers: Time O(n)   | Space O(1) ← preferred
```

## [D020. Remove Duplicates from Sorted Array](../../../py-practice/13-dsa-problems/02-two-pointers/D020-remove-duplicates-from-sorted-array.md)

**Q.**

Given a sorted array `nums`, remove duplicates **in place** so each value appears once. Return `k`, the number of unique values; the first `k` slots of `nums` must hold them in order.

```
Input:  nums = [0,0,1,1,1,2,2,3,3,4]
Output: k = 5, nums[:5] = [0,1,2,3,4]
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — set + sort back into place
# O(n log n) time, O(n) space (ignores that input is sorted)
# ============================================
def remove_dups_set(nums: list[int]) -> int:
    uniq = sorted(set(nums))                             # unique values, sorted
    nums[:len(uniq)] = uniq                              # write them to the front (in place)
    return len(uniq)                                     # k


# ============================================
# APPROACH 2: Delete while scanning — correct but slow
# O(n^2) time (each del shifts the tail), O(1) space
# ============================================
def remove_dups_del(nums: list[int]) -> int:
    i = 1                                                # start from the second item
    while i < len(nums):                                 # list shrinks as we delete
        if nums[i] == nums[i - 1]:                       # duplicate of previous
            del nums[i]                                  # remove it (O(n) shift); don't advance i
        else:                                            # new value
            i += 1                                       # move on
    return len(nums)                                     # k


# ============================================
# APPROACH 3: Two pointers ✅ PREFERRED
# O(n) time, O(1) space
# ============================================
def remove_duplicates(nums: list[int]) -> int:
    if not nums:                                         # empty input
        return 0                                         # no uniques
    w = 1                                                # next write slot (nums[0] is always kept)
    for r in range(1, len(nums)):                        # read pointer
        if nums[r] != nums[w - 1]:                       # differs from last kept value
            nums[w] = nums[r]                            # keep it
            w += 1                                       # advance write slot
    return w                                             # number of unique values


# ============================================
# TEST CASES
# ============================================
for fn in (remove_dups_set, remove_dups_del, remove_duplicates):  # every approach
    a = [0, 0, 1, 1, 1, 2, 2, 3, 3, 4]                   # fresh input
    k = fn(a)                                            # run it
    print(fn.__name__, k, a[:k])                         # 5 [0, 1, 2, 3, 4]

b = [1, 1, 2]
k = remove_duplicates(b)
print(k, b[:k])                                          # 2 [1, 2]
c = [1]
print(remove_duplicates(c), c)                           # 1 [1]
print(remove_duplicates([]))                             # 0
d = [2, 2, 2, 2]
k = remove_duplicates(d)
print(k, d[:k])                                          # 1 [2]
```

```
Set + sort:   Time O(n log n) | Space O(n)
Delete loop:  Time O(n^2)     | Space O(1)
Two pointers: Time O(n)       | Space O(1)  ← preferred
```

## [D021. Sort Colors (Dutch flag)](../../../py-practice/13-dsa-problems/02-two-pointers/D021-sort-colors-dutch-flag.md)

**Q.**

Given an array with only `0`, `1`, `2` (red, white, blue), sort it in place so equal colors are adjacent in the order 0, 1, 2. Do not use the library sort.

```
Input:  nums = [2,0,2,1,1,0]
Output: [0,0,1,1,2,2]
```

**A.**

```python
# ============================================
# APPROACH 1: Counting sort — two passes
# O(n) time, O(1) space (only 3 counters)
# ============================================
def sort_colors_count(nums: list[int]) -> None:
    counts = [0, 0, 0]                                   # how many 0s, 1s, 2s
    for x in nums:                                       # pass 1: count
        counts[x] += 1                                   # tally
    i = 0                                                # write position
    for color, c in enumerate(counts):                   # pass 2: overwrite
        for _ in range(c):                               # c copies of this color
            nums[i] = color                              # write it
            i += 1                                       # next slot


# ============================================
# APPROACH 2: Dutch national flag ✅ PREFERRED (single pass)
# O(n) time, O(1) space
# ============================================
def sort_colors(nums: list[int]) -> None:
    lo, mid, hi = 0, 0, len(nums) - 1                    # boundaries of 0s / unknown / 2s
    while mid <= hi:                                     # until unknown zone is empty
        if nums[mid] == 0:                               # a 0 belongs on the left
            nums[lo], nums[mid] = nums[mid], nums[lo]    # swap into the 0-zone
            lo += 1                                      # 0-zone grows
            mid += 1                                     # swapped-in value is a known 1 (or same index)
        elif nums[mid] == 1:                             # a 1 is already in place
            mid += 1                                     # just move on
        else:                                            # a 2 belongs on the right
            nums[mid], nums[hi] = nums[hi], nums[mid]    # swap into the 2-zone
            hi -= 1                                      # 2-zone grows; do NOT advance mid (unknown value)


# ============================================
# TEST CASES
# ============================================
for fn in (sort_colors_count, sort_colors):              # both approaches
    a = [2, 0, 2, 1, 1, 0]                               # fresh input
    fn(a)                                                # sort in place
    print(fn.__name__, a)                                # [0, 0, 1, 1, 2, 2]

b = [2, 0, 1]
sort_colors(b)
print(b)                                                 # [0, 1, 2]
c = [0]
sort_colors(c)
print(c)                                                 # [0]
d = [1, 1, 1]
sort_colors(d)
print(d)                                                 # [1, 1, 1]
e = [2, 2, 1, 1, 0, 0]
sort_colors(e)
print(e)                                                 # [0, 0, 1, 1, 2, 2]
f: list[int] = []
sort_colors(f)
print(f)                                                 # []
```

```
Counting sort: Time O(n), two passes | Space O(1)
Dutch flag:    Time O(n), one pass   | Space O(1)  ← preferred
(Library sort: O(n log n) — not allowed here)
```

## [D022. Reverse String](../../../py-practice/13-dsa-problems/02-two-pointers/D022-reverse-string.md)

**Q.**

Reverse a list of characters `s` **in place** using O(1) extra memory.

```
Input:  s = ["h","e","l","l","o"]
Output: ["o","l","l","e","h"]
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — build a new list backwards
# O(n) time, O(n) space (not in place)
# ============================================
def reverse_new(s: list[str]) -> list[str]:
    out: list[str] = []                                  # new list
    for i in range(len(s) - 1, -1, -1):                  # walk from the end
        out.append(s[i])                                 # copy character
    return out                                           # reversed copy


# ============================================
# APPROACH 2: Two pointers ✅ PREFERRED (in place)
# O(n) time, O(1) space
# ============================================
def reverse_string(s: list[str]) -> None:
    left, right = 0, len(s) - 1                          # pointers at both ends
    while left < right:                                  # until they meet / cross
        s[left], s[right] = s[right], s[left]            # swap ends (tuple swap, no temp)
        left += 1                                        # move left inward
        right -= 1                                       # move right inward


# ============================================
# APPROACH 3: Recursion
# O(n) time, O(n) call-stack space
# ============================================
def reverse_rec(s: list[str], left: int = 0, right: int | None = None) -> None:
    if right is None:                                    # first call
        right = len(s) - 1                               # start at the end
    if left >= right:                                    # base case: met in the middle
        return                                           # done
    s[left], s[right] = s[right], s[left]                # swap ends
    reverse_rec(s, left + 1, right - 1)                  # solve the inner part


# ============================================
# TEST CASES
# ============================================
print(reverse_new(list("hello")))                        # ['o', 'l', 'l', 'e', 'h']
a = list("hello")
reverse_string(a)
print(a)                                                 # ['o', 'l', 'l', 'e', 'h']
b = list("Hannah!")
reverse_rec(b)
print("".join(b))                                        # !hannaH
c = ["a"]
reverse_string(c)
print(c)                                                 # ['a']
d: list[str] = []
reverse_string(d)
print(d)                                                 # []
e = list("ab")
reverse_string(e)
print(e)                                                 # ['b', 'a']
```

```
New list:     Time O(n) | Space O(n)
Two pointers: Time O(n) | Space O(1)  ← preferred
Recursion:    Time O(n) | Space O(n) stack (depth n/2)
```

## [D023. Squares of a Sorted Array](../../../py-practice/13-dsa-problems/02-two-pointers/D023-squares-of-a-sorted-array.md)

**Q.**

Given an integer array sorted in non-decreasing order (may contain negatives), return an array of the squares of each number, also sorted in non-decreasing order.

```
Input:  nums = [-4,-1,0,3,10]
Output: [0,1,9,16,100]
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — square then sort
# O(n log n) time, O(n) space
# ============================================
def sorted_squares_brute(nums: list[int]) -> list[int]:
    return sorted(x * x for x in nums)                   # square each, then sort


# ============================================
# APPROACH 2: Two pointers, fill from the end ✅ PREFERRED
# O(n) time, O(n) space (output)
# ============================================
def sorted_squares(nums: list[int]) -> list[int]:
    n = len(nums)                                        # length
    out = [0] * n                                        # result placeholder
    left, right = 0, n - 1                               # pointers at both ends
    for pos in range(n - 1, -1, -1):                     # fill from the largest slot down
        if abs(nums[left]) > abs(nums[right]):           # left end has the bigger magnitude
            out[pos] = nums[left] ** 2                   # place its square
            left += 1                                    # consume left
        else:                                            # right end is bigger (or equal)
            out[pos] = nums[right] ** 2                  # place its square
            right -= 1                                   # consume right
    return out                                           # sorted squares


# ============================================
# APPROACH 3: Split at zero and merge two sorted halves
# O(n) time, O(n) space
# ============================================
def sorted_squares_merge(nums: list[int]) -> list[int]:
    neg = [x * x for x in reversed([v for v in nums if v < 0])]  # squares of negatives, ascending
    pos = [x * x for x in nums if x >= 0]                # squares of non-negatives, ascending
    out: list[int] = []                                  # merged result
    i = j = 0                                            # pointers into neg / pos
    while i < len(neg) and j < len(pos):                 # merge step
        if neg[i] <= pos[j]:                             # smaller first
            out.append(neg[i]); i += 1                   # take from neg
        else:
            out.append(pos[j]); j += 1                   # take from pos
    return out + neg[i:] + pos[j:]                       # append leftovers


# ============================================
# TEST CASES
# ============================================
print(sorted_squares_brute([-4, -1, 0, 3, 10]))          # [0, 1, 9, 16, 100]
print(sorted_squares([-4, -1, 0, 3, 10]))                # [0, 1, 9, 16, 100]
print(sorted_squares_merge([-4, -1, 0, 3, 10]))          # [0, 1, 9, 16, 100]
print(sorted_squares([-7, -3, 2, 3, 11]))                # [4, 9, 9, 49, 121]
print(sorted_squares([-5, -4, -3]))                      # [9, 16, 25]  (all negative)
print(sorted_squares([1, 2, 3]))                         # [1, 4, 9]    (all positive)
print(sorted_squares([2]))                               # [4]
print(sorted_squares([]))                                # []
```

```
Square + sort: Time O(n log n) | Space O(n)
Two pointers:  Time O(n)       | Space O(n)  ← preferred (output array only)
Split + merge: Time O(n)       | Space O(n)
```
