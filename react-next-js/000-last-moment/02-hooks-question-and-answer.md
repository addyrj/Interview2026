# React Hooks Q&A

## Start here for a five-year interview

**Q. When does useEffect cleanup run?**

**A.** React runs the old cleanup before restarting an effect after a dependency change and runs the final cleanup on unmount. An empty dependency array means no dependency-driven re-runs. Development Strict Mode can add a setup, cleanup and setup cycle. [React useEffect](https://react.dev/reference/react/useEffect)

**Q. How do you access fresh UI state in a subscription without reconnecting every time it changes?**

**A.** Keep the dependency list tied to what defines the connection. In React 19.2 an Effect Event can access the latest state for non-reactive logic called by the effect. Keep values that change the connection in the dependency list. [React 19.2](https://react.dev/blog/2025/10/01/react-19-2)

**Q. How do you debug stale results from a search effect?**

**A.** Reproduce two requests completing out of order. Abort obsolete work where supported and guard state writes against outdated results. Use controlled delays to verify that only the latest result appears.

## Interview follow-ups

**Q. When should you use useSyncExternalStore?**

**A.** Use it to subscribe to an external mutable source such as a browser API or a custom store. Supply subscribe and getSnapshot, and provide a matching server snapshot when rendering on the server. Return a cached snapshot when the source hasn't changed. Ordinary component state can stay in useState. [React reference](https://react.dev/reference/react/useSyncExternalStore)

**Q. When should you use useInsertionEffect?**

**A.** It is mainly for CSS-in-JS library authors who need to insert styles before layout effects read layout. Application code normally uses stylesheets, classes, useEffect for synchronization or useLayoutEffect for necessary measurements. [React reference](https://react.dev/reference/react/useInsertionEffect)

**Q. What is useDebugValue useful for?**

**A.** It gives a custom hook an optional label in React DevTools, such as Online or Offline. It helps inspect shared library hooks and has no effect on the UI. [React reference](https://react.dev/reference/react/useDebugValue)

## Important scenario Q&A

**Q. A network subscription duplicates events after navigation. What evidence proves cleanup is correct?**

**A.** Count subscriptions and unsubscriptions per mount and device change. Test remount and development Strict Mode and verify only the intended listener remains active.

## [34. What are Hooks + Rules of Hooks](../02-hooks/34-what-are-hooks.md)

**Q1. What are React Hooks and why were they introduced?**

**A.** Hooks are functions starting with `use` that let functional components access React features (state, lifecycle, context, refs). They were introduced in React 16.8 to solve three problems: (1) Stateful logic between components was hard to share (needed HOCs or render props). (2) Complex class components with confusing `this` and split lifecycle logic. (3) Classes didn't minify well and confused both humans and compilers.

**Q2. What are the Rules of Hooks?**

**A.** Two rules: (1) Only call hooks at the TOP LEVEL — never inside loops, conditions, or nested functions. This ensures hooks are called in the same order every render (React tracks them by position). (2) Only call hooks from React functions — functional components or custom hooks (not regular JS functions, class methods, or event handlers).

**Q3. Why can't you call hooks conditionally?**

**A.** React identifies each hook by its call order (position) in the component. If you skip a hook call based on a condition, the positions of all subsequent hooks shift. React then mismatches stored values to the wrong hooks — you get state from the wrong hook, causing subtle, hard-to-debug bugs. The ESLint `exhaustive-deps` rule and `react-hooks/rules-of-hooks` catch this.

**Q4. What is a custom hook and when should you create one?**

**A.** A custom hook is a function starting with `use` that calls other hooks to extract and reuse stateful logic. Create one when the same stateful behavior appears in multiple components (data fetching, subscriptions, form state, window size). Custom hooks don't share state — each component gets its own isolated state from the hook.

**Q5. What built-in hooks does React provide?**

**A.** Basic: `useState`, `useEffect`, `useContext`. Additional: `useReducer`, `useCallback`, `useMemo`, `useRef`, `useImperativeHandle`, `useLayoutEffect`, `useDebugValue`. React 18: `useId`, `useTransition`, `useDeferredValue`, `useSyncExternalStore`, `useInsertionEffect`. React 19: `useActionState`, `useOptimistic`, `use`.

**Q6. Tricky interview question**

```jsx
function useData(id) {
  const [data, setData] = useState(null);

  if (!id) {
    return null; // early return in custom hook — is this okay?
  }

  useEffect(() => {
    fetchData(id).then(setData);
  }, [id]);

  return data;
}
```

**A.** This violates Rules of Hooks. The `useEffect` is called conditionally (only when `id` is truthy). On first render `id` might be undefined (useState = hook[0]), then on re-render with `id` it tries to call useEffect as hook[1] — but previous render didn't have it. React will throw: "Rendered more hooks than previous render." Fix: move early return AFTER all hook calls.

## [35. useState — Deep Dive](../02-hooks/35-usestate-deep-dive.md)

**Q1. Why is state update asynchronous (or "not immediate")?**

**A.** React batches updates and applies them at the next render. `setState` only schedules work, and the `state` variable in the current render is a constant snapshot. To use the new value, read it in the next render, an effect, or compute it before setting.

**Q2. When should you use the updater form `setState(prev => ...)`?**

**A.** Whenever the new value depends on the previous one, especially for repeated updates in one event, timers, async callbacks, and effects with empty dependencies. It always receives the latest queued value, so it avoids stale closures.

**Q3. What is lazy initialization?**

**A.** `useState(() => expensive())` makes React call the function only on the first render. `useState(expensive())` calls it on every render (the result is ignored after the first), which wastes time for work like parsing localStorage or building a big array.

**Q4. Does `setState` merge objects like class `setState`?**

**A.** No. `useState` replaces the value. For objects, spread the old one: `setUser(prev => ({ ...prev, city }))`. Alternatively split unrelated fields into separate `useState` calls, or use `useReducer` for complex shapes.

**Q5. When does React skip a re-render after `setState`?**

**A.** When the new value is identical to the current one by `Object.is`. React may still call the component once more before bailing out, but it will not render children or run effects. Mutating and re-setting the same object always hits this bail-out, which is why mutation fails.

**Q6. Tricky interview question**

```jsx
function App() {
  const [count, setCount] = useState(0);

  function handleClick() {
    setCount(count + 1);
    setCount(count + 1);
    setCount((c) => c + 1);
    setCount(count + 5);
    setCount((c) => c + 1);
  }

  console.log('render', count);
  return <button onClick={handleClick}>{count}</button>;
}
```
Question: What is `count` after one click, and how many renders happen for that click?

**A.** `count` becomes **6**, with **one** extra render. React processes the queue in order: start `0`. `setCount(1)` → 1. `setCount(1)` → 1. `c => c + 1` → 2. `setCount(5)` replaces the value with 5. `c => c + 1` → 6. Plain values replace the state; updater functions receive the result of the queue so far. All five calls are batched, so React renders once and logs `render 6`.

## [36. useEffect — Complete Guide](../02-hooks/36-useeffect.md)

**Q1. What are side effects in React?**

**A.** Side effects are operations that interact with the outside world or have effects beyond returning JSX: API calls, subscriptions, timers, DOM manipulation, localStorage, logging. These can't go in the render function (would run on every render). `useEffect` is React's way to safely run side effects after render.

**Q2. Explain the three forms of useEffect dependencies.**

**A.** (1) No deps array: runs after EVERY render — dangerous, usually causes infinite loops. (2) Empty array `[]`: runs ONCE after mount — for initial data fetch, subscriptions. (3) `[dep1, dep2]`: runs when any dep changes — for conditional effects. React compares deps with `Object.is()` — objects/arrays always "change" unless you use primitives or `useMemo`.

**Q3. What is the cleanup function and when does it run?**

**A.** The function returned from `useEffect` is the cleanup function. It runs: (1) Before the effect runs again on next render (when deps change). (2) When the component unmounts. Use it for: clearing timers (`clearInterval/clearTimeout`), removing event listeners (`removeEventListener`), aborting fetch calls (`controller.abort()`), closing subscriptions/WebSockets. Without cleanup → memory leaks and bugs.

**Q4. How do you avoid race conditions in useEffect data fetching?**

**A.** Use `AbortController`: create one in effect, pass its `signal` to `fetch`, abort it in cleanup. When the dep changes quickly, the old fetch gets aborted before it can `setState` with stale data. Another pattern: `ignore` flag — `let ignore = false; fetch().then(d => { if (!ignore) setData(d); }); return () => { ignore = true; }`.

**Q5. What is the difference between useEffect and useLayoutEffect?**

**A.** `useEffect` runs **after** the browser paints — non-blocking, good for data fetching, subscriptions. `useLayoutEffect` runs **before** the browser paints — synchronous, blocks paint. Use `useLayoutEffect` only when you need to read/modify DOM before paint (measuring elements, preventing flicker). In SSR (Next.js), `useLayoutEffect` throws a warning — use `useEffect` unless you specifically need pre-paint execution.

**Q6. Tricky interview question**

```jsx
function Timer() {
  const [count, setCount] = useState(0);

  useEffect(() => {
    const interval = setInterval(() => {
      setCount(count + 1); // What happens here?
    }, 1000);

    return () => clearInterval(interval);
  }, []); // empty deps

  return <div>{count}</div>;
}
// What does this component show after 5 seconds?
```

**A.** Shows `1` forever (not 5). The effect runs once (empty deps), capturing `count = 0` in its closure. Every second: `setCount(0 + 1)` = always 1. **Fix:** Use functional update: `setCount(c => c + 1)` — doesn't need `count` in closure, always gets latest.

## [37. useEffect Dependency Array](../02-hooks/37-useeffect-dependency-array.md)

**Q1. What does the dependency array do?**

**A.** It tells React which reactive values the effect uses. After each render React compares them to the previous ones with `Object.is`, and runs the effect (after the cleanup of the previous one) only if something changed.

**Q2. What is the difference between no array, `[]`, and `[a]`?**

**A.** No array: after every render. `[]`: once after mount (and cleanup once on unmount). `[a]`: after mount and whenever `a` changes.

**Q3. Why is an object or function in the deps risky?**

**A.** They get a new identity on every render, so `Object.is` says "changed" each time and the effect re-runs. Use primitives, move them inside the effect, or stabilize with `useMemo`/`useCallback`.

**Q4. Should I ever disable `react-hooks/exhaustive-deps`?**

**A.** Almost never. The rule reflects real stale-closure bugs. Prefer restructuring: functional state updates, moving a function inside the effect, `useRef` for latest values, or the newer `useEffectEvent` (React 19.2, check your version).

**Q5. Does the effect run on the first render if the deps are `[x]`?**

**A.** Yes. Every effect runs after the first mount regardless of its array. Dependencies only control later re-runs. In React 18+ development StrictMode, effects also run twice on mount to surface missing cleanups.

**Q6. Tricky interview question**

```jsx
import { useState, useEffect } from 'react';

function App() {
  const [user, setUser] = useState({ name: 'A' });     // state is an object

  useEffect(() => {
    console.log('effect ran');
  }, [user]);                                          // depends on the object

  return (
    <button onClick={() => setUser({ name: 'A' })}>    // same content, NEW object
      Click
    </button>
  );
}
```

**A.** "effect ran" prints once on mount, and **prints again on every click**, even though `{ name: 'A' }` looks identical. React compares with `Object.is`, which checks reference identity for objects. Each click creates a new object, so the dependency changed. If the code were `setUser(user)` (same reference), the component would bail out of re-render and the effect would not run. Fix: depend on `user.name` (a primitive) instead.

## [38. useEffect Cleanup Function](../02-hooks/38-useeffect-cleanup-function.md)

**Q1. When does the cleanup function run?**

**A.** Before the effect runs again because a dependency changed, and once when the component unmounts. With `[]` there are no dependency-driven re-runs. Development Strict Mode can run an extra setup and cleanup cycle.

**Q2. Which values does cleanup see, new or old?**

**A.** The old ones, from the render that created that effect. It is a closure, so it correctly releases exactly what that run set up.

**Q3. Why does StrictMode run my effect twice in development?**

**A.** In development, Strict Mode can run an extra setup, cleanup and setup cycle to check that cleanup reverses setup. Duplicate listeners suggest a cleanup problem. An extra request can occur even with cleanup, so cancel obsolete requests or guard their results.

**Q4. How do you prevent a race condition in data fetching in an effect?**

**A.** Use `AbortController` and abort in cleanup, or a boolean `ignore` flag set to `true` in cleanup. In production apps a library like TanStack Query handles this for you.

**Q5. Does every effect need a cleanup?**

**A.** No. Only effects that start something ongoing (timers, listeners, subscriptions, connections, requests). A plain `document.title = ...` needs none.

**Q6. Tricky interview question**

```jsx
import { useState, useEffect } from 'react';

function App() {
  const [n, setN] = useState(0);

  useEffect(() => {
    console.log('effect', n);
    return () => console.log('cleanup', n);
  }, [n]);

  return <button onClick={() => setN(n + 1)}>+</button>;
}
```

**A.** After mount: `effect 0`. After first click: `cleanup 0` then `effect 1`. After second click: `cleanup 1` then `effect 2`. The cleanup logs the **old** value because it is a closure created in the render where `n` was that value. Cleanup runs after the new render has been committed, but it still sees its own render's variables. In development with StrictMode, mount logs `effect 0`, `cleanup 0`, `effect 0`.

## [39. useEffect vs componentDidMount](../02-hooks/39-useeffect-vs-componentdidmount.md)

**Q1. How do you map class lifecycle methods to `useEffect`?**

**A.** `componentDidMount` is an effect with `[]`; `componentDidUpdate` is an effect with dependencies (it also runs on mount); `componentWillUnmount` is the returned cleanup function.

**Q2. Is `useEffect` the same as `componentDidMount`?**

**A.** No. `useEffect` runs after the browser paints (asynchronously), while `componentDidMount` runs synchronously after the DOM commit, before paint. For layout measuring, `useLayoutEffect` is the closer match. Also, `useEffect` is designed for synchronization, not lifecycle events.

**Q3. Why was the hooks model introduced?**

**A.** To group related code (setup and cleanup together), split unrelated code into separate effects, avoid `this` binding confusion, and allow logic reuse via custom hooks instead of HOCs and render props.

**Q4. How can an effect run only on updates and not on mount?**

**A.** There is no built-in option. Use a ref flag (`isFirst.current`) to skip the first run. Note that StrictMode double-run in development can make this tricky, so prefer designing the effect so it is safe to run on mount.

**Q5. Does `componentDidMount` run on the server in SSR?**

**A.** No, neither `componentDidMount` nor `useEffect` runs during server rendering. They run only in the browser after hydration. That is why browser-only code is safe inside them.

**Q6. Tricky interview question**

```jsx
function Counter() {
  const [count, setCount] = useState(0);

  useEffect(() => {
    const id = setInterval(() => {
      console.log(count);
    }, 1000);
    return () => clearInterval(id);
  }, []);

  return <button onClick={() => setCount(count + 1)}>{count}</button>;
}
```

**A.** It logs `0` every second forever, even after you click the button. The effect ran once with `[]`, so its closure captured `count = 0` from the first render. In a class, `console.log(this.state.count)` inside `setInterval` would print the latest value, because `this.state` is mutable. In hooks, either add `count` to the dependencies (interval restarts each time), or read from a ref.

## [40. useRef — Complete Guide](../02-hooks/40-useref.md)

**Q1. What is useRef and what are its two main uses?**

**A.** `useRef(initialValue)` returns `{ current: initialValue }` — a mutable container that persists for the component's lifetime. Use 1: DOM reference — `<div ref={myRef} />` makes `myRef.current` point to the DOM node. Use 2: Persistent mutable value — store anything that needs to survive re-renders without causing re-renders (timer IDs, previous values, flags, third-party instances).

**Q2. What is the difference between useRef and useState?**

**A.** Both persist across renders. Key differences: `useState` — changing value triggers re-render, value is immutable (must use setter), used for values that drive the UI. `useRef` — changing `.current` does NOT trigger re-render, directly mutable (`ref.current = x`), used for values the UI doesn't need to display (timer IDs, DOM refs, previous values, flags).

**Q3. When should you use useRef instead of a variable declared outside the component?**

**A.** Variables outside a component are shared across ALL instances. `useRef` gives each component instance its own value. Example: a timer ID — if declared outside, two `<Timer />` components would share it, clearing each other's timers. With `useRef`, each Timer has its own isolated `intervalRef.current`.

**Q4. Can you explain the "previous value" pattern with useRef?**

**A.** After render, `useEffect` (with no deps) updates `prevRef.current = currentValue`. When the component renders next time, `prevRef.current` still holds the value from the PREVIOUS render (because `useEffect` hasn't run yet). The function returns `prevRef.current` which is the previous render's value. This works because refs are set after render, so during render you see the previous render's ref value.

**Q5. How does forwardRef work with useRef?**

**A.** By default, `ref` prop doesn't work on custom components — React doesn't know where to attach it. `React.forwardRef` lets a component receive a `ref` from its parent and forward it to a DOM element inside. `const Input = forwardRef((props, ref) => <input ref={ref} {...props} />)`. Parent: `<Input ref={inputRef} />` → `inputRef.current` is the `<input>` DOM node.

**Q6. Tricky interview question**

```jsx
function Component() {
  const [count, setCount] = useState(0);
  const countRef = useRef(count);

  useEffect(() => {
    countRef.current = count;
  });

  const handleAlertClick = () => {
    setTimeout(() => {
      alert(`count state: ${count}, countRef: ${countRef.current}`);
    }, 3000);
  };

  return (
    <button onClick={handleAlertClick}>
      Count: {count} (click then increment fast)
    </button>
  );
}
```

**A.** If you click the button (starts 3s timer) and then increment count 5 times: `count state: 0` (stale closure captures 0), `countRef: 5` (ref always has latest). This is the ref pattern for "latest value in callbacks" — refs escape stale closure.

## [41. useRef vs useState](../02-hooks/41-useref-vs-usestate.md)

**Q1. What is the main difference between `useRef` and `useState`?**

**A.** Updating state triggers a re-render and its value is a per-render snapshot. Updating `ref.current` does not trigger a re-render and is always the latest value. State is for data the UI shows; refs are an escape hatch for values React does not render.

**Q2. When would you use a ref instead of state?**

**A.** For DOM nodes (focus, scroll, measure), timer or subscription ids, previous values, instance-like variables such as an `AbortController` or a "is mounted" flag, and any value that changes often but is not displayed.

**Q3. Why shouldn't you read or write `ref.current` in render?**

**A.** Render must be pure. Refs are mutable and not tracked by React, so using them in render can make output depend on hidden state and break concurrent rendering and StrictMode. Use them in handlers and effects.

**Q4. Does changing a ref cause an effect with `[ref.current]` to run?**

**A.** No, effects only run after a render. Changing a ref does not trigger a render, and `ref.current` in deps is only compared on a render caused by something else. Avoid it as a dependency.

**Q5. Can a ref hold previous state?**

**A.** Yes. Update the ref in an effect after render. During the next render, reading it gives the previous value. This is the `usePrevious` custom hook pattern.

**Q6. Tricky interview question**

```jsx
function App() {
  const [count, setCount] = useState(0);
  const ref = useRef(0);

  function handle() {
    setCount(count + 1);
    ref.current = ref.current + 1;
    console.log('state:', count, 'ref:', ref.current);
  }

  return <button onClick={handle}>{count} / {ref.current}</button>;
}
```

**A.** First click logs `state: 0 ref: 1`. The screen then shows `1 / 1`. The state inside the handler is a snapshot from that render (`0`), while the ref is already updated (`1`). The re-render caused by `setCount` also shows the new ref value, so it looks in sync, but only because the state change forced a render. If you click and only the ref changed, the screen would not update. Second click logs `state: 1 ref: 2`.

## [42. useContext — Complete Guide](../02-hooks/42-usecontext.md)

**Q1. What is the difference between Context and props?**

**A.** Props pass data from parent to direct child — each level must explicitly receive and forward. Context creates a "global" value accessible by any descendant without intermediate components needing to pass it. Use props for data used by 1-2 levels; context for data needed widely (theme, auth, language). Context is not a replacement for all props — component isolation is usually better.

**Q2. What is prop drilling and how does Context solve it?**

**A.** Prop drilling = passing props through multiple component layers just to reach a deeply nested component, even though intermediate components don't use the prop. Context solves it by making data available globally in the subtree — any component calls `useContext()` to get the value directly, skipping intermediate layers entirely.

**Q3. When does a context consumer re-render?**

**A.** A component using `useContext(MyContext)` re-renders whenever the `value` prop of the nearest `<MyContext.Provider>` above it changes. React uses `Object.is` to compare old and new values. If you pass an object literal as value (new object on every render), ALL consumers re-render every time the provider renders — fix with `useMemo`.

**Q4. What is the defaultValue in createContext used for?**

**A.** The default value is used when a component calls `useContext(MyContext)` but there is NO `<MyContext.Provider>` above it in the tree. It's not the initial state of the Provider — the Provider always uses its own `value` prop. Default values are useful for: testing individual components in isolation, components used outside the provider, TypeScript type inference.

**Q5. What is the difference between Context API and Redux?**

**A.** Context API is built into React — no library, good for low-frequency updates (theme, auth, language). It re-renders all consumers on change (can be slow for frequent updates), no built-in devtools, no middleware. Redux is an external library with a single store, time-travel debugging, middleware (redux-thunk, saga), and selective subscription. Use Context for simple global state; Redux (or Zustand/Jotai) for complex state with frequent updates or large teams.

**Q6. Tricky interview question**

```jsx
const CountContext = createContext(0);

function Parent() {
  const [count, setCount] = useState(0);
  return (
    <CountContext.Provider value={count}>
      <Child />
      <button onClick={() => setCount(c => c + 1)}>Increment</button>
    </CountContext.Provider>
  );
}

function Child() {
  const count = useContext(CountContext);
  console.log('Child rendered');
  return <div>{count}</div>;
}
```
**Question:** How many times does "Child rendered" log when you click the button 3 times?

**A.** 4 times total (1 initial + 3 clicks). Every time `count` changes in Parent, the `CountContext.Provider` value changes, causing ALL consumers (`Child`) to re-render. This is by design — context consumers re-render on every value change. For optimization, split contexts or use `React.memo` with careful value memoization.

## [43. Context API — Complete Guide](../02-hooks/43-context-api-complete-guide.md)

**Q1. What is Context and what problem does it solve?**

**A.** It is React's built-in way to share data across the component tree without passing props at every level. It solves props drilling for app-wide values such as theme, user, locale.

**Q2. What happens when a context value changes?**

**A.** Every component that calls `useContext` for that context re-renders, regardless of `React.memo` or `shouldComponentUpdate` on parents. Components between the Provider and consumers that do not consume it are not forced to re-render by the context change itself.

**Q3. Is Context a state management library?**

**A.** No. It is only a transport. State comes from `useState` or `useReducer`. For frequently updating or complex global state, Redux Toolkit, Zustand or TanStack Query (for server data) are often better because they allow selective subscriptions.

**Q4. How do you avoid unnecessary re-renders with Context?**

**A.** Memoize the `value`, split contexts (state vs actions, or by domain), keep Provider close to its users, and move rarely-changing and fast-changing data into separate contexts.

**Q5. What is the default value used for?**

**A.** It is returned only when no matching Provider exists above the consumer. It is useful for tests and standalone components. For required providers, use `null` plus a throwing custom hook.

**Q6. Tricky interview question**

```jsx
const Ctx = createContext('default');

function Child() {
  console.log('Child render', useContext(Ctx));
  return null;
}
const Memo = React.memo(Child);

function App() {
  const [v, setV] = useState('a');
  return (
    <Ctx.Provider value={v}>
      <Memo />
      <button onClick={() => setV('b')}>change</button>
    </Ctx.Provider>
  );
}
```

**A.** `Memo` has no props, so `React.memo` skips re-renders caused by the parent. But `Child` calls `useContext(Ctx)`, so it subscribes to the context. When `v` changes from `'a'` to `'b'`, React re-renders `Child` anyway and logs `Child render b`. `React.memo` cannot block context updates. Mount logs `Child render a`; the click logs `Child render b`.

## [44. Context API vs Props Drilling](../02-hooks/44-context-api-vs-props-drilling.md)

**Q1. What is props drilling and is it always bad?**

**A.** Passing props through intermediate components that do not use them. It is not always bad. For 1 to 2 levels it is explicit and easy to trace. It becomes a problem with deep trees and many forwarded props.

**Q2. When is Context better than props?**

**A.** When many components at different depths need the same value (theme, user, language), and the value changes rarely.

**Q3. What is a good alternative to both?**

**A.** Component composition: pass elements via `children` or slot props, so intermediate layers do not need to know about the data. Also moving state down, closer to where it is used.

**Q4. What are the downsides of Context?**

**A.** Implicit dependencies (components are harder to reuse and test without a Provider), all consumers re-render on any value change, and no built-in selectors. Splitting contexts and memoizing values helps.

**Q5. How does Next.js App Router change this decision?**

**A.** Server Components fetch data where they need it (deduplicated), so there is less need for a global Context for server data. Context remains for client interactivity (theme, modals, cart state) inside `'use client'` providers.

**Q6. Tricky interview question**

```jsx
const Ctx = createContext(0);

function App() {
  const [n, setN] = useState(0);
  return (
    <Ctx.Provider value={n}>
      <Parent />
      <button onClick={() => setN(n + 1)}>+</button>
    </Ctx.Provider>
  );
}
function Parent() { console.log('Parent'); return <Child />; }
function Child()  { console.log('Child', useContext(Ctx)); return null; }
```

**A.** On mount: `Parent`, `Child 0`. On click: `App` re-renders and creates new `<Parent />` element, so `Parent` re-renders too: `Parent`, `Child 1`. `Parent` is re-rendered because it is not memoized and its parent re-rendered, not because of the context. If you pass `<Parent />` as `children` from a component above the stateful one (the "state down, children stay" trick), `Parent` would be skipped and only `Child` would re-render, due to the context subscription.

## [45. useReducer — Complete Guide](../02-hooks/45-usereducer.md)

**Q1. What is useReducer and when should you use it over useState?**

**A.** `useReducer(reducer, initialState)` manages state through a pure function (reducer) that handles actions. Use it over `useState` when: (1) State has multiple related fields that update together. (2) The next state depends on the previous in complex ways. (3) Update logic involves multiple related pieces. (4) You want to express state transitions explicitly (action-based). Simple standalone values are fine with `useState`.

**Q2. What is a reducer function?**

**A.** A reducer is a pure function `(currentState, action) => newState`. It must be pure: no side effects, no mutations, deterministic (same inputs → same output). It receives the current state and an action object (typically `{ type: string, payload: any }`), and returns the complete new state. React's built-in `Array.prototype.reduce` follows the same pattern — hence the name.

**Q3. How does useReducer differ from Redux?**

**A.** `useReducer` is local to a component — state doesn't leave the component unless shared via Context. Redux has a global store shared across the whole app. Redux has middleware support (thunk, saga for async), time-travel debugging, and Redux DevTools. `useReducer` + Context can replace Redux for simple global state. Use Redux (or Zustand) when you need: global state at scale, advanced debugging, async middleware, large team conventions.

**Q4. Can you dispatch multiple actions at once?**

**A.** Not directly — each `dispatch` triggers one state update. In React 18, multiple dispatches in the same synchronous block are batched into one re-render. If you need to update multiple parts of state together, either: (1) Dispatch one action that the reducer handles by updating all relevant parts. (2) Use multiple dispatches (they'll be batched in React 18). Approach 1 is preferred — keeps related state transitions atomic.

**Q5. What is the action object convention in useReducer?**

**A.** By convention (from Redux): `{ type: 'ACTION_TYPE', payload: data }`. `type` is always a string (often SCREAMING_SNAKE_CASE), `payload` carries the data. You can add other fields like `id`, `error`, `meta`. The `type` field is mandatory for `switch` routing; other fields are optional. This convention makes debugging easier but isn't enforced by React — you can dispatch any value including a string or number.

**Q6. Tricky interview question**

```jsx
const init = (count) => ({ count, doubled: count * 2 });

function reducer(state, action) {
  switch (action.type) {
    case 'INCREMENT': return { count: state.count + 1, doubled: (state.count + 1) * 2 };
    default: return state;
  }
}

function Counter({ startCount }) {
  const [state, dispatch] = useReducer(reducer, startCount, init);
  return <div>Count: {state.count}, Doubled: {state.doubled}</div>;
}
```
**What is the third argument `init` in useReducer?**

**A.** The third argument to `useReducer` is an **initializer function** — called lazily on mount with `initialState` as argument. `useReducer(reducer, startCount, init)` → calls `init(startCount)` once to get the initial state. This is "lazy initialization" — similar to `useState(() => expensiveCalc())`. Useful when the initial state requires computation or transformation of the passed value.

## [46. useReducer vs useState](../02-hooks/46-usereducer-vs-usestate.md)

**Q1. When should you choose `useReducer` over `useState`?**

**A.** When the state has multiple related fields, the next state depends on complex rules or the previous state, many handlers update the same state, or you want testable update logic. For one independent value, `useState` is simpler.

**Q2. What is the signature of a reducer?**

**A.** `(state, action) => newState`. It must be pure: same inputs give the same output, and it must not mutate `state` or run side effects.

**Q3. Is `useReducer` the same as Redux?**

**A.** The idea is the same (action + reducer), but `useReducer` is local to a component (share it with Context if needed). Redux adds a global store, middleware, devtools and selectors. Redux Toolkit uses Immer so you can write "mutating" code safely; plain `useReducer` does not.

**Q4. Does `dispatch` change between renders?**

**A.** No, its identity is stable, so you can skip it from `useEffect`/`useCallback` dependencies and pass it to memoized children safely.

**Q5. How do `useReducer` and `useState` differ in re-render behavior?**

**A.** Both re-render when the new state is not `Object.is`-equal to the old. With `useReducer` you can return the same `state` from the reducer for ignored actions, so no re-render happens. Both batch multiple updates in one event.

**Q6. Tricky interview question**

```jsx
function reducer(state, action) {
  state.count += 1;          // mutation!
  return state;              // same reference
}

function App() {
  const [state, dispatch] = useReducer(reducer, { count: 0 });
  return <button onClick={() => dispatch({})}>{state.count}</button>;
}
```

**A.** The button stays at `0` on screen in production: the reducer returns the **same object reference**, so React's `Object.is` check says nothing changed and it bails out of re-rendering (the object is mutated, but nobody re-renders to show it). In development with StrictMode, React calls reducers twice to catch impurity, so the hidden count can jump by 2 per click. The fix is `return { ...state, count: state.count + 1 }`.

## [47. useMemo — Complete Guide](../02-hooks/47-usememo.md)

**Q1. What is useMemo and when should you use it?**

**A.** `useMemo(fn, deps)` caches the return value of `fn`, recomputing only when `deps` change. Use it when: (1) The computation is genuinely expensive (filtering/sorting large arrays, complex math). (2) The result is passed as prop to a `memo()`-wrapped component and needs stable reference. (3) The value is used as a dependency in other hooks (useEffect, useCallback). Don't use it for simple calculations.

**Q2. What is the difference between useMemo and useCallback?**

**A.** `useMemo(() => computeValue(), [deps])` memoizes a **value** (any type — array, object, number, string). `useCallback(() => doSomething(), [deps])` memoizes a **function** — equivalent to `useMemo(() => () => doSomething(), [deps])`. Use useMemo for computed values, useCallback for event handlers/callbacks passed to children.

**Q3. Does useMemo guarantee the cached value is always returned?**

**A.** No. React may discard cached values in certain situations (low memory, future features like Offscreen). `useMemo` is a performance optimization hint, not a semantic guarantee. Don't rely on it to prevent a side effect from running — if the computation has side effects, put them in `useEffect` instead.

**Q4. What is referential equality and why does it matter for useMemo?**

**A.** Referential equality (`===`) for objects/arrays compares memory addresses, not content. `{a:1} === {a:1}` is `false` (different objects). React uses referential equality to check if props changed (for `React.memo`) and if deps changed (for hooks). `useMemo` returns the same object reference when deps don't change — this allows `React.memo` and other hooks to correctly detect "no change."

**Q5. How do you profile whether useMemo is actually helping?**

**A.** React DevTools Profiler shows render times. Record interactions without `useMemo`, then with — compare times. Also: check if the computation is actually slow (> 1ms) using `console.time`/`console.timeEnd` or `performance.now()`. If the computation takes < 0.05ms, `useMemo` overhead (tracking deps, checking equality) probably costs more than it saves.

**Q6. Tricky interview question**

```jsx
function App() {
  const [count, setCount] = useState(0);

  const value = useMemo(() => {
    return { number: count };
  }, [count]);

  const sameValue = useMemo(() => {
    return { number: count };
  }, [count]);

  console.log(value === sameValue); // What logs?

  return <button onClick={() => setCount(c => c + 1)}>{count}</button>;
}
```

**A.** `false`. Even though both `useMemo` calls have the same deps and computation, they create **different object instances** — `value` and `sameValue` are separate objects with the same contents. `===` compares references, not values. `useMemo` guarantees the SAME reference between renders when deps don't change — but two separate `useMemo` calls always produce different references.

## [48. useCallback — Complete Guide](../02-hooks/48-usecallback.md)

**Q1. What is useCallback and why is it useful?**

**A.** `useCallback(fn, deps)` returns a memoized version of the function — same reference between renders unless deps change. It's useful when passing callbacks to `React.memo`-wrapped children. Without it, every parent render creates a new function reference, which `React.memo` sees as a prop change, causing unnecessary child re-renders. Combined with `React.memo`, it prevents cascading re-renders in deep component trees.

**Q2. What's the relationship between useCallback and React.memo?**

**A.** They work together. `React.memo(Component)` skips re-rendering if props haven't changed (by reference). But if a parent passes an inline function as prop, `React.memo` sees a new reference every render and re-renders anyway. `useCallback` makes the function reference stable — now `React.memo` correctly detects "props haven't changed" and skips the re-render. Both are needed; one without the other doesn't help.

**Q3. How is useCallback different from useMemo?**

**A.** `useMemo(() => value, deps)` memoizes a **return value** (the result of calling the function). `useCallback(fn, deps)` memoizes the **function itself** — equivalent to `useMemo(() => fn, deps)`. Use `useMemo` for expensive computed values. Use `useCallback` for callback functions passed to children. Conceptually: "what do you want to keep stable? — a value → useMemo, a function → useCallback."

**Q4. Can you use useCallback to prevent component re-renders by itself?**

**A.** No. `useCallback` only memoizes the function reference. The component still re-renders when ITS OWN STATE changes or its PARENT re-renders. To prevent unnecessary re-renders from parent, the child must be wrapped in `React.memo`. `useCallback` + `React.memo` together enable the optimization. Neither alone is sufficient for preventing parent-triggered re-renders.

**Q5. When should you NOT use useCallback?**

**A.** Don't use it for: (1) Event handlers that aren't passed as props to `memo()`'d children — the function just goes into a regular DOM event listener, which doesn't care about reference equality. (2) Every function in a component "just in case" — `useCallback` itself has overhead (storing old values, comparing deps). Only add it when you've profiled and confirmed the optimization is needed.

**Q6. Tricky interview question**

```jsx
const Counter = memo(function Counter({ onIncrement }) {
  console.log('Counter rendered');
  return <button onClick={onIncrement}>Click</button>;
});

function App() {
  const [count, setCount] = useState(0);
  const [text, setText] = useState('');

  const handleIncrement = useCallback(() => {
    setCount(c => c + 1);
  }, []);

  return (
    <div>
      <input value={text} onChange={e => setText(e.target.value)} />
      <Counter onIncrement={handleIncrement} />
      <p>Count: {count}</p>
    </div>
  );
}
// Does "Counter rendered" log when you type in the input?
```

**A.** No. `handleIncrement` has empty deps `[]` — it's the same function reference on every render. `Counter` is wrapped in `memo()` — it compares props. `onIncrement` reference is stable → props didn't change → Counter skips re-render. Only types in input trigger App re-render, not Counter re-render.

## [49. useMemo vs useCallback](../02-hooks/49-usememo-vs-usecallback.md)

**Q1. What is the difference between `useMemo` and `useCallback`?**

**A.** `useMemo` caches the return value of a function; `useCallback` caches the function itself. `useCallback(fn, deps)` equals `useMemo(() => fn, deps)`. Use `useMemo` for expensive values or stable objects/arrays, and `useCallback` for stable function props and effect dependencies.

**Q2. When should you NOT use them?**

**A.** For cheap calculations, for props passed to non-memoized children, or when you have not measured a problem. Every memo has a cost (comparing dependencies, storing results, extra code to read). React docs call them performance optimizations, not a semantic guarantee.

**Q3. What does the dependency array do?**

**A.** React compares each item with the previous render using `Object.is`. If all are equal it reuses the cached result; if any differ it recomputes. Missing deps create stale values; an empty array computes once per component instance.

**Q4. Why does `React.memo` plus `useCallback` often appear together?**

**A.** `memo` skips re-rendering when props are shallow-equal. Functions are recreated on every render, so they always look "changed" unless wrapped in `useCallback`. Together they let a child skip rendering when nothing relevant changed.

**Q5. Will React Compiler make `useMemo` and `useCallback` obsolete?**

**A.** Mostly for new code. The compiler memoizes components and values automatically at build time, so manual hooks are rarely needed, but they remain useful as escape hatches (for example, a value used as an effect dependency that must be stable). Version-dependent: the compiler is opt-in and works best on code that follows the Rules of React.

**Q6. Tricky interview question**

```jsx
const Child = React.memo(function Child({ style, onClick }) {
  console.log('Child render');
  return <button style={style} onClick={onClick}>Child</button>;
});

function Parent() {
  const [n, setN] = React.useState(0);

  const style = React.useMemo(() => ({ color: 'red' }), []);
  const onClick = React.useCallback(() => console.log('clicked'), []);

  return (
    <>
      <button onClick={() => setN(n + 1)}>{n}</button>
      <Child style={style} onClick={onClick} />
      <Child style={{ color: 'red' }} onClick={() => console.log('clicked')} />
    </>
  );
}
```
Question: When `n` changes, which `Child` re-renders?

**A.** Only the **second** `Child` re-renders. The first gets the same `style` and `onClick` references from `useMemo` and `useCallback`, so `memo`'s shallow comparison passes and React skips it. The second gets a new object and a new function each render, so its props "changed" even though they look the same. Console on a click: `Child render` once (second child). On the initial mount it logs twice (both children).

## [50. useLayoutEffect vs useEffect](../02-hooks/50-uselayouteffect-vs-useeffect.md)

**Q1. What is the difference between `useEffect` and `useLayoutEffect`?**

**A.** Timing. `useLayoutEffect` runs synchronously after DOM mutations but before the browser paints, so it blocks painting. `useEffect` runs after paint, asynchronously. Both run after render and share the same API (effect, cleanup, dependencies).

**Q2. When would you choose `useLayoutEffect`?**

**A.** When you must read layout (`getBoundingClientRect`, `scrollHeight`, `offsetWidth`) and synchronously update DOM or state before the user sees a frame: tooltips and popovers positioning, auto-resizing textareas, scroll restoration, animations that start from a measured size. Use it when you can actually see a flicker with `useEffect`.

**Q3. Why can overusing `useLayoutEffect` hurt performance?**

**A.** It runs before paint, so slow code inside it delays the first visible frame, which hurts metrics like INP and perceived speed. `useEffect` lets the browser show the UI first.

**Q4. What problem does `useLayoutEffect` cause with SSR/Next.js?**

**A.** It cannot run on the server, since there is no DOM. React ≤ 18 warned about it on the server. Use it only in Client Components, and use an isomorphic layout effect helper for shared code. The server HTML will not contain what the effect computes, so the first paint may show the unmeasured version.

**Q5. Does `useEffect` always run after the browser paints?**

**A.** Usually, but not guaranteed. React may flush passive effects earlier (for example, before the next render, or synchronously after a discrete user event like a click). Do not depend on "after paint" for correctness; depend on it only as a performance hint.

**Q6. Tricky interview question**

```jsx
function App() {
  const [n, setN] = useState(0);

  console.log('render', n);

  useEffect(() => {
    console.log('effect', n);
    return () => console.log('effect cleanup', n);
  }, [n]);

  useLayoutEffect(() => {
    console.log('layout effect', n);
    return () => console.log('layout cleanup', n);
  }, [n]);

  return <button onClick={() => setN(n + 1)}>{n}</button>;
}
```
Question: What is logged on mount, and then after one click?

**A.**

```
// Mount (StrictMode off):
render 0
layout effect 0
effect 0

// After one click:
render 1
layout cleanup 0
layout effect 1
effect cleanup 0
effect 1
```
Order: render, then layout effects (cleanup of the previous, then new), then — after paint — passive effects (cleanup of the previous, then new). In a real browser the screen paints between `layout effect` and `effect cleanup`. (With StrictMode in development, you would additionally see the extra render and the setup, cleanup, setup cycle.)

## [51. useId Hook](../02-hooks/51-useid-hook.md)

**Q1. What is `useId` used for?**

**A.** Generating a unique, stable id string for accessibility attributes such as `htmlFor`, `aria-describedby` and `aria-labelledby`. It guarantees uniqueness per component instance and the same value on server and client.

**Q2. Why not use `Math.random()` or a counter?**

**A.** Random values differ between server render and client hydration, causing hydration mismatches. A module-level counter breaks when the same component renders in different orders or concurrently. `useId` derives the id from the tree position, so it is deterministic.

**Q3. Can I use `useId` for list keys?**

**A.** No. Hooks cannot be called inside loops, and keys must come from your data so React can track items between renders. Use the item's database id.

**Q4. How do I make several ids from one `useId`?**

**A.** Call the hook once and append suffixes: `${id}-input`, `${id}-hint`, `${id}-error`. This keeps them unique and related.

**Q5. Does `useId` cause re-renders or have a performance cost?**

**A.** No. It returns the same string for the lifetime of the instance and does not trigger renders. The cost is negligible.

**Q6. Tricky interview question**

```jsx
import { useId } from 'react';
import { createRoot } from 'react-dom/client';

function Item({ text }) {
  const id = useId();                                    // each instance gets an id
  return <li data-id={id}>{text}</li>;
}

function App() {
  return (
    <ul>
      <Item text="A" />
      <Item text="B" />
    </ul>
  );
}

createRoot(document.getElementById('root')).render(<App />);
```

**A.** The two `<li>` elements get **different** ids (for example `:r0:` and `:r1:` in React 18; exact format is version-dependent). `useId` is tied to the component instance's position in the tree, not to the component function. If you re-render, the ids stay the same for the lifetime of each instance. A remounted instance (for example after its `key` changes) is a new instance and gets a new id.

## [52. useTransition Hook](../02-hooks/52-usetransition-hook.md)

**Q1. What does `useTransition` do?**

**A.** It marks state updates as non-urgent. React renders urgent updates first and renders the transition in the background, interruptibly. It returns `isPending` and `startTransition`.

**Q2. How is it different from debouncing?**

**A.** Debouncing delays the update by a fixed time and then still blocks the thread when it renders. A transition starts immediately but can be interrupted by urgent work, and there is no fixed delay. They can also be combined for network requests.

**Q3. How is `useTransition` different from `useDeferredValue`?**

**A.** `useTransition` wraps the code that **sets** state (you control the update). `useDeferredValue` wraps a **value** you receive (for example a prop from a parent you cannot change). Both give lower-priority rendering.

**Q4. Can I use a transition to control input values?**

**A.** No. The controlled input must update synchronously, otherwise typing breaks. Use two states: one urgent for the input, one transitioned for the heavy view.

**Q5. Is there a standalone `startTransition`?**

**A.** Yes. `import { startTransition } from 'react'` works anywhere (outside components too), but it does not give you `isPending`. Use the hook when you need a loading indicator.

**Q6. Tricky interview question**

```jsx
import { useState, useTransition } from 'react';

function App() {
  const [count, setCount] = useState(0);
  const [isPending, startTransition] = useTransition();

  function handleClick() {
    startTransition(() => {
      setCount(count + 1);                                 // transition update
    });
    console.log(isPending);                                // what is logged on the first click?
  }
  return <button onClick={handleClick}>{count}</button>;
}
```

**A.** It logs `false`. `isPending` is a value from the current render (a snapshot), like any state. It does not change inside the event handler that started the transition. React re-renders with `isPending = true` right after the handler, then with `false` once the transition commits. Also, `setCount(count + 1)` uses the `count` captured in that render, so use the updater form `setCount(c => c + 1)` if multiple updates may be batched.

## [53. useDeferredValue Hook](../02-hooks/53-usedeferredvalue-hook.md)

**Q1. What does `useDeferredValue` do?**

**A.** It gives you a version of a value that updates later, at low priority. During urgent updates React keeps showing the old value to the heavy part of the UI, then re-renders it in the background with the new value.

**Q2. `useDeferredValue` vs `useTransition`?**

**A.** `useTransition` wraps the state **setter** call, so you need access to the update code, and it provides `isPending`. `useDeferredValue` wraps a **value**, so it works with props or values you don't control. Use the one that matches where you have control.

**Q3. Why do I still need `memo`?**

**A.** Without `memo`, the component re-renders in the urgent render too with the same cost. With `memo` the child sees equal props during the urgent render and skips; it renders only in the background pass.

**Q4. Is it the same as debouncing?**

**A.** No. There is no fixed time delay. The deferred render starts right away and can be interrupted. On a fast device it may be immediate. Debouncing is better for limiting network calls.

**Q5. How do I know the UI is stale?**

**A.** Compare `value !== deferredValue`. When they differ, the background render is still in progress, so you can fade the list or show a small indicator.

**Q6. Tricky interview question**

```jsx
import { useState, useDeferredValue } from 'react';

function App() {
  const [text, setText] = useState('a');
  const deferred = useDeferredValue(text);
  console.log(text, deferred);                               // what is logged after typing "b" quickly?
  return <input value={text} onChange={(e) => setText(e.target.value)} />;
}
```

**A.** After the user types "b", the component renders twice. The first pass logs `ab a` (new `text`, old `deferred`), and the background pass logs `ab ab`. If the render is cheap, React finishes the second pass almost immediately, but the first pass always shows the lag. On the very first mount it logs `a a` (no extra render). `useDeferredValue` alone does not make a render faster; it only schedules the second render at lower priority.

## [54. useImperativeHandle Hook](../02-hooks/54-useimperativehandle-hook.md)

**Q1. What does `useImperativeHandle` do?**

**A.** It customizes the value that a parent receives in `ref.current` when it passes a `ref` to the child. The child returns an object with only the methods it wants to expose.

**Q2. Why not just forward the ref to the DOM node?**

**A.** Forwarding gives the parent full control of the node, so it can change styles or value and break the child's internals. An imperative handle gives a small, stable API, so the child can change its internals later without breaking parents.

**Q3. How do you receive `ref` in React 19 versus React 18?**

**A.** React 19 passes `ref` as a normal prop to function components, so `function Child({ ref })` works. In React 18 you wrap the component with `forwardRef` and get `ref` as the second argument. `forwardRef` still works in 19 but is planned to be deprecated.

**Q4. When is the dependency array important?**

**A.** When the returned object uses props or state. Without correct deps the methods close over old values (stale closure). If you omit the array, the handle is recreated after every render, which is always fresh but does a little extra work.

**Q5. When should you avoid it?**

**A.** Whenever a prop or state can express the same thing. Imperative code is harder to read and test. Keep it for focus, scroll, media playback, text selection and integration with non-React libraries.

**Q6. Tricky interview question**

```jsx
import { forwardRef, useRef, useEffect, useImperativeHandle } from 'react';

const Input = forwardRef((props, ref) => {
  const inner = useRef(null);
  useImperativeHandle(ref, () => ({
    focus() { inner.current.focus(); },
  }), []);
  return <input ref={inner} />;
});

function App() {
  const r = useRef(null);
  useEffect(() => {
    console.log(typeof r.current.focus);
    console.log(r.current.value);
    console.log(r.current instanceof HTMLInputElement);
  }, []);
  return <Input ref={r} />;
}
```

**A.** The output is `function`, `undefined`, `false`. The parent's `r.current` is the custom object `{ focus }`, not the `<input>`. So `focus` exists, but `value` was never exposed (`undefined`), and the object is not an `HTMLInputElement`. The imperative handle replaces the default ref value. The effect in the parent runs after the child's handle is attached, so `r.current` is not `null` there.

## [55. Custom Hooks — Complete Guide](../02-hooks/55-custom-hooks.md)

**Q1. What is a custom hook and why should you create one?**

**A.** A custom hook is a function starting with `use` that uses React hooks internally. Create one when: (1) The same stateful logic pattern appears in 2+ components (DRY principle). (2) A component's hook logic is complex enough to be hard to read inline. (3) You want to share logic across projects (hook libraries). They extract logic without changing component structure — cleaner than HOCs or render props.

**Q2. What is the difference between a custom hook and a regular utility function?**

**A.** A custom hook can call React hooks (useState, useEffect, etc.) — making it stateful and lifecycle-aware. A regular utility function can't call hooks (violates Rules of Hooks). If your function needs state or lifecycle, it must be a custom hook. If it's pure computation (format a date, sort an array), a regular function is fine.

**Q3. Do custom hooks share state between components?**

**A.** No. Each component calling a custom hook gets its own isolated state. Calling `useCounter()` in ComponentA and ComponentB creates two separate `count` states. Custom hooks share **logic** (the pattern), not **state** (the values). To share state between components, lift it up to a common parent, use Context, or use a global state manager.

**Q4. Can custom hooks call other custom hooks?**

**A.** Yes — this is a key strength. `useSearchWithDebounce` can call both `useDebounce` and `useFetch`. This composability lets you build complex behavior from simple building blocks. As long as the naming convention (`use*`) is maintained and Rules of Hooks are followed, custom hooks can call any other hooks.

**Q5. What are some common custom hook patterns you'd use in a real app?**

**A.** Common patterns: `useFetch(url)` — data fetching with loading/error states. `useDebounce(value, delay)` — delay fast-changing inputs. `useLocalStorage(key, initial)` — persistent state. `useWindowSize()` — responsive layout. `useOnClickOutside(ref, handler)` — dismiss dropdowns. `usePrevious(value)` — compare with last render. `useForm(initialValues, validate)` — form management. `useInfiniteScroll(fetchFn)` — load more pattern.

**Q6. Tricky interview question**

```jsx
function useCounter(initial = 0) {
  const [count, setCount] = useState(initial);
  const increment = () => setCount(c => c + 1);
  const decrement = () => setCount(c => c - 1);
  return { count, increment, decrement };
}

// Component A and B both use useCounter()
// If Component A increments its counter, does Component B's counter change?
```

**A.** No. Each component calling `useCounter()` gets its own **isolated** state. Custom hooks share logic/behavior, not state. The `useState` inside the hook creates separate state for each component instance. To share state, you'd need Context or a state manager (Zustand/Redux).

## [56. Custom Hook — Real Examples](../02-hooks/56-custom-hook-real-examples.md)

**Q1. What is a custom hook and why must it start with `use`?**

**A.** It is a function that calls other hooks to reuse stateful logic. The `use` prefix lets React's ESLint rules check the Rules of Hooks inside it and tells readers it uses hooks.

**Q2. Do custom hooks share state between components?**

**A.** No. Every call creates independent state. They share logic, not data. To share data use context, Redux/Zustand or a data cache like React Query.

**Q3. Custom hook vs a normal utility function?**

**A.** A utility is a plain function without hooks. A custom hook uses hooks (`useState`, `useEffect`...), so it must follow the Rules of Hooks: only called at the top level of components or other hooks.

**Q4. How do you make `useLocalStorage` safe for SSR?**

**A.** Check `typeof window` before touching storage, wrap reads in try/catch, and avoid reading storage during the first render if it changes visible markup (to prevent a hydration mismatch). Reading in an effect is the safest approach.

**Q5. How do you test a custom hook?**

**A.** Use `renderHook` from React Testing Library, with `act` for updates, and fake timers for debounce. Or test it through a small component that uses it.

**Q6. Tricky interview question**

```jsx
import { useState } from 'react';

function useCounter() {
  const [count, setCount] = useState(0);
  return { count, inc: () => setCount(count + 1) };
}

function App() {
  const a = useCounter();
  const b = useCounter();
  return (
    <>
      <button onClick={() => { a.inc(); a.inc(); }}>A</button>
      <p>{a.count} {b.count}</p>
    </>
  );
}
```

**A.** After one click on A the text shows `1 0`. First, `a` and `b` are independent, so `b.count` stays `0`. Second, `inc` uses `setCount(count + 1)` with the `count` from that render (`0`), so calling it twice queues `setCount(1)` twice, not `1` then `2`. Writing `setCount(c => c + 1)` would give `2 0`. Both updates are batched into one re-render.

## [57. Rules of Hooks — Why These Rules](../02-hooks/57-rules-of-hooks-why-these-rules.md)

**Q1. What are the Rules of Hooks?**

**A.** Call hooks only at the top level (not in conditions, loops, nested functions or after an early return), and only from React function components or custom hooks.

**Q2. Why does React need the same call order?**

**A.** React stores hook state in an ordered list per component and has no names to identify hooks. The N-th hook call on every render reads the N-th slot. Changing the order makes calls read wrong slots.

**Q3. How do you run an effect conditionally?**

**A.** Call `useEffect` always, and put the `if` inside the callback (or use the dependency array). Never put the hook call itself inside the `if`.

**Q4. Can a custom hook call another custom hook? Can a normal function call a hook?**

**A.** A custom hook can call other hooks. A normal function (not named `use...`, not a component) must not call hooks. The `use` prefix helps the linter apply the rules.

**Q5. Is there any hook that can be called conditionally?**

**A.** In React 19, `use(promiseOrContext)` can be called inside conditions and loops (but still only inside components or hooks). All other hooks must follow the order rule.

**Q6. Tricky interview question**

```jsx
import { useState } from 'react';

function App() {
  const [on, setOn] = useState(false);
  if (on) {
    const [x] = useState('hello');
  }
  return <button onClick={() => setOn(true)}>Click</button>;
}
```

**A.** The first render works (`on` is `false`, one hook called). After the click, `on` becomes `true` and the component calls `useState` twice, but React stored only one hook for it. In development React throws an error: "Rendered more hooks than during the previous render" (the exact wording is version-dependent). The component call order changed, so React cannot match hooks to slots. The ESLint rule `react-hooks/rules-of-hooks` flags this line before running. Fix: call `useState('hello')` unconditionally, or move it into a child component rendered conditionally.
