# D309. Combination Sum

## Problem

Find combinations of distinct positive candidate integers that sum to a nonnegative target. A candidate can be reused.

## Approach

Keep indices nondecreasing to avoid duplicate orderings. Sort candidates so values beyond the remaining target can be pruned.

## Solution and checks

```javascript
import assert from "node:assert/strict";
function combinationSum(candidates, target) {
  const sorted = [...candidates].sort((a, b) => a - b);
  const result = [];
  const path = [];
  function visit(start, remaining) {
    if (remaining === 0) {
      result.push([...path]);
      return;
    }
    for (let i = start; i < sorted.length && sorted[i] <= remaining; i++) {
      path.push(sorted[i]);
      visit(i, remaining - sorted[i]);
      path.pop();
    }
  }
  visit(0, target);
  return result;
}
assert.deepEqual(combinationSum([2, 3, 6, 7], 7), [[2, 2, 3], [7]]);
assert.deepEqual(combinationSum([2, 4], 3), []);
assert.deepEqual(combinationSum([], 0), [[]]);
```

## Complexity

Exponential search in the worst case. The auxiliary recursion depth is bounded by target divided by the smallest candidate, excluding output.
