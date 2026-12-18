# Backtracking Q&A

## Important scenario Q&A

**Q. A backtracking search emits duplicate combinations. What should you skip?**

**A.** Sort the values and skip equivalent choices at the same recursion depth where duplicates are indistinguishable. Verify repeated values and empty input.

## [D308. Subsets](../../../js-practice/13-dsa-problems/09-backtracking/D308-subsets.md)

**Q.**

Return every subset of a list of distinct values, including the empty subset.

**A.**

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

Extend a path using only later indices, and copy it when adding an answer. Otherwise every answer would share the same mutable path.

## [D309. Combination Sum](../../../js-practice/13-dsa-problems/09-backtracking/D309-combination-sum.md)

**Q.**

Find combinations of distinct positive candidate integers that sum to a nonnegative target. A candidate can be reused.

**A.**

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

Keep indices nondecreasing to avoid duplicate orderings. Sort candidates so values beyond the remaining target can be pruned.
