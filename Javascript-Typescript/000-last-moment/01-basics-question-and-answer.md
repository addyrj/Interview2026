# Basics Q&A

## Interview follow-ups

**Q. Which array methods mutate the input, and what should you use to preserve React state?**

**A.** splice, sort and reverse mutate the array. slice copies a range. Use toSpliced, toSorted or toReversed when supported, or copy first and then mutate the copy. These are shallow operations. For numeric sorting, provide a comparator such as (a, b) => a - b.

**Q. How do you distinguish an absent key, an inherited key and a key set to undefined?**

**A.** Use Object.hasOwn(obj, key) for an own property. The in operator checks own and inherited properties. Reading obj[key] alone cannot distinguish a missing key from a stored undefined value. Object.keys counts only enumerable own string keys. Use Reflect.ownKeys when symbols and non-enumerable own keys also matter.

**Q. How do const, preventExtensions, seal and freeze differ?**

**A.** const prevents reassignment of the binding. preventExtensions disallows new own properties. seal also makes existing own properties non-configurable. freeze additionally makes existing own data properties non-writable. These are shallow restrictions and nested values can stay mutable.

**Q. How do you define a custom error and preserve the original cause?**

**A.** Extend Error, call super(message, { cause }) when wrapping an earlier error, and add a stable name or code for callers. Catch specific expected failures and let unexpected ones propagate to a boundary that logs and handles them.

**Q. How do you validate numbers and choose between Number and BigInt?**

**A.** Use Number.isFinite for a finite Number and Number.isNaN for the NaN value without coercion. Number uses floating-point representation, so use integer minor units within the safe-integer range or a decimal implementation for exact monetary arithmetic. BigInt supports arbitrary-size integers and cannot be directly mixed with Number in arithmetic.

**Q. What is a sparse array, and why can iteration results differ?**

**A.** A sparse array contains missing index properties rather than explicit undefined values. map and forEach skip holes, while for...of reads them as undefined. Array.from with a mapping function is a simple way to construct dense initialized values.

## Important scenario Q&A

**Q. Why does adding a property set to undefined change an object even though reads still return undefined?**

**A.** An own property now exists. Check it with Object.hasOwn and inspect enumeration if needed. Use deletion only when the missing state is actually meaningful.

## [01. What is JavaScript + How it Works](../01-basics/01-what-is-javascript.md)

**Q1. What is JavaScript and how is it different from Java?**

**A.** JavaScript is a lightweight, interpreted scripting language that runs in browsers and Node.js, primarily used for web interactivity. Java is a compiled, object-oriented language that runs on the JVM and is used for enterprise applications. Despite similar names, they are completely different — the name was a marketing decision by Netscape in 1995.

**Q2. Is JavaScript single-threaded or multi-threaded?**

**A.** JavaScript is single-threaded — it has one call stack and executes one thing at a time. But it handles concurrency through the Event Loop: asynchronous operations (setTimeout, fetch, DOM events) are handled by Web APIs and placed in the callback queue, then the Event Loop picks them up when the call stack is empty.

**Q3. What is the difference between JavaScript Engine and JavaScript Runtime?**

**A.** The JS Engine (like V8) only handles parsing and executing JavaScript code — it has the Call Stack and Memory Heap. The JS Runtime is the full environment: Engine + Web APIs (DOM, fetch, setTimeout) + Callback Queue + Event Loop. Node.js is a runtime built on V8 but replaces browser Web APIs with Node APIs (fs, http, etc.).

**Q4. Where does JavaScript run?**

**A.** Anywhere there is a JavaScript engine. In browsers: Chrome/Edge use V8, Firefox uses SpiderMonkey, Safari uses JavaScriptCore. On servers: Node.js uses V8. On mobile: React Native uses Hermes engine. JavaScript can even run on IoT devices and desktop apps (Electron).

**Q5. What is JIT compilation in JavaScript?**

**A.** Just-In-Time compilation means JavaScript code is compiled to machine code at runtime (not ahead of time). V8 first interprets code with an Ignition interpreter, profiles "hot" functions that run often, then Turboflame optimizes those to fast machine code. This gives JS near-native performance for frequently run code.

**Q. Tricky interview question**

```javascript
// यह code क्या output देगा? सोचो...
console.log(typeof null);
console.log(typeof undefined);
console.log(typeof function(){});
console.log(typeof []);
```

**A.**

```
"object"    ← यह JavaScript का famous bug है! null एक object नहीं है
"undefined"
"function"
"object"    ← arrays भी objects हैं JavaScript में
```
**Why:** `typeof null === "object"` एक historical bug है जो backward compatibility के लिए fix नहीं किया गया।

## [02. How Browser Executes JavaScript](../01-basics/02-how-browser-executes.md)

**Q1. What is render-blocking JavaScript?**

**A.** When the browser encounters a `<script>` tag without `defer` or `async`, it stops parsing HTML, downloads the JS file, executes it completely, then resumes HTML parsing. During this time the page is blank — this is render-blocking. It's a performance problem for large JS files.

**Q2. What is the difference between defer and async?**

**A.** Both download the script in parallel without blocking HTML parsing. The difference is execution timing: `defer` executes after HTML is fully parsed, in order of script appearance, making it safe for DOM access. `async` executes as soon as download finishes, possibly before HTML is done, in no guaranteed order — use for independent scripts like analytics.

**Q3. What is DOMContentLoaded vs load event?**

**A.** `DOMContentLoaded` fires when the HTML is fully parsed and deferred scripts have run — the DOM is ready but images/stylesheets may still be loading. `load` fires when everything is fully loaded including images, fonts, and subresources. For DOM manipulation, use `DOMContentLoaded` — it fires much earlier.

**Q4. Why should scripts be placed at the bottom of `<body>`?**

**A.** Placing scripts before `</body>` ensures HTML is parsed first, so the DOM is available when JS runs. It also lets the browser render visible content quickly — users see the page before JS loads. Today `defer` is preferred because it achieves the same benefit while keeping scripts in `<head>` (cleaner organization).

**Q5. What is the Critical Rendering Path?**

**A.** The sequence of steps browsers take to convert HTML, CSS, and JS into pixels: Parse HTML → DOM, Parse CSS → CSSOM, Combine → Render Tree, Calculate positions → Layout, Draw pixels → Paint. JS can block and modify this path. Minimizing render-blocking JS, deferring non-critical scripts, and inlining critical CSS are key optimizations.

**Q. Tricky interview question**

```html
<script>console.log("Script 1");</script>
<script defer>console.log("Deferred");</script>
<script>console.log("Script 2");</script>
```
```javascript
// What is the output order?
```

**A.**

```
Script 1    ← normal, runs immediately
Script 2    ← normal, runs immediately
Deferred    ← defer: runs after HTML fully parsed
```
**Why:** `defer` scripts always wait for HTML to finish parsing, even if placed before other normal scripts.

## [03. Variables — var, let, const](../01-basics/03-variables.md)

**Q1. What is the difference between var, let, and const?**

**A.** `var` is function-scoped, hoisted as `undefined`, can be re-declared and re-assigned. `let` is block-scoped, hoisted but in TDZ (accessing before declaration is a ReferenceError), cannot be re-declared, can be re-assigned. `const` is like `let` but also cannot be re-assigned. For objects/arrays with `const`, the reference is fixed but properties can change.

**Q2. Why should you avoid using var?**

**A.** Three reasons: (1) Function scope causes variables to leak out of if/for blocks, causing bugs. (2) It can be accidentally re-declared without error, silently overwriting values. (3) Hoisting to `undefined` makes code order confusing. `let` and `const` are predictable, block-scoped, and the modern standard.

**Q3. Is const truly immutable?**

**A.** No. `const` only prevents re-assignment of the binding (you can't point the variable to a new value). For primitives (numbers, strings) this means the value can't change. For objects and arrays, the reference is fixed but properties/elements can be changed freely. To make an object truly immutable, use `Object.freeze()` — though it's shallow (nested objects aren't frozen).

**Q4. What happens when you use let in a for loop vs var?**

**A.** With `var`, a single `i` variable is shared across all iterations. When callbacks (like setTimeout) run after the loop, they all see the final value of `i`. With `let`, JavaScript creates a new `i` binding for each iteration, so each callback captures its own `i`. This is the classic closure-in-a-loop problem.

**Q5. What is the Temporal Dead Zone (TDZ)?**

**A.** The TDZ is the period between entering a block scope and the `let`/`const` declaration being reached. During this time, the variable is "hoisted" (known to exist) but cannot be accessed — any attempt throws a ReferenceError. This is intentional: it prevents the confusing `undefined` behavior of `var` hoisting.

**Q. Tricky interview question**

```javascript
let x = 1;

function outer() {
  let x = 2;
  function inner() {
    let x = 3;
    console.log(x); // ?
  }
  inner();
  console.log(x); // ?
}

outer();
console.log(x); // ?
```

**A.**

```
3   ← inner's x
2   ← outer's x
1   ← global x
```
**Why:** Each `let` creates its own block-scoped variable. `inner` has its own `x`, so it doesn't touch `outer`'s or global's `x`. This is lexical scoping.

## [04. var vs let vs const — Deep Comparison](../01-basics/04-var-let-const.md)

**Q1. What are all the differences between var, let, and const?**

**A.** (Refer to the comparison table above.) Key points: var is function-scoped and can be re-declared; let and const are block-scoped and cannot be re-declared; const additionally cannot be re-assigned; var hoists to undefined while let/const hoist into TDZ; only var creates a property on the global window object.

**Q2. What is the Temporal Dead Zone?**

**A.** TDZ is the phase between entering a block scope and reaching the actual `let`/`const` declaration. During this time, the engine knows the variable exists (it was hoisted) but accessing it throws ReferenceError. It exists to prevent the confusing `undefined` hoisting behavior of `var` — forcing developers to declare before use.

**Q3. Can you change the value of a const array or object?**

**A.** Yes, you can mutate the contents — push to arrays, change object properties. What `const` prevents is re-assignment of the binding (pointing the variable to a new value). `const arr = []` → `arr.push(1)` works; `arr = [1]` throws TypeError. For true immutability use `Object.freeze()`.

**Q4. Why does var in a for loop cause issues with async code?**

**A.** With `var`, there is one `i` shared across all iterations. By the time the async callback (setTimeout, click handler) executes, the loop has finished and `i` equals the final value. With `let`, each iteration gets a new binding of `i` (a new variable in a new block scope), so each callback captures the correct value.

**Q5. Should you always use const, or is let sometimes better?**

**A.** Default to `const`. Use `let` only when you know the variable will be reassigned — loop counters, accumulator variables, flag variables. A common guideline: start with `const`, change to `let` only if you get an assignment error. Never use `var` in modern code.

**Q. Tricky interview question**

```javascript
// What is the output?
var x = 1;
let y = 1;

if (true) {
  var x = 2;  // same x (var — function scope)
  let y = 2;  // different y (let — block scope)
  console.log(x, y); // ?
}

console.log(x, y); // ?
```

**A.**

```
2 2    ← inside block: var x is now 2, block-scoped let y is 2
2 1    ← outside: var x was changed to 2, outer let y is still 1
```
**Why:** `var x = 2` inside the `if` modifies the same `x` as outside (function scope). `let y = 2` inside the `if` creates a NEW `y` (block scope) — outer `y` is untouched.

## [05. Data Types](../01-basics/05-data-types.md)

**Q1. What are all the data types in JavaScript?**

**A.** 8 types total. 7 primitives: string, number, boolean, null, undefined, symbol, bigint. 1 non-primitive: object (which includes arrays, functions, dates, regex, and plain objects). Primitives are stored by value (stack), objects by reference (heap).

**Q2. What is the difference between null and undefined?**

**A.** `undefined` means a variable has been declared but not yet assigned a value — it's JavaScript's default. `null` is an explicit assignment meaning "intentionally empty" — a developer sets it. `typeof undefined` is `"undefined"`, `typeof null` is `"object"` (a bug). Both are falsy, and `null == undefined` is true but `null === undefined` is false.

**Q3. Why is typeof null === "object"?**

**A.** It's a JavaScript bug from 1995 that was never fixed for backward compatibility. In the original JS engine, all values had a type tag — null's tag was 0 (the same as objects). Despite proposals to fix it, changing it would break too much existing code, so it remains.

**Q4. What is NaN and how do you check for it?**

**A.** NaN (Not a Number) is the result of invalid numeric operations like `"hello" * 2` or `0/0`. Its type is `"number"`. The weird part: `NaN !== NaN` — it's the only value not equal to itself. To check: use `Number.isNaN(val)` (strict, no type coercion) rather than `isNaN(val)` (converts to number first, giving false positives for strings).

**Q5. What is the difference between primitive and reference types?**

**A.** Primitives (string, number, boolean, null, undefined, symbol, bigint) are stored directly in the stack by value. Copying them creates an independent copy. Reference types (objects, arrays, functions) are stored in the heap; variables hold a reference (pointer) to the heap address. Copying an object copies the reference — both variables point to the same data, so mutations affect both.

**Q. Tricky interview question**

```javascript
console.log(typeof null);
console.log(typeof undefined);
console.log(typeof NaN);
console.log(typeof []);
console.log(typeof function(){});
console.log(null == undefined);
console.log(null === undefined);
```

**A.**

```
"object"     ← null's typeof is a bug (historical, can't fix)
"undefined"
"number"     ← NaN is type number!
"object"     ← arrays are objects
"function"   ← functions get special typeof treatment
true         ← == loose equality: null and undefined are "equal"
false        ← === strict: different types
```

## [06. Primitive vs Reference Types](../01-basics/06-primitive-vs-reference.md)

**Q1. What is the difference between pass-by-value and pass-by-reference in JavaScript?**

**A.** Primitives are passed by value — functions get a copy, can't affect the original. Objects are passed by reference — functions get the reference, can modify the original's properties. Note: even for objects, you can't change what the variable points to from inside a function (reassigning the parameter locally doesn't affect the outside variable).

**Q2. How do you create a copy of an object without modifying the original?**

**A.** For shallow copies: spread operator `{...obj}` or `Object.assign({}, obj)` — these only copy top-level properties; nested objects are still shared. For deep copies: `structuredClone(obj)` (modern, handles most types), `JSON.parse(JSON.stringify(obj))` (simple but loses functions/undefined/Date), or `lodash.cloneDeep` (most complete).

**Q3. Why does React require immutable state updates?**

**A.** React uses reference equality to detect state changes. If you mutate an existing object/array, the reference stays the same — React thinks nothing changed and skips re-render. By creating a new array/object, you give React a new reference, and it knows to re-render. This is why spread operator and map/filter (which return new arrays) are essential in React state updates.

**Q4. What does `{} === {}` return and why?**

**A.** `false`. Each `{}` creates a new object in a different location in the heap. The `===` operator compares references for objects, not contents. Two objects with identical properties are still different objects unless one is literally the same reference as the other.

**Q5. What is a shallow copy vs deep copy?**

**A.** A shallow copy creates a new top-level object but nested objects are still shared (same reference). A deep copy creates completely independent copies at all levels — nested objects are also new copies. Use deep copy when you need to modify nested properties without affecting the original.

**Q. Tricky interview question**

```javascript
function modify(obj, num) {
  obj.value = 100;
  num = 100;
}

let myObj = { value: 1 };
let myNum = 1;

modify(myObj, myNum);

console.log(myObj.value); // ?
console.log(myNum);       // ?
```

**A.**

```
100    ← object passed by reference, function modified original
1      ← primitive passed by value, function's local copy changed, original unchanged
```
**Why:** `obj` inside the function is a reference to `myObj` — same object. `num` is a copy of `myNum` — changing it doesn't affect `myNum`.

## [07. Type Conversion + Type Coercion](../01-basics/07-type-conversion-coercion.md)

**Q1. What is the difference between type conversion and type coercion?**

**A.** Type conversion (explicit) is when you manually convert a type using `Number()`, `String()`, `Boolean()`, `parseInt()`, etc. Type coercion (implicit) is when JavaScript automatically converts types when operators require it — like `+` with a string triggering string concatenation, or `-` forcing numeric conversion. Coercion is often surprising; explicit conversion is always preferred.

**Q2. When does the + operator do addition vs concatenation?**

**A.** If either operand is a string, `+` concatenates. If both are numbers (or can be coerced to numbers), it adds. Order matters due to left-to-right evaluation: `1 + 2 + "3"` = `"33"` (3 + "3") but `"1" + 2 + 3` = `"123"` ("1"+"2"="12", "12"+"3"="123"). The unary `+` (like `+"5"`) converts a value to a number.

**Q3. What are all the falsy values in JavaScript?**

**A.** `false`, `0`, `-0`, `0n` (BigInt zero), `""` (empty string), `null`, `undefined`, `NaN`. Everything else is truthy — including `"0"`, `[]`, `{}`, `function(){}`. The most common interview trick is that `"0"`, `[]`, and `{}` are truthy despite looking "empty".

**Q4. Why does `[] + {}` give `"[object Object]"`?**

**A.** When the `+` operator is applied to non-primitives, they're converted to primitives. `[]` calls `.toString()` → `""`. `{}` calls `.toString()` → `"[object Object]"`. Then `"" + "[object Object]"` = `"[object Object]"`. If `{}` is at the start of a statement, the engine may parse it as an empty block, giving different results.

**Q5. Why should you always use === instead of ==?**

**A.** `===` (strict equality) compares value AND type — no coercion. `==` (loose equality) applies type coercion before comparing, leading to many non-intuitive results like `0 == false` (true), `"" == false` (true), `null == undefined` (true), `null == 0` (false). The coercion rules are complex and error-prone; `===` is predictable.

**Q. Tricky interview question**

```javascript
console.log(1 + "2" + 3);
console.log(1 + 2 + "3");
console.log(+"3" + +"4");
console.log(true + true + "1");
console.log("5" - "2");
console.log(null + 1);
console.log(undefined + 1);
```

**A.**

```
"123"   ← 1+"2"="12", "12"+3="123"
"33"    ← 1+2=3, 3+"3"="33"
7       ← +"3"=3, +"4"=4, 3+4=7 (unary+ converts to number)
"21"    ← true+true=2, 2+"1"="21"
3       ← "-" forces number: 5-2=3
1       ← null=0, 0+1=1
NaN     ← undefined=NaN, NaN+1=NaN
```

## [08. Operators](../01-basics/08-operators.md)

**Q1. What is the difference between || and ???**

**A.** `||` returns the right operand if the left is **falsy** (false, 0, "", null, undefined, NaN). `??` returns the right operand only if the left is **null or undefined**. Use `??` when 0, empty string, or false are valid values you want to keep.

**Q2. What is short-circuit evaluation?**

**A.** Logical operators `&&` and `||` evaluate the right side only if necessary. `&&` stops at the first falsy value. `||` stops at the first truthy value. This allows patterns like `user && user.profile.name` (safe access) and `config.timeout || 5000` (default values), and prevents unnecessary function calls: `isAdmin && performExpensiveCheck()`.

**Q3. Explain prefix (++i) vs postfix (i++) increment.**

**A.** Postfix `i++` returns the current value then increments — so `let a = i++` gives `a` the old value. Prefix `++i` increments first then returns — `let a = ++i` gives `a` the new value. In a standalone statement like `i++` or `++i` alone, both do the same thing.

**Q4. When would you use the `in` operator?**

**A.** To check if a property (own or inherited) exists on an object: `"name" in user`. More inclusive than `hasOwnProperty` as it checks the prototype chain too. Also used in `for...in` loops. For array index checks: `0 in [1,2,3]` is true.

**Q5. What does the optional chaining operator `?.` do?**

**A.** It safely accesses nested properties — if any part of the chain is null or undefined, it returns undefined instead of throwing a TypeError. `user?.address?.city` safely accesses city without crashing if user or address is null. Works for methods too: `obj?.method?.()`, and array access: `arr?.[0]`.

**Q. Tricky interview question**

```javascript
let x = 5;
console.log(x++);     // ?
console.log(x);       // ?
console.log(++x);     // ?

console.log(null ?? "default");    // ?
console.log(0 ?? "default");       // ?
console.log(0 || "default");       // ?
console.log("" ?? "default");      // ?
```

**A.**

```
5      ← postfix: returns 5, then x becomes 6
6      ← x is now 6
7      ← prefix: x becomes 7, returns 7
"default" ← null → right side
0         ← 0 is not null/undefined, ?? keeps it
"default" ← 0 is falsy, || gives right side
""        ← "" is not null/undefined, ?? keeps it
```

## [09. == vs === (Loose vs Strict Equality)](../01-basics/09-equality.md)

**Q1. When should you use == vs ===?**

**A.** Almost always use `===`. The only widely accepted use of `==` is the null check: `value == null` which catches both `null` and `undefined` in one condition. For everything else, `===` is predictable and explicit. Many style guides (Airbnb, Google, Standard) ban `==` via ESLint.

**Q2. Why is NaN not equal to itself?**

**A.** It's specified in the IEEE 754 floating-point standard that NaN (Not a Number) is never equal to any value, including itself — because there are many types of "not a number" and none should equal another. Use `Number.isNaN()` to check for NaN.

**Q3. Explain the Abstract Equality Comparison algorithm for == .**

**A.** When types differ: (1) null/undefined → true (special case); (2) if one is a number and other is a string → convert string to number; (3) if one is boolean → convert boolean to number (true=1, false=0); (4) if one is object and other is primitive → convert object via ToPrimitive (valueOf then toString). Then compare again.

**Q4. What is Object.is() and how is it different from ===?**

**A.** `Object.is()` is like `===` except for two edge cases: `Object.is(NaN, NaN)` is `true` (unlike `===`), and `Object.is(0, -0)` is `false` (unlike `===` which returns true). React uses `Object.is()` internally for state comparison.

**Q5. What does `== null` check?**

**A.** `value == null` returns `true` if `value` is either `null` or `undefined` — and nothing else. Due to the special rule that null == undefined, this is a concise way to check "this value has not been set at all." It's the only commonly accepted use of `==` in modern JS.

**Q. Tricky interview question**

```javascript
console.log(0 == false);
console.log(0 === false);
console.log("" == false);
console.log("" === false);
console.log(null == undefined);
console.log(null === undefined);
console.log(NaN == NaN);
console.log([] == false);
```

**A.**

```
true    ← false → 0, 0==0
false   ← different types
true    ← "" → 0, false → 0
false   ← different types
true    ← special rule
false   ← different types
false   ← NaN is never equal to anything
true    ← [] → "" → 0, false → 0
```

## [10. Truthy vs Falsy Values](../01-basics/10-truthy-falsy.md)

**Q1. What are all the falsy values in JavaScript?**

**A.** Exactly 8: `false`, `0`, `-0`, `0n` (BigInt zero), `""` (empty string), `null`, `undefined`, `NaN`. Everything else is truthy — notably `"0"`, `[]`, and `{}` are all truthy.

**Q2. Is an empty array truthy or falsy?**

**A.** Truthy! `if ([]) { }` will execute. This surprises many developers. To check if an array is empty, use `array.length === 0` or `!array.length`, not just `!array`.

**Q3. Is an empty object truthy or falsy?**

**A.** Truthy. `if ({}) { }` executes. To check if an object has no properties, use `Object.keys(obj).length === 0`.

**Q4. What is the difference between `||` and `??` for default values?**

**A.** `||` returns the right side for any falsy left side (0, "", false, null, undefined, NaN). `??` only returns the right side for `null` or `undefined`. Use `??` when 0, empty string, or false are valid values — otherwise they'd incorrectly trigger the default.

**Q5. How do you explicitly convert a value to boolean?**

**A.** Three ways: `Boolean(value)` (explicit, readable), `!!value` (double negation — concise), or `value ? true : false` (ternary — verbose). `!!` is most common in production code for brevity.

**Q. Tricky interview question**

```javascript
const values = [0, "", null, undefined, NaN, false, "0", [], {}, -1];

let truthyCount = 0;
let falsyCount = 0;

values.forEach(v => {
  if (v) truthyCount++;
  else falsyCount++;
});

console.log("Truthy:", truthyCount);
console.log("Falsy:", falsyCount);
```

**A.**

```
Truthy: 4    ← "0", [], {}, -1
Falsy: 6     ← 0, "", null, undefined, NaN, false
```
**Why:** `"0"` (non-empty string), `[]` (empty array), `{}` (empty object), `-1` (non-zero number) are all truthy despite looking empty.

## [11. if/else + switch Statement](../01-basics/11-conditionals.md)

**Q1. What is the difference between if/else and switch?**

**A.** `if/else` can evaluate any boolean expression or range (>, <, ===). `switch` compares one value against multiple specific values using strict equality. Use `switch` when checking one variable against many exact values (cleaner, faster). Use `if/else` for ranges, complex conditions, or multiple variables.

**Q2. Does switch use == or ===?**

**A.** `===` (strict equality). `switch ("1")` will not match `case 1` (number). This is why type matters in switch cases.

**Q3. What is fall-through in switch?**

**A.** When a case doesn't have a `break`, execution continues into the next case — this is fall-through. It can be intentional (multiple cases sharing logic) or accidental (bug). Always add `break` unless fall-through is deliberate, and add a comment explaining why.

**Q4. What are guard clauses and why use them?**

**A.** Guard clauses are early `return` statements at the top of a function that handle invalid/edge cases. They flatten deeply nested if/else by handling the "bad paths" first, leaving the main logic at the normal indentation level. This improves readability significantly.

**Q5. When would you use an object map instead of switch?**

**A.** When you have many cases mapping a value to a result (status → text, code → message), an object map `{ key: value }` with bracket notation `map[key] ?? default` is cleaner and more maintainable than a long switch. It also allows the map to be defined separately from the logic and even dynamically updated.

**Q. Tricky interview question**

```javascript
const x = "1";

switch (x) {
  case 1:
    console.log("number 1");
    break;
  case "1":
    console.log("string 1"); // ?
    break;
  default:
    console.log("default");
}
```

**A.** `"string 1"`
**Why:** `switch` uses **strict equality** (`===`). `x` is string `"1"`, not number `1`. So `case 1` doesn't match, but `case "1"` does.

## [12. Ternary Operator](../01-basics/12-ternary.md)

**Q1. What is the ternary operator and when should you use it?**

**A.** The ternary `condition ? true-value : false-value` is a concise if/else for returning a value. Use it for simple binary conditions (2 outcomes) in assignments, template literals, and JSX. Avoid for more than 2 levels of nesting or for side effects (use if/else then).

**Q2. What is the difference between ternary and if/else?**

**A.** Ternary is an **expression** — it produces a value and can be used inside other expressions (template literals, JSX, function arguments). if/else is a **statement** — it executes code but can't be used inside expressions. Use ternary when you need a value; use if/else when you need to execute multiple statements.

**Q3. Can you use ternary in JSX?**

**A.** Yes, it's the primary tool for conditional rendering in JSX. JSX allows expressions (not statements) inside `{}`, so `condition ? <A /> : <B />` works. For only-render-if-true cases, use `condition && <Component />`, but watch the number 0 issue.

**Q4. Can ternary operators be nested?**

**A.** Technically yes, but limit to 2 levels max. Deep nesting is very hard to read and maintain. For 3+ branches, use if/else or an object map.

**Q5. Can the true/false parts of a ternary be function calls?**

**A.** Yes. `condition ? functionA() : functionB()` is valid — only the matching function is called. This works for both pure functions returning values and for side effects (though if/else is cleaner for side effects).

**Q. Tricky interview question**

```javascript
const a = true;
const b = false;
const c = true;

const result = a ? b ? "AB" : "A only" : "not A";
console.log(result); // ?
```

**A.** `"A only"`
**Why:** `a` is true → evaluate `b ? "AB" : "A only"`. `b` is false → returns `"A only"`.

## [13. Loops — for, while, do-while, for-in, for-of](../01-basics/13-loops.md)

**Q1. What is the difference between for-in and for-of?**

**A.** `for-in` iterates over **keys** (property names) of an object — gives strings like "0","1","2" for arrays, and also inherited properties. `for-of` iterates over **values** of any iterable (arrays, strings, Set, Map, generators) — gives actual values. Always prefer `for-of` for arrays and other iterables; use `for-in` only for plain objects.

**Q2. When would you use while vs for?**

**A.** Use `for` when you know the number of iterations (array index, countdown). Use `while` when the number of iterations is unknown and depends on a condition (retry logic, polling, reading until EOF). `do-while` when you need to run at least once before checking the condition (prompting user until valid input).

**Q3. Why doesn't await work properly inside forEach?**

**A.** `forEach` is a synchronous function that calls its callback for each element but doesn't wait for returned promises. So `async/await` inside forEach runs all promises concurrently without proper control, and code after forEach doesn't wait for them. Use `for-of` for sequential async processing, or `Promise.all(array.map(...))` for parallel.

**Q4. What is the difference between forEach and map?**

**A.** `forEach` executes a function for each element for side effects (console.log, push to another array, etc.) — returns `undefined`. `map` transforms each element and returns a **new array** — doesn't mutate original. In React, always use `map` to render lists (JSX is a transformation).

**Q5. How can you break out of a forEach loop?**

**A.** You can't — there is no way to break out of `forEach`. Options: use a regular `for` loop (supports `break`), use `for-of` (supports `break`), use `Array.some()` (stops when callback returns true), or throw an exception (ugly hack, avoid). `Array.every()` also stops when callback returns false.

**Q. Tricky interview question**

```javascript
for (var i = 0; i < 3; i++) {
  setTimeout(() => console.log(i), 0);
}

for (let j = 0; j < 3; j++) {
  setTimeout(() => console.log(j), 0);
}
```

**A.**

```
3   ← var: all share same i, loop finished at 3
3
3
0   ← let: each iteration has own j
1
2
```
**Why:** `var` is function-scoped — one shared `i`. By the time setTimeout runs, loop is done, i=3. `let` is block-scoped — new `j` per iteration, closure captures each one's value.

## [14. break + continue](../01-basics/14-break-continue.md)

**Q1. What is the difference between break and continue?**

**A.** `break` exits the loop entirely — no more iterations run. `continue` skips the rest of the current iteration and moves to the next one (the loop itself keeps going). `break` is for "found what I need, stop." `continue` is for "this item doesn't qualify, skip it."

**Q2. Can you use break/continue with forEach?**

**A.** No. `break` and `continue` only work in `for`, `while`, `do-while`, `for-in`, and `for-of` loops. Inside `forEach`, using `break` throws a SyntaxError. Use `for-of` if you need `break`. Use `Array.some()` as a `break` equivalent (returns true to stop), or `Array.every()` (returns false to stop).

**Q3. What are labeled loops and when do you use them?**

**A.** A label is an identifier before a loop (`outer: for...`). `break label` exits to the labeled loop, and `continue label` skips to the next iteration of the labeled loop. They're used in nested loops when you need to break out of or skip to the outer loop. Rarely needed — often indicates the code could be restructured.

**Q4. What happens when you use break inside a switch that's inside a for loop?**

**A.** The `break` only exits the `switch`, not the `for` loop. The for loop continues. To exit the for loop from inside a switch, use a labeled `break` (`break outerLoop`) or restructure to use `if` instead of `switch`.

**Q5. What is the functional equivalent of break and continue?**

**A.** `Array.find()` or `Array.findIndex()` stop at the first match (like break). `Array.some()` stops at first true. `Array.every()` stops at first false. `Array.filter()` is the functional equivalent of continue — keeping only items that pass the condition. These are preferred in functional programming style.

**Q. Tricky interview question**

```javascript
outer: for (let i = 0; i < 3; i++) {
  for (let j = 0; j < 3; j++) {
    if (j === 1) continue outer; // ← what does this do?
    console.log(`${i},${j}`);
  }
}
```

**A.**

```
0,0
1,0
2,0
```
**Why:** `continue outer` skips to the next iteration of the **outer** loop (incrementing `i`), not the inner. So when `j === 1`, we jump to `i+1` — `j` never reaches 2.

## [15. Functions — Declaration vs Expression](../01-basics/15-functions.md)

**Q1. What is the difference between function declaration and function expression?**

**A.** A function declaration (`function name() {}`) is fully hoisted — the entire function is available before its definition in code. A function expression (`const name = function() {}`) is not hoisted as a function — for `const`/`let`, it's in TDZ; for `var`, it's `undefined`. Use declarations for standalone utilities; use expressions for callbacks, conditional assignment, and arrow functions.

**Q2. What is hoisting for functions?**

**A.** Function declarations are "hoisted" — the JS engine moves them to the top of their scope before execution, making them callable from anywhere in the scope. Function expressions are not hoisted as callable — `const`/`let` expressions are in TDZ, `var` expressions are hoisted as `undefined`.

**Q3. What is a first-class function?**

**A.** In JavaScript, functions are "first-class citizens" — they can be assigned to variables, passed as arguments to other functions, returned from functions, and stored in arrays/objects. This enables higher-order functions, callbacks, closures, and functional programming patterns.

**Q4. When would you use a named function expression?**

**A.** Named function expressions are useful for: (1) self-referencing recursion inside the function, (2) better stack traces in errors (the name appears in stack traces instead of "anonymous"), (3) clarity about what the function does. The name is only accessible inside the function itself.

**Q5. What is the difference between a method and a function?**

**A.** A method is a function that belongs to an object and is called on it (`user.greet()`). The key difference is `this` — a method's `this` refers to the object it's called on. A standalone function's `this` is `undefined` (strict mode) or the global object (non-strict). Arrow functions don't have their own `this` and inherit it from the lexical scope.

**Q. Tricky interview question**

```javascript
console.log(typeof foo);  // ?
console.log(typeof bar);  // ?

function foo() {}
var bar = function() {};
```

**A.**

```
"function"   ← function declaration is fully hoisted
"undefined"  ← var bar is hoisted but as undefined (not as function)
```
**Why:** Function declarations are hoisted with their full definition. `var bar` is hoisted as a variable with `undefined` — the assignment (`= function() {}`) hasn't happened yet.

## [16. Arrow Functions](../01-basics/16-arrow-functions.md)

**Q1. What is the difference between arrow functions and regular functions?**

**A.** (1) Syntax: arrow is shorter. (2) `this`: arrow has lexical `this` (from outer scope), regular has dynamic `this` (from caller). (3) `arguments`: regular has it, arrow doesn't. (4) Constructor: regular can be used with `new`, arrow cannot. (5) Prototype: regular has `prototype`, arrow doesn't.

**Q2. What is lexical `this` in arrow functions?**

**A.** Arrow functions don't have their own `this` binding. When you use `this` inside an arrow, it refers to the `this` of the enclosing lexical scope — where the arrow was defined, not where it's called. This makes arrows ideal for callbacks and methods where you need to access the outer object's `this`.

**Q3. Why can't arrow functions be used as constructors?**

**A.** Arrow functions don't have their own `this` binding and have no `prototype` property. The `new` keyword requires both: a `this` to initialize and a `prototype` to set on the new object's `__proto__`. Since arrows have neither, `new ArrowFn()` throws a TypeError.

**Q4. When should you use arrow functions vs regular functions?**

**A.** Use arrows for callbacks, array methods, React components/hooks/handlers, and any place you need lexical `this`. Use regular functions for object methods (need their own `this`), constructor functions, functions needing `arguments` object, and generators.

**Q5. What is the implicit return in arrow functions?**

**A.** When an arrow function body has no `{}` braces, the expression result is automatically returned — no `return` keyword needed. `const double = n => n * 2` is equivalent to `const double = n => { return n * 2; }`. For objects, use `() => ({ key: value })` since `{}` would be parsed as a block.

**Q. Tricky interview question**

```javascript
const obj = {
  value: 42,
  getValue: function() {
    const inner = () => this.value; // arrow inside regular method
    return inner();
  },
  getValueArrow: () => {
    return this.value; // arrow as method
  }
};

console.log(obj.getValue());      // ?
console.log(obj.getValueArrow()); // ?
```

**A.**

```
42         ← inner arrow inherits 'this' from getValue (which is obj)
undefined  ← getValueArrow is an arrow — 'this' is global (or undefined strict)
```

## [17. Default Parameters](../01-basics/17-default-parameters.md)

**Q1. What is the difference between default params and `param || default`?**

**A.** Default params only trigger when the argument is `undefined`. `||` triggers for any falsy value (0, "", false, null). For numbers or booleans, `param || default` gives wrong results — `0 || 10` gives 10 when 0 is valid. Default params are always correct: `fn(0)` uses 0, `fn()` uses the default.

**Q2. Does `null` trigger a default parameter?**

**A.** No. Only `undefined` triggers default params. `fn(null)` uses null, not the default. This is different from `||` (which treats null as falsy) and similar to `??` (which only treats null/undefined as "missing").

**Q3. Can a default parameter reference another parameter?**

**A.** Yes, a default can reference parameters defined before it: `function fn(a, b = a * 2)`. Parameters are evaluated left to right, so `b` can use `a` but not the other way around.

**Q4. What does `= {}` mean in destructuring default params?**

**A.** `function fn({ a = 1 } = {})` — the `= {}` at the end is a default for the entire argument, not for `a`. It lets you call `fn()` without passing any argument (otherwise destructuring `undefined` would throw). The `= 1` after `a` is the default for the property.

**Q5. Are default parameters evaluated every time the function is called?**

**A.** Yes — default expressions are evaluated fresh on each call where the parameter is needed. `function fn(arr = [])` gives a new empty array each call — unlike the old pattern where a shared array could be mutated. Functions as defaults are also called fresh: `fn(id = generateId())` generates a new id each time.

**Q. Tricky interview question**

```javascript
function test(a = 1, b = a + 1, c = a + b) {
  console.log(a, b, c);
}

test();          // ?
test(5);         // ?
test(5, 10);     // ?
test(undefined, undefined, 20); // ?
```

**A.**

```
1 2 3     ← a=1, b=1+1=2, c=1+2=3
5 6 11    ← a=5, b=5+1=6, c=5+6=11
5 10 15   ← a=5, b=10, c=5+10=15
1 2 20    ← a=1(default), b=2(default), c=20(explicit)
```

## [18. Rest Parameters (...args)](../01-basics/18-rest-parameters.md)

**Q1. What is the difference between rest params and the `arguments` object?**

**A.** (1) Rest params collect only the "rest" of arguments; `arguments` has all of them. (2) Rest params produce a **real Array** with all array methods; `arguments` is an array-like object — needs `Array.from()` to convert. (3) Arrow functions have no `arguments` but support rest params. (4) Rest params is a modern ES6 feature; `arguments` is legacy.

**Q2. Can you have multiple rest parameters?**

**A.** No — only one rest parameter per function, and it must be the last. `function fn(...a, ...b)` and `function fn(...a, b)` are SyntaxErrors.

**Q3. What is the difference between rest and spread?**

**A.** Same `...` syntax, opposite operations. **Rest** (in function parameters) *collects* multiple values into an array. **Spread** (in function calls or array/object literals) *expands* an array/object into individual values. Rest = many → one. Spread = one → many.

**Q4. Does rest work with destructuring?**

**A.** Yes. In array destructuring: `const [a, b, ...rest] = [1,2,3,4]` — `rest` is `[3,4]`. In object destructuring: `const { a, ...rest } = obj` — `rest` gets all remaining properties. In both cases, the rest element must be last.

**Q5. How is rest useful in component design?**

**A.** The "prop forwarding" pattern — extract named props and collect the rest: `const Input = ({ label, error, ...inputProps }) => <input {...inputProps} />`. This lets wrapper components handle their own props while passing everything else to the native element, enabling clean composition.

**Q. Tricky interview question**

```javascript
function test(a, b, ...rest) {
  console.log(a);
  console.log(b);
  console.log(rest);
  console.log(rest.length);
}

test(1, 2, 3, 4, 5);
test(1);
```

**A.**

```
// test(1, 2, 3, 4, 5):
1
2
[3, 4, 5]
3

// test(1):
1
undefined
[]
0
```
**Why:** `rest` always gets an array — empty `[]` if no extra args. `b` gets `undefined` since only one arg was passed.

## [19. Spread Operator (...)](../01-basics/19-spread-operator.md)

**Q1. What is the difference between spread and rest?**

**A.** Same `...` syntax, opposite operations. Rest (in function params/destructuring) **collects** multiple values into a single array. Spread (in function calls/array/object literals) **expands** one iterable/object into multiple individual values. Rest = gathering. Spread = scattering.

**Q2. Does spread do a deep or shallow copy?**

**A.** Shallow. `{...obj}` copies the top-level properties, but nested objects/arrays still share the same reference. `[...arr]` copies the array but nested objects within it are still referenced. For deep copy, use `structuredClone()`, `JSON.parse(JSON.stringify())`, or lodash `cloneDeep`.

**Q3. How do you merge two objects with spread?**

**A.** `const merged = { ...obj1, ...obj2 }`. Properties from later objects override earlier ones. Order matters: `{ ...defaults, ...userSettings }` lets user override defaults. This is the standard pattern for React state updates and config merging.

**Q4. Can you spread a string?**

**A.** Yes. `[..."hello"]` gives `["h","e","l","l","o"]` since strings are iterable. Useful trick: `[...new Set("mississippi")]` gives unique characters.

**Q5. How is spread used in React?**

**A.** Three main patterns: (1) Immutable state updates — `setState(prev => ({ ...prev, field: newValue }))`. (2) Prop spreading — `<Component {...props} />`. (3) Merging styles or class configs — `style={{ ...defaultStyle, ...customStyle }}`.

**Q. Tricky interview question**

```javascript
const a = [1, 2, 3];
const b = [...a];
const c = a;

b.push(4);
c.push(5);

console.log(a); // ?
console.log(b); // ?
console.log(c); // ?
```

**A.**

```
[1, 2, 3, 5]   ← c is same reference as a, push(5) modified a too
[1, 2, 3, 4]   ← b is a new array (spread copy), push(4) only changed b
[1, 2, 3, 5]   ← c is same reference as a
```
**Why:** `b = [...a]` creates a new independent array (spread = shallow copy). `c = a` copies the reference — both point to same array.

## [20. Template Literals](../01-basics/20-template-literals.md)

**Q1. What are template literals and what problem do they solve?**

**A.** Template literals use backticks and support embedded expressions via `${}`, multi-line strings, and tagged templates. They solve the verbosity and error-prone nature of string concatenation — especially for long strings with many variables. They also naturally handle multi-line strings without `\n`.

**Q2. What is a tagged template literal?**

**A.** A tagged template is a function call where the function processes the template. The function receives: an array of string parts, and the interpolated values as separate arguments. Used by: styled-components (CSS-in-JS), GraphQL (gql``), SQL libraries (for safe queries), i18n libraries. Allows complete control over how the string is assembled.

**Q3. Can you put any expression inside `${}`?**

**A.** Yes — any JavaScript expression that produces a value. Variables, math, ternaries, function calls, array methods, nested template literals. Avoid complex expressions for readability — extract to a variable first if it's getting long.

**Q4. What is the difference between `'string'` and `` `string` ``?**

**A.** Regular strings use single or double quotes. Template literals use backticks, support multi-line without escape sequences, and allow embedded expressions. Regular strings are fine for static text; template literals are preferred when you need interpolation or multi-line content.

**Q5. Are template literals slower than string concatenation?**

**A.** Negligibly. Modern JS engines optimize both equally well. Never choose concatenation for performance — choose template literals for readability. The difference is unmeasurable in real applications.

**Q. Tricky interview question**

```javascript
const a = 5;
const b = 10;
console.log(`${a} + ${b} = ${a + b}`);
console.log(`${a} * ${b} = ${a * b}`);

const items = ["Pizza", "Burger"];
console.log(`You ordered: ${items.join(", ")}`);

function tag(strings, ...vals) {
  return strings[0] + vals.map(v => v * 2).join(" + ") + strings[strings.length - 1];
}
console.log(tag`${3} and ${4}`);
```

**A.**

```
"5 + 10 = 15"
"5 * 10 = 50"
"You ordered: Pizza, Burger"
" 6 + 8"         ← tagged: doubles each value, "" + "6 + 8" + ""
```

## [21. Arrays — Basic Methods](../01-basics/21-arrays-basics.md)

**Q1. What is the difference between splice and slice?**

**A.** `slice(start, end)` is non-mutating — returns a new array with the selected elements, original unchanged. `splice(start, deleteCount, ...items)` is mutating — modifies the original array, removes and/or inserts elements, returns removed elements. Rule: "slice gives a piece, splice changes the array."

**Q2. How do you sort an array of numbers correctly?**

**A.** Use a comparator function: `arr.sort((a, b) => a - b)` for ascending, `(a, b) => b - a` for descending. Without a comparator, `sort()` converts to strings — `[10, 2, 9]` becomes `[10, 2, 9]` (wrong). Also: `sort` mutates the original — use `[...arr].sort(comparator)` to preserve original.

**Q3. What is the difference between push and concat (or spread)?**

**A.** `push` mutates the original array and returns new length. `concat` and spread return a new array without touching the original. In React state updates, always use concat or spread — never push on state arrays.

**Q4. How do you remove duplicates from an array?**

**A.** `[...new Set(arr)]` — convert to Set (which rejects duplicates) then back to array with spread. Works for primitives. For objects (by property): `arr.filter((item, index, arr) => arr.findIndex(i => i.id === item.id) === index)`.

**Q5. What is Array.from useful for?**

**A.** Converting array-like objects or iterables to real arrays: DOM NodeLists (`Array.from(document.querySelectorAll("li"))`), strings, Sets, Maps, function `arguments`. Also creates arrays with a mapping function: `Array.from({ length: 5 }, (_, i) => i + 1)` gives `[1,2,3,4,5]`.

**Q. Tricky interview question**

```javascript
const arr = [1, 2, 3, 4, 5];
const result = arr.splice(1, 2);

console.log(arr);    // ?
console.log(result); // ?
```

**A.**

```
[1, 4, 5]   ← splice mutates original — items 2,3 removed
[2, 3]      ← splice returns the removed elements
```

## [22. Array Methods — map, filter, reduce, forEach, find, findIndex](../01-basics/22-array-methods-1.md)

**Q1. What is the difference between map and forEach?**

**A.** `map` returns a new array of the same length with transformed values — use when you need the result. `forEach` returns `undefined` — use for side effects only (logging, DOM manipulation). In React, always use `map` to render lists since JSX needs the returned array.

**Q2. Explain reduce with an example.**

**A.** `reduce(callback, initialValue)` processes each element and accumulates a single result. The callback receives `(accumulator, currentValue, index, array)` and must return the next accumulator. Example: sum all prices — start with 0, add each price to the running total. The power of reduce: it can implement `map`, `filter`, `groupBy`, and more.

**Q3. What is the difference between find and filter?**

**A.** `find` returns the **first matching element** (or undefined). `filter` returns **all matching elements** as a new array (or empty array). Use `find` for "get one item by ID," use `filter` for "get all items matching a condition."

**Q4. What is the difference between findIndex and indexOf?**

**A.** `indexOf` finds a specific value using `===` — works for primitives, not useful for objects. `findIndex` takes a callback function — works for any condition including object properties. For arrays of objects, always use `findIndex(item => item.id === targetId)`.

**Q5. Can reduce replace map and filter?**

**A.** Yes. `arr.reduce((acc, item) => { acc.push(transform(item)); return acc; }, [])` is equivalent to `map`. `arr.reduce((acc, item) => { if (condition(item)) acc.push(item); return acc; }, [])` is equivalent to `filter`. But using reduce for these is less readable — use map/filter unless you need a single pass for performance.

**Q. Tricky interview question**

```javascript
const arr = [1, 2, 3, 4, 5];

const result = arr
  .filter(n => n % 2 !== 0)   // step 1
  .map(n => n * 3)              // step 2
  .reduce((sum, n) => sum + n, 0); // step 3

console.log(result); // ?
```

**A.** `27`
**Why:** filter → `[1,3,5]`, map → `[3,9,15]`, reduce → `3+9+15 = 27`

## [23. Array Methods — some, every, flat, flatMap, includes, at](../01-basics/23-array-methods-2.md)

**Q1. What is the difference between some and every?**

**A.** `some` returns true if **at least one** element passes — it stops (early exit) as soon as it finds a match. `every` returns true only if **all** elements pass — it stops as soon as it finds a failure. Think: `some` = OR logic, `every` = AND logic. Both return `false` / `true` for empty arrays respectively (vacuous truth).

**Q2. What is the difference between flat and flatMap?**

**A.** `flat(depth)` only flattens without transforming. `flatMap(fn)` is `map(fn)` followed by `flat(1)` in one efficient pass. Use `flatMap` when each element should become multiple elements (e.g., split a string into words, expand tags, normalize nested data). Important: `flatMap` only flattens one level — for deeper flattening, chain with `.flat(n)`.

**Q3. How is includes different from indexOf for checking presence?**

**A.** Both check if a value exists. Key differences: (1) `includes` returns a boolean; `indexOf` returns the index or -1. (2) `includes` can find `NaN` in an array; `indexOf` cannot (NaN !== NaN). (3) `includes` is cleaner to read for existence checks: `arr.includes(val)` vs `arr.indexOf(val) !== -1`.

**Q4. What is the `at()` method and why was it added?**

**A.** `at(index)` accesses an element by index with support for negative indices. `arr.at(-1)` = last element, `arr.at(-2)` = second from last. It was added because `arr[-1]` doesn't work in JavaScript (it would look for a property named `"-1"`), and the old workaround `arr[arr.length - 1]` is verbose. `at` works on strings and TypedArrays too.

**Q5. Can flatMap return fewer items than the original array?**

**A.** Yes — if the callback returns `[]` (empty array) for some elements, those are excluded from the result. This is a concise filter+map in one pass: `arr.flatMap(x => condition(x) ? [transform(x)] : [])`. Return `[value]` to include, `[]` to exclude, `[a, b]` to expand one item into two.

**Q. Tricky interview question**

```javascript
const arr = [[1, 2], [3, 4], [5]];

const result1 = arr.flatMap(x => x);
const result2 = arr.flat();

console.log(result1); // ?
console.log(result2); // ?
console.log(result1.every(n => n % 2 === 0)); // ?
console.log(result1.some(n => n > 4));        // ?
```

**A.**

```
[1, 2, 3, 4, 5]   ← flatMap(x => x) = flat(1), same result
[1, 2, 3, 4, 5]   ← flat() defaults to depth 1
false              ← not ALL are even (1,3,5 are odd)
true               ← 5 > 4 is true, so some passes
```

## [24. Objects — Basics](../01-basics/24-objects-basics.md)

**Q1. What is the difference between dot notation and bracket notation?**

**A.** Dot notation (`obj.key`) is cleaner but the key must be a valid identifier. Bracket notation (`obj["key"]`) works for: dynamic keys (variables), keys with spaces/special characters, computed keys. Use bracket when the key is dynamic: `obj[someVariable]`. Dot notation otherwise.

**Q2. What are Object.keys, Object.values, Object.entries?**

**A.** All three take an object and return arrays of its own enumerable properties. `keys` → array of keys. `values` → array of values. `entries` → array of `[key, value]` pairs. `entries` is most useful for iteration and conversion to Map. None include inherited (prototype) properties.

**Q3. What is the difference between `in` operator and `hasOwnProperty`?**

**A.** `"key" in obj` returns true if the key exists on the object OR its prototype chain. `obj.hasOwnProperty("key")` returns true only for the object's own properties, not inherited ones. For plain objects, usually no difference. For objects with custom prototypes, `hasOwnProperty` is safer. Modern alternative: `Object.hasOwn(obj, "key")`.

**Q4. What is Object.freeze?**

**A.** `Object.freeze(obj)` makes an object immutable — no adding, modifying, or deleting properties. In strict mode it throws; in non-strict it silently fails. Important: it's **shallow** — nested objects are NOT frozen. Use for constants: `const CONFIG = Object.freeze({ API_URL: "..." })`.

**Q5. How do you deep copy an object?**

**A.** Several approaches: (1) `structuredClone(obj)` — modern, handles nested, most objects. (2) `JSON.parse(JSON.stringify(obj))` — simple but loses `undefined`, functions, Dates, Sets, Maps. (3) lodash `cloneDeep`. Spread (`{...obj}`) is shallow only — nested objects still share references.

**Q. Tricky interview question**

```javascript
const a = { x: 1 };
const b = a;
const c = { ...a };

b.x = 99;
c.x = 42;

console.log(a.x); // ?
console.log(b.x); // ?
console.log(c.x); // ?
```

**A.**

```
99   ← b is the SAME reference as a — b.x=99 changed a.x too
99   ← b and a are the same object
42   ← c is a SPREAD COPY — new object, independent
```

## [25. Object Methods — keys, values, entries, assign, freeze, create, fromEntries](../01-basics/25-object-methods.md)

**Q1. What is the difference between Object.keys, values, and entries?**

**A.** All three take an object and return an array of its **own enumerable** properties. `keys` → array of key strings. `values` → array of values. `entries` → array of `[key, value]` pairs. Use `entries` when you need both key and value (e.g., for transforming, filtering, or building query strings).

**Q2. What is Object.fromEntries and when would you use it?**

**A.** `Object.fromEntries(iterable)` creates an object from an iterable of `[key, value]` pairs — the inverse of `Object.entries`. Common uses: (1) converting a Map to an object, (2) transforming all values of an object (`entries → map → fromEntries`), (3) filtering object keys, (4) parsing query strings.

**Q3. What is the difference between Object.freeze and Object.seal?**

**A.** `freeze` = fully immutable — no add, no modify, no delete. `seal` = structure locked — no add/delete but you CAN modify existing values. Both are shallow (don't affect nested objects). Use `freeze` for constants/config; `seal` is rarely used in practice.

**Q4. What is Object.create used for?**

**A.** Creates a new object with a specified prototype. `Object.create(proto)` gives the new object all of `proto`'s methods via the prototype chain. Used for prototypal inheritance patterns and creating objects without `new`. `Object.create(null)` creates a truly empty object with no prototype (no toString, no hasOwnProperty).

**Q5. Why prefer Object.hasOwn over hasOwnProperty?**

**A.** `Object.hasOwn(obj, key)` is the modern alternative (ES2022+). `hasOwnProperty` can be shadowed if someone adds a property named `hasOwnProperty` to the object. `Object.hasOwn` also works on objects created with `Object.create(null)` which have no prototype at all. It's safer and cleaner.

**Q. Tricky interview question**

```javascript
const obj = { a: 1, b: 2, c: 3 };

const doubled = Object.fromEntries(
  Object.entries(obj).map(([k, v]) => [k, v * 2])
);

const total = Object.values(doubled).reduce((s, v) => s + v, 0);

console.log(doubled); // ?
console.log(total);   // ?
console.log(Object.keys(obj).length === Object.keys(doubled).length); // ?
```

**A.**

```
{ a: 2, b: 4, c: 6 }  ← each value doubled
12                     ← 2+4+6
true                   ← both have 3 keys
```

## [26. Destructuring — Arrays and Objects](../01-basics/26-destructuring.md)

**Q1. What is the difference between array and object destructuring?**

**A.** Array destructuring is **position-based** — the variable names are arbitrary, positions matter. `const [a, b] = [1, 2]` — `a` gets index 0, `b` gets index 1. Object destructuring is **name-based** — the variable names must match the keys (unless you rename). `const { name } = user` — pulls the `name` key. You can mix both for nested structures.

**Q2. How do you provide default values in destructuring?**

**A.** Use `= defaultValue`. For arrays: `const [a = 0, b = 0] = [5]` → `a=5, b=0`. For objects: `const { name = "Guest" } = user` → uses "Guest" if `name` key is missing or `undefined`. Note: defaults only trigger for `undefined`, not `null`.

**Q3. How do you rename variables while destructuring?**

**A.** In object destructuring, use `: newName` syntax: `const { name: userName } = user` creates `userName`, not `name`. This is the colon meaning "renamed to" (different from how colon works in object literals where it means "value is").

**Q4. What is nested destructuring and what are its risks?**

**A.** Nested destructuring extracts from nested structures in one go: `const { a: { b: { c } } } = obj`. Risk: if any intermediate level is `null` or `undefined`, it throws. Always provide defaults for nullable levels: `const { address: { city } = {} } = user` prevents crashes when `address` is undefined.

**Q5. How is destructuring used in React?**

**A.** (1) Props destructuring in function components: `function Card({ title, price })`. (2) `useState` returns `[value, setter]` — always destructured. (3) Importing named exports: `import { useState } from "react"`. (4) API responses — `const { data, error, loading } = useQuery(...)`. (5) `for...of Object.entries()` — `for (const [key, val] of ...)`.

**Q. Tricky interview question**

```javascript
const [a, b, ...c] = [1, 2, 3, 4, 5];
const { x: p, y: q = 10 } = { x: 5 };

console.log(a);  // ?
console.log(b);  // ?
console.log(c);  // ?
console.log(p);  // ?
console.log(q);  // ?
```

**A.**

```
1         ← a = first element
2         ← b = second element
[3, 4, 5] ← c = rest as array
5         ← p = value of x (renamed to p)
10        ← q = default (y doesn't exist in source)
```

## [27. for...in, for...of, forEach — Iteration Methods](../01-basics/27-for-in-for-of.md)

**Q1. What is the difference between for...in and for...of?**

**A.** `for...in` iterates over **enumerable property keys** (strings) of an object, including inherited ones — use with `Object.hasOwn` guard. `for...of` iterates over **values** of any **iterable** (arrays, strings, Maps, Sets, generators). Plain objects are not iterable and will throw with `for...of`. Use `for...in` for objects, `for...of` for arrays and iterables.

**Q2. Why shouldn't you use forEach with async/await?**

**A.** `forEach` doesn't return or handle the Promise returned by an async callback — it fires all callbacks simultaneously without waiting. Result: all async operations start at the same time in random completion order. Use `for...of` for sequential async (each waits for previous), or `Promise.all(arr.map(...))` for parallel async (all fire, but wait for all to complete).

**Q3. Can you break out of a forEach loop?**

**A.** No — `forEach` has no way to break. A `return` inside the callback only exits the callback (equivalent to `continue`), not the loop. If you need early exit: use `for...of` with `break`, use `Array.some()` (return true to stop), or use `Array.find()` for "find first" scenarios.

**Q4. What iterables can for...of loop over?**

**A.** Arrays, Strings (character by character), Maps, Sets, NodeLists (DOM), generators, any object with `[Symbol.iterator]`. Plain objects `{}` are NOT iterable — use `Object.entries(obj)` to make them iterable: `for (const [k, v] of Object.entries(obj))`.

**Q5. Which loop should you use in different scenarios?**

**A.** `map/filter/reduce` for transforming arrays (functional, returns new arrays). `for...of` for arrays when you need break/continue, or for async iteration. `forEach` for side effects on arrays (logging, DOM updates) when you don't need break. `for...in` for iterating object keys (with `hasOwn` guard). `for` classic loop for precise index control.

**Q. Tricky interview question**

```javascript
const obj = { a: 1, b: 2 };
Object.prototype.extra = 99; // adds to prototype

const keys = [];
for (const key in obj) {
  keys.push(key);
}

const keys2 = [];
for (const key in obj) {
  if (Object.hasOwn(obj, key)) keys2.push(key);
}

console.log(keys);  // ?
console.log(keys2); // ?
```

**A.**

```
["a", "b", "extra"]  ← for...in includes inherited "extra"!
["a", "b"]           ← hasOwn filter removes inherited
```

## [27. Object Destructuring](../01-basics/27-object-destructuring.md)

**Q1. What is object destructuring?**

**A.** It is a syntax to extract property values from an object into variables, like `const { name } = user;`. The variable name must match the key unless you rename it with `key: newName`.

**Q2. How do you rename while destructuring?**

**A.** Use `const { city: userCity } = user;`. The key `city` is read, but the variable is `userCity`. The name `city` is not created.

**Q3. What is the difference between a default value and `??`?**

**A.** A default in destructuring applies only when the value is `undefined`. `??` applies for both `null` and `undefined`. Use `??` when `null` should also fall back.

**Q4. How does rest work in object destructuring?**

**A.** `const { id, ...others } = obj;` removes `id` and copies every other own enumerable property into `others`. It creates a new object, but nested values are the same references.

**Q5. What happens if you destructure `null` or `undefined`?**

**A.** It throws a TypeError because there are no properties to read. Protect it with a fallback object (`?? {}`) or a default in the parameter.

**Q. Tricky interview question**

```javascript
// Tricky: what will each console.log print? (non-strict script)
const user = { name: "Aditya", address: { city: "Pune" } };
const { name, address: { city, zip = "411001" }, email = "none" } = user;
console.log(name, city, zip, email);      // (1)

const { a = 1, b = 2 } = { a: undefined, b: null };
console.log(a, b);                        // (2)

const { x: { y } = {} } = {};             // x is missing, so default {} is used
console.log(y);                           // (3)

const { address, ...rest } = user;        // take address out, rest gets the others
console.log(Object.keys(rest), address === user.address); // (4)
```

**A.**

```
Aditya Pune 411001 none      ← (1) zip and email fall back to their defaults
1 null                       ← (2) undefined -> default 1, but null stays null
undefined                    ← (3) y is read from {} which has no y
[ 'name' ] true              ← (4) rest has only name; address is the same reference
```
Explanation: defaults apply only when the value is `undefined`, so `b` keeps `null`. A nested pattern with a default (`x: { y } = {}`) lets you destructure a missing object safely. Rest copies the remaining own properties, but the values are the same references, so `address === user.address` is `true`.

## [28. Scope — Global, Function, Block, Lexical](../01-basics/28-scope.md)

**Q1. What are the different types of scope in JavaScript?**

**A.** (1) **Global scope** — variables declared outside any function/block; accessible everywhere. (2) **Function scope** — `var`, function params, and nested functions; accessible only within that function. (3) **Block scope** — `let`/`const` inside `{}`; accessible only within that block. (4) **Module scope** — each ES module has its own scope; nothing leaks to global unless exported. (5) **Lexical scope** — inner functions can access outer scope variables (basis of closures).

**Q2. What is lexical scope?**

**A.** Lexical (static) scope means a function's scope is determined by **where it's written in the code**, not where it's called. So an inner function always has access to variables in its outer function — this is fixed at write time, not call time. This is the foundation of closures: a function "closes over" (remembers) the scope where it was defined.

**Q3. What is the difference between var, let, and const in terms of scope?**

**A.** `var` is **function-scoped** — it leaks out of `if`, `for`, `while` blocks, only stopped by function boundaries. `let` and `const` are **block-scoped** — contained within any `{}`. `var` is hoisted (initialized to `undefined`); `let`/`const` are hoisted but in TDZ (Temporal Dead Zone — uninitialized). Always prefer `const`, then `let`.

**Q4. What is a closure?**

**A.** A closure is a function that "closes over" (remembers) variables from its outer scope, even after the outer function has returned. Example: a counter factory returns an increment function — that function retains access to the `count` variable in the outer scope. This enables private state, module patterns, and React hooks.

**Q5. Why does `var` in a for loop cause the "3,3,3" bug with setTimeout?**

**A.** `var` is function-scoped, not block-scoped. All iterations share the same `var i` binding. By the time the setTimeout callbacks fire (after the loop finishes), `i` is already `3`. `let` fixes this because it creates a new binding per iteration — each closure captures its own independent copy of `i`.

**Q. Tricky interview question**

```javascript
var x = 1;

function outer() {
  var x = 2;

  function inner() {
    var x = 3;
    console.log(x); // A
  }

  inner();
  console.log(x); // B
}

outer();
console.log(x); // C
```

**A.**

```
3  ← A: inner's own x
2  ← B: outer's x (inner's x is gone)
1  ← C: global x (outer's x is gone)
```
**Why:** Each function has its own `x`. No shadowing confusion — each scope has its own copy.

## [28. Shorthand Properties + Computed Properties](../01-basics/28-shorthand-and-computed-properties.md)

**Q1. What is shorthand property syntax?**

**A.** When the key and variable have the same name, you can write `{ name }` instead of `{ name: name }`. It works for functions too, and it keeps object creation short.

**Q2. What is the difference between method shorthand and an arrow function property?**

**A.** `greet() {}` gets its own `this`, decided by how it is called. An arrow function `greet: () => {}` does not have its own `this`; it uses the `this` of the surrounding scope. For object methods that read other properties, use method shorthand.

**Q3. Can a computed key be any expression?**

**A.** Yes. Anything inside `[ ]` is evaluated when the object is created. The result is converted to a string (or stays a symbol) and used as the key.

**Q4. Why are Symbol keys useful?**

**A.** A symbol is always unique, so it cannot collide with a string key. It is also hidden from `Object.keys`, `for...in` and `JSON.stringify`, which is useful for internal metadata.

**Q5. What happens when the same key appears twice?**

**A.** The last value wins, but the key keeps the position of its first appearance. Object keys are unique, so the earlier value is overwritten.

**Q. Tricky interview question**

```javascript
// Tricky: what will each console.log print? (non-strict script)
const key = "a";
const obj = { a: 1, [key]: 2, a: 3, ["b" + 1]: 4 };  // (1) duplicates and computed keys
console.log(obj);

const sym = Symbol("s");
const o2 = { [sym]: "x", y: 1 };                       // (2) symbol key
console.log(Object.keys(o2), JSON.stringify(o2));

console.log({ ["1"]: "one", 1: "uno" }[1]);            // (3) numeric key vs string key
```

**A.**

```
{ a: 3, b1: 4 }             ← (1) "a" appears 3 times in the literal; last value wins
[ 'y' ] {"y":1}             ← (2) Object.keys and JSON skip symbol keys
uno                         ← (3) 1 and "1" are the same key; the later one wins
```
Explanation: In an object literal, duplicate keys are allowed (even in strict mode). The key `a` keeps its first position but takes the last value, `3`. Computed `["b" + 1]` becomes the key `b1`. Symbols are a separate key type, so they never appear in `Object.keys` or `JSON.stringify`. Numeric keys are converted to strings, so `1` and `"1"` collide.

## [29. Hoisting](../01-basics/29-hoisting.md)

**Q1. What is hoisting in JavaScript?**

**A.** Hoisting is the JavaScript engine's behavior during the compilation phase — before execution, it scans the code and: (1) Registers `var` declarations, setting them to `undefined`. (2) Registers function declarations fully (declaration + body). (3) Registers `let`/`const` declarations but keeps them in the Temporal Dead Zone (uninitialized). Only declarations are hoisted — assignments/initializations stay in place.

**Q2. What is the Temporal Dead Zone (TDZ)?**

**A.** TDZ is the period from the start of a block scope until the `let`/`const` declaration line is reached. During TDZ, the variable exists in scope (hoisted) but is uninitialized — accessing it throws `ReferenceError`. This is stricter than `var`'s `undefined` behavior and catches more bugs. TDZ encourages declaring variables before using them.

**Q3. What is the difference between function declarations and function expressions in terms of hoisting?**

**A.** Function **declarations** are fully hoisted — the entire function body is available from the start of the scope, so you can call them before the declaration line. Function **expressions** (assigned to `var`) only hoist the `var` part (set to `undefined`) — calling them before assignment gives `TypeError: fn is not a function`. Arrow functions assigned to `let`/`const` throw `ReferenceError` (TDZ).

**Q4. Why is hoisting considered a footgun (source of bugs)?**

**A.** `var` hoisting makes variables exist with `undefined` value before their assignment, which can lead to subtle bugs — code that doesn't crash but gives wrong results. The classic example: accessing a `var` before its assignment returns `undefined` instead of an error, making bugs harder to track. `let`/`const` solve this with TDZ — they fail loudly with `ReferenceError` instead of silently returning `undefined`.

**Q5. How do you write code that avoids hoisting-related issues?**

**A.** (1) Use `const` and `let` instead of `var`. (2) Declare variables at the top of their scope. (3) Use function expressions/arrows when you want to avoid accidental hoisting. (4) Enable strict mode (`"use strict"`) or use ES modules (implicit strict). (5) Declare all variables before use — treat hoisting as an implementation detail, not a feature.

**Q. Tricky interview question**

```javascript
console.log(a); // ?
console.log(b); // ?
console.log(typeof c); // ?

var a = 1;
let b = 2;
const c = 3;

function test() {
  console.log(d); // ?
  var d = 4;
  console.log(d); // ?
}
test();
```

**A.**

```
undefined     ← var a hoisted, value not yet assigned
ReferenceError ← let b in TDZ — program stops here!
```
If let b line is removed:
```
undefined     ← var a
"undefined"   ← typeof c (c is in TDZ but typeof doesn't throw)
undefined     ← d inside test() — hoisted to function top
4             ← after assignment
```

## [29. Strings — Methods](../01-basics/29-strings-methods.md)

**Q1. What is the difference between `slice` and `substring`?**

**A.** Both take start and end (end excluded). `slice` supports negative indexes that count from the end. `substring` swaps the arguments if start is larger than end, and turns negative values into 0. Prefer `slice` for predictable behaviour.

**Q2. Are strings mutable in JavaScript?**

**A.** No. Methods never change the original string. They return a new one, and assignment to an index is ignored in sloppy mode or throws in strict mode.

**Q3. What is the difference between `replace` and `replaceAll`?**

**A.** `replace` with a string changes the first match only. `replaceAll` changes every match. With a regex, `replace` needs the `g` flag to replace all matches.

**Q4. Why is `"🍕".length` equal to 2?**

**A.** `length` counts UTF-16 code units. Characters outside the Basic Multilingual Plane, such as most emoji, need two code units. Spread `[...str]` counts code points, which is closer to what users see.

**Q5. How do you check whether a string contains a value without regex?**

**A.** Use `includes`: `"Biryani House".includes("Biryani")` returns `true`. It is case-sensitive, so lower-case both sides when you need a case-insensitive match.

**Q. Tricky interview question**

```javascript
// Tricky: what will each console.log print? (non-strict script)
const s = "hello";
s[0] = "J";                                 // (1) assignment to a character
console.log(s);

console.log("a-b-c".replace("-", "+"));     // (2) first match only

console.log("🍕".length, [..."🍕"].length);  // (3) code units vs code points

console.log("abc".slice(-2), "abc".substring(-2)); // (4) negative arguments
```

**A.**

```
hello                ← (1) strings are immutable; the assignment is silently ignored
a+b-c                ← (2) only the first "-" is replaced
2 1                  ← (3) the pizza emoji is 2 UTF-16 code units, but 1 code point
bc abc               ← (4) slice(-2) takes the last 2; substring(-2) treats -2 as 0
```
Explanation: In a non-strict script, writing to a string index is ignored. In strict mode (`"use strict"`) the same line throws a TypeError. `replace` with a string pattern stops after the first match. The pizza emoji is outside the BMP, so JavaScript stores it as two code units, while spread (`[...]`) sees one code point. `slice` treats negative numbers as "from the end", but `substring` clamps negatives to 0.

## [30. Closures](../01-basics/30-closures.md)

**Q1. What is a closure and give a practical example?**

**A.** A closure is a function that retains access to its outer scope's variables even after the outer function has returned. Practical example: a counter factory — `function makeCounter() { let n=0; return () => ++n; }`. The returned arrow function closes over `n` — each call to `makeCounter()` creates a separate `n` (private state).

**Q2. How is closure different from just having access to outer scope?**

**A.** Regular scope access (lexical scope) means inner functions CAN see outer variables while the outer function is still executing. Closure is specifically about what happens AFTER the outer function returns — the inner function keeps a reference to those outer variables, preventing them from being garbage collected. Closure = scope access that outlives the outer function's execution.

**Q3. What are practical uses of closures?**

**A.** (1) **Private state/encapsulation** — hide implementation details, expose only methods. (2) **Factory functions** — `makeAdder(5)` creates specialized functions. (3) **Memoization/caching** — store results privately. (4) **Event handlers** — remember which item was clicked. (5) **Debounce/throttle** — remember timer IDs privately. (6) **React hooks** — `useState`, `useCallback`, `useEffect` all use closures internally.

**Q4. What is a stale closure and how do you fix it in React?**

**A.** A stale closure captures an old value of a variable and keeps using it even after the variable has been updated. Common in React: `useEffect` with empty deps captures the initial state value. Fix: (1) Include the dependency in the deps array. (2) Use functional updates: `setState(prev => prev + 1)` instead of `setState(count + 1)`. (3) Use `useRef` for values that shouldn't trigger re-renders.

**Q5. Can closures cause memory leaks?**

**A.** Yes — if a closure holds a reference to a large object (like a DOM element, large array), that object can't be garbage collected as long as the closure exists. Common sources: event listeners added but never removed, timers not cleared, large data captured unnecessarily. Fix: extract only what you need before the closure, or nullify references when done.

**Q. Tricky interview question**

```javascript
function makeAdder(x) {
  return function(y) {
    return x + y;
  };
}

const add5 = makeAdder(5);
const add10 = makeAdder(10);

console.log(add5(3));          // ?
console.log(add10(3));         // ?
console.log(add5(add10(2)));   // ?
```

**A.**

```
8    ← add5(3): x=5, y=3 → 8
13   ← add10(3): x=10, y=3 → 13
17   ← add10(2)=12, add5(12): x=5, y=12 → 17
```

## [30. Math Object + Methods](../01-basics/30-math-object.md)

**Q1. What is the difference between `Math.floor`, `Math.ceil`, `Math.round` and `Math.trunc`?**

**A.** `floor` goes to the next lower integer, `ceil` to the next higher, `round` to the nearest (ties toward +infinity), and `trunc` removes the decimal part (toward zero). For `-4.5`: floor -5, ceil -4, round -4, trunc -4.

**Q2. Why is `Math.random()` not safe for security?**

**A.** It uses a pseudo-random generator whose future output can be predicted from observed values. For OTPs, tokens and passwords, use `crypto.randomInt` or `crypto.randomBytes`.

**Q3. How do you get a random integer between `min` and `max` inclusive?**

**A.** `Math.floor(Math.random() * (max - min + 1)) + min`. For security-sensitive cases, use `crypto.randomInt(min, max + 1)`, because its upper bound is exclusive.

**Q4. Why does `Math.max()` return `-Infinity`?**

**A.** The result is the largest value among the arguments. With no arguments, the mathematical identity for max is negative infinity, so the function returns it. Similarly `Math.min()` returns `Infinity`.

**Q5. How do you avoid money bugs with floating-point numbers?**

**A.** Store money as integers (paise or cents) and convert only for display. Round after each multiplication, for example with `Math.round`, and keep the final value in a fixed decimal form.

**Q. Tricky interview question**

```javascript
// Tricky: what will each console.log print?
console.log(Math.round(-2.5));                  // (1)
console.log(Math.max());                        // (2)
console.log(Math.max([1, 5, 3]));               // (3)
console.log(Math.round(2.5), Math.round(-0.4)); // (4)
console.log(0.1 * 3, 0.3 === 0.1 * 3);          // (5)
```

**A.**

```
-2                          ← (1) .5 rounds toward +infinity: -2.5 becomes -2
-Infinity                   ← (2) no arguments: Math.max starts from -Infinity
NaN                         ← (3) the array is converted to the string "1,5,3", which is NaN
3 -0                        ← (4) round(2.5) is 3; round(-0.4) is -0, shown as -0 by console.log
0.30000000000000004 false   ← (5) 0.1 * 3 is not exactly 0.3 in binary floating point
```
Explanation: `Math.round` rounds ties toward positive infinity, which is why `-2.5` becomes `-2`. `Math.max` with no arguments returns `-Infinity` because that is the starting value of the search. An array is not spread automatically, so `Math.max` sees one argument that converts to `NaN`. `-0` is a real value in JavaScript; it is printed as `-0` when logged. Binary floating point cannot store 0.1 or 0.3 exactly, so comparisons with `===` can fail.

## [31. Date Object](../01-basics/31-date-object.md)

**Q1. Why are months 0-based in JavaScript Date?**

**A.** The API follows the old Java `Date` design, where months index into an array of month names. It is a historical choice, so always remember `0 = January` and `11 = December`.

**Q2. What is the difference between `Date.now()` and `new Date().getTime()`?**

**A.** Both return milliseconds since the epoch. `Date.now()` returns the number directly and does not create a Date object, so it is slightly faster for timestamps.

**Q3. Why should you store dates in UTC or ISO strings?**

**A.** UTC is the same everywhere, so servers in different regions agree. ISO 8601 strings sort correctly as text and are easy to parse. Convert to local time only at display time.

**Q4. Is `Date` mutable? How do you avoid mutation bugs?**

**A.** Yes. Methods like `setDate` and `setUTCDate` change the object in place. Copy with `new Date(original)` before changing it. For larger apps, libraries such as date-fns or Luxon, or the newer Temporal API where available, make immutable date handling easier.

**Q5. What does `new Date("not a date")` return?**

**A.** It does not throw. It returns an "Invalid Date" object whose `getTime()` is `NaN`. Check with `Number.isNaN(d.getTime())`.

**Q. Tricky interview question**

```javascript
// Tricky: what will each console.log print? (deterministic across time zones)
const d = new Date(2024, 0, 31);        // 31 January 2024, local midnight
d.setMonth(1);                          // change month to February; day 31 does not exist
console.log(d.getMonth());              // (1)
console.log(d.getDate());               // (2)

console.log(new Date(2024, 0, 1).getMonth());     // (3)
console.log(new Date(2024, 12, 1).getFullYear()); // (4)
```

**A.**

```
2                ← (1) February 31 overflows into March, so the month becomes March (index 2)
2                ← (2) 2024 is a leap year: Feb has 29 days, so Feb 31 = March 2
0                ← (3) month index 0 is January
2025             ← (4) month 12 overflows into January of the next year
```
Explanation: `setMonth(1)` does not refuse an invalid day. It rolls the date forward, and 31 February 2024 becomes 2 March 2024 (February has 29 days in a leap year). The `getMonth()` index for March is 2. Month 12 is not valid for a month index, so it rolls into January 2025. The months are zero-based, which is the most common source of confusion.

## [31. `this` Keyword](../01-basics/31-this-keyword.md)

**Q1. What is `this` in JavaScript and what determines its value?**

**A.** `this` refers to the execution context — the object "calling" the function. Its value is determined by **how** the function is invoked: (1) method call → the owning object, (2) regular function call → undefined (strict) / global, (3) constructor (`new`) → the new instance, (4) `call`/`apply`/`bind` → explicitly set, (5) arrow function → inherits from enclosing lexical scope.

**Q2. What is the difference between call, apply, and bind?**

**A.** All three explicitly set `this`. `call(thisArg, arg1, arg2)` — invokes immediately, arguments comma-separated. `apply(thisArg, [arg1, arg2])` — invokes immediately, arguments as array (useful for spreading). `bind(thisArg, arg1)` — returns a new permanently-bound function without calling it (useful for callbacks, event handlers, partial application).

**Q3. Why don't arrow functions have their own `this`?**

**A.** Arrow functions were designed for callbacks — to avoid the common bug of losing `this` in nested functions. Instead of having their own `this` (determined at call time), arrows inherit `this` from the surrounding lexical scope (determined at definition time). This makes them ideal for callbacks, `setTimeout`, `forEach`, and React event handlers inside class components.

**Q4. What is the "lost this" problem and how do you fix it?**

**A.** When you pass an object's method as a callback, it loses its binding to the object. `setTimeout(obj.method, 100)` — when called by setTimeout, `this` is no longer `obj`. Fix options: (1) Arrow function wrapper: `setTimeout(() => obj.method(), 100)`. (2) `.bind`: `setTimeout(obj.method.bind(obj), 100)`. (3) Arrow class fields (modern): `method = () => { ... }` — always bound to instance.

**Q5. How does `this` work in classes?**

**A.** In class constructors and methods, `this` refers to the instance. Regular class methods can lose `this` if passed as callbacks. Solutions: (1) Bind in constructor: `this.method = this.method.bind(this)`. (2) Arrow class fields: `method = () => {}` — auto-bound. Modern React class components use arrow fields for event handlers. In functional components, `this` is irrelevant — hooks replace it entirely.

**Q. Tricky interview question**

```javascript
const obj = {
  name: "Aditya",
  getName() { return this.name; },
  getArrow: () => this?.name,
};

const { getName, getArrow } = obj;

console.log(obj.getName());  // A
console.log(getName());      // B
console.log(obj.getArrow()); // C
console.log(getArrow());     // D
```

**A.**

```
"Aditya"   ← A: called on obj, this = obj
undefined  ← B: detached, this = undefined (strict), no .name
undefined  ← C: arrow, this = outer scope (not obj), this?.name = undefined
undefined  ← D: same — arrow always has outer this, not obj
```

## [32. JSON (parse, stringify)](../01-basics/32-json-parse-stringify.md)

**Q1. What is the difference between `JSON.parse` and `JSON.stringify`?**

**A.** `stringify` converts a JavaScript value to a JSON string (serialization). `parse` converts a JSON string back to a JavaScript value (deserialization).

**Q2. Which values are dropped or changed by `JSON.stringify`?**

**A.** Properties with `undefined`, functions and symbols are dropped. `NaN` and `Infinity` become `null`. `Date` becomes an ISO string through `toJSON`. `Map` and `Set` become `{}`. BigInt throws a TypeError.

**Q3. What is a replacer and a reviver?**

**A.** A replacer is the second argument of `stringify`; it transforms or removes values while writing. A reviver is the second argument of `parse`; it transforms values while reading, for example turning strings into Date objects.

**Q4. Why does `JSON.stringify` throw on circular references, and how do you handle them?**

**A.** A cycle would produce infinite output. The function throws a TypeError. Handle it with a replacer that tracks visited objects (a `WeakSet`), or avoid cycles in the data you send.

**Q5. Is `JSON.parse(JSON.stringify(obj))` a good deep copy?**

**A.** Only for plain data. It loses Date objects, undefined, functions, Map and Set. Use `structuredClone` when you need a faithful deep copy in modern Node and browsers.

**Q. Tricky interview question**

```javascript
// Tricky: what will each console.log print?
const data = {
  a: undefined,                                  // (1) property
  b: () => 1,                                    // (2) function property
  c: NaN,                                        // (3) special number
  d: new Map([[1, 2]]),                          // (4) Map object
  e: [undefined, () => 2],                       // (5) array with undefined and a function
};
console.log(JSON.stringify(data));

console.log(JSON.stringify("hi"), JSON.stringify(undefined), JSON.stringify(null)); // (6)
console.log(JSON.parse("1e3") + 1);                                              // (7)
console.log(JSON.stringify({ toJSON() { return { x: 1 }; } }));                  // (8)
```

**A.**

```
{"c":null,"d":{},"e":[null,null]}   ← (1)(2) a and b are dropped; (3) NaN -> null; (4) Map -> {}; (5) both array items -> null
"hi" undefined null                 ← (6) "hi" keeps its quotes; undefined is not a string, so it prints as undefined
1001                                ← (7) "1e3" is valid JSON for 1000, then + 1
{"x":1}                             ← (8) toJSON() is called and its result is serialized
```
Explanation: JSON has no `undefined`, functions, symbols, `NaN`, `Infinity` or `Map`. Object properties with these values are dropped or converted, but array items keep their position, so they become `null`. `JSON.stringify(undefined)` returns the value `undefined`, not a string. `toJSON` is a hook that lets an object choose its own JSON form, which is how `Date` produces its ISO string.

## [32. Prototypes and Prototype Chain](../01-basics/32-prototypes.md)

**Q1. What is the prototype chain?**

**A.** The prototype chain is a series of linked objects. Every JavaScript object has a hidden `[[Prototype]]` (accessible via `Object.getPrototypeOf()`). When you access a property, JavaScript looks at the object itself first, then checks `[[Prototype]]`, then its `[[Prototype]]`, continuing up the chain until `null` is reached (end of chain). This is how all objects inherit methods like `toString()`, `hasOwnProperty()`, etc. from `Object.prototype`.

**Q2. What is the difference between `prototype` and `__proto__`?**

**A.** `prototype` is a property of **constructor functions** — it's the object that will become the `[[Prototype]]` of all instances created with `new`. `__proto__` (or `Object.getPrototypeOf()`) is on every **instance** — it's the actual chain link pointing to the constructor's `prototype`. `Foo.prototype` is the object; `new Foo().__proto__` points to that same object.

**Q3. How do classes relate to prototypes?**

**A.** ES6 classes are syntactic sugar over the prototype system. `class Dog extends Animal {}` sets up `Dog.prototype`'s `[[Prototype]]` to `Animal.prototype`. `super()` calls the parent constructor. Methods defined in a class body go on the class's `prototype`, not on each instance — so all instances share the same method references (memory efficient). Under the hood, it's all prototype chains.

**Q4. What is the difference between `instanceof` and `typeof`?**

**A.** `typeof` returns a string type — works for primitives and functions but limited (null → "object", arrays → "object"). `instanceof` checks if an object's prototype chain includes the given constructor's `prototype` — `car instanceof Vehicle` returns true if `Vehicle.prototype` is anywhere in car's chain. Use `instanceof` for class/constructor checks, `Array.isArray()` for arrays, `typeof` for primitive type checks.

**Q5. What does `Object.create(null)` do and when would you use it?**

**A.** Creates an object with NO prototype (no `[[Prototype]]` chain, no `Object.prototype` methods). It has no `toString`, no `hasOwnProperty`, no `valueOf` — a truly clean slate. Use cases: (1) Pure hash maps/dictionaries with no risk of prototype pollution. (2) When iterating with `for...in` and you want no inherited properties. (3) Security-conscious code where `__proto__` attacks could be a concern.

**Q. Tricky interview question**

```javascript
function Animal(name) { this.name = name; }
Animal.prototype.type = "Animal";

const cat = new Animal("Tom");
cat.type = "Cat"; // own property

console.log(cat.type);                    // A
console.log(Object.getPrototypeOf(cat).type); // B
delete cat.type;
console.log(cat.type);                    // C
```

**A.**

```
"Cat"     ← A: own property shadows prototype
"Animal"  ← B: prototype still has "Animal"
"Animal"  ← C: own deleted, now prototype's "Animal" is visible
```

## [33. Classes and OOP in JavaScript](../01-basics/33-classes-oop.md)

**Q1. What are the pillars of OOP and how does JavaScript support them?**

**A.** (1) **Encapsulation** — private fields (`#field`) hide state, public methods expose behavior. (2) **Inheritance** — `extends` creates subclasses, `super` calls parent. (3) **Polymorphism** — override methods in subclasses; same interface, different behavior. (4) **Abstraction** — expose what's needed, hide complexity (simulate with Error throws for abstract methods). JavaScript supports all four, though some require patterns/conventions.

**Q2. What is the difference between static and instance methods?**

**A.** Instance methods** belong to each object created by the class — `this` refers to the instance. **Static methods** belong to the class itself (not instances) — accessed via `ClassName.method()`. Use static for: factory methods (create multiple types of instances), utility functions (stateless operations on inputs), class-level state (counters, caches). You can't call static methods on instances.

**Q3. What are private class fields and how are they different from convention?**

**A.** Private fields (`#field`) are a language-level feature — trying to access them outside the class throws a `SyntaxError`. Before `#`, developers used `_underscore` convention to signal "private" — but it's just a convention, the property is still accessible. `#` fields are truly private: no access, no reflection, completely hidden. They're also stored differently for security.

**Q4. What does `super` do?**

**A.** In a constructor: `super()` calls the parent class's constructor — mandatory before using `this` in a derived class. In a method: `super.method()` calls the parent class's version of a method — useful for extending behavior. `super.property` accesses parent properties. Always call `super()` first in derived constructors.

**Q5. When would you use a class vs a plain object vs a function in JavaScript?**

**A.** Class**: when you need multiple instances with shared behavior and state, inheritance, private fields, or clear OOP structure (services, models, custom errors). **Plain object**: one-off objects, configuration, data transfer objects — no methods needed. **Function**: pure utilities, React functional components, transformations without state. In modern React, functional components + hooks replace most class use cases.

**Q. Tricky interview question**

```javascript
class Counter {
  static count = 0;
  #value;

  constructor(initial = 0) {
    this.#value = initial;
    Counter.count++;
  }

  increment() { return ++this.#value; }

  static reset() { Counter.count = 0; }
}

const c1 = new Counter(5);
const c2 = new Counter(10);

c1.increment();
c1.increment();

console.log(c1.increment()); // A
console.log(Counter.count);  // B
// console.log(c1.#value);   // C
```

**A.**

```
8     ← A: 5 + increment + increment + increment = 8
2     ← B: two instances created (c1 and c2)
SyntaxError ← C: private field not accessible outside class
```

## [34. Error Handling — try/catch/finally, Custom Errors](../01-basics/34-error-handling.md)

**Q1. What is the difference between try/catch and `.catch()` on promises?**

**A.** Both catch errors, but in different contexts. `try/catch` works with `async/await` syntax — the `await` expression turns a rejected promise into a thrown error. `.catch()` is the Promise chain method. With async/await, `try/catch` is usually cleaner. Both can be combined: `try { await promise } catch (e) {}` is equivalent to `promise.catch(e => ...)`.

**Q2. What always executes in a try/catch/finally?**

**A.** `finally` always executes, regardless of whether an error was thrown, caught, or not. Even if `try` or `catch` has a `return` statement, `finally` runs before the function actually returns. If `finally` itself has a `return`, it **overrides** any return from `try` or `catch`. Use `finally` for cleanup that must happen regardless (close database connections, hide loading spinners, release resources).

**Q3. Why create custom error classes?**

**A.** Custom errors give you: (1) **Type checking** — `instanceof ValidationError` lets handlers respond specifically. (2) **Extra properties** — `statusCode`, `code`, `fields` for structured error info. (3) **Better names** — `error.name === "ValidationError"` vs "Error". (4) **Separation of concerns** — HTTP status codes stay in error class, not scattered throughout business logic. Centralized, consistent error handling.

**Q4. What is the difference between throwing an Error vs throwing a plain value?**

**A.** Always throw `Error` objects (or subclasses). Throwing a plain value like `throw "message"` or `throw { code: 404 }` loses: (1) Stack trace (the most valuable debugging info). (2) `name` property. (3) `instanceof` type checking. (4) Error tracking tools (Sentry, etc.) expect Error objects. Rule: always `throw new Error(...)` or custom error classes.

**Q5. How do you handle errors in a React component?**

**A.** (1) **Error Boundaries** — class components with `componentDidCatch` and `getDerivedStateFromError` — catches render-time errors in child components. (2) `try/catch` in event handlers and async functions. (3) Display error states with `useState`: `const [error, setError] = useState(null)`. (4) React Query / SWR handle async errors automatically with `isError`/`error` return values.

**Q. Tricky interview question**

```javascript
function riskyOp() {
  try {
    throw new Error("oops");
  } catch (e) {
    console.log("caught:", e.message);
    return "from catch";
  } finally {
    console.log("finally runs");
    // return "from finally"; // if uncommented, overrides catch return!
  }
}

console.log(riskyOp());
```

**A.**

```
"caught: oops"
"finally runs"
"from catch"
```
**Why:** `finally` runs BEFORE the `return "from catch"` completes. If `finally` had its own `return`, it would override the catch return.

## [34. typeof + instanceof](../01-basics/34b-typeof-and-instanceof.md)

**Q1. Why does `typeof null` return "object"?**

**A.** It is a bug from the first JavaScript implementation, where values were tagged with a type code and the code for objects was 0, which null matched. The bug was never fixed because it would break existing code. Check `null` with `=== null`.

**Q2. What does `typeof` return for a class and for a function?**

**A.** Both return `"function"`. Classes are special functions in JavaScript, so `typeof SomeClass` is `"function"`.

**Q3. How does `instanceof` work internally?**

**A.** It checks `Symbol.hasInstance` first. If it is not overridden, it walks the prototype chain of the left operand and looks for `Constructor.prototype`. If found, it returns `true`.

**Q4. When is `instanceof` unreliable?**

**A.** It fails across realms (iframes, `vm` contexts), because each realm has its own `Array` or `Error` constructor. It also fails when the prototype chain was changed with `Object.setPrototypeOf`. Use `Array.isArray` or a tag check from `Object.prototype.toString` in those cases.

**Q5. What is the difference between `typeof` and `instanceof`?**

**A.** `typeof` gives the primitive type name and cannot tell apart arrays, dates or custom classes, since they are all `"object"`. `instanceof` tells you which constructor built an object, but it does not work for primitives.

**Q. Tricky interview question**

```javascript
// Tricky: what will each console.log print? (non-strict script)
console.log(typeof null, typeof NaN, typeof []);     // (1)
console.log(typeof typeof 1);                        // (2)
console.log(null instanceof Object);                 // (3)
console.log([] instanceof Object, Object.create(null) instanceof Object); // (4)
console.log(typeof undeclaredVar === "undefined");   // (5)
```

**A.**

```
object number object      ← (1) null is the famous bug; NaN is a number; arrays are objects
string                    ← (2) typeof always returns a string, and typeof "x" is "string"
false                     ← (3) null is not an object, so it has no prototype chain
true false                ← (4) arrays inherit from Object; an object with no prototype does not
true                      ← (5) typeof does not throw for undeclared names
```
Explanation: `typeof NaN` is `"number"` because `NaN` is a special numeric value. `typeof typeof 1` evaluates `typeof 1` first, which gives `"number"`, and then `typeof "number"` gives `"string"`. `instanceof` needs an object on the left; `null` is not one, so the answer is `false`. `Object.create(null)` creates an object without `Object.prototype` in its chain, so `instanceof Object` is `false`, even though `typeof` says `"object"`.
