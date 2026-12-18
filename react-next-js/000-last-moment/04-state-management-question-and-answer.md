# State management Q&A

## Interview follow-ups

**Q. When is a memoized Redux selector worth using?**

**A.** Use createSelector for derived state that is expensive or returns a new reference such as a filtered array. Keep input selectors simple and stable, and derive the result in the output function. Verify that an unrelated action does not change the selected reference unnecessarily.

**Q. Why normalize entities in Redux? What does createEntityAdapter give you?**

**A.** Store ordered IDs separately from an ID-to-entity map. This avoids duplicated copies and lets a row subscribe to one entity. createEntityAdapter supplies common updates and selectors for this structure. Keep derived lists out of state unless they are independently meaningful. [Redux Toolkit reference](https://redux.js.org/toolkit/api/createEntityAdapter)

**Q. How do you coordinate work across Redux slices?**

**A.** Several slices can respond to the same domain action using extraReducers. Use a thunk or listener middleware for effects and multi-step coordination. Keep reducers pure and avoid dispatching from inside a reducer.

**Q. How do you keep an async Redux request race-safe and serializable?**

**A.** Store IDs, statuses and normalized errors in state. Keep promises and AbortControllers in the async layer. Abort obsolete requests where possible, and use a request ID or keyed result so a late response cannot overwrite a newer one.

## Important scenario Q&A

**Q. Updating one Redux record rerenders every table row. What do you check?**

**A.** Inspect selector references and subscription scope. Select per-row data by ID and measure renders after an unrelated update.

## [100. RTK Query — Data Fetching](../04-state-management/100-rtk-query-data-fetching.md)

**Q1. RTK Query kya hai, aur createAsyncThunk se kya alag hai?**

**A.** RTK Query server data fetching aur caching ke liye complete system hai: endpoints, auto hooks, cache, refetch, aur tags. `createAsyncThunk` sirf ek async action helper hai, aur cache, dedupe, invalidation sab aapko khud likhna padta hai.

**Q2. Tags kya hain aur kaise kaam karte hain?**

**A.** Tags cache entries ke labels hain. Query `providesTags` se bolti hai ki woh kis label ka data hai. Mutation `invalidatesTags` se bolta hai ki kaun se labels stale ho gaye. RTK Query matching queries ko refetch kar deta hai.

**Q3. Optimistic update kaise karte hain?**

**A.** Mutation ke `onQueryStarted` mein `api.util.updateQueryData` se cache ko turant change karo, `queryFulfilled` ka wait karo, aur error par `patch.undo()` call karo.

**Q4. Same args ki do requests ek saath aayein to kya hota hai?**

**A.** RTK Query dedupe karta hai: pending request ko share karta hai aur naya network call nahi bhejta. Alag args ki entries alag cache hoti hain.

**Q5. Server data ko Redux store mein kyon rakhna chahiye, jab `useState` bhi hai?**

**A.** Ek hi data ko kai components ko chahiye ho, cache ka lifetime (`keepUnusedDataFor`) chahiye, ya mutation ke baad automatic refetch chahiye, to RTK Query kaam aata hai. Ek component ka simple UI state `useState` mein hi achha rehta hai.

**Q6. Tricky interview question**

```javascript
// ESM file (.mjs) — dedupe aur cache ka test
import { configureStore } from '@reduxjs/toolkit';                 // store
import { createApi } from '@reduxjs/toolkit/query';                // RTK Query
let serverHits = 0;                                                // server calls ginne ke liye
const api = createApi({
  reducerPath: 'api',                                              // state key
  baseQuery: async (id) => {                                       // har call par 20ms ka delay
    serverHits++;                                                  // count badhao
    await new Promise((r) => setTimeout(r, 20));                   // network jaisa delay
    return { data: `item-${id}` };                                 // data return
  },
  endpoints: (b) => ({ getItem: b.query({ query: (id) => id }) }), // query endpoint
});
const store = configureStore({
  reducer: { [api.reducerPath]: api.reducer },
  middleware: (g) => g().concat(api.middleware),
});
(async () => {                                                     // async IIFE
  const p1 = store.dispatch(api.endpoints.getItem.initiate('A'));  // A: pehli request
  const p2 = store.dispatch(api.endpoints.getItem.initiate('A'));  // A: dobara, pending hai
  const p3 = store.dispatch(api.endpoints.getItem.initiate('B'));  // B: alag args
  const [r1, r2, r3] = await Promise.all([p1, p2, p3]);            // teeno ke results
  console.log(serverHits, r1.data, r2.data, r3.data);              // kya print hoga?
})();
```

**A.** Output is `2 item-A item-A item-B`. Reasoning: RTK Query cache key args se banati hai (`getItem("A")` aur `getItem("B")` alag entries). Jab `p2` dispatch hota hai, to `A` ki entry pehle se pending hai, isliye RTK Query nayi network call nahi karta aur usi pending request ko share karta hai (deduplication). `B` ki entry alag hai, isliye uska ek call jata hai. Total server hits = 2 (A ka ek, B ka ek), aur `p1`/`p2` dono ko same data milta hai.

## [101. Zustand — Complete Guide](../04-state-management/101-zustand-complete-guide.md)

**Q1. Zustand mein Provider kyon nahi chahiye?**

**A.** Store ek module-level variable hai (`create` ka return), isliye koi bhi component import karke use kar sakta hai. Context ki zarurat nahi, aur store React tree ke bahar bhi accessible rehta hai.

**Q2. Selector kya hai aur kyon zaroori hai?**

**A.** Selector `(state) => value` function hai. Zustand sirf selected value compare karta hai (`Object.is`), isliye component sirf us value ke badalne par re-render hota hai.

**Q3. Object ya array select karne par kya problem hoti hai?**

**A.** `useStore((s) => ({ a: s.a, b: s.b }))` har render par naya object banata hai, to `Object.is` hamesha false, aur infinite re-render ka khatra hai. Zustand v5 mein `useShallow` (`zustand/react/shallow`) se wrap karo.

**Q4. `persist` middleware kaise kaam karta hai?**

**A.** Har `set` ke baad `partialize` se chuna hissa storage (localStorage) mein JSON ke roop mein save hota hai. Startup par `persist` saved data ko state mein merge karta hai. `version` aur `migrate` purane data ko naye shape mein badalte hain.

**Q5. Zustand ko Redux ke bajay kab chunein?**

**A.** Chhote se medium apps, ya jab boilerplate kam chahiye aur middleware/DevTools jaisa ecosystem zaroori ho tab. Bahut bade team-based apps mein Redux ke strict patterns kaam aate hain (topic 102 mein comparison hai).

**Q6. Tricky interview question**

```javascript
// ESM file (.mjs) — setState merge ka test
import { create } from 'zustand';                                   // store library
const useStore = create(() => ({ user: { name: 'Asha' }, theme: 'dark' })); // initial state
useStore.setState({ theme: 'light' });                              // (A) top-level merge
console.log(JSON.stringify(useStore.getState()));                   // (1)
useStore.setState({ user: { age: 20 } });                          // (B) user object replace
console.log(JSON.stringify(useStore.getState()));                   // (2)
useStore.setState({ theme: 'blue' }, true);                        // (C) replace = true
console.log(JSON.stringify(useStore.getState()));                   // (3)
console.log(typeof useStore.getState().user);                       // (4)
```

**A.** Output is:
```
{"user":{"name":"Asha"},"theme":"light"}
{"user":{"age":20},"theme":"light"}
{"theme":"blue"}
undefined
```
Reasoning: `setState` default mein top-level merge karta hai. (A) mein sirf `theme` badla, `user` waisa hi raha. (B) mein `user` ko naya object diya gaya, aur Zustand nested object ko deep merge nahi karta, isliye `name` gaya. (C) mein `replace = true` ne poora state hi badal diya, isliye `user` ab exist hi nahi karta, aur `typeof` `undefined` deta hai. Nested update ke liye spread use karo: `set((s) => ({ user: { ...s.user, age: 20 } }))`.

## [102. Zustand vs Redux](../04-state-management/102-zustand-vs-redux.md)

**Q1. Zustand aur Redux mein sabse bada fark kya hai?**

**A.** Structure aur ceremony. Redux mein actions, reducers aur store ke beech ek strict flow hai, aur DevTools/time-travel ka ecosystem bada hai. Zustand mein store aur actions ek jagah hote hain, aur code kam hota hai.

**Q2. Redux Toolkit ne Redux ke boilerplate ko kaise kam kiya?**

**A.** `createSlice` action creators aur reducer ek saath banata hai, Immer se mutation jaisa likha ja sakta hai, `configureStore` DevTools aur thunk middleware default mein deta hai.

**Q3. Kab Redux ki jagah Zustand chunoge?**

**A.** Chhoti ya medium app, kam team, kam boilerplate chahiye, ya ek hi store mein kuch global values chahiye. Jab strict patterns, audit trail, bade modules, aur RTK Query ki zarurat ho, tab Redux.

**Q4. Kya Zustand mein middleware hai?**

**A.** Haan: `persist`, `devtools`, `subscribeWithSelector`, `immer` jaise built-in middleware hain, aur custom middleware bhi likh sakte hain.

**Q5. Server data ke liye Redux aur Zustand mein kya use karein?**

**A.** Redux mein RTK Query (cache, dedupe, invalidation included). Zustand mein server data ke liye TanStack Query ya RTK Query ke saath pair karna aam hai; Zustand ko sirf client state ke liye rakhna achha pattern hai.

**Q6. Tricky interview question**

```javascript
// ESM file (.mjs) — Zustand listener kab chalta hai?
import { create } from 'zustand';                                 // store library
const useStore = create(() => ({ count: 0 }));                    // count 0 se shuru
let calls = 0;                                                    // listener ginne ke liye
useStore.subscribe(() => { calls++; });                           // har set par listener
useStore.setState({ count: 0 });                                  // (A) value same, object naya
useStore.setState((s) => s);                                      // (B) same object wapas
useStore.setState({});                                            // (C) khaali object
console.log(calls);                                               // kya print hoga?
```

**A.** Output is `2`. Reasoning: Zustand `setState` ke andar `Object.is(nextState, state)` check karta hai. (A) mein `{ count: 0 }` ek naya object hai, isliye `Object.is` false aata hai aur listener chalta hai, chahe value same ho. (B) mein function ne wahi `state` object wapas diya, to `Object.is` true hai, aur koi notify nahi hota. (C) mein `{}` bhi naya object hai, to notify hota hai. Lesson: Zustand value compare nahi karta, object identity dekhta hai; isliye subscribers ko value-level check khud karna pad sakta hai. Redux mein bhi reducer same state lauta de to subscribers ko notify hota hai, lekin `useSelector` value compare karke re-render rokta hai.

## [103. Jotai Basics](../04-state-management/103-jotai-basics.md)

**Q1. Jotai mein atom kya hai?**

**A.** Ek chhota state unit jo `atom(initialValue)` se banta hai. Value default store mein rehti hai, aur components ya dusre atoms use subscribe karte hain.

**Q2. Derived atom kaise kaam karta hai?**

**A.** `atom((get) => ...)` function diya jaata hai. `get(otherAtom)` se jo atom padha jaata hai, woh dependency ban jaata hai. Dependency badle to derived atom dobara compute hota hai.

**Q3. `useAtom`, `useAtomValue`, `useSetAtom` mein kya fark hai?**

**A.** `useAtom` value aur setter dono deta hai. `useAtomValue` sirf value (read-only), aur `useSetAtom` sirf setter. Sirf setter wale component ko value ke change par re-render ki zarurat nahi hoti.

**Q4. Provider kab chahiye?**

**A.** Default store ke bajay isolated state chahiye (jaise ek hi page par do alag instances, ya tests mein fresh state), tab `<Provider>` ya `createStore()` ka use hota hai.

**Q5. Write-only atom kya hai?**

**A.** `atom(null, (get, set, arg) => ...)` jisme sirf setter hota hai, value nahi. Yeh action ki tarah kaam karta hai: `useSetAtom(addToCartAtom)` se call hota hai aur business logic ek jagah rehti hai.

**Q6. Tricky interview question**

```javascript
// ESM file (.mjs) — derived atom kab dobara compute hota hai?
import { atom, createStore } from 'jotai';                         // core API
const nameAtom = atom('Asha');                                     // naam atom
const countAtom = atom(0);                                         // count atom (naam se alag)
let computeCount = 0;                                              // derived function kitni baar chala
const greetingAtom = atom((get) => {                               // derived: sirf nameAtom padhta hai
  computeCount += 1;                                               // compute count badhao
  return `Hi ${get(nameAtom)}`;                                    // greeting string
});
const store = createStore();                                       // store
store.get(greetingAtom);                                           // (1) pehli baar
store.get(greetingAtom);                                           // (2) dobara
store.set(countAtom, 1);                                           // (3) count badla, name nahi
store.get(greetingAtom);                                           // (4)
store.set(nameAtom, 'Ravi');                                       // (5) name badla
console.log(store.get(greetingAtom), computeCount);                // (6) kya print hoga?
```

**A.** Output is `Hi Ravi 2`. Reasoning: Jotai derived atom ki value cache karta hai, aur dependency (`nameAtom`) badle bina dobara compute nahi karta. (1) mein compute hua (count = 1). (2) mein cache se mila. (3) mein `countAtom` badla, jo `greetingAtom` ka dependency hi nahi hai, isliye compute nahi hua. (4) cache se mila. (5) mein `nameAtom` badla, to (6) mein `store.get` ne dobara compute kiya (count = 2) aur naya string diya. Lesson: derived atom sirf jo atoms `get` se padhta hai, unhi par depend karta hai.

## [104. Recoil Basics](../04-state-management/104-recoil-basics.md)

**Q1. Recoil mein atom aur selector mein kya fark hai?**

**A.** Atom ek writable state unit hai jo `default` se shuru hota hai. Selector derived read-only value hai jo `get` se atoms ya dusre selectors padhta hai, aur dependencies badlne par dobara compute hota hai.

**Q2. `useRecoilState`, `useRecoilValue`, `useSetRecoilState` kab use karein?**

**A.** `useRecoilState` value aur setter dono ke liye. `useRecoilValue` sirf read ke liye (selectors ke liye bhi). `useSetRecoilState` sirf write ke liye, jisse component value par subscribe nahi hota.

**Q3. `<RecoilRoot>` ka role kya hai?**

**A.** Yeh state store ki boundary hai. Saare atoms ki values is root ke andar rehti hain. Alag roots ki values alag hoti hain.

**Q4. Atom family aur selector family kyon hain?**

**A.** Jab ek hi type ki kai parameterized values chahiye (jaise har dish ki quantity, ya dishId se price), tab `atomFamily(...)` aur `selectorFamily(...)` ek template dete hain, aur param ke hisaab se alag atom/selector milta hai.

**Q5. Recoil ke status ke baare mein interview mein kya bolna chahiye?**

**A.** Recoil maintenance mode mein hai (README ke hisaab se), isliye nayi projects mein Jotai, Zustand ya Redux Toolkit ko prefer karna chahiye. Recoil ki concepts (atoms, selectors) samajhna purane codebases aur comparisons ke liye zaroori hai.

**Q6. Tricky interview question**

```jsx
// Self-contained JSX — do RecoilRoot ek saath render hote hain
import React from 'react';                                            // JSX
import { RecoilRoot, atom, useRecoilValue } from 'recoil';           // Recoil
import { renderToString } from 'react-dom/server';                    // server render

const baseState = atom({ key: 'base', default: 2 });                 // default 2

function Show() {                                                     // atom ki value dikhane wala
  const value = useRecoilValue(baseState);                            // value padho
  return <span>{value}</span>;                                        // span mein value
}

const html = renderToString(                                          // do roots, ek saath
  <>
    {/* root A: 5 set */}
    <RecoilRoot initializeState={({ set }) => set(baseState, 5)}>
      <Show />
    </RecoilRoot>
    {/* root B: default */}
    <RecoilRoot>
      <Show />
    </RecoilRoot>
  </>
);
console.log(html);                                                    // kya print hoga?
```

**A.** Output is `<span>5</span><span>2</span>`. Reasoning: har `<RecoilRoot>` apna alag state store banata hai. Same atom (`baseState`) dono roots mein hai, lekin root A ke `initializeState` ne uski value 5 kar di, aur root B ne koi initialization nahi ki, isliye usne default 2 hi dekha. Atom ki definition (key aur default) shared hai, par value har root ke andar alag rehti hai. Isi wajah se tests mein har test ko fresh `RecoilRoot` dena achha hota hai.

## [105. When to Use Which State Manager](../04-state-management/105-when-to-use-which-state-manager.md)

**Q1. Sabse pehle state manager chunne se pehle kya karna chahiye?**

**A.** State ka type classify karna: local UI, form, URL, server data, ya shared client state. Tool choice type par depend karta hai, library ke naam par nahi.

**Q2. Server data aur client state ko alag kyon rakhna chahiye?**

**A.** Server data bahar se aata hai, purana ho sakta hai, cache, refetch aur error handling chahiye. Client state app ke andar ka hai. RTK Query ya TanStack Query server data ke liye, aur Zustand/Jotai/Redux client state ke liye.

**Q3. URL mein state kab rakhna chahiye?**

**A.** Jo state share, bookmark ya back-button se wapas chahiye (filters, tabs, page number, search text), use URL search params mein rakho. Yeh link ko reproducible banata hai.

**Q4. Context kab use karein, aur kab nahi?**

**A.** Context theme, locale, current user jaisi kam badalne wali values ke liye achha hai. Bar-bar badalne wali state ke liye Context se har consumer re-render hota hai, isliye Zustand/Jotai ya selectors wali library behtar hai.

**Q5. Ek interview answer mein tradeoffs kaise bataoge?**

**A.** "Pehle state type, phir sabse chhota tool. Chhote app mein Zustand, bade team mein Redux Toolkit, server data mein RTK Query. Har choice ka tradeoff: boilerplate vs structure, bundle size vs tooling, aur learning curve vs control."

**Q6. Tricky interview question**

```javascript
// ESM file (.mjs) — derived value ko state mein rakhne ka bug
import { create } from 'zustand';                                 // store library
const useCart = create((set) => ({
  items: [],                                                      // cart items
  total: 0,                                                       // derived value state mein (galti)
  addItem: (item) => set((s) => ({ items: [...s.items, item] })), // total update karna bhool gaye
}));
useCart.getState().addItem({ price: 100 });                       // item 1
useCart.getState().addItem({ price: 200 });                       // item 2
const s = useCart.getState();                                     // latest state
const derived = s.items.reduce((sum, i) => sum + i.price, 0);     // items se asli total
console.log(`items: ${s.items.length} total: ${s.total} derived: ${derived}`); // kya print hoga?
```

**A.** Output is `items: 2 total: 0 derived: 300`. Reasoning: `total` ko state mein rakha gaya, lekin `addItem` sirf `items` update karta hai, `total` nahi. Dono state ek-doosre se alag ho gaye (state drift). `items` sahi hai, `total` stale hai. Fix: `total` store mein mat rakho; use selector se compute karo, jaise `useCart((s) => s.items.reduce((sum, i) => sum + i.price, 0))`, ya `total` ko `addItem` ke andar hi update karo. Derived values ko store karne ka rule: "single source of truth" rakho, aur baaki sab derive karo.

## [91. State Management — Why Needed](../04-state-management/91-state-management-why-needed.md)

**Q1. What is prop drilling?**

**A.** Passing data through several components that do not use it, just so a deep child can reach it. It makes refactors hard, and it is the main reason developers reach for Context or a store.

**Q2. What does "lifting state up" mean?**

**A.** Moving `useState` to the nearest common parent of the components that need the same data. The parent passes the value and update functions down as props.

**Q3. What is a "single source of truth"?**

**A.** One place where a piece of data is owned and updated. Other components read from it or call its update function, so they never hold separate copies.

**Q4. Why is storing derived data in state a bug risk?**

**A.** Derived data (like a count or total) can be recomputed from the source. If you store it separately, you must update both copies everywhere, and a missed update shows stale values.

**Q5. When does prop drilling become a problem worth solving with a store or Context?**

**A.** When many layers pass props they never use, when unrelated screens need the same data, or when a small change in a parent forces many files to change.

**Q6. Tricky interview question**

```jsx
import { useState } from 'react';
import { createRoot } from 'react-dom/client';
import { act } from 'react-dom/test-utils';

// Shows a count that was copied from a prop once
function Total({ items }) {
  const [total] = useState(items.length); // initial value only
  return <p>{total}</p>;
}

// Render with 2 items, then re-render the SAME component with 4 items
const container = document.createElement('div');
const root = createRoot(container);
act(() => root.render(<Total items={[1, 2]} />));
act(() => root.render(<Total items={[1, 2, 3, 4]} />));
console.log(container.textContent);
```

**A.** The output is `2`, not `4`. `useState(items.length)` reads the initial value only on the first mount. On the second render, React keeps the existing state (`2`) and ignores the new initial argument. The prop changed, but the copy did not. The fix is to derive the value directly: `const total = items.length;`, which prints `4`.

## [92. Local vs Global State](../04-state-management/92-local-vs-global-state.md)

**Q1. What is the difference between local and global state?**

**A.** Local state is owned by one component with `useState` or `useReducer`. Global state is owned higher up and read by many components through Context, a store, or the URL.

**Q2. Why is URL state a good choice for filters?**

**A.** The URL survives refresh, can be shared, and works with the back button. Users can bookmark a filtered view and get the same result back.

**Q3. Is all state that is used in two places global?**

**A.** Not necessarily. Two siblings can share state through their parent (lifting state up). Global is needed only when the readers are far apart or the state must outlive a component.

**Q4. Why do context consumers re-render even if they don't use the changed field?**

**A.** Context has no field-level subscriptions. When the value reference changes, every consumer re-renders. Split large contexts or keep the value stable with `useMemo`.

**Q5. Where should server data (API results) live?**

**A.** Ideally in a server-state library (TanStack Query, RTK Query) or in Server Components for Next.js. Copying API results into a general store makes caching and freshness your problem.

**Q6. Tricky interview question**

```jsx
import { createContext, useContext, useState, memo } from 'react';
import { createRoot } from 'react-dom/client';
import { act } from 'react-dom/test-utils';

const CountContext = createContext(null);
let headerRenders = 0;                        // counts renders of the consumer

// memo: Header skips re-render when its PARENT re-renders with the same props
const Header = memo(function Header() {
  useContext(CountContext);                   // subscribes to the context
  headerRenders++;
  return <h1>Title</h1>;
});

// Page re-renders on every root.render; the Provider value is a NEW object each time
function Page() {
  const [count] = useState(0);
  return (
    <CountContext.Provider value={{ count }}>  {/* new object on every Page render */}
      <Header />
    </CountContext.Provider>
  );
}

const container = document.createElement('div');
const root = createRoot(container);
act(() => root.render(<Page />));             // first render: Header runs once
act(() => root.render(<Page />));             // Page re-renders with a new value object
console.log(headerRenders);
```

**A.** The output is `2`. `memo` stops Header from re-rendering because its props did not change, but it does not block context updates. The Provider builds a new `{ count }` object on every render, React compares context values with `Object.is`, sees a new reference, and re-renders every consumer, including the memoized `Header`. Wrapping the value in `useMemo(() => ({ count }), [count])` keeps the reference stable, and the output becomes `1`.

## [93. Context API for State Management](../04-state-management/93-context-api-for-state-management.md)

**Q1. What problem does Context solve?**

**A.** It removes prop drilling. A value is provided once above a subtree and read by any component below it, without passing props through the middle layers.

**Q2. How does a consumer read a context value?**

**A.** Call `useContext(MyContext)` inside a function component or a custom hook. React returns the value of the nearest Provider above the component, or the default if there is none.

**Q3. Does Context replace Redux?**

**A.** For small amounts of rarely changing data, yes. For frequent updates, complex transitions and large shared state, Context re-renders every consumer on each change, so a store with selectors (topics 94–98) is better.

**Q4. How do you avoid unnecessary re-renders with Context?**

**A.** Split contexts by change frequency, memoize the Provider value with `useMemo`, and keep dispatch functions in their own context since they never change.

**Q5. Can a Provider be a Client Component in Next.js?**

**A.** Yes, and it usually must be. Context Providers use state and hooks, so they need `'use client'`. Wrap `children` in the Provider from a Server Component layout.

**Q6. Tricky interview question**

```jsx
import { createContext, useContext } from 'react';
import { renderToStaticMarkup } from 'react-dom/server';

const ThemeContext = createContext('light');   // default value

function ThemeLabel() {
  const theme = useContext(ThemeContext);      // nearest Provider or the default
  return <span>{theme}</span>;
}

const html = renderToStaticMarkup(
  <div>
    {/* case 1: nearest Provider wins */}
    <ThemeContext.Provider value="dark">
      <ThemeLabel />
    </ThemeContext.Provider>
    {/* case 2: no Provider above, so the default is used */}
    <ThemeLabel />
    {/* case 3: Provider exists with undefined, so no default */}
    <ThemeContext.Provider value={undefined}>
      <ThemeLabel />
    </ThemeContext.Provider>
  </div>
);
console.log(html);
```

**A.** The output is `<div><span>dark</span><span>light</span><span></span></div>`. Case 1 reads the nearest Provider, `dark`. Case 2 has no Provider above it, so `useContext` returns the default `light`. Case 3 is the trap: a Provider **exists** with `value={undefined}`, so `useContext` returns `undefined`, and React renders nothing inside the span. A Provider's value always overrides the default, even when it is `undefined`. That is exactly why the advanced example checks for `undefined` and throws a clear error.

## [94. Redux — Core Concepts](../04-state-management/94-redux-core-concepts.md)

**Q1. What are the three core principles of Redux?**

**A.** A single source of truth (one store), state is read-only (changed only by dispatching actions), and changes are made with pure reducers.

**Q2. What is an action?**

**A.** A plain JavaScript object with a `type` string, and optionally a `payload`. It describes what happened, not how state should change.

**Q3. What is a reducer?**

**A.** A pure function `(state, action) => newState`. It returns the same input for the same arguments and never mutates or performs side effects.

**Q4. What does `store.subscribe` do?**

**A.** It registers a listener that runs after every dispatch. It returns an unsubscribe function. React-Redux uses subscriptions internally to re-render components.

**Q5. Why must a Next.js Redux store not be a module-level singleton on the server?**

**A.** On the server one module instance serves many users, so a shared store would leak one user's data into another user's request. Create a new store per request, and per browser tab on the client.

**Q6. Tricky interview question**

```javascript
// Run: npm i redux && node file.js
import { createStore } from 'redux';

// A BAD reducer: it changes the old object and returns the same reference
function badReducer(state = { count: 0 }, action) {
  if (action.type === 'inc') {
    state.count += 1;     // mutation
    return state;         // same object as before
  }
  return state;
}

const store = createStore(badReducer);
const before = store.getState();          // reference before the action
store.dispatch({ type: 'inc' });
const after = store.getState();           // reference after the action

console.log(before === after, after.count);
```

**A.** The output is `true 1`. The state's `count` changed from 0 to 1, so `after.count` is `1`. However, `before` and `after` are the same object, so `before === after` is `true`. Any `useSelector` or `connect` in React-Redux compares references with `===`. It sees "no change" and skips the re-render, so the screen shows the old count even though the store is correct. This is why reducers must return new objects.

## [95. Redux — Actions + Reducers + Store](../04-state-management/95-redux-actions-and-reducers-and-store.md)

**Q1. What is the role of `combineReducers`?**

**A.** It takes an object of reducers, one per state key, and returns one root reducer. On each action it calls every slice reducer with its own slice and assembles the result into a new object.

**Q2. Why does a reducer return the same state for an unknown action?**

**A.** The reducer should only change its own slice. Returning the same reference tells Redux and React-Redux that nothing changed, which prevents extra re-renders.

**Q3. What is the purpose of an action creator?**

**A.** It builds the action object in one place, so the `type` and `payload` shape stays consistent. Components call the creator, not a hand-written object.

**Q4. What can you pass as the second argument to `createStore`?**

**A.** The preloaded (initial) state. It is useful for hydrating state from the server or from saved data.

**Q5. Can two slices respond to the same action?**

**A.** Yes. Each slice reducer checks the action type independently. One action can update the cart and the notification count together.

**Q6. Tricky interview question**

```javascript
// Run: npm i redux && node file.js
import { createStore } from 'redux';

function todos(state = [], action) {
  switch (action.type) {
    case 'todos/added':
      return [...state, action.payload];
    default:
      return state;
  }
}

const store = createStore(todos);

// Notice the typo: 'todos/ad' instead of 'todos/added'
store.dispatch({ type: 'todos/ad', payload: 'Buy milk' });

console.log(store.getState());
```

**A.** The output is `[]`. There is no error. Redux does not validate action types, so `'todos/ad'` goes to the reducer, matches no `case`, and falls into `default`, which returns the same empty array. The store is correct, but the requested change never happened. This silent failure is why action creators and typed constants are used in real projects: a mistake there becomes an immediate error instead of a missing todo.

## [96. Redux — dispatch + getState](../04-state-management/96-redux-dispatch-and-getstate.md)

**Q1. What does `dispatch` do?**

**A.** It sends an action into the store. The action passes through the middleware chain, then reaches the reducer, which returns the new state.

**Q2. What does `getState` return?**

**A.** The current state object. It is a snapshot at the moment of the call, so read it again after any `await`.

**Q3. What is a middleware in Redux?**

**A.** A function with the shape `store => next => action => ...`. It can read state, change or stop actions, call `next` to continue, and dispatch new actions.

**Q4. Why does a thunk receive `dispatch` and `getState`?**

**A.** So async logic can dispatch several actions over time and read the current state before deciding what to do, for example to skip a request that is already done.

**Q5. Can a reducer call `getState`?**

**A.** It can read the state it was given, but it should not call `store.getState()` or `dispatch`. Reducers must be pure and only compute the next state from their inputs.

**Q6. Tricky interview question**

```javascript
// Run: npm i redux && node file.js
import { createStore, applyMiddleware } from 'redux';

function reducer(state = 0, action) {
  return action.type === 'PING' ? state + 1 : state;
}

// Two middlewares that print when they are entered and left
const first = (store) => (next) => (action) => {
  console.log('first in');
  const result = next(action);
  console.log('first out');
  return result;
};

const second = (store) => (next) => (action) => {
  console.log('second in');
  const result = next(action);
  console.log('second out');
  return result;
};

const store = createStore(reducer, applyMiddleware(first, second));
store.dispatch({ type: 'PING' });
console.log(store.getState());
```

**A.** The output is:
```
first in
second in
second out
first out
1
```
`applyMiddleware(first, second)` builds a chain: `dispatch` calls `first`, which calls `next`, which is `second`, which calls the reducer. The "in" lines appear in forward order. When the reducer returns, control unwinds back up the chain, so `second out` prints before `first out`. The state is `1` because the reducer ran once and handled `PING`. The middleware order is the one you pass to `applyMiddleware`, which is why logging middleware usually comes first.

## [97. Redux Toolkit (RTK) — Complete Guide](../04-state-management/97-redux-toolkit-rtk-complete-guide.md)

**Q1. What does `createSlice` return?**

**A.** An object with `name`, `reducer` (the slice reducer, to pass to `configureStore`) and `actions` (action creators keyed by the reducer names).

**Q2. What does `configureStore` add that `createStore` does not?**

**A.** It adds thunk middleware, Redux DevTools support and development checks (immutability and serializability) by default. It also accepts a `reducer` object and combines the reducers for you.

**Q3. What are the three action types that `createAsyncThunk` dispatches?**

**A.** `pending` when the request starts, `fulfilled` with the return value on success, and `rejected` with an error when the payload creator throws or `rejectWithValue` is used.

**Q4. How does Immer make "mutating" code safe?**

**A.** Each reducer receives a draft proxy. Changes are recorded on the draft, and Immer produces a new immutable object with structural sharing for the unchanged parts.

**Q5. When should you use `extraReducers` instead of `reducers`?**

**A.** When the slice must respond to actions defined elsewhere, such as the actions generated by `createAsyncThunk` or actions from other slices. `reducers` is only for actions the slice creates itself.

**Q6. Tricky interview question**

```javascript
// Run: npm i @reduxjs/toolkit && node file.js
import { configureStore, createSlice } from '@reduxjs/toolkit';

const counter = createSlice({
  name: 'counter',
  initialState: { value: 0 },
  reducers: {
    increment(state) {
      state.value += 1;               // looks like a mutation
    },
  },
});

const store = configureStore({ reducer: { counter: counter.reducer } });

const before = store.getState().counter;        // snapshot before the action
store.dispatch(counter.actions.increment());
const after = store.getState().counter;         // snapshot after the action

console.log(before.value, after.value, before === after);
```

**A.** The output is `0 1 false`. The reducer writes `state.value += 1`, which looks like it mutates the store's object. Immer works on a draft, so the original `before` object is left alone and `before.value` stays `0`. Immer creates a new state object for the change, so `after` is a different reference and `before === after` is `false`. Unchanged parts of the tree are shared, which is why Immer is fast. If you wrote the same code in plain Redux, you would get `1 1 true`.

## [98. createSlice + configureStore](../04-state-management/98-createslice-and-configurestore.md)

**Q1. What does `createSlice` generate?**

**A.** A `reducer` function and an `actions` object with one action creator per reducer key. Action types are built as `name/reducerKey`.

**Q2. What is the purpose of the `prepare` callback?**

**A.** It lets the action creator build the payload (for example generate an id or trim input) before the reducer runs. The reducer then stays pure and receives a ready payload.

**Q3. What does `configureStore` add by default?**

**A.** The thunk middleware, Redux DevTools integration, and development checks for mutations and non-serializable values. It also combines the reducers object into one root reducer.

**Q4. What is a selector and why use one?**

**A.** A function that reads a value from the state, such as `state => state.list.entries`. It keeps state paths out of components, and derived selectors can compute values like counts on read.

**Q5. Why does `state = {...}` inside a reducer not update the store?**

**A.** The reducer receives a draft by parameter. Reassigning the parameter only changes the local variable. To update, mutate fields on the draft or return a new value.

**Q6. Tricky interview question**

```javascript
// Run: npm i @reduxjs/toolkit && node file.js
import { createSlice, configureStore } from '@reduxjs/toolkit';

const slice = createSlice({
  name: 'counter',
  initialState: { value: 0 },
  reducers: {
    broken(state) {
      state = { value: 99 };      // assignment to the parameter, not to state.value
    },
    working(state) {
      state.value = 99;           // mutate the draft's field
    },
  },
});

const store = configureStore({ reducer: { counter: slice.reducer } });

store.dispatch(slice.actions.broken());
console.log(store.getState().counter.value);

store.dispatch(slice.actions.working());
console.log(store.getState().counter.value);
```

**A.** The output is `0` then `99`. In `broken`, `state = { value: 99 }` only rebinds the local parameter `state` to a new object. Immer sees that nothing was mutated and nothing was returned, so the draft is unchanged and the store keeps `value: 0`. The reducer did not throw, so the bug is silent. In `working`, `state.value = 99` changes the draft's field, Immer creates the new state, and the store shows `99`. The rule: assign fields on the draft, or return a value, never reassign the parameter.

## [99. Redux Thunk — Async Actions](../04-state-management/99-redux-thunk-async-actions.md)

**Q1. Redux Thunk kya hai?**

**A.** Thunk ek function hai jo `dispatch` aur `getState` lete hue async kaam kar sakta hai. Redux middleware thunk ko detect karke call karta hai, aur reducer ko sirf plain action milta hai, isliye reducer pure rehta hai.

**Q2. Thunk aur saga mein kya fark hai?**

**A.** Thunk simple async flow ke liye hai: ek function, `await`, aur do-teen dispatches. Redux-Saga generator functions (`function*`) se complex flows (cancel, race, debounce, retry) handle karta hai. Aaj ke zyadatar apps ke liye `createAsyncThunk` ya RTK Query kaafi hote hain.

**Q3. createAsyncThunk kya automatically deta hai?**

**A.** Ek action creator jo `pending`, `fulfilled`, `rejected` action types khud banata hai. `AbortSignal` (cancel), `rejectWithValue` (custom error payload), aur `condition` (duplicate requests skip) jaise options bhi deta hai.

**Q4. Thunk ko `dispatch` karne par kya return hota hai?**

**A.** `createAsyncThunk` ke thunk ke liye `dispatch` ek promise-like object return karta hai, jo final action (fulfilled ya rejected) par resolve hota hai aur `.abort()` method deta hai. Plain thunk mein jo return hota hai, woh function ki return value hoti hai.

**Q5. Thunk ke andar `getState` kab use karna chahiye?**

**A.** Sirf decision ke liye: jaise `condition` mein check karna ki data pehle se hai ya request already chal rahi hai. Business logic ko component ke bajaye thunk mein rakho, par state ko directly mutate mat karo.

**Q6. Tricky interview question**

```javascript
import { configureStore, createSlice } from '@reduxjs/toolkit'; // store helpers

const slice = createSlice({                                      // slice banaya
  name: 'log',                                                   // prefix
  initialState: { steps: [] },                                   // steps ki list
  reducers: {
    add(state, action) { state.steps.push(action.payload); },    // step push karo
  },
});

const store = configureStore({ reducer: { log: slice.reducer } }); // store

const task = () => async (dispatch) => {                         // thunk
  dispatch(slice.actions.add('A'));                              // (1) sync
  await Promise.resolve();                                       // (2) microtask ka wait
  dispatch(slice.actions.add('C'));                              // (4) baad mein
};

store.dispatch(task());                                          // (0) thunk shuru
store.dispatch(slice.actions.add('B'));                          // (3) turant
console.log(JSON.stringify(store.getState().log.steps));         // kya print hoga?
setTimeout(() => console.log(JSON.stringify(store.getState().log.steps)), 0); // aur yahan?
```

**A.** Output is:
```
["A","B"]
["A","B","C"]
```
Reasoning: `store.dispatch(task())` thunk ko call karta hai, aur thunk ka pehla line (`add('A')`) turant synchronous chalta hai. `await Promise.resolve()` function ko pause karta hai aur control wapas bhejta hai, isliye `store.dispatch(add('B'))` ab bhi synchronous code mein chalta hai. Pehla `console.log` sirf `A` aur `B` dekhta hai. `'C'` tab aata hai jab microtask queue chalti hai, jo synchronous script khatam hone ke baad hoti hai. `B` ko `C` se pehle hona "code order" ke bawajood sach hai, kyunki `await` ne thunk ka dusra hissa piche dhakel diya.
