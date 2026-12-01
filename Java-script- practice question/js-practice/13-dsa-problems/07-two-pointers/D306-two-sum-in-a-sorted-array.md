# D306. Two Sum in a Sorted Array

## Problem

Find zero-based indices of two distinct entries summing to a target in a sorted array. Return null if absent.

## Approach

A low sum rules out the current left entry. A high sum rules out the current right entry.

## Solution and checks

```javascript
import assert from "node:assert/strict";
function twoSumSorted(values, target) {
  let left = 0;
  let right = values.length - 1;
  while (left < right) {
    const sum = values[left] + values[right];
    if (sum === target) return [left, right];
    if (sum < target) left++;
    else right--;
  }
  return null;
}
assert.deepEqual(twoSumSorted([2, 7, 11, 15], 9), [0, 1]);
assert.deepEqual(twoSumSorted([1, 1], 2), [0, 1]);
assert.equal(twoSumSorted([1], 2), null);
```

## Complexity

O(n) time and O(1) space.
