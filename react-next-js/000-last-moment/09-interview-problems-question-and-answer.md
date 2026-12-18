# Interview problems Q&A

## Important scenario Q&A

**Q. A debounced search works until the component unmounts halfway through loading. What should your demo show?**

**A.** Dispose the timer and stop or ignore outdated requests. Verify no stale result replaces a later search, using deterministic timing.

## [191. Build Counter App (useState)](../09-interview-problems/191-counter-app/notes.md)

**Q1. Why use `setCount(c => c + 1)` instead of `setCount(count + 1)`?**

**A.** The functional form receives the latest queued state, so it is correct when several updates are batched, when called in async callbacks, intervals or effects where `count` may be stale. It also lets you omit `count` from dependency arrays.

**Q2. What re-renders when you click "+"?**

**A.** The `App` component and all children that are not memoised. State lives in `App`, so React re-runs the function, compares the new JSX with the old one and updates only the changed DOM text node (the `<h1>`). If the counter is small and isolated, this is cheap.

**Q3. How do you prevent the count from going below zero?**

**A.** Clamp in the update (`Math.max(0, c - step)`) and disable the button (`disabled={count <= 0}`). The first protects logic (also from keyboard/other callers), the second helps the user.

**Q4. Where should `step` live: its own state, or derived?**

**A.** It is user input, so it needs its own state (controlled input). `count` after clicks is state too. Things you can compute (for example `isMax = count >= MAX`) should be derived during render and not stored.

**Q5. How would you make the counter persist after refresh?**

**A.** Initialise from `localStorage` with lazy init (`useState(() => Number(localStorage.getItem('count')) || 0)`) and save in a `useEffect([count])`. In Next.js guard against SSR (`localStorage` does not exist on the server) by reading in an effect or using a custom hook (topic 205).

**Q6. Tricky interview question**

```jsx
function App() {
  const [count, setCount] = useState(0);
  const handle = () => {
    setCount(count + 1);          // A
    setCount(count + 1);          // B
    setCount((c) => c + 1);       // C
    console.log(count);           // D
  };
  return <button onClick={handle}>{count}</button>;
}
// After ONE click: what does the console show, what does the button show,
// and how many renders happen?
```

**A.** The console prints `0` (D), the button shows `2`, and there is **one** re-render. `count` inside `handle` is the value from this render (0), so A queues "set to 1" and B queues "set to 1" again. C queues an updater: `c => c + 1`. React processes the queue in order: 0 → 1 → 1 → 2. React 18 batches all three updates into a single render, and state does not change inside the running handler, which is why `console.log(count)` still prints 0.

## [192. Build Todo App (CRUD)](../09-interview-problems/192-todo-app/notes.md)

**Q1. How do you add, update and delete items in an array state without mutation?**

**A.** Add: `[...prev, item]`. Update: `prev.map(t => t.id === id ? { ...t, ...changes } : t)`. Delete: `prev.filter(t => t.id !== id)`. Each returns a new array, so React sees a changed reference and re-renders.

**Q2. Why do you need unique, stable keys?**

**A.** Keys let React match old and new elements across renders. Stable ids keep component state (edit mode, input drafts) attached to the right row when the list changes. Index keys break this on insert, delete or reorder.

**Q3. Why is `loadTodos` passed to `useState` instead of `loadTodos()`?**

**A.** Passing the function is lazy initialisation: React calls it once on the first render. Calling it every render would read and parse `localStorage` each time (wasted work), even though the result is ignored after the first render.

**Q4. How would you optimise a list of 10,000 todos?**

**A.** Wrap `TodoItem` in `React.memo` and pass stable callbacks (`useCallback`, which works well because the handlers use functional updates and need no changing dependencies), paginate or virtualise the list (topic 209), and avoid recalculating the filter with `useMemo` if profiling shows a cost.

**Q5. Where would the edit state live, and why?**

**A.** In `TodoItem`, because only that row needs `editing` and `draft`. Putting it in `App` would re-render the whole list on every keystroke. Only the saved result is sent up with `onEdit(id, text)`.

**Q6. Tricky interview question**

```jsx
function List() {
  const [items, setItems] = useState(['a', 'b', 'c']);
  return (
    <>
      {items.map((x, i) => (
        <input key={i} defaultValue={x} />      // index as key, uncontrolled input
      ))}
      <button onClick={() => setItems((p) => p.slice(1))}>Remove first</button>
    </>
  );
}
// The user types "ZZZ" into the FIRST input, then clicks "Remove first".
// What do the inputs show now?
```

**A.** The two remaining inputs show `ZZZ` and `b`, which is not what you expect. After removal `items = ['b','c']`. With keys `0` and `1`, React matches the old input 0 with the new input 0 (it keeps the DOM node and its typed value `ZZZ`), and `defaultValue` only matters on mount, so it does not update. Input with key 2 is removed. With stable keys (`key={x}`), React would remove the DOM node of `a` (with the `ZZZ` text), and the inputs would show `b` and `c`. Lesson: index keys are only safe for static lists that never reorder, insert or delete.

## [193. Build Search with Debounce](../09-interview-problems/193-search-with-debounce/notes.md)

**Q1. What is the difference between debounce and throttle?**

**A.** Debounce waits until activity stops, then fires once (good for search input). Throttle fires at most once per interval during continuous activity (good for scroll or resize handlers). Debounce delays the first call; throttle usually allows the first immediately.

**Q2. How does `useDebounce` work?**

**A.** It keeps a copy of the value in state. An effect sets a timer to update the copy after `delay`; the cleanup clears the timer when the value changes first. So the copy changes only after the value has been stable for `delay` ms.

**Q3. What is a race condition in search and how do you fix it?**

**A.** Responses can return out of order, so an old response replaces newer results. Fix by cancelling the previous request with `AbortController`, by an `ignore` flag in the effect cleanup, or by using TanStack Query where the query key identifies the latest request.

**Q4. Why is an `AbortError` ignored in the catch block?**

**A.** Aborting is intentional when the query changes or the component unmounts. Treating it as a failure would flash an error message and call state setters after unmount.

**Q5. How do you choose the delay?**

**A.** Typically 250 to 500 ms: shorter feels responsive but sends more requests; longer feels slow. Combine with a minimum length (for example 2 characters) and caching of previous queries. Test with real users and network speed.

**Q6. Tricky interview question**

```jsx
function App() {
  const [text, setText] = useState('');
  const debounced = useDebounce(text, 500);
  console.log('render', text, debounced);
  return <input value={text} onChange={(e) => setText(e.target.value)} />;
}
// The user types "ab" quickly (both keys within 500ms), then waits 1 second.
// What is logged (ignore the very first mount log)?
```

**A.** `render a ` → `render ab ` → (after ~500 ms) `render ab ab`. Each keystroke updates `text` and re-renders; `debounced` stays at its old value `''` because the timer for "a" was cleared by the effect cleanup when "ab" arrived. Only one timer finishes, 500 ms after the last key, calling `setDebounced('ab')`, which triggers one more render. So there are 3 renders after mount for 2 keystrokes, and only the last one has the new debounced value. Debounce does not reduce renders caused by typing; it reduces the work driven by the debounced value.

## [194. Build Infinite Scroll](../09-interview-problems/194-infinite-scroll/notes.md)

**Q1. Why use `IntersectionObserver` instead of the scroll event?**

**A.** It runs asynchronously off the main scroll path, gives visibility information without forcing layout reads, and fires only when visibility changes. Scroll listeners fire constantly and often cause jank unless throttled.

**Q2. What is `rootMargin` used for?**

**A.** It grows or shrinks the observed area. `rootMargin: '200px'` makes the sentinel count as visible 200 px before it actually enters the viewport, so the next page loads before the user reaches the bottom, which makes scrolling feel seamless.

**Q3. How do you avoid loading the same page twice?**

**A.** Use a synchronous guard (`useRef` flag or the library's `isFetchingNextPage`), update `page` from reliable data, and use unique ids as keys. State alone is not enough because `setLoading(true)` is not applied before a second observer callback.

**Q4. Infinite scroll vs pagination: when to use which?**

**A.** Infinite scroll suits feeds and discovery (social, product browsing) and mobile. Pagination suits tasks where users need to find, compare or return to a position, need a footer, or when SEO and shareable page URLs matter. Hybrid: "Load more" button.

**Q5. How do you handle thousands of items without slowing the page?**

**A.** Virtualise (render only the rows in view, as with `react-window` or TanStack Virtual, topic 209), keep rows light with `React.memo`, use fixed-size images, and cap memory by dropping very old pages in `useInfiniteQuery` (`maxPages`, version-dependent).

**Q6. Tricky interview question**

```jsx
function Feed() {
  const [items, setItems] = useState([]);
  const [page, setPage] = useState(0);
  const loadMore = () => {
    fetchPage(page).then((res) => {
      setItems((prev) => [...prev, ...res]);
      setPage(page + 1);                          // uses `page` from the closure
    });
  };
  useEffect(() => {
    const io = new IntersectionObserver(([e]) => e.isIntersecting && loadMore());
    io.observe(sentinel.current);
    return () => io.disconnect();
  }, []);                                         // observer created ONCE
  /* ... */
}
// After scrolling, which page is fetched each time?
```

**A.** Always page `0`. The observer was created once on mount, so its callback holds the first render's `loadMore`, which closed over `page = 0`. Each trigger fetches page 0 again and sets `page` to `1` repeatedly, so the list shows duplicate items. This is a **stale closure**. Fixes: recreate the observer when `loadMore` changes (put it in the dependency array, as in `App.jsx`), keep the current page in a ref, or use a functional update and a ref for the page number. Also use a loading guard so two triggers cannot run at once.

## [195. Build Modal Component](../09-interview-problems/195-modal-component/notes.md)

**Q1. Why use a Portal for a modal?**

**A.** A Portal renders children into a different DOM node (usually `document.body`) while keeping them in the same React tree. That avoids parent CSS issues (overflow clipping, stacking contexts, transforms), keeps z-index simple, and still preserves context and event bubbling.

**Q2. What makes a modal accessible?**

**A.** `role="dialog"` (or `alertdialog`), `aria-modal="true"`, a label (`aria-labelledby`), moving focus into the dialog on open, trapping Tab inside, closing with Escape, returning focus to the trigger on close, and making the background inert (`inert` attribute or `aria-hidden`). Native `<dialog>` handles most of this.

**Q3. How do you stop the page scrolling behind the modal?**

**A.** Set `document.body.style.overflow = 'hidden'` while open and restore the previous value on cleanup. For iOS and layout shift from the missing scrollbar you may also add padding or use `overscroll-behavior`. Library implementations handle many edge cases.

**Q4. Why store `onClose` in a ref?**

**A.** Parents often pass an inline function, a new reference on each render. If the effect depended on it, the effect would clean up and re-run each time (unlocking scroll, restoring focus, re-adding listeners). The ref gives the effect the latest function without being a dependency. (In React 19.2, `useEffectEvent` can express non-reactive logic invoked by the effect.)

**Q5. Controlled vs uncontrolled modal API?**

**A.** Controlled: the parent owns `open` and passes `onClose` (as in this solution), easy to coordinate with other state. Uncontrolled/compound: `<Dialog><Dialog.Trigger/><Dialog.Content/></Dialog>` owns state internally (Radix, Headless UI). Many production apps use these libraries for the accessibility details.

**Q6. Tricky interview question**

```jsx
function Parent() {
  return (
    <div onClick={() => console.log('parent clicked')}>
      <Modal open onClose={() => {}}>
        <button>Inside</button>
      </Modal>
    </div>
  );
}
// Modal uses createPortal(..., document.body). The user clicks "Inside".
// Is "parent clicked" logged? The parent div is not an ancestor in the DOM.
```

**A.** Yes, `parent clicked` is logged. React synthetic events bubble along the **React component tree**, not the DOM tree. The portal's content is still a child of `Modal`, which is a child of the `div` with the handler, so the click bubbles up to it even though the DOM nodes live under `document.body`. To prevent it, call `e.stopPropagation()` inside the modal (as `App.jsx` does on the dialog), or avoid attaching click handlers to ancestors of a portal. This also means context from parents is available inside the portal.

## [196. Build Accordion Component](../09-interview-problems/196-accordion-component/notes.md)

**Q1. Why store open items as a `Set` of ids and not a boolean array?**

**A.** Ids are stable even if items reorder or are filtered, `Set.has` is O(1), and the same shape handles both single (one id) and multiple (many ids) modes. Index-based arrays break when the list changes.

**Q2. How do you support both single and multiple mode?**

**A.** A `multiple` prop. In `toggle`, start from a copy of the previous set when `multiple` is true, otherwise from an empty set. Then toggle the clicked id.

**Q3. Which ARIA attributes are needed?**

**A.** On the button: `aria-expanded` (state) and `aria-controls` (panel id). On the panel: `role="region"` and `aria-labelledby` pointing to the button. Headers should be real headings containing buttons. Optional keyboard: Arrow Up/Down, Home, End to move between headers.

**Q4. `hidden` vs conditional rendering: which one and why?**

**A.** `hidden` keeps the DOM and component state (typed input, scroll, video), allows CSS animation and SEO of the text, but renders everything up front. Conditional rendering saves work for heavy content but loses state. Choose by content weight and state needs.

**Q5. How would you make it controlled?**

**A.** Accept `value` (open ids) and `onValueChange` props, and use internal state only when `value` is undefined. Libraries (Radix Accordion) support both. It lets parents open a section from outside, for example from a URL hash.

**Q6. Tricky interview question**

```jsx
function Panel({ title }) {
  const [text, setText] = useState('');
  return <div><b>{title}</b><input value={text} onChange={(e) => setText(e.target.value)} /></div>;
}

function Demo() {
  const [open, setOpen] = useState(true);
  return (
    <>
      <button onClick={() => setOpen((o) => !o)}>toggle</button>
      {open && <Panel title="A" />}                  // conditional rendering
    </>
  );
}
// The user types "hello", clicks toggle twice (close, then open). What is in the input?
```

**A.** The input is **empty**. `{open && <Panel />}` unmounts `Panel` when `open` is false, which destroys its state. When shown again it is a brand-new instance with `text = ''`. If you render the panel always and hide it with the `hidden` attribute or CSS (`display: none`), the component stays mounted and keeps `hello`. This is why `App.jsx` uses `hidden={!isOpen}`. Trade-off: hidden panels still render (cost for heavy content); for expensive content use conditional rendering and lift the state up, or lazy-render on first open.

## [197. Build Tabs Component](../09-interview-problems/197-tabs-component/notes.md)

**Q1. What are compound components?**

**A.** A set of components designed to work together and share implicit state, usually through Context, such as `Tabs`, `Tabs.Tab` and `Tabs.Panel`. The caller composes the structure declaratively and the parts stay connected without passing props manually.

**Q2. What is roving tabindex?**

**A.** A keyboard pattern where only one item in a group (the selected tab) has `tabIndex=0` and the others have `-1`. Tab moves focus into and out of the group in one stop, and arrow keys move focus within. It keeps long tab lists usable by keyboard.

**Q3. Which ARIA roles does a tabs widget need?**

**A.** `role="tablist"` on the container, `role="tab"` on each trigger with `aria-selected` and `aria-controls`, and `role="tabpanel"` on each panel with `aria-labelledby`. Only the active panel is displayed (others hidden or unmounted).

**Q4. Should the active tab live in state or in the URL?**

**A.** Use local state for small UI-only toggles. Use the URL (search param or route segment) when users should be able to share, bookmark, reload or use the back button for a tab, and when each tab's content should be indexable. In Next.js the URL approach also lets Server Components fetch only the active tab's data.

**Q5. How does a controlled `Tabs` differ?**

**A.** It takes `value` and `onValueChange` props, so the parent owns the active tab (for example syncing with the URL). Support both with an internal state fallback when `value` is not provided, as Radix UI does.

**Q6. Tricky interview question**

```jsx
function Tabs({ children }) {
  const [active, setActive] = useState('a');
  const ctx = { active, setActive };                  // new object every render
  console.log('Tabs render');
  return <Ctx.Provider value={ctx}>{children}</Ctx.Provider>;
}
const Panel = React.memo(function Panel({ id }) {
  const { active } = useContext(Ctx);
  console.log('Panel render', id);
  return active === id ? <p>{id}</p> : null;
});
// <Tabs><Panel id="a" /><Panel id="b" /></Tabs>
// Something re-renders Tabs' PARENT with no state change in Tabs. What logs?
```

**A.** `Tabs render`, then `Panel render a` and `Panel render b`. Normally `React.memo` would skip each `Panel`, because its props (`id`) did not change. But `Panel` consumes the context, and `Tabs` creates a **new `ctx` object on every render**, so React sees a changed Provider value and re-renders every consumer, even though `active` is the same. `memo` cannot block context updates. Fix: `const ctx = useMemo(() => ({ active, setActive }), [active])`. Lesson: memoise context values (`setActive` from `useState` is already stable).

## [198. Build Pagination Component](../09-interview-problems/198-pagination-component/notes.md)

**Q1. How do you compute the items for a page and the total number of pages?**

**A.** `totalPages = Math.ceil(totalItems / pageSize)` and `items.slice((page - 1) * pageSize, page * pageSize)` for 1-based pages. On a server use `OFFSET`/`LIMIT` or `skip`/`take`.

**Q2. How does the ellipsis algorithm work?**

**A.** Always include the first and last page. Compute a window of `current ± siblings` clamped between 2 and `total - 1`. If the window starts after page 2, add `...` before it; if it ends before `total - 1`, add `...` after it. The function is pure, so it is easy to unit test.

**Q3. Client-side vs server-side pagination?**

**A.** Client-side loads all data and slices in the browser: simple, instant page changes, but heavy for large data. Server-side asks the backend for one page at a time: scalable and cheap per request, requires loading states and a total count. Use server-side for anything beyond a few hundred rows.

**Q4. Offset vs cursor pagination?**

**A.** Offset (`page=3`) is simple and supports jumping to a page, but gets slower for large offsets and can duplicate or skip rows if data changes between requests. Cursor/keyset (`after=<id>`) is fast and stable for feeds, but cannot jump to arbitrary pages.

**Q5. How do you make pagination accessible and SEO-friendly?**

**A.** Wrap it in `<nav aria-label="Pagination">`, mark the current page with `aria-current="page"`, use real links (`<a href="?page=2">`/`next/link`) so crawlers and middle-click work, disable Prev/Next at the ends, and keep the page in the URL.

**Q6. Tricky interview question**

```jsx
console.log(getPageRange(3, 5));
console.log(getPageRange(4, 5));
// Using the getPageRange from App.jsx (siblings = 1). What is printed?
```

**A.** The first call prints `[1, 2, 3, 4, 5]` and the second prints `[1, '...', 3, 4, 5]`. For `(3, 5)`: `start = max(2, 2) = 2` and `end = min(4, 4) = 4`. There is no left gap (`start > 2` is false) and no right gap (`end < 4` is false), so every page appears. For `(4, 5)`: `start = max(2, 3) = 3` and `end = min(4, 5) = 4`. Now `start > 2` is true, so `'...'` is inserted, but it hides only page 2. A better implementation shows page 2 instead of an ellipsis when the gap is exactly one page. Trace the algorithm by hand like this; this off-by-one detail is exactly what interviewers probe.

## [199. Build Form with Validation](../09-interview-problems/199-form-with-validation/notes.md)

**Q1. Controlled vs uncontrolled inputs in forms?**

**A.** A controlled input gets its `value` from React state and updates it in `onChange`, so React is the single source of truth and validation is easy. An uncontrolled input keeps its value in the DOM and you read it with a ref or `FormData`. Uncontrolled is lighter for big forms and works well with Server Actions.

**Q2. When should you show validation errors?**

**A.** Not on first render and not on the first keystroke. Show them after blur (touched) and for all fields after a submit attempt. This avoids shouting at the user while they are still typing.

**Q3. Why derive `errors` instead of storing it in state?**

**A.** Errors are a function of values, so storing them duplicates state and can go out of sync. A computed value is always correct and removes whole classes of bugs. If validation is expensive, wrap it in `useMemo`.

**Q4. Is client-side validation enough?**

**A.** No. Anyone can bypass the browser with curl. Client validation is for user experience; the server must validate again (in an API route or Server Action) and be the real gatekeeper.

**Q5. How do you make a form accessible?**

**A.** Use `<label>` for each input, `aria-invalid` on bad fields, `aria-describedby` pointing to the error element, `role="alert"` on error text so screen readers announce it, and a real `<button type="submit">` so Enter works.

**Q6. Tricky interview question**

```jsx
import { useState } from 'react';

function Form() {
  const [values, setValues] = useState({ email: '' });
  const [errors, setErrors] = useState({});

  const onChange = (e) => {
    setValues({ email: e.target.value });                 // update value
    if (!values.email.includes('@')) setErrors({ email: 'Invalid' }); // validate
  };
  return <input value={values.email} onChange={onChange} />;
}
```
What is wrong when the user types `a@` one character at a time?

**A.** The validation reads `values.email`, which is the value from the **previous** render (state is a snapshot; `setValues` does not change the variable in the current call). So the error lags one keystroke behind: after typing `@` the check still sees `a` and flags it invalid, and the error is stored separately so it may remain stale. Fix: validate the new value (`const next = e.target.value`), or better, derive `errors = validate(values)` during render.

## [200. Build Dark Mode Toggle](../09-interview-problems/200-dark-mode-toggle/notes.md)

**Q1. How do you build dark mode in React?**

**A.** Keep the theme in a context provider, save it in `localStorage`, apply it as a `data-theme` attribute on `<html>`, and define colours as CSS variables per theme. Components just use the variables.

**Q2. Why CSS variables instead of conditional classes in each component?**

**A.** Changing one attribute updates every colour with a single style recalculation. No component re-renders just for colours, so it is faster and simpler.

**Q3. How do you respect the user's OS setting?**

**A.** Use `window.matchMedia('(prefers-color-scheme: dark)')` as the fallback when nothing is saved. You can also listen for its `change` event to follow the OS live.

**Q4. How do you avoid the white flash on reload in Next.js?**

**A.** The server cannot read `localStorage`, so use a cookie (read in the layout) or an inline blocking script that sets `data-theme` before paint. `next-themes` implements this.

**Q5. Why use `useMemo` and `useCallback` here?**

**A.** A context value that changes identity re-renders all consumers. `useMemo` keeps the value object stable between renders where the theme did not change, and `useCallback` keeps `toggle` stable.

**Q6. Tricky interview question**

```jsx
// Next.js client component, rendered on the server first
function Banner() {
  const theme = typeof window !== 'undefined' ? localStorage.getItem('theme') : 'light';
  return <p>Theme: {theme}</p>;
}
```

**A.** There is no crash, but there is a **hydration mismatch**. The server renders "Theme: light". If the browser has `dark` saved, the first client render produces "Theme: dark", and React warns that server and client HTML differ. The first render must match the server. Read the stored value after mount (in `useEffect`) or from a cookie on the server.

## [201. Build Shopping Cart](../09-interview-problems/201-shopping-cart/notes.md)

**Q1. Why `useReducer` instead of `useState` for a cart?**

**A.** The cart has several related actions with rules (merge duplicates, remove at 0). A reducer centralises them in one pure function, which is easy to test and reason about. `useState` spreads that logic across handlers.

**Q2. Why not store the total in state?**

**A.** It is derived data. Storing it creates two sources of truth that can disagree. Compute it during render, and use `useMemo` if the calculation is expensive.

**Q3. How do you persist the cart?**

**A.** Lazy-initialise the reducer from `localStorage` (`useReducer(reducer, undefined, loadInitial)`) and save in `useEffect([items])`. Wrap `JSON.parse` in try/catch for corrupted data. For logged-in users, persist on the server instead.

**Q4. How do you stop the whole page re-rendering when the cart changes?**

**A.** Split context into state and dispatch contexts, memoise heavy children with `React.memo`, or use a selector-based store (Redux Toolkit, Zustand) so a component subscribes only to the slice it needs.

**Q5. Is client-side price calculation safe?**

**A.** It is fine for display, but the server must recompute prices and stock at checkout, because the browser can be tampered with.

**Q6. Tricky interview question**

```jsx
function reducer(state, action) {
  if (action.type === 'inc') {
    state.count++;               // mutation
    return state;                // same reference
  }
  return state;
}
const [state, dispatch] = useReducer(reducer, { count: 0 });
<button onClick={() => dispatch({ type: 'inc' })}>{state.count}</button>
```

**A.** The button text does **not** update. The reducer returns the same object, so React compares with `Object.is`, sees no change and bails out of re-rendering. The count was mutated in memory, so it may suddenly appear after some unrelated re-render, which makes the bug confusing. In dev StrictMode the reducer also runs twice, so the mutation would add 2. Always return a new object.

## [202. Build Star Rating Component](../09-interview-problems/202-star-rating/notes.md)

**Q1. What is a controlled component?**

**A.** A component whose value comes from props and whose changes are reported via a callback. The parent is the single source of truth. Here `value` and `onChange` make `StarRating` controlled.

**Q2. Why is hover kept in local state?**

**A.** It is temporary UI state that the parent does not care about. Keeping it local avoids re-rendering the parent on every mouse move.

**Q3. How do you make it accessible?**

**A.** Use `role="radiogroup"` with `role="radio"` buttons, `aria-checked`, readable labels, and real `<button>` elements so keyboard users can Tab and press Space. Optionally add arrow-key navigation.

**Q4. How would you support half ratings?**

**A.** Track the pointer position inside each star and decide whether the click is on the left or right half, then use steps of 0.5. Render a clipped half-filled star for fractional values.

**Q5. How do you prevent unnecessary re-renders in a list of rating widgets?**

**A.** Wrap `StarRating` in `React.memo` and give `onChange` a stable identity with `useCallback` (or pass an id and let the child call a single stable handler).

**Q6. Tricky interview question**

```jsx
function Stars() {
  const [rating, setRating] = useState(0);
  return [1, 2, 3].map((n) => (
    <button key={n} onClick={setRating(n)}>{n}</button>
  ));
}
```

**A.** React throws "Too many re-renders". `setRating(n)` is executed during render (the result `undefined` is passed to `onClick`). It queues a state update, which causes a render, which calls `setRating` again, forever. React stops the loop after a limit and throws. Fix: `onClick={() => setRating(n)}`.

## [203. Build Drag and Drop](../09-interview-problems/203-drag-and-drop/notes.md)

**Q1. Which events does native drag and drop use?**

**A.** On the dragged element: `dragstart`, `drag`, `dragend`. On the target: `dragenter`, `dragover`, `dragleave`, `drop`. You must cancel `dragover` for `drop` to fire.

**Q2. Where should the data live, `dataTransfer` or state?**

**A.** The real data lives in React state. `dataTransfer` only carries a small string (an id) between the events, and it can only be read fully in `drop`.

**Q3. Why does native drag and drop not work well on mobile?**

**A.** HTML5 drag events are not fired by most touch browsers. Use pointer events or a library such as `@dnd-kit`, which supports touch and keyboard.

**Q4. How do you make drag and drop accessible?**

**A.** Provide a keyboard alternative (for example a "Move to..." menu, or dnd-kit's keyboard sensor), announce changes with `aria-live`, and keep focus on the moved item.

**Q5. How would you save the new position to a server?**

**A.** Update state optimistically, call the API (or Server Action), and roll the state back if the request fails. Debounce if the user can drop many times quickly.

**Q6. Tricky interview question**

```jsx
<div onDrop={() => alert('dropped')}>Drop here</div>
```

**A.** The alert never appears. By default the browser treats most elements as **not** valid drop targets. The target must call `preventDefault()` on `dragover` (and `dragenter` for some cases) to signal that dropping is allowed. Without it the `drop` event is never dispatched. Fix: add `onDragOver={(e) => e.preventDefault()}`.

## [204. Build Custom Hook — useFetch](../09-interview-problems/204-custom-hook-usefetch/notes.md)

**Q1. Why do we need `AbortController` in a fetch hook?**

**A.** To cancel the request when the component unmounts or the URL changes. It prevents race conditions and state updates from stale responses, and saves bandwidth.

**Q2. Does `fetch` reject on HTTP errors?**

**A.** No. It rejects only on network failure or abort. For 404/500 the promise resolves with `res.ok === false`, so you must check and throw yourself.

**Q3. What is a race condition in data fetching?**

**A.** Two requests are in flight and the older one finishes last, so its data replaces the newer data. Aborting (or ignoring) outdated requests in the effect cleanup fixes it.

**Q4. Why is this not enough for production?**

**A.** There is no caching, deduplication, retry, pagination or background refetch, and each component fetches separately. Use TanStack Query v5, SWR or RTK Query.

**Q5. In React 18 StrictMode my effect runs twice in dev. Is that a bug?**

**A.** No. Dev StrictMode mounts, unmounts and remounts to expose missing cleanup. With abort in cleanup, the first request is cancelled and the second completes, which is the correct behaviour. It does not happen in production.

**Q6. Tricky interview question**

```jsx
function List() {
  const { data } = useFetch('/api/items', { headers: { 'X-Token': 'abc' } }); // naive hook
  return <p>{data?.length}</p>;
}
// naive hook: useEffect(() => { ...fetch(url, options)... setData(json) }, [url, options]);
```

**A.** An infinite request loop. The object literal `{ headers: ... }` is a new object on every render, so `options` fails the `Object.is` check and the effect re-runs. Each response calls `setData`, which re-renders, which creates a new `options`, which fetches again. Fix: serialise options for the dependency (as in `useFetch.js`), memoise them with `useMemo`, or define them outside the component.

## [205. Build Custom Hook — useLocalStorage](../09-interview-problems/205-custom-hook-uselocalstorage/notes.md)

**Q1. Why use a function in `useState(() => read(...))`?**

**A.** Lazy initialisation runs the function only on the first render. Without it, `localStorage` would be read and parsed on every render.

**Q2. When does the `storage` event fire?**

**A.** When storage is changed from a different document with the same origin (another tab or window). It does not fire in the tab that made the change.

**Q3. localStorage vs sessionStorage vs cookies?**

**A.** `localStorage` persists until cleared and is per-origin; `sessionStorage` lasts for the tab session; cookies are sent to the server with each request and can be read in SSR. Never store secrets or tokens in `localStorage` (readable by any script, so XSS can steal them).

**Q4. What is the storage limit and what happens when it is exceeded?**

**A.** About 5 MB per origin in most browsers (browser-dependent). `setItem` throws a `QuotaExceededError`, so wrap it in try/catch.

**Q5. How do you avoid hydration errors in Next.js?**

**A.** Make the first client render match the server (render the default), then read storage in `useEffect`, or use `useSyncExternalStore` with a `getServerSnapshot`, or read from cookies on the server.

**Q6. Tricky interview question**

```jsx
// Two components in the SAME tab
function A() { const [n, setN] = useLocalStorage('count', 0); return <button onClick={() => setN(n + 1)}>{n}</button>; }
function B() { const [n] = useLocalStorage('count', 0); return <p>{n}</p>; }
```

**A.** Clicking the button in `A` updates `localStorage`, but `B` does **not** update. The browser's `storage` event fires only in *other* documents (other tabs), never in the tab that made the change. Each hook call also has its own state. To sync within a tab, dispatch a custom event after `setItem` and listen for it, or lift the state to context, or use `useSyncExternalStore` with a shared subscription.

## [206. Build Custom Hook — useDebounce](../09-interview-problems/206-custom-hook-usedebounce/notes.md)

**Q1. What is debounce?**

**A.** A technique that delays running a function until a quiet period has passed since the last call. Only the last call in a burst runs.

**Q2. Debounce vs throttle?**

**A.** Debounce runs once after the events stop (search box). Throttle runs at most once per interval while events continue (scroll, resize). Debounce waits; throttle samples.

**Q3. Why does the hook return a value rather than a function?**

**A.** Value debouncing fits React's declarative model: effects depend on the settled value. A function debounce needs a stable timer across renders (ref/useMemo), which is easier to get wrong.

**Q4. How do you handle slow responses arriving out of order?**

**A.** Debounce reduces the number of requests, but it does not remove races. Also cancel with `AbortController` in the effect cleanup (or use TanStack Query, which handles stale queries).

**Q5. What delay should you choose?**

**A.** 250 to 500 ms for search typing feels responsive but saves requests. Shorter for autocomplete, longer for expensive operations. Always test with real users.

**Q6. Tricky interview question**

```jsx
function App() {
  const [text, setText] = useState('');
  const debounced = useDebounce(text, 300);
  useEffect(() => { console.log('effect:', JSON.stringify(debounced)); }, [debounced]);
  // user types "a", "b", "c" within 100 ms total, then stops
  return <input onChange={(e) => setText(e.target.value)} />;
}
```

**A.** The console shows `effect: ""` once on mount (the initial value), then after 300 ms of silence `effect: "abc"` once. The intermediate values "a" and "ab" never reach `debounced`, because each new keystroke clears the previous timer. Note the initial run: the effect also fires on mount with the initial value, so guard it if you do not want a request for an empty query.

## [207. Build Custom Hook — useOnClickOutside](../09-interview-problems/207-custom-hook-useonclickoutside/notes.md)

**Q1. How does the hook decide the click was outside?**

**A.** `ref.current.contains(event.target)` is false. `contains` checks whether the target is the element or one of its descendants.

**Q2. Why `mousedown` instead of `click`?**

**A.** It fires earlier, before other handlers change the DOM. With `click`, an element removed during the click can make `contains` return false, so inside clicks look like outside clicks. Also add `touchstart` for touch devices.

**Q3. Why store the handler in a ref?**

**A.** Callers usually pass an inline arrow function that changes every render. Keeping the latest one in a ref lets the document listener stay attached once, and still call fresh code with current state.

**Q4. Do portals (modals rendered with `createPortal`) break this hook?**

**A.** Yes. A portal's DOM is outside the ref's DOM subtree, so clicks in it look outside, even though React events bubble through the React tree. Include both refs, or check `event.target.closest('[data-portal]')`.

**Q5. How do you also support the Escape key and focus trapping?**

**A.** Add a `keydown` listener for Escape, return focus to the trigger on close, and trap focus inside dialogs. Libraries like Radix UI or the native `<dialog>` element handle this for you.

**Q6. Tricky interview question**

```jsx
function Menu() {
  const ref = useRef(null);
  const [open, setOpen] = useState(false);
  useOnClickOutside(ref, () => setOpen(false));
  return (
    <div>
      <button onClick={() => setOpen(true)}>Open</button>   {/* outside the ref! */}
      {open && <ul ref={ref}><li>Item</li></ul>}
    </div>
  );
}
```

**A.** The menu does not stay open when you click "Open", or flickers. The "Open" button is **outside** the element with the ref, so pressing it is an "outside click". `mousedown` fires first and calls `setOpen(false)`, then `click` calls `setOpen(true)`. Because mousedown happens before click, the final state is usually open, but when the menu is already open, clicking the button closes it and immediately reopens it, so the toggle never works. Fix: put the ref on a wrapper that contains both the button and the menu.

## [208. Build Custom Hook — useWindowSize](../09-interview-problems/208-custom-hook-usewindowsize/notes.md)

**Q1. Why start with `undefined` instead of the real width?**

**A.** The server has no window, so it renders with no size. The first client render must produce the same HTML, otherwise React reports a hydration mismatch. The real size is set after mount in an effect. Callers must handle `undefined`.

**Q2. Why return a cleanup from `useEffect`?**

**A.** The effect adds a global listener. Without removing it, each mount adds another one, memory leaks, and handlers keep calling `setState` for components that no longer exist. Cleanup also makes Strict Mode double-mount safe.

**Q3. Throttle vs debounce for resize?**

**A.** Throttle runs at most once per interval, so the UI updates smoothly during the drag. Debounce waits until the user stops, so the UI updates only at the end. This hook uses throttle. Use debounce when only the final size matters.

**Q4. What does `[throttleMs]` in the dependency array do?**

**A.** The effect uses `throttleMs`, so it is a dependency. If the caller changes the delay, the old listener is cleaned up and a new one is added with the new delay. With `[]` the hook would keep using the first delay (a stale closure).

**Q5. When would you use CSS instead of this hook?**

**A.** When only styling changes with width. Media queries and container queries need no JavaScript, no re-renders and have no hydration issue. Use the hook when behaviour or the rendered tree must change (different components, different data).

**Q6. Tricky interview question**

```jsx
function useWindowSize() {
  const [size, setSize] = useState({ width: window.innerWidth });
  useEffect(() => {
    const onResize = () => setSize({ width: window.innerWidth });
    window.addEventListener('resize', onResize);
  }, []);
  return size;
}
```
Name every problem, in a Next.js app and in React Strict Mode.

**A.** (1) `window.innerWidth` in `useState` runs during server rendering and throws. (2) Even if guarded with `typeof window`, the server renders one value and the client another, which causes a hydration mismatch. (3) No cleanup: in development Strict Mode mounts, unmounts and mounts again, so two listeners stay attached, and on real unmount the listener leaks and calls `setSize` on an unmounted component. (4) No throttle, so many re-renders while resizing. The fix is the `useWindowSize` implementation above.

## [209. Implement Virtual List](../09-interview-problems/209-virtual-list/notes.md)

**Q1. What is list virtualization and why use it?**

**A.** Rendering only the items inside (and just around) the viewport. It keeps DOM size and render cost constant, so a list of 100,000 rows scrolls as smoothly as one of 100.

**Q2. Why is the spacer div needed?**

**A.** Rows are absolutely positioned and do not give the container any height. The spacer has the height of the full list, so the browser draws a correct scrollbar and allows scrolling to any position.

**Q3. What is overscan?**

**A.** Extra rows rendered beyond the visible edges. Scroll events and React updates are asynchronous, so without overscan fast scrolling shows blank gaps. Typical values are 3 to 10 rows.

**Q4. How do you handle variable row heights?**

**A.** Fixed heights give O(1) math. For variable heights you either measure rows (ResizeObserver) and keep a cache of offsets, searching it with binary search, or use an estimated height that is corrected after measuring. Libraries like TanStack Virtual do this.

**Q5. What are the downsides of virtualization?**

**A.** Browser find (Ctrl+F) and screen readers cannot see unrendered rows, SEO sees only initial rows, focus can be lost when a focused row scrolls out, and the implementation is more complex. Use it only for really large lists; pagination or "load more" is often simpler.

**Q6. Tricky interview question**

```jsx
// scrollTop = 85, itemHeight = 40, viewportHeight = 400, total = 100, overscan = 0
const first = Math.floor(85 / 40);          // ?
const count = Math.ceil(400 / 40);          // ?
const end = Math.min(100, first + count);   // ?
```
Which rows are shown, and is that enough?

**A.** `first = 2`, `count = 10`, `end = 12`, so rows 2 to 11 render. But the viewport starts 5px inside row 2 (85 - 80) and so shows part of row 12 at the bottom: the visible window covers pixels 85 to 485, and row 12 spans 480 to 520. With `overscan = 0` the bottom 5px would be blank. That is why `count` is computed with `ceil` and an overscan (or +1) is added. The general rule: when scrollTop is not a multiple of itemHeight, you need `ceil` plus a spare row.

## [210. Build Simple Redux from Scratch](../09-interview-problems/210-simple-redux-from-scratch/notes.md)

**Q1. What are the three principles of Redux?**

**A.** Single source of truth (one store), state is read-only (only changed by dispatching actions), and changes are made with pure functions (reducers).

**Q2. Why must reducers be pure?**

**A.** Redux compares references to detect changes. A mutation keeps the same reference, so subscribers miss it. Purity also makes time-travel debugging, testing and replaying actions possible.

**Q3. How does middleware work?**

**A.** Middleware has the signature `store => next => action`. It sits between `dispatch` and the reducer and can log, delay, transform or stop actions. `applyMiddleware` composes them so each `next` calls the following one, and the last calls the real `dispatch`.

**Q4. What does redux-thunk do?**

**A.** It lets you dispatch a function instead of an object. The middleware calls that function with `dispatch` and `getState`, so you can run async code and dispatch several actions over time.

**Q5. Why use `useSyncExternalStore` for `useSelector`?**

**A.** It is React 18's official API for subscribing to external stores. It avoids tearing in concurrent rendering (different components seeing different values in one render) and re-renders only when the selected snapshot changes. React-Redux v8+ uses it too.

**Q6. Tricky interview question**

```jsx
const log = (tag) => () => (next) => (action) => { console.log(tag); return next(action); };
const store = createStore(
  (s = 0) => s,
  applyMiddleware(log('A'), log('B'), log('C'))
);
store.dispatch({ type: 'x' });
```
What is printed, and why is `reduceRight` used?

**A.** It prints `A`, `B`, `C` in that order. `reduceRight` starts from the real `store.dispatch` and wraps it with C, then B, then A, so the final `dispatch` is A's function: A runs first, calls `next` which is B, which calls C, which calls the real dispatch. If you used `reduce` the order would be reversed (C, B, A). Note also that `createStore` itself dispatches `@@INIT` before middleware is applied, so the `log` middleware does not print for the init action.
