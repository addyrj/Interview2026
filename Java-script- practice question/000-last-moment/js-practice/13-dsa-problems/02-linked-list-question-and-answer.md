# Linked List Q&A

## Important scenario Q&A

**Q. A linked-list reversal passes normal examples but loops on bad input. What do you do?**

**A.** State whether acyclic input is guaranteed. If it is not, detect a cycle first or reject it by contract. Verify empty and single-node lists.

## [D020. Reverse a Linked List](../../../js-practice/13-dsa-problems/02-linked-list/D020-reverse-linked-list.md)

**Q.**

Given the head of a singly linked list, reverse it and return the new head.

```
Input:  1 → 2 → 3 → 4 → 5 → null
Output: 5 → 4 → 3 → 2 → 1 → null
```

**A.**

```javascript
// ============================================
// Node class (given in interview):
// ============================================

class ListNode {
  constructor(val, next = null) {
    this.val = val;
    this.next = next;
  }
}

// Helper to create list from array:
function createList(arr) {
  if (!arr.length) return null;
  const head = new ListNode(arr[0]);
  let curr = head;
  for (let i = 1; i < arr.length; i++) {
    curr.next = new ListNode(arr[i]);
    curr = curr.next;
  }
  return head;
}

// Helper to print list:
function printList(head) {
  const vals = [];
  while (head) { vals.push(head.val); head = head.next; }
  return vals.join(' → ');
}

// ============================================
// APPROACH 1: Iterative — O(n) time, O(1) space ✅ PREFERRED
// ============================================

function reverseList(head) {
  let prev = null;
  let curr = head;
  
  while (curr !== null) {
    const nextNode = curr.next;  // Step 1: save next (we're about to overwrite it)
    curr.next = prev;             // Step 2: reverse the link
    prev = curr;                  // Step 3: advance prev
    curr = nextNode;              // Step 4: advance curr
  }
  
  return prev;  // prev is now the new head
}

// ============================================
// APPROACH 2: Recursive — O(n) time, O(n) space (call stack)
// ============================================

function reverseListRecursive(head) {
  // Base case: empty or single node
  if (head === null || head.next === null) return head;
  
  // Step 1: reverse the rest of the list
  const newHead = reverseListRecursive(head.next);
  
  // Step 2: make next node point back to current
  head.next.next = head;
  
  // Step 3: remove current's forward pointer
  head.next = null;
  
  return newHead;  // new head (was the tail)
}

// ============================================
// TEST CASES
// ============================================

let list1 = createList([1, 2, 3, 4, 5]);
console.log(printList(reverseList(list1)));         // 5 → 4 → 3 → 2 → 1

let list2 = createList([1, 2]);
console.log(printList(reverseList(list2)));         // 2 → 1

let list3 = createList([1]);
console.log(printList(reverseList(list3)));         // 1

console.log(reverseList(null));                     // null
```

```
Iterative:  Time O(n) | Space O(1) ← preferred
Recursive:  Time O(n) | Space O(n) — call stack
```

## [D120. Merge Two Sorted Lists](../../../js-practice/13-dsa-problems/02-linked-list/D120-merge-two-sorted-lists.md)

**Q.**

Given the heads of two sorted linked lists, merge them into one sorted list by splicing together the existing nodes. Return the head of the merged list.

```
Input:  l1 = 1 → 2 → 4, l2 = 1 → 3 → 4
Output: 1 → 1 → 2 → 3 → 4 → 4
```

**A.**

```javascript
// Node class (given in interview):
class ListNode {
  constructor(val, next = null) {
    this.val = val;     // value stored in node
    this.next = next;   // pointer to next node
  }
}

// Helper: build list from array
function createList(arr) {
  const dummy = new ListNode(0);   // dummy head to simplify building
  let curr = dummy;                // tail pointer
  for (const v of arr) {           // go through each value
    curr.next = new ListNode(v);   // append new node
    curr = curr.next;              // move tail forward
  }
  return dummy.next;               // real head (null if arr empty)
}

// Helper: print list as string
function printList(head) {
  const vals = [];                                   // collect values
  while (head) { vals.push(head.val); head = head.next; } // walk list
  return vals.length ? vals.join(' → ') : 'null';    // readable output
}

// ============================================
// APPROACH 1: Brute force — collect, sort, rebuild
// O(n log n) time, O(n) space (ignores that lists are already sorted)
// ============================================
function mergeBrute(l1, l2) {
  const vals = [];                                   // all values together
  while (l1) { vals.push(l1.val); l1 = l1.next; }    // read list 1
  while (l2) { vals.push(l2.val); l2 = l2.next; }    // read list 2
  vals.sort((a, b) => a - b);                        // sort numerically
  return createList(vals);                           // rebuild new list
}

// ============================================
// APPROACH 2: Iterative two-pointer with dummy — O(n+m) time, O(1) space ✅ PREFERRED
// ============================================
function mergeTwoLists(l1, l2) {
  const dummy = new ListNode(-1);   // dummy avoids special case for head
  let tail = dummy;                 // tail of the merged list

  while (l1 !== null && l2 !== null) {   // both lists still have nodes
    if (l1.val <= l2.val) {              // l1 node is smaller (<= keeps it stable)
      tail.next = l1;                    // attach l1 node
      l1 = l1.next;                      // advance l1
    } else {
      tail.next = l2;                    // attach l2 node
      l2 = l2.next;                      // advance l2
    }
    tail = tail.next;                    // move tail to newly attached node
  }

  tail.next = l1 !== null ? l1 : l2;     // attach whichever list has leftovers
  return dummy.next;                     // skip dummy
}

// ============================================
// APPROACH 3: Recursive — O(n+m) time, O(n+m) stack space
// ============================================
function mergeRecursive(l1, l2) {
  if (l1 === null) return l2;            // l1 empty -> rest is l2
  if (l2 === null) return l1;            // l2 empty -> rest is l1
  if (l1.val <= l2.val) {                // l1 head is smaller
    l1.next = mergeRecursive(l1.next, l2); // merge rest after l1
    return l1;                           // l1 is head of this merge
  }
  l2.next = mergeRecursive(l1, l2.next); // else l2 head is smaller
  return l2;                             // l2 is head of this merge
}

// ============================================
// TEST CASES
// ============================================
console.log(printList(mergeBrute(createList([1, 2, 4]), createList([1, 3, 4]))));      // 1 → 1 → 2 → 3 → 4 → 4
console.log(printList(mergeTwoLists(createList([1, 2, 4]), createList([1, 3, 4]))));   // 1 → 1 → 2 → 3 → 4 → 4
console.log(printList(mergeRecursive(createList([1, 2, 4]), createList([1, 3, 4]))));  // 1 → 1 → 2 → 3 → 4 → 4
console.log(printList(mergeTwoLists(createList([]), createList([]))));                 // null
console.log(printList(mergeTwoLists(createList([]), createList([0]))));                // 0
console.log(printList(mergeTwoLists(createList([5, 6]), createList([1, 2, 3]))));      // 1 → 2 → 3 → 5 → 6
```

```
Brute force: Time O((n+m) log(n+m)) | Space O(n+m)
Iterative:   Time O(n+m)            | Space O(1) ← preferred
Recursive:   Time O(n+m)            | Space O(n+m) — call stack
```

## [D121. Linked List Cycle (Floyd)](../../../js-practice/13-dsa-problems/02-linked-list/D121-linked-list-cycle-floyd.md)

**Q.**

Given the head of a linked list, return true if the list has a cycle (some node's next points back to an earlier node), otherwise false.

```
Input:  3 → 2 → 0 → -4 → (back to node 2)
Output: true

Input:  1 → 2 → null
Output: false
```

**A.**

```javascript
// Node class (given in interview):
class ListNode {
  constructor(val, next = null) {
    this.val = val;     // node value
    this.next = next;   // next pointer
  }
}

// Helper: build list from array; pos = index the tail connects to (-1 = no cycle)
function createList(arr, pos = -1) {
  const dummy = new ListNode(0);       // dummy head
  let curr = dummy;                    // tail pointer
  const nodes = [];                    // keep references to every node
  for (const v of arr) {               // build nodes
    curr.next = new ListNode(v);       // append
    curr = curr.next;                  // advance tail
    nodes.push(curr);                  // remember node
  }
  if (pos >= 0 && nodes.length) curr.next = nodes[pos]; // create the cycle
  return dummy.next;                   // real head
}

// ============================================
// APPROACH 1: Hash Set of visited nodes — O(n) time, O(n) space
// ============================================
function hasCycleSet(head) {
  const seen = new Set();              // stores node references
  while (head) {                       // until list ends
    if (seen.has(head)) return true;   // revisiting a node => cycle
    seen.add(head);                    // mark as visited
    head = head.next;                  // move on
  }
  return false;                        // reached null => no cycle
}

// ============================================
// APPROACH 2: Floyd's slow/fast pointers — O(n) time, O(1) space ✅ PREFERRED
// ============================================
function hasCycle(head) {
  let slow = head;                     // tortoise: 1 step at a time
  let fast = head;                     // hare: 2 steps at a time
  while (fast !== null && fast.next !== null) { // fast must have 2 nodes ahead
    slow = slow.next;                  // move slow by 1
    fast = fast.next.next;             // move fast by 2
    if (slow === fast) return true;    // they met inside the cycle
  }
  return false;                        // fast fell off the end => no cycle
}

// ============================================
// TEST CASES
// ============================================
console.log(hasCycleSet(createList([3, 2, 0, -4], 1)));  // true
console.log(hasCycle(createList([3, 2, 0, -4], 1)));     // true
console.log(hasCycle(createList([1, 2], 0)));            // true
console.log(hasCycle(createList([1], 0)));               // true (self loop)
console.log(hasCycle(createList([1, 2])));               // false
console.log(hasCycle(createList([1])));                  // false
console.log(hasCycle(null));                             // false
```

```
Hash Set: Time O(n) | Space O(n)
Floyd:    Time O(n) | Space O(1) ← preferred
```

## [D122. Linked List Cycle II (find start)](../../../js-practice/13-dsa-problems/02-linked-list/D122-linked-list-cycle-ii-find-start.md)

**Q.**

Given the head of a linked list, return the node where the cycle begins. If there is no cycle, return null. Do not modify the list.

```
Input:  3 → 2 → 0 → -4 → (back to node index 1)
Output: node with value 2
```

**A.**

```javascript
// Node class (given in interview):
class ListNode {
  constructor(val, next = null) {
    this.val = val;     // node value
    this.next = next;   // next pointer
  }
}

// Helper: build list; pos = index tail connects to (-1 = no cycle)
function createList(arr, pos = -1) {
  const dummy = new ListNode(0);       // dummy head
  let curr = dummy;                    // tail pointer
  const nodes = [];                    // node references
  for (const v of arr) {               // build nodes
    curr.next = new ListNode(v);       // append
    curr = curr.next;                  // advance
    nodes.push(curr);                  // remember
  }
  if (pos >= 0 && nodes.length) curr.next = nodes[pos]; // close the cycle
  return dummy.next;                   // real head
}

// ============================================
// APPROACH 1: Hash Set — O(n) time, O(n) space
// ============================================
function detectCycleSet(head) {
  const seen = new Set();              // visited nodes
  while (head) {                       // walk list
    if (seen.has(head)) return head;   // first repeated node = cycle start
    seen.add(head);                    // mark visited
    head = head.next;                  // advance
  }
  return null;                         // no cycle
}

// ============================================
// APPROACH 2: Floyd's two phases — O(n) time, O(1) space ✅ PREFERRED
// ============================================
function detectCycle(head) {
  let slow = head;                     // tortoise
  let fast = head;                     // hare

  // Phase 1: detect the meeting point inside the cycle
  while (fast !== null && fast.next !== null) {
    slow = slow.next;                  // 1 step
    fast = fast.next.next;             // 2 steps
    if (slow === fast) {               // met => cycle exists
      // Phase 2: find the entrance
      let start = head;                // pointer from the head
      while (start !== slow) {         // move both 1 step until they meet
        start = start.next;            // advance head pointer
        slow = slow.next;              // advance meeting-point pointer
      }
      return start;                    // cycle entrance
    }
  }
  return null;                         // fast reached the end => no cycle
}

// ============================================
// TEST CASES
// ============================================
let a = createList([3, 2, 0, -4], 1);
console.log(detectCycleSet(a).val);          // 2
console.log(detectCycle(a).val);             // 2
console.log(detectCycle(createList([1, 2], 0)).val);   // 1
console.log(detectCycle(createList([1], 0)).val);      // 1
console.log(detectCycle(createList([1, 2, 3])));       // null
console.log(detectCycle(null));                        // null
```

```
Hash Set: Time O(n) | Space O(n)
Floyd:    Time O(n) | Space O(1) ← preferred
```

## [D123. Middle of the Linked List](../../../js-practice/13-dsa-problems/02-linked-list/D123-middle-of-the-linked-list.md)

**Q.**

Given the head of a singly linked list, return the middle node. If there are two middle nodes, return the second one.

```
Input:  1 → 2 → 3 → 4 → 5
Output: node 3 (3 → 4 → 5)

Input:  1 → 2 → 3 → 4 → 5 → 6
Output: node 4 (4 → 5 → 6)
```

**A.**

```javascript
// Node class (given in interview):
class ListNode {
  constructor(val, next = null) {
    this.val = val;     // node value
    this.next = next;   // next pointer
  }
}

// Helper: build list from array
function createList(arr) {
  const dummy = new ListNode(0);              // dummy head
  let curr = dummy;                           // tail pointer
  for (const v of arr) {                      // each value
    curr.next = new ListNode(v);              // append node
    curr = curr.next;                         // advance tail
  }
  return dummy.next;                          // real head
}

// Helper: print list from a node
function printList(head) {
  const vals = [];                                        // collected values
  while (head) { vals.push(head.val); head = head.next; } // walk
  return vals.length ? vals.join(' → ') : 'null';         // readable string
}

// ============================================
// APPROACH 1: Two passes — count then walk — O(n) time, O(1) space
// ============================================
function middleTwoPass(head) {
  let n = 0, curr = head;                     // n = length
  while (curr) { n++; curr = curr.next; }     // pass 1: count nodes
  curr = head;                                // restart
  for (let i = 0; i < Math.floor(n / 2); i++) curr = curr.next; // pass 2: walk n/2 steps
  return curr;                                // middle (second one if even)
}

// ============================================
// APPROACH 2: Slow/Fast pointers — O(n) time, O(1) space ✅ PREFERRED (one pass)
// ============================================
function middleNode(head) {
  let slow = head;                            // moves 1 step
  let fast = head;                            // moves 2 steps
  while (fast !== null && fast.next !== null) { // stop when fast cannot take 2 steps
    slow = slow.next;                         // slow: 1 step
    fast = fast.next.next;                    // fast: 2 steps
  }
  return slow;                                // slow is at the middle
}

// ============================================
// TEST CASES
// ============================================
console.log(printList(middleTwoPass(createList([1, 2, 3, 4, 5]))));     // 3 → 4 → 5
console.log(printList(middleNode(createList([1, 2, 3, 4, 5]))));        // 3 → 4 → 5
console.log(printList(middleNode(createList([1, 2, 3, 4, 5, 6]))));     // 4 → 5 → 6
console.log(printList(middleNode(createList([1]))));                    // 1
console.log(printList(middleNode(createList([1, 2]))));                 // 2
console.log(printList(middleNode(null)));                               // null
```

```
Two pass:      Time O(n) | Space O(1)
Slow/Fast:     Time O(n) | Space O(1) ← preferred (single traversal)
```

## [D124. Remove Nth Node From End](../../../js-practice/13-dsa-problems/02-linked-list/D124-remove-nth-node-from-end.md)

**Q.**

Given the head of a linked list, remove the nth node from the end of the list and return its head.

```
Input:  1 → 2 → 3 → 4 → 5, n = 2
Output: 1 → 2 → 3 → 5
```

**A.**

```javascript
// Node class (given in interview):
class ListNode {
  constructor(val, next = null) {
    this.val = val;     // node value
    this.next = next;   // next pointer
  }
}

// Helper: build list from array
function createList(arr) {
  const dummy = new ListNode(0);              // dummy head
  let curr = dummy;                           // tail pointer
  for (const v of arr) {                      // each value
    curr.next = new ListNode(v);              // append node
    curr = curr.next;                         // advance tail
  }
  return dummy.next;                          // real head
}

// Helper: print list
function printList(head) {
  const vals = [];                                        // collected values
  while (head) { vals.push(head.val); head = head.next; } // walk
  return vals.length ? vals.join(' → ') : 'null';         // readable string
}

// ============================================
// APPROACH 1: Two passes — length then delete — O(n) time, O(1) space
// ============================================
function removeNthTwoPass(head, n) {
  let len = 0, curr = head;                   // count length
  while (curr) { len++; curr = curr.next; }   // pass 1
  const dummy = new ListNode(0, head);        // dummy handles deleting the head
  curr = dummy;                               // start at dummy
  for (let i = 0; i < len - n; i++) curr = curr.next; // stop before target node
  curr.next = curr.next.next;                 // unlink target
  return dummy.next;                          // new head
}

// ============================================
// APPROACH 2: One pass, fast/slow gap of n — O(n) time, O(1) space ✅ PREFERRED
// ============================================
function removeNthFromEnd(head, n) {
  const dummy = new ListNode(0, head);        // dummy so head removal works
  let fast = dummy;                           // leading pointer
  let slow = dummy;                           // trailing pointer

  for (let i = 0; i < n + 1; i++) fast = fast.next; // create gap of n+1 nodes

  while (fast !== null) {                     // move together until fast falls off
    fast = fast.next;                         // advance fast
    slow = slow.next;                         // advance slow
  }

  slow.next = slow.next.next;                 // slow is right before target: skip it
  return dummy.next;                          // new head
}

// ============================================
// TEST CASES
// ============================================
console.log(printList(removeNthTwoPass(createList([1, 2, 3, 4, 5]), 2)));  // 1 → 2 → 3 → 5
console.log(printList(removeNthFromEnd(createList([1, 2, 3, 4, 5]), 2)));  // 1 → 2 → 3 → 5
console.log(printList(removeNthFromEnd(createList([1, 2, 3, 4, 5]), 5)));  // 2 → 3 → 4 → 5 (remove head)
console.log(printList(removeNthFromEnd(createList([1, 2, 3, 4, 5]), 1)));  // 1 → 2 → 3 → 4 (remove tail)
console.log(printList(removeNthFromEnd(createList([1]), 1)));              // null
console.log(printList(removeNthFromEnd(createList([1, 2]), 1)));           // 1
```

```
Two pass:  Time O(n) | Space O(1)
One pass:  Time O(n) | Space O(1) ← preferred
```

## [D125. Palindrome Linked List](../../../js-practice/13-dsa-problems/02-linked-list/D125-palindrome-linked-list.md)

**Q.**

Given the head of a singly linked list, return true if it is a palindrome (reads the same forward and backward).

```
Input:  1 → 2 → 2 → 1
Output: true

Input:  1 → 2 → 3
Output: false
```

**A.**

```javascript
// Node class (given in interview):
class ListNode {
  constructor(val, next = null) {
    this.val = val;     // node value
    this.next = next;   // next pointer
  }
}

// Helper: build list from array
function createList(arr) {
  const dummy = new ListNode(0);              // dummy head
  let curr = dummy;                           // tail pointer
  for (const v of arr) {                      // each value
    curr.next = new ListNode(v);              // append node
    curr = curr.next;                         // advance tail
  }
  return dummy.next;                          // real head
}

// ============================================
// APPROACH 1: Copy to array + two pointers — O(n) time, O(n) space
// ============================================
function isPalindromeArray(head) {
  const vals = [];                                        // store values
  while (head) { vals.push(head.val); head = head.next; } // copy list to array
  let i = 0, j = vals.length - 1;                         // two ends
  while (i < j) {                                         // compare inward
    if (vals[i] !== vals[j]) return false;                // mismatch => not palindrome
    i++; j--;                                             // move inward
  }
  return true;                                            // all matched
}

// ============================================
// APPROACH 2: Reverse second half in place — O(n) time, O(1) space ✅ PREFERRED
// ============================================
function isPalindrome(head) {
  if (head === null || head.next === null) return true;   // 0 or 1 node is a palindrome

  // Step 1: find middle (slow ends at middle / second middle)
  let slow = head, fast = head;                           // both start at head
  while (fast !== null && fast.next !== null) {           // fast needs 2 nodes ahead
    slow = slow.next;                                     // 1 step
    fast = fast.next.next;                                // 2 steps
  }

  // Step 2: reverse the list starting from slow
  let prev = null, curr = slow;                           // standard reverse
  while (curr !== null) {                                 // until end
    const nextNode = curr.next;                           // save next
    curr.next = prev;                                     // flip link
    prev = curr;                                          // advance prev
    curr = nextNode;                                      // advance curr
  }

  // Step 3: compare first half with reversed second half
  let left = head, right = prev;                          // right = head of reversed half
  while (right !== null) {                                // second half is the shorter/equal one
    if (left.val !== right.val) return false;             // mismatch
    left = left.next;                                     // advance left
    right = right.next;                                   // advance right
  }
  return true;                                            // all matched
}

// ============================================
// TEST CASES
// ============================================
console.log(isPalindromeArray(createList([1, 2, 2, 1])));  // true
console.log(isPalindrome(createList([1, 2, 2, 1])));       // true
console.log(isPalindrome(createList([1, 2, 3, 2, 1])));    // true
console.log(isPalindrome(createList([1, 2, 3])));          // false
console.log(isPalindrome(createList([1, 2])));             // false
console.log(isPalindrome(createList([7])));                // true
console.log(isPalindrome(null));                           // true
```

```
Array copy:       Time O(n) | Space O(n)
Reverse 2nd half: Time O(n) | Space O(1) ← preferred
```

## [D126. Intersection of Two Linked Lists](../../../js-practice/13-dsa-problems/02-linked-list/D126-intersection-of-two-linked-lists.md)

**Q.**

Given the heads of two singly linked lists, return the node where they intersect (share the same node, not just equal values). If they do not intersect, return null.

```
A:      4 → 1 ↘
                 8 → 4 → 5
B: 5 → 6 → 1 ↗

Output: node 8
```

**A.**

```javascript
// Node class (given in interview):
class ListNode {
  constructor(val, next = null) {
    this.val = val;     // node value
    this.next = next;   // next pointer
  }
}

// Helper: build list from array, ending at `tail` (shared node chain or null)
function createList(arr, tail = null) {
  let head = tail;                            // build from the back
  for (let i = arr.length - 1; i >= 0; i--) { // reverse iteration
    head = new ListNode(arr[i], head);        // prepend node
  }
  return head;                                // head of list
}

// Build test data: shared part 8 → 4 → 5
const shared = createList([8, 4, 5]);         // common tail
const A = createList([4, 1], shared);         // 4 → 1 → 8 → 4 → 5
const B = createList([5, 6, 1], shared);      // 5 → 6 → 1 → 8 → 4 → 5

// ============================================
// APPROACH 1: Hash Set — O(n+m) time, O(n) space
// ============================================
function getIntersectionSet(headA, headB) {
  const seen = new Set();                     // nodes of list A
  for (let p = headA; p; p = p.next) seen.add(p);  // store every node reference
  for (let p = headB; p; p = p.next) {        // walk B
    if (seen.has(p)) return p;                // first node of B also in A
  }
  return null;                                // no intersection
}

// ============================================
// APPROACH 2: Two pointers switching heads — O(n+m) time, O(1) space ✅ PREFERRED
// ============================================
function getIntersectionNode(headA, headB) {
  if (!headA || !headB) return null;          // empty list can't intersect
  let a = headA;                              // pointer on list A
  let b = headB;                              // pointer on list B
  while (a !== b) {                           // until they meet (or both null)
    a = a === null ? headB : a.next;          // after A ends, jump to head of B
    b = b === null ? headA : b.next;          // after B ends, jump to head of A
  }
  return a;                                   // intersection node or null
}

// ============================================
// TEST CASES
// ============================================
console.log(getIntersectionSet(A, B).val);    // 8
console.log(getIntersectionNode(A, B).val);   // 8
console.log(getIntersectionNode(A, B) === shared);  // true (same node reference)

const C = createList([1, 2, 3]);              // no shared nodes
const D = createList([1, 2, 3]);              // same values, different nodes
console.log(getIntersectionNode(C, D));       // null
console.log(getIntersectionNode(null, D));    // null
console.log(getIntersectionNode(shared, shared).val);  // 8 (same list)
```

```
Hash Set:     Time O(n+m) | Space O(n)
Two pointers: Time O(n+m) | Space O(1) ← preferred
```

## [D127. Remove Duplicates from Sorted List](../../../js-practice/13-dsa-problems/02-linked-list/D127-remove-duplicates-from-sorted-list.md)

**Q.**

Given the head of a sorted linked list, delete all duplicates so each value appears only once. Return the sorted list.

```
Input:  1 → 1 → 2 → 3 → 3
Output: 1 → 2 → 3
```

**A.**

```javascript
// Node class (given in interview):
class ListNode {
  constructor(val, next = null) {
    this.val = val;     // node value
    this.next = next;   // next pointer
  }
}

// Helper: build list from array
function createList(arr) {
  const dummy = new ListNode(0);              // dummy head
  let curr = dummy;                           // tail pointer
  for (const v of arr) {                      // each value
    curr.next = new ListNode(v);              // append node
    curr = curr.next;                         // advance tail
  }
  return dummy.next;                          // real head
}

// Helper: print list
function printList(head) {
  const vals = [];                                        // collected values
  while (head) { vals.push(head.val); head = head.next; } // walk
  return vals.length ? vals.join(' → ') : 'null';         // readable string
}

// ============================================
// APPROACH 1: Set of seen values (works even if NOT sorted) — O(n) time, O(n) space
// ============================================
function deleteDuplicatesSet(head) {
  const seen = new Set();                     // values already kept
  const dummy = new ListNode(0, head);        // dummy head
  let prev = dummy;                           // last kept node
  while (prev.next) {                         // look at the next node
    if (seen.has(prev.next.val)) {            // value already seen
      prev.next = prev.next.next;             // unlink duplicate
    } else {
      seen.add(prev.next.val);                // remember value
      prev = prev.next;                       // keep node, advance
    }
  }
  return dummy.next;                          // head
}

// ============================================
// APPROACH 2: Single pass using sortedness — O(n) time, O(1) space ✅ PREFERRED
// ============================================
function deleteDuplicates(head) {
  let curr = head;                            // walker
  while (curr !== null && curr.next !== null) { // need a next node to compare
    if (curr.val === curr.next.val) {         // next is a duplicate
      curr.next = curr.next.next;             // skip it (stay on curr to check again)
    } else {
      curr = curr.next;                       // different value: move on
    }
  }
  return head;                                // head never changes
}

// ============================================
// TEST CASES
// ============================================
console.log(printList(deleteDuplicatesSet(createList([1, 1, 2, 3, 3]))));  // 1 → 2 → 3
console.log(printList(deleteDuplicates(createList([1, 1, 2, 3, 3]))));     // 1 → 2 → 3
console.log(printList(deleteDuplicates(createList([1, 1, 1]))));           // 1
console.log(printList(deleteDuplicates(createList([1, 2, 3]))));           // 1 → 2 → 3
console.log(printList(deleteDuplicates(createList([]))));                  // null
console.log(printList(deleteDuplicates(createList([5]))));                 // 5
```

```
Set:        Time O(n) | Space O(n)
Sorted scan: Time O(n) | Space O(1) ← preferred
```

## [D128. Add Two Numbers](../../../js-practice/13-dsa-problems/02-linked-list/D128-add-two-numbers.md)

**Q.**

Two non-empty linked lists represent two non-negative integers with digits stored in reverse order (one digit per node). Add the numbers and return the sum as a linked list in the same format.

```
Input:  l1 = 2 → 4 → 3 (342), l2 = 5 → 6 → 4 (465)
Output: 7 → 0 → 8 (807)
```

**A.**

```javascript
// Node class (given in interview):
class ListNode {
  constructor(val, next = null) {
    this.val = val;     // node value (a digit)
    this.next = next;   // next pointer
  }
}

// Helper: build list from array
function createList(arr) {
  const dummy = new ListNode(0);              // dummy head
  let curr = dummy;                           // tail pointer
  for (const v of arr) {                      // each value
    curr.next = new ListNode(v);              // append node
    curr = curr.next;                         // advance tail
  }
  return dummy.next;                          // real head
}

// Helper: print list
function printList(head) {
  const vals = [];                                        // collected values
  while (head) { vals.push(head.val); head = head.next; } // walk
  return vals.length ? vals.join(' → ') : 'null';         // readable string
}

// ============================================
// APPROACH 1: Convert to BigInt, add, rebuild — O(n+m) time, O(n+m) space
// (Number would lose precision for long lists, so BigInt is needed)
// ============================================
function addTwoNumbersBigInt(l1, l2) {
  const toBig = (h) => {                      // list -> BigInt (reverse order digits)
    let s = '';                               // build digit string
    while (h) { s = h.val + s; h = h.next; }  // prepend so most significant is first
    return BigInt(s);                         // convert to BigInt
  };
  const sum = (toBig(l1) + toBig(l2)).toString(); // add and stringify
  const digits = sum.split('').reverse().map(Number); // back to reverse digit array
  return createList(digits);                  // rebuild list
}

// ============================================
// APPROACH 2: Digit-by-digit with carry — O(max(n,m)) time, O(1) extra space ✅ PREFERRED
// ============================================
function addTwoNumbers(l1, l2) {
  const dummy = new ListNode(0);              // dummy head for result
  let tail = dummy;                           // tail of result list
  let carry = 0;                              // carry from previous digit

  while (l1 !== null || l2 !== null || carry !== 0) { // keep going while anything is left
    const x = l1 !== null ? l1.val : 0;       // digit from l1 (0 if ended)
    const y = l2 !== null ? l2.val : 0;       // digit from l2 (0 if ended)
    const sum = x + y + carry;                // column sum
    carry = Math.floor(sum / 10);             // new carry (0 or 1)
    tail.next = new ListNode(sum % 10);       // append the digit
    tail = tail.next;                         // advance tail
    if (l1 !== null) l1 = l1.next;            // move l1 if possible
    if (l2 !== null) l2 = l2.next;            // move l2 if possible
  }
  return dummy.next;                          // skip dummy
}

// ============================================
// TEST CASES
// ============================================
console.log(printList(addTwoNumbersBigInt(createList([2, 4, 3]), createList([5, 6, 4])))); // 7 → 0 → 8
console.log(printList(addTwoNumbers(createList([2, 4, 3]), createList([5, 6, 4]))));      // 7 → 0 → 8
console.log(printList(addTwoNumbers(createList([0]), createList([0]))));                  // 0
console.log(printList(addTwoNumbers(createList([9, 9, 9, 9, 9, 9, 9]), createList([9, 9, 9, 9])))); // 8 → 9 → 9 → 9 → 0 → 0 → 0 → 1
console.log(printList(addTwoNumbers(createList([5]), createList([5]))));                  // 0 → 1
console.log(printList(addTwoNumbers(createList([1, 8]), createList([0]))));               // 1 → 8
```

```
BigInt:     Time O(n+m) | Space O(n+m)
Carry loop: Time O(max(n,m)) | Space O(1) extra (output list excluded) ← preferred
```

## [D129. Reorder List](../../../js-practice/13-dsa-problems/02-linked-list/D129-reorder-list.md)

**Q.**

Given head of a singly linked list L0 → L1 → … → Ln-1 → Ln, reorder it in place to L0 → Ln → L1 → Ln-1 → L2 → Ln-2 → … Do not change node values, only links.

```
Input:  1 → 2 → 3 → 4 → 5
Output: 1 → 5 → 2 → 4 → 3
```

**A.**

```javascript
// Node class (given in interview):
class ListNode {
  constructor(val, next = null) {
    this.val = val;     // node value
    this.next = next;   // next pointer
  }
}

// Helper: build list from array
function createList(arr) {
  const dummy = new ListNode(0);              // dummy head
  let curr = dummy;                           // tail pointer
  for (const v of arr) {                      // each value
    curr.next = new ListNode(v);              // append node
    curr = curr.next;                         // advance tail
  }
  return dummy.next;                          // real head
}

// Helper: print list
function printList(head) {
  const vals = [];                                        // collected values
  while (head) { vals.push(head.val); head = head.next; } // walk
  return vals.length ? vals.join(' → ') : 'null';         // readable string
}

// ============================================
// APPROACH 1: Array of nodes + two pointers — O(n) time, O(n) space
// ============================================
function reorderListArray(head) {
  if (!head) return;                          // nothing to do
  const nodes = [];                           // all nodes in order
  for (let p = head; p; p = p.next) nodes.push(p); // collect references
  let i = 0, j = nodes.length - 1;            // front and back indexes
  while (i < j) {                             // until they meet
    nodes[i].next = nodes[j];                 // front -> back
    i++;                                      // move front
    if (i === j) break;                       // even/odd meet point
    nodes[j].next = nodes[i];                 // back -> next front
    j--;                                      // move back
  }
  nodes[i].next = null;                       // terminate the list (avoid a cycle)
}

// ============================================
// APPROACH 2: Middle + reverse + merge — O(n) time, O(1) space ✅ PREFERRED
// ============================================
function reorderList(head) {
  if (!head || !head.next) return;            // 0 or 1 node: already fine

  // Step 1: find the middle
  let slow = head, fast = head;               // slow/fast pointers
  while (fast.next !== null && fast.next.next !== null) { // first middle for even length
    slow = slow.next;                         // 1 step
    fast = fast.next.next;                    // 2 steps
  }

  // Step 2: reverse the second half
  let prev = null, curr = slow.next;          // second half starts after slow
  slow.next = null;                           // cut the list into two halves
  while (curr !== null) {                     // standard reverse
    const nextNode = curr.next;               // save next
    curr.next = prev;                         // flip link
    prev = curr;                              // advance prev
    curr = nextNode;                          // advance curr
  }

  // Step 3: merge alternately
  let first = head, second = prev;            // heads of both halves
  while (second !== null) {                   // second half is shorter or equal
    const t1 = first.next;                    // save next of first half
    const t2 = second.next;                   // save next of second half
    first.next = second;                      // first -> second
    second.next = t1;                         // second -> original next of first
    first = t1;                               // advance first
    second = t2;                              // advance second
  }
}

// ============================================
// TEST CASES
// ============================================
let a = createList([1, 2, 3, 4, 5]); reorderListArray(a);
console.log(printList(a));                    // 1 → 5 → 2 → 4 → 3
let b = createList([1, 2, 3, 4, 5]); reorderList(b);
console.log(printList(b));                    // 1 → 5 → 2 → 4 → 3
let c = createList([1, 2, 3, 4]); reorderList(c);
console.log(printList(c));                    // 1 → 4 → 2 → 3
let d = createList([1, 2]); reorderList(d);
console.log(printList(d));                    // 1 → 2
let e = createList([1]); reorderList(e);
console.log(printList(e));                    // 1
```

```
Array:               Time O(n) | Space O(n)
Mid + reverse + merge: Time O(n) | Space O(1) ← preferred
```

## [D130. Odd Even Linked List](../../../js-practice/13-dsa-problems/02-linked-list/D130-odd-even-linked-list.md)

**Q.**

Given the head of a singly linked list, group all nodes at odd positions together followed by nodes at even positions (positions, not values; 1-indexed). Keep the relative order inside each group. Use O(1) extra space and O(n) time.

```
Input:  1 → 2 → 3 → 4 → 5
Output: 1 → 3 → 5 → 2 → 4
```

**A.**

```javascript
// Node class (given in interview):
class ListNode {
  constructor(val, next = null) {
    this.val = val;     // node value
    this.next = next;   // next pointer
  }
}

// Helper: build list from array
function createList(arr) {
  const dummy = new ListNode(0);              // dummy head
  let curr = dummy;                           // tail pointer
  for (const v of arr) {                      // each value
    curr.next = new ListNode(v);              // append node
    curr = curr.next;                         // advance tail
  }
  return dummy.next;                          // real head
}

// Helper: print list
function printList(head) {
  const vals = [];                                        // collected values
  while (head) { vals.push(head.val); head = head.next; } // walk
  return vals.length ? vals.join(' → ') : 'null';         // readable string
}

// ============================================
// APPROACH 1: Two arrays then rebuild — O(n) time, O(n) space
// ============================================
function oddEvenArray(head) {
  const odd = [], even = [];                  // values by position parity
  let i = 1;                                  // 1-indexed position
  for (let p = head; p; p = p.next, i++) {    // walk list
    (i % 2 === 1 ? odd : even).push(p.val);   // route to odd or even bucket
  }
  return createList([...odd, ...even]);       // odd first, then even
}

// ============================================
// APPROACH 2: In-place two pointers — O(n) time, O(1) space ✅ PREFERRED
// ============================================
function oddEvenList(head) {
  if (head === null || head.next === null) return head; // 0 or 1 node: unchanged

  let odd = head;                             // tail of odd chain
  let even = head.next;                       // tail of even chain
  const evenHead = even;                      // remember start of even chain

  while (even !== null && even.next !== null) { // while an odd node follows even
    odd.next = even.next;                     // odd skips over even
    odd = odd.next;                           // advance odd tail
    even.next = odd.next;                     // even skips over the new odd
    even = even.next;                         // advance even tail
  }

  odd.next = evenHead;                        // attach even chain after the odd chain
  return head;                                // head unchanged
}

// ============================================
// TEST CASES
// ============================================
console.log(printList(oddEvenArray(createList([1, 2, 3, 4, 5]))));        // 1 → 3 → 5 → 2 → 4
console.log(printList(oddEvenList(createList([1, 2, 3, 4, 5]))));         // 1 → 3 → 5 → 2 → 4
console.log(printList(oddEvenList(createList([2, 1, 3, 5, 6, 4, 7]))));   // 2 → 3 → 6 → 7 → 1 → 5 → 4
console.log(printList(oddEvenList(createList([1, 2, 3, 4]))));            // 1 → 3 → 2 → 4
console.log(printList(oddEvenList(createList([1, 2]))));                  // 1 → 2
console.log(printList(oddEvenList(createList([1]))));                     // 1
console.log(printList(oddEvenList(null)));                                // null
```

```
Arrays:    Time O(n) | Space O(n)
In-place:  Time O(n) | Space O(1) ← preferred
```

## [D131. Swap Nodes in Pairs](../../../js-practice/13-dsa-problems/02-linked-list/D131-swap-nodes-in-pairs.md)

**Q.**

Given a linked list, swap every two adjacent nodes and return the head. Swap the nodes themselves, not just their values.

```
Input:  1 → 2 → 3 → 4
Output: 2 → 1 → 4 → 3
```

**A.**

```javascript
// Node class (given in interview):
class ListNode {
  constructor(val, next = null) {
    this.val = val;     // node value
    this.next = next;   // next pointer
  }
}

// Helper: build list from array
function createList(arr) {
  const dummy = new ListNode(0);              // dummy head
  let curr = dummy;                           // tail pointer
  for (const v of arr) {                      // each value
    curr.next = new ListNode(v);              // append node
    curr = curr.next;                         // advance tail
  }
  return dummy.next;                          // real head
}

// Helper: print list
function printList(head) {
  const vals = [];                                        // collected values
  while (head) { vals.push(head.val); head = head.next; } // walk
  return vals.length ? vals.join(' → ') : 'null';         // readable string
}

// ============================================
// APPROACH 1: Swap values (NOT allowed by the problem, but simple) — O(n) time, O(1) space
// ============================================
function swapPairsValues(head) {
  for (let p = head; p && p.next; p = p.next.next) { // step 2 nodes at a time
    const t = p.val; p.val = p.next.val; p.next.val = t; // swap the two values
  }
  return head;                                // same head
}

// ============================================
// APPROACH 2: Iterative relinking with dummy — O(n) time, O(1) space ✅ PREFERRED
// ============================================
function swapPairs(head) {
  const dummy = new ListNode(0, head);        // dummy before head
  let prev = dummy;                           // node before the current pair

  while (prev.next !== null && prev.next.next !== null) { // a full pair exists
    const a = prev.next;                      // first node of pair
    const b = a.next;                         // second node of pair

    a.next = b.next;                          // a points past the pair
    b.next = a;                               // b points back to a
    prev.next = b;                            // previous part points to b (new first)

    prev = a;                                 // a is now the tail of the swapped pair
  }
  return dummy.next;                          // new head
}

// ============================================
// APPROACH 3: Recursive — O(n) time, O(n) stack space
// ============================================
function swapPairsRec(head) {
  if (head === null || head.next === null) return head; // 0 or 1 node: nothing to swap
  const second = head.next;                   // will become the new head of the pair
  head.next = swapPairsRec(second.next);      // swap the rest and attach after head
  second.next = head;                         // second points back to head
  return second;                              // new head of this pair
}

// ============================================
// TEST CASES
// ============================================
console.log(printList(swapPairsValues(createList([1, 2, 3, 4]))));    // 2 → 1 → 4 → 3
console.log(printList(swapPairs(createList([1, 2, 3, 4]))));          // 2 → 1 → 4 → 3
console.log(printList(swapPairs(createList([1, 2, 3, 4, 5]))));       // 2 → 1 → 4 → 3 → 5
console.log(printList(swapPairsRec(createList([1, 2, 3]))));          // 2 → 1 → 3
console.log(printList(swapPairs(createList([1]))));                   // 1
console.log(printList(swapPairs(createList([]))));                    // null
```

```
Values swap: Time O(n) | Space O(1) (not valid when nodes must be swapped)
Iterative:   Time O(n) | Space O(1) ← preferred
Recursive:   Time O(n) | Space O(n)
```

## [D132. Copy List with Random Pointer](../../../js-practice/13-dsa-problems/02-linked-list/D132-copy-list-with-random-pointer.md)

**Q.**

Each node has a `next` pointer and a `random` pointer (to any node in the list or null). Create a deep copy: n brand-new nodes whose next/random pointers point to new nodes, never to the originals.

```
Input:  [[7,null],[13,0],[11,4],[10,2],[1,0]]   (value, random index)
Output: same structure, all new nodes
```

**A.**

```javascript
// Node class with random pointer:
class Node {
  constructor(val, next = null, random = null) {
    this.val = val;         // node value
    this.next = next;       // next pointer
    this.random = random;   // random pointer
  }
}

// Helper: build from [[val, randomIndex], ...]
function buildList(pairs) {
  const nodes = pairs.map(([v]) => new Node(v));       // create all nodes
  pairs.forEach(([, r], i) => {                        // wire pointers
    if (i + 1 < nodes.length) nodes[i].next = nodes[i + 1]; // next link
    if (r !== null) nodes[i].random = nodes[r];        // random link
  });
  return nodes[0] || null;                             // head
}

// Helper: serialize back to [[val, randomIndex], ...]
function serialize(head) {
  const idx = new Map();                               // node -> index
  const nodes = [];                                    // nodes in order
  for (let p = head; p; p = p.next) { idx.set(p, nodes.length); nodes.push(p); } // index nodes
  return nodes.map((n) => [n.val, n.random ? idx.get(n.random) : null]); // value + random index
}

// Helper: verify no node is shared between lists
function noSharedNodes(a, b) {
  const set = new Set();                               // originals
  for (let p = a; p; p = p.next) set.add(p);           // collect
  for (let p = b; p; p = p.next) {                     // check copy
    if (set.has(p) || (p.random && set.has(p.random))) return false; // points to original
  }
  return true;                                         // fully separate
}

// ============================================
// APPROACH 1: HashMap old -> new — O(n) time, O(n) space
// ============================================
function copyRandomListMap(head) {
  if (!head) return null;                              // empty list
  const map = new Map();                               // original -> copy
  for (let p = head; p; p = p.next) map.set(p, new Node(p.val)); // pass 1: create copies
  for (let p = head; p; p = p.next) {                  // pass 2: wire pointers
    const copy = map.get(p);                           // copy of p
    copy.next = p.next ? map.get(p.next) : null;       // copy's next
    copy.random = p.random ? map.get(p.random) : null; // copy's random
  }
  return map.get(head);                                // copy of head
}

// ============================================
// APPROACH 2: Interleave copies — O(n) time, O(1) extra space ✅ PREFERRED
// ============================================
function copyRandomList(head) {
  if (!head) return null;                              // empty list

  // Step 1: insert a copy right after every original: A → A' → B → B' ...
  for (let p = head; p; p = p.next.next) {
    p.next = new Node(p.val, p.next);                  // copy points to original's old next
  }

  // Step 2: set random of copies (copy.random = original.random.next)
  for (let p = head; p; p = p.next.next) {
    if (p.random) p.next.random = p.random.next;       // random's copy sits right after random
  }

  // Step 3: separate the two lists and restore the original
  const newHead = head.next;                           // head of copy list
  for (let p = head; p; p = p.next) {
    const copy = p.next;                               // copy of p
    p.next = copy.next;                                // restore original's next
    copy.next = copy.next ? copy.next.next : null;     // copy's next = next copy
  }
  return newHead;                                      // copy list
}

// ============================================
// TEST CASES
// ============================================
const input = [[7, null], [13, 0], [11, 4], [10, 2], [1, 0]];
const orig1 = buildList(input);
const c1 = copyRandomListMap(orig1);
console.log(JSON.stringify(serialize(c1)));            // [[7,null],[13,0],[11,4],[10,2],[1,0]]
console.log(noSharedNodes(orig1, c1));                 // true

const orig2 = buildList(input);
const c2 = copyRandomList(orig2);
console.log(JSON.stringify(serialize(c2)));            // [[7,null],[13,0],[11,4],[10,2],[1,0]]
console.log(noSharedNodes(orig2, c2));                 // true
console.log(JSON.stringify(serialize(orig2)));         // [[7,null],[13,0],[11,4],[10,2],[1,0]]  (original restored)

console.log(JSON.stringify(serialize(copyRandomList(buildList([[1, 1], [2, 1]])))));  // [[1,1],[2,1]]
console.log(copyRandomList(null));                     // null
```

```
HashMap:    Time O(n) | Space O(n)
Interleave: Time O(n) | Space O(1) extra (output excluded) ← preferred
```

## [D133. Merge K Sorted Lists](../../../js-practice/13-dsa-problems/02-linked-list/D133-merge-k-sorted-lists.md)

**Q.**

You are given an array of k sorted linked lists. Merge all of them into one sorted linked list and return it.

```
Input:  [1→4→5, 1→3→4, 2→6]
Output: 1 → 1 → 2 → 3 → 4 → 4 → 5 → 6
```

**A.**

```javascript
// Node class (given in interview):
class ListNode {
  constructor(val, next = null) {
    this.val = val;     // node value
    this.next = next;   // next pointer
  }
}

// Helper: build list from array
function createList(arr) {
  const dummy = new ListNode(0);              // dummy head
  let curr = dummy;                           // tail pointer
  for (const v of arr) {                      // each value
    curr.next = new ListNode(v);              // append node
    curr = curr.next;                         // advance tail
  }
  return dummy.next;                          // real head
}

// Helper: print list
function printList(head) {
  const vals = [];                                        // collected values
  while (head) { vals.push(head.val); head = head.next; } // walk
  return vals.length ? vals.join(' → ') : 'null';         // readable string
}

// Merge two sorted lists (see D120)
function mergeTwo(l1, l2) {
  const dummy = new ListNode(0);              // dummy head
  let tail = dummy;                           // tail of result
  while (l1 && l2) {                          // both non-empty
    if (l1.val <= l2.val) { tail.next = l1; l1 = l1.next; } // take smaller from l1
    else { tail.next = l2; l2 = l2.next; }                  // or from l2
    tail = tail.next;                         // advance tail
  }
  tail.next = l1 || l2;                       // attach remainder
  return dummy.next;                          // merged head
}

// ============================================
// APPROACH 1: Brute force — collect all values, sort, rebuild
// O(N log N) time, O(N) space  (N = total nodes)
// ============================================
function mergeKBrute(lists) {
  const vals = [];                            // every value
  for (let h of lists) {                      // each list
    while (h) { vals.push(h.val); h = h.next; } // collect values
  }
  vals.sort((a, b) => a - b);                 // sort numerically
  return createList(vals);                    // rebuild
}

// ============================================
// APPROACH 2: Merge one by one — O(k*N) time, O(1) space (slow for large k)
// ============================================
function mergeKSequential(lists) {
  let result = null;                          // merged so far
  for (const l of lists) result = mergeTwo(result, l); // fold lists in one at a time
  return result;                              // final list
}

// ============================================
// APPROACH 3: Divide and conquer — O(N log k) time, O(log k) stack ✅ PREFERRED
// ============================================
function mergeKLists(lists) {
  if (lists.length === 0) return null;        // no lists
  while (lists.length > 1) {                  // until one list remains
    const merged = [];                        // lists after this round
    for (let i = 0; i < lists.length; i += 2) { // take pairs
      const a = lists[i];                     // first of pair
      const b = i + 1 < lists.length ? lists[i + 1] : null; // second (may be missing)
      merged.push(mergeTwo(a, b));            // merge the pair
    }
    lists = merged;                           // halve the number of lists
  }
  return lists[0];                            // the single merged list
}

// ============================================
// APPROACH 4: Min-heap of k heads — O(N log k) time, O(k) space
// ============================================
class MinHeap {
  constructor() { this.h = []; }              // array-based heap of nodes
  size() { return this.h.length; }            // number of items
  push(node) {
    const h = this.h; h.push(node);           // add at the end
    let i = h.length - 1;                     // sift up
    while (i > 0) {
      const p = (i - 1) >> 1;                 // parent index
      if (h[p].val <= h[i].val) break;        // heap property OK
      [h[p], h[i]] = [h[i], h[p]]; i = p;     // swap with parent
    }
  }
  pop() {
    const h = this.h, top = h[0], last = h.pop(); // remove root
    if (h.length) {
      h[0] = last;                            // move last to root
      let i = 0;                              // sift down
      for (;;) {
        let l = 2 * i + 1, r = l + 1, m = i;  // children, smallest index
        if (l < h.length && h[l].val < h[m].val) m = l; // left smaller
        if (r < h.length && h[r].val < h[m].val) m = r; // right smaller
        if (m === i) break;                   // done
        [h[m], h[i]] = [h[i], h[m]]; i = m;   // swap down
      }
    }
    return top;                               // smallest node
  }
}

function mergeKHeap(lists) {
  const heap = new MinHeap();                 // holds current head of each list
  for (const l of lists) if (l) heap.push(l); // seed with non-empty heads
  const dummy = new ListNode(0);              // dummy head
  let tail = dummy;                           // result tail
  while (heap.size()) {                       // while any list has nodes
    const node = heap.pop();                  // smallest head overall
    tail.next = node;                         // append to result
    tail = node;                              // advance tail
    if (node.next) heap.push(node.next);      // push that list's next node
  }
  return dummy.next;                          // merged head
}

// ============================================
// TEST CASES
// ============================================
const build = () => [createList([1, 4, 5]), createList([1, 3, 4]), createList([2, 6])];
console.log(printList(mergeKBrute(build())));       // 1 → 1 → 2 → 3 → 4 → 4 → 5 → 6
console.log(printList(mergeKSequential(build())));  // 1 → 1 → 2 → 3 → 4 → 4 → 5 → 6
console.log(printList(mergeKLists(build())));       // 1 → 1 → 2 → 3 → 4 → 4 → 5 → 6
console.log(printList(mergeKHeap(build())));        // 1 → 1 → 2 → 3 → 4 → 4 → 5 → 6
console.log(printList(mergeKLists([])));            // null
console.log(printList(mergeKLists([null])));        // null
console.log(printList(mergeKHeap([null, createList([2]), createList([1])])));  // 1 → 2
```

```
Brute (sort):        Time O(N log N) | Space O(N)
Sequential merge:    Time O(k * N)   | Space O(1)
Divide and conquer:  Time O(N log k) | Space O(1) extra ← preferred
Min-heap:            Time O(N log k) | Space O(k)
```

## [D134. Delete Node in a Linked List](../../../js-practice/13-dsa-problems/02-linked-list/D134-delete-node-in-a-linked-list.md)

**Q.**

Delete a node (not the tail) from a singly linked list when you are given only access to that node, not the head. All values are unique.

```
Input:  head = 4 → 5 → 1 → 9, node = 5
Output: 4 → 1 → 9
```

**A.**

```javascript
// Node class (given in interview):
class ListNode {
  constructor(val, next = null) {
    this.val = val;     // node value
    this.next = next;   // next pointer
  }
}

// Helper: build list from array
function createList(arr) {
  const dummy = new ListNode(0);              // dummy head
  let curr = dummy;                           // tail pointer
  for (const v of arr) {                      // each value
    curr.next = new ListNode(v);              // append node
    curr = curr.next;                         // advance tail
  }
  return dummy.next;                          // real head
}

// Helper: print list
function printList(head) {
  const vals = [];                                        // collected values
  while (head) { vals.push(head.val); head = head.next; } // walk
  return vals.length ? vals.join(' → ') : 'null';         // readable string
}

// Helper: find node by value (only for tests)
function findNode(head, val) {
  while (head && head.val !== val) head = head.next;      // search
  return head;                                            // node or null
}

// ============================================
// APPROACH 1: Standard delete with head access — O(n) time, O(1) space
// (Shown for comparison; needs the head, which this problem does NOT give)
// ============================================
function deleteWithHead(head, target) {
  const dummy = new ListNode(0, head);        // dummy handles head deletion
  let prev = dummy;                           // trailing pointer
  while (prev.next && prev.next !== target) prev = prev.next; // find node before target
  if (prev.next) prev.next = prev.next.next;  // unlink target
  return dummy.next;                          // head
}

// ============================================
// APPROACH 2: Copy next value and skip next — O(1) time, O(1) space ✅ PREFERRED
// ============================================
function deleteNode(node) {
  node.val = node.next.val;                   // overwrite value with next node's value
  node.next = node.next.next;                 // unlink the next node (now a duplicate)
}

// ============================================
// TEST CASES
// ============================================
let h1 = createList([4, 5, 1, 9]);
console.log(printList(deleteWithHead(h1, findNode(h1, 5))));  // 4 → 1 → 9

let h2 = createList([4, 5, 1, 9]);
deleteNode(findNode(h2, 5));
console.log(printList(h2));                   // 4 → 1 → 9

let h3 = createList([4, 5, 1, 9]);
deleteNode(findNode(h3, 1));
console.log(printList(h3));                   // 4 → 5 → 9

let h4 = createList([4, 5, 1, 9]);
deleteNode(findNode(h4, 4));                  // deleting the head node via its reference
console.log(printList(h4));                   // 5 → 1 → 9

let h5 = createList([0, 1]);
deleteNode(findNode(h5, 0));
console.log(printList(h5));                   // 1
```

```
With head:      Time O(n) | Space O(1)
Copy-and-skip:  Time O(1) | Space O(1) ← preferred
```
