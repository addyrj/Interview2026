# Tooling Config Q&A

## Important scenario Q&A

**Q. The IDE resolves an import but the deployed runtime cannot. What do you compare?**

**A.** Check compiler resolution, emitted imports, bundler aliases and package exports. Verify by starting the exact built artifact.

## [71. tsconfig Deep Dive — strict Family Flags](../../typescript-notes/05-tooling-config/071-tsconfig-deep-dive-strict-family-flags.md)

**Q. Tricky interview question**

```typescript
interface Box { setM(v: string | number): void; setP: (v: string | number) => void }
const b: Box = {
  setM: (v: string) => {},
  setP: (v: string) => {},
};
```

**A.** only `setP` errors under `strict` (`error TS2322 ... Types of parameters 'v' and 'v' are incompatible`). `strictFunctionTypes` applies to **function-typed properties** but **not to method declarations** (`setM(...)`), which stay bivariant. This is why `Array<T>.push` etc. remain usable with subtypes. Rule to remember: prefer the property syntax when you want strict checking of callbacks.

**Q1. What does `"strict": true` enable?**

**A.** `noImplicitAny`, `strictNullChecks`, `strictFunctionTypes`, `strictBindCallApply`, `strictPropertyInitialization`, `strictBuiltinIteratorReturn` (5.6+), `noImplicitThis`, `useUnknownInCatchVariables`, `alwaysStrict` (emits `"use strict"` and parses in strict mode).

**Q2. Which flags are commonly added on top of `strict`?**

**A.** `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, `noImplicitOverride`, `noImplicitReturns`, `noFallthroughCasesInSwitch`, `noPropertyAccessFromIndexSignature`; plus `noUnusedLocals/Parameters` (or let ESLint do that).

**Q3. How do you migrate a large JS codebase to strict?**

**A.** Start with `allowJs/checkJs` off, enable flags one at a time (`noImplicitAny` -> `strictNullChecks` -> rest), use `// @ts-expect-error` (not `@ts-ignore`) for known leftovers, and fail CI on new errors.

**Q4. Difference between `// @ts-ignore` and `// @ts-expect-error`?**

**A.** `@ts-expect-error` errors if the next line has **no** error (so stale suppressions are found); `@ts-ignore` never complains.

**Q5. What does `useUnknownInCatchVariables` change?**

**A.** `catch (e)` gives `e: unknown` instead of `any`, forcing `instanceof Error` or a type guard before using `e.message`.

## [72. Module Resolution (node16, bundler, paths)](../../typescript-notes/05-tooling-config/072-module-resolution-node16-bundler-paths.md)

**Q. Tricky interview question**

Why do you write `import "./money.js"` in a file that is really `money.ts`?

**A.** TypeScript never rewrites import specifiers. Under `nodenext` the specifier must be the **runtime** path (`.js`) because the emitted JS file is `money.js`. The compiler maps `.js` -> `.ts` (or `.d.ts`) while resolving types. `.ts` extensions are only allowed with `allowImportingTsExtensions` (needs `noEmit`/`emitDeclarationOnly`) or `rewriteRelativeImportExtensions` (TS 5.7+).

**Q1. `node16` vs `nodenext`?**

**A.** `node16` is frozen at the Node 16 behaviour; `nodenext` tracks the latest Node behaviour and may change with TS releases. For new projects use `nodenext`.

**Q2. When do I choose `bundler`?**

**A.** When Vite/webpack/esbuild/Next.js (or `tsx`) loads your code. It supports `exports`, allows extension-less relative imports and index files, and is used with `noEmit` or `emitDeclarationOnly` usually.

**Q3. What does `baseUrl` do now that `paths` exists?**

**A.** Since TS 4.1 `paths` works without `baseUrl` (use `./` prefixed targets). `baseUrl` also makes bare names like `utils/money` resolve from the root, which hides real packages and is discouraged.

**Q4. How does TS decide CJS vs ESM for a `.ts` file under `nodenext`?**

**A.** By the nearest `package.json` `"type"` field; `.mts` is always ESM and `.cts` always CJS. In a CJS file `import x from "esm-only-pkg"` is compiled to `require`, which fails for ESM-only packages (use dynamic `import()`).

**Q5. How are types for a package found?**

**A.** `exports["."].types` / `types` field / `index.d.ts` next to `main`, else `node_modules/@types/<pkg>`, else TS2307 (or TS7016 for untyped JS).

## [73. Declaration Files (.d.ts) and @types](../../typescript-notes/05-tooling-config/073-declaration-files-dts-and-types.md)

**Q. Tricky interview question**

Q: You installed `@types/express` but also have `"types": ["node"]` in tsconfig. Does `import express from "express"` still get typed? What about a global like `describe` from `@types/jest`?

**A.** Yes for `express` - the `types` option only restricts **automatic global inclusion** of `@types` packages. A package you explicitly **import** is always resolved normally (including its `@types/...`). But `describe`/`it` globals from `@types/jest` would be missing, because it is not in the `types` list and nothing imports it - you would add `"types": ["node", "jest"]` or a `/// <reference types="jest" />`.

**Q1. What is the difference between `.ts` and `.d.ts`?**

**A.** `.ts` has implementation and is compiled to JS. `.d.ts` has declarations only and emits nothing; it exists to describe JS or to ship types.

**Q2. What is DefinitelyTyped / `@types`?**

**A.** A community repo that publishes `.d.ts` for libraries lacking built-in types (`@types/express`). Modern libs (zod, RTK, Axios) ship their own types; check for a `types` field before installing `@types`.

**Q3. What does `skipLibCheck` do and is it safe?**

**A.** Skips checking **all** `.d.ts` files (including yours). It speeds builds and hides conflicts between dependency types. Reasonable for apps; for libraries keep checking your own `.d.ts` output in CI.

**Q4. `declare module "x"` vs `declare global`?**

**A.** `declare module "x"` describes a module specifier; `declare global { }` (inside a module file) adds to the global scope (see note 39).

**Q5. How do you generate types for a JS-with-JSDoc project?**

**A.** `allowJs` + `checkJs` + `declaration` + `emitDeclarationOnly`: TS reads JSDoc annotations and emits `.d.ts` without converting source.

## [74. Writing .d.ts for a JS Library](../../typescript-notes/05-tooling-config/074-writing-dts-for-a-js-library.md)

**Q. Tricky interview question**

Q: In the `.d.ts` above, why is `cartKit` declared **twice** (`declare function cartKit` and `declare namespace cartKit`) and why does it not error?

**A.** Declaration merging. A function and a namespace with the same name merge into one entity that is **callable and has properties** - the exact shape of `module.exports = fn; fn.format = ...`. The namespace must come **after** the function in the same file. Interfaces/types inside the namespace are exposed as `cartKit.Item`. This is the standard trick for typing jQuery-style/Express-style libraries.

**Q1. `export =` vs `export default`?**

**A.** `export =` models `module.exports = x` (CommonJS). `export default` models ES `export default`. They interoperate only via `esModuleInterop`/`allowSyntheticDefaultImports`.

**Q2. How do you type a callback with an error-first signature?**

**A.** `type Cb = (err: Error | null, result?: T) => void`. Modern alternative: add a Promise overload returning `Promise<T>`.

**Q3. How do you type a function that returns different types for different inputs?**

**A.** Overloads (specific first) or a generic with conditional type; overloads are simplest in `.d.ts`.

**Q4. Do you need `declare` in a `.d.ts`?**

**A.** Top-level declarations in a `.d.ts` need `declare` (or `export`) unless inside `declare module`/`declare namespace`; interfaces and type aliases do not need it.

**Q5. How would you verify a `.d.ts` is correct?**

**A.** Usage tests with `// @ts-expect-error` lines, `tsc --noEmit` in CI, and tools such as `dtslint`/`tsd`/Are the Types Wrong for published packages.

## [75. Project References and Incremental Builds](../../typescript-notes/05-tooling-config/075-project-references-and-incremental-builds.md)

**Q. Tricky interview question**

Q: You change the body of a function in `shared` (no signature change). Does `api` get recompiled when you run `tsc -b`? And if you add a parameter?

**A.** Body-only change: `shared` is rebuilt, but TS sees that its emitted `.d.ts` is unchanged and **does not recompile `api`**; it only touches its output timestamps (real log line: "up to date with .d.ts files from its dependencies"). Adding a parameter changes the `.d.ts`, so `api` is out of date and gets rebuilt and re-checked. This is why public API signatures should be explicit (also good for `isolatedDeclarations`, TS 5.5): fewer accidental `.d.ts` changes means fewer rebuilds.

**Q1. What does `composite: true` do?**

**A.** It enables features needed for references: forces `declaration: true`, enables `incremental`, requires that all files are matched by `include`/`files`, and makes `rootDir` default to the config's directory.

**Q2. `tsc` vs `tsc -b`?**

**A.** `tsc -p` checks one project and does not build references. `tsc -b` builds referenced projects first, in order, skipping up-to-date ones.

**Q3. `incremental` vs project references?**

**A.** `incremental` caches information (`.tsbuildinfo`) for **one** project to speed re-runs. References split the codebase into multiple projects with enforced dependencies; each of them also uses incremental caching.

**Q4. Do references replace a bundler or Turborepo/Nx?**

**A.** No. They only handle type-checking/emit with `tsc`. Task runners (Turborepo, Nx) add caching across tools (lint, test, bundle) and can call `tsc -b`.

**Q5. Why must the root solution `tsconfig.json` have `"files": []`?**

**A.** So it does not compile any source itself (otherwise it would include everything under it with default settings); it only lists projects for `tsc -b`, and editors use it to discover projects.

## [76. Running TS — ts-node, tsx, swc, esbuild](../../typescript-notes/05-tooling-config/076-running-ts-ts-node-tsx-swc-esbuild.md)

**Q. Tricky interview question**

Q: Your teammate says "tsx compiled it, so the types are fine". True? And why can `esbuild` not do `const enum` across files correctly?

**A.** False. `tsx`/`esbuild` only **erase** types; they never evaluate them (real run: `const price: number = "499"` executed and printed `499 string`). Type correctness comes only from `tsc` (or your IDE's tsserver). `const enum` values are meant to be **inlined** using type information from the other file; a single-file transpiler cannot see that file, so it must treat it like a normal enum (or fail) - this is why `isolatedModules` forbids ambient const enums and why many teams ban `const enum`.

**Q1. `tsx` vs `ts-node`?**

**A.** `tsx` = esbuild-based, zero config, fast, ESM+CJS, **no type-check**. `ts-node` = TypeScript compiler API, **type-checks** by default, slower, ESM support is fragile. Today most teams use `tsx` to run and `tsc --noEmit` to check.

**Q2. `swc` vs `esbuild`?**

**A.** Both are native-speed transpilers that strip types without checking. swc (Rust) is plugin-friendly and used by Next.js/Jest transforms and supports decorator metadata (needed by NestJS); esbuild (Go) is the bundler behind Vite dev, tsup and tsx.

**Q3. Can Node run TypeScript without any tool?**

**A.** Node 22.6+ (flag) / 23.6+ and 22.18+ (default) strips erasable syntax. No `enum`, `namespace`, parameter properties; no type-checking; relative imports must include the `.ts` extension. Use `erasableSyntaxOnly` to stay compatible.

**Q4. What do `isolatedModules` and `verbatimModuleSyntax` do?**

**A.** They make `tsc` report code that single-file transpilers cannot compile correctly (type re-exports, `import` of types without `type`, ambient const enums). They are the compatibility flags for esbuild/swc/tsx/Babel.

**Q5. How do you ship a Node service?**

**A.** Build with `tsc` or a bundler (`esbuild --bundle`, `tsup`) to JS, run `node dist/server.js`, and run `tsc --noEmit` + tests in CI.

## [77. ESLint + typescript-eslint](../../typescript-notes/05-tooling-config/077-eslint-and-typescript-eslint.md)

**Q. Tricky interview question**

```typescript
import { readFile } from "node:fs/promises";

export function load(): void {
  readFile("config.json", "utf8").then((txt) => { console.log(txt.length); });
}
```
Q: `tsc --strict` passes. What does typescript-eslint say, and what are the ways to fix it?

**A.** `@typescript-eslint/no-floating-promises` - the promise returned by `.then(...)` is neither awaited, nor has `.catch`/a rejection handler, so a failed read becomes an **unhandled rejection** (process crash on Node 15+). Fixes: (1) make `load` async and `await` it inside try/catch, (2) add `.catch(handleError)`, (3) mark deliberate fire-and-forget with `void readFile(...)` (the rule's `ignoreVoid` option defaults to true). The point of the question: the type system does not track **promise handling** - only the linter does.

**Q1. Difference between `tsc` and ESLint?**

**A.** `tsc` verifies type correctness. ESLint (with typescript-eslint) finds patterns that are type-correct but risky/inconsistent (floating promises, `any` leaks, wrong `||`, unused vars) and enforces conventions. Run both.

**Q2. What is a type-aware rule and what does it cost?**

**A.** A rule that needs type information (via the TS program), e.g. `no-floating-promises`, `no-unsafe-*`, `prefer-nullish-coalescing`. It is slower (needs full program) and requires `projectService`/`project` config. Use presets with `TypeChecked` suffix.

**Q3. `recommended` vs `strict` vs `stylistic`?**

**A.** `recommended` = likely-bug rules, low noise. `strict` = additional rules, can change in minor versions. `stylistic` = consistency rules (e.g. `consistent-type-definitions`). Typed variants add type-aware rules.

**Q4. How do you adopt it in a legacy codebase?**

**A.** Start with `recommended`, fix, then add type-aware rules as `warn`, ratchet to `error` per folder with `files:` overrides, use `eslint --max-warnings 0` in CI, and fix with `--fix` where safe.

**Q5. Why prefer `@ts-expect-error` over `@ts-ignore` and which rule enforces it?**

**A.** `@typescript-eslint/ban-ts-comment` (in `recommended`) bans `@ts-ignore`; `@ts-expect-error` is allowed with a description because it fails when the error disappears.

## [78. Source Maps and Debugging TS](../../typescript-notes/05-tooling-config/078-source-maps-and-debugging-ts.md)

**Q. Tricky interview question**

**Q:** "`tsx src/app.ts` shows correct TS lines in errors, but after `tsc` + `node dist/app.js` the same error shows `dist/app.js:17`. Why, and what are three fixes?"

**A.** `tsx` registers its own source-map support at runtime. Plain `node` does **not** read `.map` files by default. Fixes: (1) `node --enable-source-maps dist/app.js`; (2) `NODE_OPTIONS=--enable-source-maps`; (3) `process.setSourceMapsEnabled(true)` early in startup (Node 16.6+). Also check that `sourceMap: true` was actually on and the `.map` sits next to the `.js`. Note the cost: `--enable-source-maps` makes accessing `err.stack` slower — measurable if you throw thousands of errors per second.

**Q1. What is the difference between `sourceMap`, `inlineSourceMap`, and `inlineSources`?**

**A.** `sourceMap` writes a separate `.js.map`. `inlineSourceMap` base64-embeds the map inside the `.js` (one file, bigger output, handy for tests). `inlineSources` embeds the original `.ts` **text** into the map's `sourcesContent`, so the debugger works even when `src/` is not deployed.

**Q2. What does `declarationMap` do?**

**A.** It emits `.d.ts.map` so that editor "Go to Definition" on an imported library type jumps to the real `.ts` source, not the generated `.d.ts`. It matters for monorepos and published packages.

**Q3. Why use `hidden` source maps in production?**

**A.** They are generated but not linked from the bundle, so browsers do not download them and users cannot read your source. Error-tracking tools get the maps through an upload step and still de-minify traces.

**Q4. How do you debug a TS Express app in VS Code without a build step?**

**A.** A `launch.json` with `runtimeExecutable: "npx"`, `runtimeArgs: ["tsx", "--inspect-brk"]`, `args: ["src/server.ts"]`. Breakpoints in `.ts` files work because `tsx` emits maps in-memory.

**Q5. Does a source map change runtime behaviour or performance?**

**A.** No change to program logic. The `.map` is only read by tooling. In Node, `--enable-source-maps` adds overhead when stacks are generated, and larger bundles with inline maps slow cold start, so prefer external or hidden maps in prod.

## [79. Build Tools — Vite, esbuild, tsup, tsc](../../typescript-notes/05-tooling-config/079-build-tools-vite-esbuild-tsup-tsc.md)

**Q. Tricky interview question**

**Q:** "Your Vite build is green, but production shows `undefined is not a function`. `tsc --noEmit` fails locally with 11 errors. Why was the build green, and what is the correct pipeline?"

**A.** Vite (esbuild) only **strips** types — it never runs the type checker, so a type error cannot fail the build. Correct pipeline: `tsc --noEmit` (or `tsc -b`) **first**, then `vite build`; in CI make type-check a required step. For libraries, also let `tsup --dts` or `tsc --emitDeclarationOnly` produce declarations, and enable `isolatedModules` so the fast transpiler and tsc agree on what is a type-only import.

**Q1. Why is esbuild so much faster than tsc?**

**A.** It is written in Go, parallel, and does a single-file transform with no type analysis. tsc must build the whole program graph and resolve types across files.

**Q2. When do you choose tsup over Vite?**

**A.** tsup is for **libraries/CLIs** (multiple formats, `.d.ts`, no HTML/dev server). Vite is for **applications** with an HTML entry, HMR, and asset handling (Vite also has a library mode).

**Q3. What does `isolatedModules` guarantee?**

**A.** Every file can be transpiled without information from other files. It forbids things like re-exporting types without `type`, and `const enum` use across files — exactly what esbuild/swc cannot handle.

**Q4. What does `moduleResolution: "bundler"` change?**

**A.** (TS 5.0+) It allows extensionless relative imports and `exports`/`imports` in package.json like a bundler does, without requiring `.js` extensions as `node16/nodenext` does. Use it with `noEmit` + a bundler, not for code that runs directly in Node.

**Q5. How do you ship types for a library built with tsup?**

**A.** `dts: true` in `tsup.config.ts`, and in `package.json` set `"types"`, and `"exports": { ".": { "import": {...}, "require": {...} } }` pointing at `.mjs/.js` + `.d.ts/.d.cts` files for each condition.

## [80. Migrating a JS Project to TypeScript](../../typescript-notes/05-tooling-config/080-migrating-a-js-project-to-typescript.md)

**Q. Tricky interview question**

**Q:** "You turned on `strictNullChecks` and got 900 errors. You cannot fix them this sprint. How do you ship without disabling it?"

**A.** Don't disable it globally. Options: (1) keep it off in the main tsconfig and add a second `tsconfig.strict.json` whose `include` lists only already-clean folders — CI runs both, and you grow the include list each sprint (a "ratchet"); (2) use a per-file strict plugin; (3) fix by layers — boundary code (`req.body`, DB rows) gets zod/guards first because that is where `undefined` actually enters. Record the error count in CI and fail the build if it **increases**.

**Q1. What is the difference between `allowJs` and `checkJs`?**

**A.** `allowJs` lets TS include `.js` files in the program (imports resolve, JS can be emitted). `checkJs` additionally reports type errors in them, using inference and JSDoc.

**Q2. Why migrate leaf modules first?**

**A.** Leaves (utils, constants, pure functions) depend on nothing, so typing them gives accurate types to everything that imports them. Converting a route first would force you to type all its dependencies as `any`.

**Q3. `@ts-ignore` vs `@ts-expect-error`?**

**A.** Both silence the next line. `@ts-expect-error` produces an **error** if the next line has no error any more, so stale suppressions are found. Prefer it, with a ticket id in the comment.

**Q4. How do you type a legacy library that has no `@types`?**

**A.** First check DefinitelyTyped (`npm i -D @types/x`). Otherwise add `declare module "x";` (everything `any`) as a stopgap, then refine into a proper `.d.ts` with only the functions you use.

**Q5. How do you stop the codebase regressing mid-migration?**

**A.** Make new/changed files TS-only via lint rule, run `tsc --noEmit` in CI with a ratchet (error count must not grow), and enable `noImplicitAny` before `strictNullChecks`, because implicit `any` is the biggest leak.
