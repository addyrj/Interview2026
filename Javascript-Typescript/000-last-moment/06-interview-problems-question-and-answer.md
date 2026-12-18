# Interview Problems Q&A

## Important scenario Q&A

**Q. How would you test a debouncer that supports cancellation?**

**A.** Use fake time, assert only the latest eligible call executes, and cancel pending work before advancing time. Test the same instance again after cancellation.

## [166. Reverse a String](../06-interview-problems/166-reverse-a-string.md)

**Q1. What is the simplest way to reverse a string in JavaScript?**

**A.** `str.split("").reverse().join("")`. It turns the string into an array of characters, reverses the array in place, and joins the characters back into one string. It runs in O(n) time and O(n) space.

**Q2. Why can `split("")` be wrong for interviews?**

**A.** `split("")` splits by UTF-16 code units. Emoji and some other characters use two code units (a surrogate pair), so reversing them separately produces invalid text. Use `[...str]` or `Intl.Segmenter` when the input can contain emoji or accents.

**Q3. Is a string reversal in-place possible?**

**A.** No. Strings are immutable, so any "in-place" change is impossible. You must build a new string. If you need in-place behaviour, work on an array of characters and join at the end.

**Q4. What is the time and space complexity?**

**A.** Time is O(n) because every character is visited once. Space is O(n) because the array or the new string holds n characters. A two-pointer swap on an array still needs O(n) space because the input array itself is a copy.

**Q5. What is the difference between a code unit, a code point, and a grapheme?**

**A.** A code unit is one 16-bit unit in a JavaScript string. A code point is one Unicode character, which may be one or two code units. A grapheme is what a user sees as one character, which may be several code points (for example `e` + combining accent). `split("")` uses code units, spread uses code points, and `Intl.Segmenter` uses graphemes.

**Q. Tricky interview question**

```javascript
// What will each line print?
let s = "abc";                       // a string
const r = s.split("").reverse();     // r is an array: ["c", "b", "a"]
s = s + r;                           // string + array: array is converted to text
console.log(s);                      // ?
console.log(s.length);               // ?
console.log(typeof r);               // ?
```

**A.**

```
abcc,b,a      ← "abc" + String(["c","b","a"]) = "abc" + "c,b,a"
8             ← "abcc,b,a" has 8 characters (3 + 5)
object        ← reverse() returns an array, not a string
```
Explanation: `reverse()` never returns a string. When `+` meets a string and an array, the array is converted with `String()`, which joins its elements with commas. So the result looks like a reversed string but is actually `"abc"` followed by `"c,b,a"`. The fix is `.reverse().join("")`.

## [167. Check Palindrome](../06-interview-problems/167-check-palindrome.md)

**Q1. What is a palindrome in an interview context?**

**A.** Text that reads the same forwards and backwards after normalization. Normalization usually means lowercase and removing non-alphanumeric characters, so "Race car" is a palindrome.

**Q2. What is the two-pointer technique and why is it useful here?**

**A.** Put one pointer at the start and one at the end, compare them, and move both inward. It needs no reversed copy, stops at the first mismatch, and runs in O(n) time.

**Q3. What is the time and space complexity of the basic version?**

**A.** Time is O(n) for the cleaning and the reverse. Space is O(n) because the cleaned string and its reversed array are both new copies of the input.

**Q4. How do you handle non-English letters?**

**A.** Use a Unicode-aware regex such as `/[\p{L}\p{N}]/u`. An ASCII-only pattern like `[^a-z0-9]` removes Hindi, Tamil, or Chinese letters and gives wrong answers.

**Q5. What edge cases should you mention?**

**A.** Empty string (palindrome), single character (palindrome), only punctuation (empty after cleaning, so palindrome), numbers (convert with `String()`), and null or objects (throw a clear error).

**Q. Tricky interview question**

```javascript
// What will each line print?
const word = "stop";                               // a string
const chars = word.split("");                       // ["s", "t", "o", "p"]
const back = chars.reverse();                       // reverse() mutates chars AND returns it
console.log(back === chars);                        // ?
console.log(word.split("").reverse().join("") === "pots"); // ?
console.log(word === "stop");                       // ?
console.log(word.split("").reverse().join("") === word);  // ?
```

**A.**

```
true     ← reverse() changed the array in place and returned the same object
true     ← "stop" reversed by join is "pots"
true     ← strings are immutable, so word is still "stop"
false    ← "pots" is not equal to "stop", so "stop" is not a palindrome
```
Explanation: `Array.prototype.reverse` mutates the array and returns a reference to it, so `back === chars` is `true`. Strings never change, which is why `word` is still `"stop"`. The palindrome test compares the reversed text with the original, and they differ.

## [168. Find Duplicate in Array](../06-interview-problems/168-find-duplicate-in-array.md)

**Q1. What is the simplest correct way to find duplicates?**

**A.** Use a `Set`. Loop through the array, check `seen.has(value)`, and add the value if it is new. It takes O(n) time and O(n) space.

**Q2. Why is the nested-loop approach slower?**

**A.** Comparing every pair takes O(n²) comparisons. For 10,000 items that is about 50 million comparisons, while the Set approach needs about 10,000 lookups.

**Q3. What is the difference between returning the first duplicate and all duplicates?**

**A.** The first duplicate stops as soon as a repeat is found, so it can exit early. All duplicates must scan the whole array, usually with a `Map` of counts, and then filter the counts that are greater than 1.

**Q4. How do `Set` and `Map` handle NaN and mixed types?**

**A.** Both use SameValueZero. `NaN` is considered equal to `NaN`, while `1` and `"1"` are different keys. Plain objects convert keys to strings, which breaks this.

**Q5. Is there an O(1) space solution for arrays of numbers from 1 to n?**

**A.** Yes. For values in the range 1 to n, you can mark visited positions by negating the value at index `|value| - 1`, or use cycle detection (Floyd's algorithm), as in LeetCode 287. These tricks need the value range to be known, so they are not general.

**Q. Tricky interview question**

```javascript
// What will each line print?
const nums = [1, "1", 1, NaN, NaN];                 // mixed types and NaN
const seen = new Set();                             // remember values
const dups = [];                                    // collect duplicates
for (const n of nums) {                             // one pass
  if (seen.has(n)) dups.push(n);                    // already seen → duplicate
  else seen.add(n);                                 // otherwise remember it
}
console.log(dups);                                  // ?
console.log(seen.size);                             // ?
console.log(NaN === NaN);                           // ?
```

**A.**

```
[ 1, NaN ]   ← the second 1 and the second NaN are duplicates; "1" is not a repeat of 1
3            ← the Set holds 1, "1", and NaN
false        ← NaN is the only value not equal to itself with ===
```
Explanation: `Set` uses the SameValueZero rule. It compares by type and value, so `1` and `"1"` are different, and `NaN` equals `NaN`. The `===` operator follows different rules, which is why `NaN === NaN` is `false`. Knowing the difference between these rules is a common interview check.

## [169. Flatten Nested Array](../06-interview-problems/169-flatten-nested-array.md)

**Q1. Why use recursion for flatten, and when is it risky?**

**A.** Recursion matches the shape of nested data, so the code is short and easy to read. It is risky for very deep nesting, because each level adds a call frame and the stack can overflow. An explicit stack avoids that limit.

**Q2. How do you flatten only one level?**

**A.** Use the depth argument in the advanced version, or call `arr.flat(1)`. In the recursive version, pass the level down and stop opening arrays when the level reaches the limit.

**Q3. What is the difference between `flat()` and `flatMap()`?**

**A.** `flat()` flattens an existing array. `flatMap(fn)` maps each item with `fn` and then flattens one level. Use `flatMap` when each item expands into several results, such as splitting sentences into words.

**Q4. Why does the stack version push children in reverse?**

**A.** A stack is last in, first out. Pushing children from last to first makes the first child the next one popped, so the original left-to-right order is kept.

**Q5. What is the time complexity?**

**A.** O(n), where n is the total number of values and arrays. Every node is visited once. The output and the stack together use O(n) space in the worst case.

**Q. Tricky interview question**

```javascript
const arr = [1, [2, [3, [4]]]];
console.log(JSON.stringify(arr.flat()));                    // ?
console.log(JSON.stringify(arr.flat(2)));                   // ?
console.log([, "a"].flat().length);                         // ?
console.log(JSON.stringify([].concat(...[[1], [2, [3]]]))); // ?
```

**A.**

```
[1,2,[3,[4]]]   ← flat() opens one level by default: 2 and [3,[4]] move up, [4] stays inside
[1,2,3,[4]]     ← flat(2) opens two levels: [4] is still one level too deep
1               ← flat() removes holes, so the sparse [, "a"] has only one real value
[1,2,[3]]       ← spread gives two arguments; concat opens one level of each: 2 and [3] move up
```
The trap is that `flat()` and `concat` both open only one level by default, and that `flat` removes holes while `for...of` does not. Explain the depth argument instead of just giving the numbers.

## [170. Deep Clone an Object](../06-interview-problems/170-deep-clone-an-object.md)

**Q1. What is the difference between a shallow copy and a deep copy?**

**A.** A shallow copy copies the first level only, so nested objects are shared. A deep copy copies every level, so the copy shares no mutable objects with the original.

**Q2. Why does a deep clone need a WeakMap or a Set of seen objects?**

**A.** Circular references make the walk loop forever. Remembering which objects were already copied lets the clone return the existing copy at the second visit, so the cycle is preserved.

**Q3. What does `structuredClone` support, and what does it not?**

**A.** It supports plain objects, arrays, Date, Map, Set, RegExp, typed arrays and cycles. It does not copy functions, class prototypes or DOM nodes. It throws a `DataCloneError` for functions.

**Q4. Why not use JSON for deep cloning?**

**A.** JSON drops `undefined` and functions, turns Dates into strings, turns `NaN` and `Infinity` into `null`, does not keep Map or Set, and throws on cycles.

**Q5. What is the time complexity of a deep clone?**

**A.** O(n), where n is the number of values reachable from the input. Every value is visited once. The extra space is the copy itself plus the map of seen objects.

**Q. Tricky interview question**

```javascript
const a = { n: 1, inner: { m: 2 } };
const b = { ...a };                              // shallow copy
b.inner.m = 99;                                  // change through the copy
console.log(a.inner.m);                          // ?

const c = JSON.parse(JSON.stringify({ d: new Date(0), u: undefined, n: NaN })); // ?
console.log(typeof c.d, c.u, c.n);               // ?
```

**A.**

```
99                     ← the spread copied only the top level, so inner is still shared
string undefined null  ← JSON turned the Date into text, removed u (so c.u is undefined), and turned NaN into null
```
Explain both traps: shallow copies share nested objects, and the JSON trick loses types. Interviewers want you to name these two limits, not only write the code.

## [171. Implement debounce](../06-interview-problems/171-implement-debounce.md)

**Q1. What is the difference between debounce and throttle?**

**A.** Debounce waits for a pause and runs once at the end. Throttle runs at most once per interval while events keep coming. Use debounce for search and autosave; use throttle for scroll and drag.

**Q2. Why use `clearTimeout` and not a flag?**

**A.** `clearTimeout` cancels the timer that is already scheduled, so the old call never runs. A flag would still need a timer to know when to run.

**Q3. Why must the wrapper be a normal function and not an arrow function?**

**A.** A normal function receives `this` from how it is called, so `obj.method = debounce(fn)` keeps the right object. An arrow function takes `this` from where it was written.

**Q4. What does the leading option do?**

**A.** It runs the function on the first call of a burst, right away. The trailing call still runs at the end if more calls came in. Use it when the first action must feel instant, such as a "save" button.

**Q5. What is the time complexity of debounce?**

**A.** O(1) per call. Each call does one `clearTimeout` and one `setTimeout`. The function itself is not run until the timer fires.

**Q. Tricky interview question**

```javascript
function debounce(fn, wait) {                // basic debounce, so this block runs alone
  let timer = null;
  return function (...args) {
    clearTimeout(timer);
    timer = setTimeout(() => fn.apply(this, args), wait);
  };
}
const log = debounce((x) => console.log("run", x), 30);
log(1);
setTimeout(() => log(2), 10);                    // arrives before the first timer ends
setTimeout(() => log(3), 60);                    // arrives after the quiet period
// What is printed, and in what order?
```

**A.**

```
run 2   ← at about 40 ms (30 ms after the call at 10 ms); the call at 0 ms was replaced
run 3   ← at about 90 ms (30 ms after the call at 60 ms), a separate burst
```
Each burst is separate. The call with `1` never runs, because `2` replaced it before its timer ended. The call with `3` starts a new burst, so it runs on its own. Mention that the exact times depend on the timer, but the order and values are fixed.

## [172. Implement throttle](../06-interview-problems/172-implement-throttle.md)

**Q1. What is the difference between throttle and debounce?**

**A.** Throttle runs regularly, at most once per window, while calls keep coming. Debounce runs once, after calls stop. Use throttle for scroll and drag, and debounce for search and autosave.

**Q2. Why does the advanced version schedule only one trailing timer?**

**A.** More than one timer would run the function several times. Keeping one timer and replacing the saved arguments means the final state is applied once.

**Q3. Why is `Date.now()` used instead of a counter?**

**A.** The window is defined by time, not by the number of calls. `Date.now()` gives the time in ms, so the window works whatever the call rate is.

**Q4. Where is throttle used on the server?**

**A.** As rate limiting. An Express middleware keeps the last allowed time per client and rejects calls inside the window with HTTP 429. Production systems often use a token bucket, but the idea is the same.

**Q5. What is the time complexity?**

**A.** O(1) per call. Each call reads the clock, compares numbers, and maybe sets or clears one timer.

**Q. Tricky interview question**

```javascript
function throttle(fn, wait) {                // compact trailing throttle, so this block runs alone
  let last = 0, timer = null, args;
  return (...a) => {
    args = a;
    const remaining = wait - (Date.now() - last);
    if (remaining <= 0) { last = Date.now(); fn(...args); }
    else if (!timer) timer = setTimeout(() => { timer = null; last = Date.now(); fn(...args); }, remaining);
  };
}
const f = throttle((x) => console.log("f", x), 100);
f("a");                                      // at time 0
f("b");                                      // at time 0 as well
setTimeout(() => f("c"), 150);               // at time 150
setTimeout(() => f("d"), 160);               // at time 160
// What is printed, and when?
```

**A.**

```
f a   ← at 0 ms: the first call runs immediately
f b   ← at about 100 ms: the trailing call runs with the latest saved argument of that window
f d   ← at about 200 ms: the window that started at 100 ms still has 100 ms left when c (150 ms)
        arrives, so c is saved as the trailing argument; d (160 ms) replaces it, so c is never printed
```
The key point is that `c` is dropped, not run. The trailing run at 100 ms starts a new window that lasts until 200 ms, so both `c` and `d` wait for it, and only the latest one (`d`) is printed. Students often forget that a trailing run also starts a new window.

## [173. Implement memoization](../06-interview-problems/173-implement-memoization.md)

**Q1. What makes a function safe to memoize?**

**A.** It must be pure: the same arguments always give the same result, and it must not depend on time, random numbers, or outside state. Memoizing `Date.now()` returns a stale time.

**Q2. Why does the advanced version delete and re-insert a key on a hit?**

**A.** A `Map` keeps insertion order. Re-inserting moves the key to the end, so the first key is always the least recently used. That gives a simple LRU cache.

**Q3. What is the difference between memoization and caching?**

**A.** Memoization is caching the result of a function for given inputs. Caching is the broader idea and can cover HTTP responses, database rows and files, with expiry rules that memoization often does not need.

**Q4. How do you memoize a recursive function such as Fibonacci?**

**A.** Make the recursive calls go through the memoized function. Then each smaller value is computed once, and the work changes from exponential to linear.

**Q5. What is the time and space complexity?**

**A.** O(1) average time per call for a Map lookup, plus the cost of building the key. Space is O(maxSize) in the advanced version, or unbounded in the basic version.

**Q. Tricky interview question**

```javascript
function memoize(fn) {                       // basic memoize (JSON keys keep types), so this block runs alone
  const cache = new Map();
  return (...args) => {
    const key = JSON.stringify(args);
    if (!cache.has(key)) cache.set(key, fn(...args));
    return cache.get(key);
  };
}
let count = 0;
const add = memoize((a, b) => { count++; return a + b; });
console.log(add(1, 2), add("1", 2), count);
console.log(add(1, 2), add(1, 2), count);
```

**A.**

```
3 12 2   ← add(1,2) runs (count 1); add("1",2) is a different key (count 2), and "1" + 2 is "12"
3 3 2    ← both calls with (1,2) come from the cache, so count stays 2
```
Two traps: `JSON.stringify` keeps types (`1` and `"1"` are different keys), and a cache hit does not run the body, so the counter does not change. Students who expect `"12"` to be `3` or the counter to be `3` have usually forgotten one of these.

## [174. Implement Promise.all](../06-interview-problems/174-implement-promiseall.md)

**Q1. What does `Promise.all` return when the input is empty?**

**A.** A promise that resolves with an empty array right away.

**Q2. Why must the result be stored by index?**

**A.** Promises finish in any order. Storing each result at its input index keeps the output in the same order as the input.

**Q3. How is `Promise.all` different from `Promise.allSettled`?**

**A.** `Promise.all` rejects on the first failure. `Promise.allSettled` waits for every item and returns an object for each one with `status` as `fulfilled` or `rejected`.

**Q4. Why wrap items with `Promise.resolve`?**

**A.** It turns plain values and thenables into promises, so one code path handles both. Without it, a plain value has no `.then` method.

**Q5. What is the time complexity?**

**A.** O(n) to subscribe to n items and collect n results. The total waiting time is the slowest item, not the sum of all items, because they run at the same time.

**Q. Tricky interview question**

```javascript
const p1 = Promise.resolve("first");
const p2 = new Promise((_, reject) => reject(new Error("boom")));
const p3 = new Promise((resolve) => setTimeout(() => resolve("late"), 10));

Promise.all([p1, p2, p3])
  .then((v) => console.log("resolved", v))
  .catch((e) => console.log("rejected", e.message));

Promise.all([p1, p3]).then((v) => console.log("second", v));
```

**A.**

```
rejected boom     ← p2 rejects right away, so the first Promise.all rejects with "boom"
second [ 'first', 'late' ]  ← the second batch has no failing item, so it waits 10 ms and resolves
```
The rejection of `p3` in the first batch never matters, since `p3` resolves. The trap is that a failed item rejects the whole batch right away, even if other items are still pending. Use `Promise.allSettled` when you need every outcome.

## [175. Implement Promise.race](../06-interview-problems/175-implement-promiserace.md)

**Q1. What does `Promise.race` return for an empty array?**

**A.** A promise that never settles. It stays pending forever, as the built-in does.

**Q2. Does a rejected promise win a race?**

**A.** Yes. The race settles with whichever promise settles first, whether it resolves or rejects.

**Q3. How do you build a timeout with `Promise.race`?**

**A.** Race the real promise with a timer promise that rejects after `ms`. Clear the timer in `finally` so it does not keep running.

**Q4. Does a timeout cancel the underlying work?**

**A.** No. The race stops waiting, but the request keeps running. Use `AbortController` with `fetch` to really cancel it.

**Q5. What is the time complexity?**

**A.** O(n) to subscribe to n promises. The race settles at the time of the first settlement, not after all of them.

**Q. Tricky interview question**

```javascript
const a = new Promise((resolve) => setTimeout(() => resolve("A"), 20));
const b = new Promise((resolve) => setTimeout(() => resolve("B"), 10));
const c = Promise.resolve("C");

Promise.race([a, b, c]).then((v) => console.log("winner:", v));
Promise.race([]).then((v) => console.log("empty:", v));
console.log("sync end");
```

**A.**

```
sync end        ← the synchronous line runs first; all promise callbacks are asynchronous
winner: C       ← c is already resolved, so its handler runs first in the microtask queue
```
The empty race never settles, so `empty:` is never printed. Explain that `Promise.race([a, b, c])` settles with the first handler that runs, which is `c`, because already-resolved promises run before timers. `b` and `a` are ignored.

## [176. Curry a Function](../06-interview-problems/176-curry-a-function.md)

**Q1. What is the difference between currying and partial application?**

**A.** Currying always turns a function into one-argument steps. Partial application fixes some arguments and returns a function for the rest. The curry helper here supports both, because a partial call simply returns a waiting function.

**Q2. How does the basic `curry` know when to call the function?**

**A.** It compares the number of collected arguments with `fn.length`. When they are equal or more, it calls the original function.

**Q3. What is the time complexity?**

**A.** O(k) per call, where k is the number of arguments collected so far. Each call copies the saved arguments into a new array.

**Q4. Why is `this` passed along with `apply`?**

**A.** So that curried methods on objects keep their receiver. Without `apply(this, ...)`, `this` would be `undefined` inside the function in strict mode.

**Q5. Where is currying used in real code?**

**A.** Middleware factories, configuration functions such as `fee(plan)(method)`, and functional libraries such as Ramda, which curry all their functions so they can be composed.

**Q. Tricky interview question**

```javascript
function curry(fn) {                         // basic curry, so this block runs alone
  return function curried(...args) {
    if (args.length >= fn.length) return fn.apply(this, args);
    return (...more) => curried.apply(this, [...args, ...more]);
  };
}
const f = curry((a, b, c) => `${a}${b}${c}`);
console.log(f(1)(2)(3));                     // ?
console.log(typeof f(1));                    // ?
console.log(f(1, 2)(3, 4));                  // ?
const g = curry(() => "no args");
console.log(g());                            // ?
```

**A.**

```
123          ← each call adds arguments until there are three
function     ← f(1) is not enough, so it returns a waiting function
123          ← extra arguments (4) are ignored by the string template, which uses only a, b, c
no args      ← fn.length is 0, so the first call runs the function immediately
```
The trap is the last line: a function with no parameters does not need currying at all. Students often expect `g()` to return a function. Explain that `curry` checks `fn.length` before it decides.

## [177. Compose Functions](../06-interview-problems/177-compose-functions.md)

**Q1. What is the difference between `compose` and `pipe`?**

**A.** They use the same steps in opposite order. `compose(f, g)(x)` is `f(g(x))`, and `pipe(f, g)(x)` is `g(f(x))`.

**Q2. Why use `reduceRight` for compose?**

**A.** It walks the array from the right end, so the rightmost function runs first. Each result becomes the accumulator for the next step.

**Q3. How does the async version differ from the sync one?**

**A.** It starts with `Promise.resolve(input)` and chains each step with `.then`. Every step waits for the previous promise, so plain values and promises both work.

**Q4. What happens when a step throws?**

**A.** In the sync version the error bubbles up to the caller. In the async version the chain rejects, and later steps are skipped.

**Q5. What is the time complexity?**

**A.** O(k) for k functions, since each one is called once per input. Creating the composed function copies the array, which is also O(k).

**Q. Tricky interview question**

```javascript
// Advanced compose and pipe, so this block runs alone
function compose(...fns) {
  if (fns.length === 0) return (x) => x;     // identity
  return function composed(...args) {
    const [last, ...rest] = [...fns].reverse();
    return rest.reduce((acc, fn) => fn(acc), last.apply(this, args));
  };
}
const pipe = (...fns) => compose(...[...fns].reverse());

const f = (x) => x + "f";
const g = (x) => x + "g";
const h = (x) => x + "h";
console.log(compose(f, g, h)(""));           // ?
console.log(pipe(f, g, h)(""));              // ?
console.log(compose()(5));                   // ?
console.log(compose(Math.max)(2, 9, 4));     // ?
```

**A.**

```
hgf      ← h runs first (adds "h"), then g adds "g", then f adds "f"
fgh      ← pipe reads left to right, so f runs first
5        ← an empty compose is the identity, so the input comes back unchanged
9        ← the only function is the rightmost one, so it receives all three arguments
```
Explain the direction: compose is right to left, and the first (rightmost) function may take many arguments, but the others take one value each.

## [178. Flatten Object (nested to flat)](../06-interview-problems/178-flatten-object-nested-to-flat.md)

**Q1. Why is the path joined with a dot, and what breaks it?**

**A.** A dot is the usual separator for paths, like `a.b.c`. It breaks when a key already contains a dot, such as `"a.b"`, because two different paths can then produce the same flat key. Use a separator that cannot appear in keys, or check for collisions.

**Q2. How are arrays handled, and why?**

**A.** Arrays are objects with numeric keys, so `Object.keys` gives `"0"`, `"1"` and so on. The flat key becomes `items.0.sku`, which keeps the position of each element.

**Q3. Why must `null` be checked separately?**

**A.** `typeof null` is `"object"`, so a plain `typeof` check treats it as a container. `Object.keys(null)` then throws, so `null` must be a leaf.

**Q4. How does the advanced version detect circular references?**

**A.** It keeps a set of the objects on the current path. Entering an object that is already in the set means the object contains itself, so it throws. The set is cleared on the way out, so shared but non-circular references are still flattened.

**Q5. What is the time and space complexity?**

**A.** O(n) time, where n is the number of keys and values, because each one is visited once. Space is O(n) for the result plus O(d) for the recursion path, where d is the maximum depth.

**Q. Tricky interview question**

```javascript
// Basic flatten, repeated so this block runs alone
function flattenObject(obj, prefix = "") {
  const out = {};
  for (const key of Object.keys(obj)) {
    const path = prefix ? `${prefix}.${key}` : key;
    const value = obj[key];
    if (value !== null && typeof value === "object" && Object.keys(value).length > 0) Object.assign(out, flattenObject(value, path));
    else out[path] = value;
  }
  return out;
}

const data = { a: { b: 1 }, "a.b": 2 };
console.log(JSON.stringify(flattenObject(data)));  // ?

const arr = { list: [10, [20]] };
console.log(JSON.stringify(flattenObject(arr)));   // ?

console.log(JSON.stringify(flattenObject({ when: new Date(0), empty: {} }))); // ?
```

**A.**

```
{"a.b":2}                       ← both keys produce "a.b"; the later write wins, so the value is 2
{"list.0":10,"list.1.0":20}     ← array indexes become keys, and the nested array keeps its own indexes
{"when":"1970-01-01T00:00:00.000Z","empty":{}}  ← the Date is a leaf (JSON shows it as text), the empty object is kept as a value
```
The first line is a real pitfall: flattening can make two different paths collide, and the result depends on the order of keys. Mention this in an interview as a limitation, and suggest throwing an error or using a different separator when collisions matter.

## [179. Group By in Array](../06-interview-problems/179-group-by-in-array.md)

**Q1. How would you group an array of objects by a property?**

**A.** Create an empty object, loop once over the array, read `item[key]` as the group key, create an empty array if the bucket is missing, then push the item. Total time is O(n).

**Q2. Why use a Map instead of an object for grouping?**

**A.** A Map keeps keys exactly as given (number `1` and string `"1"` stay different), allows any value as a key (objects, booleans, undefined), and keeps insertion order. An object converts keys to strings and can clash with inherited names like `constructor` or `toString`.

**Q3. What is the time and space complexity of groupBy?**

**A.** Time O(n) because each item is visited once and Map operations are O(1) on average. Space O(n) because the buckets together store every item once.

**Q4. How do you group by a computed key, not just a property?**

**A.** Pass a function instead of a string, for example `o => o.amount > 300 ? "premium" : "regular"`. The function returns the key for each item, and the rest of the algorithm stays the same.

**Q5. Does Array.prototype.reduce make grouping easier?**

**A.** Yes, and it is a common one-liner: `arr.reduce((acc, o) => { (acc[o.restaurant] ??= []).push(o); return acc; }, {})`. It is the same algorithm written as a fold. Use the loop when readability matters more than brevity.

**Q. Tricky interview question**

```javascript
const items = [{ t: 1 }, { t: "1" }, { t: 2 }];  // note: 1 (number) and "1" (string)
const groups = {};                                // plain object

for (const it of items) {
  (groups[it.t] ??= []).push(it);                 // group by t
}

console.log(Object.keys(groups));                 // ?
console.log(groups["1"].length);                  // ?
```

**A.**

```
[ '1', '2' ]   ← both the number 1 and the string "1" became the key "1"
2              ← so the bucket "1" holds two items
```
Object property keys are always strings (or Symbols). The number `1` is converted to `"1"` before lookup, so `groups[1]` and `groups["1"]` are the same slot. A `Map` does not convert keys, which is why it is the safer choice for grouping by mixed-type values.

## [180. Find Intersection of Arrays](../06-interview-problems/180-find-intersection-of-arrays.md)

**Q1. How do you find the intersection of two arrays in JavaScript?**

**A.** Put one array in a Set, then filter the other array by `set.has(item)`. This is O(n + m) time and is the standard answer.

**Q2. Why is a Set faster than includes for lookups?**

**A.** `includes` scans the array one by one, which is O(m) per check. A Set uses a hash table, so `has` is O(1) on average. For n checks, Set gives O(n) total, while repeated `includes` gives O(n * m).

**Q3. How do you handle duplicates in the intersection?**

**A.** Decide what the problem means. For a set-style answer, track seen values in another Set. For a multiset answer (keep each duplicate as many times as both arrays have it), use a count Map and decrement the count on each match, as `intersectMulti` does.

**Q4. Does the order of the result matter?**

**A.** Usually not, but a good answer keeps the order of the first array. Filtering the first array does that automatically. If you build the Set from the smaller array and iterate the larger one, the order follows the larger array, so mention that trade-off.

**Q5. What happens when the arrays contain objects?**

**A.** Objects are compared by reference. Two equal-looking objects are not the same value, so the intersection is empty. Compare a unique key such as `id` instead, or use the same object references in both arrays.

**Q. Tricky interview question**

```javascript
const a = [NaN, 1];                    // array with NaN
const b = [NaN, 2];                    // array with NaN

console.log(a.filter((x) => b.indexOf(x) !== -1));  // ?
console.log(a.filter((x) => b.includes(x)));        // ?
console.log(new Set(b).has(NaN));                   // ?
```

**A.**

```
[]        ← indexOf uses ===, and NaN === NaN is false, so nothing matches
[ NaN ]   ← includes uses SameValueZero, where NaN equals NaN
true      ← Set also uses SameValueZero, so NaN is found
```
A common interview trap: `indexOf` misses NaN, but `includes` and `Set` do not. When you write an intersection, pick `Set` or `includes` and you avoid this silent bug.

## [181. Remove Duplicates from Array](../06-interview-problems/181-remove-duplicates-from-array.md)

**Q1. What is the simplest way to remove duplicates from an array?**

**A.** `[...new Set(arr)]`. A Set stores only unique values and keeps insertion order, so spreading it back gives the unique values in first-seen order.

**Q2. How do you remove duplicate objects?**

**A.** A Set compares objects by reference, so it will not help. Use a Set of the identity key (such as `id`) and keep the first object for each key, as `uniqueBy` does.

**Q3. What is the time complexity of the includes-based approach?**

**A.** O(n²) in the worst case, because each `includes` scans the result array. The Set approach is O(n) time and O(n) space.

**Q4. Can you remove duplicates without extra memory?**

**A.** Yes, but only on a sorted array. Equal values sit next to each other, so a two-pointer scan removes repeats in place with O(1) extra space, as `dedupeSortedInPlace` shows.

**Q5. Why does the splice-in-a-loop approach fail?**

**A.** After `splice`, the next item moves into the current index, but the loop index moves forward, so one item is skipped. Build a new array with `filter` or `Set` instead.

**Q. Tricky interview question**

```javascript
console.log(new Set([1, "1", 1, null, null, undefined, NaN, NaN]).size); // ?
console.log(new Set([{}, {}]).size);                                     // ?
console.log([...new Set([3, 1, 3, 2, 1])].join(","));                    // ?
```

**A.**

```
5   ← 1, "1", null, undefined, NaN are five different values (NaN counts once)
2   ← two separate object literals are two different references
3,1,2  ← the Set keeps the first occurrence in insertion order
```
Set uses the SameValueZero rule. That means `1` and `"1"` are different, `NaN` equals `NaN`, and objects compare by reference. The same rule makes `Set` a great dedupe tool for primitives and a poor one for objects unless you dedupe by a key.

## [182. Sort Array of Objects](../06-interview-problems/182-sort-array-of-objects.md)

**Q1. Why does `[10, 9, 1].sort()` give a wrong order?**

**A.** Without a comparator, `sort` converts each value to a string and compares UTF-16 code units. `"10"` comes before `"9"` because `"1"` is less than `"9"`. Pass `(a, b) => a - b` for numbers.

**Q2. What does a comparator need to return?**

**A.** A negative number if `a` should come before `b`, a positive number if `b` should come before `a`, and zero if they are equal. Only the sign matters.

**Q3. Is Array.prototype.sort stable?**

**A.** Yes, since ES2019. Items that compare equal keep their original relative order. That is why sorting by rating and then by name in two passes works, and why a multi-key comparator is more direct.

**Q4. How do you sort by several fields?**

**A.** Compare the first field; if the result is not zero, return it. Otherwise compare the next field, and so on. `byKeys` in the advanced example does exactly this, with a direction for each rule.

**Q5. What is the time complexity of sort?**

**A.** O(n log n) comparisons in V8, which uses TimSort. Space is O(n) because the copy and the sort's temporary buffer grow with the input.

**Q. Tricky interview question**

```javascript
const nums = [10, 9, 1, 100];
console.log(nums.sort());                        // ?

const copy = [3, 1, 2];
const same = copy.sort((a, b) => a - b);         // ?
console.log(copy, same === copy);                // ?
```

**A.**

```
[ 1, 10, 100, 9 ]    ← default sort compares "1", "10", "100", "9" as strings
[ 1, 2, 3 ] true     ← sort sorts in place and returns the same array reference
```
Two lessons: the default comparator is string-based, and `sort` mutates the array it is called on. Interviewers often ask this to check whether you know that `sort` returns the same reference, not a new array.

## [183. Count Character Frequency](../06-interview-problems/183-count-character-frequency.md)

**Q1. What is the simplest way to count characters in a string?**

**A.** Loop with `for...of` and keep an object: `freq[ch] = (freq[ch] || 0) + 1`. It is O(n) time and O(k) space, where k is the number of distinct characters.

**Q2. Why use a Map instead of an object for counting?**

**A.** A Map does not convert keys to strings, does not inherit prototype names, and has a clean `size` property. An object is fine for single characters, but a Map is the safer default for arbitrary keys.

**Q3. What is the difference between `.length` and `[...str].length`?**

**A.** `.length` counts UTF-16 code units. Emoji and some other symbols use two code units, so `.length` can be too large. Spreading the string walks whole code points, so `[...str].length` gives the number of visible characters.

**Q4. How do you find the most frequent character?**

**A.** Count everything in one pass, then scan the entries once to keep the one with the highest count. Sorting works too, but it costs O(k log k); the scan is O(k).

**Q5. How do you check if two strings have the same letters with the same counts?**

**A.** Build a frequency Map for each string and compare the two maps. Equal sizes and equal counts for every key mean an anagram. This is the same idea as the anagram topic, 184.

**Q. Tricky interview question**

```javascript
const word = "🍕a";                          // one emoji and one letter

console.log(word.length);                    // ?
console.log([...word].length);               // ?

const f = {};
for (const ch of word) f[ch] = (f[ch] ?? 0) + 1;
console.log(Object.keys(f).length);          // ?
console.log(word.split("").length);          // ?
```

**A.**

```
3   ← .length counts UTF-16 code units; the emoji takes 2 (a surrogate pair), plus "a"
2   ← spread and for...of count code points: the emoji is 1, "a" is 1
2   ← so the frequency object has two keys
3   ← split("") also splits by code unit, giving two broken halves plus "a"
```
This is why `.length` and `split("")` are unsafe for counting real characters. Use `for...of` or `[...str]` when you care about whole characters.

## [184. Anagram Check](../06-interview-problems/184-anagram-check.md)

**Q1. What is the simplest correct way to check an anagram?**

**A.** Lowercase both strings, sort their characters, join them, and compare the results with `===`. It is easy to write, but sorting costs O(n log n).

**Q2. Why is the counting approach better?**

**A.** It runs in O(n) time because it visits each character once. The `Map` holds counts, so no sorting is needed.

**Q3. How do you handle spaces and punctuation?**

**A.** Clean the input first with a regex or a filter. Use `\p{P}` with the `u` flag so you do not accidentally remove non-ASCII letters such as Hindi.

**Q4. Can two anagrams have different lengths?**

**A.** No. Once spaces and punctuation are removed, anagrams must have the same number of characters, so a length check is a quick early exit.

**Q5. Why does `[..."abc"] === [..."cba"]` return false?**

**A.** Each spread creates a new array object. `===` compares object identity, not contents, so you must compare the joined strings or each element.

**Q. Tricky interview question**

```javascript
const x = ["a", "b"];                            // first array
const y = ["b", "a"];                            // second array, same letters in another order
console.log(x.sort().join() === y.sort().join()); // ?
console.log(x === y);                            // ?
console.log([..."cat"].sort() == [..."act"].sort()); // ?
```

**A.** `true`, `false`, `false`.
Line 1 sorts both arrays, so each becomes `["a", "b"]` and their `join()` strings are both `"a,b"`, which makes the comparison `true`. Line 2 compares two different array objects by reference, so it is `false` even though the contents match. Line 3 is also a reference comparison (`==` on objects behaves like `===`), so it is `false` even though both arrays hold `a, c, t`. The lesson is to compare strings, not array objects.

## [185. Implement EventEmitter](../06-interview-problems/185-implement-eventemitter.md)

**Q1. What data structure stores the listeners?**

**A.** A `Map` from event name to an array of functions. The Map gives fast lookup by name, and the array keeps insertion order.

**Q2. How does `once` remove itself?**

**A.** It registers a wrapper. The wrapper calls `off` on itself first, then calls the real listener. It keeps a reference to the original, so `off(original)` also works.

**Q3. Why copy the array before looping in `emit`?**

**A.** A listener may call `off` or `once` during the loop. Iterating a copy means no listener is skipped because of a removal.

**Q4. What does `emit` return?**

**A.** `true` if at least one listener ran, otherwise `false`, so the caller can tell whether anyone handled the event.

**Q5. Why does an unhandled `"error"` event throw?**

**A.** Errors must not disappear quietly. Node throws so a failed stream or failed payment is visible instead of hidden.

**Q. Tricky interview question**

```javascript
const { EventEmitter: E } = require("events");     // built-in emitter
const e = new E();                                 // new emitter
e.once("tick", () => console.log("once"));         // runs one time only
e.on("tick", () => console.log("always"));         // runs every time
console.log(e.emit("tick"));                       // ?
console.log(e.emit("tick"));                       // ?
console.log(e.listenerCount("tick"));              // ?
```

**A.** `once`, `always`, `true`, `always`, `true`, `1`.
The first `emit` runs both listeners, and the `once` wrapper removes itself before calling the real function. The second `emit` runs only the `always` listener. Both `emit` calls return `true` because at least one listener ran. After the first emit, only one listener is left, so `listenerCount` is `1`.

## [186. Implement LRU Cache](../06-interview-problems/186-implement-lru-cache.md)

**Q1. Why is a plain object not a good base for an LRU cache?**

**A.** Object keys have their own ordering rules. Integer-like keys come first in ascending order, so insertion order is lost. A `Map` keeps insertion order exactly.

**Q2. What data structure gives O(1) for both get and move-to-front?**

**A.** A hash map with a doubly linked list. A `Map` works in JavaScript because it is a hash table that also keeps insertion order, so delete and re-insert act as move-to-end in O(1) on average.

**Q3. Why does `get` need to change the order?**

**A.** LRU means "least recently used", and a read is a use. If `get` did not refresh recency, the cache would evict items in insertion order (FIFO), which is a different policy.

**Q4. How do you find the least recently used key in a Map?**

**A.** `map.keys().next().value` returns the first key in insertion order. Because the order always puts the least recent item first, that is the one to evict.

**Q5. How do you handle a stored value of `undefined`?**

**A.** Use `has(key)` to check presence. `get` returning `undefined` is ambiguous on its own, because a missing key and a stored `undefined` look the same.

**Q. Tricky interview question**

```javascript
const m = new Map([["x", 1], ["y", 2]]);          // order: x, y
m.set("x", 10);                                   // update an existing key
console.log([...m.keys()]);                       // ?

const seen = new Map([["x", 1], ["y", 2]]);       // order: x, y
seen.delete("x");                                 // remove x
seen.set("x", 10);                                // add x back
console.log([...seen.keys()]);                    // ?
```

**A.** `[ 'x', 'y' ]` and then `[ 'y', 'x' ]`.
`Map.set` on an existing key updates the value but keeps the key in its original position, so `x` stays first and would be evicted first. That is the classic LRU bug. Deleting and setting again moves the key to the end, which is why the advanced class calls `delete` before `set` in both `get` and `set`.

## [187. Implement call, apply, bind](../06-interview-problems/187-implement-call-apply-bind.md)

**Q1. What is the difference between call and apply?**

**A.** Both run the function immediately with a chosen `this`. `call` takes the arguments one by one, while `apply` takes them as a single array-like value.

**Q2. Why does `myCall` attach the function to the object?**

**A.** Calling `ctx[key](...args)` is the only simple way to make JavaScript set `this` to `ctx` for that call. The `Symbol` key prevents clashes, and `delete` cleans up.

**Q3. What does `bind` return, and when does it run?**

**A.** It returns a new function. Nothing runs until that new function is called. The new function has `this` and some arguments fixed.

**Q4. How does a bound function behave with `new`?**

**A.** `new` ignores the bound `this` and creates a new instance of the target. Our `myBind` checks `new.target` for this case, as native bind does.

**Q5. Can you change `this` of a bound function again?**

**A.** No. Calling `call`, `apply`, or `bind` on a bound function cannot override the first bound `this`.

**Q. Tricky interview question**

```javascript
const obj = { name: "obj", say() { return this.name; } }; // a method using this
const say = obj.say;                                       // copy the method, lose the owner
const bound = obj.say.bind({ name: "bound" });             // bind to a new object
console.log(say());                                        // ?
console.log(bound());                                      // ?
console.log(bound.call({ name: "other" }));                // ?
```

**A.** `undefined`, `bound`, `bound`.
`say()` runs as a plain call, so `this` is the global object in a non-strict file, and `globalThis.name` is `undefined`. `bound()` uses the bound `this`. `bound.call({ name: "other" })` still prints `bound`, because a bound function ignores later `call` and `apply` attempts to change `this`. Bind always wins.

## [188. Implement new keyword](../06-interview-problems/188-implement-new-keyword.md)

**Q1. What are the four things `new` does?**

**A.** It creates a new object, links that object's prototype to `Constructor.prototype`, calls the constructor with `this` set to the new object, and returns the object unless the constructor returned an object.

**Q2. Why are methods put on `Constructor.prototype` instead of inside the constructor?**

**A.** Methods on the prototype are shared by all instances. If they were inside the constructor, every instance would get a new copy of every method.

**Q3. What happens if you call a constructor without `new` in non-strict code?**

**A.** `this` is the global object, so the properties are set on it. The function returns `undefined`. In strict mode `this` is `undefined`, so the assignment throws.

**Q4. Why can't an arrow function be a constructor?**

**A.** Arrow functions have no `prototype` property and no `[[Construct]]` behaviour, so `new` throws a TypeError for them.

**Q5. How do you check that an object came from a constructor?**

**A.** Use `instanceof`, which checks whether `Constructor.prototype` is in the object's prototype chain.

**Q. Tricky interview question**

```javascript
function Person(name) {
  this.name = name;                               // set the name on the new object
  return { name: "override" };                    // return a different object
}
function Person2(name) {
  this.name = name;                               // set the name on the new object
  return "text";                                  // return a primitive
}
console.log(new Person("Aditya").name);           // ?
console.log(new Person2("Riya").name);            // ?
console.log(Person.prototype.constructor === Person); // ?
```

**A.** `override`, `Riya`, `true`.
When a constructor returns an object, `new` returns that object, so the `this` that was set is thrown away. When it returns a primitive such as the string `"text"`, `new` ignores the return value and returns the new object. The last line is `true` because every function's default `prototype` has a `constructor` property that points back to the function.

## [189. Implement Object.create](../06-interview-problems/189-implement-objectcreate.md)

**Q1. What does `Object.create(null)` produce?**

**A.** An object with no prototype. It has no `toString`, `hasOwnProperty`, or other inherited methods, which makes it a clean dictionary.

**Q2. How is `Object.create` different from `new`?**

**A.** `Object.create` takes any prototype directly and does not run a constructor. `new` runs a constructor function and links to its `prototype` property.

**Q3. Does reading an inherited property copy it?**

**A.** No. Reads walk up the prototype chain. Writes always create an own property on the child (unless a setter or a non-writable inherited property blocks it).

**Q4. Why does the basic version use a temporary function?**

**A.** `new F()` links the new object to `F.prototype`, so setting `F.prototype = proto` is the classic way to create an object linked to any chosen prototype.

**Q5. Why does the advanced version call `Object.setPrototypeOf(obj, null)` when `proto` is null?**

**A.** Because `F.prototype` set to `null` makes `new F()` fall back to `Object.prototype`. Setting the prototype to `null` afterwards gives the object no prototype at all.

**Q. Tricky interview question**

```javascript
const base = { greet() { return "hi"; } };       // parent with a method
const child = Object.create(base);               // child inherits greet
console.log(child.greet === base.greet);         // ?
console.log(Object.keys(child).length);          // ?
child.greet = () => "bye";                       // create an own property that shadows greet
console.log(base.greet());                       // ?
console.log(child.greet());                      // ?
delete child.greet;                              // remove the own property
console.log(child.greet());                      // ?
```

**A.** `true`, `0`, `hi`, `bye`, `hi`.
The child does not copy `greet`, so both point to the same function (`true`), and it has no own keys (`0`). Assigning `child.greet` creates an own property that shadows the inherited one. The parent is unchanged (`hi`), the child uses its own function (`bye`). Deleting the own property reveals the inherited method again (`hi`).

## [190. Implement Array.map, filter, reduce](../06-interview-problems/190-implement-arraymap-filter-reduce.md)

**Q1. Why does `map` always return an array of the same length?**

**A.** It stores one result per index. Holes stay holes, so the length is the same as the input length.

**Q2. How is `filter` different from `find`?**

**A.** `filter` returns every item that passes the test, as a new array. `find` returns only the first match, or `undefined`.

**Q3. What is the accumulator in `reduce`?**

**A.** The value carried from one call to the next. It starts as the initial value or the first item, and the callback returns the new accumulator each time.

**Q4. Why is `i in this` used instead of checking the value?**

**A.** `in` detects holes in sparse arrays, which are missing indices. A value check would wrongly skip real `undefined` or `null` items.

**Q5. What is the time complexity of these methods?**

**A.** O(n), because each method visits each index once. The callback's own cost adds to it.

**Q. Tricky interview question**

```javascript
const arr = [1, , 3];                                  // array with a hole at index 1
console.log(arr.map((x) => x * 2));                    // ?
console.log(arr.reduce((a, b) => a + b));              // ?
console.log([1, 2, 3].filter((x) => x > 1).length, [3, 1, 2].reduce((a, b) => (a > b ? a : b))); // ?
```

**A.** `[ 2, <1 empty item>, 6 ]`, `4`, and `2 3`.
`map` skips the hole, so the result keeps a hole at index 1 instead of putting `undefined` there. `reduce` with no initial value skips the hole too, so it starts from `1` and adds `3`, giving `4`. The last line prints the filtered length (`2`) and the largest value (`3`). The lesson: holes are skipped by these methods, and `reduce` without an initial value uses the first real item.

## [191. Async Series + Parallel Execution](../06-interview-problems/191-async-series-and-parallel-execution.md)

**Q1. What is the difference between series and parallel async execution?**

**A.** Series starts a task only after the previous one finishes, so total time is the sum of all durations. Parallel starts all tasks together, so total time is roughly the longest single task. Use series when tasks depend on each other or share a lock, and parallel when they are independent.

**Q2. How does `Promise.all` keep results in order when tasks finish at different times?**

**A.** `Promise.all` stores each result at the index of its promise in the input array, not in the order of completion. The output array always matches the input order.

**Q3. Why does `forEach(async ...)` not work for sequential awaits?**

**A.** `forEach` does not look at the return value of its callback. The promises are created, but nothing waits for them. Use `for...of` with `await`, or `Promise.all(arr.map(async ...))` for parallel work.

**Q4. How do you limit concurrency to N tasks at a time?**

**A.** Start N runner functions. Each runner takes the next unclaimed index from a shared counter, awaits the work, and repeats until there are no items left. `mapLimit` in the advanced example does this, and it keeps the results in input order.

**Q5. When do you use `Promise.all`, `Promise.allSettled`, and `Promise.race`?**

**A.** `Promise.all` is for "all must succeed" and rejects on the first failure. `Promise.allSettled` waits for every task and reports each outcome, which suits optional data. `Promise.race` settles with the first task to finish, which suits timeouts.

**Q. Tricky interview question**

```javascript
const delay = (ms) => new Promise((r) => setTimeout(r, ms)); // wait ms milliseconds

[1, 2, 3].forEach(async (n) => {               // forEach runs the callback three times
  await delay(10);                              // each callback waits 10 ms
  console.log("forEach", n);                    // logs after its own wait
});

console.log("after forEach");                   // runs right away, before any timer fires
```

**A.**

```
after forEach
forEach 1
forEach 2
forEach 3
```
`forEach` calls each async callback and then ignores the promises they return, so the synchronous `console.log("after forEach")` runs first. The three timers were created in order and all last 10 ms, so Node fires them in creation order, and the logs come out as 1, 2, 3. Interviewers ask this because it looks like a loop that waits, but it does not.

## [192. Promise Chaining Problems](../06-interview-problems/192-promise-chaining-problems.md)

**Q1. What does a `.then` callback receive, and what does it return?**

**A.** It receives the resolved value of the previous step. It returns a new promise, which resolves with whatever the callback returns, or with the resolved value if the callback returns a promise.

**Q2. Why does a `.catch` in the middle of a chain stop the error from reaching later steps?**

**A.** A `.catch` returns a new promise. If it returns a normal value, that promise resolves, and the chain continues as a success. Errors only pass through when there is no handler for them.

**Q3. What is the difference between `.then(ok, err)` and `.then(ok).catch(err)`?**

**A.** `.then(ok, err)` handles errors from the earlier promise only. An error thrown inside `ok` is not caught by `err`. `.then(ok).catch(err)` catches errors from both the earlier promise and `ok`.

**Q4. Does `.finally` change the value of the chain?**

**A.** No. Its return value is ignored, and the original value or error passes through. If `finally` throws, however, that new error replaces the original.

**Q5. How do you write retry with promise chains?**

**A.** Call the function, then attach a `.catch` that checks the remaining attempts. If attempts remain, `return retry(fn, times - 1)`, so the outer chain waits for the next attempt. Otherwise, rethrow the error.

**Q. Tricky interview question**

```javascript
Promise.resolve(1)
  .then((x) => { console.log("a", x); return x + 1; })   // logs a 1 and returns 2
  .then((x) => { console.log("b", x); })                  // logs b 2 and returns undefined
  .then((x) => { console.log("c", x); throw new Error("oops"); }) // logs c undefined, then throws
  .then(() => console.log("d"))                           // skipped because of the error above
  .catch((e) => { console.log("e", e.message); return 99; }) // logs e oops, recovers with 99
  .then((x) => console.log("f", x));                      // logs f 99
console.log("sync end");                                 // runs before any .then callback
```

**A.**

```
sync end
a 1
b 2
c undefined
e oops
f 99
```
`console.log("sync end")` runs first, because `.then` callbacks always run later, as microtasks. After that, the chain runs one step at a time. Step "b" gets `2`, but returns nothing, so step "c" gets `undefined`. The throw in "c" skips "d" and lands in the `catch`, which returns 99 and lets "f" run with that value.

## [193. Event Loop Output Questions](../06-interview-problems/193-event-loop-output-questions.md)

**Q1. Why does `process.nextTick` run before a resolved Promise callback in Node?**

**A.** Node keeps its own nextTick queue and drains it completely after the current operation and before the microtask (Promise) queue. Both run before any timer or I/O callback.

**Q2. Is `setTimeout(fn, 0)` guaranteed to run in exactly 0ms?**

**A.** No. Node clamps the delay to at least 1ms and the callback runs only when the timers phase is reached, after the current stack and microtasks are done.

**Q3. Does `await` block the thread?**

**A.** No. `await` suspends only the async function and returns control to the caller. The rest of the event loop keeps running.

**Q4. What is the order of `setImmediate` and `setTimeout(0)` when scheduled from an I/O callback?**

**A.** `setImmediate` always runs first, because the check phase comes right after the poll phase, before the next timers phase.

**Q5. Does the browser event loop have `process.nextTick`?**

**A.** No. Browsers have microtasks (Promises, `queueMicrotask`), macrotasks (timers, events) and rendering steps. `process.nextTick` is Node-specific.

**Q. Tricky interview question**

```javascript
// Tricky: scheduling from INSIDE a timer callback
setTimeout(() => {                                      // outer timer, runs in the timers phase
  console.log("outer timeout");                         // (1)
  setTimeout(() => console.log("inner timeout"), 0);    // (4) next loop's timers phase
  setImmediate(() => console.log("inner immediate"));   // (3) check phase, same loop
  process.nextTick(() => console.log("inner tick"));    // (2) runs right after this callback
}, 0);
```

**A.** `outer timeout`, `inner tick`, `inner immediate`, `inner timeout`.
Why: After the outer timer callback returns, Node drains the nextTick queue first (`inner tick`). The event loop then moves to the poll and check phases in the same iteration, so `setImmediate` runs (`inner immediate`). The inner `setTimeout` must wait for the next loop iteration's timers phase, so it prints last. This order is deterministic when the scheduling happens inside a timer or I/O callback, but not when it happens on the main script.

## [194. Hoisting Output Questions](../06-interview-problems/194-hoisting-output-questions.md)

**Q1. What is the value of a `var` before its line runs?**

**A.** `undefined`. The name is hoisted, but no value is assigned until the assignment line runs.

**Q2. What is the TDZ?**

**A.** The temporal dead zone is the time from the start of a scope until the `let`/`const`/`class` declaration line runs. Reading the name in that window throws a ReferenceError.

**Q3. Are function declarations hoisted with their body?**

**A.** Yes. A function declaration is ready from the start of its scope, so it can be called above its line. A function expression or arrow stored in `var` is not.

**Q4. Why does `var` inside a `for` loop leak outside?**

**A.** `var` is function-scoped, not block-scoped. The loop body does not create a new binding, so the variable stays visible after the loop.

**Q5. Does hoisting move the code itself?**

**A.** No. Hoisting is a setup step: the engine records names at scope entry. The code stays in place and runs line by line.

**Q. Tricky interview question**

```javascript
// Tricky: var inside a function shadows the outer var, and block functions leak in sloppy mode
var x = 1;                                  // module-level x
function outer() {
  console.log(x);                           // (A) ?
  var x = 2;                                // local x, hoisted to the top of outer
  console.log(x);                           // (B) ?
}
outer();

if (true) {                                 // a block
  function inner() { return "block"; }      // function declaration inside a block
}
console.log(typeof inner);                  // (C) ? (sloppy mode, CommonJS file)
```

**A.** `(A) undefined`, `(B) 2`, `(C) function`.
Why: Inside `outer`, the local `var x` is hoisted to the top of the function, so the outer `x = 1` is hidden and the first read gives `undefined`. The second read sees the assignment `2`. For (C), in sloppy mode the engine (Annex B semantics) also creates a `var`-like binding in the enclosing function scope for a function declared inside a block, so `typeof inner` is `"function"` after the block. In strict mode (`"use strict"`), the same code gives `"undefined"`.

## [195. Closure Output Questions](../06-interview-problems/195-closure-output-questions.md)

**Q1. What is a closure in one sentence?**

**A.** A function bundled with references to the variables of the scope it was created in, so it can use them after the outer function returns.

**Q2. Why does `var` in a `for` loop break `setTimeout` callbacks?**

**A.** `var` creates one binding for the whole function. All callbacks share it, and by the time they run, the loop has ended and the value is the final one.

**Q3. How do you fix the loop problem without `let`?**

**A.** Wrap the body in an IIFE or a factory function, and pass the current value as an argument so each callback gets its own copy.

**Q4. Does a closure copy the variables it uses?**

**A.** No. It keeps a reference to the variable binding, so it sees the latest value of that variable.

**Q5. Can closures cause memory leaks?**

**A.** Yes. A closure keeps its entire outer scope alive, including large objects it does not use, so a long-lived closure can hold memory longer than expected.

**Q. Tricky interview question**

```javascript
// Tricky: var vs let in a loop, plus a closure that reads a later update
var fns = [];                                         // array of functions
for (var i = 0; i < 3; i++) {                         // var: one shared i
  fns.push(function () { return i; });                // closure reads the shared i
}
console.log(fns.map(f => f()));                       // (A) ?  (printed as [ 3, 3, 3 ])

const adders = [];                                    // array of functions
for (let k = 0; k < 3; k++) {                         // let: new k per iteration
  adders.push(x => x + k);                            // closure captures this iteration's k
}
console.log(adders.map(f => f(10)));                  // (B) ?

let shared = "before";                                // variable captured below
const show = () => shared;                            // closure over the binding
shared = "after";                                     // change happens before the call
console.log(show());                                  // (C) ?
```

**A.** `(A) [ 3, 3, 3 ]`, `(B) [ 10, 11, 12 ]`, `(C) after`.
Why: `var i` is one binding, and when the functions run after the loop, `i` is `3`, so all return `3`. Each `let k` iteration creates a fresh binding (0, 1, 2), so the adders return `10, 11, 12`. For (C), the closure captured the variable `shared`, not its value at creation time, so it returns the latest assignment, `"after"`.

## [196. this Output Questions](../06-interview-problems/196-this-output-questions.md)

**Q1. What decides the value of `this` in a normal function?**

**A.** How the function is called, not where it is written. Each call site decides: `new`, `call`/`apply`/`bind`, a method call with a dot, or a plain call.

**Q2. Why does an arrow function ignore `call` and `apply`?**

**A.** Arrow functions do not have their own `this`. They capture `this` from the scope where they are created, so `call` and `apply` cannot change it.

**Q3. What happens to `this` when a method is passed to `setTimeout` or to `map`?**

**A.** The method is called without an object on the left. In sloppy mode `this` becomes `globalThis`, and in strict or class code it becomes `undefined`. Use `bind`, or pass an arrow function.

**Q4. Does calling `bind` twice change `this` again?**

**A.** No. The first `bind` fixes `this`, and later binds cannot change it, although they can add more leading arguments. `new` is the only way to override a bound `this`.

**Q5. Why does `new` on an arrow function throw?**

**A.** Arrow functions have no `[[Construct]]` internal method, so they cannot be called with `new`. Use a normal function or a class.

**Q. Tricky interview question**

```javascript
var name = "global";                                // in a CommonJS file this stays inside the module
const user = {
  name: "Riya",
  show() { return this.name; },                     // method
  showArrow: () => this.name,                       // arrow: this is the file's top-level this
};
const show = user.show;                             // copy the method out
console.log(user.show(), show(), user.showArrow()); // what is printed?
```

**A.**

```
Riya undefined undefined
```
`user.show()` is a method call, so `this` is `user` and the answer is "Riya". `show()` is a plain call in sloppy mode, so `this` is `globalThis`. A top-level `var` in a CommonJS module is not a property of `globalThis`, so `globalThis.name` is `undefined`. `showArrow` is an arrow function, so its `this` is the top-level `this` of the module (`module.exports`), which has no `name`. The three traps are the method call, the detached call, and the arrow function.

## [197. Prototype Output Questions](../06-interview-problems/197-prototype-output-questions.md)

**Q1. What is the difference between `__proto__` and `prototype`?**

**A.** `prototype` is a property of functions. It is the object that new instances will link to. `__proto__` (or `Object.getPrototypeOf`) is the link on an instance, pointing to the object it inherits from.

**Q2. What happens when you assign to a property that exists on the prototype?**

**A.** An own property is created on the object, which hides the prototype's value. The prototype is not changed. The exception is an inherited read-only property, which blocks the assignment.

**Q3. What is the difference between `in` and `hasOwnProperty`?**

**A.** `in` checks the whole chain, so it returns true for inherited properties. `Object.hasOwn(obj, key)` checks only the object's own properties.

**Q4. Why does `Object.create(null)` exist?**

**A.** It creates an object with no prototype, so there are no inherited keys such as `toString` or `hasOwnProperty`. It is useful as a clean dictionary, but its methods must be called with `Object.prototype.hasOwnProperty.call` or `Object.hasOwn`.

**Q5. What is prototype pollution?**

**A.** It is when untrusted input writes to a key such as `__proto__`, `constructor`, or `prototype` during a merge, and that write reaches `Object.prototype`. Every object in the program then has the injected property. Defend by skipping those keys and by validating input.

**Q. Tricky interview question**

```javascript
function Animal() {}                               // constructor
Animal.prototype.sound = "generic";                // shared value on the first prototype object
const a = new Animal();                            // a links to the first prototype
const b = new Animal();                            // b links to the first prototype too

Animal.prototype = { sound: "changed" };           // replace the whole prototype object
const c = new Animal();                            // c links to the NEW prototype

console.log(a.sound, b.sound, c.sound);            // what is printed?
console.log(a.constructor === Animal, c.constructor === Animal); // and this?
```

**A.**

```
generic generic changed
true false
```
`new` reads `Animal.prototype` once, at the moment the object is created. `a` and `b` keep the old prototype, which still has `sound` and a `constructor` that points to `Animal`. The new object literal `{ sound: "changed" }` has no `constructor` of its own, so `c.constructor` climbs one step to `Object.prototype` and returns `Object`. Replacing `prototype` breaks `constructor` links and affects only future objects.

## [198. Tricky Coercion Questions](../06-interview-problems/198-tricky-coercion-questions.md)

**Q1. Why is `"5" - 2` equal to 3, but `"5" + 2` equal to `"52"`?**

**A.** `-` always converts operands to numbers. `+` concatenates when either operand is a string after conversion to a primitive, so the number 2 becomes the text "2".

**Q2. What is the difference between `==` and `===`?**

**A.** `===` compares type and value with no conversion. `==` converts the operands first, following a set of rules. Use `===` unless you need the specific `null`/`undefined` check `x == null`.

**Q3. Why is `null == 0` false but `null >= 0` true?**

**A.** The `==` rules say `null` is equal only to `undefined` and `null`, so no conversion happens. Relational operators convert `null` to `0`, so `0 >= 0` is true and `0 > 0` is false.

**Q4. How do you check whether a value is NaN?**

**A.** `Number.isNaN(value)` is the safe choice, because the global `isNaN` converts its argument first, so `isNaN("abc")` is true. `Object.is(value, NaN)` also works.

**Q5. How do you parse a number from user input strictly?**

**A.** Check the type, trim the text, test it against a pattern such as `^\d+$`, convert with `Number`, and then check that the result is a safe integer in range. `parseInt("12px")` returns 12, which hides the mistake.

**Q. Tricky interview question**

```javascript
console.log([] == ![]);                             // ?
console.log(null == 0, null >= 0, null > 0);        // ?
console.log([] + null + 1);                         // ?
console.log(typeof NaN, NaN === NaN, Object.is(NaN, NaN)); // ?
```

**A.**

```
true
false true false
null1
number false true
```
`![]` is `false`, because an array is an object and objects are truthy, so `!` gives `false`. Then `[] == false` converts `false` to `0` and `[]` to `""`, which becomes `0`, so `0 == 0` is `true`. For `null`, loose equality never converts it to a number, so `null == 0` is false, but `>=` converts it to `0`, so `null >= 0` is true. `[] + null` is `"" + null`, which is `"null"`, and then `"null" + 1` is `"null1"`. `NaN` never equals itself, but `Object.is` compares it as the same value.

## [199. Build Infinite Scroll](../06-interview-problems/199-build-infinite-scroll.md)

**Q1. How do you decide when to load the next page?**

**A.** Compute the distance to the bottom as `scrollHeight - (scrollTop + clientHeight)`, and load when it is at most a threshold such as 200 px. Do not use exact equality, because fractional pixels can make it never true.

**Q2. How do you stop duplicate requests when scroll events fire rapidly?**

**A.** Keep a `loading` flag. Set it before the request, and return early while it is true. Clear it in `finally`, so an error does not leave the list stuck.

**Q3. How do you know when the data has ended?**

**A.** The server can say so directly with `hasMore`. Without that, a page shorter than `pageSize` means the end. Asking for `limit + 1` rows on the server gives the answer without a separate count query.

**Q4. What is a stale response, and how do you handle it?**

**A.** A response for an old query that arrives after the user changed the query. Use a generation counter: each reset increments it, and a response is applied only if the generation still matches the one it started with.

**Q5. Why is infinite scroll sometimes a poor choice?**

**A.** Users cannot reach the footer or jump to a page, the scroll position is hard to restore after navigation, and very long lists need virtualization so the DOM does not grow without limit.

**Q. Tricky interview question**

```javascript
let requestCount = 0;                               // counts server requests for this question
const pagedFetch = async (page) => { requestCount++; return page < 3 ? ["a"] : []; }; // pages 1 and 2 have 1 item
const tricky = createInfiniteList({ fetchPage: pagedFetch, pageSize: 1 }); // createInfiniteList from the advanced example
const bottom = { scrollTop: 90, clientHeight: 10, scrollHeight: 100 };     // 0 px from the bottom

(async () => {
  await Promise.all([tricky.onScroll(bottom), tricky.onScroll(bottom), tricky.onScroll(bottom)]); // three scroll events
  console.log(requestCount, tricky.snapshot().items.length, tricky.snapshot().hasMore); // line 1
  await tricky.onScroll(bottom);                                              // one more scroll
  console.log(requestCount, tricky.snapshot().items.length, tricky.snapshot().hasMore); // line 2
  await tricky.onScroll(bottom);                                              // and one more
  console.log(requestCount, tricky.snapshot().items.length, tricky.snapshot().hasMore); // line 3
})();
```

**A.**

```
1 1 true
2 2 true
3 2 false
```
Paste this after the advanced example, because it reuses `createInfiniteList`. Three scroll events arrive at once, but the first one sets `loading = true`, so the other two return `null` without sending a request. `Promise.all` waits only for the first request, so line 1 shows one call and one item. Each later scroll loads one page. Page 3 returns an empty array, which is shorter than `pageSize`, so `hasMore` becomes false and the list stops asking.

## [200. Build Simple State Manager](../06-interview-problems/200-build-simple-state-manager.md)

**Q1. Why must a reducer be a pure function?**

**A.** A pure reducer always returns the same output for the same input and has no side effects. This makes changes predictable, easy to test, and easy to replay or log.

**Q2. Why do subscribers get called even when the state did not change?**

**A.** The store does not compare old and new states. It calls every listener after each dispatch. Components that care about a value should compare the value they read, not depend on the store calling them.

**Q3. Why does `unsubscribe` copy the listener list?**

**A.** If a listener unsubscribes while the loop is running, removing items from the same array would skip some listeners. Copying the array (or replacing it, as in the advanced version) keeps the loop safe.

**Q4. How does a memoized selector work?**

**A.** It stores the last input and output. If the new input is the same reference as the last one, it returns the cached output. This is why immutable updates matter: a changed reference means "recompute".

**Q5. What are the main pitfalls when building a store?**

**A.** Mutating state in place, missing the default case in the reducer, dispatching inside a reducer, and forgetting to unsubscribe. The advanced version guards against the middle two.

**Q. Tricky interview question**

Paste this after the advanced example. It reuses `createStore` and `cartReducer` from above.
```javascript
const store2 = createStore(cartReducer, { items: [], coupon: null }); // a fresh store
let renders = 0;                                    // counts subscriber calls
store2.subscribe(() => renders++);                  // a subscriber that only counts
store2.dispatch({ type: "SET_COUPON", code: "CHAI10" }); // changes the coupon
store2.dispatch({ type: "UNKNOWN" });               // unknown action: state unchanged
const saved = store2.getState();                    // remember the state after UNKNOWN
store2.dispatch({ type: "CLEAR" });                 // CLEAR creates a new items array
console.log(renders, saved === store2.getState(), saved.items === store2.getState().items); // what is printed?
```

**A.**

```
3 false false
```
The subscriber runs after every dispatch, including the unknown action, so the count is 3 and not 2. The `UNKNOWN` action returned the same state object, but the subscriber was still called. `CLEAR` builds a new state object with a new empty `items` array, so `saved` and the current state are different objects, and their `items` arrays are different too. Subscribers are notified about every dispatch, and selectors decide whether to recompute by checking references.
