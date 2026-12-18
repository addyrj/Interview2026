# Fix The Bug Q&A

## Important scenario Q&A

**Q. A loop attaches click handlers and every button reports the last index. What do you change?**

**A.** Use a per-iteration binding such as let in the loop. Verify the first and last handlers report different fixture indices.

## [Q121. Fix Closure Bug in Loop](../../js-practice/03-fix-the-bug/121-closure-bug.md)

**Q.**

The following code is supposed to log 0, 1, 2 (one per second). But it logs 3, 3, 3. Find and fix the bug.

```javascript
// BUGGY CODE:
for (var i = 0; i < 3; i++) {
  setTimeout(function() {
    console.log(i);
  }, i * 1000);
}
```

**A.**

```javascript
// ============================================
// BUG IDENTIFIED:
// ============================================

// var i is FUNCTION-SCOPED (or global here)
// All 3 setTimeout callbacks close over the SAME i
// Loop runs: i=0, i=1, i=2, i=3 (exits when i=3)
// By the time timeouts fire, i is already 3

for (var i = 0; i < 3; i++) {
  setTimeout(function() {
    console.log(i);  // all print 3 — same i reference!
  }, i * 1000);
}
// Output: 3, 3, 3

// ============================================
// FIX 1: Use let (simplest — modern JS)
// ============================================

for (let i = 0; i < 3; i++) {  // let is BLOCK-scoped
  setTimeout(function() {
    console.log(i);  // each iteration has its own i
  }, i * 1000);
}
// Output: 0 (at 0ms), 1 (at 1000ms), 2 (at 2000ms) ✅

// ============================================
// FIX 2: IIFE (works in older JS too)
// ============================================

for (var i = 0; i < 3; i++) {
  (function(j) {      // IIFE creates new scope, captures current i as j
    setTimeout(function() {
      console.log(j); // j is independent per iteration
    }, j * 1000);
  })(i);              // immediately invoked with current value of i
}
// Output: 0, 1, 2 ✅

// ============================================
// FIX 3: bind to capture current value
// ============================================

for (var i = 0; i < 3; i++) {
  setTimeout(console.log.bind(null, i), i * 1000);
  // bind creates new function with i baked in
}
// Output: 0, 1, 2 ✅

// ============================================
// TEST CASES
// ============================================

// All three fixes produce:
// Expected after 0ms:    0
// Expected after 1000ms: 1
// Expected after 2000ms: 2
```

`let` creates a new binding for EACH loop iteration — each callback closes over its own `i`. IIFE creates a new function scope per iteration, capturing `i`'s current value as parameter `j`. Both break the shared reference.
हिंदी: `let` हर iteration में नई binding बनाता है; IIFE हर iteration में new scope create करता है।

## [Q122. Fix Async/Await Error Handling](../../js-practice/03-fix-the-bug/122-async-await-error-handling.md)

**Q.**

`loadUser` should return `null` when the fetch fails, but the program crashes with an unhandled rejection. Find and fix the bug.

```javascript
// BUGGY CODE:
function fakeFetch(id) {
  return Promise.reject(new Error('Network down'));
}

async function loadUser(id) {
  try {
    return fakeFetch(id);   // returned without await
  } catch (err) {
    return null;
  }
}

loadUser(1).then(console.log);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Simulate a failing request
function fakeFetch(id) {
  return id === 1 ? Promise.reject(new Error('Network down')) : Promise.resolve({ id }); // fail only for id 1
}

// Step 2: await INSIDE try so rejection is thrown inside try
async function loadUser(id) {
  try {
    return await fakeFetch(id); // FIX: await makes the error catchable here
  } catch (err) {
    return null;                // Step 3: fallback value on error
  }
}

// ============================================
// TEST CASES
// ============================================

loadUser(1).then(r => console.log(r)); // Expected: null
loadUser(2).then(r => console.log(r)); // Expected: { id: 2 }
```

Without `await`, the async function returns the promise and leaves the try block immediately, so catch never runs. With `return await`, the rejection becomes a thrown error inside try and catch handles it.
हिंदी: `await` से rejection try के अंदर throw होता है, इसलिए catch उसे पकड़ लेता है।

## [Q123. Fix Promise Chain Bug](../../js-practice/03-fix-the-bug/123-promise-chain-bug.md)

**Q.**

The chain should print `userId=1`, then `name=Aman`. Instead the second step prints `undefined`. Fix the bug.

```javascript
// BUGGY CODE:
const getUser = () => Promise.resolve({ id: 1 });
const getName = (id) => Promise.resolve('Aman');

getUser()
  .then(user => {
    console.log('userId=' + user.id);
    getName(user.id);            // not returned
  })
  .then(name => console.log('name=' + name)); // undefined
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Two async helpers
const getUser = () => Promise.resolve({ id: 1 });          // resolves a user
const getName = (id) => Promise.resolve('Aman');           // resolves a name

// Step 2: Return the inner promise so the chain waits for it
getUser()
  .then(user => {
    console.log('userId=' + user.id); // Expected: userId=1
    return getName(user.id);          // FIX: return the promise
  })
  .then(name => console.log('name=' + name)) // Step 3: receives 'Aman'
  .catch(err => console.log('error', err));  // Step 4: one catch for whole chain

// ============================================
// TEST CASES
// ============================================

// Expected output:
// userId=1
// name=Aman
```

Returning a promise from `.then` makes the outer chain adopt its result and wait. Forgetting `return` makes the callback resolve to `undefined` immediately.
हिंदी: return किया हुआ promise अगले `.then` को value देता है और chain उसका इंतज़ार करती है।

## [Q124. Fix this Binding Bug](../../js-practice/03-fix-the-bug/124-this-binding-bug.md)

**Q.**

Calling the extracted method throws an error because `this` is lost. Make it print `Hi, Aman`.

```javascript
// BUGGY CODE:
class Greeter {
  constructor(name) { this.name = name; }
  greet() { return 'Hi, ' + this.name; }
}

const g = new Greeter('Aman');
const fn = g.greet;   // method detached from object
console.log(fn());    // TypeError: this is undefined
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

class Greeter {
  constructor(name) {
    this.name = name;                          // Step 1: store name
    this.greet = this.greet.bind(this);        // Step 2 (FIX): permanently bind this
  }
  greet() { return 'Hi, ' + this.name; }       // normal method
}

class Greeter2 {
  constructor(name) { this.name = name; }
  greet = () => 'Hi, ' + this.name;            // Step 3 (FIX alt): arrow class field keeps this
}

// ============================================
// TEST CASES
// ============================================

const fn = new Greeter('Aman').greet;          // detached method
console.log(fn());                             // Expected: Hi, Aman
const fn2 = new Greeter2('Riya').greet;        // detached arrow field
console.log(fn2());                            // Expected: Hi, Riya
console.log([1].map(new Greeter('Sam').greet)); // Expected: [ 'Hi, Sam' ]
```

`bind` returns a new function with `this` fixed to the instance. Arrow functions capture `this` lexically from the constructor, so it never changes.
हिंदी: bind या arrow function `this` को instance से हमेशा के लिए जोड़ देते हैं।

## [Q125. Fix Memory Leak Bug](../../js-practice/03-fix-the-bug/125-memory-leak.md)

**Q.**

This cache stores a big object per key forever, so memory never gets freed even when the key object is gone. Fix it.

```javascript
// BUGGY CODE:
const cache = new Map();

function getData(obj) {
  if (!cache.has(obj)) {
    cache.set(obj, { big: new Array(1000).fill(0) }); // strong reference to obj
  }
  return cache.get(obj);
}
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: WeakMap instead of Map (keys must be objects)
const cache = new WeakMap();

// Step 2: same logic, but entries die with their key object
function getData(obj) {
  if (!cache.has(obj)) {                                    // not cached yet?
    cache.set(obj, { big: new Array(1000).fill(0) });       // store heavy data
  }
  return cache.get(obj);                                    // return cached value
}

// ============================================
// TEST CASES
// ============================================

let user = { id: 1 };                                       // key object
console.log(getData(user) === getData(user));               // Expected: true (cached)
console.log(cache.has(user));                               // Expected: true
user = null;                                                // key unreachable -> GC may free entry
console.log(typeof cache.get);                              // Expected: function (WeakMap has no size/iteration)
```

WeakMap does not prevent its keys from being garbage collected, so when `user` is no longer referenced the cached data is freed too. The trade-off: you cannot iterate or read `.size`.
हिंदी: WeakMap key को weak पकड़ता है, इसलिए object हटते ही cached data भी साफ हो जाता है।

## [Q126. Fix Infinite Loop Bug](../../js-practice/03-fix-the-bug/126-infinite-loop.md)

**Q.**

This function should sum numbers from 1 to n but never finishes. Fix it.

```javascript
// BUGGY CODE:
function sumTo(n) {
  let sum = 0;
  let i = 1;
  while (i <= n) {
    sum += i;
    // i is never updated
  }
  return sum;
}
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function sumTo(n) {
  let sum = 0;            // Step 1: accumulator
  let i = 1;              // Step 2: counter
  while (i <= n) {        // Step 3: loop while counter within limit
    sum += i;             // add current number
    i++;                  // FIX: move toward the exit condition
  }
  return sum;             // Step 4: return total
}

// ============================================
// TEST CASES
// ============================================

console.log(sumTo(5));    // Expected: 15
console.log(sumTo(1));    // Expected: 1
console.log(sumTo(0));    // Expected: 0
```

Incrementing `i` each pass guarantees `i <= n` eventually becomes false. Always check that every loop iteration moves closer to termination.
हिंदी: `i++` से हर बार loop exit के पास पहुँचता है और अंत में रुक जाता है।

## [Q127. Fix Async State Update Bug](../../js-practice/03-fix-the-bug/127-async-state-update.md)

**Q.**

Three async increments run in parallel but the counter ends at 1 instead of 3 (lost update). Fix it.

```javascript
// BUGGY CODE:
let counter = 0;
const wait = (ms) => new Promise(r => setTimeout(r, ms));

async function increment() {
  const current = counter;   // read old value
  await wait(10);            // others run meanwhile
  counter = current + 1;     // writes stale value
}

Promise.all([increment(), increment(), increment()]).then(() => console.log(counter)); // 1
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

let counter = 0;                                   // shared state
const wait = (ms) => new Promise(r => setTimeout(r, ms)); // helper delay

async function increment() {
  await wait(10);                                  // Step 1: do async work first
  counter = counter + 1;                           // Step 2 (FIX): read + write together, fresh value
}

// ============================================
// TEST CASES
// ============================================

Promise.all([increment(), increment(), increment()]).then(() => {
  console.log(counter);                            // Expected: 3
});
```

JS is single-threaded, so code between two awaits never gets interrupted. Reading and writing in the same synchronous step removes the stale snapshot.
हिंदी: पढ़ना और लिखना एक ही sync step में करो, तो stale value की समस्या नहीं आती।

## [Q128. Fix Reference vs Value Bug](../../js-practice/03-fix-the-bug/128-reference-vs-value.md)

**Q.**

Editing `copy.address.city` also changes `original`. Make `copy` independent.

```javascript
// BUGGY CODE:
const original = { name: 'Aman', address: { city: 'Delhi' } };
const copy = { ...original };      // shallow copy
copy.address.city = 'Pune';
console.log(original.address.city); // 'Pune' (unexpected!)
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

const original = { name: 'Aman', address: { city: 'Delhi' } }; // Step 1: source object

const copy = structuredClone(original);   // Step 2 (FIX): deep clone, nested object duplicated
copy.address.city = 'Pune';               // Step 3: modify only the copy

// ============================================
// TEST CASES
// ============================================

console.log(original.address.city);       // Expected: Delhi
console.log(copy.address.city);           // Expected: Pune
console.log(original.address === copy.address); // Expected: false
```

`structuredClone` recursively duplicates nested objects, so no reference is shared. Changing the copy cannot affect the original.
हिंदी: structuredClone हर nested object की नई copy बनाता है, इसलिए original सुरक्षित रहता है।

## [Q129. Fix Prototype Mutation Bug](../../js-practice/03-fix-the-bug/129-prototype-mutation.md)

**Q.**

Two users share the same `skills` array because it lives on the prototype. Fix it so each user has its own.

```javascript
// BUGGY CODE:
function User(name) { this.name = name; }
User.prototype.skills = [];            // shared by every instance
User.prototype.addSkill = function (s) { this.skills.push(s); };

const a = new User('A'), b = new User('B');
a.addSkill('js');
console.log(b.skills);                 // [ 'js' ] (unexpected)
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function User(name) {
  this.name = name;                    // Step 1: own property
  this.skills = [];                    // Step 2 (FIX): each instance gets its own array
}
User.prototype.addSkill = function (s) { // Step 3: shared behavior (methods) stay on prototype
  this.skills.push(s);                 // pushes into this instance's array
};

// ============================================
// TEST CASES
// ============================================

const a = new User('A');
const b = new User('B');
a.addSkill('js');
console.log(a.skills);                 // Expected: [ 'js' ]
console.log(b.skills);                 // Expected: []
console.log(a.skills === b.skills);    // Expected: false
```

`this.skills = []` in the constructor creates a separate array on each object, shadowing nothing on the prototype. Methods are safe to share because they hold no state.
हिंदी: constructor में बना array हर object का अपना होता है, methods ही prototype पर share होते हैं।

## [Q130. Fix Event Listener Memory Leak](../../js-practice/03-fix-the-bug/130-event-listener-leak.md)

**Q.**

Each `mount()` adds a listener but never removes it, so handlers pile up. Add proper cleanup.

```javascript
// BUGGY CODE:
function mount(emitter) {
  emitter.on('tick', () => console.log('tick'));  // anonymous, cannot be removed
}
// calling mount() 3 times -> 3 handlers fire per event
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

const EventEmitter = require('events');            // Step 1: Node's emitter

function mount(emitter) {
  const handler = () => console.log('tick');       // Step 2: named reference to the handler
  emitter.on('tick', handler);                     // add listener
  return () => emitter.off('tick', handler);       // Step 3 (FIX): return cleanup function
}

// ============================================
// TEST CASES
// ============================================

const em = new EventEmitter();
const unmount1 = mount(em);
const unmount2 = mount(em);
console.log(em.listenerCount('tick'));             // Expected: 2
unmount1();                                        // clean first
unmount2();                                        // clean second
console.log(em.listenerCount('tick'));             // Expected: 0
```

`off` needs the exact same function reference that was passed to `on`. Returning a cleanup function lets callers (like React useEffect) release it on unmount.
हिंदी: `off` को वही function reference चाहिए जो `on` में दिया था, इसलिए cleanup function return करो।

## [Q131. Fix setTimeout Bug](../../js-practice/03-fix-the-bug/131-settimeout-bug.md)

**Q.**

`setTimeout` is called with the function RESULT, so it runs immediately instead of after 100ms. Fix it.

```javascript
// BUGGY CODE:
function sayHi(name) { console.log('Hi ' + name); }

setTimeout(sayHi('Aman'), 100);   // runs now, passes undefined to setTimeout
console.log('end');
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function sayHi(name) { console.log('Hi ' + name); } // Step 1: target function

setTimeout(() => sayHi('Aman'), 100);               // Step 2 (FIX): wrap in arrow, runs later
setTimeout(sayHi, 200, 'Riya');                     // Step 3 (FIX alt): extra args after delay
console.log('end');                                 // sync code first

// ============================================
// TEST CASES
// ============================================

// Expected output order:
// end
// Hi Aman     (after ~100ms)
// Hi Riya     (after ~200ms)
```

An arrow wrapper delays the call until the timer fires. Extra arguments to `setTimeout` are forwarded to the callback, avoiding the wrapper.
हिंदी: arrow wrapper call को timer तक रोकता है; extra arguments सीधे callback को मिलते हैं।

## [Q132. Fix Hoisting Bug](../../js-practice/03-fix-the-bug/132-hoisting-bug.md)

**Q.**

`total` should be 30 but the code throws `TypeError: add is not a function`. Fix it.

```javascript
// BUGGY CODE:
const total = add(10, 20);   // called before definition

var add = function (a, b) {
  return a + b;
};
console.log(total);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function add(a, b) {            // Step 1 (FIX): declaration is hoisted with its body
  return a + b;                 // Step 2: return sum
}

const total = add(10, 20);      // Step 3: safe to call even above the definition

// ============================================
// TEST CASES
// ============================================

console.log(total);             // Expected: 30
console.log(add(1, 2));         // Expected: 3
console.log(typeof add);        // Expected: function
```

Declarations are moved to the top with their body during compilation, so calling early works. Expressions assigned to `var` are `undefined` until the assignment line runs.
हिंदी: declaration का पूरा body ऊपर चला जाता है, इसलिए पहले call करना भी चलता है।

## [Q133. Fix Scope Bug](../../js-practice/03-fix-the-bug/133-scope-bug.md)

**Q.**

`result` is used outside the `if` block, and a missing declaration leaks a global. Find and fix both bugs.

```javascript
// BUGGY CODE:
function compute(flag) {
  if (flag) {
    let result = 10;      // block-scoped
  }
  leaked = 5;             // no declaration -> accidental global
  return result;          // ReferenceError
}
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function compute(flag) {
  'use strict';              // Step 1: strict mode throws on undeclared variables
  let result = 0;            // Step 2 (FIX): declare in outer function scope
  if (flag) {
    result = 10;             // Step 3: assign inside block, no redeclaration
  }
  const extra = 5;           // Step 4 (FIX): declared with const, not global
  return result + extra;     // visible here
}

// ============================================
// TEST CASES
// ============================================

console.log(compute(true));         // Expected: 15
console.log(compute(false));        // Expected: 5
console.log(typeof leaked);         // Expected: undefined (no global leak)
```

The outer `let` is visible to the inner block and to the return statement. Using `const` avoids creating a property on the global object.
हिंदी: बाहर declare किया variable block और return दोनों में दिखता है, और global leak नहीं होता।

## [Q134. Fix Comparison Bug (== vs ===)](../../js-practice/03-fix-the-bug/134-comparison-bug.md)

**Q.**

`isEmptyInput` wrongly treats `0` and `false` as empty. Fix the comparison.

```javascript
// BUGGY CODE:
function isEmptyInput(v) {
  return v == '';        // 0 == '' is true, false == '' is true
}
console.log(isEmptyInput(0));     // true (wrong)
console.log(isEmptyInput(false)); // true (wrong)
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function isEmptyInput(v) {
  return v === '';        // FIX: strict equality, no coercion
}

// Null/undefined check on purpose (the one good use of ==)
function isNil(v) {
  return v == null;       // true for both null and undefined only
}

// ============================================
// TEST CASES
// ============================================

console.log(isEmptyInput(0));         // Expected: false
console.log(isEmptyInput(false));     // Expected: false
console.log(isEmptyInput(''));        // Expected: true
console.log(isNil(undefined), isNil(0)); // Expected: true false
```

`===` never coerces, so `0`, `false` and `''` stay different. `v == null` is a safe shorthand because it matches only null and undefined.
हिंदी: `===` में coercion नहीं होता, इसलिए `0`, `false` और `''` अलग रहते हैं।

## [Q135. Fix Type Coercion Bug](../../js-practice/03-fix-the-bug/135-type-coercion-bug.md)

**Q.**

Values from an input are strings, so `+` concatenates instead of adding. Fix `total`.

```javascript
// BUGGY CODE:
const a = '10';                 // from input.value
const b = '20';
const total = a + b;            // '1020'
console.log(total);
console.log([5, 25, 100].sort()); // [100, 25, 5] (string sort)
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

const a = '10';                          // Step 1: string inputs
const b = '20';

const total = Number(a) + Number(b);     // Step 2 (FIX): convert to numbers first
const sorted = [5, 25, 100].sort((x, y) => x - y); // Step 3 (FIX): numeric comparator
const safe = Number('abc');              // Step 4: invalid input becomes NaN

// ============================================
// TEST CASES
// ============================================

console.log(total);                      // Expected: 30
console.log(sorted);                     // Expected: [ 5, 25, 100 ]
console.log(Number.isNaN(safe));         // Expected: true
```

`Number()` turns numeric strings into real numbers so `+` adds. The comparator `x - y` makes `sort` compare values instead of text.
हिंदी: `Number()` से `+` असली जोड़ करता है और comparator से sort संख्याओं पर चलता है।

## [Q136. Fix Object Mutation Bug](../../js-practice/03-fix-the-bug/136-object-mutation.md)

**Q.**

`withDiscount` mutates the original product object. Make it pure (return a new object, leave input unchanged).

```javascript
// BUGGY CODE:
function withDiscount(product) {
  product.price = product.price * 0.9;  // mutates caller's object
  return product;
}
const p = { name: 'Book', price: 100 };
withDiscount(p);
console.log(p.price);                   // 90 (original changed)
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function withDiscount(product) {
  return { ...product, price: product.price * 0.9 }; // Step 1 (FIX): copy + override price
}

const p = Object.freeze({ name: 'Book', price: 100 }); // Step 2: freeze to catch accidental mutation

// ============================================
// TEST CASES
// ============================================

const d = withDiscount(p);                // new discounted object
console.log(d.price);                     // Expected: 90
console.log(p.price);                     // Expected: 100
console.log(d === p);                     // Expected: false
```

Spread creates a new object, then `price` overrides the copied value. The original is never touched, which is what React state and Redux require.
हिंदी: spread नया object बनाता है और original कभी नहीं बदलता — React state के लिए यही चाहिए।

## [Q137. Fix Array Mutation Bug](../../js-practice/03-fix-the-bug/137-array-mutation.md)

**Q.**

`getTop3` should return the 3 highest scores without reordering the original array. Fix it.

```javascript
// BUGGY CODE:
function getTop3(scores) {
  return scores.sort((a, b) => b - a).slice(0, 3); // sort mutates scores
}
const s = [5, 9, 1, 7];
getTop3(s);
console.log(s);   // [9, 7, 5, 1] (original changed)
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function getTop3(scores) {
  return [...scores]               // Step 1 (FIX): copy so original stays intact
    .sort((a, b) => b - a)         // Step 2: sort the copy descending
    .slice(0, 3);                  // Step 3: take top three
}

// ============================================
// TEST CASES
// ============================================

const s = [5, 9, 1, 7];
console.log(getTop3(s));           // Expected: [ 9, 7, 5 ]
console.log(s);                    // Expected: [ 5, 9, 1, 7 ]
console.log(getTop3([2]));         // Expected: [ 2 ]
```

Spread creates a new array, so sorting changes only the copy. Callers keep their original order.
हिंदी: spread नई array बनाता है, इसलिए sort सिर्फ copy को बदलता है।

## [Q138. Fix Callback Hell Bug](../../js-practice/03-fix-the-bug/138-callback-hell.md)

**Q.**

Deeply nested callbacks are hard to read and handle errors poorly. Refactor to async/await.

```javascript
// BUGGY CODE:
getUser(1, (err, user) => {
  if (err) return console.log(err);
  getPosts(user.id, (err, posts) => {
    if (err) return console.log(err);
    getComments(posts[0], (err, comments) => {
      if (err) return console.log(err);
      console.log(comments);
    });
  });
});
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: callback-style helpers
const getUser = (id, cb) => setTimeout(() => cb(null, { id }), 10);                 // returns user
const getPosts = (uid, cb) => setTimeout(() => cb(null, ['post-' + uid]), 10);       // returns posts
const getComments = (post, cb) => setTimeout(() => cb(null, ['c1 on ' + post]), 10); // returns comments

// Step 2: generic promisify wrapper
const promisify = (fn) => (...args) =>
  new Promise((resolve, reject) =>
    fn(...args, (err, data) => (err ? reject(err) : resolve(data)))); // settle from callback

// Step 3 (FIX): flat async/await flow
async function main() {
  try {
    const user = await promisify(getUser)(1);              // wait for user
    const posts = await promisify(getPosts)(user.id);      // then posts
    const comments = await promisify(getComments)(posts[0]); // then comments
    return comments;                                       // final result
  } catch (err) {
    return 'error: ' + err;                                // single error handler
  }
}

// ============================================
// TEST CASES
// ============================================

main().then(console.log); // Expected: [ 'c1 on post-1' ]
```

`promisify` converts error-first callbacks into promises, and `await` flattens the pyramid. One try/catch handles errors from every step.
हिंदी: promisify callbacks को promise बनाता है और await से nesting खत्म हो जाती है।

## [Q139. Fix Race Condition Bug](../../js-practice/03-fix-the-bug/139-race-condition.md)

**Q.**

A user types "a" then "ab". The slow response for "a" arrives AFTER the one for "ab" and overwrites the result. Fix it so only the latest request wins.

```javascript
// BUGGY CODE:
let result = '';
const delay = { a: 50, ab: 10 };
const search = (q) => new Promise(r => setTimeout(() => r('results for ' + q), delay[q]));

async function onType(q) {
  result = await search(q);   // older request may finish last
}
onType('a'); onType('ab');
setTimeout(() => console.log(result), 100); // results for a (wrong)
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

let result = '';                                   // Step 1: shared output
let latestId = 0;                                  // Step 2: counter of newest request
const delay = { a: 50, ab: 10 };                   // 'a' is slower
const search = (q) => new Promise(r => setTimeout(() => r('results for ' + q), delay[q]));

async function onType(q) {
  const myId = ++latestId;                         // Step 3: claim an id for this call
  const data = await search(q);                    // wait for response
  if (myId !== latestId) return;                   // Step 4 (FIX): stale response, ignore
  result = data;                                   // only latest updates state
}

// ============================================
// TEST CASES
// ============================================

onType('a');                                       // slow, older
onType('ab');                                      // fast, newest
setTimeout(() => console.log(result), 100);        // Expected: results for ab
```

Each call remembers its own id; after awaiting, it checks whether a newer call started. Stale responses are dropped so the last request always wins.
हिंदी: हर call अपनी id याद रखती है और पुरानी response को छोड़ देती है।

## [Q140. Fix Null/Undefined Bug](../../js-practice/03-fix-the-bug/140-null-undefined-bug.md)

**Q.**

`getCity` crashes for users without an address, and `||` replaces a valid `0` quantity with 1. Fix both.

```javascript
// BUGGY CODE:
const getCity = (user) => user.address.city;     // TypeError if address missing
const getQty = (item) => item.qty || 1;          // 0 becomes 1 (wrong)

console.log(getCity({ name: 'A' }));
console.log(getQty({ qty: 0 }));
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

const getCity = (user) => user?.address?.city ?? 'Unknown'; // Step 1 (FIX): safe access + default
const getQty = (item) => item?.qty ?? 1;                    // Step 2 (FIX): keeps 0, defaults null/undefined

// ============================================
// TEST CASES
// ============================================

console.log(getCity({ name: 'A' }));              // Expected: Unknown
console.log(getCity({ address: { city: 'Pune' } })); // Expected: Pune
console.log(getCity(null));                       // Expected: Unknown
console.log(getQty({ qty: 0 }));                  // Expected: 0
console.log(getQty({}));                          // Expected: 1
```

`?.` returns undefined instead of throwing when a link is null/undefined. `??` falls back only for null/undefined, so valid falsy values like 0 survive.
हिंदी: `?.` error की जगह undefined देता है, और `??` 0 या '' जैसी valid values को नहीं बदलता।
