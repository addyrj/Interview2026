# Linked List Q&A

## Important scenario Q&A

**Q. Two linked lists share a tail and a merge produces a cycle. What assumption is needed?**

**A.** State whether inputs are disjoint. If they may overlap, detect shared nodes or construct an owning result without rewiring them twice.

## [D032. Reverse Linked List](../../../py-practice/13-dsa-problems/04-linked-list/D032-reverse-linked-list.md)

**Q.**

Given the head of a singly linked list, reverse the list and return the new head.

```
Input:  1 → 2 → 3 → 4 → 5
Output: 5 → 4 → 3 → 2 → 1
```

**A.**

```python
from __future__ import annotations             # allow ListNode self-reference in hints
from typing import Optional                    # for Optional[ListNode]


class ListNode:
    def __init__(self, val: int = 0, next: Optional[ListNode] = None) -> None:
        self.val = val                         # value stored in node
        self.next = next                       # pointer to next node


def create_list(arr: list[int]) -> Optional[ListNode]:
    dummy = ListNode()                         # dummy head simplifies building
    curr = dummy                               # tail pointer
    for v in arr:                              # go through each value
        curr.next = ListNode(v)                # append new node
        curr = curr.next                       # move tail forward
    return dummy.next                          # real head (None if arr empty)


def print_list(head: Optional[ListNode]) -> str:
    vals: list[str] = []                       # collect values as text
    while head:                                # walk the list
        vals.append(str(head.val))             # store current value
        head = head.next                       # advance
    return " → ".join(vals) if vals else "None"  # readable output


# ============================================
# APPROACH 1: Brute force — copy values to a list, rebuild reversed
# O(n) time, O(n) space
# ============================================
def reverse_brute(head: Optional[ListNode]) -> Optional[ListNode]:
    vals: list[int] = []                       # all values
    while head:                                # read the list
        vals.append(head.val)                  # store value
        head = head.next                       # advance
    return create_list(vals[::-1])             # build new list from reversed values


# ============================================
# APPROACH 2: Iterative pointer flip — O(n) time, O(1) space  PREFERRED
# ============================================
def reverse_list(head: Optional[ListNode]) -> Optional[ListNode]:
    prev: Optional[ListNode] = None            # new tail will point to None
    curr = head                                # node being processed
    while curr:                                # until the end
        nxt = curr.next                        # save next before breaking the link
        curr.next = prev                       # reverse the pointer
        prev = curr                            # prev moves to current
        curr = nxt                             # curr moves to saved next
    return prev                                # prev is the new head


# ============================================
# APPROACH 3: Recursive — O(n) time, O(n) call stack
# ============================================
def reverse_recursive(head: Optional[ListNode]) -> Optional[ListNode]:
    if head is None or head.next is None:      # empty or single node: already reversed
        return head                            # nothing to do
    new_head = reverse_recursive(head.next)    # reverse the rest; returns its new head
    head.next.next = head                      # make the next node point back to head
    head.next = None                           # head becomes the tail
    return new_head                            # new head bubbles up unchanged


# ============================================
# TEST CASES
# ============================================
print(print_list(reverse_brute(create_list([1, 2, 3, 4, 5]))))      # 5 → 4 → 3 → 2 → 1
print(print_list(reverse_list(create_list([1, 2, 3, 4, 5]))))       # 5 → 4 → 3 → 2 → 1
print(print_list(reverse_recursive(create_list([1, 2, 3, 4, 5]))))  # 5 → 4 → 3 → 2 → 1
print(print_list(reverse_list(create_list([1, 2]))))                # 2 → 1
print(print_list(reverse_list(create_list([7]))))                   # 7
print(print_list(reverse_list(create_list([]))))                    # None
```

```
Brute force: Time O(n) | Space O(n)
Iterative:   Time O(n) | Space O(1)  <- preferred
Recursive:   Time O(n) | Space O(n) — call stack (Python limit ~1000 frames!)
```

## [D033. Merge Two Sorted Lists](../../../py-practice/13-dsa-problems/04-linked-list/D033-merge-two-sorted-lists.md)

**Q.**

Given the heads of two sorted linked lists, merge them into one sorted list by splicing together the existing nodes. Return the head of the merged list.

```
Input:  l1 = 1 → 2 → 4, l2 = 1 → 3 → 4
Output: 1 → 1 → 2 → 3 → 4 → 4
```

**A.**

```python
from __future__ import annotations             # allow ListNode self-reference in hints
from typing import Optional                    # for Optional[ListNode]


class ListNode:
    def __init__(self, val: int = 0, next: Optional[ListNode] = None) -> None:
        self.val = val                         # value stored in node
        self.next = next                       # pointer to next node


def create_list(arr: list[int]) -> Optional[ListNode]:
    dummy = ListNode()                         # dummy head simplifies building
    curr = dummy                               # tail pointer
    for v in arr:                              # go through each value
        curr.next = ListNode(v)                # append new node
        curr = curr.next                       # move tail forward
    return dummy.next                          # real head (None if arr empty)


def print_list(head: Optional[ListNode]) -> str:
    vals: list[str] = []                       # collect values as text
    while head:                                # walk the list
        vals.append(str(head.val))             # store current value
        head = head.next                       # advance
    return " → ".join(vals) if vals else "None"  # readable output


# ============================================
# APPROACH 1: Brute force — collect, sort, rebuild
# O(n log n) time, O(n) space (ignores that lists are sorted)
# ============================================
def merge_brute(l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
    vals: list[int] = []                       # all values together
    for node in (l1, l2):                      # process both lists
        while node:                            # walk each list
            vals.append(node.val)              # collect value
            node = node.next                   # advance
    return create_list(sorted(vals))           # sort and rebuild


# ============================================
# APPROACH 2: Iterative two-pointer with dummy — O(n+m) time, O(1) space  PREFERRED
# ============================================
def merge_two_lists(l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
    dummy = ListNode(-1)                       # dummy avoids special-casing the head
    tail = dummy                               # tail of merged list
    while l1 and l2:                           # both lists still have nodes
        if l1.val <= l2.val:                   # <= keeps the merge stable
            tail.next = l1                     # attach l1 node
            l1 = l1.next                       # advance l1
        else:
            tail.next = l2                     # attach l2 node
            l2 = l2.next                       # advance l2
        tail = tail.next                       # move tail to the attached node
    tail.next = l1 or l2                       # attach whichever list has leftovers
    return dummy.next                          # skip dummy


# ============================================
# APPROACH 3: Recursive — O(n+m) time, O(n+m) stack
# ============================================
def merge_recursive(l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
    if l1 is None:                             # l1 empty -> rest is l2
        return l2                              # return l2
    if l2 is None:                             # l2 empty -> rest is l1
        return l1                              # return l1
    if l1.val <= l2.val:                       # l1 head is smaller
        l1.next = merge_recursive(l1.next, l2) # merge the rest after l1
        return l1                              # l1 heads this merge
    l2.next = merge_recursive(l1, l2.next)     # else l2 head is smaller
    return l2                                  # l2 heads this merge


# ============================================
# TEST CASES
# ============================================
print(print_list(merge_brute(create_list([1, 2, 4]), create_list([1, 3, 4]))))      # 1 → 1 → 2 → 3 → 4 → 4
print(print_list(merge_two_lists(create_list([1, 2, 4]), create_list([1, 3, 4]))))  # 1 → 1 → 2 → 3 → 4 → 4
print(print_list(merge_recursive(create_list([1, 2, 4]), create_list([1, 3, 4]))))  # 1 → 1 → 2 → 3 → 4 → 4
print(print_list(merge_two_lists(create_list([]), create_list([]))))                # None
print(print_list(merge_two_lists(create_list([]), create_list([0]))))               # 0
print(print_list(merge_two_lists(create_list([5, 6]), create_list([1, 2, 3]))))     # 1 → 2 → 3 → 5 → 6
```

```
Brute force: Time O((n+m) log(n+m)) | Space O(n+m)
Iterative:   Time O(n+m)            | Space O(1)  <- preferred
Recursive:   Time O(n+m)            | Space O(n+m) — call stack
```

## [D034. Linked List Cycle](../../../py-practice/13-dsa-problems/04-linked-list/D034-linked-list-cycle.md)

**Q.**

Given the head of a linked list, return `True` if the list has a cycle (some node's `next` points back to an earlier node), else `False`.

```
Input:  3 → 2 → 0 → -4, with -4.next pointing back to 2
Output: True
```

**A.**

```python
from __future__ import annotations             # allow ListNode self-reference in hints
from typing import Optional                    # for Optional[ListNode]


class ListNode:
    def __init__(self, val: int = 0, next: Optional[ListNode] = None) -> None:
        self.val = val                         # value stored in node
        self.next = next                       # pointer to next node


def create_list(arr: list[int], pos: int = -1) -> Optional[ListNode]:
    dummy = ListNode()                         # dummy head simplifies building
    curr = dummy                               # tail pointer
    nodes: list[ListNode] = []                 # keep nodes so we can link a cycle
    for v in arr:                              # go through each value
        curr.next = ListNode(v)                # append new node
        curr = curr.next                       # move tail forward
        nodes.append(curr)                     # remember it
    if pos >= 0 and nodes:                     # pos = index the tail links back to
        nodes[-1].next = nodes[pos]            # create the cycle
    return dummy.next                          # real head


# ============================================
# APPROACH 1: Brute force — hash set of visited nodes
# O(n) time, O(n) space
# ============================================
def has_cycle_set(head: Optional[ListNode]) -> bool:
    seen: set[int] = set()                     # ids of visited nodes
    while head:                                # walk until the end
        if id(head) in seen:                   # seen this node before -> cycle
            return True                        # cycle found
        seen.add(id(head))                     # mark visited
        head = head.next                       # advance
    return False                               # reached None -> no cycle


# ============================================
# APPROACH 2: Floyd's slow/fast pointers — O(n) time, O(1) space  PREFERRED
# ============================================
def has_cycle(head: Optional[ListNode]) -> bool:
    slow = fast = head                         # both start at head
    while fast and fast.next:                  # fast needs two safe steps
        slow = slow.next                       # slow moves 1
        fast = fast.next.next                  # fast moves 2
        if slow is fast:                       # they met inside the cycle
            return True                        # cycle exists
    return False                               # fast fell off the end


# ============================================
# TEST CASES
# ============================================
print(has_cycle_set(create_list([3, 2, 0, -4], pos=1)))  # True
print(has_cycle(create_list([3, 2, 0, -4], pos=1)))      # True
print(has_cycle(create_list([1, 2], pos=0)))             # True
print(has_cycle(create_list([1], pos=-1)))               # False
print(has_cycle(create_list([1, 2, 3])))                 # False
print(has_cycle(create_list([])))                        # False
```

```
Hash set: Time O(n) | Space O(n)
Floyd:    Time O(n) | Space O(1)  <- preferred
```

## [D035. Linked List Cycle II](../../../py-practice/13-dsa-problems/04-linked-list/D035-linked-list-cycle-ii.md)

**Q.**

Given the head of a linked list, return the node where the cycle begins. If there is no cycle, return `None`. Do not modify the list.

```
Input:  3 → 2 → 0 → -4, with -4.next pointing back to index 1
Output: the node with value 2 (cycle starts at index 1)
```

**A.**

```python
from __future__ import annotations             # allow ListNode self-reference in hints
from typing import Optional                    # for Optional[ListNode]


class ListNode:
    def __init__(self, val: int = 0, next: Optional[ListNode] = None) -> None:
        self.val = val                         # value stored in node
        self.next = next                       # pointer to next node


def create_list(arr: list[int], pos: int = -1) -> tuple[Optional[ListNode], Optional[ListNode]]:
    dummy = ListNode()                         # dummy head simplifies building
    curr = dummy                               # tail pointer
    nodes: list[ListNode] = []                 # keep nodes so we can link a cycle
    for v in arr:                              # go through each value
        curr.next = ListNode(v)                # append new node
        curr = curr.next                       # move tail forward
        nodes.append(curr)                     # remember it
    entry = None                               # expected cycle entrance (for tests)
    if pos >= 0 and nodes:                     # pos = index the tail links back to
        nodes[-1].next = nodes[pos]            # create the cycle
        entry = nodes[pos]                     # remember the entrance
    return dummy.next, entry                   # head and expected entrance


# ============================================
# APPROACH 1: Brute force — hash set, first repeated node is the entrance
# O(n) time, O(n) space
# ============================================
def detect_cycle_set(head: Optional[ListNode]) -> Optional[ListNode]:
    seen: set[int] = set()                     # ids of visited nodes
    while head:                                # walk the list
        if id(head) in seen:                   # first node we see twice
            return head                        # that is the cycle entrance
        seen.add(id(head))                     # mark visited
        head = head.next                       # advance
    return None                                # no cycle


# ============================================
# APPROACH 2: Floyd phase 1 + phase 2 — O(n) time, O(1) space  PREFERRED
# ============================================
def detect_cycle(head: Optional[ListNode]) -> Optional[ListNode]:
    slow = fast = head                         # both start at head
    while fast and fast.next:                  # phase 1: find a meeting point
        slow = slow.next                       # slow moves 1
        fast = fast.next.next                  # fast moves 2
        if slow is fast:                       # met inside the cycle
            ptr = head                         # phase 2: restart one pointer at head
            while ptr is not slow:             # move both at the same speed
                ptr = ptr.next                 # from head
                slow = slow.next               # from meeting point
            return ptr                         # they meet at the entrance
    return None                                # no cycle


# ============================================
# TEST CASES
# ============================================
h, e = create_list([3, 2, 0, -4], pos=1)
print(detect_cycle_set(h) is e)                # True
print(detect_cycle(h) is e)                    # True
print(detect_cycle(h).val)                     # 2
h, e = create_list([1, 2], pos=0)
print(detect_cycle(h) is e)                    # True
h, e = create_list([1], pos=0)
print(detect_cycle(h).val)                     # 1
h, e = create_list([1, 2, 3])
print(detect_cycle(h))                         # None
```

```
Hash set: Time O(n) | Space O(n)
Floyd:    Time O(n) | Space O(1)  <- preferred
```

## [D036. Middle of the Linked List](../../../py-practice/13-dsa-problems/04-linked-list/D036-middle-of-the-linked-list.md)

**Q.**

Given the head of a singly linked list, return the middle node. If there are two middle nodes, return the **second** one.

```
Input:  1 → 2 → 3 → 4 → 5        Output: node 3  (3 → 4 → 5)
Input:  1 → 2 → 3 → 4 → 5 → 6    Output: node 4  (4 → 5 → 6)
```

**A.**

```python
from __future__ import annotations             # allow ListNode self-reference in hints
from typing import Optional                    # for Optional[ListNode]


class ListNode:
    def __init__(self, val: int = 0, next: Optional[ListNode] = None) -> None:
        self.val = val                         # value stored in node
        self.next = next                       # pointer to next node


def create_list(arr: list[int]) -> Optional[ListNode]:
    dummy = ListNode()                         # dummy head simplifies building
    curr = dummy                               # tail pointer
    for v in arr:                              # go through each value
        curr.next = ListNode(v)                # append new node
        curr = curr.next                       # move tail forward
    return dummy.next                          # real head


def print_list(head: Optional[ListNode]) -> str:
    vals: list[str] = []                       # collect values as text
    while head:                                # walk the list
        vals.append(str(head.val))             # store current value
        head = head.next                       # advance
    return " → ".join(vals) if vals else "None"  # readable output


# ============================================
# APPROACH 1: Brute force — count nodes, then walk n//2 steps
# O(n) time (two passes), O(1) space
# ============================================
def middle_two_pass(head: Optional[ListNode]) -> Optional[ListNode]:
    n = 0                                      # node count
    node = head                                # walker
    while node:                                # first pass: count
        n += 1                                 # one more node
        node = node.next                       # advance
    node = head                                # restart
    for _ in range(n // 2):                    # second pass: n//2 steps = second middle
        node = node.next                       # advance
    return node                                # middle node


# ============================================
# APPROACH 2: Slow/fast pointers — O(n) time, O(1) space, one pass  PREFERRED
# ============================================
def middle_node(head: Optional[ListNode]) -> Optional[ListNode]:
    slow = fast = head                         # both start at head
    while fast and fast.next:                  # fast can still jump two nodes
        slow = slow.next                       # slow moves 1
        fast = fast.next.next                  # fast moves 2
    return slow                                # slow is the (second) middle


# ============================================
# TEST CASES
# ============================================
print(print_list(middle_two_pass(create_list([1, 2, 3, 4, 5]))))     # 3 → 4 → 5
print(print_list(middle_node(create_list([1, 2, 3, 4, 5]))))         # 3 → 4 → 5
print(print_list(middle_node(create_list([1, 2, 3, 4, 5, 6]))))      # 4 → 5 → 6
print(print_list(middle_node(create_list([1]))))                     # 1
print(print_list(middle_node(create_list([1, 2]))))                  # 2
print(print_list(middle_node(create_list([]))))                      # None
```

```
Two pass:      Time O(n) | Space O(1)
Slow/fast:     Time O(n) | Space O(1)  <- preferred (single pass)
```

## [D037. Remove Nth Node From End](../../../py-practice/13-dsa-problems/04-linked-list/D037-remove-nth-node-from-end.md)

**Q.**

Given the head of a linked list, remove the `n`-th node from the end of the list and return the head.

```
Input:  head = 1 → 2 → 3 → 4 → 5, n = 2
Output: 1 → 2 → 3 → 5
```

**A.**

```python
from __future__ import annotations             # allow ListNode self-reference in hints
from typing import Optional                    # for Optional[ListNode]


class ListNode:
    def __init__(self, val: int = 0, next: Optional[ListNode] = None) -> None:
        self.val = val                         # value stored in node
        self.next = next                       # pointer to next node


def create_list(arr: list[int]) -> Optional[ListNode]:
    dummy = ListNode()                         # dummy head simplifies building
    curr = dummy                               # tail pointer
    for v in arr:                              # go through each value
        curr.next = ListNode(v)                # append new node
        curr = curr.next                       # move tail forward
    return dummy.next                          # real head


def print_list(head: Optional[ListNode]) -> str:
    vals: list[str] = []                       # collect values as text
    while head:                                # walk the list
        vals.append(str(head.val))             # store current value
        head = head.next                       # advance
    return " → ".join(vals) if vals else "None"  # readable output


# ============================================
# APPROACH 1: Brute force — two passes (count length, then delete index len-n)
# O(n) time, O(1) space
# ============================================
def remove_two_pass(head: Optional[ListNode], n: int) -> Optional[ListNode]:
    length = 0                                 # total nodes
    node = head                                # walker
    while node:                                # first pass: count
        length += 1                            # one more node
        node = node.next                       # advance
    dummy = ListNode(0, head)                  # dummy handles removing the head
    prev = dummy                               # will stop before the target
    for _ in range(length - n):                # walk to node just before target
        prev = prev.next                       # advance
    prev.next = prev.next.next                 # unlink the target
    return dummy.next                          # real head


# ============================================
# APPROACH 2: One pass with gap of n between two pointers — O(n) time, O(1) space  PREFERRED
# ============================================
def remove_nth_from_end(head: Optional[ListNode], n: int) -> Optional[ListNode]:
    dummy = ListNode(0, head)                  # dummy handles removing the head
    slow = fast = dummy                        # both start at dummy
    for _ in range(n + 1):                     # open a gap of n+1 between them
        fast = fast.next                       # advance fast (n is guaranteed valid)
    while fast:                                # move both until fast falls off the end
        slow = slow.next                       # slow follows
        fast = fast.next                       # fast leads
    slow.next = slow.next.next                 # unlink the target node
    return dummy.next                          # real head


# ============================================
# TEST CASES
# ============================================
print(print_list(remove_two_pass(create_list([1, 2, 3, 4, 5]), 2)))       # 1 → 2 → 3 → 5
print(print_list(remove_nth_from_end(create_list([1, 2, 3, 4, 5]), 2)))   # 1 → 2 → 3 → 5
print(print_list(remove_nth_from_end(create_list([1]), 1)))               # None
print(print_list(remove_nth_from_end(create_list([1, 2]), 1)))            # 1
print(print_list(remove_nth_from_end(create_list([1, 2]), 2)))            # 2
print(print_list(remove_nth_from_end(create_list([1, 2, 3]), 3)))         # 2 → 3
```

```
Two pass:  Time O(n) | Space O(1)
One pass:  Time O(n) | Space O(1)  <- preferred
```

## [D038. Palindrome Linked List](../../../py-practice/13-dsa-problems/04-linked-list/D038-palindrome-linked-list.md)

**Q.**

Given the head of a singly linked list, return `True` if it is a palindrome (reads the same forwards and backwards), else `False`.

```
Input:  1 → 2 → 2 → 1   Output: True
Input:  1 → 2           Output: False
```

**A.**

```python
from __future__ import annotations             # allow ListNode self-reference in hints
from typing import Optional                    # for Optional[ListNode]


class ListNode:
    def __init__(self, val: int = 0, next: Optional[ListNode] = None) -> None:
        self.val = val                         # value stored in node
        self.next = next                       # pointer to next node


def create_list(arr: list[int]) -> Optional[ListNode]:
    dummy = ListNode()                         # dummy head simplifies building
    curr = dummy                               # tail pointer
    for v in arr:                              # go through each value
        curr.next = ListNode(v)                # append new node
        curr = curr.next                       # move tail forward
    return dummy.next                          # real head


# ============================================
# APPROACH 1: Brute force — copy values to a list, compare with reverse
# O(n) time, O(n) space
# ============================================
def is_palindrome_list(head: Optional[ListNode]) -> bool:
    vals: list[int] = []                       # all values
    while head:                                # read the list
        vals.append(head.val)                  # store value
        head = head.next                       # advance
    return vals == vals[::-1]                  # palindrome check on the array


# ============================================
# APPROACH 2: Reverse second half in place — O(n) time, O(1) space  PREFERRED
# ============================================
def is_palindrome(head: Optional[ListNode]) -> bool:
    slow = fast = head                         # find the middle
    while fast and fast.next:                  # fast jumps two nodes
        slow = slow.next                       # slow moves 1
        fast = fast.next.next                  # fast moves 2
    prev: Optional[ListNode] = None            # reverse from slow onward
    while slow:                                # standard reversal
        nxt = slow.next                        # save next
        slow.next = prev                       # flip pointer
        prev = slow                            # advance prev
        slow = nxt                             # advance slow
    left, right = head, prev                   # compare first half and reversed second half
    while right:                               # second half is the shorter-or-equal one
        if left.val != right.val:              # mismatch -> not a palindrome
            return False                       # early exit
        left = left.next                       # advance left
        right = right.next                     # advance right
    return True                                # all pairs matched


# ============================================
# TEST CASES
# ============================================
print(is_palindrome_list(create_list([1, 2, 2, 1])))   # True
print(is_palindrome(create_list([1, 2, 2, 1])))        # True
print(is_palindrome(create_list([1, 2, 3, 2, 1])))     # True
print(is_palindrome(create_list([1, 2])))              # False
print(is_palindrome(create_list([1])))                 # True
print(is_palindrome(create_list([])))                  # True
```

```
Copy to array:    Time O(n) | Space O(n)
Reverse 2nd half: Time O(n) | Space O(1)  <- preferred (modifies the list)
```

## [D039. Add Two Numbers](../../../py-practice/13-dsa-problems/04-linked-list/D039-add-two-numbers.md)

**Q.**

Two non-empty linked lists represent two non-negative integers with digits stored in **reverse order** (one digit per node). Add the numbers and return the sum as a linked list in the same format.

```
Input:  l1 = 2 → 4 → 3 (342), l2 = 5 → 6 → 4 (465)
Output: 7 → 0 → 8 (807)
```

**A.**

```python
from __future__ import annotations             # allow ListNode self-reference in hints
from typing import Optional                    # for Optional[ListNode]


class ListNode:
    def __init__(self, val: int = 0, next: Optional[ListNode] = None) -> None:
        self.val = val                         # value stored in node
        self.next = next                       # pointer to next node


def create_list(arr: list[int]) -> Optional[ListNode]:
    dummy = ListNode()                         # dummy head simplifies building
    curr = dummy                               # tail pointer
    for v in arr:                              # go through each value
        curr.next = ListNode(v)                # append new node
        curr = curr.next                       # move tail forward
    return dummy.next                          # real head


def print_list(head: Optional[ListNode]) -> str:
    vals: list[str] = []                       # collect values as text
    while head:                                # walk the list
        vals.append(str(head.val))             # store current value
        head = head.next                       # advance
    return " → ".join(vals) if vals else "None"  # readable output


# ============================================
# APPROACH 1: Brute force — convert to ints, add, convert back
# O(n+m) time, O(n+m) space (Python ints are arbitrary precision, so this works)
# ============================================
def add_via_int(l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
    def to_int(node: Optional[ListNode]) -> int:
        digits: list[str] = []                 # digits in stored (reversed) order
        while node:                            # walk the list
            digits.append(str(node.val))       # collect digit
            node = node.next                   # advance
        return int("".join(reversed(digits)))  # reverse to normal order and parse
    total = to_int(l1) + to_int(l2)            # add as integers
    return create_list([int(c) for c in reversed(str(total))])  # back to reversed list


# ============================================
# APPROACH 2: Digit-by-digit with carry — O(max(n,m)) time, O(1) extra space  PREFERRED
# ============================================
def add_two_numbers(l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
    dummy = ListNode()                         # dummy head for the result
    tail = dummy                               # tail pointer
    carry = 0                                  # carry between digits
    while l1 or l2 or carry:                   # continue while digits or carry remain
        total = carry                          # start with the carry
        if l1:                                 # add digit from l1 if present
            total += l1.val                    # add digit
            l1 = l1.next                       # advance l1
        if l2:                                 # add digit from l2 if present
            total += l2.val                    # add digit
            l2 = l2.next                       # advance l2
        carry, digit = divmod(total, 10)       # new carry and the digit to store
        tail.next = ListNode(digit)            # append result digit
        tail = tail.next                       # move tail
    return dummy.next                          # real head


# ============================================
# TEST CASES
# ============================================
print(print_list(add_via_int(create_list([2, 4, 3]), create_list([5, 6, 4]))))        # 7 → 0 → 8
print(print_list(add_two_numbers(create_list([2, 4, 3]), create_list([5, 6, 4]))))    # 7 → 0 → 8
print(print_list(add_two_numbers(create_list([0]), create_list([0]))))                # 0
print(print_list(add_two_numbers(create_list([9, 9, 9, 9, 9, 9, 9]), create_list([9, 9, 9, 9]))))  # 8 → 9 → 9 → 9 → 0 → 0 → 0 → 1
print(print_list(add_two_numbers(create_list([5]), create_list([5]))))                # 0 → 1
print(print_list(add_two_numbers(create_list([1, 8]), create_list([0]))))             # 1 → 8
```

```
Via int:      Time O(n+m) | Space O(n+m)
Carry method: Time O(max(n,m)) | Space O(1) extra (output list excluded)  <- preferred
```

## [D040. Reorder List](../../../py-practice/13-dsa-problems/04-linked-list/D040-reorder-list.md)

**Q.**

Reorder `L0 → L1 → … → Ln-1 → Ln` into `L0 → Ln → L1 → Ln-1 → L2 → Ln-2 → …` in place, without changing node values.

```
Input:  1 → 2 → 3 → 4 → 5
Output: 1 → 5 → 2 → 4 → 3
```

**A.**

```python
from __future__ import annotations             # allow ListNode self-reference in hints
from typing import Optional                    # for Optional[ListNode]


class ListNode:
    def __init__(self, val: int = 0, next: Optional[ListNode] = None) -> None:
        self.val = val                         # value stored in node
        self.next = next                       # pointer to next node


def create_list(arr: list[int]) -> Optional[ListNode]:
    dummy = ListNode()                         # dummy head simplifies building
    curr = dummy                               # tail pointer
    for v in arr:                              # go through each value
        curr.next = ListNode(v)                # append new node
        curr = curr.next                       # move tail forward
    return dummy.next                          # real head


def print_list(head: Optional[ListNode]) -> str:
    vals: list[str] = []                       # collect values as text
    while head:                                # walk the list
        vals.append(str(head.val))             # store current value
        head = head.next                       # advance
    return " → ".join(vals) if vals else "None"  # readable output


# ============================================
# APPROACH 1: Brute force — store nodes in a list, relink with two indexes
# O(n) time, O(n) space
# ============================================
def reorder_brute(head: Optional[ListNode]) -> None:
    if not head:                               # empty list: nothing to do
        return                                 # exit
    nodes: list[ListNode] = []                 # all nodes in order
    node: Optional[ListNode] = head            # walker
    while node:                                # collect nodes
        nodes.append(node)                     # store node
        node = node.next                       # advance
    i, j = 0, len(nodes) - 1                   # front and back indexes
    while i < j:                               # until they meet
        nodes[i].next = nodes[j]               # front -> back
        i += 1                                 # move front
        if i == j:                             # odd length: stop to avoid a cycle
            break                              # done
        nodes[j].next = nodes[i]               # back -> next front
        j -= 1                                 # move back
    nodes[i].next = None                       # terminate the list


# ============================================
# APPROACH 2: Middle + reverse + merge — O(n) time, O(1) space  PREFERRED
# ============================================
def reorder_list(head: Optional[ListNode]) -> None:
    if not head or not head.next:              # 0 or 1 node: already ordered
        return                                 # exit
    slow, fast = head, head                    # find middle
    while fast.next and fast.next.next:        # stop so slow is the end of first half
        slow = slow.next                       # slow moves 1
        fast = fast.next.next                  # fast moves 2
    second = slow.next                         # head of second half
    slow.next = None                           # cut the list in two
    prev: Optional[ListNode] = None            # reverse the second half
    while second:                              # standard reversal
        nxt = second.next                      # save next
        second.next = prev                     # flip pointer
        prev = second                          # advance prev
        second = nxt                           # advance second
    first, second = head, prev                 # first half and reversed second half
    while second:                              # second half is the same length or shorter
        n1, n2 = first.next, second.next       # save next pointers
        first.next = second                    # first -> second
        second.next = n1                       # second -> next of first
        first, second = n1, n2                 # advance both


# ============================================
# TEST CASES
# ============================================
h = create_list([1, 2, 3, 4, 5]); reorder_brute(h); print(print_list(h))   # 1 → 5 → 2 → 4 → 3
h = create_list([1, 2, 3, 4, 5]); reorder_list(h); print(print_list(h))    # 1 → 5 → 2 → 4 → 3
h = create_list([1, 2, 3, 4]); reorder_list(h); print(print_list(h))       # 1 → 4 → 2 → 3
h = create_list([1, 2]); reorder_list(h); print(print_list(h))             # 1 → 2
h = create_list([1]); reorder_list(h); print(print_list(h))                # 1
h = create_list([1, 2, 3, 4, 5, 6]); reorder_brute(h); print(print_list(h))  # 1 → 6 → 2 → 5 → 3 → 4
```

```
Node array:        Time O(n) | Space O(n)
Mid+reverse+merge: Time O(n) | Space O(1)  <- preferred
```

## [D041. Merge K Sorted Lists](../../../py-practice/13-dsa-problems/04-linked-list/D041-merge-k-sorted-lists.md)

**Q.**

You are given an array of `k` sorted linked lists. Merge them all into one sorted linked list and return its head.

```
Input:  lists = [1→4→5, 1→3→4, 2→6]
Output: 1→1→2→3→4→4→5→6
```

**A.**

```python
import heapq                                   # min-heap from stdlib
from typing import Optional                     # for Optional[ListNode]


class ListNode:
    def __init__(self, val: int = 0, next: "Optional[ListNode]" = None) -> None:
        self.val = val                          # value stored in node
        self.next = next                        # pointer to next node


def create_list(arr: list[int]) -> Optional[ListNode]:
    dummy = ListNode(0)                         # dummy head simplifies building
    curr = dummy                                # tail pointer
    for v in arr:                               # go through each value
        curr.next = ListNode(v)                 # append new node
        curr = curr.next                        # move tail forward
    return dummy.next                           # real head (None if arr empty)


def to_str(head: Optional[ListNode]) -> str:
    vals: list[str] = []                        # collect values as text
    while head:                                 # walk the list
        vals.append(str(head.val))              # record value
        head = head.next                        # advance
    return "→".join(vals) if vals else "None"   # readable output


# ============================================
# APPROACH 1: Brute force — collect all, sort, rebuild
# O(N log N) time, O(N) space (N = total nodes), ignores sortedness
# ============================================
def merge_brute(lists: list[Optional[ListNode]]) -> Optional[ListNode]:
    vals: list[int] = []                        # all values together
    for head in lists:                          # visit each list
        while head:                             # walk the list
            vals.append(head.val)               # collect value
            head = head.next                    # advance
    return create_list(sorted(vals))            # sort and rebuild


# ============================================
# APPROACH 2: Min-heap — O(N log k) time, O(k) space  ✅ PREFERRED
# ============================================
def merge_k_lists(lists: list[Optional[ListNode]]) -> Optional[ListNode]:
    heap: list[tuple[int, int, ListNode]] = []  # (value, list index, node)
    for i, head in enumerate(lists):            # seed heap with each head
        if head:                                # skip empty lists
            heapq.heappush(heap, (head.val, i, head))  # index breaks ties (nodes aren't comparable)
    dummy = ListNode(0)                         # dummy head for result
    tail = dummy                                # tail of merged list
    while heap:                                 # until all lists exhausted
        _, i, node = heapq.heappop(heap)        # smallest current node
        tail.next = node                        # attach it
        tail = node                             # move tail
        if node.next:                           # that list has more nodes
            heapq.heappush(heap, (node.next.val, i, node.next))  # push its next
    return dummy.next                           # skip dummy


# ============================================
# APPROACH 3: Divide and conquer — O(N log k) time, O(1) extra space
# ============================================
def merge_two(a: Optional[ListNode], b: Optional[ListNode]) -> Optional[ListNode]:
    dummy = tail = ListNode(0)                  # dummy head and tail pointer
    while a and b:                              # both have nodes
        if a.val <= b.val:                      # a is smaller (stable)
            tail.next, a = a, a.next            # attach a, advance a
        else:
            tail.next, b = b, b.next            # attach b, advance b
        tail = tail.next                        # move tail forward
    tail.next = a or b                          # attach leftovers
    return dummy.next                           # skip dummy


def merge_dc(lists: list[Optional[ListNode]]) -> Optional[ListNode]:
    if not lists:                               # no lists at all
        return None                             # nothing to merge
    step = 1                                    # distance between paired lists
    while step < len(lists):                    # merge pairs, doubling step
        for i in range(0, len(lists) - step, step * 2):  # pair i with i+step
            lists[i] = merge_two(lists[i], lists[i + step])  # merge the pair
        step *= 2                               # next round
    return lists[0]                             # everything merged into index 0


# ============================================
# TEST CASES
# ============================================
def build() -> list[Optional[ListNode]]:
    return [create_list([1, 4, 5]), create_list([1, 3, 4]), create_list([2, 6])]  # fresh lists each time

print(to_str(merge_brute(build())))             # 1→1→2→3→4→4→5→6
print(to_str(merge_k_lists(build())))           # 1→1→2→3→4→4→5→6
print(to_str(merge_dc(build())))                # 1→1→2→3→4→4→5→6
print(to_str(merge_k_lists([])))                # None
print(to_str(merge_k_lists([None, None])))      # None
print(to_str(merge_k_lists([None, create_list([7])])))  # 7
```

```
Brute force:      Time O(N log N) | Space O(N)
Min-heap:         Time O(N log k) | Space O(k) ← preferred
Divide & conquer: Time O(N log k) | Space O(1) extra (iterative)
Merging one by one into an accumulator: O(N·k) — avoid
```
