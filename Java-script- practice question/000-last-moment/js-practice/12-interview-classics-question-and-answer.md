# Interview Classics Q&A

## Important scenario Q&A

**Q. How do you compare two solutions out loud when both pass the samples?**

**A.** State inputs and edge cases, compare time and space complexity, and explain the invariant. Test a case that distinguishes the approaches.

## [Q291. var vs let vs const](../../js-practice/12-interview-classics/291-var-let-const.md)

**Q.**

Explain the differences between `var`, `let`, and `const`. Show code examples demonstrating: hoisting, scope, re-declaration, re-assignment, and temporal dead zone.

**A.**

```javascript
// ============================================
// SOLUTION — Full comparison
// ============================================

// 1. SCOPE
function scopeDemo() {
  if (true) {
    var x = 'var';    // function-scoped → visible outside the if block
    let y = 'let';    // block-scoped → only inside this if block
    const z = 'const'; // block-scoped → only inside this if block
  }
  console.log(x);  // 'var'          ← accessible outside block
  // console.log(y);  // ReferenceError ← block-scoped
  // console.log(z);  // ReferenceError ← block-scoped
}

// 2. HOISTING
console.log(a);  // undefined    ← var: hoisted + initialized as undefined
var a = 1;

// console.log(b);  // ReferenceError ← let: hoisted but TDZ
let b = 2;

// console.log(c);  // ReferenceError ← const: hoisted but TDZ
const c = 3;

// 3. RE-DECLARATION
var v = 1;
var v = 2;  // ✅ OK — var allows re-declaration

let l = 1;
// let l = 2;  // ❌ SyntaxError: Identifier 'l' already declared

const cn = 1;
// const cn = 2;  // ❌ SyntaxError

// 4. RE-ASSIGNMENT
var v2 = 1;
v2 = 2;  // ✅ OK

let l2 = 1;
l2 = 2;  // ✅ OK — let allows re-assignment

const cn2 = 1;
// cn2 = 2;  // ❌ TypeError: Assignment to constant variable

// 5. CONST DOESN'T MEAN IMMUTABLE (for objects/arrays)
const obj = { name: 'Arjun' };
obj.name = 'Priya';   // ✅ OK — modifying property (not re-assigning binding)
// obj = {};           // ❌ TypeError — re-assigning the binding

const arr = [1, 2, 3];
arr.push(4);           // ✅ OK — modifying array
// arr = [1, 2, 3, 4]; // ❌ TypeError

// ============================================
// COMPARISON TABLE (as code comments)
// ============================================

/*
Feature           var         let         const
─────────────────────────────────────────────────
Scope             function    block       block
Hoisted           yes (undef) yes (TDZ)  yes (TDZ)
Re-declare        yes         no          no
Re-assign         yes         yes         no
Initialize        optional    optional    required
Global property   yes         no          no
(in global scope)
*/
```

`var` was original JS — function-scoped with hoisting quirks. `let`/`const` added in ES6 to fix var's confusing behavior. `const` binding is constant — the object/array it points to can still be mutated.
हिंदी: `var` ES6 से पहले था — confusing behavior था; `let`/`const` ES6 में आए block scope के साथ।

## [Q292. == vs ===](../../js-practice/12-interview-classics/292-double-equals-vs-triple-equals.md)

**Q.**

Explain the difference between `==` (loose equality) and `===` (strict equality). Show examples where they differ, and explain why `NaN` never equals itself.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: === never converts types -> different types are always false
// Step 2: == converts types using the Abstract Equality algorithm
// Step 3: null == undefined is the ONLY special case that is true without coercion to number
// Step 4: NaN is the only value not equal to itself -> use Number.isNaN / Object.is

// Helper to print a comparison label and both results
function compare(label, a, b) {
  // Print label, loose result, strict result
  console.log(label, '| ==:', a == b, '| ===:', a === b); // log both results
}

// ============================================
// TEST CASES
// ============================================

compare('1 vs "1"      ', 1, '1');          // Expected: 1 vs "1"       | ==: true  | ===: false
compare('0 vs false    ', 0, false);        // Expected: 0 vs false     | ==: true  | ===: false
compare('"" vs 0       ', '', 0);           // Expected: "" vs 0        | ==: true  | ===: false
compare('null vs undef ', null, undefined); // Expected: null vs undef  | ==: true  | ===: false
compare('null vs 0     ', null, 0);         // Expected: null vs 0      | ==: false | ===: false
compare('[] vs false   ', [], false);       // Expected: [] vs false    | ==: true  | ===: false
compare('NaN vs NaN    ', NaN, NaN);        // Expected: NaN vs NaN     | ==: false | ===: false

console.log(Number.isNaN(NaN)); // Expected: true  (correct NaN check)
console.log(Object.is(NaN, NaN)); // Expected: true  (same-value equality)
console.log(Object.is(0, -0)); // Expected: false (=== says true here)
console.log({} == {}); // Expected: false (objects compare by reference)
```

`==` runs coercion rules (string/boolean -> number, object -> primitive), which gives surprising results. `===` skips all that, so results are predictable. `NaN` is defined by IEEE-754 as unequal to everything, even itself.
हिंदी: `==` में छुपा type conversion होता है इसलिए गड़बड़ होती है; `===` हमेशा safe है।

## [Q293. null vs undefined](../../js-practice/12-interview-classics/293-null-vs-undefined.md)

**Q.**

What is the difference between `null` and `undefined`? Show where each one appears naturally, how they behave in `typeof`, JSON, math, and default parameters.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: undefined appears automatically (uninitialized var, missing arg/property)
// Step 2: null is assigned manually to say "empty on purpose"
// Step 3: they are == equal but not === equal and have different typeof
// Step 4: they differ in JSON, Number() and default parameters

let declared;                         // declared, never assigned -> undefined
const user = { name: 'Asha' };        // object without an "age" key
function echo(x) { return x; }        // function that returns its argument
const emptyOnPurpose = null;          // developer-assigned empty value

// Default parameter: only undefined triggers the default, null does not
function greet(name = 'Guest') { return name; } // default applies to undefined only

// ============================================
// TEST CASES
// ============================================

console.log(declared);              // Expected: undefined
console.log(user.age);              // Expected: undefined (missing property)
console.log(echo());                // Expected: undefined (missing argument)
console.log(emptyOnPurpose);        // Expected: null
console.log(typeof undefined);      // Expected: undefined
console.log(typeof null);           // Expected: object  (famous legacy bug)
console.log(null == undefined);     // Expected: true
console.log(null === undefined);    // Expected: false
console.log(Number(null));          // Expected: 0
console.log(Number(undefined));     // Expected: NaN
console.log(JSON.stringify({ a: undefined, b: null })); // Expected: {"b":null}
console.log(greet(undefined));      // Expected: Guest
console.log(greet(null));           // Expected: null
console.log(null ?? 'fallback');    // Expected: fallback
```

The engine assigns `undefined` whenever something has no value yet. `null` is a real value that means "nothing", so defaults and JSON treat it differently. `typeof null === 'object'` is a historical bug kept for compatibility.
हिंदी: `undefined` engine देता है, `null` हम देते हैं; इसलिए default param और JSON में दोनों अलग चलते हैं।

## [Q294. Shallow vs Deep Copy](../../js-practice/12-interview-classics/294-shallow-vs-deep-copy.md)

**Q.**

Explain shallow copy vs deep copy in JavaScript. Implement both. What methods create shallow copies? How do you deep copy an object?

**A.**

```javascript
// ============================================
// SOLUTION — Shallow vs Deep Copy
// ============================================

const original = {
  name: 'Arjun',
  address: { city: 'Mumbai', pin: '400001' },  // nested object
  hobbies: ['coding', 'chess']                 // nested array
};

// ─── SHALLOW COPY METHODS ──────────────────────────────────────

// Method 1: Object.assign()
const shallow1 = Object.assign({}, original);

// Method 2: Spread operator
const shallow2 = { ...original };

// Method 3: Array.from() / slice() (for arrays)
const arr = [1, [2, 3], [4, 5]];
const shallowArr = [...arr];          // or arr.slice()

// PROBLEM with shallow copy:
shallow1.name = 'Priya';        // ✅ doesn't affect original
shallow1.address.city = 'Delhi'; // ❌ AFFECTS original! (shared reference)

console.log(original.name);          // 'Arjun'  ← unaffected
console.log(original.address.city);  // 'Delhi'  ← CHANGED! (shallow copy problem)

// ─── DEEP COPY METHODS ─────────────────────────────────────────

// Method 1: JSON.parse(JSON.stringify()) — simple but has limitations
const deep1 = JSON.parse(JSON.stringify(original));
deep1.address.city = 'Pune';
console.log(original.address.city);  // 'Mumbai' ← unaffected ✅

// Method 2: structuredClone() — modern, recommended (Node 17+, modern browsers)
const deep2 = structuredClone(original);
deep2.address.city = 'Bangalore';
console.log(original.address.city);  // 'Mumbai' ← unaffected ✅

// ============================================
// TEST CASES
// ============================================

const user = {
  id: 1,
  profile: { name: 'Arjun', role: 'admin' },
  scores: [100, 200, 300]
};

// Shallow copy test:
const shallowUser = { ...user };
shallowUser.id = 99;                      // primitive — safe
shallowUser.profile.name = 'Priya';      // MUTATES original.profile.name!
shallowUser.scores.push(400);            // MUTATES original.scores!

console.log(user.id);               // 1     ← unaffected (primitive)
console.log(user.profile.name);     // 'Priya' ← MUTATED (reference shared)
console.log(user.scores);           // [100,200,300,400] ← MUTATED

// Deep copy test:
const deepUser = structuredClone(user);
deepUser.profile.name = 'Raj';
deepUser.scores.push(500);

console.log(user.profile.name);  // 'Priya' ← unaffected
console.log(user.scores);        // [100,200,300,400] ← unaffected
```

Shallow copy creates a new object but nested objects still point to same memory. Deep copy recursively copies every level so no references are shared. `structuredClone` is the modern standard; JSON trick fails for functions/Date/undefined.
हिंदी: Shallow copy new object बनाता है पर nested references share होते हैं; deep copy हर level completely copy करता है।

## [Q295. synchronous vs asynchronous](../../js-practice/12-interview-classics/295-sync-vs-async.md)

**Q.**

Explain synchronous vs asynchronous JavaScript. Write code that mixes sync code, a `setTimeout`, a Promise and `async/await`, and predict the exact print order.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: all sync code runs first on the call stack
// Step 2: then microtasks (Promise .then, await continuation)
// Step 3: then macrotasks (setTimeout, setInterval)

// A helper that resolves after ms milliseconds (fake network call)
const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms)); // wraps timer in a Promise

// An async function: runs sync until the first await
async function fetchUser() {
  console.log('3: inside fetchUser (still sync)'); // runs immediately when called
  await delay(10);                                  // pauses here, gives control back
  console.log('7: fetchUser resumed after await');  // runs after 10ms
}

// ============================================
// TEST CASES
// ============================================

console.log('1: start');                                   // sync
setTimeout(() => console.log('6: setTimeout 0'), 0);       // macrotask, runs later
Promise.resolve().then(() => console.log('5: promise'));   // microtask, runs before timers
fetchUser();                                                // logs "3" synchronously
console.log('4: end');                                      // sync, last sync line

// Expected output (in order):
// 1: start
// 3: inside fetchUser (still sync)
// 4: end
// 5: promise
// 6: setTimeout 0
// 7: fetchUser resumed after await
```

The call stack must be empty before any queued callback runs. Microtasks (promises) are drained before the next macrotask (timers). `await` splits a function: code before it is sync, code after it is a microtask.
हिंदी: पहले पूरा sync code, फिर promises (microtask), फिर timers (macrotask) चलते हैं।

## [Q296. call stack vs event loop](../../js-practice/12-interview-classics/296-call-stack-vs-event-loop.md)

**Q.**

What is the call stack, what is the event loop, and how do they work together? Demonstrate stack order (LIFO), a stack overflow, and how the loop schedules microtasks and macrotasks.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: nested calls are pushed on the stack and popped in reverse (LIFO)
// Step 2: infinite recursion overflows the stack -> RangeError
// Step 3: async callbacks wait in queues until the stack is empty

function c() { console.log('c runs (top of stack)'); } // innermost function
function b() { console.log('b start'); c(); console.log('b end'); } // calls c
function a() { console.log('a start'); b(); console.log('a end'); } // calls b

function recurse() { recurse(); } // never returns -> grows stack until limit

// ============================================
// TEST CASES
// ============================================

try {
  recurse();                                 // keep pushing frames
} catch (e) {
  console.log('overflow caught:', e instanceof RangeError); // Expected: overflow caught: true
}

console.log('script start');                                  // sync
a();                                                          // see stack order below
setTimeout(() => console.log('timeout (macrotask)'), 0);      // goes to macrotask queue
Promise.resolve().then(() => console.log('promise (microtask)')); // goes to microtask queue
console.log('script end');                                    // sync

// Expected output (in order):
// overflow caught: true
// script start
// a start
// b start
// c runs (top of stack)
// b end
// a end
// script end
// promise (microtask)
// timeout (macrotask)
```

`a -> b -> c` push in order and pop in reverse, so "b end" prints after "c". `setTimeout` and `.then` only register callbacks; the event loop runs them once the stack is empty, microtasks first. Too many frames means `RangeError`.
हिंदी: Stack LIFO चलता है; event loop खाली stack देखकर पहले microtask फिर macrotask चलाता है।

## [Q297. prototype vs class](../../js-practice/12-interview-classics/297-prototype-vs-class.md)

**Q.**

Is an ES6 `class` different from prototype-based constructor functions? Show both styles, prove they share the same mechanism, and list the real differences.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: old style — constructor function + methods on prototype
// Step 2: new style — class with constructor + methods
// Step 3: compare: both create prototype links; class adds safety rules

// --- Prototype style ---
function PersonProto(name) { this.name = name; }          // constructor function
PersonProto.prototype.greet = function () {               // shared method on prototype
  return 'Hi, ' + this.name;                              // uses instance data
};

// --- Class style ---
class Person {
  constructor(name) { this.name = name; }                 // same as constructor function
  greet() { return 'Hi, ' + this.name; }                  // goes on Person.prototype
}

// Inheritance with class
class Student extends Person {
  constructor(name, school) { super(name); this.school = school; } // call parent constructor
  info() { return this.name + ' @ ' + this.school; }      // child method
}

// ============================================
// TEST CASES
// ============================================

const p1 = new PersonProto('Asha');                       // prototype-style instance
const p2 = new Person('Ravi');                            // class-style instance
const p3 = new Person('Meera');                           // another class instance

console.log(p1.greet());                                  // Expected: Hi, Asha
console.log(p2.greet());                                  // Expected: Hi, Ravi
console.log(typeof Person);                               // Expected: function
console.log(Object.getPrototypeOf(p2) === Person.prototype); // Expected: true
console.log(p2.greet === p3.greet);                       // Expected: true (shared method)
console.log(new Student('Neha', 'DPS').info());           // Expected: Neha @ DPS
console.log(Object.getPrototypeOf(Student.prototype) === Person.prototype); // Expected: true

try { Person('x'); } catch (e) { console.log(e instanceof TypeError); } // Expected: true (needs new)
console.log(PersonProto('x') === undefined);              // Expected: true (no error, but leaks this)
```

Both styles set `instance.__proto__ = Constructor.prototype`, so lookups walk the same chain. `class` adds guard rails: must use `new`, body is strict mode, not hoisted like functions, and methods are non-enumerable.
हिंदी: दोनों में chain same है; class सिर्फ़ safe और साफ़ syntax देता है (`new` ज़रूरी, strict mode)।

## [Q298. arrow vs regular function](../../js-practice/12-interview-classics/298-arrow-vs-regular-function.md)

**Q.**

List the key differences between arrow functions and regular functions: `this`, `new`, `prototype`, and use as object methods. Prove each with code.

**A.**

```javascript
'use strict'; // strict mode so a lost `this` is undefined (not the global object)

// ============================================
// SOLUTION
// ============================================

// Step 1: regular function -> `this` depends on HOW it is called
// Step 2: arrow function -> `this` is fixed by WHERE it is defined
// Step 3: arrows cannot be constructors and have no prototype

const team = {
  name: 'Alpha',                                   // data used through `this`
  regularMethod() { return this.name; },           // good: this = team when called as team.x()
  arrowMethod: () => typeof this,                  // bad: this is the outer (module) scope, not team
  listRegular() {
    // callback is a regular function -> loses this in strict mode
    return ['x'].map(function () { return typeof this; }); // this is undefined here
  },
  listArrow() {
    // callback is an arrow -> keeps this from listArrow (the team object)
    return ['x'].map(() => this.name);             // this = team
  },
};

function RegularFn() {}                            // regular function
const arrowFn = () => {};                          // arrow function

// ============================================
// TEST CASES
// ============================================

console.log(team.regularMethod());                 // Expected: Alpha
console.log(team.arrowMethod());                   // Expected: object  (module.exports, NOT team)
console.log(team.listRegular());                   // Expected: [ 'undefined' ]
console.log(team.listArrow());                     // Expected: [ 'Alpha' ]
console.log(typeof RegularFn.prototype);           // Expected: object
console.log(arrowFn.prototype);                    // Expected: undefined
try { new arrowFn(); } catch (e) { console.log(e instanceof TypeError); } // Expected: true
console.log((function () { return arguments.length; })(1, 2, 3)); // Expected: 3
console.log(((...args) => args.length)(1, 2, 3));  // Expected: 3 (use rest instead of arguments)
```

A regular function gets a fresh `this` per call (decided by the caller). An arrow captures `this` once from its surrounding scope, which is great for callbacks but wrong for object methods and constructors.
हिंदी: Regular function में `this` call करने के तरीके से तय होता है; arrow में लिखने की जगह से।

## [Q299. map vs forEach vs filter vs reduce](../../js-practice/12-interview-classics/299-map-filter-reduce-foreach.md)

**Q.**

Explain the difference between `map`, `forEach`, `filter`, and `reduce`. Show practical examples for each. When would you use each one?

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

const products = [
  { name: 'Phone', price: 500, category: 'Electronics', stock: 5 },
  { name: 'Laptop', price: 1200, category: 'Electronics', stock: 0 },
  { name: 'Chair', price: 200, category: 'Furniture', stock: 10 },
  { name: 'Desk', price: 350, category: 'Furniture', stock: 3 },
  { name: 'Tablet', price: 400, category: 'Electronics', stock: 8 },
];

// ─── MAP: Transform each element → returns new array (same length) ───
const prices = products.map(p => p.price);
console.log(prices);  // [500, 1200, 200, 350, 400]

const displayItems = products.map(p => ({
  label: `${p.name} — ₹${p.price}`,
  inStock: p.stock > 0
}));
// [{ label: 'Phone — ₹500', inStock: true }, ...]

// ─── FILTER: Select elements matching condition → shorter array ───
const inStock = products.filter(p => p.stock > 0);
console.log(inStock.map(p => p.name));  // ['Phone', 'Chair', 'Desk', 'Tablet']

const electronics = products.filter(p => p.category === 'Electronics');
const affordable = products.filter(p => p.price < 500);

// ─── REDUCE: Accumulate to single value ───
const totalValue = products.reduce((sum, p) => sum + p.price, 0);
console.log(totalValue);  // 2650

// Group by category:
const grouped = products.reduce((acc, p) => {
  if (!acc[p.category]) acc[p.category] = [];
  acc[p.category].push(p.name);
  return acc;
}, {});
// { Electronics: ['Phone', 'Laptop', 'Tablet'], Furniture: ['Chair', 'Desk'] }

// Max price:
const maxPrice = products.reduce((max, p) => p.price > max ? p.price : max, 0);
console.log(maxPrice);  // 1200

// ─── FOREACH: Side effects (logging, DOM updates, mutations) ───
products.forEach(p => {
  console.log(`${p.name}: ₹${p.price}`);  // side effect: console.log
});

// Update external state:
const cart = [];
inStock.forEach(p => cart.push(p.name));  // side effect: mutation

// ============================================
// KEY DIFFERENCES TABLE (as comments)
// ============================================

/*
Method      Returns           Original array   Use when
─────────────────────────────────────────────────────────
map         new array         unchanged        Transform each element
filter      new array         unchanged        Select elements
reduce      single value      unchanged        Accumulate/combine
forEach     undefined         unchanged        Side effects only

PERFORMANCE: all are O(n). forEach is slightly faster (no return value tracking).
CHAINING: map/filter return arrays so they chain; forEach doesn't.
*/

// CHAINING EXAMPLE (elegant data pipeline):
const result = products
  .filter(p => p.stock > 0)         // only in-stock
  .filter(p => p.price < 600)        // affordable
  .map(p => ({ name: p.name, price: p.price }))  // pick fields
  .sort((a, b) => a.price - b.price); // sort by price

console.log(result);
// [{ name: 'Chair', price: 200 }, { name: 'Tablet', price: 400 }, { name: 'Phone', price: 500 }]
```

map/filter return new arrays (pure, chainable). reduce accumulates to any type (number, object, array). forEach is for side effects and returns undefined — cannot be chained. Never use forEach when you need the result.
हिंदी: map/filter chain हो सकते हैं; reduce single value देता है; forEach undefined return करता है — chain नहीं होता।

## [Q300. Promise vs async/await](../../js-practice/12-interview-classics/300-promise-vs-async-await.md)

**Q.**

What is the difference between Promises and async/await? Show the same code in both styles. When would you prefer one over the other?

**A.**

```javascript
// ============================================
// SOLUTION — Same logic, two styles
// ============================================

// SCENARIO: Fetch user, then fetch their orders

// ─── PROMISE CHAIN STYLE ──────────────────────────────────────
function getUserOrdersPromise(userId) {
  return fetchUser(userId)
    .then(user => {
      console.log('User:', user.name);
      return fetchOrders(user.id);  // return next promise
    })
    .then(orders => {
      console.log('Orders:', orders.length);
      return orders;
    })
    .catch(error => {
      console.error('Error:', error.message);
      throw error;  // re-throw to propagate
    });
}

// ─── ASYNC/AWAIT STYLE ──────────────────────────────────────
async function getUserOrdersAsync(userId) {
  try {
    const user = await fetchUser(userId);    // pauses here until resolved
    console.log('User:', user.name);
    
    const orders = await fetchOrders(user.id);  // pauses here
    console.log('Orders:', orders.length);
    
    return orders;  // auto-wrapped in Promise.resolve()
  } catch (error) {
    console.error('Error:', error.message);
    throw error;
  }
}

// ─── PARALLEL vs SEQUENTIAL ──────────────────────────────────

// WRONG: sequential when parallel is possible
async function sequential() {
  const user = await fetchUser(1);    // waits for user
  const posts = await fetchPosts(1);  // THEN fetches posts — unnecessarily slow!
  return { user, posts };
}

// CORRECT: parallel with Promise.all
async function parallel() {
  const [user, posts] = await Promise.all([  // both start simultaneously
    fetchUser(1),
    fetchPosts(1)
  ]);
  return { user, posts };
}

// ============================================
// TEST CASES
// ============================================

// Mock functions:
const fetchUser = (id) => new Promise(resolve =>
  setTimeout(() => resolve({ id, name: 'Arjun' }), 100)
);
const fetchOrders = (id) => new Promise(resolve =>
  setTimeout(() => resolve([{ item: 'Phone' }, { item: 'Laptop' }]), 100)
);
const fetchPosts = (id) => new Promise(resolve =>
  setTimeout(() => resolve([{ title: 'Hello' }]), 100)
);

// Both styles produce same result:
getUserOrdersPromise(1).then(orders => console.log(orders));
// Expected: [{item:'Phone'},{item:'Laptop'}]

getUserOrdersAsync(1).then(orders => console.log(orders));
// Expected: [{item:'Phone'},{item:'Laptop'}]
```

`async` functions always return a Promise. `await` pauses execution of the async function (not the whole thread) and resumes when the Promise settles. Under the hood, async/await is generator-based Promise chaining.
हिंदी: `async` function हमेशा Promise return करता है; `await` function को pause करता है — thread नहीं रुकती।

## [Q301. Closure Real Use Case](../../js-practice/12-interview-classics/301-closure-real-use-case.md)

**Q.**

Explain closures with 3 real-world use cases. Implement:
1. A counter factory
2. A private data pattern
3. A function with "memory"

**A.**

```javascript
// ============================================
// SOLUTION — 3 Real Use Cases
// ============================================

// ─── USE CASE 1: Counter Factory ─────────────────────────────
function createCounter(start = 0, step = 1) {
  let count = start;  // private to this closure
  
  return {
    increment() { count += step; return count; },
    decrement() { count -= step; return count; },
    reset()     { count = start; return count; },
    getCount()  { return count; }
  };
}

const counter1 = createCounter(0, 1);
const counter2 = createCounter(10, 5);  // independent counter

console.log(counter1.increment());  // 1
console.log(counter1.increment());  // 2
console.log(counter2.increment());  // 15 (independent)
console.log(counter1.getCount());   // 2 (not affected by counter2)

// ─── USE CASE 2: Private Data (encapsulation) ─────────────────
function createUser(name, password) {
  // password is PRIVATE — can never be accessed directly
  let _password = password;
  let loginAttempts = 0;
  
  return {
    getName() { return name; },
    login(pwd) {
      loginAttempts++;
      if (loginAttempts > 3) return 'Account locked!';
      return _password === pwd ? 'Welcome!' : 'Wrong password';
    },
    getAttempts() { return loginAttempts; }
    // No way to read _password directly!
  };
}

const user = createUser('Arjun', 'secret123');
console.log(user.getName());          // 'Arjun'
console.log(user.login('wrong'));      // 'Wrong password'
console.log(user.login('secret123')); // 'Welcome!'
// console.log(user._password);       // undefined — truly private!

// ─── USE CASE 3: Memoize / Function with Memory ──────────────
function makeMultiplier(factor) {
  // factor is "remembered" by the returned function
  return function(number) {
    return number * factor;
  };
}

const double = makeMultiplier(2);
const triple = makeMultiplier(3);
const taxCalc = makeMultiplier(1.18);  // GST calculator

console.log(double(5));    // 10
console.log(triple(5));    // 15
console.log(taxCalc(100)); // 118

// ============================================
// TEST CASES
// ============================================

// React real use case — event handlers in loops:
function setupButtons() {
  const buttons = ['Home', 'About', 'Contact'];
  
  return buttons.map((name, index) => {
    // Each button handler "closes over" its own name and index
    return {
      name,
      onClick: () => console.log(`Clicked: ${name} (index ${index})`)
    };
  });
}

const btns = setupButtons();
btns[0].onClick();  // 'Clicked: Home (index 0)'
btns[2].onClick();  // 'Clicked: Contact (index 2)'
```

When `createCounter` returns, its `count` variable normally would be garbage collected. But the returned functions (increment/decrement) still reference `count` — so JS keeps it alive in a "closure." Each `createCounter` call creates an independent closure.
हिंदी: Outer function return होने के बाद भी inner function variables को याद रखती है — यही closure है।

## [Q302. `this` — 5 Scenarios](../../js-practice/12-interview-classics/302-this-5-scenarios.md)

**Q.**

Explain and demonstrate `this` in 5 different scenarios:
1. Global context
2. Method call
3. Plain function call
4. Arrow function
5. Constructor (`new`)

Also show `call`, `apply`, `bind`.

**A.**

```javascript
// ============================================
// 5 THIS SCENARIOS
// ============================================

// SCENARIO 1: Global context
console.log(this);          // window (browser) / {} (Node.js module)
function globalFn() {
  console.log(this);        // window (non-strict) / undefined (strict mode)
}
globalFn();

// SCENARIO 2: Method call (object before the dot)
const person = {
  name: 'Arjun',
  greet() {
    console.log(this.name);  // this = person (obj before the dot)
  }
};
person.greet();   // 'Arjun' ✅

// DETACHED method — loses context:
const greet = person.greet;
greet();          // undefined (strict) / '' (non-strict) — no object!

// SCENARIO 3: Plain function call
function showThis() {
  console.log(this);
}
showThis();         // window (non-strict) / undefined (strict)

'use strict';
function strictFn() {
  console.log(this);  // undefined in strict mode
}
strictFn();

// SCENARIO 4: Arrow function (lexical this — inherits from outer scope)
const obj = {
  name: 'Priya',
  
  // Regular method — this = obj ✅
  greetRegular() {
    console.log(this.name);  // 'Priya'
  },
  
  // Arrow — this = outer scope (NOT obj!) ❌
  greetArrow: () => {
    console.log(this.name);  // undefined — arrow doesn't bind obj
  },
  
  // Arrow inside regular method — this = obj ✅
  greetDelayed() {
    setTimeout(() => {
      console.log(this.name);  // 'Priya' — arrow inherits this from greetDelayed
    }, 100);
  }
};

obj.greetRegular();  // 'Priya'
obj.greetArrow();    // undefined (arrow = lexical, no obj binding)
obj.greetDelayed();  // 'Priya' (arrow inherits from method's this)

// SCENARIO 5: Constructor with new
function Person(name) {
  this.name = name;  // this = new empty object
  // implicitly returns this
}

const user = new Person('Arjun');
console.log(user.name);  // 'Arjun'

class Animal {
  constructor(type) {
    this.type = type;   // this = new instance
  }
  speak() {
    console.log(`${this.type} speaks`);
  }
}
const cat = new Animal('Cat');
cat.speak();  // 'Cat speaks'

// ============================================
// call / apply / bind
// ============================================

function introduce(greeting, punctuation) {
  console.log(`${greeting}, I'm ${this.name}${punctuation}`);
}

const arjun = { name: 'Arjun' };
const priya = { name: 'Priya' };

introduce.call(arjun, 'Hello', '!');    // "Hello, I'm Arjun!"
introduce.apply(priya, ['Hi', '.']);    // "Hi, I'm Priya."
const greetArjun = introduce.bind(arjun, 'Hey');
greetArjun('?');  // "Hey, I'm Arjun?"

// ============================================
// TEST CASES
// ============================================

// Tricky: class method passed as callback
class Counter {
  constructor() { this.count = 0; }
  
  increment() { this.count++; console.log(this.count); }
  
  start() {
    setInterval(this.increment, 1000);         // ❌ loses this!
    setInterval(this.increment.bind(this), 1000); // ✅ bind fixes it
    setInterval(() => this.increment(), 1000);    // ✅ arrow fixes it
  }
}
```

`this` is dynamic in regular functions — set at call time by 4 rules (global, method, new, explicit). Arrow functions have no own `this` — they look up `this` from the enclosing lexical scope at definition time. `bind/call/apply` explicitly set `this`.
हिंदी: Regular function में `this` runtime पर decide होती है; arrow function में lexical scope से आती है।

## [Q303. hoisting — 5 scenarios](../../js-practice/12-interview-classics/303-hoisting-5-scenarios.md)

**Q.**

Show 5 hoisting scenarios: `var`, `let`/`const` (TDZ), function declaration, function expression, and `class`. Predict what each one prints or throws.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: var -> hoisted and initialized with undefined
// Step 2: let/const -> hoisted but uninitialized (Temporal Dead Zone)
// Step 3: function declaration -> hoisted with its body
// Step 4: function expression -> only the variable is hoisted (as undefined)
// Step 5: class -> hoisted but in TDZ like let

// Helper: run a function and print either its result or the error name
function attempt(label, fn) {
  try {
    console.log(label, '->', fn());        // print the returned value
  } catch (e) {
    console.log(label, '->', e.name);      // print ReferenceError / TypeError
  }
}

// Scenario 1: var
attempt('1 var', () => { const r = typeof a1; var a1 = 5; return r + ' / ' + a1; }); // reads before assignment

// Scenario 2: let (TDZ)
attempt('2 let', () => { const r = b2; let b2 = 5; return r; }); // read inside TDZ

// Scenario 3: function declaration
attempt('3 declaration', () => { return sayHi(); function sayHi() { return 'hi'; } }); // callable before definition

// Scenario 4: function expression stored in var
attempt('4 expression', () => { const r = typeof greet; var greet = function () {}; return r; }); // only var is hoisted
attempt('4b calling it', () => { greet2(); var greet2 = function () {}; }); // calling undefined

// Scenario 5: class
attempt('5 class', () => { const o = new Box(); class Box {} return o; }); // class is in TDZ

// ============================================
// TEST CASES (Expected output)
// ============================================
// 1 var -> undefined / 5
// 2 let -> ReferenceError
// 3 declaration -> hi
// 4 expression -> undefined
// 4b calling it -> TypeError
// 5 class -> ReferenceError
```

During the creation phase the engine scans declarations. `var` gets `undefined`, functions get their body, and `let/const/class` get no value until their line runs. Touching them early throws `ReferenceError`.
हिंदी: Creation phase में engine सब declarations देख लेता है; `let/const/class` की line आने तक वे इस्तेमाल नहीं हो सकते।

## [Q304. scope chain example](../../js-practice/12-interview-classics/304-scope-chain-example.md)

**Q.**

Explain the scope chain with a nested-function example. Show variable lookup, shadowing, and prove that scope is lexical (decided where code is written, not where it is called).

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: inner function looks in its own scope first
// Step 2: then in the parent function's scope, then up to global
// Step 3: a closer variable with the same name shadows the outer one
// Step 4: scope is lexical — calling from elsewhere does not change the chain

const level = 'global';                    // global scope variable

function outer() {
  const level = 'outer';                   // shadows global `level` inside outer
  const outerOnly = 'outerOnly';           // exists only in outer (and its children)

  function inner() {
    const innerOnly = 'innerOnly';         // exists only in inner
    // lookup: innerOnly (own) -> outerOnly (parent) -> level (parent, shadowed) -> globalThis
    return [innerOnly, outerOnly, level];  // read from three different scopes
  }

  return inner();                          // run inner and return its result
}

function showLevel() { return level; }     // defined at global level -> sees global `level`

function caller() {
  const level = 'caller';                  // local variable in caller
  return showLevel();                      // called here, but scope is where showLevel was written
}

// ============================================
// TEST CASES
// ============================================

console.log(outer());                      // Expected: [ 'innerOnly', 'outerOnly', 'outer' ]
console.log(caller());                     // Expected: global  (lexical, NOT 'caller')
console.log(typeof outerOnly);             // Expected: undefined (not reachable from global)
console.log(typeof level);                 // Expected: string
console.log(showLevel());                  // Expected: global

// Block scope also forms a link in the chain
{
  const level = 'block';                   // shadows only inside this block
  console.log(level);                      // Expected: block
}
console.log(level);                        // Expected: global
```

Every function remembers the scope it was created in. Lookup climbs that saved chain until the name is found, else `ReferenceError`. Parents can never see children's variables, only the reverse.
हिंदी: हर function अपनी बनने की scope याद रखता है; lookup ऊपर की तरफ़ जाता है, नीचे की तरफ़ कभी नहीं।

## [Q305. IIFE use case](../../js-practice/12-interview-classics/305-iife-use-case.md)

**Q.**

What is an IIFE (Immediately Invoked Function Expression) and when is it useful? Show 3 real uses: private state, avoiding global pollution / the old `var` loop fix, and an async IIFE.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: wrap function in parentheses so it is an expression
// Step 2: add () at the end to call it immediately
// Step 3: variables inside stay private; only what you return is exposed

// Use 1: module pattern — private state + public API
const counter = (function () {
  let count = 0;                           // private, cannot be touched from outside
  return {
    inc() { return ++count; },             // public method that updates private state
    get() { return count; },               // public getter
  };
})();                                      // called immediately, result stored in counter

// Use 2: fix the classic var-in-loop problem (pre-ES6 way)
const fns = [];                            // will hold three functions
for (var i = 0; i < 3; i++) {
  (function (j) {                          // IIFE gets its own copy `j` per iteration
    fns.push(() => j);                     // closure captures j (0, 1, 2)
  })(i);                                   // pass current i in
}

// Use 3: async IIFE — use await at top level of a CommonJS script
(async () => {
  const data = await Promise.resolve('loaded'); // await allowed inside async IIFE
  console.log('3:', data);                 // Expected: 3: loaded
})();

// Use 0: no global pollution
(function () {
  var temp = 'secret';                     // stays inside the IIFE
})();

// ============================================
// TEST CASES
// ============================================

console.log(counter.inc());                // Expected: 1
console.log(counter.inc());                // Expected: 2
console.log(counter.get());                // Expected: 2
console.log(counter.count);                // Expected: undefined (private)
console.log(typeof temp);                  // Expected: undefined (no leak)
console.log(fns.map((f) => f()));          // Expected: [ 0, 1, 2 ]
// (async IIFE line "3: loaded" prints last, after all sync logs)
```

Functions create scope, and an IIFE runs right away, so its variables never reach the outer scope. Closures let returned functions keep using those private variables.
हिंदी: Function अपनी scope बनाता है और IIFE तुरंत चलता है, इसलिए अंदर के variables बाहर leak नहीं होते।

## [Q306. currying real use case](../../js-practice/12-interview-classics/306-currying-use-case.md)

**Q.**

What is currying? Implement a generic `curry` function and show a real use case: creating reusable, pre-configured functions (API URL builder and logger).

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: read how many arguments the original function needs (fn.length)
// Step 2: collect arguments across calls until we have enough
// Step 3: when enough, call the original; otherwise return another function

function curry(fn) {
  return function curried(...args) {            // collects args of this call
    if (args.length >= fn.length) {             // enough arguments collected?
      return fn.apply(this, args);              // yes -> run the original function
    }
    return (...more) => curried.apply(this, [...args, ...more]); // no -> wait for more
  };
}

// Real use case 1: reusable API URL builders
const buildUrl = curry((base, resource, id) => `${base}/${resource}/${id}`); // 3-arg function
const api = buildUrl('https://api.example.com');   // base fixed once
const usersApi = api('users');                     // resource fixed
const postsApi = api('posts');                     // another pre-configured function

// Real use case 2: logger with preset level
const log = curry((level, module, msg) => `[${level}] ${module}: ${msg}`); // 3-arg function
const logError = log('ERROR');                     // level fixed

// ============================================
// TEST CASES
// ============================================

const add3 = curry((a, b, c) => a + b + c);        // simple curried sum

console.log(add3(1)(2)(3));                        // Expected: 6
console.log(add3(1, 2)(3));                        // Expected: 6
console.log(add3(1)(2, 3));                        // Expected: 6
console.log(usersApi(7));                          // Expected: https://api.example.com/users/7
console.log(postsApi(42));                         // Expected: https://api.example.com/posts/42
console.log(logError('auth')('token expired'));    // Expected: [ERROR] auth: token expired
```

`curried` keeps the collected arguments in a closure and compares their count with `fn.length`. Each partial call returns a new function, so every step is a reusable, pre-configured function.
हिंदी: Closure पहले के arguments याद रखता है; जब ज़रूरी arguments पूरे हों तभी असली function चलता है।

## [Q307. memoization real use case](../../js-practice/12-interview-classics/307-memoization-use-case.md)

**Q.**

What is memoization? Implement a generic `memoize` helper and show a real use case: caching an expensive pure function and speeding up recursive Fibonacci from exponential to linear time.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: keep a cache (Map) in a closure
// Step 2: build a key from the arguments
// Step 3: if key exists return cached result, else compute, store, return

function memoize(fn) {
  const cache = new Map();                    // private cache: key -> result
  return function (...args) {
    const key = JSON.stringify(args);         // turn arguments into a string key
    if (cache.has(key)) {                     // cache hit?
      return cache.get(key);                  // return stored result, skip computation
    }
    const result = fn.apply(this, args);      // cache miss -> compute
    cache.set(key, result);                   // store for next time
    return result;                            // return fresh result
  };
}

// Use case 1: expensive function, count how often the real work happens
let computeCount = 0;                         // counts real computations
const slowSquare = memoize((n) => {
  computeCount++;                             // increments only on cache miss
  return n * n;                               // pretend this is expensive
});

// Use case 2: recursive Fibonacci (recursion calls the MEMOIZED version)
const fib = memoize((n) => (n < 2 ? n : fib(n - 1) + fib(n - 2))); // each n computed once

// ============================================
// TEST CASES
// ============================================

console.log(slowSquare(4));                   // Expected: 16
console.log(slowSquare(4));                   // Expected: 16 (from cache)
console.log(slowSquare(5));                   // Expected: 25
console.log(computeCount);                    // Expected: 2 (4 computed once, 5 once)
console.log(fib(10));                         // Expected: 55
console.log(fib(50));                         // Expected: 12586269025 (instant; naive would take minutes)
```

The cache lives in a closure, so it survives between calls. Fibonacci recomputes the same subproblems exponentially; with a cache each `n` is computed once, giving O(n).
हिंदी: Cache closure में रहता है इसलिए calls के बीच बचा रहता है; Fibonacci में हर n सिर्फ़ एक बार compute होता है।

## [Q308. Debounce Real Use Case](../../js-practice/12-interview-classics/308-debounce-use-case.md)

**Q.**

Explain debounce with a real-world use case. Build a working search input with debounce. How is it different from throttle?

**A.**

```javascript
// ============================================
// REAL USE CASE: Search Input
// ============================================

// PROBLEM WITHOUT DEBOUNCE:
// User types "react hooks" = 10 characters = 10 API calls!
// Every keystroke fires searchAPI

// SOLUTION WITH DEBOUNCE:
// Wait until user stops typing for 300ms, THEN call API
// "react hooks" → only 1 API call (300ms after last keystroke)

function debounce(fn, delay) {
  let timerId;
  return function(...args) {
    clearTimeout(timerId);
    timerId = setTimeout(() => fn.apply(this, args), delay);
  };
}

// ─── Browser Example ─────────────────────────────────────────
function searchProducts(query) {
  if (!query.trim()) return;
  
  // API call — only fires 300ms after user stops typing
  fetch(`/api/search?q=${encodeURIComponent(query)}`)
    .then(res => res.json())
    .then(results => displayResults(results))
    .catch(err => console.error('Search failed:', err));
}

const debouncedSearch = debounce(searchProducts, 300);
document.getElementById('search').addEventListener('input', (e) => {
  debouncedSearch(e.target.value);
});

// ─── Node.js/React Example ───────────────────────────────────
// React hook version:
function useDebounce(value, delay) {
  const [debouncedValue, setDebouncedValue] = React.useState(value);
  
  React.useEffect(() => {
    const timer = setTimeout(() => setDebouncedValue(value), delay);
    return () => clearTimeout(timer);  // cleanup on new value
  }, [value, delay]);
  
  return debouncedValue;
}

// Usage in component:
function SearchBar() {
  const [query, setQuery] = React.useState('');
  const debouncedQuery = useDebounce(query, 300);
  
  React.useEffect(() => {
    if (debouncedQuery) {
      fetch(`/api/search?q=${debouncedQuery}`)
        .then(/* ... */);
    }
  }, [debouncedQuery]);  // only fires when debounced value changes
  
  return <input value={query} onChange={e => setQuery(e.target.value)} />;
}

// ============================================
// TEST CASES
// ============================================

const mockAPI = debounce((query) => {
  console.log(`API called with: "${query}" at ${Date.now()}`);
}, 300);

mockAPI('r');      // timer set
mockAPI('re');     // timer reset
mockAPI('rea');    // timer reset
mockAPI('reac');   // timer reset
mockAPI('react');  // timer set
// After 300ms:
// Expected: API called with: "react" at [timestamp]
// (only 1 call, not 5!)

// ─── DEBOUNCE vs THROTTLE ─────────────────────────────────────
/*
DEBOUNCE:
- Fires AFTER a pause in activity
- Use: search inputs, form validation, resize recalculation
- "User stopped → now act"
- If calls: ABCDEFG... → waits for pause → one call with last value

THROTTLE:
- Fires AT MOST once per N milliseconds
- Use: scroll handlers, mouse position tracking, resize
- "Keep firing but limit rate"
- If calls: ABCDEFG... → A fires, BCDEF ignored, G fires (if N ms passed)
*/
```

Each keystroke clears the previous timer and sets a new 300ms one. Only the LAST keystroke's timer completes without being cancelled. React's `useDebounce` hook applies the same logic to React state.
हिंदी: हर keystroke पिछला timer cancel करता है — सिर्फ last keystroke के बाद 300ms में API call होती है।

## [Q309. throttle real use case](../../js-practice/12-interview-classics/309-throttle-use-case.md)

**Q.**

What is throttling? Implement `throttle(fn, limit)` and show a real use case (scroll / resize / button spam). Explain how it differs from debounce.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: remember the time of the last successful run
// Step 2: on each call, check if enough time has passed
// Step 3: if yes run fn and update the timestamp, otherwise ignore the call

function throttle(fn, limit) {
  let lastRun = 0;                              // timestamp of last execution (0 = never)
  return function (...args) {
    const now = Date.now();                     // current time in ms
    if (now - lastRun >= limit) {               // window has passed?
      lastRun = now;                            // start a new window
      return fn.apply(this, args);              // run the real function
    }
    // else: still inside the window -> ignore this call
  };
}

// Real use case: scroll handler that should run at most every 100ms
const onScroll = throttle((label) => console.log('handled', label), 100); // throttled handler

// ============================================
// TEST CASES
// ============================================

// Simulate rapid events on a timeline (ms): A@0, B@20, C@40, D@150, E@170
setTimeout(() => onScroll('A'), 0);             // runs  (first call)
setTimeout(() => onScroll('B'), 20);            // ignored (20ms < 100ms)
setTimeout(() => onScroll('C'), 40);            // ignored (40ms < 100ms)
setTimeout(() => onScroll('D'), 150);           // runs  (150ms >= 100ms since A)
setTimeout(() => onScroll('E'), 170);           // ignored (20ms since D)

// Expected output:
// handled A
// handled D
```

`lastRun` lives in a closure and acts as a gate. Calls that arrive before `limit` ms have elapsed are dropped, so the handler runs at a controlled rate no matter how fast events fire.
हिंदी: `lastRun` closure में रहता है और gate की तरह काम करता है; जल्दी आने वाली calls drop हो जाती हैं।

## [Q310. event bubbling vs capturing](../../js-practice/12-interview-classics/310-event-bubbling-vs-capturing.md)

**Q.**

Explain event bubbling vs capturing. Show the order in which handlers fire for a click on a nested element, how `stopPropagation` changes it, and how event delegation uses bubbling.

**A.**

```javascript
// ============================================
// SOLUTION — runs in plain Node (a tiny DOM-like simulation of the real algorithm)
// ============================================
// Real browser HTML for reference:
//   <div id="grandparent"><div id="parent"><button id="child">Click</button></div></div>
//   el.addEventListener('click', handler)        -> bubble phase (default)
//   el.addEventListener('click', handler, true)  -> capture phase

// Step 1: build the path from the target up to the root
// Step 2: capture phase = run capture listeners root -> target's parent
// Step 3: target phase = run all listeners on the target
// Step 4: bubble phase = run bubble listeners parent -> root
// Step 5: stopPropagation() stops the remaining phases

class Node {
  constructor(name, parent = null) {
    this.name = name;                         // label used in logs
    this.parent = parent;                     // link to parent (like parentNode)
    this.listeners = [];                      // list of { fn, capture }
  }
  on(fn, capture = false) {                   // like addEventListener('click', fn, capture)
    this.listeners.push({ fn, capture });     // store the listener
  }
}

function dispatch(target) {
  const path = [];                            // ancestors of the target, root first
  for (let n = target.parent; n; n = n.parent) path.unshift(n); // walk up and prepend
  let stopped = false;                        // set by stopPropagation
  const event = { stopPropagation() { stopped = true; } };      // minimal event object
  const run = (node, phase) => node.listeners
    .filter((l) => phase === 'target' || l.capture === (phase === 'capture')) // pick matching listeners
    .forEach((l) => l.fn(event));             // call them

  for (const n of path) { if (stopped) return; run(n, 'capture'); } // capture: root -> parent
  if (stopped) return;                        // a capture handler may have stopped it
  run(target, 'target');                      // target phase
  for (const n of [...path].reverse()) { if (stopped) return; run(n, 'bubble'); } // bubble: parent -> root
}

// Helper to build the 3-level tree and attach logging listeners
function build(opts = {}) {
  const gp = new Node('grandparent');         // outermost
  const p = new Node('parent', gp);           // middle
  const c = new Node('child', p);             // innermost (click target)
  gp.on(() => console.log('  grandparent capture'), true);  // capture listener
  gp.on(() => console.log('  grandparent bubble'));         // bubble listener
  p.on((e) => { console.log('  parent capture'); if (opts.stopAtParentCapture) e.stopPropagation(); }, true);
  p.on(() => console.log('  parent bubble'));
  c.on((e) => { console.log('  child (target)'); if (opts.stopAtChild) e.stopPropagation(); });
  return c;                                   // return the target to click
}

// ============================================
// TEST CASES
// ============================================

console.log('1) normal click:');
dispatch(build());
// Expected:
//   grandparent capture
//   parent capture
//   child (target)
//   parent bubble
//   grandparent bubble

console.log('2) child calls stopPropagation:');
dispatch(build({ stopAtChild: true }));
// Expected:
//   grandparent capture
//   parent capture
//   child (target)

console.log('3) parent capture calls stopPropagation:');
dispatch(build({ stopAtParentCapture: true }));
// Expected:
//   grandparent capture
//   parent capture
```

The browser computes the path from `window` to the target, goes down (capture), fires the target, then goes back up (bubble). Stopping propagation cuts the walk, so later nodes never see the event.
हिंदी: Browser पूरा रास्ता बनाकर पहले नीचे जाता है फिर ऊपर लौटता है; `stopPropagation` रास्ता बीच में काट देता है।
