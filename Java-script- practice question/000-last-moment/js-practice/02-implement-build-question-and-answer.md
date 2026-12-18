# Implement Build Q&A

## Important scenario Q&A

**Q. Implement a deduplicator that preserves insertion order but allows a record to update. What invariant matters?**

**A.** Use a Map keyed by record ID. Updating an existing key replaces its value without moving its insertion position. Test duplicates, empty input and order.

## [Q051. Reverse a String](../../js-practice/02-implement-build/051-reverse-string.md)

**Q.**

Implement a function `reverseString(str)` that reverses a string. Do NOT use the built-in `reverse()` method for the main solution.

```javascript
reverseString('hello');    // 'olleh'
reverseString('Arjun');   // 'nujrA'
reverseString('a');       // 'a'
reverseString('');        // ''
```

**A.**

```javascript
// ============================================
// SOLUTION 1: Loop (shows algorithm understanding)
// ============================================

function reverseString(str) {
  let result = '';
  
  // Step 1: iterate from last character to first
  for (let i = str.length - 1; i >= 0; i--) {
    result += str[i];  // Step 2: append each char to result
  }
  
  return result;
}

// ============================================
// SOLUTION 2: Reduce (functional approach)
// ============================================

function reverseStringReduce(str) {
  return str.split('').reduce((rev, char) => char + rev, '');
}

// ============================================
// SOLUTION 3: Recursion (shows recursion understanding)
// ============================================

function reverseStringRecursive(str) {
  if (str.length <= 1) return str;         // base case
  return str[str.length - 1] + reverseStringRecursive(str.slice(0, -1));
}

// ============================================
// TEST CASES
// ============================================

console.log(reverseString('hello'));        // Expected: 'olleh'
console.log(reverseString('Arjun'));        // Expected: 'nujrA'
console.log(reverseString('a'));            // Expected: 'a'
console.log(reverseString(''));             // Expected: ''
console.log(reverseString('racecar'));      // Expected: 'racecar' (palindrome)
console.log(reverseString('12345'));        // Expected: '54321'
console.log(reverseString('Hello World')); // Expected: 'dlroW olleH'
```

Loop from `str.length - 1` to `0`, concatenating each char. Reduce builds reverse by prepending each char (`char + rev`). Both are O(n) time, O(n) space (new string).
हिंदी: End से start तक iterate करके new string बनाते हैं — O(n) time, O(n) space।

## [Q052. Reverse Words in Sentence](../../js-practice/02-implement-build/052-reverse-words.md)

**Q.**

Write `reverseWords(sentence)` that reverses the ORDER of words in a sentence (not the letters inside each word). Extra spaces should be ignored.

```javascript
reverseWords('I love JavaScript'); // 'JavaScript love I'
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: trim + split on any whitespace run
// Step 2: reverse the words array
// Step 3: join with single space

function reverseWords(sentence) {
  const words = sentence.trim().split(/\s+/); // split on one-or-more spaces
  return words.reverse().join(' ');           // reverse order and join back
}

// ============================================
// TEST CASES
// ============================================

console.log(reverseWords('I love JavaScript'));   // Expected: JavaScript love I
console.log(reverseWords('  hello   world  '));   // Expected: world hello
console.log(reverseWords('single'));              // Expected: single
console.log(reverseWords(''));                    // Expected: (empty line)
```

`/\s+/` treats many spaces as one separator, and `trim()` removes edge spaces so no empty words appear. `reverse()` flips word order and `join(' ')` rebuilds the string.
हिंदी: regex से extra spaces हटते हैं, reverse() शब्दों का क्रम पलटता है।

## [Q053. Check Palindrome](../../js-practice/02-implement-build/053-check-palindrome.md)

**Q.**

Write `isPalindrome(str)` that returns `true` if the string reads the same forwards and backwards. Ignore case, spaces and punctuation.

```javascript
isPalindrome('A man, a plan, a canal: Panama'); // true
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: normalize (lowercase + remove non-alphanumeric)
// Step 2: use two pointers from both ends
// Step 3: any mismatch -> false, else true

function isPalindrome(str) {
  const clean = str.toLowerCase().replace(/[^a-z0-9]/g, ''); // keep letters/digits only
  let left = 0;                       // start pointer
  let right = clean.length - 1;       // end pointer
  while (left < right) {              // until pointers meet
    if (clean[left] !== clean[right]) return false; // mismatch found
    left++;                           // move left forward
    right--;                          // move right backward
  }
  return true;                        // all matched
}

// ============================================
// TEST CASES
// ============================================

console.log(isPalindrome('racecar'));                       // Expected: true
console.log(isPalindrome('A man, a plan, a canal: Panama')); // Expected: true
console.log(isPalindrome('hello'));                         // Expected: false
console.log(isPalindrome(''));                              // Expected: true
```

After cleaning, a palindrome's first and last characters must match, then the second and second-last, and so on. Two pointers check this in O(n) time with no extra reversed string.
हिंदी: दोनों सिरों से अक्षर मिलाते चलो, एक भी अलग मिला तो palindrome नहीं।

## [Q054. Count Vowels in String](../../js-practice/02-implement-build/054-count-vowels.md)

**Q.**

Write `countVowels(str)` that returns how many vowels (a, e, i, o, u) are in a string. Case-insensitive.

```javascript
countVowels('Hello World'); // 3
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: create a Set of vowels for O(1) lookup
// Step 2: loop over lowercase characters
// Step 3: increment counter when char is a vowel

function countVowels(str) {
  const vowels = new Set(['a', 'e', 'i', 'o', 'u']); // fast lookup
  let count = 0;                         // vowel counter
  for (const ch of str.toLowerCase()) {  // iterate each character
    if (vowels.has(ch)) count++;         // vowel found -> increment
  }
  return count;                          // total vowels
}

// ============================================
// TEST CASES
// ============================================

console.log(countVowels('Hello World')); // Expected: 3
console.log(countVowels('AEIOU'));       // Expected: 5
console.log(countVowels('rhythm'));      // Expected: 0
console.log(countVowels(''));            // Expected: 0
```

Lowercasing makes the check case-insensitive, and the Set gives constant-time lookup per character. Total work is O(n).
हिंदी: lowercase करने से capital भी गिने जाते हैं, Set से check तेज़ होता है।

## [Q055. Remove Duplicates from Array](../../js-practice/02-implement-build/055-remove-duplicates.md)

**Q.**

Write `removeDuplicates(arr)` that returns a new array with duplicates removed, keeping the first occurrence and original order.

```javascript
removeDuplicates([1, 2, 2, 3, 1]); // [1, 2, 3]
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: create a Set from the array (drops duplicates)
// Step 2: spread the Set back into an array
// Step 3: original order is preserved (Set keeps insertion order)

function removeDuplicates(arr) {
  return [...new Set(arr)]; // unique values in insertion order
}

// ============================================
// TEST CASES
// ============================================

console.log(removeDuplicates([1, 2, 2, 3, 1]));      // Expected: [ 1, 2, 3 ]
console.log(removeDuplicates(['a', 'b', 'a']));      // Expected: [ 'a', 'b' ]
console.log(removeDuplicates([]));                   // Expected: []
console.log(removeDuplicates([NaN, NaN, 0, -0]));    // Expected: [ NaN, 0 ]
```

Set uses SameValueZero equality, so each value is stored once, and iteration follows insertion order. Time is O(n).
हिंदी: Set हर value एक ही बार रखता है और क्रम वही रहता है जिस क्रम में डाली गई।

## [Q056. Find Max in Array](../../js-practice/02-implement-build/056-find-max.md)

**Q.**

Write `findMax(arr)` that returns the largest number in an array without using `Math.max`. Return `undefined` for an empty array.

```javascript
findMax([3, 9, 2, 7]); // 9
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: handle empty array
// Step 2: start with the first element as max
// Step 3: scan the rest and update max

function findMax(arr) {
  if (arr.length === 0) return undefined; // nothing to compare
  let max = arr[0];                       // assume first is max
  for (let i = 1; i < arr.length; i++) {  // check remaining items
    if (arr[i] > max) max = arr[i];       // bigger found -> update
  }
  return max;                             // largest value
}

// ============================================
// TEST CASES
// ============================================

console.log(findMax([3, 9, 2, 7]));    // Expected: 9
console.log(findMax([-5, -1, -9]));    // Expected: -1
console.log(findMax([42]));            // Expected: 42
console.log(findMax([]));              // Expected: undefined
```

Every element is compared once against the best seen so far, so the final value is the largest. Starting from `arr[0]` (not 0) keeps negative arrays correct.
हिंदी: हर element को अब तक के सबसे बड़े से compare किया जाता है, इसलिए आखिर में सबसे बड़ा बचता है।

## [Q057. Find Min in Array](../../js-practice/02-implement-build/057-find-min.md)

**Q.**

Write `findMin(arr)` that returns the smallest number in an array without using `Math.min`. Return `undefined` for an empty array.

```javascript
findMin([3, 9, 2, 7]); // 2
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: handle empty array
// Step 2: start with first element as min
// Step 3: scan the rest and update min

function findMin(arr) {
  if (arr.length === 0) return undefined; // nothing to compare
  let min = arr[0];                       // assume first is min
  for (let i = 1; i < arr.length; i++) {  // check remaining items
    if (arr[i] < min) min = arr[i];       // smaller found -> update
  }
  return min;                             // smallest value
}

// ============================================
// TEST CASES
// ============================================

console.log(findMin([3, 9, 2, 7]));   // Expected: 2
console.log(findMin([-5, -1, -9]));   // Expected: -9
console.log(findMin([8]));            // Expected: 8
console.log(findMin([]));             // Expected: undefined
```

Each element is compared once with the smallest so far, giving O(n) time and O(1) space. Starting from `arr[0]` avoids wrong results for large positive numbers.
हिंदी: हर element को अब तक के सबसे छोटे से compare करते हैं, आखिर में सबसे छोटा मिलता है।

## [Q058. Flatten Nested Array](../../js-practice/02-implement-build/058-flatten-array.md)

**Q.**

Implement a `flatten(arr)` function that flattens a nested array one level deep. Also implement `flattenDeep(arr)` that flattens to any depth.

```javascript
flatten([1, [2, 3], [4, [5, 6]]]);
// Expected: [1, 2, 3, 4, [5, 6]]  — one level

flattenDeep([1, [2, [3, [4, [5]]]]]);
// Expected: [1, 2, 3, 4, 5]  — all levels
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// 1 level flatten:
function flatten(arr) {
  return arr.reduce((acc, item) => {
    if (Array.isArray(item)) {
      return acc.concat(item);  // spread one level
    }
    return acc.concat(item);    // same as [...acc, item]
  }, []);
}
// Shorter: const flatten = arr => [].concat(...arr);

// Deep flatten (all levels — recursive):
function flattenDeep(arr) {
  return arr.reduce((acc, item) => {
    if (Array.isArray(item)) {
      return acc.concat(flattenDeep(item));  // recurse into nested arrays
    }
    return acc.concat(item);
  }, []);
}

// Flatten with depth control:
function flattenDepth(arr, depth = 1) {
  if (depth === 0) return arr;
  return arr.reduce((acc, item) => {
    if (Array.isArray(item)) {
      return acc.concat(flattenDepth(item, depth - 1));  // reduce depth
    }
    return acc.concat(item);
  }, []);
}

// ============================================
// TEST CASES
// ============================================

console.log(flatten([1, [2, 3], [4, [5, 6]]]));
// Expected: [1, 2, 3, 4, [5, 6]]

console.log(flattenDeep([1, [2, [3, [4, [5]]]]]));
// Expected: [1, 2, 3, 4, 5]

console.log(flattenDepth([1, [2, [3, [4]]]], 2));
// Expected: [1, 2, 3, [4]]  — 2 levels deep

// Native alternatives:
console.log([1, [2, 3], [4, [5, 6]]].flat());          // [1, 2, 3, 4, [5, 6]]
console.log([1, [2, [3, [4]]]].flat(Infinity));          // [1, 2, 3, 4]
console.log([1, [2, [3, [4]]]].flat(2));                 // [1, 2, 3, [4]]
```

`reduce` accumulates each element — if it's an array, spread it in (one level). For deep flatten, recursively call on nested arrays until no more nesting. `Array.isArray()` is the check.
हिंदी: हर element check करो — array है तो spread करो; deep flatten में nested arrays पर recurse करो।

## [Q059. Deep Flatten Array](../../js-practice/02-implement-build/059-deep-flatten-array.md)

**Q.**

Write `deepFlatten(arr)` that flattens an array of ANY nesting depth into a single-level array, without using `flat(Infinity)`.

```javascript
deepFlatten([1, [2, [3, [4]]]]); // [1, 2, 3, 4]
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: loop through each item
// Step 2: if item is array -> recurse and spread result
// Step 3: else push item into result

function deepFlatten(arr) {
  const result = [];                          // output array
  for (const item of arr) {                   // visit each element
    if (Array.isArray(item)) {                // nested array?
      result.push(...deepFlatten(item));      // flatten it recursively
    } else {
      result.push(item);                      // plain value
    }
  }
  return result;                              // flat array
}

// ============================================
// TEST CASES
// ============================================

console.log(deepFlatten([1, [2, [3, [4]]]]));   // Expected: [ 1, 2, 3, 4 ]
console.log(deepFlatten([[], [1, [], [2]]]));   // Expected: [ 1, 2 ]
console.log(deepFlatten([1, 2, 3]));            // Expected: [ 1, 2, 3 ]
console.log(deepFlatten([]));                   // Expected: []
```

Each nested array is solved by the same function, so depth does not matter. The base case is a non-array value, which is pushed directly.
हिंदी: recursion हर गहराई के array को खुद संभाल लेता है, इसलिए depth की चिंता नहीं।

## [Q060. Chunk Array into Groups](../../js-practice/02-implement-build/060-chunk-array.md)

**Q.**

Write `chunk(arr, size)` that splits an array into smaller arrays of length `size`. The last chunk may be shorter.

```javascript
chunk([1, 2, 3, 4, 5], 2); // [[1, 2], [3, 4], [5]]
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: validate size
// Step 2: loop with index jumping by size
// Step 3: push slice(i, i + size) into result

function chunk(arr, size) {
  if (size <= 0) throw new Error('size must be > 0'); // guard invalid size
  const result = [];                          // list of chunks
  for (let i = 0; i < arr.length; i += size) { // jump by size
    result.push(arr.slice(i, i + size));      // take one chunk
  }
  return result;                              // all chunks
}

// ============================================
// TEST CASES
// ============================================

console.log(chunk([1, 2, 3, 4, 5], 2));   // Expected: [ [ 1, 2 ], [ 3, 4 ], [ 5 ] ]
console.log(chunk([1, 2, 3, 4], 4));      // Expected: [ [ 1, 2, 3, 4 ] ]
console.log(chunk([1, 2, 3], 5));         // Expected: [ [ 1, 2, 3 ] ]
console.log(chunk([], 3));                // Expected: []
```

`slice` never goes past the array end, so the last chunk is automatically shorter. The loop runs `ceil(n / size)` times.
हिंदी: slice array के अंत से आगे नहीं जाता, इसलिए आखिरी chunk अपने आप छोटा बनता है।

## [Q061. Zip Two Arrays Together](../../js-practice/02-implement-build/061-zip-arrays.md)

**Q.**

Write `zip(a, b)` that pairs elements at the same index from two arrays. Stop at the shorter array.

```javascript
zip([1, 2, 3], ['a', 'b', 'c']); // [[1,'a'], [2,'b'], [3,'c']]
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: find shorter length
// Step 2: loop that many times
// Step 3: push [a[i], b[i]] pair

function zip(a, b) {
  const len = Math.min(a.length, b.length); // stop at shorter array
  const result = [];                        // output pairs
  for (let i = 0; i < len; i++) {           // each index
    result.push([a[i], b[i]]);              // pair same-index items
  }
  return result;                            // zipped array
}

// ============================================
// TEST CASES
// ============================================

console.log(zip([1, 2, 3], ['a', 'b', 'c'])); // Expected: [ [ 1, 'a' ], [ 2, 'b' ], [ 3, 'c' ] ]
console.log(zip([1, 2], ['a', 'b', 'c']));    // Expected: [ [ 1, 'a' ], [ 2, 'b' ] ]
console.log(zip([], [1]));                    // Expected: []
// Bonus: build object from keys + values
console.log(Object.fromEntries(zip(['x', 'y'], [10, 20]))); // Expected: { x: 10, y: 20 }
```

Using `Math.min` prevents reading past the shorter array. Each pair keeps the original order, and pairs can feed `Object.fromEntries`.
हिंदी: Math.min से हम छोटे array के आगे नहीं जाते, इसलिए undefined जोड़े नहीं बनते।

## [Q062. Find Intersection of Arrays](../../js-practice/02-implement-build/062-array-intersection.md)

**Q.**

Write `intersection(a, b)` that returns the unique values present in BOTH arrays.

```javascript
intersection([1, 2, 3, 4], [3, 4, 5]); // [3, 4]
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: build a Set from array b (fast lookup)
// Step 2: filter array a by membership in the Set
// Step 3: wrap in Set to drop duplicates

function intersection(a, b) {
  const setB = new Set(b);                     // O(1) lookup structure
  const common = a.filter((x) => setB.has(x)); // keep items also in b
  return [...new Set(common)];                 // remove duplicates
}

// ============================================
// TEST CASES
// ============================================

console.log(intersection([1, 2, 3, 4], [3, 4, 5]));  // Expected: [ 3, 4 ]
console.log(intersection([1, 1, 2], [1, 1, 3]));     // Expected: [ 1 ]
console.log(intersection([1, 2], [3, 4]));           // Expected: []
console.log(intersection([], [1]));                  // Expected: []
```

Set lookup is O(1), so the whole thing is O(n + m) instead of O(n * m). The final Set removes repeated matches.
हिंदी: Set lookup तेज़ होता है, इसलिए पूरा काम n+m steps में हो जाता है।

## [Q063. Find Difference of Arrays](../../js-practice/02-implement-build/063-array-difference.md)

**Q.**

Write `difference(a, b)` that returns items in `a` that are NOT in `b`. Also write `symmetricDifference(a, b)` returning items in only one of them.

```javascript
difference([1, 2, 3, 4], [3, 4, 5]); // [1, 2]
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: build a Set from b
// Step 2: filter a for items NOT in the Set
// Step 3: symmetric = diff(a,b) + diff(b,a)

function difference(a, b) {
  const setB = new Set(b);                      // fast lookup
  return a.filter((x) => !setB.has(x));         // keep items missing from b
}

function symmetricDifference(a, b) {
  return [...difference(a, b), ...difference(b, a)]; // items unique to each side
}

// ============================================
// TEST CASES
// ============================================

console.log(difference([1, 2, 3, 4], [3, 4, 5]));          // Expected: [ 1, 2 ]
console.log(difference([1, 2], [1, 2]));                   // Expected: []
console.log(difference([5, 6], []));                       // Expected: [ 5, 6 ]
console.log(symmetricDifference([1, 2, 3], [2, 3, 4]));    // Expected: [ 1, 4 ]
```

`filter` with a negated Set check removes everything found in `b` in O(n + m). Symmetric difference just applies it in both directions.
हिंदी: filter में उल्टी शर्त लगाने से b वाली values हट जाती हैं।

## [Q064. Group Array by Property](../../js-practice/02-implement-build/064-group-by-property.md)

**Q.**

Write `groupBy(arr, key)` that groups an array of objects by the value of a property (or a callback), returning an object of arrays.

```javascript
groupBy([{ n: 'A', t: 'x' }, { n: 'B', t: 'y' }, { n: 'C', t: 'x' }], 't');
// { x: [A, C], y: [B] }
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: accept a key name or a function
// Step 2: reduce into an accumulator object
// Step 3: create group if missing and push item

function groupBy(arr, keyOrFn) {
  const getKey = typeof keyOrFn === 'function' ? keyOrFn : (item) => item[keyOrFn]; // resolve key getter
  return arr.reduce((acc, item) => {
    const k = getKey(item);          // group name for this item
    if (!acc[k]) acc[k] = [];        // create group on first use
    acc[k].push(item);               // add item to its group
    return acc;                      // pass accumulator on
  }, {});
}

// ============================================
// TEST CASES
// ============================================

const people = [
  { name: 'Ann', city: 'Delhi' },
  { name: 'Bob', city: 'Pune' },
  { name: 'Cat', city: 'Delhi' },
];
console.log(groupBy(people, 'city'));
// Expected: { Delhi: [ { name: 'Ann', city: 'Delhi' }, { name: 'Cat', city: 'Delhi' } ], Pune: [ { name: 'Bob', city: 'Pune' } ] }
console.log(groupBy([1.2, 1.8, 2.1], Math.floor));
// Expected: { '1': [ 1.2, 1.8 ], '2': [ 2.1 ] }
console.log(groupBy([], 'x'));
// Expected: {}
```

The accumulator object maps each key to an array, built in one pass (O(n)). Accepting a function makes it work for computed groups too.
हिंदी: एक ही loop में हर item अपनी key वाले array में चला जाता है।

## [Q065. Sort Array of Objects](../../js-practice/02-implement-build/065-sort-array-of-objects.md)

**Q.**

Write `sortBy(arr, key, order)` that sorts an array of objects by a property, ascending or descending, WITHOUT mutating the original. Support both numbers and strings.

```javascript
sortBy([{ age: 30 }, { age: 20 }], 'age'); // [{ age: 20 }, { age: 30 }]
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: copy array so original is safe
// Step 2: compare values of the key (works for numbers + strings)
// Step 3: flip sign for descending

function sortBy(arr, key, order = 'asc') {
  const dir = order === 'desc' ? -1 : 1;     // direction multiplier
  return [...arr].sort((a, b) => {           // sort a copy
    if (a[key] < b[key]) return -1 * dir;    // a comes first
    if (a[key] > b[key]) return 1 * dir;     // b comes first
    return 0;                                // equal -> keep order (stable)
  });
}

// ============================================
// TEST CASES
// ============================================

const users = [
  { name: 'Cara', age: 30 },
  { name: 'Ann', age: 25 },
  { name: 'Bob', age: 35 },
];
console.log(sortBy(users, 'age').map((u) => u.name));          // Expected: [ 'Ann', 'Cara', 'Bob' ]
console.log(sortBy(users, 'age', 'desc').map((u) => u.name));  // Expected: [ 'Bob', 'Cara', 'Ann' ]
console.log(sortBy(users, 'name').map((u) => u.name));         // Expected: [ 'Ann', 'Bob', 'Cara' ]
console.log(users[0].name);                                    // Expected: Cara (original unchanged)
```

The comparator returns -1/0/1 so `sort` knows the order, and `<`/`>` work for both numbers and strings. Spreading first keeps the original array untouched.
हिंदी: comparator -1/0/1 लौटाता है और copy पर sort होने से original सुरक्षित रहता है।

## [Q066. Count Occurrences in Array](../../js-practice/02-implement-build/066-count-occurrences.md)

**Q.**

Write `countOccurrences(arr)` that returns an object with how many times each value appears.

```javascript
countOccurrences(['a', 'b', 'a']); // { a: 2, b: 1 }
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: start with empty frequency object
// Step 2: for each item read current count (default 0)
// Step 3: add 1 and store

function countOccurrences(arr) {
  const freq = {};                       // value -> count
  for (const item of arr) {              // visit every element
    freq[item] = (freq[item] || 0) + 1;  // increment count
  }
  return freq;                           // frequency map
}

// ============================================
// TEST CASES
// ============================================

console.log(countOccurrences(['a', 'b', 'a']));       // Expected: { a: 2, b: 1 }
console.log(countOccurrences([1, 2, 2, 3, 3, 3]));    // Expected: { '1': 1, '2': 2, '3': 3 }
console.log(countOccurrences([]));                    // Expected: {}
console.log(countOccurrences('hello'.split('')));     // Expected: { h: 1, e: 1, l: 2, o: 1 }
```

`freq[item] || 0` handles the first sighting, then `+ 1` counts it. One pass gives O(n) time.
हिंदी: पहली बार दिखने पर count 0 मानकर +1 होता है, एक ही loop में काम पूरा।

## [Q067. Find Duplicates in Array](../../js-practice/02-implement-build/067-find-duplicates.md)

**Q.**

Write `findDuplicates(arr)` that returns the values that appear more than once (each reported once).

```javascript
findDuplicates([1, 2, 2, 3, 3, 3]); // [2, 3]
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: seen Set + dupes Set
// Step 2: if item already seen -> it is a duplicate
// Step 3: return dupes as array

function findDuplicates(arr) {
  const seen = new Set();                 // values met so far
  const dupes = new Set();                // values met more than once
  for (const item of arr) {               // scan array
    if (seen.has(item)) dupes.add(item);  // seen before -> duplicate
    else seen.add(item);                  // first time -> remember
  }
  return [...dupes];                      // unique duplicates
}

// ============================================
// TEST CASES
// ============================================

console.log(findDuplicates([1, 2, 2, 3, 3, 3]));  // Expected: [ 2, 3 ]
console.log(findDuplicates(['a', 'b', 'a']));     // Expected: [ 'a' ]
console.log(findDuplicates([1, 2, 3]));           // Expected: []
console.log(findDuplicates([]));                  // Expected: []
```

The first sighting goes to `seen`, any later sighting goes to `dupes`. Using a Set for `dupes` avoids reporting a value three times. Time is O(n).
हिंदी: पहली बार seen में, दोबारा दिखे तो dupes में — Set होने से repeat नहीं होता।

## [Q068. Remove Falsy Values](../../js-practice/02-implement-build/068-remove-falsy-values.md)

**Q.**

Write `compact(arr)` that removes all falsy values (`false`, `0`, `''`, `null`, `undefined`, `NaN`) from an array.

```javascript
compact([0, 1, false, 2, '', 3, null]); // [1, 2, 3]
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: call filter on the array
// Step 2: use Boolean as the predicate
// Step 3: truthy items stay, falsy items drop

function compact(arr) {
  return arr.filter(Boolean); // Boolean(item) === true keeps the item
}

// ============================================
// TEST CASES
// ============================================

console.log(compact([0, 1, false, 2, '', 3, null]));        // Expected: [ 1, 2, 3 ]
console.log(compact([NaN, undefined, 'a', [], {}]));        // Expected: [ 'a', [], {} ]
console.log(compact([0, '', null]));                        // Expected: []
console.log(compact([]));                                   // Expected: []
```

`filter` passes each item to `Boolean`, which converts it to true/false using JS truthiness rules. Empty arrays and objects are truthy, so they stay.
हिंदी: Boolean हर value को true/false में बदलता है और filter false वाली हटा देता है।

## [Q069. Get Unique Values](../../js-practice/02-implement-build/069-get-unique-values.md)

**Q.**

Write `uniqueBy(arr, keyFn)` that returns unique items based on a key (e.g. unique objects by `id`), keeping the first occurrence. It should also work for primitives with no key function.

```javascript
uniqueBy([{ id: 1 }, { id: 2 }, { id: 1 }], (o) => o.id); // [{ id: 1 }, { id: 2 }]
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: default keyFn is identity (works for primitives)
// Step 2: keep a Set of keys already used
// Step 3: filter items whose key is new

function uniqueBy(arr, keyFn = (x) => x) {
  const seen = new Set();               // keys already kept
  return arr.filter((item) => {
    const key = keyFn(item);            // compute identity key
    if (seen.has(key)) return false;    // duplicate -> drop
    seen.add(key);                      // first time -> remember
    return true;                        // keep this item
  });
}

// ============================================
// TEST CASES
// ============================================

console.log(uniqueBy([1, 2, 2, 3, 1]));                                // Expected: [ 1, 2, 3 ]
console.log(uniqueBy([{ id: 1 }, { id: 2 }, { id: 1 }], (o) => o.id)); // Expected: [ { id: 1 }, { id: 2 } ]
console.log(uniqueBy(['a', 'A', 'b'], (s) => s.toLowerCase()));        // Expected: [ 'a', 'b' ]
console.log(uniqueBy([]));                                             // Expected: []
```

The key function defines what "same" means, and the Set remembers keys in O(1). The first occurrence wins because later ones find the key already present.
हिंदी: key function तय करता है कि "same" क्या है, और Set दोहराव पकड़ लेता है।

## [Q070. Array Rotation](../../js-practice/02-implement-build/070-array-rotation.md)

**Q.**

Write `rotate(arr, k)` that rotates an array to the RIGHT by `k` steps and returns a new array. `k` can be larger than the length or negative (left rotation).

```javascript
rotate([1, 2, 3, 4, 5], 2); // [4, 5, 1, 2, 3]
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: handle empty array
// Step 2: normalize k (works for k > length and negatives)
// Step 3: last k items + the rest

function rotate(arr, k) {
  const n = arr.length;                     // array length
  if (n === 0) return [];                   // nothing to rotate
  const steps = ((k % n) + n) % n;          // normalize to 0..n-1
  if (steps === 0) return [...arr];         // no change needed
  return [...arr.slice(-steps), ...arr.slice(0, n - steps)]; // tail first, then head
}

// ============================================
// TEST CASES
// ============================================

console.log(rotate([1, 2, 3, 4, 5], 2));    // Expected: [ 4, 5, 1, 2, 3 ]
console.log(rotate([1, 2, 3, 4, 5], 7));    // Expected: [ 4, 5, 1, 2, 3 ]
console.log(rotate([1, 2, 3, 4, 5], -1));   // Expected: [ 2, 3, 4, 5, 1 ]
console.log(rotate([], 3));                 // Expected: []
```

Rotating by n returns the same array, so `k % n` removes useless full turns; the double-modulo fixes negative k. Slices then rebuild the array in the new order.
हिंदी: पूरा चक्कर बेकार होता है, इसलिए k % n लेते हैं और slice से नया क्रम बनाते हैं।

## [Q071. Deep Clone Object](../../js-practice/02-implement-build/071-deep-clone-object.md)

**Q.**

Write `deepClone(value)` that creates a fully independent copy of nested objects/arrays (also Date and circular references).

```javascript
const copy = deepClone(original);
copy.a.b = 99; // original.a.b stays unchanged
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: primitives are returned as-is
// Step 2: handle Date and already-visited objects
// Step 3: create empty array/object and copy keys recursively

function deepClone(value, seen = new WeakMap()) {
  if (value === null || typeof value !== 'object') return value; // primitive or function
  if (value instanceof Date) return new Date(value);             // copy Date
  if (seen.has(value)) return seen.get(value);                   // circular ref -> reuse clone
  const copy = Array.isArray(value) ? [] : {};                   // empty container
  seen.set(value, copy);                                         // register before recursing
  for (const key of Object.keys(value)) {                        // own enumerable keys
    copy[key] = deepClone(value[key], seen);                     // clone each child
  }
  return copy;                                                   // finished clone
}

// ============================================
// TEST CASES
// ============================================

const original = { a: { b: 1 }, list: [1, { c: 2 }], d: new Date(0) };
const copy = deepClone(original);
copy.a.b = 99;                                // change clone only
copy.list[1].c = 77;                          // change nested array item
console.log(original.a.b, original.list[1].c); // Expected: 1 2
console.log(copy.a.b, copy.list[1].c);         // Expected: 99 77
console.log(copy.d instanceof Date);           // Expected: true

const circ = { name: 'x' };
circ.self = circ;                              // circular reference
const circCopy = deepClone(circ);
console.log(circCopy.self === circCopy);       // Expected: true
```

Every object level gets a brand-new container so no references are shared. The WeakMap maps original to clone, stopping infinite recursion on cycles.
हिंदी: हर level पर नया container बनता है, इसलिए कोई reference साझा नहीं रहता।

## [Q072. Merge Two Objects](../../js-practice/02-implement-build/072-merge-two-objects.md)

**Q.**

Write `deepMerge(a, b)` that merges two objects recursively. Values in `b` win; nested plain objects are merged, not replaced. Do not mutate inputs.

```javascript
deepMerge({ a: 1, n: { x: 1 } }, { b: 2, n: { y: 2 } }); // { a: 1, n: { x: 1, y: 2 }, b: 2 }
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: helper to detect plain objects
// Step 2: start from a copy of a
// Step 3: for each key in b, merge recursively if both are plain objects, else overwrite

const isPlain = (v) => v !== null && typeof v === 'object' && !Array.isArray(v); // plain object check

function deepMerge(a, b) {
  const result = { ...a };                              // copy so a is not mutated
  for (const key of Object.keys(b)) {                   // each key from b
    if (isPlain(a[key]) && isPlain(b[key])) {           // both nested objects?
      result[key] = deepMerge(a[key], b[key]);          // merge them deeply
    } else {
      result[key] = b[key];                             // b wins
    }
  }
  return result;                                        // merged object
}

// ============================================
// TEST CASES
// ============================================

console.log(deepMerge({ a: 1, n: { x: 1 } }, { b: 2, n: { y: 2 } })); // Expected: { a: 1, n: { x: 1, y: 2 }, b: 2 }
console.log(deepMerge({ a: 1 }, { a: 2 }));                           // Expected: { a: 2 }
console.log(deepMerge({ list: [1] }, { list: [2] }));                 // Expected: { list: [ 2 ] }
const base = { n: { x: 1 } };
deepMerge(base, { n: { x: 9 } });
console.log(base.n.x);                                                // Expected: 1 (unchanged)
```

Only when both values are plain objects do we recurse; otherwise the later value overwrites. Starting from `{ ...a }` keeps the input safe.
हिंदी: दोनों तरफ object हों तभी recursion होता है, वरना b की value जीतती है।

## [Q073. Flatten Nested Object](../../js-practice/02-implement-build/073-flatten-nested-object.md)

**Q.**

Write `flattenObject(obj)` that converts a nested object into a single-level object with dot-separated keys.

```javascript
flattenObject({ a: 1, b: { c: 2, d: { e: 3 } } }); // { a: 1, 'b.c': 2, 'b.d.e': 3 }
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: walk each key with the current prefix
// Step 2: if value is a plain object -> recurse with longer prefix
// Step 3: else store value under the full path key

function flattenObject(obj, prefix = '', result = {}) {
  for (const key of Object.keys(obj)) {                    // each own key
    const path = prefix ? `${prefix}.${key}` : key;        // build dotted path
    const val = obj[key];                                  // current value
    if (val !== null && typeof val === 'object' && !Array.isArray(val)) {
      flattenObject(val, path, result);                    // go deeper
    } else {
      result[path] = val;                                  // leaf -> store
    }
  }
  return result;                                           // flat object
}

// ============================================
// TEST CASES
// ============================================

console.log(flattenObject({ a: 1, b: { c: 2, d: { e: 3 } } })); // Expected: { a: 1, 'b.c': 2, 'b.d.e': 3 }
console.log(flattenObject({ x: [1, 2], y: null }));             // Expected: { x: [ 1, 2 ], y: null }
console.log(flattenObject({}));                                 // Expected: {}
console.log(flattenObject({ a: { b: { c: { d: 1 } } } }));      // Expected: { 'a.b.c.d': 1 }
```

The prefix grows with each level so every leaf gets a unique path key. A shared `result` object collects all leaves in one traversal.
हिंदी: हर level पर prefix बढ़ता है, इसलिए हर leaf का unique पूरा path बन जाता है।

## [Q074. Get Value by Path String](../../js-practice/02-implement-build/074-get-value-by-path.md)

**Q.**

Write `get(obj, path, defaultValue)` that reads a nested value using a path like `'a.b[0].c'`. Return `defaultValue` if any part is missing (like lodash `_.get`).

```javascript
get({ a: { b: [{ c: 5 }] } }, 'a.b[0].c'); // 5
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: turn 'a.b[0].c' into ['a','b','0','c']
// Step 2: walk keys with a loop
// Step 3: return default if value missing

function get(obj, path, defaultValue) {
  const keys = path.replace(/\[(\w+)\]/g, '.$1').split('.').filter(Boolean); // normalize brackets then split
  let current = obj;                                   // start at root
  for (const key of keys) {                            // each path segment
    if (current === null || current === undefined) return defaultValue; // can't go deeper
    current = current[key];                            // step into key
  }
  return current === undefined ? defaultValue : current; // fallback if missing
}

// ============================================
// TEST CASES
// ============================================

const data = { a: { b: [{ c: 5 }], z: 0 } };
console.log(get(data, 'a.b[0].c'));        // Expected: 5
console.log(get(data, 'a.z', 'none'));     // Expected: 0
console.log(get(data, 'a.x.y', 'none'));   // Expected: none
console.log(get(data, 'a.b[3].c', null));  // Expected: null
```

Replacing `[0]` with `.0` lets one `split('.')` handle objects and arrays. Checking for null/undefined before each step prevents "cannot read property of undefined" errors.
हिंदी: [0] को .0 बनाकर एक ही split चलता है, और हर step पर null check से crash नहीं होता।

## [Q075. Omit Keys from Object](../../js-practice/02-implement-build/075-omit-keys-from-object.md)

**Q.**

Write `omit(obj, keys)` that returns a new object without the listed keys. The original object must not change.

```javascript
omit({ a: 1, b: 2, c: 3 }, ['b', 'c']); // { a: 1 }
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: put keys to omit in a Set
// Step 2: filter entries whose key is not in the Set
// Step 3: rebuild object with Object.fromEntries

function omit(obj, keys) {
  const skip = new Set(keys);                        // fast lookup of keys to remove
  return Object.fromEntries(
    Object.entries(obj).filter(([k]) => !skip.has(k)) // keep entries not in skip list
  );
}

// ============================================
// TEST CASES
// ============================================

const user = { id: 1, name: 'Ann', password: 'secret' };
console.log(omit(user, ['password']));        // Expected: { id: 1, name: 'Ann' }
console.log(omit(user, ['id', 'name']));      // Expected: { password: 'secret' }
console.log(omit(user, ['missing']));         // Expected: { id: 1, name: 'Ann', password: 'secret' }
console.log(user.password);                   // Expected: secret (original unchanged)
```

`entries` → `filter` → `fromEntries` is a clean copy pipeline, so the original stays intact. Unknown keys are simply ignored.
हिंदी: entries से filter करके नया object बनता है, इसलिए original नहीं बदलता।

## [Q076. Pick Keys From Object](../../js-practice/02-implement-build/076-pick-keys-from-object.md)

**Q.**

Implement `pick(obj, keys)` that returns a NEW object containing only the listed keys.
Keys that don't exist in `obj` should be ignored. Original object must not change.

```javascript
pick({ a: 1, b: 2, c: 3 }, ['a', 'c']); // { a: 1, c: 3 }
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: accept object and array of keys to keep
// Step 2: create an empty result object
// Step 3: copy a key only if it exists as OWN property
// Step 4: return the new object

function pick(obj, keys) {
  const result = {};                                   // new object to hold picked keys
  for (const key of keys) {                            // go through every wanted key
    if (Object.prototype.hasOwnProperty.call(obj, key)) { // check key exists on obj itself
      result[key] = obj[key];                          // copy the value
    }
  }
  return result;                                       // return the picked object
}

// ============================================
// TEST CASES
// ============================================

const user = { id: 1, name: 'Aditya', age: 25, role: 'dev' }; // sample data

console.log(pick(user, ['name', 'age']));  // Expected: { name: 'Aditya', age: 25 }
console.log(pick(user, ['name', 'xyz']));  // Expected: { name: 'Aditya' }
console.log(pick(user, []));               // Expected: {}
console.log(user.id);                      // Expected: 1  (original untouched)
```

We build a fresh object so the original is never mutated. `hasOwnProperty` skips missing keys and inherited ones.
हिंदी: हम नया object बनाते हैं और सिर्फ मौजूद keys copy करते हैं, इसलिए original safe रहता है।

## [Q077. Check If Object Is Empty](../../js-practice/02-implement-build/077-check-object-empty.md)

**Q.**

Implement `isEmpty(obj)` that returns `true` if a plain object has no own enumerable keys.
Handle `null`/`undefined` safely.

```javascript
isEmpty({});        // true
isEmpty({ a: 1 }); // false
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: return true for null / undefined (nothing inside)
// Step 2: make sure value is really a plain object
// Step 3: count own enumerable keys
// Step 4: empty if count is 0

function isEmpty(obj) {
  if (obj === null || obj === undefined) return true;      // nothing to check
  if (typeof obj !== 'object') return false;               // numbers/strings are not "empty objects"
  return Object.keys(obj).length === 0;                    // no own keys => empty
}

// ============================================
// TEST CASES
// ============================================

console.log(isEmpty({}));            // Expected: true
console.log(isEmpty({ a: 1 }));      // Expected: false
console.log(isEmpty(null));          // Expected: true
console.log(isEmpty({ a: undefined })); // Expected: false (key exists)
console.log(isEmpty([]));            // Expected: true (array with no items)
```

`Object.keys` returns only own enumerable keys, so zero length means nothing is stored. The null guard avoids a TypeError.
हिंदी: Object.keys की length 0 मतलब object खाली; null guard से error नहीं आता।

## [Q078. Deep Equal Comparison](../../js-practice/02-implement-build/078-deep-equal.md)

**Q.**

Implement `deepEqual(a, b)` that returns `true` if two values are structurally equal, including nested objects and arrays.

```javascript
deepEqual({ a: [1, 2] }, { a: [1, 2] }); // true
deepEqual({ a: 1 }, { a: 2 });           // false
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: same reference or same primitive => equal
// Step 2: if either is not an object (or null) => not equal
// Step 3: array vs object mismatch => not equal
// Step 4: compare key counts
// Step 5: recursively compare each key

function deepEqual(a, b) {
  if (a === b) return true;                                  // same value or same reference
  if (Number.isNaN(a) && Number.isNaN(b)) return true;       // NaN should equal NaN
  if (typeof a !== 'object' || typeof b !== 'object' ||
      a === null || b === null) return false;                // primitives that differ
  if (Array.isArray(a) !== Array.isArray(b)) return false;   // array vs object mismatch

  const keysA = Object.keys(a);                              // keys of first
  const keysB = Object.keys(b);                              // keys of second
  if (keysA.length !== keysB.length) return false;           // different size => not equal

  for (const key of keysA) {                                 // check every key of a
    if (!Object.prototype.hasOwnProperty.call(b, key)) return false; // key missing in b
    if (!deepEqual(a[key], b[key])) return false;            // recursive value compare
  }
  return true;                                               // everything matched
}

// ============================================
// TEST CASES
// ============================================

console.log(deepEqual({ a: [1, 2], b: { c: 3 } }, { a: [1, 2], b: { c: 3 } })); // Expected: true
console.log(deepEqual({ a: 1 }, { a: 2 }));      // Expected: false
console.log(deepEqual([1, 2, 3], [1, 2, 3]));    // Expected: true
console.log(deepEqual([1, 2], { 0: 1, 1: 2 })); // Expected: false
console.log(deepEqual(NaN, NaN));                // Expected: true
console.log(deepEqual(null, {}));                // Expected: false
```

Recursion walks both structures together; any mismatch returns false immediately. Key-length check catches extra keys.
हिंदी: Recursion दोनों structures को साथ-साथ चलाता है, कहीं भी फर्क मिला तो false।

## [Q079. Count Key Occurrences](../../js-practice/02-implement-build/079-count-key-occurrences.md)

**Q.**

Implement `countKey(obj, key)` that counts how many times `key` appears anywhere in a deeply nested object (including inside arrays).

```javascript
countKey({ a: 1, b: { a: 2, c: { a: 3 } } }, 'a'); // 3
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: base case — non-objects have 0 keys
// Step 2: count the key at the current level
// Step 3: recurse into every child value
// Step 4: return total

function countKey(obj, key) {
  if (obj === null || typeof obj !== 'object') return 0;   // primitives contain no keys
  let count = 0;                                           // running total
  if (!Array.isArray(obj) && Object.prototype.hasOwnProperty.call(obj, key)) {
    count += 1;                                            // key found at this level
  }
  for (const child of Object.values(obj)) {                // go through every value
    count += countKey(child, key);                         // add counts from deeper levels
  }
  return count;                                            // total occurrences
}

// ============================================
// TEST CASES
// ============================================

const data = { a: 1, b: { a: 2, c: { a: 3 } }, d: [{ a: 4 }, { x: 1 }] }; // sample

console.log(countKey(data, 'a'));      // Expected: 4
console.log(countKey(data, 'x'));      // Expected: 1
console.log(countKey(data, 'zzz'));    // Expected: 0
console.log(countKey(null, 'a'));      // Expected: 0
```

Each call handles one level and delegates children to itself. Arrays are traversed through `Object.values` but never counted as having the key.
हिंदी: हर call एक level देखती है और बाकी levels के लिए खुद को दोबारा call करती है।

## [Q080. Transform Object Keys](../../js-practice/02-implement-build/080-transform-object-keys.md)

**Q.**

Implement `transformKeys(obj, fn)` that returns a new object with every key (deeply) renamed by `fn`.
Example: convert snake_case keys from an API into camelCase.

```javascript
transformKeys({ first_name: 'A', address: { zip_code: 1 } }, toCamel);
// { firstName: 'A', address: { zipCode: 1 } }
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: arrays => transform each item
// Step 2: non-objects => return as is
// Step 3: for objects => map each key with fn, recurse on value

function transformKeys(value, fn) {
  if (Array.isArray(value)) {                               // handle arrays of objects
    return value.map(item => transformKeys(item, fn));      // transform each element
  }
  if (value === null || typeof value !== 'object') {        // primitives stay unchanged
    return value;
  }
  const result = {};                                        // new object (no mutation)
  for (const [key, val] of Object.entries(value)) {         // loop over entries
    result[fn(key)] = transformKeys(val, fn);               // new key + recursed value
  }
  return result;                                            // transformed copy
}

// helper: snake_case -> camelCase
const toCamel = (s) => s.replace(/_([a-z])/g, (_, c) => c.toUpperCase());

// ============================================
// TEST CASES
// ============================================

const api = { first_name: 'Adi', address: { zip_code: 123 }, tags_list: [{ tag_name: 'js' }] };

console.log(JSON.stringify(transformKeys(api, toCamel)));
// Expected: {"firstName":"Adi","address":{"zipCode":123},"tagsList":[{"tagName":"js"}]}

console.log(JSON.stringify(transformKeys({ a: 1, b: 2 }, k => k.toUpperCase())));
// Expected: {"A":1,"B":2}

console.log(transformKeys(5, toCamel)); // Expected: 5
```

Each key goes through `fn` and each value is processed recursively, so any depth is covered. A new object is returned.
हिंदी: Keys बदलती हैं, values recursion से प्रोसेस होती हैं, और original object नहीं बदलता।

## [Q081. Implement Debounce](../../js-practice/02-implement-build/081-debounce.md)

**Q.**

Implement a `debounce(fn, delay)` function.
Debounce should delay invoking `fn` until after `delay` milliseconds have passed since the last time it was called. If called again before delay ends, reset the timer.

```javascript
const debouncedSearch = debounce(searchAPI, 300);
input.addEventListener('input', debouncedSearch);
// searchAPI only called 300ms after user STOPS typing
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function debounce(fn, delay) {
  let timerId;  // Step 1: store timer id to cancel previous call
  
  return function(...args) {    // Step 2: return wrapper function
    clearTimeout(timerId);      // Step 3: cancel previous timer (if any)
    
    timerId = setTimeout(() => {  // Step 4: set new timer
      fn.apply(this, args);       // Step 5: call original fn with correct this + args
    }, delay);
  };
}

// ============================================
// TEST CASES
// ============================================

const log = debounce((msg) => console.log(msg), 300);

log('a');   // Timer set for 300ms
log('b');   // Timer reset — 'a' never fires
log('c');   // Timer reset — 'b' never fires
// After 300ms of silence:
// Expected: 'c'   ← only the last call runs

// Immediate execution version:
function debounceImmediate(fn, delay) {
  let timerId;
  return function(...args) {
    const callNow = !timerId;        // call immediately if no timer running
    clearTimeout(timerId);
    timerId = setTimeout(() => {
      timerId = null;                // reset after delay
    }, delay);
    if (callNow) fn.apply(this, args);  // execute on leading edge
  };
}
```

Each call clears the previous `setTimeout` and creates a new one. Only the LAST call's timer isn't cancelled — it runs after the delay. `this` and `args` are captured and forwarded so the debounced function works as a method too.
हिंदी: हर call पिछला timer cancel करती है और नया set करती है — सिर्फ last call का timer complete होता है।

## [Q082. Implement Throttle](../../js-practice/02-implement-build/082-throttle.md)

**Q.**

Implement a `throttle(fn, limit)` function.
Throttle should ensure `fn` is called at most once per `limit` milliseconds, no matter how often it's invoked. First call executes immediately; subsequent calls during the limit window are ignored.

```javascript
const throttledScroll = throttle(handleScroll, 200);
window.addEventListener('scroll', throttledScroll);
// handleScroll runs at most once every 200ms
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function throttle(fn, limit) {
  let lastRun = 0;  // Step 1: track when function last ran
  
  return function(...args) {
    const now = Date.now();                  // Step 2: get current time
    
    if (now - lastRun >= limit) {            // Step 3: enough time has passed?
      lastRun = now;                         // Step 4: update last run time
      return fn.apply(this, args);           // Step 5: run the function
    }
    // else: ignore this call — too soon
  };
}

// ============================================
// TEST CASES
// ============================================

const log = throttle((msg) => console.log(msg + ' at ' + Date.now()), 300);

log('A');  // Runs immediately (first call)
log('B');  // Ignored — 0ms since last run (< 300ms)
log('C');  // Ignored — still < 300ms

setTimeout(() => log('D'), 400);   // Runs — 400ms > 300ms limit
setTimeout(() => log('E'), 500);   // Ignored — 100ms since D (< 300ms)
setTimeout(() => log('F'), 900);   // Runs — 500ms since D (> 300ms)

// Expected output:
// A   (immediate)
// D   (400ms later)
// F   (900ms later)
```

Track the last execution time. On each call, check if `now - lastRun >= limit`. If yes, run and update `lastRun`. If no, skip. Unlike debounce (waits for pause), throttle runs periodically regardless.
हिंदी: Last run time track करो — अगर N ms गुज़र गए तो run करो, नहीं तो skip।

## [Q083. Implement Memoize](../../js-practice/02-implement-build/083-memoize.md)

**Q.**

Implement a `memoize(fn)` function that caches the results of function calls. If the function is called again with the same arguments, return the cached result instead of re-computing.

```javascript
const memoFib = memoize(fibonacci);
memoFib(40);  // computes — slow
memoFib(40);  // returns from cache — instant
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function memoize(fn) {
  const cache = new Map();  // Step 1: cache to store results
  
  return function(...args) {
    const key = JSON.stringify(args);  // Step 2: create cache key from arguments
    
    if (cache.has(key)) {              // Step 3: cache hit?
      return cache.get(key);           // Step 4: return cached value
    }
    
    const result = fn.apply(this, args);  // Step 5: compute result
    cache.set(key, result);               // Step 6: store in cache
    return result;                        // Step 7: return result
  };
}

// ============================================
// TEST CASES
// ============================================

// Expensive function:
function slowSquare(n) {
  // Simulate slow computation
  let result = 0;
  for (let i = 0; i < n * 1000000; i++) result++;
  return result;
}

const memoSquare = memoize(slowSquare);

console.time('first call');
console.log(memoSquare(10));   // Computes — slow
console.timeEnd('first call'); // Expected: slow (~ms)

console.time('second call');
console.log(memoSquare(10));   // Cache hit — instant
console.timeEnd('second call'); // Expected: ~0ms

// Fibonacci memoization:
const memoFib = memoize(function fib(n) {
  if (n <= 1) return n;
  return memoFib(n - 1) + memoFib(n - 2);  // recursive calls benefit from cache
});

console.log(memoFib(40));  // Expected: 102334155 (fast with memoization)
```

Cache maps argument keys to return values. `JSON.stringify(args)` creates a string key from any arguments. On repeat calls with same args, skip computation entirely and return stored value.
हिंदी: Cache में args का key और result store होता है — same args पर cache से return, computation skip।

## [Q084. Implement Curry](../../js-practice/02-implement-build/084-curry.md)

**Q.**

Implement a `curry(fn)` function. A curried function can be called with fewer arguments than it expects — it returns a new function for the remaining arguments. Only executes when all arguments are provided.

```javascript
function add(a, b, c) { return a + b + c; }
const curriedAdd = curry(add);

curriedAdd(1)(2)(3);  // 6
curriedAdd(1, 2)(3);  // 6
curriedAdd(1)(2, 3);  // 6
curriedAdd(1, 2, 3);  // 6
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function curry(fn) {
  // Step 1: return a function that collects arguments
  return function curried(...args) {
    // Step 2: if we have enough arguments, call the original function
    if (args.length >= fn.length) {
      return fn.apply(this, args);
    }
    // Step 3: otherwise, return a function that collects more arguments
    return function(...moreArgs) {
      return curried.apply(this, args.concat(moreArgs));
    };
  };
}

// ============================================
// TEST CASES
// ============================================

function add(a, b, c) { return a + b + c; }
const curriedAdd = curry(add);

console.log(curriedAdd(1)(2)(3));    // Expected: 6
console.log(curriedAdd(1, 2)(3));    // Expected: 6
console.log(curriedAdd(1)(2, 3));    // Expected: 6
console.log(curriedAdd(1, 2, 3));    // Expected: 6

// Real-world use case: reusable validators
function validate(minLen, maxLen, str) {
  return str.length >= minLen && str.length <= maxLen;
}
const curriedValidate = curry(validate);

const isValidUsername = curriedValidate(3)(20);  // preset min=3, max=20
console.log(isValidUsername('Arjun'));   // true (5 chars)
console.log(isValidUsername('AB'));      // false (2 chars)
console.log(isValidUsername('a'.repeat(25))); // false (25 chars)

// Partial application with curry:
const add10 = curriedAdd(10);       // preset a=10
const add10and20 = curriedAdd(10, 20);  // preset a=10, b=20

console.log(add10(5)(3));    // 18 (10+5+3)
console.log(add10and20(7));  // 37 (10+20+7)
```

`fn.length` returns the number of expected parameters. If collected args >= fn.length, call the function. Otherwise, return a new function that concatenates new args with already-collected args and calls curried again.
हिंदी: `fn.length` से expected args का count पता चलता है — पूरे args मिलें तो call करो, नहीं तो और args के लिए function return करो।

## [Q085. Implement Compose](../../js-practice/02-implement-build/085-compose.md)

**Q.**

Implement `compose(...fns)` that combines functions RIGHT to LEFT.
`compose(f, g, h)(x)` equals `f(g(h(x)))`.

```javascript
const add1 = x => x + 1;
const double = x => x * 2;
compose(add1, double)(5); // add1(double(5)) = 11
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: collect functions with rest params
// Step 2: return a function taking the initial value
// Step 3: reduceRight applies functions from last to first
// Step 4: return final result

function compose(...fns) {
  return function (initial) {                              // takes the starting value
    return fns.reduceRight(                                // go from right to left
      (acc, fn) => fn(acc),                                // feed previous result into fn
      initial                                              // starting accumulator
    );
  };
}

// ============================================
// TEST CASES
// ============================================

const add1 = x => x + 1;          // adds one
const double = x => x * 2;        // doubles
const square = x => x * x;        // squares

console.log(compose(add1, double)(5));          // Expected: 11  (double 5 = 10, add1 = 11)
console.log(compose(square, add1, double)(2));  // Expected: 25  (4 -> 5 -> 25)
console.log(compose()(7));                      // Expected: 7   (no fns => identity)
console.log(compose(s => s + '!', s => s.trim())('  hi ')); // Expected: hi!
```

`reduceRight` starts from the last function and threads the value through each one. With no functions, the initial value is returned untouched.
हिंदी: reduceRight आखिरी function से शुरू करके value को आगे पास करता जाता है।

## [Q086. Implement Pipe](../../js-practice/02-implement-build/086-pipe.md)

**Q.**

Implement `pipe(...fns)` that combines functions LEFT to RIGHT.
`pipe(f, g, h)(x)` equals `h(g(f(x)))`.

```javascript
pipe(double, add1)(5); // add1(double(5)) = 11
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: collect functions
// Step 2: return function accepting the initial value
// Step 3: reduce left to right, feeding each result forward
// Step 4: return final value

function pipe(...fns) {
  return function (initial) {                    // starting value
    return fns.reduce(                           // left to right
      (acc, fn) => fn(acc),                      // apply fn on accumulated value
      initial                                    // initial accumulator
    );
  };
}

// ============================================
// TEST CASES
// ============================================

const add1 = x => x + 1;       // +1
const double = x => x * 2;     // *2
const square = x => x * x;     // squared

console.log(pipe(double, add1)(5));          // Expected: 11  (10 then 11)
console.log(pipe(add1, double, square)(2));  // Expected: 36  (3 -> 6 -> 36)
console.log(pipe()(9));                      // Expected: 9
console.log(pipe(s => s.trim(), s => s.toUpperCase())('  hello ')); // Expected: HELLO
```

`reduce` walks the functions in order, and the accumulator carries the latest result. Empty pipe just returns the input.
हिंदी: reduce functions को क्रम से चलाता है और accumulator में पिछला result रखता है।

## [Q087. Implement Once Function](../../js-practice/02-implement-build/087-once-function.md)

**Q.**

Implement `once(fn)` that returns a function which runs `fn` only the FIRST time. Later calls return the first result without calling `fn` again.

```javascript
const init = once(() => 'connected');
init(); // runs
init(); // returns cached result, doesn't run again
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: closure variables to remember state
// Step 2: on first call run fn and store result
// Step 3: on later calls return stored result

function once(fn) {
  let called = false;                       // has fn already run?
  let result;                               // cached return value

  return function (...args) {               // wrapper
    if (!called) {                          // first time only
      called = true;                        // mark as done
      result = fn.apply(this, args);        // run original with this + args
    }
    return result;                          // always return first result
  };
}

// ============================================
// TEST CASES
// ============================================

let count = 0;                                      // counts real executions
const init = once((name) => { count++; return 'hello ' + name; });

console.log(init('A'));   // Expected: hello A
console.log(init('B'));   // Expected: hello A   (arg ignored, cached result)
console.log(count);       // Expected: 1
console.log(init());      // Expected: hello A
```

The closure keeps `called` and `result` alive between calls. After the first run the flag blocks any further execution.
हिंदी: Closure में flag और result सुरक्षित रहते हैं, इसलिए function दोबारा नहीं चलता।

## [Q088. Implement Partial Application](../../js-practice/02-implement-build/088-partial-application.md)

**Q.**

Implement `partial(fn, ...presetArgs)` that returns a new function with some arguments pre-filled. The remaining arguments are supplied later.

```javascript
const greet = (greeting, name) => `${greeting}, ${name}`;
const hello = partial(greet, 'Hello');
hello('Adi'); // "Hello, Adi"
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: capture fn and the preset args
// Step 2: return a new function taking the later args
// Step 3: call fn with preset + later args combined

function partial(fn, ...presetArgs) {
  return function (...laterArgs) {                    // args supplied at call time
    return fn.apply(this, [...presetArgs, ...laterArgs]); // merge both lists and call
  };
}

// ============================================
// TEST CASES
// ============================================

const greet = (greeting, name, punct) => `${greeting}, ${name}${punct}`; // 3-arg fn

const hello = partial(greet, 'Hello');          // fixes first arg
console.log(hello('Adi', '!'));                 // Expected: Hello, Adi!

const helloAdi = partial(greet, 'Hi', 'Adi');   // fixes two args
console.log(helloAdi('?'));                     // Expected: Hi, Adi?

const add = (a, b, c) => a + b + c;
console.log(partial(add, 1, 2)(3));             // Expected: 6
```

The closure remembers `presetArgs`. When the new function is called, both argument lists are joined in order.
हिंदी: Closure पहले वाले arguments याद रखता है और बाद वालों के साथ जोड़कर call करता है।

## [Q089. Implement Retry Function](../../js-practice/02-implement-build/089-retry-function.md)

**Q.**

Implement `retry(fn, retries, delay)` where `fn` returns a Promise. If it rejects, retry up to `retries` times, waiting `delay` ms between tries. If all attempts fail, reject with the last error.

```javascript
retry(fetchData, 3, 500).then(console.log).catch(console.error);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: helper to wait for ms
// Step 2: loop from 0..retries (first try + retries)
// Step 3: return on success
// Step 4: on failure wait, and throw if last attempt

const sleep = (ms) => new Promise((res) => setTimeout(res, ms)); // wait helper

async function retry(fn, retries, delay) {
  let lastError;                                    // remember the latest error
  for (let attempt = 0; attempt <= retries; attempt++) { // 1 try + N retries
    try {
      return await fn(attempt);                     // success => return result
    } catch (err) {
      lastError = err;                              // save error
      if (attempt < retries) await sleep(delay);    // wait before the next attempt
    }
  }
  throw lastError;                                  // all attempts failed
}

// ============================================
// TEST CASES
// ============================================

let calls = 0;                                      // counts attempts
const flaky = async () => {                         // fails twice, then succeeds
  calls++;
  if (calls < 3) throw new Error('fail ' + calls);
  return 'success';
};

const alwaysFail = async () => { throw new Error('boom'); };

(async () => {
  console.log(await retry(flaky, 3, 10));           // Expected: success
  console.log(calls);                               // Expected: 3
  try {
    await retry(alwaysFail, 2, 10);                 // fails 3 times total
  } catch (e) {
    console.log(e.message);                         // Expected: boom
  }
})();
```

Loop gives (1 + retries) attempts. `return await` ensures rejections are caught inside the try block. The last error is rethrown at the end.
हिंदी: Loop से कई attempts मिलते हैं, और आखिरी error अंत में throw होता है।

## [Q090. Implement Sleep Function](../../js-practice/02-implement-build/090-sleep-function.md)

**Q.**

Implement `sleep(ms)` that returns a Promise resolving after `ms` milliseconds, so you can `await sleep(1000)` inside async functions.

```javascript
await sleep(1000); // pauses this async function for 1 second
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: return a new Promise
// Step 2: inside, call setTimeout with resolve
// Step 3: caller uses await to pause

function sleep(ms) {
  return new Promise((resolve) => {        // create promise
    setTimeout(resolve, ms);               // resolve after ms milliseconds
  });
}

// ============================================
// TEST CASES
// ============================================

(async () => {
  const start = Date.now();                // note start time
  console.log('start');                    // Expected: start
  await sleep(200);                        // pause ~200ms
  const elapsed = Date.now() - start;      // measure time passed
  console.log(elapsed >= 190);             // Expected: true
  console.log('end');                      // Expected: end

  const value = await sleep(50).then(() => 'done'); // chain with then
  console.log(value);                      // Expected: done
})();
```

`setTimeout` schedules `resolve`; the Promise stays pending until then. `await` suspends only this async function while the event loop keeps running.
हिंदी: Promise तब तक pending रहता है जब तक timer पूरा नहीं होता, बाकी program चलता रहता है।

## [Q091. Implement Promise.all](../../js-practice/02-implement-build/091-promise-all.md)

**Q.**

Implement your own `myPromiseAll(promises)` that works exactly like `Promise.all`:
- Takes an array of promises
- Resolves when ALL promises resolve (preserving order)
- Rejects immediately if ANY promise rejects

```javascript
myPromiseAll([p1, p2, p3]).then(results => console.log(results));
// results = [result1, result2, result3] in order
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function myPromiseAll(promises) {
  return new Promise((resolve, reject) => {
    // Step 1: handle empty array
    if (promises.length === 0) {
      resolve([]);
      return;
    }
    
    const results = new Array(promises.length);  // Step 2: pre-allocate results array
    let resolvedCount = 0;                        // Step 3: track how many resolved
    
    promises.forEach((promise, index) => {
      // Step 4: wrap non-promises with Promise.resolve (handles plain values too)
      Promise.resolve(promise).then(value => {
        results[index] = value;          // Step 5: store result at correct INDEX
        resolvedCount++;
        
        if (resolvedCount === promises.length) {  // Step 6: all done?
          resolve(results);                        // Step 7: resolve with all results
        }
      }).catch(reject);  // Step 8: any rejection → reject immediately
    });
  });
}

// ============================================
// TEST CASES
// ============================================

const p1 = Promise.resolve(1);
const p2 = new Promise(resolve => setTimeout(() => resolve(2), 100));
const p3 = Promise.resolve(3);

myPromiseAll([p1, p2, p3]).then(results => {
  console.log(results);  // Expected: [1, 2, 3] — in order, even though p2 resolved last
});

// Rejection test:
const p4 = Promise.reject('Error!');
myPromiseAll([p1, p4, p3]).catch(err => {
  console.log(err);  // Expected: 'Error!'
});

// Empty array:
myPromiseAll([]).then(results => {
  console.log(results);  // Expected: []
});

// Non-promise values:
myPromiseAll([1, Promise.resolve(2), 3]).then(results => {
  console.log(results);  // Expected: [1, 2, 3]
});
```

Pre-allocate results array to preserve ORDER — use `results[index]` not `results.push()`. Count resolved promises to know when all are done. Wrap each in `Promise.resolve()` to handle non-promise values.
हिंदी: Index से results store करो (order preserve करने के लिए); count track करो; एक reject → immediately reject।

## [Q092. Implement Promise.race](../../js-practice/02-implement-build/092-promise-race.md)

**Q.**

Implement `myRace(promises)` that returns a Promise settling as soon as the FIRST input promise settles (resolve or reject), with that value or reason.

```javascript
myRace([slow, fast]).then(console.log); // result of whichever finishes first
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: return a new Promise
// Step 2: loop over inputs, wrap each with Promise.resolve
// Step 3: forward first settle to outer resolve/reject

function myRace(promises) {
  return new Promise((resolve, reject) => {       // outer promise
    for (const p of promises) {                   // iterate all inputs
      Promise.resolve(p).then(resolve, reject);   // first to settle wins
    }
  });
}

// ============================================
// TEST CASES
// ============================================

const delay = (ms, val, fail) => new Promise((res, rej) =>
  setTimeout(() => (fail ? rej(val) : res(val)), ms));   // helper timer promise

(async () => {
  console.log(await myRace([delay(100, 'slow'), delay(20, 'fast')])); // Expected: fast

  try {
    await myRace([delay(100, 'ok'), delay(10, 'err', true)]);
  } catch (e) {
    console.log(e);                                // Expected: err
  }

  console.log(await myRace([1, delay(10, 'x')]));  // Expected: 1  (plain value wins)

  myRace([]).then(() => console.log('never'));     // empty array => stays pending forever
})();
```

A promise can settle only once, so after the first `resolve`/`reject`, the rest are no-ops. `Promise.resolve` lets plain values work too.
हिंदी: Promise सिर्फ एक बार settle होता है, इसलिए पहला ही जीतता है।

## [Q093. Implement Promise.allSettled](../../js-practice/02-implement-build/093-promise-allsettled.md)

**Q.**

Implement `myAllSettled(promises)` that waits for ALL promises to finish and never rejects. Each result is `{status:'fulfilled', value}` or `{status:'rejected', reason}`, in input order.

```javascript
myAllSettled([Promise.resolve(1), Promise.reject('x')]);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: handle empty input
// Step 2: wrap each promise to record its outcome by index
// Step 3: when counter reaches total, resolve with results

function myAllSettled(promises) {
  return new Promise((resolve) => {                       // never rejects
    const results = [];                                   // outcomes by index
    let done = 0;                                         // finished count
    if (promises.length === 0) return resolve(results);   // empty => immediately []

    promises.forEach((p, i) => {                          // loop with index
      Promise.resolve(p).then(
        (value) => { results[i] = { status: 'fulfilled', value }; },   // success record
        (reason) => { results[i] = { status: 'rejected', reason }; }   // failure record
      ).finally(() => {
        done++;                                           // one more finished
        if (done === promises.length) resolve(results);   // all done => resolve
      });
    });
  });
}

// ============================================
// TEST CASES
// ============================================

const wait = (ms, v) => new Promise(r => setTimeout(() => r(v), ms));

myAllSettled([wait(30, 'a'), Promise.reject('err'), 42]).then(r => console.log(JSON.stringify(r)));
// Expected: [{"status":"fulfilled","value":"a"},{"status":"rejected","reason":"err"},{"status":"fulfilled","value":42}]

myAllSettled([]).then(r => console.log(r));  // Expected: []
```

Both success and failure handlers store a result, so nothing ever rejects. Writing to `results[i]` keeps the original order.
हिंदी: Success और fail दोनों को record किया जाता है, इसलिए यह कभी reject नहीं होता।

## [Q094. Implement Promise.any](../../js-practice/02-implement-build/094-promise-any.md)

**Q.**

Implement `myAny(promises)` that resolves with the FIRST fulfilled promise. If ALL reject (or input is empty), reject with an `AggregateError` containing all reasons.

```javascript
myAny([Promise.reject(1), Promise.resolve(2)]); // resolves 2
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: keep array of errors and a failure counter
// Step 2: first fulfilled => resolve outer promise
// Step 3: when all failed => reject with AggregateError

function myAny(promises) {
  return new Promise((resolve, reject) => {                 // outer promise
    const errors = [];                                      // collect reasons by index
    let failed = 0;                                         // rejected count
    if (promises.length === 0) {                            // empty input
      return reject(new AggregateError([], 'All promises were rejected'));
    }
    promises.forEach((p, i) => {                            // loop with index
      Promise.resolve(p).then(
        resolve,                                            // first success wins
        (err) => {
          errors[i] = err;                                  // store failure reason
          failed++;                                         // count failure
          if (failed === promises.length) {                 // everyone failed
            reject(new AggregateError(errors, 'All promises were rejected'));
          }
        }
      );
    });
  });
}

// ============================================
// TEST CASES
// ============================================

const wait = (ms, v, fail) => new Promise((res, rej) =>
  setTimeout(() => (fail ? rej(v) : res(v)), ms));          // timer helper

(async () => {
  console.log(await myAny([wait(10, 'e1', true), wait(40, 'ok')])); // Expected: ok

  try {
    await myAny([wait(10, 'e1', true), wait(20, 'e2', true)]);
  } catch (e) {
    console.log(e.constructor.name, e.errors);   // Expected: AggregateError [ 'e1', 'e2' ]
  }

  console.log(await myAny([5, Promise.reject('x')])); // Expected: 5
})();
```

Rejections are only counted, never forwarded, until the count equals the total. Any fulfillment resolves immediately.
हिंदी: Rejections सिर्फ गिने जाते हैं, पहला success मिलते ही promise resolve हो जाता है।

## [Q095. Implement Async Queue](../../js-practice/02-implement-build/095-async-queue.md)

**Q.**

Implement an `AsyncQueue` class with a concurrency limit. `add(task)` takes an async function and returns a Promise of its result. At most `concurrency` tasks run at the same time; others wait in order.

```javascript
const q = new AsyncQueue(2);
q.add(() => fetchSomething());
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: store concurrency, waiting list, running count
// Step 2: add() returns a promise and pushes the task
// Step 3: next() starts tasks while slots are free
// Step 4: when a task ends, decrement and call next() again

class AsyncQueue {
  constructor(concurrency = 1) {
    this.concurrency = concurrency;     // max parallel tasks
    this.running = 0;                   // currently running tasks
    this.waiting = [];                  // pending task list (FIFO)
  }

  add(task) {
    return new Promise((resolve, reject) => {   // caller gets result promise
      this.waiting.push({ task, resolve, reject }); // store task with its callbacks
      this.next();                              // try to start immediately
    });
  }

  next() {
    while (this.running < this.concurrency && this.waiting.length) { // free slots?
      const { task, resolve, reject } = this.waiting.shift(); // take oldest task
      this.running++;                           // occupy a slot
      task()                                    // run the async task
        .then(resolve, reject)                  // pass result/error to caller
        .finally(() => {
          this.running--;                       // free the slot
          this.next();                          // start the next waiting task
        });
    }
  }
}

// ============================================
// TEST CASES
// ============================================

const wait = (ms, v) => new Promise(r => setTimeout(() => r(v), ms)); // timer helper
const q = new AsyncQueue(2);                    // 2 at a time
const t0 = Date.now();                          // start time
const log = (m) => console.log(m, Math.round((Date.now() - t0) / 100) * 100 + 'ms');

Promise.all([
  q.add(() => wait(200, 'A').then(v => { log(v); return v; })), // starts at 0
  q.add(() => wait(200, 'B').then(v => { log(v); return v; })), // starts at 0
  q.add(() => wait(200, 'C').then(v => { log(v); return v; })), // waits until A/B finish
]).then(r => console.log(r));
// Expected: A 200ms
// Expected: B 200ms
// Expected: C 400ms
// Expected: [ 'A', 'B', 'C' ]
```

`running` never exceeds `concurrency` because `next()` checks it before starting. Every finished task calls `next()` so the queue drains.
हिंदी: next() हर बार slot चेक करता है, और task खत्म होते ही अगला task शुरू कर देता है।

## [Q096. Implement Event Emitter](../../js-practice/02-implement-build/096-event-emitter.md)

**Q.**

Implement an `EventEmitter` class with:
- `on(event, listener)` — subscribe to an event
- `off(event, listener)` — unsubscribe
- `emit(event, ...args)` — trigger all listeners for an event
- `once(event, listener)` — listen once then auto-remove

```javascript
const emitter = new EventEmitter();
emitter.on('login', (user) => console.log(`${user} logged in`));
emitter.emit('login', 'Arjun');  // 'Arjun logged in'
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

class EventEmitter {
  constructor() {
    this.events = {};  // Step 1: store events as { eventName: [listeners] }
  }
  
  // Subscribe to event
  on(event, listener) {
    if (!this.events[event]) {
      this.events[event] = [];  // Step 2: create array for new event
    }
    this.events[event].push(listener);  // Step 3: add listener
    return this;  // enable chaining: emitter.on('a', fn).on('b', fn2)
  }
  
  // Unsubscribe from event
  off(event, listener) {
    if (!this.events[event]) return this;
    
    this.events[event] = this.events[event].filter(
      fn => fn !== listener  // Step 4: remove matching listener
    );
    return this;
  }
  
  // Emit event — call all listeners
  emit(event, ...args) {
    if (!this.events[event]) return false;
    
    this.events[event].forEach(listener => {
      listener.apply(this, args);  // Step 5: call each listener with args
    });
    return true;
  }
  
  // Subscribe once — auto-remove after first call
  once(event, listener) {
    const wrapper = (...args) => {
      listener.apply(this, args);  // Step 6: call original listener
      this.off(event, wrapper);    // Step 7: remove wrapper after calling
    };
    wrapper._original = listener;  // store ref for off() by original function
    this.on(event, wrapper);
    return this;
  }
  
  // Get listener count (bonus)
  listenerCount(event) {
    return this.events[event] ? this.events[event].length : 0;
  }
  
  // Remove all listeners for an event
  removeAllListeners(event) {
    if (event) {
      delete this.events[event];
    } else {
      this.events = {};
    }
    return this;
  }
}

// ============================================
// TEST CASES
// ============================================

const emitter = new EventEmitter();

// Basic on/emit:
emitter.on('login', (user) => console.log(`${user} logged in`));
emitter.on('login', (user) => console.log(`Welcome, ${user}!`));
emitter.emit('login', 'Arjun');
// Expected: "Arjun logged in", "Welcome, Arjun!"

// Multiple args:
emitter.on('purchase', (item, price) => console.log(`${item}: ₹${price}`));
emitter.emit('purchase', 'Phone', 499);
// Expected: "Phone: ₹499"

// once:
let count = 0;
emitter.once('increment', () => count++);
emitter.emit('increment');  // count = 1
emitter.emit('increment');  // ignored — listener removed
console.log(count);  // Expected: 1

// off:
const handler = () => console.log('message received');
emitter.on('message', handler);
emitter.emit('message');   // fires
emitter.off('message', handler);
emitter.emit('message');   // nothing — listener removed

// Chaining:
emitter
  .on('data', d => console.log('Handler 1:', d))
  .on('data', d => console.log('Handler 2:', d))
  .emit('data', 'hello');
// Expected: "Handler 1: hello", "Handler 2: hello"
```

Map event names to arrays of listeners. `on` adds, `off` filters out, `emit` calls all. `once` wraps the listener to auto-remove itself after first call.
हिंदी: Events का map रखो listeners के साथ — `on` add करे, `off` remove करे, `emit` सब call करे।

## [Q097. Implement Pub/Sub](../../js-practice/02-implement-build/097-pub-sub.md)

**Q.**

Implement a `PubSub` class with `subscribe(topic, cb)` (returns an unsubscribe function), `publish(topic, data)`, and `unsubscribe(topic, cb)`. Publishers and subscribers don't know each other.

```javascript
const unsub = bus.subscribe('news', console.log);
bus.publish('news', 'hello');
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Map<topic, Set<callback>>
// Step 2: subscribe adds callback and returns unsubscribe fn
// Step 3: publish calls all callbacks of the topic
// Step 4: unsubscribe removes callback

class PubSub {
  constructor() {
    this.topics = new Map();                         // topic -> Set of callbacks
  }

  subscribe(topic, cb) {
    if (!this.topics.has(topic)) this.topics.set(topic, new Set()); // create set if new
    this.topics.get(topic).add(cb);                  // add callback
    return () => this.unsubscribe(topic, cb);        // handy unsubscribe function
  }

  unsubscribe(topic, cb) {
    const subs = this.topics.get(topic);             // get callbacks
    if (!subs) return;                               // nothing to remove
    subs.delete(cb);                                 // remove callback
    if (subs.size === 0) this.topics.delete(topic);  // cleanup empty topic
  }

  publish(topic, data) {
    const subs = this.topics.get(topic);             // callbacks for topic
    if (!subs) return 0;                             // no subscribers
    [...subs].forEach((cb) => cb(data));             // copy first so unsubscribing inside is safe
    return subs.size;                                // number notified
  }
}

// ============================================
// TEST CASES
// ============================================

const bus = new PubSub();                            // create bus
const a = (d) => console.log('A got', d);            // subscriber A
const b = (d) => console.log('B got', d);            // subscriber B

const unsubA = bus.subscribe('news', a);
bus.subscribe('news', b);

bus.publish('news', 'v1');   // Expected: A got v1
                             // Expected: B got v1
unsubA();                    // A leaves
bus.publish('news', 'v2');   // Expected: B got v2
console.log(bus.publish('other', 1)); // Expected: 0
```

A Set avoids duplicate callbacks and gives O(1) removal. Returning an unsubscribe function prevents memory leaks.
हिंदी: Set से duplicate नहीं होते और unsubscribe function से memory leak रुकता है।

## [Q098. Implement Observable](../../js-practice/02-implement-build/098-observable.md)

**Q.**

Implement a minimal `Observable` (RxJS-style) with `subscribe(observer)` returning a subscription with `unsubscribe()`, plus a `map` operator. The producer function receives an observer with `next`, `error`, `complete`.

```javascript
const obs = new Observable(o => { o.next(1); o.next(2); o.complete(); });
obs.map(x => x * 2).subscribe(console.log);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: constructor stores the producer function
// Step 2: subscribe builds a safe observer and runs producer
// Step 3: unsubscribe stops further events and runs cleanup
// Step 4: map returns a new Observable

class Observable {
  constructor(producer) {
    this.producer = producer;                       // function(observer) => cleanup?
  }

  subscribe(observerOrNext) {
    const observer = typeof observerOrNext === 'function'
      ? { next: observerOrNext }                    // allow subscribe(fn)
      : observerOrNext;                             // or full observer object
    let closed = false;                             // stops events after unsubscribe/complete
    let cleanup;                                    // teardown from producer

    const safe = {                                  // guarded observer
      next: (v) => { if (!closed && observer.next) observer.next(v); },
      error: (e) => { if (!closed) { closed = true; observer.error && observer.error(e); } },
      complete: () => { if (!closed) { closed = true; observer.complete && observer.complete(); } },
    };

    cleanup = this.producer(safe);                  // start the producer
    return {
      unsubscribe: () => {                          // subscription handle
        closed = true;                              // ignore future events
        if (typeof cleanup === 'function') cleanup(); // run teardown
      },
    };
  }

  map(fn) {
    return new Observable((observer) =>             // wrap source
      this.subscribe({
        next: (v) => observer.next(fn(v)),          // transform each value
        error: (e) => observer.error(e),            // forward error
        complete: () => observer.complete(),        // forward complete
      }).unsubscribe                                // returned as cleanup
    );
  }
}

// ============================================
// TEST CASES
// ============================================

const nums = new Observable((o) => { o.next(1); o.next(2); o.next(3); o.complete(); });

nums.map((x) => x * 10).subscribe({
  next: (v) => console.log('value', v),   // Expected: value 10
                                          // Expected: value 20
                                          // Expected: value 30
  complete: () => console.log('done'),    // Expected: done
});

const ticker = new Observable((o) => {               // interval producer
  let i = 0;
  const id = setInterval(() => o.next(++i), 20);     // emit every 20ms
  return () => { clearInterval(id); console.log('cleaned'); }; // teardown
});
const sub = ticker.subscribe((v) => console.log('tick', v)); // Expected: tick 1, tick 2
setTimeout(() => sub.unsubscribe(), 50);              // Expected: cleaned
```

The producer runs only on subscribe, giving laziness. The `closed` flag guarantees no events after unsubscribe, and cleanup frees resources like timers.
हिंदी: Producer सिर्फ subscribe पर चलता है, और unsubscribe पर cleanup से timers बंद हो जाते हैं।

## [Q099. Implement LRU Cache](../../js-practice/02-implement-build/099-lru-cache.md)

**Q.**

Implement an LRU (Least Recently Used) Cache with:
- `get(key)` — return value if key exists, else -1. Marks as recently used.
- `put(key, value)` — insert/update. If over capacity, evict least recently used item.

Both operations should run in O(1) time.

```javascript
const cache = new LRUCache(2);  // capacity = 2
cache.put(1, 1);
cache.put(2, 2);
cache.get(1);    // 1 (makes 1 most recently used)
cache.put(3, 3); // evicts key 2 (least recently used)
cache.get(2);    // -1 (evicted)
```

**A.**

```javascript
// ============================================
// SOLUTION — Using Map (insertion order preserved)
// ============================================

class LRUCache {
  constructor(capacity) {
    this.capacity = capacity;     // Step 1: max size
    this.cache = new Map();       // Step 2: Map maintains insertion order
  }
  
  get(key) {
    if (!this.cache.has(key)) return -1;   // Step 3: not found
    
    const value = this.cache.get(key);     // Step 4: get value
    this.cache.delete(key);                // Step 5: remove from current position
    this.cache.set(key, value);            // Step 6: re-insert at end (most recent)
    return value;
  }
  
  put(key, value) {
    if (this.cache.has(key)) {
      this.cache.delete(key);              // Step 7: remove old position
    } else if (this.cache.size >= this.capacity) {
      // Step 8: evict LRU — first key in Map (oldest)
      const firstKey = this.cache.keys().next().value;
      this.cache.delete(firstKey);
    }
    this.cache.set(key, value);            // Step 9: insert at end (most recent)
  }
}

// ============================================
// TEST CASES
// ============================================

const cache = new LRUCache(2);

cache.put(1, 1);  // cache: {1:1}
cache.put(2, 2);  // cache: {1:1, 2:2}
console.log(cache.get(1));   // Expected: 1    — cache: {2:2, 1:1}  (1 moved to end)
cache.put(3, 3);  // evict 2 — cache: {1:1, 3:3}
console.log(cache.get(2));   // Expected: -1   — 2 was evicted
console.log(cache.get(3));   // Expected: 3    — cache: {1:1, 3:3}
cache.put(4, 4);  // evict 1 — cache: {3:3, 4:4}
console.log(cache.get(1));   // Expected: -1   — 1 was evicted
console.log(cache.get(3));   // Expected: 3
console.log(cache.get(4));   // Expected: 4
```

JS `Map` preserves insertion order. "Move to end" = delete + re-insert. First key in Map = least recently used (LRU). All operations are O(1): Map get/set/delete are O(1).
हिंदी: Map insertion order preserve करता है — access पर delete+re-insert (end में); first key = LRU → evict।

## [Q100. Implement Stack Using Array](../../js-practice/02-implement-build/100-stack-using-array.md)

**Q.**

Implement a `Stack` class (LIFO) using an array with methods: `push`, `pop`, `peek`, `isEmpty`, `size`.

```javascript
const s = new Stack();
s.push(1); s.push(2);
s.pop(); // 2
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: private array to hold items
// Step 2: push adds to end, pop removes from end
// Step 3: peek reads last item without removing
// Step 4: helpers isEmpty and size

class Stack {
  #items = [];                       // private storage (hidden from outside)

  push(item) {
    this.#items.push(item);          // add on top
    return this;                     // allow chaining
  }

  pop() {
    if (this.isEmpty()) return undefined;  // underflow guard
    return this.#items.pop();        // remove and return top
  }

  peek() {
    return this.#items[this.#items.length - 1]; // look at top only
  }

  isEmpty() {
    return this.#items.length === 0; // true when nothing stored
  }

  size() {
    return this.#items.length;       // number of items
  }
}

// ============================================
// TEST CASES
// ============================================

const s = new Stack();               // create stack
s.push(10).push(20).push(30);        // push three items

console.log(s.pop());                // Expected: 30
console.log(s.peek());               // Expected: 20
console.log(s.size());               // Expected: 2
console.log(s.isEmpty());            // Expected: false
s.pop(); s.pop();                    // empty it
console.log(s.pop());                // Expected: undefined
console.log(s.isEmpty());            // Expected: true

// Classic use: balanced brackets
function balanced(str) {
  const st = new Stack();                          // stack of open brackets
  const pairs = { ')': '(', ']': '[', '}': '{' }; // closing -> opening
  for (const ch of str) {
    if ('([{'.includes(ch)) st.push(ch);           // opening => push
    else if (pairs[ch] && st.pop() !== pairs[ch]) return false; // mismatch
  }
  return st.isEmpty();                             // all matched?
}
console.log(balanced('{[()]}'));     // Expected: true
console.log(balanced('{[(])}'));     // Expected: false
```

`push`/`pop` work at the end of an array in O(1). Private field `#items` stops outside code from breaking LIFO order.
हिंदी: Array के आखिर में push/pop O(1) है, और private field बाहर से बदलाव रोकता है।

## [Q101. Implement Queue Using Array](../../js-practice/02-implement-build/101-queue.md)

**Q.**

Implement a `Queue` class (FIFO) using an array with `enqueue`, `dequeue`, `peek`, `isEmpty` and `size`.
First item added must be the first item removed.

```javascript
const q = new Queue();
q.enqueue(1).enqueue(2);
q.dequeue(); // 1
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: keep items in an internal array
// Step 2: enqueue adds at the end, dequeue removes from the front
// Step 3: helper methods read state without changing it

class Queue {
  constructor() {
    this.items = [];                 // internal storage
  }
  enqueue(item) {
    this.items.push(item);           // add to the back
    return this;                     // return this so calls can be chained
  }
  dequeue() {
    return this.items.shift();       // remove front (undefined if empty)
  }
  peek() {
    return this.items[0];            // look at front without removing
  }
  isEmpty() {
    return this.items.length === 0;  // true when nothing inside
  }
  size() {
    return this.items.length;        // number of items
  }
}

// ============================================
// TEST CASES
// ============================================

const q = new Queue();                          // create queue
q.enqueue(1).enqueue(2).enqueue(3);             // add 3 items
console.log(q.dequeue());  // Expected: 1
console.log(q.peek());     // Expected: 2
console.log(q.size());     // Expected: 2
console.log(q.isEmpty());  // Expected: false
q.dequeue(); q.dequeue();                       // empty the queue
console.log(q.dequeue());  // Expected: undefined
console.log(q.isEmpty());  // Expected: true
```

`push` adds at the end and `shift` removes from the start, which gives FIFO order. Returning `this` from `enqueue` allows chaining.
हिंदी: push पीछे जोड़ता है और shift आगे से निकालता है, इसलिए FIFO order मिलता है।

## [Q102. Implement Linked List](../../js-practice/02-implement-build/102-linked-list.md)

**Q.**

Implement a singly `LinkedList` class with `append`, `prepend`, `remove(value)`, `reverse` and `toArray`.

```javascript
const list = new LinkedList();
list.append(1).append(2).prepend(0);
list.toArray(); // [0, 1, 2]
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Node holds value + next pointer
// Step 2: LinkedList keeps only the head
// Step 3: each method walks the chain using next

class Node {
  constructor(value) {
    this.value = value;   // data stored
    this.next = null;     // pointer to next node
  }
}

class LinkedList {
  constructor() {
    this.head = null;     // empty list
  }
  append(value) {
    const node = new Node(value);        // create new node
    if (!this.head) { this.head = node; return this; } // empty -> becomes head
    let cur = this.head;                 // start at head
    while (cur.next) cur = cur.next;     // walk to last node
    cur.next = node;                     // link at the end
    return this;                         // allow chaining
  }
  prepend(value) {
    const node = new Node(value);        // create new node
    node.next = this.head;               // point to old head
    this.head = node;                    // new node is head now
    return this;
  }
  remove(value) {
    if (!this.head) return this;         // nothing to remove
    if (this.head.value === value) { this.head = this.head.next; return this; } // remove head
    let cur = this.head;                 // start at head
    while (cur.next && cur.next.value !== value) cur = cur.next; // find previous node
    if (cur.next) cur.next = cur.next.next; // skip the target node
    return this;
  }
  reverse() {
    let prev = null, cur = this.head;    // two pointers
    while (cur) {
      const next = cur.next;             // save next
      cur.next = prev;                   // flip the pointer
      prev = cur;                        // move prev forward
      cur = next;                        // move cur forward
    }
    this.head = prev;                    // prev is the new head
    return this;
  }
  toArray() {
    const out = [];                      // result array
    for (let cur = this.head; cur; cur = cur.next) out.push(cur.value); // walk + collect
    return out;
  }
}

// ============================================
// TEST CASES
// ============================================

const list = new LinkedList();                   // empty list
list.append(1).append(2).append(3).prepend(0);   // build list
console.log(list.toArray());           // Expected: [ 0, 1, 2, 3 ]
list.remove(2);                                  // remove middle
console.log(list.toArray());           // Expected: [ 0, 1, 3 ]
list.reverse();                                  // reverse in place
console.log(list.toArray());           // Expected: [ 3, 1, 0 ]
console.log(new LinkedList().toArray()); // Expected: []
```

Every operation just rewires `next` pointers, so insert/remove at the head is O(1). Reverse flips each pointer while walking once.
हिंदी: हर operation सिर्फ next pointers बदलता है, और reverse एक ही चक्कर में सब pointers पलट देता है।

## [Q103. Implement Binary Search](../../js-practice/02-implement-build/103-binary-search.md)

**Q.**

Implement `binarySearch(arr, target)` for a SORTED array. Return the index of `target`, or `-1` if not found.

```javascript
binarySearch([1, 3, 5, 7, 9], 7); // 3
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: keep low and high boundaries
// Step 2: check the middle element
// Step 3: move low or high to shrink the range

function binarySearch(arr, target) {
  let low = 0;                              // left boundary
  let high = arr.length - 1;                // right boundary

  while (low <= high) {                     // range still valid
    const mid = Math.floor((low + high) / 2); // middle index
    if (arr[mid] === target) return mid;    // found it
    if (arr[mid] < target) low = mid + 1;   // target is in right half
    else high = mid - 1;                    // target is in left half
  }

  return -1;                                // not found
}

// ============================================
// TEST CASES
// ============================================

console.log(binarySearch([1, 3, 5, 7, 9], 7));   // Expected: 3
console.log(binarySearch([1, 3, 5, 7, 9], 1));   // Expected: 0
console.log(binarySearch([1, 3, 5, 7, 9], 4));   // Expected: -1
console.log(binarySearch([], 5));                // Expected: -1
```

The sorted order lets us decide which half can contain the target, so each step halves the search space: O(log n).
हिंदी: Sorted होने की वजह से पता चल जाता है कि target किस आधे हिस्से में है।

## [Q104. Implement Bubble Sort](../../js-practice/02-implement-build/104-bubble-sort.md)

**Q.**

Implement `bubbleSort(arr)` that sorts numbers in ascending order by repeatedly swapping adjacent elements that are out of order. Do not mutate the input.

```javascript
bubbleSort([5, 2, 9, 1]); // [1, 2, 5, 9]
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: copy the array so the original stays safe
// Step 2: outer loop = passes, inner loop = compare neighbours
// Step 3: stop early if a pass made no swap

function bubbleSort(arr) {
  const a = [...arr];                         // copy, avoid mutating input

  for (let i = 0; i < a.length - 1; i++) {    // each pass
    let swapped = false;                      // track swaps in this pass

    for (let j = 0; j < a.length - 1 - i; j++) { // last i items already sorted
      if (a[j] > a[j + 1]) {                  // out of order?
        [a[j], a[j + 1]] = [a[j + 1], a[j]];  // swap neighbours
        swapped = true;                       // remember we swapped
      }
    }

    if (!swapped) break;                      // already sorted -> stop early
  }

  return a;                                   // sorted copy
}

// ============================================
// TEST CASES
// ============================================

console.log(bubbleSort([5, 2, 9, 1]));     // Expected: [ 1, 2, 5, 9 ]
console.log(bubbleSort([3, 3, 1]));        // Expected: [ 1, 3, 3 ]
console.log(bubbleSort([1, 2, 3]));        // Expected: [ 1, 2, 3 ]
console.log(bubbleSort([]));               // Expected: []
```

Each pass pushes the biggest unsorted element to its final spot. The `swapped` flag gives O(n) on already sorted input.
हिंदी: हर pass में सबसे बड़ा element अपनी सही जगह पहुँच जाता है, swap न हो तो रुक जाते हैं।

## [Q105. Implement Quick Sort](../../js-practice/02-implement-build/105-quick-sort.md)

**Q.**

Implement `quickSort(arr)` that sorts numbers ascending using the divide-and-conquer quick sort algorithm.

```javascript
quickSort([5, 2, 9, 1, 5]); // [1, 2, 5, 5, 9]
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: base case — 0 or 1 items are already sorted
// Step 2: choose pivot and partition into left / equal / right
// Step 3: recursively sort left and right, then join

function quickSort(arr) {
  if (arr.length <= 1) return arr;               // base case

  const pivot = arr[Math.floor(arr.length / 2)]; // pick middle as pivot
  const left = arr.filter(x => x < pivot);       // smaller than pivot
  const equal = arr.filter(x => x === pivot);    // same as pivot (handles duplicates)
  const right = arr.filter(x => x > pivot);      // greater than pivot

  return [...quickSort(left), ...equal, ...quickSort(right)]; // sort sides + join
}

// ============================================
// TEST CASES
// ============================================

console.log(quickSort([5, 2, 9, 1, 5]));   // Expected: [ 1, 2, 5, 5, 9 ]
console.log(quickSort([3, 2, 1]));         // Expected: [ 1, 2, 3 ]
console.log(quickSort([7]));               // Expected: [ 7 ]
console.log(quickSort([]));                // Expected: []
```

After partitioning, the pivot group is already in its final place, so only the two sides need sorting. Splitting evenly gives about log n levels.
हिंदी: Partition के बाद pivot अपनी सही जगह पर होता है, बस दोनों तरफ sort करना बचता है।

## [Q106. Implement Merge Sort](../../js-practice/02-implement-build/106-merge-sort.md)

**Q.**

Implement `mergeSort(arr)` that sorts numbers ascending by splitting the array in halves, sorting each, and merging them.

```javascript
mergeSort([38, 27, 43, 3]); // [3, 27, 38, 43]
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: base case — length <= 1 is already sorted
// Step 2: split in two halves and sort each recursively
// Step 3: merge the two sorted halves

function merge(left, right) {
  const result = [];                          // merged output
  let i = 0, j = 0;                           // pointers for left and right

  while (i < left.length && j < right.length) { // both have items
    if (left[i] <= right[j]) result.push(left[i++]); // smaller from left (<= keeps stable)
    else result.push(right[j++]);             // smaller from right
  }

  return [...result, ...left.slice(i), ...right.slice(j)]; // add leftovers
}

function mergeSort(arr) {
  if (arr.length <= 1) return arr;            // base case

  const mid = Math.floor(arr.length / 2);     // middle index
  const left = mergeSort(arr.slice(0, mid));  // sort left half
  const right = mergeSort(arr.slice(mid));    // sort right half

  return merge(left, right);                  // merge sorted halves
}

// ============================================
// TEST CASES
// ============================================

console.log(mergeSort([38, 27, 43, 3]));   // Expected: [ 3, 27, 38, 43 ]
console.log(mergeSort([5, 1, 5, 2]));      // Expected: [ 1, 2, 5, 5 ]
console.log(mergeSort([1]));               // Expected: [ 1 ]
console.log(mergeSort([]));                // Expected: []
```

Merging two already sorted lists needs only one pass comparing the fronts. There are log n levels of splitting, each costing O(n).
हिंदी: दो sorted lists के सामने वाले elements compare करके एक ही pass में merge हो जाता है।

## [Q107. Implement Call Method](../../js-practice/02-implement-build/107-call-method.md)

**Q.**

Implement `Function.prototype.myCall(context, ...args)` that behaves like `call`: runs the function with `this` set to `context`.

```javascript
function greet(g) { return `${g}, ${this.name}`; }
greet.myCall({ name: 'Aditya' }, 'Hi'); // "Hi, Aditya"
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: handle null/undefined context -> globalThis
// Step 2: attach function under a unique Symbol key
// Step 3: call it as a method, delete key, return result

Function.prototype.myCall = function (context, ...args) {
  context = context == null ? globalThis : Object(context); // wrap primitives, default to global
  const key = Symbol('fn');          // unique key so we never overwrite a real property
  context[key] = this;               // `this` here is the function being called
  const result = context[key](...args); // call as method -> this = context
  delete context[key];               // clean up the temporary property
  return result;                     // return function's result
};

// ============================================
// TEST CASES
// ============================================

function greet(greeting, punct) {
  return `${greeting}, ${this.name}${punct}`;     // uses this.name
}

console.log(greet.myCall({ name: 'Aditya' }, 'Hi', '!'));   // Expected: Hi, Aditya!
console.log(greet.call({ name: 'Aditya' }, 'Hi', '!'));     // Expected: Hi, Aditya!

function sum(a, b) { return a + b; }
console.log(sum.myCall(null, 2, 3));                        // Expected: 5

function type() { return typeof this; }
console.log(type.myCall(5));                                // Expected: object
```

When a function is called as `obj.fn()`, `this` is `obj`. We fake that by temporarily placing the function on the context. A Symbol key prevents name clashes.
हिंदी: `obj.fn()` में this हमेशा obj होता है, हम वही चाल चलते हैं।

## [Q108. Implement Apply Method](../../js-practice/02-implement-build/108-apply-method.md)

**Q.**

Implement `Function.prototype.myApply(context, argsArray)` that works like `apply`: calls the function with `this = context` and arguments taken from an array.

```javascript
Math.max.myApply(null, [1, 5, 3]); // 5
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: default context to globalThis, wrap primitives
// Step 2: attach function under a Symbol key
// Step 3: spread the args array (or none) and call

Function.prototype.myApply = function (context, argsArray) {
  context = context == null ? globalThis : Object(context); // handle null/undefined/primitive
  const key = Symbol('fn');                  // unique temporary key
  context[key] = this;                       // store the function on context
  const result = argsArray == null
    ? context[key]()                         // no args given
    : context[key](...argsArray);            // spread array into arguments
  delete context[key];                       // cleanup
  return result;                             // return the function result
};

// ============================================
// TEST CASES
// ============================================

console.log(Math.max.myApply(null, [1, 5, 3]));       // Expected: 5

function intro(city, job) {
  return `${this.name} - ${city} - ${job}`;           // uses this.name
}
console.log(intro.myApply({ name: 'Aditya' }, ['Delhi', 'Dev'])); // Expected: Aditya - Delhi - Dev

function whoAmI() { return this.id; }
console.log(whoAmI.myApply({ id: 42 }));              // Expected: 42

console.log(intro.apply({ name: 'Native' }, ['X', 'Y'])); // Expected: Native - X - Y
```

Calling `context[key](...)` makes `this` the context. The spread operator turns the array into separate arguments, and `delete` leaves the object untouched.
हिंदी: Spread array को अलग-अलग arguments बना देता है और delete से object साफ़ रहता है।

## [Q109. Implement Bind Method](../../js-practice/02-implement-build/109-bind-method.md)

**Q.**

Implement `Function.prototype.myBind(context, ...boundArgs)` that returns a NEW function with `this` fixed to `context` and some arguments pre-filled. It must also work with `new`.

```javascript
const hi = greet.myBind({ name: 'Aditya' }, 'Hello');
hi('!'); // "Hello Aditya!"
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: remember the original function (this)
// Step 2: return a wrapper that merges bound args + new args
// Step 3: if called with `new`, ignore the bound context

Function.prototype.myBind = function (context, ...boundArgs) {
  const fn = this;                               // original function

  function bound(...newArgs) {
    const isNew = this instanceof bound;         // true when called with `new`
    return fn.apply(
      isNew ? this : context,                    // `new` keeps its own this
      [...boundArgs, ...newArgs]                 // pre-filled + later args
    );
  }

  bound.prototype = Object.create(fn.prototype); // so instances inherit from original
  return bound;                                  // return the new function
};

// ============================================
// TEST CASES
// ============================================

function greet(greeting, punct) {
  return `${greeting} ${this.name}${punct}`;     // uses this.name
}

const hi = greet.myBind({ name: 'Aditya' }, 'Hello'); // bind this + 1st arg
console.log(hi('!'));                            // Expected: Hello Aditya!

const unbound = { name: 'Lost', hi };            // try to override this
console.log(unbound.hi('?'));                    // Expected: Hello Aditya?

function Person(name) { this.name = name; }      // constructor
const BoundPerson = Person.myBind({ ignored: true });
const p = new BoundPerson('Ravi');               // new ignores bound context
console.log(p.name, p instanceof Person);        // Expected: Ravi true
```

The closure keeps `fn`, `context` and `boundArgs` alive. Arrow-free `bound` lets us detect `new` via `instanceof`, matching native behaviour.
हिंदी: Closure में original function और context सुरक्षित रहते हैं, और `new` होने पर context को ignore किया जाता है।

## [Q110. Implement New Keyword](../../js-practice/02-implement-build/110-new-keyword.md)

**Q.**

Implement `myNew(Constructor, ...args)` that behaves like `new Constructor(...args)`.

```javascript
function Person(name) { this.name = name; }
const p = myNew(Person, 'Aditya');
p.name; // "Aditya"
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: create object linked to Constructor.prototype
// Step 2: run Constructor with this = new object
// Step 3: if constructor returned an object, use it; else return our object

function myNew(Constructor, ...args) {
  const obj = Object.create(Constructor.prototype);  // empty object + prototype link
  const result = Constructor.apply(obj, args);       // run constructor with this = obj
  const isObject = result !== null &&
    (typeof result === 'object' || typeof result === 'function'); // returned an object?
  return isObject ? result : obj;                    // object return wins, else our obj
}

// ============================================
// TEST CASES
// ============================================

function Person(name, age) {
  this.name = name;                  // set property on this
  this.age = age;
}
Person.prototype.sayHi = function () { return `Hi ${this.name}`; }; // shared method

const p = myNew(Person, 'Aditya', 25);               // create instance
console.log(p.name, p.age);          // Expected: Aditya 25
console.log(p.sayHi());              // Expected: Hi Aditya
console.log(p instanceof Person);    // Expected: true

function ReturnsObject() { this.a = 1; return { b: 2 }; } // returns custom object
console.log(myNew(ReturnsObject));   // Expected: { b: 2 }

function ReturnsPrimitive() { this.a = 1; return 5; }     // primitive is ignored
console.log(myNew(ReturnsPrimitive)); // Expected: ReturnsPrimitive { a: 1 }
```

`Object.create` sets the prototype chain so methods are inherited. `apply` fills the object via `this`. The return check copies the native rule: only object returns override.
हिंदी: Object.create से prototype जुड़ता है, apply से properties भरती हैं, और सिर्फ object return ही override करता है।

## [Q111. Implement Object.create](../../js-practice/02-implement-build/111-object-create.md)

**Q.**

Implement `myCreate(proto, propsObject?)` that returns a new object whose prototype is `proto`, like `Object.create`.

```javascript
const animal = { speak() { return 'sound'; } };
const dog = myCreate(animal);
dog.speak(); // "sound"
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: validate proto (object, function or null)
// Step 2: create empty function F and set F.prototype = proto
// Step 3: return new F(), then apply optional property descriptors

function myCreate(proto, props) {
  if (proto !== null && typeof proto !== 'object' && typeof proto !== 'function') {
    throw new TypeError('Object prototype may only be an Object or null'); // same as native
  }
  function F() {}                             // temporary empty constructor
  F.prototype = proto;                        // link prototype
  const obj = new F();                        // new object inherits from proto
  if (proto === null) Object.setPrototypeOf(obj, null); // new F() would fall back to Object.prototype
  if (props) Object.defineProperties(obj, props);       // optional descriptors
  return obj;                                 // done
}

// ============================================
// TEST CASES
// ============================================

const animal = { speak() { return `${this.name} makes a sound`; } }; // base object
const dog = myCreate(animal);                  // inherit from animal
dog.name = 'Bruno';                            // own property
console.log(dog.speak());                      // Expected: Bruno makes a sound
console.log(Object.getPrototypeOf(dog) === animal); // Expected: true
console.log(Object.keys(dog));                 // Expected: [ 'name' ]

const bare = myCreate(null);                   // no prototype at all
console.log(Object.getPrototypeOf(bare));      // Expected: null

const withProps = myCreate(animal, { age: { value: 3, enumerable: true } }); // descriptors
console.log(withProps.age);                    // Expected: 3
```

`new F()` always links the new object to `F.prototype`, which we set to `proto`. The constructor does nothing, so only the link matters.
हिंदी: `new F()` हमेशा नए object को `F.prototype` से जोड़ता है, और हमने वही `proto` रखा है।

## [Q112. Implement Array.map](../../js-practice/02-implement-build/112-array-map.md)

**Q.**

Implement `Array.prototype.myMap(callback, thisArg)` that returns a NEW array with the result of calling `callback(item, index, array)` on every element.

```javascript
[1, 2, 3].myMap(x => x * 2); // [2, 4, 6]
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: validate callback
// Step 2: loop and call callback with (item, index, array)
// Step 3: store each result in a new array and return it

Array.prototype.myMap = function (callback, thisArg) {
  if (typeof callback !== 'function') {
    throw new TypeError(`${callback} is not a function`); // same as native
  }
  const result = new Array(this.length);       // keep same length (holes stay holes)
  for (let i = 0; i < this.length; i++) {      // `this` is the array
    if (i in this) {                           // skip empty slots like native map
      result[i] = callback.call(thisArg, this[i], i, this); // item, index, array
    }
  }
  return result;                               // new array
};

// ============================================
// TEST CASES
// ============================================

console.log([1, 2, 3].myMap(x => x * 2));              // Expected: [ 2, 4, 6 ]
console.log(['a', 'b'].myMap((x, i) => x + i));        // Expected: [ 'a0', 'b1' ]
console.log([].myMap(x => x));                         // Expected: []

const arr = [1, 2, 3];
const out = arr.myMap(x => x + 1);
console.log(arr, out);                                 // Expected: [ 1, 2, 3 ] [ 2, 3, 4 ]

console.log([1, 2].myMap(function (x) { return x * this.k; }, { k: 10 })); // Expected: [ 10, 20 ]
```

`this` inside a prototype method is the array itself. `callback.call(thisArg, ...)` supports the optional `this` argument, and `i in this` mimics native handling of sparse arrays.
हिंदी: prototype method में `this` खुद array होता है, इसलिए उस पर loop चला सकते हैं।

## [Q113. Implement Array.filter](../../js-practice/02-implement-build/113-array-filter.md)

**Q.**

Implement `Array.prototype.myFilter(callback, thisArg)` that returns a NEW array containing only the items for which `callback(item, index, array)` returns a truthy value.

```javascript
[1, 2, 3, 4].myFilter(x => x % 2 === 0); // [2, 4]
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: validate callback
// Step 2: loop and test every present item
// Step 3: push item into result when callback is truthy

Array.prototype.myFilter = function (callback, thisArg) {
  if (typeof callback !== 'function') {
    throw new TypeError(`${callback} is not a function`); // same as native
  }
  const result = [];                           // output array
  for (let i = 0; i < this.length; i++) {      // walk the array
    if (i in this && callback.call(thisArg, this[i], i, this)) { // present + truthy
      result.push(this[i]);                    // keep the ORIGINAL item
    }
  }
  return result;                               // filtered copy
};

// ============================================
// TEST CASES
// ============================================

console.log([1, 2, 3, 4].myFilter(x => x % 2 === 0));          // Expected: [ 2, 4 ]
console.log(['a', '', 'b'].myFilter(Boolean));                 // Expected: [ 'a', 'b' ]
console.log([5, 6, 7].myFilter((x, i) => i > 0));              // Expected: [ 6, 7 ]
console.log([1, 2].myFilter(x => x > 10));                     // Expected: []

const users = [{ n: 'A', age: 20 }, { n: 'B', age: 15 }];
console.log(users.myFilter(u => u.age >= 18));                 // Expected: [ { n: 'A', age: 20 } ]
```

The callback acts as a yes/no test. We push the original item (not the callback result), so the output keeps the original values and references.
हिंदी: Callback सिर्फ हाँ/ना बताता है, और हम original item ही result में डालते हैं।

## [Q114. Implement Array.reduce](../../js-practice/02-implement-build/114-array-reduce.md)

**Q.**

Implement `Array.prototype.myReduce(callback, initialValue)` that folds an array into a single value. Callback gets `(acc, item, index, array)`.

```javascript
[1, 2, 3].myReduce((a, b) => a + b, 0); // 6
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: validate callback
// Step 2: decide start index and initial accumulator
// Step 3: loop and update accumulator, then return it

Array.prototype.myReduce = function (callback, initialValue) {
  if (typeof callback !== 'function') {
    throw new TypeError(`${callback} is not a function`); // same as native
  }
  let acc;                                      // accumulator
  let start;                                    // first index to process
  if (arguments.length >= 2) {                  // initial value was provided (even undefined)
    acc = initialValue;
    start = 0;
  } else {
    if (this.length === 0) {
      throw new TypeError('Reduce of empty array with no initial value'); // native error
    }
    acc = this[0];                              // first item is the start value
    start = 1;                                  // skip it in loop
  }
  for (let i = start; i < this.length; i++) {   // walk remaining items
    if (i in this) acc = callback(acc, this[i], i, this); // update accumulator
  }
  return acc;                                   // final single value
};

// ============================================
// TEST CASES
// ============================================

console.log([1, 2, 3].myReduce((a, b) => a + b, 0));        // Expected: 6
console.log([1, 2, 3].myReduce((a, b) => a * b));           // Expected: 6
console.log([[1], [2, 3]].myReduce((a, b) => a.concat(b), [])); // Expected: [ 1, 2, 3 ]
console.log(['a', 'b', 'a'].myReduce((m, x) => ({ ...m, [x]: (m[x] || 0) + 1 }), {})); // Expected: { a: 2, b: 1 }

try { [].myReduce((a, b) => a + b); }                       // empty + no initial
catch (e) { console.log(e.message); }                       // Expected: Reduce of empty array with no initial value
```

`arguments.length` tells us whether an initial value was truly passed, even if it was `undefined`. Starting at index 1 avoids using the first item twice.
हिंदी: `arguments.length` से पता चलता है कि initial value दी गई या नहीं, और बिना दिए पहला item ही शुरुआत बनता है।

## [Q115. Implement Array.forEach](../../js-practice/02-implement-build/115-array-foreach.md)

**Q.**

Implement `Array.prototype.myForEach(callback, thisArg)` that calls `callback(item, index, array)` for every element and returns `undefined`.

```javascript
[1, 2].myForEach(x => console.log(x)); // 1, 2
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: validate callback
// Step 2: loop over present items
// Step 3: call callback with thisArg, return nothing

Array.prototype.myForEach = function (callback, thisArg) {
  if (typeof callback !== 'function') {
    throw new TypeError(`${callback} is not a function`); // same as native
  }
  const len = this.length;                       // length is fixed at start (like native)
  for (let i = 0; i < len; i++) {                // visit every index
    if (i in this) {                             // skip holes in sparse arrays
      callback.call(thisArg, this[i], i, this);  // item, index, array
    }
  }
  // no return -> undefined
};

// ============================================
// TEST CASES
// ============================================

[10, 20].myForEach((x, i) => console.log(i, x));   // Expected: 0 10  then  1 20

const sum = { total: 0 };                          // object to collect into
[1, 2, 3].myForEach(function (x) { this.total += x; }, sum); // thisArg = sum
console.log(sum.total);                            // Expected: 6

console.log([1, 2].myForEach(x => x));             // Expected: undefined

const sparse = [1, , 3];                           // has an empty slot
const seen = [];
sparse.myForEach(x => seen.push(x));
console.log(seen);                                 // Expected: [ 1, 3 ]
```

`forEach` only runs side effects, so it returns nothing. Reading `length` once and checking `i in this` copies the native behaviour for sparse arrays.
हिंदी: forEach सिर्फ काम करवाता है, कुछ लौटाता नहीं, और खाली slots को छोड़ देता है।

## [Q116. Implement Array.find](../../js-practice/02-implement-build/116-array-find.md)

**Q.**

Implement `Array.prototype.myFind(callback, thisArg)` that returns the FIRST element for which `callback(item, index, array)` is truthy, otherwise `undefined`.

```javascript
[5, 12, 8].myFind(x => x > 10); // 12
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: validate callback
// Step 2: loop from the start
// Step 3: return first item that passes, else undefined

Array.prototype.myFind = function (callback, thisArg) {
  if (typeof callback !== 'function') {
    throw new TypeError(`${callback} is not a function`); // same as native
  }
  for (let i = 0; i < this.length; i++) {        // find visits holes too (as undefined)
    if (callback.call(thisArg, this[i], i, this)) { // truthy -> found
      return this[i];                            // return the item (not index)
    }
  }
  return undefined;                              // nothing matched
};

// ============================================
// TEST CASES
// ============================================

console.log([5, 12, 8].myFind(x => x > 10));                 // Expected: 12
console.log([5, 12, 8].myFind(x => x > 100));                // Expected: undefined
console.log([1, 2, 3].myFind((x, i) => i === 1));            // Expected: 2

const users = [{ id: 1, n: 'A' }, { id: 2, n: 'B' }];
console.log(users.myFind(u => u.id === 2));                  // Expected: { id: 2, n: 'B' }
console.log([0, 1].myFind(x => x === 0));                    // Expected: 0
```

An early `return` exits the loop at the first match, so it is faster than `filter()[0]`. The function returns the element itself, unlike `findIndex`.
हिंदी: Early return से पहला match मिलते ही loop रुक जाता है, इसलिए यह `filter()[0]` से तेज़ है।

## [Q117. Implement Array.flat](../../js-practice/02-implement-build/117-array-flat.md)

**Q.**

Implement `Array.prototype.myFlat(depth = 1)` that flattens nested arrays up to the given depth. `Infinity` flattens everything.

```javascript
[1, [2, [3]]].myFlat();         // [1, 2, [3]]
[1, [2, [3]]].myFlat(Infinity); // [1, 2, 3]
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: default depth is 1
// Step 2: loop items; recurse into arrays while depth > 0
// Step 3: collect everything into one result array

Array.prototype.myFlat = function (depth = 1) {
  const result = [];                             // flattened output
  for (let i = 0; i < this.length; i++) {        // walk the array
    if (!(i in this)) continue;                  // flat() removes holes
    const item = this[i];                        // current item
    if (Array.isArray(item) && depth > 0) {      // nested and allowed to go deeper
      result.push(...item.myFlat(depth - 1));    // flatten one level less
    } else {
      result.push(item);                         // keep as is
    }
  }
  return result;                                 // new array
};

// ============================================
// TEST CASES
// ============================================

console.log([1, [2, [3, [4]]]].myFlat());            // Expected: [ 1, 2, [ 3, [ 4 ] ] ]
console.log([1, [2, [3, [4]]]].myFlat(2));           // Expected: [ 1, 2, 3, [ 4 ] ]
console.log([1, [2, [3, [4]]]].myFlat(Infinity));    // Expected: [ 1, 2, 3, 4 ]
console.log([1, 2, 3].myFlat());                     // Expected: [ 1, 2, 3 ]
console.log([1, , 3].myFlat());                      // Expected: [ 1, 3 ]
console.log([[1], [2]].myFlat(0));                   // Expected: [ [ 1 ], [ 2 ] ]
```

Each recursive call handles one level and reduces `depth`. When depth hits 0, nested arrays are kept untouched. `Infinity - 1` is still `Infinity`, so it goes all the way.
हिंदी: हर recursion में depth घटती है, 0 होने पर nested arrays वैसे ही रहते हैं।

## [Q118. Implement JSON.stringify](../../js-practice/02-implement-build/118-json-stringify.md)

**Q.**

Implement `myStringify(value)` that converts a JS value to a JSON string (no indent/replacer needed). Follow native rules for `undefined`, functions, `NaN`, arrays and nested objects.

```javascript
myStringify({ a: 1, b: [true, null] }); // '{"a":1,"b":[true,null]}'
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: handle primitives (string, number, boolean, null)
// Step 2: undefined / function / symbol -> undefined (skipped)
// Step 3: arrays and objects -> recurse and join with commas

function myStringify(value) {
  if (value === null) return 'null';                       // null stays null
  if (typeof value === 'string') return `"${value.replace(/\\/g, '\\\\').replace(/"/g, '\\"')}"`; // quote + escape
  if (typeof value === 'number') return Number.isFinite(value) ? String(value) : 'null'; // NaN/Infinity -> null
  if (typeof value === 'boolean') return String(value);    // true / false
  if (value === undefined || typeof value === 'function' || typeof value === 'symbol') {
    return undefined;                                      // not representable
  }
  if (typeof value.toJSON === 'function') return myStringify(value.toJSON()); // e.g. Date

  if (Array.isArray(value)) {
    const items = value.map(v => {
      const s = myStringify(v);                            // stringify each item
      return s === undefined ? 'null' : s;                 // unsupported -> null in arrays
    });
    return `[${items.join(',')}]`;                         // [a,b,c]
  }

  const pairs = [];                                        // "key":value pairs
  for (const key of Object.keys(value)) {                  // own enumerable keys only
    const s = myStringify(value[key]);                     // stringify the value
    if (s !== undefined) pairs.push(`"${key}":${s}`);      // skip unsupported values
  }
  return `{${pairs.join(',')}}`;                           // {k:v,k:v}
}

// ============================================
// TEST CASES
// ============================================

console.log(myStringify({ a: 1, b: [true, null] }));       // Expected: {"a":1,"b":[true,null]}
console.log(myStringify('hi "x"'));                        // Expected: "hi \"x\""
console.log(myStringify([undefined, () => 1, NaN]));       // Expected: [null,null,null]
console.log(myStringify({ a: undefined, b: () => 1, c: 2 })); // Expected: {"c":2}
console.log(myStringify(undefined));                       // Expected: undefined
console.log(myStringify({ d: new Date(0) }));              // Expected: {"d":"1970-01-01T00:00:00.000Z"}
console.log(myStringify({ a: [1, { b: 2 }] }) === JSON.stringify({ a: [1, { b: 2 }] })); // Expected: true
```

Recursion mirrors the nested shape of data, and each branch follows the JSON spec rules. `toJSON` support makes `Date` work like the native version.
हिंदी: Recursion data की nested बनावट को follow करता है और हर type के लिए JSON के नियम लगाता है।

## [Q119. Implement JSON.parse (Basic)](../../js-practice/02-implement-build/119-json-parse.md)

**Q.**

Implement `myParse(str)` that converts a JSON string into a JS value: objects, arrays, strings, numbers, `true`, `false`, `null`. Throw `SyntaxError` for bad input. (Do not use `JSON.parse` or `eval`.)

```javascript
myParse('{"a":[1,2,{"b":null}]}'); // { a: [1, 2, { b: null }] }
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: keep position i and helper to skip whitespace
// Step 2: parseValue looks at the current char and dispatches
// Step 3: objects/arrays call parseValue recursively

function myParse(str) {
  let i = 0;                                              // current position
  const fail = () => { throw new SyntaxError(`Unexpected token ${str[i] ?? 'end'} at position ${i}`); }; // error helper
  const ws = () => { while (i < str.length && /\s/.test(str[i])) i++; }; // skip whitespace

  function parseValue() {
    ws();                                                 // ignore spaces
    const c = str[i];                                     // current char
    if (c === '{') return parseObject();                  // object
    if (c === '[') return parseArray();                   // array
    if (c === '"') return parseString();                  // string
    if (str.startsWith('true', i)) { i += 4; return true; }   // literal true
    if (str.startsWith('false', i)) { i += 5; return false; } // literal false
    if (str.startsWith('null', i)) { i += 4; return null; }   // literal null
    return parseNumber();                                 // else must be number
  }

  function parseString() {
    i++;                                                  // skip opening quote
    let out = '';                                         // collected characters
    const esc = { n: '\n', t: '\t', r: '\r', b: '\b', f: '\f', '"': '"', '\\': '\\', '/': '/' }; // escapes
    while (str[i] !== '"') {                              // until closing quote
      if (i >= str.length) fail();                        // string never closed
      if (str[i] === '\\') {                              // escape sequence
        i++;
        if (str[i] === 'u') { out += String.fromCharCode(parseInt(str.slice(i + 1, i + 5), 16)); i += 5; continue; } // \uXXXX
        if (!(str[i] in esc)) fail();                     // unknown escape
        out += esc[str[i++]];                             // mapped char
      } else out += str[i++];                             // normal char
    }
    i++;                                                  // skip closing quote
    return out;
  }

  function parseNumber() {
    const m = /^-?\d+(\.\d+)?([eE][+-]?\d+)?/.exec(str.slice(i)); // number pattern
    if (!m) fail();                                       // not a number
    i += m[0].length;                                     // move past it
    return Number(m[0]);                                  // convert text to number
  }

  function parseArray() {
    i++;                                                  // skip [
    const arr = [];                                       // result
    ws();
    if (str[i] === ']') { i++; return arr; }              // empty array
    while (true) {
      arr.push(parseValue());                             // read one item
      ws();
      if (str[i] === ',') { i++; continue; }              // next item
      if (str[i] === ']') { i++; return arr; }            // end of array
      fail();                                             // anything else is invalid
    }
  }

  function parseObject() {
    i++;                                                  // skip {
    const obj = {};                                       // result
    ws();
    if (str[i] === '}') { i++; return obj; }              // empty object
    while (true) {
      ws();
      if (str[i] !== '"') fail();                         // keys must be strings
      const key = parseString();                          // read key
      ws();
      if (str[i++] !== ':') fail();                       // colon required
      obj[key] = parseValue();                            // read value
      ws();
      if (str[i] === ',') { i++; continue; }              // next pair
      if (str[i] === '}') { i++; return obj; }            // end of object
      fail();
    }
  }

  const result = parseValue();                            // parse whole input
  ws();
  if (i < str.length) fail();                             // junk after value
  return result;
}

// ============================================
// TEST CASES
// ============================================

console.log(myParse('{"a":[1,2,{"b":null}]}'));   // Expected: { a: [ 1, 2, { b: null } ] }
console.log(myParse(' [true, false, -3.5e1] '));  // Expected: [ true, false, -35 ]
console.log(myParse('"he said \\"hi\\""'));       // Expected: he said "hi"
console.log(myParse('{}'), myParse('[]'));        // Expected: {} []
try { myParse('{"a":}'); } catch (e) { console.log(e.name); } // Expected: SyntaxError
try { myParse('[1,2'); } catch (e) { console.log(e.name); }   // Expected: SyntaxError
```

JSON grammar is recursive, so one function per grammar rule maps neatly to code. The index `i` moves forward only, giving O(n) time.
हिंदी: JSON की बनावट recursive है, इसलिए हर नियम के लिए एक function बनाना आसान रहता है।

## [Q120. Implement deepFreeze](../../js-practice/02-implement-build/120-deep-freeze.md)

**Q.**

Implement `deepFreeze(obj)` that makes an object and ALL nested objects/arrays immutable. `Object.freeze` alone only freezes the first level.

```javascript
const o = deepFreeze({ a: { b: 1 } });
o.a.b = 2; // ignored (or TypeError in strict mode)
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: freeze the current object
// Step 2: loop over all own keys (including symbols)
// Step 3: recursively freeze object/function values (skip already frozen)

function deepFreeze(obj) {
  if (obj === null || (typeof obj !== 'object' && typeof obj !== 'function')) {
    return obj;                                   // primitives are already immutable
  }
  if (Object.isFrozen(obj)) return obj;           // already frozen -> stops cycles too
  Object.freeze(obj);                             // freeze current level FIRST
  for (const key of Reflect.ownKeys(obj)) {       // string + symbol keys, even non-enumerable
    deepFreeze(obj[key]);                         // freeze nested value
  }
  return obj;                                     // return same object
}

// ============================================
// TEST CASES
// ============================================

const config = deepFreeze({ api: { url: 'x', tags: ['a', 'b'] }, port: 80 });

config.port = 99;                                 // silently ignored (sloppy mode)
config.api.url = 'y';                             // nested also ignored
try { config.api.tags.push('c'); } catch (e) { console.log(e.constructor.name); } // Expected: TypeError
console.log(config.port, config.api.url);         // Expected: 80 x
console.log(Object.isFrozen(config.api.tags));    // Expected: true

const shallow = Object.freeze({ inner: { n: 1 } });  // only top level frozen
shallow.inner.n = 2;                              // this works!
console.log(shallow.inner.n);                     // Expected: 2

const cyc = { name: 'c' }; cyc.self = cyc;        // circular reference
console.log(Object.isFrozen(deepFreeze(cyc)));    // Expected: true
```

Freezing before recursing plus the `isFrozen` check prevents infinite loops on circular references. `Reflect.ownKeys` also covers symbol and non-enumerable keys.
हिंदी: पहले freeze करने और isFrozen जाँचने से circular reference में भी infinite loop नहीं बनता।
