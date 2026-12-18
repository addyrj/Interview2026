# Sliding Window Q&A

## Important scenario Q&A

**Q. A sliding-window sum stops working when negative values appear. Why?**

**A.** Shrinking no longer changes the sum monotonically. Choose a prefix-sum approach suited to the exact objective, then test mixed signs.

## [D015. Maximum Sum Subarray of Size K](../../../js-practice/13-dsa-problems/06-sliding-window/D015-max-sum-subarray-k.md)

**Q.**

Given an array `nums` and integer `k`, find the maximum sum of any contiguous subarray of size `k`.

```javascript
maxSumSubarray([2, 1, 5, 1, 3, 2], 3);   // 9  ([5,1,3])
maxSumSubarray([2, 3, 4, 1, 5], 2);       // 7  ([3,4])
maxSumSubarray([-1, -2, -3, -4], 2);      // -3 ([-1,-2])
```

**A.**

```javascript
// ============================================
// APPROACH 1: Brute Force — O(n×k)
// ============================================

function maxSumBrute(nums, k) {
  let max = -Infinity;
  for (let i = 0; i <= nums.length - k; i++) {
    let sum = 0;
    for (let j = i; j < i + k; j++) sum += nums[j];
    max = Math.max(max, sum);
  }
  return max;
}

// ============================================
// APPROACH 2: Sliding Window — O(n) time, O(1) space ✅
// ============================================

function maxSumSubarray(nums, k) {
  if (nums.length < k) return null;
  
  // Step 1: compute sum of first window
  let windowSum = 0;
  for (let i = 0; i < k; i++) windowSum += nums[i];
  
  let maxSum = windowSum;
  
  // Step 2: slide window from index k to end
  for (let i = k; i < nums.length; i++) {
    windowSum += nums[i];         // add new element (entering window)
    windowSum -= nums[i - k];     // remove old element (leaving window)
    maxSum = Math.max(maxSum, windowSum);
  }
  
  return maxSum;
}

// ============================================
// TEST CASES
// ============================================

console.log(maxSumSubarray([2, 1, 5, 1, 3, 2], 3));  // 9
console.log(maxSumSubarray([2, 3, 4, 1, 5], 2));      // 7
console.log(maxSumSubarray([-1, -2, -3, -4], 2));     // -3
console.log(maxSumSubarray([1, 2, 3, 4, 5], 5));      // 15 (entire array)

// WALKTHROUGH for [2,1,5,1,3,2], k=3:
// First window: 2+1+5 = 8, max=8
// i=3: +1 -2 = 7,  max=8
// i=4: +3 -1 = 9,  max=9
// i=5: +2 -5 = 6,  max=9
// Answer: 9 ✅
```

```
Brute Force:    Time O(n×k) | Space O(1)
Sliding Window: Time O(n)   | Space O(1) ← optimal
```

## [D303. Longest Substring Without Repeating Characters](../../../js-practice/13-dsa-problems/06-sliding-window/D303-longest-substring-without-repeating-characters.md)

**Q.**

Find the longest substring with no repeated symbols, treating Unicode code points as symbols.

**A.**

```javascript
import assert from "node:assert/strict";
function longestUnique(text) {
  const lastSeen = new Map();
  let left = 0;
  let right = 0;
  let longest = 0;
  for (const symbol of text) {
    left = Math.max(left, (lastSeen.get(symbol) ?? -1) + 1);
    lastSeen.set(symbol, right);
    longest = Math.max(longest, right - left + 1);
    right += 1;
  }
  return longest;
}
assert.equal(longestUnique("abba"), 2);
assert.equal(longestUnique("🙂🙃🙂a"), 3);
assert.equal(longestUnique(""), 0);
```

Track the latest index of each symbol. Advance the left edge past a duplicate only if it is inside the current window.

## [D304. Minimum Size Subarray Sum](../../../js-practice/13-dsa-problems/06-sliding-window/D304-minimum-size-subarray-sum.md)

**Q.**

For positive integer values and a positive target, find the shortest contiguous subarray with sum at least the target. Return zero if absent.

**A.**

```javascript
import assert from "node:assert/strict";
function minimumSize(target, values) {
  let left = 0;
  let sum = 0;
  let best = Infinity;
  for (let right = 0; right < values.length; right++) {
    sum += values[right];
    while (sum >= target) {
      best = Math.min(best, right - left + 1);
      sum -= values[left++];
    }
  }
  return Number.isFinite(best) ? best : 0;
}
assert.equal(minimumSize(7, [2, 3, 1, 2, 4, 3]), 2);
assert.equal(minimumSize(9, [1, 2]), 0);
```

As soon as a window reaches the target, shrink it while it remains valid. Positivity makes removing a value reduce the sum.
