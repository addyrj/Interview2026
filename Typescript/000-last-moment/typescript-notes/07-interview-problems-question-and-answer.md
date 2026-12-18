# Interview Problems Q&A

## Important scenario Q&A

**Q. How do you design a typed event emitter without casts at every call?**

**A.** Map event names to payload types and make registration and emission generic over those names. Compile-test incorrect event and payload combinations.

## [101. Implement DeepPartial and DeepReadonly](../../typescript-notes/07-interview-problems/101-implement-deeppartial-and-deepreadonly.md)

**Q. Tricky interview question**

```typescript
// tricky.ts — what is the type of R, and does the last line compile?
type DeepPartial<T> = T extends (infer U)[] ? DeepPartial<U>[]
  : T extends object ? { [K in keyof T]?: DeepPartial<T[K]> } : T;

type R = DeepPartial<{ a: { b: number }[] }>; // what is R?
const r: R = { a: [{}] }; // does this compile?
console.log(JSON.stringify(r)); // prints {"a":[{}]}
```

**A.** `R` is `{ a?: { b?: number }[] }`. The array branch makes the **element** deep-partial, so `{}` is a valid element and the code compiles. Note the property `a` is optional but the **array itself** is not sparse. A common wrong answer: "arrays are not objects so they stay unchanged". Without the `(infer U)[]` branch, a homomorphic mapped type would still handle arrays correctly (TS maps over elements), the explicit branch just makes intent clear and works on generic `T` too.

**Q1. Why are `Partial` and `Readonly` called shallow?**

**A.** They are one-level mapped types: `{ [K in keyof T]?: T[K] }`. `T[K]` is used as-is, so nested object types are untouched.

**Q2. How do you stop the recursion?**

**A.** A conditional type base case: `T extends Primitive | Function | Date ? T : ...`. Without it functions, `Date`, `Map` etc. get structurally mapped and lose their meaning.

**Q3. Does TypeScript limit recursion depth?**

**A.** Yes. Instantiation depth is capped (about 50 for plain recursion, more with tail-recursive conditional types since TS 4.5). Very deep or self-referential types give "Type instantiation is excessively deep and possibly infinite" (TS2589).

**Q4. How does `DeepReadonly` treat arrays and tuples?**

**A.** A homomorphic mapped type (`{ readonly [K in keyof T]: ... }` where `T` is a type parameter) preserves tuple and array shape and adds `readonly`, so `string[]` becomes `readonly string[]`.

**Q5. DeepPartial for PATCH: what runtime risk remains?**

**A.** The type only describes shape, it does not validate. Clients may send extra or wrongly-typed keys, so validate with Zod (`schema.deepPartial()` exists in Zod 3) before merging.

## [102. Implement Pick, Omit, Record from Scratch](../../typescript-notes/07-interview-problems/102-implement-pick-omit-record-from-scratch.md)

**Q. Tricky interview question**

```typescript
// tricky.ts — why does Omit lose the discriminant?
type Shape = { kind: "circle"; r: number } | { kind: "square"; side: number }; // union
type NoKind = Omit<Shape, "r">; // what is this?
const x: NoKind = { kind: "circle" }; // compiles
console.log(Object.keys(x)); // prints [ 'kind' ]
```

**A.** `keyof (A | B)` is only the **common** keys, here just `"kind"`. `Omit<Shape, "r">` therefore picks from `"kind"` only, giving `{ kind: "circle" | "square" }` and losing `r` and `side` completely. `Omit` and `Pick` are **not distributive**. Fix with a distributive wrapper: `type DistOmit<T, K extends PropertyKey> = T extends unknown ? Omit<T, K> : never`. This question separates people who memorised the utilities from people who understand them.

**Q1. Implement `Pick`.**

**A.** `type Pick<T, K extends keyof T> = { [P in K]: T[P] }`. The constraint is required for `T[P]` to be legal and it makes the mapped type homomorphic so `readonly`/`?` carry over.

**Q2. Implement `Omit` and explain why `K extends keyof any`.**

**A.** `type Omit<T, K extends keyof any> = Pick<T, Exclude<keyof T, K>>`. `keyof any` is `string | number | symbol`, so you may pass keys that do not exist, which is useful for generic code but hides typos.

**Q3. What is the difference between `Record<string, T>` and `{ [k: string]: T }`?**

**A.** Practically none, `Record<string, T>` expands to an index signature. The difference is readability and that `Record` also accepts literal unions (`Record<"a" | "b", T>`) giving exact required keys.

**Q4. Why does `Record<Status, number>` help maintainability?**

**A.** Required keys equal the union members, so adding a member to the union produces a compile error everywhere an exhaustive map exists (labels, colors, counters).

**Q5. How do you implement `Omit` without `Exclude`?**

**A.** With key remapping: `{ [P in keyof T as P extends K ? never : P]: T[P] }` (TS 4.1+). Mapping a key to `never` drops it, and `keyof T` as source keeps modifiers.

## [103. Type-safe Event Emitter](../../typescript-notes/07-interview-problems/103-type-safe-event-emitter.md)

**Q. Tricky interview question**

```typescript
// tricky.ts — is this emitter really type-safe? Spot the hole.
class TypedEmitter<E extends object> {
  emit<K extends keyof E>(event: K, payload: E[K]): void {} // the "obvious" signature
}
interface Ev { a: number; b: string } // two events
const em = new TypedEmitter<Ev>(); // instance
const evName = (Math.random() > 0.5 ? "a" : "b") as "a" | "b"; // a union of event names, e.g. from a variable

em.emit(evName, "oops"); // compiles! K = "a" | "b" so payload = number | string
em.emit(evName, 1); // compiles too, even if evName is "b" at runtime
console.log("both compile"); // prints both compile (types are fine, runtime would be wrong)
```

**A.** When the event name is a **union**, `K` is inferred as `"a" | "b"` and `E[K]` becomes `number | string`, so *any* of the payloads is accepted for *any* of the events. The simple signature is **unsound for union arguments**. The fix is to turn the call into a **union of valid `[event, payload]` tuples** using a distributive conditional, so each pair stays linked:

```typescript
// tricky-fixed.ts — distributive rest-args make the pair inseparable
class SafeEmitter<E extends object> {
  emit<K extends keyof E>(...args: K extends K ? [event: K, payload: E[K]] : never): void {} // K extends K distributes over the union
}
interface Ev { a: number; b: string } // two events
const em = new SafeEmitter<Ev>(); // instance
const evName = (Math.random() > 0.5 ? "a" : "b") as "a" | "b"; // union again

em.emit("a", 1); // ok
em.emit("b", "x"); // ok

// ❌ wrong payload for a literal event
em.emit("a", "wrong");
// error TS2345: Argument of type 'string' is not assignable to parameter of type 'number'.

// ❌ a union name can no longer be paired with an arbitrary payload
em.emit(evName, 1);
// error TS2345: Argument of type '["a" | "b", 1]' is not assignable to parameter of type '[event: "a", payload: number] | [event: "b", payload: string]'.
//   Type '["a" | "b", 1]' is not assignable to type '[event: "b", payload: string]'.
//     Type at position 0 in source is not compatible with type at position 0 in target.
//       Type '"a" | "b"' is not assignable to type '"b"'.
//         Type '"a"' is not assignable to type '"b"'.
```
The user must now **narrow** `evName` (`if (evName === "a") em.emit(evName, 1)`) first, which is exactly the safe behaviour.

**Q1. Why `K extends keyof E` instead of `event: string`?**

**A.** A generic `K` captures the **literal** type of the argument ("paid") so `E[K]` can look up that event's payload. `string` throws away the literal, so there is nothing to look up.

**Q2. Why is one cast needed inside the implementation?**

**A.** The internal `Map<keyof E, Set<Function>>` cannot express "the handler stored under key `K` has parameter `E[K]`" (a correlated-type limitation). We keep the **public API strictly typed** and cast once internally. This is acceptable because the only entry points (`on`/`emit`) are typed.

**Q3. Object-payload map vs tuple map: which is better?**

**A.** Object payload (`credited: { userId; amount }`) is easier to evolve (add optional fields without breaking). Tuple map matches Node's variadic `emit(event, ...args)` and is what `EventEmitter<T>` in `@types/node` expects.

**Q4. How do you prevent memory leaks?**

**A.** Return an unsubscribe function from `on`, provide `once`, clean up in React `useEffect`, and set `emitter.setMaxListeners` deliberately in Node.

**Q5. How would you type `off(event, handler)`?**

**A.** Same signature as `on`: `off<K extends keyof E>(event: K, handler: (payload: E[K]) => void)`. Handler identity matters, so an inline arrow can never be removed, which is why returning an unsubscribe closure is preferred.

## [104. Typed Pub/Sub](../../typescript-notes/07-interview-problems/104-typed-pub-sub.md)

**Q. Tricky interview question**

```typescript
// tricky.ts — what does Namespace give for a topic with TWO dots?
type Namespace<K extends string> = K extends `${infer N}.${string}` ? N : never; // first-dot split
type A = Namespace<"order.item.added">; // ?
type B = Namespace<"heartbeat">; // ?
const a: A = "order"; // compiles
console.log(a); // prints order
```

**A.** `A` is `"order"` and `B` is `never`. Template-literal inference with ``${infer N}.${string}`` is **non-greedy for the first placeholder**: `N` takes the shortest prefix up to the **first** dot, so `"order.item.added"` gives `"order"`. A topic without a dot does not match the pattern, hits the `: never` branch, and **disappears from the union**, so a dotless topic can never be subscribed through a namespace. For nested namespaces use a recursive type that accumulates segments (`"order" | "order.item"`).

**Q1. Pub/Sub vs the Observer pattern?**

**A.** Observer has subjects that know their observers directly. Pub/Sub adds a **broker/bus in the middle** so publishers and subscribers do not know each other, and often supports topics, wildcards and async delivery.

**Q2. How do you give a wildcard handler a correctly-typed payload?**

**A.** Build a **distributed union** over matching topics: `{ [K in Matching]: { topic: K; payload: T[K] } }[Matching]`. The `topic` field becomes a discriminant, so `if (msg.topic === "...")` narrows `payload`.

**Q3. What guarantees does in-process pub/sub NOT give?**

**A.** No persistence, retries, ordering across processes, or delivery after a crash. For that use Azure Service Bus / Event Grid / Kafka, and type the message contracts with the **same** topic map shared as a package.

**Q4. Why `Promise.allSettled` for fan-out?**

**A.** `Promise.all` rejects as soon as one handler fails and hides the others' results; `allSettled` waits for all and reports each outcome, so one bad subscriber cannot break the publisher.

**Q5. How do you version payloads safely?**

**A.** Add optional fields only (backward compatible), or version the topic name (`"order.created.v2"`) and keep both in the topic map during migration. Validate incoming messages from the network with Zod, since types do not exist at runtime.

## [105. Typed fetch Wrapper with Generics](../../typescript-notes/07-interview-problems/105-typed-fetch-wrapper-with-generics.md)

**Q. Tricky interview question**

```typescript
// tricky.ts — what is the type of `x`, and is that sensible?
async function get<T>(url: string): Promise<T> { return (await fetch(url)).json() as Promise<T>; } // wrapper
async function demo() {
  const x = await get("/anything"); // no <T> given
  const y: string = await get("/anything"); // T inferred from the declared variable type
  console.log(typeof x, typeof y); // prints (at runtime depends on server)
}
demo(); // compile-only
```

**A.** `x` is **`unknown`**: when `T` has no inference sites it defaults to its constraint, which is `unknown`. `y` compiles because TypeScript infers `T = string` from the **return-type context** (contextual typing from the annotation). That is a trap: `const y: string = await get(...)` *looks* checked but is just as unproven as `get<string>`. A function whose generic appears **only in the return type** is effectively a type assertion in disguise, which is why senior reviewers push for schema-driven return types (`z.infer<S>`) where `T` is tied to an **argument**.

**Q1. Why does `res.json()` return `any`, and what do you do about it?**

**A.** `JSON.parse` can return anything, so the DOM lib types it as `Promise<any>` for convenience. Immediately assign it to `unknown` (or pass through a schema) so you must narrow or validate before use.

**Q2. Does `fetch` reject on a 404?**

**A.** No. It only rejects on network failure/abort. Check `res.ok` (or `res.status`) and throw your own `HttpError`.

**Q3. Generic `<T>` on a return type: is that type-safe?**

**A.** It is a **claim**, equivalent to `as T`. Real safety comes from runtime validation (Zod, Valibot) where `T = z.infer<typeof schema>`, so the type and the check cannot drift.

**Q4. How do you type a POST helper?**

**A.** `post<TRes, TBody>(url, body: TBody): Promise<TRes>`. Default `TBody = unknown`, or tie both to an endpoint map (`Api[K]["body"]`, `Api[K]["res"]`) so the route decides both.

**Q5. How do you cancel requests and avoid race conditions in React?**

**A.** Pass an `AbortController.signal` to `fetch`, abort in the effect cleanup, and ignore `AbortError`. Libraries like React Query / RTK Query do this and also dedupe and cache.

## [106. Typed Redux Slice from Scratch](../../typescript-notes/07-interview-problems/106-typed-redux-slice-from-scratch.md)

**Q. Tricky interview question**

```typescript
// tricky.ts — why does cleared() take NO argument but added(item) takes one?
import { createSlice, type PayloadAction } from "@reduxjs/toolkit"; // RTK

const s = createSlice({
  name: "cart", initialState: { items: [] as string[] }, // state
  reducers: {
    cleared(state) { state.items = []; }, // no action param
    ping(state, _a: PayloadAction<void>) { state.items.length; }, // PayloadAction<void>
    maybe(state, a: PayloadAction<string | undefined>) { state.items.push(a.payload ?? ""); }, // optional payload
  },
});

s.actions.cleared(); // no args
s.actions.ping(); // no args
s.actions.maybe(); // payload may be omitted
s.actions.maybe("x"); // or given
console.log(s.actions.maybe.type); // prints cart/maybe
```

**A.** RTK computes each creator's signature from the reducer's **second parameter type**: no parameter or `PayloadAction<void>` -> `() => ...`; `PayloadAction<string | undefined>` -> **optional** parameter `(payload?: string)`; `PayloadAction<string>` -> required. The mechanism is the same conditional-type logic you wrote in the Basic example: `[P] extends [void]`, then `undefined extends P`. The brackets `[P] extends [void]` stop the conditional from **distributing** over a union payload.

**Q1. How does `createSlice` know the type of `state` inside reducers?**

**A.** The `reducers` option is contextually typed by `ValidateSliceCaseReducers<State, CR>`, where `State` is inferred from `initialState`. Declare `initialState` with an explicit type (`const initialState: CartState = ...`) so unions and `null` are not narrowed away.

**Q2. Why wrap a conditional type in `[P] extends [void]`?**

**A.** Without brackets the conditional is **distributive** over naked type parameters, so a union payload splits into branches. Wrapping both sides in tuples switches distribution off.

**Q3. What does `NoInfer<S>` (TS 5.4) do here?**

**A.** It blocks `S` from being inferred through the `reducers` argument. Without it, a reducer annotated `(state: Wrong, ...)` could change `S`; with it, `S` comes only from `initialState` and mismatches become errors.

**Q4. Why does Redux Toolkit let you "mutate" state?**

**A.** Immer wraps the state in a draft proxy, records the mutations and produces a new immutable object. The types still show `state: CartState` (mutable), so the compiler cannot warn you about mutating **outside** a reducer.

**Q5. How do `RootState` and `AppDispatch` stay in sync with the store?**

**A.** Derive them: `ReturnType<typeof store.getState>` and `typeof store.dispatch`. Never hand-write them, and export typed `useAppSelector`/`useAppDispatch` hooks so components never pass generics.

## [107. Discriminated Union State Machine](../../typescript-notes/07-interview-problems/107-discriminated-union-state-machine.md)

**Q. Tricky interview question**

```typescript
// tricky.ts — why does the exhaustive check compile here?
type Shape = { kind: "circle"; r: number } | { kind: "square"; s: number }; // two shapes

function area(x: Shape): number {
  if (x.kind === "circle") return Math.PI * x.r ** 2; // circle
  if (x.kind === "square") return x.s ** 2; // square
  const _never: never = x; // x is never here
  return _never; // fine
}
const bad = { kind: "triangle", b: 1 } as unknown as Shape; // lies to the compiler
console.log(Number.isNaN(area(bad))); // what happens at runtime?
```

**A.** It compiles because after both `if`s TypeScript has narrowed `x` to `never`. At **runtime** the lie (`as unknown as Shape`) bypasses the types, `area(bad)` reaches `return _never` and silently returns the object where a number is expected; `Number.isNaN` of a non-number returns `false`, so it prints `false`. Exhaustiveness checks protect you from **your own forgotten cases**, not from untrusted data. For API boundaries, add a runtime default that **throws** (``throw new Error(`Unhandled: ${JSON.stringify(x)}`)``) or validate with Zod before the data enters the typed world.

**Q1. What makes a union "discriminated"?**

**A.** Every member has a property with a **literal type** (the discriminant, e.g. `status`). Checking it (`===`, `switch`) narrows the union to the matching member.

**Q2. How does the `never` exhaustive check work?**

**A.** After all cases are handled the variable's type is `never`. Assigning it to a `never` variable compiles; if a case is missing, the remaining member is not assignable to `never` and you get `TS2322`. That makes adding a new state a compile-time to-do list.

**Q3. State machine vs useState with booleans?**

**A.** The machine has exactly the valid states and explicit transitions, so impossible combinations cannot exist. Booleans allow 2^n combinations, most invalid, and the UI needs defensive checks.

**Q4. What is the typestate pattern?**

**A.** Encode the current state in the **type** of the value and make each operation accept one state type and return the next. `pay(succeeded)` becomes a type error. Best for in-memory workflows where one code path holds the value; for DB-backed state use a runtime transition table, as the server cannot know the type.

**Q5. When would you use XState instead?**

**A.** When you need hierarchical/parallel states, timers (`after`), actors, visualisation, or the machine is shared across teams. For 4-6 states a union plus `switch` is simpler and has zero dependencies.

## [108. Branded IDs (UserId vs OrderId)](../../typescript-notes/07-interview-problems/108-branded-ids-userid-vs-orderid.md)

**Q. Tricky interview question**

```typescript
// tricky.ts — which lines compile?
type Brand<T, B extends string> = T & { readonly __brand: B }; // helper
type UserId = Brand<string, "UserId">; // user id
declare const u: UserId; // a branded value

const s: string = u; // (1)
const l = u.length; // (3)
// ❌ (2) concatenation returns plain string
const t: UserId = u + "x";
// error TS2322: Type 'string' is not assignable to type 'UserId'.
//   Type 'string' is not assignable to type '{ readonly __brand: "UserId"; }'.
console.log(s, l); // never run, compile-only
```

**A.** (1) **compiles**: `UserId` is a subtype of `string`. (3) **compiles**: it is still a string, so `.length` exists. (2) **fails**: `u + "x"` has type plain `string` (string concatenation returns `string`, the brand is lost), so assigning it to `UserId` gives `TS2322: Type 'string' is not assignable to type 'UserId'`. Branding is therefore **one-directional**: you can always widen to the base type, but any operation that produces a new value (concat, `slice`, arithmetic) loses the brand, which is exactly the behaviour you want for IDs.

**Q1. Why does TypeScript need branding at all?**

**A.** Typing is **structural**, so two aliases of `string` are identical. Branding adds a distinguishing (phantom) property so the structures differ. Classes with `private` members are nominal by accident; branding gives that for any primitive.

**Q2. Is there any runtime cost?**

**A.** None. The brand exists only in the type system, erased on compile. The value is the raw string or number.

**Q3. `__brand` property vs `unique symbol` key: which is better?**

**A.** A `unique symbol` key cannot be accidentally satisfied by an object literal containing `__brand: "UserId"` and does not show up in autocomplete as a normal property. The string-key version is simpler to read in error messages. Both are fine; be consistent.

**Q4. How do you make branded types work with validation libraries?**

**A.** Zod: `z.string().uuid().brand<"UserId">()`. `parse` validates and returns the branded type. Valibot has `v.brand("UserId")`. This ties **validation to the type** so you cannot get a branded value without passing the check.

**Q5. Where would you NOT brand?**

**A.** Local variables and short-lived strings where mix-ups are impossible. Brand IDs that cross function/module boundaries, amounts with units, and values that were validated/sanitised (`SafeHtml`, `NormalizedEmail`).

## [109. Typed curry / compose / pipe](../../typescript-notes/07-interview-problems/109-typed-curry-compose-pipe.md)

**Q. Tricky interview question**

```typescript
// tricky.ts — what are the types of x and y, and which line errors?
type Fn<A extends unknown[] = any[], R = any> = (...args: A) => R; // shape
declare function pipe<A extends unknown[], B, C>(f1: Fn<A, B>, f2: Fn<[B], C>): Fn<A, C>; // overload

const f = pipe((a: number, b: number) => a + b, (n) => n.toFixed(1)); // n is contextually typed
const x = f(1, 2); // x: string
console.log(x); // prints 3.0 if run
// ❌ f needs two arguments because the FIRST function decides the parameters
f(1);
// error TS2554: Expected 2 arguments, but got 1.
```

**A.** In `pipe`, only the **first function** may take multiple arguments (`A extends unknown[]`), every later one takes exactly one (the previous result `[B]`). The parameter `n` in the second function needs **no annotation**: TypeScript infers `B = number` from the first argument and uses it as the contextual type for the second (left-to-right inference through overloads). That contextual flow is why `pipe` is written with parameters in **left-to-right order**, while `compose`, whose first-written function is the *last* to run, needs more annotations.

**Q1. Difference between `pipe` and `compose`?**

**A.** Same chain, opposite order. `pipe(f, g)(x) = g(f(x))` (reads left to right), `compose(f, g)(x) = f(g(x))` (mathematical order, used by Redux `compose` for enhancers/middleware).

**Q2. Why overloads and not a single variadic signature?**

**A.** A variadic `...fns: Fn[]` cannot say "output of item *i* equals input of item *i+1*". Overloads link neighbouring type parameters explicitly. A mapped-tuple approach exists but is hard to read and fragile; libraries (RxJS, fp-ts) ship overloads up to 9-10.

**Q3. What is currying vs partial application?**

**A.** Currying transforms a function of N arguments into N nested unary functions. Partial application fixes some arguments and returns a function for the rest. Flexible `curry` helpers (lodash, Ramda) support both styles.

**Q4. How do you type `curry` for exactly N arguments?**

**A.** Recurse on the parameter tuple: `A extends [infer H, ...infer T] ? (arg: H) => Curried<T, R> : R`. For multi-argument calls build the union of prefixes and drop the supplied part (`Rest`).

**Q5. How would you type an **async** pipe?**

**A.** Each step may return `T | Promise<T>`. Use `Awaited<B>` for the next input: `pipeAsync<A, B, C>(f1: Fn<A, B>, f2: Fn<[Awaited<B>], C>): (...a: A) => Promise<Awaited<C>>`. `Awaited` needs **TS 4.5+**.

## [110. Type-safe Builder Pattern](../../typescript-notes/07-interview-problems/110-type-safe-builder-pattern.md)

**Q. Tricky interview question**

```typescript
// tricky.ts — why does build() compile after calling the same setter twice?
interface Cfg { host: string; port: number } // target
class CfgBuilder<Set extends keyof Cfg = never> { // phantom set
  private constructor(private readonly d: Partial<Cfg>) {} // private
  static create(): CfgBuilder { return new CfgBuilder({}); } // start
  host(h: string): CfgBuilder<Set | "host"> { return new CfgBuilder({ ...this.d, host: h }); } // add host
  port(p: number): CfgBuilder<Set | "port"> { return new CfgBuilder({ ...this.d, port: p }); } // add port
  build(this: [Exclude<keyof Cfg, Set>] extends [never] ? CfgBuilder<Set> : { missing: Exclude<keyof Cfg, Set> }): Cfg {
    return (this as CfgBuilder<Set>).d as Cfg; // proven by the this-check
  }
}
const c = CfgBuilder.create().host("a").host("b").port(80).build(); // two host() calls
console.log(c.host, c.port); // prints b 80
```

**A.** It compiles and prints `b 80`: `Set | "host"` applied twice is still just `"host" | "port"`, and the **last value wins** at runtime. A union type has no notion of "how many times". To **forbid duplicates** remove the setter once used (the generic `Builder` in the Advanced example does this with `Exclude<keyof T, Set>`), or make the setter's `this` type require `"host"` to be absent from `Set`.

**Q1. What is a phantom type parameter?**

**A.** A type parameter that is not used to store data but to carry **compile-time information** (here, which keys are set). It has no runtime representation.

**Q2. Why a `this` parameter on `build`?**

**A.** A `this` parameter lets a method declare what **type of receiver** it accepts. When the builder's `Set` is incomplete, the receiver type becomes `{ missing: ... }`, so the call fails and the message names the missing keys. It is erased at runtime.

**Q3. Why return a new builder from each setter?**

**A.** Because each step has a **different type** (`Set` grows), returning `this` would keep the old type. Immutability also makes partially-built templates reusable.

**Q4. How do key-remapped mapped types create setters?**

**A.** ``{ [K in keyof T as `with${Capitalize<K & string>}`]-?: (v: T[K]) => ... }`` generates a `withX` method for every key `K`, with the right value type, and `-?` strips optionality so setters stay callable.

**Q5. Builder vs object literal with defaults?**

**A.** A literal plus `satisfies`/required fields is simpler and should be the default. A builder pays off for **many optional parts, ordering rules, derived values or a step-wise DSL** (queries, test fixtures, HTTP requests, form definitions).

## [111. Typed Dependency Injection Container](../../typescript-notes/07-interview-problems/111-typed-dependency-injection-container.md)

**Q. Tricky interview question**

**"`register` ends with `return this as unknown as Container<...>`. Isn't that a lie? Why is it still safe?"**

**A.** At runtime it IS the same object; only its *type* changes. This is the **type-state pattern**: the mutable object is the same, but each chain step gives it a "narrower view" that records progress, like a builder. It is safe as long as (1) you never keep using the *old* reference expecting old behaviour, and (2) `resolve` checks `keyof TReg` while the runtime `Map` really has those keys. The cast hides the mutation; the cure is to use the **returned** container (chain or reassign), not the original variable. Hindi: type बदलता है, object नहीं; इसलिए हमेशा *returned* container इस्तेमाल करो।

**Q1. Why depend on interfaces and not concrete classes?**

**A.** So any implementation (real, fake, in-memory) satisfies the contract structurally. TypeScript is structural, so a plain object literal `{ charge: ... }` is a valid `Gateway`. This enables unit tests without mocking libraries. Hindi: interface contract है, इसलिए fake object भी चलता है।

**Q2. How does `Container<TReg & Record<K, V>>` accumulate the registry?**

**A.** Each `register` is generic over `K extends string` (kept as a literal) and `V` (inferred from the factory return). The return type intersects the old registry with `Record<K, V>`. `keyof (A & B)` = `keyof A | keyof B`, so `resolve` sees all keys.

**Q3. Singleton vs transient: how would you model it?**

**A.** Store the lifetime next to the factory. Singleton: cache by key/token on first resolve. Transient: call the factory every time. Scoped (per HTTP request) = a child injector created in middleware, discarding its cache at end of request.

**Q4. How do you detect circular dependencies?**

**A.** Keep a `resolving` stack. If the token is already on the stack when resolved, throw `Cycle: A -> B -> A` (see the Advanced example). Compile time cannot detect it for runtime factories.

**Q5. What is the `declare readonly _phantom: T` field in `Token<T>`?**

**A.** A **phantom type**: the field never exists at runtime (`declare`), but it makes `Token<Logger>` and `Token<number>` structurally *different* so `inject.get(LOGGER)` can infer `Logger`. Without any use of `T`, TypeScript would treat all tokens as the same type.

## [112. Typed Route Params Extraction (template literal types)](../../typescript-notes/07-interview-problems/112-typed-route-params-extraction.md)

**Q. Tricky interview question**

**"What do these evaluate to: `ExtractParams<'/a/:x/:y'>`, `ExtractParams<'/files/:name.json'>`, `ExtractParams<'/orders/:orderId/'>`?"**

```typescript
type Equal<X, Y> = (<T>() => T extends X ? 1 : 2) extends (<T>() => T extends Y ? 1 : 2) ? true : false;
type Expect<T extends true> = T;
type ExtractParams<P extends string> =
  P extends `${string}:${infer Name}/${infer Rest}` ? Name | ExtractParams<`/${Rest}`>
  : P extends `${string}:${infer Name}` ? Name : never;
type A = Expect<Equal<ExtractParams<'/a/:x/:y'>, 'x' | 'y'>>; // compiles: 'x' | 'y'
type B = Expect<Equal<ExtractParams<'/files/:name.json'>, 'name.json'>>; // compiles: dot naam ka hissa ban gaya
type C = Expect<Equal<ExtractParams<'/orders/:orderId/'>, 'orderId'>>; // compiles: trailing slash theek
```

**A.** (1) `'x' | 'y'`; (2) `'name.json'`, because the extractor only splits on `/`, so the param name swallows the `.json` suffix. If you support extensions, add a refinement `Name extends `${infer N}.${string}` ? N : Name`. (3) `'orderId'`: the first pattern matches with `Rest = ''`, then `ExtractParams<'/'>` has no `:` and returns `never`. Hindi: extractor सिर्फ `/` पर तोड़ता है, इसलिए `.json` नाम में चला जाता है।

**Q1. What are template literal types and what makes `infer` special inside them?**

**A.** Types built like strings: `type Id = `order_${number}``. With `infer`, the compiler captures the part of a string literal that matches the placeholder, like a regex capture group, but at compile time.

**Q2. Why does `ExtractParams<string>` give `never`?**

**A.** `string` is not a literal, so nothing can match `:${infer Name}`. Both branches fail and the conditional falls through to `never`. Hence "pass literals" (a `const` declaration keeps the literal type).

**Q3. How does Express type `req.params` for you?**

**A.** `app.get<Route extends string>(path: Route, ...handlers: RequestHandler<RouteParameters<Route>>[])`. `RouteParameters` is the same trick with extra rules (optional `?`, wildcard, regex). So `/orders/:orderId` gives `{ orderId: string }` automatically.

**Q4. Params are always `string`. How do you get a `number`?**

**A.** URL segments are strings. Parse and validate at the boundary (`Number()` + `Number.isInteger`, or `z.coerce.number()` in Zod) and pass the validated `number` onward. Never cast `as number`.

**Q5. What is the recursion-limit risk?**

**A.** Conditional types have an instantiation depth limit (about 50 for non-tail-recursive, 1000 for tail-recursive since TS 4.5). Real routes have fewer than 10 params, so it is safe; still, write it tail-recursive when possible.

## [113. Type-challenges: Medium Set 1](../../typescript-notes/07-interview-problems/113-type-challenges-medium-set-1.md)

**Q. Tricky interview question**

**"Why not write `type Equal<A, B> = A extends B ? true : false`? What breaks?"**

```typescript
type Equal<X, Y> = (<T>() => T extends X ? 1 : 2) extends (<T>() => T extends Y ? 1 : 2) ? true : false;
type Expect<T extends true> = T;
type NaiveEqual<A, B> = A extends B ? true : false; // distributive + one-way: galat tareeka

type N1 = NaiveEqual<'a' | 'b', 'a'>; // boolean (true | false), 'false' hona chahiye tha
type N2 = NaiveEqual<{ a: 1; b: 2 }, { a: 1 }>; // true, jabki types alag hain
type N3 = NaiveEqual<any, string>; // boolean

type Proof = [
  Expect<Equal<N1, boolean>>, // naive ne 'true | false' diya
  Expect<Equal<N2, true>>, // naive ne alag types ko 'equal' bol diya
  Expect<Equal<Equal<'a' | 'b', 'a'>, false>>, // asli Equal sahi 'false' deta hai
  Expect<Equal<Equal<{ a: 1; b: 2 }, { a: 1 }>, false>>,
  Expect<Equal<Equal<any, string>, false>>,
];
export type { Proof, N3 };
```

**A.** `A extends B` is a **one-way** (assignability) check, and because `A` is a naked type parameter it is **distributive** over unions: `'a' | 'b'` becomes `('a' extends 'a' ? ...) | ('b' extends 'a' ? ...)` = `true | false` = `boolean`. It also says `{a:1;b:2}` "equals" `{a:1}` (a subtype is assignable), and `any` matches everything. The standard `Equal` compares two *deferred generic function types*: TypeScript only treats them as identical if the `X` and `Y` are *identical* types, which gives strict equality. Hindi: `extends` बराबरी नहीं, assignability जाँचता है, इसलिए असली `Equal` में function-trick लगता है।

**Q1. Implement `MyOmit<T, K>` without using `Exclude`/`Pick`.**

**A.** `{ [P in keyof T as P extends K ? never : P]: T[P] }`. The `as` clause (TS 4.1+) remaps keys; mapping a key to `never` drops it. Constrain `K extends keyof T` so a typo errors.

**Q2. How does `Last<T>` work?**

**A.** `T extends [...unknown[], infer L] ? L : never`. A variadic tuple pattern: anything, then one captured last element. `Pop` is the mirror: `[...infer Rest, unknown]`. Empty tuple matches neither pattern, so `Last<[]>` = `never` and `Pop<[]>` falls to `[]`.

**Q3. Why does `LookUp` use a conditional on the union itself?**

**A.** `U extends { type: T } ? U : never` is *distributive*: it runs once per member of `U` and unions the survivors. That is exactly "filter the union by discriminant". It is what `Extract<U, { type: T }>` does.

**Q4. How does `AppendArgument` preserve parameter names and return type?**

**A.** `F extends (...args: infer P) => infer R` captures the parameters as a tuple `P`; the result `(...args: [...P, A]) => R` spreads `P` and adds `A`. Because `P` is a labeled tuple, labels survive.

**Q5. Why is `MyAwaited` recursive?**

**A.** A promise can wrap a promise (`Promise<Promise<number>>`); `T extends PromiseLike<infer U> ? MyAwaited<U> : T` keeps unwrapping until a non-thenable remains. The real `Awaited` also guards objects with a `then` that is not callable.

## [114. Type-challenges: Medium Set 2](../../typescript-notes/07-interview-problems/114-type-challenges-medium-set-2.md)

**Q. Tricky interview question**

**"`type IsNever<T> = T extends never ? true : false` looks right. What does `IsNever<never>` return, and why?"**

```typescript
type Equal<X, Y> = (<T>() => T extends X ? 1 : 2) extends (<T>() => T extends Y ? 1 : 2) ? true : false;
type Expect<T extends true> = T;

type NaiveIsNever<T> = T extends never ? true : false; // T 'naked' hai -> distribute hota hai
type SafeIsNever<T> = [T] extends [never] ? true : false; // tuple me wrap -> distribute band

type Proof = [
  Expect<Equal<NaiveIsNever<never>, never>>, // never ke saath 0 members, to result bhi never
  Expect<Equal<SafeIsNever<never>, true>>, // wrapped version sahi true deta hai
  Expect<Equal<NaiveIsNever<string>, false>>,
];
export type { Proof };
```

**A.** `never`, not `true`. `T` is a naked type parameter, so the conditional is distributive; `never` is the union with **zero members**, so there is nothing to map over and the whole result is the empty union `never`. Wrapping both sides in tuples, `[T] extends [never]`, stops distribution: `[never]` is a normal one-element tuple type and is assignable to `[never]`. The same trick is why `IsUnion` starts with `[T] extends [never] ? false : ...`. Hindi: `never` में 0 members हैं, इसलिए distribute करने पर कुछ बचता ही नहीं; `[T]` से लपेटकर distribution बंद करो।

**Q1. How does `Permutation<'A' | 'B' | 'C'>` produce all six orderings?**

**A.** `T extends All` distributes `T` one member at a time while `All` stays the full union. For each `T` it builds `[T, ...Permutation<Exclude<All, T>>]`, recursing on the remaining members, and the final union of tuples is every ordering. Base case `[T] extends [never] ? []`.

**Q2. Why compute `LengthOfString` through a tuple?**

**A.** The type system has no string-length operator. Turn the string into a tuple of characters (`StringToTuple`), then read `['length']`, which is a numeric literal. Limit: recursion depth, so very long strings fail.

**Q3. What does `Chainable` teach?**

**A.** Each `.option(k, v)` returns a *new* `Chainable` whose type accumulates `Record<K, V>`; `K extends keyof R ? never : K` makes duplicate keys a compile error; `.get()` returns the accumulated object. The same idea as a typed query/DTO builder.

**Q4. `Merge` vs intersection `A & B`: what is different?**

**A.** With `{ b: string } & { b: boolean }` the property `b` becomes `string & boolean` = `never`. `Merge` picks the second object's type for shared keys, mimicking `{ ...a, ...b }` at runtime.

**Q5. Why can `CamelKeys` use `as` but `Diff` uses `Omit`?**

**A.** `as` remapping changes *key names* while keeping value types (`order_id` -> `orderId`). `Diff` only needs to *drop* keys, and `Omit` (itself a `Pick` + `Exclude`) does exactly that. Use whichever expresses intent most simply.

## [115. TypeScript Interview Classics — 30 Most Asked Questions](../../typescript-notes/07-interview-problems/115-typescript-interview-classics-30-most-asked-questions.md)

**Q. Tricky interview question**

**"Does this compile? What happens at runtime?"**

```typescript
class Animal { name = 'animal'; }
class Dog extends Animal { bark() { return 'woof'; } }
class Cat extends Animal { meow() { return 'meow'; } }

const dogs: Dog[] = [new Dog()];
const animals: Animal[] = dogs; // compiles: arrays covariant (unsound by design)
animals.push(new Cat()); // compiles too! dogs me ab Cat hai
try { dogs.forEach((d) => d.bark()); } catch (e) { console.log((e as Error).message); }
// OUTPUT:
// d.bark is not a function
```

**A.** It **compiles**, and crashes at runtime. Arrays are treated **covariantly** (`Dog[]` is assignable to `Animal[]`) even though `push` makes that unsound. TypeScript deliberately trades soundness for convenience. Method parameters are also **bivariant** (the `strictFunctionTypes` flag only tightens *function-typed properties*, not methods). Fixes: declare `readonly Animal[]` / `ReadonlyArray<Animal>` when you only read, or copy (`[...dogs]`). Hindi: arrays covariant हैं, इसलिए compile होता है पर runtime पर फटता है; सिर्फ पढ़ना हो तो `readonly Animal[]` लो।

**Q1. `interface` vs `type`?**

**A.** Both describe object shapes. `interface` supports declaration merging and `extends`; `type` supports unions, tuples, mapped/conditional types. Rule: `interface` for public object contracts and class `implements`, `type` for unions and computed types. Hindi: object contract के लिए `interface`, union/computed के लिए `type`।

**Q2. `any` vs `unknown` vs `never`?**

**A.** `any` turns checking off. `unknown` is the safe top type: you must narrow before use. `never` is the empty type: functions that throw, impossible branches. Hindi: `unknown` = "पता नहीं, पहले जाँचो"; `any` = "जाँच बंद"।

**Q3. Enums or something else?**

**A.** Numeric enums emit runtime code and accept any number (pre-5.0). Prefer a union of string literals or an `as const` object. `const enum` is inlined but problematic with `isolatedModules`. TS 5.0 made all enums union enums.

**Q4. What does `as const` do?**

**A.** Freezes the type: deep `readonly`, literals not widened (`'paid'`, not `string`), arrays become readonly tuples. Used for route tables, status maps, action types.

**Q5. `satisfies` (TS 4.9) vs `as` vs annotation?**

**A.** Annotation widens to the annotated type; `as` overrides the checker (unsafe); `satisfies` checks against a type but keeps the precise inferred type. Use it for config objects.

**Q6. How do discriminated unions and exhaustive checks work?**

**A.** A shared literal field (`kind`) lets `switch` narrow each branch. In `default`, assign to `never`; adding a new member makes that line a compile error. Hindi: नया `kind` जोड़ते ही compiler बताता है कौन-सी जगह भूली।

**Q7. Type guards vs assertion functions?**

**A.** `x is T` returns boolean and narrows in the `true` branch; `asserts x is T` throws or narrows the rest of the scope. Make sure the body really matches the claim: TypeScript trusts you.

**Q8. Structural typing and excess property checks?**

**A.** Compatibility is by shape, not name. Fresh object **literals** are checked for extra properties; a variable holding the same object is not (see `hasId = row`).

**Q9. Why `K extends keyof T`?**

**A.** It ties the key to the object so `pluck(row, 'nmae')` fails and the return type is exactly `T[K]`.

**Q10. `readonly` and tuples?**

**A.** `readonly` is compile-time only (no runtime freeze). Tuples fix length and per-position types; `readonly [number, number]` stops mutation and is not assignable to a mutable tuple.

**B. Generics and advanced types (Q11-Q21, code: Advanced block)**

**Q11. Constraints and defaults?**

**A.** `T extends X` limits what callers may pass; `K = T['id']` supplies a default. Constrain as little as the body needs.

**Q12. Utility types you must know?**

**A.** `Partial`, `Required`, `Readonly`, `Pick`, `Omit`, `Record`, `Exclude`, `Extract`, `NonNullable`, `ReturnType`, `Parameters`, `Awaited`. `Patch = Partial<Omit<Dto, 'id'>>` is the standard PATCH payload.

**Q13. Conditional types and `infer`?**

**A.** `T extends U ? X : Y` branches on types; `infer` captures a part (`Promise<infer U>`). It is the type-level `if` plus pattern matching.

**Q14. What is a distributive conditional type?**

**A.** With a naked `T`, the conditional runs per union member (`ToArray<string | number>` = `string[] | number[]`). Wrap in `[T]` to prevent it. `never` yields `never` (note 114).

**Q15. Template literal types?**

**A.** String types computed from other types: `on${Capitalize<E>}`. Combined with `infer` they parse strings (note 112).

**Q16. Overloads: when and how?**

**A.** Several call signatures plus one implementation signature (invisible to callers). Prefer a generic or a union when it can express the same thing; overloads are for genuinely different return types per argument.

**Q17. The `this` parameter?**

**A.** A fake first parameter (`this: { name: string }`) that types `this` and is erased at compile time; prevents calling a method detached from its object.

**Q18. Branded types?**

**A.** `number & { __brand: 'OrderId' }` makes `UserId` and `OrderId` incompatible although both are numbers. Create them only at the validation boundary (note 108).

**Q19. `private` vs `#private`?**

**A.** `private` is erased: the field exists at runtime (`Object.keys(w)` shows `['paise']` in the output above). `#secret` is a real JS private field. Use `#` when secrecy matters.

**Q20. `catch (err)` type?**

**A.** `unknown` under `strict` (`useUnknownInCatchVariables`, TS 4.4+). Narrow with `instanceof` before reading `.message`.

**Q21. Index access and `noUncheckedIndexedAccess`?**

**A.** `prices['burger']` is typed `number` by default although it is `undefined` at runtime. Turning on `noUncheckedIndexedAccess` makes it `number | undefined`; recommended for senior code bases.

**C. Your stack (Q22-Q27, code: Express / React / Redux blocks)**

**Q22. Why Zod with `z.infer`?**

**A.** Types vanish at runtime but `req.body` is untrusted. The schema validates at runtime and `z.infer` derives the TS type, so there is one source of truth.

**Q23. How do you add `req.user` in Express?**

**A.** Declaration merging: `declare global { namespace Express { interface Request { user?: ... } } }` in a module file. Mark it optional because middleware may not have run.

**Q24. Typed errors in Express?**

**A.** Subclass `Error` (`HttpError` with `status`), and in the 4-argument error middleware narrow `err: unknown` with `instanceof`. Never type `err` as `any`.

**Q25. `RootState` and `AppDispatch` in RTK?**

**A.** Infer them: `ReturnType<typeof store.getState>` and `typeof store.dispatch`. Export typed hooks once (`useAppSelector`, `useAppDispatch`) and use only those.

**Q26. Typing React props, children, events, state?**

**A.** `children?: ReactNode`; events `ChangeEvent<HTMLInputElement>`; `useState<string | null>(null)` when the initial value is narrower than the type; avoid `React.FC` unless you need it.

**Q27. Most common compiler errors?**

**A.** `TS2322` (not assignable), `TS2345` (argument), `TS2339` (property missing / narrowing), `TS18047/18048` (possibly null/undefined), `TS18046` (unknown), `TS2353` (excess property), `TS7006` (implicit any). See Mistakes below.

**D. Config and tooling (Q28-Q30)**

**Q28. What does `"strict": true` include?**

**A.** `noImplicitAny`, `strictNullChecks`, `strictFunctionTypes`, `strictBindCallApply`, `strictPropertyInitialization`, `noImplicitThis`, `useUnknownInCatchVariables`, `alwaysStrict`. Not included but worth adding: `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`.

**Q29. `import type`, `isolatedModules`, `moduleResolution`?**

**A.** `import type` is erased, so bundlers (Vite, esbuild) never see a runtime import. `isolatedModules` makes every file compilable alone (needed for esbuild/swc). `moduleResolution: "bundler"` (TS 5.0+) for Vite/webpack apps, `"nodenext"` for Node ESM.

**Q30. Decorators: experimental vs standard?**

**A.** `experimentalDecorators` (legacy, used by NestJS/TypeORM with `emitDecoratorMetadata`) differs from the TC39 standard decorators supported since **TS 5.0**. They are not compatible: pick one per project. `using` / `await using` (TS 5.2) are resource-management keywords, not decorators.
