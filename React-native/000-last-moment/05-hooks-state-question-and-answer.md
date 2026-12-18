# Hooks State Q&A

## Important scenario Q&A

**Q. A listener fires twice after returning to a screen. How do you diagnose ownership?**

**A.** Check mount versus screen-focus lifecycle and whether cleanup removes the same subscription. Test repeated navigation with a listener counter.

## [79. All React Hooks Work in RN](../05-hooks-state/79-all-react-hooks-work-in-rn.md)

**Q. Tricky interview question**

**Q: Is `useEffect` in React Native the same as web? What happens when the user presses Home and the app goes to background?**

**A.** The hook API is identical, but the **environment** differs. Pressing Home does **not** unmount your components — the screen stays mounted, effects do **not** re-run, and cleanup does **not** run. You must listen to `AppState` to react to background/foreground. Also, screens in a Stack stay mounted when you navigate forward, so `useEffect(..., [])` does **not** re-run when you come back — use `useFocusEffect` (React Navigation) for "run every time the screen is focused".

**Q1. Do all React hooks work in React Native?**

**A.** Yes — it's the same React. Only DOM-specific libraries/APIs don't exist.

**Q2. Name RN-specific hooks.**

**A.** `useWindowDimensions`, `useColorScheme` (core), `useNavigation`, `useRoute`, `useFocusEffect`, `useIsFocused` (React Navigation), `useNetInfo`, `useSafeAreaInsets`.

**Q3. What are the rules of hooks?**

**A.** Call only at top level, only from function components or custom hooks, in the same order each render.

**Q4. `useEffect` vs `useLayoutEffect` in RN?**

**A.** `useEffect` runs after the commit asynchronously; `useLayoutEffect` runs synchronously after layout, before the user sees the frame — for measuring (`measure`) or avoiding flicker.

**Q5. Why `useFocusEffect` over `useEffect` for screens?**

**A.** Stack screens stay mounted; focus/blur events tell you when screen is visible.

## [80. useState in React Native](../05-hooks-state/80-usestate-in-react-native.md)

**Q. Tricky interview question**

**Q: What does this print and show?**
```jsx
const [count, setCount] = useState(0);
const onPress = () => {
  setCount(count + 1);
  setCount(count + 1);
  console.log(count);
};
```

**A.** It logs `0`, and the screen shows `1` (not 2). `count` is a **snapshot** for that render (`0`); both calls say "set to 0 + 1", and the console reads the old snapshot. Fix with functional updates: `setCount(c => c + 1)` twice -> `2`. In React 18, updates in handlers, timeouts and promises are all batched automatically.

**Q1. Is `setState` synchronous?**

**A.** No. It schedules a re-render; the new value appears in the next render.

**Q2. Why must state be immutable?**

**A.** React compares by reference (`Object.is`). Mutating keeps the same reference, so React may skip the re-render.

**Q3. What is lazy initial state?**

**A.** `useState(() => expensive())` — the function runs only once, on mount.

**Q4. `onChangeText` vs `onChange` in TextInput?**

**A.** `onChangeText` gives the string; `onChange` gives an event object (`e.nativeEvent.text`).

**Q5. When to use `useReducer` instead?**

**A.** When state has many related fields or transitions (cart, forms, state machines).

## [81. useEffect in React Native](../05-hooks-state/81-useeffect-in-react-native.md)

**Q. Tricky interview question**

**Q: In dev, your `useEffect(() => { console.log('mounted') }, [])` prints twice. A bug?**

**A.** No. In **development with `<React.StrictMode>`** (React 18+), React deliberately mounts, unmounts and re-mounts each component once to expose missing cleanups. It does not happen in production builds. If doubling breaks your logic (e.g. an analytics event or a subscription), your effect lacks proper cleanup/idempotency. Another classic: interval with `setCount(count+1)` and `[]` deps freezes at 1 due to a **stale closure** — fix with `setCount(c => c+1)`.

**Q1. What does the dependency array do?**

**A.** Tells React when to re-run: `[]` once, `[x]` when x changes, none every render.

**Q2. When does cleanup run?**

**A.** Before the effect re-runs, and when the component unmounts.

**Q3. `useEffect` vs `useFocusEffect`?**

**A.** `useEffect` follows mount/unmount; `useFocusEffect` follows screen focus/blur (React Navigation) — needed because stack screens stay mounted.

**Q4. How do you cancel a fetch in an effect?**

**A.** `AbortController` + `controller.abort()` in cleanup, or an `ignore` flag.

**Q5. Why avoid fetching in effects at all?**

**A.** Hand-written effects miss caching, retries, dedup, race conditions — libraries like React Query handle them.

## [82. useRef in React Native](../05-hooks-state/82-useref-in-react-native.md)

**Q. Tricky interview question**

**Q: What is the difference between `useRef` and `useState` for a counter? When does each re-render?**

**A.** `useState` setter schedules a re-render and new value is visible in the next render. `useRef` mutation is silent: `ref.current++` changes the box immediately (synchronously readable) but React doesn't know, so no re-render. Use state for what the UI displays; ref for instance-like data (timer id, previous value, "isMounted", scroll offset). A neat trick: `usePrevious` works because the effect updating the ref runs **after** render, so during render you still read the old value.

**Q1. What is `useRef` used for in RN?**

**A.** Imperative handles to native components and mutable values that persist without re-rendering.

**Q2. Callback ref vs object ref?**

**A.** Object ref (`useRef`) is read via `.current`; callback ref `(el)=>{}` runs on attach/detach, handy for lists of refs.

**Q3. How to scroll a FlatList programmatically?**

**A.** `listRef.current?.scrollToIndex({ index })`, `scrollToEnd`, `scrollToOffset` (provide `getItemLayout` or handle `onScrollToIndexFailed`).

**Q4. Why is `useRef` value stable across renders?**

**A.** React stores the same object in the hook slot of the component's fiber.

**Q5. What is `useImperativeHandle`?**

**A.** Customises what a parent gets from a child's ref (expose only `focus`, `reset` methods).

## [83. useContext in React Native](../05-hooks-state/83-usecontext-in-react-native.md)

**Q. Tricky interview question**

**Q: A context value is `{ user, cart }`. A component reads only `user`. When `cart` changes, does it re-render?**

**A.** **Yes.** `useContext` has no selector: any change in the Provider's value (by reference) re-renders **every** consumer, even if the slice it reads did not change. `React.memo` on the consumer does **not** help against context changes. Solutions: split into separate contexts (UserContext, CartContext), separate state/actions contexts, or use a library with selectors (Zustand, Redux `useSelector`, `use-context-selector`).

**Q1. What problem does Context solve?**

**A.** Prop drilling — sharing data with deep descendants without passing props manually.

**Q2. Context vs Redux?**

**A.** Context is a transport mechanism (no selectors, no middleware, no devtools). Redux/Zustand are state managers with selectors and tooling; they scale better for frequently-changing global state.

**Q3. Does context re-render consumers on every parent render?**

**A.** Only when the Provider's `value` reference changes. Memoise the value.

**Q4. Can context be used across Navigator screens?**

**A.** Yes if Providers wrap `NavigationContainer` (or the navigator); every screen is inside that tree.

**Q5. Default value — when used?**

**A.** Only when no Provider is above the consumer.

## [84. Custom Hooks in React Native](../05-hooks-state/84-custom-hooks-in-react-native.md)

**Q. Tricky interview question**

**Q: Two components both call `useCounter()`. One increments. Does the other change?**

**A.** **No.** A custom hook is just a function; calling it twice runs `useState` twice, creating two independent states, one per component instance. Hooks share **logic**, not **state**. To share state, lift it up (props), use Context, or a store (Redux/Zustand). Follow-up: "Can a custom hook return JSX?" — technically yes, but it then behaves like a component; prefer returning data/functions.

**Q1. What is a custom hook?**

**A.** A function starting with `use` that composes built-in hooks to reuse stateful logic.

**Q2. Custom hook vs HOC vs render props?**

**A.** Hooks reuse logic without wrapper components/nesting; simpler and composable.

**Q3. How do you test a custom hook?**

**A.** `renderHook` from `@testing-library/react-native` (v12+ includes it) and `act` for updates.

**Q4. Why shouldn't you call hooks conditionally?**

**A.** React tracks hooks by call order; changing order corrupts state mapping.

**Q5. Give examples of RN-specific custom hooks.**

**A.** `useKeyboard`, `useAppState`, `useNetwork`, `useBackHandler`, `useOrientation`, `useDebounce`, `useFetch`.

## [85. Zustand State Management](../05-hooks-state/85-zustand.md)

**Q. Tricky interview question**

**Q: A Zustand action needs to read current state AND set new state. What's the difference between using `set()` with a function vs using `get()` then `set()`?**

**A.** Both work, but subtle difference: (1) `set((state) => ({ newVal: state.currentVal + 1 }))` — the function receives the **latest** state at the time React's reconciler applies the update. Safe even if multiple updates are batched. (2) `const current = get(); set({ newVal: current.currentVal + 1 })` — `get()` reads state at the time the action runs. If multiple actions fire in rapid succession and React batches them, both updates would read the same `current.currentVal` → last-write wins instead of cumulative. In practice: always use the function form `set((state) => ...)` when your new value depends on old state. Use `get()` when you need to read state to make a decision (not compute new state), like checking `if (get().isLoading) return`.

**Q1. What is Zustand and how is it different from Redux?**

**A.** Zustand is a minimal state management library. Redux: action types, action creators, reducers, dispatch, connect/useSelector — lots of files per feature, steep learning curve. Zustand: one `create()` call defines state + actions together, a single hook for each store, no Provider needed. For most React Native apps, Zustand is sufficient and much simpler. Redux Toolkit reduces Redux boilerplate significantly; choose it for large teams, complex state, or when Redux DevTools debugging matters.

**Q2. Does Zustand need a Provider?**

**A.** No. Zustand stores are module-level singletons — not tied to React's component tree. The `create()` call creates a hook that subscribes to the store directly, without needing a `<Provider>` wrapper. This is a key difference from Context API (needs Provider) and Redux (needs `<Provider store={store}>`). Benefit: you can use the store anywhere — components, utility functions, API interceptors — without wrapping the app.

**Q3. How do you prevent unnecessary re-renders in Zustand?**

**A.** Use **selector functions**: `const items = useCartStore(state => state.items)` instead of `const { items } = useCartStore()`. The selector version only re-renders when `state.items` changes; the destructured version re-renders on ANY store change. For complex derived values, combine with `useMemo`. For comparing objects/arrays, pass a custom equality function: `useCartStore(state => state.items, shallow)` — `shallow` from Zustand compares array/object contents, not reference.

**Q4. How do you access Zustand state outside a React component?**

**A.** `useCartStore.getState()` returns the current state snapshot. `useCartStore.setState()` updates state. Example in Axios interceptor: `const token = useAuthStore.getState().auth.token`. To subscribe outside React: `const unsubscribe = useCartStore.subscribe(state => console.log(state.items))`. Call `unsubscribe()` to stop. This is impossible with Context API (requires component), making Zustand more versatile for non-React code.

**Q5. What is Zustand middleware and name 3 common ones?**

**A.** Middleware wraps the `create()` call to add behavior. (1) **`persist`**: saves/restores state to AsyncStorage, MMKV, or any storage. `persist(stateCreator, { name: 'key', storage: mmkvStorage })`. (2) **`immer`**: enables mutable-style state updates — `state.items.push(item)` instead of `[...state.items, item]`. (3) **`devtools`**: connects to Redux DevTools browser extension for time-travel debugging. (4) **`subscribeWithSelector`**: adds `subscribe(selector, listener)` for granular change listening outside React.

## [86. Redux Toolkit in React Native](../05-hooks-state/86-redux-toolkit-in-react-native.md)

**Q. Tricky interview question**

**Q: In `createSlice` you write `state.items.push(x)` — isn't that mutating state? Why is it allowed?**

**A.** Inside RTK reducers, `state` is an **Immer draft proxy**, not the real state. Immer records your "mutations" and produces a **new immutable object** with structural sharing. So you either mutate the draft **or** return a new value — **never both** in the same reducer (Immer throws). Outside reducers (components, thunks) state is plain frozen data in dev, so mutation there throws/behaves wrongly. Also, `useSelector` uses reference equality, so returning new objects from a selector causes unnecessary re-renders.

**Q1. Redux vs Redux Toolkit?**

**A.** RTK is the official toolset on top of Redux: less boilerplate, Immer, thunks, DevTools by default, good defaults.

**Q2. What is a slice?**

**A.** A piece of state with its reducers and generated actions (`createSlice`).

**Q3. `createAsyncThunk` lifecycle?**

**A.** Dispatches `pending`, then `fulfilled` (payload) or `rejected` (error); handled in `extraReducers`.

**Q4. RTK Query vs React Query?**

**A.** RTK Query is built into RTK, integrates with the store (cache in Redux, generated hooks). React Query is standalone and store-agnostic. Both handle caching, refetching, invalidation.

**Q5. When Redux over Context/Zustand?**

**A.** Large teams, complex cross-feature state, middleware, time-travel debugging, strict patterns. Zustand is lighter for small/medium apps.

## [87. MMKV Storage (Fast Storage)](../05-hooks-state/87-mmkv-storage-fast-storage.md)

**Q. Tricky interview question**

**Q: MMKV is synchronous. Doesn't synchronous storage block the UI thread? Why is it still recommended?**

**A.** The calls run on the JS thread through **JSI** and read/write a **memory-mapped file** — the OS maps the file into memory, so a read is basically a memory access and a write goes to RAM first, with the OS flushing to disk later. Each call takes microseconds, so it doesn't noticeably block. AsyncStorage must cross to a native thread and serialise results (an async hop), which is slower for many small reads. Caveat: don't store huge blobs (MBs) in a key — large values still cost time — and sync means a very large `getAllKeys` + parse loop *can* block the JS thread.

**Q1. MMKV vs AsyncStorage?**

**A.** MMKV: sync, much faster, encryption, hooks, but a native module (needs dev build). AsyncStorage: async, simpler, works in Expo Go, slower and size-limited.

**Q2. Is MMKV secure for tokens?**

**A.** It supports AES encryption, but the key must come from secure storage. For highly sensitive tokens prefer Keychain/Keystore (`expo-secure-store`, `react-native-keychain`).

**Q3. How do you store objects/arrays?**

**A.** `JSON.stringify` / `JSON.parse` (or store as ArrayBuffer).

**Q4. How to use MMKV with Redux/Zustand?**

**A.** Write a storage adapter (`getItem/setItem/removeItem`) and pass to redux-persist / Zustand `persist` (see Advanced example).

**Q5. How do you migrate from AsyncStorage?**

**A.** At startup copy all key/values to MMKV once, set a `migrated` flag, then delete old keys.

## [88. AsyncStorage](../05-hooks-state/88-asyncstorage.md)

**Q. Tricky interview question**

```jsx
await AsyncStorage.setItem('count', 5);
const v = await AsyncStorage.getItem('count');
console.log(typeof v, v + 1);
```
What is printed?

**A.** Values must be strings. In current versions passing a number can throw a type/warning error (older ones silently converted). If it saved "5", `typeof v` is `"string"` and `v + 1` is `"51"` (string concatenation), not 6. Correct way: `setItem('count', String(5))` and `Number(v) + 1`.

हिंदी: Value हमेशा string होती है, इसलिए पढ़ने के बाद `"5" + 1 = "51"` आता है। `Number()` से बदलकर जोड़ें।

**Q1. Is AsyncStorage synchronous?**

**A.** No, it is asynchronous (Promise-based) and does not block the JS thread. MMKV is the synchronous alternative.

**Q2. Is AsyncStorage secure for tokens?**

**A.** No. It is unencrypted plain storage. Use `expo-secure-store` or `react-native-keychain`.

**Q3. How do you store an object or array?**

**A.** `JSON.stringify` before `setItem`, `JSON.parse` after `getItem`; wrap in try/catch.

**Q4. What does `getItem` return when the key does not exist?**

**A.** `null` (no error thrown).

**Q5. What is the difference between `mergeItem` and `setItem`?**

**A.** `setItem` replaces the whole value; `mergeItem` deep-merges a JSON object into the existing stored JSON.

Q6 (bonus): Why do apps hydrate state from AsyncStorage?
A6: To restore user preferences and cached data on launch (e.g. Zustand `persist` middleware uses AsyncStorage as its storage).

## [89. AsyncStorage vs MMKV](../05-hooks-state/89-asyncstorage-vs-mmkv.md)

**Q. Tricky interview question**

**Q: User clears app data on Android. What happens to AsyncStorage and MMKV stored data?**

**A.** Both get wiped — AsyncStorage (SQLite) and MMKV files are in the app's data directory (`/data/data/<package>/`). "Clear App Data" on Android removes everything. Same for iOS: deleting the app removes all local storage. This is the expected behavior — these are app-specific storage mechanisms. For critical user data that must survive: (1) Sync to your server (auth tokens can be re-fetched after re-login). (2) Use Keychain (iOS) / KeyStore (Android) via `expo-secure-store` or `react-native-keychain` — these use the OS's secure enclave and survive app reinstall on iOS (but not "Clear Data" on Android). Never store truly critical data only in device storage.

**Q1. Why use MMKV instead of AsyncStorage?**

**A.** Speed and simplicity. MMKV: synchronous reads (no await blocking call chains), 10-30x faster (mmap vs SQLite), typed (`setNumber`, `setBoolean`), optional encryption. AsyncStorage: async everywhere, string-only (manual JSON.stringify/parse), slower. For production apps where auth tokens are read on every API call, synchronous MMKV is significantly cleaner code.

**Q2. Can you use MMKV in Expo Go?**

**A.** No. MMKV has native code that requires a custom native build. Expo Go only supports Expo's fixed native shell. For MMKV with Expo: run `npx expo prebuild` to generate `android/ios` folders, then `eas build --profile development` to create a custom development client. Once you have the custom client, MMKV works normally.

**Q3. How do you encrypt sensitive data with MMKV?**

**A.** Pass `encryptionKey` to the MMKV constructor: `new MMKV({ id: 'secure', encryptionKey: 'myKey' })`. MMKV uses AES-128 encryption. The encryption key itself should come from a secure source — generate it on first launch and store it in the device's Keychain (iOS) / Keystore (Android) via `expo-secure-store`. This ensures the MMKV data is encrypted and the encryption key is protected by the OS secure enclave.

**Q4. What is the maximum recommended data size for MMKV?**

**A.** No hard limit, but practical guideline: MMKV is best for small, frequently-accessed data (< 1-2 MB total). Large data causes the entire mmap file to be large — the whole file is memory-mapped. For datasets > 1MB (caching API responses, product catalogs, order history): use `expo-sqlite` (SQL queries, indexed, paginatable) or WatermelonDB (reactive, offline-first). Think of MMKV as "fast session storage" and SQLite as "app database."

**Q5. How does Zustand + MMKV persistence work?**

**A.** Zustand's `persist` middleware can use any storage that implements `getItem`, `setItem`, `removeItem`. Create a `StateStorage` adapter that wraps MMKV's get/set/delete methods. Pass it as `storage: createJSONStorage(() => mmkvAdapter)` to `persist`. Zustand will serialize state to JSON and store it in MMKV on every state change. On app restart, Zustand reads from MMKV and rehydrates the store. Cart contents, user preferences, and filter settings are common candidates.

## [90. React Query in React Native](../05-hooks-state/90-react-query-in-react-native.md)

**Q. Tricky interview question**

```jsx
const { data } = useQuery({ queryKey: ['user', id], queryFn: () => getUser(id), staleTime: Infinity });
// id 1 se 2 hua, phir wapas 1. Kitni network calls?
```

**A.** 2** (ek id=1 ke liye, ek id=2 ke liye). Key alag = alag cache entry. Wapas 1 par `staleTime: Infinity` ki wajah se cache fresh hai, to **koi nayi call nahi** (jab tak gcTime me entry zinda hai). Agar staleTime 0 hota to cached data dikhata aur background refetch hota.

**Q1. Server state vs client state?**

**A.** Server state = remote, async, doosron se change ho sakta hai (orders, products) → React Query. Client state = UI-only (theme, modal open) → useState/Zustand.

**Q2. `staleTime` vs `gcTime`?**

**A.** staleTime = data kitni der "fresh" maana jaye (us dauran refetch nahi). gcTime = unused (no observer) data kitni der memory me rahe (default 5 min). v4 me gcTime = `cacheTime`.

**Q3. RN me window focus nahi hota, refetch-on-focus kaise?**

**A.** `AppState` listener me `focusManager.setFocused(status === 'active')`. Screen-focus ke liye `useFocusEffect` + `refetch`, ya `subscribed` option.

**Q4. Optimistic update kaise?**

**A.** `onMutate` me `cancelQueries`, snapshot lo, `setQueryData` se UI badlo; `onError` me rollback; `onSettled` me `invalidateQueries`.

**Q5. Offline app kaise banayein?**

**A.** `PersistQueryClientProvider` + `createAsyncStoragePersister` (`@tanstack/query-async-storage-persister`, `@tanstack/react-query-persist-client`), `onlineManager` with NetInfo, aur `networkMode` set karo.

## [MobX and state management](../05-hooks-state/mobx-and-state-selection.md)

**Q. What is the difference between observable, computed and action?**

**A.** Observable is tracked state. Computed derives values from state and can cache while observed. Actions mutate state with batched observable updates.

**Q. Why use runInAction after await?**

**A.** The async continuation occurs outside the original synchronous action. Wrap post-await observable mutations so MobX observes them as actions.

**Q. How do you avoid a stale response after switching users?**

**A.** Scope the store and network work to the session, abort or ignore the old request and destroy its data on logout. Test a response arriving after a second user signs in.

**Q. Why does a component fail to react to a change?**

**A.** Confirm the value is observable, read during an observer render and updated through an action. Check for copied plain objects or a stale store instance.

**Q. Would you migrate a Redux project to MobX?**

**A.** Assess maintenance pain, team knowledge, testing and time to migrate. Preserve API caching and persisted-state behavior. Incrementally migrate a small feature if evidence justifies the change.
