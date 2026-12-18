# Intermediate React Q&A

## Interview follow-ups

**Q. When would you use BrowserRouter or HashRouter?**

**A.** BrowserRouter uses browser history and clean paths. Configure the host to serve the app for direct navigation to those paths. HashRouter keeps routing state in the fragment, which the browser does not send to the server. It can help when the host cannot rewrite paths.

**Q. What work belongs in React Router loaders and actions?**

**A.** In a data router, a loader obtains data needed by a route and an action handles its mutation submissions. After an action, the router can revalidate affected loader data. Use pending and route error states for navigation and failures, and enforce authorization at the server boundary. [Route objects](https://reactrouter.com/start/data/route-object)

**Q. What should happen when an authenticated session expires during navigation?**

**A.** Handle the server rejection, clear stale session state and redirect to sign-in. If you preserve the intended destination, accept only an approved internal route. Replace the login history entry after success where returning to it would be confusing.

## Important scenario Q&A

**Q. A protected screen flashes private content before redirecting. Where should access be resolved?**

**A.** Enforce authorization at the server data boundary. Show a loading or approved state until identity is known, and test direct navigation and stale sessions.

## [58. Component Lifecycle (Class)](../03-intermediate/58-component-lifecycle-class.md)

**Q1. What are the main lifecycle methods of a class component?**

**A.** Mounting: `constructor`, `static getDerivedStateFromProps`, `render`, `componentDidMount`. Updating: `static getDerivedStateFromProps`, `shouldComponentUpdate`, `render`, `getSnapshotBeforeUpdate`, `componentDidUpdate`. Unmounting: `componentWillUnmount`. Error handling: `static getDerivedStateFromError` and `componentDidCatch`.

**Q2. Why must `render()` be pure?**

**A.** React may call `render()` several times (and in StrictMode it calls it twice in development) before it commits anything. If `render()` starts timers, makes network calls, or calls `setState`, those side effects can run more often than expected or cause infinite loops. Side effects belong in `componentDidMount` / `componentDidUpdate`.

**Q3. What is the difference between `componentDidMount` and `componentDidUpdate`?**

**A.** `componentDidMount` runs once, after the first successful commit. `componentDidUpdate` runs after every re-render that is not the first one. To react only to a specific change, compare `prevProps` with `this.props` inside `componentDidUpdate`, otherwise you may create an update loop.

**Q4. What does `getDerivedStateFromProps` do and why is it static?**

**A.** It returns a partial state object (or `null`) from props before every render, so state can be derived from props. It is static because React calls it without a component instance; it therefore cannot read `this`. Use it rarely, because most derived data is better computed during render.

**Q5. Why is `getSnapshotBeforeUpdate` useful?**

**A.** It runs after render but before the DOM is changed, so it can read the current DOM (for example the scroll position). Its return value is passed to `componentDidUpdate` as the third argument, letting you restore the same scroll position after new content appears, as in a chat list.

**Q6. Tricky interview question**

```jsx
import React from 'react';
import { createRoot } from 'react-dom/client';

class Counter extends React.Component {
  state = { count: 0 };                          // starts at 0

  componentDidMount() {
    console.log('mount, count =', this.state.count);     // reads 0
    this.setState({ count: this.state.count + 1 });      // reads 0 → will set 1
    this.setState({ count: this.state.count + 1 });      // ALSO reads 0 → will set 1 (not 2!)
  }

  componentDidUpdate() {
    console.log('update, count =', this.state.count);    // runs after the batched re-render
  }

  render() {
    console.log('render, count =', this.state.count);
    return <p>{this.state.count}</p>;
  }
}

createRoot(document.getElementById('root')).render(<Counter />);
```

**A.** The output is, in order:
```
render, count = 0
mount, count = 0
render, count = 1
update, count = 1
```
Both `setState` calls are batched and both read `this.state.count` while it is still `0`, so the final value is `1`, not `2`. React does one re-render with the merged result. The fix is the functional form: `this.setState(prev => ({ count: prev.count + 1 }))`, which receives the latest state each time and gives `2`.

## [58. React.memo — Component Memoization](../03-intermediate/58-react-memo.md)

**Q1. What is React.memo and how does it work?**

**A.** `React.memo(Component)` wraps a component in memoization. When the parent re-renders, React checks if the memoized component's props changed using `Object.is` (shallow comparison). If props are the same, the previous render output is reused — the component function is not called. If any prop changed, it re-renders normally. It's a performance optimization — not a semantic change.

**Q2. What is the difference between React.memo and useMemo?**

**A.** `React.memo` memoizes a **component** — skips re-rendering if props unchanged. `useMemo` memoizes a **value** (result of a function) — skips recomputation if deps unchanged. They work together: use `useMemo` to create stable object props and `useCallback` to create stable function props, then pass them to `memo()`'d children.

**Q3. Why does React.memo fail when passing inline functions/objects?**

**A.** `React.memo` uses `Object.is` for prop comparison. `Object.is({a:1}, {a:1})` → `false` (different object references). An inline function or object literal creates a NEW reference on every render, so memo always sees "new props" and re-renders. Fix: use `useMemo` for objects, `useCallback` for functions, or move the value outside the component.

**Q4. What is the custom comparator function in React.memo?**

**A.** `React.memo(Component, areEqual)` accepts an optional second argument — a function `(prevProps, nextProps) => boolean`. Return `true` to skip re-render (props considered equal), `false` to re-render. Unlike `shouldComponentUpdate` in class components (return false to update, true to skip), here `true` = skip, `false` = update. Use sparingly — complex comparators are hard to maintain and easy to get wrong.

**Q5. Does React.memo prevent re-renders triggered by state or context changes?**

**A.** No — `React.memo` only prevents re-renders from PROP changes. If the component calls `useState` internally and state changes, it re-renders. If it subscribes to a `useContext`, it re-renders when context changes. `memo` only stops parent-triggered re-renders when props are the same.

**Q6. Tricky interview question**

```jsx
const Child = memo(function Child({ items }) {
  console.log('Child rendered');
  return <ul>{items.map(i => <li key={i}>{i}</li>)}</ul>;
});

function Parent() {
  const [count, setCount] = useState(0);
  const items = ['a', 'b', 'c']; // defined inside Parent!

  return (
    <div>
      <button onClick={() => setCount(c => c + 1)}>{count}</button>
      <Child items={items} />
    </div>
  );
}
// Does "Child rendered" log every time you click the button?
```

**A.** Yes, every click. `items` is a new array on every render (new reference). `React.memo` does a shallow comparison — `oldItems !== newItems` (different objects) → re-renders. Fix: move `items` outside Parent, or use `useMemo(() => ['a', 'b', 'c'], [])`.

## [59. Component Lifecycle (Functional)](../03-intermediate/59-component-lifecycle-functional.md)

**Q1. How do you replace `componentDidMount`, `componentDidUpdate` and `componentWillUnmount` with hooks?**

**A.** Use `useEffect`. An effect with `[]` behaves like `componentDidMount` plus `componentWillUnmount` (through its cleanup). An effect with dependencies also runs on updates when those values change, which covers `componentDidUpdate`. The returned cleanup function handles teardown.

**Q2. What is the difference between `useEffect` and `useLayoutEffect`?**

**A.** `useEffect` runs after the browser paints, so it does not block the screen. `useLayoutEffect` runs synchronously after the DOM changes and before paint, so it is right for measuring the layout or fixing position without a visible flicker. Use `useEffect` by default.

**Q3. Why do we need cleanup functions?**

**A.** Without them, subscriptions, timers and requests keep running after the component changed or was removed. The cleanup runs before the next effect and on unmount, so each effect only leaves behind what it created.

**Q4. Can an effect be `async`?**

**A.** No, the callback itself must not return a Promise, because React expects either nothing or a cleanup function. Define an `async` function inside the effect and call it.

**Q5. Does `useEffect` run on the server?**

**A.** No. Effects run only in the browser after commit. Server rendering (SSR) renders the initial HTML but does not run effects, so browser-only APIs such as `window` or `localStorage` are safe to use inside effects, not during render.

**Q6. Tricky interview question**

```jsx
import { useState, useEffect } from 'react';
import { createRoot } from 'react-dom/client';

function Demo() {
  const [count, setCount] = useState(0);         // count is 0 in the first render
  console.log('render', count);                  // logs once per render

  useEffect(() => {                              // empty deps: effect is created ONCE, in the first render
    const id = setTimeout(() => {
      setCount(count + 1);                       // "count" is the stale 0 captured by this closure
      setCount(count + 1);                       // same stale 0 → both calls set 1
      console.log('timeout sees count =', count); // still 0, because this closure never changes
    }, 0);
    return () => clearTimeout(id);               // cleanup for the timer
  }, []);                                        // empty deps = never re-created

  return <p>{count}</p>;
}

createRoot(document.getElementById('root')).render(<Demo />);
```

**A.** The output is:
```
render 0
timeout sees count = 0
render 1
```
The effect was created during the first render, so its callback closes over `count = 0` and never sees later values. Both `setCount(count + 1)` calls therefore set `1`. React batches them into one re-render, so the component shows `1` once. The `console.log` in the timeout runs before that re-render happens, so it still prints `0`. The fix is the functional update `setCount(c => c + 1)`, or adding `count` to the dependency array.

## [60. Props Drilling Problem](../03-intermediate/60-props-drilling-problem.md)

**Q1. What is props drilling?**

**A.** Passing data from a top component to a deeply nested child through intermediate components that do not use the data. Each middle component must accept the prop and forward it.

**Q2. Why is props drilling a problem?**

**A.** It couples middle components to data they do not need, makes refactoring harder (renaming a prop changes many files), adds visual noise, and can cause unnecessary re-renders when pass-through components are not memoized.

**Q3. Is props drilling always bad?**

**A.** No. For two or three levels, explicit props are the clearest and most testable way to share data. React's one-way data flow is a feature. It becomes a problem only when many levels just forward the same value.

**Q4. What are the common solutions?**

**A.** Component composition (passing components or `children` directly, topic 62), React Context (topic 61), state libraries such as Redux Toolkit, Zustand or Jotai for app-wide state, and moving state closer to where it is used.

**Q5. How does props drilling interact with React.memo?**

**A.** A memoized child skips re-rendering only when its props are equal. If a middle component passes an inline object or arrow function, the reference changes on every parent render and memo stops working. Use `useCallback` and `useMemo` to keep those references stable.

**Q6. Tricky interview question**

```jsx
import { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';

function Leaf({ theme }) {                       // Leaf only needs "theme"
  console.log('Leaf render', theme);
  return <p>{theme}</p>;
}

function Middle(props) {                         // Middle does NOT use any prop, it just spreads them
  console.log('Middle render');
  return <Leaf {...props} />;                    // forwards everything
}

function App() {
  const [, setCount] = useState(0);              // state that Middle and Leaf never read
  useEffect(() => { setCount(1); }, []);         // parent re-renders once, after mount
  return <Middle theme="dark" />;                // same props every time
}

createRoot(document.getElementById('root')).render(<App />);
```

**A.** The output is:
```
Middle render
Leaf render dark
Middle render
Leaf render dark
```
`Leaf` receives the same `theme="dark"` both times, yet it still re-renders. Only `App` changed state, but `Middle` is not memoized, so React re-renders it and creates a new `<Leaf>` element. The new element is a new object, so `Leaf` renders again. Props drilling makes unrelated components re-run; wrapping `Middle` in `React.memo` (or moving the state lower) would stop the second render.

## [61. Context API Solution](../03-intermediate/61-context-api-solution.md)

**Q1. What does `createContext` return, and what is the default value for?**

**A.** It returns a Context object with `Provider` and `Consumer` properties. The default value is used only when a component reads the context with no Provider above it. It is not the value used when a Provider exists without a value prop (that gives `undefined`).

**Q2. How do you read a context value in a function component?**

**A.** With `const value = useContext(MyContext)`. The component re-renders whenever the nearest provider's value changes.

**Q3. Does Context replace Redux?**

**A.** Context is a delivery mechanism, not a state manager. It passes values, but there is no built-in selector, middleware or devtools. For frequently changing, large or complex state, a store library (Redux Toolkit, Zustand, Jotai) with selectors is usually better. Context is ideal for stable values such as theme, locale or the current user.

**Q4. Why does a context value change re-render many components?**

**A.** React compares the provider's `value` with `Object.is`. When it changes, every component that called `useContext` for that context is re-rendered, even if it reads only one field. Memoizing the value and splitting contexts reduce this cost.

**Q5. How do you use Context in Next.js App Router?**

**A.** `createContext` and `useState` need client-side JavaScript, so the provider must be a Client Component (`'use client'`). Create a providers file with `'use client'`, and import it into the Server Component `app/layout.jsx`. Server Components can render Client Components, so the provider wraps `children` as usual.

**Q6. Tricky interview question**

```jsx
import { createContext, useContext, useEffect, useReducer, memo } from 'react';
import { createRoot } from 'react-dom/client';

const CountCtx = createContext({ n: 0 });        // default value, not used below (there is a Provider)

function Reader() {                               // consumes the context
  const { n } = useContext(CountCtx);
  console.log('Reader render, n =', n);
  return null;
}

const MemoWrapper = memo(function MemoWrapper() { // memo: skips re-render when props are equal
  console.log('MemoWrapper render');
  return <Reader />;                              // Reader is created inside MemoWrapper
});

function App() {
  const [, force] = useReducer(x => x + 1, 0);   // used to force App to re-render once
  useEffect(() => { force(); }, []);             // runs once after mount
  return (
    <CountCtx.Provider value={{ n: 1 }}>        {/* NEW object on every App render */}
      <MemoWrapper />                            {/* no props → memo compares {} with {} → equal */}
    </CountCtx.Provider>
  );
}

createRoot(document.getElementById('root')).render(<App />);
```

**A.** The output is:
```
MemoWrapper render
Reader render, n = 1
Reader render, n = 1
```
On the second App render, `MemoWrapper` is skipped by `memo`, so its function does not run and `MemoWrapper render` is not printed again. However, the Provider's `value` is a new object (`{ n: 1 }` is recreated), so `Object.is` detects a change and React re-renders every consumer of the context, even one that sits inside a memoized component. `memo` controls props, not context subscriptions. The fix is to hoist the value to a stable reference (for example with `useMemo`), after which `Reader` logs only once.

## [62. Component Composition](../03-intermediate/62-component-composition.md)

**Q1. What is component composition?**

**A.** Building UI by combining components and passing content into them through `children` and props that hold elements (slots). The container defines the structure, the caller decides the content.

**Q2. Why does React prefer composition over inheritance?**

**A.** Inheritance couples a child class to the internals of its parent and gets hard to manage with many variations. Composition uses plain functions and props, so each part is independent, easy to test and easy to rearrange. React's documentation explicitly recommends it.

**Q3. What is the difference between `children` and a named slot prop?**

**A.** `children` is the content placed between the opening and closing tags. A named prop such as `footer` is a labeled slot. Use `children` for the main content and named props when the component has several distinct places for content.

**Q4. What are compound components?**

**A.** A group of components that work together and share state, usually through context. The root holds the state (for example, the active tab) and the parts (`Tabs.Tab`, `Tabs.Panel`) read it. The caller writes a clear, declarative tree, and internal wiring stays hidden.

**Q5. Why must you avoid defining a component inside another component?**

**A.** Each render creates a new function object, which React treats as a different component type. React then unmounts and remounts the subtree, which resets all of its state and DOM. Define components at module level.

**Q6. Tricky interview question**

```jsx
import { useState, useEffect } from 'react';
import { createRoot } from 'react-dom/client';

function App() {
  const [n, setN] = useState(0);                   // parent state

  function Label() {                               // defined INSIDE App → new type each render
    const [clicks, setClicks] = useState(0);       // Label's own state
    console.log('Label render, clicks =', clicks);
    useEffect(() => { setClicks(5); }, []);        // Label sets clicks to 5 after mount
    return <p>{clicks}</p>;
  }

  useEffect(() => { setN(1); }, []);               // App re-renders once after mount
  return <div><Label /></div>;
}

createRoot(document.getElementById('root')).render(<App />);
```

**A.** The output is:
```
Label render, clicks = 0
Label render, clicks = 0
Label render, clicks = 5
```
After the first commit, two updates are queued: the first `Label`'s `setClicks(5)` and `App`'s `setN(1)`. When `App` re-renders, `Label` is a new function object, so React sees a different component type. It unmounts the old `Label` (discarding its `clicks = 5` update together with its state) and mounts a fresh one. That fresh instance renders with `clicks = 0` (the second line), then its own mount effect runs `setClicks(5)` and it renders `5` (the third line). The state loss is caused by defining the component inside the parent. Moving `Label` to module level keeps the same instance, so the output would be `0` then `5` with only one `0` line.

## [63. Children Prop](../03-intermediate/63-children-prop.md)

**Q1. What is `props.children`?**

**A.** It is the prop that holds the JSX placed between a component's opening and closing tags. It can be a single element, a string, an array of elements, or `undefined`.

**Q2. How is `children` different when there is one child versus many?**

**A.** With one child it is that child itself (an element or a string). With many children it is an array. This is why calling `.map` directly on `children` can fail, and `Children.toArray` is the safe way to loop.

**Q3. What do `Children.map`, `Children.count`, `Children.toArray` and `Children.only` do?**

**A.** `Children.map` maps over children and flattens nested arrays, `count` counts child slots (including null and false), `toArray` returns a flat array of renderable children with null and booleans removed, and `only` returns the single child or throws if there is not exactly one element.

**Q4. How do you check the type of a child?**

**A.** Check `isValidElement(child)` first, then compare `child.type` with the component you expect (for example `child.type === Item`). This is useful for allowing only specific children.

**Q5. Is `React.Children` still recommended in React 19?**

**A.** Yes, the helpers still exist and work. However, most modern code avoids inspecting children, because a component that needs variations should accept explicit props or named slots. Use `Children` mainly for libraries such as tabs, menus, or tooltips that need to wrap or validate child elements.

**Q6. Tricky interview question**

```jsx
import { Children } from 'react';
import { createRoot } from 'react-dom/client';

function Wrapper({ children }) {
  console.log('props.children  =', Array.isArray(children) ? 'array' : typeof children);
  console.log('Children.count  =', Children.count(children));
  console.log('toArray length  =', Children.toArray(children).length);
  return <div>{children}</div>;
}

createRoot(document.getElementById('root')).render(
  <Wrapper>
    {false}
    {null}
    <span>hello</span>
  </Wrapper>
);
```

**A.** The output is:
```
props.children  = array
Children.count  = 3
toArray length  = 1
```
`children` is an array `[false, null, <span>]` because there are three expressions between the tags. `Children.count` counts every child slot, including `null` and `false`, so it returns `3`. `Children.toArray` removes `null`, `undefined` and booleans and returns only renderable children, so its length is `1`. Use `toArray` when you want the real items, and `count` only when you need the raw number of slots.

## [64. Render Props Pattern](../03-intermediate/64-render-props-pattern.md)

**Q1. What is a render prop?**

**A.** A prop whose value is a function that returns React elements. The component that owns the logic calls the function with its internal data, so the caller controls the output.

**Q2. What problem do render props solve?**

**A.** They share logic between components without duplicating code and without hard-coding the UI. The owner handles data and behavior, and each caller decides how to draw it.

**Q3. Why are render props less common now?**

**A.** Custom hooks (`useState`, `useEffect`, your own `useXyz`) share the same logic more directly, without an extra layer in the component tree and without nested callback syntax. Render props are still valid and are used by some libraries (for example, Formik and React Router older APIs), but hooks are the modern default.

**Q4. What is the difference between `render` and `children` as a function?**

**A.** Both are just props that receive a function. `render` is an explicit name, which makes the intent clear. `children` as a function is shorter and reads like JSX, but it can confuse readers if the component also accepts normal children.

**Q5. How do render props interact with `React.memo`?**

**A.** `memo` compares props shallowly, so a new inline function on every render breaks memoization. Keep the function reference stable with a module-level definition or `useCallback`.

**Q6. Tricky interview question**

```jsx
import { memo, useEffect, useReducer } from 'react';
import { createRoot } from 'react-dom/client';

const Clock = memo(function Clock({ render }) {  // memo: skip re-render when props are equal
  console.log('Clock render');                  // logs each time Clock actually runs
  return render(1);                             // call the render prop
});

function Parent() {
  const [, force] = useReducer(x => x + 1, 0); // used to force Parent to render again
  useEffect(() => { force(); }, []);           // Parent re-renders once after mount
  return <Clock render={(v) => <p>{v}</p>} />; // NEW arrow function on every Parent render
}

createRoot(document.getElementById('root')).render(<Parent />);
```

**A.** The output is:
```
Clock render
Clock render
```
`React.memo` compares props with a shallow `Object.is` check. On the second `Parent` render the `render` prop is a brand-new arrow function, so the reference differs, and `memo` lets `Clock` run again. The output is the same whether or not the render prop changes meaning, because only its identity matters to `memo`. If you move the function to module level (`const renderOne = v => <p>{v}</p>`), `Clock render` is printed only once, because the reference is stable and `memo` skips the second render.

## [65. Higher Order Components (HOC)](../03-intermediate/65-higher-order-components-hoc.md)

**Q1. What is a Higher Order Component?**

**A.** A function that takes a component and returns a new component with extra behavior. The original component is not modified. The pattern is `const Enhanced = withSomething(Component)`.

**Q2. Why must an HOC forward props?**

**A.** The wrapped component still needs the props that the caller passed. An HOC adds its own props or behavior, but it must spread the rest (`{...props}`), or the original component loses its data.

**Q3. What is the problem with refs and HOCs?**

**A.** `ref` is not a normal prop; React does not pass it to a function component. An HOC that wraps a component needs `forwardRef` to pass the ref through to the inner DOM node or component. Without it, `ref.current` stays `null`.

**Q4. Why set `displayName` on an HOC?**

**A.** Wrapped components all appear with the same inner name in React DevTools. Setting `displayName` (for example `withAuth(Dashboard)`) makes the component tree readable when debugging.

**Q5. What are the trade-offs of HOCs compared with hooks?**

**A.** HOCs add extra layers to the component tree, can cause prop name collisions, and make types harder to write. Hooks share logic without wrapper layers. HOCs are still useful for route guards, error boundary wrappers (which must be classes) and wrapping third-party components. Topic 66 compares both in detail.

**Q6. Tricky interview question**

```jsx
import { createRoot } from 'react-dom/client';

// HOC that injects a "user" prop
function withUser(WrappedComponent) {
  return function WithUser(props) {
    const currentUser = { name: 'Injected' };    // value the HOC wants to provide
    return <WrappedComponent {...props} user={currentUser} />; // HOC prop comes AFTER spread
  };
}

function Profile({ user }) {                      // shows whatever "user" it receives
  return <p>{user.name}</p>;
}

const Enhanced = withUser(Profile);

createRoot(document.getElementById('root')).render(
  <Enhanced user={{ name: 'Caller' }} />          // the caller also passes "user"
);
```

**A.** The output is `<p>Injected</p>`.
The HOC writes `user={currentUser}` after `{...props}`. In JSX, later props override earlier ones with the same name. So the caller's `user` (`Caller`) is overwritten by the HOC's value (`Injected`). If the HOC wrote `<WrappedComponent user={currentUser} {...props} />` instead, the caller's value would win and the output would be `<p>Caller</p>`. Decide the precedence on purpose: put the HOC's value first when the caller must not override it, or put the spread first when the caller should be able to override the default.

## [66. HOC vs Custom Hooks](../03-intermediate/66-hoc-vs-custom-hooks.md)

**Q1. What is the main difference between an HOC and a custom hook?**

**A.** An HOC wraps a component and adds props or a layer to the tree. A custom hook is called inside a component and returns values, without adding a component layer.

**Q2. Can custom hooks share state between components?**

**A.** No. Each call to a custom hook creates its own state. To share state, use Context or a store (topic 61), and the hook can read from that shared source.

**Q3. What are the rules of hooks?**

**A.** Call hooks only at the top level of a function component or another custom hook (not inside loops, conditions or nested functions), and only from React function components or custom hooks. Naming with the `use` prefix lets the ESLint plugin check these rules.

**Q4. When is an HOC still the better choice?**

**A.** When you must wrap a whole component (route guards, layout wrappers), when you cannot change the component's code, or when you need to change what is rendered rather than what data is available. Error boundaries must be classes and cannot be hooks.

**Q5. How can a custom hook and an HOC work together?**

**A.** Put the logic in a hook (for example `useMediaQuery`) so it is testable, then create an HOC that calls the hook and decides what to render (for example hiding a component on desktop). This keeps the logic reusable and the wrapper small.

**Q6. Tricky interview question**

```jsx
import { useState, useEffect } from 'react';
import { createRoot } from 'react-dom/client';

function useCounter() {                          // custom hook with its own state
  const [n, setN] = useState(0);                 // each call creates a SEPARATE state slot
  return [n, () => setN(x => x + 1)];            // return value and an increment function
}

function App() {
  const [a, incA] = useCounter();                // first call: state A
  const [b, incB] = useCounter();                // second call: state B (independent)

  useEffect(() => {
    incA();                                      // increase A twice
    incA();
  }, []);                                        // runs once after mount

  console.log(a, b);                             // prints the values on each render
  return <p>{a} and {b}</p>;
}

createRoot(document.getElementById('root')).render(<App />);
```

**A.** The output is:
```
0 0
2 0
```
Custom hooks share **logic**, not **state**. Each call to `useCounter()` creates its own `useState`, so `a` and `b` are independent. The effect increments `a` twice and never touches `b`, so the first render logs `0 0` and the re-render logs `2 0`. Two hooks calls in one component give two separate state slots, the same way two HOC-wrapped components would each have their own state.

## [67. React Portals](../03-intermediate/67-react-portals.md)

**Q1. What is a React portal?**

**A.** A way to render children into a different DOM node with `createPortal(children, domNode)`, while the component stays in its place in the React tree. Props, state, context and React events keep working as usual.

**Q2. Why do modals and tooltips use portals?**

**A.** They need to escape parent containers that clip content (`overflow: hidden`), create stacking contexts (`z-index`), or change layout. Rendering them into `document.body` avoids those problems.

**Q3. Does an event inside a portal bubble to the React parent?**

**A.** Yes. React events bubble through the React component tree, not the DOM tree. A click inside a portal calls the `onClick` of its React ancestors, even when the DOM node is elsewhere.

**Q4. What happens to a portal during server-side rendering?**

**A.** The server has no `document` object, so `createPortal` with `document.body` cannot run there. Create the portal only in the browser, for example after mount in `useEffect`, or return `null` when `typeof document === 'undefined'`.

**Q5. Are portals a good fit for Next.js App Router?**

**A.** Yes, in a Client Component (`'use client'`). The Server Component renders the page, and the portal runs in the browser after hydration. Keep the `document` access inside an effect or a client-only guard.

**Q6. Tricky interview question**

```jsx
import { createPortal } from 'react-dom';
import { createRoot } from 'react-dom/client';

function App() {
  return (
    <div onClick={() => console.log('parent div clicked')}>      {/* React parent of the portal */}
      <p>Page content</p>
      {createPortal(
        <button onClick={() => console.log('button clicked')}>Open</button>, // inside the portal
        document.body                                                         // outside the div in the DOM
      )}
    </div>
  );
}

createRoot(document.getElementById('root')).render(<App />);

// Simulate a user click on the portal button after the first render
setTimeout(() => document.querySelector('button').click(), 50);
```

**A.** The output is:
```
button clicked
parent div clicked
```
In the DOM the button lives in `document.body`, outside the `div`. React, however, attaches its event handling at the root and dispatches synthetic events through the **React tree**. The portal's React parent is the `div`, so the click bubbles to the `div`'s `onClick` even though the DOM node is not inside it. Native listeners such as `div.addEventListener('click', …)` would not see this click, because they follow the real DOM tree.

## [68. Error Boundaries](../03-intermediate/68-error-boundaries.md)

**Q1. Error Boundary क्या है और किस प्रकार का component होता है?**

**A.** Error Boundary एक class component है जो अपने children के render, lifecycle methods और constructors में आने वाले errors पकड़ता है और fallback UI दिखाता है। इसमें `static getDerivedStateFromError` (state update के लिए) और `componentDidCatch` (logging के लिए) होते हैं। Hooks से अभी इसका direct equivalent नहीं है।

**Q2. Error Boundary क्या नहीं पकड़ती?**

**A.** Event handlers (`onClick`) के errors, async code (`setTimeout`, promises, `async` functions) के errors, server-side rendering errors (कुछ हद तक), और खुद Error Boundary के अंदर के errors। इन्हें `try/catch` या `.catch()` से handle करना होता है।

**Q3. `getDerivedStateFromError` और `componentDidCatch` में क्या अंतर है?**

**A.** `getDerivedStateFromError(error)` render phase में चलता है और सिर्फ नया state return करता है, इसमें side effects नहीं होने चाहिए। `componentDidCatch(error, info)` commit phase में चलता है, इसलिए यहां logging या API call (जैसे Sentry को भेजना) सुरक्षित है।

**Q4. Error Boundary को कहां रखें?**

**A.** Granular तरीके से — हर स्वतंत्र section (feed, sidebar, widget) पर अलग boundary। एक root boundary से पूरी app एक fallback पर चली जाती है। Route level पर Next.js `error.js` हर segment की boundary होती है।

**Q5. Next.js App Router में error handling कैसे होती है?**

**A.** `error.js` (Client Component) उस route segment के children के errors पकड़ता है और `error` व `reset` props देता है। `reset()` से segment फिर से render होता है। Root layout के errors के लिए `global-error.js` होता है।

**Q6. Tricky interview question**

```jsx
import { Component } from 'react';

class Boundary extends Component {
  state = { caught: null };                    // शुरू में कोई error नहीं
  static getDerivedStateFromError(error) {
    return { caught: error.message };          // error का message state में
  }
  render() {
    return this.state.caught
      ? <p>Caught: {this.state.caught}</p>     // fallback
      : this.props.children;                   // normal children
  }
}

function Bomb() {
  throw new Error('boom');                     // render-time error
}

function Clicky() {
  const handle = () => { throw new Error('click'); }; // event handler error
  return <button onClick={handle}>Click me</button>;
}

export default function App() {
  return (
    <div>
      <Boundary><Bomb /></Boundary>            {/* Boundary 1 */}
      <Boundary><Clicky /></Boundary>          {/* Boundary 2 */}
    </div>
  );
}
// Question: Initially क्या दिखेगा? Button click करने पर क्या होगा?
```

**A.** शुरू में पहले boundary का `Bomb` throw करता है, इसलिए वहां `Caught: boom` दिखता है। दूसरा boundary ठीक है, तो `Click me` button दिखता है। Button click करने पर `handle` throw करता है, लेकिन यह error **event handler** में हुआ है, render में नहीं। Error Boundary event handlers के errors नहीं पकड़ती, इसलिए boundary कुछ नहीं करती, button वैसा ही रहता है और error सिर्फ console में uncaught error के रूप में जाता है। Boundaries render, lifecycle methods और constructors के errors पकड़ती हैं — events, `setTimeout` और promises के errors नहीं।

## [69. Suspense + lazy loading](../03-intermediate/69-suspense-and-lazy-loading.md)

**Q1. `React.lazy` और `Suspense` कैसे काम करते हैं?**

**A.** `lazy(() => import(...))` component को on-demand load करता है। जब component पहली बार render होता है और module तैयार नहीं है, तो वह suspend करता है। नज़दीकी `<Suspense fallback>` तब तक fallback दिखाता है जब तक module आ न जाए, फिर React दोबारा render करता है।

**Q2. `lazy` component default export ही क्यों चाहिए?**

**A.** `React.lazy` की API अपेक्षा करती है कि import का resolved value `{ default: Component }` के रूप में हो। इसलिए `import('./X')` में `export default` होना चाहिए, या factory में `.then(m => ({ default: m.Named }))` से map करना होगा।

**Q3. Suspense सिर्फ lazy components के लिए है?**

**A.** नहीं। React 18 से Suspense data fetching के लिए भी है, पर इसके लिए data को Suspense-compatible तरीके से लाना होता है, जैसे Next.js के Server Components, React 19 का `use(promise)`, या Relay। Plain `useEffect` + `fetch` Suspense को trigger नहीं करता।

**Q4. `useTransition` के साथ Suspense क्यों use होता है?**

**A.** Tab या route बदलते समय अगर नया content suspend करे, तो बिना transition के पुराना UI हटकर fallback दिखता है। `startTransition` से update non-urgent हो जाता है और React पुराना UI बनाए रखता है, जब तक नया तैयार न हो।

**Q5. Lazy loading का सबसे बड़ा trade-off क्या है?**

**A.** पहली बार उस component पर पहुंचने पर network delay और fallback दिखता है। इसे कम करने के लिए preload (hover या idle पर `import()` call करना) और सही जगह पर boundaries रखना ज़रूरी है। Critical above-the-fold UI को lazy नहीं करना चाहिए।

**Q6. Tricky interview question**

```jsx
import { lazy, Suspense, useState } from 'react';

// Child.js: export default function Child() { return <input />; }

export default function App() {
  const [count, setCount] = useState(0);
  // lazy() को RENDER के अंदर call किया गया है
  const Child = lazy(() => {
    console.log('loading');                 // factory कितनी बार चलती है?
    return import('./Child');
  });

  return (
    <div>
      <button onClick={() => setCount(c => c + 1)}>Clicked {count}</button>
      <Suspense fallback={<p>...</p>}>
        <Child />                           {/* Child के <input /> में user text type करे, फिर button दबाए */}
      </Suspense>
    </div>
  );
}
// Question: हर button click पर क्या होगा? Input का text बचेगा?
```

**A.** हर click पर App दोबारा render होता है और `lazy()` को फिर से call करता है, यानी `Child` एक **नया component type** बन जाता है। React type की पहचान से component को same मानता है, इसलिए नए type के कारण वह पुराने `Child` को unmount करके नया mount करता है। इसका मतलब: (1) `loading` console में हर click पर दिखेगा (पहली बार के अलावा भी), (2) `<input />` का text खो जाएगा क्योंकि उसका state reset हो गया, और (3) नया lazy component फिर से suspend कर सकता है, जिससे fallback दिखता है। Fix यह है कि `lazy()` को module scope में रखो, तब factory सिर्फ एक बार चलेगा।

## [70. Code Splitting in React](../03-intermediate/70-code-splitting-in-react.md)

**Q1. Code splitting क्या है और इसका मुख्य फायदा क्या है?**

**A.** Bundle को छोटे chunks में बांटना, ताकि initial load पर सिर्फ ज़रूरी code download हो। इससे first load time, Time to Interactive और bandwidth बचती है।

**Q2. React में code splitting कैसे होता है?**

**A.** Dynamic `import()` से। `React.lazy(() => import(...))` component-level split देता है, और `next/dynamic` या route-level lazy loading page-level split देता है। Bundler (webpack, Vite, Turbopack) import को अलग file में बनाता है।

**Q3. Route-based और component-based splitting में क्या अंतर है?**

**A.** Route-based splitting में हर page का अलग chunk बनता है (Next.js में automatic)। Component-based splitting में किसी एक heavy component (chart, editor, map) को अलग chunk में रखा जाता है। दोनों को मिलाकर उपयोग करना सबसे अच्छा है।

**Q4. `import()` और `import` में क्या फर्क है?**

**A.** Static `import` build time पर resolve होता है और हमेशा bundle में जाता है। `import()` runtime पर call होता है, एक Promise लौटाता है, और इसी से bundler एक अलग chunk बनाता है।

**Q5. Code splitting के बाद performance कैसे जांचें?**

**A.** `next build` का output (route size और First Load JS), webpack-bundle-analyzer या `rollup-plugin-visualizer`, और Chrome DevTools की Coverage और Network tab से chunk sizes और load timing देखें।

**Q6. Tricky interview question**

```jsx
// utils.js
export const formatPrice = (p) => `₹${p}`;

// Page.js
import { formatPrice } from './utils';         // static import
const Heavy = lazy(() => import('./utils'));   // dynamic import, SAME file

export default function Page() {
  return <p>{formatPrice(100)}</p>;
}
// Question: क्या `utils.js` अलग chunk में जाएगा? और क्या dynamic import वाला
// `Heavy` कोई फायदा देगा?
```

**A.** नहीं, `utils.js` अलग chunk में नहीं जाएगा। `Page.js` उसे static `import` से पहले से use कर रहा है, इसलिए वह main bundle में होगा। Bundler dynamic import वाला हिस्सा तभी split कर सकता है जब वह module कहीं और static रूप से use न हो। इसलिए `Heavy` के लिए कोई अलग download नहीं होगा, वह module पहले से main bundle में है। Lazy तभी फायदा देता है जब module सिर्फ dynamic रूप से import हो। Module के बड़े हिस्से को अलग करने के लिए helper को अलग file में रखो जो page में static import न हो, या heavy code को सिर्फ lazy path से use करो।

## [72. When to use React.memo](../03-intermediate/72-when-to-use-reactmemo.md)

**Q1. `React.memo` कब लगाना चाहिए?**

**A.** जब Profiler में कोई component बार-बार render हो रहा हो, उसका render महंगा हो, और उसके props ज़्यादातर stable हों (primitives या memoized objects/functions)। अंदाज़े से नहीं, measurement के आधार पर।

**Q2. React Compiler के आने के बाद manual memo की ज़रूरत है?**

**A.** React Compiler (React 19 के साथ) components और hooks के लिए automatic memoization करता है, इसलिए कई मामलों में manual `memo`, `useMemo` और `useCallback` की ज़रूरत कम हो जाती है। फिर भी profiling की ज़रूरत है और Compiler सभी code पर लागू नहीं होता, इसलिए पुरानी codebase में memo का ज्ञान ज़रूरी है।

**Q3. `memo` के साथ `useMemo`/`useCallback` क्यों ज़रूरी हैं?**

**A.** `memo` props की reference equality देखता है। Parent हर render पर नया object या function बनाए, तो memo हमेशा "props बदले" मानेगा। `useMemo` और `useCallback` से reference स्थिर रहता है।

**Q4. Memo लगाने का नुकसान क्या है?**

**A.** हर render पर props की comparison का cost होता है, code में complexity बढ़ती है, और stale props या बग्स का खतरा रहता है। अगर component हमेशा props बदलने से re-render होता है, तो memo सिर्फ overhead जोड़ता है।

**Q5. कैसे पता करें कि memo ने काम किया?**

**A.** React DevTools Profiler में पहले और बाद में recording compare करो। "Why did this render?" option से देखो कि render कम हुए या नहीं, और commit time (ms) घटा या नहीं। बिना measurement के "लगता है तेज़ हुआ" मत मानो।

**Q6. Tricky interview question**

```jsx
import { memo, useState } from 'react';

const Heavy = memo(function Heavy({ data }) {
  console.log('Heavy render');                     // कितनी बार चलेगा?
  return <p>{data.value}</p>;
});

export default function App() {
  const [n, setN] = useState(0);                   // counter
  const [text, setText] = useState('');            // input text (alag state)
  const data = { value: 'fixed' };                 // हर render पर नया object!

  return (
    <div>
      <button onClick={() => setN(n + 1)}>{n}</button>
      <input value={text} onChange={e => setText(e.target.value)} />
      <Heavy data={data} />
    </div>
  );
}
// Question: Typing करने (text बदलने) पर "Heavy render" कितनी बार log होगा?
// और counter button दबाने पर?
```

**A.** हर बार जब `text` या `n` बदलता है, `App` दोबारा render होता है। `data` एक **नया object** है, जो हर render पर बनता है। `memo` shallow `Object.is` से compare करता है: `oldData !== newData`, इसलिए `Heavy` हर keystroke और हर button click पर re-render होगा। Memo "fixed" value की वजह से skip नहीं करेगा, क्योंकि value से नहीं, reference से compare होता है। Fix: `data` को module scope पर रखो (`const DATA = { value: 'fixed' }` बाहर) या `useMemo(() => ({ value: 'fixed' }), [])` से बनाओ। तब दोनों पर `Heavy` एक बार भी re-render नहीं करेगा।

## [73. Reconciliation — How React Diffs](../03-intermediate/73-reconciliation-how-react-diffs.md)

**Q1. Reconciliation क्या है?**

**A.** React का वह algorithm जो पिछले और नए element tree की तुलना करके सबसे कम DOM बदलाव तय करता है। यह element type, key और position देखता है।

**Q2. React दो elements को "same" कब मानता है?**

**A.** Same position पर, same type (जैसे `div` और `div`, या एक ही component function), और lists में same key। Type या key अलग हो तो React पूरा subtree नया बनाता है।

**Q3. Fiber क्या है?**

**A.** Fiber React का internal data structure है, हर element/component के लिए एक node, जिसमें child, sibling और return pointers होते हैं। Fiber से React work को टुकड़ों में कर सकता है, रोक सकता है और प्राथमिकता तय कर सकता है। React दो fiber trees रखता है: current (स्क्रीन पर) और work-in-progress (अगला)।

**Q4. Render phase और commit phase में क्या फर्क है?**

**A.** Render phase में components चलते हैं और नया tree बनता है, यह pure होना चाहिए और रोका जा सकता है। Commit phase में DOM बदलता है और effects चलते हैं, यह synchronous और अटल होता है।

**Q5. List में index को key बनाना क्यों खतरनाक है?**

**A.** Index key से React reorder, insert या delete में items को गलत पहचानता है। Row का local state (जैसे input text) अगले item पर चला जाता है। Stable और unique id (जैसे database id) का इस्तेमाल करो।

**Q6. Tricky interview question**

```jsx
import { useState } from 'react';

function Child() {
  const [text, setText] = useState('');            // Child का अपना state
  return <input value={text} onChange={e => setText(e.target.value)} />;
}

export default function App() {
  const [showBanner, setShowBanner] = useState(true);
  return (
    <div>
      {showBanner && <p>Welcome!</p>}              {/* slot 0 */}
      <Child />                                    {/* slot 1 */}
      <button onClick={() => setShowBanner(false)}>Banner बंद करो</button>
    </div>
  );
}
// Question: Child के input में "abc" type करने के बाद Banner बंद करो।
// क्या input का text "abc" बचेगा, या खाली हो जाएगा?
```

**A.** Text **बचेगा**, यानी `abc` दिखता रहेगा। `showBanner && <p>` जब `false` होता है तो React उस slot में `false` रखता है, खाली जगह नहीं छोड़ता। यानी `Child` हर render में children के दूसरे position (index 1) पर रहता है। Element type (`Child`) और position दोनों वही हैं, इसलिए reconciliation उसी fiber को reuse करता है और state सुरक्षित रहता है। लोग अक्सर सोचते हैं कि banner हटने से component remount होगा, पर ऐसा नहीं होता। अगर banner को `{showBanner ? <Banner /> : <Other />}` के रूप में बदलते, तब type बदलता और state खो जाता।

## [74. React Keys — Deep Dive](../03-intermediate/74-react-keys-deep-dive.md)

**Q1. Key का मुख्य काम क्या है?**

**A.** Reconciliation में siblings के बीच element की identity तय करना। Key same रहे तो React instance और state reuse करता है। Key बदले तो पुराना instance हटाकर नया बनाता है।

**Q2. Key को component के अंदर prop के रूप में पढ़ा जा सकता है?**

**A.** नहीं। `key` React द्वारा reserved है और props में नहीं जाती। अगर component को id चाहिए, तो उसे अलग नाम से पास करो, जैसे `id={item.id}`।

**Q3. Key कितनी जगह unique होनी चाहिए?**

**A.** सिर्फ उसी parent के siblings के बीच। अलग-अलग lists में same key हो सकती है, कोई problem नहीं।

**Q4. `key` से component को जानबूझकर reset कैसे करते हैं?**

**A.** Key बदल दो। जैसे `<Editor key={docId} />`: docId बदला तो Editor पूरी तरह नया बनता है, और उसका internal state initial values से शुरू होता है। यह "uncontrolled state reset" का सबसे साफ तरीका है।

**Q5. Index key कब ठीक है?**

**A.** जब list static हो (कभी reorder, insert, delete न हो), items में कोई state न हो, और items की संख्या बदलती न हो। Dynamic lists में index key से bugs आते हैं।

**Q6. Tricky interview question**

```jsx
import { useState } from 'react';

function Item({ label }) {
  const [clicks, setClicks] = useState(0);         // हर Item का अपना counter
  return <button onClick={() => setClicks(c => c + 1)}>{label}: {clicks}</button>;
}

export default function App() {
  const [items, setItems] = useState(['A', 'B']);
  return (
    <div>
      <button onClick={() => setItems(['X', ...items])}>X आगे जोड़ो</button>
      {items.map((label, i) => <Item key={i} label={label} />)} {/* index key */}
    </div>
  );
}
// मान लो: पहले "A" पर 2 बार click किया (A: 2, B: 0)।
// फिर "X आगे जोड़ो" दबाया। अब बटन क्या दिखाएंगे?
```

**A.** Screen पर `X: 2`, `A: 0`, `B: 0` दिखेगा। Index keys के कारण React key `0` वाले `Item` को पहचानता है, जिसका state `clicks = 2` था। नया label `X` उसी instance को मिलता है, इसलिए `X: 2` दिखता है। Key `1` वाला instance (state 0) अब label `A` पाता है, तो `A: 0` दिखता है, जबकि असल में `A` के clicks 2 थे। Key `2` नया है, इसलिए `B: 0`। यानी count गलत item पर चला गया। Fix: `key={label}` (unique हो तो) या हर item को stable id दो।

## [75. Controlled Forms — Best Practices](../03-intermediate/75-controlled-forms-best-practices.md)

**Q1. Controlled और uncontrolled input में मुख्य फर्क क्या है?**

**A.** Controlled में value React state से आती है और हर बदलाव `onChange` से state में जाता है। Uncontrolled में value DOM में रहती है, और React उसे ref या FormData से कभी-कभी पढ़ता है।

**Q2. Controlled form के फायदे क्या हैं?**

**A.** Input की value पर पूरा नियंत्रण मिलता है: formatting, validation, reset, dependent fields और disabled logic आसान होते हैं। Data हमेशा state में होता है, इसलिए submit पर सही value मिलती है।

**Q3. Controlled form का नुकसान क्या है?**

**A.** हर keystroke पर component re-render होता है। बड़े forms में यह धीमा हो सकता है। इसके लिए state को छोटे components में बांटो, या React Hook Form जैसे library का उपयोग करो (topic 77)।

**Q4. Derived value को state में क्यों नहीं रखना चाहिए?**

**A.** क्योंकि उसे दूसरी state से गणना करके निकाला जा सकता है। अलग state रखने से दो जगह update करना पड़ता है और वे out-of-sync हो सकते हैं। Single source of truth से बचा जा सकता है।

**Q5. React 19 form actions का controlled forms से क्या संबंध है?**

**A.** `<form action={fn}>` FormData सीधे server या client function को देता है, और सफल submit के बाद uncontrolled inputs अपने-आप reset हो जाते हैं। Controlled inputs के लिए state को खुद reset करना पड़ता है, जैसे `useEffect` या action के result पर।

**Q6. Tricky interview question**

```jsx
import { useState } from 'react';

export default function NameField() {
  const [name, setName] = useState('');
  return (
    <input
      value={name.trim()}                            // trim करके दिखाओ
      onChange={e => setName(e.target.value)}        // state में raw value रखो
    />
  );
}
// Question: User "Aditya" टाइप करता है, फिर space दबाता है, फिर "Ranjan" टाइप करता है।
// Input में अंत में क्या दिखेगा?
```

**A.** Input में `AdityaRanjan` दिखेगा, यानी space गायब होगा। "Aditya " टाइप करने पर state में raw value `"Aditya "` (trailing space के साथ) जाती है। पर render में `value` `name.trim()` है, यानी `"Aditya"`। React controlled input की DOM value को state-derived value पर वापस सेट कर देता है, इसलिए space तुरंत हट जाता है। फिर "Ranjan" जुड़ने पर `"AdityaRanjan"` बनता है। सही तरीका यह है कि `value={name}` रखो, और trim सिर्फ submit या validation पर करो।

## [76. Uncontrolled Forms + useRef](../03-intermediate/76-uncontrolled-forms-and-useref.md)

**Q1. Uncontrolled input क्या है?**

**A.** ऐसा input जिसकी value DOM में रहती है, React state में नहीं। React उसे ref या FormData से submit के समय पढ़ता है। Initial value के लिए `defaultValue` दिया जाता है।

**Q2. `useRef` और `useState` में क्या फर्क है?**

**A.** `useState` बदलने पर component re-render होता है और UI update होता है। `useRef` का `current` बदलने पर re-render नहीं होता, इसलिए इसे DOM nodes, timer ids, या ऐसी values के लिए use करो जो UI पर सीधे नहीं दिखतीं।

**Q3. React 19 में `ref` को लेकर क्या बदला?**

**A.** `ref` अब एक सामान्य prop है, इसलिए function component को `forwardRef` लपेटने की ज़रूरत नहीं पड़ती। Ref callback अब cleanup function भी return कर सकता है।

**Q4. File input controlled क्यों नहीं हो सकता?**

**A.** Browser security की वजह से file input की `value` सिर्फ खाली करने की अनुमति देता है, किसी और value को set करने की नहीं। इसलिए file input हमेशा uncontrolled रहता है, और उसकी file `onChange` में `e.target.files` से पढ़ी जाती है।

**Q5. `FormData` का उपयोग कब करें?**

**A.** जब सारे fields एक साथ चाहिए हों, जैसे submit पर पूरा form। `new FormData(form)` सभी named inputs की values देता है। Multiple values (जैसे checkboxes) के लिए `data.getAll('name')` use होता है।

**Q6. Tricky interview question**

```jsx
import { useState } from 'react';

function Greeting({ name }) {
  return <input defaultValue={name} />;
}

export default function App() {
  const [name, setName] = useState('Ravi');            // initial name
  return (
    <div>
      <Greeting name={name} />
      <button onClick={() => setName('Sneha')}>Sneha करो</button>
    </div>
  );
}
// Step 1: input में user "Amit" टाइप करता है।
// Step 2: "Sneha करो" button दबाया जाता है।
// Question: Input में अब क्या दिखेगा?
```

**A.** Input में `Amit` ही रहेगा, `Sneha` नहीं। `defaultValue` सिर्फ शुरुआती value के लिए है। React `defaultValue` attribute को अपडेट करता है, पर browser का input अपनी दिखती value नहीं बदलता, क्योंकि HTML में value का "dirty" flag तब सेट हो जाता है जब value बदली जाए। User के type करने से यह flag सेट होता है, और React mount के समय खुद `node.value` सेट करता है, इसलिए यह flag पहले से लगा होता है। नतीजा: `defaultValue` बदलने से दिखती value कभी नहीं बदलती, चाहे user ने type किया हो या नहीं। बदलाव चाहिए तो `key={name}` दो (remount) या input को controlled बनाओ।

## [77. React Hook Form Library](../03-intermediate/77-react-hook-form-library.md)

**Q1. React Hook Form का मुख्य फायदा क्या है?**

**A.** कम re-renders। Inputs uncontrolled wiring से जुड़े रहते हैं, और `formState` proxied है, इसलिए सिर्फ वही state बदलने पर re-render होता है जो component पढ़ता है। इससे बड़े forms तेज़ रहते हैं।

**Q2. `register` क्या करता है?**

**A.** यह input को form से जोड़ता है: `name`, `ref`, `onChange`, `onBlur` देता है, और validation rules लागू करता है। Value DOM में रहती है, state में नहीं।

**Q3. `Controller` कब चाहिए?**

**A.** जब component native input न हो, जैसे custom select, date picker या rich text editor, जो `value` और `onChange` से चलता है। `Controller` उसे RHF की value और onChange देता है।

**Q4. `mode` option क्या तय करता है?**

**A.** यह तय करता है कि validation कब चले: `onSubmit` (default), `onBlur`, `onChange`, `onTouched`, या `all`। Submit के बाद `reValidateMode` (default `onChange`) से दोबारा validation होता है।

**Q5. Server errors को form field पर कैसे दिखाएं?**

**A.** `setError('field', { type: 'server', message: '...' })` से। इससे error उसी input के `errors.field` में आता है, और form submit होने से रोका नहीं जाता, जब तक तुम खुद reset न करो।

**Q6. Tricky interview question**

```jsx
import { useForm } from 'react-hook-form';

export default function NameForm() {
  const { register, handleSubmit } = useForm({ defaultValues: { name: '' } });

  return (
    <form onSubmit={handleSubmit(d => console.log('OK', JSON.stringify(d)))}>
      <input {...register('name', { required: 'Naam chahiye' })} />
      <button>Go</button>
    </form>
  );
}
// User input में सिर्फ तीन spaces टाइप करता है ("   ") और Go दबाता है।
// Console में क्या छपेगा? क्या error दिखेगा?
```

**A.** Console में `OK {"name":"   "}` छपेगा, और कोई error नहीं दिखेगा। `required` rule सिर्फ यह देखता है कि value खाली string है या नहीं। Spaces से बनी string खाली नहीं है, इसलिए rule पास हो जाता है। यह HTML की `required` attribute के व्यवहार जैसा ही है। Fix यह है कि `validate` rule लिखो, जैसे `validate: v => v.trim() !== '' || 'Naam chahiye'`, या Zod में `z.string().trim().min(1)` use करो, जो trim के बाद लंबाई देखता है।

## [78. Form Validation in React](../03-intermediate/78-form-validation-in-react.md)

**Q1. Client और server validation दोनों क्यों ज़रूरी हैं?**

**A.** Client validation तुरंत feedback देकर UX बेहतर करता है। Server validation सुरक्षा और data integrity की गारंटी है, क्योंकि client code को किसी भी तरीके से bypass किया जा सकता है।

**Q2. Validation कब करें: onChange, onBlur या onSubmit?**

**A.** Submit पर सब check करना सबसे सरल है। onBlur पर validate करना अच्छा balance है: user field छोड़ते ही गलती जानता है, पर हर keystroke पर शोर नहीं होता। onChange तभी use करो जब तुरंत feedback ज़रूरी हो, जैसे password strength।

**Q3. Accessibility के लिए validation errors कैसे दिखाएं?**

**A.** Input पर `aria-invalid` लगाओ, `aria-describedby` से error message को input से जोड़ो, error को `role="alert"` या live region में दिखाओ, और submit पर पहले गलत field पर focus करो।

**Q4. `required` attribute और schema validation में क्या फर्क है?**

**A.** `required` सिर्फ खाली होने की जांच करता है, और spaces वाली string को valid मानता है। Schema library में trim, format, cross-field rules (जैसे दोनों PIN मिलें) और custom messages आसानी से लिखे जाते हैं।

**Q5. Server validation के errors को React form पर कैसे लौटाएं?**

**A.** Server action या API से structured errors लौटाओ (जैसे `fieldErrors`)। React 19 में `useActionState` से state में errors आते हैं, और उन्हें उसी input के पास दिखाते हो। React Hook Form में `setError` से यही किया जाता है।

**Q6. Tricky interview question**

```js
import { z } from 'zod';

const ageSchema = z.coerce.number().optional();     // age optional है

console.log(ageSchema.safeParse('').success);        // (A)
console.log(ageSchema.safeParse(undefined).success); // (B)
console.log(ageSchema.safeParse('').data);           // (C)
```

**A.** Output होगा: (A) `true`, (B) `true`, (C) `0`। `z.coerce.number()` खाली string `''` को `Number('')` से `0` में बदल देता है। `0` एक valid number है, इसलिए `optional()` को इसकी ज़रूरत ही नहीं, और validation पास हो जाता है। लोग सोचते हैं कि खाली input "optional" है, पर coerce उसे `0` बना देता है। `undefined` के लिए `optional()` काम करता है। Fix: `z.preprocess(v => (v === '' ? undefined : v), z.coerce.number().optional())` लिखो, ताकि खाली string `undefined` बने और `optional` सही काम करे।

## [79. File Upload in React](../03-intermediate/79-file-upload-in-react.md)

**Q1. Why can't a file input be controlled with `value` in React?**

**A.** For security, the browser allows only an empty string as the `value` of `<input type="file">`. Setting any other value throws an `InvalidStateError`. So the input stays uncontrolled, and you store the chosen `File` in your own state inside `onChange`.

**Q2. How do you validate a file's size and type, and why isn't client validation enough?**

**A.** On the client, check `file.size` (bytes) and `file.type` (MIME) before upload, so the user gets fast feedback. But both values come from the browser or the user's machine and can be faked. The server must check the size limit again and verify the real content (magic bytes), then store the file with a generated name.

**Q3. Why use `FormData` instead of JSON for file uploads?**

**A.** JSON cannot carry binary data efficiently. `FormData` sends `multipart/form-data`, which holds the binary file and text fields in one request. The browser writes the boundary header for you, which is why you must not set `Content-Type` yourself.

**Q4. How do you show upload progress?**

**A.** `fetch` does not expose upload progress. Use `XMLHttpRequest` and listen to `xhr.upload.onprogress`, which gives `loaded` and `total` bytes. Use `lengthComputable` before dividing.

**Q5. How do you cancel an upload in progress?**

**A.** With `fetch`, create an `AbortController`, pass its `signal` to the request, and call `controller.abort()`. With `XMLHttpRequest`, call `xhr.abort()`, which fires `onabort`. Always handle the abort case so the UI returns to idle.

**Q6. Tricky interview question**

```jsx
function Uploader() {
  const [name, setName] = useState('none');               // shown on screen
  function handleChange(e) {
    e.target.value = '';                                  // step A: clear the input
    const file = e.target.files[0];                       // step B: read the file AFTER clearing
    setName(file ? file.name : 'none');                   // step C: use it
  }
  return <input type="file" onChange={handleChange} />;
}
// Pick "photo.png" in the browser. What is shown in `name`?
```

**A.** `name` becomes `'none'`. Setting `input.value = ''` empties the input's list of selected files (the HTML spec says so). So at step B, `e.target.files` is empty and `files[0]` is `undefined`. The code does not crash because of the ternary, but the file name is silently lost. The fix is to read `const file = e.target.files[0]` **before** clearing the input. A `File` object you already hold keeps working after the input is reset.

## [80. Infinite Scroll in React](../03-intermediate/80-infinite-scroll-in-react.md)

**Q1. How does infinite scroll detect that the user reached the bottom?**

**A.** A sentinel element sits at the bottom of the list. `IntersectionObserver` calls back when the sentinel enters the viewport (or the `rootMargin` area). That is cheaper than a `scroll` listener, because the browser does the checks off the main thread.

**Q2. Why use cursor pagination instead of offset for infinite scroll?**

**A.** Offset (`OFFSET 40`) depends on how many rows came before, so inserts or deletes between requests shift the pages and cause duplicates or gaps. A cursor (`WHERE id < lastId`) points to a real row, so the next page is stable.

**Q3. How do you stop duplicate requests?**

**A.** Keep an in-flight flag in a `ref` (sync), not only in state, because state updates are asynchronous. Check it at the top of `loadMore`. Also dedupe the merged items by `id` in case the server repeats a row.

**Q4. What happens when the component unmounts during a request?**

**A.** Abort it with `AbortController` in the cleanup. Otherwise the promise resolves later and calls `setState` on an unmounted component, which wastes work and can apply stale data.

**Q5. Why is `rootMargin` useful?**

**A.** It makes the observer fire before the sentinel is really visible, for example `200px` early. The next page is already loading by the time the user reaches the end, so the scroll feels smooth.

**Q6. Tricky interview question**

```jsx
function AutoLoader() {
  const [cursor, setCursor] = useState(0);             // page cursor state
  const [items, setItems] = useState([]);              // loaded values
  useEffect(() => {
    const id = setInterval(() => {                     // "load" every second
      setItems(prev => [...prev, cursor]);             // which cursor is this?
      setCursor(c => c + 1);                           // move the cursor forward
    }, 1000);
    return () => clearInterval(id);                    // cleanup
  }, []);                                              // effect runs only once
  return <p>{items.join(',')} / cursor={cursor}</p>;
}
// What does the screen show after 3 seconds?
```

**A.** `0,0,0 / cursor=3`. The effect runs once, on the first render, when `cursor` is `0`. The arrow function inside `setInterval` closes over that first `cursor` value (`0`) and never sees later renders. The updater `c => c + 1` is different: React passes it the latest state, so `cursor` goes 1, 2, 3. The items array therefore gets `0` three times. This is the stale closure bug. Fix it by reading the state through the updater (`setItems(prev => [...prev, c])` inside a `setCursor` updater is awkward), or by putting `cursor` in the deps, or by using a ref.

## [81. Pagination in React](../03-intermediate/81-pagination-in-react.md)

**Q1. What is the difference between offset and cursor pagination?**

**A.** Offset pagination uses `LIMIT` and `OFFSET` (for example `OFFSET 20`). It can jump to any page, but the database still scans the skipped rows, and data changes shift the pages. Cursor pagination uses the last seen key (`WHERE id < cursor`). It is fast and stable, but you cannot jump to page 50 directly.

**Q2. Why keep the page number in the URL instead of only in state?**

**A.** The URL survives refresh, can be shared, and works with the browser's back button. Keep the URL as the source of truth and derive the page from it, so there is no second copy of the state to get out of sync.

**Q3. How do you compute the total number of pages?**

**A.** `Math.ceil(total / pageSize)`, computed from the server's `total` count. Use `Math.max(1, ...)` so an empty result still shows page 1. Derive it during render instead of storing it in state.

**Q4. How do you avoid showing stale data when the user clicks quickly?**

**A.** Cancel the previous request with `AbortController` in the effect cleanup, or ignore responses with an `ignore` flag. Otherwise an older slow response can overwrite a newer one.

**Q5. Why must the server cap the page size?**

**A.** The client can send any `limit` value. Without a cap, one request can ask for millions of rows and exhaust the database or the server memory. Clamp the value on the server, and use a stable `ORDER BY` so pages do not overlap.

**Q6. Tricky interview question**

```jsx
function Pager() {
  const [searchParams, setSearchParams] = useSearchParams(); // URL: /orders?page=2
  const page = searchParams.get('page') || 1;             // read the current page
  return (
    <button onClick={() => setSearchParams({ page: page + 1 })}>
      Next
    </button>
  );
}
// The URL is /orders?page=2. The user clicks Next once. What is the new URL?
```

**A.** The new URL is `/orders?page=21`. `searchParams.get()` always returns a string, so `page` is `"2"`, not the number `2`. The `+` operator concatenates when one side is a string: `"2" + 1` gives `"21"`. The `|| 1` fallback only applies when the parameter is missing, so with no `page` in the URL the result would be `1 + 1 = 2`, which is correct by luck. The fix is `Number(...)` before the addition, and `String(...)` when you write it back.

## [82. Debounce in React](../03-intermediate/82-debounce-in-react.md)

**Q1. What is the difference between debounce and throttle?**

**A.** Debounce waits until the calls stop for a set time, then runs once (search box). Throttle runs at most once per interval while calls keep coming (scroll tracking). Debounce answers "what is the final value?", throttle answers "how often can I update?".

**Q2. Why do we store the timer in `useRef`?**

**A.** A plain variable is recreated on every render, so the timer id is lost. A ref keeps the same object across renders, and `clearTimeout` can reach the pending timer.

**Q3. Why use a ref for the latest function in a debounced callback?**

**A.** The timer fires later, with the function that existed when it was scheduled. Storing the function in a ref (updated each render) lets the timer call the newest `fn` without recreating the debounced function, which keeps its identity stable.

**Q4. Should you debounce a controlled input's value?**

**A.** No. The controlled input must update on every keystroke or the typing lags. Keep the input state instant and debounce only the expensive work, like the API call.

**Q5. How do you avoid showing results for an old query?**

**A.** Cancel the previous request with `AbortController` when a new search starts, and ignore responses whose query no longer matches the input. Debounce reduces the requests, but it does not fix out-of-order responses by itself.

**Q6. Tricky interview question**

```jsx
function Search() {
  const [query, setQuery] = useState('');              // input text
  const [log, setLog] = useState([]);                  // every call that actually ran

  // A plain debounce, created INSIDE the component (on every render)
  function debounce(fn, ms) {
    let timer;                                         // lives in this debounce's closure
    return (v) => {
      clearTimeout(timer);                             // clears ONLY this closure's timer
      timer = setTimeout(() => fn(v), ms);
    };
  }
  const debounced = debounce(v => setLog(prev => [...prev, v]), 300); // new fn per render

  return (
    <input
      value={query}
      onChange={e => {
        setQuery(e.target.value);
        debounced(e.target.value);                     // one call per keystroke
      }}
    />
  );
}
// The user types "a", then "b", then "c" within 100 ms. What is in `log` after 300 ms?
```

**A.** `log` is `['a', 'b', 'c']`. The debounce does **not** work here. Each keystroke runs a new render, and each render creates a new `debounce` closure with its own `timer` variable. The `onChange` handler from that render calls the `debounced` from that render, so the `clearTimeout` never touches the timers of the earlier renders. Each of the three timers runs and calls `setLog`. The fix is to create the debounced function once (`useMemo` or `useRef`), so all three calls share one `timer` variable and only `'c'` is logged.

## [83. Throttle in React](../03-intermediate/83-throttle-in-react.md)

**Q1. What is the difference between throttle and debounce?**

**A.** Throttle runs at most once per interval while events keep coming (scroll tracking). Debounce runs once after events stop for a set delay (search). Throttle gives regular updates during activity, debounce gives one final update.

**Q2. What is a leading versus a trailing throttle?**

**A.** Leading runs the first call immediately. Trailing runs the last call when the window ends. A good throttle does both, so the first and last values are always applied.

**Q3. Why is `requestAnimationFrame` a good throttle for scroll?**

**A.** The browser calls the frame callback once before each paint (about 60 times per second). Scheduling one update per frame matches the screen refresh exactly, so you never do more visual work than the screen can show.

**Q4. Why keep the throttled function stable in React?**

**A.** If it is recreated on each render, its `lastRun` timestamp resets, and the throttle stops working. A ref or `useCallback` keeps one timestamp for the component's lifetime.

**Q5. Can throttle replace server-side rate limiting?**

**A.** No. Throttling in React only limits what your UI does. Anyone can call your API directly, so the server needs its own limits (for example `express-rate-limit`).

**Q6. Tricky interview question**

```javascript
function throttle(fn, ms) {
  let last = 0;                                          // time of the last allowed call
  return (...args) => {
    const now = Date.now();                              // current time
    if (now - last >= ms) {                              // enough time has passed?
      last = now;                                        // start a new window
      fn(...args);                                       // run the function
    }
  };                                                     // NO trailing call
}

const log = [];
const t = throttle(v => log.push(v), 100);               // allow at most one call per 100 ms
for (let i = 1; i <= 5; i++) t(i);                       // five calls in a tight loop
console.log(log);
```

**A.** `[ 1 ]`. `last` starts at `0`, so the first call passes (`now - 0` is far more than 100). The loop finishes in well under 100 ms, so calls 2 to 5 fail the check and are dropped. The value `5` is the most recent one, but it is never delivered, because this throttle has no trailing call. That is why real throttles keep the latest arguments and run them when the window ends.

## [84. React Router v6 — Complete Guide](../03-intermediate/84-react-router-v6-complete-guide.md)

**Q1. What is the difference between `BrowserRouter` and `createBrowserRouter`?**

**A.** `BrowserRouter` is a component that provides routing context to JSX `<Routes>`. `createBrowserRouter` (v6.4+) is the data router: you define routes as an object array, with `loader`, `action`, and `errorElement`, and mount it with `<RouterProvider>`. Use the data router when you need data loading and error handling per route.

**Q2. How does React Router choose which route to render?**

**A.** It ranks all matching routes and picks the most specific one. Static segments beat dynamic ones (`/product/new` beats `/product/:id`), and `*` is the lowest rank. In v6 you do not need to order routes manually.

**Q3. Why does a refresh on `/products` return 404 on my Express server?**

**A.** The browser asks the server for `/products`, but the file does not exist on disk. The React app only exists in `index.html`. The server must return `index.html` for every unknown GET request, and React Router then renders the right page.

**Q4. What is `<Link>` doing that an `<a>` tag does not?**

**A.** `<Link>` calls `history.pushState` to change the URL and React Router re-renders the matching route, with no reload. It also handles relative paths and the `replace` option.

**Q5. What changed between v6 and v7?**

**A.** React Router v7 (released 2024) is the current major version. The core API (`Routes`, `Route`, `Link`, hooks) is the same, and the package is now `react-router` (`react-router-dom` re-exports it). This topic covers the v6 API that interviews still ask about, and most of it carries over.

**Q6. Tricky interview question**

```jsx
function App() {
  return (
    <Routes>
      <Route path="/dashboard" element={<div><h1>Dashboard</h1><Outlet /></div>}>
        <Route path="/stats" element={<p>Stats</p>} />   {/* absolute child path */}
      </Route>
    </Routes>
  );
}
// The browser opens /dashboard/stats. What is rendered?
```

**A.** Nothing is rendered, because React Router throws an error during render. Its message says the absolute child path `"/stats"` is not valid under `"/dashboard"`. In v6 a child path that starts with `/` must begin with the full combined path of its parents, so `/dashboard/stats` would be accepted, but `/stats` is not. Without an error boundary, the whole app crashes. The fix is `<Route path="stats" ...>` (relative), which matches `/dashboard/stats`. I checked this error message by rendering the code with `react-router-dom@6.30.6`.

## [85. Routes + Route + Link + NavLink](../03-intermediate/85-routes-and-route-and-link-and-navlink.md)

**Q1. What is the difference between `Link` and `NavLink`?**

**A.** Both change the URL without reloading. `NavLink` also knows whether its target matches the current location, so it can set `className`, `style`, and `aria-current="page"` based on `isActive`. `Link` has no active state.

**Q2. What does the `end` prop do on `NavLink`?**

**A.** Without `end`, the link is active for any URL that starts with its path segment (prefix match). With `end`, it is active only on the exact path. Use `end` for home and for index-like links.

**Q3. How does `<Routes>` choose between `/products` and `/products/:id`?**

**A.** It ranks matches. Static segments beat dynamic segments, so `/products/new` wins over `/products/:id` if both exist. The `*` catch-all has the lowest rank. You do not need to order the routes manually in v6.

**Q4. Why is `aria-current="page"` important?**

**A.** Screen readers use it to tell the user which item in a navigation menu is the current page. Without it, a visual highlight is the only signal, and a blind user cannot tell where they are.

**Q5. What is the difference between `replace` and a normal `Link` click?**

**A.** A normal click pushes a new history entry, so the Back button returns to the previous page. `replace` overwrites the current entry, so Back skips it. Use `replace` for redirects or steps that should not be in history, such as "Back to orders" after an update.

**Q6. Tricky interview question**

```jsx
function Menu() {
  return (
    <MemoryRouter initialEntries={['/products/42']}>
      <NavLink
        to="/products"
        className={({ isActive }) => (isActive ? 'active' : 'idle')}
      >
        Products
      </NavLink>
    </MemoryRouter>
  );
}
// The current URL is /products/42. What HTML does the link get?
```

**A.** `<a aria-current="page" class="active" href="/products">Products</a>`. `NavLink` matches by prefix by default, so `/products` is active on `/products/42`. The class callback returns `'active'`, and React Router adds `aria-current="page"` for screen readers. If you add `end` (`<NavLink to="/products" end>`), the match becomes exact, and the output is `class="idle"` with no `aria-current`. I checked this output by rendering the code with `react-router-dom@6.30.6` and `react-dom/server`.

## [86. useNavigate + useParams + useLocation](../03-intermediate/86-usenavigate-and-useparams-and-uselocation.md)

**Q1. What is the difference between `useNavigate` and `<Navigate />`?**

**A.** `useNavigate()` returns a function you call from an event handler or an effect. `<Navigate />` is a component that redirects when it renders. Use `<Navigate />` for guards in render (for example "not logged in"), and `useNavigate` for actions after the user clicks something.

**Q2. What does `replace: true` change?**

**A.** It replaces the current history entry instead of adding a new one. After login or a redirect, the Back button does not return to the login page.

**Q3. What does `useLocation` give you, and what is `location.state` used for?**

**A.** It gives `pathname`, `search`, `hash`, `state`, and a unique `key`. `state` is data attached to one navigation (it does not appear in the URL). Typical use: `navigate('/login', { state: { from: location } })`, so the login page knows where to send the user back.

**Q4. Why is `useParams` always a string?**

**A.** URLs are text. React Router does not guess types, so `/order/7` gives `"7"`. Convert with `Number()` (or validate with a regex) before you compare or send it to a database.

**Q5. Why must you navigate inside `useEffect` and not in render?**

**A.** Render must be pure: calling it twice (Strict Mode, concurrent rendering) must give the same result. A navigation in render changes global state during render, which can cause loops or warnings. Effects and event handlers are the right places for side effects.

**Q6. Tricky interview question**

```jsx
function Order() {
  const { id } = useParams();                             // route: /order/:id, URL: /order/007
  console.log(typeof id, id);                             // (1)
  console.log(id === 7);                                  // (2)
  console.log(Number(id) === 7);                          // (3)
  return <p>Order {id}</p>;
}
// Route: <Route path="/order/:id" element={<Order />} /> and the URL is /order/007
// What are the three console outputs?
```

**A.** `string 007`, then `false`, then `true`. `useParams()` always returns strings, so `id` is the text `"007"`, not the number `7`. The strict comparison `id === 7` is false because the types differ. `Number("007")` is `7` (leading zeros are dropped by the conversion), so the third check is true. The rendered text is `Order 007`, because the string keeps its zeros. I checked these outputs by rendering this component with `react-router-dom@6.30.6`.

## [87. Nested Routes](../03-intermediate/87-nested-routes.md)

**Q1. What does `<Outlet />` do?**

**A.** It is a placeholder inside a parent layout. React Router renders the matched child route's element at that spot. Without it, the child has nowhere to appear.

**Q2. What is an index route?**

**A.** A child route with `index` (or `index: true` in the data router) that matches the parent's exact URL. For `/dashboard` it renders the default overview page. It is the child with no path of its own.

**Q3. What is the difference between a layout route and a normal parent route?**

**A.** A layout route has an `element` but no `path` (for example `<Route element={<Layout />}>`). It adds a wrapper to its children without adding a URL segment. A normal parent route with a path adds that segment to the child URLs.

**Q4. How do you pass data from a layout to its children?**

**A.** Use `<Outlet context={value} />` in the parent and `useOutletContext()` in the child. This avoids prop drilling. For data shared across the whole app, use a context provider or a store instead.

**Q5. Why does a child with an absolute path cause an error?**

**A.** React Router requires an absolute child path to start with the combined path of all its parents. Otherwise it cannot compute the nested URL tree, so it throws during render. Use relative child paths unless you have a specific reason not to.

**Q6. Tricky interview question**

```jsx
const shop = (
  <Routes>
    <Route path="/shop" element={<div><h1>Shop</h1><Outlet /></div>}>
      <Route path="products" element={<p>Products</p>} />
      <Route index element={<p>Home</p>} />
    </Route>
  </Routes>
);
// Renders for: /shop, /shop/products, /shop/unknown
// What is the HTML for "/shop/unknown"?
```

**A.** The output is an empty string. Nothing is rendered: no `<h1>Shop</h1>`, no "Home", and no "Products". The parent route `/shop` has no catch-all child, and `/shop/unknown` does not match any child. React Router therefore does not match the parent route at all, so `<Routes>` returns `null` and logs a warning ("No routes matched location"). The output for `/shop` is `<div><h1>Shop</h1><p>Home</p></div>`, and for `/shop/products` it is `<div><h1>Shop</h1><p>Products</p></div>`. I checked all three outputs by rendering this code with `react-router-dom@6.30.6`. The fix is the catch-all child shown in Mistake 3.

## [88. Protected Routes](../03-intermediate/88-protected-routes.md)

**Q1. How do you build a protected route in React Router v6?**

**A.** Use a layout route with no path (`<Route element={<RequireAuth />}>`). The guard returns `<Outlet />` when the user is logged in, and `<Navigate to="/login" />` otherwise. Every child route inside it is protected.

**Q2. Why use `replace` on the redirect to login?**

**A.** `replace` swaps the current history entry. After login, the Back button does not go back to the protected page and bounce the user to login again.

**Q3. How do you return the user to the page they wanted after login?**

**A.** Pass the current `location` in `state` with the redirect (`state={{ from: location }}`). The login page reads `location.state.from` and navigates there after success.

**Q4. Is a client-side protected route secure?**

**A.** No. It only controls what the browser shows. Any user can change the JavaScript or call the API directly. Every API endpoint must check the session and the role on the server, and the client guard is only for a smooth experience.

**Q5. Why do we need a `loading` state in the auth check?**

**A.** The session is loaded asynchronously. Without a loading state, the guard decides before the answer arrives, and a logged-in user is sent to login on every refresh. A three-state status (loading, in, out) prevents that.

**Q6. Tricky interview question**

```jsx
function ProtectedPage() {
  const { user } = useAuth();                           // user is null on the first render
  if (!user) return <Navigate to="/login" replace />;   // redirect when there is no user
  return <Dashboard />;
}

// AuthProvider loads the user with fetch('/api/me') inside useEffect.
// The user is logged in, and has a valid session cookie.
// The user refreshes the /dashboard page. Where do they end up?
```

**A.** They land on `/login`, even though they are logged in. On the first render `user` is still `null`, because the `fetch('/api/me')` inside `useEffect` has not finished. `ProtectedPage` sees `!user` and returns `<Navigate>`, which redirects right away. The session fetch finishes later, but the redirect has already happened. The fix is a three-state `status` (`'loading' | 'in' | 'out'`), so the guard waits while the session is being checked, as shown in the Basic example. The same bug appears when the app reads from `localStorage` in an effect instead of in the initial state.

## [89. Dynamic Routing](../03-intermediate/89-dynamic-routing.md)

**Q1. What is a dynamic segment in React Router?**

**A.** A part of the path that starts with a colon, like `:productId`. It matches any single URL segment, and the matched value is exposed through `useParams()`.

**Q2. How do you read a dynamic param inside a component?**

**A.** Call `useParams()` from `react-router-dom`. It returns an object whose keys are the segment names. For `/products/:productId`, it returns `{ productId: '...' }`.

**Q3. Are route params always strings?**

**A.** Yes. The router never converts them. Convert with `Number()` or `parseInt()` when you need a number.

**Q4. How do nested routes share a param from the parent route?**

**A.** Child routes inherit parent params. A child component can call `useParams()` and get the parent's `:restaurantId` along with its own `:itemId`. The parent renders `<Outlet />` where the child appears.

**Q5. Why use `<Navigate replace />` for a missing record?**

**A.** `replace` swaps the current history entry instead of adding a new one, so the browser back button does not return the user to the broken URL and loop.

**Q6. Tricky interview question**

```jsx
import { renderToStaticMarkup } from 'react-dom/server';
import { MemoryRouter, Routes, Route, useParams } from 'react-router-dom';

function Show() {
  const { id } = useParams();          // read the dynamic segment
  return <p>id={id} type={typeof id}</p>;
}

// Render the route tree for the URL /items/007 (no browser needed)
const html = renderToStaticMarkup(
  <MemoryRouter initialEntries={['/items/007']}>
    <Routes>
      <Route path="/items/:id" element={<Show />} />
    </Routes>
  </MemoryRouter>
);
console.log(html);
```

**A.** The output is `<p>id=007 type=string</p>`. `useParams` returns the raw text from the URL, so `"007"` keeps its leading zeros and stays a string. A common wrong answer is `id=7`, which assumes the router converts numeric-looking text. It does not. If you need a number, call `Number(id)` yourself, which gives `7` and loses the zeros only at that point of conversion.

## [90. Lazy Loading Routes](../03-intermediate/90-lazy-loading-routes.md)

**Q1. What does `React.lazy` do?**

**A.** It takes a function that returns `import('...')` and creates a component that is loaded on first render. The bundler uses the `import()` to create a separate chunk.

**Q2. Why does lazy loading need `Suspense`?**

**A.** While the chunk downloads, React cannot render the component. `Suspense` gives React a fallback UI to show during that wait. Without a boundary, React has nothing to show.

**Q3. Where should you place the `Suspense` boundary in a router app?**

**A.** Around the `Routes` or around an `Outlet` in a layout route. That keeps the navigation bar visible while only the page area shows the spinner.

**Q4. What is a `ChunkLoadError` and how do you handle it?**

**A.** It happens when the browser cannot fetch a chunk, most often after a new deploy removes old file names. Retry once, then reload the page to get the new `index.html`. Also wrap the page area in an error boundary.

**Q5. Does `lazy` only work with React Router?**

**A.** No. It works with any component tree. Router only decides which route element to render. Lazy loading is a bundling and rendering feature of React, and Next.js uses the same idea through `next/dynamic`.

**Q6. Tricky interview question**

```jsx
import { lazy, Suspense } from 'react';
import { renderToStaticMarkup } from 'react-dom/server';

// The chunk takes 100 ms to "download" (simulated with a timer)
const Chart = lazy(
  () => new Promise((resolve) =>
    setTimeout(() => resolve({ default: () => <p>Chart</p> }), 100))
);

// Static render: no waiting, it captures what is shown right now
const html = renderToStaticMarkup(
  <div>
    <Suspense fallback={<p>Loading...</p>}>
      <Chart />
    </Suspense>
    <p>Done</p>
  </div>
);
console.log(html);
```

**A.** The output is `<div><p>Loading...</p><p>Done</p></div>`. `renderToStaticMarkup` does not wait for the 100 ms promise. The lazy component is still pending, so the nearest `Suspense` boundary emits its fallback. The rest of the tree (`<p>Done</p>`) renders normally. The string `Chart` never appears because the lazy module had not resolved when the markup was produced. In a real browser, the fallback would be replaced by `<p>Chart</p>` after 100 ms.
