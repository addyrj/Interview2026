# Advanced React Q&A

## Interview follow-ups

**Q. What should you use instead of shallow rendering or react-test-renderer for new React tests?**

**A.** Render with Testing Library and assert what the user can observe, such as roles, text and interactions. Use a browser-level test for critical navigation or layout. React deprecates react-test-renderer and recommends Testing Library for modern tests. [React deprecation guidance](https://react.dev/warnings/react-test-renderer)

**Q. How do you format translated messages and dates in a localized React app?**

**A.** Set the locale and messages in IntlProvider. Use FormattedMessage for rendered content and useIntl to format values or produce an input placeholder string. Use formatDate or FormattedDate for dates and specify a time zone where the product requires one. [React Intl API](https://formatjs.github.io/docs/react-intl/api/)

**Q. Where should you place an error boundary, and what will it miss?**

**A.** Wrap routes or independently recoverable features so failure leaves the rest of the UI usable. A boundary handles errors thrown during rendering of descendants. Handle event-handler failures and independent async rejections explicitly. Log the component stack and provide a useful retry or navigation path.

## Important scenario Q&A

**Q. A test checks an internal hook state and breaks after harmless refactoring. What should it verify instead?**

**A.** Assert what users observe through roles, text, actions and resulting screens. Isolate provider fixtures and keep implementation details out of the assertion.

## [136. React 18 — New Features](../07-advanced/136-react-18-new-features.md)

**Q1. What is concurrent rendering?**

**A.** A React 18 capability where rendering can be interrupted, paused and resumed. React can prepare a new UI in the background while keeping the current UI responsive. It is opt-in through `createRoot` and features like `useTransition`; it is not a separate mode you "turn on" everywhere.

**Q2. What is automatic batching?**

**A.** React groups multiple state updates into one re-render, regardless of where they come from (event handlers, timeouts, promises, native events). Before React 18 only updates inside React event handlers were batched. Use `flushSync` to opt out.

**Q3. Difference between `useTransition` and `useDeferredValue`?**

**A.** `useTransition` wraps the **state update** (you control the setter) and gives `isPending`. `useDeferredValue` wraps a **value** (useful when it arrives from props) and returns a lagging copy. Both mark the dependent render as low priority. Neither debounces: they have no fixed delay, and the work still runs.

**Q4. What changed with Suspense in React 18?**

**A.** Suspense works with streaming SSR and selective hydration. The server can send HTML in chunks, and the client can hydrate parts independently, prioritising the part the user interacts with. Suspense for data fetching is supported through frameworks and libraries (`use` in React 19).

**Q5. What breaking changes did React 18 bring?**

**A.** `createRoot` replaces `ReactDOM.render` (`hydrateRoot` replaces `hydrate`), stricter StrictMode in development (mount, unmount, mount again to surface effect bugs), no more automatic `children` in `React.FC` types, and effects flushed synchronously when caused by discrete events like a click.

**Q6. Tricky interview question**

```jsx
import { useState } from 'react';
import { flushSync } from 'react-dom';

function App() {
  const [a, setA] = useState(0);
  const [b, setB] = useState(0);
  console.log('render', a, b);

  function handle() {
    setA(1);                       // queued
    flushSync(() => setB(1));      // forces a synchronous render right now
  }
  return <button onClick={handle}>go</button>;
}
```

**A.** After the initial `render 0 0`, the click logs `render 1 1` once (StrictMode in dev may double the logs). `flushSync` flushes all pending updates synchronously, including the earlier `setA(1)`, so both states are applied in one render. `flushSync` is the escape hatch from automatic batching; use it rarely (for example to read DOM layout immediately after a state change) because it hurts performance.

## [137. React 19 — New Features](../07-advanced/137-react-19-new-features.md)

**Q1. What are Actions in React 19?**

**A.** Async functions run inside a transition. React manages pending state, errors (with Error Boundaries), optimistic updates and form resets for you. You pass them to `<form action>`, `<button formAction>` or call them inside `startTransition`.

**Q2. What does `use` do and how is it different from `useContext`?**

**A.** `use(resource)` reads a promise (suspending until it resolves) or a context. Unlike hooks it can be called conditionally. For context it behaves like `useContext` but without the ordering restriction.

**Q3. How does `useOptimistic` work?**

**A.** It returns a temporary value derived from the real state and a function to change it. While an Action is pending the temporary value is shown. When the action finishes (success or failure) React drops the temporary value and shows the real state, so failures roll back automatically.

**Q4. What changed about `ref`?**

**A.** Function components receive `ref` as a normal prop, so `forwardRef` is no longer needed (it will be deprecated). Ref callbacks can return a cleanup function, which replaces the old pattern of calling the callback with `null`.

**Q5. What other notable changes are in React 19?**

**A.** `<Context>` works as a provider directly (no `.Provider`), document metadata (`<title>`, `<meta>`, `<link>`) renders from any component, stylesheets and scripts get precedence and de-duplication, better hydration error messages, custom elements support, and removed APIs (`propTypes`, `defaultProps` on functions, legacy context, `ReactDOM.render`). Details of some items can vary by minor version: check the official upgrade guide.

**Q6. Tricky interview question**

```jsx
function Demo({ flag }) {
  if (flag) {
    const theme = use(ThemeContext);   // does this throw?
    return <p>{theme}</p>;
  }
  return null;
}
```

**A.** It works. Unlike hooks, `use` may be called inside `if` statements and loops. That is its main difference from `useContext`. The restriction is that it must still be called inside a component or a hook, not in an event handler. Also, `use` with a promise must receive a promise with a stable identity, and `use` cannot be called inside a `try/catch` for suspense (use an Error Boundary instead).

## [138. Server Components (RSC)](../07-advanced/138-server-components-rsc.md)

**Q1. What is the difference between SSR and Server Components?**

**A.** SSR renders components to HTML on the server, but all component code is still sent to the browser and hydrated. RSC components run only on the server and never ship their code or hydrate. Most apps use both: RSC for the tree, SSR to turn the initial result into HTML.

**Q2. What can and can't a Server Component do?**

**A.** It can be async, read databases and files, use secrets, and import heavy libraries without bundle cost. It cannot use state, effects, context consumption, event handlers, or browser-only APIs (`window`, `localStorage`).

**Q3. What does `'use client'` do?**

**A.** It marks the boundary between server and client module graphs. The file and everything it imports become Client Components. They are still pre-rendered to HTML on the server, then hydrated in the browser. It does not mean "client only".

**Q4. What is the RSC Payload?**

**A.** A compact serialized description of the rendered server tree, with placeholders for Client Components and their props. React uses it on the client to update the DOM without a full reload, and it is streamed so Suspense boundaries can fill in later.

**Q5. How do you share data between components without prop drilling or duplicate fetches?**

**A.** In Next.js you can call the same data function in several Server Components. Request deduplication (`fetch` memoisation within a render, or React `cache()` for non-fetch calls) prevents duplicate work. For client interactivity, use context in a Client Component provider, but providers cannot be used from Server Components.

**Q6. Tricky interview question**

```jsx
// ServerPage.jsx (Server Component)
import ClientWidget from './ClientWidget';   // has 'use client'
import ServerStats from './ServerStats';     // Server Component using a DB

export default function Page() {
  return (
    <ClientWidget>
      <ServerStats />                        {/* server component passed as children */}
    </ClientWidget>
  );
}
```

**A.** This is valid and is the recommended pattern. A Client Component cannot **import** a Server Component (the import would turn it into client code), but it can **receive** one as `children` or another prop, because the parent Server Component renders `ServerStats` on the server first and passes the already rendered result into the client slot. `ClientWidget` can add state or toggling around it without ever running the DB code in the browser.

## [139. Client Components vs Server Components](../07-advanced/139-client-vs-server-components.md)

**Q1. What is the difference between Server and Client Components?**

**A.** Server Components render only on the server and add no component JS to the bundle; they can be async and access data sources directly. Client Components are pre-rendered on the server too but are hydrated in the browser, so they support state, effects and events.

**Q2. Does `'use client'` mean the component renders only in the browser?**

**A.** No. Client Components are still pre-rendered to HTML on the server for the first load (SSR), then hydrated. `'use client'` only means that the code is also shipped to and executed in the browser.

**Q3. Can a Client Component render a Server Component?**

**A.** It cannot import one (the import would make it client code), but it can render one received as `children` or another prop, because the server renders it first and passes the result into the slot.

**Q4. What props can cross the server-to-client boundary?**

**A.** Serializable values: strings, numbers, booleans, null/undefined, arrays, plain objects, Date, Map, Set, Promises (React 19 with `use`), JSX elements, and Server Actions. Plain functions, class instances and symbols cannot cross.

**Q5. Why are Server Components good for performance?**

**A.** Their code and dependencies are not in the JS bundle, data is fetched near the source without client-server round trips, and less JavaScript means less parsing and hydration work, which improves metrics like LCP and INP.

**Q6. Tricky interview question**

```jsx
// app/page.jsx (Server Component)
import Child from './Child';
export default function Page() {
  console.log('Page rendered');                        // where does this print?
  return <Child onSave={() => console.log('saved')} />; // passing a function prop
}
// Child.jsx has 'use client' at the top
```

**A.** `'Page rendered'` prints in the **server** terminal, not in the browser console. The code also fails: a plain inline function cannot be passed from a Server Component to a Client Component because props must be serializable, and Next.js throws "Functions cannot be passed directly to Client Components unless you explicitly expose it by marking it with 'use server'". The fix is to define the handler inside the Client Component, or to pass a Server Action (a function marked `'use server'`).

## [140. Streaming SSR](../07-advanced/140-streaming-ssr.md)

**Q1. What is Streaming SSR and why is it useful?**

**A.** The server sends HTML in chunks as parts finish instead of waiting for the full page. It improves TTFB and FCP, so users see useful content sooner, and slow data no longer blocks the whole page.

**Q2. How does React replace the fallback with real content in a streamed response?**

**A.** The server sends the real HTML in a hidden element plus a small inline script. The script moves the HTML into the place of the fallback. No JavaScript bundle is needed for this swap, and hydration happens later.

**Q3. What is selective hydration?**

**A.** With Suspense, React hydrates each boundary independently, and starts with the one the user interacts with. A slow component's code or data no longer blocks the rest of the page from becoming interactive.

**Q4. What is the downside of streaming?**

**A.** HTTP status and headers are sent first, so you cannot change them after streaming starts. Some crawlers/proxies buffer responses, and layout shifts happen if fallbacks differ in size from content. Use skeletons with the same dimensions.

**Q5. How do you enable streaming in Next.js?**

**A.** It is on by default in the App Router. Add `loading.js` for route-level fallback or wrap async components in `<Suspense>`. Pages that are fully static do not stream because they are prebuilt.

**Q6. Tricky interview question**

```jsx
import { Suspense } from 'react';
async function Slow() { await new Promise(r => setTimeout(r, 3000)); return <p>Slow</p>; }
async function Fast() { return <p>Fast</p>; }

export default function Page() {
  return (
    <Suspense fallback={<p>Loading</p>}>
      <Fast />
      <Slow />
    </Suspense>
  );
}
```

**A.** The user sees "Loading" for about 3 seconds, then both "Fast" and "Slow" appear together. A Suspense boundary reveals its content only when ALL suspended children inside it are ready, so `Fast` is held back by `Slow`. To show `Fast` immediately, put each in its own `<Suspense>`.

## [141. React Suspense — Deep Dive](../07-advanced/141-react-suspense-deep-dive.md)

**Q1. What is Suspense and what can trigger it?**

**A.** A component that lets you declare a loading UI for a part of the tree. It is triggered by `React.lazy`, `use(promise)`, async Server Components and Suspense-enabled data libraries. It is not triggered by `useEffect` fetching.

**Q2. How is it different from an `isLoading` flag?**

**A.** With a flag, each component handles its own loading and must check it. With Suspense the component renders as if data exists, and the nearest boundary above decides the fallback, so loading UI is declarative and coordinated.

**Q3. How do you avoid showing the fallback again when data changes?**

**A.** Mark the update with `startTransition` (or `useDeferredValue`). React keeps the old UI visible while the new one prepares and gives you `isPending`.

**Q4. How does Suspense handle errors?**

**A.** It does not. A rejected promise throws during render, and the nearest Error Boundary catches it. Combine both: Error Boundary outside, Suspense inside.

**Q5. What are Suspense waterfalls, and how do you avoid them?**

**A.** When nested components fetch one after another (parent finishes, then the child starts), total time adds up. Start fetches early (in a parent, loader, or on the server), fetch in parallel, and use multiple sibling boundaries.

**Q6. Tricky interview question**

```jsx
function App() {
  const [tab, setTab] = useState('a');
  return (
    <>
      <button onClick={() => setTab('b')}>Go B</button>
      <Suspense fallback={<p>Loading...</p>}>
        {tab === 'a' ? <TabA /> : <TabB />}   {/* TabB suspends */}
      </Suspense>
    </>
  );
}
```

**A.** Clicking "Go B" hides `TabA` and shows "Loading..." because the update is urgent (not a transition) and `TabB` suspends. The old content is hidden, not unmounted forever; its state would be kept if the boundary was already showing it (React hides it with `display: none`-like behavior while preserving state). To keep `TabA` visible until `TabB` is ready, wrap the update: `startTransition(() => setTab('b'))`. React then keeps the old UI and `isPending` is `true`. (Fallbacks already on screen are never replaced by a transition, but new fallbacks are avoided.)

## [142. React Compiler (new)](../07-advanced/142-react-compiler.md)

**Q1. What does the React Compiler do?**

**A.** It is a build-time Babel/SWC plugin that automatically memoizes components and hooks, so you do not need to write `useMemo`, `useCallback` or `React.memo` in most cases.

**Q2. Does it replace `useMemo` and `useCallback` completely?**

**A.** Mostly for performance. They stay valid as escape hatches, for example when you need a stable value for an effect dependency or an expensive calculation you want to control precisely. New code usually does not need them.

**Q3. What are the requirements for code to be compiled?**

**A.** It must follow the Rules of React: pure components and hooks, no mutation of props/state or values during render, hooks called unconditionally at the top level. Code that cannot be proven safe is skipped without breaking the app. `eslint-plugin-react-hooks` reports issues.

**Q4. How is compiler memoization different from `useMemo`?**

**A.** It is automatic, fine-grained (per expression and JSX), and can memoize after early returns or conditionals, which hooks cannot do because of the rules of hooks.

**Q5. Which React versions work, and what about Server Components?**

**A.** React 19 is the target; React 17 and 18 work with `react-compiler-runtime` and a `target` option. It benefits Client Components mainly, because Server Components do not re-render in the browser. Details change between releases, so check current docs.

**Q6. Tricky interview question**

```jsx
let renders = 0;
function Child({ value }) {
  renders++;                                  // side effect during render
  return <p>{value}</p>;
}
function Parent() {
  const [n, setN] = useState(0);
  return (
    <>
      <button onClick={() => setN(n + 1)}>+</button>
      <Child value="fixed" />
    </>
  );
}
```

**A.** Without the compiler, clicking `+` re-renders `Parent` and `Child` each time, so `renders` increases on every click (in Strict Mode dev it doubles). With the compiler, `<Child value="fixed" />` is cached because its inputs never change, so `Child` is not called again and `renders` stays the same. This also shows why side effects during render are dangerous: the compiler (and Strict Mode) may call or skip render at any time, so the counter is not reliable. Do side effects in effects or handlers.

## [143. Compound Components Pattern](../07-advanced/143-compound-components-pattern.md)

**Q1. What are compound components?**

**A.** A set of components that share implicit state and are used together, like `<select>` and `<option>`. The root owns state, the parts consume it through context, and the caller controls layout.

**Q2. How do you implement them?**

**A.** Create a context, make the root hold state and provide it, build parts that consume it with a custom hook that throws outside the root, and optionally attach parts as static properties (`Tabs.Tab`).

**Q3. Context vs `cloneElement`: which is better and why?**

**A.** Context. `cloneElement` only reaches direct children and breaks with fragments or wrappers. Context works at any depth and does not need to inspect children.

**Q4. What are the drawbacks?**

**A.** More code than a simple prop API, implicit coupling (parts only work inside the root), more re-renders if the context value is not memoized, and in Next.js, dot-notation usage from Server Components has limitations.

**Q5. How would you make a compound component controlled and uncontrolled?**

**A.** Accept `value`/`onChange` for controlled mode and `defaultValue` for uncontrolled mode. If `value !== undefined`, use it as the source of truth; otherwise keep internal state and always call `onChange`.

**Q6. Tricky interview question**

```jsx
function Tabs({ children }) {
  const [i, setI] = useState(0);
  return React.Children.map(children, (child, idx) =>
    React.cloneElement(child, { active: idx === i, onSelect: () => setI(idx) })
  );
}

<Tabs>
  <Tab>One</Tab>
  <Fragment>
    <Tab>Two</Tab>
    <Tab>Three</Tab>
  </Fragment>
</Tabs>
```

**A.** `Tabs` sees only TWO children: `<Tab>One</Tab>` and the `<Fragment>`. `React.Children.map` does not flatten fragments, so `cloneElement` adds `active`/`onSelect` props to the Fragment (which ignores them), and "Two" and "Three" never become interactive or active. Same issue arises when a Tab is wrapped in a custom component. This is why context-based compound components are preferred: each `Tab` reads state from context regardless of nesting.

## [144. Controlled Components Pattern](../07-advanced/144-controlled-components-pattern.md)

**Q1. What is a controlled component?**

**A.** A component whose value is controlled by React state through props (`value` and `onChange`). The DOM element always shows what the state says, so React is the single source of truth.

**Q2. Controlled vs uncontrolled: how do you choose?**

**A.** Controlled for live validation, formatting, dependent fields, resetting and syncing. Uncontrolled (`defaultValue` + `ref` or `FormData`) for simple forms, file inputs (always uncontrolled) and large forms where per-keystroke re-render matters.

**Q3. Why does React warn "changing an uncontrolled input to be controlled"?**

**A.** Because `value` changed from `undefined` to a defined value. React decides the mode at the first render, and switching can lose state. Initialize state with `''` or a real default.

**Q4. How do you build a component that supports both modes?**

**A.** Detect `value !== undefined`. If defined, use it and call `onChange`; otherwise keep internal state with `defaultValue` and still call `onChange`. Libraries wrap this in `useControllableState`.

**Q5. Does a controlled input hurt performance?**

**A.** Each keystroke re-renders the owner. For small forms it is negligible. For heavy trees, colocate state in a smaller component, memoize siblings, use `useDeferredValue`, or use an uncontrolled form library.

**Q6. Tricky interview question**

```jsx
function App() {
  const [text, setText] = useState('');
  return (
    <input
      value={text}
      onChange={(e) => {
        if (e.target.value.length <= 3) setText(e.target.value);  // ignore longer values
      }}
    />
  );
}
```

**A.** The user can type at most 3 characters. When they type a 4th, the handler does not update state, React re-renders (or reconciles) with `value` still equal to the old 3-char string, and React restores the DOM input to that value, so the extra character vanishes immediately. This is the main power of controlled components: the state, not the DOM, decides what the input shows. With an uncontrolled input you could not block the character this way (you would need `maxLength`).

## [145. Provider Pattern](../07-advanced/145-provider-pattern.md)

**Q1. What is the Provider pattern?**

**A.** A Provider component owns state/services and exposes them to the subtree through context. Consumers use a custom hook to read it, so no props drilling is needed.

**Q2. When do consumers re-render?**

**A.** When the Provider's `value` changes by `Object.is`. A new object/array/function each render counts as changed, so memoize the value.

**Q3. Why wrap `useContext` in a custom hook?**

**A.** To hide the context object, give a better API, throw a clear error when the Provider is missing, and allow changing the internals later without touching consumers.

**Q4. When is Context not enough?**

**A.** For frequently updating or large state, because all consumers re-render and there are no selectors. Use Zustand, Redux Toolkit or Jotai, or split contexts, or use TanStack Query for server state.

**Q5. How do Providers work with Next.js Server Components?**

**A.** Providers are Client Components. Put `'use client'` in a `providers.jsx`, render it in the root layout, and pass `children` through so server pages inside stay server-rendered.

**Q6. Tricky interview question**

```jsx
const Ctx = createContext(0);
const Child = memo(function Child() {
  console.log('Child render');
  return <p>static</p>;
});
const Consumer = () => <p>{useContext(Ctx)}</p>;

function App() {
  const [n, setN] = useState(0);
  return (
    <Ctx.Provider value={n}>
      <button onClick={() => setN(n + 1)}>+</button>
      <Child />
      <Consumer />
    </Ctx.Provider>
  );
}
```

**A.** On each click, `Consumer` re-renders (it reads the changed context value), while `Child` does NOT print again: it is wrapped in `memo`, has no props and does not use the context. Without `memo`, `Child` would re-render because `App` re-rendered and created a new `<Child />` element. Key point: context updates bypass `memo` for consumers, while non-consumers are protected by `memo` (or by being passed through `children`).

## [146. Container + Presentational Pattern](../07-advanced/146-container-presentational-pattern.md)

**Q1. What is the Container/Presentational pattern?**

**A.** Separating components that handle data and behavior (containers) from components that only render UI based on props (presentational). It improves reuse, testing and clarity.

**Q2. How has it changed with hooks?**

**A.** A custom hook can hold the logic, so you do not need a separate container component. The component calls the hook and renders markup. The separation of concerns remains, only the mechanism changed.

**Q3. How does it map to Server Components?**

**A.** A Server Component fetches data and passes it to presentational components as props. It is a container that never ships to the browser.

**Q4. What are the benefits?**

**A.** Easier testing (view with plain props), reuse of views with different data, Storybook and design iteration without backend, and clearer responsibilities for team members.

**Q5. What are its downsides?**

**A.** More files and indirection, and prop drilling when layers increase. Over-splitting small components adds noise, so apply it where logic and UI are both substantial.

**Q6. Tricky interview question**

```jsx
const View = memo(function View({ items, onSelect }) {
  console.log('View render');
  return <ul>{items.map(i => <li key={i} onClick={() => onSelect(i)}>{i}</li>)}</ul>;
});

function Container() {
  const [count, setCount] = useState(0);
  const items = ['a', 'b'];                         // created every render
  const onSelect = (i) => console.log(i);           // created every render
  return <><button onClick={() => setCount(count + 1)}>{count}</button><View items={items} onSelect={onSelect} /></>;
}
```

**A.** `View render` prints on every click even though `View` is wrapped in `memo`. `memo` compares props with `Object.is`, and `items` (new array) and `onSelect` (new function) are new references each render, so the comparison fails. Fix by moving `items` outside the component (or `useMemo`) and wrapping `onSelect` in `useCallback`, or rely on the React Compiler to do it automatically.

## [147. Adapter Pattern in React](../07-advanced/147-adapter-pattern-in-react.md)

**Q1. What is the Adapter pattern in React?**

**A.** A function or wrapper that converts one interface to another: backend data to a UI-friendly view model, or a third-party library's API to your own component props. It isolates changes.

**Q2. Where should the adapter live?**

**A.** At the boundary, as close to the data source as possible: the fetch function, server loader, RTK Query `transformResponse`, or TanStack Query `select`. Components then never see raw data.

**Q3. How is it different from the Facade and Decorator patterns?**

**A.** Adapter changes the shape of an interface to match what the client expects. Facade simplifies a complex subsystem behind a simpler interface. Decorator adds behaviour while keeping the same interface (a React HOC is closer to this).

**Q4. How do you test an adapter?**

**A.** Because it is a pure function, write unit tests with sample raw objects, including edge cases such as missing fields, nulls and unexpected types. No React rendering is needed.

**Q5. Can adapters hurt performance?**

**A.** The mapping cost is usually negligible. The real risk is creating new object identities in render, which breaks memoisation. Adapt once (data layer or `useMemo`), and for huge lists adapt on the server or in a worker.

**Q6. Tricky interview question**

```jsx
const Card = React.memo(function Card({ restaurant }) {
  console.log('Card render');
  return <p>{restaurant.name}</p>;
});

function Page({ raw }) {
  const [q, setQ] = useState('');
  const restaurant = { id: raw.rest_id, name: raw.rest_nm };   // adapter inline
  return (
    <>
      <input value={q} onChange={(e) => setQ(e.target.value)} />
      <Card restaurant={restaurant} />
    </>
  );
}
```

**A.** `Card render` logs on every keystroke even though `Card` is wrapped in `React.memo`. Each render of `Page` builds a new `restaurant` object, and `memo` compares props with `Object.is`, so the prop looks changed. Fix: `useMemo(() => ({...}), [raw])` or adapt outside the component (in the fetch layer), so the object identity stays the same until `raw` changes.

## [148. Atomic Design in React](../07-advanced/148-atomic-design-in-react.md)

**Q1. What are the five levels of Atomic Design?**

**A.** Atoms, molecules, organisms, templates, pages. Atoms are basic elements, molecules combine atoms for one function, organisms are full sections, templates define layout without real data, and pages are templates with real content.

**Q2. How does it relate to React components?**

**A.** React components compose naturally, so each level is a component that renders lower levels. It is a naming and folder convention, not a library.

**Q3. Where should state and data fetching live?**

**A.** Atoms and molecules should be presentational (props in, UI out) except for small local UI state. Organisms and pages own data fetching, global state and side effects. In Next.js, fetch in Server Components at page or organism level.

**Q4. What are the drawbacks?**

**A.** Debates about categories, many small files, and the risk of premature abstraction. Some teams use feature-based folders (`features/cart/...`) with a shared atomic `ui/` folder instead.

**Q5. How does it help with design systems and Storybook?**

**A.** Atoms and molecules map directly to design tokens and stories in Storybook, so design and code share vocabulary. Visual regression tests per atom catch style changes early.

**Q6. Tricky interview question**

```jsx
function SearchField({ onSearch }) {
  const [text, setText] = useState('');
  return <input value={text} onChange={(e) => { setText(e.target.value); onSearch(e.target.value); }} />;
}
function Page() {
  const [q, setQ] = useState('');
  console.log('Page render');
  return <><SearchField onSearch={setQ} /><HugeGrid query={q} /></>;
}
```

**A.** `Page render` (and `HugeGrid`) re-run on every keystroke because the molecule lifts state up with `onSearch` on each change. Atomic Design suggests keeping state as low as possible: keep `text` inside the molecule and call `onSearch` only on submit or after a debounce (or wrap `HugeGrid` in `React.memo` and deferred value). The structure is fine; the data flow decides performance.

## [149. Micro Frontends Basics](../07-advanced/149-micro-frontends-basics.md)

**Q1. What are micro frontends and why use them?**

**A.** An architecture where a frontend is composed of independently developed and deployed parts, owned by separate teams. They help scale organisations: faster builds per team, independent releases, technology freedom, and failure isolation.

**Q2. What are the main integration approaches?**

**A.** Build-time (npm packages: simple, but coupled releases), server-side composition (SSI, edge includes), runtime in the browser (Module Federation, import maps, iframes, Web Components), and framework-specific (Next.js Multi-Zones, single-spa).

**Q3. How do micro frontends communicate?**

**A.** Prefer loose coupling: URL/query params, props passed by the shell, browser CustomEvents, or a very small shared store/event bus. Avoid shared mutable global state. Define and version the contract.

**Q4. What are the downsides?**

**A.** Operational complexity, duplicate dependencies, inconsistent UX, harder end-to-end testing and debugging, and more network requests. For small teams a monolith or monorepo is often better.

**Q5. How do you keep UI and performance consistent?**

**A.** Share a design system (tokens and components as a versioned package), share heavy libraries as singletons, lazy load remotes, set performance budgets per team, and monitor Core Web Vitals for the whole page.

**Q6. Tricky interview question**

```jsx
// Host and remote each bundle their OWN copy of React (not shared).
// The remote component uses useState and is rendered by the host with the host's React.
const Remote = lazy(() => import('cart/CartApp'));
function Host() { return <Suspense fallback="..."><Remote /></Suspense>; }
```

**A.** It usually fails with an "Invalid hook call" error or `Cannot read properties of null (reading 'useState')`. Hooks rely on an internal dispatcher set by the React copy that renders the tree. If the remote's `useState` comes from a second React copy, that copy's dispatcher is not set, so hooks break. The fix is to mark `react` and `react-dom` as **singleton shared** dependencies with compatible versions so one copy is used.

## [150. Module Federation Basics](../07-advanced/150-module-federation-basics.md)

**Q1. What problem does Module Federation solve?**

**A.** It lets separately built and deployed apps share code at runtime, so a team can ship a change without the consumer rebuilding. It enables micro frontends and shared libraries without npm publishing or iframes.

**Q2. Explain host, remote and shared.**

**A.** The host is the app that consumes modules. A remote is an app that exposes modules via `remoteEntry.js`. Shared dependencies (React, router, design system) are negotiated at runtime so only one compatible copy is loaded.

**Q3. Why do you need a bootstrap file?**

**A.** Shared modules are resolved asynchronously. If the entry file imports React synchronously, the shared scope is not ready ("eager consumption" error). A dynamic `import('./bootstrap')` creates an async boundary so federation initialises first.

**Q4. What are the risks?**

**A.** Runtime failures if a remote is down or incompatible, version mismatch of shared libs, no type safety across apps by default (use generated types), harder testing, and waterfalls from loading `remoteEntry.js` before chunks.

**Q5. How is it different from iframes or npm packages?**

**A.** Compared to npm packages, updates arrive at runtime with no host rebuild. Compared to iframes, remotes share the same DOM, styles, router and React tree, so integration is deeper, though isolation is weaker.

**Q6. Tricky interview question**

```js
// host webpack config
shared: { react: { singleton: true, requiredVersion: '^18.0.0' } }
// remote webpack config
shared: { react: { singleton: true, requiredVersion: '^19.0.0' } }
```

**A.** The versions are incompatible, so only one can win. With `singleton: true`, Module Federation loads a single copy (normally the highest version that satisfies registered ranges, otherwise the first loaded) and prints a warning (or an error if `strictVersion: true`). The other app then runs on a React version it did not declare, which may break (for example, React 19 APIs missing under 18). The fix is to align versions across teams, upgrade together, or avoid sharing React across a major version boundary by loading the remote in its own root.

## [151. Storybook for Components](../07-advanced/151-storybook-for-components.md)

**Q1. What is Storybook and why use it?**

**A.** A tool to develop, document and test UI components in isolation. It speeds up development (no need to reach a state in the real app), documents the design system, helps designers and QA review, and enables visual and interaction testing.

**Q2. What is a story and what is CSF3?**

**A.** A story is one rendered state of a component, defined by args. CSF3 (Component Story Format 3) is the file format: a default export `meta` (title, component) and named exports that are plain objects (`args`, `render`, `play`). It replaced older function-based stories.

**Q3. What are args, controls and decorators?**

**A.** Args are the props given to a story. Controls are auto-generated UI inputs that edit args live. Decorators are wrappers around stories, used for providers (theme, Redux, router) or layout.

**Q4. How do you test with Storybook?**

**A.** Three ways. Interaction tests with `play` functions (using `userEvent` and `expect`), run in the browser or in CI with the test runner. Accessibility checks with the a11y addon (uses axe). Visual regression with tools such as Chromatic that compare screenshots per story. Stories can also be reused in Jest/Vitest tests with `composeStories`.

**Q5. How do you handle API calls or Next.js features in stories?**

**A.** Prefer presentational components that take data through props. For network calls, mock with MSW (`msw-storybook-addon`). For Next.js, use the Next.js framework package, which mocks `next/image`, `next/link` and `next/navigation`. Async Server Components cannot be rendered in Storybook; test their client parts instead.

**Q6. Tricky interview question**

```jsx
// Counter.stories.jsx
import { useState } from 'react';
import { Counter } from './Counter';        // Counter({ value, onChange }) is a CONTROLLED component

export const Broken = {
  args: { value: 0, onChange: () => {} },   // value is fixed at 0, onChange does nothing
};

export const Working = {
  render: (args) => {
    const [value, setValue] = useState(0);   // hook inside render function
    return <Counter {...args} value={value} onChange={setValue} />;
  },
};
```
What happens when you click "+" in each story?

**A.** In `Broken`, the UI does not change: `Counter` is controlled, so it only shows the `value` prop, which is always `0`. The click calls `onChange`, but nothing updates the value. Changing the `value` control in the Controls panel is the only way to move it. In `Working`, a `render` function owns real state, so clicking updates the value and the component re-renders (only `Counter` and its children re-render, since state lives in the story wrapper). Storybook allows hooks inside `render` because it treats it as a component; a lint rule may warn, in which case name the function (`render: function Render(args) {...}`) or wrap in a small component.

## [152. Testing in React (Jest + RTL)](../07-advanced/152-testing-in-react-jest-rtl.md)

**Q1. What is the difference between Jest and React Testing Library?**

**A.** Jest is the test runner and assertion library: it finds tests, runs them, mocks modules and reports results. RTL is a set of utilities to render React components and query/interact with the DOM like a user. They are separate; RTL can also run on Vitest.

**Q2. Why does RTL discourage testing implementation details?**

**A.** Tests tied to internal state or class names break on harmless refactors and give false failures, but they can also pass while the real UI is broken. Testing behaviour (text, roles, events) gives tests that survive refactors and match user experience.

**Q3. Explain `getBy`, `queryBy` and `findBy`.**

**A.** `getBy*` returns the element or throws if missing (use when it must exist). `queryBy*` returns `null` if missing (use to assert absence). `findBy*` returns a Promise that waits up to a timeout for the element (use for async UI). The `All` versions return arrays.

**Q4. `fireEvent` vs `userEvent`?**

**A.** `fireEvent` dispatches one low-level DOM event. `userEvent` simulates a full interaction: for typing it fires keydown, keypress, input and keyup, and it respects disabled elements and focus. Prefer `userEvent` (v14: call `userEvent.setup()` and `await` actions).

**Q5. How do you test a component that calls an API?**

**A.** Either mock the module (`jest.mock`) or intercept the network with MSW, then render, await the result with `findBy`, and assert both success and failure states. Disable retries for libraries like TanStack Query in tests so failures appear immediately.

**Q6. Tricky interview question**

```jsx
test('toggle', async () => {
  const user = userEvent.setup();
  render(<Toggle />);                                   // <button>{on ? 'ON' : 'OFF'}</button>
  user.click(screen.getByRole('button'));               // NOTE: no await
  expect(screen.getByRole('button')).toHaveTextContent('ON');
});
```
Will this test pass?

**A.** It is flaky and normally fails. `user.click` returns a Promise. Without `await`, the assertion runs before the click and the React update are finished, so the button still says `OFF`. The fix is `await user.click(...)`. User Event v14 is async by design (it simulates pointer events step by step), and RTL wraps these in `act` so state updates are flushed before the `await` resolves. Related trap: `fireEvent.click` is synchronous and works without `await`, but it dispatches a single event, not a full user interaction.

## [153. Unit Testing Components](../07-advanced/153-unit-testing-components.md)

**Q1. What should a good component unit test cover?**

**A.** Rendering for given props, each conditional branch (loading, error, empty, success), user interactions and the callbacks they trigger, form validation, and accessibility basics (roles and labels). It should not cover internal state or private functions.

**Q2. What should you mock in a component test and what should you not?**

**A.** Mock boundaries you do not own or that are slow or non-deterministic: network calls, router, timers, `localStorage`, date/time, and third-party widgets. Do not mock your own simple child components or React itself, because that hides integration bugs.

**Q3. How do you test that a callback prop was called?**

**A.** Pass `jest.fn()` as the prop, perform the user action, then use `toHaveBeenCalledTimes` and `toHaveBeenCalledWith`. Check the call count as well as the arguments.

**Q4. How do you unit test a custom hook?**

**A.** Use `renderHook` from RTL. Read the latest value from `result.current`, wrap state-changing calls in `act`, and pass a `wrapper` when the hook needs context providers. If a hook is only used by one component, testing the component is often enough.

**Q5. What is the difference between a unit test and an integration test for components?**

**A.** A unit test focuses on one component with its dependencies mocked. An integration test renders several components together (a page with a list, filters and a cart) and checks that they work together, mocking only the network. Both use the same tools.

**Q6. Tricky interview question**

```jsx
function Price({ value }) {
  return <p>{value.toFixed(2)}</p>;                      // crashes if value is undefined
}

test('shows price', () => {
  render(<Price />);                                     // forgot the prop
  expect(screen.getByText('0.00')).toBeInTheDocument();
});
```
What happens, and what does it tell you?

**A.** The test fails with `TypeError: Cannot read properties of undefined (reading 'toFixed')`, thrown while rendering, and React also logs an error to the console. The test is revealing a real bug: the component does not handle a missing prop. You can fix the component (`value = 0` default), or intentionally test the failure with `expect(() => render(<Price />)).toThrow()` (and silence the expected `console.error` with a spy). The lesson: unit tests are cheap ways to cover missing, empty and `null` props that never appear in happy-path manual testing.

## [154. Integration Testing](../07-advanced/154-integration-testing.md)

**Q1. What is the difference between unit, integration and E2E tests?**

**A.** Unit tests check one piece in isolation, integration tests check several pieces together with only external systems faked, and E2E tests drive the real app in a real browser against real (or staging) services. Cost and flakiness rise from unit to E2E, speed falls.

**Q2. What should be real and what should be fake in an integration test?**

**A.** Real: components, hooks, store, router, validation, query cache. Fake: HTTP (via MSW), time, randomness, browser APIs that jsdom lacks (e.g. `IntersectionObserver`, `matchMedia`).

**Q3. Why use MSW instead of mocking `fetch` or axios?**

**A.** MSW intercepts at the network level, so your real fetch/axios/React Query code runs unchanged. Tests stay valid if you swap the HTTP library, and the same handlers can be reused in Storybook and the browser during development.

**Q4. How do you keep integration tests fast and non-flaky?**

**A.** Fresh store and cache per test, `retry: false`, no fixed sleeps (use `findBy`), fake timers for debounce, `onUnhandledRequest: 'error'` to catch unexpected calls, and keep the count small by testing important flows only.

**Q5. How do you integration test routing?**

**A.** Wrap the UI in `MemoryRouter` (React Router) with `initialEntries`, click links, and assert the new content. For Next.js App Router, mock `next/navigation` for client tests, and use Playwright for true navigation tests.

**Q6. Tricky interview question**

```jsx
test('shows items', async () => {
  renderWithProviders(<Menu />);                        // Menu uses useQuery with default retry
  server.use(http.get('/api/menu', () => new HttpResponse(null, { status: 500 })));
  expect(await screen.findByRole('alert')).toBeInTheDocument();
});
```
This test takes about 7 seconds and sometimes times out. Why?

**A.** TanStack Query retries failed queries 3 times by default, with exponential backoff (1s, 2s, 4s), so the error state only appears after about 7 seconds, longer than `findBy`'s default 1 second timeout. Create the test `QueryClient` with `retry: false`. A second subtle bug: the handler is added after `render`, so the first request may already have used the default handler. Register `server.use(...)` before rendering. Always build the test environment so failures show immediately.

## [155. Mocking API in Tests](../07-advanced/155-mocking-api-in-tests.md)

**Q1. Why mock APIs in tests?**

**A.** To make tests fast, deterministic and independent of the network or server state, to easily simulate errors, empty data and delays, and to avoid side effects like real payments or emails.

**Q2. Compare `jest.mock`, `jest.spyOn(fetch)` and MSW.**

**A.** `jest.mock` replaces your own module; it is quick but bypasses your fetch code. Spying on `fetch` fakes the global function; you must hand-craft Response-like objects. MSW intercepts real requests at the network level, so all your client code runs; it needs a little setup but gives the most realistic and reusable mocks. For integration tests, prefer MSW.

**Q3. How do you test loading, success and error states?**

**A.** Render and immediately assert the loading UI, then `await findBy...` for success. For errors, override the handler with `server.use(...)` to return a 500, or make the mock reject, and assert the error message. Disable retries in React Query so the error appears quickly.

**Q4. How do you verify what request your app sent?**

**A.** In MSW, read `request.url`, `request.json()` or headers inside the handler and store them, then assert. With `jest.fn`/`fetch` spies use `toHaveBeenCalledWith`. Assert the request only when the contract matters (for example POST bodies).

**Q5. What is the risk of mocks and how do you reduce it?**

**A.** Mocks can drift from the real API, so tests pass but production fails. Reduce this with shared types or schemas, contract tests (such as Pact), recorded real responses, and a few E2E tests against a staging backend.

**Q6. Tricky interview question**

```jsx
jest.spyOn(global, 'fetch').mockResolvedValue({ json: async () => [{ id: 1, name: 'Moto G' }] });

render(<ProductSearch query="phone" />);        // component checks r.ok before r.json()
expect(await screen.findByText('Moto G')).toBeInTheDocument();
```
Does this pass?

**A.** No. The fake response has no `ok` property, so `r.ok` is `undefined` (falsy). The component takes the error branch and renders "Something went wrong", so `findByText('Moto G')` times out. This is the danger of hand-made fake responses: they must mimic the properties the code reads (`ok`, `status`, `json()`). MSW avoids this because it returns real `Response` objects, so `ok`, `headers` and `status` behave as in production.

## [156. Accessibility in React (a11y)](../07-advanced/156-accessibility-in-react-a11y.md)

**Q1. What is the first rule of ARIA?**

**A.** Do not use ARIA if a native HTML element already provides the semantics. A `<button>` beats `<div role="button" tabIndex={0}>` plus key handlers. ARIA only changes what assistive tech is told; it adds no behaviour (no keyboard support, no focus).

**Q2. How do you make a custom component such as a dropdown or tabs accessible?**

**A.** Use the right role and state attributes (`role="tablist"`, `aria-selected`, `aria-expanded`, `aria-controls`), support the expected keyboard patterns from the WAI-ARIA Authoring Practices (arrows, Home/End, Esc), manage focus, and test with a screen reader. Often it is easier to use an accessible headless library such as Radix UI, React Aria or Headless UI.

**Q3. How do you manage focus in a single-page app?**

**A.** When content changes without a page load, move focus deliberately: into a modal on open and back to the trigger on close, to the new page heading (or `main`) after route change, and to the first invalid field after a failed submit. Use `ref.current.focus()` in an effect, and `tabIndex={-1}` to make non-interactive elements focusable by script.

**Q4. How do you test accessibility in React?**

**A.** Combine layers: `eslint-plugin-jsx-a11y` for static checks, `jest-axe` or Storybook's a11y addon for automated axe rules, RTL queries by role/label (if `getByRole` finds it, it is exposed properly), Lighthouse or axe DevTools in the browser, and manual checks with keyboard and a screen reader (NVDA, VoiceOver). Automated tools catch only a portion of problems (commonly cited around 30-40%).

**Q5. What are the WCAG levels and the colour contrast rule?**

**A.** WCAG has conformance levels A, AA and AAA, and most laws and companies target AA. For AA, normal text needs a contrast ratio of at least 4.5:1 with its background (3:1 for large text and UI components). Never use colour alone to convey meaning; add text or icons.

**Q6. Tricky interview question**

```jsx
function Toast({ message }) {
  return message ? <div role="alert">{message}</div> : null;   // rendered only when message exists
}
```
A screen-reader user sometimes does NOT hear the toast. Why, and what is the fix?

**A.** Live regions are announced when their **content changes inside a container that already exists** in the accessibility tree. Here the whole element is added together with its text, and some screen reader and browser combinations skip it (`role="alert"` is the most reliable of the live roles, but behaviour is inconsistent when the node is inserted fresh). The robust pattern is to render an always-present container (`<div role="status" aria-live="polite">`) and only change its text. Also, auto-dismissing toasts that disappear in 3 seconds can be too fast to read, so give users control over timing (WCAG 2.2.1 Timing Adjustable).

## [157. Internationalization (i18n)](../07-advanced/157-internationalization-i18n.md)

**Q1. What is the difference between i18n and l10n?**

**A.** i18n (internationalization) is preparing the app to support many locales: externalized strings, locale-aware formatting, flexible layouts. l10n (localization) is adapting it to a specific locale: translating text, currency, images and cultural details. You do i18n once and l10n per language.

**Q2. How do you handle plurals and gender in translations?**

**A.** Use ICU MessageFormat (react-intl, next-intl) or i18next plural suffixes (`_one`, `_other`, `_few`...). Languages have different plural categories (CLDR rules), so you provide the forms each language needs and pass a `count`. Never use `count === 1 ? ... : ...`.

**Q3. How would you add i18n to a Next.js App Router app?**

**A.** Create an `app/[locale]` segment, middleware to detect and redirect the locale, message files per language, and a library such as `next-intl`. Use server-side translation functions in Server Components, a `NextIntlClientProvider` for Client Components, set `<html lang dir>`, generate static params per locale, and add `hreflang` alternates for SEO.

**Q4. How do you format numbers, dates and currency?**

**A.** With the built-in `Intl` APIs (`Intl.NumberFormat`, `Intl.DateTimeFormat`, `Intl.RelativeTimeFormat`, `Intl.PluralRules`) or the library wrappers. They know local rules, such as lakh grouping for `en-IN`. Store dates in UTC or ISO format and format only for display, with the user's time zone.

**Q5. What layout problems appear with translations and how do you handle them?**

**A.** Text length varies (German and Hindi can be 30% longer than English), so avoid fixed widths. RTL languages need `dir="rtl"` and CSS logical properties (`margin-inline-start` instead of `margin-left`). Fonts must support the script (for example Noto Sans Devanagari). Test with pseudo-localization (long fake text) to catch breakage early.

**Q6. Tricky interview question**

```jsx
const { t } = useTranslation();
// en: "welcome": "Welcome, {{name}}"   | name = "<img src=x onerror=alert(1)>"
return <h1>{t('welcome', { name })}</h1>;
```
With `interpolation: { escapeValue: false }`, is this an XSS risk?

**A.** No, in this form it is safe. `t()` returns a plain string, and React escapes strings when rendering them as text children, so the `<img>` is shown as visible text, not executed. That is why `escapeValue: false` is recommended with React (otherwise values get double-escaped, showing `&lt;`). It becomes dangerous only if you pass the result to `dangerouslySetInnerHTML` or use the `<Trans>` component with unescaped user HTML. If you need HTML in translations, use `<Trans>` with allowed tags only, and never inject raw user data there.

## [158. React + TypeScript Complete](../07-advanced/158-react-typescript-complete.md)

**Q1. `interface` or `type` for props?**

**A.** Both work. `interface` supports declaration merging and `extends`; `type` supports unions, intersections and mapped types. Pick one convention per team. Use `type` for unions such as actions or variants, and `interface` or `type` for plain object props.

**Q2. How do you type `children`?**

**A.** `React.ReactNode` for anything renderable, `React.ReactElement` for a single element, or a function type for render props. Do not rely on `React.FC` to provide it.

**Q3. How do you type events and handlers?**

**A.** Use `React.ChangeEvent<HTMLInputElement>`, `React.FormEvent<HTMLFormElement>`, `React.MouseEvent<HTMLButtonElement>`, and for inline handlers let TypeScript infer from the JSX attribute. For handler props use `(e: React.ChangeEvent<HTMLInputElement>) => void`.

**Q4. How do you make a component accept all native props of an element?**

**A.** `type Props = React.ComponentProps<'button'> & { variant?: 'primary' | 'ghost' }`. In React 19 `ref` is part of `ComponentProps`; in React 18 use `ComponentPropsWithoutRef` plus `forwardRef`.

**Q5. What is a discriminated union and why use it in reducers?**

**A.** A union of object types sharing a literal field (`type`). Checking that field narrows the type, so each `case` knows its payload. Adding a never-check in `default` makes the compiler warn when a new action is not handled.

**Q6. Tricky interview question**

```tsx
const [count, setCount] = useState(0);
const ref = useRef<number>();          // what is ref.current's type?
const ref2 = useRef<number>(0);
const ref3 = useRef<HTMLDivElement>(null);
ref3.current = document.createElement('div');   // is this allowed?
```

**A.** With `@types/react` 18, `useRef<number>()` gives `MutableRefObject<number | undefined>`, while `useRef<number>(0)` gives a mutable `{ current: number }`. `useRef<HTMLDivElement>(null)` returns a read-only `RefObject` in `@types/react` 18, so assigning to `.current` is an error (it is meant to be managed by React). In `@types/react` 19, `useRef` requires an argument and refs are mutable, so details differ by version: check your installed types. The key idea is the different overloads: DOM refs (`null` initial) are controlled by React, value refs (non-null initial) are your own mutable box.

## [159. Generics in React TypeScript](../07-advanced/159-generics-in-react-typescript.md)

**Q1. What are generics and why use them in React?**

**A.** Type parameters that let one component or hook work with many data types while remaining type-safe. They are used for tables, selects, lists, data hooks, and API helpers, avoiding both `any` and duplicated components.

**Q2. What does `T extends { id: string }` mean?**

**A.** A constraint: T can be any type that has at least an `id: string`. Inside the component you can safely read `item.id`, and callers with incompatible types get a compile error.

**Q3. How does TypeScript infer T in `<List items={dishes} />`?**

**A.** It looks at the prop where T appears (`items: T[]`) and uses the argument's type. If T appears only in callbacks or there are conflicting candidates, inference may fail, so pass it explicitly: `<List<Dish> ... />`.

**Q4. What does `keyof T` do and how is it used?**

**A.** It produces a union of the property names of T. Used for column keys, sort keys and `pick` helpers: `key: keyof T` guarantees the key exists, and `T[K]` gives the matching value type.

**Q5. Do generics affect runtime?**

**A.** No. They are erased by the compiler, so there is no runtime or bundle cost. They also do not validate real data; combine them with runtime validation at API boundaries.

**Q6. Tricky interview question**

```tsx
function pick<T, K extends keyof T>(obj: T, key: K): T[K] {
  return obj[key];
}
const dish = { name: 'Dosa', price: 90 };
const a = pick(dish, 'price');
const b = pick(dish, 'rating');
```

**A.** `a` has type `number` because `K` is inferred as the literal `'price'` and `T['price']` is `number`. The call for `b` is a compile error: `'rating'` is not assignable to `'name' | 'price'` (that is `keyof typeof dish`). The constraint `K extends keyof T` links the second argument to the first, which is the main trick behind type-safe column and field APIs. At runtime the types vanish, so without TypeScript `b` would simply be `undefined`.

## [160. React + WebSockets](../07-advanced/160-react-websockets.md)

**Q1. WebSocket vs HTTP polling vs Server-Sent Events?**

**A.** Polling repeatedly asks the server (simple, wasteful, delayed). SSE is a one-way server-to-client stream over HTTP (auto-reconnect built in, great for notifications). WebSocket is full-duplex and best for chat, games and collaborative apps.

**Q2. Where do you create the WebSocket in React and why?**

**A.** Inside `useEffect` (or a custom hook), because it is a side effect and must not run on every render or on the server. Store it in a `ref`, and close it in the cleanup function.

**Q3. How do you handle reconnection?**

**A.** On `onclose` (when not intentionally closed) schedule a reconnect with exponential backoff and jitter, cap attempts or delay, restore subscriptions after reconnecting, and show connection status in the UI. Heartbeat (ping/pong) detects silently dead connections.

**Q4. How do you handle very frequent messages?**

**A.** Do not call `setState` for every message. Buffer messages in a ref and flush at an interval or on `requestAnimationFrame`, keep only the latest or last N items, memoise rows, and consider virtualisation for large lists.

**Q5. How do you secure a WebSocket connection?**

**A.** Use `wss://`, authenticate during connect (a short-lived token in the first message or a secure cookie; browser WebSocket cannot set custom headers), validate the `Origin` on the server, authorise every message, and rate-limit. Avoid long-lived tokens in the URL since they can appear in logs.

**Q6. Tricky interview question**

```jsx
function Feed() {
  const [count, setCount] = useState(0);
  useEffect(() => {
    const socket = new WebSocket('wss://example.com/feed');
    socket.onmessage = () => setCount(count + 1);
    return () => socket.close();
  }, []);
  return <p>{count}</p>;
}
```

**A.** After many messages `count` never goes beyond 1. The effect runs once (empty deps), so the `onmessage` closure captured `count = 0`. Every message calls `setCount(0 + 1)`. The fix is `setCount((c) => c + 1)`. In development with Strict Mode, effects run twice (mount, cleanup, mount), so a missing cleanup would also open two sockets and double-count messages; the cleanup `socket.close()` prevents that.

## [161. React + Canvas](../07-advanced/161-react-canvas.md)

**Q1. Canvas vs SVG in React?**

**A.** SVG elements are DOM nodes, declarative, accessible and styleable, but slow with thousands of nodes. Canvas is pixel-based, imperative and fast for large or frequently changing scenes, but has no built-in element hit-testing or accessibility. Use SVG for up to a few hundred interactive shapes (charts, icons) and Canvas for heavy scenes.

**Q2. Why is `useEffect` (or a ref) needed to draw on a canvas?**

**A.** The canvas DOM node exists only after React commits. The `ref` gives access to it, and the effect runs after commit, so `getContext` works. Drawing in the render function would be a side effect and would also fail on the server.

**Q3. How do you animate without re-rendering 60 times per second?**

**A.** Use `requestAnimationFrame` in an effect, keep simulation data in refs, draw directly to the context, and cancel in cleanup. Use state only for rare UI changes (buttons, scores).

**Q4. How do you make canvas sharp on retina screens?**

**A.** Set `canvas.width/height` to CSS size multiplied by `devicePixelRatio`, set CSS size to the logical size, and call `ctx.scale(dpr, dpr)` or `setTransform`.

**Q5. How do you handle accessibility and events on canvas?**

**A.** Provide `role="img"` with `aria-label` (or fallback content inside the tag), offer a text/table alternative for data charts, make controls real buttons, and do your own hit-testing from pointer coordinates. Libraries like Konva or PixiJS provide event handling per shape.

**Q6. Tricky interview question**

```jsx
function Box({ color }) {
  const ref = useRef(null);
  useEffect(() => {
    const ctx = ref.current.getContext('2d');
    ctx.fillStyle = color;
    ctx.fillRect(0, 0, 50, 50);
  });                                         // no dependency array
  return <canvas ref={ref} width={50} height={50} />;
}
```

**A.** It works but redraws after every render (no dependency array). If the parent re-renders for unrelated reasons, the same pixels are redrawn, which wastes time on bigger scenes. Also, changing `width` or `height` attributes **clears** the canvas, so a re-render that changes size erases the drawing and needs a redraw. Best practice: `[color]` as dependencies, and redraw whenever the size changes. React will not reset canvas pixels by itself when only other props change, because it does not touch pixels.

## [162. React + D3.js Basics](../07-advanced/162-react-d3-basics.md)

**Q1. How do you combine D3 and React?**

**A.** The recommended way is "D3 for math, React for DOM": use d3-scale, d3-shape and d3-array to compute positions and path strings, then render SVG elements with JSX. For imperative behaviours (zoom, brush, drag) attach D3 to a ref in `useEffect` and push the results into React state.

**Q2. What are scales in D3?**

**A.** Functions that map a domain (data values) to a range (pixels or colours), such as `scaleLinear`, `scaleTime`, `scaleBand` and `scaleOrdinal`. They also provide `ticks()` for axes and `invert()` for converting pixels back to data.

**Q3. What does `d3.line()` return?**

**A.** A generator function. You configure accessors (`.x()`, `.y()`) and call it with an array of data, and it returns an SVG path string (`d` attribute). `area()` and `arc()` work the same way.

**Q4. When would you choose a library such as Recharts, Visx or Nivo over raw D3?**

**A.** For standard charts and faster delivery, use Recharts or Nivo. Visx gives D3 primitives as React components for custom visualisations. Raw D3 gives the most control but needs the most code.

**Q5. How do you make the chart responsive and performant?**

**A.** Measure the container with `ResizeObserver` (or `useMeasure`), derive scales from the measured width, `useMemo` heavy computations, limit elements (aggregate/downsample), and switch to Canvas for tens of thousands of marks.

**Q6. Tricky interview question**

```jsx
function Chart({ data }) {
  const [hover, setHover] = useState(null);
  const x = scaleLinear().domain([0, 10]).range([0, 300]);
  const path = line().x((d) => x(d.t)).y((d) => d.v)(data);   // 50,000 points
  return <svg onMouseMove={(e) => setHover(e.clientX)}><path d={path} />{/* ... */}</svg>;
}
```

**A.** Every mouse move updates `hover`, which re-renders `Chart` and recomputes the 50,000-point path string, so hovering becomes janky. The path does not depend on `hover`, so wrap it in `useMemo(..., [data])`, or split the static line into a `React.memo` child and keep only the tooltip in the part that re-renders. With very large data, also downsample (for example, largest-triangle-three-buckets) or draw on Canvas.

## [163. React Native Basics](../07-advanced/163-react-native-basics.md)

**Q1. What is React Native and how is it different from a WebView hybrid app?**

**A.** React Native renders real native UI widgets driven by JavaScript, so scrolling, gestures and look match the platform. A WebView app (Cordova, Ionic) is an HTML page inside a native shell, which is usually slower and less native-feeling.

**Q2. What is Hermes?**

**A.** Hermes is a JavaScript engine built for React Native. It precompiles JavaScript to bytecode, which improves startup time and lowers memory use. It is the default engine in recent RN versions.

**Q3. What is the old bridge and what replaced it?**

**A.** The old architecture sent asynchronous, serialized JSON messages between JS and native, which could become a bottleneck. The New Architecture uses JSI (direct synchronous access from JS to native objects), Fabric (new renderer) and TurboModules (lazy native modules).

**Q4. What is the difference between Expo and bare React Native?**

**A.** Expo is a toolchain and set of libraries that makes starting, building and updating RN apps easy (managed builds, OTA updates, many ready modules). Bare React Native gives full control over native projects. Today Expo supports custom native code too, and the React Native docs recommend starting with a framework like Expo.

**Q5. How does styling work in React Native?**

**A.** Styles are JavaScript objects (usually from `StyleSheet.create`), laid out with Flexbox where the default direction is `column`. There is no CSS cascade, no class names and no inheritance except for some text styles inside nested `<Text>`.

**Q6. Tricky interview question**

```jsx
import { View, Text } from 'react-native';

export default function App() {
  const count = 0;
  return (
    <View>
      {count && <Text>You have items</Text>}
    </View>
  );
}
```

**A.** On web React this renders a harmless `0` in the DOM. In React Native it **crashes** with "Text strings must be rendered within a `<Text>` component", because `count && ...` evaluates to the number `0`, and React Native tries to render the raw `0` directly inside `<View>`. This behaviour is well known on older RN versions (version-dependent: newer releases may differ, but do not depend on it). Fix: `{count > 0 && <Text>...</Text>}` or a ternary `count ? <Text>..</Text> : null`.

## [164. React Native vs React Web](../07-advanced/164-react-native-vs-react-web.md)

**Q1. What do React Web and React Native share?**

**A.** The React core: components, JSX, props, state, hooks, context, reconciliation (the diffing algorithm), and most state or data libraries (Redux Toolkit, Zustand, TanStack Query). They differ in renderer and primitives.

**Q2. How does layout differ?**

**A.** On web you use CSS (block, inline, grid, flex, with `row` default). In RN you use Flexbox only, with `column` default, unitless numbers (density-independent pixels) and no CSS cascade.

**Q3. How does navigation differ?**

**A.** Web navigation is URL-based (browser history, `<a>`, react-router, Next.js routes). RN has no URL bar: navigation is a stack of screens managed by React Navigation or Expo Router, although both can support deep links.

**Q4. How do updates and releases differ?**

**A.** Web deploys instantly to all users. Native apps go through App Store and Play Store review. Expo EAS Update or CodePush-style OTA updates can ship JS-only changes, but changes in native code need a store release.

**Q5. Can I share UI code between Next.js and React Native?**

**A.** Possible with `react-native-web` or Solito style setups, but most teams share hooks, types, validation and API clients, and keep platform UI separate. Full UI sharing trades some web-specific features (SEO semantics, CSS flexibility) for reuse.

**Q6. Tricky interview question**

```jsx
// Does this React Native component work?
import { View, Text } from 'react-native';
export default function App() {
  return (
    <View style={{ width: 100, height: 100, backgroundColor: 'red' }}>
      <Text style={{ fontSize: 20 }}>Hello</Text>
      <View style={{ flex: 1, backgroundColor: 'blue' }} />
    </View>
  );
}
```

**A.** Yes. The outer `View` is 100 by 100. It uses Flexbox with the default `flexDirection: 'column'` (web default is `row`). The `Text` takes its natural height (about 20 to 24 points) and the inner blue `View` with `flex: 1` fills the remaining height. The key interview point: in RN every view is already a flex container, and the default direction is column, unlike web CSS where `div` is block layout and `display: flex` defaults to row.

## [165. PWA with React](../07-advanced/165-pwa-with-react.md)

**Q1. What makes a web app a PWA?**

**A.** HTTPS, a web app manifest (name, icons, start_url, display) and a service worker. With these, browsers can offer installation. Offline support and push notifications come from the service worker and extra APIs.

**Q2. What is a service worker?**

**A.** A JavaScript file that runs in a background thread, separate from the page, with no DOM access. It sits between the page and the network, so it can intercept fetches, cache responses, handle push events and background sync.

**Q3. Name common caching strategies.**

**A.** Cache-first (static assets), network-first (fresh data with offline fallback), stale-while-revalidate (show cache immediately, update in the background), network-only and cache-only. Choose per resource type.

**Q4. What are PWA limits compared with native apps?**

**A.** Less access to device features (varies by browser and OS), weaker push support on iOS than Android (version-dependent: it improved in recent iOS versions), storage can be evicted by the browser, and there is less store discoverability.

**Q5. How do you add PWA features to a Next.js app?**

**A.** Add `app/manifest.js`, icons, and a service worker in `public/` (hand-written or through Serwist/next-pwa), register it from a Client Component, and design cache strategies so server-rendered pages do not become stale.

**Q6. Tricky interview question**

```jsx
// sw.js version 1 is live. You deploy version 2 (CACHE = 'shell-v2') and a user refreshes the page once.
// Which version does the page run?
self.addEventListener('install', e => { e.waitUntil(caches.open('shell-v2')); });
```

**A.** The user still sees **version 1**. The new worker installs but goes into the **waiting** state, because the old worker still controls the open tab. It activates only after all tabs of the site are closed, or when the new worker calls `self.skipWaiting()` (and the page may then call `clients.claim()` or reload). A simple refresh does not replace the worker, because the refreshed page is still controlled by the old worker during the navigation. This is why PWAs show an "update available" banner, as in our `useSWUpdate` hook.
