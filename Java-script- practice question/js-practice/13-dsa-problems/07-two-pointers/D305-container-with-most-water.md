# D305. Container With Most Water

## Problem

Find the largest area between two vertical lines. Heights are nonnegative. Return zero if fewer than two exist.

## Approach

Area is bounded by the shorter wall. With the same shorter wall and a smaller width, the result cannot improve, so move that wall inward.

## Solution and checks

```javascript
import assert from "node:assert/strict";
function maxArea(heights) {
  let left = 0;
  let right = heights.length - 1;
  let best = 0;
  while (left < right) {
    best = Math.max(best, (right - left) * Math.min(heights[left], heights[right]));
    if (heights[left] <= heights[right]) left++;
    else right--;
  }
  return best;
}
assert.equal(maxArea([1, 8, 6, 2, 5, 4, 8, 3, 7]), 49);
assert.equal(maxArea([]), 0);
```

## Complexity

O(n) time and O(1) space.
