# D308. Subsets

## Problem

Return every subset of a list of distinct values, including the empty subset.

## Approach

Extend a path using only later indices, and copy it when adding an answer. Otherwise every answer would share the same mutable path.

## Solution and checks

```javascript
import assert from "node:assert/strict";
function subsets(values) {
  const result = [];
  const path = [];
  function visit(start) {
    result.push([...path]);
    for (let i = start; i < values.length; i++) {
      path.push(values[i]);
      visit(i + 1);
      path.pop();
    }
  }
  visit(0);
  return result;
}
assert.deepEqual(subsets([1, 2]), [[], [1], [1, 2], [2]]);
assert.deepEqual(subsets([]), [[]]);
```

## Complexity

O(n·2^n) time and output space, with O(n) auxiliary recursion space.
