# Heaps Q&A

## Important scenario Q&A

**Q. Your top-k heap keeps the smallest candidates. What should be at its root?**

**A.** For the k largest values, keep a min-heap of the retained values so the weakest candidate is cheap to replace. Test equal values and k equal to one.

## [D307. Kth Largest Element](../../../js-practice/13-dsa-problems/08-heaps/D307-kth-largest-element.md)

**Q.**

Return the kth largest value counting duplicates. Reject k outside 1 through the input length.

**A.**

```javascript
import assert from "node:assert/strict";
function kthLargest(values, k) {
  if (!Number.isInteger(k) || k < 1 || k > values.length) {
    throw new RangeError("k out of range");
  }
  const heap = [];
  for (const value of values) {
    if (heap.length < k) {
      heap.push(value);
      let index = heap.length - 1;
      while (index > 0) {
        const parent = Math.floor((index - 1) / 2);
        if (heap[parent] <= heap[index]) break;
        [heap[parent], heap[index]] = [heap[index], heap[parent]];
        index = parent;
      }
    } else if (value > heap[0]) {
      heap[0] = value;
      let index = 0;
      while (2 * index + 1 < heap.length) {
        const left = 2 * index + 1;
        const right = left + 1;
        const child = right < heap.length && heap[right] < heap[left] ? right : left;
        if (heap[index] <= heap[child]) break;
        [heap[index], heap[child]] = [heap[child], heap[index]];
        index = child;
      }
    }
  }
  return heap[0];
}
assert.equal(kthLargest([3, 2, 1, 5, 6, 4], 2), 5);
assert.equal(kthLargest([3, 3, 1], 2), 3);
assert.throws(() => kthLargest([1], 0), RangeError);
```

Keep the k largest values seen in a min-heap, where the root is the smallest among those retained. A better candidate replaces the root and sifts down.
