# Es6 Features Q&A

## Important scenario Q&A

**Q. A destructuring default works for missing fields but fails on null. Why?**

**A.** Defaults apply to undefined. Use an explicit null policy or nullish coalescing when null should also use the fallback.

## [Q241. Destructuring — 10 Examples](../../js-practice/09-es6-features/241-destructuring-10-examples.md)

**Q.**

Show 10 different destructuring patterns (array, object, rename, default, nested, rest, swap, params, computed key) with their output.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Array patterns (basic, skip, swap)
// Step 2: Object patterns (basic, rename, default, nested, rest)
// Step 3: Function params + computed keys

// 1. Basic array destructuring
const [a1, a2] = [1, 2];                         // pick by position
console.log(a1, a2);                             // Expected: 1 2

// 2. Skip elements using empty slots
const [, second, , fourth] = [1, 2, 3, 4];       // commas skip items
console.log(second, fourth);                     // Expected: 2 4

// 3. Swap variables without temp
let x = 1, y = 2;                                // two variables
[x, y] = [y, x];                                 // swap in one line
console.log(x, y);                               // Expected: 2 1

// 4. Basic object destructuring
const { name, age } = { name: 'Aman', age: 25 }; // pick by key
console.log(name, age);                          // Expected: Aman 25

// 5. Rename while destructuring
const { name: userName } = { name: 'Aman' };     // key name -> variable userName
console.log(userName);                           // Expected: Aman

// 6. Default value when key is undefined
const { role = 'guest' } = {};                   // role missing -> default
console.log(role);                               // Expected: guest

// 7. Nested destructuring
const { address: { city } } = { address: { city: 'Delhi' } }; // go inside address
console.log(city);                               // Expected: Delhi

// 8. Rest in object destructuring
const { p, ...others } = { p: 1, q: 2, r: 3 };   // collect the remaining keys
console.log(others);                             // Expected: { q: 2, r: 3 }

// 9. Destructuring in function parameters (with default)
const greet = ({ name, greeting = 'Hi' }) => `${greeting} ${name}`; // unpack param
console.log(greet({ name: 'Ria' }));             // Expected: Hi Ria

// 10. Computed key destructuring
const key = 'color';                             // dynamic key
const { [key]: c } = { color: 'red' };           // read obj[key] into c
console.log(c);                                  // Expected: red

// ============================================
// TEST CASES
// ============================================

const [first = 10, next = 20] = [5];             // default for missing index
console.log(first, next);                        // Expected: 5 20
const { z = 1 } = { z: null };                   // null is NOT undefined
console.log(z);                                  // Expected: null
```

The left side is a pattern matched against the right-side value; arrays match by position, objects by key. Defaults apply only when the value is `undefined`.
हिंदी: Array में position से और object में key से match होता है; default सिर्फ undefined पर लगता है।

## [Q242. Spread — 10 Examples](../../js-practice/09-es6-features/242-spread-10-examples.md)

**Q.**

Show 10 practical uses of the spread operator (`...`) with arrays, strings, objects, Sets and function calls.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Array uses (copy, concat, insert, string, Set)
// Step 2: Function-call uses (Math.max, args)
// Step 3: Object uses (copy, merge, immutable update)

// 1. Copy an array (shallow)
const orig = [1, 2];                             // original array
const copy = [...orig];                          // new array, same items
copy.push(3);                                    // mutate only the copy
console.log(orig, copy);                         // Expected: [ 1, 2 ] [ 1, 2, 3 ]

// 2. Concatenate arrays
console.log([...[1, 2], ...[3]]);                // Expected: [ 1, 2, 3 ]

// 3. String to characters
console.log([...'hey']);                         // Expected: [ 'h', 'e', 'y' ]

// 4. Pass array as arguments to Math.max
console.log(Math.max(...[3, 9, 2]));             // Expected: 9

// 5. Copy an object (shallow)
console.log({ ...{ a: 1 } });                    // Expected: { a: 1 }

// 6. Merge objects (later keys win)
console.log({ ...{ a: 1, b: 2 }, ...{ b: 3 } }); // Expected: { a: 1, b: 3 }

// 7. Immutable update of one property
const user = { name: 'Ria', age: 25 };           // original object
const older = { ...user, age: 26 };              // copy with changed age
console.log(user.age, older.age);                // Expected: 25 26

// 8. Set to array (dedupe)
console.log([...new Set([1, 1, 2])]);            // Expected: [ 1, 2 ]

// 9. Insert into the middle of an array
const arr = [1, 4];                              // original
console.log([...arr.slice(0, 1), 2, 3, ...arr.slice(1)]); // Expected: [ 1, 2, 3, 4 ]

// 10. Spread as function arguments
const sum = (a, b, c) => a + b + c;              // 3-arg function
console.log(sum(...[1, 2, 3]));                  // Expected: 6

// ============================================
// TEST CASES
// ============================================

const nested = [{ v: 1 }];                       // array with object inside
const shallow = [...nested];                     // shallow copy only
shallow[0].v = 99;                               // mutates shared inner object
console.log(nested[0].v);                        // Expected: 99
console.log({ ...null, ...undefined, ...'hi' }); // Expected: { '0': 'h', '1': 'i' }
```

Spread calls the iterator (arrays/strings/Sets) or copies own enumerable properties (objects). The copy is shallow, so nested objects stay shared.
हिंदी: Spread सिर्फ shallow copy बनाता है, अंदर के objects का reference वही रहता है।

## [Q243. Rest — 5 Examples](../../js-practice/09-es6-features/243-rest-5-examples.md)

**Q.**

Show 5 uses of the rest operator (`...`) in functions, array destructuring and object destructuring.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Rest in function parameters
// Step 2: Rest in array / object destructuring
// Step 3: Compare with legacy `arguments`

// 1. Variadic sum using rest parameter
const sum = (...nums) => nums.reduce((t, n) => t + n, 0); // nums is a real array
console.log(sum(1, 2, 3, 4));                    // Expected: 10

// 2. Named param + rest
function tag(label, ...items) {                  // label first, rest after
  return `${label}: ${items.join(',')}`;         // join remaining items
}
console.log(tag('nums', 1, 2, 3));               // Expected: nums: 1,2,3

// 3. Rest in array destructuring
const [head, ...tail] = [1, 2, 3, 4];            // head=1, tail=rest
console.log(head, tail);                         // Expected: 1 [ 2, 3, 4 ]

// 4. Rest in object destructuring (omit a key)
const { password, ...safeUser } = { id: 1, name: 'Ria', password: 'x' }; // drop password
console.log(safeUser);                           // Expected: { id: 1, name: 'Ria' }

// 5. Rest vs arguments object
function legacy() { return Array.isArray(arguments); }   // arguments is array-like
const modern = (...args) => Array.isArray(args);         // rest is a real array
console.log(legacy(1, 2), modern(1, 2));         // Expected: false true

// ============================================
// TEST CASES
// ============================================

console.log(sum());                              // Expected: 0
const [only, ...none] = [1];                     // nothing left for rest
console.log(none);                               // Expected: []
console.log(sum.length);                         // Expected: 0
```

Rest must be the LAST element of the parameter list or pattern. It gathers every unmatched value into a new array (or object).
हिंदी: Rest हमेशा आखिरी में आता है और बचे हुए सब values ले लेता है।

## [Q244. Arrow Functions — Tricky](../../js-practice/09-es6-features/244-arrow-functions-tricky.md)

**Q.**

Predict the output of these tricky arrow function cases: `this` in methods, returning object literals, `arguments`, `new`, and `this` inside timers.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: this in object method (arrow vs regular)
// Step 2: implicit return of object literal
// Step 3: arguments / new / timers

// 1. Arrow as object method -> this is NOT the object
const obj = {
  name: 'Ria',                                   // property
  arrow: () => typeof this,                      // this = module.exports in Node
  regular() { return this.name; },               // this = obj
};
console.log(obj.regular());                      // Expected: Ria
console.log(obj.arrow());                        // Expected: object

// 2. Returning object literal needs parentheses
const bad = () => { id: 1 };                     // braces = function body, label `id`
const good = () => ({ id: 1 });                  // parentheses = object literal
console.log(bad(), good());                      // Expected: undefined { id: 1 }

// 3. No own arguments object (uses outer one)
function outer() {
  const inner = () => arguments[0];              // arrow reads outer's arguments
  return inner(99);                              // 99 ignored, outer arg used
}
console.log(outer(5));                           // Expected: 5

// 4. Arrow cannot be a constructor
const Arrow = () => {};                          // arrow function
try { new Arrow(); } catch (e) { console.log(e.constructor.name); } // Expected: TypeError
console.log(Arrow.prototype);                    // Expected: undefined

// 5. Arrow keeps this inside setTimeout (lexical)
const timer = {
  v: 42,                                         // data
  run() { setTimeout(() => console.log(this.v), 0); }, // arrow uses run's this
};
timer.run();                                     // Expected: 42  (printed last, async)

// ============================================
// TEST CASES
// ============================================

console.log((() => {}).name === '');             // Expected: true
const fn = () => 1;                              // name inferred from variable
console.log(fn.name);                            // Expected: fn
console.log(typeof (() => {}).call);             // Expected: function
```

Arrows resolve `this` and `arguments` from the enclosing scope at definition time, so `call/apply/bind` cannot change them. `{` after `=>` starts a function body, not an object.
हिंदी: Arrow में `this` define होते समय fix हो जाता है, `bind` भी उसे नहीं बदल सकता।

## [Q245. Template Literals — Advanced](../../js-practice/09-es6-features/245-template-literals-advanced.md)

**Q.**

Show advanced template literal features: expressions, nesting, multi-line, tagged templates and `String.raw`.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Expressions and nesting
// Step 2: Multi-line + String.raw
// Step 3: Tagged template function

// 1. Any expression works inside ${}
const a = 2, b = 3;                              // numbers
console.log(`Sum: ${a + b}, Max: ${Math.max(a, b)}`); // Expected: Sum: 5, Max: 3

// 2. Nested templates (conditional rendering)
const items = ['x', 'y'];                        // list
const html = `<ul>${items.map(i => `<li>${i}</li>`).join('')}</ul>`; // template inside template
console.log(html);                               // Expected: <ul><li>x</li><li>y</li></ul>

// 3. Multi-line keeps newlines
const text = `line1
line2`;                                          // real newline preserved
console.log(text.split('\n').length);            // Expected: 2

// 4. String.raw ignores escape sequences
console.log(String.raw`a\nb`);                   // Expected: a\nb

// 5. Tagged template: highlight interpolated values
function hl(strings, ...vals) {                  // strings = static parts, vals = values
  return strings.reduce((out, s, i) => out + s + (i < vals.length ? `[${vals[i]}]` : ''), '');
}
const who = 'Ria', n = 3;                        // values
console.log(hl`Hi ${who}, you have ${n} msgs`);  // Expected: Hi [Ria], you have [3] msgs

// ============================================
// TEST CASES
// ============================================

console.log(`${null} ${undefined} ${[1, 2]} ${{}}`); // Expected: null undefined 1,2 [object Object]
console.log(`${'a'}${'b'}` === 'ab');            // Expected: true
function count(strings) { return strings.length; } // tag returning parts count
console.log(count`a${1}b${2}c`);                 // Expected: 3
```

`${}` converts the result to a string via `toString`. A tag function gets `(stringsArray, ...values)` and can return anything, not just a string.
हिंदी: Tag function को static parts और values अलग-अलग मिलते हैं, return कुछ भी कर सकते हैं।

## [Q246. Map — 5 Use Cases](../../js-practice/09-es6-features/246-map-5-use-cases.md)

**Q.**

Show 5 practical use cases of `Map`: object keys, insertion order/size, frequency counter, grouping, and caching.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Use non-string keys
// Step 2: Count / group data
// Step 3: Cache results

// 1. Object as key (plain objects would turn it into "[object Object]")
const meta = new Map();                          // create map
const el = { id: 'btn' };                        // object used as key
meta.set(el, { clicks: 0 });                     // store metadata for it
console.log(meta.get(el));                       // Expected: { clicks: 0 }

// 2. Insertion order + size
const m = new Map([['b', 1], ['a', 2]]);         // initial entries
m.set('c', 3);                                   // add another
console.log([...m.keys()], m.size);              // Expected: [ 'b', 'a', 'c' ] 3

// 3. Frequency counter
const freq = new Map();                          // char -> count
for (const ch of 'hello') freq.set(ch, (freq.get(ch) || 0) + 1); // increment
console.log(freq);                               // Expected: Map(4) { 'h' => 1, 'e' => 1, 'l' => 2, 'o' => 1 }

// 4. Group by property
const people = [{ n: 'A', t: 'x' }, { n: 'B', t: 'y' }, { n: 'C', t: 'x' }]; // data
const groups = new Map();                        // type -> names
for (const p of people) {
  if (!groups.has(p.t)) groups.set(p.t, []);     // create bucket
  groups.get(p.t).push(p.n);                     // add name
}
console.log(groups);                             // Expected: Map(2) { 'x' => [ 'A', 'C' ], 'y' => [ 'B' ] }

// 5. Memoization cache
const cache = new Map();                         // n -> result
const square = n => {
  if (cache.has(n)) return cache.get(n);         // cache hit
  const r = n * n;                               // compute
  cache.set(n, r);                               // store
  return r;                                      // return
};
console.log(square(4), square(4), cache.size);   // Expected: 16 16 1

// ============================================
// TEST CASES
// ============================================

console.log(new Map([[NaN, 'a']]).get(NaN));     // Expected: a
console.log(Object.fromEntries(new Map([['k', 1]]))); // Expected: { k: 1 }
console.log(new Map().set(1, 'a').has('1'));     // Expected: false
```

Map uses SameValueZero equality, so `1` and `'1'` are different keys and `NaN` works as a key. Iteration follows insertion order.
हिंदी: Map में 1 और '1' अलग keys हैं, और NaN भी key बन सकता है।

## [Q247. Set — 5 Use Cases](../../js-practice/09-es6-features/247-set-5-use-cases.md)

**Q.**

Show 5 practical uses of `Set`: dedupe, union, intersection, difference, and fast membership check.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Dedupe with Set
// Step 2: Set algebra using spread + filter
// Step 3: Fast lookups

// 1. Remove duplicates from array
const nums = [1, 2, 2, 3, 3, 3];                 // has duplicates
console.log([...new Set(nums)]);                 // Expected: [ 1, 2, 3 ]

// 2. Union
const A = new Set([1, 2, 3]);                    // set A
const B = new Set([3, 4]);                       // set B
console.log([...new Set([...A, ...B])]);         // Expected: [ 1, 2, 3, 4 ]

// 3. Intersection
console.log([...A].filter(x => B.has(x)));       // Expected: [ 3 ]

// 4. Difference (A - B)
console.log([...A].filter(x => !B.has(x)));      // Expected: [ 1, 2 ]

// 5. Fast membership check / visited tracking
const visited = new Set();                       // seen values
const hasDup = arr => arr.some(v => visited.has(v) || !visited.add(v)); // add returns the Set (truthy)
console.log(hasDup([1, 2, 3]));                  // Expected: false
console.log(hasDup([4, 5, 4]));                  // Expected: true

// ============================================
// TEST CASES
// ============================================

console.log(new Set('hello').size);              // Expected: 4
console.log(new Set([NaN, NaN]).size);           // Expected: 1
console.log(new Set([{}, {}]).size);             // Expected: 2
console.log(new Set([0, -0]).size);              // Expected: 1
```

Set compares with SameValueZero so NaN equals NaN and 0 equals -0, but two different object references stay distinct. Lookups hash the value, hence O(1).
हिंदी: Object हर बार अलग reference होता है, इसलिए दो `{}` Set में दो बार आते हैं।

## [Q248. Symbol — 3 Use Cases](../../js-practice/09-es6-features/248-symbol-3-use-cases.md)

**Q.**

Show 3 real use cases of `Symbol`: collision-free keys, hidden properties, and well-known symbols (`Symbol.iterator`).

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Unique symbols are never equal
// Step 2: Use as hidden object keys
// Step 3: Customize behaviour with well-known symbols

// Use case 1: Collision-free keys / enum-like constants
const RED = Symbol('red');                       // unique value with description
const RED2 = Symbol('red');                      // same description, different symbol
console.log(RED === RED2, RED.description);      // Expected: false red

// Use case 2: Hidden (non-enumerable-ish) property
const id = Symbol('id');                         // private-style key
const user = { name: 'Ria', [id]: 101 };         // computed symbol key
console.log(Object.keys(user));                  // Expected: [ 'name' ]
console.log(JSON.stringify(user));               // Expected: {"name":"Ria"}
console.log(user[id]);                           // Expected: 101

// Use case 3: Symbol.iterator makes an object iterable
const range = {
  from: 1, to: 3,                                // bounds
  [Symbol.iterator]() {                          // iterator factory
    let cur = this.from, end = this.to;          // state
    return { next: () => cur <= end ? { value: cur++, done: false } : { value: undefined, done: true } };
  },
};
console.log([...range]);                         // Expected: [ 1, 2, 3 ]

// ============================================
// TEST CASES
// ============================================

console.log(Symbol.for('app') === Symbol.for('app')); // Expected: true
console.log(Object.getOwnPropertySymbols(user).length); // Expected: 1
console.log(typeof Symbol());                    // Expected: symbol
console.log(String(RED));                        // Expected: Symbol(red)
```

Every `Symbol()` call returns a new unique value, and symbol keys are skipped by `Object.keys`, `for...in` and `JSON.stringify`. `Symbol.for` uses a global registry for shared symbols.
हिंदी: Symbol keys `Object.keys` और JSON में नहीं दिखतीं, पर `getOwnPropertySymbols` से मिल जाती हैं।

## [Q249. WeakMap — 3 Use Cases](../../js-practice/09-es6-features/249-weakmap-3-use-cases.md)

**Q.**

Show 3 use cases of `WeakMap`: private data, object-keyed cache, and attaching metadata without memory leaks.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Private data per instance
// Step 2: Cache keyed by object
// Step 3: Metadata for objects you don't own

// Use case 1: Private instance data
const priv = new WeakMap();                      // instance -> private data
class Account {
  constructor(balance) { priv.set(this, { balance }); } // store hidden
  get balance() { return priv.get(this).balance; }      // read hidden
}
const acc = new Account(500);                    // create instance
console.log(acc.balance, acc.hasOwnProperty('balance')); // Expected: 500 false

// Use case 2: Cache computed result per object
const cache = new WeakMap();                     // obj -> result
function heavy(obj) {
  if (cache.has(obj)) return 'cached:' + cache.get(obj); // hit
  const r = Object.keys(obj).length;             // pretend expensive work
  cache.set(obj, r);                             // store
  return 'computed:' + r;                        // miss
}
const data = { a: 1, b: 2 };                     // key object
console.log(heavy(data));                        // Expected: computed:2
console.log(heavy(data));                        // Expected: cached:2

// Use case 3: Metadata on foreign objects (e.g. DOM nodes), no leak
const clicks = new WeakMap();                    // node -> click count
const node = {};                                 // stand-in for a DOM node
clicks.set(node, (clicks.get(node) || 0) + 1);   // track
console.log(clicks.get(node));                   // Expected: 1

// ============================================
// TEST CASES
// ============================================

try { new WeakMap().set('str', 1); } catch (e) { console.log(e.constructor.name); } // Expected: TypeError
console.log(typeof new WeakMap().size);          // Expected: undefined
console.log(new WeakMap().has({}));              // Expected: false
```

Entries disappear automatically when the key object is unreachable, so the cache never grows forever. Because of that, WeakMap has no `size`, no iteration and no `clear`.
हिंदी: GC कभी भी key हटा सकता है, इसीलिए WeakMap को iterate या size नहीं कर सकते।

## [Q250. WeakRef Example](../../js-practice/09-es6-features/250-weakref-example.md)

**Q.**

Use `WeakRef` to build a cache that does not keep objects alive, and use `FinalizationRegistry` to be notified on cleanup.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Wrap an object in a WeakRef
// Step 2: Build a cache storing WeakRefs
// Step 3: Register a cleanup callback

// Step 1: create a weak reference
let big = { name: 'huge-data' };                 // strongly held object
const ref = new WeakRef(big);                    // weak pointer to it
console.log(ref.deref().name);                   // Expected: huge-data

// Step 2: cache that doesn't prevent GC
class WeakCache {
  #map = new Map();                              // key -> WeakRef
  set(key, obj) { this.#map.set(key, new WeakRef(obj)); } // store weakly
  get(key) {
    const obj = this.#map.get(key)?.deref();     // may be undefined if collected
    if (!obj) this.#map.delete(key);             // clean dead entry
    return obj;                                  // object or undefined
  }
}
const wc = new WeakCache();                      // create cache
wc.set('a', big);                                // cache big
console.log(wc.get('a') === big);                // Expected: true

// Step 3: get notified after GC (timing NOT guaranteed)
const registry = new FinalizationRegistry(label => {
  console.log('cleaned', label);                 // may run later, or never
});
registry.register(big, 'big-object');            // watch the object

// ============================================
// TEST CASES
// ============================================

console.log(ref instanceof WeakRef);             // Expected: true
console.log(typeof ref.deref);                   // Expected: function
console.log(wc.get('missing'));                  // Expected: undefined
try { new WeakRef(1); } catch (e) { console.log(e.constructor.name); } // Expected: TypeError
```

While `big` is still referenced, `deref()` returns it. Once all strong references vanish, the engine may free it and `deref()` returns `undefined`. GC timing is unpredictable, so never rely on it.
हिंदी: GC कब चलेगा यह तय नहीं, इसलिए हमेशा `deref()` का result check करो।

## [Q251. Proxy — 3 Examples](../../js-practice/09-es6-features/251-proxy-3-examples.md)

**Q.**

Show 3 `Proxy` examples: validation on set, default values on get, and read-only/logging protection.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Validation with set trap
// Step 2: Default values with get trap
// Step 3: Read-only object

// Example 1: Validation
const person = new Proxy({}, {
  set(target, prop, value) {
    if (prop === 'age' && typeof value !== 'number') {
      throw new TypeError('age must be a number'); // reject bad data
    }
    target[prop] = value;                        // store valid data
    return true;                                 // must return true in strict mode
  },
});
person.age = 30;                                 // valid assignment
console.log(person.age);                         // Expected: 30
try { person.age = 'x'; } catch (e) { console.log(e.message); } // Expected: age must be a number

// Example 2: Default value for missing keys
const withDefault = new Proxy({ a: 1 }, {
  get: (t, p) => (p in t ? t[p] : 'N/A'),        // fallback when key missing
});
console.log(withDefault.a, withDefault.zzz);     // Expected: 1 N/A

// Example 3: Read-only + logging
const frozen = new Proxy({ x: 1 }, {
  get(t, p) { console.log('read', p); return t[p]; },   // log reads
  set() { console.log('blocked'); return true; },       // ignore writes silently
});
frozen.x;                                        // Expected: read x
frozen.x = 5;                                    // Expected: blocked
console.log(frozen.x);                           // Expected: read x \n 1

// ============================================
// TEST CASES
// ============================================

const p = new Proxy({}, { has: (t, k) => k.startsWith('_') }); // hide-all-but-underscore
console.log('_a' in p, 'b' in p);                // Expected: true false
const del = new Proxy({ k: 1 }, { deleteProperty: () => false }); // block delete
console.log(delete del.k);                       // Expected: false
```

Every operation on the proxy goes to the handler first; the trap can change, block or log it, then optionally forward to the target. Reflect is the clean way to forward.
हिंदी: Trap में तय होता है कि operation target तक जाए, बदले या रुक जाए।

## [Q252. Reflect — 3 Examples](../../js-practice/09-es6-features/252-reflect-3-examples.md)

**Q.**

Show 3 `Reflect` examples: functional alternatives to operators, `Reflect.ownKeys`/`defineProperty` return values, and forwarding inside a Proxy with the receiver.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Operators as functions
// Step 2: Safe property definition + all keys
// Step 3: Forward correctly in Proxy with receiver

// Example 1: operators as functions
const o = { a: 1 };                              // sample object
console.log(Reflect.has(o, 'a'));                // Expected: true  (same as 'a' in o)
console.log(Reflect.get(o, 'a'));                // Expected: 1     (same as o.a)
console.log(Reflect.set(o, 'b', 2), o.b);        // Expected: true 2
console.log(Reflect.deleteProperty(o, 'a'));     // Expected: true  (same as delete o.a)

// Example 2: boolean results + ownKeys (includes symbols & non-enumerable)
const sym = Symbol('s');                         // symbol key
const t = { x: 1, [sym]: 2 };                    // object with both
Object.defineProperty(t, 'hidden', { value: 3, enumerable: false }); // non-enumerable
console.log(Reflect.ownKeys(t));                 // Expected: [ 'x', 'hidden', Symbol(s) ]
const frozen = Object.freeze({});                // frozen object
console.log(Reflect.defineProperty(frozen, 'k', { value: 1 })); // Expected: false (no throw)

// Example 3: Proxy + Reflect with receiver (getters keep correct this)
const base = { _n: 5, get double() { return this._n * 2; } }; // getter uses this
const proxy = new Proxy(base, {
  get(target, prop, receiver) {
    return Reflect.get(target, prop, receiver);  // receiver = proxy, so this = proxy
  },
});
console.log(proxy.double);                       // Expected: 10

// ============================================
// TEST CASES
// ============================================

console.log(Reflect.getPrototypeOf([]) === Array.prototype); // Expected: true
console.log(Reflect.apply(Math.max, null, [1, 5, 3]));       // Expected: 5
class P { constructor(v) { this.v = v; } }       // simple class
console.log(Reflect.construct(P, [7]).v);        // Expected: 7
```

Reflect methods map 1:1 to Proxy traps, so inside a trap you can call the default behaviour with the same arguments. Many return `true/false` instead of throwing, making error handling simpler.
हिंदी: हर Proxy trap का एक Reflect method होता है, इसलिए default behaviour आसानी से forward होता है।

## [Q253. Generator — 5 Examples](../../js-practice/09-es6-features/253-generator-5-examples.md)

**Q.**

Show 5 generator examples: basic yield, infinite ID generator, `take` helper, delegation with `yield*`, and two-way communication via `next(value)`.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Basic yield and next()
// Step 2: Infinite sequence + take helper
// Step 3: yield* delegation and two-way next(value)

// Example 1: basic
function* basic() { yield 1; yield 2; return 3; } // yields then returns
const g = basic();                               // create iterator (nothing runs yet)
console.log(g.next(), g.next(), g.next(), g.next());
// Expected: { value: 1, done: false } { value: 2, done: false } { value: 3, done: true } { value: undefined, done: true }

// Example 2: infinite ID generator (lazy)
function* ids() { let i = 1; while (true) yield i++; } // never ends, but lazy
const gen = ids();                               // iterator
console.log(gen.next().value, gen.next().value); // Expected: 1 2

// Example 3: take(n) helper for infinite generators
function* take(it, n) {
  let c = 0;                                     // counter
  for (const v of it) { if (c++ >= n) return; yield v; } // stop after n
}
console.log([...take(ids(), 3)]);                // Expected: [ 1, 2, 3 ]

// Example 4: yield* delegates to another iterable
function* inner() { yield 'a'; yield 'b'; }      // inner generator
function* outer() { yield 0; yield* inner(); yield 'z'; } // delegate
console.log([...outer()]);                       // Expected: [ 0, 'a', 'b', 'z' ]

// Example 5: two-way communication
function* chat() {
  const name = yield 'Name?';                    // receives value from next(arg)
  const lang = yield `Hi ${name}, language?`;    // receives second value
  return `${name} likes ${lang}`;                // final result
}
const c = chat();                                // iterator
console.log(c.next().value);                     // Expected: Name?
console.log(c.next('Ria').value);                // Expected: Hi Ria, language?
console.log(c.next('JS').value);                 // Expected: Ria likes JS

// ============================================
// TEST CASES
// ============================================

console.log(typeof basic().next);                // Expected: function
console.log([...basic()]);                       // Expected: [ 1, 2 ]  (return value skipped)
const early = basic();                           // new iterator
early.next(); console.log(early.return(9));      // Expected: { value: 9, done: true }
```

Calling a generator returns an iterator without running the body; each `next()` runs until the next `yield`. State (local variables) is kept between pauses.
हिंदी: Generator की state हर pause पर सुरक्षित रहती है, इसलिए infinite sequence भी बन जाती है।

## [Q254. Async Generator](../../js-practice/09-es6-features/254-async-generator.md)

**Q.**

Write an async generator that simulates paginated API fetching and consume it with `for await...of`. Also make an async iterable object.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Fake async page fetcher
// Step 2: Async generator that yields one page at a time
// Step 3: Consume with for await...of (with early break)

const sleep = ms => new Promise(r => setTimeout(r, ms)); // delay helper

// Step 1: simulate API returning 3 items per page
async function fetchPage(page) {
  await sleep(10);                               // pretend network latency
  return page <= 3 ? [`item${page}a`, `item${page}b`] : []; // empty page = end
}

// Step 2: async generator
async function* pages() {
  let page = 1;                                  // start page
  while (true) {
    const items = await fetchPage(page++);       // wait for next page
    if (items.length === 0) return;              // finished
    yield items;                                 // hand page to consumer
  }
}

// Step 3: consume
(async () => {
  for await (const items of pages()) {           // awaits each page
    console.log(items);                          // Expected: [ 'item1a', 'item1b' ] then page 2, then page 3
  }

  // Early break stops fetching more pages
  for await (const items of pages()) {
    console.log('first only:', items.length);    // Expected: first only: 2
    break;                                       // generator is closed
  }

  // ============================================
  // TEST CASES
  // ============================================

  const all = [];                                // collect everything
  for await (const items of pages()) all.push(...items); // flatten
  console.log(all.length);                       // Expected: 6

  const custom = {                               // async iterable object
    async *[Symbol.asyncIterator]() { yield 'x'; yield 'y'; },
  };
  for await (const v of custom) console.log(v);  // Expected: x then y
  console.log(typeof pages()[Symbol.asyncIterator]); // Expected: function
})();
```

Each `yield` inside an async generator returns a promise-wrapped result, and `for await` waits for it before the next loop iteration. Pages load only when the consumer asks, and `break` stops further fetching.
हिंदी: Consumer जब मांगता है तभी अगला page आता है, और `break` करने पर fetching रुक जाती है।

## [Q255. Optional Chaining Tricks](../../js-practice/09-es6-features/255-optional-chaining-tricks.md)

**Q.**

Show optional chaining (`?.`) tricks: property, bracket, method call, short-circuiting, and combining with `??`.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Safe property access
// Step 2: Safe method / bracket access
// Step 3: Short circuit + defaults

const user = { profile: { name: 'Ria', tags: ['a'] }, greet() { return 'hi'; } }; // sample

// Trick 1: nested property
console.log(user?.profile?.name);                // Expected: Ria
console.log(user?.address?.city);                // Expected: undefined

// Trick 2: bracket access (dynamic keys, arrays)
const key = 'profile';                           // dynamic key
console.log(user?.[key]?.tags?.[0]);             // Expected: a

// Trick 3: optional method call
console.log(user.greet?.());                     // Expected: hi
console.log(user.missing?.());                   // Expected: undefined

// Trick 4: short-circuits the whole chain (args not evaluated)
let n = 0;                                       // counter
const nothing = null;                            // null object
nothing?.method(n++);                            // chain stops, n++ never runs
console.log(n);                                  // Expected: 0

// Trick 5: combine with ?? for defaults
console.log(user?.address?.city ?? 'Unknown');   // Expected: Unknown

// ============================================
// TEST CASES
// ============================================

console.log(null?.x, undefined?.x);              // Expected: undefined undefined
console.log(0?.toFixed(1), ''?.length);          // Expected: 0.0 0   (0 and '' are NOT nullish)
const o = { a: null };                           // property is null
console.log(o.a?.b.c.d);                         // Expected: undefined (whole chain skipped)
console.log(delete nothing?.x);                  // Expected: true
```

When the value before `?.` is nullish, evaluation of the rest of the chain is skipped and the result is `undefined`. Falsy values like `0`, `''`, `false` still continue normally.
हिंदी: सिर्फ null और undefined पर chain रुकती है, 0 या '' पर नहीं।

## [Q256. Nullish Coalescing Tricks](../../js-practice/09-es6-features/256-nullish-coalescing-tricks.md)

**Q.**

Show `??` tricks: difference from `||`, keeping `0`/`''`/`false`, chaining, mixing with `||`/`&&`, and use with `?.`.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Compare ?? with ||
// Step 2: Chain defaults
// Step 3: Parenthesize when mixing with ||, &&

// Trick 1: ?? keeps valid falsy values
const count = 0;                                 // valid value
console.log(count || 10, count ?? 10);           // Expected: 10 0

// Trick 2: empty string and false
console.log('' || 'def', '' ?? 'def');           // Expected: def (second value is an empty string)
console.log(false || true, false ?? true);       // Expected: true false

// Trick 3: null/undefined trigger the default
console.log(null ?? 'x', undefined ?? 'y');      // Expected: x y

// Trick 4: chain multiple fallbacks
const cfg = { port: undefined, host: null };     // missing config
console.log(cfg.port ?? cfg.host ?? 3000);       // Expected: 3000

// Trick 5: mixing needs parentheses
// const bad = null || undefined ?? 'z';          // SyntaxError
console.log((null || undefined) ?? 'z');         // Expected: z

// Trick 6: with optional chaining
const settings = { theme: { size: 0 } };         // size is 0
console.log(settings?.theme?.size ?? 16);        // Expected: 0

// ============================================
// TEST CASES
// ============================================

console.log(NaN ?? 'n');                         // Expected: NaN
console.log(0 ?? null ?? 5);                     // Expected: 0
const fn = (v = 'default') => v;                 // default param only for undefined
console.log(fn(null), fn(undefined));            // Expected: null default
console.log(null ?? undefined);                  // Expected: undefined
```

`??` checks strictly for nullish (`null`/`undefined`) instead of truthiness. That avoids bugs where legit `0`, `''` or `false` get replaced by a default.
हिंदी: `??` truthiness नहीं देखता, इसलिए 0 और false जैसी valid values safe रहती हैं।

## [Q257. Logical Assignment](../../js-practice/09-es6-features/257-logical-assignment.md)

**Q.**

Explain and demonstrate `||=`, `&&=` and `??=` with outputs, including short-circuit behaviour.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: ||= assigns when current value is falsy
// Step 2: &&= assigns when current value is truthy
// Step 3: ??= assigns when current value is null/undefined

// ||= (falsy -> assign)
let a = 0;                                       // falsy
a ||= 5;                                         // same as a || (a = 5)
console.log(a);                                  // Expected: 5

// &&= (truthy -> assign)
let b = 'user';                                  // truthy
b &&= b.toUpperCase();                           // update only if exists
console.log(b);                                  // Expected: USER

let c = null;                                    // falsy
c &&= c.toUpperCase();                           // skipped (no TypeError)
console.log(c);                                  // Expected: null

// ??= (nullish -> assign)
let d = 0;                                       // valid value
d ??= 100;                                       // not nullish -> kept
console.log(d);                                  // Expected: 0

const opts = { retries: undefined };             // missing option
opts.retries ??= 3;                              // set default
console.log(opts);                               // Expected: { retries: 3 }

// ============================================
// TEST CASES
// ============================================

let calls = 0;                                   // side-effect counter
const val = 'set';                               // already truthy
let t = val;                                     // target
t ||= (calls++, 'x');                            // right side NOT evaluated
console.log(t, calls);                           // Expected: set 0

const cfg = { name: '' };                        // empty string
cfg.name ||= 'Anon';                             // '' is falsy -> assigned
cfg.title ??= 'Mr';                              // missing -> assigned
console.log(cfg);                                // Expected: { name: 'Anon', title: 'Mr' }
```

These operators short-circuit: `x ||= y` behaves like `x || (x = y)`, so the right side (and any setter) runs only when needed. That avoids pointless writes.
हिंदी: Right side तभी चलता है जब असल में assignment की ज़रूरत हो।

## [Q258. Object.fromEntries](../../js-practice/09-es6-features/258-object-fromentries.md)

**Q.**

Use `Object.fromEntries` with `Object.entries` to transform, filter and rebuild objects; also convert Map and URLSearchParams.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: object -> entries (array of pairs)
// Step 2: map/filter the pairs
// Step 3: fromEntries -> object

const prices = { apple: 10, banana: 5, cherry: 20 }; // sample data

// 1. Basic: pairs to object
console.log(Object.fromEntries([['a', 1], ['b', 2]])); // Expected: { a: 1, b: 2 }

// 2. Transform values (double)
const doubled = Object.fromEntries(
  Object.entries(prices).map(([k, v]) => [k, v * 2]) // change each value
);
console.log(doubled);                            // Expected: { apple: 20, banana: 10, cherry: 40 }

// 3. Filter keys by value
const expensive = Object.fromEntries(
  Object.entries(prices).filter(([, v]) => v > 8) // keep price > 8
);
console.log(expensive);                          // Expected: { apple: 10, cherry: 20 }

// 4. Transform keys (uppercase)
const upper = Object.fromEntries(
  Object.entries(prices).map(([k, v]) => [k.toUpperCase(), v]) // rename keys
);
console.log(upper);                              // Expected: { APPLE: 10, BANANA: 5, CHERRY: 20 }

// 5. Map -> object
console.log(Object.fromEntries(new Map([['x', 1]]))); // Expected: { x: 1 }

// 6. Query string -> object
console.log(Object.fromEntries(new URLSearchParams('q=js&page=2'))); // Expected: { q: 'js', page: '2' }

// ============================================
// TEST CASES
// ============================================

console.log(Object.fromEntries([]));             // Expected: {}
console.log(Object.fromEntries([['k', 1], ['k', 2]])); // Expected: { k: 2 }  (later wins)
console.log(Object.fromEntries(Object.entries({ a: 1 })));  // Expected: { a: 1 }
console.log(Object.fromEntries('ab'.split('').map((c, i) => [c, i]))); // Expected: { a: 0, b: 1 }
```

`entries` turns an object into an array so you can use `map/filter/reduce`, then `fromEntries` turns it back. Duplicate keys overwrite earlier ones.
हिंदी: Object को array बनाओ, map/filter करो, फिर `fromEntries` से वापस object बना लो।

## [Q259. Array.at() Method](../../js-practice/09-es6-features/259-array-at-method.md)

**Q.**

Use `.at()` to read items from the end of arrays and strings, and compare it to bracket access.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Positive index works like []
// Step 2: Negative index counts from the end
// Step 3: Works on strings and typed arrays too

const arr = [10, 20, 30, 40];                    // sample array

console.log(arr.at(0));                          // Expected: 10
console.log(arr.at(-1));                         // Expected: 40  (last)
console.log(arr.at(-2));                         // Expected: 30  (second last)

// Old way to get last element
console.log(arr[arr.length - 1]);                // Expected: 40

// Out of range -> undefined (no error)
console.log(arr.at(10), arr.at(-10));            // Expected: undefined undefined

// Works on strings
console.log('hello'.at(-1));                     // Expected: o

// Works on typed arrays
console.log(new Uint8Array([1, 2, 3]).at(-1));   // Expected: 3

// ============================================
// TEST CASES
// ============================================

console.log([].at(-1));                          // Expected: undefined
console.log(arr.at());                           // Expected: 10   (index defaults to 0)
console.log(arr.at(1.9));                        // Expected: 20   (truncated)
console.log(arr.at('-1'));                       // Expected: 40   (string coerced)
console.log(arr[-1]);                            // Expected: undefined (bracket has no negatives)
```

`at(n)` converts n to an integer; if negative, it uses `length + n`. Bracket access treats `-1` as a plain property name, which does not exist.
हिंदी: Negative index पर `at()` खुद `length + n` निकाल लेता है, bracket नहीं करता।

## [Q260. structuredClone](../../js-practice/09-es6-features/260-structuredclone.md)

**Q.**

Use `structuredClone` to deep copy objects (Date, Map, Set, circular refs) and show what it cannot clone compared to `JSON.parse(JSON.stringify())`.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Deep copy nested data
// Step 2: Clone special types (Date, Map, Set)
// Step 3: Handle circular refs; know the limits

// 1. Deep copy: nested change does not affect original
const orig = { a: 1, nested: { b: 2 } };         // original
const copy = structuredClone(orig);              // deep clone
copy.nested.b = 99;                              // modify the copy
console.log(orig.nested.b, copy.nested.b);       // Expected: 2 99

// 2. Special types preserved
const rich = { when: new Date(0), tags: new Set([1]), m: new Map([['k', 1]]) }; // rich data
const rc = structuredClone(rich);                // clone
console.log(rc.when instanceof Date, rc.tags.has(1), rc.m.get('k')); // Expected: true true 1

// 3. Circular reference works
const loop = { name: 'loop' };                   // object
loop.self = loop;                                // points to itself
const lc = structuredClone(loop);                // JSON would throw here
console.log(lc.self === lc, lc !== loop);        // Expected: true true

// 4. Functions cannot be cloned
try { structuredClone({ fn() {} }); } catch (e) { console.log(e.name); } // Expected: DataCloneError

// ============================================
// TEST CASES
// ============================================

const j = JSON.parse(JSON.stringify({ d: new Date(0), u: undefined })); // JSON round trip
console.log(typeof j.d, 'u' in j);               // Expected: string false
console.log(structuredClone([1, [2]])[1]);       // Expected: [ 2 ]
class A { constructor() { this.x = 1; } get hi() { return 'hi'; } } // class with getter
console.log(structuredClone(new A()) instanceof A); // Expected: false (prototype lost)
console.log(structuredClone(NaN), structuredClone(undefined)); // Expected: NaN undefined
```

It uses the structured clone algorithm: it walks the value graph, tracks visited objects (so cycles work) and copies supported types. Functions, DOM nodes and class prototypes are not preserved.
हिंदी: Functions clone नहीं होते और class का prototype खो जाता है, बाकी सब deep copy होता है।
