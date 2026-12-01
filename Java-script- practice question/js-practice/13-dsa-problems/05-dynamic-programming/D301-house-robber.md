# D301. House Robber

## Problem

Find the maximum sum of nonnegative values with no adjacent picks. Return zero for an empty list.

## Approach

Keep the best totals for the two most recent prefixes. At each value, compare skipping it and adding it to the result two positions back.

## Solution and checks

```javascript
import assert from "node:assert/strict";
function rob(values) {
  let previous = 0;
  let current = 0;
  for (const value of values) {
    [previous, current] = [current, Math.max(current, previous + value)];
  }
  return current;
}
assert.equal(rob([2, 7, 9, 3, 1]), 12);
assert.equal(rob([]), 0);
```

## Complexity

O(n) time and O(1) space.
