# Dynamic Programming Q&A

## Important scenario Q&A

**Q. A one-dimensional knapsack update reuses each item twice. What caused it?**

**A.** Forward iteration can read an entry updated for the current item. For a zero-or-one item, iterate capacities downward and test one item against a capacity large enough to fit it twice.

## [D030. Climbing Stairs](../../../js-practice/13-dsa-problems/05-dynamic-programming/D030-climbing-stairs.md)

**Q.**

You are climbing a staircase with `n` steps. Each time you can climb 1 or 2 steps. How many distinct ways can you climb to the top?

```javascript
climbStairs(1);  // 1  (only: [1])
climbStairs(2);  // 2  ([1,1] or [2])
climbStairs(3);  // 3  ([1,1,1], [1,2], [2,1])
climbStairs(4);  // 5  ([1,1,1,1],[1,1,2],[1,2,1],[2,1,1],[2,2])
climbStairs(5);  // 8
```

**A.**

```javascript
// ============================================
// APPROACH 1: Recursion — O(2^n) — TOO SLOW
// ============================================

function climbStairsRecursive(n) {
  if (n <= 2) return n;
  return climbStairsRecursive(n - 1) + climbStairsRecursive(n - 2);
}
// Recomputes same subproblems millions of times — never use in interview!

// ============================================
// APPROACH 2: Memoization (Top-Down DP) — O(n) time, O(n) space
// ============================================

function climbStairsMemo(n, memo = {}) {
  if (n <= 2) return n;
  if (memo[n]) return memo[n];
  memo[n] = climbStairsMemo(n - 1, memo) + climbStairsMemo(n - 2, memo);
  return memo[n];
}

// ============================================
// APPROACH 3: Tabulation (Bottom-Up DP) — O(n) time, O(n) space ✅
// ============================================

function climbStairsDP(n) {
  if (n <= 2) return n;
  
  const dp = new Array(n + 1);
  dp[1] = 1;  // 1 way to climb 1 step
  dp[2] = 2;  // 2 ways to climb 2 steps
  
  for (let i = 3; i <= n; i++) {
    dp[i] = dp[i - 1] + dp[i - 2];  // Fibonacci recurrence
  }
  
  return dp[n];
}

// ============================================
// APPROACH 4: Space-Optimized — O(n) time, O(1) space ✅ BEST
// ============================================

function climbStairs(n) {
  if (n <= 2) return n;
  
  let prev2 = 1;  // ways(1)
  let prev1 = 2;  // ways(2)
  
  for (let i = 3; i <= n; i++) {
    const curr = prev1 + prev2;  // ways(i) = ways(i-1) + ways(i-2)
    prev2 = prev1;
    prev1 = curr;
  }
  
  return prev1;
}

// ============================================
// TEST CASES
// ============================================

console.log(climbStairs(1));   // 1
console.log(climbStairs(2));   // 2
console.log(climbStairs(3));   // 3
console.log(climbStairs(4));   // 5
console.log(climbStairs(5));   // 8
console.log(climbStairs(10));  // 89
console.log(climbStairs(45));  // 1836311903
```

```
Recursion:   Time O(2^n) | Space O(n)  ← too slow
Memo:        Time O(n)   | Space O(n)
Tabulation:  Time O(n)   | Space O(n)
Optimized:   Time O(n)   | Space O(1) ← use this
```

## [D031. Coin Change](../../../js-practice/13-dsa-problems/05-dynamic-programming/D031-coin-change.md)

**Q.**

Given an array of coin denominations `coins` and an integer `amount`, return the minimum number of coins needed to make up that amount. Return `-1` if it's not possible.

```javascript
coinChange([1, 5, 6, 9], 11);   // 2  (5+6)
coinChange([1, 2, 5], 11);      // 3  (5+5+1)
coinChange([2], 3);              // -1 (impossible)
coinChange([1], 0);              // 0
```

**A.**

```javascript
// ============================================
// APPROACH 1: Greedy — WRONG! (always take biggest coin)
// ============================================

// [1,5,6,9], amount=11: greedy takes 9 → 2 (9+1+1) — but optimal is 5+6=2 ✅
// [1,3,4], amount=6: greedy takes 4 → 3 (4+1+1) — but optimal is 3+3=2 ❌
// Greedy fails — use DP

// ============================================
// APPROACH 2: DP (Bottom-Up) — O(amount × coins) ✅
// ============================================

function coinChange(coins, amount) {
  // dp[i] = minimum coins to make amount i
  const dp = new Array(amount + 1).fill(Infinity);
  dp[0] = 0;  // base case: 0 coins to make amount 0
  
  for (let i = 1; i <= amount; i++) {
    for (const coin of coins) {
      if (coin <= i) {
        // Use this coin: 1 coin + whatever it takes to make (i - coin)
        dp[i] = Math.min(dp[i], dp[i - coin] + 1);
      }
    }
  }
  
  return dp[amount] === Infinity ? -1 : dp[amount];
}

// ============================================
// TEST CASES
// ============================================

console.log(coinChange([1, 5, 6, 9], 11));  // 2  (5+6)
console.log(coinChange([1, 2, 5], 11));     // 3  (5+5+1)
console.log(coinChange([2], 3));             // -1
console.log(coinChange([1], 0));             // 0
console.log(coinChange([186, 419, 83, 408], 6249));  // 20

// WALKTHROUGH for [1,2,5], amount=5:
// dp = [0, ∞, ∞, ∞, ∞, ∞]
// i=1: coin=1: dp[1]=min(∞,dp[0]+1)=1; coin=2: 2>1 skip; coin=5: 5>1 skip
//      dp[1]=1
// i=2: coin=1: dp[2]=min(∞,dp[1]+1)=2; coin=2: dp[2]=min(2,dp[0]+1)=1
//      dp[2]=1
// i=3: coin=1: dp[3]=2; coin=2: dp[3]=min(2,dp[1]+1)=2
//      dp[3]=2
// i=4: coin=1: dp[4]=3; coin=2: dp[4]=min(3,dp[2]+1)=2
//      dp[4]=2
// i=5: coin=1: dp[5]=3; coin=2: dp[5]=min(3,dp[3]+1)=3; coin=5: dp[5]=min(3,dp[0]+1)=1
//      dp[5]=1 ✅
```

```
Time:  O(amount × len(coins))
Space: O(amount) — dp array
```

## [D301. House Robber](../../../js-practice/13-dsa-problems/05-dynamic-programming/D301-house-robber.md)

**Q.**

Find the maximum sum of nonnegative values with no adjacent picks. Return zero for an empty list.

**A.**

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

Keep the best totals for the two most recent prefixes. At each value, compare skipping it and adding it to the result two positions back.

## [D302. Longest Common Subsequence](../../../js-practice/13-dsa-problems/05-dynamic-programming/D302-longest-common-subsequence.md)

**Q.**

Return the length of a longest common subsequence of two strings. Treat JavaScript string indices as UTF-16 code units.

**A.**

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

For equal symbols extend the diagonal state. For unequal symbols take the larger of dropping one symbol from either prefix.
