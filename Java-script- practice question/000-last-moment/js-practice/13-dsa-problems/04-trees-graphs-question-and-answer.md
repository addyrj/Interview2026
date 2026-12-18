# Trees Graphs Q&A

## Important scenario Q&A

**Q. A breadth-first search enqueues the same node repeatedly. Where should visited be updated?**

**A.** Mark it when enqueued. This bounds repeated work and keeps the first discovered distance in an unweighted graph.

## [D025. Binary Tree Traversals](../../../js-practice/13-dsa-problems/04-trees-graphs/D025-binary-tree-traversal.md)

**Q.**

Implement all three DFS traversals (inorder, preorder, postorder) and BFS (level order) traversal for a binary tree — both recursive and iterative.

```
Tree:     1
         / \
        2   3
       / \   \
      4   5   6

InOrder:    [4, 2, 5, 1, 3, 6]  (Left → Root → Right)
PreOrder:   [1, 2, 4, 5, 3, 6]  (Root → Left → Right)
PostOrder:  [4, 5, 2, 6, 3, 1]  (Left → Right → Root)
LevelOrder: [[1], [2,3], [4,5,6]]
```

**A.**

```javascript
// ============================================
// TreeNode class
// ============================================

class TreeNode {
  constructor(val, left = null, right = null) {
    this.val = val; this.left = left; this.right = right;
  }
}

// Build tree from array (level-order):
function buildTree(arr) {
  if (!arr || !arr.length) return null;
  const root = new TreeNode(arr[0]);
  const queue = [root];
  let i = 1;
  while (queue.length && i < arr.length) {
    const node = queue.shift();
    if (arr[i] != null) { node.left = new TreeNode(arr[i]); queue.push(node.left); }
    i++;
    if (i < arr.length && arr[i] != null) { node.right = new TreeNode(arr[i]); queue.push(node.right); }
    i++;
  }
  return root;
}

// ============================================
// 1. INORDER: Left → Root → Right
// ============================================

// Recursive:
function inorder(root) {
  if (!root) return [];
  return [...inorder(root.left), root.val, ...inorder(root.right)];
}

// Iterative (stack):
function inorderIterative(root) {
  const result = [], stack = [];
  let curr = root;
  
  while (curr || stack.length) {
    while (curr) {           // go as left as possible
      stack.push(curr);
      curr = curr.left;
    }
    curr = stack.pop();      // process node
    result.push(curr.val);
    curr = curr.right;       // move to right subtree
  }
  
  return result;
}

// ============================================
// 2. PREORDER: Root → Left → Right
// ============================================

function preorder(root) {
  if (!root) return [];
  return [root.val, ...preorder(root.left), ...preorder(root.right)];
}

function preorderIterative(root) {
  if (!root) return [];
  const result = [], stack = [root];
  
  while (stack.length) {
    const node = stack.pop();
    result.push(node.val);
    if (node.right) stack.push(node.right);  // push right FIRST (LIFO)
    if (node.left) stack.push(node.left);    // left processed first
  }
  
  return result;
}

// ============================================
// 3. POSTORDER: Left → Right → Root
// ============================================

function postorder(root) {
  if (!root) return [];
  return [...postorder(root.left), ...postorder(root.right), root.val];
}

function postorderIterative(root) {
  if (!root) return [];
  const result = [], stack = [root];
  
  while (stack.length) {
    const node = stack.pop();
    result.unshift(node.val);              // prepend (reverse preorder trick)
    if (node.left) stack.push(node.left);
    if (node.right) stack.push(node.right);
  }
  
  return result;
}

// ============================================
// 4. LEVEL ORDER (BFS): Row by row
// ============================================

function levelOrder(root) {
  if (!root) return [];
  const result = [], queue = [root];
  
  while (queue.length) {
    const levelSize = queue.length;   // nodes in current level
    const level = [];
    
    for (let i = 0; i < levelSize; i++) {
      const node = queue.shift();
      level.push(node.val);
      if (node.left) queue.push(node.left);
      if (node.right) queue.push(node.right);
    }
    
    result.push(level);
  }
  
  return result;
}

// ============================================
// TEST CASES
// ============================================

const root = buildTree([1, 2, 3, 4, 5, null, 6]);
//       1
//      / \
//     2   3
//    / \    \
//   4   5    6

console.log(inorder(root));          // [4, 2, 5, 1, 3, 6]
console.log(preorder(root));         // [1, 2, 4, 5, 3, 6]
console.log(postorder(root));        // [4, 5, 2, 6, 3, 1]
console.log(levelOrder(root));       // [[1],[2,3],[4,5,6]]

// Verify iterative matches recursive:
console.log(inorderIterative(root)); // [4, 2, 5, 1, 3, 6] ✅
console.log(preorderIterative(root));// [1, 2, 4, 5, 3, 6] ✅
```

## [D160. Maximum Depth of Binary Tree](../../../js-practice/13-dsa-problems/04-trees-graphs/D160-maximum-depth-of-binary-tree.md)

**Q.**

Given the root of a binary tree, return its maximum depth — the number of nodes on the longest path from the root down to the farthest leaf.

```
Tree:     3
         / \
        9  20
           / \
          15  7

Output: 3
```

**A.**

```javascript
// TreeNode class
class TreeNode {
  constructor(val, left = null, right = null) {
    this.val = val; this.left = left; this.right = right; // store value and children
  }
}

// Build tree from level-order array (null = missing node)
function buildTree(arr) {
  if (!arr || !arr.length) return null;           // empty input -> empty tree
  const root = new TreeNode(arr[0]);              // first value is the root
  const queue = [root];                           // nodes waiting for children
  let i = 1;                                      // index of next value
  while (queue.length && i < arr.length) {
    const node = queue.shift();                   // take next parent
    if (arr[i] != null) {                         // left child exists?
      node.left = new TreeNode(arr[i]);
      queue.push(node.left);
    }
    i++;
    if (i < arr.length && arr[i] != null) {       // right child exists?
      node.right = new TreeNode(arr[i]);
      queue.push(node.right);
    }
    i++;
  }
  return root;
}

// ============================================
// APPROACH 1: Recursive DFS (Optimal, simplest)
// Time: O(n) | Space: O(h) recursion stack (h = height)
// ============================================
function maxDepth(root) {
  if (!root) return 0;                            // base case: empty tree
  const left = maxDepth(root.left);               // depth of left subtree
  const right = maxDepth(root.right);             // depth of right subtree
  return 1 + Math.max(left, right);               // count this node + deeper side
}

// ============================================
// APPROACH 2: Iterative BFS (level counting)
// Time: O(n) | Space: O(w) (w = max width)
// ============================================
function maxDepthBFS(root) {
  if (!root) return 0;                            // empty tree
  let depth = 0;                                  // levels seen so far
  const queue = [root];                           // start with root level
  while (queue.length) {
    const size = queue.length;                    // nodes in current level
    for (let i = 0; i < size; i++) {
      const node = queue.shift();                 // process one node
      if (node.left) queue.push(node.left);       // enqueue next level
      if (node.right) queue.push(node.right);
    }
    depth++;                                      // one full level done
  }
  return depth;
}

// ============================================
// APPROACH 3: Iterative DFS with explicit stack (avoids recursion limit)
// Time: O(n) | Space: O(h)
// ============================================
function maxDepthStack(root) {
  if (!root) return 0;                            // empty tree
  let best = 0;                                   // deepest seen
  const stack = [[root, 1]];                      // pairs of [node, depth]
  while (stack.length) {
    const [node, d] = stack.pop();                // take a node
    best = Math.max(best, d);                     // update answer
    if (node.left) stack.push([node.left, d + 1]);
    if (node.right) stack.push([node.right, d + 1]);
  }
  return best;
}

// ============================================
// TEST CASES
// ============================================
const t1 = buildTree([3, 9, 20, null, null, 15, 7]);
console.log(maxDepth(t1));                        // 3
console.log(maxDepthBFS(t1));                     // 3
console.log(maxDepthStack(t1));                   // 3
console.log(maxDepth(buildTree([1, null, 2])));   // 2
console.log(maxDepth(null));                      // 0
console.log(maxDepth(buildTree([1])));            // 1
```

| Approach | Time | Space |
|---|---|---|
| Recursive DFS | O(n) | O(h) — O(n) skewed, O(log n) balanced |
| BFS | O(n) | O(w) |
| Iterative DFS | O(n) | O(h) |

## [D161. Invert Binary Tree](../../../js-practice/13-dsa-problems/04-trees-graphs/D161-invert-binary-tree.md)

**Q.**

Given the root of a binary tree, invert (mirror) it — swap left and right children at every node — and return the root.

```
Input:       4                Output:      4
           /   \                         /   \
          2     7                       7     2
         / \   / \                     / \   / \
        1   3 6   9                   9   6 3   1
```

**A.**

```javascript
// TreeNode class
class TreeNode {
  constructor(val, left = null, right = null) {
    this.val = val; this.left = left; this.right = right; // value + children
  }
}

// Build tree from level-order array
function buildTree(arr) {
  if (!arr || !arr.length) return null;           // empty tree
  const root = new TreeNode(arr[0]);              // root node
  const queue = [root];                           // parents waiting for children
  let i = 1;                                      // next value index
  while (queue.length && i < arr.length) {
    const node = queue.shift();                   // next parent
    if (arr[i] != null) { node.left = new TreeNode(arr[i]); queue.push(node.left); }
    i++;
    if (i < arr.length && arr[i] != null) { node.right = new TreeNode(arr[i]); queue.push(node.right); }
    i++;
  }
  return root;
}

// Level-order array (for printing); trims trailing nulls
function toArray(root) {
  const out = [], queue = [root];                 // BFS including nulls
  while (queue.length) {
    const n = queue.shift();                      // next slot
    if (n) { out.push(n.val); queue.push(n.left, n.right); } // real node
    else out.push(null);                          // missing node
  }
  while (out.length && out[out.length - 1] === null) out.pop(); // trim trailing nulls
  return out;
}

// ============================================
// APPROACH 1: Recursive DFS (Optimal)
// Time: O(n) | Space: O(h)
// ============================================
function invertTree(root) {
  if (!root) return null;                         // base case
  const left = invertTree(root.left);             // invert left subtree
  const right = invertTree(root.right);           // invert right subtree
  root.left = right;                              // swap: left gets inverted right
  root.right = left;                              // right gets inverted left
  return root;
}

// ============================================
// APPROACH 2: Iterative BFS (queue)
// Time: O(n) | Space: O(w)
// ============================================
function invertTreeBFS(root) {
  if (!root) return null;                         // empty tree
  const queue = [root];                           // start from root
  while (queue.length) {
    const node = queue.shift();                   // process node
    [node.left, node.right] = [node.right, node.left]; // swap children
    if (node.left) queue.push(node.left);         // continue with children
    if (node.right) queue.push(node.right);
  }
  return root;
}

// ============================================
// APPROACH 3: Iterative DFS (stack)
// Time: O(n) | Space: O(h)
// ============================================
function invertTreeStack(root) {
  if (!root) return null;                         // empty tree
  const stack = [root];                           // LIFO stack
  while (stack.length) {
    const node = stack.pop();                     // take node
    const tmp = node.left;                        // classic swap
    node.left = node.right;
    node.right = tmp;
    if (node.left) stack.push(node.left);         // visit children later
    if (node.right) stack.push(node.right);
  }
  return root;
}

// ============================================
// TEST CASES
// ============================================
console.log(toArray(invertTree(buildTree([4, 2, 7, 1, 3, 6, 9]))));      // [4,7,2,9,6,3,1]
console.log(toArray(invertTreeBFS(buildTree([4, 2, 7, 1, 3, 6, 9]))));   // [4,7,2,9,6,3,1]
console.log(toArray(invertTreeStack(buildTree([4, 2, 7, 1, 3, 6, 9])))); // [4,7,2,9,6,3,1]
console.log(toArray(invertTree(buildTree([2, 1, 3]))));                  // [2,3,1]
console.log(toArray(invertTree(buildTree([1, 2]))));                     // [1,null,2]
console.log(invertTree(null));                                           // null
```

| Approach | Time | Space |
|---|---|---|
| Recursive | O(n) | O(h) |
| BFS | O(n) | O(w) |
| Iterative DFS | O(n) | O(h) |

## [D162. Same Tree](../../../js-practice/13-dsa-problems/04-trees-graphs/D162-same-tree.md)

**Q.**

Given the roots of two binary trees `p` and `q`, return true if they are structurally identical and every pair of corresponding nodes has the same value.

```
p:   1       q:   1        -> true
    / \          / \
   2   3        2   3

p:   1       q:   1        -> false (different structure)
    /             \
   2               2
```

**A.**

```javascript
// TreeNode class
class TreeNode {
  constructor(val, left = null, right = null) {
    this.val = val; this.left = left; this.right = right; // value + children
  }
}

// Build tree from level-order array
function buildTree(arr) {
  if (!arr || !arr.length) return null;           // empty tree
  const root = new TreeNode(arr[0]);              // root node
  const queue = [root];                           // parents waiting for children
  let i = 1;                                      // next value index
  while (queue.length && i < arr.length) {
    const node = queue.shift();                   // next parent
    if (arr[i] != null) { node.left = new TreeNode(arr[i]); queue.push(node.left); }
    i++;
    if (i < arr.length && arr[i] != null) { node.right = new TreeNode(arr[i]); queue.push(node.right); }
    i++;
  }
  return root;
}

// ============================================
// APPROACH 1 (Brute force): Serialize both and compare strings
// Time: O(n) | Space: O(n)  — works, but uses extra memory
// ============================================
function serialize(root) {
  if (!root) return "#";                          // marker for null (keeps structure)
  return root.val + "(" + serialize(root.left) + "," + serialize(root.right) + ")";
}
function isSameTreeSerialize(p, q) {
  return serialize(p) === serialize(q);           // equal strings = equal trees
}

// ============================================
// APPROACH 2: Recursive DFS (Optimal)
// Time: O(n) | Space: O(h)
// ============================================
function isSameTree(p, q) {
  if (!p && !q) return true;                      // both empty -> same
  if (!p || !q) return false;                     // only one empty -> different
  if (p.val !== q.val) return false;              // values differ -> different
  return isSameTree(p.left, q.left) &&            // left subtrees match
         isSameTree(p.right, q.right);            // and right subtrees match
}

// ============================================
// APPROACH 3: Iterative (queue of pairs)
// Time: O(n) | Space: O(w)
// ============================================
function isSameTreeIter(p, q) {
  const queue = [[p, q]];                         // pairs to compare
  while (queue.length) {
    const [a, b] = queue.shift();                 // next pair
    if (!a && !b) continue;                       // both null: fine
    if (!a || !b || a.val !== b.val) return false; // mismatch found
    queue.push([a.left, b.left]);                 // compare left children
    queue.push([a.right, b.right]);               // compare right children
  }
  return true;                                    // no mismatch
}

// ============================================
// TEST CASES
// ============================================
console.log(isSameTree(buildTree([1, 2, 3]), buildTree([1, 2, 3])));        // true
console.log(isSameTree(buildTree([1, 2]), buildTree([1, null, 2])));        // false
console.log(isSameTree(buildTree([1, 2, 1]), buildTree([1, 1, 2])));        // false
console.log(isSameTree(null, null));                                        // true
console.log(isSameTreeIter(buildTree([1, 2, 3]), buildTree([1, 2, 3])));    // true
console.log(isSameTreeIter(buildTree([1, 2]), buildTree([1, null, 2])));    // false
console.log(isSameTreeSerialize(buildTree([1, 2, 3]), buildTree([1, 2, 3]))); // true
```

| Approach | Time | Space |
|---|---|---|
| Serialize | O(n) | O(n) |
| Recursive | O(n) | O(h) |
| Iterative | O(n) | O(w) |

## [D163. Symmetric Tree](../../../js-practice/13-dsa-problems/04-trees-graphs/D163-symmetric-tree.md)

**Q.**

Given the root of a binary tree, check whether it is a mirror of itself (symmetric around its center).

```
Symmetric:      1            Not symmetric:    1
              /   \                          /   \
             2     2                        2     2
            / \   / \                        \     \
           3   4 4   3                        3     3
```

**A.**

```javascript
// TreeNode class
class TreeNode {
  constructor(val, left = null, right = null) {
    this.val = val; this.left = left; this.right = right; // value + children
  }
}

// Build tree from level-order array
function buildTree(arr) {
  if (!arr || !arr.length) return null;           // empty tree
  const root = new TreeNode(arr[0]);              // root node
  const queue = [root];                           // parents waiting for children
  let i = 1;                                      // next value index
  while (queue.length && i < arr.length) {
    const node = queue.shift();                   // next parent
    if (arr[i] != null) { node.left = new TreeNode(arr[i]); queue.push(node.left); }
    i++;
    if (i < arr.length && arr[i] != null) { node.right = new TreeNode(arr[i]); queue.push(node.right); }
    i++;
  }
  return root;
}

// ============================================
// APPROACH 1 (Brute force): Invert a copy, then compare with original
// Time: O(n) | Space: O(n) — extra tree built
// ============================================
function cloneInverted(n) {
  if (!n) return null;                            // empty
  return new TreeNode(n.val, cloneInverted(n.right), cloneInverted(n.left)); // swap while copying
}
function same(a, b) {
  if (!a && !b) return true;                      // both empty
  if (!a || !b || a.val !== b.val) return false;  // mismatch
  return same(a.left, b.left) && same(a.right, b.right);
}
function isSymmetricBrute(root) {
  if (!root) return true;                         // empty is symmetric
  return same(root.left, cloneInverted(root.right)); // left must equal mirrored right
}

// ============================================
// APPROACH 2: Recursive mirror check (Optimal)
// Time: O(n) | Space: O(h)
// ============================================
function isSymmetric(root) {
  function isMirror(a, b) {
    if (!a && !b) return true;                    // both missing: ok
    if (!a || !b) return false;                   // one missing: not mirror
    return a.val === b.val &&                     // values match
           isMirror(a.left, b.right) &&           // outer pair
           isMirror(a.right, b.left);             // inner pair
  }
  return root === null || isMirror(root.left, root.right); // empty tree is symmetric
}

// ============================================
// APPROACH 3: Iterative with queue
// Time: O(n) | Space: O(w)
// ============================================
function isSymmetricIter(root) {
  if (!root) return true;                         // empty is symmetric
  const queue = [root.left, root.right];          // pairs stored consecutively
  while (queue.length) {
    const a = queue.shift();                      // take a pair
    const b = queue.shift();
    if (!a && !b) continue;                       // both null: fine
    if (!a || !b || a.val !== b.val) return false; // mismatch
    queue.push(a.left, b.right);                  // outer pair
    queue.push(a.right, b.left);                  // inner pair
  }
  return true;
}

// ============================================
// TEST CASES
// ============================================
const sym = buildTree([1, 2, 2, 3, 4, 4, 3]);
const asym = buildTree([1, 2, 2, null, 3, null, 3]);
console.log(isSymmetric(sym));          // true
console.log(isSymmetric(asym));         // false
console.log(isSymmetricIter(sym));      // true
console.log(isSymmetricIter(asym));     // false
console.log(isSymmetricBrute(sym));     // true
console.log(isSymmetricBrute(asym));    // false
console.log(isSymmetric(null));         // true
console.log(isSymmetric(buildTree([1]))); // true
```

| Approach | Time | Space |
|---|---|---|
| Invert + compare | O(n) | O(n) |
| Recursive mirror | O(n) | O(h) |
| Iterative queue | O(n) | O(w) |

## [D164. Validate Binary Search Tree](../../../js-practice/13-dsa-problems/04-trees-graphs/D164-validate-binary-search-tree.md)

**Q.**

Given the root of a binary tree, determine whether it is a valid BST: for every node, all values in its left subtree are strictly smaller and all values in its right subtree are strictly larger (and both subtrees are BSTs).

```
Valid:     2        Invalid:    5
          / \                  / \
         1   3                1   6
                                 / \
                                3   7   <- 3 is in right subtree of 5 but < 5
```

**A.**

```javascript
// TreeNode class
class TreeNode {
  constructor(val, left = null, right = null) {
    this.val = val; this.left = left; this.right = right; // value + children
  }
}

// Build tree from level-order array
function buildTree(arr) {
  if (!arr || !arr.length) return null;           // empty tree
  const root = new TreeNode(arr[0]);              // root node
  const queue = [root];                           // parents waiting for children
  let i = 1;                                      // next value index
  while (queue.length && i < arr.length) {
    const node = queue.shift();                   // next parent
    if (arr[i] != null) { node.left = new TreeNode(arr[i]); queue.push(node.left); }
    i++;
    if (i < arr.length && arr[i] != null) { node.right = new TreeNode(arr[i]); queue.push(node.right); }
    i++;
  }
  return root;
}

// ============================================
// APPROACH 1 (Brute force / WRONG idea shown): check only parent-child
// Fails for tree [5,1,6,null,null,3,7] -> returns true incorrectly
// ============================================
function isValidBSTWrong(root) {
  if (!root) return true;                         // empty ok
  if (root.left && root.left.val >= root.val) return false;   // only local check
  if (root.right && root.right.val <= root.val) return false; // misses deep violations
  return isValidBSTWrong(root.left) && isValidBSTWrong(root.right);
}

// ============================================
// APPROACH 2: Range (min/max) recursion (Optimal)
// Time: O(n) | Space: O(h)
// ============================================
function isValidBST(root, min = -Infinity, max = Infinity) {
  if (!root) return true;                         // empty subtree is valid
  if (root.val <= min || root.val >= max) return false; // outside allowed range
  return isValidBST(root.left, min, root.val) &&  // left must be < this node
         isValidBST(root.right, root.val, max);   // right must be > this node
}

// ============================================
// APPROACH 3: Iterative inorder, values must strictly increase
// Time: O(n) | Space: O(h)
// ============================================
function isValidBSTInorder(root) {
  const stack = [];                               // explicit stack
  let curr = root, prev = -Infinity;              // prev = last visited value
  while (curr || stack.length) {
    while (curr) { stack.push(curr); curr = curr.left; } // go far left
    curr = stack.pop();                           // visit node
    if (curr.val <= prev) return false;           // not strictly increasing
    prev = curr.val;                              // remember value
    curr = curr.right;                            // go right
  }
  return true;
}

// ============================================
// TEST CASES
// ============================================
const valid = buildTree([2, 1, 3]);
const invalid = buildTree([5, 1, 6, null, null, 3, 7]);
console.log(isValidBST(valid));                 // true
console.log(isValidBST(invalid));               // false
console.log(isValidBSTInorder(valid));          // true
console.log(isValidBSTInorder(invalid));        // false
console.log(isValidBSTWrong(invalid));          // true  (WRONG answer — shows why local check fails)
console.log(isValidBST(buildTree([2, 2, 2])));  // false (duplicates not allowed)
console.log(isValidBST(buildTree([5, 4, 6, null, null, 3, 7]))); // false
console.log(isValidBST(null));                  // true
```

| Approach | Time | Space |
|---|---|---|
| Local check (wrong) | O(n) | O(h) |
| Range recursion | O(n) | O(h) |
| Inorder iterative | O(n) | O(h) |

## [D165. Lowest Common Ancestor of a BST](../../../js-practice/13-dsa-problems/04-trees-graphs/D165-lowest-common-ancestor-of-a-bst.md)

**Q.**

Given a BST and two nodes `p` and `q`, find their lowest common ancestor — the lowest node that has both p and q as descendants (a node can be a descendant of itself).

```
BST:        6
          /   \
         2     8
        / \   / \
       0   4 7   9
          / \
         3   5

LCA(2, 8) = 6
LCA(2, 4) = 2   (node can be its own descendant)
```

**A.**

```javascript
// TreeNode class
class TreeNode {
  constructor(val, left = null, right = null) {
    this.val = val; this.left = left; this.right = right; // value + children
  }
}

// Build tree from level-order array
function buildTree(arr) {
  if (!arr || !arr.length) return null;           // empty tree
  const root = new TreeNode(arr[0]);              // root node
  const queue = [root];                           // parents waiting for children
  let i = 1;                                      // next value index
  while (queue.length && i < arr.length) {
    const node = queue.shift();                   // next parent
    if (arr[i] != null) { node.left = new TreeNode(arr[i]); queue.push(node.left); }
    i++;
    if (i < arr.length && arr[i] != null) { node.right = new TreeNode(arr[i]); queue.push(node.right); }
    i++;
  }
  return root;
}

// Find node by value in BST (helper for tests)
function find(root, v) {
  while (root && root.val !== v) root = v < root.val ? root.left : root.right; // BST search
  return root;
}

// ============================================
// APPROACH 1 (Brute force): store root-to-node paths, find last common
// Time: O(h) | Space: O(h)
// ============================================
function pathTo(root, target) {
  const path = [];                                // nodes on the way
  let cur = root;
  while (cur) {
    path.push(cur);                               // record node
    if (cur.val === target.val) break;            // reached target
    cur = target.val < cur.val ? cur.left : cur.right; // follow BST order
  }
  return path;
}
function lcaPaths(root, p, q) {
  const a = pathTo(root, p), b = pathTo(root, q); // two paths from root
  let i = 0;
  while (i < a.length && i < b.length && a[i] === b[i]) i++; // walk while same
  return a[i - 1];                                // last shared node
}

// ============================================
// APPROACH 2: Iterative BST walk (Optimal)
// Time: O(h) | Space: O(1)
// ============================================
function lowestCommonAncestor(root, p, q) {
  let cur = root;                                 // start at root
  while (cur) {
    if (p.val < cur.val && q.val < cur.val) cur = cur.left;       // both in left
    else if (p.val > cur.val && q.val > cur.val) cur = cur.right; // both in right
    else return cur;                              // split (or equal): this is LCA
  }
  return null;                                    // not found
}

// ============================================
// APPROACH 3: Recursive version
// Time: O(h) | Space: O(h)
// ============================================
function lcaRecursive(root, p, q) {
  if (p.val < root.val && q.val < root.val) return lcaRecursive(root.left, p, q);   // go left
  if (p.val > root.val && q.val > root.val) return lcaRecursive(root.right, p, q);  // go right
  return root;                                    // split point
}

// ============================================
// TEST CASES
// ============================================
const root = buildTree([6, 2, 8, 0, 4, 7, 9, null, null, 3, 5]);
console.log(lowestCommonAncestor(root, find(root, 2), find(root, 8)).val); // 6
console.log(lowestCommonAncestor(root, find(root, 2), find(root, 4)).val); // 2
console.log(lowestCommonAncestor(root, find(root, 3), find(root, 5)).val); // 4
console.log(lcaRecursive(root, find(root, 0), find(root, 5)).val);         // 2
console.log(lcaPaths(root, find(root, 7), find(root, 9)).val);             // 8
console.log(lcaPaths(root, find(root, 3), find(root, 9)).val);             // 6
```

| Approach | Time | Space |
|---|---|---|
| Path comparison | O(h) | O(h) |
| Iterative walk | O(h) | O(1) |
| Recursive | O(h) | O(h) |

h = O(log n) balanced, O(n) skewed.

## [D166. Lowest Common Ancestor of a Binary Tree](../../../js-practice/13-dsa-problems/04-trees-graphs/D166-lowest-common-ancestor-of-a-binary-tree.md)

**Q.**

Given a binary tree (not necessarily a BST) and two nodes `p` and `q`, return their lowest common ancestor. A node may be an ancestor of itself.

```
Tree:        3
           /   \
          5     1
         / \   / \
        6   2 0   8
           / \
          7   4

LCA(5, 1) = 3
LCA(5, 4) = 5
LCA(7, 4) = 2
```

**A.**

```javascript
// TreeNode class
class TreeNode {
  constructor(val, left = null, right = null) {
    this.val = val; this.left = left; this.right = right; // value + children
  }
}

// Build tree from level-order array
function buildTree(arr) {
  if (!arr || !arr.length) return null;           // empty tree
  const root = new TreeNode(arr[0]);              // root node
  const queue = [root];                           // parents waiting for children
  let i = 1;                                      // next value index
  while (queue.length && i < arr.length) {
    const node = queue.shift();                   // next parent
    if (arr[i] != null) { node.left = new TreeNode(arr[i]); queue.push(node.left); }
    i++;
    if (i < arr.length && arr[i] != null) { node.right = new TreeNode(arr[i]); queue.push(node.right); }
    i++;
  }
  return root;
}

// Find node by value (helper for tests)
function find(root, v) {
  if (!root) return null;                         // not here
  if (root.val === v) return root;                // found
  return find(root.left, v) || find(root.right, v); // search children
}

// ============================================
// APPROACH 1 (Brute force): root-to-node paths, last common node
// Time: O(n) | Space: O(n)
// ============================================
function findPath(root, target, path) {
  if (!root) return false;                        // dead end
  path.push(root);                                // tentatively add node
  if (root === target) return true;               // found target
  if (findPath(root.left, target, path) || findPath(root.right, target, path)) return true;
  path.pop();                                     // backtrack: not on this path
  return false;
}
function lcaPaths(root, p, q) {
  const a = [], b = [];                           // two paths
  findPath(root, p, a); findPath(root, q, b);     // fill both
  let i = 0;
  while (i < a.length && i < b.length && a[i] === b[i]) i++; // common prefix
  return a[i - 1];                                // last shared node
}

// ============================================
// APPROACH 2: Single-pass post-order DFS (Optimal)
// Time: O(n) | Space: O(h)
// ============================================
function lowestCommonAncestor(root, p, q) {
  if (!root || root === p || root === q) return root; // found a target or hit null
  const left = lowestCommonAncestor(root.left, p, q);   // search left
  const right = lowestCommonAncestor(root.right, p, q); // search right
  if (left && right) return root;                 // targets on different sides: LCA
  return left || right;                           // otherwise bubble up non-null side
}

// ============================================
// APPROACH 3: Parent pointers + ancestor set
// Time: O(n) | Space: O(n)
// ============================================
function lcaParents(root, p, q) {
  const parent = new Map([[root, null]]);         // child -> parent
  const stack = [root];                           // traverse whole tree
  while (stack.length) {
    const n = stack.pop();
    for (const c of [n.left, n.right]) {
      if (c) { parent.set(c, n); stack.push(c); } // record parent
    }
  }
  const anc = new Set();                          // ancestors of p
  for (let x = p; x; x = parent.get(x)) anc.add(x);
  let y = q;                                      // climb from q
  while (!anc.has(y)) y = parent.get(y);          // first shared ancestor
  return y;
}

// ============================================
// TEST CASES
// ============================================
const root = buildTree([3, 5, 1, 6, 2, 0, 8, null, null, 7, 4]);
const n = v => find(root, v);
console.log(lowestCommonAncestor(root, n(5), n(1)).val); // 3
console.log(lowestCommonAncestor(root, n(5), n(4)).val); // 5
console.log(lowestCommonAncestor(root, n(7), n(4)).val); // 2
console.log(lcaPaths(root, n(6), n(4)).val);             // 5
console.log(lcaParents(root, n(0), n(8)).val);           // 1
console.log(lcaParents(root, n(6), n(8)).val);           // 3
```

| Approach | Time | Space |
|---|---|---|
| Path comparison | O(n) | O(n) |
| Post-order DFS | O(n) | O(h) |
| Parent map | O(n) | O(n) |

## [D167. Binary Tree Level Order Traversal](../../../js-practice/13-dsa-problems/04-trees-graphs/D167-binary-tree-level-order-traversal.md)

**Q.**

Given the root of a binary tree, return the level order traversal of its nodes' values (left to right, level by level).

```
Tree:     3
         / \
        9  20
           / \
          15  7

Output: [[3], [9, 20], [15, 7]]
```

**A.**

```javascript
// TreeNode class
class TreeNode {
  constructor(val, left = null, right = null) {
    this.val = val; this.left = left; this.right = right; // value + children
  }
}

// Build tree from level-order array
function buildTree(arr) {
  if (!arr || !arr.length) return null;           // empty tree
  const root = new TreeNode(arr[0]);              // root node
  const queue = [root];                           // parents waiting for children
  let i = 1;                                      // next value index
  while (queue.length && i < arr.length) {
    const node = queue.shift();                   // next parent
    if (arr[i] != null) { node.left = new TreeNode(arr[i]); queue.push(node.left); }
    i++;
    if (i < arr.length && arr[i] != null) { node.right = new TreeNode(arr[i]); queue.push(node.right); }
    i++;
  }
  return root;
}

// ============================================
// APPROACH 1 (Brute force-ish): DFS with depth, push into result[depth]
// Time: O(n) | Space: O(h) + output
// ============================================
function levelOrderDFS(root) {
  const result = [];                              // result[d] = values at depth d
  function dfs(node, d) {
    if (!node) return;                            // nothing to do
    if (result.length === d) result.push([]);     // first time reaching depth d
    result[d].push(node.val);                     // add value to its level
    dfs(node.left, d + 1);                        // left first keeps left-to-right order
    dfs(node.right, d + 1);
  }
  dfs(root, 0);
  return result;
}

// ============================================
// APPROACH 2: BFS with level size snapshot (Optimal / standard)
// Time: O(n) | Space: O(w)
// ============================================
function levelOrder(root) {
  if (!root) return [];                           // empty tree
  const result = [], queue = [root];              // queue starts with root
  while (queue.length) {
    const size = queue.length;                    // nodes in this level
    const level = [];                             // values for this level
    for (let i = 0; i < size; i++) {
      const node = queue.shift();                 // pop next node
      level.push(node.val);                       // record value
      if (node.left) queue.push(node.left);       // enqueue next level
      if (node.right) queue.push(node.right);
    }
    result.push(level);                           // level finished
  }
  return result;
}

// ============================================
// TEST CASES
// ============================================
const t = buildTree([3, 9, 20, null, null, 15, 7]);
console.log(JSON.stringify(levelOrder(t)));       // [[3],[9,20],[15,7]]
console.log(JSON.stringify(levelOrderDFS(t)));    // [[3],[9,20],[15,7]]
console.log(JSON.stringify(levelOrder(buildTree([1]))));       // [[1]]
console.log(JSON.stringify(levelOrder(null)));                 // []
console.log(JSON.stringify(levelOrder(buildTree([1, 2, 3, 4, 5])))); // [[1],[2,3],[4,5]]
```

| Approach | Time | Space |
|---|---|---|
| DFS with depth | O(n) | O(h) |
| BFS | O(n) | O(w) |

Note: `Array.shift()` is O(n) in theory; use an index pointer for very large trees.

## [D168. Diameter of Binary Tree](../../../js-practice/13-dsa-problems/04-trees-graphs/D168-diameter-of-binary-tree.md)

**Q.**

Return the length of the diameter of a binary tree — the number of EDGES on the longest path between any two nodes. The path may or may not pass through the root.

```
Tree:       1
           / \
          2   3
         / \
        4   5

Longest path: 4 -> 2 -> 1 -> 3 (or 5 -> 2 -> 1 -> 3) = 3 edges
Output: 3
```

**A.**

```javascript
// TreeNode class
class TreeNode {
  constructor(val, left = null, right = null) {
    this.val = val; this.left = left; this.right = right; // value + children
  }
}

// Build tree from level-order array
function buildTree(arr) {
  if (!arr || !arr.length) return null;           // empty tree
  const root = new TreeNode(arr[0]);              // root node
  const queue = [root];                           // parents waiting for children
  let i = 1;                                      // next value index
  while (queue.length && i < arr.length) {
    const node = queue.shift();                   // next parent
    if (arr[i] != null) { node.left = new TreeNode(arr[i]); queue.push(node.left); }
    i++;
    if (i < arr.length && arr[i] != null) { node.right = new TreeNode(arr[i]); queue.push(node.right); }
    i++;
  }
  return root;
}

// ============================================
// APPROACH 1 (Brute force): at every node compute heights again
// Time: O(n^2) worst case (skewed) | Space: O(h)
// ============================================
function height(n) {
  if (!n) return 0;                               // empty height
  return 1 + Math.max(height(n.left), height(n.right)); // standard height
}
function diameterBrute(root) {
  if (!root) return 0;                            // empty tree
  const through = height(root.left) + height(root.right); // path via this node
  const inLeft = diameterBrute(root.left);        // best in left subtree
  const inRight = diameterBrute(root.right);      // best in right subtree
  return Math.max(through, inLeft, inRight);      // best overall
}

// ============================================
// APPROACH 2: Single-pass DFS computing height + updating best (Optimal)
// Time: O(n) | Space: O(h)
// ============================================
function diameterOfBinaryTree(root) {
  let best = 0;                                   // longest path seen (in edges)
  function depth(node) {
    if (!node) return 0;                          // empty subtree height 0
    const l = depth(node.left);                   // height of left side
    const r = depth(node.right);                  // height of right side
    best = Math.max(best, l + r);                 // path bending at this node
    return 1 + Math.max(l, r);                    // height reported to parent
  }
  depth(root);                                    // run DFS
  return best;
}

// ============================================
// TEST CASES
// ============================================
const t = buildTree([1, 2, 3, 4, 5]);
console.log(diameterOfBinaryTree(t));                       // 3
console.log(diameterBrute(t));                              // 3
console.log(diameterOfBinaryTree(buildTree([1, 2])));       // 1
console.log(diameterOfBinaryTree(buildTree([1])));          // 0
console.log(diameterOfBinaryTree(null));                    // 0
// Diameter not through the root:
const deep = buildTree([1, 2, null, 3, 4, 5, null, null, 6]);
console.log(diameterOfBinaryTree(deep));                    // 4
console.log(diameterBrute(deep));                           // 4
```

| Approach | Time | Space |
|---|---|---|
| Recompute heights | O(n^2) worst | O(h) |
| Single pass | O(n) | O(h) |

## [D169. Path Sum](../../../js-practice/13-dsa-problems/04-trees-graphs/D169-path-sum.md)

**Q.**

Given the root of a binary tree and an integer `targetSum`, return true if the tree has a ROOT-TO-LEAF path whose node values add up to `targetSum`.

```
Tree:        5
           /   \
          4     8
         /     / \
        11    13  4
       /  \         \
      7    2         1

targetSum = 22  -> true  (5 -> 4 -> 11 -> 2)
targetSum = 5   -> false (5 is not a leaf)
```

**A.**

```javascript
// TreeNode class
class TreeNode {
  constructor(val, left = null, right = null) {
    this.val = val; this.left = left; this.right = right; // value + children
  }
}

// Build tree from level-order array
function buildTree(arr) {
  if (!arr || !arr.length) return null;           // empty tree
  const root = new TreeNode(arr[0]);              // root node
  const queue = [root];                           // parents waiting for children
  let i = 1;                                      // next value index
  while (queue.length && i < arr.length) {
    const node = queue.shift();                   // next parent
    if (arr[i] != null) { node.left = new TreeNode(arr[i]); queue.push(node.left); }
    i++;
    if (i < arr.length && arr[i] != null) { node.right = new TreeNode(arr[i]); queue.push(node.right); }
    i++;
  }
  return root;
}

// ============================================
// APPROACH 1 (Brute force): collect all root-to-leaf sums, then search
// Time: O(n) | Space: O(h) + O(#leaves)
// ============================================
function hasPathSumBrute(root, target) {
  const sums = [];                                // all root-to-leaf sums
  function dfs(node, acc) {
    if (!node) return;                            // nothing here
    acc += node.val;                              // add this node
    if (!node.left && !node.right) sums.push(acc); // leaf: store sum
    dfs(node.left, acc);                          // go left
    dfs(node.right, acc);                         // go right
  }
  dfs(root, 0);
  return sums.includes(target);                   // search for target
}

// ============================================
// APPROACH 2: Recursive DFS with remaining sum (Optimal)
// Time: O(n) | Space: O(h)
// ============================================
function hasPathSum(root, target) {
  if (!root) return false;                        // no tree -> no path
  if (!root.left && !root.right) return root.val === target; // leaf: exact match
  const rest = target - root.val;                 // what children must still make
  return hasPathSum(root.left, rest) || hasPathSum(root.right, rest); // either side
}

// ============================================
// APPROACH 3: Iterative DFS with stack of [node, remaining]
// Time: O(n) | Space: O(h)
// ============================================
function hasPathSumIter(root, target) {
  if (!root) return false;                        // empty tree
  const stack = [[root, target - root.val]];      // node + remaining after it
  while (stack.length) {
    const [node, rest] = stack.pop();             // take entry
    if (!node.left && !node.right && rest === 0) return true; // leaf with zero left
    if (node.right) stack.push([node.right, rest - node.right.val]);
    if (node.left) stack.push([node.left, rest - node.left.val]);
  }
  return false;
}

// ============================================
// TEST CASES
// ============================================
const t = buildTree([5, 4, 8, 11, null, 13, 4, 7, 2, null, null, null, 1]);
console.log(hasPathSum(t, 22));                   // true
console.log(hasPathSum(t, 26));                   // true  (5+8+13)
console.log(hasPathSum(t, 5));                    // false (5 is not a leaf)
console.log(hasPathSumIter(t, 22));               // true
console.log(hasPathSumIter(t, 100));              // false
console.log(hasPathSumBrute(t, 22));              // true
console.log(hasPathSum(null, 0));                 // false
console.log(hasPathSum(buildTree([1, 2]), 1));    // false (must end at a leaf)
console.log(hasPathSum(buildTree([-2, null, -3]), -5)); // true (negative values)
```

| Approach | Time | Space |
|---|---|---|
| Collect all sums | O(n) | O(h + leaves) |
| Recursive | O(n) | O(h) |
| Iterative | O(n) | O(h) |

## [D170. Kth Smallest Element in a BST](../../../js-practice/13-dsa-problems/04-trees-graphs/D170-kth-smallest-element-in-a-bst.md)

**Q.**

Given the root of a BST and an integer `k`, return the k-th smallest value (1-indexed) among all node values.

```
BST:      3
         / \
        1   4
         \
          2

k = 1 -> 1
k = 3 -> 3
```

**A.**

```javascript
// TreeNode class
class TreeNode {
  constructor(val, left = null, right = null) {
    this.val = val; this.left = left; this.right = right; // value + children
  }
}

// Build tree from level-order array
function buildTree(arr) {
  if (!arr || !arr.length) return null;           // empty tree
  const root = new TreeNode(arr[0]);              // root node
  const queue = [root];                           // parents waiting for children
  let i = 1;                                      // next value index
  while (queue.length && i < arr.length) {
    const node = queue.shift();                   // next parent
    if (arr[i] != null) { node.left = new TreeNode(arr[i]); queue.push(node.left); }
    i++;
    if (i < arr.length && arr[i] != null) { node.right = new TreeNode(arr[i]); queue.push(node.right); }
    i++;
  }
  return root;
}

// ============================================
// APPROACH 1 (Brute force): full inorder array, then index k-1
// Time: O(n) | Space: O(n)
// ============================================
function kthSmallestBrute(root, k) {
  const arr = [];                                 // all values sorted
  function inorder(n) {
    if (!n) return;                               // nothing
    inorder(n.left);                              // smaller values first
    arr.push(n.val);                              // current
    inorder(n.right);                             // larger values after
  }
  inorder(root);
  return arr[k - 1];                              // 1-indexed -> 0-indexed
}

// ============================================
// APPROACH 2: Iterative inorder with early stop (Optimal)
// Time: O(h + k) | Space: O(h)
// ============================================
function kthSmallest(root, k) {
  const stack = [];                               // explicit stack
  let curr = root;                                // current pointer
  while (curr || stack.length) {
    while (curr) { stack.push(curr); curr = curr.left; } // dive to smallest
    curr = stack.pop();                           // next smallest value
    if (--k === 0) return curr.val;               // k-th visited -> answer
    curr = curr.right;                            // continue with right subtree
  }
  return undefined;                               // k larger than size
}

// ============================================
// APPROACH 3: Recursive with early exit
// Time: O(h + k) | Space: O(h)
// ============================================
function kthSmallestRec(root, k) {
  let count = 0, ans;                             // visited so far, answer
  function dfs(n) {
    if (!n || count >= k) return;                 // stop when found
    dfs(n.left);                                  // smaller first
    count++;                                      // visit current
    if (count === k) { ans = n.val; return; }     // found
    dfs(n.right);                                 // then larger
  }
  dfs(root);
  return ans;
}

// ============================================
// TEST CASES
// ============================================
const a = buildTree([3, 1, 4, null, 2]);
console.log(kthSmallest(a, 1));                   // 1
console.log(kthSmallest(a, 3));                   // 3
console.log(kthSmallest(a, 4));                   // 4
const b = buildTree([5, 3, 6, 2, 4, null, null, 1]);
console.log(kthSmallest(b, 3));                   // 3
console.log(kthSmallestRec(b, 6));                // 6
console.log(kthSmallestBrute(b, 1));              // 1
console.log(kthSmallest(a, 10));                  // undefined
```

| Approach | Time | Space |
|---|---|---|
| Full inorder array | O(n) | O(n) |
| Iterative early stop | O(h + k) | O(h) |
| Recursive early stop | O(h + k) | O(h) |

## [D171. Serialize and Deserialize Binary Tree](../../../js-practice/13-dsa-problems/04-trees-graphs/D171-serialize-and-deserialize-binary-tree.md)

**Q.**

Design an algorithm to convert a binary tree to a string (`serialize`) and rebuild the exact same tree from that string (`deserialize`). Any format is allowed as long as it round-trips.

```
Tree:     1
         / \
        2   3
           / \
          4   5

Serialized (preorder with null markers): "1,2,#,#,3,4,#,#,5,#,#"
```

**A.**

```javascript
// TreeNode class
class TreeNode {
  constructor(val, left = null, right = null) {
    this.val = val; this.left = left; this.right = right; // value + children
  }
}

// Build tree from level-order array
function buildTree(arr) {
  if (!arr || !arr.length) return null;           // empty tree
  const root = new TreeNode(arr[0]);              // root node
  const queue = [root];                           // parents waiting for children
  let i = 1;                                      // next value index
  while (queue.length && i < arr.length) {
    const node = queue.shift();                   // next parent
    if (arr[i] != null) { node.left = new TreeNode(arr[i]); queue.push(node.left); }
    i++;
    if (i < arr.length && arr[i] != null) { node.right = new TreeNode(arr[i]); queue.push(node.right); }
    i++;
  }
  return root;
}

// ============================================
// APPROACH 1 (Brute force-ish): inorder only — NOT enough!
// Inorder alone cannot rebuild a tree uniquely (ambiguous), shown for contrast.
// ============================================

// ============================================
// APPROACH 2: Preorder DFS with null markers (Optimal & simple)
// Time: O(n) | Space: O(n)
// ============================================
function serialize(root) {
  const out = [];                                 // tokens
  function dfs(n) {
    if (!n) { out.push("#"); return; }           // null marker
    out.push(String(n.val));                      // root first
    dfs(n.left);                                  // then left
    dfs(n.right);                                 // then right
  }
  dfs(root);
  return out.join(",");                           // single string
}

function deserialize(data) {
  const tokens = data.split(",");                 // back to tokens
  let i = 0;                                      // shared read pointer
  function build() {
    const t = tokens[i++];                        // consume next token
    if (t === "#") return null;                   // null marker -> no node
    const node = new TreeNode(Number(t));         // root
    node.left = build();                          // left subtree consumes its tokens
    node.right = build();                         // right subtree next
    return node;
  }
  return build();
}

// ============================================
// APPROACH 3: Level-order (BFS) — LeetCode's own format
// Time: O(n) | Space: O(n)
// ============================================
function serializeBFS(root) {
  if (!root) return "";                           // empty tree
  const out = [], queue = [root];                 // BFS including nulls
  while (queue.length) {
    const n = queue.shift();
    if (n) { out.push(n.val); queue.push(n.left, n.right); } // real node
    else out.push("#");                           // null marker
  }
  return out.join(",");
}

function deserializeBFS(data) {
  if (!data) return null;                         // empty string -> empty tree
  const t = data.split(",");                      // tokens
  const root = new TreeNode(Number(t[0]));        // first is root
  const queue = [root];
  let i = 1;                                      // next token
  while (queue.length) {
    const n = queue.shift();                      // parent
    if (t[i] !== "#") { n.left = new TreeNode(Number(t[i])); queue.push(n.left); }
    i++;
    if (t[i] !== "#") { n.right = new TreeNode(Number(t[i])); queue.push(n.right); }
    i++;
  }
  return root;
}

// ============================================
// TEST CASES
// ============================================
const t1 = buildTree([1, 2, 3, null, null, 4, 5]);
console.log(serialize(t1));                                  // 1,2,#,#,3,4,#,#,5,#,#
console.log(serialize(deserialize(serialize(t1))));          // 1,2,#,#,3,4,#,#,5,#,#
console.log(serializeBFS(t1));                               // 1,2,3,#,#,4,5,#,#,#,#
console.log(serializeBFS(deserializeBFS(serializeBFS(t1)))); // 1,2,3,#,#,4,5,#,#,#,#
console.log(serialize(null));                                // #
console.log(deserialize("#"));                               // null
const neg = buildTree([-1, 0, 1]);
console.log(serialize(deserialize(serialize(neg))));         // -1,0,#,#,1,#,#
```

| Approach | Time | Space |
|---|---|---|
| Preorder DFS | O(n) | O(n) string + O(h) recursion |
| BFS | O(n) | O(n) |

## [D172. Number of Islands](../../../js-practice/13-dsa-problems/04-trees-graphs/D172-number-of-islands.md)

**Q.**

Given an m x n grid of `'1'` (land) and `'0'` (water), count the islands. An island is formed by connecting adjacent land cells horizontally or vertically (not diagonally).

```
Grid:
1 1 0 0 0
1 1 0 0 0
0 0 1 0 0
0 0 0 1 1

Output: 3
```

**A.**

```javascript
// ============================================
// APPROACH 1: DFS flood fill (mutates the grid copy)
// Time: O(m*n) | Space: O(m*n) recursion worst case
// ============================================
function numIslands(grid) {
  if (!grid.length) return 0;                     // empty grid
  const g = grid.map(r => [...r]);                // copy so input is not destroyed
  const rows = g.length, cols = g[0].length;      // dimensions
  let count = 0;                                  // number of islands

  function dfs(r, c) {
    if (r < 0 || c < 0 || r >= rows || c >= cols) return; // out of bounds
    if (g[r][c] !== "1") return;                  // water or already visited
    g[r][c] = "0";                                // mark visited (sink the land)
    dfs(r + 1, c); dfs(r - 1, c);                 // down, up
    dfs(r, c + 1); dfs(r, c - 1);                 // right, left
  }

  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      if (g[r][c] === "1") {                      // found a new island
        count++;                                  // count it
        dfs(r, c);                                // erase the whole island
      }
    }
  }
  return count;
}

// ============================================
// APPROACH 2: BFS flood fill with a visited set (no mutation)
// Time: O(m*n) | Space: O(min(m,n)) queue frontier
// ============================================
function numIslandsBFS(grid) {
  if (!grid.length) return 0;                     // empty grid
  const rows = grid.length, cols = grid[0].length;
  const seen = Array.from({ length: rows }, () => Array(cols).fill(false)); // visited matrix
  const dirs = [[1, 0], [-1, 0], [0, 1], [0, -1]]; // 4 directions
  let count = 0;

  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      if (grid[r][c] !== "1" || seen[r][c]) continue; // skip water / visited
      count++;                                    // new island
      seen[r][c] = true;                          // mark start
      const queue = [[r, c]];                     // BFS queue
      while (queue.length) {
        const [x, y] = queue.shift();             // current cell
        for (const [dx, dy] of dirs) {
          const nx = x + dx, ny = y + dy;         // neighbour
          if (nx >= 0 && ny >= 0 && nx < rows && ny < cols &&
              grid[nx][ny] === "1" && !seen[nx][ny]) {
            seen[nx][ny] = true;                  // mark when enqueuing (avoids duplicates)
            queue.push([nx, ny]);
          }
        }
      }
    }
  }
  return count;
}

// ============================================
// APPROACH 3: Union-Find (good for dynamic follow-up)
// Time: O(m*n*α) | Space: O(m*n)
// ============================================
function numIslandsUF(grid) {
  if (!grid.length) return 0;
  const rows = grid.length, cols = grid[0].length;
  const parent = Array.from({ length: rows * cols }, (_, i) => i); // each cell its own set
  let count = 0;                                  // components = land cells initially
  const find = x => (parent[x] === x ? x : (parent[x] = find(parent[x]))); // path compression
  for (let r = 0; r < rows; r++)
    for (let c = 0; c < cols; c++) if (grid[r][c] === "1") count++; // count land cells
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      if (grid[r][c] !== "1") continue;
      for (const [dx, dy] of [[1, 0], [0, 1]]) {  // only right and down needed
        const nr = r + dx, nc = c + dy;
        if (nr < rows && nc < cols && grid[nr][nc] === "1") {
          const a = find(r * cols + c), b = find(nr * cols + nc); // roots
          if (a !== b) { parent[a] = b; count--; } // merge two islands -> one fewer
        }
      }
    }
  }
  return count;
}

// ============================================
// TEST CASES
// ============================================
const g1 = [
  ["1", "1", "0", "0", "0"],
  ["1", "1", "0", "0", "0"],
  ["0", "0", "1", "0", "0"],
  ["0", "0", "0", "1", "1"],
];
console.log(numIslands(g1));                      // 3
console.log(numIslandsBFS(g1));                   // 3
console.log(numIslandsUF(g1));                    // 3
console.log(numIslands([["1", "1", "1"], ["0", "1", "0"], ["1", "1", "1"]])); // 1
console.log(numIslands([["0", "0"], ["0", "0"]])); // 0
console.log(numIslands([["1", "0", "1"], ["0", "1", "0"], ["1", "0", "1"]])); // 5 (diagonals not connected)
console.log(numIslands([]));                      // 0
```

| Approach | Time | Space |
|---|---|---|
| DFS | O(m*n) | O(m*n) worst recursion |
| BFS | O(m*n) | O(min(m,n)) frontier + O(m*n) visited |
| Union-Find | O(m*n*α) | O(m*n) |

## [D173. Clone Graph](../../../js-practice/13-dsa-problems/04-trees-graphs/D173-clone-graph.md)

**Q.**

Given a reference to a node in a connected undirected graph, return a deep copy (clone) of the graph. Each node has a value and a list of neighbors.

```
Adjacency list: [[2,4],[1,3],[2,4],[1,3]]

1 --- 2
|     |
4 --- 3

Output: a brand-new graph with the same shape (no node shared with the original)
```

**A.**

```javascript
// Graph node
class Node {
  constructor(val, neighbors = []) {
    this.val = val; this.neighbors = neighbors;   // value + adjacent nodes
  }
}

// Build graph from adjacency list (1-indexed like LeetCode); returns node 1
function buildGraph(adj) {
  if (!adj.length) return null;                   // empty graph
  const nodes = adj.map((_, i) => new Node(i + 1)); // create all nodes first
  adj.forEach((list, i) => {
    nodes[i].neighbors = list.map(v => nodes[v - 1]); // wire neighbours
  });
  return nodes[0];
}

// Convert graph back to adjacency list (sorted by val) to inspect it
function toAdj(start) {
  if (!start) return [];                          // empty
  const seen = new Map(), stack = [start];        // val -> neighbours values
  seen.set(start.val, start);
  while (stack.length) {
    const n = stack.pop();
    for (const nb of n.neighbors) {
      if (!seen.has(nb.val)) { seen.set(nb.val, nb); stack.push(nb); } // discover
    }
  }
  return [...seen.values()]
    .sort((a, b) => a.val - b.val)                // order by value
    .map(n => n.neighbors.map(x => x.val));       // neighbour values
}

// ============================================
// APPROACH 1: DFS + HashMap (Optimal, common)
// Time: O(V + E) | Space: O(V)
// ============================================
function cloneGraph(node) {
  if (!node) return null;                         // empty graph
  const map = new Map();                          // original -> clone
  function dfs(n) {
    if (map.has(n)) return map.get(n);            // already cloned (handles cycles)
    const copy = new Node(n.val);                 // create clone
    map.set(n, copy);                             // register BEFORE recursing
    for (const nb of n.neighbors) copy.neighbors.push(dfs(nb)); // clone neighbours
    return copy;
  }
  return dfs(node);
}

// ============================================
// APPROACH 2: BFS + HashMap
// Time: O(V + E) | Space: O(V)
// ============================================
function cloneGraphBFS(node) {
  if (!node) return null;                         // empty graph
  const map = new Map([[node, new Node(node.val)]]); // start with clone of root
  const queue = [node];                           // BFS queue of originals
  while (queue.length) {
    const cur = queue.shift();                    // original node
    for (const nb of cur.neighbors) {
      if (!map.has(nb)) {                         // first visit
        map.set(nb, new Node(nb.val));            // create clone
        queue.push(nb);                           // explore later
      }
      map.get(cur).neighbors.push(map.get(nb));   // link clones
    }
  }
  return map.get(node);
}

// ============================================
// TEST CASES
// ============================================
const g = buildGraph([[2, 4], [1, 3], [2, 4], [1, 3]]);
const c1 = cloneGraph(g);
console.log(JSON.stringify(toAdj(c1)));           // [[2,4],[1,3],[2,4],[1,3]]
console.log(c1 !== g, c1.neighbors[0] !== g.neighbors[0]); // true true  (deep copy)
const c2 = cloneGraphBFS(g);
console.log(JSON.stringify(toAdj(c2)));           // [[2,4],[1,3],[2,4],[1,3]]
console.log(JSON.stringify(toAdj(cloneGraph(buildGraph([[]]))))); // [[]]
console.log(cloneGraph(buildGraph([])));          // null
console.log(JSON.stringify(toAdj(cloneGraph(buildGraph([[2], [1]]))))); // [[2],[1]]
```

| Approach | Time | Space |
|---|---|---|
| DFS + map | O(V + E) | O(V) map + O(V) recursion |
| BFS + map | O(V + E) | O(V) |

## [D174. Course Schedule (Topological Sort)](../../../js-practice/13-dsa-problems/04-trees-graphs/D174-course-schedule-topological-sort.md)

**Q.**

There are `numCourses` courses labeled `0..n-1`. `prerequisites[i] = [a, b]` means you must take course `b` before `a`. Return true if you can finish all courses (i.e. the dependency graph has no cycle).

```
numCourses = 2, prerequisites = [[1,0]]       -> true   (0 -> 1)
numCourses = 2, prerequisites = [[1,0],[0,1]] -> false  (cycle)
```

**A.**

```javascript
// ============================================
// APPROACH 1: Kahn's algorithm (BFS topological sort) — Optimal
// Time: O(V + E) | Space: O(V + E)
// ============================================
function canFinish(numCourses, prerequisites) {
  const adj = Array.from({ length: numCourses }, () => []); // adj[b] = courses unlocked by b
  const indeg = Array(numCourses).fill(0);        // number of unmet prerequisites
  for (const [a, b] of prerequisites) {
    adj[b].push(a);                               // edge b -> a
    indeg[a]++;                                   // a has one more prerequisite
  }
  const queue = [];                               // courses ready to take
  for (let i = 0; i < numCourses; i++) if (indeg[i] === 0) queue.push(i); // no prerequisites
  let taken = 0;                                  // courses completed
  while (queue.length) {
    const c = queue.shift();                      // take a ready course
    taken++;                                      // count it
    for (const nxt of adj[c]) {
      if (--indeg[nxt] === 0) queue.push(nxt);    // prerequisite satisfied -> maybe ready
    }
  }
  return taken === numCourses;                    // all taken <=> no cycle
}

// ============================================
// APPROACH 2: DFS with 3 states (0=unvisited, 1=visiting, 2=done)
// Time: O(V + E) | Space: O(V + E)
// ============================================
function canFinishDFS(numCourses, prerequisites) {
  const adj = Array.from({ length: numCourses }, () => []);
  for (const [a, b] of prerequisites) adj[b].push(a); // edge b -> a
  const state = Array(numCourses).fill(0);        // visit state per node
  function hasCycle(u) {
    if (state[u] === 1) return true;              // back edge to node on current path
    if (state[u] === 2) return false;             // already proven safe
    state[u] = 1;                                 // mark: on current path
    for (const v of adj[u]) if (hasCycle(v)) return true; // explore
    state[u] = 2;                                 // finished: no cycle through u
    return false;
  }
  for (let i = 0; i < numCourses; i++) if (hasCycle(i)) return false;
  return true;
}

// ============================================
// APPROACH 3 (Brute force): repeatedly remove nodes with no prerequisites
// Time: O(V * (V + E)) | Space: O(V + E)
// ============================================
function canFinishBrute(numCourses, prerequisites) {
  let edges = [...prerequisites];                 // remaining dependencies
  const removed = new Set();                      // finished courses
  let progress = true;
  while (progress) {
    progress = false;
    for (let c = 0; c < numCourses; c++) {
      if (removed.has(c)) continue;
      if (!edges.some(([a]) => a === c)) {        // no remaining prerequisite for c
        removed.add(c);                           // take c
        edges = edges.filter(([, b]) => b !== c); // c no longer blocks anyone
        progress = true;
      }
    }
  }
  return removed.size === numCourses;
}

// ============================================
// TEST CASES
// ============================================
console.log(canFinish(2, [[1, 0]]));                          // true
console.log(canFinish(2, [[1, 0], [0, 1]]));                  // false
console.log(canFinish(4, [[1, 0], [2, 1], [3, 2]]));          // true
console.log(canFinish(3, [[0, 1], [1, 2], [2, 0]]));          // false
console.log(canFinishDFS(2, [[1, 0], [0, 1]]));               // false
console.log(canFinishDFS(5, [[1, 0], [2, 0], [3, 1], [3, 2]])); // true
console.log(canFinishBrute(2, [[1, 0], [0, 1]]));             // false
console.log(canFinish(1, []));                                // true
```

| Approach | Time | Space |
|---|---|---|
| Kahn's BFS | O(V + E) | O(V + E) |
| DFS 3-state | O(V + E) | O(V + E) |
| Repeated removal | O(V * (V + E)) | O(V + E) |

## [D175. Rotting Oranges (Multi-Source BFS)](../../../js-practice/13-dsa-problems/04-trees-graphs/D175-rotting-oranges-multi-source-bfs.md)

**Q.**

Grid cells: `0` empty, `1` fresh orange, `2` rotten orange. Each minute, every fresh orange 4-directionally adjacent to a rotten one becomes rotten. Return the minimum minutes until no fresh orange remains, or `-1` if impossible.

```
Grid:           After 1 min:      ... After 4 min:
2 1 1           2 2 1             2 2 2
1 1 0           2 1 0             2 2 0
0 1 1           0 1 1             0 2 2

Output: 4
```

**A.**

```javascript
// ============================================
// APPROACH 1 (Brute force): simulate minute by minute scanning the whole grid
// Time: O((m*n)^2) worst | Space: O(m*n)
// ============================================
function orangesRottingBrute(grid) {
  const g = grid.map(r => [...r]);                // work on a copy
  const rows = g.length, cols = g[0].length;
  let minutes = 0;
  while (true) {
    const toRot = [];                             // fresh cells that rot this minute
    for (let r = 0; r < rows; r++)
      for (let c = 0; c < cols; c++)
        if (g[r][c] === 1 &&
            [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dr, dc]) => {
              const nr = r + dr, nc = c + dc;     // neighbour
              return nr >= 0 && nc >= 0 && nr < rows && nc < cols && g[nr][nc] === 2;
            })) toRot.push([r, c]);               // has a rotten neighbour
    if (!toRot.length) break;                     // nothing changes -> stop
    for (const [r, c] of toRot) g[r][c] = 2;      // rot them all simultaneously
    minutes++;                                    // one minute passed
  }
  return g.flat().includes(1) ? -1 : minutes;     // fresh left -> impossible
}

// ============================================
// APPROACH 2: Multi-source BFS (Optimal)
// Time: O(m*n) | Space: O(m*n)
// ============================================
function orangesRotting(grid) {
  const rows = grid.length, cols = grid[0].length;
  const g = grid.map(r => [...r]);                // avoid mutating input
  const queue = [];                               // all rotten oranges (level 0)
  let fresh = 0;                                  // count of fresh oranges
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      if (g[r][c] === 2) queue.push([r, c]);      // source
      else if (g[r][c] === 1) fresh++;            // to be infected
    }
  }
  const dirs = [[1, 0], [-1, 0], [0, 1], [0, -1]];
  let minutes = 0;
  let head = 0;                                   // index pointer (avoids O(n) shift)
  while (head < queue.length && fresh > 0) {
    const size = queue.length - head;             // nodes in current minute
    for (let i = 0; i < size; i++) {
      const [r, c] = queue[head++];               // dequeue
      for (const [dr, dc] of dirs) {
        const nr = r + dr, nc = c + dc;
        if (nr >= 0 && nc >= 0 && nr < rows && nc < cols && g[nr][nc] === 1) {
          g[nr][nc] = 2;                          // infect
          fresh--;                                // one less fresh
          queue.push([nr, nc]);                   // spreads next minute
        }
      }
    }
    minutes++;                                    // a full minute elapsed
  }
  return fresh === 0 ? minutes : -1;              // leftover fresh -> unreachable
}

// ============================================
// TEST CASES
// ============================================
console.log(orangesRotting([[2, 1, 1], [1, 1, 0], [0, 1, 1]]));  // 4
console.log(orangesRotting([[2, 1, 1], [0, 1, 1], [1, 0, 1]]));  // -1
console.log(orangesRotting([[0, 2]]));                           // 0
console.log(orangesRotting([[0]]));                              // 0
console.log(orangesRotting([[1]]));                              // -1
console.log(orangesRottingBrute([[2, 1, 1], [1, 1, 0], [0, 1, 1]])); // 4
console.log(orangesRottingBrute([[2, 1, 1], [0, 1, 1], [1, 0, 1]])); // -1
console.log(orangesRotting([[2, 1, 1, 1, 2]]));                  // 2
```

| Approach | Time | Space |
|---|---|---|
| Simulation | O((m*n)^2) worst | O(m*n) |
| Multi-source BFS | O(m*n) | O(m*n) |

## [D176. Word Ladder](../../../js-practice/13-dsa-problems/04-trees-graphs/D176-word-ladder.md)

**Q.**

Given `beginWord`, `endWord` and a `wordList`, return the number of words in the shortest transformation sequence from `beginWord` to `endWord`, changing one letter at a time, where every intermediate word must be in `wordList`. Return 0 if none exists.

```
beginWord = "hit", endWord = "cog"
wordList = ["hot","dot","dog","lot","log","cog"]

hit -> hot -> dot -> dog -> cog   => 5 words

If "cog" is not in the list -> 0
```

**A.**

```javascript
// ============================================
// APPROACH 1 (Brute force-ish): BFS comparing against every word in the list
// Time: O(N^2 * L) | Space: O(N)
// ============================================
function ladderLengthBrute(beginWord, endWord, wordList) {
  const diffOne = (a, b) => {                     // do a and b differ by exactly one letter?
    let d = 0;
    for (let i = 0; i < a.length; i++) if (a[i] !== b[i] && ++d > 1) return false;
    return d === 1;
  };
  const words = new Set(wordList);                // remaining unvisited words
  if (!words.has(endWord)) return 0;              // target unreachable
  let queue = [beginWord], steps = 1;             // level-by-level BFS
  while (queue.length) {
    const next = [];
    for (const w of queue) {
      if (w === endWord) return steps;            // reached target
      for (const cand of [...words]) {            // scan entire list
        if (diffOne(w, cand)) { words.delete(cand); next.push(cand); } // visit once
      }
    }
    queue = next;
    steps++;                                      // next level
  }
  return 0;
}

// ============================================
// APPROACH 2: BFS generating all 26*L neighbours (Optimal-ish)
// Time: O(N * L^2 * 26) | Space: O(N * L)
// ============================================
function ladderLength(beginWord, endWord, wordList) {
  const dict = new Set(wordList);                 // O(1) lookup
  if (!dict.has(endWord)) return 0;               // impossible
  const queue = [[beginWord, 1]];                 // [word, length so far]
  const seen = new Set([beginWord]);              // avoid revisiting
  let head = 0;                                   // index pointer instead of shift
  while (head < queue.length) {
    const [word, steps] = queue[head++];          // next word
    if (word === endWord) return steps;           // BFS: first hit is shortest
    for (let i = 0; i < word.length; i++) {
      for (let c = 97; c <= 122; c++) {           // 'a'..'z'
        const next = word.slice(0, i) + String.fromCharCode(c) + word.slice(i + 1); // change one letter
        if (dict.has(next) && !seen.has(next)) {  // valid unseen word
          seen.add(next);                         // mark on enqueue
          queue.push([next, steps + 1]);
        }
      }
    }
  }
  return 0;                                       // no path
}

// ============================================
// APPROACH 3: Bidirectional BFS (fastest in practice)
// Time: ~O(N * L^2 * 26) but explores far fewer nodes | Space: O(N * L)
// ============================================
function ladderLengthBi(beginWord, endWord, wordList) {
  const dict = new Set(wordList);
  if (!dict.has(endWord)) return 0;
  let front = new Set([beginWord]), back = new Set([endWord]); // two frontiers
  let steps = 1;
  while (front.size && back.size) {
    if (front.size > back.size) [front, back] = [back, front]; // expand smaller side
    const next = new Set();
    for (const word of front) {
      for (let i = 0; i < word.length; i++) {
        for (let c = 97; c <= 122; c++) {
          const nw = word.slice(0, i) + String.fromCharCode(c) + word.slice(i + 1);
          if (back.has(nw)) return steps + 1;     // frontiers meet
          if (dict.has(nw)) { dict.delete(nw); next.add(nw); } // visit once
        }
      }
    }
    front = next;
    steps++;
  }
  return 0;
}

// ============================================
// TEST CASES
// ============================================
const list = ["hot", "dot", "dog", "lot", "log", "cog"];
console.log(ladderLength("hit", "cog", list));                   // 5
console.log(ladderLength("hit", "cog", ["hot", "dot", "dog", "lot", "log"])); // 0
console.log(ladderLengthBi("hit", "cog", list));                 // 5
console.log(ladderLengthBi("hit", "cog", ["hot", "dot", "dog", "lot", "log"])); // 0
console.log(ladderLengthBrute("hit", "cog", list));              // 5
console.log(ladderLength("a", "c", ["a", "b", "c"]));            // 2
console.log(ladderLength("hot", "dog", ["hot", "dog"]));         // 0
```

N = words, L = word length.

| Approach | Time | Space |
|---|---|---|
| Compare with all words | O(N^2 * L) | O(N) |
| Generate 26*L neighbours | O(N * L^2 * 26) | O(N * L) |
| Bidirectional BFS | same bound, much faster in practice | O(N * L) |

## [D177. Graph Valid Tree / Cycle Detection](../../../js-practice/13-dsa-problems/04-trees-graphs/D177-graph-valid-tree-cycle-detection.md)

**Q.**

Given `n` nodes labeled `0..n-1` and a list of undirected `edges`, decide whether the edges form a valid tree. Also learn how to detect a cycle in an undirected graph.

```
n = 5, edges = [[0,1],[0,2],[0,3],[1,4]]  -> true
n = 5, edges = [[0,1],[1,2],[2,3],[1,3],[1,4]] -> false  (cycle 1-2-3)
n = 4, edges = [[0,1],[2,3]] -> false (disconnected)
```

**A.**

```javascript
// ============================================
// APPROACH 1: Union-Find (Optimal, clean)
// Time: O(E * α(n)) | Space: O(n)
// ============================================
function validTree(n, edges) {
  if (edges.length !== n - 1) return false;       // tree needs exactly n-1 edges
  const parent = Array.from({ length: n }, (_, i) => i); // each node its own set
  const find = x => {
    while (parent[x] !== x) {
      parent[x] = parent[parent[x]];              // path halving
      x = parent[x];
    }
    return x;
  };
  for (const [a, b] of edges) {
    const ra = find(a), rb = find(b);             // roots of both endpoints
    if (ra === rb) return false;                  // already connected -> cycle
    parent[ra] = rb;                              // union the two sets
  }
  return true;                                    // n-1 edges, no cycle -> connected tree
}

// ============================================
// APPROACH 2: DFS — check connectivity + cycle via parent tracking
// Time: O(n + E) | Space: O(n + E)
// ============================================
function validTreeDFS(n, edges) {
  if (edges.length !== n - 1) return false;       // quick reject
  const adj = Array.from({ length: n }, () => []);
  for (const [a, b] of edges) { adj[a].push(b); adj[b].push(a); } // undirected
  const seen = new Set();                         // visited nodes
  function dfs(node, par) {
    if (seen.has(node)) return false;             // reached again -> cycle
    seen.add(node);                               // mark visited
    for (const nb of adj[node]) {
      if (nb === par) continue;                   // skip the edge we came from
      if (!dfs(nb, node)) return false;           // cycle found deeper
    }
    return true;
  }
  return dfs(0, -1) && seen.size === n;           // no cycle AND all nodes reached
}

// ============================================
// APPROACH 3: BFS connectivity (with n-1 edges check)
// Time: O(n + E) | Space: O(n + E)
// ============================================
function validTreeBFS(n, edges) {
  if (edges.length !== n - 1) return false;       // n-1 edges required
  const adj = Array.from({ length: n }, () => []);
  for (const [a, b] of edges) { adj[a].push(b); adj[b].push(a); }
  const seen = new Set([0]), queue = [0];         // start from node 0
  while (queue.length) {
    const u = queue.shift();
    for (const v of adj[u]) {
      if (!seen.has(v)) { seen.add(v); queue.push(v); } // explore
    }
  }
  return seen.size === n;                         // n-1 edges + connected => tree
}

// ============================================
// TEST CASES
// ============================================
console.log(validTree(5, [[0, 1], [0, 2], [0, 3], [1, 4]]));         // true
console.log(validTree(5, [[0, 1], [1, 2], [2, 3], [1, 3], [1, 4]])); // false
console.log(validTree(4, [[0, 1], [2, 3]]));                         // false
console.log(validTreeDFS(5, [[0, 1], [0, 2], [0, 3], [1, 4]]));      // true
console.log(validTreeDFS(4, [[0, 1], [1, 2], [2, 0]]));              // false
console.log(validTreeBFS(5, [[0, 1], [0, 2], [0, 3], [1, 4]]));      // true
console.log(validTreeBFS(4, [[0, 1], [2, 3], [2, 3]]));              // false
console.log(validTree(1, []));                                       // true
```

| Approach | Time | Space |
|---|---|---|
| Union-Find | O(E * α(n)) | O(n) |
| DFS | O(n + E) | O(n + E) |
| BFS | O(n + E) | O(n + E) |
