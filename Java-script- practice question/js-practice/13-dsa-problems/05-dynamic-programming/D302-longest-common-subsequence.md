# D302. Longest Common Subsequence

## Problem

Return the length of a longest common subsequence of two strings. Treat JavaScript string indices as UTF-16 code units.

## Approach

For equal symbols extend the diagonal state. For unequal symbols take the larger of dropping one symbol from either prefix.

## Solution and checks

```javascript
import assert from "node:assert/strict";
function lcs(first, second) {
  const lengths = Array(second.length + 1).fill(0);
  for (let i = 1; i <= first.length; i++) {
    let diagonal = 0;
    for (let j = 1; j <= second.length; j++) {
      const above = lengths[j];
      lengths[j] = first[i - 1] === second[j - 1]
        ? diagonal + 1
        : Math.max(above, lengths[j - 1]);
      diagonal = above;
    }
  }
  return lengths[second.length];
}
assert.equal(lcs("abcde", "ace"), 3);
assert.equal(lcs("aaa", "aa"), 2);
assert.equal(lcs("", "a"), 0);
```

## Complexity

O(mn) time and O(n) space, where n is the second length.
