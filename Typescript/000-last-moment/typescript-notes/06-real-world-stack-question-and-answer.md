# Real World Stack Q&A

## Important scenario Q&A

**Q. A shared DTO change breaks older clients after release. How do you evolve it?**

**A.** Use a compatible schema change or explicit version, validate at runtime and test old and new clients against the staged API.

**Q. An API type allows two fields that may never coexist. How should you describe the contract?**

**A.** Use a discriminated union for mutually exclusive states and enforce the same rules at runtime. Compile-test each state and reject malformed JSON.

## [81. TypeScript with Node.js + Express Setup](../../typescript-notes/06-real-world-stack/081-typescript-with-nodejs-express-setup.md)

**Q. Tricky interview question**

**Q:** "With `module: NodeNext` and `"type": "module"`, why does `import { createApp } from './app'` fail, and why do we write `./app.js` in a `.ts` file?"

**A.** In Node's native ESM, relative imports need the **final runtime filename extension**. TS does not rewrite import paths, so you write what Node will see: `./app.js` (TS maps it back to `app.ts` while type-checking). Under `moduleResolution: "bundler"` (Vite/esbuild) extensionless imports are allowed, but plain Node ESM output is not a bundler. Alternatively use CJS (`"type": "commonjs"`, `module: "CommonJS"`), where extensionless works.

**Q1. Why separate `app.ts` and `server.ts`?**

**A.** So tests (Supertest) can import the app without binding a port, and so the app can be created per-test with different config. `server.ts` owns side effects: listen, signals, DB connect.

**Q2. `tsx` vs `ts-node` vs compile with `tsc` — which when?**

**A.** `tsx` (esbuild-based, no type-check) for fast dev/watch. `ts-node` can type-check but is slow. For production always `tsc` → `node dist`. Keep `tsc --noEmit` in CI since tsx does not type-check.

**Q3. Why `@types/node`?**

**A.** Node's globals (`process`, `Buffer`, `__dirname`) and modules (`fs`, `http`) are not part of the TS lib; `@types/node` declares them. Missing → `Cannot find name 'process'`.

**Q4. How do you read env vars safely?**

**A.** `process.env.X` is `string | undefined`. Parse and validate once at startup (zod, topic 87), export a typed `config` object, never read `process.env` scattered through code.

**Q5. Where does the Express `listen` callback/graceful shutdown matter on Azure?**

**A.** Azure App Service/Container Apps send `SIGTERM` and wait a grace period; `server.close()` stops new connections and lets in-flight requests finish, preventing dropped payments mid-request.

## [82. Typing Express Request, Response and Middleware](../../typescript-notes/06-real-world-stack/082-typing-express-request-response-and-middleware.md)

**Q. Tricky interview question**

**Q:** "`app.get('/a/:id', (req: Request<{ id: string }>, res) => { ... })` compiles. Does TypeScript verify that the route string actually contains `:id`?"

**A.** Only if you do NOT annotate. With an explicit `Request<{ id: string }>` the route string is unrelated, so renaming the route to `/a/:orderId` still compiles and `req.params.id` becomes `undefined` at runtime. Without an annotation, `@types/express-serve-static-core` infers params from the literal path using template-literal types (`RouteParameters<Route>`); I verified that `app.get("/a/:id", (req, res) => req.params.foo)` fails with `error TS2339: Property 'foo' does not exist on type '{ id: string; }'.` and `const n: number = req.params.id` fails with TS2322. Best practice: let Express **infer** params from the literal path, and annotate only body/response generics. Template-literal route extraction is topic 112.

**Q1. What are the generics of `Request`?**

**A.** `Request<ReqParams, ResBody, ReqBody, ReqQuery, Locals>` — params, response body, request body, query, and `res.locals`. The defaults are loose (`ParamsDictionary`, `any`, `any`, `ParsedQs`).

**Q2. Why is `req.query.page` not a number?**

**A.** Query strings are text; Express's parser gives `string | string[] | ParsedQs | ParsedQs[] | undefined`. Narrow and convert (`Number(...)`), or validate with zod coerce.

**Q3. How is error middleware typed and identified by Express?**

**A.** `ErrorRequestHandler` = `(err: any, req, res, next) => void`. Express detects it by `function.length === 4`, so keep all four params.

**Q4. `RequestHandler` vs a plain arrow function?**

**A.** `RequestHandler<...>` gives contextual typing to `req`/`res`/`next` so you don't annotate each, and keeps generics in sync. A plain arrow function needs explicit types or inference from `app.get(...)`.

**Q5. How to share data from middleware to handlers in a typed way?**

**A.** Either the `Locals` generic with `res.locals` (scoped, no global types) or augment `Express.Request` (global) — topic 83. `res.locals` is safer for a few fields; augmentation for `req.user` used everywhere.

## [83. Extending Express Request (Declaration Merging)](../../typescript-notes/06-real-world-stack/083-extending-express-request-declaration-merging.md)

**Q. Tricky interview question**

**Q:** "Why can't you augment an interface by writing a second `interface Request {...}` in a normal `.ts` file of your project?"

**A.** Interface merging happens only between declarations in the **same scope**. A top-level `interface Request` in your module is a different, module-local symbol — it does not merge with Express's. To merge, you must target the *same* symbol: the global `Express.Request` namespace member via `declare global`, or the package's module declaration via `declare module "express-serve-static-core"`. Also note: type aliases (`type X = ...`) can **not** merge; only interfaces, namespaces and enums can.

**Q1. What is declaration merging?**

**A.** When the compiler combines multiple declarations of the same name in the same scope (interfaces, namespace+class/function/enum) into one definition. It is how libraries are extended without editing their source.

**Q2. Why `export {}` in the augmentation file?**

**A.** `declare global` is only valid inside a module. A file with no import/export is a script, whose declarations are already global. `export {}` turns it into a module so you can use `declare global`.

**Q3. Optional or required `req.user`?**

**A.** Optional if any route can run without auth. Required only if you can guarantee the middleware is always applied. Optional + narrowing is safer; alternatives are a custom handler type like `AuthedHandler` that asserts user via an assertion function (topic 28).

**Q4. How do you do the same for `res.locals`?**

**A.** Use the `Locals` generic (`RequestHandler<..., Locals>`) or merge into `Express.Locals` interface (`declare global { namespace Express { interface Locals { requestId: string } } }`).

**Q5. The augmentation works in VS Code but `tsx`/`ts-node` fails or `tsc` can't see it. Why?**

**A.** The file is not in `include`/`files`, or ts-node was run without `--files`. `tsx` doesn't type-check at all so it never complains; CI `tsc --noEmit` is the real check.

## [84. Typed Error Handling in Express](../../typescript-notes/06-real-world-stack/084-typed-error-handling-in-express.md)

**Q. Tricky interview question**

**Q:** "Why does `err instanceof NotFoundError` sometimes return `false` even though you clearly threw `new NotFoundError(...)`?"

**A.** Common causes: (1) **target ES5** — extending built-ins like `Error` breaks the prototype chain; fix with `Object.setPrototypeOf(this, new.target.prototype)` or target ES2015+. (2) **Duplicate module instances** — the class is loaded twice (monorepo, two copies of a package, or CJS/ESM dual-package hazard), so the `NotFoundError` constructor identity differs. (3) The error crossed a **process/worker/serialization boundary** (JSON, `postMessage`) and lost its prototype. For robust checks, also add a discriminant field (`code`) and an `isAppError` guard that tests `typeof e.code === "string"` structurally.

**Q1. Why is `catch (err)` typed `unknown` and how do you handle it?**

**A.** With `strict` (`useUnknownInCatchVariables`) anything can be thrown in JS (strings, objects), so TS won't assume `Error`. Narrow with `instanceof Error`, a custom guard, or a helper `toError(e: unknown): Error`.

**Q2. How do async errors reach Express error middleware?**

**A.** Express 4: call `next(err)` — wrap async handlers with `fn(...).catch(next)` (`express-async-errors` or your own `asyncHandler`). Express 5: returned rejected promises are forwarded automatically.

**Q3. How do you identify an error middleware to Express?**

**A.** By arity — a function with exactly 4 parameters `(err, req, res, next)`. It must be registered after routes.

**Q4. Exceptions or `Result` types?**

**A.** Exceptions for truly exceptional/unrecoverable (DB down, bug). `Result<T, E>` (discriminated union) for expected business failures so the compiler forces callers to handle them. Often combine: service returns `Result`, controller maps to HTTP.

**Q5. What should a good API error body contain?**

**A.** A stable `code` (for clients/i18n), a human `message`, optional `details` (field errors), correlation/request id, and the right HTTP status. Never the stack.

## [85. Typed REST Controllers + DTOs](../../typescript-notes/06-real-world-stack/085-typed-rest-controllers-and-dtos.md)

**Q. Tricky interview question**

**Q:** "`interface Dto { createdAt: Date }` — the API returns it via `res.json(dto)` and the React app declares the same `Dto`. What is wrong?"

**A.** JSON has no Date type. `JSON.stringify` converts the Date to an ISO **string**, and `res.json()` on the client yields a string — but the shared `Dto` claims `Date`, so `dto.createdAt.getTime()` compiles and crashes at runtime. Fix: DTO field is `string`, or use a mapped helper `type Serialized<T> = { [K in keyof T]: T[K] extends Date ? string : T[K] }` for server → wire types, and revive dates explicitly on the client (or let zod `z.coerce.date()` do it).

**Q1. What is the difference between a DTO and an entity?**

**A.** An entity mirrors persistence (table/row/ORM model, possibly with internals). A DTO is a purpose-built shape for a boundary (request or response). Mapping between them decouples API from storage.

**Q2. Why are DTO `interface`s not enough for validation?**

**A.** Types are erased at compile time. The client can send anything, so you need runtime schemas (zod, class-validator) that also generate the TS type.

**Q3. How do you derive Update/Patch DTOs without duplication?**

**A.** Utility types: `Partial<Omit<CreateDto, "id">>` or `Partial<Pick<...>>`. When Create changes, Update follows automatically.

**Q4. Where do you put business logic: controller or service?**

**A.** Service. Controllers only translate HTTP ↔ domain. This makes services unit-testable without Express and reusable by queues/CRON jobs.

**Q5. Class DTOs vs interface DTOs?**

**A.** Interfaces/types are zero-cost and fine with zod. Classes (NestJS + class-validator) carry decorators/metadata for runtime validation but add runtime weight (topic 98).

## [86. Runtime Validation with Zod + z.infer](../../typescript-notes/06-real-world-stack/086-runtime-validation-with-zod-and-z-infer.md)

**Q. Tricky interview question**

**Q:** "`const S = z.object({ n: z.string().transform(s => s.length), d: z.string().default('x') })`. What are `z.input<typeof S>` and `z.infer<typeof S>`?"

**A.** `z.input<typeof S>` is `{ n: string; d?: string | undefined }` (what you pass in: `n` is a string, `d` may be omitted). `z.infer<typeof S>` (= `z.output`) is `{ n: number; d: string }` (what you get out: `n` became its length, `d` is always present). I verified this on the compiler: `const i: In = { n: "abc" }; const o: Out = S.parse(i);` compiles, and `console.log(o)` prints `{ n: 3, d: 'x' }`.

**Q1. Why isn't a TypeScript interface enough for API input?**

**A.** Interfaces vanish at runtime; JSON from the network is unchecked. You need a runtime validator, and zod derives the static type from it so both agree.

**Q2. `parse` vs `safeParse`?**

**A.** `parse` throws `ZodError` on failure (good with a central error middleware). `safeParse` returns `{ success: true, data } | { success: false, error }` — a discriminated union that TS narrows, good for handling errors inline.

**Q3. How does `z.infer` work conceptually?**

**A.** Each schema class carries phantom generic parameters for its output (and input) types; `z.infer<T>` extracts `T["_output"]` with an indexed-access type. No runtime cost — it is purely type-level.

**Q4. How do you handle optional vs nullable vs nullish?**

**A.** `.optional()` → `T | undefined` (key may be missing); `.nullable()` → `T | null`; `.nullish()` → both. Match your JSON/SQL: SQL Server NULL arrives as `null`, absent JSON keys as `undefined`.

**Q5. How would you share validation between Express and React?**

**A.** Put schemas in a shared package or folder (monorepo), export both schema and `z.infer` types, use the schema in server middleware and in the React form resolver. Keep server-only rules (DB uniqueness) out of the shared file.

## [87. Typed Environment Config](../../typescript-notes/06-real-world-stack/087-typed-environment-config.md)

**Q. Tricky interview question**

**Q:** "I declared `interface ProcessEnv { DB_URL: string }` via `declare global`. Is `process.env.DB_URL` now safe?"

**A.** No. The augmentation only changes the **compile-time** type; it makes TS believe the variable exists. At runtime it can still be missing, so the type is a lie — worse than `string | undefined` because the compiler no longer warns. The honest options are to keep it optional in the augmentation and validate at startup, or (best) validate with a schema and export a `config` whose type comes from the validated result. Types never validate; only runtime code does.

**Q1. Why is `process.env.X` typed `string | undefined`?**

**A.** Environment variables are text, and TS can't know which exist. `@types/node` declares `ProcessEnv` as `{ [key: string]: string | undefined }`, so you must handle undefined and convert types yourself.

**Q2. Why validate at startup rather than lazily?**

**A.** Fail fast: a bad deploy crashes before taking traffic (Azure slot swap health check fails), the error lists every missing variable at once, and the rest of the code can trust `config`.

**Q3. How do you test code that depends on config?**

**A.** Make `loadEnv(source)` a pure function of an input record, and pass the `Config` (or pieces) into constructors (dependency injection). Tests call `loadEnv({...})` with fixtures instead of mutating `process.env`.

**Q4. dotenv vs `--env-file` vs Azure App Settings?**

**A.** `dotenv`/`--env-file` load a `.env` file for local dev (never commit it). In Azure App Service, App Settings (and Key Vault references) are injected as real environment variables, so no file is needed in prod.

**Q5. How are frontend env vars different?**

**A.** Vite/CRA/Next inline `VITE_*` / `REACT_APP_*` / `NEXT_PUBLIC_*` at **build time** into the public bundle; they are not secret and not changeable at runtime without a rebuild. Type them with `ImportMetaEnv`.

## [88. Typed fetch / axios API Client](../../typescript-notes/06-real-world-stack/088-typed-fetch-axios-api-client.md)

**Q. Tricky interview question**

**Q:** "`const data = await res.json()` — what type is `data`, and what happens with `const data: Order = await res.json()`?"

**A.** `Response.json()` is declared as `Promise<any>`, so `data` is `any`. Annotating `const data: Order = await res.json()` compiles with **no check at all**, because `any` is assignable to everything — it is a silent assertion. If the server returns `{ total: "450" }` the app crashes later at `data.total.toFixed`. Safer: type the result as `unknown` and parse with a schema (`OrderSchema.parse(await res.json())`), or at least a type guard. Some teams turn on the `@typescript-eslint/no-unsafe-assignment` rule to catch this.

**Q1. `fetch` vs `axios` — differences that matter?**

**A.** axios throws on non-2xx by default, auto-parses JSON, has interceptors/timeouts/cancel built in, and browser + Node adapters. `fetch` is built in (zero bundle cost), needs manual `res.ok` + `res.json()`, and uses `AbortSignal` for timeouts. Typing: both give `any`/unchecked data; axios lets `get<T>` generic (assertion).

**Q2. How do you type a generic `get<T>` function properly?**

**A.** `async function get<T>(url: string): Promise<T>`. Better: accept a schema and infer `T` from it so the type is backed by runtime validation: `get<S extends z.ZodType>(url, schema: S): Promise<z.output<S>>`.

**Q3. How do you cancel an in-flight request in React?**

**A.** Pass an `AbortSignal` (`new AbortController()`; abort in the effect cleanup) to `fetch`/axios (`signal`). Handle the `AbortError` (`e.name === "AbortError"`) without showing an error.

**Q4. How do you keep client types in sync with the Express API?**

**A.** Shared types/zod schemas in a monorepo package, or generate from OpenAPI (`openapi-typescript`), or tRPC. Avoid hand-copying interfaces in two repos.

**Q5. Where should the auth token come from?**

**A.** A function `getToken()` injected into the client (interceptor / header builder) reading the Redux store or secure storage at call time — not captured once at module load, so refresh works.

## [89. Typing async/Promise Code](../../typescript-notes/06-real-world-stack/089-typing-async-promise-code.md)

**Q. Tricky interview question**

```typescript
// What is the type of `x`, and does `await` add another Promise layer?
async function f() { return Promise.resolve(Promise.resolve(5)); }
type R = ReturnType<typeof f>;      // ?
type X = Awaited<R>;                // ?
const x: X = 5;
export {};
```

**A.** `R` is `Promise<number>` (not `Promise<Promise<number>>`) because a promise returned from an `async` function is flattened, and `Awaited<R>` is `number`. `Awaited<T>` (TS 4.5) recursively unwraps thenables, which is exactly the runtime behaviour of `await`. A common follow-up: `Promise.all` on a tuple uses `Awaited` for each slot.

**Q1. Why must an async function be typed `Promise<T>` and not `T`?**

**A.** Because the function returns immediately with a promise object; the value arrives later. The compiler enforces this with TS1064. Inside the body you `return T`, outside the caller sees `Promise<T>`.

**Q2. What does `Awaited<T>` do and why was it added?**

**A.** It recursively unwraps `Promise`-like types (`Awaited<Promise<Promise<number>>>` = `number`). It makes `await` and `Promise.all` typings precise and is the standard way to get "the resolved type of an async function": `Awaited<ReturnType<typeof fn>>`.

**Q3. `Promise.all` vs `Promise.allSettled` for typing?**

**A.** `all` returns a tuple of resolved values and rejects on the first failure. `allSettled` never rejects and returns `PromiseSettledResult<T>[]`, a discriminated union on `status`, so you must narrow before using `.value` or `.reason`.

**Q4. How do you type `catch (e)`?**

**A.** Under `strict` it is `unknown`. Narrow with `e instanceof Error` or a custom guard. Never annotate `catch (e: Error)` (not allowed); use `unknown` or `any` only.

**Q5. How do you write a reusable `retry`/`timeout` helper without losing the type?**

**A.** Make it generic: `function retry<T>(fn: () => Promise<T>): Promise<T>`. `T` is inferred from the callback, so the caller gets the exact resolved type back.

## [90. TypeScript with React — Props, Children, Events](../../typescript-notes/06-real-world-stack/090-typescript-with-react-props-children-events.md)

**Q. Tricky interview question**

```tsx
// ❌ Why does this fail even though onClick IS a function?
interface Props { onClick: (id: number) => void }
const Btn = ({ onClick }: Props) => <button onClick={onClick}>x</button>;
// error TS2322: Type '(id: number) => void' is not assignable to type 'MouseEventHandler<HTMLButtonElement>'.
//   Types of parameters 'id' and 'event' are incompatible.
//     Type 'MouseEvent<HTMLButtonElement, MouseEvent>' is not assignable to type 'number'.
```

**A.** `<button onClick>` expects `MouseEventHandler<HTMLButtonElement>`, i.e. `(event) => void`. Passing `onClick` typed `(id: number) => void` directly fails: the first argument React supplies is an *event*, not a number. Fix by wrapping: `onClick={() => onClick(1)}`. Interview point: callback props that expect domain values (`id`) and DOM handlers are different types - never pass one where the other is expected.

**Q1. `React.FC` vs a plain function with typed props?**

**A.** Since React 18 types, `FC` no longer adds implicit `children`. Plain functions infer return type, work cleanly with generics (`List<T>`), and support default values easily. `FC` is fine but not required; most style guides prefer plain functions.

**Q2. `ReactNode` vs `ReactElement` vs `JSX.Element`?**

**A.** `ReactNode` = anything renderable (string, number, element, array, null, boolean). `ReactElement` = only an element object. Use `ReactNode` for `children` and slots; use `ReactElement` only when you must clone/inspect an element.

**Q3. How do you type a wrapper around `<input>`?**

**A.** `ComponentPropsWithoutRef<"input"> & { label: string }`, then spread `...rest` onto the `<input>`. This keeps every native attribute (`type`, `onChange`, `disabled`) typed. Use `forwardRef` (or `ref` prop in React 19) when the parent needs the DOM node.

**Q4. `e.target` vs `e.currentTarget`?**

**A.** `currentTarget` is the element the handler is attached to (typed precisely, e.g. `HTMLInputElement`). `target` is the element that triggered the event (typed as `EventTarget`/`Element` in general). Prefer `currentTarget` for typed access.

**Q5. How do you stop invalid prop combinations?**

**A.** Discriminated-union props (`kind: "error"` requires `retry`) or `never`-based exclusive props. The compiler rejects `<Alert kind="success" retry={...} />`.

## [91. TypeScript with React Hooks (useState, useReducer, useRef)](../../typescript-notes/06-real-world-stack/091-typescript-with-react-hooks.md)

**Q. Tricky interview question**

```tsx
// ❌ Why does this fail?
import { useState } from "react";
export const A = () => {
  const [items, setItems] = useState([]);
  setItems(["biryani"]);
  // error TS2322: Type 'string' is not assignable to type 'never'.
  return null;
};
```

**A.** `useState([])` infers the state as `never[]` (an empty array literal has no element type under `strict`), so any element you try to add is rejected as "not assignable to `never`". Fix: `useState<string[]>([])`. Rule: **empty array or `null` initial values always need an explicit type argument.**

**Q1. When can you skip the generic on `useState`?**

**A.** When the initial value is a complete example of the type (`0`, `""`, `false`, a full object). You need it for `null`, `undefined`, `[]`, or unions.

**Q2. Difference between `useRef<HTMLDivElement>(null)` and `useRef<number>(0)`?**

**A.** The first gives a read-only-to-you DOM ref whose `.current` is `T | null` (React sets it). The second is a mutable box you write to freely and that never causes a re-render.

**Q3. Why model reducer actions as a discriminated union?**

**A.** Inside each `case`, TS narrows `action` so only that action's payload fields exist, and `default: assertNever(action)` fails the build when someone adds an action but forgets the reducer branch.

**Q4. Type of the timer id?**

**A.** Use `ReturnType<typeof setTimeout>` - it is `number` in the DOM lib and `NodeJS.Timeout` with `@types/node`. Hard-coding `number` breaks in mixed setups.

**Q5. How do you type a lazy initial state?**

**A.** `useState<Cart>(() => loadFromStorage())` - the initializer function returns `Cart`; use it to avoid parsing localStorage on every render.

## [92. Typing React Context and Custom Hooks](../../typescript-notes/06-real-world-stack/092-typing-react-context-and-custom-hooks.md)

**Q. Tricky interview question**

```tsx
// Will <Child/> re-render when only `setTheme` is used but the value object is rebuilt each render?
import { createContext, useContext, useState } from "react";
const Ctx = createContext<{ theme: string; setTheme: (t: string) => void } | undefined>(undefined);
export function P({ children }: { children: React.ReactNode }) {
  const [theme, setTheme] = useState("light");
  return <Ctx.Provider value={{ theme, setTheme }}>{children}</Ctx.Provider>; // new object every render!
}
export const Child = () => { const c = useContext(Ctx); return <b>{c?.theme}</b>; };
```

**A.** Yes. `{ theme, setTheme }` is a **new object each render**, so every consumer re-renders whenever `P` re-renders, even if `theme` is unchanged. The types are perfect but performance is not - typing does not fix referential identity. Solutions: `useMemo` the value, or split into a state context and a dispatch context (the Advanced example).

**Q1. Why `createContext<T | undefined>(undefined)` instead of `createContext<T>({} as T)`?**

**A.** The cast hides a missing-provider bug and gives `undefined` crashes. With `| undefined` plus a throwing hook, the type is honest and consumers get a clean `T`.

**Q2. Why export a hook and not the context?**

**A.** Encapsulation: the hook narrows `undefined`, gives better error messages, and lets you change the internals (e.g. move to Redux) without touching consumers.

**Q3. `as const` on a hook's return?**

**A.** It makes the array a `readonly [A, B]` tuple, so destructuring keeps each element's own type. Without it TS infers `(A | B)[]` and calling the function element fails (TS2349).

**Q4. How do you avoid unnecessary re-renders with context?**

**A.** Memoize the value (`useMemo`), split state vs dispatch contexts, or use a selector library/Redux for fine-grained subscriptions. Context re-renders **all** consumers when the value identity changes.

**Q5. Is `React.use(Context)` typed differently?**

**A.** Same type as `useContext`, but React 19's `use` can be called conditionally and also unwraps promises. Types come from the same `createContext<T>`.

## [93. TypeScript with Redux Toolkit — RootState and AppDispatch](../../typescript-notes/06-real-world-stack/093-typescript-with-redux-toolkit-rootstate-appdispatch.md)

**Q. Tricky interview question**

```text
// store.ts  (imports the slice to build the store)
import { configureStore } from "@reduxjs/toolkit";
import cart from "./cart";
export const store = configureStore({ reducer: { cart } });
export type RootState = ReturnType<typeof store.getState>;

// cart.ts   (imports RootState back from store.ts  =>  circular import!)
import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import type { RootState } from "./store";
export const selectItems = (s: RootState) => s.cart.items;
export const bad = createAsyncThunk("x", async (_: void, { getState }) =>
  (getState() as RootState).cart.items.length);
const slice = createSlice({ name: "cart", initialState: { items: [] as string[] }, reducers: {},
  extraReducers: (b) => { b.addCase(bad.fulfilled, (s) => { s.items.length; }); } });
export default slice.reducer;
```
Question: slice and store import each other. Does this compile, and is it safe at runtime?

**A.** I compiled exactly these two files with `tsc --strict` (5.9): **no error**. It is safe because `import type` is erased at build time, so there is no runtime cycle, and TypeScript resolves circular *type* references lazily. The breakage happens when the slice's own state type depends on `RootState`, e.g. `const initialState: { items: RootState["cart"]["items"] } = { items: [] };` - real compiler output: `error TS2502: 'items' is referenced directly or indirectly in its own type annotation.` Rule: always use `import type` for `RootState` inside slices, and never derive a slice's own types from `RootState`. (Without `type`, a normal `import` of a value across the cycle *would* be a runtime problem.)

**Q1. Why derive `RootState` instead of writing it?**

**A.** Single source of truth. `ReturnType<typeof store.getState>` always matches the reducers (even with `combineReducers`, RTK Query reducers and `injectSlice`). Hand-written types drift.

**Q2. Why is `AppDispatch` needed?**

**A.** The default `Dispatch<UnknownAction>` does not accept thunks. `typeof store.dispatch` includes the thunk middleware overload, so `dispatch(fetchOrders())` type-checks, and it also includes any custom middleware extensions.

**Q3. What does `useSelector.withTypes<RootState>()` replace?**

**A.** The older `const useAppSelector: TypedUseSelectorHook<RootState> = useSelector`. Same result; `.withTypes` is shorter and also exists for `useStore`, `createAsyncThunk`, `createSelector`.

**Q4. How do you type `initialState` that starts empty?**

**A.** Declare a typed constant (`const initialState: CartState = { items: [] }`) or `as CartState`. Without it, `items: []` is inferred as `never[]`, and `push` fails.

**Q5. Why not put non-serializable values (Map, class instances, Date) in state?**

**A.** RTK's serializability middleware warns; DevTools and persistence break. Store ISO strings / ids and derive objects in selectors. TS will not stop you, so this is a convention to enforce with lint/review.

## [94. Typed createSlice, createAsyncThunk and RTK Query](../../typescript-notes/06-real-world-stack/094-typed-createslice-createasyncthunk-rtk-query.md)

**Q. Tricky interview question**

```typescript
// What is the type of `a.payload` inside the `rejected` case, and why do we need `?? fallback`?
import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
const t = createAsyncThunk<number, void, { rejectValue: { code: string } }>("t", async (_, api) => {
  if (Math.random() > 2) return api.rejectWithValue({ code: "E" }); // typed rejection
  throw new Error("boom");                                          // untyped rejection
});
createSlice({ name: "x", initialState: 0, reducers: {}, extraReducers: (b) => {
  b.addCase(t.rejected, (_s, a) => { const z: number = a.payload; }); // ❌ deliberate probe
  // error TS2322: Type '{ code: string; } | undefined' is not assignable to type 'number'.
  //   Type 'undefined' is not assignable to type 'number'.
} });
```

**A.** The error message above (real compiler output) reveals the type: `{ code: string } | undefined`. A `rejected` action has a payload **only** if the thunk used `rejectWithValue`. If the thunk *throws* (network failure, bug), RTK serializes it into `action.error` (`{ message, name, stack }`) and `payload` is `undefined`. So the reducer must handle both: `a.payload ?? { code: "UNKNOWN", message: a.error.message }`.

**Q1. What are the three generics of `createAsyncThunk`?**

**A.** `<Returned, ThunkArg, ThunkApiConfig>`. `Returned` is the fulfilled payload, `ThunkArg` is the single argument (`void` if none, a tuple/object for several), `ThunkApiConfig` can set `state`, `dispatch`, `extra`, `rejectValue`, `serializedErrorType`.

**Q2. Why does a thunk accept only ONE argument?**

**A.** Redux action creators serialize into `meta.arg`; RTK keeps one arg for simplicity. Pass an object (`{ userId, page }`) when you need several.

**Q3. RTK Query vs `createAsyncThunk` for server data?**

**A.** RTK Query gives caching, dedupe, polling, invalidation and typed hooks for free; use it for server state. Thunks are for imperative flows (multi-step checkout, side-effects) or when you manage the cache yourself.

**Q4. How are endpoint types inferred?**

**A.** From `builder.query<Result, Arg>` generics. Hooks (`useGetXQuery(arg)`) take `Arg` and return `data: Result | undefined`; `void` arg means `useGetXQuery()` with no argument.

**Q5. What does `providesTags` / `invalidatesTags` give you?**

**A.** Declarative cache coherence: queries declare tags they provide; mutations declare tags they invalidate, and RTK refetches affected queries. With `as const` on `type`, TS checks tags against `tagTypes`.

## [95. TypeScript with Next.js (App Router)](../../typescript-notes/06-real-world-stack/095-typescript-with-nextjs-app-router.md)

**Q. Tricky interview question**

```tsx
// Can this Server Component accept an `onClick` prop from its parent Server Component?
export default function Card({ onClick }: { onClick: () => void }) {
  return <button onClick={onClick}>x</button>;
}
```

**A.** TypeScript is happy (it compiles), but Next fails **at runtime/build**: props passed from a Server Component to a **Client** Component must be *serializable*; functions are not (except Server Actions). TS cannot see the server/client boundary, so types alone do not protect you. Mark the component `"use client"` and create the handler there, or pass a Server Action. Interview point: the RSC boundary is a runtime concern; types only describe shapes.

**Q1. Why are `params` Promises in Next 15+?**

**A.** Next can start rendering before dynamic route info is known (partial prerendering / streaming), so request-specific APIs became async. You `await params`. Synchronous access was only a temporary compatibility shim in Next 15; with the Next 16 types used here it is a compile error (see Mistake 1).

**Q2. How do you type `searchParams`?**

**A.** `Promise<{ [key: string]: string | string[] | undefined }>`. Narrow with `typeof sp.x === "string"` before using, because a repeated query key gives an array.

**Q3. Route handler return types?**

**A.** Return a `Response` (or `NextResponse`). For typed JSON bodies use `Promise<NextResponse<MyBody>>`. Input comes from `req.json()` (typed `any`; annotate as `unknown` and validate).

**Q4. How do you share types between Server and Client Components?**

**A.** Put plain types/interfaces/zod schemas in a shared module with no server-only imports. Types are erased, so they cross the boundary freely; only runtime values must be serializable.

**Q5. What is the `next` TS plugin / `next-env.d.ts`?**

**A.** `next-env.d.ts` references Next's global types (images, CSS modules). The TS plugin in `tsconfig.json` validates things like `"use client"` placement and page/layout export types inside the editor and `next build` runs full type-checking.

## [96. TypeScript with SQL Server — mssql Typing](../../typescript-notes/06-real-world-stack/096-typescript-with-sql-server-mssql-typing.md)

**Q. Tricky interview question**

```typescript
// Why can `result.recordset[0].Balance` crash even though the code type-checks?
import sql from "mssql";
interface Row { Balance: number }
export async function bal(p: sql.ConnectionPool): Promise<number> {
  const r = await p.request().query<Row>("SELECT Balance FROM Wallets WHERE WalletId = -1");
  return r.recordset[0].Balance;
}
```

**A.** Two reasons. (1) `recordset[0]` is typed `Row` (not `Row | undefined`) unless `noUncheckedIndexedAccess` is enabled; with no matching row it is `undefined` at runtime, so `.Balance` throws `TypeError`. (2) The `<Row>` generic is unverified: if `Balance` is `NULL` or `DECIMAL` returned differently the value can be `null`. Fixes: enable `noUncheckedIndexedAccess`, check `if (!row)`, mark nullable columns `number | null`, and for money prefer integer paise or `DECIMAL` -> string to avoid float rounding.

**Q1. How does `mssql` map SQL types to JS types?**

**A.** `INT` -> number, `BIGINT` -> string by default (too large for number), `DECIMAL/MONEY` -> number (precision risk), `DATETIME/DATETIME2` -> Date, `NVARCHAR` -> string, `BIT` -> boolean, `NULL` -> null, `UNIQUEIDENTIFIER` -> string.

**Q2. Why parameterize with `.input()`?**

**A.** It sends values separately from the SQL text (via `sp_executesql`), preventing SQL injection and enabling plan reuse. The explicit `sql.Int`/`sql.NVarChar(n)` also avoids implicit conversions that kill index usage.

**Q3. One pool or a new connection per request?**

**A.** One pool per process, created at startup and shared; a connection per request exhausts SQL Server connections. Close the pool on shutdown.

**Q4. How do you make `query<T>` actually safe?**

**A.** Treat `T` as a contract, not a proof: keep rows in a repository layer, map to domain types, validate with zod (or tests), and enable `noUncheckedIndexedAccess`.

**Q5. ORM vs raw `mssql` with TypeScript?**

**A.** ORMs (Prisma, TypeORM, Kysely, Drizzle) generate/derive types from the schema, so column drift is caught at compile time. Raw `mssql` gives maximum control and performance but you maintain the types yourself. Kysely/Prisma are good middle grounds for SQL Server.

## [97. TypeScript with Mongoose / MongoDB](../../typescript-notes/06-real-world-stack/097-typescript-with-mongoose-mongodb.md)

**Q. Tricky interview question**

```typescript
// Why doesn't TypeScript catch this wrong value?
import { Schema, model } from "mongoose";
interface IOrder { status: "PLACED" | "PAID" }
const Order = model<IOrder>("Order", new Schema<IOrder>({ status: { type: String, enum: ["PLACED", "PAID"] } }));
export async function bad() {
  await Order.updateOne({}, { $set: { status: "SHIPPED" } });
}
```

**A.** I compiled this under `strict` - in the Mongoose version tested it type-checks **without any error** in this form, because update filters are loosely typed (`UpdateQuery<T>` allows operator payloads that TypeScript cannot narrow per field in every case). At runtime, `updateOne` does **not run validators by default** either, so `"SHIPPED"` can be written to the database. Fix: pass `{ runValidators: true }`, and prefer load-modify-`save()` for critical writes. Lesson: Mongoose typing protects `create`/`new Model()` best; query/update operators are the weak spot, so validate input with zod before building updates.

**Q1. `HydratedDocument<T>` vs `T` vs `.lean()` result?**

**A.** `T` is the plain data shape. `HydratedDocument<T>` is `T` + Mongoose document API (`save`, `_id`, `isModified`, virtuals). `.lean()` returns plain objects of `T` (plus `_id`), faster and lower memory, but no methods or getters.

**Q2. Interface-first or `InferSchemaType`?**

**A.** Interface-first gives readable domain types and is checked against the schema (`Schema<IOrder>`). `InferSchemaType` removes duplication but hides the type behind a derived alias; good when the schema is the source of truth. Both work in Mongoose 6+.

**Q3. Why does `findById` return `| null`?**

**A.** A missing document is not an error; it resolves to `null`. TS forces you to branch. Use `findById(...).orFail()` to throw instead and get a non-null type.

**Q4. How do you type `populate`?**

**A.** Declare the ref field as `Types.ObjectId`, and use `populate<{ seller: ISeller }>("seller")` so the result type replaces the id with the populated object. Without the generic, the populated field stays typed as an id.

**Q5. Mongoose vs native `mongodb` driver typing?**

**A.** Native driver: `collection<IOrder>("orders")` types filters/updates with `Filter<T>`/`UpdateFilter<T>` (stricter on query paths) but no validation/middleware. Mongoose adds schema validation, hooks, virtuals and population, at the cost of looser query typing and an extra abstraction.

## [98. TypeScript with NestJS Basics](../../typescript-notes/06-real-world-stack/098-typescript-with-nestjs-basics.md)

**Q. Tricky interview question**

```typescript
// This compiles. Why does Nest still fail to inject at runtime?
import { Injectable } from "@nestjs/common";
export interface Mailer { send(to: string): void }
@Injectable()
export class NotifyService {
  constructor(private readonly mailer: Mailer) {}   // interface as the injection type
}
```

**A.** TypeScript erases interfaces, so `emitDecoratorMetadata` records `Object` for `Mailer`; Nest cannot map `Object` to a provider and throws "Nest can't resolve dependencies of the NotifyService (?)". Provide a token: `constructor(@Inject(MAILER) private readonly mailer: Mailer)` with `{ provide: MAILER, useClass: SmtpMailer }`, or inject an abstract **class** (classes survive erasure and can act as both type and token).

**Q1. Why does NestJS need `emitDecoratorMetadata`?**

**A.** So the compiler emits `design:paramtypes` metadata (the constructor parameter classes). Nest's DI container reads it to know which provider to inject without manual wiring.

**Q2. Experimental decorators vs TC39 standard decorators (TS 5.0+)?**

**A.** Nest (and TypeORM, class-validator) rely on the legacy `experimentalDecorators` + metadata. TS 5.0+ standard decorators have a different API and no parameter decorators/metadata emit, so they are not drop-in compatible. Keep `experimentalDecorators: true` for Nest.

**Q3. DTO class vs interface?**

**A.** A DTO needs runtime presence for validation (`class-validator`) and transformation (`class-transformer`), so it must be a class. Interfaces are fine for response shapes that need no runtime checks.

**Q4. How do you reuse DTOs?**

**A.** `PartialType`, `PickType`, `OmitType`, `IntersectionType` from `@nestjs/mapped-types` (or `@nestjs/swagger`) - the runtime-aware versions of `Partial`, `Pick`, `Omit` that keep validation decorators.

**Q5. Nest vs plain Express with TypeScript?**

**A.** Express is minimal and flexible: you design structure/DI yourself. Nest enforces modules, DI, pipes/guards/interceptors, and is easier to test and scale in big teams, at the cost of more boilerplate and decorator magic. It can run on Express or Fastify.

## [99. TypeScript with Jest and Testing Library](../../typescript-notes/06-real-world-stack/099-typescript-with-jest-and-testing-library.md)

**Q. Tricky interview question**

```typescript
// Why does this test pass type-checking and still prove nothing about the real function?
interface Gateway { charge(amount: number): Promise<string> }
export async function t() {
  const gw = { charge: jest.fn() } as unknown as Gateway;         // double-cast
  (gw.charge as jest.Mock).mockResolvedValue(123);                // number, but interface says string!
  const r: string = await gw.charge(1);                           // TS thinks r is string, runtime is 123
  return r;
}
```

**A.** Casting through `unknown` and `jest.Mock` (which is `Mock<any, any>`) switches off all checking, so `mockResolvedValue(123)` is accepted although `charge` must resolve a `string`. The test passes while encoding a lie. Use `jest.Mocked<Gateway>` (its `charge.mockResolvedValue` demands a `string`) or `jest.mocked(gw).charge.mockResolvedValue("ok")`. Rule: **mocks should be typed from the real interface, never cast away.**

**Q1. How do you run TypeScript tests in Jest?**

**A.** Jest only understands JS, so transform TS with `ts-jest` (type-checks), `@swc/jest` or Babel (fast, no type-check), or run `tsc --noEmit` separately. Many teams use swc for speed + `tsc` in CI for types. Vitest handles TS out of the box.

**Q2. `jest.fn()`, `jest.Mocked<T>`, `jest.mocked()` - differences?**

**A.** `jest.fn()` creates an untyped/loosely typed mock. `jest.Mocked<T>` is a type: all methods of `T` as typed mocks. `jest.mocked(x)` is a helper that returns `x` typed as mocked (for `jest.mock("./module")` imports) with no runtime effect.

**Q3. Why prefer `getByRole` and `userEvent`?**

**A.** They test what users perceive (accessible roles/names) and simulate real event sequences (focus, keydown, click) rather than implementation details; they also make accessibility regressions visible. `fireEvent` is lower-level.

**Q4. How do you test code using `fetch` with types?**

**A.** `jest.spyOn(global, "fetch").mockResolvedValue(new Response(JSON.stringify(data)))`, or use MSW to intercept at network level and keep the real client code under test. Build typed fixture factories (`makeOrder(overrides: Partial<Order>)`).

**Q5. Where do tests fit in a typed codebase?**

**A.** Tests are code: type-check them in CI (`tsc --noEmit -p tsconfig.test.json`), keep fixtures typed with the production types, and use `satisfies` (TS 4.9+) for literal fixtures that must match an interface while keeping literal types.

## [100. Common Compiler Errors and How to Read Them](../../typescript-notes/06-real-world-stack/100-common-compiler-errors-and-how-to-read-them.md)

**Q. Tricky interview question**

```typescript
// tricky.ts — why does the first line compile but the second does not?
const a: { id: number } = { id: 1, extra: true }; // ❌ fresh literal
// error TS2353: Object literal may only specify known properties, and 'extra' does not exist in type '{ id: number; }'.

const tmp = { id: 1, extra: true }; // not a fresh literal any more (stored in a variable)
const b: { id: number } = tmp; // compiles clean
console.log(b.id); // prints 1
```

**A.** **Excess property checks** only run on *fresh object literals* assigned directly to a typed target. Once the object is stored in a variable, normal **structural typing** applies: `{ id: number; extra: boolean }` has everything `{ id: number }` needs, so it is assignable. This is a deliberate trade-off, the check catches typos (`amout` vs `amount`) without banning subtypes.

**Q1. What does `TS2322` mean and how do you read it?**

**A.** "Type A is not assignable to type B". A is what you supplied, B is what the target expects. If there is an indented chain below, the **last line** is the exact leaf mismatch. Fix the value, widen B, or narrow A, in that order of preference.

**Q2. Difference between `TS2339` and `TS7053`?**

**A.** `TS2339` = property name does not exist on that type at all (typo or wrong type). `TS7053` = you indexed with a *dynamic* key (like a `string` variable) that TypeScript cannot prove is a valid key, fix with `keyof typeof obj`, a union of literals, or an index signature / `Record<string, T>`.

**Q3. Why does `TS18048` (or `TS2532` in older versions) appear and how do you fix it without `!`?**

**A.** With `strictNullChecks`, optional values are `T | undefined`. Narrow first: `if (x)`, `x?.y`, `x ?? default`, or an early `return`. The `!` operator only suppresses the compiler, the runtime crash stays.

**Q4. What does `TS7006` tell you about your tsconfig?**

**A.** `noImplicitAny` (part of `strict`) is on and a parameter has no annotation and no contextual type. Add a type, or let it be inferred from context (callback passed to a typed API).

**Q5. `TS2307 Cannot find module` appears for a package that is installed. Why?**

**A.** The package ships no types. Install `@types/<pkg>`, or declare it in a `.d.ts` (`declare module "pkg";`). Also check `moduleResolution` and `paths` in tsconfig, because `bundler` vs `node16` resolve extensions differently.
