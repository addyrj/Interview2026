# Trees Q&A

## Important scenario Q&A

**Q. Recursive tree traversal fails on a deep skewed tree. How do you adapt it?**

**A.** Use an explicit stack or queue and account for traversal order. Test a depth beyond the recursive limit.

## [D052. Maximum Depth of Binary Tree](../../../py-practice/13-dsa-problems/06-trees/D052-maximum-depth-of-binary-tree.md)

**Q.**

Given the root of a binary tree, return its maximum depth — the number of nodes along the longest path from the root down to a leaf.

```
Input:      3
           / \
          9  20
             / \
            15  7
Output: 3
```

**A.**

```python
from collections import deque                   # queue for BFS
from typing import Optional                     # nodes may be None


class TreeNode:
    def __init__(self, val: int = 0, left: "Optional[TreeNode]" = None,
                 right: "Optional[TreeNode]" = None) -> None:
        self.val = val                          # node value
        self.left = left                        # left child
        self.right = right                      # right child


def build(vals: list[Optional[int]]) -> Optional[TreeNode]:
    # Build a tree from a level-order list (LeetCode style, None = missing child)
    if not vals or vals[0] is None:             # empty tree
        return None                             # nothing to build
    root = TreeNode(vals[0])                    # root node
    q = deque([root])                           # parents waiting for children
    i = 1                                       # next value index
    while q and i < len(vals):                  # while values remain
        node = q.popleft()                      # next parent
        if i < len(vals) and vals[i] is not None:   # left child present
            node.left = TreeNode(vals[i])       # create left
            q.append(node.left)                 # it needs children too
        i += 1                                  # consume the left slot
        if i < len(vals) and vals[i] is not None:   # right child present
            node.right = TreeNode(vals[i])      # create right
            q.append(node.right)                # it needs children too
        i += 1                                  # consume the right slot
    return root                                 # finished tree


# ============================================
# APPROACH 1: Brute force — collect every root-to-leaf path, take the longest
# O(n) time, O(n * h) space for the stored paths
# ============================================
def depth_brute(root: Optional[TreeNode]) -> int:
    paths: list[list[int]] = []                 # all root-to-leaf paths

    def walk(node: Optional[TreeNode], path: list[int]) -> None:
        if not node:                            # fell off the tree
            return                              # nothing to add
        path = path + [node.val]                # extend path (copy)
        if not node.left and not node.right:    # leaf
            paths.append(path)                  # store full path
            return                              # done with this branch
        walk(node.left, path)                   # explore left
        walk(node.right, path)                  # explore right

    walk(root, [])                              # start at the root
    return max((len(p) for p in paths), default=0)  # longest path, 0 if empty


# ============================================
# APPROACH 2: Recursive DFS — O(n) time, O(h) space ✅ PREFERRED
# ============================================
def max_depth(root: Optional[TreeNode]) -> int:
    if root is None:                            # base case: empty tree
        return 0                                # depth 0
    return 1 + max(max_depth(root.left), max_depth(root.right))  # this node + deeper side


# ============================================
# APPROACH 3: Iterative BFS — O(n) time, O(w) space (w = max width)
# ============================================
def max_depth_bfs(root: Optional[TreeNode]) -> int:
    if not root:                                # empty tree
        return 0                                # depth 0
    q = deque([root])                           # current level
    depth = 0                                   # levels counted
    while q:                                    # while levels remain
        depth += 1                              # entering a new level
        for _ in range(len(q)):                 # process exactly this level
            node = q.popleft()                  # next node
            if node.left:                       # enqueue children
                q.append(node.left)             # left
            if node.right:                      # enqueue children
                q.append(node.right)            # right
    return depth                                # number of levels


# ============================================
# TEST CASES
# ============================================
t = build([3, 9, 20, None, None, 15, 7])        # sample tree
print(depth_brute(t), max_depth(t), max_depth_bfs(t))   # 3 3 3
print(max_depth(build([1, None, 2])))           # 2
print(max_depth(build([])))                     # 0
print(max_depth(build([1])))                    # 1
print(max_depth(build([1, 2, None, 3, None, 4])))   # 4
```

```
Brute force (paths): Time O(n) | Space O(n*h)
Recursive DFS:       Time O(n) | Space O(h) — h = height, O(n) worst (skewed) ← preferred
BFS:                 Time O(n) | Space O(w)
```

## [D053. Invert Binary Tree](../../../py-practice/13-dsa-problems/06-trees/D053-invert-binary-tree.md)

**Q.**

Invert a binary tree — swap the left and right children of every node — and return its root.

```
Input:       4                Output:      4
           /   \                         /   \
          2     7                       7     2
         / \   / \                     / \   / \
        1   3 6   9                   9   6 3   1
```

**A.**

```python
from collections import deque                   # queue for BFS
from typing import Optional                     # nodes may be None


class TreeNode:
    def __init__(self, val: int = 0, left: "Optional[TreeNode]" = None,
                 right: "Optional[TreeNode]" = None) -> None:
        self.val = val                          # node value
        self.left = left                        # left child
        self.right = right                      # right child


def build(vals: list[Optional[int]]) -> Optional[TreeNode]:
    if not vals or vals[0] is None:             # empty tree
        return None                             # nothing to build
    root = TreeNode(vals[0])                    # root
    q = deque([root])                           # parents waiting for children
    i = 1                                       # next value index
    while q and i < len(vals):                  # while values remain
        node = q.popleft()                      # next parent
        if i < len(vals) and vals[i] is not None:   # left child present
            node.left = TreeNode(vals[i])       # create left
            q.append(node.left)                 # queue it
        i += 1                                  # consume left slot
        if i < len(vals) and vals[i] is not None:   # right child present
            node.right = TreeNode(vals[i])      # create right
            q.append(node.right)                # queue it
        i += 1                                  # consume right slot
    return root                                 # finished tree


def level_order(root: Optional[TreeNode]) -> list[list[int]]:
    out: list[list[int]] = []                   # values per level
    q = deque([root] if root else [])           # start with the root
    while q:                                    # per level
        out.append([n.val for n in q])          # snapshot of this level
        for _ in range(len(q)):                 # expand the level
            n = q.popleft()                     # next node
            if n.left: q.append(n.left)         # enqueue left
            if n.right: q.append(n.right)       # enqueue right
    return out                                  # level-order values


# ============================================
# APPROACH 1: Brute force — build a brand-new mirrored tree
# O(n) time, O(n) extra space (allocates every node again)
# ============================================
def invert_copy(root: Optional[TreeNode]) -> Optional[TreeNode]:
    if root is None:                            # empty subtree
        return None                             # mirror of nothing
    return TreeNode(root.val, invert_copy(root.right), invert_copy(root.left))  # swapped copy


# ============================================
# APPROACH 2: Recursive in-place swap — O(n) time, O(h) space ✅ PREFERRED
# ============================================
def invert_tree(root: Optional[TreeNode]) -> Optional[TreeNode]:
    if root is None:                            # base case
        return None                             # nothing to swap
    root.left, root.right = invert_tree(root.right), invert_tree(root.left)  # swap inverted children
    return root                                 # same root, mutated


# ============================================
# APPROACH 3: Iterative BFS — O(n) time, O(w) space (no recursion limit)
# ============================================
def invert_iter(root: Optional[TreeNode]) -> Optional[TreeNode]:
    q = deque([root] if root else [])           # start with the root
    while q:                                    # until all nodes processed
        node = q.popleft()                      # next node
        node.left, node.right = node.right, node.left  # swap its children
        if node.left: q.append(node.left)       # continue with children
        if node.right: q.append(node.right)     # continue with children
    return root                                 # same root, mutated


# ============================================
# TEST CASES
# ============================================
vals = [4, 2, 7, 1, 3, 6, 9]                    # sample tree
print(level_order(invert_copy(build(vals))))    # [[4], [7, 2], [9, 6, 3, 1]]
print(level_order(invert_tree(build(vals))))    # [[4], [7, 2], [9, 6, 3, 1]]
print(level_order(invert_iter(build(vals))))    # [[4], [7, 2], [9, 6, 3, 1]]
print(level_order(invert_tree(build([2, 1, 3]))))   # [[2], [3, 1]]
print(level_order(invert_tree(build([]))))      # []
```

```
Copy-based:      Time O(n) | Space O(n)
Recursive swap:  Time O(n) | Space O(h) ← preferred
Iterative BFS:   Time O(n) | Space O(w)
```

## [D054. Same Tree](../../../py-practice/13-dsa-problems/06-trees/D054-same-tree.md)

**Q.**

Given the roots of two binary trees `p` and `q`, check whether they are the same: structurally identical and with equal node values.

```
Input:  p = [1,2,3], q = [1,2,3]   Output: True
Input:  p = [1,2],   q = [1,None,2] Output: False   (different structure)
Input:  p = [1,2,1], q = [1,1,2]   Output: False   (different values)
```

**A.**

```python
from collections import deque                   # queue for BFS / building
from typing import Optional                     # nodes may be None


class TreeNode:
    def __init__(self, val: int = 0, left: "Optional[TreeNode]" = None,
                 right: "Optional[TreeNode]" = None) -> None:
        self.val = val                          # node value
        self.left = left                        # left child
        self.right = right                      # right child


def build(vals: list[Optional[int]]) -> Optional[TreeNode]:
    if not vals or vals[0] is None:             # empty tree
        return None                             # nothing to build
    root = TreeNode(vals[0])                    # root
    q = deque([root])                           # parents waiting for children
    i = 1                                       # next value index
    while q and i < len(vals):                  # while values remain
        node = q.popleft()                      # next parent
        if i < len(vals) and vals[i] is not None:   # left child present
            node.left = TreeNode(vals[i])       # create left
            q.append(node.left)                 # queue it
        i += 1                                  # consume left slot
        if i < len(vals) and vals[i] is not None:   # right child present
            node.right = TreeNode(vals[i])      # create right
            q.append(node.right)                # queue it
        i += 1                                  # consume right slot
    return root                                 # finished tree


# ============================================
# APPROACH 1: Brute force — serialise both trees (with None markers) and compare strings
# O(n) time, O(n) space
# ============================================
def serialize(root: Optional[TreeNode]) -> str:
    if root is None:                            # empty marker keeps structure info
        return "#"                              # distinguishes missing children
    return f"{root.val},{serialize(root.left)},{serialize(root.right)}"  # preorder with markers


def is_same_brute(p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:
    return serialize(p) == serialize(q)         # identical strings <=> identical trees


# ============================================
# APPROACH 2: Recursive DFS — O(n) time, O(h) space ✅ PREFERRED
# ============================================
def is_same_tree(p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:
    if p is None and q is None:                 # both empty
        return True                             # equal
    if p is None or q is None:                  # exactly one empty
        return False                            # structure differs
    if p.val != q.val:                          # values differ
        return False                            # not same
    return is_same_tree(p.left, q.left) and is_same_tree(p.right, q.right)  # compare subtrees


# ============================================
# APPROACH 3: Iterative with a stack — no recursion limit
# ============================================
def is_same_iter(p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:
    stack = [(p, q)]                            # pairs still to compare
    while stack:                                # until all pairs checked
        a, b = stack.pop()                      # next pair
        if a is None and b is None:             # both empty
            continue                            # fine, keep going
        if a is None or b is None or a.val != b.val:  # mismatch in structure or value
            return False                        # not same
        stack.append((a.left, b.left))          # compare left children
        stack.append((a.right, b.right))        # compare right children
    return True                                 # no mismatch found


# ============================================
# TEST CASES
# ============================================
cases = [
    ([1, 2, 3], [1, 2, 3]),                     # identical
    ([1, 2], [1, None, 2]),                     # different structure
    ([1, 2, 1], [1, 1, 2]),                     # different values
    ([], []),                                   # both empty
    ([], [1]),                                  # one empty
]
for a, b in cases:                              # run all three methods
    pa, pb = build(a), build(b)                 # build trees
    print(is_same_brute(pa, pb), is_same_tree(pa, pb), is_same_iter(pa, pb))
# True True True
# False False False
# False False False
# True True True
# False False False
```

```
Serialise:    Time O(n) | Space O(n)
Recursive:    Time O(n) | Space O(h) ← preferred (stops at first mismatch)
Iterative:    Time O(n) | Space O(h) to O(n)
```

## [D055. Symmetric Tree](../../../py-practice/13-dsa-problems/06-trees/D055-symmetric-tree.md)

**Q.**

Given the root of a binary tree, check whether it is a mirror of itself (symmetric around its center).

```
Input:  root = [1,2,2,3,4,4,3]   Output: True
Input:  root = [1,2,2,None,3,None,3]   Output: False
```

**A.**

```python
from __future__ import annotations           # allow forward type hints
from collections import deque                # queue for the iterative version
from typing import Optional                  # Optional type hint


class TreeNode:                              # node class (given in interview)
    def __init__(self, val: int = 0, left: Optional[TreeNode] = None, right: Optional[TreeNode] = None):
        self.val = val                       # value stored in node
        self.left = left                     # left child
        self.right = right                   # right child


def build(arr: list) -> Optional[TreeNode]:  # helper: LeetCode-style level-order list -> tree
    if not arr or arr[0] is None:            # empty tree
        return None                          # nothing to build
    root = TreeNode(arr[0])                  # first value is the root
    q = deque([root])                        # nodes waiting for children
    i = 1                                    # index of next value
    while q and i < len(arr):                # while values remain
        node = q.popleft()                   # take next parent
        if i < len(arr) and arr[i] is not None:  # left child exists?
            node.left = TreeNode(arr[i])     # create it
            q.append(node.left)              # it needs children later
        i += 1                               # move past left slot
        if i < len(arr) and arr[i] is not None:  # right child exists?
            node.right = TreeNode(arr[i])    # create it
            q.append(node.right)             # it needs children later
        i += 1                               # move past right slot
    return root                              # finished tree


# ============================================
# APPROACH 1: Brute force — mirror a copy, then compare
# O(n) time, O(n) space (builds a whole extra tree)
# ============================================
def mirror(node: Optional[TreeNode]) -> Optional[TreeNode]:  # returns a mirrored copy
    if node is None:                         # empty -> empty
        return None                          # base case
    return TreeNode(node.val, mirror(node.right), mirror(node.left))  # swap children


def same(a: Optional[TreeNode], b: Optional[TreeNode]) -> bool:  # structural equality
    if a is None and b is None:              # both empty
        return True                          # equal
    if a is None or b is None or a.val != b.val:  # one missing or values differ
        return False                         # not equal
    return same(a.left, b.left) and same(a.right, b.right)  # compare both sides


def is_symmetric_brute(root: Optional[TreeNode]) -> bool:  # brute force check
    return same(root, mirror(root))          # tree equals its own mirror


# ============================================
# APPROACH 2: Recursive mirror check — O(n) time, O(h) space ✅ PREFERRED
# ============================================
def is_symmetric(root: Optional[TreeNode]) -> bool:  # optimal recursive
    def mirror_eq(a: Optional[TreeNode], b: Optional[TreeNode]) -> bool:  # are a and b mirrors?
        if a is None and b is None:          # both empty
            return True                      # mirrors
        if a is None or b is None:           # only one empty
            return False                     # not mirrors
        return (a.val == b.val               # same value
                and mirror_eq(a.left, b.right)   # outer pair
                and mirror_eq(a.right, b.left))  # inner pair

    return root is None or mirror_eq(root.left, root.right)  # empty tree is symmetric


# ============================================
# APPROACH 3: Iterative with a queue — O(n) time, O(w) space
# ============================================
def is_symmetric_iter(root: Optional[TreeNode]) -> bool:  # BFS pairs
    if root is None:                         # empty tree
        return True                          # symmetric
    q = deque([(root.left, root.right)])     # start with the two subtrees
    while q:                                 # until no pairs left
        a, b = q.popleft()                   # take a pair
        if a is None and b is None:          # both empty
            continue                         # fine, next pair
        if a is None or b is None or a.val != b.val:  # mismatch
            return False                     # not symmetric
        q.append((a.left, b.right))          # outer pair
        q.append((a.right, b.left))          # inner pair
    return True                              # every pair matched


# ============================================
# TEST CASES
# ============================================
t1 = build([1, 2, 2, 3, 4, 4, 3])            # symmetric tree
t2 = build([1, 2, 2, None, 3, None, 3])      # not symmetric
for fn in (is_symmetric_brute, is_symmetric, is_symmetric_iter):  # run all approaches
    print(fn.__name__, fn(t1), fn(t2), fn(build([])), fn(build([1])))
# Expected (each line): True False True True
```

```
Brute force: Time O(n) | Space O(n) — extra mirrored tree
Recursive:   Time O(n) | Space O(h) — call stack (O(n) worst case)
Iterative:   Time O(n) | Space O(w) — queue width
```

## [D056. Validate Binary Search Tree](../../../py-practice/13-dsa-problems/06-trees/D056-validate-binary-search-tree.md)

**Q.**

Given the root of a binary tree, determine whether it is a valid BST: every node's left subtree has only smaller values, right subtree only larger values (strictly), and both subtrees are BSTs too.

```
Input:  root = [2,1,3]        Output: True
Input:  root = [5,1,4,None,None,3,6]   Output: False  (3 is in right subtree of 5 but < 5)
```

**A.**

```python
from __future__ import annotations           # allow forward type hints
from collections import deque                # queue used by build()
from typing import Optional                  # Optional type hint


class TreeNode:                              # node class (given in interview)
    def __init__(self, val: int = 0, left: Optional[TreeNode] = None, right: Optional[TreeNode] = None):
        self.val = val                       # value stored in node
        self.left = left                     # left child
        self.right = right                   # right child


def build(arr: list) -> Optional[TreeNode]:  # helper: LeetCode-style level-order list -> tree
    if not arr or arr[0] is None:            # empty tree
        return None                          # nothing to build
    root = TreeNode(arr[0])                  # first value is the root
    q = deque([root])                        # nodes waiting for children
    i = 1                                    # index of next value
    while q and i < len(arr):                # while values remain
        node = q.popleft()                   # take next parent
        if i < len(arr) and arr[i] is not None:  # left child exists?
            node.left = TreeNode(arr[i])     # create it
            q.append(node.left)              # queue it
        i += 1                               # next slot
        if i < len(arr) and arr[i] is not None:  # right child exists?
            node.right = TreeNode(arr[i])    # create it
            q.append(node.right)             # queue it
        i += 1                               # next slot
    return root                              # finished tree


# ============================================
# APPROACH 1: Brute force — for every node check ALL nodes in its subtrees
# O(n^2) worst case time, O(h) space
# ============================================
def values(node: Optional[TreeNode]) -> list[int]:  # all values in a subtree
    return [] if node is None else values(node.left) + [node.val] + values(node.right)


def is_valid_brute(root: Optional[TreeNode]) -> bool:  # check each node against whole subtrees
    if root is None:                         # empty is valid
        return True                          # base case
    if any(v >= root.val for v in values(root.left)):    # left must be all smaller
        return False                         # violation
    if any(v <= root.val for v in values(root.right)):   # right must be all larger
        return False                         # violation
    return is_valid_brute(root.left) and is_valid_brute(root.right)  # recurse


# ============================================
# APPROACH 2: Pass (low, high) bounds — O(n) time, O(h) space ✅ PREFERRED
# ============================================
def is_valid_bst(root: Optional[TreeNode]) -> bool:  # optimal
    def check(node: Optional[TreeNode], low: float, high: float) -> bool:  # node must be in (low, high)
        if node is None:                     # empty subtree
            return True                      # valid
        if not (low < node.val < high):      # strict range check
            return False                     # out of range
        return (check(node.left, low, node.val)      # left: upper bound becomes node.val
                and check(node.right, node.val, high))  # right: lower bound becomes node.val

    return check(root, float("-inf"), float("inf"))  # start with infinite range


# ============================================
# APPROACH 3: Iterative inorder — must be strictly increasing. O(n) time, O(h) space
# ============================================
def is_valid_inorder(root: Optional[TreeNode]) -> bool:  # iterative inorder
    stack: list[TreeNode] = []               # explicit stack
    prev = float("-inf")                     # previous inorder value
    node = root                              # current pointer
    while stack or node:                     # until traversal done
        while node:                          # go as far left as possible
            stack.append(node)               # remember path
            node = node.left                 # descend
        node = stack.pop()                   # visit node
        if node.val <= prev:                 # not strictly increasing
            return False                     # invalid BST
        prev = node.val                      # update previous
        node = node.right                    # go right
    return True                              # all increasing


# ============================================
# TEST CASES
# ============================================
cases = [[2, 1, 3], [5, 1, 4, None, None, 3, 6], [], [2, 2, 2], [5, 4, 6, None, None, 3, 7]]  # test trees
for fn in (is_valid_brute, is_valid_bst, is_valid_inorder):  # run all approaches
    print(fn.__name__, [fn(build(c)) for c in cases])
# Expected (each line): [True, False, True, False, False]
```

```
Brute force: Time O(n^2) worst | Space O(h)
Bounds:      Time O(n)         | Space O(h) ← preferred
Inorder:     Time O(n)         | Space O(h)
```

## [D057. Lowest Common Ancestor of a BST](../../../py-practice/13-dsa-problems/06-trees/D057-lowest-common-ancestor-of-a-bst.md)

**Q.**

Given a BST and two nodes p and q (both present), return their lowest common ancestor: the deepest node that has both p and q as descendants (a node may be a descendant of itself).

```
Input:  root = [6,2,8,0,4,7,9,None,None,3,5], p = 2, q = 8   Output: 6
Input:  same tree, p = 2, q = 4                              Output: 2
```

**A.**

```python
from __future__ import annotations           # allow forward type hints
from collections import deque                # queue used by build()
from typing import Optional                  # Optional type hint


class TreeNode:                              # node class (given in interview)
    def __init__(self, val: int = 0, left: Optional[TreeNode] = None, right: Optional[TreeNode] = None):
        self.val = val                       # value stored in node
        self.left = left                     # left child
        self.right = right                   # right child


def build(arr: list) -> Optional[TreeNode]:  # helper: LeetCode-style level-order list -> tree
    if not arr or arr[0] is None:            # empty tree
        return None                          # nothing to build
    root = TreeNode(arr[0])                  # first value is the root
    q = deque([root])                        # nodes waiting for children
    i = 1                                    # index of next value
    while q and i < len(arr):                # while values remain
        node = q.popleft()                   # take next parent
        if i < len(arr) and arr[i] is not None:  # left child exists?
            node.left = TreeNode(arr[i])     # create it
            q.append(node.left)              # queue it
        i += 1                               # next slot
        if i < len(arr) and arr[i] is not None:  # right child exists?
            node.right = TreeNode(arr[i])    # create it
            q.append(node.right)             # queue it
        i += 1                               # next slot
    return root                              # finished tree


def find(root: Optional[TreeNode], val: int) -> Optional[TreeNode]:  # helper: locate node by value in BST
    while root and root.val != val:          # walk down using BST order
        root = root.left if val < root.val else root.right  # choose side
    return root                              # node or None


# ============================================
# APPROACH 1: Brute force — store root-to-node paths, find last common node
# O(h) time, O(h) space
# ============================================
def path_to(root: TreeNode, target: TreeNode) -> list[TreeNode]:  # path from root to target
    path = []                                # nodes along the way
    node = root                              # start at root
    while node:                              # walk until we fall off
        path.append(node)                    # record node
        if node is target:                   # reached target
            break                            # stop
        node = node.left if target.val < node.val else node.right  # follow BST order
    return path                              # the path


def lca_brute(root: TreeNode, p: TreeNode, q: TreeNode) -> TreeNode:  # compare two paths
    lca = root                               # root is always a common ancestor
    for a, b in zip(path_to(root, p), path_to(root, q)):  # walk both paths together
        if a is b:                           # still the same node
            lca = a                          # deeper common ancestor
        else:                                # paths diverged
            break                            # stop
    return lca                               # last shared node


# ============================================
# APPROACH 2: Iterative BST walk — O(h) time, O(1) space ✅ PREFERRED
# ============================================
def lowest_common_ancestor(root: TreeNode, p: TreeNode, q: TreeNode) -> TreeNode:  # optimal
    node = root                              # start at the root
    while node:                              # until found
        if p.val < node.val and q.val < node.val:    # both on the left
            node = node.left                 # go left
        elif p.val > node.val and q.val > node.val:  # both on the right
            node = node.right               # go right
        else:                                # split point (or node equals p or q)
            return node                      # this is the LCA
    return root                              # unreachable for valid input


# ============================================
# APPROACH 3: Recursive — O(h) time, O(h) stack
# ============================================
def lca_recursive(root: TreeNode, p: TreeNode, q: TreeNode) -> TreeNode:  # recursive version
    if p.val < root.val and q.val < root.val:    # both smaller
        return lca_recursive(root.left, p, q)   # search left
    if p.val > root.val and q.val > root.val:    # both larger
        return lca_recursive(root.right, p, q)  # search right
    return root                              # split point


# ============================================
# TEST CASES
# ============================================
tree = build([6, 2, 8, 0, 4, 7, 9, None, None, 3, 5])  # classic BST
for a, b in [(2, 8), (2, 4), (3, 5), (0, 5), (7, 9)]:  # value pairs
    p, q = find(tree, a), find(tree, b)      # locate the nodes
    print(a, b, lca_brute(tree, p, q).val, lowest_common_ancestor(tree, p, q).val, lca_recursive(tree, p, q).val)
# Expected:
# 2 8 6 6 6
# 2 4 2 2 2
# 3 5 4 4 4
# 0 5 2 2 2
# 7 9 8 8 8
```

```
Brute force: Time O(h) | Space O(h) — two stored paths
Iterative:   Time O(h) | Space O(1) ← preferred
Recursive:   Time O(h) | Space O(h) — call stack
(h = height; O(log n) balanced, O(n) skewed)
```

## [D058. Binary Tree Level Order Traversal](../../../py-practice/13-dsa-problems/06-trees/D058-binary-tree-level-order-traversal.md)

**Q.**

Given the root of a binary tree, return its node values level by level (left to right), as a list of lists.

```
Input:      3
           / \
          9  20
             / \
            15  7
Output: [[3], [9, 20], [15, 7]]
```

**A.**

```python
from __future__ import annotations             # allow TreeNode self-reference in hints
from collections import deque                  # O(1) popleft for BFS queue
from typing import Optional                    # for Optional[TreeNode]


class TreeNode:
    def __init__(self, val: int = 0, left: Optional[TreeNode] = None,
                 right: Optional[TreeNode] = None) -> None:
        self.val = val                         # node value
        self.left = left                       # left child
        self.right = right                     # right child


def build_tree(values: list[Optional[int]]) -> Optional[TreeNode]:
    if not values or values[0] is None:        # empty tree
        return None                            # nothing to build
    root = TreeNode(values[0])                 # root node
    queue = deque([root])                      # nodes waiting for children
    i = 1                                      # index into values
    while queue and i < len(values):           # fill children level by level
        node = queue.popleft()                 # next parent
        if i < len(values) and values[i] is not None:  # left child present
            node.left = TreeNode(values[i])    # create left child
            queue.append(node.left)            # it needs children too
        i += 1                                 # consume left slot
        if i < len(values) and values[i] is not None:  # right child present
            node.right = TreeNode(values[i])   # create right child
            queue.append(node.right)           # it needs children too
        i += 1                                 # consume right slot
    return root                                # finished tree


# ============================================
# APPROACH 1: Recursive DFS with a depth parameter — O(n) time, O(h) stack
# ============================================
def level_order_dfs(root: Optional[TreeNode]) -> list[list[int]]:
    levels: list[list[int]] = []               # result grouped by depth

    def dfs(node: Optional[TreeNode], depth: int) -> None:
        if node is None:                       # empty subtree
            return                             # stop
        if depth == len(levels):               # first time reaching this depth
            levels.append([])                  # open a new level bucket
        levels[depth].append(node.val)         # record the value at its depth
        dfs(node.left, depth + 1)              # left child is one level deeper
        dfs(node.right, depth + 1)             # right child is one level deeper

    dfs(root, 0)                               # start at depth 0
    return levels                              # grouped values


# ============================================
# APPROACH 2: BFS with queue, one level per round — O(n) time, O(w) space  PREFERRED
# ============================================
def level_order(root: Optional[TreeNode]) -> list[list[int]]:
    if root is None:                           # empty tree
        return []                              # no levels
    result: list[list[int]] = []               # answer
    queue = deque([root])                      # start with the root
    while queue:                               # while nodes remain
        level: list[int] = []                  # values of this level
        for _ in range(len(queue)):            # freeze the current level size
            node = queue.popleft()             # take the next node
            level.append(node.val)             # record value
            if node.left:                      # enqueue left child
                queue.append(node.left)        # next level
            if node.right:                     # enqueue right child
                queue.append(node.right)       # next level
        result.append(level)                   # finished one level
    return result                              # all levels


# ============================================
# TEST CASES
# ============================================
t = build_tree([3, 9, 20, None, None, 15, 7])
print(level_order_dfs(t))                      # [[3], [9, 20], [15, 7]]
print(level_order(t))                          # [[3], [9, 20], [15, 7]]
print(level_order(build_tree([1])))            # [[1]]
print(level_order(build_tree([])))             # []
print(level_order(build_tree([1, 2, 3, 4, None, None, 5])))  # [[1], [2, 3], [4, 5]]
print(level_order(build_tree([1, None, 2, None, 3])))        # [[1], [2], [3]]
```

```
DFS with depth: Time O(n) | Space O(h) stack (+ output)
BFS queue:      Time O(n) | Space O(w) where w = max width  <- preferred
```

## [D059. Binary Tree Inorder/Preorder/Postorder](../../../py-practice/13-dsa-problems/06-trees/D059-binary-tree-inorder-preorder-postorder.md)

**Q.**

Given the root of a binary tree, return its inorder (Left, Node, Right), preorder (Node, Left, Right) and postorder (Left, Right, Node) traversals. Implement both recursive and iterative versions.

```
Input:    1
           \
            2
           /
          3
Inorder:   [1, 3, 2]
Preorder:  [1, 2, 3]
Postorder: [3, 2, 1]
```

**A.**

```python
from __future__ import annotations             # allow TreeNode self-reference in hints
from collections import deque                  # queue used by the builder
from typing import Optional                    # for Optional[TreeNode]


class TreeNode:
    def __init__(self, val: int = 0, left: Optional[TreeNode] = None,
                 right: Optional[TreeNode] = None) -> None:
        self.val = val                         # node value
        self.left = left                       # left child
        self.right = right                     # right child


def build_tree(values: list[Optional[int]]) -> Optional[TreeNode]:
    if not values or values[0] is None:        # empty tree
        return None                            # nothing to build
    root = TreeNode(values[0])                 # root node
    queue = deque([root])                      # nodes waiting for children
    i = 1                                      # index into values
    while queue and i < len(values):           # fill children level by level
        node = queue.popleft()                 # next parent
        if i < len(values) and values[i] is not None:  # left child present
            node.left = TreeNode(values[i])    # create left child
            queue.append(node.left)            # it needs children too
        i += 1                                 # consume left slot
        if i < len(values) and values[i] is not None:  # right child present
            node.right = TreeNode(values[i])   # create right child
            queue.append(node.right)           # it needs children too
        i += 1                                 # consume right slot
    return root                                # finished tree


# ============================================
# APPROACH 1: Recursive — O(n) time, O(h) stack (h can be n on a skewed tree)
# ============================================
def inorder_rec(root: Optional[TreeNode]) -> list[int]:
    if root is None:                           # base case
        return []                              # nothing to visit
    return inorder_rec(root.left) + [root.val] + inorder_rec(root.right)   # L, N, R


def preorder_rec(root: Optional[TreeNode]) -> list[int]:
    if root is None:                           # base case
        return []                              # nothing to visit
    return [root.val] + preorder_rec(root.left) + preorder_rec(root.right) # N, L, R


def postorder_rec(root: Optional[TreeNode]) -> list[int]:
    if root is None:                           # base case
        return []                              # nothing to visit
    return postorder_rec(root.left) + postorder_rec(root.right) + [root.val]  # L, R, N


# ============================================
# APPROACH 2: Iterative with explicit stack — O(n) time, O(h) space  PREFERRED
# ============================================
def inorder(root: Optional[TreeNode]) -> list[int]:
    result: list[int] = []                     # visit order
    stack: list[TreeNode] = []                 # nodes waiting for their turn
    curr = root                                # current node
    while curr or stack:                       # until everything is processed
        while curr:                            # go as far left as possible
            stack.append(curr)                 # remember the path
            curr = curr.left                   # descend left
        curr = stack.pop()                     # leftmost unvisited node
        result.append(curr.val)                # visit it (between children)
        curr = curr.right                      # then explore its right subtree
    return result                              # inorder values


def preorder(root: Optional[TreeNode]) -> list[int]:
    result: list[int] = []                     # visit order
    stack = [root] if root else []             # start with the root
    while stack:                               # while nodes remain
        node = stack.pop()                     # take the top node
        result.append(node.val)                # visit before children
        if node.right:                         # push right first
            stack.append(node.right)           # so left pops first
        if node.left:                          # push left second
            stack.append(node.left)            # processed next
    return result                              # preorder values


def postorder(root: Optional[TreeNode]) -> list[int]:
    result: list[int] = []                     # reversed visit order
    stack = [root] if root else []             # start with the root
    while stack:                               # while nodes remain
        node = stack.pop()                     # take the top node
        result.append(node.val)                # N, then R, then L (mirror of preorder)
        if node.left:                          # push left first
            stack.append(node.left)            # popped after right
        if node.right:                         # push right second
            stack.append(node.right)           # popped first
    return result[::-1]                        # reverse -> L, R, N


# ============================================
# TEST CASES
# ============================================
t = build_tree([1, None, 2, 3])
print(inorder_rec(t), preorder_rec(t), postorder_rec(t))   # [1, 3, 2] [1, 2, 3] [3, 2, 1]
print(inorder(t), preorder(t), postorder(t))               # [1, 3, 2] [1, 2, 3] [3, 2, 1]
b = build_tree([4, 2, 6, 1, 3, 5, 7])
print(inorder(b))                                          # [1, 2, 3, 4, 5, 6, 7]
print(preorder(b))                                         # [4, 2, 1, 3, 6, 5, 7]
print(postorder(b))                                        # [1, 3, 2, 5, 7, 6, 4]
print(inorder(None), preorder(None), postorder(None))      # [] [] []
```

```
Recursive: Time O(n) | Space O(h) stack (list concatenation here adds extra copying)
Iterative: Time O(n) | Space O(h)  <- preferred (no recursion limit issues)
```

## [D060. Diameter of Binary Tree](../../../py-practice/13-dsa-problems/06-trees/D060-diameter-of-binary-tree.md)

**Q.**

Return the length of the diameter of a binary tree: the number of **edges** on the longest path between any two nodes. The path may or may not pass through the root.

```
Input:      1
           / \
          2   3
         / \
        4   5
Output: 3   (path 4 → 2 → 1 → 3 or 5 → 2 → 1 → 3)
```

**A.**

```python
from __future__ import annotations             # allow TreeNode self-reference in hints
from collections import deque                  # queue used by the builder
from typing import Optional                    # for Optional[TreeNode]


class TreeNode:
    def __init__(self, val: int = 0, left: Optional[TreeNode] = None,
                 right: Optional[TreeNode] = None) -> None:
        self.val = val                         # node value
        self.left = left                       # left child
        self.right = right                     # right child


def build_tree(values: list[Optional[int]]) -> Optional[TreeNode]:
    if not values or values[0] is None:        # empty tree
        return None                            # nothing to build
    root = TreeNode(values[0])                 # root node
    queue = deque([root])                      # nodes waiting for children
    i = 1                                      # index into values
    while queue and i < len(values):           # fill children level by level
        node = queue.popleft()                 # next parent
        if i < len(values) and values[i] is not None:  # left child present
            node.left = TreeNode(values[i])    # create left child
            queue.append(node.left)            # it needs children too
        i += 1                                 # consume left slot
        if i < len(values) and values[i] is not None:  # right child present
            node.right = TreeNode(values[i])   # create right child
            queue.append(node.right)           # it needs children too
        i += 1                                 # consume right slot
    return root                                # finished tree


# ============================================
# APPROACH 1: Brute force — height() recomputed at every node
# O(n^2) worst case time (skewed tree), O(h) space
# ============================================
def diameter_brute(root: Optional[TreeNode]) -> int:
    def height(node: Optional[TreeNode]) -> int:
        if node is None:                       # empty subtree has height 0
            return 0                           # base case
        return 1 + max(height(node.left), height(node.right))  # nodes on longest downward path

    if root is None:                           # empty tree
        return 0                               # no edges
    through_root = height(root.left) + height(root.right)  # longest path through this node
    return max(through_root, diameter_brute(root.left), diameter_brute(root.right))  # best of all


# ============================================
# APPROACH 2: Single DFS returning height, updating best — O(n) time, O(h) space  PREFERRED
# ============================================
def diameter_of_binary_tree(root: Optional[TreeNode]) -> int:
    best = 0                                   # longest path (in edges) seen so far

    def height(node: Optional[TreeNode]) -> int:
        nonlocal best                          # we update the outer variable
        if node is None:                       # empty subtree
            return 0                           # height 0
        left = height(node.left)               # height of left subtree
        right = height(node.right)             # height of right subtree
        best = max(best, left + right)         # path through this node (edges)
        return 1 + max(left, right)            # height reported to the parent

    height(root)                               # one traversal fills `best`
    return best                                # diameter


# ============================================
# TEST CASES
# ============================================
t = build_tree([1, 2, 3, 4, 5])
print(diameter_brute(t))                       # 3
print(diameter_of_binary_tree(t))              # 3
print(diameter_of_binary_tree(build_tree([1, 2])))        # 1
print(diameter_of_binary_tree(build_tree([1])))           # 0
print(diameter_of_binary_tree(build_tree([])))            # 0
print(diameter_of_binary_tree(build_tree([1, 2, None, 3, None, 4])))  # 3
```

```
Brute force: Time O(n^2) worst | Space O(h)
Single DFS:  Time O(n)         | Space O(h)  <- preferred
```

## [D061. Path Sum](../../../py-practice/13-dsa-problems/06-trees/D061-path-sum.md)

**Q.**

Given the root of a binary tree and an integer `target_sum`, return `True` if the tree has a **root-to-leaf** path whose node values add up to `target_sum`.

```
Input:        5
             / \
            4   8
           /   / \
          11  13  4
         /  \      \
        7    2      1
        target_sum = 22
Output: True   (5 → 4 → 11 → 2)
```

**A.**

```python
from __future__ import annotations             # allow TreeNode self-reference in hints
from collections import deque                  # queue used by the builder / BFS
from typing import Optional                    # for Optional[TreeNode]


class TreeNode:
    def __init__(self, val: int = 0, left: Optional[TreeNode] = None,
                 right: Optional[TreeNode] = None) -> None:
        self.val = val                         # node value
        self.left = left                       # left child
        self.right = right                     # right child


def build_tree(values: list[Optional[int]]) -> Optional[TreeNode]:
    if not values or values[0] is None:        # empty tree
        return None                            # nothing to build
    root = TreeNode(values[0])                 # root node
    queue = deque([root])                      # nodes waiting for children
    i = 1                                      # index into values
    while queue and i < len(values):           # fill children level by level
        node = queue.popleft()                 # next parent
        if i < len(values) and values[i] is not None:  # left child present
            node.left = TreeNode(values[i])    # create left child
            queue.append(node.left)            # it needs children too
        i += 1                                 # consume left slot
        if i < len(values) and values[i] is not None:  # right child present
            node.right = TreeNode(values[i])   # create right child
            queue.append(node.right)           # it needs children too
        i += 1                                 # consume right slot
    return root                                # finished tree


# ============================================
# APPROACH 1: Brute force — enumerate all root-to-leaf paths, sum each
# O(n) time (each node visited once per path it is on -> O(n log n) balanced, O(n^2) skewed), O(n) space
# ============================================
def has_path_sum_brute(root: Optional[TreeNode], target_sum: int) -> bool:
    paths: list[list[int]] = []                # every root-to-leaf path

    def collect(node: Optional[TreeNode], path: list[int]) -> None:
        if node is None:                       # empty subtree
            return                             # stop
        path = path + [node.val]               # extend path (copy keeps siblings independent)
        if node.left is None and node.right is None:  # leaf reached
            paths.append(path)                 # store the full path
            return                             # done with this branch
        collect(node.left, path)               # explore left
        collect(node.right, path)              # explore right

    collect(root, [])                          # gather paths
    return any(sum(p) == target_sum for p in paths)  # does any path match?


# ============================================
# APPROACH 2: DFS subtracting from target — O(n) time, O(h) space  PREFERRED
# ============================================
def has_path_sum(root: Optional[TreeNode], target_sum: int) -> bool:
    if root is None:                           # empty tree has no path
        return False                           # no leaf to end on
    remaining = target_sum - root.val          # what is still needed below
    if root.left is None and root.right is None:  # a leaf
        return remaining == 0                  # path works only if nothing remains
    return (has_path_sum(root.left, remaining)       # try the left subtree
            or has_path_sum(root.right, remaining))  # or the right subtree


# ============================================
# APPROACH 3: Iterative DFS with (node, remaining) stack — O(n) time, O(h) space
# ============================================
def has_path_sum_iter(root: Optional[TreeNode], target_sum: int) -> bool:
    if root is None:                           # empty tree
        return False                           # no path
    stack = [(root, target_sum - root.val)]    # node with what is left after it
    while stack:                               # until all branches are checked
        node, remaining = stack.pop()          # next node
        if node.left is None and node.right is None and remaining == 0:  # matching leaf
            return True                        # found a path
        if node.right:                         # push right child
            stack.append((node.right, remaining - node.right.val))  # update remaining
        if node.left:                          # push left child
            stack.append((node.left, remaining - node.left.val))    # update remaining
    return False                               # no path matched


# ============================================
# TEST CASES
# ============================================
t = build_tree([5, 4, 8, 11, None, 13, 4, 7, 2, None, None, None, 1])
print(has_path_sum_brute(t, 22))               # True
print(has_path_sum(t, 22))                     # True
print(has_path_sum_iter(t, 22))                # True
print(has_path_sum(t, 5))                      # False  (5 alone is not a leaf)
print(has_path_sum(build_tree([1, 2, 3]), 5))  # False
print(has_path_sum(build_tree([]), 0))         # False
print(has_path_sum(build_tree([1, 2]), 1))     # False  (node 1 has a child, not a leaf)
print(has_path_sum(build_tree([-2, None, -3]), -5))  # True
```

```
Collect paths: Time O(n * h) | Space O(n * h)
DFS subtract:  Time O(n)     | Space O(h)  <- preferred
Iterative DFS: Time O(n)     | Space O(h)
```

## [D062. Kth Smallest Element in a BST](../../../py-practice/13-dsa-problems/06-trees/D062-kth-smallest-element-in-a-bst.md)

**Q.**

Given the root of a BST and an integer `k` (1-indexed), return the k-th smallest value in the tree.

```
Input:  root = [3,1,4,None,2], k = 1   Output: 1
Input:  root = [5,3,6,2,4,None,None,1], k = 3   Output: 3
```

**A.**

```python
from __future__ import annotations           # allow forward type hints
from collections import deque                # queue used by build()
from typing import Optional                  # Optional type hint


class TreeNode:                              # node class (given in interview)
    def __init__(self, val: int = 0, left: Optional[TreeNode] = None, right: Optional[TreeNode] = None):
        self.val = val                       # value stored in node
        self.left = left                     # left child
        self.right = right                   # right child


def build(arr: list) -> Optional[TreeNode]:  # helper: LeetCode-style level-order list -> tree
    if not arr or arr[0] is None:            # empty tree
        return None                          # nothing to build
    root = TreeNode(arr[0])                  # first value is the root
    q = deque([root])                        # nodes waiting for children
    i = 1                                    # index of next value
    while q and i < len(arr):                # while values remain
        node = q.popleft()                   # take next parent
        if i < len(arr) and arr[i] is not None:  # left child exists?
            node.left = TreeNode(arr[i])     # create it
            q.append(node.left)              # queue it
        i += 1                               # next slot
        if i < len(arr) and arr[i] is not None:  # right child exists?
            node.right = TreeNode(arr[i])    # create it
            q.append(node.right)             # queue it
        i += 1                               # next slot
    return root                              # finished tree


# ============================================
# APPROACH 1: Brute force — full recursive inorder into a list, then index
# O(n) time, O(n) space (visits every node even if k is small)
# ============================================
def kth_brute(root: Optional[TreeNode], k: int) -> int:
    out: list[int] = []                      # sorted values collected here

    def inorder(node: Optional[TreeNode]) -> None:   # left, node, right
        if node is None:                     # base case
            return                           # nothing to do
        inorder(node.left)                   # smaller values first
        out.append(node.val)                 # visit node
        inorder(node.right)                  # larger values last

    inorder(root)                            # fill the list
    return out[k - 1]                        # k is 1-indexed


# ============================================
# APPROACH 2: Iterative inorder with explicit stack + early stop ✅ PREFERRED
# O(h + k) time, O(h) space
# ============================================
def kth_smallest(root: Optional[TreeNode], k: int) -> int:
    stack: list[TreeNode] = []               # nodes whose left side is being explored
    node = root                              # current pointer
    while stack or node:                     # until nothing left to visit
        while node:                          # dive as far left as possible
            stack.append(node)               # remember the path
            node = node.left                 # go left
        node = stack.pop()                   # smallest unvisited node
        k -= 1                               # one more node counted
        if k == 0:                           # this is the k-th
            return node.val                  # done, stop early
        node = node.right                    # then explore right subtree
    raise ValueError("k is larger than tree size")  # k out of range


# ============================================
# TEST CASES
# ============================================
t1 = build([3, 1, 4, None, 2])               # small tree
t2 = build([5, 3, 6, 2, 4, None, None, 1])   # deeper tree
print(kth_brute(t1, 1))                      # Expected: 1
print(kth_smallest(t1, 1))                   # Expected: 1
print(kth_smallest(t2, 3))                   # Expected: 3
print(kth_smallest(t2, 6))                   # Expected: 6
print(kth_smallest(build([1]), 1))           # Expected: 1
```

```
Brute force: Time O(n)     | Space O(n)
Iterative:   Time O(h + k) | Space O(h) ← preferred (h = tree height)
```

## [D063. Serialize and Deserialize Binary Tree](../../../py-practice/13-dsa-problems/06-trees/D063-serialize-and-deserialize-binary-tree.md)

**Q.**

Design an algorithm to convert a binary tree into a string (`serialize`) and rebuild the exact same tree from that string (`deserialize`). Any format is allowed as long as the round trip works.

```
Input:  root = [1,2,3,None,None,4,5]
serialize   -> "1,2,#,#,3,4,#,#,5,#,#"
deserialize -> the same tree back
```

**A.**

```python
from __future__ import annotations           # allow forward type hints
from collections import deque                # queue used by build() and BFS codec
from typing import Optional                  # Optional type hint


class TreeNode:                              # node class (given in interview)
    def __init__(self, val: int = 0, left: Optional[TreeNode] = None, right: Optional[TreeNode] = None):
        self.val = val                       # value stored in node
        self.left = left                     # left child
        self.right = right                   # right child


def build(arr: list) -> Optional[TreeNode]:  # helper: LeetCode-style level-order list -> tree
    if not arr or arr[0] is None:            # empty tree
        return None                          # nothing to build
    root = TreeNode(arr[0])                  # first value is the root
    q = deque([root])                        # nodes waiting for children
    i = 1                                    # index of next value
    while q and i < len(arr):                # while values remain
        node = q.popleft()                   # take next parent
        if i < len(arr) and arr[i] is not None:  # left child exists?
            node.left = TreeNode(arr[i])     # create it
            q.append(node.left)              # queue it
        i += 1                               # next slot
        if i < len(arr) and arr[i] is not None:  # right child exists?
            node.right = TreeNode(arr[i])    # create it
            q.append(node.right)             # queue it
        i += 1                               # next slot
    return root                              # finished tree


def same(a: Optional[TreeNode], b: Optional[TreeNode]) -> bool:  # structural equality check
    if a is None or b is None:               # one side empty
        return a is b                        # equal only if both empty
    return a.val == b.val and same(a.left, b.left) and same(a.right, b.right)  # compare recursively


# ============================================
# APPROACH 1: Brute force — serialize with plain recursion and string concatenation
# O(n^2) worst case because repeated string concatenation copies text
# ============================================
def serialize_brute(root: Optional[TreeNode]) -> str:
    if root is None:                         # empty subtree
        return "#"                           # marker
    return f"{root.val}," + serialize_brute(root.left) + "," + serialize_brute(root.right)  # preorder text


# ============================================
# APPROACH 2: Preorder DFS with token list + iterator ✅ PREFERRED
# O(n) time, O(n) space (O(h) recursion)
# ============================================
class Codec:
    def serialize(self, root: Optional[TreeNode]) -> str:
        out: list[str] = []                  # tokens collected here

        def dfs(node: Optional[TreeNode]) -> None:   # preorder walk
            if node is None:                 # missing child
                out.append("#")              # write marker
                return                       # stop this branch
            out.append(str(node.val))        # write node value
            dfs(node.left)                   # then left subtree
            dfs(node.right)                  # then right subtree

        dfs(root)                            # start at root
        return ",".join(out)                 # one string

    def deserialize(self, data: str) -> Optional[TreeNode]:
        tokens = iter(data.split(","))       # iterator keeps position across recursion

        def dfs() -> Optional[TreeNode]:     # rebuild in same preorder
            tok = next(tokens)               # consume next token
            if tok == "#":                   # marker means no node
                return None                  # empty subtree
            node = TreeNode(int(tok))        # create node from value
            node.left = dfs()                # rebuild left subtree first
            node.right = dfs()               # then right subtree
            return node                      # finished subtree

        return dfs()                         # rebuild whole tree


# ============================================
# TEST CASES
# ============================================
codec = Codec()                              # codec instance
t = build([1, 2, 3, None, None, 4, 5])       # sample tree
s = codec.serialize(t)                       # serialize it
print(s)                                     # Expected: 1,2,#,#,3,4,#,#,5,#,#
print(serialize_brute(t) == s)               # Expected: True
print(same(codec.deserialize(s), t))         # Expected: True
print(codec.serialize(None))                 # Expected: #
print(codec.deserialize("#"))                # Expected: None
neg = build([-1, 0, 1])                      # negative values work too
print(same(codec.deserialize(codec.serialize(neg)), neg))  # Expected: True
```

```
Brute (string +): Time O(n^2) worst | Space O(n)
Preorder + join:  Time O(n)         | Space O(n) ← preferred
```
