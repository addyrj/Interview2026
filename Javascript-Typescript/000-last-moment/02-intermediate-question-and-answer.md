# Intermediate Q&A

## Interview follow-ups

**Q. What is the difference between a private field and a module-scoped helper?**

**A.** A class private field such as #count is enforced by the language and belongs to an instance unless declared static. A module-scoped helper is private to its module by default. Keep ordinary underscores as a convention only.

**Q. How do you copy property descriptors rather than just values?**

**A.** Use Object.getOwnPropertyDescriptors to capture descriptor flags, getters and setters, and Object.defineProperties to apply them. Object.assign instead reads enumerable own values and writes them to the target. Copying descriptors is still shallow.

## Important scenario Q&A

**Q. A callback retains a large object after its page closes. How do you find the reference?**

**A.** Inspect retaining paths in a heap snapshot and trace listeners, timers or caches that captured it. Dispose the owning registration and verify retained memory drops.

## [35. Modules — import/export, ES Modules vs CommonJS](../02-intermediate/35-modules.md)

**Q1. What is the difference between ES Modules and CommonJS?**

**A.** ES Modules** (ESM): `import`/`export`, static (analyzed at build time, enables tree shaking), asynchronous loading, live bindings, works in browser natively. **CommonJS** (CJS): `require`/`module.exports`, dynamic (can require conditionally), synchronous, returns copies, Node.js default. Modern code should use ESM. CJS is still common in older Node.js projects and packages.

**Q2. What is a barrel file and what are its tradeoffs?**

**A.** A barrel file (usually `index.js`) re-exports from multiple files in one module — `export { Button } from "./Button"`. Benefits: clean imports (`from "../components"` instead of long paths), single entry point. Tradeoffs: can hurt tree shaking (bundler may not optimize well), can create circular dependencies, larger initial bundle if not careful. Balance: use for public APIs, not everywhere.

**Q3. What is dynamic import and when would you use it?**

**A.** `import("./module.js")` returns a Promise — loads the module lazily at runtime. Use for: (1) Code splitting in large apps — don't load all code upfront. (2) Conditional imports — only load heavy lib if user needs it. (3) Next.js `dynamic()` for lazy-loading React components. (4) Polyfills — only load for old browsers. It's async, so use with `await` or `.then()`.

**Q4. What is tree shaking?**

**A.** Tree shaking is a bundler optimization that removes unused code (dead code elimination). It only works with **static named exports** — the bundler statically analyzes which exports are imported. If you import `{ add }` from a library with 50 functions, only `add` ends up in the bundle. Default exports and dynamic requires prevent tree shaking since bundlers can't determine usage at build time.

**Q5. What are live bindings in ES Modules?**

**A.** ES Module imports are **live bindings** — not copies. If the exporting module changes a variable, the importing module sees the updated value. This enables patterns like: module state (`let count = 0; export { count }`) and re-exports that stay in sync. CommonJS `require` returns copies — changes to the original don't propagate. This is why ESM is preferred for stateful shared modules.

**Q. Tricky interview question**

```javascript
// counter.js:
let count = 0;
export function increment() { count++; }
export function getCount() { return count; }

// main.js:
import { increment, getCount } from "./counter.js";
import { increment as inc } from "./counter.js"; // same module

increment();
inc();
console.log(getCount()); // ?
```

**A.** `2`  
**Why:** ES modules are **live bindings** — both `increment` and `inc` point to the same module instance. Both increments affect the same `count`.

## [36. Scope Chain](../02-intermediate/36-scope-chain.md)

**Q. What is the main interview takeaway from Scope Chain?**

**A.** Identifier lookup follows lexical parents until it finds a binding; a caller's local scope is outside that chain.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const x = 1; function read() { return x; } function caller() { const x = 2; return read(); } console.log(caller()); // 1
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [37. Hoisting (var, let, const, function)](../02-intermediate/37-hoisting-var-let-const-function.md)

**Q. What is the main interview takeaway from Hoisting (var, let, const, function)?**

**A.** Function declarations are available before their textual position. A var binding starts as undefined, while let and const begin uninitialized.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
console.log(value, ready()); var value = 2; function ready() { return 1; } // undefined 1
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [38. Temporal Dead Zone (TDZ)](../02-intermediate/38-temporal-dead-zone-tdz.md)

**Q. What is the main interview takeaway from Temporal Dead Zone (TDZ)?**

**A.** The temporal dead zone lasts from scope entry until a lexical declaration initializes its binding. Even typeof throws when applied to that binding.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
{ try { console.log(typeof value); } catch (error) { console.log(error.name); } let value = 2; } // ReferenceError
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [39. Closures — Complete Guide](../02-intermediate/39-closures-complete-guide.md)

**Q. What is the main interview takeaway from Closures — Complete Guide?**

**A.** A closure retains access to lexical bindings after the function that created it returns. Separate factory calls create separate state.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
function counter() { let count = 0; return () => ++count; } const a = counter(), b = counter(); console.log(a(), a(), b()); // 1 2 1
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [40. Closure — Real World Use Cases](../02-intermediate/40-closure-real-world-use-cases.md)

**Q. What is the main interview takeaway from Closure — Real World Use Cases?**

**A.** Closures let a callback retain configuration or private state. An attached callback can also retain large objects for as long as it stays registered.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const makeFormatter = prefix => value => prefix + value; console.log(makeFormatter("ID-")(7)); // ID-7
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [41. IIFE (Immediately Invoked Function Expression)](../02-intermediate/41-iife-immediately-invoked-function-expression.md)

**Q. What is the main interview takeaway from IIFE (Immediately Invoked Function Expression)?**

**A.** An immediately invoked function expression runs once at its definition site and can isolate setup bindings.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const value = (() => { const base = 2; return base ** 3; })(); console.log(value); // 8
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [42. this Keyword — Complete Guide](../02-intermediate/42-this-keyword-complete-guide.md)

**Q. What is the main interview takeaway from this Keyword — Complete Guide?**

**A.** For an ordinary function, the call form determines its receiver. Detaching a method drops its original object receiver.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
"use strict"; const obj = { read() { return this; } }; const read = obj.read; console.log(obj.read() === obj, read()); // true undefined
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [43. this in Arrow vs Regular Function](../02-intermediate/43-this-in-arrow-vs-regular-function.md)

**Q. What is the main interview takeaway from this in Arrow vs Regular Function?**

**A.** An arrow function has lexical this. An ordinary nested function uses the receiver supplied by its own call.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const obj = { value: 3, make() { return () => this.value; } }; console.log(obj.make().call({ value: 9 })); // 3
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [44. call, apply, bind](../02-intermediate/44-call-apply-bind.md)

**Q. What is the main interview takeaway from call, apply, bind?**

**A.** call and apply invoke immediately. bind produces a new function with an assigned receiver and optional leading arguments.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
function sum(a, b) { return this.base + a + b; } const obj = { base: 1 }; console.log(sum.call(obj, 2, 3), sum.apply(obj, [2, 3]), sum.bind(obj, 2)(3)); // 6 6 6
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [45. Prototype + Prototype Chain](../02-intermediate/45-prototype-prototype-chain.md)

**Q. What is the main interview takeaway from Prototype + Prototype Chain?**

**A.** Property lookup walks an object's prototype chain when the object has no matching own property.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const child = Object.create({ kind: "base" }); console.log(child.kind, Object.hasOwn(child, "kind")); // base false
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [46. Prototypal Inheritance](../02-intermediate/46-prototypal-inheritance.md)

**Q. What is the main interview takeaway from Prototypal Inheritance?**

**A.** Objects can delegate behavior to a prototype and shadow inherited data with their own properties.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const base = { name: "base", read() { return this.name; } }; const child = Object.create(base); child.name = "child"; console.log(child.read()); // child
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [47. Class Syntax (ES6)](../02-intermediate/47-class-syntax-es6.md)

**Q. What is the main interview takeaway from Class Syntax (ES6)?**

**A.** Classes describe construction and prototype methods. A method declared in the class body is shared by instances.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
class Box { constructor(value) { this.value = value; } read() { return this.value; } } console.log(new Box(5).read(), new Box(1).read === new Box(2).read); // 5 true
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [48. Constructor Function](../02-intermediate/48-constructor-function.md)

**Q. What is the main interview takeaway from Constructor Function?**

**A.** A constructor function initializes the receiver created by new. Use its prototype for methods shared among instances.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
function Box(value) { this.value = value; } Box.prototype.read = function () { return this.value; }; console.log(new Box(5).read()); // 5
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [49. new Keyword — How it Works](../02-intermediate/49-new-keyword-how-it-works.md)

**Q. What is the main interview takeaway from new Keyword — How it Works?**

**A.** new creates a receiver, sets its prototype, invokes the constructor, and uses an explicitly returned object if provided.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
function Box() { this.value = 1; return { value: 2 }; } console.log(new Box().value); // 2
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [50. Inheritance with Classes (extends, super)](../02-intermediate/50-inheritance-with-classes-extends-super.md)

**Q. What is the main interview takeaway from Inheritance with Classes (extends, super)?**

**A.** A derived constructor calls super before using this. super.method invokes the parent method with the current receiver.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
class Base { read() { return 2; } } class Derived extends Base { read() { return super.read() + 1; } } console.log(new Derived().read()); // 3
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [51. Static Methods + Properties](../02-intermediate/51-static-methods-properties.md)

**Q. What is the main interview takeaway from Static Methods + Properties?**

**A.** Static members belong to the class constructor. A factory for parsing input often fits as a static method.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
class Box { static from(text) { return new Box(Number(text)); } constructor(value) { this.value = value; } } console.log(Box.from("8").value); // 8
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [52. Getters + Setters](../02-intermediate/52-getters-setters.md)

**Q. What is the main interview takeaway from Getters + Setters?**

**A.** Accessors run code on property read or assignment. Keep a different backing key to avoid recursive access.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const item = { raw: 0, get amount() { return this.raw; }, set amount(x) { this.raw = Math.max(0, x); } }; item.amount = -2; console.log(item.amount); // 0
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [53. Symbols](../02-intermediate/53-symbols.md)

**Q. What is the main interview takeaway from Symbols?**

**A.** Symbol creates unique keys, and its description is for debugging. Symbols can still be discovered through reflection.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const key = Symbol("id"); const item = { [key]: 5 }; console.log(Symbol("id") === key, Object.getOwnPropertySymbols(item).length); // false 1
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [54. Iterators + Iterables](../02-intermediate/54-iterators-iterables.md)

**Q. What is the main interview takeaway from Iterators + Iterables?**

**A.** An iterable supplies an iterator through Symbol.iterator. Iterator next results contain a value and done state.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const values = [4, 5][Symbol.iterator](); console.log(values.next().value, values.next().value, values.next().done); // 4 5 true
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [55. Generators (function*)](../02-intermediate/55-generators-function.md)

**Q. What is the main interview takeaway from Generators (function*)?**

**A.** A generator executes up to each yield, preserving its suspended state until iteration continues.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
function* steps() { yield 1; yield 2; } console.log([...steps()].join(",")); // 1,2
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [56. Map + Set](../02-intermediate/56-map-set.md)

**Q. What is the main interview takeaway from Map + Set?**

**A.** Map uses keys of any type, and Set stores unique values. Objects compare by identity as keys.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const key = {}; const map = new Map([[key, 1]]); console.log(map.get({}), new Set([1, 1, 2]).size); // undefined 2
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [57. WeakMap + WeakSet](../02-intermediate/57-weakmap-weakset.md)

**Q. What is the main interview takeaway from WeakMap + WeakSet?**

**A.** Weak collections are suitable for metadata that should follow an object's lifetime. Their entries cannot be enumerated.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const item = {}; const info = new WeakMap([[item, "seen"]]); console.log(info.get(item)); // seen
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [58. Optional Chaining (?.)](../02-intermediate/58-optional-chaining.md)

**Q. What is the main interview takeaway from Optional Chaining (?.)?**

**A.** Optional chaining short-circuits at a nullish receiver. It leaves false, zero, and empty strings intact.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const item = { quantity: 0 }; console.log(item?.quantity, item.missing?.length); // 0 undefined
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [59. Nullish Coalescing (??)](../02-intermediate/59-nullish-coalescing.md)

**Q. What is the main interview takeaway from Nullish Coalescing (??)?**

**A.** Nullish coalescing applies a default only for null or undefined.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
console.log(0 ?? 7, null ?? 7, false ?? true); // 0 7 false
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [60. Logical Assignment Operators (&&=, ||=, ??=)](../02-intermediate/60-logical-assignment-operators.md)

**Q. What is the main interview takeaway from Logical Assignment Operators (&&=, ||=, ??=)?**

**A.** Logical assignment conditionally evaluates and assigns the right side, evaluating the assignment target only once.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
let a = 0, b = null, c = 2; a ||= 5; b ??= 6; c &&= 7; console.log(a, b, c); // 5 6 7
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [61. Short Circuit Evaluation](../02-intermediate/61-short-circuit-evaluation.md)

**Q. What is the main interview takeaway from Short Circuit Evaluation?**

**A.** Logical operators return selected operands. Short-circuiting can skip an expression with side effects.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
let calls = 0; const run = () => ++calls; console.log(false && run(), "ok" || run(), calls); // false ok 0
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [62. Garbage Collection](../02-intermediate/62-garbage-collection.md)

**Q. What is the main interview takeaway from Garbage Collection?**

**A.** Garbage collection concerns reachability. An unreachable cycle can be collected, and collection timing is implementation-dependent.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
let a = {}; a.self = a; a = null; console.log(a); // null; collection is deliberately unobserved
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [63. Memory Leaks — How to Avoid](../02-intermediate/63-memory-leaks-how-to-avoid.md)

**Q. What is the main interview takeaway from Memory Leaks — How to Avoid?**

**A.** Leaks often come from long-lived references in listeners, timers, and caches. Pair setup with cleanup and compare retained objects across repeated operations.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const target = new EventTarget(); let calls = 0; const run = () => calls++; target.addEventListener("ping", run); target.removeEventListener("ping", run); target.dispatchEvent(new Event("ping")); console.log(calls); // 0
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [64. Memoization](../02-intermediate/64-memoization.md)

**Q. What is the main interview takeaway from Memoization?**

**A.** Memoization reuses a result for an equivalent input. Choose a sound cache key and a bounded retention policy for long-lived services.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const cache = new Map(); function square(n) { if (!cache.has(n)) cache.set(n, n * n); return cache.get(n); } console.log(square(4), square(4), cache.size); // 16 16 1
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [65. Currying](../02-intermediate/65-currying.md)

**Q. What is the main interview takeaway from Currying?**

**A.** Currying turns a function of multiple arguments into a chain of unary functions.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const add = a => b => a + b; console.log(add(2)(5)); // 7
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [66. Composition vs Inheritance](../02-intermediate/66-composition-vs-inheritance.md)

**Q. What is the main interview takeaway from Composition vs Inheritance?**

**A.** Composition assembles capabilities from smaller units. Keep inheritance for relationships with stable substitutability.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const report = (read, format) => () => format(read()); console.log(report(() => 3, n => "Count " + n)()); // Count 3
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [67. Pure Functions](../02-intermediate/67-pure-functions.md)

**Q. What is the main interview takeaway from Pure Functions?**

**A.** A pure function returns the same result for equivalent inputs and has no observable side effects.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const addTax = (amount, tax) => amount + tax; console.log(addTax(10, 2), addTax(10, 2)); // 12 12
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [68. Side Effects](../02-intermediate/68-side-effects.md)

**Q. What is the main interview takeaway from Side Effects?**

**A.** A side effect is an observable interaction beyond returning a value, such as mutation or I/O. Isolate effects from calculations where practical.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const save = (record, write) => write(record.id); const writes = []; save({ id: 7 }, id => writes.push(id)); console.log(writes.join(",")); // 7
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [69. Immutability](../02-intermediate/69-immutability.md)

**Q. What is the main interview takeaway from Immutability?**

**A.** An immutable update copies branches that change and can retain unaffected references. Object spread is shallow.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const before = { user: { name: "A" }, flags: [] }; const after = { ...before, user: { ...before.user, name: "B" } }; console.log(before.user.name, after.user.name, before.flags === after.flags); // A B true
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
