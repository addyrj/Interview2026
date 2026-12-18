# Output Questions Q&A

## Important scenario Q&A

**Q. A promise handler logs before a timer registered earlier. How would you explain the output?**

**A.** The current stack finishes first, then the microtask checkpoint runs before the next timer task. Draw the queues and account for any work scheduled inside the handler.

## [Q001. var Hoisting Output](../../js-practice/01-output-questions/001-var-hoisting.md)

**Q.**

What will the following code print?

```javascript
console.log(a);
var a = 5;
console.log(a);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// What JavaScript actually sees (after hoisting):
var a;           // Step 1: declaration hoisted to top, value = undefined
console.log(a);  // Step 2: prints undefined (declaration exists, no value yet)
a = 5;           // Step 3: assignment stays in original position
console.log(a);  // Step 4: prints 5

// ============================================
// TEST CASES
// ============================================

console.log(a);  // Expected: undefined
var a = 5;
console.log(a);  // Expected: 5
```

JavaScript's compiler scans code before running it. It hoists `var` declarations (not values) to the top of their function/global scope. So `a` exists but is `undefined` before the assignment.
हिंदी: Compiler पहले सब `var` declarations ऊपर ले जाता है — value `undefined` रहती है assignment तक।

## [Q002. let Hoisting + TDZ Output](../../js-practice/01-output-questions/002-let-hoisting-tdz.md)

**Q.**

What will the following code print? (No try/catch — predict the behavior)

```javascript
console.log(a);
let a = 5;
console.log(a);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// What actually happens:
// Step 1: 'a' is hoisted into TDZ (exists but NOT accessible)
// Step 2: console.log(a) — tries to access 'a' which is in TDZ
// Step 3: ❌ ReferenceError: Cannot access 'a' before initialization
// Step 4: Code stops — line 3 never runs

console.log(a);  // ❌ ReferenceError: Cannot access 'a' before initialization
let a = 5;
console.log(a);  // Never reached

// ============================================
// TEST CASES — Correct way to use let
// ============================================

let b = 10;
console.log(b);  // Expected: 10 ✅

// TDZ exists even in same block:
{
  // console.log(c);  // ❌ TDZ — ReferenceError
  let c = 20;
  console.log(c);    // Expected: 20 ✅
}
```

`let` and `const` are hoisted to the top of their BLOCK scope (not function/global). Unlike `var`, they are NOT initialized — they're in TDZ. Any access before the declaration line = ReferenceError.
हिंदी: `let` block scope में hoist होती है पर initialized नहीं — TDZ में access = ReferenceError।

## [Q003. const Hoisting Output](../../js-practice/01-output-questions/003-const-hoisting.md)

**Q.**

What will the following code print?

```javascript
try {
  console.log(PI);
} catch (e) {
  console.log(e.name);
}
const PI = 3.14;
console.log(PI);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: PI is hoisted but uninitialized (TDZ)
// Step 2: Accessing PI before declaration throws ReferenceError
// Step 3: After the declaration line, PI is usable

try {
  console.log(PI);          // TDZ access -> throws
} catch (e) {
  console.log(e.name);      // prints the error type
}
const PI = 3.14;            // initialization happens here
console.log(PI);            // now accessible

// ============================================
// TEST CASES
// ============================================

const obj = { a: 1 };       // const object
obj.a = 2;                  // mutation is allowed
console.log(obj.a);         // Expected: 2

try {
  PI = 3.15;                // reassigning const
} catch (e) {
  console.log(e.name);      // Expected: TypeError
}

// Overall output:
// ReferenceError
// 3.14
// 2
// TypeError
```

const is hoisted to the top of its block but not initialized, so the TDZ applies. Once initialized it cannot be reassigned, though object contents can change.
हिंदी: const को दोबारा assign नहीं कर सकते (TypeError), पर object के अंदर की value बदल सकते हैं।

## [Q004. Function Hoisting Output](../../js-practice/01-output-questions/004-function-hoisting.md)

**Q.**

What will the following code print?

```javascript
console.log(greet());
function greet() { return 'Hello'; }

console.log(typeof expr);
try { expr(); } catch (e) { console.log(e.name); }
var expr = function () {};
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: greet (declaration) is fully hoisted, callable early
// Step 2: expr (var) is hoisted as undefined
// Step 3: calling undefined as a function -> TypeError

console.log(greet());                // declaration works before its line
function greet() { return 'Hello'; } // fully hoisted function

console.log(typeof expr);            // var hoisted as undefined
try {
  expr();                            // undefined is not a function
} catch (e) {
  console.log(e.name);               // prints the error type
}
var expr = function () {};           // assigned only at this line

// ============================================
// TEST CASES
// ============================================

console.log(typeof greet);           // Expected: function
console.log(typeof expr);            // Expected: function (assigned by now)

// Overall output:
// Hello
// undefined
// TypeError
// function
// function
```

During the creation phase, declarations are stored in memory with their body, while `var` only gets undefined. The expression is assigned later at runtime.
हिंदी: Declaration पहले से memory में पूरा मिलता है, expression run होने पर ही assign होता है।

## [Q005. Hoisting Mixed Output](../../js-practice/01-output-questions/005-hoisting-mixed.md)

**Q.**

What will the following code print?

```javascript
console.log(a);
console.log(typeof foo);
console.log(typeof bar);
var a = 1;
function foo() {}
var foo = 5;
var bar = function () {};
console.log(foo);
try { console.log(c); } catch (e) { console.log(e.name); }
let c = 3;
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: foo (function) hoisted with body; var foo does not reset it
// Step 2: a and bar are hoisted as undefined
// Step 3: foo = 5 runs later and overwrites the function

console.log(a);               // var hoisted -> undefined
console.log(typeof foo);      // function wins at hoisting time
console.log(typeof bar);      // var + expression -> undefined
var a = 1;                    // assigned now
function foo() {}             // hoisted declaration
var foo = 5;                  // runtime assignment overwrites foo
var bar = function () {};     // assigned now
console.log(foo);             // foo is now 5
try {
  console.log(c);             // let in TDZ
} catch (e) {
  console.log(e.name);        // error type
}
let c = 3;                    // initialized here

// ============================================
// TEST CASES
// ============================================

console.log(a);               // Expected: 1
console.log(typeof bar);      // Expected: function

// Overall output:
// undefined
// function
// undefined
// 5
// ReferenceError
// 1
// function
```

Hoisting happens in the creation phase: functions first, then var as undefined. Assignments only take effect when execution reaches their line.
हिंदी: Hoisting creation phase में होती है, assignment तभी होता है जब execution उस line पर पहुँचे।

## [Q006. Closure in Loop (var) Output](../../js-practice/01-output-questions/006-closure-loop-var.md)

**Q.**

What will the following code print?

```javascript
for (var i = 0; i < 3; i++) {
  setTimeout(function() {
    console.log(i);
  }, 1000);
}
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

for (var i = 0; i < 3; i++) {
  setTimeout(function() {
    console.log(i);  // All three see i = 3 (loop finished before callbacks run)
  }, 1000);
}

// ============================================
// OUTPUT (after 1 second):
// ============================================

// Expected: 3
//           3
//           3
// NOT: 0, 1, 2

// WHY: var is function-scoped, so there's ONE i shared across all callbacks
// Loop runs: i=0,1,2,3 (exits at 3)
// All 3 timeouts fire after 1 sec → i is now 3 → all print 3
```

`var` creates ONE `i` in the outer function scope — not one per iteration. The closures all close over the same `i` reference. The loop finishes before any setTimeout fires, so `i` is already 3.
हिंदी: `var` से एक ही `i` बनती है — loop finish होने पर 3 हो जाती है, सब setTimeout 3 print करते हैं।

## [Q007. Closure in Loop (let) Output](../../js-practice/01-output-questions/007-closure-loop-let.md)

**Q.**

What will the following code print?

```javascript
const fns = [];
for (let i = 0; i < 3; i++) {
  fns.push(() => i);
}
console.log(fns.map(f => f()));
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: each iteration gets its own block-scoped i
// Step 2: each arrow function closes over that iteration's i
// Step 3: calling them later returns 0, 1, 2

const fns = [];                    // holds the closures
for (let i = 0; i < 3; i++) {      // let -> new i per iteration
  fns.push(() => i);               // captures this iteration's i
}
console.log(fns.map(f => f()));    // call each closure

// ============================================
// TEST CASES
// ============================================

console.log(fns[0]());             // Expected: 0
console.log(fns[1]());             // Expected: 1
console.log(fns[2]());             // Expected: 2

// Overall output:
// [ 0, 1, 2 ]
// 0
// 1
// 2
```

For `let` in a for loop, the engine copies the binding into a new scope on each iteration. Closures therefore keep different variables, not one shared one.
हिंदी: let loop में हर बार नया scope बनता है, इसलिए closure अलग-अलग i याद रखता है।

## [Q008. setTimeout + Closure Output](../../js-practice/01-output-questions/008-settimeout-closure.md)

**Q.**

What will the following code print?

```javascript
function outer() {
  let count = 0;
  setTimeout(() => console.log('timeout', count), 0);
  count++;
  count++;
}
outer();
console.log('sync');
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: outer() schedules a timer, then increments count twice
// Step 2: 'sync' prints (call stack still running)
// Step 3: timer fires later and reads count = 2

function outer() {
  let count = 0;                                     // variable in closure
  setTimeout(() => console.log('timeout', count), 0); // runs after sync code
  count++;                                           // count = 1
  count++;                                           // count = 2
}
outer();                                             // schedule timer
console.log('sync');                                 // prints first

// ============================================
// TEST CASES
// ============================================

function make() {
  let n = 10;                                        // captured variable
  const show = () => n;                              // closure reads n live
  n = 20;                                            // change after creating closure
  return show;                                       // return closure
}
console.log(make()());                               // Expected: 20

// Overall output:
// sync
// 20
// timeout 2
```

The callback keeps a reference to `count` in its lexical scope. The timer runs only after the stack is empty, by which time count is already 2.
हिंदी: Callback बाद में चलता है, तब तक count 2 हो चुका होता है, इसलिए "timeout 2" print होता है।

## [Q009. setTimeout + var Output](../../js-practice/01-output-questions/009-settimeout-var.md)

**Q.**

What will the following code print?

```javascript
for (var i = 0; i < 3; i++) {
  setTimeout(() => console.log(i), i * 10);
}
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: loop finishes synchronously, i becomes 3
// Step 2: three timers (0ms, 10ms, 20ms) were scheduled
// Step 3: each reads the shared i -> 3

for (var i = 0; i < 3; i++) {                 // single shared i
  setTimeout(() => console.log(i), i * 10);   // delay uses i at schedule time
}

// ============================================
// TEST CASES
// ============================================

console.log(i);                               // Expected: 3 (var leaks out of loop)

// Overall output:
// 3
// 3
// 3
// 3
```
(The first 3 comes from the test line, since it is synchronous; the last three come from the timers.)

The loop ends before any timer fires, leaving the shared `i` at 3. All closures read that same variable.
हिंदी: Loop पहले खत्म हो जाता है, फिर timers चलते हैं और सब उसी एक i (=3) को पढ़ते हैं।

## [Q010. setTimeout + let Output](../../js-practice/01-output-questions/010-settimeout-let.md)

**Q.**

What will the following code print?

```javascript
for (let i = 0; i < 3; i++) {
  setTimeout(() => console.log(i), (3 - i) * 10);
}
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: i=0 -> delay 30ms, i=1 -> delay 20ms, i=2 -> delay 10ms
// Step 2: each callback keeps its own i
// Step 3: shortest delay fires first -> 2, 1, 0

for (let i = 0; i < 3; i++) {                     // new i per iteration
  setTimeout(() => console.log(i), (3 - i) * 10); // delay shrinks as i grows
}

// ============================================
// TEST CASES
// ============================================

for (let j = 0; j < 3; j++) {                     // same delay for all
  setTimeout(() => console.log('same', j), 100);  // same delay -> creation order
}

// Overall output:
// 2
// 1
// 0
// same 0
// same 1
// same 2
```

Each closure holds its own `i`, so values are correct (0, 1, 2). Order depends only on delay; equal delays run in the order they were scheduled.
हिंदी: Values सही रहती हैं, order सिर्फ delay से तय होता है; same delay हो तो scheduling order चलता है।

## [Q011. Promise Output Order](../../js-practice/01-output-questions/011-promise-output-order.md)

**Q.**

What will the following code print, and in what order?

```javascript
console.log('1');

setTimeout(() => console.log('2'), 0);

Promise.resolve().then(() => console.log('3'));

console.log('4');
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

console.log('1');             // Step 1: sync → prints immediately

setTimeout(() => {
  console.log('2');           // Step 4: macrotask queue (fires after microtasks)
}, 0);

Promise.resolve().then(() => {
  console.log('3');           // Step 3: microtask queue (runs before macrotasks)
});

console.log('4');             // Step 2: sync → prints immediately

// ============================================
// OUTPUT ORDER:
// ============================================

// 1   ← sync
// 4   ← sync
// 3   ← microtask (Promise.then)
// 2   ← macrotask (setTimeout)
```

Call stack runs all synchronous code first (1, 4). When stack is empty, JS drains the microtask queue (Promise callbacks) completely before moving to macrotask queue (setTimeout). setTimeout(0) doesn't mean "run now" — it means "run after current microtasks."
हिंदी: Sync code → microtask queue (Promise) → macrotask queue (setTimeout) — यही exact order है।

## [Q012. async/await Output Order](../../js-practice/01-output-questions/012-async-await-output.md)

**Q.**

What will the following code print, and in what order?

```javascript
async function main() {
  console.log('1');
  
  await Promise.resolve();
  
  console.log('2');
}

console.log('3');
main();
console.log('4');
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

async function main() {
  console.log('1');        // runs synchronously (part of main() call)
  
  await Promise.resolve(); // PAUSE — return control to caller
  
  console.log('2');        // resumes as microtask after call stack is empty
}

console.log('3');  // sync — runs before main()
main();            // starts main() synchronously until await
console.log('4');  // sync — runs after main() pauses at await

// ============================================
// OUTPUT:
// ============================================
// 3   ← sync (before main())
// 1   ← sync inside main() (before await)
// 4   ← sync (after main() pauses)
// 2   ← microtask (after call stack empty)

// EXECUTION FLOW:
// 1. console.log('3')           → prints 3
// 2. main() called              → enters function synchronously
// 3. console.log('1')           → prints 1
// 4. await Promise.resolve()    → schedules '2' as microtask, returns to caller
// 5. console.log('4')           → prints 4
// 6. call stack empty           → event loop picks up microtask
// 7. console.log('2')           → prints 2
```

`main()` is called synchronously — it prints '1' then hits `await`. `await` pauses the async function and returns control to the outer code, which prints '4'. When the call stack is clear, the microtask (code after `await`) runs, printing '2'.
हिंदी: `main()` sync start होता है, '1' print करता है, `await` पर pause होता है, '4' print होती है, फिर '2'।

## [Q013. Promise + setTimeout Order](../../js-practice/01-output-questions/013-promise-settimeout-order.md)

**Q.**

What will the following code print, and in what order?

```javascript
console.log('A');
setTimeout(() => console.log('B'), 0);
Promise.resolve()
  .then(() => {
    console.log('C');
    setTimeout(() => console.log('D'), 0);
  })
  .then(() => console.log('E'));
setTimeout(() => console.log('F'), 0);
console.log('G');
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: sync -> A, G
// Step 2: microtasks -> C (queues timer D), then E
// Step 3: macrotasks in queue order -> B, F, D

console.log('A');                                 // sync
setTimeout(() => console.log('B'), 0);            // macrotask #1
Promise.resolve()                                 // resolved promise
  .then(() => {
    console.log('C');                             // microtask
    setTimeout(() => console.log('D'), 0);        // macrotask #3 (queued late)
  })
  .then(() => console.log('E'));                  // next microtask
setTimeout(() => console.log('F'), 0);            // macrotask #2
console.log('G');                                 // sync

// ============================================
// TEST CASES
// ============================================

// Output order:
// A
// G
// C
// E
// B
// F
// D
```

Microtasks (C, E) drain fully before any timer. D is created inside a microtask, so it lands in the timer queue after B and F.
हिंदी: D बाद में queue हुआ इसलिए B और F के बाद चलता है।

## [Q014. process.nextTick Order](../../js-practice/01-output-questions/014-process-nexttick-order.md)

**Q.**

What will the following Node.js (CommonJS) code print?

```javascript
console.log('start');
setTimeout(() => console.log('timeout'), 0);
Promise.resolve().then(() => console.log('promise'));
process.nextTick(() => console.log('nextTick'));
console.log('end');
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: sync -> start, end
// Step 2: nextTick queue -> nextTick
// Step 3: promise microtasks -> promise, then timers -> timeout

console.log('start');                              // sync
setTimeout(() => console.log('timeout'), 0);       // macrotask (timers phase)
Promise.resolve().then(() => console.log('promise')); // microtask
process.nextTick(() => console.log('nextTick'));   // runs before promises
console.log('end');                                // sync

// ============================================
// TEST CASES
// ============================================

// Output order:
// start
// end
// nextTick
// promise
// timeout
```

After the current operation, Node empties the nextTick queue first, then the promise microtask queue, then moves to the event loop phases. (In ES modules the order of nextTick vs promise flips at top level.)
हिंदी: Order है: sync, nextTick, Promise, फिर timers।

## [Q015. setImmediate Order](../../js-practice/01-output-questions/015-setimmediate-order.md)

**Q.**

In Node.js, what is the order of `setTimeout(0)` and `setImmediate` when both are scheduled inside an I/O callback?

```javascript
const fs = require('fs');
fs.readFile(__filename, () => {
  setTimeout(() => console.log('timeout'), 0);
  setImmediate(() => console.log('immediate'));
});
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: readFile callback runs in the poll phase
// Step 2: next phase is "check" -> setImmediate callbacks run
// Step 3: loop wraps around to "timers" -> timeout runs

const fs = require('fs');                          // file system module
fs.readFile(__filename, () => {                    // I/O callback (poll phase)
  setTimeout(() => console.log('timeout'), 0);     // timers phase (next loop)
  setImmediate(() => console.log('immediate'));    // check phase (right after poll)
});

// ============================================
// TEST CASES
// ============================================

console.log('sync');                               // sync always first

// Output order:
// sync
// immediate
// timeout
```

Event loop phases: timers -> poll -> check -> timers. From inside poll, check comes before the next timers phase. From the main module the order is non-deterministic.
हिंदी: Phases का order timers, poll, check है, इसलिए poll के बाद immediate पहले आता है।

## [Q016. Microtask vs Macrotask Order](../../js-practice/01-output-questions/016-microtask-vs-macrotask.md)

**Q.**

What will the following code print?

```javascript
setTimeout(() => console.log('macro 1'), 0);
setTimeout(() => console.log('macro 2'), 0);
queueMicrotask(() => {
  console.log('micro 1');
  queueMicrotask(() => console.log('micro 3'));
});
queueMicrotask(() => console.log('micro 2'));
console.log('sync');
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: sync code -> 'sync'
// Step 2: drain microtasks: micro 1, micro 2, then newly added micro 3
// Step 3: run macrotasks one by one: macro 1, macro 2

setTimeout(() => console.log('macro 1'), 0);       // macrotask
setTimeout(() => console.log('macro 2'), 0);       // macrotask
queueMicrotask(() => {                             // microtask A
  console.log('micro 1');                          // runs first among micros
  queueMicrotask(() => console.log('micro 3'));    // appended to the same queue
});
queueMicrotask(() => console.log('micro 2'));      // microtask B
console.log('sync');                               // sync

// ============================================
// TEST CASES
// ============================================

// Output order:
// sync
// micro 1
// micro 2
// micro 3
// macro 1
// macro 2
```

The queue is FIFO: micro 2 was queued before micro 3, so it runs first. The loop only moves on when the microtask queue is empty.
हिंदी: Queue FIFO है, micro 3 बाद में जुड़ा इसलिए micro 2 के बाद चलता है।

## [Q017. Event Loop Order (Mixed)](../../js-practice/01-output-questions/017-event-loop-mixed.md)

**Q.**

What will the following Node.js (CommonJS) code print?

```javascript
console.log('1');
setTimeout(() => console.log('2'), 0);
new Promise((res) => { console.log('3'); res(); }).then(() => console.log('4'));
(async () => { console.log('5'); await null; console.log('6'); })();
process.nextTick(() => console.log('7'));
console.log('8');
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: sync -> 1, 3 (executor is sync), 5 (before await), 8
// Step 2: nextTick -> 7, then microtasks in queue order -> 4, 6
// Step 3: timer -> 2

console.log('1');                                  // sync
setTimeout(() => console.log('2'), 0);             // macrotask
new Promise((res) => {                             // executor runs synchronously
  console.log('3');                                // sync
  res();                                           // schedules .then
}).then(() => console.log('4'));                   // microtask #1
(async () => {
  console.log('5');                                // sync part of async fn
  await null;                                      // rest becomes microtask #2
  console.log('6');                                // after await
})();
process.nextTick(() => console.log('7'));          // before promise microtasks
console.log('8');                                  // sync

// ============================================
// TEST CASES
// ============================================

// Output order:
// 1
// 3
// 5
// 8
// 7
// 4
// 6
// 2
```

Promise executors and async functions run synchronously until the first `await`. Then Node drains nextTick, then promise jobs in FIFO order, then timers.
हिंदी: await तक async function sync चलता है; उसके बाद nextTick, microtasks, फिर timers।

## [Q018. `this` in Regular Function Output](../../js-practice/01-output-questions/018-this-regular-function.md)

**Q.**

What will the following code print?

```javascript
const obj = {
  name: 'Arjun',
  greet: function() {
    console.log(this.name);
  }
};

obj.greet();

const fn = obj.greet;
fn();
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

const obj = {
  name: 'Arjun',
  greet: function() {
    console.log(this.name);
  }
};

obj.greet();   // this = obj (method call — object before the dot)
               // Output: 'Arjun'

const fn = obj.greet;  // Just copying the function reference
fn();          // this = undefined (strict mode) or window (non-strict)
               // In browser non-strict: this.name = window.name = ''
               // In Node.js / strict: TypeError: Cannot read 'name' of undefined

// ============================================
// OUTPUT:
// ============================================

// obj.greet() → 'Arjun'
// fn()        → '' (browser) or TypeError (strict/Node)
```

`this` in regular functions is the object that CALLS the function. `obj.greet()` — `obj` is calling, so `this = obj`. `fn()` — no object calling, so `this = global/undefined`.
हिंदी: `obj.greet()` में `obj` call कर रहा है → `this = obj`; `fn()` में कोई object नहीं → `this = undefined`।

## [Q019. this in Arrow Function](../../js-practice/01-output-questions/019-this-arrow-function.md)

**Q.**

What will the following code print (Node.js CommonJS)?

```javascript
const obj = {
  name: 'Aditya',
  regular() { return this.name; },
  arrow: () => this === module.exports,
  nested() { const inner = () => this.name; return inner(); },
};
console.log(obj.regular());
console.log(obj.arrow());
console.log(obj.nested());
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: regular() is a method -> this = obj
// Step 2: arrow is defined at module level -> this = module.exports (not obj)
// Step 3: inner arrow inside nested() inherits nested's this = obj

const obj = {
  name: 'Aditya',                                  // property
  regular() { return this.name; },                 // this = obj
  arrow: () => this === module.exports,            // this from module scope
  nested() {
    const inner = () => this.name;                 // inherits this from nested
    return inner();                                // this = obj
  },
};

// ============================================
// TEST CASES
// ============================================

console.log(obj.regular());                        // Expected: Aditya
console.log(obj.arrow());                          // Expected: true
console.log(obj.nested());                         // Expected: Aditya
```

`this` in an arrow is fixed at definition time by lexical scope, not by how it is called. At module top level in CommonJS that is `module.exports`.
हिंदी: Arrow में this define होने की जगह से तय होता है, call करने के तरीके से नहीं।

## [Q020. this in Class Method](../../js-practice/01-output-questions/020-this-class-method.md)

**Q.**

What will the following code print?

```javascript
class Btn {
  constructor() { this.label = 'OK'; }
  click() { return this.label; }
}
const b = new Btn();
console.log(b.click());
const f = b.click;
try { console.log(f()); } catch (e) { console.log(e.name); }
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: b.click() -> this = b -> 'OK'
// Step 2: const f = b.click detaches the method
// Step 3: f() has no owner -> this undefined -> TypeError

class Btn {
  constructor() { this.label = 'OK'; }             // instance property
  click() { return this.label; }                   // depends on call site
}
const b = new Btn();                               // create instance
console.log(b.click());                            // called on b
const f = b.click;                                 // detached reference
try {
  console.log(f());                                // this is undefined
} catch (e) {
  console.log(e.name);                             // error type
}

// ============================================
// TEST CASES
// ============================================

const g = b.click.bind(b);                         // bind fixes this
console.log(g());                                  // Expected: OK

// Overall output:
// OK
// TypeError
// OK
```

`this` is decided by how a function is called, not where it is defined. A bare call `f()` in strict mode gives `this = undefined`, so `this.label` throws.
हिंदी: this इस पर निर्भर है कि function कैसे call हुआ; अकेले f() call में this undefined होता है।

## [Q021. this in setTimeout](../../js-practice/01-output-questions/021-this-in-settimeout.md)

**Q.**

What will the following code print (Node.js)?

```javascript
const obj = {
  name: 'A',
  run() {
    setTimeout(function () { console.log(this.name); }, 0);
    setTimeout(() => console.log(this.name), 0);
    setTimeout(function () { console.log(this.name); }.bind(this), 0);
  },
};
obj.run();
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: regular callback -> this is the Timeout object (window in browsers)
// Step 2: arrow callback -> inherits run's this = obj
// Step 3: bind(this) forces this = obj

const obj = {
  name: 'A',                                       // property
  run() {
    setTimeout(function () {
      console.log(this.name);                      // Timeout object has no name
    }, 0);
    setTimeout(() => console.log(this.name), 0);   // lexical this -> obj
    setTimeout(function () {
      console.log(this.name);                      // bound to obj
    }.bind(this), 0);
  },
};
obj.run();                                         // schedule all three

// ============================================
// TEST CASES
// ============================================

// Output order (timers fire in creation order):
// undefined
// A
// A
```

Timers invoke callbacks as plain functions, so `this` is not obj. Arrow functions take `this` from `run`, and `bind` fixes it explicitly. In browsers the first one reads `window.name` (usually an empty string).
हिंदी: Browser में पहला callback window.name पढ़ता है (अक्सर खाली string), Node में undefined।

## [Q022. this in Event Listener](../../js-practice/01-output-questions/022-this-in-event-listener.md)

**Q.**

What will the following code print (Node.js EventEmitter, same rule as DOM)?

```javascript
const { EventEmitter } = require('events');
const em = new EventEmitter();
em.id = 'emitter';
em.on('x', function () { console.log(this === em, this.id); });
em.on('x', () => console.log(this === em));
em.emit('x');
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: emit calls each listener with this = emitter
// Step 2: regular function uses that this -> true, 'emitter'
// Step 3: arrow ignores it and uses module-level this -> false

const { EventEmitter } = require('events');       // import emitter class
const em = new EventEmitter();                     // create emitter
em.id = 'emitter';                                 // custom property
em.on('x', function () {
  console.log(this === em, this.id);               // this = em
});
em.on('x', () => console.log(this === em));        // this = module.exports
em.emit('x');                                      // fire event

// ============================================
// TEST CASES
// ============================================

// Output:
// true emitter
// false
//
// In the browser: button.addEventListener('click', function () {
//   console.log(this === event.currentTarget); // true
// });
```

Event systems call listeners with `this` set to the target (DOM: `event.currentTarget`). Arrow functions cannot receive a different `this`, so they stay lexical.
हिंदी: DOM में regular listener का this वही element होता है; arrow function में यह नहीं बदलता।

## [Q023. call / apply / bind Output](../../js-practice/01-output-questions/023-call-apply-bind-output.md)

**Q.**

What will the following code print?

```javascript
function intro(greet, punct) { return `${greet}, ${this.name}${punct}`; }
const u = { name: 'Ravi' };
console.log(intro.call(u, 'Hi', '!'));
console.log(intro.apply(u, ['Hello', '?']));
const b = intro.bind(u, 'Hey');
console.log(b('.'));
console.log(b.call({ name: 'Other' }, '!'));
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: call(u, a, b) -> runs now with this = u
// Step 2: apply(u, [a, b]) -> same, args as array
// Step 3: bind(u, a) -> new fn; this fixed, 'Hey' preset; later call can't change this

function intro(greet, punct) {
  return `${greet}, ${this.name}${punct}`;         // uses this.name
}
const u = { name: 'Ravi' };                        // target object

console.log(intro.call(u, 'Hi', '!'));             // args one by one
console.log(intro.apply(u, ['Hello', '?']));       // args as array
const b = intro.bind(u, 'Hey');                    // partial application + this
console.log(b('.'));                               // punct = '.'
console.log(b.call({ name: 'Other' }, '!'));       // this stays Ravi

// ============================================
// TEST CASES
// ============================================

// Output:
// Hi, Ravi!
// Hello, Ravi?
// Hey, Ravi.
// Hey, Ravi!
```

A bound function ignores a new `this` from call/apply, but extra arguments are still passed after the preset ones. So the last line prints "Ravi", not "Other".
हिंदी: Bound function का this बदला नहीं जा सकता, इसलिए आखिरी line में "Other" नहीं, "Ravi" आता है।

## [Q024. Prototype Chain Output](../../js-practice/01-output-questions/024-prototype-chain-output.md)

**Q.**

What will the following code print?

```javascript
function Animal() {}
Animal.prototype.speak = function () { return 'sound'; };
function Dog() {}
Dog.prototype = Object.create(Animal.prototype);
Dog.prototype.constructor = Dog;
const d = new Dog();
console.log(d.speak());
console.log(d.hasOwnProperty('speak'));
console.log(Object.getPrototypeOf(d) === Dog.prototype);
console.log(Object.getPrototypeOf(Object.prototype));
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: d.speak not on d -> not on Dog.prototype -> found on Animal.prototype
// Step 2: hasOwnProperty checks only d itself -> false
// Step 3: d's prototype is Dog.prototype; chain ends at null

function Animal() {}                               // base constructor
Animal.prototype.speak = function () {             // shared method
  return 'sound';
};
function Dog() {}                                  // child constructor
Dog.prototype = Object.create(Animal.prototype);   // link chain
Dog.prototype.constructor = Dog;                   // restore constructor
const d = new Dog();                               // instance

// ============================================
// TEST CASES
// ============================================

console.log(d.speak());                                    // Expected: sound
console.log(d.hasOwnProperty('speak'));                    // Expected: false
console.log(Object.getPrototypeOf(d) === Dog.prototype);   // Expected: true
console.log(Object.getPrototypeOf(Object.prototype));      // Expected: null
```

`new Dog()` sets d's hidden prototype to `Dog.prototype`, which itself inherits from `Animal.prototype`. `speak` is found two links up, but it is not d's own property.
हिंदी: speak दो level ऊपर Animal.prototype में मिलता है, d की अपनी property नहीं है।

## [Q025. instanceof Output](../../js-practice/01-output-questions/025-instanceof-output.md)

**Q.**

What will the following code print?

```javascript
class A {}
class B extends A {}
const b = new B();
console.log(b instanceof B, b instanceof A, b instanceof Object);
console.log('str' instanceof String, new String('s') instanceof String);
console.log(Object.create(null) instanceof Object);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: chain of b: B.prototype -> A.prototype -> Object.prototype
// Step 2: primitive 'str' has no chain -> false; wrapper object -> true
// Step 3: Object.create(null) has no chain at all -> false

class A {}                                         // base class
class B extends A {}                               // child class
const b = new B();                                 // instance

// ============================================
// TEST CASES
// ============================================

console.log(b instanceof B, b instanceof A, b instanceof Object); // Expected: true true true
console.log('str' instanceof String);              // Expected: false
console.log(new String('s') instanceof String);    // Expected: true
console.log(Object.create(null) instanceof Object); // Expected: false
console.log([] instanceof Array, [] instanceof Object); // Expected: true true
```

instanceof walks the left side's prototype chain looking for the right side's `.prototype`. A null-prototype object has no chain, and primitives are not objects.
हिंदी: instanceof chain में ढूँढता है; null-prototype object या primitive के पास chain नहीं होती, इसलिए false।

## [Q026. typeof Output (Tricky)](../../js-practice/01-output-questions/026-typeof-tricky.md)

**Q.**

What will the following code print?

```javascript
console.log(typeof null);
console.log(typeof NaN);
console.log(typeof []);
console.log(typeof function () {});
console.log(typeof undeclaredVar);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: typeof null is a legacy bug -> "object"
// Step 2: NaN is a special Number value -> "number"
// Step 3: arrays are objects; functions get their own "function" label
// Step 4: typeof on an undeclared variable is safe -> "undefined"

console.log(typeof null);            // null is a known JS bug, reports "object"
console.log(typeof NaN);             // NaN is of Number type
console.log(typeof []);              // arrays are objects
console.log(typeof function () {});  // functions are callable objects, label "function"
console.log(typeof undeclaredVar);   // no ReferenceError with typeof

// ============================================
// TEST CASES
// ============================================

console.log(typeof typeof 1);        // Expected: string   (typeof returns a string)
console.log(typeof 10n);             // Expected: bigint
console.log(typeof Symbol());        // Expected: symbol
console.log(typeof new String('a')); // Expected: object   (wrapper object, not primitive)

// ============================================
// OUTPUT:
// ============================================
// object
// number
// object
// function
// undefined
// string
// bigint
// symbol
// object
```

`typeof null` returns "object" because of an original JS implementation bug that was never fixed. Arrays have no special label, so use `Array.isArray`. `typeof` is the only operator that does not throw on undeclared names.
हिंदी: null का "object" एक पुराना bug है, array check के लिए Array.isArray use करो।

## [Q027. `==` vs `===` Output (Tricky)](../../js-practice/01-output-questions/027-double-triple-equals.md)

**Q.**

What will the following code print?

```javascript
console.log(0 == false);
console.log(0 === false);
console.log('' == false);
console.log(null == undefined);
console.log(null === undefined);
console.log(NaN == NaN);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

console.log(0 == false);        // true  ← false coerces to 0; 0 == 0
console.log(0 === false);       // false ← number vs boolean — different types

console.log('' == false);       // true  ← '' → 0, false → 0; 0 == 0
console.log(null == undefined); // true  ← special case: null == undefined is true
console.log(null === undefined); // false ← different types (null vs undefined)
console.log(NaN == NaN);        // false ← NaN is NEVER equal to anything, even itself

// ============================================
// OUTPUT:
// ============================================
// true
// false
// true
// true
// false
// false
```

`==` coercion rules: boolean → number (false→0, true→1); string → number; null == undefined is a special spec exception. `NaN` is the only value in JS that's not equal to itself — use `Number.isNaN()` to check.
हिंदी: `==` में boolean → number convert होता है; null==undefined special case है; NaN खुद से कभी equal नहीं।

## [Q028. null == undefined Output](../../js-practice/01-output-questions/028-null-equals-undefined.md)

**Q.**

What will the following code print?

```javascript
console.log(null == undefined);
console.log(null === undefined);
console.log(null == 0);
console.log(null >= 0);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: == treats null and undefined as equal (special rule)
// Step 2: === compares types too, so they differ
// Step 3: null == 0 is false (null only equals undefined/null with ==)
// Step 4: >= converts null to 0 numerically, so 0 >= 0 is true

console.log(null == undefined);  // special rule -> true
console.log(null === undefined); // different types -> false
console.log(null == 0);          // no coercion to number for == -> false
console.log(null >= 0);          // null becomes 0 -> true

// ============================================
// TEST CASES
// ============================================

console.log(null > 0);           // Expected: false (0 > 0)
console.log(undefined == 0);     // Expected: false
console.log(undefined >= 0);     // Expected: false (undefined -> NaN)
console.log(null == false);      // Expected: false

// ============================================
// OUTPUT:
// ============================================
// true
// false
// false
// true
// false
// false
// false
// false
```

The spec has a dedicated rule: `null == undefined` is true and neither equals anything else under `==`. Relational comparison uses ToNumber, so null becomes 0 but undefined becomes NaN.
हिंदी: == में null/undefined सिर्फ आपस में बराबर हैं, लेकिन >= में null → 0 और undefined → NaN बनता है।

## [Q029. NaN Comparison Output](../../js-practice/01-output-questions/029-nan-comparison.md)

**Q.**

What will the following code print?

```javascript
console.log(NaN === NaN);
console.log(NaN == NaN);
console.log(Number.isNaN(NaN));
console.log(isNaN('hello'));
console.log(Number.isNaN('hello'));
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: NaN === NaN is false (IEEE 754 rule)
// Step 2: NaN == NaN is also false
// Step 3: Number.isNaN(NaN) -> true (strict check)
// Step 4: isNaN('hello') coerces 'hello' to NaN -> true
// Step 5: Number.isNaN('hello') -> false (a string is not NaN)

console.log(NaN === NaN);             // false: NaN never equals itself
console.log(NaN == NaN);              // false: same for loose equality
console.log(Number.isNaN(NaN));       // true: real NaN
console.log(isNaN('hello'));          // true: coerces string to NaN
console.log(Number.isNaN('hello'));   // false: no coercion

// ============================================
// TEST CASES
// ============================================

console.log(Object.is(NaN, NaN));     // Expected: true
console.log([NaN].includes(NaN));     // Expected: true  (SameValueZero)
console.log([NaN].indexOf(NaN));      // Expected: -1    (uses ===)
console.log(0 / 0);                   // Expected: NaN

// ============================================
// OUTPUT:
// ============================================
// false
// false
// true
// true
// false
// true
// true
// -1
// NaN
```

IEEE 754 defines NaN as unordered, so any comparison with it is false. `Object.is` and `includes` use different equality algorithms that treat NaN as equal to NaN.
हिंदी: IEEE rule के कारण NaN कभी equal नहीं होता; Object.is और includes इसे equal मानते हैं।

## [Q030. Type Coercion Output (Tricky)](../../js-practice/01-output-questions/030-type-coercion.md)

**Q.**

What will the following expressions output? These are classic JS type coercion traps asked in interviews.

```javascript
console.log(1 + '2');
console.log('3' - 1);
console.log(true + true);
console.log([] + []);
console.log([] + {});
console.log({} + []);
console.log(+'');
console.log(+null);
console.log(+undefined);
console.log(+false);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

console.log(1 + '2');      // '12'   — number + string = string concat
console.log('3' - 1);      // 2      — '-' is arithmetic: '3' → 3, then 3-1=2
console.log(true + true);  // 2      — true → 1, 1+1=2
console.log([] + []);      // ''     — [].toString()='', ''+''=''
console.log([] + {});      // '[object Object]'  — {}→'[object Object]'
console.log({} + []);      // 0      — {} as statement (empty block)! +[] = +''/'' = 0
                            // BUT: ({}) + [] = '[object Object]' (if {} is expression)
console.log(+'');           // 0      — unary + converts '' to 0
console.log(+null);         // 0      — null → 0
console.log(+undefined);    // NaN    — undefined → NaN
console.log(+false);        // 0      — false → 0, true → 1

// More tricky:
console.log(null + 1);     // 1      — null → 0
console.log(undefined + 1);// NaN    — undefined → NaN
console.log('' + 0);       // '0'    — '' is string, so concat
console.log(0 + '');       // '0'    — '' is string, so concat
console.log(1 - '2');      // -1     — '-' is arithmetic: '2' → 2
console.log('5' * '3');    // 15     — '*' is arithmetic: both convert to number
console.log(true + false); // 1      — true→1, false→0
```

`+` converts to primitive: if either side is a string, do string concat; otherwise numeric add. `-`, `*`, `/` are always numeric — they coerce both operands to numbers. `[]` converts to `''`, `{}` converts to `'[object Object]'`.
हिंदी: `+` में string होने पर concatenate होता है; arithmetic operators हमेशा numeric convert करते हैं।

## [Q031. String + Number Output](../../js-practice/01-output-questions/031-string-plus-number.md)

**Q.**

What will the following code print?

```javascript
console.log('5' + 3);
console.log('5' - 3);
console.log(1 + 2 + '3');
console.log('1' + 2 + 3);
console.log('5' * '2');
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: '5' + 3 -> string involved, concatenate -> '53'
// Step 2: '5' - 3 -> minus forces numbers -> 2
// Step 3: 1 + 2 + '3' -> (1+2)=3 first, then '3'+'3' -> '33'
// Step 4: '1' + 2 + 3 -> '12' then '123'
// Step 5: '5' * '2' -> both converted -> 10

console.log('5' + 3);        // concatenation -> "53"
console.log('5' - 3);        // numeric subtraction -> 2
console.log(1 + 2 + '3');    // left to right: 3 + '3' -> "33"
console.log('1' + 2 + 3);    // left to right: '12' + 3 -> "123"
console.log('5' * '2');      // numeric multiplication -> 10

// ============================================
// TEST CASES
// ============================================

console.log(+'5' + 3);       // Expected: 8   (unary + converts to number)
console.log('5' + - '2');    // Expected: 5-2  (unary minus makes -2, then concat)
console.log('b' + 'a' + +'a' + 'a'); // Expected: baNaNa

// ============================================
// OUTPUT:
// ============================================
// 53
// 2
// 33
// 123
// 10
// 8
// 5-2
// baNaNa
```

The `+` operator calls ToPrimitive and, if any operand is a string, does string concatenation. Other arithmetic operators always use ToNumber. Order of evaluation matters: `1 + 2 + '3'` adds first.
हिंदी: + पर string दिखे तो concat, बाकी operators number बनाते हैं और गणना बाएँ से दाएँ होती है।

## [Q032. Object + String Output](../../js-practice/01-output-questions/032-object-plus-string.md)

**Q.**

What will the following code print?

```javascript
const obj = { a: 1 };
console.log(obj + 'x');
console.log(`${obj}`);
console.log([1, 2] + 'x');
console.log({ toString() { return 'custom'; } } + '!');
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: ToPrimitive calls valueOf() -> returns object itself (not primitive)
// Step 2: Falls back to toString() -> "[object Object]"
// Step 3: Arrays override toString() -> join(',') -> "1,2"
// Step 4: Custom toString is used when defined

const obj = { a: 1 };                                  // plain object
console.log(obj + 'x');                                // "[object Object]x"
console.log(`${obj}`);                                 // template literal uses toString
console.log([1, 2] + 'x');                             // "1,2x"
console.log({ toString() { return 'custom'; } } + '!'); // "custom!"

// ============================================
// TEST CASES
// ============================================

const money = { valueOf() { return 100; }, toString() { return 'rupees'; } }; // both defined
console.log(money + 1);        // Expected: 101     (valueOf wins for +)
console.log(`${money}`);       // Expected: rupees  (template prefers toString)
console.log(String(money));    // Expected: rupees

// ============================================
// OUTPUT:
// ============================================
// [object Object]x
// [object Object]
// 1,2x
// custom!
// 101
// rupees
// rupees
```

ToPrimitive tries `valueOf` first (for the default hint) and `toString` second. Template literals and `String()` use the string hint, so `toString` runs first.
हिंदी: + में पहले valueOf चलता है, जबकि template literal और String() में पहले toString चलता है।

## [Q033. [] + [] Output](../../js-practice/01-output-questions/033-array-plus-array.md)

**Q.**

What will the following code print?

```javascript
console.log([] + []);
console.log(typeof ([] + []));
console.log([1] + [2]);
console.log([] + 1);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: [] -> valueOf returns the array (not primitive)
// Step 2: toString() -> join(',') -> "" for empty array
// Step 3: "" + "" = "" (an empty string)
// Step 4: [1] -> "1", [2] -> "2", so "12"

console.log([] + []);            // "" + "" -> empty string (prints blank line)
console.log(typeof ([] + []));   // result is a string -> "string"
console.log([1] + [2]);          // "1" + "2" -> "12"
console.log([] + 1);             // "" + 1 -> "1"

// ============================================
// TEST CASES
// ============================================

console.log([1, 2] + [3]);       // Expected: 1,23
console.log([] + null);          // Expected: null
console.log(([] + []).length);   // Expected: 0

// ============================================
// OUTPUT:
// ============================================
// (empty line)
// string
// 12
// 1
// 1,23
// null
// 0
```

`+` converts both operands to primitives; arrays yield strings through `Array.prototype.toString`. An empty array joins to "", so the sum is an empty string, not 0 or an array.
हिंदी: + दोनों को primitive में बदलता है; array का toString join करता है, इसलिए नतीजा string आता है।

## [Q034. [] + {} Output](../../js-practice/01-output-questions/034-array-plus-object.md)

**Q.**

What will the following code print?

```javascript
console.log([] + {});
console.log(typeof ([] + {}));
console.log([] + {} + 1);
console.log([1, 2] + {});
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: [] -> toString -> ""
// Step 2: {} -> toString -> "[object Object]"
// Step 3: "" + "[object Object]" -> "[object Object]"
// Step 4: further + 1 appends "1"

console.log([] + {});            // "" + "[object Object]"
console.log(typeof ([] + {}));   // always a string
console.log([] + {} + 1);        // "[object Object]" + 1 -> "[object Object]1"
console.log([1, 2] + {});        // "1,2" + "[object Object]"

// ============================================
// TEST CASES
// ============================================

console.log(String([] + {}).length); // Expected: 15
console.log({} + {});                // Expected: [object Object][object Object]
console.log([] + {} === '[object Object]'); // Expected: true

// ============================================
// OUTPUT:
// ============================================
// [object Object]
// string
// [object Object]1
// 1,2[object Object]
// 15
// [object Object][object Object]
// true
```

Neither operand is a primitive, so both go through ToPrimitive and become strings. Since the result is a string concatenation, the final type is always "string".
हिंदी: दोनों operands string में बदलते हैं, इसलिए नतीजा हमेशा string होता है।

## [Q035. {} + [] Output](../../js-practice/01-output-questions/035-object-plus-array.md)

**Q.**

What will the following code print? (Think about expression vs statement position.)

```javascript
console.log({} + []);
console.log(({}) + []);
const x = {} + [];
console.log(x);
console.log(eval('{} + []'));
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: inside console.log(...) {} is an object literal (expression)
// Step 2: {} -> "[object Object]", [] -> "" -> concatenated
// Step 3: eval('{} + []') parses {} as a block, leaving +[] -> 0

console.log({} + []);            // expression -> "[object Object]"
console.log(({}) + []);          // parentheses force expression -> same
const x = {} + [];               // right side of = is an expression
console.log(x);                  // "[object Object]"
console.log(eval('{} + []'));    // statement start: block + (+[]) -> 0

// ============================================
// TEST CASES
// ============================================

console.log(+[]);                // Expected: 0   (unary plus: "" -> 0)
console.log(typeof ({} + []));   // Expected: string
console.log(eval('({}) + []'));  // Expected: [object Object]

// ============================================
// OUTPUT:
// ============================================
// [object Object]
// [object Object]
// [object Object]
// 0
// 0
// string
// [object Object]
```

The parser decides by position: at statement start `{` opens a block, elsewhere it starts an object literal. Unary `+[]` converts "" to 0, which is why the REPL shows 0.
हिंदी: Parser position देखता है; statement की शुरुआत में { block होता है, इसलिए REPL में 0 दिखता है।

## [Q036. Truthy / Falsy Output](../../js-practice/01-output-questions/036-truthy-falsy.md)

**Q.**

Which of these print "truthy"?

```javascript
const values = [0, '', '0', [], {}, null, undefined, NaN, -1, ' '];
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: put sample values in an array
// Step 2: loop through them
// Step 3: use Boolean(value) to check truthiness

const values = [0, '', '0', [], {}, null, undefined, NaN, -1, ' ']; // test values

values.forEach((v) => {                                // iterate each value
  console.log(JSON.stringify(v), Boolean(v) ? 'truthy' : 'falsy'); // print label
});

// ============================================
// TEST CASES
// ============================================

console.log(Boolean('false'));  // Expected: true  (non-empty string)
console.log(Boolean(0n));       // Expected: false (BigInt zero)
console.log(!!document_like()); // Expected: true  (function returns object)
function document_like() { return {}; } // helper returning an object

// ============================================
// OUTPUT:
// ============================================
// 0 falsy
// "" falsy
// "0" truthy
// [] truthy
// {} truthy
// null falsy
// undefined falsy
// null falsy      <- NaN prints "null" via JSON.stringify
// -1 truthy
// " " truthy
// true
// false
// true
```

`Boolean(v)` applies the ToBoolean rule: only the fixed falsy list returns false. Objects and arrays are always truthy, even when empty. Note JSON.stringify(NaN) prints "null" and JSON.stringify(undefined) prints undefined.
हिंदी: Boolean() fixed falsy list देखता है; खाली array/object भी truthy ही होते हैं।

## [Q037. Short Circuit Output](../../js-practice/01-output-questions/037-short-circuit.md)

**Q.**

What will the following code print?

```javascript
console.log(0 || 'a');
console.log(1 && 'b');
console.log(null && console.log('never'));
console.log('' || null || 0);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: 0 is falsy, so || moves on and returns 'a'
// Step 2: 1 is truthy, so && moves on and returns 'b'
// Step 3: null is falsy, && stops and returns null (console.log never runs)
// Step 4: all falsy for ||, so the LAST value 0 is returned

console.log(0 || 'a');                    // 'a'
console.log(1 && 'b');                    // 'b'
console.log(null && console.log('never')); // null (right side skipped)
console.log('' || null || 0);             // 0 (last operand)

// ============================================
// TEST CASES
// ============================================

const name = '';                          // empty name
console.log(name || 'Guest');             // Expected: Guest
const user = { profile: { age: 20 } };    // sample object
console.log(user && user.profile && user.profile.age); // Expected: 20
console.log(true || console.log('skip')); // Expected: true

// ============================================
// OUTPUT:
// ============================================
// a
// b
// null
// 0
// Guest
// 20
// true
```

Logical operators return an operand, not a boolean, and stop evaluating once the result is decided. This enables default values (`||`) and guard checks (`&&`).
हिंदी: Logical operators boolean नहीं, असली operand लौटाते हैं और नतीजा तय होते ही रुक जाते हैं।

## [Q038. Nullish Coalescing Output](../../js-practice/01-output-questions/038-nullish-coalescing.md)

**Q.**

What will the following code print?

```javascript
console.log(null ?? 'default');
console.log(0 ?? 'default');
console.log('' ?? 'default');
console.log(undefined ?? null ?? 'last');
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: null is nullish -> fallback 'default'
// Step 2: 0 is not nullish -> keeps 0
// Step 3: '' is not nullish -> keeps ''
// Step 4: undefined -> go right; null -> go right; 'last'

console.log(null ?? 'default');            // 'default'
console.log(0 ?? 'default');               // 0
console.log('' ?? 'default');              // '' (prints an empty line)
console.log(undefined ?? null ?? 'last');  // 'last'

// ============================================
// TEST CASES
// ============================================

console.log(false ?? true);                // Expected: false
console.log(0 || 'fallback');              // Expected: fallback (|| differs)
let a;                                     // undefined variable
a ??= 5;                                   // assign only if nullish
console.log(a);                            // Expected: 5

// ============================================
// OUTPUT:
// ============================================
// default
// 0
// (empty line)
// last
// false
// fallback
// 5
```

`??` checks only for null/undefined, while `||` checks for any falsy value. This avoids bugs when valid values like 0 or an empty string are provided.
हिंदी: ?? सिर्फ null/undefined देखता है, इसलिए 0 और खाली string जैसे valid values नहीं खोते।

## [Q039. Optional Chaining Output](../../js-practice/01-output-questions/039-optional-chaining.md)

**Q.**

What will the following code print?

```javascript
const user = { profile: null, greet() { return 'hi'; }, tags: ['js'] };
console.log(user.profile?.name);
console.log(user.address?.city);
console.log(user.greet?.());
console.log(user.missing?.());
console.log(user.tags?.[0]);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: profile is null -> chain stops -> undefined
// Step 2: address is undefined -> chain stops -> undefined
// Step 3: greet exists -> called -> 'hi'
// Step 4: missing is undefined -> call skipped -> undefined
// Step 5: tags exists -> index 0 -> 'js'

const user = { profile: null, greet() { return 'hi'; }, tags: ['js'] }; // sample object
console.log(user.profile?.name);   // undefined (profile is null)
console.log(user.address?.city);   // undefined (address missing)
console.log(user.greet?.());       // hi (method exists)
console.log(user.missing?.());     // undefined (method missing, no call)
console.log(user.tags?.[0]);       // js (array index access)

// ============================================
// TEST CASES
// ============================================

try {
  console.log(user.profile.name);  // no ?. -> throws TypeError
} catch (e) {
  console.log(e instanceof TypeError); // Expected: true
}
console.log(user.profile?.a.b.c);  // Expected: undefined (whole chain short-circuits)
console.log(user.profile?.name ?? 'Anonymous'); // Expected: Anonymous

// ============================================
// OUTPUT:
// ============================================
// undefined
// undefined
// hi
// undefined
// js
// true
// undefined
// Anonymous
```

When the value before `?.` is null/undefined, the rest of the chain is skipped entirely. Only null/undefined trigger it; other falsy values (0, "") continue normally.
हिंदी: null/undefined मिलते ही पूरी chain रुक जाती है; 0 या "" पर नहीं रुकती।

## [Q040. Spread Operator Output](../../js-practice/01-output-questions/040-spread-operator.md)

**Q.**

What will the following code print?

```javascript
const a = { x: 1, nested: { y: 2 } };
const b = { ...a, x: 9 };
b.nested.y = 99;
console.log(a.x, a.nested.y);
console.log([...'hi'], [...[1, 2], ...[3]]);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: b copies a's keys, then x is overridden to 9
// Step 2: a.x stays 1 (top-level primitive copied by value)
// Step 3: nested is shared by reference, so changing b.nested changes a.nested
// Step 4: strings and arrays spread into individual elements

const a = { x: 1, nested: { y: 2 } };       // original object
const b = { ...a, x: 9 };                   // shallow copy with x overridden
b.nested.y = 99;                            // mutates the SHARED nested object
console.log(a.x, a.nested.y);               // 1 99
console.log([...'hi'], [...[1, 2], ...[3]]); // [ 'h', 'i' ] [ 1, 2, 3 ]

// ============================================
// TEST CASES
// ============================================

console.log({ ...{ a: 1 }, ...{ a: 2 } });  // Expected: { a: 2 }
console.log(Math.max(...[3, 7, 5]));        // Expected: 7
console.log({ ...null, ...undefined });     // Expected: {}

// ============================================
// OUTPUT:
// ============================================
// 1 99
// [ 'h', 'i' ] [ 1, 2, 3 ]
// { a: 2 }
// 7
// {}
```

Spread creates a new top-level container but copies nested references as-is. Primitive values are independent; objects inside are shared. Last-wins ordering decides duplicate keys.
हिंदी: Top-level नया बनता है पर अंदर के objects का reference वही रहता है, इसलिए a भी बदल जाता है।

## [Q041. Rest Parameter Output](../../js-practice/01-output-questions/041-rest-parameter.md)

**Q.**

What will the following code print?

```javascript
function sum(first, ...rest) {
  console.log(first, rest, rest.length);
}
sum(1, 2, 3, 4);
sum(1);
sum();
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: first takes the first argument
// Step 2: ...rest collects everything after it into an array
// Step 3: if nothing remains, rest is [] (never undefined)

function sum(first, ...rest) {              // rest must be last
  console.log(first, rest, rest.length);    // show all three
}
sum(1, 2, 3, 4);  // 1 [ 2, 3, 4 ] 3
sum(1);           // 1 [] 0
sum();            // undefined [] 0

// ============================================
// TEST CASES
// ============================================

const total = (...nums) => nums.reduce((a, b) => a + b, 0); // sum any count
console.log(total(1, 2, 3));            // Expected: 6
console.log(total());                   // Expected: 0
console.log(sum.length);                // Expected: 1 (rest is not counted)
const [head, ...tail] = [10, 20, 30];   // rest in destructuring
console.log(head, tail);                // Expected: 10 [ 20, 30 ]

// ============================================
// OUTPUT:
// ============================================
// 1 [ 2, 3, 4 ] 3
// 1 [] 0
// undefined [] 0
// 6
// 0
// 1
// 10 [ 20, 30 ]
```

Rest builds a genuine Array, so map/reduce work directly, unlike the old `arguments` object. It does not count toward `function.length`.
हिंदी: Rest असली Array देता है, इसलिए map/reduce सीधे चलते हैं, जो arguments object में नहीं होता।

## [Q042. Destructuring Output](../../js-practice/01-output-questions/042-destructuring.md)

**Q.**

What will the following code print?

```javascript
const { a, b = 5, c: renamed = 7 } = { a: 1, c: undefined };
const [x, , y = 3, ...z] = [10, 20, undefined, 40, 50];
console.log(a, b, renamed);
console.log(x, y, z);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: a = 1 from the object
// Step 2: b missing -> default 5
// Step 3: c is undefined -> default 7, stored as `renamed`
// Step 4: array: x=10, skip 20, y undefined -> default 3, z gets the rest

const { a, b = 5, c: renamed = 7 } = { a: 1, c: undefined }; // object destructuring
const [x, , y = 3, ...z] = [10, 20, undefined, 40, 50];      // array destructuring
console.log(a, b, renamed); // 1 5 7
console.log(x, y, z);       // 10 3 [ 40, 50 ]

// ============================================
// TEST CASES
// ============================================

const { p = 1 } = { p: null };        // null is NOT undefined
console.log(p);                       // Expected: null
let m = 1, n = 2;                     // two variables
[m, n] = [n, m];                      // swap without temp
console.log(m, n);                    // Expected: 2 1
const { length } = 'hello';           // destructure a string
console.log(length);                  // Expected: 5
const { u: { v } } = { u: { v: 'deep' } }; // nested pattern
console.log(v);                       // Expected: deep

// ============================================
// OUTPUT:
// ============================================
// 1 5 7
// 10 3 [ 40, 50 ]
// null
// 2 1
// 5
// deep
```

Patterns mirror the data shape; each target is assigned the matching value. Defaults trigger only for `undefined`, so `null`, 0 and "" are kept.
हिंदी: Pattern data की shape से मेल खाता है; null, 0 या "" पर default नहीं लगता।

## [Q043. Default Parameter Output](../../js-practice/01-output-questions/043-default-parameter.md)

**Q.**

What will the following code print?

```javascript
function f(a, b = a * 2, c = []) {
  c.push(a);
  return [a, b, c];
}
console.log(f(1));
console.log(f(1, null));
console.log(f(1, undefined, [0]));
console.log(f(2));
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: f(1) -> b = 1*2 = 2, c = new [] -> [1]
// Step 2: f(1, null) -> null is NOT undefined, b stays null
// Step 3: f(1, undefined, [0]) -> b default 2, c is the passed array
// Step 4: f(2) -> c is a fresh [] again (not shared)

function f(a, b = a * 2, c = []) { // defaults evaluated per call
  c.push(a);                       // mutate c
  return [a, b, c];                // return all
}
console.log(f(1));                 // [ 1, 2, [ 1 ] ]
console.log(f(1, null));           // [ 1, null, [ 1 ] ]
console.log(f(1, undefined, [0])); // [ 1, 2, [ 0, 1 ] ]
console.log(f(2));                 // [ 2, 4, [ 2 ] ]

// ============================================
// TEST CASES
// ============================================

console.log(f.length);             // Expected: 1 (counts params before first default)
try {
  (function (x = y, y = 1) {})();  // y used before init
} catch (e) {
  console.log(e.name);             // Expected: ReferenceError
}
console.log((function (x = 5) { return x; })(undefined)); // Expected: 5

// ============================================
// OUTPUT:
// ============================================
// [ 1, 2, [ 1 ] ]
// [ 1, null, [ 1 ] ]
// [ 1, 2, [ 0, 1 ] ]
// [ 2, 4, [ 2 ] ]
// 1
// ReferenceError
// 5
```

Default expressions run at call time, not definition time, so `[]` is new each call (unlike Python). They sit in a TDZ-like scope, so a default cannot use a later parameter.
हिंदी: Default call के समय evaluate होता है, इसलिए हर बार नया [] मिलता है और बाद वाला parameter पहले use नहीं हो सकता।

## [Q044. Generator Output](../../js-practice/01-output-questions/044-generator-output.md)

**Q.**

What will the following code print?

```javascript
function* gen() {
  const x = yield 1;
  console.log('x =', x);
  const y = yield x * 2;
  return x + y;
}
const g = gen();
console.log(g.next('ignored'));
console.log(g.next(10));
console.log(g.next(5));
console.log(g.next());
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: first next() runs to `yield 1` (argument ignored)
// Step 2: next(10) -> x = 10, logs, runs to `yield 20`
// Step 3: next(5) -> y = 5, returns 15 and finishes
// Step 4: next() after finish -> { value: undefined, done: true }

function* gen() {                   // generator function
  const x = yield 1;                // pause, later receives value
  console.log('x =', x);            // runs after 2nd next()
  const y = yield x * 2;            // pause with 20
  return x + y;                     // final return value
}
const g = gen();                    // creates iterator, runs nothing yet
console.log(g.next('ignored'));     // { value: 1, done: false }
console.log(g.next(10));            // logs "x = 10" then { value: 20, done: false }
console.log(g.next(5));             // { value: 15, done: true }
console.log(g.next());              // { value: undefined, done: true }

// ============================================
// TEST CASES
// ============================================

function* count() { yield 1; yield 2; yield 3; }  // simple generator
console.log([...count()]);                        // Expected: [ 1, 2, 3 ]
const it = count();                               // new iterator
it.next();                                        // consume 1
console.log(it.return(99));                       // Expected: { value: 99, done: true }

// ============================================
// OUTPUT:
// ============================================
// { value: 1, done: false }
// x = 10
// { value: 20, done: false }
// { value: 15, done: true }
// { value: undefined, done: true }
// [ 1, 2, 3 ]
// { value: 99, done: true }
```

Calling a generator returns an iterator without running the body. Each `next(v)` resumes from the last `yield`, which evaluates to `v`. `return` marks done: true.
हिंदी: Generator call करने पर body नहीं चलती; हर next() अगले yield तक चलाता है।

## [Q045. Symbol Output](../../js-practice/01-output-questions/045-symbol-output.md)

**Q.**

What will the following code print?

```javascript
const s1 = Symbol('id');
const s2 = Symbol('id');
const obj = { [s1]: 1, name: 'A' };
console.log(s1 === s2);
console.log(Object.keys(obj));
console.log(JSON.stringify(obj));
console.log(Symbol.for('k') === Symbol.for('k'));
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: two Symbol('id') calls make two different symbols -> false
// Step 2: Object.keys ignores symbol keys -> ['name']
// Step 3: JSON.stringify skips symbol keys
// Step 4: Symbol.for uses a global registry -> same symbol -> true

const s1 = Symbol('id');                       // unique symbol
const s2 = Symbol('id');                       // another unique symbol
const obj = { [s1]: 1, name: 'A' };            // symbol as computed key
console.log(s1 === s2);                        // false
console.log(Object.keys(obj));                 // [ 'name' ]
console.log(JSON.stringify(obj));              // {"name":"A"}
console.log(Symbol.for('k') === Symbol.for('k')); // true (global registry)

// ============================================
// TEST CASES
// ============================================

console.log(Object.getOwnPropertySymbols(obj).length); // Expected: 1
console.log(obj[s1]);                                  // Expected: 1
console.log(s1.toString());                            // Expected: Symbol(id)
console.log(s1.description);                           // Expected: id
try {
  console.log(s1 + '');                                // implicit string conversion
} catch (e) {
  console.log(e.name);                                 // Expected: TypeError
}

// ============================================
// OUTPUT:
// ============================================
// false
// [ 'name' ]
// {"name":"A"}
// true
// 1
// 1
// Symbol(id)
// id
// TypeError
```

Symbols are unique primitives whose description is only a label. Because they are skipped by normal enumeration, they suit hidden or collision-free property keys. `Symbol.for` shares symbols through a registry.
हिंदी: Symbol unique primitive है; enumeration में नहीं आता, इसलिए hidden keys के लिए सही है।

## [Q046. Map vs Object Output](../../js-practice/01-output-questions/046-map-vs-object.md)

**Q.**

What will the following code print?

```javascript
const obj = {};
const map = new Map();
const k1 = { id: 1 };
const k2 = { id: 2 };
obj[k1] = 'one';
obj[k2] = 'two';
map.set(k1, 'one');
map.set(k2, 'two');
console.log(Object.keys(obj).length, map.size);
console.log(obj[k1], map.get(k1));
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: obj[k1] -> key "[object Object]" = 'one'
// Step 2: obj[k2] -> same key, overwritten with 'two'
// Step 3: Map keeps k1 and k2 as separate keys
// Step 4: obj[k1] reads the overwritten value 'two'

const obj = {};                      // plain object
const map = new Map();               // Map
const k1 = { id: 1 };                // object key 1
const k2 = { id: 2 };                // object key 2
obj[k1] = 'one';                     // stored under "[object Object]"
obj[k2] = 'two';                     // overwrites same key
map.set(k1, 'one');                  // separate entry
map.set(k2, 'two');                  // separate entry
console.log(Object.keys(obj).length, map.size); // 1 2
console.log(obj[k1], map.get(k1));              // two one

// ============================================
// TEST CASES
// ============================================

const m = new Map([[1, 'a'], ['1', 'b']]);   // number and string keys differ
console.log(m.size);                         // Expected: 2
const o = { 1: 'a' };                        // number key becomes string
console.log(o['1'], Object.keys(o));         // Expected: a [ '1' ]
console.log(new Map([[NaN, 'x']]).get(NaN)); // Expected: x
console.log([...new Map([['b', 1], ['a', 2]]).keys()]); // Expected: [ 'b', 'a' ]

// ============================================
// OUTPUT:
// ============================================
// 1 2
// two one
// 2
// a [ '1' ]
// x
// [ 'b', 'a' ]
```

Property keys on objects pass through ToPropertyKey (string). Map uses SameValueZero, so object identity, numbers vs strings and even NaN work as distinct keys. Map also has `.size` and guaranteed insertion order.
हिंदी: Object keys string बनती हैं, Map identity से compare करता है और उसमें .size भी मिलता है।

## [Q047. Set Output](../../js-practice/01-output-questions/047-set-output.md)

**Q.**

What will the following code print?

```javascript
const s = new Set([1, 1, '1', NaN, NaN, {}, {}, [], []]);
console.log(s.size);
console.log([...new Set('aabbc')].join(''));
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: 1 appears twice -> one entry
// Step 2: '1' is a different type -> separate entry
// Step 3: NaN twice -> one entry (SameValueZero)
// Step 4: {} and {} are different references -> 2 entries; [] same -> 2 entries
// Step 5: count = 1, '1', NaN, {}, {}, [], [] = 7

const s = new Set([1, 1, '1', NaN, NaN, {}, {}, [], []]); // build set
console.log(s.size);                          // 7
console.log([...new Set('aabbc')].join(''));  // abc

// ============================================
// TEST CASES
// ============================================

const a = new Set([1, 2, 3]);                 // set A
const b = new Set([2, 3, 4]);                 // set B
console.log([...a].filter((x) => b.has(x)));  // Expected: [ 2, 3 ] (intersection)
console.log([...new Set([...a, ...b])]);      // Expected: [ 1, 2, 3, 4 ] (union)
console.log(new Set([0, -0]).size);           // Expected: 1 (0 and -0 equal)
const ref = {};                               // one shared reference
console.log(new Set([ref, ref]).size);        // Expected: 1

// ============================================
// OUTPUT:
// ============================================
// 7
// abc
// [ 2, 3 ]
// [ 1, 2, 3, 4 ]
// 1
// 1
```

Set uses SameValueZero: primitives compare by value, objects by reference. That is why NaN dedupes but `{}` literals never do. Set also preserves insertion order.
हिंदी: Primitives value से और objects reference से compare होते हैं, इसलिए {} duplicate नहीं हटते।

## [Q048. WeakMap Output](../../js-practice/01-output-questions/048-weakmap-output.md)

**Q.**

What will the following code print?

```javascript
const wm = new WeakMap();
const key = { id: 1 };
wm.set(key, 'secret');
console.log(wm.get(key), wm.has(key), wm.has({ id: 1 }));
try {
  wm.set('str', 1);
} catch (e) {
  console.log(e.name);
}
console.log(wm.size);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: set/get by the exact same object reference works
// Step 2: a different object literal {id:1} is a different key -> false
// Step 3: primitive key (string) throws TypeError
// Step 4: WeakMap has no size property -> undefined

const wm = new WeakMap();                          // create WeakMap
const key = { id: 1 };                             // object key
wm.set(key, 'secret');                             // store private data
console.log(wm.get(key), wm.has(key), wm.has({ id: 1 })); // secret true false
try {
  wm.set('str', 1);                                // invalid key
} catch (e) {
  console.log(e.name);                             // TypeError
}
console.log(wm.size);                              // undefined

// ============================================
// TEST CASES
// ============================================

console.log(typeof wm[Symbol.iterator]);           // Expected: undefined (not iterable)
console.log(wm.delete(key), wm.has(key));          // Expected: true false

const priv = new WeakMap();                        // private data pattern
class User {
  constructor(name) { priv.set(this, { name }); }  // hide data outside the class
  getName() { return priv.get(this).name; }        // read private data
}
console.log(new User('Aditya').getName());         // Expected: Aditya

// ============================================
// OUTPUT:
// ============================================
// secret true false
// TypeError
// undefined
// undefined
// true false
// Aditya
```

WeakMap holds keys weakly: once no other reference to the key object exists, the entry can be collected. Because collection timing is unpredictable, size and iteration are not exposed.
हिंदी: Key का कोई और reference न बचे तो entry GC हो जाती है, इसलिए size और iteration नहीं दिए गए।

## [Q049. delete Operator Output](../../js-practice/01-output-questions/049-delete-operator.md)

**Q.**

What will the following code print?

```javascript
const obj = { a: 1, b: 2 };
console.log(delete obj.a, obj);
const arr = [1, 2, 3];
delete arr[1];
console.log(arr, arr.length);
var x = 10;
console.log(delete x, x);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: delete obj.a removes the key and returns true
// Step 2: delete arr[1] leaves an empty slot, length stays 3
// Step 3: variables declared with var/let/const are non-configurable -> false

const obj = { a: 1, b: 2 };            // sample object
console.log(delete obj.a, obj);        // true { b: 2 }
const arr = [1, 2, 3];                 // sample array
delete arr[1];                         // creates a hole
console.log(arr, arr.length);          // [ 1, <1 empty item>, 3 ] 3
var x = 10;                            // declared variable
console.log(delete x, x);              // false 10 (in a CommonJS module too)

// ============================================
// TEST CASES
// ============================================

console.log(delete obj.nothing);       // Expected: true (missing key is fine)
const frozen = Object.freeze({ k: 1 }); // frozen object
console.log(delete frozen.k);          // Expected: false (silent in sloppy mode)
console.log(frozen.k);                 // Expected: 1
const s = [1, 2, 3];                   // use splice for real removal
s.splice(1, 1);                        // remove index 1 properly
console.log(s);                        // Expected: [ 1, 3 ]

// ============================================
// OUTPUT:
// ============================================
// true { b: 2 }
// [ 1, <1 empty item>, 3 ] 3
// false 10
// true
// false
// 1
// [ 1, 3 ]
```

`delete` only works on configurable own properties and does not reindex arrays. Failed deletes return false (or throw in strict mode). It does not free memory directly; it only removes the reference.
हिंदी: delete सिर्फ configurable property हटाता है, array की indexing नहीं बदलता और fail होने पर false देता है।

## [Q050. in Operator Output](../../js-practice/01-output-questions/050-in-operator.md)

**Q.**

What will the following code print?

```javascript
const obj = { a: undefined };
console.log('a' in obj);
console.log('toString' in obj);
console.log(obj.hasOwnProperty('toString'));
console.log(2 in [10, 20, 30]);
console.log('length' in []);
```

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: 'a' exists (value undefined doesn't matter) -> true
// Step 2: 'toString' is inherited from Object.prototype -> true
// Step 3: hasOwnProperty only checks own keys -> false
// Step 4: index 2 exists in a 3-item array -> true
// Step 5: arrays have an own 'length' property -> true

const obj = { a: undefined };                  // key exists, value undefined
console.log('a' in obj);                       // true
console.log('toString' in obj);                // true (inherited)
console.log(obj.hasOwnProperty('toString'));   // false (not own)
console.log(2 in [10, 20, 30]);                // true (index 2)
console.log('length' in []);                   // true

// ============================================
// TEST CASES
// ============================================

console.log(10 in [10, 20, 30]);               // Expected: false (checks index, not value)
console.log(Object.hasOwn(obj, 'a'));          // Expected: true
console.log('b' in obj, obj.b !== undefined);  // Expected: false false
const holes = [1, , 3];                        // sparse array
console.log(1 in holes);                       // Expected: false (hole)
try {
  console.log('x' in 'text');                  // right side must be an object
} catch (e) {
  console.log(e.name);                         // Expected: TypeError
}

// ============================================
// OUTPUT:
// ============================================
// true
// true
// false
// true
// true
// false
// true
// false false
// false
// TypeError
```

`in` walks the prototype chain and tests key existence, not value. `hasOwnProperty` / `Object.hasOwn` restrict the check to own properties. Right operand must be an object.
हिंदी: in prototype chain में key खोजता है; सिर्फ अपनी property के लिए Object.hasOwn use करो।
