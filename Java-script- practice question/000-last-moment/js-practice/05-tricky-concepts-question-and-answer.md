# Tricky Concepts Q&A

## Important scenario Q&A

**Q. Why did copying an array with spread still mutate its previous state?**

**A.** The copy shares nested object references. Copy the specific nested objects you update and check that unrelated references stay stable.

## [Q161. Explain Closure with Example](../../js-practice/05-tricky-concepts/161-closure-explained.md)

**Q.**

Explain what a closure is in JavaScript. Provide 5 practical examples showing different use cases. What problem does closure solve?

**A.**

```javascript
// ============================================
// WHAT IS A CLOSURE?
// ============================================

function outer() {
  let count = 0;         // outer scope variable
  
  function inner() {     // inner function
    count++;             // accesses outer variable
    return count;
  }
  
  return inner;          // return the inner function
}

const counter = outer();  // outer() is done, but count lives on
console.log(counter());   // 1 — count is preserved in closure
console.log(counter());   // 2 — same count variable!
console.log(counter());   // 3

// WHY: inner() still references count → JS keeps count alive in memory
// This "closed over" environment = the closure

// ============================================
// 5 PRACTICAL EXAMPLES
// ============================================

// EXAMPLE 1: Data Privacy / Encapsulation
function createBankAccount(initialBalance) {
  let balance = initialBalance;  // PRIVATE — can't access directly
  
  return {
    deposit(amount)  { balance += amount; return balance; },
    withdraw(amount) {
      if (amount > balance) return 'Insufficient funds';
      balance -= amount;
      return balance;
    },
    getBalance() { return balance; }
  };
}

const account = createBankAccount(1000);
account.deposit(500);     // 1500
account.withdraw(200);    // 1300
// account.balance        // undefined — no direct access!

// EXAMPLE 2: Function Factory
function multiplier(factor) {
  return n => n * factor;   // closes over factor
}

const double = multiplier(2);
const triple = multiplier(3);
const gst    = multiplier(1.18);

console.log(double(10));  // 20
console.log(triple(10));  // 30
console.log(gst(100));    // 118

// EXAMPLE 3: Memoization (caching with closure)
function makeMemoized(fn) {
  const cache = {};  // cache lives in closure
  
  return function(n) {
    if (n in cache) return cache[n];
    cache[n] = fn(n);
    return cache[n];
  };
}

const memoFib = makeMemoized(function fib(n) {
  if (n <= 1) return n;
  return memoFib(n-1) + memoFib(n-2);
});

console.log(memoFib(40));  // Fast — cached results reused

// EXAMPLE 4: Event Handler with State
function setupClickCounter(buttonEl) {
  let clickCount = 0;  // state in closure
  
  buttonEl.addEventListener('click', function() {
    clickCount++;
    console.log(`Clicked ${clickCount} times`);
    if (clickCount === 5) console.log('Milestone: 5 clicks!');
  });
}
// Each button gets its own independent clickCount

// EXAMPLE 5: Partial Application
function partial(fn, ...presetArgs) {
  return function(...laterArgs) {
    return fn(...presetArgs, ...laterArgs);  // presetArgs in closure
  };
}

function add(a, b, c) { return a + b + c; }

const add5 = partial(add, 5);      // preset first arg = 5
const add5and10 = partial(add, 5, 10); // preset first two args

console.log(add5(3, 7));    // 15 (5+3+7)
console.log(add5and10(2));  // 17 (5+10+2)
```

When a function is created, it captures a reference to its surrounding scope's variables — not a copy. This captured scope persists in memory as long as the inner function exists. Garbage collector keeps it alive since the inner function references it.
हिंदी: Inner function बनते वक्त outer scope का reference capture होता है — outer function खत्म हो तो भी वो reference रहता है।

## [Q162. Explain Prototype with Example](../../js-practice/05-tricky-concepts/162-prototype-explained.md)

**Q.**

Explain the prototype and prototype chain in JavaScript. Show how objects inherit properties and methods, and how lookup works.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Constructor function holds own data
// Step 2: Shared methods go on Constructor.prototype
// Step 3: Lookup walks the chain: obj -> prototype -> Object.prototype -> null

function Person(name) {            // constructor function
  this.name = name;                // own property (per instance)
}

Person.prototype.greet = function () {   // shared method (one copy only)
  return `Hi, I am ${this.name}`;        // uses this to read own data
};

function Student(name, course) {   // child constructor
  Person.call(this, name);         // reuse parent constructor for own props
  this.course = course;            // own property of student
}

Student.prototype = Object.create(Person.prototype); // link chain: Student -> Person
Student.prototype.constructor = Student;             // fix constructor pointer

Student.prototype.study = function () {  // method only for students
  return `${this.name} studies ${this.course}`; // uses inherited name
};

const s = new Student('Aditya', 'JS');   // create instance

// ============================================
// TEST CASES
// ============================================

console.log(s.study());                              // Expected: Aditya studies JS
console.log(s.greet());                              // Expected: Hi, I am Aditya
console.log(s.hasOwnProperty('greet'));              // Expected: false
console.log(Object.getPrototypeOf(s) === Student.prototype); // Expected: true
console.log(s.__proto__.__proto__ === Person.prototype);     // Expected: true
console.log(s instanceof Person);                    // Expected: true
console.log(Object.getPrototypeOf(Object.prototype)); // Expected: null
```

`new` creates an object whose `[[Prototype]]` is `Constructor.prototype`. Property lookup checks own keys first, then climbs the chain. Methods on the prototype are shared, saving memory.
हिंदी: `new` object को prototype से जोड़ता है, और methods सब instances में share होते हैं।

## [Q163. Explain Event Loop with Example](../../js-practice/05-tricky-concepts/163-event-loop-explained.md)

**Q.**

Explain how the JavaScript event loop works. Show the order of sync code, microtasks (Promises), and macrotasks (setTimeout).

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Sync code runs on the call stack immediately
// Step 2: Promise callbacks go to microtask queue (high priority)
// Step 3: setTimeout callbacks go to macrotask queue (after microtasks)

console.log('1: sync start');                       // sync -> runs first

setTimeout(() => console.log('5: timeout 0'), 0);  // macrotask -> runs later

Promise.resolve()                                  // already resolved promise
  .then(() => {                                    // microtask 1
    console.log('3: promise 1');                   // runs after sync code
    return Promise.resolve();                      // schedule next link
  })
  .then(() => console.log('4: promise 2'));        // microtask chained after 1

queueMicrotask(() => console.log('3.5: microtask')); // another microtask, queued early

console.log('2: sync end');                        // sync -> runs before any async

// ============================================
// TEST CASES
// ============================================

// Run the file with node and observe the order:
// Expected:
// 1: sync start
// 2: sync end
// 3: promise 1
// 3.5: microtask
// 4: promise 2
// 5: timeout 0
```

After each macrotask the engine drains the entire microtask queue before the next macrotask starts. So promises always beat `setTimeout(…, 0)`, even though both are "async".
हिंदी: हर macrotask के बाद पूरी microtask queue खाली होती है, इसलिए promise हमेशा setTimeout से पहले चलता है।

## [Q164. Explain Hoisting with Example](../../js-practice/05-tricky-concepts/164-hoisting-explained.md)

**Q.**

Explain hoisting in JavaScript. How do `var`, `let`, `const`, function declarations, function expressions and classes behave before their declaration line?

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: var -> hoisted, initialised to undefined
// Step 2: function declaration -> hoisted with body
// Step 3: let/const/class -> hoisted but in TDZ (ReferenceError)

console.log(a);                    // var is hoisted -> undefined
var a = 10;                        // assignment happens here, not earlier

console.log(sayHi());              // function declaration fully hoisted
function sayHi() { return 'hi'; }  // body available before this line

try {
  console.log(b);                  // let is in TDZ
} catch (e) {
  console.log(e.name);             // ReferenceError
}
let b = 5;                         // TDZ ends here

try {
  fnExpr();                        // var fnExpr is undefined, not a function
} catch (e) {
  console.log(e.name);             // TypeError
}
var fnExpr = function () {};       // function expression is NOT hoisted with body

try {
  new Foo();                       // class is in TDZ like let
} catch (e) {
  console.log(e.name);             // ReferenceError
}
class Foo {}                       // class declaration

// ============================================
// TEST CASES
// ============================================

// Expected output (in order):
// undefined
// hi
// ReferenceError
// TypeError
// ReferenceError
```

During the creation phase of an execution context, JS registers all declarations. `var` gets `undefined`, function declarations get their body, `let`/`const`/`class` stay uninitialised until their line runs.
हिंदी: Execution शुरू होने से पहले declarations register हो जाती हैं, पर let/const अपनी line तक use नहीं हो सकते।

## [Q165. Explain this with 5 Examples](../../js-practice/05-tricky-concepts/165-this-explained.md)

**Q.**

Explain how `this` is determined in JavaScript using 5 different examples: method call, plain function, arrow function, constructor and explicit binding.

**A.**

```javascript
'use strict';                               // strict mode: plain call gives undefined this

// ============================================
// SOLUTION
// ============================================

// Step 1: obj.method() -> this = obj
// Step 2: plain fn() -> this = undefined (strict)
// Step 3: arrow -> lexical this; new -> new object; call/bind -> chosen object

// EXAMPLE 1: method call
const user = {
  name: 'Aditya',                           // data on object
  hello() { return this.name; }             // this = object before the dot
};
console.log(user.hello());                  // Expected: Aditya

// EXAMPLE 2: detached method loses this
const lost = user.hello;                    // copy reference only
try {
  lost();                                   // plain call -> this undefined
} catch (e) {
  console.log(e.name);                      // Expected: TypeError
}

// EXAMPLE 3: arrow function uses outer this
const timer = {
  name: 'Timer',                            // data
  run() {
    return [1].map(() => this.name);        // arrow keeps run's this
  }
};
console.log(timer.run());                   // Expected: [ 'Timer' ]

// EXAMPLE 4: constructor with new
function Car(model) {
  this.model = model;                       // this = brand new object
}
console.log(new Car('Tesla').model);        // Expected: Tesla

// EXAMPLE 5: explicit binding
function show() { return this.name; }       // depends on caller
console.log(show.call({ name: 'Call' }));   // Expected: Call
console.log(show.bind({ name: 'Bind' })()); // Expected: Bind

// ============================================
// TEST CASES
// ============================================
// Expected output order:
// Aditya
// TypeError
// [ 'Timer' ]
// Tesla
// Call
// Bind
```

Priority: `new` > `call/apply/bind` > method call (`obj.fn()`) > plain call (undefined/global). Arrow functions ignore all of these and capture `this` from where they are defined.
हिंदी: Priority: new > bind/call > obj.method > plain call; arrow इन सबको ignore करता है।

## [Q166. Explain call, apply and bind](../../js-practice/05-tricky-concepts/166-call-apply-bind-explained.md)

**Q.**

Explain the difference between `call`, `apply` and `bind`. When would you use each?

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Define a function that depends on this
// Step 2: call -> args one by one, runs now
// Step 3: apply -> args as array, runs now
// Step 4: bind -> returns new function, runs later

function intro(greeting, punct) {                // uses this.name
  return `${greeting}, ${this.name}${punct}`;    // build string
}

const person = { name: 'Aditya' };               // object to use as this

console.log(intro.call(person, 'Hello', '!'));   // call: separate args
console.log(intro.apply(person, ['Hi', '?']));   // apply: array args

const boundIntro = intro.bind(person, 'Hey');    // bind: this + first arg preset
console.log(boundIntro('.'));                    // remaining arg supplied later

// Borrowing methods
const nums = [3, 9, 4];                          // plain array
console.log(Math.max.apply(null, nums));         // apply spreads array into args
const arrLike = { 0: 'a', 1: 'b', length: 2 };   // array-like object
console.log(Array.prototype.join.call(arrLike, '-')); // borrow join

// bind cannot be re-bound
const once = intro.bind({ name: 'First' });      // bound to First
console.log(once.call({ name: 'Second' }, 'Yo', '')); // still First

// ============================================
// TEST CASES
// ============================================
// Expected output:
// Hello, Aditya!
// Hi, Aditya?
// Hey, Aditya.
// 9
// a-b
// Yo, First
```

Each sets the `this` value for the function's execution. `bind` stores `this` (and preset args) in a new wrapper function, so it is permanent and cannot be overridden by `call`.
हिंदी: तीनों `this` तय करते हैं; bind उसे हमेशा के लिए नए function में lock कर देता है।

## [Q167. Explain async/await Internals](../../js-practice/05-tricky-concepts/167-async-await-internals.md)

**Q.**

How does `async/await` work under the hood? Show that an async function always returns a Promise, that `await` pauses only the function (not the thread), and how it maps to generators.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: async function always returns a Promise
// Step 2: await pauses ONLY this function; the caller continues
// Step 3: Resume happens as a microtask after the awaited value settles

async function getValue() {                  // async -> returns Promise
  return 42;                                 // same as Promise.resolve(42)
}
console.log(getValue() instanceof Promise);  // Expected: true

async function demo() {
  console.log('A: before await');            // runs synchronously
  await null;                                // pause, yield control to caller
  console.log('C: after await');             // resumes in microtask
}
demo();                                      // start async function
console.log('B: caller continues');          // runs before C

// Manual version: async/await == generator + promise runner
function run(genFn) {                        // tiny co-like runner
  const gen = genFn();                       // create generator object
  return new Promise((resolve, reject) => {  // result promise
    function step(method, arg) {             // advance generator
      let r;                                 // holds iterator result
      try { r = gen[method](arg); }          // next(value) or throw(err)
      catch (e) { return reject(e); }        // generator threw -> reject
      if (r.done) return resolve(r.value);   // finished -> resolve
      Promise.resolve(r.value).then(         // "await" the yielded value
        v => step('next', v),                // resume with value
        e => step('throw', e)                // resume by throwing
      );
    }
    step('next');                            // kick off
  });
}

run(function* () {                           // yield == await
  const x = yield Promise.resolve(10);       // pause until promise resolves
  const y = yield 20;                        // non-promise works too
  return x + y;                              // final value
}).then(v => console.log('D:', v));          // Expected: D: 30

// Error handling: rejected await throws
(async () => {
  try { await Promise.reject(new Error('boom')); } // rejection becomes throw
  catch (e) { console.log('E:', e.message); }      // caught by try/catch
})();

// ============================================
// TEST CASES
// ============================================
// Expected output order:
// true
// A: before await
// B: caller continues
// C: after await
// E: boom
// D: 30
```

Each `await` splits the function into pieces; the continuation is queued as a microtask when the promise settles. A rejected promise resumes the function by throwing, so `try/catch` works.
हिंदी: हर await के बाद का हिस्सा microtask में चलता है, और reject होने पर error throw होता है।

## [Q168. Explain Promise Internals](../../js-practice/05-tricky-concepts/168-promise-internals.md)

**Q.**

Explain how a Promise works internally. Build a minimal Promise (`MyPromise`) with states, `then` chaining and async callbacks.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Keep state, value and handlers list
// Step 2: resolve/reject change state once and flush handlers
// Step 3: then returns a new promise, runs handlers in a microtask

class MyPromise {
  constructor(executor) {
    this.state = 'pending';                       // initial state
    this.value = undefined;                       // result or error
    this.handlers = [];                           // queued then-callbacks

    const settle = (state, value) => {            // shared settle logic
      if (this.state !== 'pending') return;       // settle only once
      this.state = state;                         // set final state
      this.value = value;                         // store result
      this.handlers.forEach(h => this._run(h));   // flush waiting handlers
    };
    const resolve = v => {                        // resolve function
      if (v && typeof v.then === 'function') {    // thenable -> follow it
        v.then(resolve, reject);                  // adopt its state
      } else settle('fulfilled', v);              // plain value
    };
    const reject = e => settle('rejected', e);    // reject function

    try { executor(resolve, reject); }            // run user code now
    catch (e) { reject(e); }                      // throw -> reject
  }

  _run(h) {                                       // execute one handler
    queueMicrotask(() => {                        // always async
      const cb = this.state === 'fulfilled' ? h.onOk : h.onErr; // pick callback
      if (!cb) {                                  // no handler -> pass through
        return this.state === 'fulfilled' ? h.resolve(this.value) : h.reject(this.value);
      }
      try { h.resolve(cb(this.value)); }          // result feeds next promise
      catch (e) { h.reject(e); }                  // error rejects next promise
    });
  }

  then(onOk, onErr) {
    return new MyPromise((resolve, reject) => {   // new promise for chaining
      const h = { onOk, onErr, resolve, reject }; // bundle handler
      if (this.state === 'pending') this.handlers.push(h); // wait
      else this._run(h);                          // already settled -> run
    });
  }

  catch(onErr) { return this.then(undefined, onErr); } // sugar for then
}

// ============================================
// TEST CASES
// ============================================

new MyPromise(res => setTimeout(() => res(1), 10))   // async resolve
  .then(v => v + 1)                                  // chain: 2
  .then(v => { console.log('A:', v); throw new Error('x'); }) // Expected: A: 2
  .catch(e => { console.log('B:', e.message); return 'ok'; }) // Expected: B: x
  .then(v => console.log('C:', v));                  // Expected: C: ok

new MyPromise(res => res('sync')).then(v => console.log('D:', v)); // Expected: D: sync
console.log('E: first');                             // Expected: E: first (then is async)
```

State changes once and is immutable. `then` returns a new promise so chains form; handlers run via microtask so they never run synchronously. Returning a thenable makes the chain wait for it.
हिंदी: State एक बार ही बदलती है, then नया promise देता है, और callbacks हमेशा microtask में चलते हैं।

## [Q169. Explain Generators](../../js-practice/05-tricky-concepts/169-generators-explained.md)

**Q.**

What is a generator function? Show `yield`, passing values into a generator with `next(value)`, infinite sequences and `yield*`.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: function* returns an iterator, nothing runs yet
// Step 2: next() runs until yield and returns { value, done }
// Step 3: next(x) makes the paused yield evaluate to x

function* simple() {                       // generator function
  yield 1;                                 // pause 1
  yield 2;                                 // pause 2
  return 3;                                // final value (done: true)
}
const g = simple();                        // no code executed yet
console.log(g.next());                     // { value: 1, done: false }
console.log(g.next());                     // { value: 2, done: false }
console.log(g.next());                     // { value: 3, done: true }
console.log(g.next());                     // { value: undefined, done: true }

// Two-way communication
function* chat() {
  const name = yield 'Name?';              // pause, receive value
  const age = yield `Hi ${name}, age?`;    // pause again
  return `${name} is ${age}`;              // final result
}
const c = chat();                          // create iterator
console.log(c.next().value);               // Name?
console.log(c.next('Aditya').value);       // Hi Aditya, age?
console.log(c.next(25).value);             // Aditya is 25

// Infinite lazy sequence
function* ids() {
  let i = 1;                               // state kept between pauses
  while (true) yield i++;                  // never ends, but lazy
}
const it = ids();                          // create iterator
console.log(it.next().value, it.next().value, it.next().value); // 1 2 3

// Delegation and spread
function* inner() { yield 'a'; yield 'b'; } // inner generator
function* outer() { yield* inner(); yield 'c'; } // yield* delegates
console.log([...outer()]);                 // [ 'a', 'b', 'c' ]

// ============================================
// TEST CASES
// ============================================
// Expected output:
// { value: 1, done: false }
// { value: 2, done: false }
// { value: 3, done: true }
// { value: undefined, done: true }
// Name?
// Hi Aditya, age?
// Aditya is 25
// 1 2 3
// [ 'a', 'b', 'c' ]
```

The engine saves the function's execution state at each `yield`. `next(v)` restores it and injects `v` as the result of the paused `yield`. Values are produced on demand (lazy).
हिंदी: Engine हर yield पर state save करता है, next() उसे वापस चालू करता है, और values ज़रूरत पर बनती हैं।

## [Q170. Explain WeakMap Use Case](../../js-practice/05-tricky-concepts/170-weakmap-use-case.md)

**Q.**

What is a WeakMap and when should you use it? Show private data storage and metadata caching without causing memory leaks.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Use object as key, store hidden data as value
// Step 2: Only code that holds the WeakMap can read the data (privacy)
// Step 3: When object is dropped, entry disappears (no leak)

const privateData = new WeakMap();          // module-private storage

class User {
  constructor(name, password) {
    this.name = name;                       // public field
    privateData.set(this, { password });    // hidden field keyed by instance
  }
  check(pw) {
    return privateData.get(this).password === pw; // read hidden data
  }
}

const u = new User('Aditya', 'secret');     // create user
console.log(u.check('secret'));             // true
console.log(u.check('wrong'));              // false
console.log(Object.keys(u));                // [ 'name' ] -> password not exposed

// Use case 2: cache computed results per object
const cache = new WeakMap();                // object -> result
function heavy(obj) {
  if (cache.has(obj)) return cache.get(obj) + ' (cached)'; // reuse
  const result = `size:${Object.keys(obj).length}`;        // pretend heavy work
  cache.set(obj, result);                   // store for next time
  return result;                            // first-time result
}
const data = { a: 1, b: 2 };                // key object
console.log(heavy(data));                   // size:2
console.log(heavy(data));                   // size:2 (cached)

// Restrictions
try { new WeakMap().set('str', 1); }        // primitives not allowed
catch (e) { console.log(e.name); }          // TypeError
console.log(typeof cache.size);             // undefined (no size)

// ============================================
// TEST CASES
// ============================================
// Expected output:
// true
// false
// [ 'name' ]
// size:2
// size:2 (cached)
// TypeError
// undefined
```

A normal Map keeps strong references, so keys never get collected. WeakMap does not count as a reference, letting the GC free the key and its associated value automatically.
हिंदी: Map key को पकड़े रखता है, WeakMap नहीं पकड़ता — इसलिए GC उसे हटा सकता है।

## [Q171. Explain Symbol Use Case](../../js-practice/05-tricky-concepts/171-symbol-use-case.md)

**Q.**

What is a Symbol and what problems does it solve? Show unique keys, hidden properties and well-known symbols.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Every Symbol() call creates a unique value
// Step 2: Use as object key to avoid name collision / hide metadata
// Step 3: Well-known symbols customise language behaviour

console.log(Symbol('id') === Symbol('id'));  // false -> always unique
console.log(Symbol.for('app') === Symbol.for('app')); // true -> global registry

// Use case 1: collision-free / hidden property
const ID = Symbol('id');                     // unique key
const user = { name: 'Aditya', [ID]: 101 }; // symbol as computed key
console.log(Object.keys(user));              // [ 'name' ]
console.log(JSON.stringify(user));           // {"name":"Aditya"}
console.log(user[ID]);                       // 101
console.log(Object.getOwnPropertySymbols(user).length); // 1

// Use case 2: constants that cannot be confused
const RED = Symbol('red');                   // enum-like value
const BLUE = Symbol('blue');                 // another value
console.log(RED === BLUE);                   // false
console.log(RED.toString());                 // Symbol(red)
console.log(RED.description);                // red

// Use case 3: well-known symbol - make object iterable
const team = {
  members: ['A', 'B'],                       // data
  [Symbol.iterator]() {                      // custom iteration
    let i = 0;                               // index state
    const m = this.members;                  // capture list
    return { next: () => i < m.length ? { value: m[i++], done: false } : { value: undefined, done: true } };
  }
};
console.log([...team]);                      // [ 'A', 'B' ]

// Use case 4: customise primitive conversion
const money = { [Symbol.toPrimitive]: hint => hint === 'number' ? 100 : '$100' };
console.log(+money, `${money}`);             // 100 $100

// ============================================
// TEST CASES
// ============================================
// Expected output:
// false
// true
// [ 'name' ]
// {"name":"Aditya"}
// 101
// 1
// false
// Symbol(red)
// red
// [ 'A', 'B' ]
// 100 $100
```

Symbols are compared by identity, not by description, so two libraries can add keys to one object safely. Enumeration APIs ignore symbol keys, making them good for metadata.
हिंदी: Symbol identity से compare होता है, इसलिए दो libraries की keys कभी नहीं टकरातीं।

## [Q172. Explain Proxy Use Case](../../js-practice/05-tricky-concepts/172-proxy-use-case.md)

**Q.**

What is a Proxy? Show validation, default values and logging/reactivity using `get` and `set` traps.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Create target object
// Step 2: Define handler with traps (get/set/has...)
// Step 3: Use the proxy instead of the original object

// Use case 1: validation on set
const person = new Proxy({}, {                       // empty target
  set(target, key, value) {                          // intercept writes
    if (key === 'age' && !Number.isInteger(value)) { // validate age
      throw new TypeError('age must be integer');    // reject bad data
    }
    target[key] = value;                             // store valid value
    return true;                                     // signal success
  }
});
person.age = 25;                                     // allowed
console.log(person.age);                             // 25
try { person.age = 'x'; } catch (e) { console.log(e.message); } // age must be integer

// Use case 2: default value for missing keys
const withDefault = new Proxy({ a: 1 }, {
  get: (t, k) => (k in t ? t[k] : 'N/A')             // fallback on missing key
});
console.log(withDefault.a, withDefault.zzz);         // 1 N/A

// Use case 3: logging / reactivity
const logs = [];                                     // collect log lines
const state = new Proxy({ count: 0 }, {
  set(t, k, v) {
    logs.push(`${k}: ${t[k]} -> ${v}`);              // record change
    t[k] = v;                                        // apply change
    return true;                                     // success
  }
});
state.count++;                                       // triggers set trap
state.count += 5;                                    // triggers set trap
console.log(logs);                                   // [ 'count: 0 -> 1', 'count: 1 -> 6' ]

// Use case 4: hide private keys with has trap
const secret = new Proxy({ _pw: 1, name: 'x' }, {
  has: (t, k) => !k.startsWith('_') && k in t        // hide underscore keys
});
console.log('name' in secret, '_pw' in secret);      // true false

// ============================================
// TEST CASES
// ============================================
// Expected output:
// 25
// age must be integer
// 1 N/A
// [ 'count: 0 -> 1', 'count: 1 -> 6' ]
// true false
```

Every operation on the proxy is routed to the matching trap, where you can add behaviour before forwarding to the target. This is how Vue 3 reactivity and validation layers are built.
हिंदी: Proxy पर हर operation trap से गुज़रता है, इसलिए validation, logging और reactivity आसान हो जाती है।

## [Q173. Explain Reflect Use Case](../../js-practice/05-tricky-concepts/173-reflect-use-case.md)

**Q.**

What is `Reflect` and why use it instead of operators like `in`, `delete` and `Object.defineProperty`? Show how it pairs with Proxy.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Use Reflect methods as function form of operators
// Step 2: Check boolean result instead of try/catch
// Step 3: Use inside Proxy traps to forward default behaviour

const obj = { a: 1 };                               // sample object

console.log(Reflect.has(obj, 'a'));                 // true  (same as 'a' in obj)
console.log(Reflect.get(obj, 'a'));                 // 1     (same as obj.a)
console.log(Reflect.set(obj, 'b', 2));              // true  (assignment succeeded)
console.log(Reflect.ownKeys(obj));                  // [ 'a', 'b' ]

// Boolean results instead of exceptions
const frozen = Object.freeze({ x: 1 });             // immutable object
console.log(Reflect.set(frozen, 'x', 99));          // false (no throw)
console.log(Reflect.deleteProperty(frozen, 'x'));   // false
console.log(Reflect.defineProperty(frozen, 'y', { value: 1 })); // false
// Object.defineProperty(frozen, 'y', {value:1}) would THROW TypeError

// Construct and apply as functions
class Point { constructor(x) { this.x = x; } }      // sample class
console.log(Reflect.construct(Point, [5]).x);       // 5  (same as new Point(5))
console.log(Reflect.apply(Math.max, null, [1, 9, 3])); // 9

// Proper Proxy forwarding with receiver (getters keep correct this)
const base = { _n: 'base', get name() { return this._n; } }; // getter uses this
const proxy = new Proxy(base, {
  get(t, k, receiver) {
    console.log('read', k);                         // log each access
    return Reflect.get(t, k, receiver);             // forward with correct this
  }
});
console.log(proxy.name);                            // logs read name, read _n, then base

// ============================================
// TEST CASES
// ============================================
// Expected output:
// true
// 1
// true
// [ 'a', 'b' ]
// false
// false
// false
// 5
// 9
// read name
// read _n
// base
```

Reflect gives one consistent API for low-level operations with predictable return values. The `receiver` argument makes getters/setters run with the proxy as `this`, so inner accesses are also trapped.
हिंदी: Reflect operations का सीधा function रूप है, और receiver से getters में `this` सही रहता है।

## [Q174. Explain Iterators](../../js-practice/05-tricky-concepts/174-iterators-explained.md)

**Q.**

Explain the iterator and iterable protocols. How does `for...of` work, and how do you make a custom object iterable?

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Get iterator by calling obj[Symbol.iterator]()
// Step 2: Call next() repeatedly until done is true
// Step 3: for...of / spread / destructuring automate this

const arr = ['a', 'b'];                       // arrays are iterable
const it = arr[Symbol.iterator]();            // manually get iterator
console.log(it.next());                       // { value: 'a', done: false }
console.log(it.next());                       // { value: 'b', done: false }
console.log(it.next());                       // { value: undefined, done: true }

// Custom iterable: countdown
const countdown = {
  from: 3,                                    // start value
  [Symbol.iterator]() {                       // makes object iterable
    let n = this.from;                        // private counter
    return {
      next() {                                // iterator method
        return n > 0
          ? { value: n--, done: false }       // emit and decrement
          : { value: undefined, done: true }; // finished
      }
    };
  }
};
console.log([...countdown]);                  // [ 3, 2, 1 ]
for (const x of countdown) console.log(x);    // 3 then 2 then 1
const [first, ...rest] = countdown;           // destructuring uses iterator
console.log(first, rest);                     // 3 [ 2, 1 ]

// Built-ins that are iterable
console.log([...'hi']);                       // [ 'h', 'i' ] (string)
console.log([...new Set([1, 1, 2])]);         // [ 1, 2 ] (Set)
console.log([...new Map([['k', 1]])]);        // [ [ 'k', 1 ] ] (Map)

// Plain objects are NOT iterable
try { [...{ a: 1 }]; } catch (e) { console.log(e.name); } // TypeError

// ============================================
// TEST CASES
// ============================================
// Expected output:
// { value: 'a', done: false }
// { value: 'b', done: false }
// { value: undefined, done: true }
// [ 3, 2, 1 ]
// 3
// 2
// 1
// 3 [ 2, 1 ]
// [ 'h', 'i' ]
// [ 1, 2 ]
// [ [ 'k', 1 ] ]
// TypeError
```

`for...of` calls `[Symbol.iterator]()` once, then `next()` until `done: true`. Anything implementing this contract (arrays, strings, Maps, Sets, custom objects) works with spread and destructuring.
हिंदी: for...of पहले iterator लेता है, फिर done: true आने तक next() बुलाता रहता है।

## [Q175. Explain Tagged Templates](../../js-practice/05-tricky-concepts/175-tagged-templates.md)

**Q. Why use tagged templates for structured inputs?**

**A.** A tag receives literal segments separately from interpolated values. Keep values separate from instructions and let a vetted API handle context-specific escaping or binding.

## [Q176. Explain Optional Chaining](../../js-practice/05-tricky-concepts/176-optional-chaining-explained.md)

**Q.**

Explain the optional chaining operator `?.` for property access, method calls and array indexes. What does it return and when does it short-circuit?

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Put ?. before the access that might fail
// Step 2: If left side is null/undefined -> whole chain gives undefined
// Step 3: Combine with ?? for default values

const user = {
  name: 'Aditya',                              // simple field
  address: { city: 'Delhi' },                  // nested object
  greet() { return 'hello'; },                 // method
  tags: ['js']                                 // array
};

console.log(user.address?.city);               // Delhi
console.log(user.profile?.age);                // undefined (no throw)
console.log(user.profile?.address.city);       // undefined (short-circuits whole chain)
console.log(user.greet?.());                   // hello
console.log(user.fly?.());                     // undefined (method missing)
console.log(user.tags?.[0]);                   // js
console.log(user.nothing?.[0]);                // undefined

// Falsy but valid values are NOT skipped
const cfg = { count: 0, label: '' };           // falsy values
console.log(cfg.count?.toString());            // "0"  (0 is not null/undefined)
console.log(cfg.label?.length);                // 0

// Default with nullish coalescing
console.log(user.profile?.age ?? 'unknown');   // unknown

// Without optional chaining
try { user.profile.age; } catch (e) { console.log(e.name); } // TypeError

// Works with delete and short-circuit side effects
let calls = 0;                                 // counter
const nothing = null;                          // null object
nothing?.[calls++];                            // not evaluated
console.log(calls);                            // 0

// ============================================
// TEST CASES
// ============================================
// Expected output:
// Delhi
// undefined
// undefined
// hello
// undefined
// js
// undefined
// 0
// 0
// unknown
// TypeError
// 0
```

The operator checks only for `null`/`undefined` (not all falsy values). On a hit, evaluation of the entire remaining chain stops and `undefined` is produced.
हिंदी: यह सिर्फ null/undefined चेक करता है, और मिलते ही पूरी chain रोक देता है।

## [Q177. Explain Nullish Coalescing](../../js-practice/05-tricky-concepts/177-nullish-coalescing-explained.md)

**Q.**

Explain the nullish coalescing operator `??` and how it differs from `||`. Include `??=` and the mixing rule with `||`/`&&`.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Use ?? when 0, '' and false are valid values
// Step 2: Use || only when every falsy value should fall back
// Step 3: Use ??= to assign only if currently null/undefined

const count = 0;                               // valid value zero
const name = '';                               // valid empty string
const flag = false;                            // valid boolean

console.log(count || 10);                      // 10  (wrong: 0 replaced)
console.log(count ?? 10);                      // 0   (correct)
console.log(name || 'guest');                  // guest
console.log(name ?? 'guest');                  // '' (empty kept)
console.log(flag ?? true);                     // false
console.log(null ?? 'default');                // default
console.log(undefined ?? 'default');           // default
console.log(NaN ?? 'x');                       // NaN (not nullish)

// Chaining
console.log(null ?? undefined ?? 'last');      // last

// Logical nullish assignment
const settings = { theme: null, size: 0 };     // sample config
settings.theme ??= 'dark';                     // assigned (was null)
settings.size ??= 16;                          // skipped (0 is not nullish)
console.log(settings);                         // { theme: 'dark', size: 0 }

// Mixing with || or && needs parentheses
// const bad = a || b ?? c;                    // SyntaxError
const ok = (null || undefined) ?? 'fine';      // parentheses make it legal
console.log(ok);                               // fine

// ============================================
// TEST CASES
// ============================================
// Expected output:
// 10
// 0
// guest
// 
// false
// default
// default
// NaN
// last
// { theme: 'dark', size: 0 }
// fine
```

`??` checks strictly for `null` or `undefined`, so legitimate falsy values survive. It also short-circuits: the right side runs only when needed.
हिंदी: `??` सही falsy values (0, '', false) को बचाकर सिर्फ गायब values बदलता है।

## [Q178. Explain Destructuring Tricks](../../js-practice/05-tricky-concepts/178-destructuring-tricks.md)

**Q.**

Show the most useful and tricky destructuring patterns: renaming, defaults, nested, rest, swapping, function parameters and computed keys.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Arrays -> by position, objects -> by key
// Step 2: Add rename / default / nested as needed
// Step 3: Use in params and for swapping

const user = { id: 1, name: 'Aditya', address: { city: 'Delhi' }, tags: ['a', 'b', 'c'] };

// 1. Rename + default
const { name: userName, role = 'guest' } = user;   // rename name, default role
console.log(userName, role);                       // Aditya guest

// 2. Nested
const { address: { city } } = user;                // pull city from nested object
console.log(city);                                 // Delhi

// 3. Rest in object
const { id, ...others } = user;                    // others = everything except id
console.log(Object.keys(others));                  // [ 'name', 'address', 'tags' ]

// 4. Array: skip, rest
const [first, , third, ...remaining] = [1, 2, 3, 4, 5]; // skip 2nd element
console.log(first, third, remaining);              // 1 3 [ 4, 5 ]

// 5. Swap without temp
let a = 1, b = 2;                                  // two variables
[a, b] = [b, a];                                   // swap
console.log(a, b);                                 // 2 1

// 6. Function parameters with defaults
function connect({ host = 'localhost', port = 80 } = {}) { // default for whole arg
  return `${host}:${port}`;                        // build string
}
console.log(connect({ port: 3000 }), connect());   // localhost:3000 localhost:80

// 7. Computed key
const key = 'name';                                // dynamic key
const { [key]: dynamic } = user;                   // read user[key]
console.log(dynamic);                              // Aditya

// 8. Default only for undefined (not null)
const { x = 5, y = 5 } = { x: null, y: undefined }; // null does not trigger default
console.log(x, y);                                 // null 5

// 9. Destructure from iterables / return values
const [h, ...chars] = 'hey';                       // string is iterable
console.log(h, chars);                             // h [ 'e', 'y' ]

// ============================================
// TEST CASES
// ============================================
// Expected output:
// Aditya guest
// Delhi
// [ 'name', 'address', 'tags' ]
// 1 3 [ 4, 5 ]
// 2 1
// localhost:3000 localhost:80
// Aditya
// null 5
// h [ 'e', 'y' ]
```

The left side is a pattern matched against the right value. Defaults apply only when the value is `undefined`. Array patterns use the iterator protocol, object patterns use property lookup.
हिंदी: Left side एक pattern है जो right value से match होता है; default सिर्फ undefined पर लगता है।

## [Q179. Explain Spread vs Rest](../../js-practice/05-tricky-concepts/179-spread-vs-rest.md)

**Q.**

Both use `...`. Explain the difference between spread and rest, with examples of each, and the shallow-copy gotcha.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Rest -> appears in parameters / destructuring (left side)
// Step 2: Spread -> appears in calls / literals (right side)
// Step 3: Both are shallow

// REST in function parameters
function sum(...nums) {                        // collects all args into array
  return nums.reduce((a, b) => a + b, 0);      // add them
}
console.log(sum(1, 2, 3, 4));                  // 10

// REST in destructuring (must be last)
const [head, ...tail] = [1, 2, 3];             // tail collects remaining
console.log(head, tail);                       // 1 [ 2, 3 ]
const { a, ...others } = { a: 1, b: 2, c: 3 }; // others collects remaining keys
console.log(others);                           // { b: 2, c: 3 }

// SPREAD in function call
const nums = [5, 1, 9];                        // array
console.log(Math.max(...nums));                // 9

// SPREAD in array literals
const merged = [...[1, 2], ...[3, 4], 5];      // combine arrays
console.log(merged);                           // [ 1, 2, 3, 4, 5 ]
console.log([...'abc']);                       // [ 'a', 'b', 'c' ]

// SPREAD in object literals (later keys override)
const base = { x: 1, y: 2 };                   // base object
console.log({ ...base, y: 99, z: 3 });         // { x: 1, y: 99, z: 3 }

// Shallow copy gotcha
const original = { inner: { v: 1 } };          // nested object
const copy = { ...original };                  // shallow copy
copy.inner.v = 100;                            // mutates shared nested object
console.log(original.inner.v);                 // 100

// Spread skips non-iterables in arrays
try { [...123]; } catch (e) { console.log(e.name); } // TypeError

// ============================================
// TEST CASES
// ============================================
// Expected output:
// 10
// 1 [ 2, 3 ]
// { b: 2, c: 3 }
// 9
// [ 1, 2, 3, 4, 5 ]
// [ 'a', 'b', 'c' ]
// { x: 1, y: 99, z: 3 }
// 100
// TypeError
```

Same `...` token, opposite direction: in a binding position it gathers, in an expression position it expands. Copies are shallow, so nested references are shared.
हिंदी: एक ही `...` है — बाईं तरफ इकट्ठा करता है, दाईं तरफ फैलाता है; copy सिर्फ ऊपरी स्तर की होती है।

## [Q180. Explain typeof vs instanceof](../../js-practice/05-tricky-concepts/180-typeof-vs-instanceof.md)

**Q.**

What is the difference between `typeof` and `instanceof`? List the quirks and show a reliable way to detect types.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: typeof for primitives and functions
// Step 2: instanceof for objects / class instances
// Step 3: Object.prototype.toString for reliable detection

// typeof results
console.log(typeof 42);                        // number
console.log(typeof 'hi');                      // string
console.log(typeof undefined);                 // undefined
console.log(typeof null);                      // object (historic bug)
console.log(typeof [], typeof {});             // object object
console.log(typeof function () {});            // function
console.log(typeof Symbol(), typeof 10n);      // symbol bigint
console.log(typeof undeclaredVar);             // undefined (no ReferenceError)

// instanceof results
class Animal {}                                // base class
class Dog extends Animal {}                    // derived class
const d = new Dog();                           // instance
console.log(d instanceof Dog);                 // true
console.log(d instanceof Animal);              // true (chain)
console.log(d instanceof Object);              // true
console.log([] instanceof Array);              // true
console.log('str' instanceof String);          // false (primitive)
console.log(new String('s') instanceof String); // true (wrapper object)
console.log(null instanceof Object);           // false

// Reliable detection
const type = v => Object.prototype.toString.call(v).slice(8, -1); // extract tag
console.log(type([]), type(null), type(new Date()), type(/x/)); // Array Null Date RegExp
console.log(Array.isArray([]));                // true

// ============================================
// TEST CASES
// ============================================
// Expected output:
// number
// string
// undefined
// object
// object object
// function
// symbol bigint
// undefined
// true
// true
// true
// true
// false
// true
// false
// Array Null Date RegExp
// true
```

`typeof` reads the internal type tag of a value, while `instanceof` walks the prototype chain looking for `Constructor.prototype`. Primitives have no chain, so `instanceof` is false for them.
हिंदी: typeof value का tag पढ़ता है, instanceof prototype chain में चलकर ढूँढता है; primitives की chain नहीं होती।
