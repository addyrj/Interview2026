# Stack Queue Q&A

## Important scenario Q&A

**Q. A queue simulation needs both efficient ends and a size limit. What should be explicit?**

**A.** Use an appropriate deque or ring and define whether a full queue rejects or evicts. Test overflow and exact empty behavior.

## [D042. Valid Parentheses](../../../py-practice/13-dsa-problems/05-stack-queue/D042-valid-parentheses.md)

**Q.**

Given a string containing only `()[]{}`, determine whether it is valid: every opening bracket is closed by the same type, in the correct order.

```
Input:  s = "()[]{}"   Output: True
Input:  s = "(]"       Output: False
Input:  s = "([)]"     Output: False
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — repeatedly delete "()", "[]", "{}"
# O(n^2) time, O(n) space
# ============================================
def is_valid_brute(s: str) -> bool:
    prev = None                                 # remember the previous string
    while prev != s:                            # stop when nothing changes
        prev = s                                # snapshot current string
        s = s.replace("()", "").replace("[]", "").replace("{}", "")  # strip adjacent pairs
    return s == ""                              # valid only if everything vanished


# ============================================
# APPROACH 2: Stack with closing->opening map — O(n) time, O(n) space ✅ PREFERRED
# ============================================
def is_valid(s: str) -> bool:
    pairs = {")": "(", "]": "[", "}": "{"}      # closing -> expected opening
    stack: list[str] = []                       # holds unmatched openers
    for ch in s:                                # scan left to right
        if ch in pairs:                         # it's a closing bracket
            if not stack or stack.pop() != pairs[ch]:  # nothing to match, or wrong type
                return False                    # invalid immediately
        else:
            stack.append(ch)                    # opening bracket -> push
    return not stack                            # leftover openers mean invalid


# ============================================
# TEST CASES
# ============================================
for case in ["()[]{}", "(]", "([)]", "{[]}", "", "(", "]"]:   # mix of valid/invalid
    print(repr(case), is_valid_brute(case), is_valid(case))   # both must agree
# '()[]{}' True True
# '(]' False False
# '([)]' False False
# '{[]}' True True
# '' True True
# '(' False False
# ']' False False
```

```
Brute force: Time O(n^2) | Space O(n)
Stack:       Time O(n)   | Space O(n) ← preferred
```

## [D043. Min Stack](../../../py-practice/13-dsa-problems/05-stack-queue/D043-min-stack.md)

**Q.**

Design a stack supporting `push`, `pop`, `top` and `get_min` — all in O(1) time.

```
push(-2), push(0), push(-3)
get_min() -> -3
pop()
top()     -> 0
get_min() -> -2
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — get_min scans the stack
# push/pop/top O(1), get_min O(n)
# ============================================
class MinStackBrute:
    def __init__(self) -> None:
        self.data: list[int] = []               # plain stack

    def push(self, x: int) -> None:
        self.data.append(x)                     # O(1)

    def pop(self) -> None:
        self.data.pop()                         # O(1)

    def top(self) -> int:
        return self.data[-1]                    # O(1)

    def get_min(self) -> int:
        return min(self.data)                   # O(n) scan — too slow


# ============================================
# APPROACH 2: Stack of (value, min_so_far) pairs — all O(1) ✅ PREFERRED
# ============================================
class MinStack:
    def __init__(self) -> None:
        self.stack: list[tuple[int, int]] = []  # each entry: (value, current minimum)

    def push(self, x: int) -> None:
        cur_min = min(x, self.stack[-1][1]) if self.stack else x  # min including x
        self.stack.append((x, cur_min))         # store both together

    def pop(self) -> None:
        self.stack.pop()                        # min history pops with it

    def top(self) -> int:
        return self.stack[-1][0]                # value part of the top entry

    def get_min(self) -> int:
        return self.stack[-1][1]                # min part of the top entry


# ============================================
# TEST CASES
# ============================================
for cls in (MinStackBrute, MinStack):           # same test for both
    s = cls()                                   # fresh stack
    s.push(-2); s.push(0); s.push(-3)           # build up
    print(s.get_min())                          # -3
    s.pop()                                     # remove -3
    print(s.top())                              # 0
    print(s.get_min())                          # -2
```

```
Brute force: push/pop/top O(1), get_min O(n) | Space O(n)
Pair stack:  all operations O(1)             | Space O(n) ← preferred
```

## [D044. Implement Queue using Stacks](../../../py-practice/13-dsa-problems/05-stack-queue/D044-implement-queue-using-stacks.md)

**Q.**

Implement a FIFO queue (`push`, `pop`, `peek`, `empty`) using only stack operations (append / pop from the end of a list).

```
push(1), push(2)
peek()  -> 1
pop()   -> 1
empty() -> False
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — move everything on every push
# push O(n), pop/peek O(1)
# ============================================
class QueueBrute:
    def __init__(self) -> None:
        self.s: list[int] = []                  # main stack, front of queue on top

    def push(self, x: int) -> None:
        tmp: list[int] = []                     # helper stack
        while self.s:                           # unload everything
            tmp.append(self.s.pop())            # reverse into helper
        self.s.append(x)                        # new item goes to bottom
        while tmp:                              # reload everything
            self.s.append(tmp.pop())            # restore order, x is now at the back

    def pop(self) -> int:
        return self.s.pop()                     # front of queue is the top

    def peek(self) -> int:
        return self.s[-1]                       # front of queue

    def empty(self) -> bool:
        return not self.s                       # no items


# ============================================
# APPROACH 2: Two stacks, lazy transfer — amortized O(1) ✅ PREFERRED
# ============================================
class MyQueue:
    def __init__(self) -> None:
        self.inbox: list[int] = []              # new items arrive here
        self.outbox: list[int] = []             # items ready to leave, front on top

    def push(self, x: int) -> None:
        self.inbox.append(x)                    # O(1)

    def _shift(self) -> None:
        if not self.outbox:                     # only refill when empty
            while self.inbox:                   # pour all of inbox
                self.outbox.append(self.inbox.pop())  # reverses order -> FIFO

    def pop(self) -> int:
        self._shift()                           # make sure outbox has the front
        return self.outbox.pop()                # remove front

    def peek(self) -> int:
        self._shift()                           # make sure outbox has the front
        return self.outbox[-1]                  # look at front

    def empty(self) -> bool:
        return not self.inbox and not self.outbox  # both stacks empty


# ============================================
# TEST CASES
# ============================================
for cls in (QueueBrute, MyQueue):               # same test for both
    q = cls()                                   # fresh queue
    q.push(1); q.push(2); q.push(3)             # enqueue 1,2,3
    print(q.peek())                             # 1
    print(q.pop())                              # 1
    q.push(4)                                   # enqueue while outbox non-empty
    print(q.pop(), q.pop(), q.pop())            # 2 3 4
    print(q.empty())                            # True
```

```
Brute force: push O(n), pop/peek O(1) | Space O(n)
Two stacks:  push O(1), pop/peek amortized O(1), worst single pop O(n) | Space O(n) ← preferred
```

## [D045. Daily Temperatures](../../../py-practice/13-dsa-problems/05-stack-queue/D045-daily-temperatures.md)

**Q.**

Given daily temperatures, return an array where `answer[i]` is the number of days you must wait after day `i` for a warmer temperature. Use `0` if there is none.

```
Input:  [73, 74, 75, 71, 69, 72, 76, 73]
Output: [1, 1, 4, 2, 1, 1, 0, 0]
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — for each day scan forward
# O(n^2) time, O(1) extra space
# ============================================
def daily_temps_brute(temps: list[int]) -> list[int]:
    n = len(temps)                              # number of days
    ans = [0] * n                               # default: never warmer
    for i in range(n):                          # each day
        for j in range(i + 1, n):               # look at later days
            if temps[j] > temps[i]:             # first warmer day
                ans[i] = j - i                  # days to wait
                break                           # stop at the first one
    return ans                                  # result


# ============================================
# APPROACH 2: Monotonic decreasing stack — O(n) time, O(n) space ✅ PREFERRED
# ============================================
def daily_temperatures(temps: list[int]) -> list[int]:
    ans = [0] * len(temps)                      # default 0 for unresolved days
    stack: list[int] = []                       # indices awaiting a warmer day
    for i, t in enumerate(temps):               # scan days in order
        while stack and temps[stack[-1]] < t:   # today beats the waiting day(s)
            j = stack.pop()                     # resolve that earlier day
            ans[j] = i - j                      # wait = distance in days
        stack.append(i)                         # today now waits
    return ans                                  # leftovers stay 0


# ============================================
# TEST CASES
# ============================================
print(daily_temps_brute([73, 74, 75, 71, 69, 72, 76, 73]))   # [1, 1, 4, 2, 1, 1, 0, 0]
print(daily_temperatures([73, 74, 75, 71, 69, 72, 76, 73]))  # [1, 1, 4, 2, 1, 1, 0, 0]
print(daily_temperatures([30, 40, 50, 60]))                  # [1, 1, 1, 0]
print(daily_temperatures([30, 60, 90]))                      # [1, 1, 0]
print(daily_temperatures([90, 80, 70]))                      # [0, 0, 0]
print(daily_temperatures([]))                                # []
```

```
Brute force: Time O(n^2) | Space O(1) extra
Stack:       Time O(n)   | Space O(n) ← preferred
```

## [D046. Next Greater Element](../../../py-practice/13-dsa-problems/05-stack-queue/D046-next-greater-element.md)

**Q.**

For each element of an array, find the next element to its right that is strictly greater. If none exists, use `-1`.

```
Input:  [4, 5, 2, 25]
Output: [5, 25, 25, -1]
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — scan right for each element
# O(n^2) time, O(1) extra space
# ============================================
def nge_brute(nums: list[int]) -> list[int]:
    res = [-1] * len(nums)                      # default -1
    for i in range(len(nums)):                  # each element
        for j in range(i + 1, len(nums)):       # look to the right
            if nums[j] > nums[i]:               # first greater
                res[i] = nums[j]                # record value
                break                           # stop at the first
    return res                                  # result


# ============================================
# APPROACH 2: Monotonic stack (right to left) — O(n) time, O(n) space ✅ PREFERRED
# ============================================
def next_greater(nums: list[int]) -> list[int]:
    res = [-1] * len(nums)                      # default -1
    stack: list[int] = []                       # candidate greater values
    for i in range(len(nums) - 1, -1, -1):      # right to left
        while stack and stack[-1] <= nums[i]:   # candidates not greater are useless
            stack.pop()                         # discard them
        if stack:                               # a greater element exists
            res[i] = stack[-1]                  # nearest one is on top
        stack.append(nums[i])                   # current is a candidate for the left
    return res                                  # result


# ============================================
# APPROACH 3: Circular array (LeetCode #503) — loop twice
# ============================================
def next_greater_circular(nums: list[int]) -> list[int]:
    n = len(nums)                               # length
    res = [-1] * n                              # default -1
    stack: list[int] = []                       # indices waiting for a greater value
    for i in range(2 * n):                      # pass over the array twice
        while stack and nums[stack[-1]] < nums[i % n]:  # current resolves waiting ones
            res[stack.pop()] = nums[i % n]      # set their answer
        if i < n:                               # only push in the first pass
            stack.append(i)                     # wait for a greater value
    return res                                  # result


# ============================================
# TEST CASES
# ============================================
print(nge_brute([4, 5, 2, 25]))                 # [5, 25, 25, -1]
print(next_greater([4, 5, 2, 25]))              # [5, 25, 25, -1]
print(next_greater([13, 7, 6, 12]))             # [-1, 12, 12, -1]
print(next_greater([3, 3, 3]))                  # [-1, -1, -1]
print(next_greater([]))                         # []
print(next_greater_circular([1, 2, 1]))         # [2, -1, 2]
```

```
Brute force: Time O(n^2) | Space O(1) extra
Stack:       Time O(n)   | Space O(n) ← preferred
Circular:    Time O(n)   | Space O(n)
```

## [D047. Evaluate Reverse Polish Notation](../../../py-practice/13-dsa-problems/05-stack-queue/D047-evaluate-reverse-polish-notation.md)

**Q.**

Evaluate an arithmetic expression in Reverse Polish Notation. Valid operators are `+ - * /`. Division truncates toward zero.

```
Input:  ["2", "1", "+", "3", "*"]   Output: 9    ((2 + 1) * 3)
Input:  ["4", "13", "5", "/", "+"]  Output: 6    (4 + (13 / 5))
```

**A.**

```python
import operator                                 # function versions of + - *


# ============================================
# APPROACH 1: Brute force — repeatedly find the first operator and collapse
# O(n^2) time, O(n) space
# ============================================
def eval_rpn_brute(tokens: list[str]) -> int:
    ops = {"+", "-", "*", "/"}                  # operator set
    toks = tokens[:]                            # copy, don't mutate input
    while len(toks) > 1:                        # until one value remains
        i = next(k for k, t in enumerate(toks) if t in ops)  # first operator position
        a, b = int(toks[i - 2]), int(toks[i - 1])  # its two operands
        if toks[i] == "+": r = a + b            # add
        elif toks[i] == "-": r = a - b          # subtract
        elif toks[i] == "*": r = a * b          # multiply
        else: r = int(a / b)                    # divide, truncate toward zero
        toks[i - 2:i + 1] = [str(r)]            # replace 3 tokens with the result
    return int(toks[0])                         # final value


# ============================================
# APPROACH 2: Stack — O(n) time, O(n) space ✅ PREFERRED
# ============================================
def eval_rpn(tokens: list[str]) -> int:
    stack: list[int] = []                       # operand stack
    ops = {                                     # operator -> function
        "+": operator.add,                      # a + b
        "-": operator.sub,                      # a - b
        "*": operator.mul,                      # a * b
        "/": lambda a, b: int(a / b),           # truncate toward zero (// would floor)
    }
    for tok in tokens:                          # left to right
        if tok in ops:                          # operator
            b = stack.pop()                     # right operand comes off first
            a = stack.pop()                     # then the left operand
            stack.append(ops[tok](a, b))        # push result
        else:
            stack.append(int(tok))              # number (handles "-11" too)
    return stack[0]                             # single value left


# ============================================
# TEST CASES
# ============================================
print(eval_rpn_brute(["2", "1", "+", "3", "*"]))                  # 9
print(eval_rpn(["2", "1", "+", "3", "*"]))                        # 9
print(eval_rpn(["4", "13", "5", "/", "+"]))                       # 6
print(eval_rpn(["10", "6", "9", "3", "+", "-11", "*", "/", "*", "17", "+", "5", "+"]))  # 22
print(eval_rpn(["7", "-2", "/"]))                                 # -3
print(eval_rpn(["5"]))                                            # 5
```

```
Brute force: Time O(n^2) | Space O(n)
Stack:       Time O(n)   | Space O(n) ← preferred
```

## [D048. Largest Rectangle in Histogram](../../../py-practice/13-dsa-problems/05-stack-queue/D048-largest-rectangle-in-histogram.md)

**Q.**

Given bar heights of a histogram (each bar has width 1), return the area of the largest rectangle that fits inside it.

```
Input:  heights = [2, 1, 5, 6, 2, 3]
Output: 10   (bars of height 5 and 6 -> 5 * 2)
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — expand from every bar
# O(n^2) time, O(1) space
# ============================================
def largest_rect_brute(heights: list[int]) -> int:
    best = 0                                    # best area so far
    for i, h in enumerate(heights):             # treat each bar as the limiting height
        left = i                                # extend left while bars are >= h
        while left > 0 and heights[left - 1] >= h:  # taller or equal neighbour
            left -= 1                           # move left boundary
        right = i                               # extend right while bars are >= h
        while right < len(heights) - 1 and heights[right + 1] >= h:  # taller or equal neighbour
            right += 1                          # move right boundary
        best = max(best, h * (right - left + 1))  # area = height * width
    return best                                 # answer


# ============================================
# APPROACH 2: Monotonic increasing stack — O(n) time, O(n) space ✅ PREFERRED
# ============================================
def largest_rectangle_area(heights: list[int]) -> int:
    stack: list[int] = []                       # indices with increasing heights
    best = 0                                    # best area so far
    for i, h in enumerate(heights + [0]):       # sentinel 0 flushes the stack at the end
        while stack and heights[stack[-1]] > h:  # current bar is shorter -> resolve taller ones
            height = heights[stack.pop()]       # height of the popped bar
            left = stack[-1] if stack else -1   # first smaller bar on the left
            width = i - left - 1                # span between the two smaller bars
            best = max(best, height * width)    # candidate area
        stack.append(i)                         # push current index
    return best                                 # answer


# ============================================
# TEST CASES
# ============================================
print(largest_rect_brute([2, 1, 5, 6, 2, 3]))           # 10
print(largest_rectangle_area([2, 1, 5, 6, 2, 3]))       # 10
print(largest_rectangle_area([2, 4]))                   # 4
print(largest_rectangle_area([1, 1, 1, 1]))             # 4
print(largest_rectangle_area([5]))                      # 5
print(largest_rectangle_area([6, 5, 4, 3]))             # 12
print(largest_rectangle_area([]))                       # 0
```

```
Brute force: Time O(n^2) | Space O(1)
Stack:       Time O(n)   | Space O(n) ← preferred
```

## [D049. Decode String](../../../py-practice/13-dsa-problems/05-stack-queue/D049-decode-string.md)

**Q.**

Decode a string encoded as `k[encoded]`, meaning `encoded` repeated `k` times. Encodings can be nested.

```
Input:  "3[a]2[bc]"      Output: "aaabcbc"
Input:  "3[a2[c]]"       Output: "accaccacc"
Input:  "2[abc]3[cd]ef"  Output: "abcabccdcdcdef"
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — repeatedly expand the innermost k[...]
# O(n * depth) time, O(n) space
# ============================================
import re                                       # regex for innermost brackets


def decode_brute(s: str) -> str:
    pattern = re.compile(r"(\d+)\[([a-z]*)\]")  # innermost: digits [ letters-only ]
    while True:                                 # until nothing left to expand
        new = pattern.sub(lambda m: m.group(2) * int(m.group(1)), s)  # expand all innermost
        if new == s:                            # no change -> fully decoded
            return new                          # done
        s = new                                 # repeat with the expanded string


# ============================================
# APPROACH 2: Stack of (prev_string, count) — O(output) time ✅ PREFERRED
# ============================================
def decode_string(s: str) -> str:
    stack: list[tuple[str, int]] = []           # saved (string before '[', repeat count)
    cur = ""                                    # string being built
    num = 0                                     # number being read (may be multi-digit)
    for ch in s:                                # scan characters
        if ch.isdigit():                        # part of a number
            num = num * 10 + int(ch)            # build multi-digit counts like 12
        elif ch == "[":                         # start of a group
            stack.append((cur, num))            # save context
            cur, num = "", 0                    # start fresh inside the brackets
        elif ch == "]":                         # end of a group
            prev, k = stack.pop()               # restore context
            cur = prev + cur * k                # repeat group and append to previous
        else:
            cur += ch                           # normal letter
    return cur                                  # fully decoded string


# ============================================
# TEST CASES
# ============================================
print(decode_brute("3[a2[c]]"))                 # accaccacc
print(decode_string("3[a]2[bc]"))               # aaabcbc
print(decode_string("3[a2[c]]"))                # accaccacc
print(decode_string("2[abc]3[cd]ef"))           # abcabccdcdcdef
print(decode_string("abc"))                     # abc
print(len(decode_string("10[a]")))              # 10
print(decode_string("2[a2[b]]c"))               # abbabbc
```

```
Brute force: Time O(n * depth) | Space O(n)
Stack:       Time O(output length) | Space O(n) ← preferred
```

## [D050. Implement LRU-style Queue with deque](../../../py-practice/13-dsa-problems/05-stack-queue/D050-implement-lru-style-queue-with-deque.md)

**Q.**

Build a fixed-capacity "recently used" queue. `access(x)` marks `x` as most recently used (adding it if new). When capacity is exceeded, the least recently used item is evicted and returned. Implement it with `collections.deque`, then improve it to O(1).

```
cap = 3
access(1), access(2), access(3)   -> order [1, 2, 3]
access(1)                          -> order [2, 3, 1]
access(4)                          -> evicts 2, order [3, 1, 4]
```

**A.**

```python
from collections import deque, OrderedDict      # deque for brute, OrderedDict for O(1)
from typing import Optional                     # evicted item may be None


# ============================================
# APPROACH 1: deque + remove — O(n) access, simple
# ============================================
class LRUQueue:
    def __init__(self, capacity: int) -> None:
        self.cap = capacity                     # max items kept
        self.q: deque[int] = deque()            # left = LRU, right = MRU

    def access(self, x: int) -> Optional[int]:
        if x in self.q:                         # O(n) membership test
            self.q.remove(x)                    # O(n) remove from the middle
        self.q.append(x)                        # x becomes most recent
        if len(self.q) > self.cap:              # over capacity
            return self.q.popleft()             # evict least recent, O(1)
        return None                             # nothing evicted

    def order(self) -> list[int]:
        return list(self.q)                     # LRU -> MRU snapshot


# ============================================
# APPROACH 2: OrderedDict — O(1) access ✅ PREFERRED
# ============================================
class LRUQueueFast:
    def __init__(self, capacity: int) -> None:
        self.cap = capacity                     # max items kept
        self.d: OrderedDict[int, None] = OrderedDict()  # keys keep order, values unused

    def access(self, x: int) -> Optional[int]:
        if x in self.d:                         # O(1) membership
            self.d.move_to_end(x)               # O(1) mark most recent
        else:
            self.d[x] = None                    # insert new at the end
        if len(self.d) > self.cap:              # over capacity
            old, _ = self.d.popitem(last=False)  # O(1) pop least recent
            return old                          # report the evicted item
        return None                             # nothing evicted

    def order(self) -> list[int]:
        return list(self.d)                     # LRU -> MRU snapshot


# ============================================
# TEST CASES
# ============================================
for cls in (LRUQueue, LRUQueueFast):            # same test for both
    q = cls(3)                                  # capacity 3
    for x in (1, 2, 3):                         # fill up
        q.access(x)                             # no evictions
    print(q.order())                            # [1, 2, 3]
    q.access(1)                                 # refresh 1
    print(q.order())                            # [2, 3, 1]
    print(q.access(4), q.order())               # 2 [3, 1, 4]
    print(q.access(3), q.order())               # None [1, 4, 3]
```

```
deque + remove: access O(n), evict O(1) | Space O(capacity)
OrderedDict:    access O(1), evict O(1) | Space O(capacity) ← preferred
```

## [D051. Design Circular Queue](../../../py-practice/13-dsa-problems/05-stack-queue/D051-design-circular-queue.md)

**Q.**

Design a fixed-size circular queue (ring buffer) with `en_queue`, `de_queue`, `front`, `rear`, `is_empty`, `is_full`. Reuse freed slots — no shifting elements.

```
q = CircularQueue(3)
en_queue(1), en_queue(2), en_queue(3) -> True True True
en_queue(4) -> False (full)
de_queue()  -> True
en_queue(4) -> True   (reuses freed slot)
rear()      -> 4
```

**A.**

```python
# ============================================
# APPROACH 1: Brute force — list with pop(0) / append
# en_queue O(1), de_queue O(n) because pop(0) shifts everything
# ============================================
class CircularQueueBrute:
    def __init__(self, k: int) -> None:
        self.k = k                              # capacity
        self.items: list[int] = []              # plain list as queue

    def en_queue(self, v: int) -> bool:
        if len(self.items) == self.k:           # full
            return False                        # reject
        self.items.append(v)                    # add at back
        return True                             # success

    def de_queue(self) -> bool:
        if not self.items:                      # empty
            return False                        # nothing to remove
        self.items.pop(0)                       # O(n) shift
        return True                             # success

    def front(self) -> int:
        return self.items[0] if self.items else -1  # -1 when empty

    def rear(self) -> int:
        return self.items[-1] if self.items else -1  # -1 when empty

    def is_empty(self) -> bool:
        return not self.items                   # no items

    def is_full(self) -> bool:
        return len(self.items) == self.k        # at capacity


# ============================================
# APPROACH 2: Fixed array + head + size — all O(1) ✅ PREFERRED
# ============================================
class CircularQueue:
    def __init__(self, k: int) -> None:
        self.k = k                              # capacity
        self.buf: list[int] = [0] * k           # preallocated ring buffer
        self.head = 0                           # index of the front element
        self.size = 0                           # current number of items

    def en_queue(self, v: int) -> bool:
        if self.is_full():                      # no space
            return False                        # reject
        self.buf[(self.head + self.size) % self.k] = v  # write at wrapped tail slot
        self.size += 1                          # one more item
        return True                             # success

    def de_queue(self) -> bool:
        if self.is_empty():                     # nothing to remove
            return False                        # reject
        self.head = (self.head + 1) % self.k    # move head forward, wrapping
        self.size -= 1                          # one less item
        return True                             # success

    def front(self) -> int:
        return -1 if self.is_empty() else self.buf[self.head]  # front item

    def rear(self) -> int:
        return -1 if self.is_empty() else self.buf[(self.head + self.size - 1) % self.k]  # last item

    def is_empty(self) -> bool:
        return self.size == 0                   # no items

    def is_full(self) -> bool:
        return self.size == self.k              # at capacity


# ============================================
# TEST CASES
# ============================================
for cls in (CircularQueueBrute, CircularQueue): # same test for both
    q = cls(3)                                  # capacity 3
    print(q.en_queue(1), q.en_queue(2), q.en_queue(3))  # True True True
    print(q.en_queue(4))                        # False
    print(q.rear(), q.is_full())                # 3 True
    print(q.de_queue())                         # True
    print(q.en_queue(4))                        # True
    print(q.front(), q.rear())                  # 2 4
    print(q.de_queue(), q.de_queue(), q.de_queue(), q.de_queue())  # True True True False
    print(q.front(), q.rear(), q.is_empty())    # -1 -1 True
```

```
Brute force (list.pop(0)): en_queue O(1), de_queue O(n) | Space O(k)
Ring buffer:               all operations O(1)          | Space O(k) ← preferred
```
