# Functions Narrowing Q&A

## Important scenario Q&A

**Q. A union adds a new error state but an existing UI can't render it. What would catch that?**

**A.** Switch on the discriminant and require an exhaustive branch. Add a fixture for the new state and preserve a clear user-facing message.

## [21. Function Types and Return Types](../../typescript-notes/02-functions-narrowing/021-function-types-and-return-types.md)

**Q. Tricky interview question**

```typescript
const nums = [1, 2, 3];
const out: void[] = nums.map((n) => console.log(n));  // (1)
function f(cb: () => void) { return cb(); }
const r = f(() => 'hello');                           // (2) type of r?
console.log(r);                                       // (3) printed value?
```

**A.** (1) compiles: `console.log` returns `void`, so `map` returns `void[]`. (2) `r` has type `void`, even though the callback really returned a string, because a `() => void` function type accepts any return value and TypeScript treats the result as unusable. (3) At runtime it prints `hello`: `void` is a compile-time promise only; the string is returned unchanged. That is the exact reason `void` callbacks (like `array.forEach`) can be given functions that return values (for example `arr.forEach(x => set.add(x))`, where `add` returns the Set).

**Q1. `void` vs `undefined` vs `never` as a return type?**

**A.** `void` means "the caller must not use the result" (it is assignable from any function return when used in a function TYPE). `undefined` is a real value, so a function typed `(): undefined` must return `undefined` explicitly. `never` means the function never returns normally (throws or loops forever), so code after the call is unreachable, and it is the bottom type used for exhaustiveness checks.

**Q2. Should you annotate return types or let TypeScript infer them?**

**A.** Infer for small local helpers and callbacks. Annotate for exported functions, public APIs, and anything recursive or complex. An explicit return type documents the contract, speeds up compilation, and reports a wrong `return` inside the function itself. ESLint's `explicit-module-boundary-types` enforces this at module boundaries.

**Q3. Why can a function with fewer parameters be assigned to a type with more?**

**A.** Because callers pass all arguments and the receiving function simply ignores the extras (`[1,2,3].forEach(x => ...)` ignores index and array). The reverse (more required parameters) is unsafe because the caller would not provide them, hence TS2322 "Target signature provides too few arguments".

**Q4. What is contextual typing?**

**A.** When a function expression is assigned to a place with a known function type (an argument position, a typed variable, an object property with a declared type), its parameters take types from that context. That is why `(req, res) => {}` in `app.get('/x', ...)` needs no annotations, and why a callback assigned to an `any`-typed or untyped location triggers TS7006.

**Q5. How do you type a function that also has properties, or a constructor?**

**A.** Use an object type or interface with a call signature (`{ (x: number): string; cache: Map<...> }`) and a construct signature (`{ new (id: number): T }`). Utility types `Parameters<F>`, `ReturnType<F>`, `ConstructorParameters<C>` and `InstanceType<C>` extract the pieces.

## [22. Optional, Default and Rest Parameters](../../typescript-notes/02-functions-narrowing/022-optional-default-and-rest-parameters.md)

**Q. Tricky interview question**

```typescript
function f(a: number, b = a * 2, c?: number) {
  return [a, b, c];
}
console.log(f(1));
console.log(f(1, undefined, 3));
console.log(f(1, 0));
```

**A.** Output is `[ 1, 2, undefined ]`, then `[ 1, 2, 3 ]`, then `[ 1, 0, undefined ]`. The default for `b` is evaluated at call time using the earlier parameter `a`. Passing `undefined` explicitly triggers the default, which is how you "skip" a default parameter to supply a later one. Passing `0` does NOT trigger the default (only `undefined` does), unlike `b || a * 2`. The type of the function is `(a: number, b?: number, c?: number) => (number | undefined)[]`: a default parameter is optional for callers.

**Q1. What is the difference between `b?: number` and `b = 10`?**

**A.** Optional (`?`) means the caller may omit it and inside the function it is `number | undefined`, so you must handle it. A default parameter supplies a value when the argument is omitted or `undefined`, so inside the function it is plain `number`. Both appear optional in the function's type from the caller's perspective, but you cannot use `?` and a default on the same parameter.

**Q2. Where may optional, default and rest parameters appear?**

**A.** Optional parameters must follow all required ones (TS1016 otherwise). Default parameters may appear anywhere, but a default before a required parameter forces callers to pass `undefined` to use it. A rest parameter must be last, only one is allowed, and it must have an array or tuple type.

**Q3. Why prefer an options object over many optional parameters?**

**A.** With `f(a, b?, c?, d?)` callers must write `f(1, undefined, undefined, true)` to set `d`, and order mistakes are not caught if types match. An options object (`f(1, { d: true })`) is self-documenting, order-independent and easy to extend without breaking callers. Use destructured defaults to supply per-key defaults.

**Q4. How do you type a function that forwards all arguments to another function?**

**A.** Use a generic over the function type and `Parameters<F>` / `ReturnType<F>`, or a generic rest tuple (`<A extends unknown[], R>(fn: (...args: A) => R) => (...args: A) => R`). This preserves optional and default-ness, labels and return types, which is how wrappers like `withRetry`, `debounce` or `memoize` stay type-safe.

**Q5. What is a variadic tuple / labeled tuple rest parameter?**

**A.** Since TS 4.0 a rest parameter can be a tuple: `...args: [id: number, note?: string, ...tags: string[]]`. It gives per-position types, optional positions and readable names in IDE tooltips, and can be composed with spreads in generic signatures (`[...A, ...B]`).

## [23. Function Overloads](../../typescript-notes/02-functions-narrowing/023-function-overloads.md)

**Q. Tricky interview question**

**Q: Why does this body compile even though it lies?**

```typescript
function dbl(x: number): number;
function dbl(x: string): string;
function dbl(x: number | string): number | string {
  return typeof x === "number" ? String(x) : Number(x); // swapped on purpose!
}
const a: number = dbl(2); // static type: number, runtime value: "2"
console.log(typeof a);
```

Real output with `npx tsx`:

```
string
```

**A.** TypeScript only checks that the implementation signature is *compatible* with each overload (loosely, in both directions); it does NOT check each return statement against the matching overload. So the overloads are a **promise you make**, not something proven. That is why overloads are unsafe if the body is sloppy; a generic function with a conditional type has the same limitation. Test overloads well.

**Q1. Is the implementation signature callable from outside?**

**A.** No. Callers only see the overload signatures. If you want the broad form callable, add it as an explicit overload.

**Q2. How does TypeScript choose between overloads?**

**A.** Top to bottom; the first overload whose parameters accept the arguments wins. So order specific to general.

**Q3. Overloads vs union types vs generics: when to choose which?**

**A.** Union param + union return is simplest but pushes narrowing to callers. Generics with conditional types (`T extends string ? A : B`) scale to many cases but are harder to read. Overloads are the most readable for a small fixed set (2-4) of input shapes with different return types.

**Q4. Can arrow functions be overloaded?**

**A.** Not directly. Declare an interface/type with multiple call signatures (`{ (a: string): X; (a: number): Y }`) and assign a function that handles all, or use a function declaration with overloads.

**Q5. Does TypeScript verify the body matches each overload?**

**A.** No, only a loose compatibility check on signatures. Return statements are checked against the implementation return type (usually a union), so you can write a body that contradicts the overloads (see the tricky question).

## [24. this Parameter Types](../../typescript-notes/02-functions-narrowing/024-this-parameter-types.md)

**Q. Tricky interview question**

**Q: Does `this: Cart` change the function's arity at runtime? What does `fn.length` print?**

```typescript
// A function with a this-parameter and one real parameter
function f(this: { x: number }, a: number): number { return this.x + a; }
console.log(f.length); // ?
console.log(f.call({ x: 1 }, 2)); // ?
```

Real output with `npx tsx`:

```
1
3
```

**A.** `f.length` is `1` because the `this` parameter is erased from the JavaScript output; it is not a real argument. `.call({ x: 1 }, 2)` supplies `this` explicitly, giving `3`. Interviewers use this to test whether you know `this` parameters are compile-time only.

**Q1. What is a `this` parameter and does it exist at runtime?**

**A.** A first fake parameter named `this` that types the receiver. It is erased in emitted JS, so no runtime cost and not counted in `fn.length`.

**Q2. Why do methods lose `this` in Express or event handlers?**

**A.** The framework calls the function as a plain function (no receiver), so `this` is `undefined` in strict mode. Fix with `.bind(obj)`, an arrow-function class property, or an inline arrow wrapper.

**Q3. What does `noImplicitThis` do?**

**A.** Part of `strict`. It errors when `this` has an implicit `any` type, forcing you to annotate it (TS2683).

**Q4. How is `.bind()` typed?**

**A.** With `strictBindCallApply` (in `strict`), `bind`, `call` and `apply` are checked against the function's real parameters, and `bind` returns a function with the bound arguments removed. Use `OmitThisParameter<F>` for the resulting type.

**Q5. What is the polymorphic `this` type (a return type `this`)?**

**A.** Inside a class, `this` as a TYPE means "the type of the current instance, including subclasses". It makes fluent builders (`add().add().build()`) keep the subclass type through chaining.

## [25. Narrowing — typeof, instanceof, in, truthiness](../../typescript-notes/02-functions-narrowing/025-narrowing-typeof-instanceof-in-truthiness.md)

**Q. Tricky interview question**

**Q: Why does narrowing not survive inside the callback here, and what prints?**

```typescript
// 'let' variable is reassigned later, so TS cannot trust narrowing inside the closure
function run(initial: string | undefined): void {
  let name = initial; // let, may be reassigned
  if (name !== undefined) {
    // narrowed to string here
    const len = name.length; // fine: narrowed
    setTimeout(() => {
      console.log(name?.length ?? -1); // optional chaining needed? (see answer)
    }, 0);
    console.log(len); // sync use
  }
  name = undefined; // reassigned after the check
}
run("Zomato");
```

Real output with `npx tsx`:

```
6
-1
```

**A.** Inside the closure TypeScript widens `name` back to `string | undefined` because it is a `let` that is reassigned later (`name = undefined`), so the callback may run after the reassignment. At runtime the timer fires after `name = undefined`, so the timer prints `-1` (the sync line prints `6`). Fix: copy to a `const` (`const safe = name;`) before the callback. (If a `let` is never reassigned after the check, newer TS versions keep narrowing in closures: TS 5.4+.)

**Q1. What are the main narrowing constructs?**

**A.** `typeof`, `instanceof`, `in`, truthiness, equality (`===`), `Array.isArray`, discriminant property checks, user-defined type guards, and assertion functions.

**Q2. Why is `typeof x === "object"` not enough to exclude null?**

**A.** Because `typeof null` is `"object"` (a historic JS quirk). Check `x !== null` too, or use `x != null` to drop both null and undefined.

**Q3. `instanceof` vs `in`: when to use which?**

**A.** `instanceof` works for class instances (checks prototype chain), so it fails on plain objects and across realms/duplicate package copies. `in` works for plain-object unions by checking a property name. For API data (JSON) prefer `in` or a discriminant field.

**Q4. What changed in TS 5.4 and 5.5 for narrowing?**

**A.** TS 5.4 preserves narrowing in closures after last assignment. TS 5.5 infers type predicates for simple functions, so `arr.filter(x => x !== null)` yields `T[]` without a manual guard.

**Q5. How does `catch (e)` get typed and how do you narrow it?**

**A.** Under `strict` (`useUnknownInCatchVariables`, TS 4.4+) `e` is `unknown`. Narrow with `e instanceof Error` (or a custom guard) before reading `.message`.

## [26. Discriminated Unions](../../typescript-notes/02-functions-narrowing/026-discriminated-unions.md)

**Q. Tricky interview question**

**Q: Why does this fail to narrow, and why does it compile after `as const` or a literal annotation?**

```typescript
type Shape = { kind: "circle"; r: number } | { kind: "square"; side: number }; // union
function area(s: Shape): number { return s.kind === "circle" ? s.r ** 2 * 3 : s.side ** 2; } // uses tag

let kind = "circle"; // widened to string
const bad = { kind, r: 2 }; // kind: string
// ❌ area(bad);
const good = { kind: "circle", r: 2 } as const; // kind: "circle"
console.log(area(good)); // works
```

Real compiler output for the commented-out `area(bad)` call (uncommented):

```
error TS2345: Argument of type '{ kind: string; r: number; }' is not assignable to parameter of type 'Shape'.
  Type '{ kind: string; r: number; }' is not assignable to type '{ kind: "circle"; r: number; }'.
    Types of property 'kind' are incompatible.
      Type 'string' is not assignable to type '"circle"'.
```

Output of the `good` call with `npx tsx`:

```
12
```

**A.** A `let`/mutable object property widens a string literal to `string`, so the literal discriminant is lost. `as const` (or typing the variable as `Shape`) keeps the literal. This is exactly why Redux action creators use `as const` or typed action creators.

**Q1. What three ingredients make a discriminated union?**

**A.** A union of object types, a common property in all members, and a unique literal type for that property in each member.

**Q2. Which discriminant types are allowed?**

**A.** Any unit/literal type: string, number, boolean literals, `null`, `undefined`, enums members. Plain `string` does not discriminate.

**Q3. Discriminated union vs optional fields?**

**A.** Unions encode which fields co-exist, eliminating impossible states and removing `!`/`?.`. Optional fields compile but allow invalid combinations.

**Q4. How do you get exhaustiveness checking?**

**A.** In the `default` branch assign the value to `never` (or call `assertNever`). Adding a new member then produces a compile error in every `switch` that forgot it.

**Q5. How do you pull one member out of the union?**

**A.** `Extract<Union, { status: "success" }>`, or `Union & { status: "success" }`; the reverse is `Exclude`.

## [27. User-defined Type Guards (x is T)](../../typescript-notes/02-functions-narrowing/027-user-defined-type-guards.md)

**Q. Tricky interview question**

**Q: A guard returns `false`. What does TypeScript assume about the "else" branch, and how can this bite you?**

```typescript
// Guard that is only "one-directional": false does NOT mean "not a string"
function isLongString(x: string | number): x is string { return typeof x === "string" && x.length > 3; } // too narrow

function demo(x: string | number): string {
  if (isLongString(x)) return "long:" + x.length; // x: string
  // TS believes x is number here, but "ab" is a short string!
  const n: number = x; // compiles because of the lie
  return typeof n; // runtime value is really a string
}
console.log(demo("ab")); // runtime reveals the lie: typeof "ab"
```

Real output with `npx tsx`:

```
string
```

**A.** A predicate `x is string` tells TypeScript that `false` means "x is NOT string". So in the else branch TS narrows `x` to `number` even though `"ab"` is a string. A guard must be **exact in both directions** (true iff the type matches). Use a normal boolean for extra conditions like length.

**Q1. What is a type predicate and where is it written?**

**A.** `param is Type` as the return type of a function taking that param. A `true` return narrows the argument to `Type` at the call site.

**Q2. Does TypeScript verify that the guard body is correct?**

**A.** No. It only checks the predicate type is assignable to the parameter type. The body is your responsibility, so a wrong guard makes unsound code.

**Q3. How do guards relate to `.filter()`?**

**A.** `filter` has an overload accepting a predicate `(x): x is S`, returning `S[]`. TS 5.5 also infers predicates for simple arrows like `x => x !== null`.

**Q4. Type guard vs `as` cast?**

**A.** A cast silences the compiler with no runtime check. A guard performs a runtime check AND informs the compiler, so it is both safe and reusable.

**Q5. Guard vs Zod schema?**

**A.** For deep or large shapes use Zod `safeParse` (it returns a typed result and validates every field). Handwritten guards are fine for small shapes, and Zod can generate guards too.

## [28. Assertion Functions (asserts x)](../../typescript-notes/02-functions-narrowing/028-assertion-functions.md)

**Q. Tricky interview question**

**Q: Why does `asserts x` (condition form) narrow `x`, and can it narrow a `string | number` to `string`?**

```typescript
// 'asserts cond' narrows by the EXPRESSION passed in, so typeof checks work
function assert(cond: unknown): asserts cond { if (!cond) throw new Error("assertion failed"); } // condition form

function len(v: string | number): number {
  assert(typeof v === "string"); // passes the boolean expression typeof v === "string"
  return v.length; // v: string
}
console.log(len("abcd")); // 4
try { len(5); } catch (e) { console.log((e as Error).message); } // assertion failed
```

Real output with `npx tsx`:

```
4
assertion failed
```

**A.** With `asserts cond`, TypeScript analyses the **argument expression** exactly as it would inside an `if`. If the call returns, that expression must be true, so `typeof v === "string"` narrows `v` to `string`. This is how `node:assert` narrows. It is not magic: the check you pass IS the proof.

**Q1. How is an assertion function different from a type guard?**

**A.** A guard returns boolean and you branch on it; an assertion returns `void`, throws on failure, and narrows everything after the call in the same scope.

**Q2. Must the function actually throw?**

**A.** Yes, but TypeScript does not check. If you forget, the compiler's narrowing is false and you get runtime errors.

**Q3. What is the TS2775 error?**

**A.** "Assertions require every name in the call target to be declared with an explicit type annotation." Use a `function` declaration or annotate the const's type.

**Q4. `asserts x` vs `asserts x is T`?**

**A.** `asserts x` means x is truthy; `asserts x is T` narrows x to type `T`. The condition form narrows by the call's argument expression.

**Q5. Where are they best used?**

**A.** Startup config validation, "must be logged in" preconditions, `useContext` null checks, tests, and invariants (`invariant(cond, msg)` in libraries).

## [29. Exhaustive Checks with never](../../typescript-notes/02-functions-narrowing/029-exhaustive-checks-with-never.md)

**Q. Tricky interview question**

**Q: The reducer is exhaustive at compile time. A newer backend now sends `{ type: "refund" }` and the old front-end bundle still runs. What happens, and how do you defend?**

```typescript
// Compile-time exhaustive, but data came from outside via JSON
type Action = { type: "add" } | { type: "clear" }; // known actions

function assertNever(x: never): never {
  throw new Error(`Unhandled action: ${JSON.stringify(x)}`); // runtime defence
}
function handle(a: Action): string {
  switch (a.type) {
    case "add": return "added"; // known
    case "clear": return "cleared"; // known
    default: return assertNever(a); // compile-time proof + runtime throw
  }
}

const fromServer = JSON.parse('{"type":"refund"}') as Action; // lie: cast from JSON
try { handle(fromServer); } catch (e) { console.log((e as Error).message); } // what prints?
```

Real output with `npx tsx`:

```
Unhandled action: {"type":"refund"}
```

**A.** Types are erased at runtime; `never` guarantees nothing about data that bypassed the type system (here a lying `as` cast). Because `assertNever` also **throws**, the unknown action is caught loudly instead of silently ignored. Real defence: validate server data (Zod discriminated union) at the boundary, and keep `assertNever`'s runtime throw.

**Q1. What is the `never` type?**

**A.** The empty type: no value can have it. It is the return type of functions that never return (throw/infinite loop), the result of fully narrowed unions, and the bottom type assignable to everything.

**Q2. How does an exhaustive switch work?**

**A.** Each `case` narrows the union. After all cases the leftover type is `never`, so `const x: never = value` compiles. A missing case leaves a real type, which is not assignable to `never`, causing the error.

**Q3. `assertNever` vs `satisfies never`?**

**A.** `assertNever(x)` gives a compile check and a runtime throw. `x satisfies never` (TS 4.9+) is compile-only with no helper function.

**Q4. Why is a default returning a fallback dangerous?**

**A.** It compiles forever and hides new union members, defeating the purpose. Use `assertNever` in `default`.

**Q5. Does `Record<Union, T>` give exhaustiveness?**

**A.** Yes. Every key of the union must exist in the object, so adding a member without a key fails to compile. Use it for label/colour/handler maps.

## [30. Index Signatures](../../typescript-notes/02-functions-narrowing/030-index-signatures.md)

**Q. Tricky interview question**

**Q: What does this print, and why does `"toString"` matter?**

```typescript
// Plain-object dictionary and prototype keys
const counts: { [word: string]: number } = {}; // empty dictionary
const words = ["a", "toString", "a"]; // note: toString is also an Object.prototype member
for (const w of words) {
  counts[w] = (counts[w] ?? 0) + 1; // ?? does NOT treat a function as missing
}
console.log(counts["a"], typeof counts["toString"]); // ?
```

Real output with `npx tsx`:

```
2 string
```

**A.** The first `"toString"` read returns the inherited function (not `undefined`), so `?? 0` keeps the function and `function + 1` becomes a string like `"function toString() ..."1`. The static type says `number` throughout, so TypeScript cannot warn you. Fixes: `Object.create(null)`, `Map<string, number>`, or `Object.hasOwn(counts, w)` (ES2022).

**Q1. What is an index signature?**

**A.** `{ [key: string]: T }`: it says any property with a key of that type has value type `T`. Use it for dictionaries with unknown keys.

**Q2. Why must named properties match the index value type?**

**A.** Named properties are also reachable through the index, so TS requires each to be assignable to `T`. Use a union (`number | string`) if mixing.

**Q3. `Record<string, T>` vs `{ [k: string]: T }`?**

**A.** They are equivalent for `string` keys. `Record` is a mapped type and also works with union keys (exact key sets), so it is preferred for fixed keys.

**Q4. What does `noUncheckedIndexedAccess` do?**

**A.** It makes index reads return `T | undefined` (also array index reads), forcing a check. It is not in `strict`; many teams turn it on for safety.

**Q5. Index signature vs `Map`?**

**A.** Objects have prototype keys and only string/symbol keys, and need `hasOwn` care. `Map` has any key type, insertion order, `size`, no prototype clash, and `get` returns `T | undefined`. For hot dictionaries, `Map` is often better.

## [31. keyof Operator](../../typescript-notes/02-functions-narrowing/031-keyof-operator.md)

**Q. Tricky interview question**

**Q: What is `keyof` for an object with a string index signature, and for a union of types?**

```typescript
// Compile-time questions: both lines compile only if the answers are right
type A = keyof { [k: string]: boolean }; // ?
type B = keyof ({ id: number; name: string } | { id: number; price: number }); // ?
const a1: A = 5; // is a number allowed?
const b1: B = "id"; // allowed
// const b2: B = "name"; // not allowed (see answer)
console.log(typeof a1, b1);
```

Real output with `npx tsx`:

```
number id
```

**A.** `keyof { [k: string]: boolean }` is `string | number` because `obj[5]` is the same as `obj["5"]`, so `5` is allowed. `keyof (X | Y)` is the keys common to BOTH (`"id"`), because a value of the union is only guaranteed to have those. (For intersections `keyof (X & Y)` is the union of keys.) The `"name"` line is a compile error (uncommented, tsc says `error TS2322: Type '"name"' is not assignable to type '"id"'.`): only `"id"` is a key of the union.

**Q1. What does `keyof T` return?**

**A.** A union of the literal property names of `T` (`"id" | "name"`), including `number` or `string | number` for index signatures.

**Q2. Why `K extends keyof T` rather than `key: keyof T`?**

**A.** The generic `K` captures the specific literal passed in, so the return can be `T[K]` (exact property type). With `keyof T` the return would be the union of all value types.

**Q3. Why does `Object.keys(obj)` return `string[]`?**

**A.** Because an object may have more keys at runtime than its static type lists (structural typing), so `keyof T` would be unsound. Cast when you know it is safe.

**Q4. `keyof` vs `typeof`?**

**A.** `keyof` takes a TYPE and gives its keys. `typeof` (type position) takes a VALUE and gives its type. They combine: `keyof typeof config`.

**Q5. What does `keyof` do on arrays and tuples?**

**A.** It includes `number` plus all array method names (`"length" | "push" | ...`). For tuples it also includes `"0" | "1"`.

## [32. typeof Operator (type position)](../../typescript-notes/02-functions-narrowing/032-typeof-operator-type-position.md)

**Q. Tricky interview question**

**Q: A class `Cart` is declared. What is the difference between `Cart` and `typeof Cart` in a type position?**

```typescript
class Cart {
  static taxRate = 0.18; // static member: lives on the class itself
  items: string[] = []; // instance member
}

const instance: Cart = new Cart(); // Cart = instance type
const klass: typeof Cart = Cart; // typeof Cart = the constructor + statics
console.log(instance.items.length, klass.taxRate); // ?
// instance.taxRate;   // ❌ does not exist on the instance type
// klass.items;        // ❌ does not exist on the constructor type
```

Real output with `npx tsx`:

```
0 0.18
```

**A.** `Cart` as a type is the **instance** side (properties of `new Cart()`). `typeof Cart` is the type of the class VALUE: the constructor signature plus static members. Passing a class around ("give me a class that builds Carts") needs `typeof Cart` or `new () => Cart`. The two commented lines fail to compile because each member lives on only one side. Real tsc output when uncommented: `error TS2576: Property 'taxRate' does not exist on type 'Cart'. Did you mean to access the static member 'Cart.taxRate' instead?` and `error TS2339: Property 'items' does not exist on type 'typeof Cart'.`

**Q1. How does `typeof` in a type position differ from `typeof` in an expression?**

**A.** The expression one runs at runtime and returns a string. The type-position one is erased and produces the static type of a value. TypeScript decides by context.

**Q2. How do you build a union type from a constant array?**

**A.** `const A = ["a","b"] as const; type U = (typeof A)[number];` giving `"a" | "b"`, with a runtime array you can also iterate.

**Q3. Why can't I write `typeof fn()`?**

**A.** `typeof` accepts only identifiers and property paths. Use `ReturnType<typeof fn>`, wrapped in `Awaited<>` for async functions.

**Q4. `keyof typeof obj` vs `keyof Type`?**

**A.** `keyof Type` works on an existing type; `typeof obj` first derives the type from a value, then `keyof` gets its keys. You need both when only a value exists.

**Q5. Is `typeof` the best way to share types?**

**A.** Good for config, constants, and Zod/RTK slices (`typeof store.getState`). For public API contracts, explicit interfaces are clearer and give better error messages and fewer accidental changes.

## [33. Indexed Access Types](../../typescript-notes/02-functions-narrowing/033-indexed-access-types.md)

**Q. Tricky interview question**

```typescript
type T1 = { a: string; b: number };
type R1 = T1[keyof T1]; // ?
type R2 = string[][number]; // ?
type R3 = [string, number][number]; // ?
type R4 = T1["a" | "c"]; // ❌ ?
```

**A.** `R1 = string | number` (union of all value types). `R2 = string` (array element). `R3 = string | number` (for a tuple, `[number]` is the **union of all element types**). `R4` is an **error**: `"c"` is not a key of `T1`:
```typescript
type T1b = { a: string; b: number };
type R4b = T1b["a" | "c"]; // ❌
// error TS2339: Property 'c' does not exist on type 'T1b'.
```
Key idea: with a union index, **every** member must be a valid key, otherwise the whole lookup fails.

**Q1. What is an indexed access type and how is it different from `keyof`?**

**A.** `T[K]` returns the **type of the value** at key `K`. `keyof T` returns the **union of key names**. They combine: `T[keyof T]` is the union of all value types. `keyof` answers "what are the keys", indexed access answers "what is stored under them".

**Q2. How do you get the element type of an array type?**

**A.** `T[number]`, e.g. `Order["items"][number]`. For a `readonly` tuple created with `as const` use `(typeof LIST)[number]` to get the union of literals - the standard way to avoid declaring a union and an array separately.

**Q3. Why do we write `function get<T, K extends keyof T>(o: T, k: K): T[K]`?**

**A.** `K extends keyof T` guarantees the key exists, and the return type `T[K]` is **exact** for the passed key (`number` for `"amount"`), not the loose union of all properties. Without the generic `K` you could only return `T[keyof T]`, losing precision.

**Q4. How do you extract a nested type from an API response without declaring a new interface?**

**A.** Chain lookups: `Response["data"]["orders"][number]["payment"]`. For async function results combine with utilities: `Awaited<ReturnType<typeof fetchOrders>>[number]`. This keeps types in sync with the producer.

**Q5. What happens with indexed access on a union type, e.g. `(A | B)["id"]`?**

**A.** The property must exist in **every** member; the result is the union of the member property types (`A["id"] | B["id"]`). If one member lacks the property, it is an error, so you narrow first or use `Extract`.

## [34. satisfies Operator](../../typescript-notes/02-functions-narrowing/034-satisfies-operator.md)

**Q. Tricky interview question**

**Q:** What is the type of `x.status` below, and what does `y.status` give?

```typescript
type S = { status: "ok" | "fail" };
const x = { status: "ok" } satisfies S; // satisfies
const y: S = { status: "ok" };          // annotation
const a: "ok" = x.status; // compiles?
console.log(x.status, y.status);
// Output:
// ok ok
```

**A.** `x.status` is the literal type `"ok"` (satisfies contextual typing keeps the literal, and the variable keeps its inferred type), so `const a: "ok" = x.status` compiles. `y.status` is the wider union `"ok" | "fail"` because the annotation replaced the inferred type — assigning `y.status` to `"ok"` would fail. Runtime output is identical: types are erased. Note: for a `let`/mutable property of a non-contextual string, TypeScript would widen to `string`; it is the contextual type from `satisfies` that preserves the literal.

**Q1. What is the difference between `: T` and `satisfies T`?**

**A.** `: T` sets the variable's type to `T` (widening, losing exact keys/literals). `satisfies T` only validates the value against `T` and keeps the inferred type. Use annotation for a public contract, `satisfies` for config/lookup tables where you want both validation and precision.

**Q2. Which TS version added `satisfies`, and how does it relate to `as const`?**

**A.** TS 4.9. `as const` makes literals deeply readonly; `satisfies` validates shape. They combine: `{...} as const satisfies Record<string, X>`. Before TS 5.0 the `as const satisfies` form needed the readonly-friendly target type (e.g. `readonly string[]`) to avoid "readonly not assignable to mutable" errors.

**Q3. Does `satisfies` do excess property checking?**

**A.** Yes. An object literal with an unknown key against a closed type errors at that key, just like a normal assignment. For `Record<string, X>` any key is allowed, so use a union of keys (`Record<"a"|"b", X>`) to force exact key sets.

**Q4. Can `satisfies` replace type assertions (`as`)?**

**A.** No. `as` overrides the compiler (can lie); `satisfies` verifies and never changes the type. If the expression does not match, `satisfies` errors while `as` may allow a wrong cast. Prefer `satisfies` whenever you can.

**Q5. Give a real use in a React/Redux app.**

**A.** Route tables, theme/token objects (`satisfies Record<string, CSSProperties>`), RTK `initialState` (`satisfies State`), feature-flag maps and Express handler maps. All need validation at definition plus exact keys for `keyof typeof` derivations.

## [35. Declaration Merging](../../typescript-notes/02-functions-narrowing/035-declaration-merging.md)

**Q. Tricky interview question**

```typescript
interface A { f(x: string): "s" }
interface A { f(x: number): "n" }
declare const a: A;
const r = a.f("hi"); // what type is r?
console.log(typeof r === "string");
```

**A.** `r` is `"s"`. The two `f` signatures merge into overloads; the string argument matches the first overload. Order matters for ambiguous cases: **later interface declarations' overloads are placed first** (higher priority), *except* signatures with a single string-literal parameter type which bubble to the top. Here the types are disjoint, so there is no ambiguity. (This `declare const` has no runtime value, so only the type is checked.)

**Q1. What can and cannot be merged?**

**A.** Can: interface+interface, namespace+namespace, class+interface, function+namespace, enum+namespace (and namespace into class). Cannot: type+type (TS2300), class+class, `let/const` twice.

**Q2. How do you add `user` to Express `Request`?**

**A.** Create a `.d.ts` that is a module (`import "express"`) and write `declare module "express-serve-static-core" { interface Request { user?: JwtUser } }` (or `declare global { namespace Express { interface Request {...} } }`). Make sure it is included by `tsconfig`.

**Q3. Why `interface` for library-extension and not `type`?**

**A.** Interfaces are open (mergeable), type aliases are closed. Libraries that expect augmentation (Express, Vue, Window) expose interfaces on purpose.

**Q4. What happens if two merged interfaces have the same non-function property with different types?**

**A.** Compile error TS2717 ("Subsequent property declarations must have the same type"). Identical types are fine.

**Q5. Does merging create runtime code?**

**A.** Interface merging is erased (types only). Namespace/enum/function merges emit real JS (the namespace IIFE adds properties onto the function/enum object). Class+interface merging declares members only; you must still implement them at runtime.

## [36. Modules, import type and export type](../../typescript-notes/02-functions-narrowing/036-modules-import-type-export-type.md)

**Q. Tricky interview question**

```typescript
import { type Order } from "./order/types";
// Does this line leave an import in the emitted JavaScript?
```

**A.** It depends on the flag. With the default settings, all specifiers are `type`, so the import is elided. With **`verbatimModuleSyntax: true`** the statement is **kept as a side-effect import** (`import {} from "./order/types"`), because that flag preserves every import that is not a *top-level* `import type`. To drop it fully write `import type { Order } from "./order/types"`. This is why `import type {..}` (statement-level) and `import { type ..}` (specifier-level) are not always identical.

**Q1. What makes a file a module in TypeScript?**

**A.** A top-level `import` or `export`. Without it, the file is a global script and its declarations leak into the global scope (the reason `export {}` is used to force module-ness).

**Q2. Difference between `import type` and a normal import?**

**A.** `import type` is erased and can only be used in type positions; a normal import may be kept in JS and can be used as a value. For classes/enums, a type-only import can still be used as a *type annotation* but not with `new`/`instanceof`.

**Q3. Why do esbuild/Vite/swc projects need `isolatedModules`?**

**A.** They transpile each file alone without type information, so they cannot know if an imported name is a type. `isolatedModules` makes TS flag constructs that need cross-file knowledge (e.g. re-exporting a type without `export type`, TS1205).

**Q4. What does `verbatimModuleSyntax` do (TS 5.0)?**

**A.** Imports/exports are emitted exactly as written unless marked `type`. It forces explicit `import type` and also errors on `import x = require()` in ESM output. It replaces `importsNotUsedAsValues` and `preserveValueImports`.

**Q5. What is `export type * from "./x"`?**

**A.** TS 5.0 syntax to re-export all types from a module in a barrel file and guarantee nothing is emitted at runtime. Plain `export *` can drag in runtime code.

## [37. Namespaces vs ES Modules](../../typescript-notes/02-functions-narrowing/037-namespaces-vs-es-modules.md)

**Q. Tricky interview question**

```typescript
namespace A { export let n = 1; }
const x = A.n;
A.n = 2;
console.log(x, A.n);
```

**A.** Prints `1 2`. `A.n` is a live property on the namespace object (the compiler emits `A.n = 1`), but `const x = A.n` copies the **value** at that moment. Exported `let` in a namespace compiles to a property assignment, while in an **ES module** an exported `let` is a *live binding* (importers see updates automatically). So namespaces and modules differ in subtle semantics even though both "export a variable".

**Q1. Namespace vs ES module — which should you choose and why?**

**A.** ES modules. They are the JS standard, work with bundlers (tree-shaking, code-splitting), Node ESM, and type-stripping tools. Namespaces are TS-only, emit IIFEs, block tree-shaking and cannot be run by Node's strip-types or `erasableSyntaxOnly`.

**Q2. What does a namespace compile to?**

**A.** `var Pay; (function (Pay) { Pay.fee = 2; })(Pay || (Pay = {}));`. Verified from real `tsc` output: exported members become properties on the object; the `|| (Pay = {})` part enables merging.

**Q3. When are namespaces still acceptable?**

**A.** (1) `declare namespace` in `.d.ts` files to group types (erased, no runtime), (2) augmenting libraries that use namespaces (Express `Request`, `JSX`), (3) function+namespace or enum+namespace merging, (4) legacy codebases using `outFile`.

**Q4. Difference between "internal modules" and "external modules"?**

**A.** Old terminology: internal module = `namespace` (formerly `module Foo {}`), external module = file with import/export. Since TS 1.5, "module" means ES module and `namespace` was introduced to avoid confusion.

**Q5. How do `import * as X` and a namespace differ?**

**A.** `import * as X from "./x"` creates a read-only module namespace object (exports cannot be reassigned by importers, bindings are live). A `namespace` is a mutable object created by the TS emit. Both give `X.member` syntax.

## [38. Ambient Declarations and declare](../../typescript-notes/02-functions-narrowing/038-ambient-declarations-and-declare.md)

**Q. Tricky interview question**

```typescript
declare const flag: boolean;
if (flag) console.log("on"); else console.log("off");
```
**Q:** What does this print, and can it be compiled by `tsc`?

**A.** It **compiles** fine (the ambient declaration satisfies the checker), but at runtime it throws `ReferenceError: flag is not defined` because `declare` emits nothing and no real `flag` exists. This is the key point: ambient declarations are a promise to the compiler, not a runtime guarantee. The safe pattern when a global may be missing is `typeof flag !== "undefined"`.

**Q1. What does `declare` do and what does it never do?**

**A.** It declares a type for something that exists at runtime without emitting JS. It never creates a value, never allows initializers (TS1039) and never checks the runtime.

**Q2. Difference between `.ts` and `.d.ts`?**

**A.** `.d.ts` contains only declarations (types and ambient declarations), is never emitted, and is for describing JS. `.ts` can hold implementation and always produces `.js` (unless `noEmit`).

**Q3. How do you type `import img from "./x.png"` in Vite/Webpack?**

**A.** With a wildcard ambient module: `declare module "*.png" { const src: string; export default src; }`, or reference `vite/client` types (`/// <reference types="vite/client" />`) which already declare common assets.

**Q4. `declare module "x"` vs `declare global` vs `declare namespace`?**

**A.** `declare module "x"` types a specific module specifier (or augments it when inside a module file); `declare global` adds to the global scope from inside a module (topic 39); `declare namespace Foo` describes a global object with members, e.g. the `NodeJS` namespace.

**Q5. When do you prefer `@types/xyz` over writing your own declaration?**

**A.** When DefinitelyTyped already has it (`npm i -D @types/express`). Write your own `declare module` for internal packages or when types are missing or wrong, and consider `declare module "x";` (shorthand) to type everything as `any` as a temporary escape hatch.

## [39. Global Augmentation (declare global)](../../typescript-notes/02-functions-narrowing/039-global-augmentation-declare-global.md)

**Q. Tricky interview question**

```typescript
declare global { var counter: number } // global var
let counter = 0;                        // module-local let, same name
console.log(counter, globalThis.counter);
// Output:
// 0 undefined
export {};
```
**Q:** Does line 2 error, and what is printed?

**A.** It compiles with **no error** (verified with tsc 5.9) and prints `0 undefined`. Inside a module the local `let counter` *shadows* the global `var counter`; they are two different variables. `globalThis.counter` still reaches the global one (never assigned, so `undefined`). Takeaway: `declare global` variables are reached through `globalThis.x`, and a module-local with the same name silently shadows them, which is legal but confusing. (In a script file, both would be in the same scope and you would get a redeclaration error.)

**Q1. Why does `declare global` require the file to be a module?**

**A.** In a script file everything is already global, so you augment by plain `interface Window {...}`. In a module, top-level declarations are local; `declare global` is the explicit escape to the global scope. The compiler enforces this with TS2669.

**Q2. How do you add a property to `Window` for a CDN script?**

**A.** `declare global { interface Window { Razorpay?: RazorpayConstructor } }` in a module (or a plain `interface Window` in a script `.d.ts`). Mark it optional if the script may fail to load.

**Q3. Why `var` and not `let` for global variables?**

**A.** Only `var`-declared globals (and function declarations) become properties on `globalThis`. `let`/`const` are global bindings but unreachable via `globalThis.name`, giving TS2339 on `globalThis.name`.

**Q4. How do you type `process.env`?**

**A.** Augment `NodeJS.ProcessEnv` in a `declare global { namespace NodeJS { interface ProcessEnv {...} } }` block. It only changes types — validate real values at startup with Zod (topic 87).

**Q5. Can you extend built-ins like `Array`/`String`? Should you?**

**A.** Yes via `declare global { interface Array<T> { last(): T | undefined } }` plus a runtime prototype patch. But prototype pollution can break libraries and tree-shaking; prefer utility functions (`last(arr)`) in app code.

## [40. Excess Property Checks and Structural Typing](../../typescript-notes/02-functions-narrowing/040-excess-property-checks-and-structural-typing.md)

**Q. Tricky interview question**

```typescript
// ❌ (line 2 is intentionally wrong)
interface P { a: number }
const o = { a: 1, b: 2 };
const x: P = o;              // (1)
const y: P = { a: 1, b: 2 }; // (2) ❌ wrong: fresh literal with excess b
// error TS2353: Object literal may only specify known properties, and 'b' does not exist in type 'P'.
const z: P = { a: 1, b: 2 } as P; // (3)
```

**A.** (1) compiles — `o` is not fresh, extra `b` is allowed by structural typing. (2) **errors** with TS2353 (the real message is quoted above) — fresh literal, `b` is excess. (3) compiles — a type assertion switches off the excess check (and is why `as` can hide typos). Same data, three outcomes: the difference is purely *freshness*. Runtime behaviour of all three is identical because types are erased.

**Q1. What is structural typing and how is it different from nominal typing?**

**A.** Compatibility is determined by member shapes, not declared names. In nominal systems (Java, C#) `class A` and `class B` with the same members are different types. In TS they are interchangeable unless private/protected members or branding (topic 58) separate them.

**Q2. What is an excess property check and when does it NOT run?**

**A.** It flags unknown properties on a *fresh object literal* assigned/passed/returned to a typed target. It does NOT run for non-fresh values (variables), spreads, type assertions, or when the target has an index signature / is `object`/`any`.

**Q3. What is a "weak type" error (TS2559)?**

**A.** A target whose properties are all optional. Any source with zero overlapping properties is rejected even if not fresh, preventing accidentally passing a totally unrelated object.

**Q4. How can you make a TS type behave nominally?**

**A.** Use a `private`/`#private` member in classes, or add a brand: `type UserId = string & { readonly __brand: "UserId" }` (topic 58).

**Q5. Why is `req.body: CreateOrderBody` not a real guarantee in Express?**

**A.** Because structural types are erased; the actual JSON can have missing or extra fields. Runtime validation (Zod/Joi) is required — `z.infer` gives you the matching static type.
