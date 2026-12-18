# Performance Q&A

## Important scenario Q&A

**Q. Only long sessions cause slow React interactions. How do you diagnose it?**

**A.** Record interactions early and late and compare retained nodes, subscriptions and data buffers. Verify the specific fix with the same repeated workload.

**Q. Memoization helps a profiling demo but not real input latency. How do you decide whether to keep it?**

**A.** Compare interaction traces with representative data, check whether reference stability lets children skip work and measure memory. Keep changes that improve the affected user interaction.

## [121. React Performance Problems](../06-performance/121-react-performance-problems.md)

**Q1. What causes a React component to re-render?**

**A.** Its own state changes, its parent re-renders (by default all children re-render, even with the same props), or a context it consumes changes. Props changing is NOT required for a re-render, which is why `memo` exists.

**Q2. What are the most common React performance problems?**

**A.** Unnecessary re-renders, expensive calculations inside render, unstable props, huge lists rendered at once, large bundles, bad state placement or over-broad context, and too many effects doing network calls. Always confirm with the Profiler.

**Q3. How do you find the cause of a slow component?**

**A.** Use React DevTools Profiler to record an interaction, check which components rendered and why (enable "Record why each component rendered"), look at render durations, and use browser Performance tab and Lighthouse for loading issues. Then fix and measure again.

**Q4. What is the cheapest optimization with the biggest effect?**

**A.** Moving state closer to where it is used (state colocation) and splitting a big component into smaller ones, so only a small part re-renders. It needs no hooks and has no extra cost. Next in order: `memo`, `useMemo`/`useCallback`, virtualization, code splitting.

**Q5. Does the Virtual DOM make React fast automatically?**

**A.** The Virtual DOM reduces DOM writes by diffing, but rendering components and diffing still cost CPU time. React is fast enough by default for most apps, but a slow render function, thousands of nodes or too many re-renders can still cause lag. React Compiler (React 19, opt-in, version-dependent) can auto-memoize some of this.

**Q6. Tricky interview question**

```jsx
const Child = memo(function Child({ onClick }) {
  console.log('Child render');
  return <button onClick={onClick}>Go</button>;
});

function Parent() {
  const [n, setN] = useState(0);
  const handle = () => console.log('clicked');     // new function every render
  return (<><button onClick={() => setN(n + 1)}>{n}</button><Child onClick={handle} /></>);
}
// Click the counter button 3 times. How many times does "Child render" print?
```

**A.** Four times: once on mount and once for each of the 3 clicks. `memo` compares props shallowly with `Object.is`. `handle` is a new function object on every `Parent` render, so `onClick` always looks "changed" and `memo` never skips. Wrapping `handle` in `useCallback(() => ..., [])` would stop the re-renders (only the first mount render would print). This is why unstable props are one of the top performance causes, and why `memo` alone is not enough.

## [122. React.memo — Prevent Re-renders](../06-performance/122-react-memo-prevent-re-renders.md)

**Q1. What does `React.memo` do?**

**A.** It memoizes a component's rendered output and skips re-rendering when its props are shallowly equal to the previous props. It does not stop re-renders caused by the component's own state or context.

**Q2. Why can `memo` fail to work?**

**A.** Unstable props: inline objects, arrays, functions or JSX children are new each render. Use `useMemo`, `useCallback` or hoist values so references stay the same.

**Q3. `memo` vs `useMemo` vs `useCallback`?**

**A.** `memo` wraps a **component** and skips its render. `useMemo` caches a **computed value**. `useCallback` caches a **function** reference. They often work together: `useCallback` / `useMemo` produce stable props so `memo` can compare equal.

**Q4. When should you use a custom comparison function?**

**A.** Rarely: when the default shallow equality is wrong or too strict (for example, deep data where only an `id` matters). A wrong comparator causes stale UI bugs, so prefer restructuring props.

**Q5. Does `memo` help with context?**

**A.** No. If a component reads a context value that changes, it re-renders regardless. Split contexts or use selectors (Zustand, Redux `useSelector`) to limit re-renders.

**Q6. Tricky interview question**

```jsx
const Child = memo(function Child({ user }) {
  console.log('Child render');
  return <p>{user.name}</p>;
});

function Parent() {
  const [n, setN] = useState(0);
  const user = { name: 'Asha' };                      // object created in render
  return (
    <>
      <button onClick={() => setN(n + 1)}>{n}</button>
      <Child user={user} />
    </>
  );
}
```

**A.** `Child render` is logged on **every** click. `memo` compares props with `Object.is`, and `user` is a new object on each `Parent` render, so `prev.user !== next.user` even though the content is identical. Fix: move `user` outside the component, or `const user = useMemo(() => ({ name: 'Asha' }), [])`. Another subtle point: if `Child` also used a context, a context change would re-render it regardless of `memo`.

## [123. useMemo — Expensive Calculations](../06-performance/123-usememo-expensive-calculations.md)

**Q1. What is `useMemo` and when do you use it?**

**A.** It caches a calculated value between renders and recomputes only when dependencies change. Use it for expensive derived data and for stable object/array references passed to `memo` components or hooks' dependency arrays.

**Q2. `useMemo` vs `useCallback`?**

**A.** `useMemo` caches the **return value** of a function; `useCallback(fn, deps)` caches the **function itself**. `useCallback(fn, deps)` equals `useMemo(() => fn, deps)`.

**Q3. Does `useMemo` guarantee the function will not re-run?**

**A.** No. It is a performance hint. React can discard the cache (for memory or offscreen reasons). Your code must work correctly even if the function runs again.

**Q4. How do you decide something is "expensive"?**

**A.** Measure. React docs suggest checking if a single calculation takes ~1 ms or more (use `console.time` or the Profiler with CPU throttling). Also consider the size of the data and how often the component renders.

**Q5. Can `useMemo` return JSX?**

**A.** Yes, memoized elements can skip re-rendering that subtree because the element reference is the same. This is a pattern similar to `memo`, but usually `memo` or moving state down is cleaner.

**Q6. Tricky interview question**

```jsx
function App() {
  const [n, setN] = useState(0);
  const obj = useMemo(() => ({ value: 1 }), []);
  useEffect(() => { console.log('effect'); }, [obj]);
  return <button onClick={() => setN(n + 1)}>{n}</button>;
}
```

**A.** `effect` is logged **once** on mount (twice in dev because Strict Mode double-invokes effects), and not on button clicks. `useMemo` with `[]` returns the same object reference every render, so `Object.is(prev, next)` is true and the effect does not re-run. Without `useMemo`, `obj` would be a new object each render and the effect would run after every click. Note: React may in rare cases discard memoized values, so never put logic correctness (only performance) on `useMemo`.

## [124. useCallback — Stable References](../06-performance/124-usecallback-stable-references.md)

**Q1. What does `useCallback` do?**

**A.** It returns a memoized function that keeps the same reference between renders until its dependencies change. It prevents unnecessary re-renders of memoized children and unnecessary effect runs.

**Q2. How are `useCallback` and `useMemo` related?**

**A.** `useCallback(fn, deps)` is the same as `useMemo(() => fn, deps)`. `useMemo` caches a value, `useCallback` caches the function itself.

**Q3. Does `useCallback` prevent the function from being recreated?**

**A.** No. The inline function is still created each render; React just returns the previously stored one when deps are unchanged. The benefit comes from the stable reference, not from avoiding allocation.

**Q4. When is `useCallback` pointless?**

**A.** When the child is not memoized, when it is not used in any dependency array, or when deps change on every render. Then you pay for the comparison with no gain.

**Q5. How do you avoid stale closures?**

**A.** Put all used reactive values in the deps, use functional state updates (`setX(prev => ...)`), or keep the latest value in a ref. The `exhaustive-deps` ESLint rule catches missing dependencies.

**Q6. Tricky interview question**

```jsx
function App() {
  const [count, setCount] = useState(0);
  const log = useCallback(() => console.log(count), []);   // empty deps
  return (
    <>
      <button onClick={() => setCount(count + 1)}>+</button>
      <button onClick={log}>Log</button>
    </>
  );
}
```

**A.** Clicking "+" three times and then "Log" prints `0`. The callback was created on the first render with `count = 0` captured in its closure, and with `[]` deps React keeps returning that first function. This is a **stale closure**. Fix: add `[count]` to the deps (the function changes whenever count changes), or read the latest value from a ref. This is the most common `useCallback` bug in interviews.

## [125. When NOT to Optimize](../06-performance/125-when-not-to-optimize.md)

**Q1. Why not memoize everything?**

**A.** Each memo has a cost: comparing deps/props on every render, storing previous values in memory, extra code and the risk of stale closures. If the work is cheap or the deps change every render, you lose more than you gain.

**Q2. What do you try before `memo` or `useMemo`?**

**A.** (1) Move state down closer to where it is used. (2) Lift content up and use `children` so heavy parts are not re-created. (3) Reduce the work: paginate, virtualize, move computation to the server. These have no stale-value risk.

**Q3. How do you decide that something is slow?**

**A.** Measure: React DevTools Profiler (render times, why a component rendered), the browser Performance tab, Lighthouse / Web Vitals (INP, LCP), on a production build with CPU throttling. Optimize what the numbers show.

**Q4. Is a re-render always bad?**

**A.** No. A re-render is just calling a function and diffing; usually it takes microseconds. It becomes a problem only when the component tree is large or the render does heavy work, or happens at very high frequency (dragging, scrolling, animation).

**Q5. What is the React Compiler's role?**

**A.** It is a build-time tool (opt-in in the React 19 era; version-dependent) that automatically adds memoization where safe. With it, you can write plain components and avoid most manual `useMemo` / `useCallback`, keeping manual hooks for special cases like effect dependencies.

**Q6. Tricky interview question**

```jsx
function List({ items }) {
  const [filter, setFilter] = useState('');
  const visible = useMemo(() => items.filter((i) => i.includes(filter)), [items, filter]);
  return (
    <>
      <input value={filter} onChange={(e) => setFilter(e.target.value)} />
      {visible.map((i) => <li key={i}>{i}</li>)}
    </>
  );
}
// Parent passes: <List items={['a','b','c']} />
```

**A.** The `useMemo` gives almost no benefit here. Filtering three strings takes microseconds, so the memo overhead (storing deps, comparing them on every render) costs about as much as the work it saves. Also, `items` is written inline in the parent, so whenever the parent re-renders it is a new array and the cache is invalidated anyway (typing in this component keeps the same `items` reference, so there the cache hits, but there is nothing worth saving). Correct reasoning in interviews: "memoization pays only when the computation is expensive AND the deps are stable; with 3 items I would not use it. I would measure with the Profiler before adding it."

## [126. React Profiler Tool](../06-performance/126-react-profiler-tool.md)

**Q1. What is the React Profiler?**

**A.** A tool (DevTools tab and `<Profiler>` component) that records render timing and the reasons components rendered. It is the standard way to find unnecessary or slow renders before optimizing.

**Q2. How do you find why a component re-rendered?**

**A.** In DevTools Profiler settings enable "Record why each component rendered", record the interaction, select the component in the commit and read "Why did this render?" (props changed, state changed, hooks changed, parent rendered, context changed).

**Q3. What is a commit and what do the flamegraph colours mean?**

**A.** A commit is one React update applied to the DOM. In the flamegraph, wider/hotter bars took more time; grey bars did not render in that commit. The ranked chart sorts components by render time.

**Q4. What do `actualDuration` and `baseDuration` mean in `<Profiler onRender>`?**

**A.** `actualDuration` is the time spent rendering for this update (reflects memoization). `baseDuration` is the estimated worst case without memoization. Comparing them shows the benefit of `memo`.

**Q5. What other tools do you use beside the React Profiler?**

**A.** Chrome Performance tab (long tasks, INP), Lighthouse, Web Vitals, `why-did-you-render` library, bundle analyzers for JS size, and network tab. React Profiler covers render work only, not network or layout cost.

**Q6. Tricky interview question**

```jsx
<Profiler id="A" onRender={onRender}>
  <Parent />
</Profiler>
// Parent re-renders once. Child is wrapped in memo and its props did not change.
// What does actualDuration vs baseDuration show for that commit?
```

**A.** `actualDuration` is the time actually spent rendering the subtree in this commit; since the memoized `Child` was skipped, it only counts `Parent` (small). `baseDuration` is an estimate of how long the whole subtree would take to render **without** any memoization (the sum of the most recent render times of every component in the subtree), so it stays large. If `actualDuration` is much smaller than `baseDuration`, your memoization is working. If they are about equal, memoization is not skipping anything.

## [127. Virtualization (react-window)](../06-performance/127-virtualization-react-window.md)

**Q1. What is list virtualization and why use it?**

**A.** Rendering only the visible rows plus a small buffer. It keeps the DOM small, so the first render, memory usage and scrolling stay fast regardless of data size.

**Q2. How does react-window know which rows to render?**

**A.** It uses fixed (or computed) row sizes and the scroll offset. With a fixed row height, `startIndex = floor(scrollTop / rowHeight)` and the end index follows from the container height. It then renders those rows with absolute positions inside a tall spacer.

**Q3. What is overscan?**

**A.** Extra rows rendered just outside the visible area. They prevent blank flashes when the user scrolls fast, at a small rendering cost. Typical values are 3 to 10.

**Q4. What are the drawbacks of virtualization?**

**A.** Browser find (Ctrl+F) cannot see off-screen rows, accessibility needs care (aria-rowcount, keyboard navigation), variable-height rows need measurement, and anchor links or print views may not work as expected.

**Q5. react-window vs react-virtualized vs TanStack Virtual?**

**A.** `react-virtualized` is the older, larger, feature-heavy library. `react-window` is a lighter rewrite by the same author. TanStack Virtual is headless (hooks only, you control markup) and handles dynamic heights well. Pick by need: simple list, react-window; custom layout or dynamic sizes, TanStack Virtual.

**Q6. Tricky interview question**

```jsx
import { List } from 'react-window';

const items = Array.from({ length: 1000000 }, (_, i) => i);
const Row = ({ index, style }) => <div style={style}>{items[index]}</div>;

function App() {
  return <List rowComponent={Row} rowCount={items.length} rowHeight={30} rowProps={{}} style={{ height: 300 }} />;
}
// Question: how many Row components exist in memory at once, and why can Ctrl+F not find "999999"?
```

**A.** Only about 10 rows are visible (300 / 30) plus the overscan rows, so roughly 12 to 20 `Row` instances exist, not 1,000,000. The array of numbers itself still exists in memory, since virtualization limits DOM and components, not your data. Ctrl+F searches the DOM text, and "999999" is not in the DOM until you scroll near it, so the browser cannot find it. That is the trade-off: you need your own search UI that scrolls to an index (for example with the list's `scrollToRow` / `scrollToItem` imperative method, name depends on version).

## [128. Image Optimization in React](../06-performance/128-image-optimization-in-react.md)

**Q1. Why does image optimization matter for performance?**

**A.** Images are often over half of a page's bytes. Large or late-loading images slow LCP, waste mobile data and cause layout shift (CLS). Optimizing them improves Core Web Vitals, which affect UX and SEO.

**Q2. What does `next/image` do for you?**

**A.** It resizes images on demand into several widths, converts to WebP/AVIF when the browser supports it, lazy-loads by default, prevents layout shift using width/height, can show blur placeholders, and caches results. Remote hosts must be allowed in `next.config`.

**Q3. What are `srcset` and `sizes`?**

**A.** `srcset` lists image candidates with their widths. `sizes` tells the browser how wide the image will be in the layout. Together the browser chooses the smallest file that is still sharp for the device and pixel density.

**Q4. When should you use `priority` (or `fetchpriority="high"`)?**

**A.** Only for the LCP image, usually the hero banner above the fold. Using it on many images defeats the purpose. Note: newer Next.js versions are moving toward a `preload` prop; check your version.

**Q5. How do you prevent layout shift from images?**

**A.** Provide intrinsic `width` and `height`, or CSS `aspect-ratio`, so the browser reserves the space before the file loads. With `next/image`, give `width`/`height` or use `fill` inside a sized, positioned container.

**Q6. Tricky interview question**

```jsx
function Gallery() {
  return (
    <div>
      <img src="/hero.jpg" loading="lazy" alt="Hero" />
      <img src="/a.jpg" alt="A" />
    </div>
  );
}
// Question: Which image hurts LCP, and what is wrong with the second image?
```

**A.** The hero image hurts LCP. `loading="lazy"` delays the request until the browser's layout logic decides it is near the viewport, which is pointless for an image already at the top, so the largest paint is later. It should be eager with `fetchpriority="high"`. The second image has no `width`/`height`, so when it finishes loading the page layout jumps (CLS), and it is not lazy, so it competes for bandwidth with the hero if it is below the fold. Add dimensions and `loading="lazy"` to it.

## [129. Bundle Size Optimization](../06-performance/129-bundle-size-optimization.md)

**Q1. How do you find out what is making a bundle large?**

**A.** Use a bundle analyzer (`webpack-bundle-analyzer`, `@next/bundle-analyzer`, `vite-bundle-visualizer`, `source-map-explorer`). It shows a treemap of modules by size, so you can see the heaviest dependencies and duplicates.

**Q2. Name five ways to reduce bundle size.**

**A.** Remove unused dependencies; replace heavy libraries with light ones (dayjs/date-fns instead of moment); use narrow ES imports so tree shaking works; code split routes and heavy components with `lazy`/`dynamic`; enable minification, compression (gzip/brotli) and drop unused polyfills.

**Q3. How do Server Components help bundle size?**

**A.** Server Components run only on the server; their code and dependencies are never sent to the browser. A Markdown or syntax-highlighting library used in a Server Component costs 0 KB of client JavaScript.

**Q4. What is the difference between minified, gzipped and parsed size?**

**A.** Minified is the code after removing whitespace and renaming variables. Gzipped (or Brotli) is the size over the network. Parsed size is what the browser must compile. Network size matters for download time; parsed size matters for CPU on slow devices.

**Q5. What is a performance budget?**

**A.** A fixed limit (for example, 170 KB of initial JS) checked in CI. If a pull request pushes the bundle above the budget, the build fails or warns, which prevents slow regressions.

**Q6. Tricky interview question**

```jsx
import { format } from 'date-fns';
import * as utils from './utils';

console.log(format(new Date(), 'yyyy'));
console.log(utils.a());
// utils.js exports a, b, c (b and c are large). Only a is called.
// Question: Will b and c be in the production bundle?
```

**A.** Usually no, if the module is a pure ES module and the bundler runs tree shaking in production mode: `import * as utils` is fine as long as you only access known properties such as `utils.a`. Tree shaking works on static ES `import`/`export` analysis, so `b` and `c` can be dropped when they are unused and free of side effects. They would stay in the bundle if the code did dynamic access (`utils[name]`), if the file is CommonJS (`require`/`module.exports`), or if the package is not marked `"sideEffects": false` and the module runs side-effect code on import. So the real answer is "it depends on ESM and side effects", and that is the point of the question.

## [130. Tree Shaking in React](../06-performance/130-tree-shaking-in-react.md)

**Q1. What is tree shaking and why does it need ES modules?**

**A.** It removes unused exports from the final bundle. ES `import`/`export` are static: they cannot appear inside conditions or be built from strings, so the bundler can know at build time what is used. CommonJS `require` is dynamic, so the bundler must assume everything may be used.

**Q2. What does `"sideEffects": false` do?**

**A.** It tells the bundler that importing any file in the package does nothing except export values. Then, if no export from a file is used, the whole file can be skipped. If some files do have side effects (CSS, polyfills), list them in an array instead.

**Q3. Does tree shaking work in development mode?**

**A.** Generally no. Most bundlers only drop dead code in production builds, where minification runs. In dev, unused exports may be marked but still present, to keep rebuilds fast.

**Q4. Why can barrel files (`index.js` that re-exports everything) hurt?**

**A.** Importing from a barrel can force the bundler (and dev server) to load and analyze every re-exported module. If the package lacks `sideEffects: false`, unused modules may stay. Importing from the specific file path or using `optimizePackageImports` avoids this.

**Q5. Is tree shaking the same as code splitting?**

**A.** No. Tree shaking deletes code that is never used. Code splitting keeps code that is used, but loads it later, on demand, in separate chunks. They complement each other.

**Q6. Tricky interview question**

```jsx
// math.js
console.log('math loaded');
export const add = (a, b) => a + b;
export const unused = () => 42;

// App.jsx
import { add } from './math';
console.log(add(1, 2));
```

**A.** In a production build, `unused` is removed, but the line `console.log('math loaded')` stays, because it is a top-level side effect that runs when the module is imported. The bundler can only skip a whole module if it knows nothing in it has side effects (via `"sideEffects": false` in package.json) and nothing from it is used. Here `add` is used, so the module is included, and the console.log runs. Output: `math loaded` then `3`. Tree shaking removes unused exports, not necessarily the side-effect statements of a module you still import.

## [131. Code Splitting + lazy()](../06-performance/131-code-splitting-lazy.md)

**Q1. What is code splitting and how does React support it?**

**A.** Splitting the bundle into chunks loaded on demand. React supports it with `React.lazy` (wraps a dynamic `import()`) and `Suspense` (fallback while loading). Bundlers (webpack, Vite, Turbopack) create the chunks from the `import()` calls.

**Q2. Where should you split code first?**

**A.** At route level, since users see one route at a time. After that, split heavy features that are conditional: modals, editors, charts, maps, admin tools.

**Q3. What happens if a lazy chunk fails to load?**

**A.** The promise rejects and React throws the error during render. Use an error boundary around the Suspense boundary to show a retry button or reload the page. Failures often happen after a new deployment changes file names, or when the user is offline.

**Q4. Does `React.lazy` work with server-side rendering?**

**A.** In React 18+ with streaming SSR, lazy components inside Suspense can render on the server and hydrate selectively. In Next.js use `next/dynamic` (which also offers `ssr: false`). In older React (17), `lazy` did not support SSR.

**Q5. How can you avoid the loading flash for lazy routes?**

**A.** Prefetch the chunk before it is needed: on link hover or focus, on idle time, or with `<link rel="prefetch">`. Wrapping the navigation in `startTransition` also keeps the old UI visible instead of showing the fallback.

**Q6. Tricky interview question**

```jsx
import { lazy, Suspense, useState } from 'react';

const Panel = lazy(() => {
  console.log('loading chunk');
  return import('./Panel');
});

function App() {
  const [show, setShow] = useState(false);
  console.log('App render');
  return (
    <div>
      <button onClick={() => setShow(true)}>Open</button>
      <Suspense fallback={<p>Loading</p>}>
        {show && <Panel />}
      </Suspense>
    </div>
  );
}
// Question: when does 'loading chunk' print, and how many times if the user clicks Open, closes it, and opens it again?
```

**A.** The loader function inside `lazy` runs the first time React tries to render `<Panel />`, not when `lazy()` is called and not when the module is imported. So the log prints only after the first click on Open, and exactly once: `React.lazy` caches the result of the first promise, so later opens render the cached component with no new request. Output sequence: `App render` (initial), then after the click `App render` and `loading chunk`, then the fallback shows until the chunk resolves. Closing and reopening never prints `loading chunk` again.

## [132. Suspense for Data Fetching](../06-performance/132-suspense-for-data-fetching.md)

**Q1. What is Suspense and what is it used for?**

**A.** A component that shows a fallback while its children are not ready. Originally used with `React.lazy` for code; since React 18/19 it also covers data fetching through compatible sources (`use()`, TanStack Query, Relay, Server Components) and enables streaming SSR.

**Q2. How does a component "suspend"?**

**A.** Internally it throws a promise (React-internal protocol). React catches it at the nearest Suspense boundary, shows the fallback, and retries the render when the promise settles. In React 19, `use(promise)` is the official way to read a promise in render.

**Q3. Can you use Suspense with `useEffect` data fetching?**

**A.** No. Suspense does not detect fetches inside effects or event handlers. The data must be read during render through a Suspense-compatible API.

**Q4. What is a request waterfall and how do you avoid it?**

**A.** When a child starts fetching only after the parent finishes rendering and loading, requests run in sequence. Avoid it by fetching in parallel (start promises early, `Promise.all`, route-level preloading, or Server Components that fetch on the server), and by splitting boundaries so independent data does not block each other.

**Q5. Suspense vs `loading.js` in Next.js?**

**A.** `loading.js` is a convention that wraps the route segment in an automatic `<Suspense>` boundary using that component as fallback. Manual `<Suspense>` inside the page gives finer control over smaller regions. Both allow streaming.

**Q6. Tricky interview question**

```jsx
function Parent() {
  return (
    <Suspense fallback={<p>Outer</p>}>
      <A />
      <Suspense fallback={<p>Inner</p>}>
        <B />
      </Suspense>
    </Suspense>
  );
}
// A suspends for 1s; B suspends for 3s.
// Question: what does the user see at 0s, 1s and 3s?
```

**A.** At 0s the user sees "Outer". `A` is a direct child of the outer boundary and suspends, so the outer fallback replaces its whole subtree, including the inner boundary (the inner boundary is not even shown yet). At 1s `A` is ready, the outer boundary re-renders, `A` appears, and now `B` is rendered for the first time inside the inner boundary and suspends, so the user sees `A` plus "Inner". (If `B` had already started fetching earlier, for example through a preload, it could be ready sooner; `B` only begins suspending once React renders it, which is why waterfalls happen.) At 3s `B`'s data arrives and "Inner" is replaced by `B`. Lesson: a suspended component only affects the nearest boundary above it, and siblings under the same boundary wait together.

## [133. Concurrent Mode](../06-performance/133-concurrent-mode.md)

**Q1. What is concurrent rendering in React?**

**A.** It is React's ability to prepare multiple versions of the UI, prioritize urgent updates, and interrupt or discard low-priority renders. It is enabled by `createRoot` in React 18 and is used through `useTransition`, `useDeferredValue` and Suspense. Rendering can be paused; the commit to the DOM is still synchronous and atomic.

**Q2. What happened to "Concurrent Mode"?**

**A.** It was an all-or-nothing experimental mode in React 16/17 previews. React 18 replaced it with gradual adoption: concurrent behavior only applies to updates you mark as transitions or to features like Suspense, so existing code keeps working.

**Q3. Is concurrent rendering multi-threading?**

**A.** No. JavaScript still runs on one thread. React splits rendering into small units of work and yields to the browser between them (time slicing), so urgent events can run in between.

**Q4. How does concurrent rendering change how you write components?**

**A.** Components must be pure: render may run multiple times or be discarded. No mutation of external variables or side effects during render. StrictMode (double rendering in dev) helps to catch violations.

**Q5. What is the difference between `useTransition` and `useDeferredValue`?**

**A.** `useTransition` wraps the state setter, so you control the update source and get `isPending`. `useDeferredValue` wraps a value you receive (for example a prop), so you control the consumer. Both mark work as low priority and interruptible.

**Q6. Tricky interview question**

```jsx
function App() {
  const [text, setText] = useState('');
  const [isPending, startTransition] = useTransition();
  const [list, setList] = useState([]);

  function onChange(e) {
    setText(e.target.value);
    startTransition(() => {
      setList(makeSlowList(e.target.value));
    });
  }
  console.log('render', text, isPending);
  return <input value={text} onChange={onChange} />;
}
// Question: user types "a". What does the console show (ignoring StrictMode)?
```

**A.** The urgent update `setText('a')` and the transition's pending flag are batched in the first render, so you see `render a true` (urgent render with `isPending` true). Then React starts rendering the transition (`setList`) in the background, and when it finishes you get a second render `render a false` with the new `list`. If the user types another letter before the background render finishes, React abandons that stale transition render and starts a new one, so you may see extra `render ab true` lines but never a committed render for the abandoned work. The point: `text` shows up instantly while the expensive list update is interruptible.

## [134. Automatic Batching (React 18)](../06-performance/134-automatic-batching-react-18.md)

**Q1. What is automatic batching in React 18?**

**A.** React groups all state updates that happen in the same tick into one render, regardless of where they originate: event handlers, promises, timeouts, native events. In React 17 it did this only inside React event handlers.

**Q2. How do you enable it?**

**A.** Render with `createRoot` from `react-dom/client` (or `hydrateRoot` for SSR). The legacy `ReactDOM.render` keeps the old behavior. No other code changes are needed.

**Q3. How do you opt out of batching?**

**A.** Wrap the update in `flushSync` from `react-dom`. It renders that update synchronously. Use it only when you need the DOM updated immediately (measure layout, scroll, focus), because it removes the batching benefit.

**Q4. Does batching mean state updates are asynchronous?**

**A.** Yes, from your code's point of view: `setState` queues an update and the new value appears on the next render. The variable in the current closure is a snapshot. Use functional updates (`setX(x => x + 1)`) when the next value depends on the previous one.

**Q5. Are updates from different events batched together?**

**A.** No. Batching groups updates inside the same event or tick. Two separate clicks are two separate batches, and React guarantees one event is fully processed (for discrete events like clicks) before the next starts.

**Q6. Tricky interview question**

```jsx
function App() {
  const [n, setN] = useState(0);
  console.log('render', n);

  function onClick() {
    setN(n + 1);
    console.log('after set:', n);
    setTimeout(() => {
      setN(n + 10);
      console.log('in timeout:', n);
    }, 0);
  }

  return <button onClick={onClick}>go</button>;
}
// Question: start with n = 0, click once. What is logged (React 18, no StrictMode)?
```

**A.**

```
render 0          (initial)
after set: 0      (state is a snapshot; setN does not change n in this closure)
render 1          (the click's update renders, batched)
in timeout: 0     (the timeout closure still sees n = 0 from the click's render)
render 10         (setN(0 + 10) → n becomes 10; it is based on stale n = 0, not 1)
```
Each render's `n` is a constant snapshot. The timeout callback captured `n = 0`, so `setN(n + 10)` sets 10, not 11. If you want 11, use `setN(c => c + 10)`. Batching only groups updates into one render; it does not change the snapshot rule.

## [135. Transitions (useTransition)](../06-performance/135-transitions-usetransition.md)

**Q1. What does `useTransition` do?**

**A.** It marks state updates as non-urgent so React can interrupt their rendering to handle urgent updates (typing, clicks). It gives `isPending` to show feedback and `startTransition` to wrap the updates.

**Q2. `useTransition` vs `useDeferredValue`?**

**A.** `useTransition` wraps the code that sets state, so you need control over the setter and get `isPending`. `useDeferredValue` takes a value (for example from props) and returns a lagging copy. Use `useDeferredValue` when you cannot wrap the update, such as a value from a parent or a library.

**Q3. How do transitions work with Suspense?**

**A.** If an update inside a transition makes a component suspend, React keeps showing the already visible UI instead of replacing it with the Suspense fallback. The new UI appears when ready. Without a transition, the boundary would show its fallback immediately.

**Q4. Can you use `startTransition` without the hook?**

**A.** Yes. `import { startTransition } from 'react'` works anywhere (outside components, in libraries), but it does not give you `isPending`. The hook is for when you need the pending flag.

**Q5. Which updates cannot be transitions?**

**A.** Updates to controlled text inputs (they must be synchronous), and anything that must be immediate. Also, transitions do not make slow code faster; they only make it interruptible. Heavy computation that is not React rendering still blocks the thread.

**Q6. Tricky interview question**

```jsx
function App() {
  const [count, setCount] = useState(0);
  const [isPending, startTransition] = useTransition();

  function onClick() {
    startTransition(() => {
      setCount(c => c + 1);
    });
    setCount(c => c + 10);
  }

  console.log('render', count, isPending);
  return <button onClick={onClick}>go</button>;
}
// Question: from count = 0, click once. What is logged?
```

**A.** React processes the urgent update first. Updates are applied in priority order, so the urgent `+10` renders first and shows `render 10 true` (the `isPending` flag is set in the same urgent batch). When React then renders the transition lane, it re-applies the queued updates in order: the transition's `+1` is applied on top of the already urgent state, so the final committed value is `11`, logged as `render 11 false`. Transitions never lose updates: they are only deferred in priority. This is also why `isPending` is `true` in the first log. (Exact intermediate logs are version-dependent; the final state `11` is the reliable part.)
