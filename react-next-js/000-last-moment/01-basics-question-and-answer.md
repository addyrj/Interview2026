# React basics Q&A

## Important scenario Q&A

**Q. An input loses its draft when list order changes. What should you inspect first?**

**A.** Check component type, position and stable keys. Preserve item identity when the list reorders and test editing before and after a reorder.

## [01. What is React + Why React](../01-basics/01-what-is-react.md)

**Q1. What is React and how is it different from a framework?**

**A.** React is a JavaScript **library** for building UIs — it only handles the view layer. It doesn't include routing, HTTP, or form handling by default. A framework like Angular is opinionated and gives you everything. React is unopinionated — you choose your router (React Router), state manager (Redux/Zustand), fetcher (React Query), etc.

**Q2. Why was React created?**

**A.** Facebook built React internally to solve scaling problems with their news feed. The core problem: when data changed, finding and updating the correct DOM elements manually was slow and bug-prone. React's solution: describe WHAT the UI should look like (declarative), React figures out HOW to update the DOM efficiently (Virtual DOM diffing).

**Q3. What is declarative vs imperative programming in React context?**

**A.** **Imperative** (old way): "Step 1: find element, Step 2: change text, Step 3: add class" — you tell the DOM HOW to update. **Declarative** (React): "UI should show this count value" — you describe WHAT you want, React handles HOW. Declarative code is easier to understand and debug.

**Q4. What is a React component?**

**A.** A component is a reusable, self-contained piece of UI — a JavaScript function that accepts inputs (props) and returns JSX (UI description). Components can be nested, composed, and reused. The entire React app is a tree of components. Think of components like LEGO bricks — build small pieces, assemble into a full UI.

**Q5. When would you NOT use React?**

**A.** Simple static websites with no interactivity (plain HTML/CSS is faster). Very simple pages with one dynamic element (overkill). When SEO is critical and you don't add Next.js (plain React is CSR — bad for SEO). When bundle size matters for mobile (React adds ~40KB gzipped). Performance-critical animations (consider plain CSS/Canvas).

**Q6. Tricky interview question**

```jsx
function App() {
  const [count, setCount] = useState(0);

  console.log("Render!");  // When does this print?

  return (
    <button onClick={() => setCount(count + 1)}>
      Count: {count}
    </button>
  );
}
```

**A.** `"Render!"` prints on **initial mount** AND every time the button is clicked (because state changes trigger re-render). In React 18 Strict Mode (development), the initial render happens **twice** (to detect side effects). In production, it renders once on mount.

## [02. React vs Vanilla JavaScript](../01-basics/02-react-vs-vanilla-js.md)

**Q1. Why use React instead of Vanilla JS?**

**A.** React solves the sync problem — state changes automatically update UI (no manual `updateDisplay()`). It enforces component structure (reusable, testable), handles DOM updates efficiently via Virtual DOM, has a rich ecosystem, and scales well. Vanilla JS becomes spaghetti code in complex apps.

**Q2. What is the main difference in how React and Vanilla JS update the UI?**

**A.** Vanilla JS is **imperative** — you tell it exactly which DOM element to find and how to update it. React is **declarative** — you describe what the UI should look like for a given state, and React figures out the minimal DOM changes needed. React never lets data and UI go out of sync.

**Q3. Is Vanilla JS faster than React?**

**A.** For simple operations, yes — there's no library overhead. But for complex UIs with many updates, React can be faster because: Virtual DOM batches multiple updates into one DOM paint, diffing prevents unnecessary updates, and manual Vanilla JS is often inefficient (re-renders whole sections). For most real apps, React performance is more than sufficient.

**Q4. Can you use Vanilla JS inside React?**

**A.** Technically yes, but you should avoid it. Direct DOM manipulation bypasses React's Virtual DOM — React won't know about your changes, causing sync issues. Use `useRef` to access DOM elements for valid cases (focus management, canvas, third-party library integration). Never use `document.getElementById` in React components.

**Q5. When would you choose Vanilla JS over React?**

**A.** Small, simple pages with minimal interactivity (landing pages, documentation sites). Performance-critical animations (CSS/Vanilla is faster). Very tiny bundle size required (like embedded widgets). Scripts that don't need component structure (simple form validation). The rule: if you're not going to write multiple components, React overhead isn't worth it.

**Q6. Tricky interview question**

```javascript
// Vanilla JS:
let data = { count: 0 };
const el = document.getElementById('count');
el.textContent = data.count;
data.count = 5;
console.log(el.textContent); // What prints?
```

**A.** `"0"` — In Vanilla JS, updating the data object (`data.count = 5`) does NOT automatically update the DOM. You must manually call `el.textContent = data.count` again. This is the exact problem React solves — state changes automatically trigger UI updates.

## [3. React vs Angular vs Vue](../01-basics/03-react-vs-angular-vs-vue.md)

**Q1. Is React a library or a framework? Why does it matter?**

**A.** React is a library that handles the view layer only. It matters because you must choose routing, state management, forms and data fetching yourself, which gives flexibility but needs more decisions. Angular is a full framework with those built in, and Vue sits between them.

**Q2. Compare data binding in React, Angular and Vue.**

**A.** React uses one-way data flow: state goes down through props, and children notify parents through callback props. Inputs are made "controlled" with `value` + `onChange`. Angular supports two-way binding with `[(ngModel)]`, and Vue offers `v-model` as sugar for value + input event. One-way flow in React makes data changes easier to trace in large apps.

**Q3. How does change detection differ?**

**A.** React re-runs the component function when state changes, builds a new Virtual DOM tree and diffs it. Vue 3 tracks which reactive values each component reads (using Proxy) and re-renders only affected components. Angular historically used zone.js to check the component tree, and is moving to signals for fine-grained updates.

**Q4. When would you choose Angular over React?**

**A.** For large enterprise teams that benefit from enforced structure: TypeScript by default, dependency injection, CLI schematics, built-in forms and HTTP, and a single official way to do things. It reduces style debates, but has a steeper learning curve and is less flexible.

**Q5. Why is React so popular for jobs and startups?**

**A.** Huge ecosystem (Next.js, TanStack Query, Redux Toolkit), the largest hiring pool, React Native for mobile reuse, backing from Meta, and a gradual learning curve (JS + a few concepts). The trade-off is "decision fatigue" and the need to follow best practices on your own.

**Q6. Tricky interview question**

```jsx
// Vue and Angular templates are not JavaScript. In React, what does this render?
import { createRoot } from 'react-dom/client';

function App() {
  const items = ['Dosa', 'Idli'];                       // plain array
  return <ul>{items.map((x) => <li>{x}</li>)}</ul>;     // no key on the li
}

createRoot(document.getElementById('root')).render(<App />);
```

**A.** It renders two list items, "Dosa" and "Idli", but React logs a warning: each child in a list should have a unique `key` prop. In Vue the equivalent `v-for` also wants `:key`, and Angular uses `trackBy`/`track`. The point: React lists are just `Array.map` returning elements, so the language rules of JavaScript apply, and the `key` is how React tracks identity across renders. Without a stable key React falls back to index order, which can cause wrong state reuse when items are reordered.

## [04. How React Works — Virtual DOM](../01-basics/04-virtual-dom.md)

**Q1. What is the Virtual DOM and why does React use it?**

**A.** Virtual DOM is a lightweight JavaScript object tree that mirrors the real DOM structure. React uses it because real DOM operations are expensive (trigger reflow, repaint). By working with cheap JS objects first, React can compute the minimum set of changes needed and apply them in one batch to the real DOM. This makes complex UIs performant without developers manually optimizing DOM updates.

**Q2. What is reconciliation?**

**A.** Reconciliation is React's process of comparing the new Virtual DOM with the previous one and determining what changed. React's diffing algorithm makes two assumptions to do this in O(n): (1) Elements of different types produce different trees (just replace). (2) Lists with stable keys can be compared item-by-item. The result is a minimal set of real DOM operations to apply.

**Q3. What is diffing in React?**

**A.** Diffing is the comparison algorithm React uses during reconciliation. It compares old and new Virtual DOM trees. Rules: if element type changes → destroy old tree, build new one. If type is same → update props only. For lists → use `key` to match items across renders. This O(n) diffing (not O(n³) like naive tree diff) is what makes React fast.

**Q4. What is batching in React?**

**A.** Batching means React groups multiple state updates together and processes them in one re-render cycle. Before React 18, batching only worked inside event handlers. React 18 introduced **Automatic Batching** — batches updates everywhere (setTimeout, Promise.then, native events). This reduces unnecessary re-renders significantly.

**Q5. What is hydration in the context of React/Next.js?**

**A.** Hydration is the process where React attaches event handlers and sets up the Virtual DOM on pre-rendered HTML from the server. Next.js (SSR): server sends static HTML → fast first paint. React then "hydrates" — walks the HTML, creates matching Virtual DOM, attaches event listeners. After hydration, the app behaves like normal React (CSR). Errors occur if server HTML and client render don't match.

**Q6. Tricky interview question**

```jsx
function App() {
  const [count, setCount] = useState(0);

  return (
    <div>
      <p>Count: {count}</p>
      <button onClick={() => {
        setCount(5);
        setCount(5);
        setCount(5);
      }}>
        Set to 5 (three times)
      </button>
    </div>
  );
}
// How many re-renders happen when button is clicked?
```

**A.** **1 re-render** (not 3). React batches all `setState` calls within the same event handler — they're merged into one update. React 18 even batches across async boundaries. The final state is `5`. The component re-renders exactly once.

## [5. Virtual DOM vs Real DOM](../01-basics/05-virtual-dom-vs-real-dom.md)

**Q1. What is the Virtual DOM?**

**A.** A lightweight in-memory tree of plain JavaScript objects (React elements) that describes what the UI should look like. React builds a new one on each render, compares it to the previous one, and applies only the differences to the Real DOM.

**Q2. Is the Virtual DOM faster than the Real DOM?**

**A.** Not by itself. It adds work (creating objects and diffing). The benefit is a declarative model and batched, minimal DOM updates. Compared with sloppy manual DOM code it is faster; compared with perfectly hand-tuned DOM code it is not.

**Q3. How does React's diffing algorithm work?**

**A.** It uses two heuristics to run in O(n): elements of different types produce different trees (so the old subtree is replaced), and `key` props identify which children stayed, moved or were removed across renders. Same-type elements keep their DOM node and only changed attributes are updated.

**Q4. What is the difference between Virtual DOM, shadow DOM and Real DOM?**

**A.** Real DOM is the browser's actual tree. Virtual DOM is React's JS representation used for diffing. Shadow DOM is a browser feature for encapsulating a component's DOM and styles (used by Web Components). They are unrelated ideas.

**Q5. Does changing state always update the Real DOM?**

**A.** No. State change re-renders the component and produces a new virtual tree. If the resulting tree is identical to the previous one, React commits no DOM changes. Also, if you set state to the same value (checked with `Object.is`), React usually bails out and may skip rendering children.

**Q6. Tricky interview question**

```jsx
import { useState } from 'react';
import { createRoot } from 'react-dom/client';

function App() {
  const [on, setOn] = useState(true);
  return (
    <div>
      <button onClick={() => setOn(!on)}>toggle</button>
      {on ? <input defaultValue="hi" /> : <input defaultValue="hi" />}   {/* A */}
      {on ? <input key="x" /> : <input key="y" />}                       {/* B */}
    </div>
  );
}

createRoot(document.getElementById('root')).render(<App />);
```
Type some text in both inputs and click toggle. What happens?

**A.** In **A**, both branches are an `<input>` at the same position with the same type, so React reuses the same DOM node and the same instance. The typed text stays, because `defaultValue` is only used at mount and nothing resets it. In **B**, the `key` differs (`x` vs `y`), so React treats them as different elements: it removes the old input and creates a new one, and the typed text is lost. This shows that identity in diffing is decided by **type + position + key**, not by the visible look.

## [6. React Fiber Architecture](../01-basics/06-react-fiber-architecture.md)

**Q1. What is React Fiber?**

**A.** Fiber is the reimplementation of React's core reconciliation algorithm in React 16. Each component instance has a fiber object holding its type, props, state and pointers to child, sibling and parent. It splits rendering into small units, so React can pause, resume, prioritize and abort work.

**Q2. What are the two phases of rendering?**

**A.** The **render phase** computes what changed (it can be paused, restarted or aborted in concurrent mode, and must be pure). The **commit phase** applies DOM changes and runs layout effects synchronously, and cannot be interrupted. `useEffect` callbacks run after paint.

**Q3. What is the difference between the "current" and "work-in-progress" trees?**

**A.** The current tree is what is on screen. React builds a work-in-progress tree by reusing and updating fibers (double buffering). When the commit finishes, the work-in-progress tree becomes the current one, so a half-finished render never shows on screen.

**Q4. How does Fiber enable features like `useTransition` and Suspense?**

**A.** Because work is chunked and prioritized (lanes), React can render a low-priority update in the background, interrupt it for a high-priority one like typing, and show fallbacks while data loads. Without Fiber these features would block the main thread.

**Q5. Does Fiber change how I write components?**

**A.** Mostly no; the API stays the same. The important rule is that render must be pure, with no side effects, because React may call it more than once or discard a render. Side effects belong in event handlers and effects.

**Q6. Tricky interview question**

```jsx
import { StrictMode, useState } from 'react';
import { createRoot } from 'react-dom/client';

let log = [];                                      // module-level array

function App() {
  const [n, setN] = useState(0);
  log.push('render ' + n);                         // side effect in render
  return <button onClick={() => setN(n + 1)}>{n}</button>;
}

createRoot(document.getElementById('root')).render(<StrictMode><App /></StrictMode>);
// What does log contain after the first mount in development?
```

**A.** In development, `StrictMode` intentionally renders each component twice to help find impure render code, so `log` is `['render 0', 'render 0']` (production renders once). This double invocation mirrors what Fiber's concurrent mode may do: React is allowed to start, throw away and restart renders. Therefore render logic must be pure and idempotent. How the second render's `console.log` output is shown (silenced, dimmed or normal) depends on the React version and DevTools settings, so treat that as version-dependent.

## [07. JSX — JavaScript XML](../01-basics/07-jsx.md)

**Q1. What is JSX and how does it work under the hood?**

**A.** JSX is a syntax extension for JavaScript that looks like HTML but compiles to `React.createElement()` calls via Babel. `<div className="box">Hello</div>` becomes `React.createElement('div', {className: 'box'}, 'Hello')`. This creates a plain JS object (Virtual DOM node). You need Babel/a bundler to use JSX — browsers can't understand it directly.

**Q2. What are the main differences between JSX and HTML?**

**A.** (1) `className` not `class`. (2) `htmlFor` not `for`. (3) Self-closing tags: `<img />` `<br />`. (4) `{}` for JS expressions. (5) camelCase events: `onClick`, `onChange`, `onMouseEnter`. (6) `style` takes object: `style={{ color: 'red' }}`. (7) JSX comments: `{/* comment */}`. (8) `tabIndex`, `autoFocus`, `autoComplete` (camelCase).

**Q3. Can we use JSX without React?**

**A.** Yes (with React 17+ and the new JSX transform). Before React 17, you needed `import React from 'react'` at the top of every JSX file because JSX compiled to `React.createElement()`. With the new transform, the compiler automatically imports the JSX runtime — no manual React import needed. Other libraries (like Preact) also support JSX with their own pragma.

**Q4. What is a React Fragment and why use it?**

**A.** Fragment (`<>...</>` or `<React.Fragment>`) lets you return multiple elements without adding an extra DOM node. Every JSX return must have one root — without fragments, you'd add unnecessary `<div>` wrappers that pollute the DOM. Use `<Fragment key={...}>` (not `<>`) when you need to add a `key` prop (for list items that return multiple elements).

**Q5. Can you use JavaScript statements (if/for) inside JSX?**

**A.** No — JSX `{}` only accepts **expressions** (things that return a value), not **statements** (if/for/switch). Use ternary `? :` for if/else, `&&` for conditional rendering, and `.map()` for loops. For complex logic, compute values before JSX return and use those variables inside JSX.

**Q6. Tricky interview question**

```jsx
function App() {
  const items = [];

  return (
    <div>
      {items.length && <p>Items: {items.length}</p>}
    </div>
  );
}
// What does this render?
```

**A.** Renders `<div>0</div>` — showing the number "0" on screen! `items.length` is `0` (falsy), so `0 && <p>...</p>` evaluates to `0` (not `false`). JSX renders `0` as text! Fix: `{items.length > 0 && <p>Items: {items.length}</p>}`.

## [8. JSX Rules + Best Practices](../01-basics/08-jsx-rules-best-practices.md)

**Q1. What is JSX and is it required to use React?**

**A.** JSX is syntax sugar that a compiler turns into function calls (`jsx()` or `createElement`) returning React elements. It is not required: you can call `createElement` directly, but nearly everyone uses JSX because it is far more readable.

**Q2. Why do we use `className` and `htmlFor` instead of `class` and `for`?**

**A.** JSX is JavaScript, and `class` and `for` are reserved words in JS. DOM properties are also named `className` and `htmlFor`, and JSX uses camelCase names that match the DOM API. `className` is the standard.

**Q3. Why must a component return a single root element?**

**A.** A function can return only one value, and JSX tags compile to a single function call. To return siblings without an extra DOM node, wrap them in a Fragment: `<>...</>`.

**Q4. What can go inside `{}` in JSX?**

**A.** Any JavaScript expression: variables, function calls, ternaries, `&&`, template literals, `.map()` results. Statements such as `if`, `for`, `switch` cannot. Plain objects cannot be rendered as children (arrays of elements can).

**Q5. Do I still need `import React from 'react'` in every file?**

**A.** Not since the new JSX transform (React 17+, enabled by default in Vite, Next.js and modern tooling). The compiler imports `jsx` from `react/jsx-runtime` for you. You import only the hooks or APIs you use.

**Q6. Tricky interview question**

```jsx
import { createRoot } from 'react-dom/client';

function App() {
  const a = null;
  const b = undefined;
  const c = false;
  const d = 0;
  const e = '';
  return (
    <div>
      [{a}] [{b}] [{c}] [{d}] [{e}] [{true}] [{NaN}]
    </div>
  );
}

createRoot(document.getElementById('root')).render(<App />);
```
What text does the `div` show?

**A.** `[] [] [] [0] [] [] [NaN]`. React does not render `null`, `undefined`, `false` or `true` (they are valid "empty" children), so the brackets are empty for those. The empty string renders nothing visible either. Numbers render, including `0` and `NaN`. This is why `{count && <X />}` shows `0` when `count` is `0`, and why `{flag && <X />}` is safe only when `flag` is a real boolean.

## [9. Babel + Webpack in React](../01-basics/09-babel-webpack-in-react.md)

**Q1. What is the difference between Babel and Webpack?**

**A.** Babel is a compiler that rewrites syntax (JSX and new JavaScript to compatible JavaScript), file by file. Webpack is a bundler that builds a dependency graph from an entry file and outputs optimized bundles. Webpack uses Babel through `babel-loader`; they solve different problems.

**Q2. What are loaders and plugins in Webpack?**

**A.** Loaders transform individual files as they are imported (for example `babel-loader` for JSX, `css-loader` for CSS). Plugins hook into the whole build and do broader jobs (for example `HtmlWebpackPlugin` to generate HTML, `MiniCssExtractPlugin` to extract CSS, `DefinePlugin` for env variables).

**Q3. What is code splitting and how do you do it in React?**

**A.** Splitting the bundle into smaller chunks loaded on demand. In React use `React.lazy(() => import('./Page'))` with `Suspense`, usually at the route level. Webpack sees the dynamic `import()` and creates a separate chunk.

**Q4. What is tree shaking?**

**A.** Removing unused exports from the final bundle. It relies on static ES module `import`/`export` syntax and works in production builds. Mark packages with `"sideEffects": false` when safe so whole unused files are dropped.

**Q5. What is HMR and Fast Refresh?**

**A.** Hot Module Replacement swaps changed modules in the running app without a full page reload. React Fast Refresh builds on it: when you edit a component, only that component re-renders and local state is preserved (unless you edit hooks order or a non-component export).

**Q6. Tricky interview question**

```jsx
// Entry file contains only this. Which of these ends up in the production bundle?
import { add } from './math';             // math.js exports add AND subtract

console.log(add(2, 3));
```
```js
// math.js (ES modules, package.json has "sideEffects": false)
export const add = (a, b) => a + b;
export const subtract = (a, b) => a - b;   // never imported anywhere
```

**A.** In production mode Webpack **tree-shakes**: `subtract` is not imported, so it is removed from the bundle (the minifier drops the unused export). Tree shaking only works with ES modules (`import`/`export`); with CommonJS (`require`) Webpack cannot know which exports are used, so everything stays. `"sideEffects": false` tells Webpack it is safe to drop unused modules entirely. Also, in development mode nothing is shaken, so do not judge bundle size from a dev build.

## [10. Create React App vs Vite](../01-basics/10-create-react-app-vs-vite.md)

**Q1. Why is Vite faster than CRA in development?**

**A.** Vite does not bundle your source during development. It serves files as native ES modules and the browser requests only what the current page needs; dependencies are pre-bundled once with esbuild (written in Go). CRA (Webpack) must bundle the whole app before serving and rebuild chunks on change.

**Q2. Why is CRA deprecated?**

**A.** It was no longer actively maintained, built on aging Webpack and Babel configuration, slow on larger apps, difficult to customize without ejecting, and lacked modern features like server rendering. The React team now recommends frameworks such as Next.js, or build tools like Vite when you want to set things up yourself.

**Q3. How do environment variables differ?**

**A.** CRA exposes `REACT_APP_*` through `process.env`. Vite exposes `VITE_*` through `import.meta.env`. In both, anything exposed to the client is public. Vite also provides `import.meta.env.MODE`, `DEV`, `PROD`.

**Q4. What does Vite use for production builds?**

**A.** Rollup (Vite 7 and earlier; newer versions are moving toward Rolldown, a Rust bundler; this detail is version-dependent). It does tree shaking, minification, hashing and code splitting. `npm run preview` serves the built output locally for testing.

**Q5. When would you pick Next.js over Vite?**

**A.** When you need SEO, server rendering or static generation, API routes, image optimization, or file-based routing built in. Vite is best for client-only apps like internal dashboards, widgets or prototypes behind a login.

**Q6. Tricky interview question**

```jsx
// .env contains:
//   SECRET_KEY=abc123
//   VITE_PUBLIC_KEY=pub789
// In a Vite app, what do these log in the browser?
console.log(import.meta.env.SECRET_KEY);
console.log(import.meta.env.VITE_PUBLIC_KEY);
console.log(import.meta.env.MODE);
```

**A.** `undefined`, `"pub789"`, `"development"` (when run with `npm run dev`; `"production"` after `npm run build`). Vite only exposes variables with the `VITE_` prefix to client code, so `SECRET_KEY` stays hidden. Remember: anything exposed with `VITE_` is embedded in the bundle and visible to every user, so never put real secrets there. Real secrets belong on a server (for example a Next.js Server Component or API route).

## [11. React Project Structure](../01-basics/11-react-project-structure.md)

**Q1. Does React enforce a folder structure?**

**A.** No. React is only a UI library, so any structure works. Tools such as Next.js enforce specific files (`app/page.jsx`), but inside those rules the organization is still your choice.

**Q2. What is the difference between grouping by type and grouping by feature?**

**A.** By type means folders like `components/`, `hooks/`, `services/`, which is simple for small apps. By feature means folders like `cart/`, `auth/`, each containing its own components, hooks and API code. Feature grouping scales better because a change touches one folder, and teams can own features.

**Q3. What is a barrel file (`index.js`) and why use it?**

**A.** A file that re-exports selected items from a folder. It defines the public API of a feature, so other code imports from `features/cart` and cannot depend on private files. Downside: in large apps barrel files can hurt tree shaking and build speed, so keep them small.

**Q4. Where should shared components go versus feature components?**

**A.** A component used by only one feature stays inside that feature. A component used by two or more features, and containing no business logic (Button, Modal), moves to `components/ui`. Do not move code to shared too early.

**Q5. What are the main files in a Vite React project?**

**A.** `index.html` (has `<div id="root">` and loads `/src/main.jsx`), `src/main.jsx` (calls `createRoot`), `src/App.jsx` (root component), `vite.config.js` (build config) and `package.json` (scripts and dependencies). Note that `index.html` sits at the project root, not in `public/`.

**Q6. Tricky interview question**

```jsx
// src/features/cart/index.js
export { useCart } from './useCart.js';

// src/features/cart/useCart.js
import { useCheckoutSummary } from '../checkout';   // cart imports checkout...

// src/features/checkout/index.js
export { useCheckoutSummary } from './useCheckoutSummary.js';

// src/features/checkout/useCheckoutSummary.js
import { useCart } from '../cart';                  // ...and checkout imports cart
```
Question: What goes wrong here?

**A.** This is a **circular dependency**. When the bundler loads `cart/index.js`, it needs `useCart.js`, which needs `checkout/index.js`, which needs `useCheckoutSummary.js`, which needs `cart/index.js` again, which is still loading. One of the imports can be `undefined` at the moment it is evaluated, which causes hard-to-debug errors such as "useCart is not a function" (it often works in one entry order and fails in another). Fix it by moving the shared piece (for example, cart totals) into a third module that both features import, or by making one direction of the dependency go through props or a callback. A lint rule such as `import/no-cycle` catches this early.

## [12. Components — The Building Blocks of React](../01-basics/12-components-basics.md)

**Q1. What is a React component?**

**A.** A React component is a reusable, independent piece of UI — a JavaScript function that returns JSX. It encapsulates markup, logic, and styling. Components accept props (inputs) and can maintain internal state. React applications are entirely built by composing components into a tree.

**Q2. What is the difference between a component and an element?**

**A.** A **React element** is a plain JS object describing what to render: `{ type: 'div', props: { className: 'card' } }`. It's the output of `React.createElement()` or JSX. A **component** is a function/class that produces elements when called. `<ProductCard />` (with capital P) is React calling the ProductCard function and getting an element tree back.

**Q3. Can a React component return multiple elements?**

**A.** Yes — using Fragments. `return (<><h1>Title</h1><p>Text</p></>)` or `return React.Fragment`. Without a Fragment, you'd need a wrapper `<div>` which adds an unnecessary DOM node. Use `<Fragment key={...}>` (not `<>`) when each fragment needs a `key` prop in a list.

**Q4. What is the difference between a controlled and uncontrolled component?**

**A.** **Controlled**: form element's value is driven by React state (`value={state}` + `onChange={setState}`). React is the single source of truth. Best for validation, conditional fields, form libraries. **Uncontrolled**: form element manages its own DOM state — accessed via `ref.current.value`. Simpler for basic forms, file inputs. React recommends controlled components for most cases.

**Q5. When should you split a component into smaller components?**

**A.** Split when: (1) Component is doing too many things — hard to understand in one read. (2) Part of the component is reused elsewhere. (3) Part has independent state that doesn't affect the rest. (4) You can give the piece a clear, single name. Don't split just to split — premature abstraction is a cost. A good heuristic: if you need to name it, extract it; if the name is obvious, it probably deserves to be a component.

**Q6. Tricky interview question**

```jsx
function Counter() {
  const [count, setCount] = useState(0);
  console.log('Counter rendered');
  return <button onClick={() => setCount(count)}>Count: {count}</button>;
}
// If count = 5 and you click the button (setCount(5) — same value),
// does 'Counter rendered' log?
```

**A.** In React 18, **no** — React "bails out" of re-rendering when you call `setState` with the same value (compared with `Object.is`). Setting `count` to `5` when it's already `5` causes React to skip the re-render. However, in some cases React may still render once to check for changes before bailing out.

## [13. Functional vs Class Components](../01-basics/13-functional-vs-class-components.md)

**Q1. What is the difference between functional and class components?**

**A.** A functional component is a function using Hooks (`useState`, `useEffect`) and has no `this`. A class component extends `React.Component`, uses `this.state`, `this.setState` and lifecycle methods. Functions are shorter, easier to test and compose, and are the modern standard. Classes still work and are not deprecated.

**Q2. Can functional components have state and lifecycle behavior?**

**A.** Yes, since React 16.8. `useState` gives state, and `useEffect` covers mount, update and unmount (`componentDidMount`, `componentDidUpdate`, `componentWillUnmount`) depending on the dependency array and cleanup.

**Q3. Which things still require a class component?**

**A.** Error boundaries (`getDerivedStateFromError` and `componentDidCatch`) have no Hook equivalent as of React 18/19. Everything else can be a function. Class components are also allowed only in Client Components in Next.js.

**Q4. Are classes removed from React?**

**A.** No. React says it has no plans to remove classes, and old code keeps working. The documentation just recommends writing new components as functions.

**Q5. Why do Hooks make logic reuse easier than classes?**

**A.** Custom Hooks extract stateful logic into plain functions (`useOnlineStatus`) that any component can call, without wrapper components. In classes you needed HOCs or render props, which add nesting ("wrapper hell") and make data flow harder to follow.

**Q6. Tricky interview question**

```jsx
import { Component, useState } from 'react';

// Class version
class ClassAlert extends Component {
  render() {
    const show = () => setTimeout(() => alert('Class: ' + this.props.user), 3000);
    return <button onClick={show}>Class alert</button>;
  }
}

// Function version
function FunctionAlert({ user }) {
  const show = () => setTimeout(() => alert('Function: ' + user), 3000);
  return <button onClick={show}>Function alert</button>;
}

export default function App() {
  const [user, setUser] = useState('Asha');
  return (
    <>
      <select value={user} onChange={(e) => setUser(e.target.value)}>
        <option>Asha</option><option>Ravi</option>
      </select>
      <ClassAlert user={user} />
      <FunctionAlert user={user} />
    </>
  );
}
```
Question: Click both buttons with "Asha" selected, then switch to "Ravi" within 3 seconds. What do the alerts say?

**A.** The function button shows **"Function: Asha"** and the class button shows **"Class: Ravi"**. A function component captures the props of the render in which the handler was created (closure), so it remembers the value at click time. A class reads `this.props` when the timeout fires, and `this` is mutable, so it sees the latest props. This is the famous "functional components capture the values" difference. If a function needs the latest value instead, store it in a `useRef`.

## [14. Why Functional Components Won](../01-basics/14-why-functional-components-won.md)

**Q1. Why did the React community move from classes to functions?**

**A.** Hooks made functions as powerful as classes while removing `this`, reducing boilerplate and grouping related logic. Custom Hooks replaced HOCs and render props for reuse. New features (Server Components, the Compiler, concurrent features) are designed for functions.

**Q2. What are the main problems Hooks were created to solve?**

**A.** According to the React team: reusing stateful logic between components, complex components becoming hard to understand because lifecycle methods mix unrelated logic, and classes confusing both people and machines (`this`, binding, poor minification).

**Q3. Do functional components perform better than class components?**

**A.** Not by a large margin. Both re-render when state or parent changes. Functions have slightly less overhead (no instance), and the React Compiler can auto-memoize them. Real performance depends on your rendering patterns (memoization, list size), not on the component style.

**Q4. Is there anything classes can do that functions cannot?**

**A.** Error boundaries (`componentDidCatch`, `getDerivedStateFromError`) only exist in classes as of React 19. Everything else has a Hook equivalent. Use the `react-error-boundary` package so you do not write the class yourself.

**Q5. How would you migrate a class component to a function?**

**A.** Move `this.state` fields to `useState` (or `useReducer`), map `componentDidMount/DidUpdate/WillUnmount` to `useEffect` with the right dependencies and cleanup, replace `this.props` with function params, remove `bind`, and test behavior. Watch for the capture-versus-latest difference when timers or async code read props.

**Q6. Tricky interview question**

```jsx
import { useState } from 'react';

function Counter() {
  const [count, setCount] = useState(0);

  function handleClick() {
    setCount(count + 1);
    setCount(count + 1);
    setCount(count + 1);
  }

  return <button onClick={handleClick}>{count}</button>;
}
```
Question: After one click, what is shown? And how is it different from a class using `this.setState({ count: this.state.count + 1 })` three times?

**A.** It shows **1**. In a function component, `count` is a constant captured by that render, so all three calls set `count` to `0 + 1 = 1`. The three updates are also batched into one re-render. A class has the same result for a different reason: `this.state` is not updated until after the batch, so each call reads `0`. To add 3, use the updater form in both: `setCount((c) => c + 1)` or `this.setState((prev) => ({ count: prev.count + 1 }))`. Interviewers use this to test that you understand snapshots and batching.

## [15. Props — Passing Data to Components](../01-basics/15-props.md)

**Q1. What are props in React?**

**A.** Props are inputs passed from a parent component to a child component — like function arguments. They're bundled as a plain object by React. You can pass any JavaScript value: primitives, objects, arrays, functions, other components. Props are read-only in the child — the child describes what it needs, the parent provides it.

**Q2. Can a child component modify its props?**

**A.** No — props are immutable (read-only) in the child. If a child needs to change a value, it should communicate back to the parent via a callback function prop (`onChange`, `onSelect`). The parent holds the state, updates it on the callback, and re-renders the child with new props. This "lifting state up" pattern keeps data flow predictable.

**Q3. What is the children prop?**

**A.** `children` is a special prop automatically provided by React — it contains whatever you put between a component's opening and closing tags. `<Card>Hello</Card>` → `props.children = "Hello"`. It can be text, elements, components, or an array. You can also explicitly pass: `<Card children={<p>Hello</p>} />`. Use it to build wrapper/container components (modals, cards, layouts).

**Q4. What is prop drilling and when is it a problem?**

**A.** Prop drilling = passing props through intermediate components that don't use them, just to reach a deeply nested component. It's a problem when: chains are 3+ levels deep, intermediate components become cluttered with unrelated props, changes require updating many files. Solution: Context API for app-level data, or composition (pass the consuming component itself down, not just data).

**Q5. What is the difference between props and state?**

**A.** Props = data passed IN from parent (external, read-only). State = data managed BY the component itself (internal, mutable via setState). Props change when parent re-renders with new values. State changes via useState setter. A component's job: use props as "instructions from outside" and state as "memory of what's happened inside." When in doubt: can the parent own this? → props. Does only this component need it? → state.

**Q6. Tricky interview question**

```jsx
function Greeting({ name = 'Guest' }) {
  return <h1>Hello, {name}!</h1>;
}

// What does each render?
<Greeting />                    // (a)
<Greeting name="Aditya" />      // (b)
<Greeting name={null} />        // (c)
<Greeting name={undefined} />   // (d)
```

**A.** - (a) `Hello, Guest!` — no prop → default value `'Guest'` used
- (b) `Hello, Aditya!` — prop value used
- (c) `Hello, !` — `null` is not `undefined`, so default NOT used; `null` renders empty string in JSX
- (d) `Hello, Guest!` — `undefined` triggers default value

Key insight: default props only activate for `undefined`, not `null`.

## [16. Props — Types + Validation](../01-basics/16-props-types-validation.md)

**Q1. What types of values can be passed as props?**

**A.** Any JavaScript value: string, number, boolean, `null`, `undefined`, array, object, function, JSX element, even another component (as `Icon={StarIcon}`). Non-string values need `{}` in JSX.

**Q2. Are props mutable?**

**A.** No. Props are read-only; a component must never change its own props. To change data, the parent passes new props, or the child keeps its own state and calls a callback prop to ask the parent to update.

**Q3. How do you validate props in React?**

**A.** Modern projects use TypeScript for compile-time checks. For plain JavaScript you can use the `prop-types` package (runtime warnings in development), JSDoc with editor type checking, or manual guards. Note that React 19 removed `propTypes` checking from React itself, so the package no longer validates automatically on React 19.

**Q4. What is `props.children`, and what type is it?**

**A.** `children` is the content between a component's opening and closing tags. It can be a single element, a string, an array of nodes, a function (render prop), or `undefined`. In TypeScript it is typed as `ReactNode`.

**Q5. Why does a memoized component still re-render when I pass an object or function prop?**

**A.** Because a new object/function is created on each parent render, and `memo` does a shallow reference comparison. Stabilize it with a module constant, `useMemo`, `useCallback`, or the React Compiler.

**Q6. Tricky interview question**

```jsx
function Child({ user, tags }) {
  console.log('Child render');
  return <p>{user.name} {tags.length}</p>;
}

const MemoChild = React.memo(Child);

function Parent() {
  const [n, setN] = React.useState(0);
  return (
    <>
      <button onClick={() => setN(n + 1)}>{n}</button>
      <MemoChild user={{ name: 'Asha' }} tags={['a', 'b']} />
    </>
  );
}
```
Question: Does `MemoChild` skip rendering when you click the button?

**A.** **No, it re-renders on every click.** `React.memo` compares props with `Object.is` (shallow). Each render of `Parent` creates a NEW object `{ name: 'Asha' }` and a NEW array `['a', 'b']`. They look the same but have different references, so the props are "changed". Fix by moving the constants outside the component, or by wrapping them in `useMemo` (or let the React Compiler do it). This shows that prop types are not only about validation: object/array/function props affect re-render behavior.

## [17. PropTypes Library](../01-basics/17-proptypes-library.md)

**Q1. What is PropTypes and why was it introduced?**

**A.** A library (`prop-types`) for runtime type checking of component props in development. It was introduced because JavaScript has no static types, and teams needed a way to document and verify what props a component accepts.

**Q2. What is the difference between `PropTypes.shape` and `PropTypes.exact`?**

**A.** `shape` checks that the listed keys have the right types and allows extra keys. `exact` also warns about unknown keys, so the object must match the description exactly.

**Q3. What is the difference between `PropTypes.node` and `PropTypes.element`?**

**A.** `element` accepts exactly one React element (`<Icon />`). `node` accepts anything React can render: elements, strings, numbers, arrays of those, and fragments. Use `node` for `children`.

**Q4. PropTypes versus TypeScript: which should you use?**

**A.** TypeScript for new projects. It checks at build time (no runtime cost, catches errors before the browser), understands generics and unions, and gives editor autocomplete. PropTypes check only in development at runtime, and only for components that render. React 19 removed the built-in PropTypes check, so use PropTypes only for legacy JavaScript code.

**Q5. Do PropTypes run in production?**

**A.** No. They are for development; the production build skips them for performance. Never use them as a security or data validation layer.

**Q6. Tricky interview question**

```jsx
import PropTypes from 'prop-types';

function Price({ amount }) {
  return <p>₹{amount.toFixed(2)}</p>;
}

Price.propTypes = {
  amount: PropTypes.number.isRequired,
};

// Usage
<Price amount="99.5" />
```
Question: What happens (React 18, development mode)? Does the PropTypes warning prevent the crash?

**A.** The console shows a warning: *Invalid prop `amount` of type `string` supplied to `Price`, expected `number`*. But PropTypes does **not** stop rendering, so the next line runs `"99.5".toFixed(2)`, which throws `TypeError: amount.toFixed is not a function`, and the component crashes (an error boundary would catch it). PropTypes only reports problems; it does not fix, coerce or block them. In React 19 even the warning is gone, so the app would crash with only the TypeError.

## [18. defaultProps](../01-basics/18-defaultprops.md)

**Q1. What is `defaultProps`?**

**A.** A static property of a component (`Button.defaultProps = { size: 'md' }`) listing fallback values for props that are `undefined`. It was widely used for classes and functions before React 19.

**Q2. What changed in React 19?**

**A.** `defaultProps` was removed for function components (class components still support it). React 18.3 prints deprecation warnings to help you migrate. Use ES6 default parameters instead.

**Q3. Does a default value apply for `null`?**

**A.** No. Both `defaultProps` and default parameters apply only when the value is `undefined`. `null`, `0`, `''` and `false` are kept as given. Use `??` for null-or-undefined fallback.

**Q4. What is the difference between `defaultProps` and default parameters in terms of performance?**

**A.** Both are cheap. The important detail is reference stability: an inline `= []` or `= {}` default creates a new object each render, which can break `memo` and effect dependencies. Use constants outside the component. (`defaultProps` objects were stable by nature.)

**Q5. How do default values relate to optional props in TypeScript?**

**A.** In TypeScript, mark the prop optional (`size?: 'sm' | 'md'`) and assign the default in destructuring (`size = 'md'`). Inside the component TypeScript knows `size` is defined.

**Q6. Tricky interview question**

```jsx
function Counter({ start = 0, step = 1 }) {
  console.log('start =', start, 'step =', step);
  return null;
}

<Counter start={undefined} step={null} />;
<Counter start={0} step="" />;
```
Question: What is logged for each line?

**A.**

```
start = 0 step = null
start = 0 step =
```
In the first call `start` is `undefined`, so the default `0` is used, but `step` is `null`, and `null` is a real value, so no default is applied. In the second call `start` is the explicit `0`, and `step` is an empty string (printed as nothing). Defaults only replace `undefined`. This is a favorite question because many developers expect "falsy means default".

## [19. State — Basics](../01-basics/19-state-basics.md)

**Q1. What is state in React?**

**A.** State is data owned by a component that React remembers between renders. Changing it with the setter schedules a re-render. Unlike a local variable, it survives renders; unlike props, the component itself owns and changes it.

**Q2. Why can't we use a normal variable instead of state?**

**A.** A normal variable is re-created on every render, so it loses its value. Also changing it does not tell React to re-render. State solves both: it is stored by React and its setter triggers a render.

**Q3. Is `setState` synchronous?**

**A.** No. It schedules an update. The new value is visible only on the next render. Since React 18, updates are batched automatically everywhere (event handlers, timeouts, promises), so several setters in one tick cause one render.

**Q4. What happens if you call `setState` with the same value?**

**A.** React compares with `Object.is`. If it is equal, React bails out and does not re-render the children or run effects (it may still call the component function once more). This is why mutating an object and passing it back does not work.

**Q5. Where should state live?**

**A.** In the closest common parent of all components that need it ("lifting state up"). Keep it as small as possible and derive everything else. If many far-away components need it, consider context or a state library.

**Q6. Tricky interview question**

```jsx
import { useState } from 'react';

function App() {
  const [n, setN] = useState(0);                       // starts at 0
  function addThree() {
    setN(n + 1);                                       // n is 0 in this render → sets 1
    setN(n + 1);                                       // still 0 → sets 1
    setN(n + 1);                                       // still 0 → sets 1
  }
  return <button onClick={addThree}>{n}</button>;
}
// What is shown after ONE click?
```

**A.** `1`, not `3`. Inside one render, `n` is a fixed snapshot (0). All three calls say "set state to 1", and React batches them into one re-render. To add three, use the updater form: `setN(p => p + 1)` three times, which queues three functions that run one after the other (0 → 1 → 2 → 3). This is explained further in topic 35.

## [20. useState Hook — Complete Guide](../01-basics/20-usestate.md)

**Q1. What is useState and what does it return?**

**A.** `useState(initialValue)` is a React Hook that adds state to functional components. It returns an array of exactly two items: `[currentValue, setterFunction]`. The current value is the state for this render. The setter function schedules a re-render with the new value. Convention: destructure as `const [name, setName] = useState(...)`.

**Q2. What is the difference between direct update and functional update?**

**A.** Direct: `setCount(count + 1)` — uses `count` from the current closure. Can go stale if called multiple times or in async code. Functional: `setCount(c => c + 1)` — React passes the most current state value to the function. Always safe for multiple calls, async operations, and when new state depends on old state. **Always use functional updates when new state depends on previous state.**

**Q3. Why doesn't React re-render when you mutate an array/object directly?**

**A.** React detects state changes by reference equality (`===`). If you `push()` to an array and call `setState(sameArray)`, the reference hasn't changed — React sees old === new and skips the re-render. Always create new arrays/objects: spread `[...old, newItem]` creates a new reference → React detects the change → re-renders.

**Q4. What is lazy initial state?**

**A.** When the initial value requires expensive computation (reading localStorage, complex calculation), you can pass a function instead of a value: `useState(() => expensiveCompute())`. The function runs only on the first render. If you write `useState(expensiveCompute())`, the function runs on every render (even though the result is ignored after the first) — wasteful.

**Q5. How many state variables should a component have?**

**A.** No fixed rule. Use multiple `useState` for unrelated values (tab, loading, search). Group related values into one object (form fields, pagination: `{page, limit, total}`). Avoid state for things derivable from existing state (total = items.length, filtered = items.filter(...)). Too many state variables can indicate a need to split the component or use `useReducer`.

**Q6. Tricky interview question**

```jsx
function Counter() {
  const [count, setCount] = useState(0);

  const handleClick = () => {
    setCount(count + 1);
    setCount(count + 1);
    setCount(count + 1);
  };

  return <button onClick={handleClick}>Count: {count}</button>;
}
// After ONE click, what is count?
```

**A.** `1` (not 3). All three `setCount(count + 1)` use the same `count` value (the one from this render). React batches them — it's like calling `setCount(0 + 1)` three times. Result: 1.

**Fix for +3:** Use functional updates: `setCount(c => c + 1)` three times → each gets the accumulated value → result: 3.

## [21. State vs Props — Difference](../01-basics/21-state-vs-props.md)

**Q1. What is the difference between state and props?**

**A.** Props are passed from the parent and are read-only for the receiving component. State is owned by the component and changed with its setter. Props make a component configurable; state makes it interactive. Both trigger a re-render when they change.

**Q2. Can a child change its parent's state?**

**A.** Not directly. The parent passes a callback (for example `onChange={setQty}`) as a prop, and the child calls it. React keeps one-way data flow: data down, events up.

**Q3. Why are props read-only?**

**A.** Components should be pure functions of their inputs. If a child mutated props, the parent would not know, the data would drift, and bugs would be hard to trace. The owner of the data is the only one allowed to change it.

**Q4. Is it okay to put a prop into state?**

**A.** Only when you want an editable draft seeded by the prop, and then you must handle changes (reset using `key`). Otherwise it creates a stale copy. Prefer computing from props during render.

**Q5. Does a child re-render when the parent re-renders even if props did not change?**

**A.** Yes, by default. Re-render follows the parent unless the child is wrapped in `React.memo` and the props are shallow-equal. Changing a prop value is one reason for a render, but not the only one.

**Q6. Tricky interview question**

```jsx
import { useState } from 'react';

function Child({ initialName }) {
  const [name] = useState(initialName);              // copy prop into state
  return <p>{name}</p>;
}

function Parent() {
  const [n, setN] = useState('Aman');
  return (
    <>
      <button onClick={() => setN('Riya')}>Change</button>
      <Child initialName={n} />
    </>
  );
}
// What is shown after clicking "Change"?
```

**A.** It still shows `Aman`. `Child` re-renders with `initialName = 'Riya'`, but `useState` ignores its argument after the first render, so `name` stays `Aman`. The fix is to use the prop directly (`<p>{initialName}</p>`) or give the child a changing `key` (`<Child key={n} ... />`) so React creates a new instance with fresh state. The word `initial` in the prop name is a hint that this is the intended "seed only" pattern.

## [22. Rendering — How React Renders](../01-basics/22-rendering-how-react-renders.md)

**Q1. What are the phases of rendering in React?**

**A.** Trigger (mount or state update), render (call components and build the element tree, diff against the previous one), and commit (apply changes to the DOM, run layout effects, then the browser paints and `useEffect` runs). The render phase must be pure; the commit phase is where side effects belong.

**Q2. When does a component re-render?**

**A.** When its own state changes, when its parent re-renders (even with the same props, unless memoized), or when a context it reads changes. A prop change alone is not the reason; the parent render is.

**Q3. Does re-rendering mean the DOM updates?**

**A.** No. React re-calls the component and compares the result with the previous output. Only the differences are written to the DOM. If nothing differs, the DOM is not touched.

**Q4. What is reconciliation?**

**A.** The diffing process that compares the previous and the next element trees. Elements with the same type and key at the same position are updated in place; a different type or key destroys the old subtree and creates a new one. Lists need stable keys for this to work well.

**Q5. What changed in React 18 about rendering?**

**A.** Automatic batching (all updates batched, also in promises and timeouts), concurrent rendering (the render phase can be interrupted by urgent updates, enabled by features like `useTransition`), and `createRoot` as the entry point. In dev with StrictMode the components render twice to catch impure code.

**Q6. Tricky interview question**

```jsx
import { useState } from 'react';

function Expensive() {
  console.log('Expensive');
  return <p>heavy</p>;
}

function Counter({ children }) {
  const [n, setN] = useState(0);
  return <button onClick={() => setN(n + 1)}>{n}{children}</button>;
}

function App() {
  console.log('App');
  return <Counter><Expensive /></Counter>;
}
// Mount once, then click the button 3 times (no StrictMode). What is logged?
```

**A.** Only `App` and `Expensive` on the initial mount; **nothing** during the clicks. The `<Expensive />` element is created inside `App`. When `Counter` re-renders from its own state, `App` does not run, so React receives the exact same element object (`children`) as before. React skips a subtree when the element is identical (same reference) and nothing inside needs updating. This "state down / content as children" pattern avoids re-renders without `memo`.

## [23. Conditional Rendering](../01-basics/23-conditional-rendering.md)

**Q1. Why can't you use if/else directly inside JSX?**

**A.** JSX is compiled to `React.createElement()` calls. Only expressions (things that evaluate to a value) can be passed as arguments. `if/else` is a statement (controls flow, doesn't return a value). You can use ternary `? :` (expression), `&&` (expression), IIFE `(() => { if...; return... })()` (expression), or compute before JSX and use variables.

**Q2. What are the different ways to conditionally render in React?**

**A.** (1) Early return / guard clause — return early for edge cases. (2) Variable assignment — compute what to show in if/else before JSX. (3) Ternary `condition ? A : B` — two options. (4) `&&` short-circuit — show or nothing. (5) Object map `{conditions}[key]` — many options cleanly. (6) Component abstraction — extract complex conditional into its own component.

**Q3. What is the difference between returning `null` and `false` in JSX?**

**A.** Both render nothing. `null`, `false`, `undefined`, `true` are valid children that render nothing. However, `0` renders as the string "0" — this is the common bug with `count && <Badge />`. React renders `false` as nothing, but renders `0` as text because it's a valid number value. Always use explicit boolean checks: `count > 0 &&` not `count &&`.

**Q4. Explain the loading/error/success pattern in React.**

**A.** The standard pattern for async data: (1) State: `{ data: null, loading: true, error: null }`. (2) In useEffect: fetch → on success set `{ data, loading: false }` → on error set `{ error, loading: false }`. (3) Render with guard clauses: `if (loading) return <Spinner />`, `if (error) return <Error />`, then render data. This ensures all three states are handled explicitly.

**Q5. When should you use early returns vs inline ternaries?**

**A.** Early return for: entire-component guards (auth, loading), guard clauses that change what the whole component renders. Inline ternary for: small local UI variations (button text, badge color, one element vs another). Rule of thumb: if the condition affects the whole component's render, early return; if it affects one part of JSX, inline ternary or &&.

**Q6. Tricky interview question**

```jsx
function App() {
  const [showA, setShowA] = useState(true);

  return (
    <div>
      {showA ? <ComponentA /> : <ComponentB />}
      <button onClick={() => setShowA(s => !s)}>Toggle</button>
    </div>
  );
}

function ComponentA() {
  const [count, setCount] = useState(0);
  return <button onClick={() => setCount(c => c + 1)}>A: {count}</button>;
}

function ComponentB() {
  const [count, setCount] = useState(0);
  return <button onClick={() => setCount(c => c + 1)}>B: {count}</button>;
}

// You increment ComponentA to count=3, then toggle.
// When you toggle back to ComponentA, what is its count?
```

**A.** `0`. When you toggle from A to B, React **unmounts** ComponentA and **mounts** ComponentB. When you toggle back, React **remounts** a fresh ComponentA — state resets to 0. React's diffing sees a component type change (A → B → A), so it destroys and recreates the tree each time. State doesn't persist across unmounts.

## [24. List Rendering + key Prop](../01-basics/24-list-rendering-key.md)

**Q1. Why do we need the `key` prop in lists?**

**A.** React uses keys to identify which items in a list changed between renders. Without keys, React can only compare by position — if you remove item at position 0, it thinks ALL items shifted. With keys, React tracks by identity — it knows exactly which element was removed, added, or moved. This enables efficient DOM updates: only changed elements get updated, not the whole list.

**Q2. Why is using array index as key a bad practice?**

**A.** When list items change order (sort), are added/removed from the middle, or are filtered, the index-to-item mapping changes. An item that was at index 0 might now be at index 2 — but React thinks key=0 is still the "same" item and tries to update it, causing bugs especially with local state. Use stable IDs from your data. Only use index if: the list never reorders, never filters, and items don't have local state.

**Q3. Where exactly should the `key` prop go?**

**A.** The `key` goes on the **outermost element returned by the `.map()` callback** — the element directly inside the array. If you're returning a component, key goes on the component: `<Product key={p.id} />`. If returning a Fragment with multiple elements: `<Fragment key={id}>`. If returning plain HTML: `<li key={id}>`. It does NOT go deeper inside — React only looks at the top-level element returned from `.map()`.

**Q4. Can keys be the same in different lists?**

**A.** Yes. Keys only need to be unique among SIBLINGS in the same list. A `key="1"` in one list and a `key="1"` in another list are fine — React tracks them per-parent. They don't need to be globally unique. What matters is uniqueness within `items.map(...)` of the same array.

**Q5. What happens when you use a non-stable key (like `Math.random()` or `Date.now()`)?**

**A.** Every render generates new random keys — React sees all keys as "new" every render, unmounts all items and remounts them fresh. This causes: flickering UI, lost input state, slow rendering (creating DOM from scratch). It completely defeats the purpose of keys. Never use random values as keys. Keys should be stable across renders for the same logical item.

**Q6. Tricky interview question**

```jsx
function App() {
  const [items, setItems] = useState(['A', 'B', 'C']);

  return (
    <ul>
      {items.map((item, index) => (
        <li key={index}>
          <input defaultValue={item} />
        </li>
      ))}
      <button onClick={() => setItems(['X', 'A', 'B', 'C'])}>
        Prepend X
      </button>
    </ul>
  );
}
// User types "ADITYA" in the first input (initially "A").
// They click "Prepend X". What do the inputs show?
```

**A.** Inputs show: `["X", "ADITYA", "B", "C"]` — which is wrong! The user's edit "ADITYA" stays at position 0 (key=0), but now key=0 corresponds to "X". React sees key=0 didn't change, reuses its DOM node (including the typed text "ADITYA") but updates the `defaultValue` prop. The uncontrolled input keeps "ADITYA" because React doesn't control it. Fix: use `item` as key when items are unique strings, or give items unique IDs.

## [25. Why key Prop is Important](../01-basics/25-why-key-prop-is-important.md)

**Q1. Why does React need keys?**

**A.** To identify list items across renders. React uses keys to match old and new elements, so it can reorder, insert and remove the right DOM nodes and keep component state attached to the correct item. Without keys it falls back to position and shows a warning.

**Q2. Why is using the index as key a bad idea?**

**A.** The index is the position, not the identity. When items are inserted, removed or sorted, the same index points to a different item, so state (inputs, focus, checkboxes) and DOM nodes get mixed up, and React does extra work. It is acceptable only for static lists that never change order.

**Q3. Should keys be globally unique?**

**A.** No. They must be unique only among siblings in the same array. Two different lists can use the same keys. Also keys should be stable: the same item must get the same key on every render.

**Q4. Can I use `key` to reset a component?**

**A.** Yes. When the key of a component changes, React unmounts the old instance and mounts a new one with fresh state. It is the recommended way to reset a form or a draft when an "identity" changes (for example, a different user or product id), instead of syncing with `useEffect`.

**Q5. Is `key` available as `props.key`?**

**A.** No. `key` (and `ref` in older versions) is reserved for React. It is not passed down as a prop. If the child needs the value, pass it with another name such as `id`.

**Q6. Tricky interview question**

```jsx
import { useState } from 'react';

function Row({ label }) {
  const [text, setText] = useState('');
  return <li>{label}: <input value={text} onChange={(e) => setText(e.target.value)} /></li>;
}

function App() {
  const [items, setItems] = useState(['A', 'B', 'C']);
  return (
    <>
      <button onClick={() => setItems(items.slice(1))}>Remove first</button>
      <ul>{items.map((label, i) => <Row key={i} label={label} />)}</ul>
    </>
  );
}
// The user types "hello" in the row labelled A, then clicks "Remove first". What does the screen show?
```

**A.** The list shows `B` and `C`, but the input next to `B` contains `hello`. Keys are `0,1,2` and then `0,1`, so React keeps the instances with key 0 and 1 (which hold the typed text of A and B) and just changes their `label` prop, and it destroys the instance with key 2. The state moved by position, not by item. With `key={label}` (or a real id), React would destroy the row for `A` together with its text, and `B`/`C` would keep their own (empty) inputs.

## [26. Event Handling in React](../01-basics/26-event-handling.md)

**Q1. What is a Synthetic Event in React?**

**A.** A Synthetic Event is React's wrapper around the native browser event. It provides a consistent API (`event.target`, `event.preventDefault()`, `event.stopPropagation()`) that works identically across all browsers, normalizing browser differences. Access the underlying native event via `event.nativeEvent`. In React 17+, synthetic events are no longer pooled — you can access them asynchronously.

**Q2. What is event delegation in React?**

**A.** React uses a single event listener at the root element (document or React root) rather than attaching listeners to each DOM node. When an event fires, it bubbles to the root, and React determines which component's handler to call. This is more performant (one listener vs potentially thousands) and automatically handles dynamically added/removed elements.

**Q3. How do you pass arguments to event handlers?**

**A.** Use an arrow function wrapper: `onClick={() => handleClick(id)}`. This creates a new function on each render (performance cost) but is fine for most cases. For `React.memo`'d children, use `useCallback` to create stable references. You can also use data attributes: `data-id={id}` + read `e.target.dataset.id` in one shared handler (event delegation pattern).

**Q4. What is the difference between onClick and onclick?**

**A.** In React JSX, use `onClick` (camelCase) — it's a React prop. `onclick` (lowercase) is the HTML attribute — setting it would be treated as a custom attribute string, not an event handler. React's camelCase convention applies to all events: `onChange`, `onSubmit`, `onMouseEnter`, `onKeyDown`, etc.

**Q5. What is event bubbling and how do you stop it?**

**A.** Event bubbling = when an event fires on an element, it propagates ("bubbles") up through all parent elements. A click on a `<button>` inside a `<div>` triggers both the button's and div's click handlers. Stop it with `event.stopPropagation()`. Use `event.preventDefault()` to stop the default browser action (form submit reloading the page, link navigation) without stopping propagation.

**Q6. Tricky interview question**

```jsx
function App() {
  const [count, setCount] = useState(0);

  return (
    <div onClick={() => setCount(c => c + 1)}>
      <button onClick={(e) => {
        e.stopPropagation();
        setCount(c => c + 10);
      }}>
        +10
      </button>
    </div>
  );
}
// Click the button. What is the count after click?
```

**A.** `10`. The button's `onClick` runs: `e.stopPropagation()` stops the event from bubbling up to the `div`, so the div's `onClick` does NOT run. Only `setCount(c => c + 10)` executes. Without `stopPropagation`, count would be `11` (div gets +1, button gets +10).

## [27. Synthetic Events](../01-basics/27-synthetic-events.md)

**Q1. What is a SyntheticEvent?**

**A.** A wrapper object React creates around the browser's native event. It has the same interface (`target`, `preventDefault`, `stopPropagation`, `key`) but works consistently across browsers. The native event is at `e.nativeEvent`.

**Q2. How does React handle events internally?**

**A.** By event delegation. React registers one listener per event type on the root container, and when an event bubbles up, React figures out which components' handlers should run and calls them with a SyntheticEvent. Fewer listeners mean less memory and no manual cleanup.

**Q3. What was event pooling and is it still there?**

**A.** Before React 17, SyntheticEvent objects were reused (pooled) and their properties were nulled after the handler finished, so you needed `e.persist()` for async access. React 17 removed pooling, so reading `e.target` in `setTimeout` or after `await` works now. `e.persist()` is a no-op kept for compatibility.

**Q4. What is the difference between `e.target` and `e.currentTarget`?**

**A.** `target` is the element that actually triggered the event (the deepest clicked element). `currentTarget` is the element the handler is attached to. With nested elements and bubbling, they can differ.

**Q5. Why does React `onChange` fire on every keystroke while the native `change` fires on blur?**

**A.** React's `onChange` maps to the native `input` event (plus others) for text inputs so that controlled inputs can update with every key. The native `change` event only fires when the input loses focus after a change. It is a deliberate React difference.

**Q6. Tricky interview question**

```jsx
import { useEffect } from 'react';

function App() {
  useEffect(() => {
    const h = () => console.log('native body');
    document.body.addEventListener('click', h);       // native listener on body
    return () => document.body.removeEventListener('click', h);
  }, []);

  return (
    <div onClick={() => console.log('react div')}>
      <button
        onClick={(e) => {
          console.log('react button');
          e.stopPropagation();                        // synthetic stopPropagation
        }}
      >
        Click
      </button>
    </div>
  );
}
// The user clicks the button. What is logged (React 17+)?
```

**A.** Only `react button`. React's single listener is on the root container, which sits **below** `body` in the DOM. When the native click arrives at the root container, React dispatches `react button`, then `e.stopPropagation()` stops both the synthetic propagation (`react div` is skipped) and the native propagation (so it never reaches `body`, and `native body` is not logged). In React 16, listeners were on `document`, so the native listener on `body` would have fired first, and the result was different. This is why the 17 change matters for apps that mix React with other libraries.

## [28. Forms in React](../01-basics/28-forms-in-react.md)

**Q1. How do you handle form submission in React?**

**A.** Attach `onSubmit` to the `<form>`, call `e.preventDefault()` to stop the page reload, validate the data, then send it with `fetch` or a Server Action. Use a `type="submit"` button so that Enter also submits. In React 19 you can pass a function to `action` instead and receive `FormData`.

**Q2. What is the difference between controlled and uncontrolled forms?**

**A.** In a controlled form, React state is the single source of truth (`value` + `onChange`). In an uncontrolled form, the DOM holds the value and you read it via `FormData` or a ref when needed. Controlled is best for live validation and dependent fields; uncontrolled is simpler and cheaper for large forms.

**Q3. How do you handle many inputs without writing many handlers?**

**A.** Give each input a `name`, keep values in one object, and use a single `handleChange` with `[e.target.name]: e.target.value`. For checkboxes use `e.target.checked`. For big forms use libraries like React Hook Form (uncontrolled, fewer re-renders) or Formik.

**Q4. How do you validate forms?**

**A.** Use HTML attributes (`required`, `pattern`) for simple cases, or a pure validate function that returns errors derived from state. Show errors after a field is touched or on submit. Always **validate again on the server**; client validation is only for user experience.

**Q5. What is new about forms in React 19?**

**A.** `<form action={fn}>` accepts functions (including Server Actions), `useActionState` returns state and a wrapped action, `useFormStatus` gives the `pending` flag to child components, and `useOptimistic` helps with instant UI. Uncontrolled fields reset automatically after a successful action. These APIs are React 19 / Next.js 15 (earlier versions use `useFormState`).

**Q6. Tricky interview question**

```jsx
import { useState } from 'react';

function App() {
  const [name, setName] = useState('Aman');
  return <input value={name} />;
}
// What happens when the user tries to type in this input?
```

**A.** Nothing changes on screen: the user cannot edit the text. The input is **controlled** (it has `value`) but there is no `onChange`, so React keeps resetting the DOM value back to the state value `'Aman'` after each key press. In development React logs a warning: "You provided a `value` prop to a form field without an `onChange` handler. This will render a read-only field." Fix: add `onChange`, use `defaultValue`, or add `readOnly` if you really want it fixed.

## [29. Controlled vs Uncontrolled Components](../01-basics/29-controlled-vs-uncontrolled-components.md)

**Q1. What is a controlled component?**

**A.** A form element whose value is supplied by React state through `value` and updated through `onChange`. React is the single source of truth, so you can validate, format and reset the value at any time.

**Q2. What is an uncontrolled component?**

**A.** A form element that keeps its own value in the DOM. You set the initial value with `defaultValue` and read the current value with a ref (`ref.current.value`) or `FormData` when needed. It involves less code and no re-render per keystroke.

**Q3. Which should you prefer?**

**A.** Default to controlled when UI depends on the value (live validation, search, dependent fields). Choose uncontrolled for simple forms, big forms, file inputs and Server Actions. Mixing both in one form is fine, but never for the same input.

**Q4. How do you reset each type?**

**A.** Controlled: set the state to its initial value. Uncontrolled: call `form.reset()` (returns to `defaultValue`), or change the input's `key` to remount it.

**Q5. Is the `<input type="file">` controlled or uncontrolled?**

**A.** Always uncontrolled. Its value is read-only because of browser security rules. You read `e.target.files` in `onChange` or from a ref, and you can keep the `File` in state.

**Q6. Tricky interview question**

```jsx
import { useState } from 'react';

function App() {
  const [text, setText] = useState();                // note: no initial value
  return (
    <input
      value={text}
      onChange={(e) => setText(e.target.value)}
    />
  );
}
// What happens on the first key press?
```

**A.** The input works, but React logs a warning in development: "A component is changing an uncontrolled input to be controlled." On the first render `value` is `undefined`, so React treats the input as **uncontrolled**. After the first key press `text` becomes a string, so the same input is suddenly **controlled**. React does not support switching modes during the life of an input because the DOM and React could disagree. Fix: `useState('')`. Similarly, going controlled → uncontrolled (setting the value to `undefined` or `null`) gives the opposite warning.

## [30. Two-Way Data Binding](../01-basics/30-two-way-data-binding.md)

**Q1. Does React support two-way data binding?**

**A.** Not built-in. React has one-way data flow (parent to child through props). For form inputs you imitate two-way binding with controlled components: `value` pulls the state into the input, and `onChange` pushes the user's changes back to state.

**Q2. Why did React choose one-way flow?**

**A.** It makes data changes predictable and traceable: state is changed only through setters, in known places. Two-way automatic binding makes it hard to know what changed a value and can create update cycles. One-way flow also makes debugging and performance reasoning simpler.

**Q3. What is the difference between React's approach and Angular's `ngModel` or Vue's `v-model`?**

**A.** In Angular/Vue, a directive keeps the model and the input in sync for you. In React you write the handler yourself (or a custom hook), which is more code but gives full control to validate or transform the value. Vue's `v-model` is sugar for `:value` + `@input`; React's pattern is the same idea but explicit.

**Q4. How would you build a reusable binding helper?**

**A.** Create a custom hook such as `useInput(initial)` that returns `{ value, onChange }` and spread it onto inputs, or use a form library. Keep the returned object limited to valid DOM props.

**Q5. How does a child component update parent state in this model?**

**A.** The parent passes a callback prop (`onChange`, `setValue`). The child calls it with the new value. This "data down, events up" pattern is the component-level version of the same two-way loop.

**Q6. Tricky interview question**

```jsx
import { useState } from 'react';

function App() {
  const [text, setText] = useState('');
  return (
    <input
      value={text}
      onChange={(e) => setText(e.target.value.trim())}  // trim on every change
    />
  );
}
// The user tries to type "hello world". What ends up in the input?
```

**A.** `helloworld`. Every time the user types a space at the end, `e.target.value` is `"hello "`, `.trim()` makes it `"hello"`, and React writes `"hello"` back into the input, so the space disappears and the user can never type a space between words (then `w` is appended to `hello`). This shows the power of the explicit handler (it can transform input) and the danger. Trim at **submit** time, not on every keystroke. For masks (phone, card number) transform carefully and keep the caret position in mind.

## [31. React Fragments (<> </>)](../01-basics/31-react-fragments.md)

**Q1. What is a Fragment and why do we need it?**

**A.** A built-in React component that groups children without creating a DOM node. It is needed because components must return a single root, and an extra `div` can break valid HTML (tables, lists) or CSS layouts (flex, grid).

**Q2. What is the difference between `<>` and `<React.Fragment>`?**

**A.** They are the same thing. `<>` is shorthand, but it cannot take any props. `<React.Fragment>` can take a `key` (and only a `key`), so use it when rendering lists of groups. In older toolchains (before Babel 7) the shorthand was not supported.

**Q3. Does a Fragment affect performance?**

**A.** Slightly in a good way: fewer DOM nodes means less memory, faster layout and simpler CSS selectors. The Fragment itself is only a React object that disappears at commit, so it costs almost nothing.

**Q4. Can a Fragment have attributes, refs or events?**

**A.** No. Only `key` is allowed (and in newer React versions, an experimental ref support exists for `Fragment` refs, version-dependent). For `className`, `onClick`, ref and styling, use a real element.

**Q5. Can a component return an array or a string instead of a Fragment?**

**A.** Yes. Since React 16 a component can return an array (with keys), a string, a number, `null` or a portal. A Fragment is just the cleanest way to return multiple JSX elements.

**Q6. Tricky interview question**

```jsx
function Parent() {
  const [flag, setFlag] = React.useState(true);
  return (
    <>
      <button onClick={() => setFlag(!flag)}>Toggle</button>
      {flag ? (
        <>
          <input defaultValue="" />
        </>
      ) : (
        <div>
          <input defaultValue="" />
        </div>
      )}
    </>
  );
}
```
Question: The user types "hello" in the input and clicks Toggle. Is the text kept?

**A.** **No, the input is reset.** React compares element **types** at the same position in the tree. In one branch the position holds a Fragment, in the other a `div`. Different types mean React unmounts the old subtree and mounts a new one, so the input state (and DOM node) is lost. If both branches used the same wrapper type (both `<div>`, or both Fragment) at that position, the input would be preserved. Fragments are invisible in the DOM but still count in React's reconciliation.

## [32. React StrictMode](../01-basics/32-react-strictmode.md)

**Q1. What does StrictMode do?**

**A.** In development it re-renders components an extra time, re-runs effects (setup, cleanup, setup) on mount, double-invokes initializers and reducers, and warns about deprecated APIs. It has no UI and no effect in production.

**Q2. Why does my `useEffect` (or `console.log`) run twice?**

**A.** Because of StrictMode in development. It simulates unmount and remount to check that your cleanup works. If the effect is correct, the double run causes no visible problem. In production it runs once.

**Q3. Does StrictMode affect production performance?**

**A.** No. All extra work is skipped in production builds. In development it makes the app a bit slower because of extra renders.

**Q4. How do you fix a fetch that fires twice in StrictMode?**

**A.** Do not remove StrictMode. Add cleanup: an `AbortController` or an `ignore` flag so the first response is dropped. Better still, use a data library (TanStack Query, SWR) or Server Components, which handle deduplication.

**Q5. Which things does StrictMode warn about?**

**A.** Legacy APIs (`findDOMNode`, string refs, legacy context, `componentWillMount` style lifecycles), impure rendering (visible through double render), missing effect cleanup, and in React 19 also incorrect ref callback cleanup. In React 18.3 there are additional deprecation warnings preparing for 19.

**Q6. Tricky interview question**

```jsx
import { StrictMode, useState, useEffect } from 'react';

let id = 0;

function Item() {
  const [myId] = useState(() => ++id);      // lazy initializer with a side effect
  useEffect(() => { console.log('mounted', myId); }, [myId]);
  return <p>{myId}</p>;
}

// <StrictMode><Item /></StrictMode>
```
Question: In development with StrictMode, what is shown on screen and logged?

**A.** The initializer runs **twice** (StrictMode double-invokes it), but React keeps the result of the first call. So the screen shows `1`, and the log prints `mounted 1` twice (setup, simulated cleanup, setup again). The side effect is hidden but real: the outside counter `id` is now `2`, although only one `Item` exists, so the next `Item` would get `3`, and ids skip numbers. (I ran this with React 19.3 and jsdom and got exactly this.) The lesson: initializers and render must be pure. Generate unique ids with `useId()` or `crypto.randomUUID()`, never by incrementing an outside counter.

## [33. React DevTools](../01-basics/33-react-devtools.md)

**Q1. What can you do with React DevTools?**

**A.** Inspect the component tree, view and edit props, state and hooks, see which component rendered another (owner), highlight re-renders, find the source of a component, and use the Profiler to record commits and measure render time per component, including why each rendered.

**Q2. How do you find out why a component re-rendered?**

**A.** In the Profiler settings enable "Record why each component rendered while profiling", record an interaction, then click the component in the flamegraph. It lists reasons such as "Props changed: onSelect", "Hooks changed", "Parent rendered" or "Context changed".

**Q3. What do the colors in the Profiler flamegraph mean?**

**A.** Bars are colored by render time in that commit: cooler (blue/teal) means fast, warmer (yellow/orange) means slower, and gray means the component did not render in that commit. The width shows how long it and its children took.

**Q4. Can you use DevTools in production?**

**A.** Yes, the extension works with production builds, but names may be minified and the Profiler needs a profiling build (`react-dom/profiling`, or `next build --profile`) to show timings. Production builds show a black icon.

**Q5. Does the DevTools extension work with React Native, Next.js or Safari?**

**A.** It works with Next.js in the browser. For React Native and Safari you use the standalone app (`npx react-devtools`), which connects to the running app over a local WebSocket.

**Q6. Tricky interview question**

```jsx
function Parent() {
  const [count, setCount] = React.useState(0);
  return (
    <>
      <button onClick={() => setCount(count + 1)}>+</button>
      <Child />
    </>
  );
}

const Child = React.memo(function Child() {
  return <p>static</p>;
});
```
Question: In the Profiler, which components appear as rendered when you click `+`, and what does "highlight updates" show on `Child`?

**A.** `Parent` re-renders (its state changed). `Child` is wrapped in `memo` and receives no props, so React skips it: in the Profiler flamegraph it is shown in gray as "Did not render", and "highlight updates" does not flash its border. Without `memo`, `Child` would render and flash too, even though its output never changes, because a parent re-render re-renders all children by default. Note that the `<button>` and `<p>` host elements may flash as DOM updates only if their DOM actually changed.
