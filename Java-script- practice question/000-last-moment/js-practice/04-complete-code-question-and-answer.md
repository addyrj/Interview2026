# Complete Code Q&A

## Important scenario Q&A

**Q. You're completing a retry helper. What must it do with an AbortSignal?**

**A.** Check for cancellation before starting and while waiting. Propagate the signal to supported operations and stop scheduling new attempts after cancellation.

## [Q141. Complete Debounce Function](../../js-practice/04-complete-code/141-debounce-complete.md)

**Q.**

Fill in the blanks so the function runs only after the caller stops calling for `delay` ms.

```javascript
function debounce(fn, delay) {
  let timer;
  return function (...args) {
    ____(timer);                          // cancel previous timer
    timer = ____(() => {                  // schedule new call
      fn.____(this, args);                // call with correct this + args
    }, ____);
  };
}
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function debounce(fn, delay) {
  let timer;                              // Step 1: holds the pending timer id
  return function (...args) {             // Step 2: wrapper keeps this + args
    clearTimeout(timer);                  // blank 1: cancel previous timer
    timer = setTimeout(() => {            // blank 2: schedule new call
      fn.apply(this, args);               // blank 3: call with this + args
    }, delay);                            // blank 4: wait delay ms
  };
}

// ============================================
// TEST CASES
// ============================================

const log = debounce((x) => console.log('called with', x), 50); // debounced logger
log(1); log(2); log(3);                   // rapid calls, only last should run
// Expected (after 50ms): called with 3
```

Each call clears the old timer and starts a fresh one; only when calls stop does the timer finish. The closure keeps `timer` between calls.
हिंदी: closure में `timer` बचा रहता है, और नई call पुराने timer को रद्द कर देती है।

## [Q142. Complete Throttle Function](../../js-practice/04-complete-code/142-throttle-complete.md)

**Q.**

Fill in the blanks so `fn` runs at most once per `limit` ms.

```javascript
function throttle(fn, limit) {
  let last = 0;
  return function (...args) {
    const now = ____.now();               // current time
    if (now - last ____ limit) {          // enough time passed?
      last = ____;                        // remember this run
      return fn.apply(____, args);        // run original
    }
  };
}
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function throttle(fn, limit) {
  let last = 0;                           // Step 1: time of last execution
  return function (...args) {
    const now = Date.now();               // blank 1: current time
    if (now - last >= limit) {            // blank 2: window elapsed
      last = now;                         // blank 3: record run time
      return fn.apply(this, args);        // blank 4: run with this
    }
  };
}

// ============================================
// TEST CASES
// ============================================

const t = throttle((x) => console.log('run', x), 100); // throttled logger
t(1);                                     // runs immediately
t(2);                                     // ignored (within 100ms)
setTimeout(() => t(3), 150);              // runs after window
// Expected: run 1
// Expected: run 3
```

`last` remembers the previous run in the closure. Calls inside the window fail the time check and do nothing.
हिंदी: `last` closure में पिछला run time रखता है, और window के अंदर की calls skip हो जाती हैं।

## [Q143. Complete Curry Function](../../js-practice/04-complete-code/143-curry-complete.md)

**Q.**

Fill in the blanks so `curry(fn)` lets you call `f(1)(2)(3)`, `f(1, 2)(3)` etc.

```javascript
function curry(fn) {
  return function curried(...args) {
    if (args.length ____ fn.____) {       // enough arguments collected?
      return fn.apply(this, ____);        // call original
    }
    return function (...next) {           // otherwise wait for more
      return curried.apply(this, args.____(next));
    };
  };
}
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function curry(fn) {
  return function curried(...args) {            // Step 1: collect args so far
    if (args.length >= fn.length) {             // blanks 1+2: enough args (fn.length = arity)
      return fn.apply(this, args);              // blank 3: run original
    }
    return function (...next) {                 // Step 2: need more args
      return curried.apply(this, args.concat(next)); // blank 4: merge and retry
    };
  };
}

// ============================================
// TEST CASES
// ============================================

const add = (a, b, c) => a + b + c;             // 3-arg function
const f = curry(add);                           // curried version
console.log(f(1)(2)(3));                        // Expected: 6
console.log(f(1, 2)(3));                        // Expected: 6
console.log(f(1)(2, 3));                        // Expected: 6
```

`fn.length` is the number of declared parameters. Each call appends arguments; once enough exist the real function runs.
हिंदी: `fn.length` parameters की संख्या बताता है; पूरे arguments मिलते ही असली function चलता है।

## [Q144. Complete Memoize Function](../../js-practice/04-complete-code/144-memoize-complete.md)

**Q.**

Fill in the blanks to cache results by arguments.

```javascript
function memoize(fn) {
  const cache = new ____();               // storage
  return function (...args) {
    const key = JSON.____(args);          // build cache key
    if (cache.____(key)) return cache.get(key); // hit
    const result = fn.apply(this, ____);  // compute
    cache.____(key, result);              // save
    return result;
  };
}
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function memoize(fn) {
  const cache = new Map();                      // blank 1: Map as store
  return function (...args) {
    const key = JSON.stringify(args);           // blank 2: args -> string key
    if (cache.has(key)) return cache.get(key);  // blank 3: return cached value
    const result = fn.apply(this, args);        // blank 4: compute on miss
    cache.set(key, result);                     // blank 5: store result
    return result;                              // return value
  };
}

// ============================================
// TEST CASES
// ============================================

let calls = 0;                                  // count real computations
const slowSquare = memoize((n) => { calls++; return n * n; }); // memoized fn
console.log(slowSquare(4));                     // Expected: 16
console.log(slowSquare(4));                     // Expected: 16 (cached)
console.log(calls);                             // Expected: 1
```

The closure keeps one Map across calls. The first call computes and stores; same arguments later hit the cache.
हिंदी: closure में Map बचा रहता है, इसलिए समान arguments पर cached result मिलता है।

## [Q145. Complete Promise Chain](../../js-practice/04-complete-code/145-promise-chain-complete.md)

**Q.**

Fill in the blanks so the chain doubles a number, adds 1, then logs; and errors are handled.

```javascript
Promise.____(5)                           // start with value 5
  .____(n => n * 2)                       // double it
  .then(n => ____ n + 1)                  // add 1 (pass it on)
  .then(n => console.log(n))              // log result
  .____(err => console.log('error'))      // handle errors
  .____(() => console.log('done'));       // always runs
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

Promise.resolve(5)                        // blank 1: promise already resolved with 5
  .then(n => n * 2)                       // blank 2: 5 -> 10
  .then(n => { return n + 1; })           // blank 3: return passes 11 on
  .then(n => console.log(n))              // log the value
  .catch(err => console.log('error'))     // blank 4: handle any failure above
  .finally(() => console.log('done'));    // blank 5: cleanup

// ============================================
// TEST CASES
// ============================================

Promise.resolve(1)
  .then(() => { throw new Error('boom'); }) // force an error
  .catch(e => console.log(e.message))       // Expected: boom
  .finally(() => console.log('cleanup'));   // Expected: cleanup

// Expected order of output:
// boom
// 11
// cleanup
// done
// (interleaved by microtask timing; each line appears once)
```

Returned values are wrapped in a new resolved promise, forming a chain. A thrown error skips to the nearest `catch`.
हिंदी: return value अगले `.then` को मिलती है और throw होने पर सीधे `catch` चलता है।

## [Q146. Complete Async/Await Function](../../js-practice/04-complete-code/146-async-await-complete.md)

**Q.**

Fill in the blanks: fetch two values in parallel and handle errors.

```javascript
const getA = () => new Promise(r => setTimeout(() => r(1), 20));
const getB = () => new Promise(r => setTimeout(() => r(2), 20));

____ function sum() {                      // make it async
  ____ {                                   // start error handling
    const [a, b] = ____ Promise.____([getA(), getB()]); // parallel wait
    return a + b;
  } ____ (err) {                           // catch errors
    return -1;
  }
}
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

const getA = () => new Promise(r => setTimeout(() => r(1), 20)); // resolves 1
const getB = () => new Promise(r => setTimeout(() => r(2), 20)); // resolves 2

async function sum() {                              // blank 1: async keyword
  try {                                             // blank 2: try block
    const [a, b] = await Promise.all([getA(), getB()]); // blanks 3+4: parallel await
    return a + b;                                   // combine results
  } catch (err) {                                   // blank 5: catch rejection
    return -1;                                      // fallback value
  }
}

// ============================================
// TEST CASES
// ============================================

sum().then(console.log);                            // Expected: 3

const bad = async () => {                           // failing example
  try { await Promise.all([getA(), Promise.reject(new Error('x'))]); }
  catch (e) { return 'caught ' + e.message; }
};
bad().then(console.log);                            // Expected: caught x
```

`Promise.all` starts both tasks together so total time is ~20ms, not 40ms. If any rejects, `await` throws and `catch` handles it.
हिंदी: `Promise.all` दोनों को साथ चलाता है और कोई fail हो तो catch चलता है।

## [Q147. Complete Class Inheritance](../../js-practice/04-complete-code/147-class-inheritance-complete.md)

**Q.**

Fill in the blanks so `Dog` inherits from `Animal` and overrides `speak`.

```javascript
class Animal {
  constructor(name) { this.name = name; }
  speak() { return this.name + ' makes a sound'; }
}

class Dog ____ Animal {                    // inherit
  constructor(name, breed) {
    ____(name);                            // call parent constructor
    this.breed = breed;
  }
  speak() {
    return ____.speak() + ' - Woof';       // reuse parent method
  }
}
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

class Animal {
  constructor(name) { this.name = name; }                  // Step 1: parent state
  speak() { return this.name + ' makes a sound'; }         // parent method
}

class Dog extends Animal {                                 // blank 1: inherit
  constructor(name, breed) {
    super(name);                                           // blank 2: must come first
    this.breed = breed;                                    // child state
  }
  speak() {
    return super.speak() + ' - Woof';                      // blank 3: extend parent behavior
  }
}

// ============================================
// TEST CASES
// ============================================

const d = new Dog('Rex', 'Lab');
console.log(d.speak());                // Expected: Rex makes a sound - Woof
console.log(d instanceof Animal);      // Expected: true
console.log(d.breed);                  // Expected: Lab
```

`extends` sets Dog.prototype's prototype to Animal.prototype. `super` refers to the parent so you can reuse and extend its logic.
हिंदी: `extends` prototype chain जोड़ता है और `super` से parent का code दोबारा use होता है।

## [Q148. Complete Prototype Chain](../../js-practice/04-complete-code/148-prototype-chain-complete.md)

**Q.**

Fill in the blanks to make `Student` inherit from `Person` using prototypes.

```javascript
function Person(name) { this.name = name; }
Person.prototype.hello = function () { return 'Hi ' + this.name; };

function Student(name, school) {
  Person.____(this, name);                       // reuse parent constructor
  this.school = school;
}
Student.prototype = Object.____(Person.____);    // link prototypes
Student.prototype.____ = Student;                // fix constructor
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function Person(name) { this.name = name; }                    // Step 1: parent constructor
Person.prototype.hello = function () { return 'Hi ' + this.name; }; // shared method

function Student(name, school) {
  Person.call(this, name);                                     // blank 1: run parent init on this
  this.school = school;                                        // child property
}
Student.prototype = Object.create(Person.prototype);           // blanks 2+3: inherit methods
Student.prototype.constructor = Student;                       // blank 4: restore constructor

// ============================================
// TEST CASES
// ============================================

const s = new Student('Aman', 'DU');
console.log(s.hello());                                        // Expected: Hi Aman
console.log(s instanceof Person);                              // Expected: true
console.log(Object.getPrototypeOf(Student.prototype) === Person.prototype); // Expected: true
console.log(s.constructor === Student);                        // Expected: true
```

`call` copies instance properties, and `Object.create` makes Student.prototype delegate to Person.prototype. Resetting `constructor` keeps it pointing to Student.
हिंदी: `call` properties लाता है और `Object.create` methods; `constructor` को वापस सेट करना ज़रूरी है।

## [Q149. Complete Generator Function](../../js-practice/04-complete-code/149-generator-complete.md)

**Q.**

Fill in the blanks to create a generator that yields numbers from `start` to `end`.

```javascript
function____ range(start, end) {           // generator syntax
  for (let i = start; i <= end; i++) {
    ____ i;                                // pause and give value
  }
}
console.log([...range(1, 5)]);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function* range(start, end) {              // blank 1: the * makes a generator
  for (let i = start; i <= end; i++) {     // Step 1: loop through range
    yield i;                               // blank 2: pause and return i
  }
}

// ============================================
// TEST CASES
// ============================================

console.log([...range(1, 5)]);             // Expected: [ 1, 2, 3, 4, 5 ]

const g = range(1, 2);                     // manual stepping
console.log(g.next());                     // Expected: { value: 1, done: false }
console.log(g.next());                     // Expected: { value: 2, done: false }
console.log(g.next());                     // Expected: { value: undefined, done: true }
```

Calling a generator returns an iterator without running the body. Each `next()` runs until the next `yield`; spread consumes it fully.
हिंदी: Generator call करने पर body तुरंत नहीं चलती, हर `next()` अगले `yield` तक चलती है।

## [Q150. Complete Observable Pattern](../../js-practice/04-complete-code/150-observable-complete.md)

**Q.**

Fill in the blanks for a simple Subject with subscribe, unsubscribe and notify.

```javascript
class Subject {
  constructor() { this.observers = ____; }          // list of observers
  subscribe(fn) {
    this.observers.____(fn);                        // add observer
    return () => {
      this.observers = this.observers.____(o => o !== fn); // remove it
    };
  }
  next(value) {
    this.observers.____(fn => fn(value));           // notify all
  }
}
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

class Subject {
  constructor() { this.observers = []; }                     // blank 1: empty list
  subscribe(fn) {
    this.observers.push(fn);                                 // blank 2: add observer
    return () => {                                           // unsubscribe handle
      this.observers = this.observers.filter(o => o !== fn); // blank 3: remove observer
    };
  }
  next(value) {
    this.observers.forEach(fn => fn(value));                 // blank 4: notify everyone
  }
}

// ============================================
// TEST CASES
// ============================================

const s = new Subject();
const unsub = s.subscribe(v => console.log('A got', v));     // observer A
s.subscribe(v => console.log('B got', v));                   // observer B
s.next(1);                  // Expected: A got 1 / B got 1
unsub();                    // remove A
s.next(2);                  // Expected: B got 2
```

Observers are plain callbacks stored in an array; `next` loops and calls them. The returned function filters one out, preventing leaks.
हिंदी: observers callbacks होते हैं जो array में रहते हैं; unsubscribe उन्हें filter कर देता है।

## [Q151. Complete Event Emitter](../../js-practice/04-complete-code/151-event-emitter-complete.md)

**Q.**

Fill in the blanks to implement `on`, `off`, `emit` and `once`.

```javascript
class Emitter {
  constructor() { this.events = {}; }
  on(name, fn) {
    (this.events[name] ||= []).____(fn);          // add handler
    return this;
  }
  off(name, fn) {
    this.events[name] = (this.events[name] || []).____(f => f !== fn); // remove
    return this;
  }
  emit(name, ...args) {
    (this.events[name] || []).____(fn => fn(____)); // call handlers
  }
  once(name, fn) {
    const wrap = (...a) => { fn(...a); this.____(name, wrap); }; // self-remove
    return this.on(name, wrap);
  }
}
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

class Emitter {
  constructor() { this.events = {}; }                          // Step 1: name -> handlers
  on(name, fn) {
    (this.events[name] ||= []).push(fn);                       // blank 1: push handler
    return this;                                               // allow chaining
  }
  off(name, fn) {
    this.events[name] = (this.events[name] || []).filter(f => f !== fn); // blank 2
    return this;
  }
  emit(name, ...args) {
    (this.events[name] || []).forEach(fn => fn(...args));      // blanks 3+4: spread args
  }
  once(name, fn) {
    const wrap = (...a) => { fn(...a); this.off(name, wrap); }; // blank 5: remove after run
    return this.on(name, wrap);
  }
}

// ============================================
// TEST CASES
// ============================================

const e = new Emitter();
e.on('hi', (n) => console.log('hi', n));                       // permanent handler
e.once('hi', () => console.log('once'));                       // runs one time
e.emit('hi', 'Aman');   // Expected: hi Aman / once
e.emit('hi', 'Riya');   // Expected: hi Riya
```

Handlers are stored by event name; `emit` forwards its arguments. `once` wraps the handler so it unsubscribes itself.
हिंदी: `once` handler को wrap करता है ताकि पहली call के बाद वह खुद हट जाए।

## [Q152. Complete LRU Cache](../../js-practice/04-complete-code/152-lru-cache-complete.md)

**Q.**

Fill in the blanks. A Map remembers insertion order, so the first key is the least recently used.

```javascript
class LRUCache {
  constructor(capacity) { this.cap = capacity; this.map = new Map(); }
  get(key) {
    if (!this.map.____(key)) return -1;           // missing
    const val = this.map.get(key);
    this.map.____(key);                           // remove old position
    this.map.set(key, val);                       // re-add as newest
    return val;
  }
  put(key, val) {
    if (this.map.has(key)) this.map.delete(key);
    this.map.set(key, val);
    if (this.map.size > this.____) {              // over capacity
      this.map.delete(this.map.keys().____().value); // evict oldest
    }
  }
}
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

class LRUCache {
  constructor(capacity) { this.cap = capacity; this.map = new Map(); } // Step 1: capacity + store
  get(key) {
    if (!this.map.has(key)) return -1;               // blank 1: miss
    const val = this.map.get(key);                   // read value
    this.map.delete(key);                            // blank 2: remove old slot
    this.map.set(key, val);                          // add as most recent
    return val;
  }
  put(key, val) {
    if (this.map.has(key)) this.map.delete(key);     // refresh existing key
    this.map.set(key, val);                          // insert as newest
    if (this.map.size > this.cap) {                  // blank 3: capacity check
      this.map.delete(this.map.keys().next().value); // blank 4: evict least recent
    }
  }
}

// ============================================
// TEST CASES
// ============================================

const c = new LRUCache(2);
c.put(1, 'a'); c.put(2, 'b');
console.log(c.get(1));      // Expected: a
c.put(3, 'c');              // evicts key 2
console.log(c.get(2));      // Expected: -1
console.log(c.get(3));      // Expected: c
```

Map iteration order equals insertion order, so deleting and re-setting moves a key to the end. Eviction removes the first key, giving O(1) get/put.
हिंदी: Map insertion order याद रखता है, इसलिए पहली key हमेशा सबसे कम इस्तेमाल हुई होती है।

## [Q153. Complete Binary Search](../../js-practice/04-complete-code/153-binary-search-complete.md)

**Q.**

Fill in the blanks to return the index of `target` in a sorted array, or -1.

```javascript
function binarySearch(arr, target) {
  let lo = 0, hi = arr.length ____ 1;          // last index
  while (lo ____ hi) {                         // search window valid
    const mid = Math.____((lo + hi) / 2);      // middle index
    if (arr[mid] === target) return ____;      // found
    if (arr[mid] < target) lo = mid ____ 1;    // go right
    else hi = mid ____ 1;                      // go left
  }
  return -1;
}
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function binarySearch(arr, target) {
  let lo = 0, hi = arr.length - 1;             // blank 1: inclusive bounds
  while (lo <= hi) {                           // blank 2: window not empty
    const mid = Math.floor((lo + hi) / 2);     // blank 3: middle index
    if (arr[mid] === target) return mid;       // blank 4: found
    if (arr[mid] < target) lo = mid + 1;       // blank 5: discard left half
    else hi = mid - 1;                         // blank 6: discard right half
  }
  return -1;                                   // not found
}

// ============================================
// TEST CASES
// ============================================

console.log(binarySearch([1, 3, 5, 7, 9], 7));  // Expected: 3
console.log(binarySearch([1, 3, 5, 7, 9], 4));  // Expected: -1
console.log(binarySearch([], 1));               // Expected: -1
```

Comparing with the middle tells which half can contain the target, so the other half is skipped. The window shrinks until found or empty.
हिंदी: middle से compare करके एक आधा हिस्सा छोड़ दिया जाता है, window खाली होने पर -1।

## [Q154. Complete Merge Sort](../../js-practice/04-complete-code/154-merge-sort-complete.md)

**Q.**

Fill in the blanks for merge sort.

```javascript
function mergeSort(arr) {
  if (arr.length <= ____) return arr;              // base case
  const mid = Math.floor(arr.length / 2);
  const left = mergeSort(arr.____(0, mid));        // sort left half
  const right = mergeSort(arr.slice(____));        // sort right half
  return merge(left, right);
}
function merge(a, b) {
  const out = []; let i = 0, j = 0;
  while (i < a.length && j < b.length) {
    out.push(a[i] ____ b[j] ? a[i++] : b[j++]);   // take smaller
  }
  return out.concat(a.slice(i), b.____(j));        // leftovers
}
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

function mergeSort(arr) {
  if (arr.length <= 1) return arr;                 // blank 1: 0/1 items already sorted
  const mid = Math.floor(arr.length / 2);          // Step 1: split point
  const left = mergeSort(arr.slice(0, mid));       // blank 2: sort left half
  const right = mergeSort(arr.slice(mid));         // blank 3: sort right half
  return merge(left, right);                       // Step 2: combine
}

function merge(a, b) {
  const out = [];                                  // result array
  let i = 0, j = 0;                                // pointers for a and b
  while (i < a.length && j < b.length) {
    out.push(a[i] <= b[j] ? a[i++] : b[j++]);      // blank 4: <= keeps sort stable
  }
  return out.concat(a.slice(i), b.slice(j));       // blank 5: append remaining items
}

// ============================================
// TEST CASES
// ============================================

console.log(mergeSort([5, 2, 9, 1, 5, 6]));        // Expected: [ 1, 2, 5, 5, 6, 9 ]
console.log(mergeSort([]));                        // Expected: []
console.log(mergeSort([3]));                       // Expected: [ 3 ]
```

Single elements are sorted by definition. Merging two sorted lists only needs comparing the front of each, giving linear merge and O(n log n) overall.
हिंदी: दो sorted lists को merge करना सिर्फ सामने के elements की तुलना है, इसलिए तेज़ है।

## [Q155. Complete Linked List](../../js-practice/04-complete-code/155-linked-list-complete.md)

**Q.**

Fill in the blanks for `append` and `toArray`.

```javascript
class Node { constructor(val) { this.val = val; this.next = ____; } }

class LinkedList {
  constructor() { this.head = null; this.size = 0; }
  append(val) {
    const node = new ____(val);
    if (!this.head) this.head = ____;            // first node
    else {
      let cur = this.head;
      while (cur.____) cur = cur.next;           // go to last
      cur.next = node;
    }
    this.size++;
  }
  toArray() {
    const out = []; let cur = this.head;
    while (cur) { out.push(cur.val); cur = cur.____; }
    return out;
  }
}
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

class Node {
  constructor(val) { this.val = val; this.next = null; } // blank 1: no next yet
}

class LinkedList {
  constructor() { this.head = null; this.size = 0; }     // Step 1: empty list
  append(val) {
    const node = new Node(val);                          // blank 2: create node
    if (!this.head) this.head = node;                    // blank 3: becomes head
    else {
      let cur = this.head;                               // start at head
      while (cur.next) cur = cur.next;                   // blank 4: walk to tail
      cur.next = node;                                   // link new node
    }
    this.size++;                                         // track length
  }
  toArray() {
    const out = []; let cur = this.head;                 // traverse from head
    while (cur) { out.push(cur.val); cur = cur.next; }   // blank 5: step forward
    return out;
  }
}

// ============================================
// TEST CASES
// ============================================

const l = new LinkedList();
l.append(1); l.append(2); l.append(3);
console.log(l.toArray());     // Expected: [ 1, 2, 3 ]
console.log(l.size);          // Expected: 3
console.log(new LinkedList().toArray()); // Expected: []
```

`append` walks until the node whose `next` is null and links the new node there. Traversal follows `next` until it hits null.
हिंदी: tail तक `next` follow करके नया node जोड़ा जाता है।

## [Q156. Complete Stack Class](../../js-practice/04-complete-code/156-stack-class-complete.md)

**Q.**

Fill in the blanks for a LIFO stack.

```javascript
class Stack {
  constructor() { this.items = []; }
  push(x) { this.items.____(x); }                // add on top
  pop() { return this.items.____(); }            // remove top
  peek() { return this.items[this.items.length ____ 1]; } // see top
  isEmpty() { return this.items.length ____ 0; }
  get size() { return this.items.____; }
}
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

class Stack {
  constructor() { this.items = []; }                        // Step 1: backing array
  push(x) { this.items.push(x); }                           // blank 1: add to end (top)
  pop() { return this.items.pop(); }                        // blank 2: remove from end
  peek() { return this.items[this.items.length - 1]; }      // blank 3: last element
  isEmpty() { return this.items.length === 0; }             // blank 4: empty check
  get size() { return this.items.length; }                  // blank 5: count
}

// ============================================
// TEST CASES
// ============================================

const s = new Stack();
s.push(1); s.push(2); s.push(3);
console.log(s.peek());      // Expected: 3
console.log(s.pop());       // Expected: 3
console.log(s.size);        // Expected: 2
console.log(new Stack().isEmpty()); // Expected: true
```

The array end acts as the top; push/pop there are O(1). Peek reads the last element without removing it.
हिंदी: array का आखिरी हिस्सा stack का top है, इसलिए push/pop तेज़ हैं।

## [Q157. Complete Queue Class](../../js-practice/04-complete-code/157-queue-class-complete.md)

**Q.**

Fill in the blanks for a FIFO queue.

```javascript
class Queue {
  constructor() { this.items = []; }
  enqueue(x) { this.items.____(x); }             // add at back
  dequeue() { return this.items.____(); }        // remove from front
  front() { return this.items[____]; }           // see front
  isEmpty() { return this.items.length === ____; }
  get size() { return this.items.length; }
}
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

class Queue {
  constructor() { this.items = []; }               // Step 1: backing array
  enqueue(x) { this.items.push(x); }               // blank 1: add to back
  dequeue() { return this.items.shift(); }         // blank 2: remove first
  front() { return this.items[0]; }                // blank 3: first element
  isEmpty() { return this.items.length === 0; }    // blank 4: empty check
  get size() { return this.items.length; }         // count
}

// ============================================
// TEST CASES
// ============================================

const q = new Queue();
q.enqueue('a'); q.enqueue('b'); q.enqueue('c');
console.log(q.front());     // Expected: a
console.log(q.dequeue());   // Expected: a
console.log(q.size);        // Expected: 2
console.log(new Queue().dequeue()); // Expected: undefined
```

`push` appends to the back and `shift` removes from the front, preserving arrival order. `shift` is O(n) on big arrays.
हिंदी: `push` पीछे जोड़ता है और `shift` आगे से हटाता है, इसलिए क्रम बना रहता है।

## [Q158. Complete Pub/Sub System](../../js-practice/04-complete-code/158-pubsub-complete.md)

**Q.**

Fill in the blanks for a topic-based pub/sub where publisher and subscriber don't know each other.

```javascript
const PubSub = {
  topics: new ____(),                            // topic -> Set of handlers
  subscribe(topic, fn) {
    if (!this.topics.has(topic)) this.topics.____(topic, new Set());
    this.topics.get(topic).____(fn);             // add handler
    return () => this.topics.get(topic).____(fn); // unsubscribe
  },
  publish(topic, data) {
    (this.topics.get(topic) ____ []).forEach(fn => fn(data)); // notify
  },
};
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

const PubSub = {
  topics: new Map(),                                      // blank 1: topic -> Set
  subscribe(topic, fn) {
    if (!this.topics.has(topic)) this.topics.set(topic, new Set()); // blank 2: create set
    this.topics.get(topic).add(fn);                       // blank 3: register handler
    return () => this.topics.get(topic).delete(fn);       // blank 4: unsubscribe
  },
  publish(topic, data) {
    (this.topics.get(topic) ?? []).forEach(fn => fn(data)); // blank 5: safe if no subscribers
  },
};

// ============================================
// TEST CASES
// ============================================

const off = PubSub.subscribe('news', d => console.log('got', d)); // subscriber 1
PubSub.subscribe('news', d => console.log('also', d));            // subscriber 2
PubSub.publish('news', 'hello');   // Expected: got hello / also hello
off();                             // remove first
PubSub.publish('news', 'bye');     // Expected: also bye
PubSub.publish('none', 'x');       // Expected: (nothing, no error)
```

A Map keyed by topic holds Sets of handlers, so duplicates are avoided and removal is O(1). `?? []` avoids errors for topics nobody listens to.
हिंदी: Map में topic के हिसाब से handlers का Set रहता है, और `?? []` से खाली topic पर error नहीं आता।

## [Q159. Complete Retry Logic](../../js-practice/04-complete-code/159-retry-logic-complete.md)

**Q.**

Fill in the blanks to retry an async task up to `retries` times with a delay.

```javascript
const sleep = (ms) => new Promise(r => setTimeout(r, ms));

async function retry(fn, retries, delay) {
  for (let attempt = 0; attempt <= ____; attempt++) {
    try {
      return ____ fn();                         // success -> return
    } catch (err) {
      if (attempt === retries) ____ err;        // out of attempts
      await ____(delay);                        // wait then retry
    }
  }
}
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

const sleep = (ms) => new Promise(r => setTimeout(r, ms)); // Step 1: delay helper

async function retry(fn, retries, delay) {
  for (let attempt = 0; attempt <= retries; attempt++) {   // blank 1: 1 try + N retries
    try {
      return await fn();                                   // blank 2: await so errors are caught
    } catch (err) {
      if (attempt === retries) throw err;                  // blank 3: final failure
      await sleep(delay);                                  // blank 4: wait before next try
    }
  }
}

// ============================================
// TEST CASES
// ============================================

let n = 0;                                                 // counts attempts
const flaky = async () => { n++; if (n < 3) throw new Error('fail'); return 'ok'; }; // fails twice

retry(flaky, 3, 10).then(r => console.log(r, 'after', n, 'attempts')); // Expected: ok after 3 attempts

retry(async () => { throw new Error('always'); }, 1, 5)
  .catch(e => console.log('gave up:', e.message));         // Expected: gave up: always
```

`await fn()` inside try turns rejections into catchable errors. The loop repeats until success or the last attempt rethrows the error.
हिंदी: `await` से rejection catch में आता है और आखिरी attempt पर error दोबारा throw होता है।

## [Q160. Complete Pipe Function](../../js-practice/04-complete-code/160-pipe-complete.md)

**Q.**

Fill in the blanks so `pipe(f, g, h)(x)` equals `h(g(f(x)))`.

```javascript
const pipe = (...fns) => (input) =>
  fns.____((acc, fn) => ____(acc), ____);   // run left to right
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

const pipe = (...fns) => (input) =>              // Step 1: collect functions, take input later
  fns.reduce((acc, fn) => fn(acc), input);       // blanks: reduce, fn(acc), initial = input

const compose = (...fns) => (input) =>           // Step 2: compose is the right-to-left twin
  fns.reduceRight((acc, fn) => fn(acc), input);  // reduceRight reverses order

// ============================================
// TEST CASES
// ============================================

const add1 = (x) => x + 1;                       // helper
const double = (x) => x * 2;                     // helper
console.log(pipe(add1, double)(3));              // Expected: 8   ((3+1)*2)
console.log(compose(add1, double)(3));           // Expected: 7   ((3*2)+1)
console.log(pipe()(5));                          // Expected: 5   (no functions)
```

Each reduce step feeds the previous output to the next function. With no functions, the initial input is returned unchanged.
हिंदी: हर step पिछला output अगले function को देता है, और functions न हों तो input वैसा ही लौटता है।
