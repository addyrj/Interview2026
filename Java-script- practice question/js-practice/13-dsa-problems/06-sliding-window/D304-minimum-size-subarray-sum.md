# D304. Minimum Size Subarray Sum

## Problem

For positive integer values and a positive target, find the shortest contiguous subarray with sum at least the target. Return zero if absent.

## Approach

As soon as a window reaches the target, shrink it while it remains valid. Positivity makes removing a value reduce the sum.

## Solution and checks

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

## Complexity

O(n) time and O(1) space.
