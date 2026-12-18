# Two Pointers Q&A

## Important scenario Q&A

**Q. A two-pointer sum search fails on unsorted input. What assumption broke?**

**A.** Pointer moves rely on sorted order. Use a map for original indices or sort indexed pairs if ordering and complexity allow it.

## [D007. Three Sum](../../../js-practice/13-dsa-problems/07-two-pointers/D007-three-sum.md)

**Q.**

Given an integer array `nums`, return all unique triplets `[nums[i], nums[j], nums[k]]` such that they sum to 0. No duplicate triplets in the result.

```javascript
threeSum([-1, 0, 1, 2, -1, -4]);  // [[-1,-1,2],[-1,0,1]]
threeSum([0, 1, 1]);               // []
threeSum([0, 0, 0]);               // [[0,0,0]]
```

**A.**

```javascript
// ============================================
// APPROACH 1: Brute Force — O(n³) — too slow
// ============================================

// ============================================
// APPROACH 2: Sort + Two Pointers — O(n²) ✅
// ============================================

function threeSum(nums) {
  const result = [];
  
  // Step 1: Sort the array
  nums.sort((a, b) => a - b);
  
  for (let i = 0; i < nums.length - 2; i++) {
    // Step 2: Skip duplicate 'i' values
    if (i > 0 && nums[i] === nums[i - 1]) continue;
    
    // Step 3: Early exit — smallest possible sum already > 0
    if (nums[i] > 0) break;
    
    let left = i + 1;
    let right = nums.length - 1;
    
    while (left < right) {
      const sum = nums[i] + nums[left] + nums[right];
      
      if (sum === 0) {
        result.push([nums[i], nums[left], nums[right]]);
        
        // Step 4: Skip duplicates for left and right
        while (left < right && nums[left] === nums[left + 1]) left++;
        while (left < right && nums[right] === nums[right - 1]) right--;
        
        left++;
        right--;
      } else if (sum < 0) {
        left++;   // need larger sum
      } else {
        right--;  // need smaller sum
      }
    }
  }
  
  return result;
}

// ============================================
// TEST CASES
// ============================================

console.log(threeSum([-1, 0, 1, 2, -1, -4]));
// [[-1,-1,2],[-1,0,1]]

console.log(threeSum([0, 0, 0]));
// [[0,0,0]]

console.log(threeSum([0, 1, 1]));
// []

console.log(threeSum([-2, 0, 0, 2, 2]));
// [[-2,0,2]]  — duplicates handled

// WALKTHROUGH for [-1,0,1,2,-1,-4]:
// After sort: [-4,-1,-1,0,1,2]
// i=0, nums[i]=-4: left=1,right=5: sum=-4-1+2=-3<0,left++
//                  left=2,right=5: sum=-4-1+2=-3<0,left++
//                  ... no triplet with -4
// i=1, nums[i]=-1: left=2,right=5: sum=-1-1+2=0 → push [-1,-1,2]
//                  skip dup: left=3,right=4: sum=-1+0+1=0 → push [-1,0,1]
// i=2, nums[i]=-1: skip (dup of i=1)
// i=3, nums[i]=0: left=4,right=5: 0+1+2=3>0, right--; no more
// Result: [[-1,-1,2],[-1,0,1]] ✅
```

```
Time:  O(n log n) [sort] + O(n²) [two loops] = O(n²)
Space: O(1) (excluding output)
```

## [D305. Container With Most Water](../../../js-practice/13-dsa-problems/07-two-pointers/D305-container-with-most-water.md)

**Q.**

Find the largest area between two vertical lines. Heights are nonnegative. Return zero if fewer than two exist.

**A.**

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

Area is bounded by the shorter wall. With the same shorter wall and a smaller width, the result cannot improve, so move that wall inward.

## [D306. Two Sum in a Sorted Array](../../../js-practice/13-dsa-problems/07-two-pointers/D306-two-sum-in-a-sorted-array.md)

**Q.**

Find zero-based indices of two distinct entries summing to a target in a sorted array. Return null if absent.

**A.**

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

A low sum rules out the current left entry. A high sum rules out the current right entry.
