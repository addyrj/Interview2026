# D303. Longest Substring Without Repeating Characters

## Problem

Find the longest substring with no repeated symbols, treating Unicode code points as symbols.

## Approach

Track the latest index of each symbol. Advance the left edge past a duplicate only if it is inside the current window.

## Solution and checks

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

## Complexity

O(n) time and O(k) space for k distinct symbols.
