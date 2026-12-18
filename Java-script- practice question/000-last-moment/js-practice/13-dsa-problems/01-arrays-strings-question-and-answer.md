# Arrays Strings Q&A

## Important scenario Q&A

**Q. You need the earliest matching pair in an array with duplicates. Why might overwriting a map entry be wrong?**

**A.** Define the tie-break rule first and preserve the earliest relevant index. Check the complement before inserting the current entry so a value is not reused.

## [D001. Two Sum](../../../js-practice/13-dsa-problems/01-arrays-strings/D001-two-sum.md)

**Q.**

Given an array of integers `nums` and an integer `target`, return indices of the two numbers that add up to `target`. Assume exactly one solution exists. You may NOT use the same element twice.

```javascript
twoSum([2, 7, 11, 15], 9);   // [0, 1]  (2+7=9)
twoSum([3, 2, 4], 6);        // [1, 2]  (2+4=6)
twoSum([3, 3], 6);           // [0, 1]
```

**A.**

```javascript
// ============================================
// APPROACH 1: Brute Force — O(n²) time, O(1) space
// ============================================

function twoSumBrute(nums, target) {
  for (let i = 0; i < nums.length; i++) {
    for (let j = i + 1; j < nums.length; j++) {
      if (nums[i] + nums[j] === target) return [i, j];
    }
  }
  return [];
}
// Too slow — don't use in interview

// ============================================
// APPROACH 2: HashMap — O(n) time, O(n) space ✅ OPTIMAL
// ============================================

function twoSum(nums, target) {
  const map = new Map();  // stores { value: index }
  
  for (let i = 0; i < nums.length; i++) {
    const complement = target - nums[i];  // what do we need?
    
    if (map.has(complement)) {
      return [map.get(complement), i];    // found! return both indices
    }
    
    map.set(nums[i], i);  // store current number for future lookups
  }
  
  return [];
}

// ============================================
// TEST CASES
// ============================================

console.log(twoSum([2, 7, 11, 15], 9));  // [0, 1]
console.log(twoSum([3, 2, 4], 6));       // [1, 2]
console.log(twoSum([3, 3], 6));          // [0, 1]
console.log(twoSum([-1, -2, -3, -4, -5], -8)); // [2, 4] (-3+-5=-8)
```

```
Brute Force: Time O(n²) | Space O(1)
HashMap:     Time O(n)  | Space O(n)  ← always use this
```

## [D002. Maximum Subarray (Kadane's Algorithm)](../../../js-practice/13-dsa-problems/01-arrays-strings/D002-maximum-subarray.md)

**Q.**

Given an integer array `nums`, find the subarray with the largest sum, and return its sum.

```javascript
maxSubarray([-2, 1, -3, 4, -1, 2, 1, -5, 4]);  // 6  ([4,-1,2,1])
maxSubarray([1]);                                  // 1
maxSubarray([5, 4, -1, 7, 8]);                    // 23  (entire array)
maxSubarray([-1]);                                 // -1
```

**A.**

```javascript
// ============================================
// APPROACH 1: Brute Force — O(n²)
// ============================================

function maxSubarrayBrute(nums) {
  let max = -Infinity;
  for (let i = 0; i < nums.length; i++) {
    let sum = 0;
    for (let j = i; j < nums.length; j++) {
      sum += nums[j];
      max = Math.max(max, sum);
    }
  }
  return max;
}

// ============================================
// APPROACH 2: Kadane's Algorithm — O(n) time, O(1) space ✅ OPTIMAL
// ============================================

function maxSubarray(nums) {
  let currentSum = nums[0];   // current subarray sum
  let maxSum = nums[0];        // best sum seen so far
  
  for (let i = 1; i < nums.length; i++) {
    // Decision: extend current subarray OR start fresh from nums[i]
    currentSum = Math.max(nums[i], currentSum + nums[i]);
    
    // Update global max
    maxSum = Math.max(maxSum, currentSum);
  }
  
  return maxSum;
}

// ============================================
// TEST CASES
// ============================================

console.log(maxSubarray([-2, 1, -3, 4, -1, 2, 1, -5, 4])); // 6
console.log(maxSubarray([1]));                               // 1
console.log(maxSubarray([5, 4, -1, 7, 8]));                 // 23
console.log(maxSubarray([-1]));                              // -1
console.log(maxSubarray([-2, -3, -1, -5]));                 // -1 (least negative)

// WALKTHROUGH for [-2, 1, -3, 4, -1, 2, 1, -5, 4]:
// i=0: curr=-2, max=-2
// i=1: curr=max(1, -2+1)=max(1,-1)=1,   max=1
// i=2: curr=max(-3,1-3)=max(-3,-2)=-2,  max=1
// i=3: curr=max(4,-2+4)=max(4,2)=4,     max=4
// i=4: curr=max(-1,4-1)=max(-1,3)=3,    max=4
// i=5: curr=max(2,3+2)=max(2,5)=5,      max=5
// i=6: curr=max(1,5+1)=max(1,6)=6,      max=6
// i=7: curr=max(-5,6-5)=max(-5,1)=1,    max=6
// i=8: curr=max(4,1+4)=max(4,5)=5,      max=6
// Answer: 6 ✅
```

```
Brute Force:      Time O(n²) | Space O(1)
Kadane's:         Time O(n)  | Space O(1) ← optimal
Divide & Conquer: Time O(n log n) | Space O(log n)
```

## [D003. Merge Intervals](../../../js-practice/13-dsa-problems/01-arrays-strings/D003-merge-intervals.md)

**Q.**

Given an array of intervals `[[start, end], ...]`, merge all overlapping intervals and return the result.

```javascript
merge([[1,3],[2,6],[8,10],[15,18]]);  // [[1,6],[8,10],[15,18]]
merge([[1,4],[4,5]]);                  // [[1,5]]  (touching = overlapping)
merge([[1,4],[0,4]]);                  // [[0,4]]
```

**A.**

```javascript
// ============================================
// SOLUTION — O(n log n) time, O(n) space
// ============================================

function merge(intervals) {
  if (intervals.length <= 1) return intervals;
  
  // Step 1: Sort by start time
  intervals.sort((a, b) => a[0] - b[0]);
  
  const result = [intervals[0]];  // Step 2: start with first interval
  
  for (let i = 1; i < intervals.length; i++) {
    const current = intervals[i];
    const last = result[result.length - 1];  // last merged interval
    
    // Step 3: Does current overlap with last?
    if (current[0] <= last[1]) {
      // YES — merge: extend the end if current end is larger
      last[1] = Math.max(last[1], current[1]);
    } else {
      // NO — no overlap, add as new interval
      result.push(current);
    }
  }
  
  return result;
}

// ============================================
// TEST CASES
// ============================================

console.log(merge([[1,3],[2,6],[8,10],[15,18]]));
// [[1,6],[8,10],[15,18]]

console.log(merge([[1,4],[4,5]]));
// [[1,5]] — touching intervals DO overlap (4 ≤ 4)

console.log(merge([[1,4],[0,4]]));
// [[0,4]] — unsorted input, sort handles it

console.log(merge([[1,4],[2,3]]));
// [[1,4]] — completely contained: [2,3] inside [1,4]

console.log(merge([[1,4]]));
// [[1,4]] — single interval

// WALKTHROUGH for [[1,3],[2,6],[8,10],[15,18]]:
// After sort: [[1,3],[2,6],[8,10],[15,18]]
// result = [[1,3]]
// [2,6]: 2 ≤ 3 → overlap, end = max(3,6) = 6 → result = [[1,6]]
// [8,10]: 8 > 6 → no overlap → result = [[1,6],[8,10]]
// [15,18]: 15 > 10 → no overlap → result = [[1,6],[8,10],[15,18]]
```

After sorting by start, overlapping intervals are always adjacent. For overlap check: `current.start ≤ last.end` (not `<` — touching counts). Merge by taking `max(last.end, current.end)` to handle contained intervals.
हिंदी: Sort के बाद overlapping intervals adjacent होते हैं — `current.start ≤ last.end` होने पर merge करो।

## [D004. Binary Search (+ Variations)](../../../js-practice/13-dsa-problems/01-arrays-strings/D004-binary-search.md)

**Q.**

Given a sorted array `nums` and a target, return the index of target. Return -1 if not found. Must be O(log n).

```javascript
binarySearch([-1,0,3,5,9,12], 9);   // 4
binarySearch([-1,0,3,5,9,12], 2);   // -1
binarySearch([5], 5);                // 0
```

**A.**

```javascript
// ============================================
// CLASSIC BINARY SEARCH — O(log n) ✅
// ============================================

function binarySearch(nums, target) {
  let left = 0, right = nums.length - 1;
  
  while (left <= right) {                    // <= because single element is valid
    const mid = left + Math.floor((right - left) / 2);  // avoid overflow
    
    if (nums[mid] === target) return mid;    // found!
    else if (nums[mid] < target) left = mid + 1;   // target is in right half
    else right = mid - 1;                    // target is in left half
  }
  
  return -1;
}

// ============================================
// TEST CASES
// ============================================

console.log(binarySearch([-1,0,3,5,9,12], 9));   // 4
console.log(binarySearch([-1,0,3,5,9,12], 2));   // -1
console.log(binarySearch([5], 5));               // 0
console.log(binarySearch([1,2,3,4,5], 1));       // 0 (first element)
console.log(binarySearch([1,2,3,4,5], 5));       // 4 (last element)

// ============================================
// CRITICAL VARIATIONS — All asked in interviews
// ============================================

// VARIANT 1: First occurrence of target (find LEFTMOST)
function firstOccurrence(nums, target) {
  let left = 0, right = nums.length - 1, result = -1;
  
  while (left <= right) {
    const mid = left + Math.floor((right - left) / 2);
    if (nums[mid] === target) {
      result = mid;          // found, but keep searching LEFT for earlier occurrence
      right = mid - 1;       // ← key: move right left (not left right)
    } else if (nums[mid] < target) left = mid + 1;
    else right = mid - 1;
  }
  return result;
}

// VARIANT 2: Last occurrence of target (find RIGHTMOST)
function lastOccurrence(nums, target) {
  let left = 0, right = nums.length - 1, result = -1;
  
  while (left <= right) {
    const mid = left + Math.floor((right - left) / 2);
    if (nums[mid] === target) {
      result = mid;          // found, but keep searching RIGHT
      left = mid + 1;        // ← key: move left right
    } else if (nums[mid] < target) left = mid + 1;
    else right = mid - 1;
  }
  return result;
}

// Count occurrences of target:
function countOccurrences(nums, target) {
  const first = firstOccurrence(nums, target);
  if (first === -1) return 0;
  const last = lastOccurrence(nums, target);
  return last - first + 1;
}
console.log(countOccurrences([1,1,2,2,2,3,4], 2));  // 3

// VARIANT 3: Search in Rotated Sorted Array (LeetCode #33)
function searchRotated(nums, target) {
  let left = 0, right = nums.length - 1;
  
  while (left <= right) {
    const mid = left + Math.floor((right - left) / 2);
    if (nums[mid] === target) return mid;
    
    // Check which half is sorted:
    if (nums[left] <= nums[mid]) {            // left half is sorted
      if (target >= nums[left] && target < nums[mid]) right = mid - 1;
      else left = mid + 1;
    } else {                                  // right half is sorted
      if (target > nums[mid] && target <= nums[right]) left = mid + 1;
      else right = mid - 1;
    }
  }
  return -1;
}
console.log(searchRotated([4,5,6,7,0,1,2], 0));  // 4
console.log(searchRotated([4,5,6,7,0,1,2], 3));  // -1

// VARIANT 4: Find minimum in rotated array (LeetCode #153)
function findMin(nums) {
  let left = 0, right = nums.length - 1;
  while (left < right) {
    const mid = left + Math.floor((right - left) / 2);
    if (nums[mid] > nums[right]) left = mid + 1;  // min is in right half
    else right = mid;                              // min is in left half (or mid)
  }
  return nums[left];
}
console.log(findMin([3,4,5,1,2]));  // 1

// VARIANT 5: Find peak element (LeetCode #162)
function findPeakElement(nums) {
  let left = 0, right = nums.length - 1;
  while (left < right) {
    const mid = left + Math.floor((right - left) / 2);
    if (nums[mid] > nums[mid + 1]) right = mid;  // peak is on left side
    else left = mid + 1;                          // peak is on right side
  }
  return left;
}
```

```
Time:  O(log n) — search space halved each iteration
Space: O(1) iterative | O(log n) recursive (call stack)
```

## [D101. Best Time to Buy and Sell Stock](../../../js-practice/13-dsa-problems/01-arrays-strings/D101-best-time-to-buy-and-sell-stock.md)

**Q.**

Given an array `prices` where `prices[i]` is the stock price on day i, return the maximum profit from ONE buy and ONE later sell. If no profit is possible, return 0.

```
Input:  [7, 1, 5, 3, 6, 4]
Output: 5   (buy at 1, sell at 6)

Input:  [7, 6, 4, 3, 1]
Output: 0   (prices only fall)
```

**A.**

```javascript
// ============================================
// APPROACH 1: Brute Force — O(n²) time, O(1) space
// ============================================

function maxProfitBrute(prices) {
  let best = 0;                                   // best profit so far
  for (let i = 0; i < prices.length; i++) {       // try every buy day
    for (let j = i + 1; j < prices.length; j++) { // try every later sell day
      best = Math.max(best, prices[j] - prices[i]); // update best profit
    }
  }
  return best;                                    // 0 if nothing positive
}

// ============================================
// APPROACH 2: One Pass — O(n) time, O(1) space ✅ PREFERRED
// ============================================

function maxProfit(prices) {
  let minPrice = Infinity;                // lowest price seen so far
  let best = 0;                           // best profit so far
  for (const price of prices) {           // visit each day once
    if (price < minPrice) {               // found a cheaper buy day
      minPrice = price;                   // update the minimum
    } else {
      best = Math.max(best, price - minPrice); // selling today: check profit
    }
  }
  return best;                            // maximum profit
}

// ============================================
// TEST CASES
// ============================================

console.log(maxProfit([7, 1, 5, 3, 6, 4]));       // 5
console.log(maxProfit([7, 6, 4, 3, 1]));          // 0
console.log(maxProfit([1]));                      // 0
console.log(maxProfit([]));                       // 0
console.log(maxProfit([2, 4, 1]));                // 2
console.log(maxProfitBrute([7, 1, 5, 3, 6, 4]));  // 5
```

```
Brute Force: Time O(n²) | Space O(1)
One Pass:    Time O(n)  | Space O(1) ← preferred
```

## [D102. Contains Duplicate](../../../js-practice/13-dsa-problems/01-arrays-strings/D102-contains-duplicate.md)

**Q.**

Given an integer array `nums`, return `true` if any value appears at least twice, else `false`.

```
Input:  [1, 2, 3, 1]
Output: true

Input:  [1, 2, 3, 4]
Output: false
```

**A.**

```javascript
// ============================================
// APPROACH 1: Brute Force — O(n²) time, O(1) space
// ============================================

function containsDuplicateBrute(nums) {
  for (let i = 0; i < nums.length; i++) {         // pick each element
    for (let j = i + 1; j < nums.length; j++) {   // compare with every later one
      if (nums[i] === nums[j]) return true;       // equal → duplicate
    }
  }
  return false;                                   // no pair matched
}

// ============================================
// APPROACH 2: Sorting — O(n log n) time, O(1) extra space
// ============================================

function containsDuplicateSort(nums) {
  const sorted = [...nums].sort((a, b) => a - b); // copy then sort numerically
  for (let i = 1; i < sorted.length; i++) {       // duplicates become neighbours
    if (sorted[i] === sorted[i - 1]) return true; // neighbour equal → duplicate
  }
  return false;                                   // all distinct
}

// ============================================
// APPROACH 3: Hash Set — O(n) time, O(n) space ✅ PREFERRED
// ============================================

function containsDuplicate(nums) {
  const seen = new Set();                 // numbers visited so far
  for (const n of nums) {                 // go through each number
    if (seen.has(n)) return true;         // already seen → duplicate
    seen.add(n);                          // remember this number
  }
  return false;                           // never repeated
}

// One-liner: Set drops duplicates, so a smaller size means a repeat existed
const oneLiner = (nums) => new Set(nums).size !== nums.length; // compare sizes

// ============================================
// TEST CASES
// ============================================

console.log(containsDuplicate([1, 2, 3, 1]));        // true
console.log(containsDuplicate([1, 2, 3, 4]));        // false
console.log(containsDuplicate([]));                  // false
console.log(containsDuplicate([5]));                 // false
console.log(containsDuplicateSort([1, 1, 1, 3]));    // true
console.log(containsDuplicateBrute([9, 8, 7]));      // false
console.log(oneLiner([4, 4]));                       // true
```

```
Brute Force: Time O(n²)     | Space O(1)
Sorting:     Time O(n log n)| Space O(1) extra
Hash Set:    Time O(n)      | Space O(n) ← preferred
```

## [D103. Product of Array Except Self](../../../js-practice/13-dsa-problems/01-arrays-strings/D103-product-of-array-except-self.md)

**Q.**

Given `nums`, return an array `answer` where `answer[i]` is the product of all elements except `nums[i]`. Do NOT use division; solve in O(n).

```
Input:  [1, 2, 3, 4]
Output: [24, 12, 8, 6]
```

**A.**

```javascript
// ============================================
// APPROACH 1: Brute Force — O(n²) time, O(1) extra space
// ============================================

function productBrute(nums) {
  const res = [];                                   // output array
  for (let i = 0; i < nums.length; i++) {           // for each index
    let prod = 1;                                   // running product
    for (let j = 0; j < nums.length; j++) {         // multiply all others
      if (j !== i) prod *= nums[j];                 // skip the current index
    }
    res.push(prod);                                 // store result
  }
  return res;
}

// ============================================
// APPROACH 2: Prefix + Suffix arrays — O(n) time, O(n) space
// ============================================

function productArrays(nums) {
  const n = nums.length;                            // length
  const left = new Array(n).fill(1);                // left[i] = product before i
  const right = new Array(n).fill(1);               // right[i] = product after i
  for (let i = 1; i < n; i++) left[i] = left[i - 1] * nums[i - 1];          // build prefix
  for (let i = n - 2; i >= 0; i--) right[i] = right[i + 1] * nums[i + 1];   // build suffix
  return nums.map((_, i) => left[i] * right[i]);    // combine both sides
}

// ============================================
// APPROACH 3: Output array as prefix — O(n) time, O(1) extra space ✅ PREFERRED
// ============================================

function productExceptSelf(nums) {
  const n = nums.length;                            // length
  const res = new Array(n).fill(1);                 // res starts as all 1s
  let prefix = 1;                                   // product of elements to the left
  for (let i = 0; i < n; i++) {                     // left → right pass
    res[i] = prefix;                                // store product of left side
    prefix *= nums[i];                              // include current for next index
  }
  let suffix = 1;                                   // product of elements to the right
  for (let i = n - 1; i >= 0; i--) {                // right → left pass
    res[i] *= suffix;                               // multiply with right side product
    suffix *= nums[i];                              // include current for next index
  }
  return res;                                       // final answer
}

// ============================================
// TEST CASES
// ============================================

console.log(productExceptSelf([1, 2, 3, 4]));       // [ 24, 12, 8, 6 ]
console.log(productExceptSelf([1, 2, 0, 4]));       // [ 0, 0, 8, 0 ]
console.log(productExceptSelf([2, 3]));             // [ 3, 2 ]
console.log(productArrays([1, 2, 3, 4]));           // [ 24, 12, 8, 6 ]
console.log(productBrute([1, 2, 3, 4]));            // [ 24, 12, 8, 6 ]
```

```
Brute Force:    Time O(n²) | Space O(1)
Prefix/Suffix:  Time O(n)  | Space O(n)
Single output:  Time O(n)  | Space O(1) extra ← preferred (output not counted)
```

## [D104. Rotate Array](../../../js-practice/13-dsa-problems/01-arrays-strings/D104-rotate-array.md)

**Q.**

Rotate array `nums` to the right by `k` steps, in place.

```
Input:  nums = [1,2,3,4,5,6,7], k = 3
Output: [5,6,7,1,2,3,4]
```

**A.**

```javascript
// ============================================
// APPROACH 1: Brute Force — O(n·k) time, O(1) space
// ============================================

function rotateBrute(nums, k) {
  k = k % nums.length;                       // k may exceed length
  for (let step = 0; step < k; step++) {     // rotate by one, k times
    const last = nums.pop();                 // take last element
    nums.unshift(last);                      // put it at the front
  }
  return nums;
}

// ============================================
// APPROACH 2: Extra array — O(n) time, O(n) space
// ============================================

function rotateExtra(nums, k) {
  const n = nums.length;                     // length
  const copy = new Array(n);                 // temporary array
  for (let i = 0; i < n; i++) {              // place each element at its new index
    copy[(i + k) % n] = nums[i];             // shifted index with wraparound
  }
  for (let i = 0; i < n; i++) nums[i] = copy[i]; // copy back in place
  return nums;
}

// ============================================
// APPROACH 3: Three reversals — O(n) time, O(1) space ✅ PREFERRED
// ============================================

function reverse(arr, l, r) {
  while (l < r) {                            // swap until pointers meet
    [arr[l], arr[r]] = [arr[r], arr[l]];     // swap ends
    l++; r--;                                // move inward
  }
}

function rotate(nums, k) {
  const n = nums.length;                     // length
  k = k % n;                                 // normalize k
  reverse(nums, 0, n - 1);                   // [7,6,5,4,3,2,1]
  reverse(nums, 0, k - 1);                   // reverse first k   → [5,6,7,4,3,2,1]
  reverse(nums, k, n - 1);                   // reverse the rest  → [5,6,7,1,2,3,4]
  return nums;
}

// ============================================
// TEST CASES
// ============================================

console.log(rotate([1, 2, 3, 4, 5, 6, 7], 3));   // [ 5, 6, 7, 1, 2, 3, 4 ]
console.log(rotate([-1, -100, 3, 99], 2));       // [ 3, 99, -1, -100 ]
console.log(rotate([1, 2], 5));                  // [ 2, 1 ]
console.log(rotate([1], 3));                     // [ 1 ]
console.log(rotateExtra([1, 2, 3, 4, 5, 6, 7], 3)); // [ 5, 6, 7, 1, 2, 3, 4 ]
console.log(rotateBrute([1, 2, 3], 1));          // [ 3, 1, 2 ]
```

```
Brute Force: Time O(n·k) | Space O(1)
Extra array: Time O(n)   | Space O(n)
Reversal:    Time O(n)   | Space O(1) ← preferred
```

## [D105. Move Zeroes](../../../js-practice/13-dsa-problems/01-arrays-strings/D105-move-zeroes.md)

**Q.**

Move all 0s to the end of `nums` while keeping the relative order of non-zero elements. Do it in place.

```
Input:  [0, 1, 0, 3, 12]
Output: [1, 3, 12, 0, 0]
```

**A.**

```javascript
// ============================================
// APPROACH 1: Extra array — O(n) time, O(n) space
// ============================================

function moveZeroesExtra(nums) {
  const nonZero = nums.filter((x) => x !== 0);       // keep non-zeros in order
  const zeros = new Array(nums.length - nonZero.length).fill(0); // zeros to append
  const result = [...nonZero, ...zeros];             // non-zeros then zeros
  for (let i = 0; i < nums.length; i++) nums[i] = result[i]; // copy back in place
  return nums;
}

// ============================================
// APPROACH 2: Two pointers with swap — O(n) time, O(1) space ✅ PREFERRED
// ============================================

function moveZeroes(nums) {
  let write = 0;                                     // next slot for a non-zero
  for (let read = 0; read < nums.length; read++) {   // scan every element
    if (nums[read] !== 0) {                          // found a non-zero
      [nums[write], nums[read]] = [nums[read], nums[write]]; // swap into place
      write++;                                       // advance write slot
    }
  }
  return nums;                                       // modified in place
}

// ============================================
// TEST CASES
// ============================================

console.log(moveZeroes([0, 1, 0, 3, 12]));           // [ 1, 3, 12, 0, 0 ]
console.log(moveZeroes([0]));                        // [ 0 ]
console.log(moveZeroes([1, 2, 3]));                  // [ 1, 2, 3 ]
console.log(moveZeroes([0, 0, 1]));                  // [ 1, 0, 0 ]
console.log(moveZeroes([]));                         // []
console.log(moveZeroesExtra([4, 0, 5, 0]));          // [ 4, 5, 0, 0 ]
```

```
Extra array: Time O(n) | Space O(n)
Two pointer: Time O(n) | Space O(1) ← preferred
```

## [D106. Valid Anagram](../../../js-practice/13-dsa-problems/01-arrays-strings/D106-valid-anagram.md)

**Q.**

Given strings `s` and `t`, return `true` if `t` is an anagram of `s` (same letters, same counts).

```
Input:  s = "anagram", t = "nagaram"
Output: true

Input:  s = "rat", t = "car"
Output: false
```

**A.**

```javascript
// ============================================
// APPROACH 1: Sort both — O(n log n) time, O(n) space
// ============================================

function isAnagramSort(s, t) {
  if (s.length !== t.length) return false;           // length mismatch → no
  const a = s.split('').sort().join('');             // sorted s
  const b = t.split('').sort().join('');             // sorted t
  return a === b;                                    // equal if anagrams
}

// ============================================
// APPROACH 2: Frequency count — O(n) time, O(1) space (26 letters) ✅ PREFERRED
// ============================================

function isAnagram(s, t) {
  if (s.length !== t.length) return false;           // quick reject
  const count = new Array(26).fill(0);               // one counter per letter a-z
  for (let i = 0; i < s.length; i++) {               // single loop over both strings
    count[s.charCodeAt(i) - 97]++;                   // letter in s → +1
    count[t.charCodeAt(i) - 97]--;                   // letter in t → -1
  }
  return count.every((c) => c === 0);                // all zero → anagram
}

// ============================================
// Unicode-safe version using a Map
// ============================================

function isAnagramMap(s, t) {
  if (s.length !== t.length) return false;           // quick reject
  const map = new Map();                             // char → count
  for (const ch of s) map.set(ch, (map.get(ch) || 0) + 1); // count s
  for (const ch of t) {                              // consume with t
    if (!map.get(ch)) return false;                  // missing or exhausted → false
    map.set(ch, map.get(ch) - 1);                    // decrement
  }
  return true;                                       // all matched
}

// ============================================
// TEST CASES
// ============================================

console.log(isAnagram('anagram', 'nagaram'));        // true
console.log(isAnagram('rat', 'car'));                // false
console.log(isAnagram('a', 'ab'));                   // false
console.log(isAnagram('', ''));                      // true
console.log(isAnagramSort('listen', 'silent'));      // true
console.log(isAnagramMap('héllo', 'olléh'));         // true
```

```
Sort:      Time O(n log n) | Space O(n)
Count[26]: Time O(n)       | Space O(1) ← preferred
Map:       Time O(n)       | Space O(k) distinct chars
```

## [D107. Group Anagrams](../../../js-practice/13-dsa-problems/01-arrays-strings/D107-group-anagrams.md)

**Q.**

Given an array of strings, group the anagrams together. Any order is fine.

```
Input:  ["eat","tea","tan","ate","nat","bat"]
Output: [["eat","tea","ate"],["tan","nat"],["bat"]]
```

**A.**

```javascript
// ============================================
// APPROACH 1: Sorted key — O(n · k log k) time, O(n·k) space
// ============================================

function groupAnagramsSort(strs) {
  const map = new Map();                             // key → group array
  for (const word of strs) {                         // process each word
    const key = word.split('').sort().join('');      // "eat" → "aet"
    if (!map.has(key)) map.set(key, []);             // first word with this key
    map.get(key).push(word);                         // add word to its group
  }
  return [...map.values()];                          // list of groups
}

// ============================================
// APPROACH 2: Count key — O(n · k) time, O(n·k) space ✅ PREFERRED
// ============================================

function groupAnagrams(strs) {
  const map = new Map();                             // key → group array
  for (const word of strs) {                         // process each word
    const count = new Array(26).fill(0);             // letter counts
    for (const ch of word) count[ch.charCodeAt(0) - 97]++; // count letters
    const key = count.join('#');                     // unique signature e.g. "1#0#0#..."
    if (!map.has(key)) map.set(key, []);             // create group if missing
    map.get(key).push(word);                         // add to group
  }
  return [...map.values()];                          // return all groups
}

// ============================================
// TEST CASES
// ============================================

console.log(groupAnagrams(['eat', 'tea', 'tan', 'ate', 'nat', 'bat']));
// [ [ 'eat', 'tea', 'ate' ], [ 'tan', 'nat' ], [ 'bat' ] ]

console.log(groupAnagrams(['']));                    // [ [ '' ] ]
console.log(groupAnagrams(['a']));                   // [ [ 'a' ] ]
console.log(groupAnagramsSort(['abc', 'bca', 'xyz'])); // [ [ 'abc', 'bca' ], [ 'xyz' ] ]
console.log(groupAnagrams([]));                      // []
```

```
Sorted key: Time O(n · k log k) | Space O(n·k)
Count key:  Time O(n · k)       | Space O(n·k) ← preferred
(n = number of words, k = max word length)
```

## [D108. Valid Palindrome](../../../js-practice/13-dsa-problems/01-arrays-strings/D108-valid-palindrome.md)

**Q.**

After lowercasing and removing all non-alphanumeric characters, check if the string reads the same forwards and backwards.

```
Input:  "A man, a plan, a canal: Panama"
Output: true

Input:  "race a car"
Output: false
```

**A.**

```javascript
// ============================================
// APPROACH 1: Clean + reverse — O(n) time, O(n) space
// ============================================

function isPalindromeClean(s) {
  const cleaned = s.toLowerCase().replace(/[^a-z0-9]/g, ''); // keep only letters/digits
  const reversed = cleaned.split('').reverse().join('');     // reverse it
  return cleaned === reversed;                               // same? palindrome
}

// ============================================
// APPROACH 2: Two pointers — O(n) time, O(1) space ✅ PREFERRED
// ============================================

function isAlnum(ch) {
  return /[a-z0-9]/i.test(ch);                       // true for letters and digits
}

function isPalindrome(s) {
  let left = 0;                                      // start pointer
  let right = s.length - 1;                          // end pointer
  while (left < right) {                             // until they cross
    while (left < right && !isAlnum(s[left])) left++;    // skip junk on the left
    while (left < right && !isAlnum(s[right])) right--;  // skip junk on the right
    if (s[left].toLowerCase() !== s[right].toLowerCase()) return false; // mismatch
    left++;                                          // move inward
    right--;                                         // move inward
  }
  return true;                                       // all pairs matched
}

// ============================================
// TEST CASES
// ============================================

console.log(isPalindrome('A man, a plan, a canal: Panama')); // true
console.log(isPalindrome('race a car'));             // false
console.log(isPalindrome(' '));                      // true
console.log(isPalindrome('0P'));                     // false
console.log(isPalindrome(''));                       // true
console.log(isPalindromeClean('No lemon, no melon')); // true
```

```
Clean+reverse: Time O(n) | Space O(n)
Two pointers:  Time O(n) | Space O(1) ← preferred
```

## [D109. Longest Common Prefix](../../../js-practice/13-dsa-problems/01-arrays-strings/D109-longest-common-prefix.md)

**Q.**

Find the longest common prefix among an array of strings. Return "" if none.

```
Input:  ["flower","flow","flight"]
Output: "fl"

Input:  ["dog","racecar","car"]
Output: ""
```

**A.**

```javascript
// ============================================
// APPROACH 1: Horizontal scan (shrink prefix) — O(S) time, O(1) space
// ============================================

function longestCommonPrefixShrink(strs) {
  if (strs.length === 0) return '';                  // no strings
  let prefix = strs[0];                              // candidate prefix
  for (let i = 1; i < strs.length; i++) {            // check each other string
    while (!strs[i].startsWith(prefix)) {            // prefix doesn't match yet
      prefix = prefix.slice(0, -1);                  // drop last char
      if (prefix === '') return '';                  // nothing in common
    }
  }
  return prefix;                                     // survived all strings
}

// ============================================
// APPROACH 2: Vertical scan (column by column) — O(S) time, O(1) space ✅ PREFERRED
// ============================================

function longestCommonPrefix(strs) {
  if (strs.length === 0) return '';                  // no strings
  for (let i = 0; i < strs[0].length; i++) {         // each column of the first string
    const ch = strs[0][i];                           // char to match
    for (let j = 1; j < strs.length; j++) {          // check all other strings
      if (i === strs[j].length || strs[j][i] !== ch) { // too short or mismatch
        return strs[0].slice(0, i);                  // prefix ends before column i
      }
    }
  }
  return strs[0];                                    // whole first string is common
}

// ============================================
// APPROACH 3: Sort — O(n log n · k) time
// ============================================

function longestCommonPrefixSort(strs) {
  if (strs.length === 0) return '';                  // no strings
  const sorted = [...strs].sort();                   // lexicographic order
  const first = sorted[0];                           // smallest string
  const last = sorted[sorted.length - 1];            // largest string
  let i = 0;                                         // match length
  while (i < first.length && first[i] === last[i]) i++; // compare extremes only
  return first.slice(0, i);                          // common part of extremes
}

// ============================================
// TEST CASES
// ============================================

console.log(JSON.stringify(longestCommonPrefix(['flower', 'flow', 'flight']))); // "fl"
console.log(JSON.stringify(longestCommonPrefix(['dog', 'racecar', 'car'])));    // ""
console.log(JSON.stringify(longestCommonPrefix(['a'])));                        // "a"
console.log(JSON.stringify(longestCommonPrefix(['', 'b'])));                    // ""
console.log(JSON.stringify(longestCommonPrefixShrink(['interview', 'internet', 'internal']))); // "inter"
console.log(JSON.stringify(longestCommonPrefixSort(['abc', 'abd', 'ab'])));     // "ab"
```

```
Horizontal: Time O(S) | Space O(1)
Vertical:   Time O(S) | Space O(1) ← preferred (S = total characters)
Sort:       Time O(n log n · k) | Space O(n)
```

## [D110. Majority Element (Boyer-Moore)](../../../js-practice/13-dsa-problems/01-arrays-strings/D110-majority-element-boyer-moore.md)

**Q.**

Return the element that appears more than ⌊n/2⌋ times. The majority element always exists.

```
Input:  [2, 2, 1, 1, 1, 2, 2]
Output: 2

Input:  [3, 2, 3]
Output: 3
```

**A.**

```javascript
// ============================================
// APPROACH 1: Hash map count — O(n) time, O(n) space
// ============================================

function majorityMap(nums) {
  const freq = new Map();                            // value → count
  for (const n of nums) {                            // count every value
    freq.set(n, (freq.get(n) || 0) + 1);             // increment
    if (freq.get(n) > nums.length / 2) return n;     // more than half → done
  }
  return -1;                                         // not reached for valid input
}

// ============================================
// APPROACH 2: Sorting — O(n log n) time
// ============================================

function majoritySort(nums) {
  const sorted = [...nums].sort((a, b) => a - b);    // numeric sort
  return sorted[Math.floor(nums.length / 2)];        // middle must be the majority
}

// ============================================
// APPROACH 3: Boyer-Moore Voting — O(n) time, O(1) space ✅ PREFERRED
// ============================================

function majorityElement(nums) {
  let candidate = null;                              // current candidate
  let count = 0;                                     // its running vote balance
  for (const n of nums) {                            // single pass
    if (count === 0) candidate = n;                  // no candidate → adopt this one
    count += n === candidate ? 1 : -1;               // vote for or against
  }
  return candidate;                                  // survivor is the majority
}

// ============================================
// TEST CASES
// ============================================

console.log(majorityElement([2, 2, 1, 1, 1, 2, 2])); // 2
console.log(majorityElement([3, 2, 3]));             // 3
console.log(majorityElement([1]));                   // 1
console.log(majorityElement([6, 6, 6, 7, 7]));       // 6
console.log(majorityMap([3, 3, 4]));                 // 3
console.log(majoritySort([5, 1, 5, 5, 2]));          // 5
```

```
Hash map:    Time O(n)      | Space O(n)
Sorting:     Time O(n log n)| Space O(n) copy
Boyer-Moore: Time O(n)      | Space O(1) ← preferred
```

## [D111. Missing Number](../../../js-practice/13-dsa-problems/01-arrays-strings/D111-missing-number.md)

**Q.**

Given an array of n distinct numbers in the range [0, n], return the one number missing from the range.

```
Input:  [3, 0, 1]
Output: 2

Input:  [9,6,4,2,3,5,7,0,1]
Output: 8
```

**A.**

```javascript
// ============================================
// APPROACH 1: Sort — O(n log n) time
// ============================================

function missingSort(nums) {
  const sorted = [...nums].sort((a, b) => a - b);    // sort numerically
  for (let i = 0; i < sorted.length; i++) {          // value should equal index
    if (sorted[i] !== i) return i;                   // first mismatch = missing
  }
  return sorted.length;                              // missing is n
}

// ============================================
// APPROACH 2: Hash Set — O(n) time, O(n) space
// ============================================

function missingSet(nums) {
  const set = new Set(nums);                         // all present numbers
  for (let i = 0; i <= nums.length; i++) {           // check range 0..n
    if (!set.has(i)) return i;                       // not present → missing
  }
  return -1;                                         // unreachable for valid input
}

// ============================================
// APPROACH 3: Math sum — O(n) time, O(1) space ✅ PREFERRED
// ============================================

function missingNumber(nums) {
  const n = nums.length;                             // range is 0..n
  const expected = (n * (n + 1)) / 2;                // sum of 0..n
  const actual = nums.reduce((a, b) => a + b, 0);    // sum of given numbers
  return expected - actual;                          // difference = missing
}

// ============================================
// APPROACH 4: XOR — O(n) time, O(1) space, no overflow
// ============================================

function missingXor(nums) {
  let x = nums.length;                               // start with n (index range 0..n-1 lacks n)
  for (let i = 0; i < nums.length; i++) {            // XOR every index and value
    x ^= i ^ nums[i];                                // equal pairs cancel to 0
  }
  return x;                                          // only missing number remains
}

// ============================================
// TEST CASES
// ============================================

console.log(missingNumber([3, 0, 1]));               // 2
console.log(missingNumber([0, 1]));                  // 2
console.log(missingNumber([9, 6, 4, 2, 3, 5, 7, 0, 1])); // 8
console.log(missingNumber([0]));                     // 1
console.log(missingXor([3, 0, 1]));                  // 2
console.log(missingSort([1, 2, 3]));                 // 0
console.log(missingSet([0, 2]));                     // 1
```

```
Sort: Time O(n log n) | Space O(n)
Set:  Time O(n)       | Space O(n)
Sum:  Time O(n)       | Space O(1) ← preferred
XOR:  Time O(n)       | Space O(1) (overflow-safe in other languages)
```

## [D112. First Unique Character in a String](../../../js-practice/13-dsa-problems/01-arrays-strings/D112-first-unique-character-in-a-string.md)

**Q.**

Return the index of the first non-repeating character in `s`, or -1 if none exists.

```
Input:  "leetcode"
Output: 0   ('l')

Input:  "loveleetcode"
Output: 2   ('v')

Input:  "aabb"
Output: -1
```

**A.**

```javascript
// ============================================
// APPROACH 1: Brute Force — O(n²) time, O(1) space
// ============================================

function firstUniqCharBrute(s) {
  for (let i = 0; i < s.length; i++) {               // candidate character
    let unique = true;                               // assume unique
    for (let j = 0; j < s.length; j++) {             // compare with all others
      if (i !== j && s[i] === s[j]) { unique = false; break; } // repeat found
    }
    if (unique) return i;                            // first unique index
  }
  return -1;                                         // none unique
}

// ============================================
// APPROACH 2: Two-pass frequency count — O(n) time, O(1) space ✅ PREFERRED
// ============================================

function firstUniqChar(s) {
  const count = new Map();                           // char → frequency
  for (const ch of s) {                              // pass 1: count
    count.set(ch, (count.get(ch) || 0) + 1);         // increment
  }
  for (let i = 0; i < s.length; i++) {               // pass 2: left to right
    if (count.get(s[i]) === 1) return i;             // first char with count 1
  }
  return -1;                                         // no unique char
}

// ============================================
// APPROACH 3: indexOf check — O(n·26) with lowercase letters
// ============================================

function firstUniqCharIndexOf(s) {
  let best = Infinity;                               // smallest unique index
  for (const ch of 'abcdefghijklmnopqrstuvwxyz') {   // each possible letter
    const first = s.indexOf(ch);                     // first position
    if (first !== -1 && first === s.lastIndexOf(ch)) { // appears exactly once
      best = Math.min(best, first);                  // keep smallest index
    }
  }
  return best === Infinity ? -1 : best;              // convert no-result to -1
}

// ============================================
// TEST CASES
// ============================================

console.log(firstUniqChar('leetcode'));              // 0
console.log(firstUniqChar('loveleetcode'));          // 2
console.log(firstUniqChar('aabb'));                  // -1
console.log(firstUniqChar(''));                      // -1
console.log(firstUniqCharBrute('abcabcd'));          // 6
console.log(firstUniqCharIndexOf('dddccdbba'));      // 8
```

```
Brute Force: Time O(n²) | Space O(1)
Two-pass:    Time O(n)  | Space O(1) (alphabet bounded) ← preferred
```

## [D113. Spiral Matrix](../../../js-practice/13-dsa-problems/01-arrays-strings/D113-spiral-matrix.md)

**Q.**

Given an m × n matrix, return all elements in spiral order (clockwise from top-left).

```
Input:  [[1,2,3],
         [4,5,6],
         [7,8,9]]
Output: [1,2,3,6,9,8,7,4,5]
```

**A.**

```javascript
// ============================================
// APPROACH 1: Visited matrix + direction vectors — O(m·n) time, O(m·n) space
// ============================================

function spiralVisited(matrix) {
  if (!matrix.length) return [];                     // empty matrix
  const m = matrix.length, n = matrix[0].length;     // dimensions
  const seen = Array.from({ length: m }, () => new Array(n).fill(false)); // visited grid
  const dr = [0, 1, 0, -1];                          // row steps: right, down, left, up
  const dc = [1, 0, -1, 0];                          // col steps
  const res = [];                                    // output
  let r = 0, c = 0, d = 0;                           // position and direction index
  for (let i = 0; i < m * n; i++) {                  // visit every cell once
    res.push(matrix[r][c]);                          // record value
    seen[r][c] = true;                               // mark visited
    const nr = r + dr[d], nc = c + dc[d];            // next cell in this direction
    if (nr < 0 || nr >= m || nc < 0 || nc >= n || seen[nr][nc]) { // blocked?
      d = (d + 1) % 4;                               // turn clockwise
    }
    r += dr[d]; c += dc[d];                          // step forward
  }
  return res;
}

// ============================================
// APPROACH 2: Shrinking boundaries — O(m·n) time, O(1) extra space ✅ PREFERRED
// ============================================

function spiralOrder(matrix) {
  const res = [];                                    // output
  if (!matrix.length) return res;                    // empty matrix
  let top = 0, bottom = matrix.length - 1;           // row boundaries
  let left = 0, right = matrix[0].length - 1;        // column boundaries
  while (top <= bottom && left <= right) {           // while a ring remains
    for (let c = left; c <= right; c++) res.push(matrix[top][c]);     // top row →
    top++;                                           // top row done
    for (let r = top; r <= bottom; r++) res.push(matrix[r][right]);   // right column ↓
    right--;                                         // right column done
    if (top <= bottom) {                             // bottom row still exists?
      for (let c = right; c >= left; c--) res.push(matrix[bottom][c]); // bottom row ←
      bottom--;                                      // bottom row done
    }
    if (left <= right) {                             // left column still exists?
      for (let r = bottom; r >= top; r--) res.push(matrix[r][left]);   // left column ↑
      left++;                                        // left column done
    }
  }
  return res;                                        // spiral order
}

// ============================================
// TEST CASES
// ============================================

console.log(spiralOrder([[1, 2, 3], [4, 5, 6], [7, 8, 9]]));
// [ 1, 2, 3, 6, 9, 8, 7, 4, 5 ]
console.log(spiralOrder([[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]));
// [ 1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7 ]
console.log(spiralOrder([[1], [2], [3]]));           // [ 1, 2, 3 ]
console.log(spiralOrder([[1, 2, 3]]));               // [ 1, 2, 3 ]
console.log(spiralVisited([[1, 2], [3, 4]]));        // [ 1, 2, 4, 3 ]
console.log(spiralOrder([]));                        // []
```

```
Visited grid: Time O(m·n) | Space O(m·n)
Boundaries:   Time O(m·n) | Space O(1) extra ← preferred
```

## [D114. Set Matrix Zeroes](../../../js-practice/13-dsa-problems/01-arrays-strings/D114-set-matrix-zeroes.md)

**Q.**

If an element in an m × n matrix is 0, set its entire row and column to 0. Do it in place.

```
Input:  [[1,1,1],        Output: [[1,0,1],
         [1,0,1],                 [0,0,0],
         [1,1,1]]                 [1,0,1]]
```

**A.**

```javascript
// ============================================
// APPROACH 1: Row/column sets — O(m·n) time, O(m+n) space
// ============================================

function setZeroesSets(matrix) {
  const rows = new Set(), cols = new Set();          // rows and cols that must become 0
  const m = matrix.length, n = matrix[0].length;     // dimensions
  for (let i = 0; i < m; i++) {                      // find all zeros
    for (let j = 0; j < n; j++) {
      if (matrix[i][j] === 0) { rows.add(i); cols.add(j); } // remember row & col
    }
  }
  for (let i = 0; i < m; i++) {                      // apply zeros
    for (let j = 0; j < n; j++) {
      if (rows.has(i) || cols.has(j)) matrix[i][j] = 0; // row or column marked
    }
  }
  return matrix;
}

// ============================================
// APPROACH 2: First row/col as markers — O(m·n) time, O(1) space ✅ PREFERRED
// ============================================

function setZeroes(matrix) {
  const m = matrix.length, n = matrix[0].length;     // dimensions
  let firstRowZero = false, firstColZero = false;    // do first row/col need zeroing?
  for (let j = 0; j < n; j++) if (matrix[0][j] === 0) firstRowZero = true; // check first row
  for (let i = 0; i < m; i++) if (matrix[i][0] === 0) firstColZero = true; // check first col

  for (let i = 1; i < m; i++) {                      // use first row/col as flags
    for (let j = 1; j < n; j++) {
      if (matrix[i][j] === 0) {                      // zero found
        matrix[i][0] = 0;                            // mark its row
        matrix[0][j] = 0;                            // mark its column
      }
    }
  }
  for (let i = 1; i < m; i++) {                      // zero cells using the flags
    for (let j = 1; j < n; j++) {
      if (matrix[i][0] === 0 || matrix[0][j] === 0) matrix[i][j] = 0; // flagged
    }
  }
  if (firstRowZero) for (let j = 0; j < n; j++) matrix[0][j] = 0; // zero first row
  if (firstColZero) for (let i = 0; i < m; i++) matrix[i][0] = 0; // zero first column
  return matrix;
}

// ============================================
// TEST CASES
// ============================================

console.log(JSON.stringify(setZeroes([[1, 1, 1], [1, 0, 1], [1, 1, 1]])));
// [[1,0,1],[0,0,0],[1,0,1]]
console.log(JSON.stringify(setZeroes([[0, 1, 2, 0], [3, 4, 5, 2], [1, 3, 1, 5]])));
// [[0,0,0,0],[0,4,5,0],[0,3,1,0]]
console.log(JSON.stringify(setZeroes([[1, 2], [3, 4]])));
// [[1,2],[3,4]]
console.log(JSON.stringify(setZeroes([[0]])));      // [[0]]
console.log(JSON.stringify(setZeroesSets([[1, 0], [1, 1]]))); // [[0,0],[1,0]]
```

```
Sets:    Time O(m·n) | Space O(m+n)
Markers: Time O(m·n) | Space O(1) ← preferred
```

## [D115. Trapping Rain Water](../../../js-practice/13-dsa-problems/01-arrays-strings/D115-trapping-rain-water.md)

**Q.**

Given n non-negative integers representing an elevation map (bar width 1), compute how much water it can trap after raining.

```
Input:  [0,1,0,2,1,0,1,3,2,1,2,1]
Output: 6
```

**A.**

```javascript
// ============================================
// APPROACH 1: Brute Force — O(n²) time, O(1) space
// ============================================

function trapBrute(height) {
  let total = 0;                                     // total water
  for (let i = 0; i < height.length; i++) {          // for each bar
    let leftMax = 0, rightMax = 0;                   // tallest on each side
    for (let l = 0; l <= i; l++) leftMax = Math.max(leftMax, height[l]);                  // scan left (incl. i)
    for (let r = i; r < height.length; r++) rightMax = Math.max(rightMax, height[r]);     // scan right (incl. i)
    total += Math.min(leftMax, rightMax) - height[i]; // water above this bar
  }
  return total;
}

// ============================================
// APPROACH 2: Prefix/suffix max arrays — O(n) time, O(n) space
// ============================================

function trapArrays(height) {
  const n = height.length;                           // length
  if (n === 0) return 0;                             // no bars
  const left = new Array(n), right = new Array(n);   // max-so-far arrays
  left[0] = height[0];                               // first bar
  for (let i = 1; i < n; i++) left[i] = Math.max(left[i - 1], height[i]);         // tallest up to i
  right[n - 1] = height[n - 1];                      // last bar
  for (let i = n - 2; i >= 0; i--) right[i] = Math.max(right[i + 1], height[i]);  // tallest from i
  let total = 0;                                     // water
  for (let i = 0; i < n; i++) total += Math.min(left[i], right[i]) - height[i];   // per-bar water
  return total;
}

// ============================================
// APPROACH 3: Two pointers — O(n) time, O(1) space ✅ PREFERRED
// ============================================

function trap(height) {
  let left = 0, right = height.length - 1;           // pointers at both ends
  let leftMax = 0, rightMax = 0;                     // tallest seen from each side
  let total = 0;                                     // trapped water
  while (left < right) {                             // until pointers meet
    if (height[left] < height[right]) {              // left side is the limiting side
      if (height[left] >= leftMax) leftMax = height[left]; // new wall on the left
      else total += leftMax - height[left];          // water trapped at left
      left++;                                        // move inward
    } else {                                         // right side is limiting
      if (height[right] >= rightMax) rightMax = height[right]; // new wall on the right
      else total += rightMax - height[right];        // water trapped at right
      right--;                                       // move inward
    }
  }
  return total;                                      // total water
}

// ============================================
// TEST CASES
// ============================================

console.log(trap([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1])); // 6
console.log(trap([4, 2, 0, 3, 2, 5]));               // 9
console.log(trap([1, 2, 3]));                        // 0
console.log(trap([]));                               // 0
console.log(trapArrays([4, 2, 0, 3, 2, 5]));         // 9
console.log(trapBrute([3, 0, 2, 0, 4]));             // 7
```

```
Brute Force:  Time O(n²) | Space O(1)
Max arrays:   Time O(n)  | Space O(n)
Two pointers: Time O(n)  | Space O(1) ← preferred
```

## [D116. Longest Consecutive Sequence](../../../js-practice/13-dsa-problems/01-arrays-strings/D116-longest-consecutive-sequence.md)

**Q.**

Given an unsorted integer array, return the length of the longest run of consecutive integers (order in the array doesn't matter). Must run in O(n).

```
Input:  [100, 4, 200, 1, 3, 2]
Output: 4   (1, 2, 3, 4)
```

**A.**

```javascript
// ============================================
// APPROACH 1: Sorting — O(n log n) time
// ============================================

function longestConsecutiveSort(nums) {
  if (nums.length === 0) return 0;                   // empty array
  const sorted = [...new Set(nums)].sort((a, b) => a - b); // unique + sorted
  let best = 1, run = 1;                             // best and current run lengths
  for (let i = 1; i < sorted.length; i++) {          // scan neighbours
    if (sorted[i] === sorted[i - 1] + 1) run++;      // consecutive → extend
    else run = 1;                                    // gap → restart
    best = Math.max(best, run);                      // update best
  }
  return best;
}

// ============================================
// APPROACH 2: Hash Set, start only at sequence beginnings — O(n) time, O(n) space ✅ PREFERRED
// ============================================

function longestConsecutive(nums) {
  const set = new Set(nums);                         // O(1) lookups
  let best = 0;                                      // longest run found
  for (const n of set) {                             // iterate unique numbers
    if (set.has(n - 1)) continue;                    // not a start → skip
    let cur = n;                                     // start of a run
    let length = 1;                                  // run length so far
    while (set.has(cur + 1)) {                       // extend while next exists
      cur++;                                         // move up
      length++;                                      // count it
    }
    best = Math.max(best, length);                   // update best
  }
  return best;
}

// ============================================
// TEST CASES
// ============================================

console.log(longestConsecutive([100, 4, 200, 1, 3, 2]));         // 4
console.log(longestConsecutive([0, 3, 7, 2, 5, 8, 4, 6, 0, 1])); // 9
console.log(longestConsecutive([]));                 // 0
console.log(longestConsecutive([5]));                // 1
console.log(longestConsecutive([1, 2, 0, 1]));       // 3
console.log(longestConsecutiveSort([9, 1, 4, 7, 3, -1, 0, 5, 8, -1, 6])); // 7
```

```
Sorting:  Time O(n log n) | Space O(n)
Hash Set: Time O(n)       | Space O(n) ← preferred
```
