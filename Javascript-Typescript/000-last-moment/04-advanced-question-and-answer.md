# Advanced Q&A

## Interview follow-ups

**Q. What are import.meta and top-level await used for?**

**A.** import.meta exposes host-provided module metadata. Its url is useful for resolving a file relative to that module. Top-level await is valid in ES modules and can delay evaluation of dependent modules. Avoid putting nonessential startup work on that dependency path. [import.meta reference](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Operators/import.meta)

**Q. How do ArrayBuffer, typed arrays and SharedArrayBuffer differ?**

**A.** ArrayBuffer holds bytes. Typed arrays and DataView interpret those bytes. An ArrayBuffer can be transferred to a worker, detaching it from the sender. SharedArrayBuffer can be shared across eligible workers and needs explicit synchronization for shared writes. Atomics supplies supported synchronization operations. Browser use requires the applicable isolation conditions. [SharedArrayBuffer reference](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/SharedArrayBuffer)

**Q. When would you use WeakRef or FinalizationRegistry?**

**A.** Use them only for optional behavior that can tolerate nondeterministic collection. A WeakRef does not keep its target alive. A finalizer is not guaranteed to run promptly, so use explicit cleanup for sockets, file handles and important application state.

**Q. How should you choose between Date, Intl and Temporal?**

**A.** Use Intl to format values for users and modern date-time types when calendar or time-zone semantics matter. Temporal distinguishes an instant, calendar dates and zoned date-times. Check your supported runtimes and choose a polyfill or alternative when needed. [Temporal reference](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Temporal)

**Q. How do you prevent prototype pollution in an application that merges client data?**

**A.** Validate input against a strict schema and copy only approved fields. Use Map or a null-prototype object where arbitrary string keys are required. Keep merge libraries maintained, avoid unbounded recursive merges of request objects, and test that rejected fields cannot change shared defaults.

## Important scenario Q&A

**Q. A structured clone fails for a value containing behavior. What should cross the boundary?**

**A.** Define data-only fields and serialize them explicitly. Keep functions and runtime resources with their owner. Test cyclic data and unsupported types according to the contract.

## [100. Design Patterns in JavaScript](../04-advanced/100-design-patterns-in-javascript.md)

**Q. What is the main interview takeaway from Design Patterns in JavaScript?**

**A.** A design pattern gives a recurring collaboration a name. Choose a pattern based on the change or dependency it helps isolate.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const format = (value, strategy) => strategy(value); console.log(format(4, value => String(value * 2))); // 8
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [101. Module Pattern](../04-advanced/101-module-pattern.md)

**Q. What is the main interview takeaway from Module Pattern?**

**A.** The module pattern exposes a public interface over private state. ES modules provide file-scoped bindings for the same design goal.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const counter = (() => { let n = 0; return { increment: () => ++n }; })(); console.log(counter.increment(), counter.n); // 1 undefined
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [102. Observer Pattern](../04-advanced/102-observer-pattern.md)

**Q. What is the main interview takeaway from Observer Pattern?**

**A.** An observer subscribes to changes and can unsubscribe. Define how a publisher handles failures and reentrant modifications.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const listeners = new Set(); const receive = value => console.log(value); listeners.add(receive); for (const fn of listeners) fn(3); listeners.delete(receive); // 3
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [103. Factory Pattern](../04-advanced/103-factory-pattern.md)

**Q. What is the main interview takeaway from Factory Pattern?**

**A.** A factory centralizes object creation and can select an implementation from configuration.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
function makeWriter(prefix) { return { format: text => prefix + text }; } console.log(makeWriter("LOG ").format("ready")); // LOG ready
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [104. Singleton Pattern](../04-advanced/104-singleton-pattern.md)

**Q. What is the main interview takeaway from Singleton Pattern?**

**A.** A singleton shares one instance in a specific runtime scope. Avoid assuming that a module instance is shared across workers or processes.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const getCounter = (() => { const state = { count: 0 }; return () => state; })(); console.log(getCounter() === getCounter()); // true
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [105. ES Modules (import/export)](../04-advanced/105-es-modules-import-export.md)

**Q. What is the main interview takeaway from ES Modules (import/export)?**

**A.** ES module imports and exports are statically declared and imported names can reflect changes to exported bindings.

**Q. What scenario can you use to practise this topic?**

**A.** `counter.mjs`

```javascript
export let count = 0;
export function increment() {
  count += 1;
}
```

`main.mjs`

```javascript
import { count, increment } from "./counter.mjs";
increment();
console.log(count); // 1
```

[Node.js package and module documentation](https://nodejs.org/api/packages.html)

## [106. CommonJS (require/module.exports)](../04-advanced/106-commonjs-require-module-exports.md)

**Q. What is the main interview takeaway from CommonJS (require/module.exports)?**

**A.** CommonJS exports through module.exports and consumers load with require. Reassigning the local exports alias alone leaves module.exports unchanged.

**Q. What scenario can you use to practise this topic?**

**A.** `answer.cjs`

```javascript
module.exports = { answer: 42 };
```

`main.cjs`

```javascript
const { answer } = require("./answer.cjs");
console.log(answer); // 42
```

[Node.js package and module documentation](https://nodejs.org/api/packages.html)

## [107. ES Modules vs CommonJS](../04-advanced/107-es-modules-vs-commonjs.md)

**Q. What is the main interview takeaway from ES Modules vs CommonJS?**

**A.** ESM and CommonJS expose different loader and interop rules. Make package type or file extensions explicit when crossing the boundary.

**Q. What scenario can you use to practise this topic?**

**A.** `answer.cjs`

```javascript
module.exports = { answer: 42 };
```

`main.mjs`

```javascript
import answer from "./answer.cjs";
console.log(answer.answer); // 42
```

[Node.js package and module documentation](https://nodejs.org/api/packages.html)

## [108. Dynamic Imports](../04-advanced/108-dynamic-imports.md)

**Q. What is the main interview takeaway from Dynamic Imports?**

**A.** import() returns a promise for a module namespace. Load optional functionality at the point it is needed and handle fetch or evaluation errors.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
Promise.all([import("data:text/javascript,export default 42")]).then(([module]) => console.log(module.default)); // 42 in Node
```

[Node.js package and module documentation](https://nodejs.org/api/packages.html)

## [109. Tree Shaking](../04-advanced/109-tree-shaking.md)

**Q. What is the main interview takeaway from Tree Shaking?**

**A.** Tree shaking removes unused code when the bundler can establish that removal preserves behavior. Top-level effects can keep code reachable.

**Q. What scenario can you use to practise this topic?**

**A.** Bundle a module with two named exports and measure whether an unused pure export disappears while a required initialization remains.

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [110. Proxy + Reflect](../04-advanced/110-proxy-reflect.md)

**Q. What is the main interview takeaway from Proxy + Reflect?**

**A.** Proxy intercepts object operations. Reflect can delegate to the default operation while preserving the receiver and respecting invariants.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const obj = new Proxy({ x: 1 }, { get(target, key, receiver) { return Reflect.get(target, key, receiver); } }); console.log(obj.x); // 1
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [111. Object.defineProperty](../04-advanced/111-object-defineproperty.md)

**Q. What is the main interview takeaway from Object.defineProperty?**

**A.** Object.defineProperty configures a property's value or accessors and its flags. Omitted descriptor flags default to false on new properties.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const obj = {}; Object.defineProperty(obj, "id", { value: 7 }); console.log(obj.id, Object.keys(obj).length); // 7 0
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [112. Property Descriptors](../04-advanced/112-property-descriptors.md)

**Q. What is the main interview takeaway from Property Descriptors?**

**A.** Data descriptors describe value and writability. Accessor descriptors describe getters and setters. Both can specify configurability and enumerability.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const d = Object.getOwnPropertyDescriptor({ value: 1 }, "value"); console.log(d.writable, d.enumerable, d.configurable); // true true true
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [113. Symbols + Well-Known Symbols](../04-advanced/113-symbols-well-known-symbols.md)

**Q. What is the main interview takeaway from Symbols + Well-Known Symbols?**

**A.** Well-known symbols provide hooks used by language operations. Symbol.iterator supplies iteration behavior.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const obj = { *[Symbol.iterator]() { yield "a"; } }; console.log([...obj].join(",")); // a
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [114. Tagged Template Literals](../04-advanced/114-tagged-template-literals.md)

**Q. What is the main interview takeaway from Tagged Template Literals?**

**A.** A tagged template passes literal parts and interpolated values separately. The tag decides how to combine or validate them.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
function tag(parts, value) { return parts[0] + "[" + value + "]" + parts[1]; } console.log(tag`Hi ${5}!`); // Hi [5]!
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [115. Regular Expressions (RegEx)](../04-advanced/115-regular-expressions-regex.md)

**Q. What is the main interview takeaway from Regular Expressions (RegEx)?**

**A.** Regular expressions match patterns. Global or sticky regexes maintain lastIndex, so reusing them can change the next result.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const re = /a/g; console.log(re.test("a"), re.test("a")); // true false
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [116. Bitwise Operators](../04-advanced/116-bitwise-operators.md)

**Q. What is the main interview takeaway from Bitwise Operators?**

**A.** Bitwise operators on Number values use 32-bit representations. BigInt has separate bitwise operations and cannot be mixed with Number operands.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
console.log((5 & 1), (1 << 31), (-1 >>> 0)); // 1 -2147483648 4294967295
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [117. TypeScript Basics (types, interfaces, generics)](../04-advanced/117-typescript-basics-types-interfaces-generics.md)

**Q. What is the main interview takeaway from TypeScript Basics (types, interfaces, generics)?**

**A.** TypeScript interfaces and type aliases describe shapes. Generics preserve relationships between input and output types.

**Q. What scenario can you use to practise this topic?**

**A.** Define identity<T>(value: T): T, then check that passing a number yields a number type without a cast. Use the TypeScript track for examples.

[TypeScript study plan](../../Typescript/How.md)

## [118. TypeScript vs JavaScript](../04-advanced/118-typescript-vs-javascript.md)

**Q. What is the main interview takeaway from TypeScript vs JavaScript?**

**A.** TypeScript checks types before execution and usually erases annotations during compilation. Validate inputs from JSON at runtime.

**Q. What scenario can you use to practise this topic?**

**A.** Compile a typed function, view the emitted JavaScript, and test what happens when an untyped caller passes the wrong value.

[TypeScript study plan](../../Typescript/How.md)

## [119. JS Engine (V8) — How it Works](../04-advanced/119-js-engine-v8-how-it-works.md)

**Q. What is the main interview takeaway from JS Engine (V8) — How it Works?**

**A.** V8 parses and executes JavaScript with multiple execution tiers and a garbage-collected heap. Application behavior should use language guarantees.

**Q. What scenario can you use to practise this topic?**

**A.** Compare cold and warmed measurements on the same supported engine and record its version.

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [120. JIT Compilation](../04-advanced/120-jit-compilation.md)

**Q. What is the main interview takeaway from JIT Compilation?**

**A.** A JIT can optimize frequently run code using runtime feedback and fall back when assumptions fail. Tier choices vary by engine and release.

**Q. What scenario can you use to practise this topic?**

**A.** Benchmark a stable input shape and a changing input shape with repeated trials before claiming an optimization.

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [121. Memory Heap + Call Stack](../04-advanced/121-memory-heap-call-stack.md)

**Q. What is the main interview takeaway from Memory Heap + Call Stack?**

**A.** The call stack tracks active calls. Objects are normally managed by the runtime's heap, with lifetime governed by reachability.

**Q. What scenario can you use to practise this topic?**

**A.** Trace nested calls and identify which callbacks keep a reference to an object after a parent call returns.

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [122. Stack Overflow](../04-advanced/122-stack-overflow.md)

**Q. What is the main interview takeaway from Stack Overflow?**

**A.** Deep recursion can exceed the engine's stack limit. An iterative algorithm can keep work in an explicit data structure.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const stack = [3]; let count = 0; while (stack.length) { const n = stack.pop(); count++; if (n > 0) stack.push(n - 1); } console.log(count); // 4
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [123. Deep Clone vs Shallow Clone](../04-advanced/123-deep-clone-vs-shallow-clone.md)

**Q. What is the main interview takeaway from Deep Clone vs Shallow Clone?**

**A.** A shallow clone duplicates the outer container and shares nested references. A deep clone must define supported values, graphs, and identity semantics.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const a = { nested: { n: 1 } }; const b = { ...a }; b.nested.n = 2; console.log(a.nested.n); // 2
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [124. Structured Clone](../04-advanced/124-structured-clone.md)

**Q. What is the main interview takeaway from Structured Clone?**

**A.** structuredClone supports many built-in types and cyclic graphs. Functions and some host objects cannot be cloned.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const a = { date: new Date(0) }; a.self = a; const b = structuredClone(a); console.log(b.self === b, b.date instanceof Date); // true true
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [125. Web Workers](../04-advanced/125-web-workers.md)

**Q. What is the main interview takeaway from Web Workers?**

**A.** A web worker runs code outside the page's main thread and communicates through messages. It cannot manipulate the page DOM directly.

**Q. What scenario can you use to practise this topic?**

**A.** Pass a large ArrayBuffer to a worker and compare copying with transferring ownership. Verify main-thread responsiveness.

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [126. Service Workers](../04-advanced/126-service-workers.md)

**Q. What is the main interview takeaway from Service Workers?**

**A.** A service worker can intercept eligible fetches and manage an offline cache. Activation and update strategy affect what clients receive.

**Q. What scenario can you use to practise this topic?**

**A.** Use a local secure context, cache a versioned shell, and test first load, offline reload, and client update.

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [127. IndexedDB](../04-advanced/127-indexeddb.md)

**Q. What is the main interview takeaway from IndexedDB?**

**A.** IndexedDB stores structured records in object stores under transactional access. Schema changes belong in version upgrades.

**Q. What scenario can you use to practise this topic?**

**A.** Create a store and index in a local browser exercise, then test a failed write transaction and version upgrade.

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [128. Performance Optimization in JS](../04-advanced/128-performance-optimization-in-js.md)

**Q. What is the main interview takeaway from Performance Optimization in JS?**

**A.** Optimize measured bottlenecks first. CPU traces, allocation profiles and network waterfalls answer different performance questions.

**Q. What scenario can you use to practise this topic?**

**A.** Record a slow page interaction and distinguish CPU work from network wait and rendering.

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [129. Debounce](../04-advanced/129-debounce.md)

**Q. What is the main interview takeaway from Debounce?**

**A.** A trailing debounce waits until calls have stopped for a delay, usually retaining the latest arguments.

**Q. What scenario can you use to practise this topic?**

**A.** Use a fake clock: invoke at 0, 10, and 20 ms with a 50 ms delay and verify one call at 70 ms.

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [130. Throttle](../04-advanced/130-throttle.md)

**Q. What is the main interview takeaway from Throttle?**

**A.** Throttle bounds execution frequency within a configured interval. Leading and trailing options change edge behavior.

**Q. What scenario can you use to practise this topic?**

**A.** Use a fake clock with calls at 0, 10, and 20 ms and check the expected leading and trailing calls.

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [131. Debounce vs Throttle](../04-advanced/131-debounce-vs-throttle.md)

**Q. What is the main interview takeaway from Debounce vs Throttle?**

**A.** Debounce waits for a quiet interval. Throttle limits frequency while events continue.

**Q. What scenario can you use to practise this topic?**

**A.** Compare search suggestions with a scroll progress indicator and explain the behavior each needs.

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [132. Virtual DOM concept](../04-advanced/132-virtual-dom-concept.md)

**Q. What is the main interview takeaway from Virtual DOM concept?**

**A.** A virtual DOM is an in-memory UI description from which a renderer can determine host updates.

**Q. What scenario can you use to practise this topic?**

**A.** Draw the old and new UI descriptions after a counter changes and identify the host text update.

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [133. Reconciliation](../04-advanced/133-reconciliation.md)

**Q. What is the main interview takeaway from Reconciliation?**

**A.** Reconciliation compares element identity, type and keys to decide reuse. Stable sibling keys preserve state when list items reorder.

**Q. What scenario can you use to practise this topic?**

**A.** Reorder keyed list items with local input state and compare their behavior with positional keys.

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [134. Lazy Loading in JS](../04-advanced/134-lazy-loading-in-js.md)

**Q. What is the main interview takeaway from Lazy Loading in JS?**

**A.** Lazy loading defers code or data until needed. Plan an explicit loading state and handle failure.

**Q. What scenario can you use to practise this topic?**

**A.** Lazy load an optional settings view and exercise success, slow loading, and rejection.

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [135. Code Splitting](../04-advanced/135-code-splitting.md)

**Q. What is the main interview takeaway from Code Splitting?**

**A.** Code splitting divides bundles at boundaries such as routes. Choose boundaries that reduce initial work without excessive request waterfalls.

**Q. What scenario can you use to practise this topic?**

**A.** Measure a route split before and after and compare initial bytes with time to navigate into the new route.

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [91. Execution Context](../04-advanced/91-execution-context.md)

**Q. What is the main interview takeaway from Execution Context?**

**A.** An execution context is the runtime setting for evaluating code. Synchronous calls push frames and returning removes them.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
function outer() { return inner() + 1; } function inner() { return 4; } console.log(outer()); // 5
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [92. Creation Phase vs Execution Phase](../04-advanced/92-creation-phase-vs-execution-phase.md)

**Q. What is the main interview takeaway from Creation Phase vs Execution Phase?**

**A.** Entering a scope establishes bindings before statements run. Declaration kinds differ in when initialization occurs.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
console.log(typeof a); var a = 1; try { console.log(typeof b); } catch (e) { console.log(e.name); } let b = 2; // undefined; ReferenceError
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [93. Variable Environment + Lexical Environment](../04-advanced/93-variable-environment-lexical-environment.md)

**Q. What is the main interview takeaway from Variable Environment + Lexical Environment?**

**A.** Lexical resolution tracks block bindings and their enclosing scopes. var targets its applicable function or script environment rather than an ordinary block.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
function run() { { var a = 1; let b = 2; } return [a, typeof b]; } console.log(run().join(",")); // 1,undefined
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [94. Closure + Execution Context Together](../04-advanced/94-closure-execution-context-together.md)

**Q. What is the main interview takeaway from Closure + Execution Context Together?**

**A.** A returned function can retain lexical state after its creator's call returns. The original call frame need not remain on the synchronous stack.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
function make() { let n = 1; return () => ++n; } const next = make(); console.log(next(), next()); // 2 3
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [95. Functional Programming in JS](../04-advanced/95-functional-programming-in-js.md)

**Q. What is the main interview takeaway from Functional Programming in JS?**

**A.** Functional programming combines transformations and keeps mutation or I/O at explicit boundaries.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const data = [1, 2, 3]; console.log(data.filter(n => n > 1).map(n => n * 2).join(","), data.length); // 4,6 3
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [96. Higher Order Functions](../04-advanced/96-higher-order-functions.md)

**Q. What is the main interview takeaway from Higher Order Functions?**

**A.** A higher-order function accepts or returns a function. This lets callers supply behavior without copying traversal logic.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const transform = (values, fn) => values.map(fn); console.log(transform([2, 3], n => n * n).join(",")); // 4,9
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [97. Function Composition](../04-advanced/97-function-composition.md)

**Q. What is the main interview takeaway from Function Composition?**

**A.** Composition feeds the output of one function into another. Make the order and value contract explicit.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const compose = (f, g) => x => f(g(x)); console.log(compose(n => n + 1, n => n * 2)(3)); // 7
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [98. Partial Application](../04-advanced/98-partial-application.md)

**Q. What is the main interview takeaway from Partial Application?**

**A.** Partial application fixes some arguments while leaving the remaining arguments for a later call.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
const withPrefix = (prefix, text) => prefix + text; const warn = withPrefix.bind(null, "WARN "); console.log(warn("timeout")); // WARN timeout
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)

## [99. Lazy Evaluation](../04-advanced/99-lazy-evaluation.md)

**Q. What is the main interview takeaway from Lazy Evaluation?**

**A.** Lazy evaluation postpones work until consumption. Generators let callers stop early.

**Q. How can you demonstrate this behavior?**

**A.**

```javascript
function* numbers() { yield 1; throw Error("second step"); } console.log(numbers().next().value); // 1
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
