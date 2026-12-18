# Binary Search Heap Backtracking Q&A

## Important scenario Q&A

**Q. Binary search hangs near the last two elements. What should your explanation include?**

**A.** State the interval convention and how each branch shrinks it. Test empty, singleton, absent-target and repeated-value cases.

## [D084. Binary Search](../../../py-practice/13-dsa-problems/09-binary-search-heap-backtracking/D084-binary-search.md)

**Q.**

Given a sorted (ascending) list of distinct integers `nums` and an integer `target`, return the index of `target`, or `-1` if it is not present. Must run in O(log n).

```
Input:  nums = [-1, 0, 3, 5, 9, 12], target = 9
Output: 4
```

**A.**

```python
from bisect import bisect_left  # stdlib binary search for the alternative

# ============================================
# APPROACH 1: Brute force linear scan — O(n) time, O(1) space
# ============================================
def search_linear(nums: list[int], target: int) -> int:
    for i, v in enumerate(nums):     # look at every element
        if v == target:              # found it
            return i                 # return its index
    return -1                        # never found

# ============================================
# APPROACH 2: Iterative binary search — O(log n) time, O(1) space ✅ PREFERRED
# ============================================
def search(nums: list[int], target: int) -> int:
    lo, hi = 0, len(nums) - 1        # inclusive search window
    while lo <= hi:                  # window still has elements
        mid = lo + (hi - lo) // 2    # middle index (overflow-safe habit)
        if nums[mid] == target:      # hit
            return mid               # return index
        if nums[mid] < target:       # target is in the right half
            lo = mid + 1             # drop mid and everything left
        else:                        # target is in the left half
            hi = mid - 1             # drop mid and everything right
    return -1                        # window empty -> not present

# ============================================
# APPROACH 3: Recursive — O(log n) time, O(log n) stack
# ============================================
def search_rec(nums: list[int], target: int, lo: int = 0, hi: int | None = None) -> int:
    if hi is None:                   # first call: default hi to last index
        hi = len(nums) - 1           # set the upper bound
    if lo > hi:                      # empty window
        return -1                    # not found
    mid = (lo + hi) // 2             # middle index
    if nums[mid] == target:          # hit
        return mid                   # done
    if nums[mid] < target:           # go right
        return search_rec(nums, target, mid + 1, hi)  # recurse on right half
    return search_rec(nums, target, lo, mid - 1)      # recurse on left half

# ============================================
# ALTERNATIVE: Pythonic — bisect_left from the standard library
# ============================================
def search_bisect(nums: list[int], target: int) -> int:
    i = bisect_left(nums, target)    # leftmost insertion point for target
    return i if i < len(nums) and nums[i] == target else -1  # confirm it is really there

# ============================================
# TEST CASES
# ============================================
print(search_linear([-1, 0, 3, 5, 9, 12], 9))   # 4
print(search([-1, 0, 3, 5, 9, 12], 9))          # 4
print(search_rec([-1, 0, 3, 5, 9, 12], 9))      # 4
print(search_bisect([-1, 0, 3, 5, 9, 12], 9))   # 4
print(search([-1, 0, 3, 5, 9, 12], 2))          # -1
print(search([5], 5))                           # 0
print(search([], 1))                            # -1
print(search([1, 2], 2))                        # 1
```

```
Linear:    Time O(n)     | Space O(1)
Iterative: Time O(log n) | Space O(1) ← preferred
Recursive: Time O(log n) | Space O(log n) — call stack
```

## [D085. Search in Rotated Sorted Array](../../../py-practice/13-dsa-problems/09-binary-search-heap-backtracking/D085-search-in-rotated-sorted-array.md)

**Q.**

A sorted list of distinct integers was rotated at an unknown pivot (e.g. `[0,1,2,4,5,6,7]` became `[4,5,6,7,0,1,2]`). Given the rotated list and a `target`, return its index or `-1`. Must run in O(log n).

```
Input:  nums = [4, 5, 6, 7, 0, 1, 2], target = 0
Output: 4
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — O(n) time, O(1) space (ignores the sorted structure)
# ============================================
def search_brute(nums: list[int], target: int) -> int:
    return nums.index(target) if target in nums else -1  # linear scan, then linear search again

# ============================================
# APPROACH 2: Modified binary search — O(log n) time, O(1) space ✅ PREFERRED
# ============================================
def search(nums: list[int], target: int) -> int:
    lo, hi = 0, len(nums) - 1                  # inclusive window
    while lo <= hi:                            # while window not empty
        mid = (lo + hi) // 2                   # middle index
        if nums[mid] == target:                # found it
            return mid                         # return index
        if nums[lo] <= nums[mid]:              # left half [lo..mid] is sorted
            if nums[lo] <= target < nums[mid]: # target lies inside the sorted left half
                hi = mid - 1                   # keep the left half
            else:                              # target must be on the right
                lo = mid + 1                   # keep the right half
        else:                                  # right half [mid..hi] is sorted
            if nums[mid] < target <= nums[hi]: # target lies inside the sorted right half
                lo = mid + 1                   # keep the right half
            else:                              # target must be on the left
                hi = mid - 1                   # keep the left half
    return -1                                  # not present

# ============================================
# ALTERNATIVE: Find pivot first, then bisect on the correct sorted part
# ============================================
from bisect import bisect_left  # standard-library binary search

def search_pivot(nums: list[int], target: int) -> int:
    lo, hi = 0, len(nums) - 1                  # window for pivot search
    while lo < hi:                             # find index of the smallest value
        mid = (lo + hi) // 2                   # middle index
        if nums[mid] > nums[hi]:               # min is to the right of mid
            lo = mid + 1                       # discard left including mid
        else:                                  # min is at mid or to its left
            hi = mid                           # keep mid
    pivot = lo                                 # index of the smallest element
    for a, b in ((0, pivot), (pivot, len(nums))):  # the two sorted slices
        i = bisect_left(nums, target, a, b)    # bisect inside this slice only
        if i < b and nums[i] == target:        # confirm exact match
            return i                           # return absolute index
    return -1                                  # not in either slice

# ============================================
# TEST CASES
# ============================================
print(search_brute([4, 5, 6, 7, 0, 1, 2], 0))   # 4
print(search([4, 5, 6, 7, 0, 1, 2], 0))         # 4
print(search_pivot([4, 5, 6, 7, 0, 1, 2], 0))   # 4
print(search([4, 5, 6, 7, 0, 1, 2], 3))         # -1
print(search([1], 0))                           # -1
print(search([1], 1))                           # 0
print(search([3, 1], 1))                        # 1
print(search([5, 1, 3], 5))                     # 0
print(search_pivot([5, 1, 3], 3))               # 2
```

```
Brute force: Time O(n)     | Space O(1)
Modified BS: Time O(log n) | Space O(1) ← preferred
Pivot + BS:  Time O(log n) | Space O(1)
```

## [D086. Find First and Last Position](../../../py-practice/13-dsa-problems/09-binary-search-heap-backtracking/D086-find-first-and-last-position.md)

**Q.**

Given a sorted list `nums` (may contain duplicates) and a `target`, return `[first_index, last_index]` of the target, or `[-1, -1]` if absent. Must run in O(log n).

```
Input:  nums = [5, 7, 7, 8, 8, 10], target = 8
Output: [3, 4]
```

**A.**

```python
from bisect import bisect_left, bisect_right  # stdlib boundary searches

# ============================================
# APPROACH 1: Brute force linear scan — O(n) time, O(1) space
# ============================================
def search_range_brute(nums: list[int], target: int) -> list[int]:
    first = last = -1                    # default when not found
    for i, v in enumerate(nums):         # scan every element
        if v == target:                  # match
            if first == -1:              # first time we see it
                first = i                # remember the first index
            last = i                     # keep updating the last index
    return [first, last]                 # result pair

# ============================================
# APPROACH 2: Two boundary binary searches — O(log n) time, O(1) space ✅ PREFERRED
# ============================================
def search_range(nums: list[int], target: int) -> list[int]:
    def lower_bound(x: int) -> int:      # first index with nums[i] >= x
        lo, hi = 0, len(nums)            # half-open window [lo, hi)
        while lo < hi:                   # until window collapses
            mid = (lo + hi) // 2         # middle index
            if nums[mid] < x:            # mid is too small
                lo = mid + 1             # answer is to the right
            else:                        # mid could be the answer
                hi = mid                 # keep mid in window
        return lo                        # insertion point

    left = lower_bound(target)           # first position of target (or where it would go)
    if left == len(nums) or nums[left] != target:  # target not present
        return [-1, -1]                  # not found
    right = lower_bound(target + 1) - 1  # first index > target, minus one (ints only)
    return [left, right]                 # both boundaries

# ============================================
# ALTERNATIVE: Pythonic — bisect_left and bisect_right
# ============================================
def search_range_bisect(nums: list[int], target: int) -> list[int]:
    lo = bisect_left(nums, target)       # first index of target
    hi = bisect_right(nums, target)      # one past the last index of target
    return [lo, hi - 1] if lo < hi else [-1, -1]  # empty slice means absent

# ============================================
# TEST CASES
# ============================================
print(search_range_brute([5, 7, 7, 8, 8, 10], 8))   # [3, 4]
print(search_range([5, 7, 7, 8, 8, 10], 8))         # [3, 4]
print(search_range_bisect([5, 7, 7, 8, 8, 10], 8))  # [3, 4]
print(search_range([5, 7, 7, 8, 8, 10], 6))         # [-1, -1]
print(search_range([], 0))                          # [-1, -1]
print(search_range([1], 1))                         # [0, 0]
print(search_range([2, 2, 2, 2], 2))                # [0, 3]
print(search_range([1, 2, 3], 4))                   # [-1, -1]
```

```
Brute force: Time O(n)     | Space O(1)
Two BS:      Time O(log n) | Space O(1) ← preferred
```

## [D087. Kth Largest Element (heap)](../../../py-practice/13-dsa-problems/09-binary-search-heap-backtracking/D087-kth-largest-element-heap.md)

**Q.**

Given an integer array `nums` and an integer `k`, return the kth largest element (by sorted order, duplicates counted).

```
Input:  nums = [3, 2, 1, 5, 6, 4], k = 2
Output: 5
```

**A.**

```python
import heapq  # built-in binary heap (min-heap)
import random  # for quickselect pivot


# ============================================
# APPROACH 1: Brute force — sort, O(n log n)
# ============================================
def kth_largest_sort(nums: list[int], k: int) -> int:
    return sorted(nums, reverse=True)[k - 1]  # descending order, pick index k-1


# ============================================
# APPROACH 2: Min-heap of size k — O(n log k) time, O(k) space ✅ PREFERRED
# ============================================
def kth_largest(nums: list[int], k: int) -> int:
    heap: list[int] = []  # will hold the k largest seen so far
    for x in nums:  # scan every number
        if len(heap) < k:  # heap not full yet
            heapq.heappush(heap, x)  # just add
        elif x > heap[0]:  # bigger than the smallest of the top-k
            heapq.heapreplace(heap, x)  # pop smallest and push x in one step
    return heap[0]  # root = kth largest


# ============================================
# APPROACH 3: Quickselect — O(n) average, O(n^2) worst
# ============================================
def kth_largest_quickselect(nums: list[int], k: int) -> int:
    target = len(nums) - k  # index of answer in ascending order

    def select(items: list[int], idx: int) -> int:
        pivot = random.choice(items)  # random pivot avoids worst case
        lows = [x for x in items if x < pivot]  # smaller than pivot
        highs = [x for x in items if x > pivot]  # larger than pivot
        equal_count = len(items) - len(lows) - len(highs)  # copies of pivot
        if idx < len(lows):  # answer lies in the lows
            return select(lows, idx)  # recurse left
        if idx < len(lows) + equal_count:  # answer equals the pivot
            return pivot  # found it
        return select(highs, idx - len(lows) - equal_count)  # recurse right

    return select(nums, target)  # start with the whole list


# Pythonic one-liner using the standard library
def kth_largest_nlargest(nums: list[int], k: int) -> int:
    return heapq.nlargest(k, nums)[-1]  # k largest, last one is the kth


# ============================================
# TEST CASES
# ============================================
print(kth_largest_sort([3, 2, 1, 5, 6, 4], 2))                  # 5
print(kth_largest([3, 2, 1, 5, 6, 4], 2))                       # 5
print(kth_largest([3, 2, 3, 1, 2, 4, 5, 5, 6], 4))              # 4
print(kth_largest_quickselect([3, 2, 3, 1, 2, 4, 5, 5, 6], 4))  # 4
print(kth_largest_nlargest([3, 2, 3, 1, 2, 4, 5, 5, 6], 4))     # 4
print(kth_largest([1], 1))                                      # 1
print(kth_largest([7, 7, 7], 2))                                # 7
```

```
Sort:        Time O(n log n) | Space O(n)
Min-heap k:  Time O(n log k) | Space O(k)   ← preferred
Quickselect: Time O(n) avg   | Space O(n) here (list comprehensions)
```

## [D088. Top K Frequent Elements](../../../py-practice/13-dsa-problems/09-binary-search-heap-backtracking/D088-top-k-frequent-elements.md)

**Q.**

Given an integer array and `k`, return the `k` most frequent elements (any order).

```
Input:  nums = [1, 1, 1, 2, 2, 3], k = 2
Output: [1, 2]
```

**A.**

```python
import heapq  # heap for top-k selection
from collections import Counter  # frequency counting


# ============================================
# APPROACH 1: Brute force — count, then sort by frequency, O(n log n)
# ============================================
def top_k_sort(nums: list[int], k: int) -> list[int]:
    freq: dict[int, int] = {}  # value -> count
    for x in nums:  # count manually
        freq[x] = freq.get(x, 0) + 1  # increment count
    ordered = sorted(freq, key=lambda v: freq[v], reverse=True)  # most frequent first
    return ordered[:k]  # first k values


# ============================================
# APPROACH 2: Heap — O(n log k) time
# ============================================
def top_k_heap(nums: list[int], k: int) -> list[int]:
    freq = Counter(nums)  # value -> count
    return heapq.nlargest(k, freq.keys(), key=freq.get)  # k keys with the largest counts


# ============================================
# APPROACH 3: Bucket sort — O(n) time, O(n) space ✅ PREFERRED
# ============================================
def top_k_frequent(nums: list[int], k: int) -> list[int]:
    freq = Counter(nums)  # value -> count
    buckets: list[list[int]] = [[] for _ in range(len(nums) + 1)]  # index = frequency
    for value, count in freq.items():  # place each value in its frequency bucket
        buckets[count].append(value)  # same count -> same bucket
    result: list[int] = []  # answer list
    for count in range(len(buckets) - 1, 0, -1):  # from highest frequency downward
        for value in buckets[count]:  # every value with this frequency
            result.append(value)  # take it
            if len(result) == k:  # collected k elements
                return result  # done
    return result  # fewer than k distinct values (not expected by constraints)


# Pythonic one-liner
def top_k_most_common(nums: list[int], k: int) -> list[int]:
    return [v for v, _ in Counter(nums).most_common(k)]  # most_common returns (value, count)


# ============================================
# TEST CASES
# ============================================
print(sorted(top_k_sort([1, 1, 1, 2, 2, 3], 2)))         # [1, 2]
print(sorted(top_k_heap([1, 1, 1, 2, 2, 3], 2)))         # [1, 2]
print(sorted(top_k_frequent([1, 1, 1, 2, 2, 3], 2)))     # [1, 2]
print(sorted(top_k_most_common([1, 1, 1, 2, 2, 3], 2)))  # [1, 2]
print(top_k_frequent([1], 1))                            # [1]
print(sorted(top_k_frequent([4, 4, 5, 5, 5, 6, 6, 6, 6], 2)))  # [5, 6]
print(top_k_frequent([-1, -1], 1))                       # [-1]
```

```
Sort:   Time O(n log n) | Space O(n)
Heap:   Time O(n log k) | Space O(n)
Bucket: Time O(n)       | Space O(n)   ← preferred
```

## [D089. Merge K Sorted Lists (heap)](../../../py-practice/13-dsa-problems/09-binary-search-heap-backtracking/D089-merge-k-sorted-lists-heap.md)

**Q.**

Given an array of `k` sorted linked lists, merge them into one sorted linked list and return its head.

```
Input:  lists = [1→4→5, 1→3→4, 2→6]
Output: 1 → 1 → 2 → 3 → 4 → 4 → 5 → 6
```

**A.**

```python
from __future__ import annotations  # allow ListNode self-reference in hints
import heapq  # min-heap
from dataclasses import dataclass  # compact node class


@dataclass
class ListNode:
    val: int  # value stored in node
    next: ListNode | None = None  # pointer to next node


def create_list(arr: list[int]) -> ListNode | None:
    dummy = ListNode(0)  # dummy head for easy building
    curr = dummy  # tail pointer
    for v in arr:  # for each value
        curr.next = ListNode(v)  # append new node
        curr = curr.next  # move tail
    return dummy.next  # real head (None if empty)


def to_string(head: ListNode | None) -> str:
    vals: list[str] = []  # collected values
    while head:  # walk the list
        vals.append(str(head.val))  # record value
        head = head.next  # advance
    return " → ".join(vals) if vals else "None"  # readable output


# ============================================
# APPROACH 1: Brute force — collect all, sort, rebuild — O(N log N)
# ============================================
def merge_brute(lists: list[ListNode | None]) -> ListNode | None:
    vals: list[int] = []  # every value from every list
    for head in lists:  # each list
        while head:  # walk it
            vals.append(head.val)  # collect value
            head = head.next  # advance
    return create_list(sorted(vals))  # sort and rebuild


# ============================================
# APPROACH 2: Min-heap — O(N log k) time, O(k) space ✅ PREFERRED
# ============================================
def merge_k_lists(lists: list[ListNode | None]) -> ListNode | None:
    heap: list[tuple[int, int, ListNode]] = []  # (value, list index, node)
    for i, head in enumerate(lists):  # seed heap with each list's head
        if head:  # skip empty lists
            heapq.heappush(heap, (head.val, i, head))  # index breaks ties (nodes aren't comparable)
    dummy = ListNode(0)  # dummy head of result
    tail = dummy  # tail pointer
    while heap:  # until all lists are consumed
        _, i, node = heapq.heappop(heap)  # smallest current node
        tail.next = node  # splice it in
        tail = node  # move tail
        if node.next:  # list still has nodes
            heapq.heappush(heap, (node.next.val, i, node.next))  # push its successor
    return dummy.next  # skip dummy


# ============================================
# APPROACH 3: Divide and conquer — pairwise merge, O(N log k), O(1) extra
# ============================================
def merge_two(a: ListNode | None, b: ListNode | None) -> ListNode | None:
    dummy = ListNode(0)  # dummy head
    tail = dummy  # tail pointer
    while a and b:  # both have nodes
        if a.val <= b.val:  # a is smaller
            tail.next, a = a, a.next  # attach a, advance a
        else:  # b is smaller
            tail.next, b = b, b.next  # attach b, advance b
        tail = tail.next  # move tail
    tail.next = a or b  # attach leftovers
    return dummy.next  # real head


def merge_divide(lists: list[ListNode | None]) -> ListNode | None:
    if not lists:  # nothing to merge
        return None  # empty result
    while len(lists) > 1:  # until one list remains
        merged = [  # merge neighbours pairwise
            merge_two(lists[i], lists[i + 1] if i + 1 < len(lists) else None)  # odd one pairs with None
            for i in range(0, len(lists), 2)  # step by 2
        ]
        lists = merged  # next round has half as many lists
    return lists[0]  # fully merged


# ============================================
# TEST CASES
# ============================================
def build() -> list[ListNode | None]:
    return [create_list([1, 4, 5]), create_list([1, 3, 4]), create_list([2, 6])]  # fresh lists each time


print(to_string(merge_brute(build())))     # 1 → 1 → 2 → 3 → 4 → 4 → 5 → 6
print(to_string(merge_k_lists(build())))   # 1 → 1 → 2 → 3 → 4 → 4 → 5 → 6
print(to_string(merge_divide(build())))    # 1 → 1 → 2 → 3 → 4 → 4 → 5 → 6
print(to_string(merge_k_lists([])))        # None
print(to_string(merge_k_lists([None])))    # None
print(to_string(merge_k_lists([None, create_list([0])])))  # 0
```

```
Brute force: Time O(N log N) | Space O(N)
Heap:        Time O(N log k) | Space O(k)   ← preferred
Divide&Conq: Time O(N log k) | Space O(1) extra (iterative)
N = total nodes, k = number of lists
```

## [D090. Subsets](../../../py-practice/13-dsa-problems/09-binary-search-heap-backtracking/D090-subsets.md)

**Q.**

Given an array of unique integers, return all possible subsets (the power set). The result must not contain duplicate subsets.

```
Input:  nums = [1, 2, 3]
Output: [[], [1], [2], [1,2], [3], [1,3], [2,3], [1,2,3]]  (any order)
```

**A.**

```python
from itertools import chain, combinations  # for the Pythonic alternative


# ============================================
# APPROACH 1: Iterative build — each new item doubles the list, O(n * 2^n)
# ============================================
def subsets_iterative(nums: list[int]) -> list[list[int]]:
    result: list[list[int]] = [[]]  # start with the empty subset
    for x in nums:  # for every number
        result += [s + [x] for s in result]  # copy all existing subsets and add x
    return result  # 2^n subsets


# ============================================
# APPROACH 2: Backtracking — O(n * 2^n) time, O(n) recursion depth ✅ PREFERRED
# ============================================
def subsets(nums: list[int]) -> list[list[int]]:
    result: list[list[int]] = []  # all subsets collected here
    path: list[int] = []  # current subset being built

    def backtrack(start: int) -> None:
        result.append(path[:])  # every path is a valid subset (copy it!)
        for i in range(start, len(nums)):  # choose next element from start onward
            path.append(nums[i])  # choose
            backtrack(i + 1)  # explore with later elements only
            path.pop()  # un-choose (backtrack)

    backtrack(0)  # begin at index 0
    return result  # all subsets


# ============================================
# APPROACH 3: Bitmask — bit i of mask says "include nums[i]"
# ============================================
def subsets_bitmask(nums: list[int]) -> list[list[int]]:
    n = len(nums)  # size
    return [  # one subset per mask
        [nums[i] for i in range(n) if mask >> i & 1]  # pick elements whose bit is set
        for mask in range(1 << n)  # masks 0 .. 2^n - 1
    ]


# Pythonic: itertools
def subsets_itertools(nums: list[int]) -> list[list[int]]:
    return [list(c) for c in chain.from_iterable(combinations(nums, r) for r in range(len(nums) + 1))]  # all sizes


# ============================================
# TEST CASES
# ============================================
print(subsets([1, 2, 3]))            # [[], [1], [1, 2], [1, 2, 3], [1, 3], [2], [2, 3], [3]]
print(subsets_iterative([1, 2, 3]))  # [[], [1], [2], [1, 2], [3], [1, 3], [2, 3], [1, 2, 3]]
print(subsets_bitmask([1, 2, 3]))    # [[], [1], [2], [1, 2], [3], [1, 3], [2, 3], [1, 2, 3]]
print(subsets_itertools([1, 2, 3]))  # [[], [1], [2], [3], [1, 2], [1, 3], [2, 3], [1, 2, 3]]
print(subsets([0]))                  # [[], [0]]
print(subsets([]))                   # [[]]
print(len(subsets(list(range(10)))))  # 1024
```

```
All approaches: Time O(n * 2^n) | Space O(n) extra (excluding output of size n * 2^n)
```

## [D091. Permutations](../../../py-practice/13-dsa-problems/09-binary-search-heap-backtracking/D091-permutations.md)

**Q.**

Given an array of distinct integers, return all possible permutations (any order).

```
Input:  nums = [1, 2, 3]
Output: [[1,2,3],[1,3,2],[2,1,3],[2,3,1],[3,1,2],[3,2,1]]
```

**A.**

```python
from itertools import permutations  # Pythonic alternative


# ============================================
# APPROACH 1: Recursive insertion — O(n * n!) time
# Insert the first element into every position of permutations of the rest
# ============================================
def permute_insert(nums: list[int]) -> list[list[int]]:
    if not nums:  # base case: one empty permutation
        return [[]]  # list containing the empty permutation
    result: list[list[int]] = []  # collected permutations
    for perm in permute_insert(nums[1:]):  # permutations of the remaining items
        for i in range(len(perm) + 1):  # every insertion position
            result.append(perm[:i] + [nums[0]] + perm[i:])  # insert first element at i
    return result  # all permutations


# ============================================
# APPROACH 2: Backtracking with used[] — O(n * n!) time, O(n) space ✅ PREFERRED
# ============================================
def permute(nums: list[int]) -> list[list[int]]:
    result: list[list[int]] = []  # all permutations
    path: list[int] = []  # permutation being built
    used = [False] * len(nums)  # which indices are already in path

    def backtrack() -> None:
        if len(path) == len(nums):  # complete permutation
            result.append(path[:])  # record a copy
            return  # go back
        for i in range(len(nums)):  # try every element
            if used[i]:  # already placed
                continue  # skip it
            used[i] = True  # choose
            path.append(nums[i])  # add to path
            backtrack()  # explore
            path.pop()  # un-choose
            used[i] = False  # free the index again

    backtrack()  # start recursion
    return result  # all n! permutations


# ============================================
# APPROACH 3: Swap in place — O(n * n!) time, no used[] array
# ============================================
def permute_swap(nums: list[int]) -> list[list[int]]:
    result: list[list[int]] = []  # collected permutations
    arr = nums[:]  # work on a copy

    def backtrack(first: int) -> None:
        if first == len(arr):  # all positions fixed
            result.append(arr[:])  # record copy
            return  # done with this branch
        for i in range(first, len(arr)):  # choose which element goes at 'first'
            arr[first], arr[i] = arr[i], arr[first]  # swap into position
            backtrack(first + 1)  # fix the next position
            arr[first], arr[i] = arr[i], arr[first]  # swap back

    backtrack(0)  # start at position 0
    return result  # all permutations


# ============================================
# TEST CASES
# ============================================
print(permute([1, 2, 3]))                 # [[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]
print(permute_insert([1, 2, 3]))          # [[1, 2, 3], [2, 1, 3], [2, 3, 1], [1, 3, 2], [3, 1, 2], [3, 2, 1]]
print(permute_swap([1, 2, 3]))            # [[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 2, 1], [3, 1, 2]]
print([list(p) for p in permutations([1, 2, 3])] == permute([1, 2, 3]))  # True
print(permute([0, 1]))                    # [[0, 1], [1, 0]]
print(permute([1]))                       # [[1]]
print(len(permute(list(range(6)))))       # 720
```

```
All approaches: Time O(n * n!) | Space O(n) extra (output itself is n * n!)
```

## [D092. Combination Sum](../../../py-practice/13-dsa-problems/09-binary-search-heap-backtracking/D092-combination-sum.md)

**Q.**

Given distinct positive integers `candidates` and a `target`, return all unique combinations that sum to `target`. Each number may be used unlimited times.

```
Input:  candidates = [2, 3, 6, 7], target = 7
Output: [[2, 2, 3], [7]]
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — try all candidates at every step, then dedupe
# Exponential and generates permutations of the same combination
# ============================================
def combination_sum_brute(candidates: list[int], target: int) -> list[list[int]]:
    found: set[tuple[int, ...]] = set()  # sorted tuples remove order duplicates

    def go(path: list[int], remaining: int) -> None:
        if remaining == 0:  # exact sum reached
            found.add(tuple(sorted(path)))  # normalise order
            return  # stop this branch
        if remaining < 0:  # overshoot
            return  # dead end
        for c in candidates:  # any candidate at any step
            go(path + [c], remaining - c)  # extend path

    go([], target)  # start with an empty path
    return sorted(list(t) for t in found)  # deterministic order


# ============================================
# APPROACH 2: Backtracking with start index + pruning ✅ PREFERRED
# Time O(N^(T/M)) where T = target, M = smallest candidate
# ============================================
def combination_sum(candidates: list[int], target: int) -> list[list[int]]:
    candidates = sorted(candidates)  # sorting enables early break
    result: list[list[int]] = []  # valid combinations
    path: list[int] = []  # current combination

    def backtrack(start: int, remaining: int) -> None:
        if remaining == 0:  # found a valid combination
            result.append(path[:])  # record a copy
            return  # stop here
        for i in range(start, len(candidates)):  # only candidates from 'start' on
            if candidates[i] > remaining:  # too big, and all later ones are bigger
                break  # prune the rest
            path.append(candidates[i])  # choose
            backtrack(i, remaining - candidates[i])  # i (not i+1): reuse allowed
            path.pop()  # un-choose

    backtrack(0, target)  # begin with the full target
    return result  # all combinations


# ============================================
# APPROACH 3: Bottom-up DP — combos for every sum 0..target
# ============================================
def combination_sum_dp(candidates: list[int], target: int) -> list[list[int]]:
    dp: list[list[list[int]]] = [[] for _ in range(target + 1)]  # dp[s] = combos summing to s
    dp[0] = [[]]  # one way to make 0: the empty combination
    for c in candidates:  # outer loop over coins prevents order duplicates
        for s in range(c, target + 1):  # unbounded: ascending sums
            for combo in dp[s - c]:  # extend every combo of the smaller sum
                dp[s].append(combo + [c])  # add c to it
    return dp[target]  # all combos for target


# ============================================
# TEST CASES
# ============================================
print(combination_sum_brute([2, 3, 6, 7], 7))   # [[2, 2, 3], [7]]
print(combination_sum([2, 3, 6, 7], 7))         # [[2, 2, 3], [7]]
print(combination_sum_dp([2, 3, 6, 7], 7))      # [[2, 2, 3], [7]]
print(combination_sum([2, 3, 5], 8))            # [[2, 2, 2, 2], [2, 3, 3], [3, 5]]
print(combination_sum([2], 1))                  # []
print(combination_sum([1], 3))                  # [[1, 1, 1]]
print(len(combination_sum([2, 3, 5], 30)))      # 21
```

```
Backtracking: Time O(N^(T/M)) worst case | Space O(T/M) recursion depth
DP:           Time O(T * N * output size)  | Space O(T * output size)
```

## [D093. N-Queens](../../../py-practice/13-dsa-problems/09-binary-search-heap-backtracking/D093-n-queens.md)

**Q.**

Place `n` queens on an `n x n` chessboard so that no two queens attack each other (same row, column, or diagonal). Return all distinct board configurations (`Q` = queen, `.` = empty).

```
Input:  n = 4
Output: [[".Q..","...Q","Q...","..Q."], ["..Q.","Q...","...Q",".Q.."]]
```

**A.**

```python
from itertools import permutations  # for the brute-force check


# ============================================
# APPROACH 1: Brute force — every column permutation, check diagonals, O(n! * n)
# (rows and columns are already unique in a permutation)
# ============================================
def solve_n_queens_brute(n: int) -> list[list[str]]:
    result: list[list[str]] = []  # valid boards
    for cols in permutations(range(n)):  # cols[r] = column of queen in row r
        if len({r + c for r, c in enumerate(cols)}) == n and len({r - c for r, c in enumerate(cols)}) == n:  # no shared diagonals
            result.append(["." * c + "Q" + "." * (n - c - 1) for c in cols])  # draw the board
    return result  # all solutions


# ============================================
# APPROACH 2: Backtracking with sets — ~O(n!) time, O(n) space ✅ PREFERRED
# ============================================
def solve_n_queens(n: int) -> list[list[str]]:
    result: list[list[str]] = []  # all valid boards
    cols: set[int] = set()  # occupied columns
    diag1: set[int] = set()  # occupied "\" diagonals (row - col constant)
    diag2: set[int] = set()  # occupied "/" diagonals (row + col constant)
    queens: list[int] = []  # queens[r] = column of the queen in row r

    def backtrack(row: int) -> None:
        if row == n:  # all rows filled
            result.append(["." * c + "Q" + "." * (n - c - 1) for c in queens])  # build board strings
            return  # solution recorded
        for col in range(n):  # try each column in this row
            if col in cols or (row - col) in diag1 or (row + col) in diag2:  # attacked?
                continue  # skip attacked squares
            cols.add(col); diag1.add(row - col); diag2.add(row + col)  # place queen
            queens.append(col)  # remember its column
            backtrack(row + 1)  # fill the next row
            queens.pop()  # remove queen
            cols.remove(col); diag1.remove(row - col); diag2.remove(row + col)  # undo marks

    backtrack(0)  # start at row 0
    return result  # all boards


# ============================================
# APPROACH 3: Bitmask — fastest, counts solutions (LeetCode 52 style)
# ============================================
def total_n_queens(n: int) -> int:
    full = (1 << n) - 1  # n bits set: all columns

    def go(cols: int, d1: int, d2: int) -> int:
        if cols == full:  # every row has a queen
            return 1  # one solution
        count = 0  # solutions in this branch
        free = full & ~(cols | d1 | d2)  # bits = safe columns in this row
        while free:  # for each safe column
            bit = free & -free  # lowest set bit
            free ^= bit  # remove it from candidates
            count += go(cols | bit, ((d1 | bit) << 1) & full, (d2 | bit) >> 1)  # shift diagonals for next row
        return count  # total

    return go(0, 0, 0)  # start with an empty board


# ============================================
# TEST CASES
# ============================================
print(solve_n_queens(4))                                  # [['.Q..', '...Q', 'Q...', '..Q.'], ['..Q.', 'Q...', '...Q', '.Q..']]
print(solve_n_queens_brute(4) == solve_n_queens(4))       # True
print(solve_n_queens(1))                                  # [['Q']]
print(len(solve_n_queens(2)), len(solve_n_queens(3)))     # 0 0
print(len(solve_n_queens(6)))                             # 4
print(len(solve_n_queens(8)))                             # 92
print(total_n_queens(8))                                  # 92
```

```
Brute force:  Time O(n! * n)  | Space O(n!)  (stores permutations lazily, O(n) at once)
Backtracking: Time ~O(n!)     | Space O(n)   ← preferred (heavy pruning in practice)
Bitmask:      Time ~O(n!)     | Space O(n)   (fastest constants)
```
