# Stack Queue Q&A

## Important scenario Q&A

**Q. A queue built on array shift slows down at scale. What representation do you choose?**

**A.** Use a head index with periodic compaction or a ring buffer. Compare amortized cost and make sure removed values do not remain referenced indefinitely.

## [D010. Valid Parentheses](../../../js-practice/13-dsa-problems/03-stack-queue/D010-valid-parentheses.md)

**Q.**

Given a string `s` containing only `(`, `)`, `{`, `}`, `[`, `]`, determine if the input string is valid. Valid means: open brackets must be closed by the same type in the correct order.

```javascript
isValid('()');        // true
isValid('()[]{}');   // true
isValid('(]');        // false
isValid('([)]');      // false
isValid('{[]}');      // true
isValid('');          // true
```

**A.**

```javascript
// ============================================
// SOLUTION — O(n) time, O(n) space
// ============================================

function isValid(s) {
  const stack = [];
  
  // Map: closing bracket → its matching opening bracket
  const matchMap = {
    ')': '(',
    '}': '{',
    ']': '['
  };
  
  for (const char of s) {
    if (char === '(' || char === '{' || char === '[') {
      stack.push(char);           // open bracket — push to stack
    } else {
      // closing bracket — check if it matches the top of stack
      if (stack.length === 0 || stack[stack.length - 1] !== matchMap[char]) {
        return false;             // mismatch or empty stack
      }
      stack.pop();                // valid match — pop the open bracket
    }
  }
  
  return stack.length === 0;      // valid only if all brackets matched
}

// ============================================
// TEST CASES
// ============================================

console.log(isValid('()'));       // true
console.log(isValid('()[]{}')); // true
console.log(isValid('(]'));       // false
console.log(isValid('([)]'));     // false — ([ ok, then ) doesn't match [
console.log(isValid('{[]}'));     // true
console.log(isValid(''));         // true (empty = valid)
console.log(isValid('{'));        // false (unclosed bracket)

// WALKTHROUGH for '([)]':
// '(' → stack: ['(']
// '[' → stack: ['(', '[']
// ')' → matchMap[')']='(', top='[' → '(' ≠ '[' → return false ✅
```

```
Time:  O(n) — one pass through string
Space: O(n) — stack can hold all chars in worst case: "((((("
```

## [D140. Min Stack](../../../js-practice/13-dsa-problems/03-stack-queue/D140-min-stack.md)

**Q.**

Design a stack that supports `push`, `pop`, `top` and `getMin` — all in O(1) time.

```
push(-2), push(0), push(-3)
getMin() → -3
pop()
top()    → 0
getMin() → -2
```

**A.**

```javascript
// ============================================
// APPROACH 1: Brute force — O(n) getMin
// ============================================

class MinStackBrute {
  constructor() {
    this.data = [];                        // single array
  }
  push(x) { this.data.push(x); }           // O(1)
  pop() { return this.data.pop(); }        // O(1)
  top() { return this.data[this.data.length - 1]; } // O(1)
  getMin() { return Math.min(...this.data); }       // O(n) scan — too slow
}

// ============================================
// APPROACH 2: Two stacks — O(1) everything ✅ PREFERRED
// ============================================

class MinStack {
  constructor() {
    this.stack = [];     // normal values
    this.minStack = [];  // minStack[i] = min of stack[0..i]
  }

  push(x) {
    this.stack.push(x);                                   // store value
    const curMin = this.minStack.length
      ? Math.min(x, this.minStack[this.minStack.length - 1]) // compare with previous min
      : x;                                                // first element is the min
    this.minStack.push(curMin);                           // record min at this level
  }

  pop() {
    this.minStack.pop();       // drop min for this level
    return this.stack.pop();   // drop and return value
  }

  top() {
    return this.stack[this.stack.length - 1]; // peek last value
  }

  getMin() {
    return this.minStack[this.minStack.length - 1]; // peek last min
  }
}

// ============================================
// TEST CASES
// ============================================

const s = new MinStack();      // create stack
s.push(-2);                    // stack: -2
s.push(0);                     // stack: -2, 0
s.push(-3);                    // stack: -2, 0, -3
console.log(s.getMin());       // -3
s.pop();                       // remove -3
console.log(s.top());          // 0
console.log(s.getMin());       // -2

const b = new MinStackBrute(); // brute version check
b.push(5); b.push(2); b.push(7);
console.log(b.getMin());       // 2

const s2 = new MinStack();
s2.push(2); s2.push(2); s2.push(1); // duplicates of min are fine
s2.pop();
console.log(s2.getMin());      // 2
```

```
Brute force: push/pop/top O(1) | getMin O(n) | Space O(n)
Two stacks:  all ops O(1)      | Space O(n) extra
```

## [D141. Implement Queue using Stacks](../../../js-practice/13-dsa-problems/03-stack-queue/D141-implement-queue-using-stacks.md)

**Q.**

Implement a FIFO queue using only two stacks. Support `push`, `pop`, `peek`, `empty`.

```
push(1), push(2)
peek() → 1
pop()  → 1
empty() → false
```

**A.**

```javascript
// ============================================
// APPROACH 1: Move on every push — push O(n), pop O(1)
// ============================================

class QueueCostlyPush {
  constructor() {
    this.main = [];                      // holds items, oldest on top
  }
  push(x) {
    const tmp = [];                      // temporary stack
    while (this.main.length) tmp.push(this.main.pop()); // empty main into tmp
    this.main.push(x);                   // put new item at the bottom
    while (tmp.length) this.main.push(tmp.pop());       // restore old items on top
  }
  pop() { return this.main.pop(); }      // oldest is on top
  peek() { return this.main[this.main.length - 1]; }
  empty() { return this.main.length === 0; }
}

// ============================================
// APPROACH 2: Two stacks, lazy transfer — amortized O(1) ✅ PREFERRED
// ============================================

class MyQueue {
  constructor() {
    this.inStack = [];   // receives new pushes
    this.outStack = [];  // serves pop/peek (oldest on top)
  }

  push(x) {
    this.inStack.push(x);  // always O(1)
  }

  _move() {
    if (this.outStack.length === 0) {                 // only refill when empty
      while (this.inStack.length) {
        this.outStack.push(this.inStack.pop());       // reverses order
      }
    }
  }

  pop() {
    this._move();                  // make sure out has data
    return this.outStack.pop();    // oldest element
  }

  peek() {
    this._move();                                     // make sure out has data
    return this.outStack[this.outStack.length - 1];   // oldest without removing
  }

  empty() {
    return this.inStack.length === 0 && this.outStack.length === 0; // both empty
  }
}

// ============================================
// TEST CASES
// ============================================

const q = new MyQueue();
q.push(1);                     // in: [1]
q.push(2);                     // in: [1,2]
console.log(q.peek());         // 1
console.log(q.pop());          // 1
console.log(q.empty());        // false
q.push(3);                     // in: [3], out: [2]
console.log(q.pop());          // 2  (not 3 — FIFO preserved)
console.log(q.pop());          // 3
console.log(q.empty());        // true

const c = new QueueCostlyPush();
c.push(7); c.push(8);
console.log(c.pop());          // 7
```

```
Costly push: push O(n) | pop O(1) | Space O(n)
Lazy two-stack: push O(1) | pop/peek amortized O(1) | Space O(n)
```

## [D142. Implement Stack using Queues](../../../js-practice/13-dsa-problems/03-stack-queue/D142-implement-stack-using-queues.md)

**Q.**

Implement a LIFO stack using only queue operations (enqueue at back, dequeue from front). Support `push`, `pop`, `top`, `empty`.

```
push(1), push(2)
top() → 2
pop() → 2
empty() → false
```

**A.**

```javascript
// Note: JS arrays used as queue: push() = enqueue, shift() = dequeue.

// ============================================
// APPROACH 1: Two queues — push O(n), pop O(1)
// ============================================

class StackTwoQueues {
  constructor() {
    this.q1 = [];  // main queue (front = top of stack)
    this.q2 = [];  // helper queue
  }
  push(x) {
    this.q2.push(x);                                   // new item goes in empty helper
    while (this.q1.length) this.q2.push(this.q1.shift()); // append old items behind it
    [this.q1, this.q2] = [this.q2, this.q1];           // swap roles
  }
  pop() { return this.q1.shift(); }                    // front is the top
  top() { return this.q1[0]; }                         // peek front
  empty() { return this.q1.length === 0; }
}

// ============================================
// APPROACH 2: One queue with rotation ✅ PREFERRED
// ============================================

class MyStack {
  constructor() {
    this.q = [];  // single queue
  }

  push(x) {
    this.q.push(x);                          // enqueue at back
    for (let i = 0; i < this.q.length - 1; i++) {
      this.q.push(this.q.shift());           // rotate older items behind the new one
    }
  }

  pop() {
    return this.q.shift();                   // front = most recent push
  }

  top() {
    return this.q[0];                        // peek front
  }

  empty() {
    return this.q.length === 0;              // nothing left
  }
}

// ============================================
// TEST CASES
// ============================================

const s = new MyStack();
s.push(1);                     // q: [1]
s.push(2);                     // q: [2,1]
s.push(3);                     // q: [3,2,1]
console.log(s.top());          // 3
console.log(s.pop());          // 3
console.log(s.pop());          // 2
console.log(s.empty());        // false
console.log(s.pop());          // 1
console.log(s.empty());        // true

const t = new StackTwoQueues();
t.push(10); t.push(20);
console.log(t.pop());          // 20
console.log(t.top());          // 10
```

```
Two queues:   push O(n) | pop/top O(1) | Space O(n)
One queue:    push O(n) | pop/top O(1) | Space O(n)
```
(`shift()` on a JS array is O(n) in worst case; use a linked-list queue for true O(1).)

## [D143. Daily Temperatures (Monotonic Stack)](../../../js-practice/13-dsa-problems/03-stack-queue/D143-daily-temperatures.md)

**Q.**

Given an array `temperatures`, return an array `answer` where `answer[i]` is the number of days you must wait after day `i` for a warmer temperature. If none, put 0.

```
Input:  [73,74,75,71,69,72,76,73]
Output: [1,1,4,2,1,1,0,0]
```

**A.**

```javascript
// ============================================
// APPROACH 1: Brute force — O(n^2) time, O(1) extra space
// ============================================

function dailyTemperaturesBrute(temps) {
  const res = new Array(temps.length).fill(0);       // default 0 = no warmer day
  for (let i = 0; i < temps.length; i++) {
    for (let j = i + 1; j < temps.length; j++) {     // scan future days
      if (temps[j] > temps[i]) {                     // first warmer day
        res[i] = j - i;                              // distance
        break;                                       // stop at first
      }
    }
  }
  return res;
}

// ============================================
// APPROACH 2: Monotonic decreasing stack — O(n) time, O(n) space ✅ PREFERRED
// ============================================

function dailyTemperatures(temps) {
  const res = new Array(temps.length).fill(0);       // answers
  const stack = [];                                  // indices with unresolved answers

  for (let i = 0; i < temps.length; i++) {
    // today is warmer than the day on top -> resolve those days
    while (stack.length && temps[i] > temps[stack[stack.length - 1]]) {
      const idx = stack.pop();                       // earlier colder day
      res[idx] = i - idx;                            // wait time
    }
    stack.push(i);                                   // today waits for its warmer day
  }
  return res;                                        // leftover indices stay 0
}

// ============================================
// TEST CASES
// ============================================

console.log(dailyTemperatures([73,74,75,71,69,72,76,73])); // [1,1,4,2,1,1,0,0]
console.log(dailyTemperatures([30,40,50,60]));             // [1,1,1,0]
console.log(dailyTemperatures([30,60,90]));                // [1,1,0]
console.log(dailyTemperatures([90,80,70]));                // [0,0,0]
console.log(dailyTemperatures([50]));                      // [0]
console.log(dailyTemperaturesBrute([73,74,75,71,69,72,76,73])); // [1,1,4,2,1,1,0,0]
```

```
Brute force: Time O(n^2) | Space O(1)
Monotonic stack: Time O(n) | Space O(n)
```

## [D144. Next Greater Element](../../../js-practice/13-dsa-problems/03-stack-queue/D144-next-greater-element.md)

**Q.**

For each element of `nums1` (a subset of `nums2`), find the next greater element to its right in `nums2`. If none, return -1.

```
Input:  nums1 = [4,1,2], nums2 = [1,3,4,2]
Output: [-1,3,-1]
```

**A.**

```javascript
// ============================================
// APPROACH 1: Brute force — O(n*m) time
// ============================================

function nextGreaterBrute(nums1, nums2) {
  return nums1.map(x => {
    let i = nums2.indexOf(x);                 // find x in nums2
    for (let j = i + 1; j < nums2.length; j++) {
      if (nums2[j] > x) return nums2[j];      // first greater on right
    }
    return -1;                                // none found
  });
}

// ============================================
// APPROACH 2: Monotonic stack + map — O(n+m) ✅ PREFERRED
// ============================================

function nextGreaterElement(nums1, nums2) {
  const map = new Map();                      // value -> next greater
  const stack = [];                           // decreasing values

  for (const num of nums2) {
    // num is greater than stack top -> it is the answer for those values
    while (stack.length && num > stack[stack.length - 1]) {
      map.set(stack.pop(), num);              // record answer
    }
    stack.push(num);                          // wait for its own greater
  }
  // leftover stack values have no greater element -> default -1
  return nums1.map(x => (map.has(x) ? map.get(x) : -1));
}

// ============================================
// TEST CASES
// ============================================

console.log(nextGreaterElement([4,1,2], [1,3,4,2]));   // [-1,3,-1]
console.log(nextGreaterElement([2,4], [1,2,3,4]));     // [3,-1]
console.log(nextGreaterElement([1], [1]));             // [-1]
console.log(nextGreaterBrute([4,1,2], [1,3,4,2]));     // [-1,3,-1]

// ============================================
// VARIANT: Circular array (LeetCode #503)
// ============================================

function nextGreaterCircular(nums) {
  const n = nums.length;
  const res = new Array(n).fill(-1);          // default -1
  const stack = [];                           // indices
  for (let i = 0; i < 2 * n; i++) {           // go around twice
    const cur = nums[i % n];
    while (stack.length && cur > nums[stack[stack.length - 1]]) {
      res[stack.pop()] = cur;                 // resolve
    }
    if (i < n) stack.push(i);                 // push only in first pass
  }
  return res;
}
console.log(nextGreaterCircular([1,2,1]));             // [2,-1,2]
```

```
Brute force: Time O(n*m) | Space O(1)
Stack + map: Time O(n+m) | Space O(n)
```

## [D145. Evaluate Reverse Polish Notation](../../../js-practice/13-dsa-problems/03-stack-queue/D145-evaluate-reverse-polish-notation.md)

**Q.**

Evaluate an arithmetic expression in Reverse Polish Notation (postfix). Operators: `+ - * /`. Division truncates toward zero.

```
Input:  ["2","1","+","3","*"]
Output: 9      // (2 + 1) * 3
```

**A.**

```javascript
// ============================================
// APPROACH 1: Brute force — repeatedly find first operator and collapse (O(n^2))
// ============================================

function evalRPNBrute(tokens) {
  const arr = [...tokens];                           // copy so input is not mutated
  const ops = new Set(['+', '-', '*', '/']);
  while (arr.length > 1) {
    const i = arr.findIndex(t => ops.has(t));        // first operator
    const a = Number(arr[i - 2]);                    // left operand
    const b = Number(arr[i - 1]);                    // right operand
    let r;
    if (arr[i] === '+') r = a + b;
    else if (arr[i] === '-') r = a - b;
    else if (arr[i] === '*') r = a * b;
    else r = Math.trunc(a / b);                      // truncate toward zero
    arr.splice(i - 2, 3, String(r));                 // replace 3 tokens by result
  }
  return Number(arr[0]);
}

// ============================================
// APPROACH 2: Stack — O(n) time, O(n) space ✅ PREFERRED
// ============================================

function evalRPN(tokens) {
  const stack = [];                                  // operands
  for (const t of tokens) {
    if (t === '+' || t === '-' || t === '*' || t === '/') {
      const b = stack.pop();                         // right operand (popped first!)
      const a = stack.pop();                         // left operand
      if (t === '+') stack.push(a + b);              // add
      else if (t === '-') stack.push(a - b);         // subtract: a - b
      else if (t === '*') stack.push(a * b);         // multiply
      else stack.push(Math.trunc(a / b));            // divide, truncate toward zero
    } else {
      stack.push(Number(t));                         // operand -> push as number
    }
  }
  return stack.pop();                                // final result
}

// ============================================
// TEST CASES
// ============================================

console.log(evalRPN(["2","1","+","3","*"]));                  // 9
console.log(evalRPN(["4","13","5","/","+"]));                  // 6
console.log(evalRPN(["10","6","9","3","+","-11","*","/","*","17","+","5","+"])); // 22
console.log(evalRPN(["7","-2","/"]));                          // -3
console.log(evalRPN(["5"]));                                   // 5
console.log(evalRPNBrute(["2","1","+","3","*"]));              // 9
```

```
Brute force: Time O(n^2) | Space O(n)
Stack:       Time O(n)   | Space O(n)
```

## [D146. Largest Rectangle in Histogram](../../../js-practice/13-dsa-problems/03-stack-queue/D146-largest-rectangle-in-histogram.md)

**Q.**

Given bar heights of a histogram (each width 1), return the area of the largest rectangle.

```
Input:  [2,1,5,6,2,3]
Output: 10      // bars 5 and 6, height 5 x width 2
```

**A.**

```javascript
// ============================================
// APPROACH 1: Brute force — O(n^2) time, O(1) space
// ============================================

function largestRectBrute(heights) {
  let best = 0;                                      // max area
  for (let i = 0; i < heights.length; i++) {
    let minH = heights[i];                           // min height in the window
    for (let j = i; j < heights.length; j++) {
      minH = Math.min(minH, heights[j]);             // shrink to smallest bar
      best = Math.max(best, minH * (j - i + 1));     // area of window i..j
    }
  }
  return best;
}

// ============================================
// APPROACH 2: Monotonic stack — O(n) time, O(n) space ✅ PREFERRED
// ============================================

function largestRectangleArea(heights) {
  const stack = [];                                  // indices, heights increasing
  let best = 0;                                      // max area
  const n = heights.length;

  for (let i = 0; i <= n; i++) {
    const cur = i === n ? 0 : heights[i];            // sentinel 0 flushes the stack at the end
    while (stack.length && cur < heights[stack[stack.length - 1]]) {
      const h = heights[stack.pop()];                // bar being closed
      const left = stack.length ? stack[stack.length - 1] : -1; // previous smaller index
      const width = i - left - 1;                    // span where h is the minimum
      best = Math.max(best, h * width);              // update answer
    }
    stack.push(i);                                   // push current index
  }
  return best;
}

// ============================================
// TEST CASES
// ============================================

console.log(largestRectangleArea([2,1,5,6,2,3]));    // 10
console.log(largestRectangleArea([2,4]));            // 4
console.log(largestRectangleArea([1,1,1,1]));        // 4
console.log(largestRectangleArea([6,5,4,3]));       // 12
console.log(largestRectangleArea([5]));              // 5
console.log(largestRectBrute([2,1,5,6,2,3]));        // 10
```

```
Brute force: Time O(n^2) | Space O(1)
Stack:       Time O(n)   | Space O(n)
```

## [D147. Sliding Window Maximum (Deque)](../../../js-practice/13-dsa-problems/03-stack-queue/D147-sliding-window-maximum.md)

**Q.**

Given an array `nums` and window size `k`, return the maximum of each sliding window of size `k`.

```
Input:  nums = [1,3,-1,-3,5,3,6,7], k = 3
Output: [3,3,5,5,6,7]
```

**A.**

```javascript
// ============================================
// APPROACH 1: Brute force — O(n*k) time
// ============================================

function maxSlidingWindowBrute(nums, k) {
  const res = [];                                    // answers
  for (let i = 0; i + k <= nums.length; i++) {
    res.push(Math.max(...nums.slice(i, i + k)));     // max of each window
  }
  return res;
}

// ============================================
// APPROACH 2: Monotonic deque — O(n) time, O(k) space ✅ PREFERRED
// ============================================

function maxSlidingWindow(nums, k) {
  const res = [];                                    // answers
  const dq = [];                                     // indices, values decreasing
  let head = 0;                                      // front pointer (avoids O(n) shift)

  for (let i = 0; i < nums.length; i++) {
    // 1) drop front index if it slid out of the window
    if (dq.length > head && dq[head] <= i - k) head++;

    // 2) drop back indices with values smaller than the new one (never the max again)
    while (dq.length > head && nums[dq[dq.length - 1]] < nums[i]) dq.pop();

    dq.push(i);                                      // add current index

    // 3) window is full -> front is the max
    if (i >= k - 1) res.push(nums[dq[head]]);
  }
  return res;
}

// ============================================
// TEST CASES
// ============================================

console.log(maxSlidingWindow([1,3,-1,-3,5,3,6,7], 3)); // [3,3,5,5,6,7]
console.log(maxSlidingWindow([1], 1));                 // [1]
console.log(maxSlidingWindow([9,11], 2));              // [11]
console.log(maxSlidingWindow([4,3,2,1], 2));           // [4,3,2]
console.log(maxSlidingWindow([1,2,3,4], 4));           // [4]
console.log(maxSlidingWindowBrute([1,3,-1,-3,5,3,6,7], 3)); // [3,3,5,5,6,7]
```

```
Brute force: Time O(n*k) | Space O(1) extra
Deque:       Time O(n)   | Space O(k)
```

## [D148. Decode String](../../../js-practice/13-dsa-problems/03-stack-queue/D148-decode-string.md)

**Q.**

Decode a string of the form `k[encoded]`, meaning `encoded` repeated `k` times. Nesting is allowed.

```
Input:  "3[a2[c]]"
Output: "accaccacc"
```

**A.**

```javascript
// ============================================
// APPROACH 1: Recursion — O(output) time
// ============================================

function decodeStringRec(s) {
  let i = 0;                                         // shared index across recursion

  function helper() {
    let res = '';                                    // decoded part at this level
    let num = 0;                                     // current repeat count
    while (i < s.length) {
      const ch = s[i];
      if (ch >= '0' && ch <= '9') {
        num = num * 10 + Number(ch);                 // multi-digit numbers
        i++;
      } else if (ch === '[') {
        i++;                                         // skip '['
        const inner = helper();                      // decode the bracket content
        res += inner.repeat(num);                    // repeat it
        num = 0;                                     // reset count
      } else if (ch === ']') {
        i++;                                         // skip ']' and return to caller
        return res;
      } else {
        res += ch;                                   // normal letter
        i++;
      }
    }
    return res;
  }
  return helper();
}

// ============================================
// APPROACH 2: Stack — O(output) time ✅ PREFERRED
// ============================================

function decodeString(s) {
  const stack = [];                                  // holds [prevString, repeatCount]
  let cur = '';                                      // string being built
  let num = 0;                                       // number being read

  for (const ch of s) {
    if (ch >= '0' && ch <= '9') {
      num = num * 10 + Number(ch);                   // build multi-digit number
    } else if (ch === '[') {
      stack.push([cur, num]);                        // save state
      cur = '';                                      // start fresh inside bracket
      num = 0;
    } else if (ch === ']') {
      const [prev, k] = stack.pop();                 // restore state
      cur = prev + cur.repeat(k);                    // combine
    } else {
      cur += ch;                                     // plain letter
    }
  }
  return cur;
}

// ============================================
// TEST CASES
// ============================================

console.log(decodeString("3[a]2[bc]"));              // aaabcbc
console.log(decodeString("3[a2[c]]"));               // accaccacc
console.log(decodeString("2[abc]3[cd]ef"));          // abcabccdcdcdef
console.log(decodeString("10[a]"));                  // aaaaaaaaaa
console.log(decodeString("abc"));                    // abc
console.log(decodeStringRec("3[a2[c]]"));            // accaccacc
```

```
Recursion: Time O(output length) | Space O(depth)
Stack:     Time O(output length) | Space O(depth)
```

## [D149. Remove All Adjacent Duplicates](../../../js-practice/13-dsa-problems/03-stack-queue/D149-remove-all-adjacent-duplicates.md)

**Q.**

Repeatedly remove two adjacent equal letters from a string until no more can be removed. Return the final string.

```
Input:  "abbaca"
Output: "ca"      // abbaca -> aaca -> ca
```

**A.**

```javascript
// ============================================
// APPROACH 1: Brute force — repeat replace until stable, O(n^2)
// ============================================

function removeDuplicatesBrute(s) {
  let changed = true;                                // loop flag
  while (changed) {
    changed = false;
    for (let i = 0; i < s.length - 1; i++) {
      if (s[i] === s[i + 1]) {                       // adjacent pair found
        s = s.slice(0, i) + s.slice(i + 2);          // remove the pair
        changed = true;                              // need another pass
        break;
      }
    }
  }
  return s;
}

// ============================================
// APPROACH 2: Stack — O(n) time, O(n) space ✅ PREFERRED
// ============================================

function removeDuplicates(s) {
  const stack = [];                                  // kept characters
  for (const ch of s) {
    if (stack.length && stack[stack.length - 1] === ch) {
      stack.pop();                                   // same as top -> cancel both
    } else {
      stack.push(ch);                                // different -> keep
    }
  }
  return stack.join('');                             // build result
}

// ============================================
// TEST CASES
// ============================================

console.log(removeDuplicates("abbaca"));             // ca
console.log(removeDuplicates("azxxzy"));             // ay
console.log(removeDuplicates("aaaa"));               // (empty string)
console.log(removeDuplicates("abc"));                // abc
console.log(removeDuplicates(""));                   // (empty string)
console.log(removeDuplicatesBrute("abbaca"));        // ca

// ============================================
// VARIANT: Remove K adjacent duplicates (LeetCode #1209)
// ============================================

function removeKDuplicates(s, k) {
  const stack = [];                                  // [char, count]
  for (const ch of s) {
    const top = stack[stack.length - 1];
    if (top && top[0] === ch) {
      top[1]++;                                      // extend the run
      if (top[1] === k) stack.pop();                 // run reached k -> remove
    } else {
      stack.push([ch, 1]);                           // new run
    }
  }
  return stack.map(([c, n]) => c.repeat(n)).join('');
}
console.log(removeKDuplicates("deeedbbcccbdaa", 3)); // aa
```

```
Brute force: Time O(n^2) | Space O(n)
Stack:       Time O(n)   | Space O(n)
```

## [D150. Simplify Path](../../../js-practice/13-dsa-problems/03-stack-queue/D150-simplify-path.md)

**Q.**

Given an absolute Unix-style file path, return its simplified canonical path. `.` is the current directory, `..` goes up one level, multiple slashes count as one.

```
Input:  "/home//foo/../bar/./baz/"
Output: "/home/bar/baz"
```

**A.**

```javascript
// ============================================
// APPROACH 1: Brute force — repeated string replace
// ============================================

function simplifyPathBrute(path) {
  let p = path;
  while (p.includes('//')) p = p.replace('//', '/');         // collapse slashes
  p = p.replace(/\/\.(?=\/|$)/g, '');                        // remove '/.' segments
  let prev;
  do {
    prev = p;
    p = p.replace(/\/[^\/]+\/\.\.(?=\/|$)/, '');             // remove 'name/..'
  } while (p !== prev);
  p = p.replace(/^\/\.\.(?=\/|$)/, '');                      // '..' at root stays at root
  p = p.replace(/\/$/, '');                                  // remove trailing slash
  return p === '' ? '/' : p;
}

// ============================================
// APPROACH 2: Stack — O(n) time, O(n) space ✅ PREFERRED
// ============================================

function simplifyPath(path) {
  const stack = [];                                  // valid directory names
  const parts = path.split('/');                     // split into components

  for (const part of parts) {
    if (part === '' || part === '.') continue;       // nothing to do
    if (part === '..') {
      if (stack.length) stack.pop();                 // go up (ignored at root)
    } else {
      stack.push(part);                              // real directory name
    }
  }
  return '/' + stack.join('/');                      // rebuild canonical path
}

// ============================================
// TEST CASES
// ============================================

console.log(simplifyPath("/home/"));                       // /home
console.log(simplifyPath("/../"));                         // /
console.log(simplifyPath("/home//foo/"));                  // /home/foo
console.log(simplifyPath("/a/./b/../../c/"));              // /c
console.log(simplifyPath("/a/../../b/../c//.//"));         // /c
console.log(simplifyPath("/..."));                         // /...
console.log(simplifyPathBrute("/home//foo/../bar/./baz/")); // /home/bar/baz
console.log(simplifyPath("/home//foo/../bar/./baz/"));     // /home/bar/baz
```

```
Brute force (regex): Time O(n^2) worst | Space O(n)
Stack:               Time O(n)         | Space O(n)
```

## [D151. Asteroid Collision](../../../js-practice/13-dsa-problems/03-stack-queue/D151-asteroid-collision.md)

**Q.**

Each integer is an asteroid: absolute value = size, sign = direction (positive right, negative left). All move at the same speed. When two meet, the smaller explodes; equal sizes both explode. Return the state after all collisions.

```
Input:  [5,10,-5]
Output: [5,10]
```

**A.**

```javascript
// ============================================
// APPROACH 1: Brute force — simulate rounds until nothing collides, O(n^2)
// ============================================

function asteroidCollisionBrute(arr) {
  let a = [...arr];                                  // working copy
  let changed = true;
  while (changed) {
    changed = false;
    for (let i = 0; i < a.length - 1; i++) {
      if (a[i] > 0 && a[i + 1] < 0) {                // right-mover meets left-mover
        const x = a[i], y = -a[i + 1];
        if (x > y) a.splice(i + 1, 1);               // right one survives
        else if (x < y) a.splice(i, 1);              // left one survives
        else a.splice(i, 2);                         // both explode
        changed = true;
        break;                                       // restart scan
      }
    }
  }
  return a;
}

// ============================================
// APPROACH 2: Stack — O(n) time, O(n) space ✅ PREFERRED
// ============================================

function asteroidCollision(asteroids) {
  const stack = [];                                  // survivors so far

  for (const ast of asteroids) {
    let alive = true;                                // does `ast` survive?
    // collision only if top goes right and ast goes left
    while (alive && ast < 0 && stack.length && stack[stack.length - 1] > 0) {
      const top = stack[stack.length - 1];
      if (top < -ast) {
        stack.pop();                                 // top is smaller -> explodes, keep checking
      } else if (top === -ast) {
        stack.pop();                                 // both explode
        alive = false;
      } else {
        alive = false;                               // ast is smaller -> explodes
      }
    }
    if (alive) stack.push(ast);                      // survivor joins the stack
  }
  return stack;
}

// ============================================
// TEST CASES
// ============================================

console.log(asteroidCollision([5,10,-5]));           // [5,10]
console.log(asteroidCollision([8,-8]));              // []
console.log(asteroidCollision([10,2,-5]));           // [10]
console.log(asteroidCollision([-2,-1,1,2]));         // [-2,-1,1,2]
console.log(asteroidCollision([1,-2,-2,-2]));        // [-2,-2,-2]
console.log(asteroidCollisionBrute([10,2,-5]));      // [10]
```

```
Brute force: Time O(n^2) | Space O(n)
Stack:       Time O(n)   | Space O(n)
```

## [D152. Design Circular Queue](../../../js-practice/13-dsa-problems/03-stack-queue/D152-design-circular-queue.md)

**Q.**

Design a fixed-size circular queue with `enQueue`, `deQueue`, `Front`, `Rear`, `isEmpty`, `isFull`.

```
k = 3
enQueue(1) → true, enQueue(2) → true, enQueue(3) → true
enQueue(4) → false (full)
Rear() → 3, isFull() → true
deQueue() → true, enQueue(4) → true, Rear() → 4
```

**A.**

```javascript
// ============================================
// APPROACH 1: Naive array queue — deQueue uses shift() O(n)
// ============================================

class NaiveQueue {
  constructor(k) { this.k = k; this.a = []; }        // dynamic array with capacity check
  enQueue(x) { if (this.a.length === this.k) return false; this.a.push(x); return true; }
  deQueue() { if (!this.a.length) return false; this.a.shift(); return true; } // O(n) shift
  Front() { return this.a.length ? this.a[0] : -1; }
  Rear() { return this.a.length ? this.a[this.a.length - 1] : -1; }
  isEmpty() { return this.a.length === 0; }
  isFull() { return this.a.length === this.k; }
}

// ============================================
// APPROACH 2: Circular buffer with head + count — all O(1) ✅ PREFERRED
// ============================================

class MyCircularQueue {
  constructor(k) {
    this.k = k;                          // capacity
    this.data = new Array(k).fill(0);    // fixed storage
    this.head = 0;                       // index of front element
    this.count = 0;                      // number of stored elements
  }

  enQueue(value) {
    if (this.isFull()) return false;                     // no room
    const tail = (this.head + this.count) % this.k;      // next free slot (wraps)
    this.data[tail] = value;                             // store
    this.count++;                                        // size grows
    return true;
  }

  deQueue() {
    if (this.isEmpty()) return false;                    // nothing to remove
    this.head = (this.head + 1) % this.k;                // advance head (wraps)
    this.count--;                                        // size shrinks
    return true;
  }

  Front() {
    return this.isEmpty() ? -1 : this.data[this.head];   // oldest element
  }

  Rear() {
    if (this.isEmpty()) return -1;                       // nothing stored
    return this.data[(this.head + this.count - 1) % this.k]; // newest element
  }

  isEmpty() { return this.count === 0; }                 // no elements
  isFull() { return this.count === this.k; }             // at capacity
}

// ============================================
// TEST CASES
// ============================================

const q = new MyCircularQueue(3);
console.log(q.enQueue(1));     // true
console.log(q.enQueue(2));     // true
console.log(q.enQueue(3));     // true
console.log(q.enQueue(4));     // false
console.log(q.Rear());         // 3
console.log(q.isFull());       // true
console.log(q.deQueue());      // true
console.log(q.enQueue(4));     // true  (reuses freed slot)
console.log(q.Rear());         // 4
console.log(q.Front());        // 2
const e = new MyCircularQueue(1);
console.log(e.Front(), e.Rear(), e.isEmpty()); // -1 -1 true
const n = new NaiveQueue(2);
n.enQueue(9);
console.log(n.Front());        // 9
```

```
Naive array: enQueue O(1) | deQueue O(n) | Space O(k)
Circular:    all ops O(1)                | Space O(k)
```

## [D153. Online Stock Span](../../../js-practice/13-dsa-problems/03-stack-queue/D153-online-stock-span.md)

**Q.**

Design `StockSpanner` with `next(price)` that returns the span: the number of consecutive days (including today, going backwards) with price <= today's price.

```
next(100) → 1
next(80)  → 1
next(60)  → 1
next(70)  → 2
next(60)  → 1
next(75)  → 4
next(85)  → 6
```

**A.**

```javascript
// ============================================
// APPROACH 1: Brute force — store all prices, scan back. O(n) per call
// ============================================

class StockSpannerBrute {
  constructor() { this.prices = []; }                // all prices so far
  next(price) {
    this.prices.push(price);                         // add today
    let span = 0;
    for (let i = this.prices.length - 1; i >= 0; i--) {
      if (this.prices[i] <= price) span++;           // count backwards
      else break;                                    // stop at first greater
    }
    return span;
  }
}

// ============================================
// APPROACH 2: Monotonic stack — amortized O(1) per call ✅ PREFERRED
// ============================================

class StockSpanner {
  constructor() {
    this.stack = [];                                 // [price, span], prices decreasing
  }

  next(price) {
    let span = 1;                                    // today counts as 1
    // absorb all previous days that were <= today
    while (this.stack.length && this.stack[this.stack.length - 1][0] <= price) {
      span += this.stack.pop()[1];                   // add their whole span
    }
    this.stack.push([price, span]);                  // remember today
    return span;
  }
}

// ============================================
// TEST CASES
// ============================================

const s = new StockSpanner();
const prices = [100, 80, 60, 70, 60, 75, 85];
console.log(prices.map(p => s.next(p)));             // [1,1,1,2,1,4,6]

const s2 = new StockSpanner();
console.log([10, 10, 10].map(p => s2.next(p)));      // [1,2,3]

const s3 = new StockSpanner();
console.log([5, 4, 3, 2].map(p => s3.next(p)));      // [1,1,1,1]

const b = new StockSpannerBrute();
console.log(prices.map(p => b.next(p)));             // [1,1,1,2,1,4,6]
```

```
Brute force: next() O(n) | Space O(n)
Stack:       next() amortized O(1) | Space O(n)
```

## [D154. Basic Calculator II](../../../js-practice/13-dsa-problems/03-stack-queue/D154-basic-calculator-ii.md)

**Q.**

Evaluate a string expression with non-negative integers and `+ - * /`, with spaces. No parentheses. Integer division truncates toward zero.

```
Input:  "3+2*2"
Output: 7
```

**A.**

```javascript
// ============================================
// APPROACH 1: Brute force — two passes (collapse * and / first, then + and -)
// ============================================

function calculateBrute(s) {
  const tokens = s.replace(/\s+/g, '').match(/\d+|[+\-*\/]/g); // numbers and operators
  const stage = [Number(tokens[0])];                 // numbers separated by + or -
  const signs = [];                                  // the + / - operators
  for (let i = 1; i < tokens.length; i += 2) {
    const op = tokens[i], n = Number(tokens[i + 1]);
    if (op === '*') stage[stage.length - 1] *= n;    // high priority now
    else if (op === '/') stage[stage.length - 1] = Math.trunc(stage[stage.length - 1] / n);
    else { signs.push(op); stage.push(n); }          // defer + / -
  }
  let res = stage[0];
  for (let i = 0; i < signs.length; i++) {
    res += signs[i] === '+' ? stage[i + 1] : -stage[i + 1]; // low priority pass
  }
  return res;
}

// ============================================
// APPROACH 2: Single pass with stack — O(n) time, O(n) space ✅ PREFERRED
// ============================================

function calculate(s) {
  const stack = [];                                  // signed numbers to be summed
  let num = 0;                                       // number being read
  let op = '+';                                      // operator before `num`

  for (let i = 0; i < s.length; i++) {
    const ch = s[i];
    if (ch >= '0' && ch <= '9') {
      num = num * 10 + Number(ch);                   // build multi-digit number
    }
    // when we hit an operator (or end), apply the PREVIOUS operator
    if ((ch < '0' || ch > '9') && ch !== ' ' || i === s.length - 1) {
      if (op === '+') stack.push(num);               // add later
      else if (op === '-') stack.push(-num);         // subtract = add negative
      else if (op === '*') stack.push(stack.pop() * num);            // combine with top
      else if (op === '/') stack.push(Math.trunc(stack.pop() / num)); // truncate toward 0
      op = ch;                                       // remember current operator
      num = 0;                                       // reset number
    }
  }
  return stack.reduce((a, b) => a + b, 0);           // sum everything
}

// ============================================
// TEST CASES
// ============================================

console.log(calculate("3+2*2"));                     // 7
console.log(calculate(" 3/2 "));                     // 1
console.log(calculate(" 3+5 / 2 "));                 // 5
console.log(calculate("14-3/2"));                    // 13
console.log(calculate("42"));                        // 42
console.log(calculate("1-1+1"));                     // 1
console.log(calculateBrute("3+2*2"));                // 7
console.log(calculateBrute("14-3/2"));               // 13
```

```
Brute force: Time O(n) | Space O(n)  (two passes)
Stack:       Time O(n) | Space O(n)  (single pass)
O(1) space version: track `last` and `result` variables instead of a stack
```
