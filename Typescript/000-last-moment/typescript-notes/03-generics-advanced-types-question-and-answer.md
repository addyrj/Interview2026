# Generics Advanced Types Q&A

## Important scenario Q&A

**Q. A generic utility uses any and callers lose autocomplete. What relationship should you model?**

**A.** Capture the input-output relationship with a generic constraint and returned type. Test good inferences and ensure invalid arguments fail compilation.

## [41. Generics Basics](../../typescript-notes/03-generics-advanced-types/041-generics-basics.md)

**Q. Tricky interview question**

```typescript
function id<T>(x: T): T { return x; }
const a = id("a");  // type?
let b = id("a");    // type?
const t1: "a" = a;  // compiles?
b = "zzz";          // compiles?
console.log(a, b);
// Output:
// a zzz
```

**A.** `a` has the literal type `"a"` (a `const` keeps the narrow inferred literal), so `const t1: "a" = a` compiles. `b` is declared with `let`, so the inferred type widens to `string`, and `b = "zzz"` compiles. (Verified: assigning `a` to type `1` gives `error TS2322: Type '"a"' is not assignable to type '1'.`) Types are erased, so the output is just `a zzz`. This shows that generic inference follows the same literal-widening rules as ordinary variables.

**Q1. What problem do generics solve compared to `any`?**

**A.** `any` turns off checking, so the output is unrelated to the input. A generic keeps a **relationship** between types (`T` in and `T` out), so the compiler still checks every use. One implementation, many typed uses.

**Q2. Inference vs explicit type arguments — when do you need explicit?**

**A.** Inference works when `T` appears in parameters. If `T` only appears in the return type (`new Map<K, V>()`, `useState<Order | null>(null)`, `JSON.parse<T>`-style helpers), TS has nothing to infer from, so specify it.

**Q3. What does `T` mean inside the function body?**

**A.** An unknown type that could be anything; you can only use operations valid for all types. `x.length` on `T` is an error (`TS2339: Property 'length' does not exist on type 'T'`). Add a constraint (`T extends { length: number }`) to unlock members.

**Q4. Difference between `function f<T>(x: T)` and `function f(x: unknown)`?**

**A.** `unknown` forgets the type after the call; generics remember it and can return it (`T`). Use `unknown` when you do not need the link.

**Q5. What is `<const T>` (TS 5.0)?**

**A.** A modifier that makes inference behave as if arguments were written with `as const`, keeping literal/readonly tuple types: `function tuple<const T extends readonly unknown[]>(x: T): T`. Useful for route tables and config helpers. Not available before 5.0.

## [42. Generic Functions](../../typescript-notes/03-generics-advanced-types/042-generic-functions.md)

**Q. Tricky interview question**

```typescript
function pick<T, K extends keyof T>(obj: T, key: K): T[K] { return obj[key]; }
const order = { id: "o1", total: 250, paid: true };
const x = pick(order, "total");
const y = pick(order, Math.random() > 2 ? "id" : "paid");
console.log(x, y);
// Output:
// 250 true
```
**Question:** What are the types of `x` and `y`?

**A.** `x: number` (since `K = "total"` and `T["total"]` is `number`). `y: string | boolean` — the key expression has type `"id" | "paid"`, so `K` is that union and `T[K]` distributes to `string | boolean`. Output is `250 true` because `Math.random() > 2` is always false, so the key is `"paid"`. The lesson: the return type is **computed from the key's type**, not from the runtime key.

**Q1. How does TypeScript infer `T` when several arguments mention it?**

**A.** It gathers a candidate from each argument and picks the best common supertype among them. If none of them is a supertype of the rest (e.g. `string` vs `number`) you get an error on the later argument (TS2345). Use two type parameters if the arguments may differ.

**Q2. Arrow generic in `.tsx` — why `<T,>`?**

**A.** In TSX, `<T>` is parsed as the start of a JSX element. The trailing comma (or `<T extends unknown>`) makes the parser treat it as a type parameter list.

**Q3. What does `NoInfer<T>` do and when was it added?**

**A.** TS 5.4 intrinsic type that blocks inference at a position, so `T` is inferred only from other positions. Use it for defaults/initial values (`createFsm(states, initial: NoInfer<S>)`).

**Q4. Generic function type vs generic type alias?**

**A.** `type Fn = <T>(x: T) => T` — type parameter belongs to **each call** (the function stays generic). `type Fn<T> = (x: T) => T` — `T` is fixed when you *use* the alias (`Fn<number>`), and the function is not generic. Different semantics.

**Q5. How do you type a higher-order function like `debounce` without losing parameter types?**

**A.** Use a tuple type parameter for the arguments: `function debounce<A extends unknown[], R>(fn: (...args: A) => R, ms: number): (...args: A) => void`. `A` captures the exact parameter list so the returned function has identical parameters.

## [43. Generic Constraints (extends)](../../typescript-notes/03-generics-advanced-types/043-generic-constraints-extends.md)

**Q. Tricky interview question**

```typescript
function pass<T extends string | number>(x: T): T { return x; }
const a = pass("hi");
const b = pass(5);
const c: "hi" = a;
const d: 5 = b;
console.log(a, b);
// Output:
// hi 5
```
**Q:** Why are `a` and `b` literal types here, but `id("a")` with an unconstrained `T` and `let` is `string`?

**A.** When the constraint includes primitive types (`string | number`), TypeScript keeps the **literal** inference (`"hi"`, `5`) because widening would break the constraint-driven intent. So `const c: "hi" = a` compiles. This is the trick behind `K extends string` APIs (event names, route keys) that return exact literal types — it is why `on<K extends keyof Events>(name: K)` preserves the key. With an unconstrained `T` and a `let` variable the result widens to `string`.

**Q1. Does `T extends X` mean inheritance?**

**A.** No — it means "assignable to X" (structural). Any type with at least X's members (including unions of subtypes, literals) satisfies it.

**Q2. Why can't I `return { id: "x" }` from `<T extends { id: string }>(): T`?**

**A.** `T` may be a *narrower subtype* chosen by the caller (extra required fields). A fresh `{ id }` is not necessarily a `T` (TS2322 "could be instantiated with a different subtype"). Take a factory or the value as a parameter, or return the constraint type.

**Q3. What is `K extends keyof T` used for?**

**A.** To accept only valid property names of `T` and return `T[K]` precisely (`pick`, `getField`, typed `sort by key`). It's the backbone of type-safe property access.

**Q4. Can a constraint reference another type parameter or itself?**

**A.** Yes: `<T, K extends keyof T>`, `<T extends Comparable<T>>` (F-bounded / recursive constraint) for things like `sort<T extends { compareTo(o: T): number }>`.

**Q5. Constraint vs default type parameter?**

**A.** Constraint = what types are *allowed*; default = what `T` becomes if *not inferred/provided*. Often together: `<T extends object = Record<string, unknown>>`. The default must satisfy the constraint.

## [44. Generic Interfaces and Classes](../../typescript-notes/03-generics-advanced-types/044-generic-interfaces-and-classes.md)

**Q. Tricky interview question**

```typescript
class Box<T> { constructor(public value: T) {} }
const a = new Box(5);
const b = new Box<number | string>(5);
// b = a;  // Does `const b: Box<number|string> = a` compile?
const c: Box<number | string> = a;
c.value = "now a string";
console.log(typeof a.value);
// Output:
// string
```

**A.** It **compiles** (verified) because TypeScript treats generic type arguments **covariantly** for property types, so `Box<number>` is assignable to `Box<number | string>`. But `c` and `a` are the *same object*, so writing a string through `c` silently corrupts `a` — at runtime `typeof a.value` is `"string"` while the compiler still believes it is `number`. TS is deliberately unsound here for mutable properties (usability over strictness). To be strict, make the property `readonly` or use `in`/`out` variance annotations (TS 4.7, topic 52).

**Q1. Generic interface vs generic function — when is `T` decided?**

**A.** Generic function: at each **call**. Generic interface/class: when the **type is referenced/instance created** (`Repository<Order>`, `new Stack<string>()`). Methods in a generic class can add their own type parameters too.

**Q2. Why can't a static member use the class's `T`?**

**A.** Statics live on the constructor function, shared by all instances regardless of `T`. Since `T` differs per instance type, TS reports TS2302. Give the static method its own `<U>`.

**Q3. How do you implement a generic interface in a class?**

**A.** Either fix it (`class OrderRepo implements Repository<Order>`) or pass through (`class MemRepo<T extends Entity> implements Repository<T>`). The class must satisfy every member with the substituted `T`.

**Q4. Can you create `new T()` in a generic class?**

**A.** No — `T` does not exist at runtime. Accept a constructor parameter typed `new () => T` (or `new (...args: any[]) => T`) and call that.

**Q5. When should a type parameter have a default?**

**A.** When most users use the same type and you want `Repo` to mean `Repo<unknown>` / `Result<T>` to mean `Result<T, string>`. Defaults must come after required parameters and must satisfy the constraint.

## [45. Default Type Parameters](../../typescript-notes/03-generics-advanced-types/045-default-type-parameters.md)

**Q. Tricky interview question**

```typescript
declare function create<T = string>(init?: T): T[];

const x = create();
const y = create(5);
const z = create<number>();
```
**What are the types of `x`, `y`, `z`?**

**A.** `x: string[]` (no inference candidate, so the default applies), `y: number[]` (inference from the argument wins over the default), `z: number[]` (explicit argument). Interviewers use this to check that you know **inference > default**, and that default is a fallback, not a forced type.

**Q1. What is a default type parameter and what is its syntax?**

**A.** A fallback type for a generic parameter, written `<T = Default>`. It is used when the caller does not supply `T` and inference has no candidate. It exists on interfaces, type aliases, classes and functions.

**Q2. In what order must type parameters with defaults appear?**

**A.** After all required ones (TS2706 otherwise). Later defaults may reference earlier parameters, e.g. `<T, K extends keyof T = keyof T>`.

**Q3. Why add a default when extending a public generic type?**

**A.** Backward compatibility. Existing code writes `Store<State>`; if you add `Store<State, Ext>` with no default, every usage fails with TS2314. With `Ext = {}` or `unknown`, old code still compiles. Redux Toolkit's `configureStore` generics use this idea heavily.

**Q4. Does the default override inference in generic functions?**

**A.** No. Inference runs first; the default is used only if no candidates exist. `makeList(1,2)` is `number[]` even with `<T = string>`.

**Q5. What is a good default for "unknown payload": `any` or `unknown`?**

**A.** `unknown`. It forces consumers to narrow, so it is type safe. `any` silently disables checking. Only use `any` as a default in rare cases like function-parameter positions where contravariance requires it (e.g. `(...args: any[]) => any` in constraints).

## [46. keyof with Generics](../../typescript-notes/03-generics-advanced-types/046-keyof-with-generics.md)

**Q. Tricky interview question**

```typescript
type A = keyof { [k: string]: number };
type B = keyof string[];
```
**What are `A` and `B`?**

**A.** `A` is `string | number`, because JS converts numeric keys to strings so an index signature accepts both. `B` is `number | "length" | "push" | "map" | ...` (all array method names plus `number`). Interviewers use this to see if you know `keyof` includes inherited members and numeric index signatures, so `keyof` of a class or array is rarely a short union.

**Q1. What does `keyof T` return?**

**A.** A union of the known public property names of `T` (string/number/symbol literal types). For `{a: 1; b: 2}` it is `"a" | "b"`. For an index signature it is `string | number`.

**Q2. Why do we need `K extends keyof T` instead of `key: string`?**

**A.** The constraint makes TypeScript (1) reject keys that are not in `T`, (2) infer `K` as the literal, and (3) let `T[K]` resolve to the exact property type. With plain `string`, indexing fails with TS7053 or returns `any`.

**Q3. How do you get only keys whose values are of a certain type?**

**A.** Use a mapped type plus indexed access: `{ [K in keyof T]-?: T[K] extends V ? K : never }[keyof T]`, as in `KeysMatching` above. The `-?` removes optionality so `undefined` does not leak into the union.

**Q4. What is the difference between `keyof typeof obj` and `keyof Type`?**

**A.** `typeof obj` first converts the runtime value to its type, then `keyof` gets the key names. It is the common pattern for `const` config objects: `type Role = keyof typeof ROLES`. `keyof Type` works directly on a type.

**Q5. How is `keyof` used in Redux Toolkit or React code?**

**A.** Generic reducers that update a form field (`updateField<K extends keyof Form>(key: K, value: Form[K])`), generic selectors `pick<K extends keyof State>`, and table/column components. The pattern ensures the `value` type always matches the field.

## [47. Mapped Types](../../typescript-notes/03-generics-advanced-types/047-mapped-types.md)

**Q. Tricky interview question**

```typescript
type Mystery<T> = { [K in keyof T]: T[K] };
type R = Mystery<[string, number]>;
type S = Mystery<{ a?: string }>;
```
**What are `R` and `S`?**

**A.** `R` is `[string, number]`, a tuple, not an object. Homomorphic mapped types over arrays and tuples map element-wise and keep the tuple shape. `S` is `{ a?: string }`; the optional modifier is preserved because `keyof T` makes the mapped type homomorphic. Compare `{ [K in "a"]: string }`, which has no such copying. Also note: homomorphic mapped types distribute over unions of object types.

**Q1. What is a mapped type, and give an example from the standard library?**

**A.** A type that loops over keys with `[K in Keys]`. `Partial<T> = { [K in keyof T]?: T[K] }`, `Readonly<T>`, `Pick<T, K> = { [P in K]: T[P] }` and `Record<K, V> = { [P in K]: V }` are all mapped types.

**Q2. How do `-?` and `-readonly` work?**

**A.** `-?` removes the optional flag (so `T[K]` no longer includes `undefined` from optionality) and `-readonly` removes readonly. `+` is the default prefix. `Required<T>` is `{ [K in keyof T]-?: T[K] }`.

**Q3. What is key remapping with `as` and what is it used for?**

**A.** TS 4.1 lets you rename keys: `{ [K in keyof T as `get${Capitalize<K & string>}`]: () => T[K] }`. If the `as` clause yields `never`, the key is dropped, which gives filtering (`OmitByType`). Without `as`, `Omit` has to use `Pick<T, Exclude<keyof T, K>>`.

**Q4. What does "homomorphic" mean here?**

**A.** A mapped type of the form `{ [K in keyof T]: ... }` where T is a type parameter. It preserves modifiers (`?`, `readonly`) of the original, maps arrays and tuples element by element, and distributes over unions.

**Q5. What are the performance and readability caveats?**

**A.** Deeply recursive mapped types (like `DeepPartial` on huge generated types) can slow the compiler and hit "Type instantiation is excessively deep" (TS2589). Hover output may show the expanded shape, which is hard to read; wrap with a named alias and keep each mapping small.

## [48. Conditional Types](../../typescript-notes/03-generics-advanced-types/048-conditional-types.md)

**Q. Tricky interview question**

```typescript
type IsAny<T> = 0 extends 1 & T ? true : false;
type T1 = IsAny<any>;
type T2 = IsAny<unknown>;
type T3 = IsAny<never>;
```
**What are `T1`, `T2`, `T3`?**

**A.** `T1 = true`, `T2 = false`, `T3 = false`. `1 & any` is `any`, and `0 extends any` is true. For `unknown`, `1 & unknown` is `1`, and `0` does not extend `1`. For `never`, `1 & never` is `never`; since `T` is not the checked (naked) type here (the checked type is `0`) distribution does not apply, so the answer is false. This trick is a classic for detecting `any`.

**Q1. What is a conditional type?**

**A.** `T extends U ? X : Y`, a type-level ternary. It resolves to `X` if T is assignable to U, else `Y`. Used by `Exclude`, `Extract`, `NonNullable`, `ReturnType`, `Awaited`.

**Q2. What is a distributive conditional type?**

**A.** When the checked type is a naked type parameter and a union is supplied, TypeScript applies the condition to each union member and unions the results. `Exclude<"a"|"b", "a">` gives `"b"` because of this. Wrap in `[T]` to disable.

**Q3. Why does `IsNever<never>` return `never`?**

**A.** `never` is an empty union, so distribution produces an empty union of results. Use `[T] extends [never]`.

**Q4. Why do I need `as` casts when returning conditional types from generic functions?**

**A.** Inside the body T is unknown, so the compiler cannot decide which branch applies; the conditional stays deferred and no concrete value is assignable to it. Options: cast, overloads, or restructure with a lookup map type (`Map[K]`) which is easier for the compiler.

**Q5. When prefer a lookup type over a conditional type?**

**A.** When the mapping is a fixed set of keys. `interface Actions { "cart/add": X }` plus `Actions[K]` is faster and more readable than a nested chain of `extends ? :`. Conditionals are for structural tests (is it a function, array, Promise?).

## [49. infer Keyword](../../typescript-notes/03-generics-advanced-types/049-infer-keyword.md)

**Q. Tricky interview question**

```typescript
type Overloaded = {
  (x: string): string;
  (x: number): number;
};
type R = ReturnType<Overloaded>;
```
**What is `R`?**

**A.** `number`. When inferring from a type with several call signatures (overloads), TypeScript uses the **last** signature. That is why `ReturnType` and `Parameters` of overloaded functions are surprising. Interviewers use this to test whether you know `infer` has limits: it cannot see all overloads. Workaround: handle each signature manually or avoid overloading in types you need to infer from.

**Q1. What does `infer` do?**

**A.** It introduces a type variable inside the `extends` clause of a conditional type and lets TypeScript fill it by matching. `T extends (...a: any[]) => infer R ? R : never` captures the return type.

**Q2. How are `ReturnType`, `Parameters` and `Awaited` implemented?**

**A.** `ReturnType<T> = T extends (...args: any) => infer R ? R : any`; `Parameters<T> = T extends (...args: infer P) => any ? P : never`; `Awaited` recursively unwraps thenables with `infer`.

**Q3. What is the difference between `infer` in covariant and contravariant positions with the same name?**

**A.** Multiple candidates from covariant positions (return, property) are unioned. From contravariant positions (parameters) they are intersected. The `UnionToIntersection` trick above relies on this.

**Q4. What happens with overloaded functions?**

**A.** Inference picks the last overload signature. Other overloads are ignored.

**Q5. How would you extract the props of a React component or the state shape from a Redux store?**

**A.** `ComponentProps<typeof Comp>` (uses infer), and `ReturnType<typeof store.getState>` for `RootState` and `typeof store.dispatch` for `AppDispatch`. This is exactly how RTK's recommended typing works.

## [50. Template Literal Types](../../typescript-notes/03-generics-advanced-types/050-template-literal-types.md)

**Q. Tricky interview question**

```typescript
type Split<S extends string> = S extends `${infer A}.${infer B}` ? [A, B] : [S];
type X = Split<"a.b.c">;
```
**What is `X`?**

**A.** `["a", "b.c"]`. With two `infer` slots, TypeScript assigns the **shortest possible match to the first slot** and puts the rest in the last one, so the string is split only at the first `.`. For a full split you recurse: `` S extends `${infer A}.${infer B}` ? [A, ...Split<B>] : [S] `` which gives `["a","b","c"]`. This is a classic type-challenge.

**Q1. What are template literal types and when were they added?**

**A.** String literal types built with backticks and `${}` placeholders, added in TS 4.1. They compute new string types from unions and other string-like types.

**Q2. What can go inside `${}` in a type?**

**A.** `string`, `number`, `bigint`, `boolean`, `null`, `undefined`, literal types and unions of these. Objects or arrays are errors.

**Q3. How do unions behave inside a template literal?**

**A.** They distribute as a cross product: `` `${"a"|"b"}-${1|2}` `` yields four strings. Beware very large products (TS2590).

**Q4. How do you extract route params with types?**

**A.** Use `infer` with recursion on `` `${string}:${infer P}/${infer Rest}` `` as in `RouteParams` above. Libraries like Express's typed `RouteParameters` do the same, which is why `req.params.id` is typed when the path is a literal.

**Q5. Which intrinsic string types exist?**

**A.** `Uppercase`, `Lowercase`, `Capitalize`, `Uncapitalize`. They are compiler built-ins (not definable in userland) and are applied to literal types and unions.

## [51. Recursive Types](../../typescript-notes/03-generics-advanced-types/051-recursive-types.md)

**Q. Tricky interview question**

```typescript
type Json = string | number | boolean | null | Json[] | { [k: string]: Json };
const a: Json = { when: new Date() }; // ❌
// error TS2322: Type '{ when: Date; }' is not assignable to type 'Json'.
//   Type 'Date' is not assignable to type '{ [k: string]: Json; }'.
//     Index signature for type 'string' is missing in type 'Date'.
```
**Does this compile? Why or why not?**

**A.** No. `Date` is an object but has no string index signature, and its members (`getTime` etc.) are functions, so it is not assignable to `Json`. The compiler says: `Index signature for type 'string' is missing in type 'Date'`. This reveals that JSON only contains primitives, arrays and plain objects; Dates must be serialised to strings first. The same reason, `undefined` and functions are not in `Json`.

**Q1. How do you type a JSON value?**

**A.** `type Json = string | number | boolean | null | Json[] | { [k: string]: Json }`. Allowed since TS 3.7 because the recursion sits inside array/object positions.

**Q2. Why does `type A = A | string` fail?**

**A.** The alias is resolved eagerly at the top level and refers to itself immediately (TS2456). Wrap the recursive reference in an object, array or tuple type, or use an interface.

**Q3. What is the limit for recursive conditional types, and how to extend it?**

**A.** Around 50 levels (TS2589) for ordinary recursion; since TS 4.5, tail-recursive conditionals are evaluated iteratively and can reach 1000. Use an accumulator so the recursive call is the entire branch result.

**Q4. How would you implement `DeepReadonly`?**

**A.** `type DeepReadonly<T> = { readonly [K in keyof T]: T[K] extends object ? DeepReadonly<T[K]> : T[K] }`. Handle functions and arrays explicitly if needed, otherwise functions get mapped as objects.

**Q5. How are recursive types used in React/Redux?**

**A.** Tree components (menus, comments), normalised state selectors, `DeepPartial<Settings>` for patch actions, and `JsonValue` for logging/analytics payloads.

## [52. Variance (covariance / contravariance) Basics](../../typescript-notes/03-generics-advanced-types/052-variance-covariance-contravariance-basics.md)

**Q. Tricky interview question**

```typescript
interface Animal { name: string }
interface Dog extends Animal { breed: string }

let a: (x: Dog) => void = (x: Animal) => {};
let b: (x: Animal) => void = (x: Dog) => {}; // ❌
```
**Which line fails under `--strict`, and which compiles without `strictFunctionTypes`?**

**A.** Line `a` compiles (a function accepting `Animal` can accept `Dog`: contravariant OK). Line `b` fails: `Type '(x: Dog) => void' is not assignable to type '(x: Animal) => void'`. Without `strictFunctionTypes` (i.e. `strict: false`) both compile because function parameters are bivariant. Method shorthand declarations remain bivariant even with the flag, which is why `handle(a: Animal): void` interface members behave differently from `handle: (a: Animal) => void` properties.

**Q1. Explain covariance and contravariance with an example.**

**A.** Covariant: `Promise<Dog>` fits `Promise<Animal>` (output). Contravariant: `(a: Animal) => void` fits `(d: Dog) => void` (input), because the function handles more than needed. Rule of thumb: producing (out) is covariant, consuming (in) is contravariant, doing both is invariant.

**Q2. What does `strictFunctionTypes` do?**

**A.** It makes function type parameters contravariant (checked strictly) for function type literals and properties. Methods declared with method shorthand, constructors and some callbacks in lib.d.ts stay bivariant for compatibility.

**Q3. Why is `T[]` covariant if `push` writes T?**

**A.** A deliberate unsound trade-off for usability; making arrays invariant would break very common code. Use `readonly T[]` for guaranteed-safe covariance.

**Q4. What do `in` and `out` annotations on type parameters do?**

**A.** TS 4.7+ lets you declare intended variance. The compiler verifies it against the structure (TS2636 if you lie) and uses it for faster type comparisons of deep generic types.

**Q5. How does variance matter in React/Redux typing?**

**A.** Callback props (`onChange`, `Dispatch`) are contravariant in their argument, so a handler for a wider type can be passed to a narrower slot. For Redux `Dispatch`, a function accepting a union of actions can be used where a narrower action is dispatched, not the reverse. Mixing these up gives the "Types of parameters are incompatible" errors.

## [53. Utility Types — Partial, Required, Readonly](../../typescript-notes/03-generics-advanced-types/053-utility-types-partial-required-readonly.md)

**Q. Tricky interview question**

```typescript
interface User { name: string; address: { city: string } }
const u: Readonly<User> = { name: "A", address: { city: "Pune" } };
u.address.city = "Delhi";
u.name = "B"; // ❌ error TS2540: Cannot assign to 'name' because it is a read-only property.
```
**Which lines compile?**

**A.** `u.address.city = "Delhi"` compiles because `Readonly` is shallow, only top-level properties get `readonly`. `u.name = "B"` fails: `error TS2540: Cannot assign to 'name' because it is a read-only property.` A related surprise: `Readonly<T>` has **no runtime effect**; the object is still mutable via a cast or JS code. Use `Object.freeze` (shallow) or Immer's frozen drafts (what Redux Toolkit uses) for runtime protection.

**Q1. How would you implement `Partial` and `Required`?**

**A.** `type Partial<T> = { [K in keyof T]?: T[K] }` and `type Required<T> = { [K in keyof T]-?: T[K] }`. `-?` removes the optional modifier.

**Q2. Are these deep or shallow? How to make them deep?**

**A.** Shallow. Write a recursive mapped type (`DeepPartial`, `DeepReadonly`) that applies the modifier at each object level, taking care of arrays and functions.

**Q3. Does `Readonly` freeze the object at runtime?**

**A.** No, only the type checker enforces it. For runtime use `Object.freeze` (shallow) or libraries like Immer. `as const` also yields readonly types for literals.

**Q4. When would you choose `Partial<Pick<T, K>>` over `Partial<T>`?**

**A.** When only specific fields may change (PATCH endpoint). It documents the allowed fields and blocks changing the ones you do not list, e.g. `id` or `createdAt`.

**Q5. What is a common pitfall using `Partial` for function options?**

**A.** Using `Partial<Options>` as an options bag, then forgetting defaults: inside, every field can be `undefined`. Merge with defaults and return a `Required<Options>` so the rest of the code is clean.

## [54. Utility Types — Pick, Omit, Record](../../typescript-notes/03-generics-advanced-types/054-utility-types-pick-omit-record.md)

**Q. Tricky interview question**

```typescript
type Shape =
  | { kind: "circle"; radius: number }
  | { kind: "square"; side: number };
type NoKind = Omit<Shape, "kind">;
```
**What is `NoKind`?**

**A.** `{}`. `Omit<T, K>` uses `keyof T`, and for a union `keyof (A | B)` is only the **common** keys (`"kind"`). After removing `kind`, no keys remain, so the result is `{}`; `radius` and `side` are lost. Fix with a distributive omit: `type DistOmit<T, K extends PropertyKey> = T extends unknown ? Omit<T, K> : never`. This is the classic "why did my union lose its fields" interview trap.

**Q1. Difference between `Pick` and `Omit`?**

**A.** `Pick` is an allowlist (keep these keys), `Omit` is a denylist (drop these keys). Use `Pick` for small views, `Omit` when you want almost everything. With `Omit`, new fields added later automatically flow through, which can leak data, so for security-sensitive DTOs prefer `Pick`.

**Q2. Why does `Omit<User, "typo">` not error?**

**A.** `Omit`'s constraint is `K extends keyof any` (`string | number | symbol`), not `keyof T`, so any key is accepted. Write your own `StrictOmit` if you want checking.

**Q3. What is `Record<K, V>` and how is it better than an index signature?**

**A.** A mapped type `{ [P in K]: V }`. With a union of literals as `K` it demands every key (exhaustive), catches missing cases when the union grows, and gives autocomplete. An index signature accepts any string key.

**Q4. How do you make `Omit` work on a union?**

**A.** Distribute it with a conditional type: `T extends unknown ? Omit<T, K> : never`.

**Q5. Implement `Pick` and `Record` from scratch.**

**A.** `type MyPick<T, K extends keyof T> = { [P in K]: T[P] }` and `type MyRecord<K extends keyof any, V> = { [P in K]: V }`.

## [55. Utility Types — Exclude, Extract, NonNullable](../../typescript-notes/03-generics-advanced-types/055-utility-types-exclude-extract-nonnullable.md)

**Q. Tricky interview question**

```typescript
type T1 = Extract<string | number | (() => void), Function>;
type T2 = Exclude<"a" | "b" | "c", "a" | "z">;
type T3 = NonNullable<string | null | undefined | 0>;
```
**What are T1, T2, T3?**

**A.** `T1 = () => void` (the only member assignable to `Function`). `T2 = "b" | "c"` (`"z"` is just ignored because Exclude only removes members that actually exist). `T3 = string | 0`, since `NonNullable` removes only `null` and `undefined`, not falsy values like `0` or `""`. Common trap: people think `NonNullable` is the same as "truthy". Also remember `NonNullable<T> = T & {}` in TS 4.8+, which also makes `NonNullable<unknown>` equal `{}`.

**Q1. How are `Exclude` and `Extract` implemented?**

**A.** `type Exclude<T, U> = T extends U ? never : T` and `type Extract<T, U> = T extends U ? T : never`. They work because conditional types distribute over naked union type parameters.

**Q2. What is the difference between `Exclude` and `Omit`?**

**A.** `Exclude` filters **members of a union**. `Omit` removes **properties of an object type**. `Omit` is implemented using `Exclude` on `keyof T` plus `Pick`.

**Q3. How has `NonNullable` changed in recent TypeScript?**

**A.** Before TS 4.8: `T extends null | undefined ? never : T`. Since 4.8: `T & {}`, which improved narrowing (`NonNullable<T>` for a generic `T` now narrows inside `if (x != null)`). Behaviour for concrete unions is the same.

**Q4. How do you get one variant out of a discriminated union?**

**A.** `Extract<Union, { type: "x" }>`. Works because the object member is assignable to `{ type: "x" }`. This also covers Redux action unions, e.g. `Extract<Action, { type: "cart/add" }>["payload"]`.

**Q5. How would you implement "remove null from every property" (a `NonNullableFields<T>`)?**

**A.** `type NonNullableFields<T> = { [K in keyof T]: NonNullable<T[K]> }`. A mapped type applying `NonNullable` per property; add `-?` to also make them required.

## [56. Utility Types — ReturnType, Parameters, ConstructorParameters, InstanceType](../../typescript-notes/03-generics-advanced-types/056-utility-types-returntype-parameters-constructorparameters-instancetype.md)

**Q. Tricky interview question**

```typescript
class Order { constructor(public id: number) {} }
type A = InstanceType<typeof Order>;
type B = typeof Order;
type C = Order;
// Which two are the same type? What is `typeof Order` exactly?
```

**A.** `A` and `C` are the same (`Order`, the instance shape). `B` is the **constructor function type** `typeof Order` (`new (id: number) => Order` plus static members). A class name in a *type* position means the instance; in a *value* position it means the constructor. This is why `InstanceType<Order>` fails and `InstanceType<typeof Order>` works.

**Q1. How is `ReturnType` implemented?**

**A.** `type ReturnType<T extends (...args: any) => any> = T extends (...args: any) => infer R ? R : any`. A conditional type with `infer R` captures whatever sits in the return position. `Parameters` does the same with `infer P` in the parameter position.

**Q2. Why do we write `ReturnType<typeof fn>` and not `ReturnType<fn>`?**

**A.** `fn` is a value; type arguments need a type. `typeof fn` (type-position `typeof`) converts the value to its type. The error otherwise is TS2749.

**Q3. How would you type a generic `debounce` that preserves the wrapped function's signature?**

**A.** `function debounce<F extends (...a: any[]) => void>(fn: F, ms: number): (...args: Parameters<F>) => void`. `Parameters<F>` keeps names and optional/rest params; callers get full autocomplete.

**Q4. Get the resolved type of an `async` service function for the frontend.**

**A.** `type Res = Awaited<ReturnType<typeof svc>>`. `ReturnType` alone yields `Promise<X>`; `Awaited` (TS 4.5+) strips it, including nested promises.

**Q5. What happens with overloads and generic functions?**

**A.** For overloads the **last** signature is used. For generic functions, type parameters are replaced by their constraints (`unknown` if none), so `ReturnType<typeof identity>` for `<T>(x: T) => T` gives `unknown`.

## [57. Utility Types — Awaited, NoInfer, Uppercase/Lowercase](../../typescript-notes/03-generics-advanced-types/057-utility-types-awaited-noinfer-uppercase-lowercase.md)

**Q. Tricky interview question**

```typescript
type A = Awaited<Promise<string> | number>;
type B = Awaited<{ then(cb: (v: boolean) => void): void }>;
type C = Awaited<Promise<number>[]>;
```

**A.** `A = string | number` (distributes over the union). `B = boolean` - `Awaited` works on any **thenable** (`PromiseLike`), not just real `Promise`. `C = Promise<number>[]` - an **array** of promises is not a thenable, so nothing is unwrapped (to await the elements use `Promise.all` or `Awaited<Promise<number>>[]`). Interviewers like this because many people believe `Awaited` "goes deep into arrays"; it does not - `Promise.all`'s own return type does the mapping with a mapped tuple.

**Q1. Why was `Awaited<T>` added in TS 4.5, and how does it relate to `Promise.all`?**

**A.** Before 4.5 `await` and `Promise.all` used ad-hoc rules to unwrap promises, and `await` on a generic `T` could not be typed correctly. `Awaited<T>` is the single recursive definition of "what you get after `await`". `Promise.all` is typed as `Promise<{ -readonly [P in keyof T]: Awaited<T[P]> }>`, so tuples keep per-element resolved types.

**Q2. What problem does `NoInfer<T>` (TS 5.4) solve? Give an example.**

**A.** It prevents a parameter from contributing inference candidates for `T`. In `createFSM<S extends string>(states: S[], initial: NoInfer<S>)`, `S` is inferred only from `states`, so passing an `initial` that is not in the list is an error instead of silently widening `S`. Before 5.4 people used tricks like `T & {}` or `[T][T extends any ? 0 : never]`.

**Q3. How do you get the type a thunk or API function **resolves to**?**

**A.** `Awaited<ReturnType<typeof fn>>`. For an RTK thunk, `Awaited<ReturnType<typeof thunk>>` is the fulfilled/rejected action; for the plain payload use `Awaited<ReturnType<typeof payloadCreator>>`.

**Q4. What do `Capitalize`, `Uppercase`, `Lowercase`, `Uncapitalize` do, and are they distributive?**

**A.** They are intrinsic string-literal transformers implemented inside the compiler (you cannot write them in plain TS). They distribute over unions: `Capitalize<"a" | "b">` = `"A" | "B"`. They are most useful inside template literal types and key remapping (`as`) to generate names like `onClick` or `SET_AMOUNT`.

**Q5. How do you convert `"payment_success"` to `"paymentSuccess"` at type level?**

**A.** Use a recursive conditional type with `infer` and template literals: split at `_`, `Uncapitalize` the first part, `Capitalize` the rest, and concatenate. The intrinsics do the case change, template literal types do the splitting (topic 50 and 49).

## [58. Branded / Nominal Types](../../typescript-notes/03-generics-advanced-types/058-branded-nominal-types.md)

**Q. Tricky interview question**

```typescript
type UserId = string & { readonly __brand: "UserId" };
declare const id: UserId;

const s: string = id; // (1)
const m: Map<string, number> = new Map(); // (2)
m.set(id, 1); // (3)
const back: UserId = "usr_1"; // (4) ❌
```

**A.** (1) **compiles** - a brand is a *subtype* of its base, so it widens to `string` freely. (2)/(3) **compile**: `UserId` is a `string`, so it works as a Map key (and at runtime it is just the string). (4) is an **error**: the plain literal `"usr_1"` lacks the phantom `__brand`. This asymmetry is the whole design - **brand → base is free, base → brand needs a constructor**.
```typescript
type UserId2 = string & { readonly __brand: "UserId" };
const back: UserId2 = "usr_1"; // ❌
// error TS2322: Type 'string' is not assignable to type 'UserId2'.
//   Type 'string' is not assignable to type '{ readonly __brand: "UserId"; }'.
```

**Q1. What is nominal typing and how do you emulate it in TypeScript?**

**A.** Nominal typing means two types are compatible only if they have the same **declared name**; TypeScript is structural, so same shape means compatible. You emulate nominal types with **branding**: intersect a base type with a phantom tag (`string & { __brand: "UserId" }`) so otherwise identical types become incompatible, with no runtime cost.

**Q2. Why not just use a class `UserId` wrapping a string?**

**A.** A class allocates an object per id, breaks `JSON.stringify`/equality (`===`), complicates SQL parameter binding and Redux serializability. Brands are erased: the runtime value stays a primitive string. Also private fields in classes make classes nominal-ish, but at the cost above.

**Q3. Where should the cast to a branded type live?**

**A.** In **smart constructors / validators at the system boundary**: Zod schema with `.brand()`, a `parseUserId` function, or a DB mapper. Everything inside the core then passes branded values and never re-validates. Enforce with a lint rule (`no-restricted-syntax` on `as UserId`) so casts do not spread.

**Q4. How do branded types help with money and units?**

**A.** `Paise` and `Rupees` are both `number`, so `rupees + paise` compiles and gives a 100x bug. With brands the addition requires explicit conversion helpers (`toRupees`), making unit mistakes compile errors. Arithmetic returns plain `number`, so wrap arithmetic in helpers (`addPaise(a, b): Paise`).

**Q5. `unique symbol` brand vs string-key brand - which is better?**

**A.** The `unique symbol` key (`declare const brand: unique symbol; T & { [brand]: Tag }`) cannot be written by consumers (the symbol is not exported), so the brand cannot be faked with an object literal. The string key `__brand` is simpler and shows nicely in error messages (as seen above), but is forgeable. Libraries like Zod use a symbol-based `BRAND` for this reason.

## [59. Distributive Conditional Types](../../typescript-notes/03-generics-advanced-types/059-distributive-conditional-types.md)

**Q. Tricky interview question**

```typescript
type Wrap<T> = T extends any ? { v: T } : never;
type NoDist<T> = [T] extends [any] ? { v: T } : never;

type P = Wrap<string | number>;
type Q = NoDist<string | number>;
type R = Wrap<boolean>;
type S = Wrap<never>;
```

**A.** `P = { v: string } | { v: number }` (two object types). `Q = { v: string | number }` (one object whose `v` is the union). `R = { v: true } | { v: false }` because `boolean` is `true | false`. `S = never` - distributing over an empty union gives an empty result. Proof:
```typescript
type Wrap2<T> = T extends any ? { v: T } : never;
const p: Wrap2<string | number> = { v: "x" }; // OK, matches { v: string }
const bad: Wrap2<string | number> = { v: "x" as string | number }; // ❌
// error TS2322: Type '{ v: string | number; }' is not assignable to type '{ v: string; } | { v: number; }'.
//   Type '{ v: string | number; }' is not assignable to type '{ v: number; }'.
//     Types of property 'v' are incompatible.
//       Type 'string | number' is not assignable to type 'number'.
//         Type 'string' is not assignable to type 'number'.
```

**Q1. When is a conditional type distributive?**

**A.** When the checked type is a **naked type parameter** (`T extends U ? ...` where `T` is a type parameter, not `[T]`, `T[]` or an object containing it) and a **union** is supplied. TS evaluates the conditional once per member and unions the results. `Exclude`, `Extract` and `NonNullable` (pre-4.8) rely on it.

**Q2. How do you prevent distribution?**

**A.** Wrap both sides of `extends` in a tuple: `[T] extends [U] ? X : Y`. The union is then compared as a whole. Used in `IsNever`, `IsEqual`-style helpers, and when you need "all members satisfy U".

**Q3. Why does `type IsNever<T> = T extends never ? true : false` return `never` for `never`?**

**A.** `never` is the empty union. A distributive conditional maps over each member; with zero members the result is the empty union, i.e. `never` again - the branches never run. The fix is `[T] extends [never] ? true : false`.

**Q4. How would you write a type that returns the keys of a discriminated union's discriminant values?**

**A.** `type Tags<E extends { type: string }> = E extends unknown ? E["type"] : never` - it distributes, so you get `"PLACED" | "PAID" | "CANCELLED"`. Even simpler is `E["type"]` (indexed access on a union already unions the results), but the distributive form allows per-member transformation (like `Extract<E, { type: K }>`).

**Q5. How does distribution affect `boolean` and enums?**

**A.** `boolean` is `true | false`, so a distributive conditional returns two branches (`Flip<boolean>` = `"yes" | "no"`). A union enum distributes over its members too. If you need to treat `boolean` as one unit, use `[T] extends [boolean]`.

## [60. Type-level Programming Patterns](../../typescript-notes/03-generics-advanced-types/060-type-level-programming-patterns.md)

**Q. Tricky interview question**

```typescript
type Mystery<T extends unknown[]> = T extends [infer H, ...infer R] ? [...Mystery<R>, H] : [];
type X = Mystery<[1, 2, 3]>;
type Y = Mystery<[]>;
type Z = Mystery<number[]>;
```

**A.** `Mystery` is `Reverse`. `X = [3, 2, 1]`, `Y = []`. `Z = []`: a plain array `number[]` is not assignable to the tuple pattern `[infer H, ...infer R]` (which needs at least one element), so the conditional takes the false branch and returns `[]`. Lesson: type-level list code assumes **tuples**; always test with `number[]` and `readonly` inputs.
```typescript
type Rev2<T extends unknown[]> = T extends [infer H, ...infer R] ? [...Rev2<R>, H] : [];
const z: Rev2<number[]> = [1]; // ❌
// error TS2322: Type '[number]' is not assignable to type '[]'.
//   Source has 1 element(s) but target allows only 0.
```

**Q1. What building blocks make TypeScript's type system Turing-complete-ish?**

**A.** Conditional types (branching), `infer` (pattern matching/binding), recursive type aliases (loops), tuple types with variadic spreads (data structures and counters), template literal types (string processing) and mapped types (iteration over keys). Together they can encode arithmetic, parsers, even simple interpreters (type-challenges).

**Q2. Implement `Get<T, "a.b.c">`.**

**A.** `type Get<T, P extends string> = P extends `${infer H}.${infer R}` ? H extends keyof T ? Get<T[H], R> : never : P extends keyof T ? T[P] : never`. Split off the head at the first dot, check it is a key, recurse into `T[H]`; when no dot remains, read the last key. Pair it with `Path<T>` for autocomplete of valid paths.

**Q3. How do you "add numbers" in types?**

**A.** Build tuples of that length with a tail-recursive `BuildTuple<N, Acc>` and concatenate: `[...BuildTuple<A>, ...BuildTuple<B>]["length"]`. TS has no numeric arithmetic in types; the tuple length is the integer representation. Limit: depth ~1000 for tail recursion.

**Q4. What is the recursion limit and how do you work around it?**

**A.** Non-tail recursive conditional types fail around 50 levels (`TS2589`); tail-recursive ones (TS 4.5+) can iterate to about 1000. Work around by using an accumulator parameter so the recursive call is in tail position, by processing in chunks, or by moving the logic to runtime codegen.

**Q5. When is type-level programming a bad idea in a team codebase?**

**A.** When it slows the compiler/IDE (deep recursion over big unions), produces unreadable error messages, or reimplements something the runtime schema already knows. Prefer Zod/`z.infer`, `as const`, `keyof typeof`, and keep clever types in a small, tested, documented `types/` module.
