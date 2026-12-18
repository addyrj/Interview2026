# Basics Q&A

## Start here for a five-year interview

**Q. Can a TypeScript interface validate data from an API?**

**A.** Interfaces are erased at runtime. Parse untrusted input as unknown and validate its shape at the boundary. Return a controlled error when parsing fails. Test missing fields and wrong types. [TypeScript narrowing](https://www.typescriptlang.org/docs/handbook/2/narrowing.html)

**Q. How do you model pending, success and failure without optional fields everywhere?**

**A.** Use a discriminated union with a status tag and fields specific to each state. Narrow by the tag before reading those fields, and use an exhaustive switch so new states prompt compiler errors at consumers.

## Important scenario Q&A

**Q. An API returns an extra field and a missing required field. Why did type checking pass?**

**A.** Compile-time types do not validate runtime data. Decode unknown input at the boundary and test the missing and unexpected field cases.

## [1. What is TypeScript + Why Use It](../../typescript-notes/01-basics/001-what-is-typescript-why-use-it.md)

**Q. Tricky interview question**

```typescript
interface User { name: string }
const data = JSON.parse('{"name": 42}') as User;
console.log(typeof data.name);
```
**Question:** Does this compile? What does it print?

**A.** It compiles cleanly and prints `number`. `JSON.parse` returns `any`; the `as User` assertion only tells the compiler "trust me" — it generates **no runtime check** (types are erased). So the declared type `string` is a lie. This is exactly why API boundaries need runtime validation (Zod/io-ts) and why `as` is dangerous. TypeScript is **unsound by design** in some places for pragmatism.

**Q1. What is TypeScript and does the browser run it?**

**A.** TypeScript is a typed superset of JavaScript. Browsers and Node cannot run it directly (Node 22+ can strip types experimentally, and Deno/Bun run it natively, but standard practice is compile first). `tsc` (or esbuild/swc) converts it to JavaScript; types are erased.

**Q2. Name the main benefits of TypeScript in a large codebase.**

**A.** (1) Catches bugs at compile time, (2) rich IDE autocomplete and navigation, (3) safe large-scale refactors, (4) types act as living documentation, (5) shared contracts between frontend and backend (monorepo), (6) enables newer JS syntax downleveled to old targets.

**Q3. If TypeScript has types, why do we still need Zod/validation?**

**A.** Types are erased at runtime. Data from outside your program (HTTP body, localStorage, DB rows, third-party API) is untrusted and the compiler cannot verify it. Zod validates at runtime and `z.infer` gives the static type from the same schema, so both stay in sync.

**Q4. Is TypeScript statically or dynamically typed? Strongly or weakly?**

**A.** Statically typed (checked before running) with **structural** typing (shape matters, not names). It is gradually typed — `any` lets you opt out — and intentionally not 100% sound (e.g. type assertions, array index access without `noUncheckedIndexedAccess`).

**Q5. Does a TypeScript error stop the JavaScript from being generated?**

**A.** Not by default. `tsc` still emits JS unless `noEmitOnError: true`. Bundlers like Vite/esbuild/swc never type-check at all; they only strip types. So enforce correctness with `tsc --noEmit` in CI and editor.

## [2. TypeScript vs JavaScript](../../typescript-notes/01-basics/002-typescript-vs-javascript.md)

**Q. Tricky interview question**

```typescript
// Is this a TS error? What does it print?
const prices: number[] = [10, 20, 30];
const idx = 5;
const p = prices[idx];
console.log(p.toFixed(2));
```

**A.** With default `--strict` it **compiles** (a "number" is assumed for `prices[5]`), but at runtime `p` is `undefined`, so it throws `TypeError: Cannot read properties of undefined (reading 'toFixed')`. TS is unsound here by design; enable **`noUncheckedIndexedAccess`** (not part of `strict`) to make `p` type `number | undefined`, which then forces a check. Lesson: TS reduces — does not eliminate — runtime errors.

**Q1. Is TypeScript faster or slower than JavaScript at runtime?**

**A.** Identical — the browser/Node runs the emitted JS and types are erased. The only cost is build/compile time. (Some TS-only features like `enum` generate a little extra code.)

**Q2. Which JS features does TypeScript NOT add?**

**A.** TS never changes semantics: same event loop, same `this` rules, same number type. Features it adds are type-level (`interface`, generics, `as`, `satisfies`) plus a few emit-time extras (`enum`, `namespace`, decorators, parameter properties).

**Q3. Can you gradually adopt TypeScript in a JS repo?**

**A.** Yes. Set `allowJs: true` (+ `checkJs` per file with `// @ts-check`), convert files one by one, start with leaf modules/shared types, and tighten `strict` flags progressively. Tools: `ts-migrate`, `typescript-eslint` `no-explicit-any` as warning.

**Q4. What is structural typing and how is it different from JS's duck typing?**

**A.** Duck typing is a runtime habit ("if it has `.quack()`, call it"). TS structural typing formalises it at compile time: type compatibility depends on the **shape**, not the declared name, so any object with `{ id: string }` satisfies a type needing `{ id: string }`.

**Q5. Why do many teams still choose JS + JSDoc for small libraries?**

**A.** No build step, direct debugging, and editors still give type hints from JSDoc with `checkJs`. Tradeoff: JSDoc syntax is clumsier for complex generics. Svelte and others moved this way; it is a valid choice, not a failure.

## [3. Installing TypeScript + tsc + First Program](../../typescript-notes/01-basics/003-installing-typescript-tsc-first-program.md)

**Q. Tricky interview question**

**Question:** You run `npx tsc` on a file with a type error. Is `dist/index.js` created? What is the exit code?

**A.** Yes — by default `tsc` **still emits** `index.js` even with type errors (unless `noEmitOnError: true`), but exits with a **non-zero code (2 or 1)**, so CI fails while a naive `node dist/index.js` would still run the buggy build. That is why production builds often set `noEmitOnError: true` and CI runs `tsc --noEmit` separately from the bundler.

**Q1. Difference between `tsc`, `ts-node`, `tsx` and `npx`?**

**A.** `tsc` compiles (and type-checks) to JS. `ts-node` compiles+runs on the fly with optional type-check (slower, older). `tsx` runs TS via esbuild — very fast but **no type-check**. `npx` is just the npm tool that runs a locally installed binary like `tsc`.

**Q2. Why install TypeScript as devDependency?**

**A.** The production container only needs the emitted JS. TS is a build-time tool, so it belongs in `devDependencies`; installing it in production just bloats the image (use multi-stage Docker builds).

**Q3. What does `npx tsc --init` generate in TS 5.x?**

**A.** A commented `tsconfig.json`. In TS 5.9 (verified) the active options are: `module: nodenext`, `target: esnext`, `types: []`, `sourceMap`, `declaration`, `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, `strict`, `jsx: react-jsx`, `verbatimModuleSyntax`, `isolatedModules`, `skipLibCheck`. Note `types: []` — you must add `"types": ["node"]` yourself for Node globals. Older 5.x versions generated a different, longer template.

**Q4. How do you see which files and which config `tsc` actually uses?**

**A.** `npx tsc --showConfig` prints the resolved configuration, and `npx tsc --listFiles` (or `--explainFiles`) lists every file in the program and why it was included.

**Q5. What is `@types/node` and why is it needed?**

**A.** TypeScript's lib files describe JS built-ins only. Node's globals (`process`, `Buffer`, `__dirname`) and modules (`fs`, `path`) come from the DefinitelyTyped package `@types/node`; install version-matched to your Node major.

## [4. tsconfig.json Basics](../../typescript-notes/01-basics/004-tsconfig-json-basics.md)

**Q. Tricky interview question**

**Question:** You run `npx tsc src/index.ts` in a project that has a strict `tsconfig.json`. Why do you see no errors for code that fails in `npm run build`?

**A.** When you give **file names** on the command line, `tsc` **ignores `tsconfig.json` entirely** and compiles with defaults (non-strict). `npm run build` runs plain `tsc`, which reads the config. To compile specific files with the config use `tsc -p tsconfig.json` (and put the files in `include`/`files`). A related trap: `exclude` only affects the initial file list — a file excluded but `import`ed by an included file **is still compiled**.

**Q1. Difference between `include`, `files` and `exclude`?**

**A.** `files` is an explicit list (errors if missing). `include` takes glob patterns. `exclude` removes matches from `include` only; it does not stop a file that is imported. All paths are relative to the tsconfig.

**Q2. What does `strict: true` enable, and can I override individual flags?**

**A.** It enables a family: `noImplicitAny`, `strictNullChecks`, `strictFunctionTypes`, `strictBindCallApply`, `strictPropertyInitialization`, `noImplicitThis`, `useUnknownInCatchVariables`, `alwaysStrict`, `strictBuiltinIteratorReturn`. You can write `"strict": true, "strictPropertyInitialization": false` to opt out of one. New TS versions can add flags to `strict`, which may produce new errors on upgrade.

**Q3. `target` vs `lib` vs `module`?**

**A.** `target` is the JS syntax level emitted (arrow functions, optional chaining downleveled if too low). `lib` is which built-in **type** declarations exist (e.g. `Promise.allSettled`, `DOM`) — TS does not polyfill. `module` is the module format emitted (`commonjs`, `esnext`, `nodenext`).

**Q4. When would you choose `moduleResolution: "bundler"` over `"nodenext"`?**

**A.** `bundler` (TS 5.0+) is for code processed by Vite/webpack/esbuild: it allows extensionless relative imports and supports `exports` in package.json. `nodenext` mirrors real Node ESM/CJS rules (explicit `.js` extensions in ESM). Use nodenext for plain Node services, bundler for frontends.

**Q5. What are `extends` and `references`?**

**A.** `extends` inherits compilerOptions from another file (shared base; arrays like `include` are replaced not merged). `references` splits a repo into composite sub-projects compiled in order with `tsc -b`, enabling incremental builds (topic 075).

## [5. Primitive Types (string, number, boolean, bigint, symbol)](../../typescript-notes/01-basics/005-primitive-types.md)

**Q. Tricky interview question**

```typescript
const a = "SW";
let b = "SW";
const c = [a];
const d = [b];
// What are the types of a, b, c, d?
```

**A.** `a: "SW"` (literal, `const`), `b: string` (widened, `let`), `c: string[]` (array element of a mutable array widens), `d: string[]`. Interviewers use this to test **literal widening**: `const` primitives keep the literal type, but when used in a mutable position (`let`, array/object property) TypeScript widens it to `string` unless you write `as const` or annotate. This is why `{ status: "PLACED" }` assigned to a variable is `{ status: string }` and fails to match a `"PLACED" | "DELIVERED"` parameter (topic 017).

**Q1. What are the primitive types in TypeScript?**

**A.** `string`, `number`, `boolean`, `bigint`, `symbol`, `null`, `undefined`. (`void`, `never`, `unknown`, `any` are special types; `object` is non-primitive.) Always use the lowercase names.

**Q2. Why is there only one `number` type — what about int/float?**

**A.** JS numbers are IEEE-754 64-bit doubles, so TS has no `int`. Use `Number.isInteger()` at runtime or brand types (topic 058) for `Paise`. Beyond `Number.MAX_SAFE_INTEGER` (2^53−1) use `bigint`.

**Q3. Why can't I add a `bigint` and a `number`?**

**A.** Mixing them would silently lose precision or change semantics, so both JS and TS throw/error (`TS2365`; JS throws `TypeError: Cannot mix BigInt and other types`). Convert explicitly: `BigInt(n)` or `Number(b)`.

**Q4. What is `unique symbol` used for?**

**A.** A `const` symbol declared with type `unique symbol` has its own nominal-like type, so it can be a property key in an interface/class, a sentinel value, or a "brand" for nominal typing. Each `unique symbol` is only assignable to itself.

**Q5. `string` vs `String` vs `"abc"` — explain.**

**A.** `string` is the primitive type. `String` is the interface of the wrapper object (and `new String()` type); primitives are assignable to it but not vice-versa — avoid it. `"abc"` is a literal type, a subtype of `string`, used for unions like `"PLACED" | "SHIPPED"`.

## [6. any vs unknown vs never vs void](../../typescript-notes/01-basics/006-any-vs-unknown-vs-never-vs-void.md)

**Q. Tricky interview question**

```typescript
function run(cb: () => void) { return cb(); }
const r = run(() => 42);
console.log(r);

function runStrict(): void { return 42; } // ❌ TS2322 (see verified output below)
```
**Question:** Does each compile? What does `r` print?

**A.** `run(() => 42)` **compiles** — a function type returning `void` accepts functions returning any value (the result is simply ignored by contract). `r` has type `void` yet at runtime prints `42` (void is a compile-time promise, not a runtime guarantee). But a function *declaration* with an explicit `: void` return type **cannot** `return 42` — `error TS2322: Type 'number' is not assignable to type 'void'.` (verified below). The asymmetry exists so callbacks like `forEach(x => arr.push(x))` keep working.

```typescript
// ❌ verified compiler output for the second half of the question
function runStrict(): void {
  return 42;
}
// error TS2322: Type 'number' is not assignable to type 'void'.
```

```typescript
// the first half compiles and prints 42
function run(cb: () => void) { return cb(); }
const r = run(() => 42);
console.log(r); // 42
```

**Q1. `any` vs `unknown` — which do you prefer and why?**

**A.** `unknown`. Both accept any value, but `any` lets you do anything with it (no checks, infects other types), while `unknown` forces narrowing (`typeof`, `instanceof`, guards, Zod) before use. Use `any` only as a documented escape hatch (e.g. migrating legacy code, hard-to-type third-party libs).

**Q2. When does TypeScript infer `never`?**

**A.** (a) functions that always throw or never end, (b) the remainder of a union after all members are narrowed away, (c) intersections of incompatible primitives like `string & number`, (d) an empty array literal `[]` typed as `never[]` under some settings. It powers exhaustive checks.

**Q3. Why is `void` different from `undefined`?**

**A.** `void` is the return type of functions whose result should be ignored; a `() => void` type accepts functions that return anything. `undefined` is an actual value. A function typed `(): undefined` must explicitly return `undefined` (TS 5.1 relaxed this for functions without any `return`).

**Q4. How do you do an exhaustive `switch`?**

**A.** Add `default: const _x: never = value; throw ...` or call `assertNever(value)` where the parameter is `never`. If a new union member exists, `value` is no longer `never` and compilation fails.

**Q5. How does `catch (e)` behave in strict mode?**

**A.** With `useUnknownInCatchVariables` (part of `strict`, TS 4.4+), `e` is `unknown`. Narrow with `e instanceof Error` (or a custom guard) before reading `.message`. Remember anything can be thrown in JS, even strings or `null`.

## [7. Arrays and Tuples](../../typescript-notes/01-basics/007-arrays-and-tuples.md)

**Q. Tricky interview question**

```typescript
const point: [number, number] = [1, 2];
point.push(3);
console.log(point.length);
const third = point[2]; // ❌ TS2493 (see answer)
```
**Question:** Does it compile? What is printed?

**A.** `point.push(3)` **compiles** and prints `3` — TS tuples are only checked on **construction and indexing**; mutating methods like `push` are not blocked. But `point[2]` is an error (`TS2493: Tuple type '[number, number]' of length '2' has no element at index '2'`). So the tuple lies about its length at runtime. Use `readonly [number, number]` to make `push` a compile error (`Property 'push' does not exist on type 'readonly [number, number]'`).

```typescript
// verified: compiles and prints 3
const point: [number, number] = [1, 2];
point.push(3);
console.log(point.length); // 3
```

**Q1. `string[]` vs `Array<string>` vs `readonly string[]`?**

**A.** First two are identical. `readonly string[]` is a supertype without mutating methods; a mutable array is assignable to it but not vice-versa. Prefer `readonly` for function parameters you don't mutate.

**Q2. How is a tuple different from an array?**

**A.** An array has a uniform element type and unknown length; a tuple has fixed positions with individual types (and a fixed length unless it has optional/rest elements). Use tuples for small heterogeneous groups where order carries meaning (`[value, setter]`, `[lat, lng]`); use objects when there are more than ~3 fields or when names matter.

**Q3. How do you get a union of an array's element types?**

**A.** `type El = (typeof arr)[number]`; with `as const` on the array literal this gives the union of literal values (`"PLACED" | "PACKED"`). This is the standard enum alternative.

**Q4. Why does `const a = []` sometimes become `any[]`?**

**A.** With `noImplicitAny` on and no annotation, `const a = []` is an "evolving array": its type changes as you `push` values and is finalised by control flow; reading it before any push gives an implicit-any error (`TS7034`). Annotate it: `const a: string[] = []`.

**Q5. Explain `noUncheckedIndexedAccess`.**

**A.** Makes `arr[i]` and index-signature reads `T | undefined`, forcing a check. It is not in `strict` but strongly recommended; it catches the out-of-range read that otherwise only fails at runtime.

## [8. Objects and Type Annotations](../../typescript-notes/01-basics/008-objects-and-type-annotations.md)

**Q. Tricky interview question**

```typescript
type Point = { x: number; y: number };
const p3 = { x: 1, y: 2, z: 3 };
const a: Point = p3;               // line A
const b: Point = { x: 1, y: 2, z: 3 }; // line B  ❌ (TS2353)
```
**Question:** Which line errors and why?

**A.** **Only line B.** Line A assigns a *variable* — TS checks structural compatibility only, and `{ x, y, z }` has everything `Point` needs, so extra `z` is fine. Line B is a **fresh object literal**, and TS performs the extra **excess property check** (`TS2353: Object literal may only specify known properties, and 'z' does not exist in type 'Point'`) because it is almost certainly a typo. Workaround to intentionally allow: assign to a variable first, add an index signature, or use `satisfies`.

```typescript
// ❌ verified: only line B fails
type Point = { x: number; y: number };
const p3 = { x: 1, y: 2, z: 3 };
const a: Point = p3;
const b: Point = { x: 1, y: 2, z: 3 };
// error TS2353: Object literal may only specify known properties, and 'z' does not exist in type 'Point'.
```

**Q1. What is structural typing and how is it different from nominal typing?**

**A.** In structural typing, two types are compatible if their shapes match; names are irrelevant (Java/C# are nominal). So `{id:number}` objects can be passed anywhere a `{id:number}` is expected. For nominal behaviour you add "brands" (topic 058).

**Q2. `object` vs `{}` vs `Object` vs `Record<string, unknown>`?**

**A.** `object` = any non-primitive (arrays, functions, objects). `{}` = any non-null/undefined value including primitives. `Object` = the wrapper-interface type, avoid. `Record<string, unknown>` = an object whose keys are strings and values unknown (arrays and interfaces without index signature may not be assignable).

**Q3. What is excess property checking?**

**A.** When you directly assign an object **literal** to a typed target, TS reports properties not in the target, to catch typos. It does not apply when assigning from a variable.

**Q4. How is `x?: T` different from `x: T | undefined`?**

**A.** The optional form lets the key be **absent**; the union form requires the key to be present (even if `undefined`). `exactOptionalPropertyTypes` makes `x?: T` disallow an explicit `undefined`.

**Q5. When should you annotate and when rely on inference?**

**A.** Annotate function parameters, exported function return types, class members, and empty/literal-widening initialisers. Skip annotating simple locals and values with obvious initialisers, since inference gives the same type and stays in sync.

## [9. Type Inference](../../typescript-notes/01-basics/009-type-inference.md)

**Q. Tricky interview question**

```typescript
const a = "x";
let b = "x";
const c = { v: "x" };
const d = ["x"] as const;
// Types of a, b, c.v, d ?
```

**A.** `a: "x"`, `b: string`, `c: { v: string }` (property is mutable so the literal widens), `d: readonly ["x"]`. Follow-up: `function f(v: "x") {}`; `f(a)` OK, `f(b)` ❌, `f(c.v)` ❌, `f(d[0])` OK. The rule: **literal types survive only in immutable positions** (`const` primitives, `as const`, or when a contextual type asks for the literal).

```typescript
// verified output of the follow-up
function f(v: "x"): void {}
const a = "x";
let b = "x";
const c = { v: "x" };
const d = ["x"] as const;
f(a);      // OK
f(b);      // ❌ error TS2345: Argument of type 'string' is not assignable to parameter of type '"x"'.
f(c.v);    // ❌ error TS2345: Argument of type 'string' is not assignable to parameter of type '"x"'.
f(d[0]);   // OK
```

**Q1. What are the main kinds of inference TypeScript does?**

**A.** Initializer (variable from its value), return-type, contextual (from where a function/literal is used), generic argument inference (`T` from arguments), and control-flow based narrowing/assignment analysis.

**Q2. When should I explicitly annotate?**

**A.** Function parameters (no context), exported function return types, class properties, empty `[]`/`null` initial values (`useState`), and when you want a wider/narrower type than the initializer gives. Otherwise prefer inference to avoid duplication.

**Q3. What is widening and how do you control it?**

**A.** A literal type from a mutable location is replaced by its base type (`"a"` → `string`). Prevent with `as const`, a literal-containing contextual type/annotation, `satisfies`, or `const` type parameters (TS 5.0).

**Q4. What is contextual typing?**

**A.** Types flowing *into* an expression from where it's used: arrow function parameters in `.map`, event handlers (`onClick={(e) => ...}` gives `e` a `MouseEvent`), `Promise.then` callbacks. It is why callbacks rarely need annotations.

**Q5. What does `noImplicitAny` do with inference?**

**A.** If inference can't determine a type and falls back to `any` (untyped param, evolving `let` that can't be resolved), `noImplicitAny` (part of `strict`) reports an error (TS7006, TS7034). It forces explicit annotations only at the necessary places.

## [10. Union Types](../../typescript-notes/01-basics/010-union-types.md)

**Q. Tricky interview question**

```typescript
type A = { id: number } | { name: string };
const x: A = { id: 1, name: "Aditya" };   // compiles?
function f(v: A) { return v.id; }          // compiles?
```
**Question:** Does each line compile?

**A.** Line 1 **compiles**. A union of *non-discriminated* object types allows an object that satisfies *either* member, and for object **literals** TypeScript only runs the excess-property check against the **combined** known keys of the union, so `{ id, name }` is allowed. Line 2 **fails**: `id` exists only on one member so `v.id` is not accessible without narrowing (`"id" in v`). This shows two facts: unions are "at least one", not "exactly one" (use `never`-optional keys, or a discriminant, to make members exclusive), and property access needs narrowing.

```typescript
// verified
type A = { id: number } | { name: string };
const x: A = { id: 1, name: "Aditya" };   // compiles
function f(v: A) { return v.id; }          // ❌
// error TS2339: Property 'id' does not exist on type 'A'.
//   Property 'id' does not exist on type '{ name: string; }'.
```

**Q1. What can you do with a value of type `string | number` without narrowing?**

**A.** Only operations valid for both: `toString()`, `valueOf()`, `===` comparison, passing to `unknown`. To use `toUpperCase()` or arithmetic you must narrow with `typeof` (or a type guard).

**Q2. What is a discriminated union and why is it preferred?**

**A.** A union whose members share a property with distinct literal types (`kind: "a" | "b"`). Checking that property narrows the whole object, enabling exhaustive `switch`es and eliminating impossible states. It is the idiomatic way to model results, state machines and Redux actions.

**Q3. Union vs enum — when do you choose each?**

**A.** Literal unions have zero runtime footprint, work naturally with JSON, and need no import. Enums (topic 016) give a runtime object, reverse mapping (numeric) and iteration, but add emitted code and break with `erasableSyntaxOnly`. Most modern codebases use `as const` arrays + literal unions.

**Q4. How do union and intersection types differ?**

**A.** `A | B` = either A or B (you know less); `A & B` = both at once (you know more). Unions *widen* the set of accepted values; intersections *narrow* it. A function accepting `A | B` can take either; one accepting `A & B` needs an object satisfying both.

**Q5. Why does `Array<string | number>` differ from `string[] | number[]`?**

**A.** The first is one array whose elements may mix types; the second is *either* an all-string array *or* an all-number array. Methods like `map` on the second are awkward (callbacks are unioned before TS 5.2; improved since) — often prefer the first.

## [11. Intersection Types](../../typescript-notes/01-basics/011-intersection-types.md)

**Q. Tricky interview question**

```typescript
type X = { a: string; b: number } & { b: string; c: boolean };
declare const x: X;
const b = x.b; // what is the type of b ?
const val: X = { a: "1", b: 1, c: true }; // ❌ does this compile?
// error TS2322: Type 'number' is not assignable to type 'never'.
```

**A.** `b` is `number & string`, which is `never`. Since a property of type `never` can never be satisfied, **no object literal can be assigned to `X`**, so `const val: X = { a: "1", b: 1, c: true }` fails with `error TS2322: Type 'number' is not assignable to type 'never'.` Interesting detail: TypeScript does **not** reduce the whole `X` to `never` (that only happens for conflicting **literal discriminant** properties like `kind: "a"` vs `kind: "b"`), so `x.a` and `x.c` are still accessible, but you can never construct an `X`.

**Q1. What is the difference between `A & B` and `A | B`?**

**A.** `A | B` accepts a value that is **either** `A` or `B` (you can only safely use the common members until you narrow). `A & B` requires a value that is **both** `A` and `B` (you can use all members of both). Union widens the set of allowed values; intersection narrows it.

**Q2. `interface extends` vs `type &` - what are the differences?**

**A.** Both compose object types. `extends` checks compatibility at declaration time and reports conflicting properties immediately; `&` never errors at the declaration and silently makes conflicting properties `never`. Interfaces are also **cached by name** and give better error messages and slightly faster checking on big codebases; intersections work on any types (unions, functions, primitives) and can be created inline. Prefer `extends` for object hierarchies, `&` for ad-hoc composition.

**Q3. What does `{ id: string } & { id: number }` evaluate to, and why?**

**A.** The type has property `id: string & number`, which is `never`, so no real value fits it. For two different **literal** discriminants (`status: "PAID"` & `status: "FAILED"`) the entire intersection collapses to `never` (TS 3.9+). It is a sign of a modelling bug, usually fixed with `Omit<A, "id"> & B` or by using a union.

**Q4. How do you type an Express `Request` that has a `user` after auth middleware?**

**A.** Either declaration-merge `Express.Request` (global, affects every request - topic 83) or use a local intersection `type AuthedRequest = Request & { user: AuthUser }` and cast once at the route boundary. The intersection is explicit and scoped, the augmentation is convenient but global and makes `user` look present on unauthenticated routes too.

**Q5. How does intersection interact with unions?**

**A.** It distributes: `(A | B) & C` = `(A & C) | (B & C)`. That is why `Traceable<PaymentEvent>` keeps the discriminated union intact and adds `traceId` to every member; narrowing on `type` still works.

## [12. Literal Types](../../typescript-notes/01-basics/012-literal-types.md)

**Q. Tricky interview question**

```typescript
const a = 'x';
let b = 'x';
const arr = [a];
const obj = { a };

type TA = typeof a;      // ?
type TB = typeof b;      // ?
type TArr = typeof arr;  // ?
type TObj = typeof obj;  // ?
```

**A.** `TA` is `"x"` (const keeps the literal). `TB` is `string` (let widens). `TArr` is `string[]` and `TObj` is `{ a: string }`. When a literal type is placed inside a mutable location (array element, object property) TypeScript widens it, because you could later push or assign another string. A `const` variable holding a literal has a "fresh/non-widening" type only on the variable itself. Use `as const` (`['x'] as const` gives `readonly ["x"]`) or `satisfies` to prevent widening.

**Q1. What is a literal type and how is it different from `string`?**

**A.** A literal type contains exactly one value (`'placed'`), while `string` contains every possible string. `'placed'` is a subtype of `string`, so it can be assigned to `string` but not the other way round. Unions of literals model closed sets such as status codes, HTTP methods or Redux action types.

**Q2. Why does `const x = 'a'` have type `"a"` but `let x = 'a'` has type `string`?**

**A.** TypeScript infers the most useful type for how the variable can be used. A `const` can never be reassigned, so the narrow literal is safe. A `let` can be reassigned to another string, so the literal is widened to `string`. You can opt into narrowness with `let x: 'a' | 'b' = 'a'`.

**Q3. How do you get a union type from a runtime array so the two never drift apart?**

**A.** Declare the array with `as const` and index its type: `const S = ['a','b'] as const; type T = (typeof S)[number];`. Now `S` can be used at runtime (validation, dropdown options, `includes`) and `T` at compile time, from a single definition.

**Q4. How does a literal union differ from an `enum`?**

**A.** A literal union is erased at compile time (zero JS output), is structurally typed, and works directly with JSON/API strings. A regular `enum` generates runtime code and string enums are NOT assignable from plain string literals. Most modern codebases prefer literal unions or `as const` objects (see topic 16).

**Q5. What does `satisfies` do for literals (TS 4.9+)?**

**A.** `satisfies` validates a value against a type without changing the inferred type. `{ method: 'GET' } satisfies { method: 'GET' | 'POST' }` checks the value yet keeps `method` as the literal `'GET'`, whereas an annotation would widen it to the whole union and `as const` would add `readonly`.

## [13. Type Aliases](../../typescript-notes/01-basics/013-type-aliases.md)

**Q. Tricky interview question**

```typescript
type Price = number;
type Discount = number;

const price: Price = 500;
const discount: Discount = 0.1;
const wrong: Price = discount;   // does this compile?
```

**A.** Yes, it compiles. `Price` and `Discount` are both aliases of `number`, so they are the same type; TypeScript is structurally typed and an alias adds no new identity. This is why a function `applyDiscount(price: Price, d: Discount)` accepts its arguments in the wrong order silently. To make the compiler catch this you need branded types: `type Price = number & { readonly __brand: 'Price' }`.

**Q1. What does a type alias create: a new type or a name?**

**A.** Only a name. `type A = B` makes `A` and `B` identical for the compiler, no runtime code is emitted. Error messages may print either name, and TypeScript often keeps the alias name in hover text for readability.

**Q2. What can a `type` alias express that an `interface` cannot?**

**A.** Unions (`A | B`), tuples, primitives (`type Id = string`), function types with overloads of unions, conditional types, mapped types and template literal types. An `interface` can only describe object shapes (including callable and constructable ones).

**Q3. Can you recursively reference an alias?**

**A.** Yes, since TS 3.7, as long as the recursion is nested inside an object type, array or tuple: `type Json = string | number | Json[] | { [k: string]: Json }`. A direct circular union such as `type A = A | string` is an error.

**Q4. Why can't you merge two `type` declarations with the same name?**

**A.** Aliases are not "open". Duplicate names give TS2300. Interfaces are open and merge, which is how libraries are augmented (for example `Express.Request`). If you need extension use an intersection (`&`) or an interface.

**Q5. How do you build a type alias from an existing value or function?**

**A.** `typeof value` in type position and `ReturnType<typeof fn>`: `type Cart = typeof defaultCart`. This keeps the alias in sync with the runtime value, instead of maintaining the shape twice.

## [14. Interfaces](../../typescript-notes/01-basics/014-interfaces.md)

**Q. Tricky interview question**

```typescript
interface Animal { name: string }
interface Dog { name: string; bark(): void }

const d: Dog = { name: 'Tommy', bark() {} };
const a: Animal = d;                   // (1)
const d2: Dog = a;                     // (2) ❌
// error TS2741: Property 'bark' is missing in type 'Animal' but required in type 'Dog'.
```

**A.** (1) compiles, (2) does not. `Dog` has every member of `Animal`, so a `Dog` is assignable to `Animal` (structural subtyping, no `extends` needed). The reverse fails because `Animal` lacks `bark`: error TS2741 `Property 'bark' is missing in type 'Animal' but required in type 'Dog'`. Interfaces are compared by shape, not by declared relationship.

**Q1. What is an interface and does it exist at runtime?**

**A.** An interface is a compile-time contract for the shape of a value. It is completely erased in the emitted JavaScript, so you cannot use `instanceof` with an interface or loop over its keys at runtime. For runtime checks use type guards or a schema library such as Zod.

**Q2. What is declaration merging?**

**A.** Multiple `interface X` declarations in the same scope are combined into one type with all members. It is used to augment third-party types (for example `declare global { namespace Express { interface Request { user?: User } } }`). `type` aliases cannot do this.

**Q3. What is the difference between `extends` on an interface and `implements` on a class?**

**A.** `interface B extends A` creates a new interface containing A's members (type-level inheritance). `class C implements I` only checks that the class provides I's members; it does not inherit any code or types. A class can implement several interfaces and extend one class.

**Q4. Why does TypeScript allow an object with extra properties sometimes and reject it at other times?**

**A.** Excess property checking only applies to fresh object literals assigned directly to a typed target. A variable holding an object with extra members is assignable (structural typing). This catches typos in literals without breaking legitimate subtype assignments.

**Q5. How do you type a function with properties, e.g. a callable with a `.cache`?**

**A.** Use an interface with a call signature plus members: `interface Memo { (n: number): number; cache: Map<number, number> }`. This is one of the cases that reads more naturally with an interface than with `type`.

## [15. interface vs type — When to Use Which](../../typescript-notes/01-basics/015-interface-vs-type.md)

**Q. Tricky interview question**

```typescript
interface Point { x: number }
interface Point { y: number }

type Coord = { x: number };
// type Coord = { y: number };   // what happens if you uncomment this?

const p: Point = { x: 1, y: 2 };
```

**A.** `Point` is declared twice and the two declarations merge into `{ x: number; y: number }`, so the assignment is valid. Uncommenting the second `type Coord` gives `error TS2300: Duplicate identifier 'Coord'.` because type aliases are closed. This is the single behavioural difference interviewers most want to hear, plus the fact that merging is why libraries (Express, Jest) expose `interface`s for extension.

**Q1. What are the differences between `interface` and `type`?**

**A.** (1) `type` can alias unions, tuples, primitives, conditional and mapped types; `interface` only objects. (2) Interfaces merge, aliases give TS2300. (3) `extends` versus `&`, where `extends` checks compatibility and `&` can silently yield `never`. (4) Object aliases get an implicit index signature, interfaces do not. (5) Interfaces tend to be faster to check in large graphs and print their name in error messages.

**Q2. Which one do you use for React props and why?**

**A.** Either works. Many teams use `interface` for props because errors show the name, `extends React.ButtonHTMLAttributes<...>` is natural, and consumers can augment. Use `type` when props are a union (`type Props = A | B`) or derived (`Omit`, `Pick`). Consistency inside the codebase matters more than the choice.

**Q3. Can a class implement a `type` alias?**

**A.** Yes, if the alias resolves to an object type with statically known members (`type Logger = { log(m: string): void }`). It cannot implement a union type.

**Q4. How would you add a `user` property to Express `Request`?**

**A.** Use declaration merging with `declare global { namespace Express { interface Request { user?: User } } }`. This only works because `Request` is an interface, which is why you cannot do it to a type alias.

**Q5. Does the choice affect runtime?**

**A.** No. Both are erased. The only effect is at compile time: merging, error messages, compile speed and what shapes can be expressed.

## [16. Enums (numeric, string, const) + Alternatives](../../typescript-notes/01-basics/016-enums.md)

**Q. Tricky interview question**

```typescript
enum E { A, B, C = 10, D }
console.log(E.D, E[1], E[11], Object.keys(E).length);
```

**A.** Output is `11 B D 8`. `A=0, B=1, C=10`, and `D` continues from 10 so `D=11`. The numeric enum has a reverse mapping, so `E[1]` is `'B'` and `E[11]` is `'D'`. `Object.keys(E)` contains both directions: `'0','1','10','11','A','B','C','D'` = 8 keys. A string enum would have only 4. This is exactly why iterating a numeric enum with `Object.keys` is a classic bug.

**Q1. What JavaScript does a numeric enum generate?**

**A.** An object created by an IIFE with a two-way mapping: `E[E["A"] = 0] = "A"`. So the object holds `A -> 0` and `0 -> "A"`. String enums only generate `A -> 'a'`. This is runtime code, which is why enums are not "just types".

**Q2. What is a `const enum` and what are its risks?**

**A.** A `const enum` emits no object; every use is replaced by the literal value at compile time, so there is zero runtime cost. Risks: you cannot iterate it or use reverse mapping, and with `isolatedModules`, Babel, esbuild or SWC cross-file usage breaks because the compiler needs whole-program knowledge. Library authors should not export them.

**Q3. Why do many teams avoid enums?**

**A.** They emit runtime code, string enums are not assignable from plain literals (awkward with JSON), numeric enums were historically unsound (any number assignable before TS 5.0), `const enum` is fragile in single-file transpilers, and enums are not part of JavaScript so type-stripping tools and `--erasableSyntaxOnly` reject them.

**Q4. What is the best alternative to an enum?**

**A.** An `as const` object plus a derived union: `const S = { A: 'a' } as const; type S = (typeof S)[keyof typeof S];`. It has a runtime object (iterate with `Object.values`), a union type that accepts plain strings, and no special emit. A plain string-literal union is enough when you do not need a runtime list.

**Q5. How do you make sure every enum member is handled in a switch?**

**A.** Add a `default` branch that assigns the value to a `never` variable (`const _x: never = s`). If a member is added and not handled the compiler reports an error there. This works for enums, unions and discriminated unions alike.

## [17. const Assertions (as const)](../../typescript-notes/01-basics/017-const-assertions.md)

**Q. Tricky interview question**

```typescript
const user = { name: 'Asha', tags: ['vip'] } as const;
user.tags[0] = 'x';          // (a) ❌
user.tags.push('y');         // (b) ❌
const copy = Object.assign({}, user);
copy.name = 'Ravi';          // (c) ❌
```

**A.** all three lines fail. (a) `error TS2540: Cannot assign to '0' because it is a read-only property.` (b) `error TS2339: Property 'push' does not exist on type 'readonly ["vip"]'.` (c) `error TS2540: Cannot assign to 'name' because it is a read-only property.` Many people expect (c) to work because `Object.assign` makes a fresh object, but its return type is the intersection of the source types, so the `readonly` modifiers are carried over. The deeper point: `as const` is deep but **type-level only**, erased at runtime, and does not stop a mutation made through an alias typed as non-readonly. For runtime protection use `Object.freeze` (shallow) or a deep-freeze helper.

**Q1. What does `as const` do?**

**A.** It makes the compiler infer the most specific type: literals are not widened, object properties become `readonly`, and arrays become `readonly` tuples. It only affects types. At runtime nothing changes and the object is still mutable.

**Q2. How do you build a union type from an array of strings without writing the values twice?**

**A.** Declare the array with `as const` and index it with `number`: `const ROLES = ['admin','user'] as const; type Role = (typeof ROLES)[number];`. For an object use `(typeof OBJ)[keyof typeof OBJ]` for values or `keyof typeof OBJ` for keys.

**Q3. What is the difference between `as const`, `readonly` annotation and `Object.freeze`?**

**A.** `as const` narrows the inferred type and adds `readonly` deeply (types only). A `readonly` annotation or `Readonly<T>` only makes top-level properties read-only (types only). `Object.freeze` freezes the object at runtime (shallow) and its return type is `Readonly<T>`. Use `as const` plus `Object.freeze` for both compile-time and runtime guarantees.

**Q4. What is a `const` type parameter (TS 5.0)?**

**A.** `function f<const T>(x: T)` makes the inference of `T` behave as if the argument had `as const`. So `f({ a: [1, 2] })` infers `{ readonly a: readonly [1, 2] }` and the caller does not have to remember to write `as const`. It only affects inference for literals written at the call site.

**Q5. Where does `as const satisfies X` help?**

**A.** `satisfies` checks that the value conforms to a type (catching typos and missing keys) while `as const` keeps the narrow literal types. Together you get validation plus precise, readonly inference, ideal for route tables, feature flags and config objects (TS 5.0+ for combining the two in one expression).

## [18. Optional and readonly Properties](../../typescript-notes/01-basics/018-optional-and-readonly-properties.md)

**Q. Tricky interview question**

```typescript
interface Cart { readonly items: string[] }
const c: Cart = { items: [] };
c.items.push('x');   // (1)
c.items = ['y'];     // (2) ❌ TS2540
const m: { items: string[] } = c;  // (3)
m.items = ['z'];     // (4)
```

**A.** (1) is allowed because `readonly` is shallow: it protects the property binding, not the array's contents. (2) is an error: `TS2540: Cannot assign to 'items' because it is a read-only property.` (3) is allowed: readonly does not take part in assignability, so `Cart` is assignable to the mutable type. (4) is then allowed, and it also changes `c.items` at runtime since both point to the same object. To really protect it, declare `readonly items: readonly string[]`, and remember all of this vanishes at runtime.

**Q1. What is the difference between `x?: string` and `x: string | undefined`?**

**A.** With `x?: string` the key may be omitted entirely. With `x: string | undefined` the key is required and you must write `x: undefined` explicitly. Reading both gives `string | undefined`. With `exactOptionalPropertyTypes`, the optional form additionally forbids assigning an explicit `undefined`.

**Q2. Is `readonly` deep? How do you make it deep?**

**A.** No, it is shallow and compile-time only. For nested protection use `readonly T[]` arrays, a recursive `DeepReadonly<T>` mapped type, `as const` for literals, and `Object.freeze` for runtime. Libraries like Immer give immutability by producing new objects.

**Q3. What do `Partial`, `Required` and `Readonly` do?**

**A.** They are mapped types: `Partial<T>` = `{ [K in keyof T]?: T[K] }`, `Required<T>` = `{ [K in keyof T]-?: T[K] }`, `Readonly<T>` = `{ readonly [K in keyof T]: T[K] }`. `-?` and `-readonly` remove the modifiers. `Partial` is the usual type for PATCH payloads and `useState` update objects.

**Q4. Why is `readonly` useful in Redux if Immer already handles immutability?**

**A.** Immer makes updates safe inside reducers, but selectors, components and middleware receive state that must not be mutated. Typing state as `readonly` (or using `Readonly<T>`) catches accidental `state.list.push()` outside reducers at compile time. Inside `createSlice` the draft is typed as writable (`WritableDraft`) so reducers still compile.

**Q5. Can you assign an object with a `readonly` property to a type where it is mutable?**

**A.** Yes. Property-level `readonly` is ignored by assignability (a long-standing unsoundness). Arrays differ: `readonly T[]` is NOT assignable to `T[]` (TS4104). Do not rely on `readonly` as a security boundary.

## [19. null and undefined + strictNullChecks](../../typescript-notes/01-basics/019-null-undefined-strictnullchecks.md)

**Q. Tricky interview question**

```typescript
console.log(typeof null, typeof undefined);
console.log(null == undefined, null === undefined);
const n = null as string | null;           // variables, so TS 5.x does not flag always-nullish literals
const z = 0 as number | null;
const e = '' as string;
const u = undefined as { x: number } | undefined;
console.log(n ?? 'a', z ?? 'a', e || 'a', u?.x);
```

**A.** Output is `object undefined`, then `true false`, then `a 0 a undefined`. `typeof null === 'object'` is a historic JavaScript quirk (TypeScript still types `null` as its own type). `==` treats `null` and `undefined` as equal but `===` does not, which is why `x != null` is the idiomatic way to check for both. `??` only replaces `null`/`undefined`, so `0 ?? 'a'` is `0`, while `'' || 'a'` is `'a'` because `||` replaces every falsy value. `undefined?.x` short-circuits to `undefined`. (Note: TS 5.6+ reports error TS2871 "This expression is always nullish" if you write the literals `null ?? 'a'` or `undefined?.x` directly, so the example uses typed variables, as real code does.)

**Q1. What does `strictNullChecks` change?**

**A.** `null` and `undefined` become their own types and are no longer assignable to every other type. A `string` is always a string; to allow absence you write `string | null` or `string | undefined`. Any dereference of such a union (`x.length`) is an error until you narrow it. Without it, TypeScript lets null/undefined flow everywhere and you lose most of the safety.

**Q2. `null` vs `undefined`: which to use and when?**

**A.** `undefined` = "not provided/uninitialised" (missing property, optional parameter, `find` result, function with no return). `null` = "explicitly empty" (a nullable SQL column, JSON from an API, a cleared form value, `useRef(null)`). Pick a convention at the API boundary (SQL Server NULL becomes JSON `null`), and use `x != null` when you want to treat both the same.

**Q3. Difference between `?.`, `??` and `!`?**

**A.** `a?.b` safely reads `b`, producing `undefined` if `a` is null/undefined. `a ?? b` picks `b` only when `a` is null/undefined (not for `0`, `''`, `false`). `a!` is a compile-time assertion that `a` is neither null nor undefined with NO runtime check, so a wrong assumption still crashes.

**Q4. How do you filter nulls out of an array and keep the type clean?**

**A.** `arr.filter((x): x is NonNullable<typeof x> => x != null)` or a reusable `isPresent<T>(v: T): v is NonNullable<T>` guard. (TypeScript 5.5 infers type predicates for simple inline arrow functions like `x => x !== null`, but an explicit guard works in every 5.x version.) `filter(Boolean)` does not narrow the type.

**Q5. What does `noUncheckedIndexedAccess` add?**

**A.** It makes array and index-signature access return `T | undefined` (`arr[0]` is `string | undefined`), catching out-of-bounds reads. It is not part of `strict`; many strict codebases enable it, accepting a few extra checks for more safety.

## [20. Type Assertions (as) and the Non-null Assertion (!)](../../typescript-notes/01-basics/020-type-assertions-and-non-null.md)

**Q. Tricky interview question**

```typescript
interface Dog { name: string; bark(): void }
interface Cat { name: string; meow(): void }

const d: Dog = { name: 'Tommy', bark() {} };
const asCat = d as Cat;                   // (1) ❌
// error TS2352: Conversion of type 'Dog' to type 'Cat' may be a mistake because neither type sufficiently overlaps with the other. If this was intentional, convert the expression to 'unknown' first.

const animal: { name: string } = d;       // widen Dog to its common supertype
const sneaky = animal as Cat;             // (2) compiles!
const x = 'hello' as unknown as number;   // (3) compiles (double assertion)
console.log(x + 1);                       // (4) what is printed?
```

**A.** (1) fails: `Dog` and `Cat` each have a member the other lacks, so neither is assignable to the other and TS2352 is reported. (2) compiles: `{ name: string }` is a supertype of `Cat`, so a downcast is "comparable". This is the false sense of security: the real object is a Dog, so `sneaky.meow()` would crash at runtime. (3) compiles through `unknown`. (4) prints `hello1`: the value is still the string `'hello'`, `+` concatenates, and TypeScript believes it is a number. Assertions change the compile-time view only; they never convert values.

**Q1. What is the difference between a type assertion and a type cast in other languages?**

**A.** A cast in Java/C# may convert the value or check it at runtime (and throws if invalid). A TypeScript assertion is purely a compile-time instruction: it is erased, performs no check and no conversion. If the assertion is wrong, the failure appears later as a runtime error.

**Q2. When is `as` acceptable?**

**A.** At boundaries where you have knowledge the compiler lacks: DOM lookups of elements you control, `useRef` setups, test code and mocks, narrowing `unknown` right after a real runtime check, and initial state typing (`{ token: null } as Session`). Avoid it for external data (HTTP bodies, JSON, DB rows); validate with a guard or Zod.

**Q3. What does `!` do, and why is it risky?**

**A.** `x!` removes `null` and `undefined` from the type of `x` at compile time only. If `x` really is null, the next dereference throws. It hides a bug rather than handling it. Prefer `?.`, `??`, an explicit check, or a `must()` helper that throws a descriptive error.

**Q4. Why does `'abc' as number` fail but `'abc' as unknown as number` succeed?**

**A.** TypeScript requires the source and target types to be comparable (one assignable to the other). `string` and `number` are not, so TS2352. `unknown` is comparable with every type, so splitting the assertion into two steps always compiles. It is an intentional escape hatch and usually a smell.

**Q5. How does `as` differ from `satisfies`?**

**A.** `as T` overrides the inferred type with `T` and can hide missing or wrong properties. `satisfies T` (TS 4.9+) only validates that the value is assignable to `T` and keeps the more precise inferred type. Use `satisfies` for config/route tables, and keep `as` for the rare case where you really know better.
