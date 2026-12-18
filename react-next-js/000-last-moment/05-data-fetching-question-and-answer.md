# Data fetching Q&A

## Important scenario Q&A

**Q. An optimistic edit is overwritten by background refetch. What is your reconciliation rule?**

**A.** Track pending operation IDs and server revisions, reconcile after acknowledgment and reject older updates. Test slow mutations and failed writes.

## [106. Data Fetching in React — Complete Guide](../05-data-fetching/106-data-fetching-react.md)

**Q1. What is the standard pattern for data fetching in React?**

**A.** `useEffect` + fetch + three state pieces: `const [data, setData] = useState(null)`, `const [loading, setLoading] = useState(true)`, `const [error, setError] = useState(null)`. In useEffect: set loading, fetch, on success set data+loading=false, on error set error+loading=false. Always add AbortController for cleanup. Return cleanup function in useEffect.

**Q2. What is a race condition in data fetching and how do you prevent it?**

**A.** A race condition occurs when multiple fetches are in-flight simultaneously and responses arrive out of order. Example: user clicks product A (fetch starts), then product B (fetch starts) — if A's response arrives after B's, stale data shows. Prevention: `AbortController` — on each dependency change, abort the previous request so only the latest completes. Alternative: `ignore` flag — `let ignore = false; fetch().then(d => { if (!ignore) setState(d); }); return () => { ignore = true; }`.

**Q3. What are the benefits of React Query / SWR over manual useEffect fetching?**

**A.** React Query and SWR provide: automatic caching (same URL → same data, no duplicate requests), background refetching (stale-while-revalidate), loading/error states built-in, request deduplication (multiple components requesting same URL = one fetch), retry on error, pagination/infinite scroll helpers, devtools. Manual `useEffect` requires reimplementing all these. Use libraries for production data fetching.

**Q4. What is the difference between `cache: 'force-cache'` and `cache: 'no-store'` in Next.js fetch?**

**A.** `force-cache` (default in Next.js): response is cached indefinitely — fetched once at build time or first request, served from cache thereafter. Good for static data (product catalog, blog posts). `no-store`: no caching — fresh fetch every request. Good for user-specific or frequently changing data. `next: { revalidate: 60 }` is ISR — serve cache but revalidate in background every 60s.

**Q5. What is Suspense and how does it change data fetching?**

**A.** React Suspense lets components "wait" for async data before rendering, showing a fallback in the meantime. Instead of managing loading state manually, you throw a Promise (or use a Suspense-compatible library like React Query). `<Suspense fallback={<Spinner />}><LazyComponent /></Suspense>` — if LazyComponent isn't ready, React shows Spinner. Next.js Server Components with `async/await` integrate with Suspense automatically — `<Suspense>` can wrap async server components for streaming.

**Q6. Tricky interview question**

```jsx
function UserList() {
  const [users, setUsers] = useState([]);

  useEffect(() => {
    fetch('/api/users')
      .then(r => r.json())
      .then(data => setUsers(data));
  }, []); // empty deps

  useEffect(() => {
    console.log('Users updated:', users.length);
  }, [users]);

  return <ul>{users.map(u => <li key={u.id}>{u.name}</li>)}</ul>;
}
// How many times does "Users updated:" log?
```

**A.** Twice — once on mount (users = [], length 0) and once when fetch completes (users = [...], length N). The second `useEffect` runs whenever `users` changes. Initial render: `users = []` → logs "Users updated: 0". After fetch: `users = [...]` → logs "Users updated: N".

## [107. useEffect + fetch — Basic](../05-data-fetching/107-useeffect-fetch-basic.md)

**Q1. Why do we fetch inside `useEffect` and not in the render body?**

**A.** Render must be pure and can run many times. A fetch in render would repeat on every render, and `setState` would cause an infinite loop. `useEffect` runs after commit, which is the correct place for side effects.

**Q2. Why can't the effect callback be `async`?**

**A.** An `async` function returns a Promise, but React expects the callback to return nothing or a cleanup function. Define an async function inside the effect and call it.

**Q3. What does the dependency array do?**

**A.** React compares it with the previous values after each render and re-runs the effect only if something changed. `[]` means run once after mount, and `[id]` means run again whenever `id` changes.

**Q4. What is a race condition in fetching and how do you fix it?**

**A.** Responses can come back in a different order than requests. An older, slower response can overwrite newer data. Fix by aborting the previous request with `AbortController` or ignoring stale results with a flag set in the cleanup.

**Q5. What are the weaknesses of `useEffect + fetch` and what replaces it?**

**A.** No caching, no de-duplication, no retry, no background refresh, and manual loading/error state, plus a client-side waterfall. Use TanStack Query/SWR on the client, or Server Components for initial data in Next.js.

**Q6. Tricky interview question**

```jsx
import { StrictMode, useState, useEffect } from 'react';
import { createRoot } from 'react-dom/client';

function App() {
  const [n, setN] = useState(0);
  useEffect(() => {
    console.log('fetch start');
    fetch('/api/count').then(r => r.json()).then(d => setN(d.n));
  }, []);
  return <p>{n}</p>;
}

createRoot(document.getElementById('root')).render(<StrictMode><App /></StrictMode>);
```

**A.** In **development**, `fetch start` is logged **twice** and two requests are sent. React 18+ StrictMode intentionally mounts, unmounts and mounts again to check that your effect has proper cleanup. In production there is only one call. This effect has no cleanup, so both responses call `setN` (harmless here, but wasteful and a bug source for non-idempotent requests like POST). Fix: add an `AbortController` or `ignore` cleanup so the first request is cancelled/ignored, or use a library (TanStack Query) that de-duplicates requests.

## [108. Axios in React](../05-data-fetching/108-axios-in-react.md)

**Q1. Axios vs fetch, what are the main differences?**

**A.** Axios parses JSON automatically (`res.data`), rejects on non-2xx, supports interceptors, timeouts, progress events and instances, and works in Node and browsers. `fetch` is built in (no bundle cost), needs manual `res.ok` and `res.json()`, and in Next.js integrates with the server cache.

**Q2. What are interceptors and where do you use them?**

**A.** Functions that run before every request or after every response. Use request interceptors to attach tokens, and response interceptors to handle 401 (refresh or logout), log errors, or normalize error messages.

**Q3. How do you cancel an Axios request?**

**A.** Pass an `AbortController` signal: `axios.get(url, { signal: controller.signal })` and call `controller.abort()` in the effect cleanup. Check `axios.isCancel(err)` to ignore it. The old `CancelToken` API is deprecated.

**Q4. How do you handle token refresh without an infinite loop?**

**A.** In the response interceptor catch 401, mark the request with a flag (`_retried`), run a single shared refresh promise, then retry the original request once. If refresh fails, log the user out.

**Q5. Where should the Axios code live in a React app?**

**A.** Create the instance in one module, write thin API functions per feature (`getOrders`, `createOrder`), and call those from hooks or TanStack Query's `queryFn`. Components should not know about URLs or headers.

**Q6. Tricky interview question**

```jsx
import axios from 'axios';

async function run() {
  try {
    const res = await axios.get('/api/missing');   // server responds 404 with JSON { "message": "Not found" }
    console.log('A', res.status);
  } catch (e) {
    console.log('B', e.response.status, e.response.data.message);
  }

  const res2 = await fetch('/api/missing');        // same URL with fetch
  console.log('C', res2.status, res2.ok);
}
run();
```

**A.** It prints `B 404 Not found` and then `C 404 false`. Axios rejects the promise for any status outside 2xx (default `validateStatus`), so the `catch` runs and `A` is never printed. `fetch` resolves normally for 404 and only rejects on network failure, so you must check `res.ok` yourself. This difference is a classic interview point.

## [109. Loading + Error States](../05-data-fetching/109-loading-error-states.md)

**Q1. What states should a data-driven UI handle?**

**A.** Loading (first load), error (with retry), empty (no data), success, and refetching (old data visible while updating). Some also add idle (not started yet) and offline.

**Q2. Why use one `status` instead of `isLoading` and `isError` booleans?**

**A.** Separate booleans allow impossible combinations (both true) and need to be updated together. One status (or a reducer or a discriminated union) makes only valid states possible.

**Q3. Where do Error Boundaries help and where not?**

**A.** They catch errors during rendering, lifecycle methods and constructors of the tree below them. They do not catch errors in event handlers, async code (fetch, setTimeout) or the boundary itself. For those, use try/catch and state.

**Q4. Skeleton vs spinner?**

**A.** Skeletons mimic the final layout, so the page feels faster and avoids layout shift. Spinners suit short actions (button submit). Use skeletons for page or list loading.

**Q5. How does Next.js App Router handle loading and error?**

**A.** `loading.js` wraps the page in a Suspense boundary and streams the fallback immediately. `error.js` is a Client Component Error Boundary with a `reset` function. `not-found.js` handles `notFound()`. Each applies to its route segment.

**Q6. Tricky interview question**

```jsx
import { useState, useEffect } from 'react';

function App() {
  const [loading, setLoading] = useState(true);
  const [data, setData] = useState(null);

  useEffect(() => {
    fetch('/api/404-page')
      .then(r => r.json())
      .then(d => { setData(d); setLoading(false); });
  }, []);

  if (loading) return <p>Loading...</p>;
  return <p>{data.title}</p>;
}
```

**A.** Assume the server returns a 500 with an HTML body (or the network drops). Then `r.json()` throws (or `fetch` rejects) and nothing handles the rejection, so `setLoading(false)` never runs. The user sees "Loading..." forever, and the browser console shows an unhandled promise rejection. Even a 404 with a JSON body would be treated as success because `fetch` does not reject on HTTP errors, and `data.title` could be `undefined`. Fix: check `res.ok`, add `.catch` or `try/catch`, and set `loading` to `false` in `finally`.

## [110. React Query (TanStack Query)](../05-data-fetching/110-react-query-tanstack-query.md)

**Q1. What is server state, and how is it different from client state?**

**A.** Server state is data owned by a remote server: it is async, shared, can change without you knowing and becomes stale. Client state (modal open, form text) is owned by the browser and synchronous. TanStack Query is built for server state, while `useState`, Zustand or Redux fit client state.

**Q2. Explain `staleTime` vs `gcTime`.**

**A.** `staleTime` (default 0) is how long data is considered fresh: during it, no refetch is triggered. `gcTime` (default 5 min, called `cacheTime` in v4) is how long an unused (no observers) cache entry is kept before garbage collection. Stale data can still be shown instantly while refetching.

**Q3. What is a `queryKey` and why does it matter?**

**A.** An array that uniquely identifies the data in the cache. Changing a value in the key triggers a new fetch (and a separate cache entry). Include every variable used by the `queryFn`, and keep a consistent hierarchy (`['todos', 'list', filters]`) so you can invalidate groups.

**Q4. What changed in v5?**

**A.** Single-object signatures (`useQuery({...})` only), `isLoading` became `isPending` for "no data yet" (`isLoading` is now `isFetching && isPending`), `cacheTime` became `gcTime`, `keepPreviousData` was replaced by `placeholderData: keepPreviousData`, and `onSuccess/onError/onSettled` callbacks were removed from `useQuery`. It requires React 18+.

**Q5. Why use TanStack Query instead of Redux for API data?**

**A.** It gives caching, de-duplication, retries, background refetch, pagination and mutations out of the box, with no reducers or actions. Redux would need all of it handwritten, although RTK Query offers a similar approach for Redux users.

**Q6. Tricky interview question**

```jsx
import { useQuery } from '@tanstack/react-query';

function A() {
  const { data } = useQuery({ queryKey: ['x'], queryFn: () => { console.log('fetch'); return 1; } });
  return <p>{data}</p>;
}

function App() {
  return <><A /><A /><A /></>;
}
```

**A.** `fetch` is logged **once**, not three times. All three components use the same `queryKey`, so TanStack Query de-duplicates them into a single in-flight request and shares one cache entry. (In dev with StrictMode, the mount/unmount/mount check does not trigger extra fetches because the cache entry is reused.) All three components show `1` together. This is why queries are "global cache entries keyed by queryKey", not per-component state.

## [111. useQuery Hook](../05-data-fetching/111-usequery-hook.md)

**Q1. What are `queryKey` and `queryFn`?**

**A.** `queryKey` is an array that uniquely identifies the data in the cache, and it also acts as the dependency array (key change = new fetch). `queryFn` is a function returning a Promise with the data. It receives a context with `queryKey` and `signal`.

**Q2. Difference between `isPending`, `isLoading` and `isFetching`?**

**A.** `isPending`: no data yet. `isFetching`: any request in flight (including background refetch). `isLoading`: `isFetching && isPending`, i.e. first load that is actually in progress. In v4, `isLoading` meant "no data", which `isPending` now means.

**Q3. What is the difference between `staleTime` and `gcTime`?**

**A.** `staleTime` (default 0) is how long data counts as fresh; fresh data is served from cache without refetching. `gcTime` (default 5 min; renamed from `cacheTime` in v5) is how long **unused** (no subscribers) data stays in memory before garbage collection.

**Q4. Why is it better than `useEffect` + `fetch`?**

**A.** It removes boilerplate and handles caching, dedupe, retries, background refetch, race conditions, cancellation and pagination helpers. Server state is kept out of component state.

**Q5. How do you run a query only when something is ready?**

**A.** Use `enabled`. Example: `enabled: !!userId` so the query waits for `userId`. A disabled query stays `pending` until enabled. Alternatively, `skipToken` (v5) can be used for type-safe disabling.

**Q6. Tricky interview question**

```jsx
import { useQuery } from '@tanstack/react-query';

function User({ id }) {
  const { data, isLoading, isPending } = useQuery({
    queryKey: ['user', id],
    queryFn: () => fetch(`/api/users/${id}`).then((r) => r.json()),
    enabled: false,                                // query is disabled
  });
  console.log({ isLoading, isPending });           // what is logged on first render?
  return <p>{data?.name}</p>;
}
```

**A.** `{ isLoading: false, isPending: true }`. In v5, `isPending` means "no data yet" (status `'pending'`). `isLoading` is `isFetching && isPending`, so for a disabled query that never fetches, `isLoading` is `false`. This is why v5 recommends `isPending` for the initial-loading UI, and why a disabled query shows `isPending: true` forever until it is enabled or you call `refetch()`.

## [112. useMutation Hook](../05-data-fetching/112-usemutation-hook.md)

**Q1. How is `useMutation` different from `useQuery`?**

**A.** `useQuery` reads data and runs automatically (on mount, focus, key change) with caching and retries. `useMutation` writes data, runs only when you call `mutate`, is not cached by key and does not retry by default.

**Q2. `mutate` vs `mutateAsync`?**

**A.** `mutate` returns nothing and swallows errors (use callbacks and state). `mutateAsync` returns a Promise, so you can `await` it, but you must handle rejections with try/catch to avoid unhandled errors.

**Q3. How do you refresh the UI after a mutation?**

**A.** `queryClient.invalidateQueries({ queryKey })` marks queries stale and refetches active ones. Or `queryClient.setQueryData` to write the new value directly without a refetch. For instant feedback see optimistic updates (next topics).

**Q4. What are the lifecycle callbacks?**

**A.** `onMutate` (before the function runs, used for optimistic updates), `onSuccess`, `onError`, `onSettled` (always). They can return Promises; TanStack waits for them.

**Q5. Are mutations retried?**

**A.** No, the default is `retry: 0`, because repeating a write might duplicate it. You can set `retry` explicitly for idempotent endpoints.

**Q6. Tricky interview question**

```jsx
const m = useMutation({
  mutationFn: (n) => api.save(n),
  onSuccess: () => console.log('hook onSuccess'),
});

function onClick() {
  m.mutate(1, { onSuccess: () => console.log('call onSuccess') });
  m.mutate(2, { onSuccess: () => console.log('call onSuccess') });
}
```

**A.** Both `mutationFn` calls run, and the **hook-level** `onSuccess` fires for each (twice). The **per-call** `onSuccess` (second argument of `mutate`) only fires for the **last** `mutate` call, and only if the component is still mounted. When a new `mutate` starts, the observer starts tracking the new mutation, so the first call's per-call callback is dropped. This is why shared logic (cache invalidation) belongs in the hook-level callbacks, and UI-only actions (close a modal) in the per-call ones.

## [113. React Query Caching](../05-data-fetching/113-react-query-caching.md)

**Q1. What is stale-while-revalidate?**

**A.** Show cached (possibly old) data immediately, then refetch in the background and update the UI when fresh data arrives. React Query does this by default when stale data exists.

**Q2. `staleTime` vs `gcTime`?**

**A.** `staleTime` (default 0): how long a result is considered fresh and served without refetch. `gcTime` (default 5 min): how long a query with no observers stays in the cache before deletion. They are independent.

**Q3. What is the difference between `invalidateQueries`, `refetchQueries` and `setQueryData`?**

**A.** `invalidateQueries` marks queries stale and refetches the active ones. `refetchQueries` forces a refetch regardless of staleness. `setQueryData` writes data directly into the cache without a request.

**Q4. How are query keys matched?**

**A.** Keys are hashed deeply. `['todos', {a:1,b:2}]` equals `['todos', {b:2,a:1}]`, but array order matters. Invalidating `['todos']` matches all keys that start with it (prefix match) unless `exact: true`.

**Q5. Why use a query key factory?**

**A.** It centralizes key definitions, prevents typos, and makes scoped invalidation easy (all, lists, one detail).

**Q6. Tricky interview question**

```jsx
useQuery({ queryKey: ['p'], queryFn: getProducts, staleTime: 5000 });
// 1) mounted at t=0 (fetch #1)
// 2) unmounted at t=2s
// 3) mounted again at t=3s
// 4) unmounted at t=4s, mounted again at t=8s
// How many network requests happen in total by t=8s?
```

**A.** 2 requests. At t=0 the first fetch happens. Data is fresh until t=5s, so the remount at t=3s uses the cache (gcTime is 5 minutes, so it still exists) without a request. At t=8s the data is stale (older than 5s), so the cached data is shown instantly **and** a background refetch happens (request #2). With the default `staleTime: 0` every remount would refetch, giving 3 requests.

## [114. Optimistic Updates](../05-data-fetching/114-optimistic-updates.md)

**Q1. What is an optimistic update and why use it?**

**A.** Updating the UI before the server confirms, assuming success, then rolling back on failure. It makes interactions feel instant, ideal for likes, toggles, reordering and adding items.

**Q2. What does `onMutate` return and who receives it?**

**A.** Whatever you return (usually `{ previous }`) is passed as the `context`: the third argument of `onError` and the fourth of `onSettled`. It carries the rollback snapshot.

**Q3. Why call `cancelQueries`?**

**A.** To prevent an in-flight refetch from resolving later and overwriting the optimistic cache value.

**Q4. What are the two optimistic styles in v5?**

**A.** (1) Cache-based: `onMutate` + `setQueryData` + rollback, affects all components using the key. (2) UI-based using `useMutation`'s `variables` and `isPending`, simpler and scoped to the component with no rollback code.

**Q5. When should you avoid optimistic updates?**

**A.** For operations with high failure rate or business consequences (payments, order placement, stock-limited purchases), or when the server result is unknowable (generated IDs, price calculations). Show a pending state instead.

**Q6. Tricky interview question**

```jsx
useMutation({
  mutationFn: saveName,
  onMutate: async (name) => {
    qc.setQueryData(['user'], (u) => ({ ...u, name }));   // optimistic, NO cancelQueries
  },
  onError: () => { /* nothing */ },
});
// A background refetch of ['user'] was already in flight when the user clicked Save.
// What does the user see?
```

**A.** The name changes instantly, then **flips back to the old name** when the in-flight refetch (started before the save) resolves with the old server data and replaces the optimistic value. After the mutation finishes the old name is still shown until another refetch. Also, on error nothing restores the previous value. The fix: `await qc.cancelQueries({ queryKey: ['user'] })` in `onMutate`, return a `previous` snapshot, restore it in `onError`, and invalidate in `onSettled`.

## [115. Infinite Queries](../05-data-fetching/115-infinite-queries.md)

**Q1. What does `useInfiniteQuery` return that `useQuery` does not?**

**A.** `data` has the shape `{ pages, pageParams }` instead of a single result. It also returns `fetchNextPage`, `fetchPreviousPage`, `hasNextPage`, `hasPreviousPage`, `isFetchingNextPage` and `isFetchingPreviousPage`.

**Q2. What are `initialPageParam` and `getNextPageParam`?**

**A.** `initialPageParam` is the value passed to `queryFn` for the first page. `getNextPageParam(lastPage, allPages, lastPageParam, allPageParams)` computes the param for the next page from the last loaded page, or returns `undefined`/`null` to say there are no more pages.

**Q3. Cursor-based vs offset (page-number) pagination for infinite scroll?**

**A.** Cursor-based is safer for live feeds: the cursor points to a specific record, so inserts and deletes do not cause duplicates or skipped items. Offset pagination is simpler but shifts when data changes, and is slow on large tables for deep offsets.

**Q4. What happens when you refetch an infinite query with 5 pages loaded?**

**A.** By default all 5 pages are refetched sequentially, starting from the first, using the stored page params. This keeps pages consistent but can be expensive. Use `maxPages` to limit memory and refetch cost (v5 feature, pair with `getPreviousPageParam`), or call `queryClient.resetQueries` to start from page one.

**Q5. How do you implement automatic infinite scroll?**

**A.** Put a sentinel element at the bottom of the list, observe it with `IntersectionObserver` (or `react-intersection-observer`'s `useInView`), and call `fetchNextPage()` when it is visible and `hasNextPage && !isFetchingNextPage`. For huge lists also add virtualization so the DOM does not grow without limit.

**Q6. Tricky interview question**

```jsx
const q = useInfiniteQuery({
  queryKey: ['posts'],
  queryFn: ({ pageParam }) => fetchPosts(pageParam),
  initialPageParam: 0,
  getNextPageParam: (last) => last.nextOffset,   // the server sends nextOffset: false on the last page
});
console.log(q.hasNextPage);                      // after the last page was loaded
```

**A.** It logs `true`, even though the server said "no more". `hasNextPage` becomes `false` only when `getNextPageParam` returns `undefined` (or `null` in v5; check your version). `false`, `0` and `''` are valid page params, so the library thinks there is another page and calls `queryFn(false)` on the next `fetchNextPage()`. The stop condition lives in `getNextPageParam`, so convert it yourself: `last.nextOffset === false ? undefined : last.nextOffset`, or better, make the server send `null`.

## [116. RTK Query vs React Query](../05-data-fetching/116-rtk-query-vs-react-query.md)

**Q1. What is the main architectural difference between RTK Query and React Query?**

**A.** RTK Query is built on Redux Toolkit: its cache is a slice in the Redux store, its endpoints are declared centrally with `createApi`, and invalidation is tag-based. React Query has its own `QueryClient` cache, you write hooks with your own `queryFn`, and invalidation is by query key. React Query needs no Redux.

**Q2. When would you choose RTK Query?**

**A.** When the project already uses Redux Toolkit, wants centralized API definitions, auto-generated typed hooks, one DevTools, and the ability to read cached API data in selectors or other slices. It is also good for codegen from OpenAPI/GraphQL schemas.

**Q3. When would you choose React Query?**

**A.** When there is no Redux (or you are moving away), you want the most flexible and feature-rich server-state tool: infinite queries, `useSuspenseQuery`, `placeholderData`, per-query `staleTime`/`gcTime`, offline/persist plugins, framework-agnostic adapters (Vue, Solid, Svelte), and a larger community.

**Q4. How do they differ in cache invalidation?**

**A.** RTK Query uses tags: queries `providesTags`, mutations `invalidatesTags`, and matching queries refetch. React Query uses `invalidateQueries({ queryKey })`, which matches by key prefix and marks queries stale, refetching the active ones.

**Q5. Do they replace Redux completely?**

**A.** No. They manage server state (data owned by the backend). Client state such as UI toggles, wizard steps or theme still needs `useState`, context, Redux or Zustand. Using them removes most of the loading/error/data boilerplate from Redux.

**Q6. Tricky interview question**

```jsx
// RTK Query endpoint
getOrders: build.query({ query: () => '/orders', providesTags: ['Order'] }),
addOrder:  build.mutation({ query: b => ({ url: '/orders', method: 'POST', body: b }) }), // no invalidatesTags

// In a component
const { data } = useGetOrdersQuery();
const [addOrder] = useAddOrderMutation();
await addOrder({ item: 'Pizza' });   // succeeds with 201
// Does the list on screen update?
```

**A.** No. The mutation succeeds, but RTK Query does not know which cached data it affects because there is no `invalidatesTags: ['Order']`. The list stays stale until a refetch trigger (focus, reconnect, `refetchOnMountOrArgChange`, or manual `refetch`) happens. In React Query the same mistake is forgetting `queryClient.invalidateQueries({ queryKey: ['orders'] })` in `onSuccess`. Neither library guesses relationships between your reads and writes: you declare them (tags in RTK Query, query keys in React Query).

## [117. SWR Library](../05-data-fetching/117-swr-library.md)

**Q1. What does "stale-while-revalidate" mean?**

**A.** It is an HTTP cache strategy (RFC 5861): serve the cached, possibly stale, response immediately, and revalidate it in the background to update the cache. SWR applies it in the UI so users see data instantly and then see fresh data without a spinner.

**Q2. How does SWR share data between components?**

**A.** Through a global cache keyed by the first argument of `useSWR`. Components using the same key read the same cache entry, requests are deduplicated, and every component re-renders when that entry changes.

**Q3. How do you do a POST and refresh the list?**

**A.** Use `useSWRMutation` (or a plain `fetch`) and then call `mutate(key)` to revalidate, or pass `optimisticData` to `mutate` for an instant UI update with `rollbackOnError`. The global `mutate` from `useSWRConfig()` can refresh any key.

**Q4. SWR vs React Query?**

**A.** SWR is smaller and simpler (key + fetcher, revalidation on focus). React Query has more features: `useMutation` lifecycle, `staleTime`/`gcTime`, devtools, infinite queries with page params, query cancellation and a larger ecosystem. SWR also has `useSWRInfinite`. Choose SWR for simple read-heavy apps, React Query for complex data flows.

**Q5. How do you stop SWR from refetching on focus?**

**A.** Pass `revalidateOnFocus: false` per hook or globally via `SWRConfig`. For data that never changes, use `useSWRImmutable` (or `revalidateIfStale`, `revalidateOnFocus`, `revalidateOnReconnect` all set to false).

**Q6. Tricky interview question**

```jsx
function A() { const { data } = useSWR('/api/me', fetcher); return <p>A: {data?.name}</p>; }
function B() { const { data } = useSWR('/api/me', fetcher); return <p>B: {data?.name}</p>; }

function App() { return <><A /><B /></>; }
// How many network requests happen on first render? What if B mounts 5 seconds later?
```

**A.** One request on the first render: SWR deduplicates calls with the same key within `dedupingInterval` (default 2 seconds), and both components share one cache entry, so A and B update together. If B mounts 5 seconds later, B gets the cached value instantly (stale) and SWR sends a new background revalidation request, because the dedupe window (2 s) has passed. The UI shows data immediately, then updates if the server returned something different. Note `staleTime` does not exist in SWR the way it does in React Query: to avoid revalidation on mount use `revalidateIfStale: false` or `useSWRImmutable`.

## [118. GraphQL in React (Apollo)](../05-data-fetching/118-graphql-in-react-apollo.md)

**Q1. What are over-fetching and under-fetching, and how does GraphQL fix them?**

**A.** Over-fetching is getting more fields than needed; under-fetching is needing several requests to get enough data. In GraphQL the client lists the exact fields (including nested relations) in one query, so the server returns exactly that shape.

**Q2. What is Apollo's normalized cache?**

**A.** `InMemoryCache` splits query results into objects, stores each by an identifier such as `User:1` (`__typename:id`), and keeps references between them. When any query or mutation returns that object, every query reading it updates automatically. `keyFields` and `typePolicies` customize identity and merging.

**Q3. Query vs mutation vs subscription?**

**A.** A query reads data, a mutation writes data (and returns the changed result), a subscription keeps a connection (usually WebSocket) open and pushes real-time updates. In Apollo: `useQuery`, `useMutation`, `useSubscription`.

**Q4. How do you do pagination with Apollo?**

**A.** Use `fetchMore` with new variables and a `typePolicies` `merge` function (or `relayStylePagination` helper) to combine pages in the cache. Cursor-based pagination is preferred for changing data.

**Q5. GraphQL vs REST: any downsides?**

**A.** GraphQL has HTTP caching difficulty (single POST endpoint), query complexity and N+1 problems on the server (need DataLoader, depth limits), a learning curve, and heavier client libraries. REST is simpler for small, stable APIs.

**Q6. Tricky interview question**

```jsx
const GET_USER = gql`query { user(id: 1) { id name } }`;
const UPDATE_NAME = gql`mutation { updateName(id: 1, name: "Asha") { id name } }`;

function Profile() {
  const { data } = useQuery(GET_USER);
  const [update] = useMutation(UPDATE_NAME);
  return <button onClick={() => update()}>{data?.user.name}</button>;
}
// After the mutation succeeds, does the button text change? Do we need refetch?
```

**A.** Yes, it changes and no refetch is needed. The mutation returns an object with `__typename: "User"` and `id: 1`, so Apollo's normalized cache stores it under `User:1` and overwrites the `name` field. `GET_USER` also reads `User:1`, so `useQuery` re-renders with the new name. It would NOT update if the mutation did not return `id` and the changed fields, or if the mutation changes a list (adding or deleting an item), since list membership is not known by the cache: then you need `refetchQueries` or `cache.modify`/`update`. This normalization is what makes Apollo different from REST + React Query, which updates by query key.

## [119. WebSocket in React](../05-data-fetching/119-websocket-in-react.md)

**Q1. WebSocket vs HTTP polling vs Server-Sent Events?**

**A.** Polling asks repeatedly (simple, wasteful). SSE is a one-way server-to-client stream over HTTP with auto-reconnect. WebSocket is full-duplex (both directions) on one connection. Use WebSocket for chat/games, SSE for one-way feeds, polling for rare updates.

**Q2. Where do you create the WebSocket in React and why?**

**A.** Inside `useEffect`, because it is a side effect that must run in the browser after rendering, and effects have a cleanup for closing the connection. Never during render, and never on the server.

**Q3. How do you handle reconnection?**

**A.** The browser API does not reconnect. In `onclose`, schedule a new connection with exponential backoff and jitter, cap the retries, reset the counter on `onopen`, and avoid reconnecting when the close was intentional (flag set in cleanup). Libraries like `reconnecting-websocket`, `react-use-websocket` or Socket.IO do this for you.

**Q4. How do you avoid too many re-renders with high-frequency messages (stock ticks)?**

**A.** Batch updates (store messages in a ref and flush with `requestAnimationFrame` or every 100 ms), keep only the last N items, update only the changed row, use `memo` for rows, and consider `useSyncExternalStore` for an external store. React 18 batches state updates automatically, but 100 messages per second still need throttling.

**Q5. How do you secure a WebSocket?**

**A.** Use `wss://` (TLS), authenticate during the handshake (cookie or short-lived token in the first message or query string, since browsers cannot set custom headers), validate the `Origin` on the server, validate message formats, and rate-limit. Never trust incoming data blindly: parse with try/catch.

**Q6. Tricky interview question**

```jsx
function Feed({ url }) {
  const [items, setItems] = useState([]);
  useEffect(() => {
    const ws = new WebSocket(url);
    ws.onmessage = e => setItems(prev => [...prev, e.data]);
    // no cleanup
  }, [url]);
  return <p>{items.length}</p>;
}
// In development with <StrictMode>, the server sends ONE message. What does the UI show?
```

**A.** It shows `2`. React 18/19 Strict Mode (development only) mounts, unmounts and mounts the component again to reveal missing cleanups. Without a cleanup, the first socket is never closed, so two live connections exist and both receive the server's message (if the server broadcasts to all connections), and both call `setItems`. In production there is one effect run, so you would see `1`, which is why this bug hides until dev or StrictMode. Fix: `return () => ws.close()`. With cleanup, the first socket is closed during the Strict Mode unmount and only the second one delivers messages.

## [120. Server-Sent Events in React](../05-data-fetching/120-server-sent-events-in-react.md)

**Q1. SSE vs WebSocket: when to choose which?**

**A.** SSE is one-way (server to client) over plain HTTP, with automatic reconnect and `Last-Event-ID`, text only. WebSocket is two-way, supports binary, and needs its own protocol and server. Choose SSE for notifications, feeds, progress and log streaming; WebSocket for chat, games and collaboration.

**Q2. How does SSE reconnect and not lose events?**

**A.** The browser reconnects automatically after a delay (default about 3 seconds, adjustable with `retry:`). If the server sets `id:` on events, the browser sends the `Last-Event-ID` header on reconnect, and the server can resume from that point.

**Q3. What are the limits of `EventSource`?**

**A.** GET only, no custom headers, text only (UTF-8), and on HTTP/1.1 browsers limit about 6 connections per domain (HTTP/2 raises this to around 100 streams). For POST bodies or Authorization headers use `fetch` streaming or a library.

**Q4. How do you handle SSE cleanup in React?**

**A.** Open it in `useEffect`, and return a cleanup that calls `es.close()` (and removes custom listeners). This avoids leaks and duplicates in Strict Mode, where effects run twice in development.

**Q5. How would you stream an AI/LLM response in React?**

**A.** The server streams chunks (SSE-formatted or raw text). On the client, for POST requests, use `fetch`, read `response.body.getReader()` with a `TextDecoder`, and append each chunk to state (`setText(t => t + chunk)`). Throttle updates if chunks are very frequent.

**Q6. Tricky interview question**

```jsx
useEffect(() => {
  const es = new EventSource('/stream');
  es.onerror = () => es.close();          // "clean up on error"
  es.onmessage = e => console.log(e.data);
  return () => es.close();
}, []);
// The Wi-Fi drops for 2 seconds and returns. Does the app keep receiving events?
```

**A.** No. `EventSource` is designed to reconnect automatically after a network drop, but calling `es.close()` inside `onerror` turns that off permanently, because a closed `EventSource` never reconnects. The `error` event fires even for temporary drops. The correct approach is to let the browser retry (just show "Reconnecting..."), and close only when `es.readyState === EventSource.CLOSED` (the browser gave up, for example on HTTP 4xx) or when you decide to stop. The server can also control retry timing with a `retry: 5000` line.
