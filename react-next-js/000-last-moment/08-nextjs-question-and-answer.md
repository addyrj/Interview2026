# Next.js Q&A

## Start here for a five-year interview

**Q. Where would you fetch private data in Next.js?**

**A.** Fetch behind server-side authorization, keep credentials on the server, and send only necessary fields to the client. Choose cache boundaries explicitly so private data cannot be reused across users. [Next.js data fetching](https://nextjs.org/docs/app/getting-started/fetching-data)

**Q. A page has a hydration mismatch. What do you check first?**

**A.** Compare server output with the first client render. Look for timestamps, random values, locale differences and browser-only reads. Make the first render deterministic and move browser-dependent synchronization out of render.

## Interview follow-ups

**Q. How does renderToPipeableStream differ from renderToString?**

**A.** On Node.js, renderToPipeableStream can start streaming the shell while Suspense boundaries wait, then send completed content later. renderToString returns a string and emits the nearest fallback for suspended content. In Next.js the framework normally manages the streaming renderer. [React streaming API](https://react.dev/reference/react-dom/server/renderToPipeableStream)

**Q. How do useActionState and useFormStatus work together in React 19?**

**A.** Use useActionState for the action's returned result, such as validation errors, and its pending state. Use useFormStatus in a component rendered inside the relevant form to reflect that form's submission status. Earlier material may call the precursor useFormState.

## Important scenario Q&A

**Q. A cached Next.js dashboard leaks one tenant's value to another. What is the fix?**

**A.** Resolve authorization before fetching and keep private results scoped to the correct identity and inputs. Test both users through the actual deployment cache path.

## [166. Next.js — What It Is + Why Use It](../08-nextjs/166-nextjs-intro.md)

**Q1. What is Next.js and what problems does it solve over plain React?**

**A.** Next.js is a React framework that adds: file-based routing (folders = URLs), Server Components (run on server for SSR/SSG — great for SEO and performance), API routes (backend in same project), image/font optimization, automatic code splitting, and production tooling. Plain React (CRA/Vite) is a CSR SPA — the HTML is empty until JS loads, which is bad for SEO and perceived performance.

**Q2. What is the difference between Server Components and Client Components in Next.js?**

**A.** Server Components (default, no `'use client'`): run on the server, can be async, can fetch data directly, can access databases/secrets, their code is NOT sent to the browser, can't use hooks or browser APIs. Client Components (`'use client'`): run in the browser, can use hooks (useState, useEffect), can access browser APIs, interactive. Best practice: default to Server Components; only add `'use client'` when you need interactivity.

**Q3. What is hydration in Next.js?**

**A.** Hydration is the process where React "attaches" to server-rendered HTML in the browser. Next.js generates HTML on the server (fast first paint, SEO). This HTML is sent to the browser with a small JS bundle. React then "hydrates" — it walks the existing HTML DOM, recreates the Virtual DOM, and attaches event handlers — making the page interactive. If server HTML and client render don't match, a "hydration mismatch" error occurs.

**Q4. What are the rendering modes in Next.js App Router?**

**A.** (1) **Static (SSG)**: rendered at build time — best for content that doesn't change per request (blog, docs). (2) **Dynamic (SSR)**: rendered per request on server — for user-specific or always-fresh data. (3) **Client-side**: rendered in browser — for highly interactive components. Next.js 13+ automatically determines this based on how you fetch data: `cache: 'force-cache'` = static, `cache: 'no-store'` = dynamic, `revalidate` = incremental static regeneration (ISR).

**Q5. What is the App Router vs Pages Router in Next.js?**

**A.** **Pages Router** (legacy): `/pages` directory, `getStaticProps`/`getServerSideProps`/`getStaticPaths` for data fetching, no Server Components. **App Router** (Next.js 13+, recommended): `/app` directory, Server Components by default, `async/await` directly in components, nested layouts via `layout.jsx`, parallel routes, intercepting routes, better performance. New projects should use App Router; Pages Router is maintained but not the future.

**Q6. Tricky interview question**

**What is the difference between `getServerSideProps` (Next.js 12) and Server Components (Next.js 13+ App Router)?**

**A.** `getServerSideProps` (Pages Router): separate exported function, runs on server before each request, passes data as props to the page component which still renders as normal React component. Server Components (App Router): the component ITSELF is async and runs on server — no separate data function needed, no props overhead, smaller client bundle (server code not shipped), can be nested anywhere in the tree. Server Components are the newer, more powerful approach — `getServerSideProps` only worked at the page level.

## [167. Next.js vs React](../08-nextjs/167-nextjs-vs-react.md)

**Q1. What is the difference between React and Next.js?**

**A.** React is a UI library (components, state, hooks). Next.js is a framework on top of React that adds routing, rendering strategies (SSR, SSG, ISR, CSR), data fetching, API routes, optimization and a build/deploy pipeline.

**Q2. Why is Next.js better for SEO than a plain React SPA?**

**A.** It sends HTML that already contains the content, so crawlers and users see it at once. A SPA sends an empty shell and fills it after JS runs. (Google can run JS, but it is slower and less reliable, and social previews usually need real HTML.)

**Q3. When would you choose plain React (Vite) over Next.js?**

**A.** For apps behind login, internal tools, dashboards, widgets embedded in other pages, or when you already have a separate backend and do not want a Node server layer. It is simpler with fewer concepts.

**Q4. Does Next.js make every page server-rendered?**

**A.** No. Each route can be static (built once), dynamic (rendered per request) or incremental (static with revalidation), and parts can be client-only. You choose per route or per component.

**Q5. What is hydration?**

**A.** After the server sends HTML, the browser downloads the JS and React attaches event handlers and state to that existing HTML. The page is visible first, interactive after hydration. A mismatch between server and client HTML causes hydration errors.

**Q6. Tricky interview question**

```jsx
// app/page.jsx in Next.js App Router (no 'use client')
import { useState } from 'react';

export default function Page() {
  const [n, setN] = useState(0);
  return <button onClick={() => setN(n + 1)}>{n}</button>;
}
```

**A.** It **fails with an error**. Files in the App Router are Server Components by default, and Server Components cannot use `useState`, other state/effect hooks or event handlers such as `onClick`. Next.js reports that you are using client-only features in a Server Component and tells you to add `'use client'` at the top. After adding `'use client'`, the component works like normal React (it is also pre-rendered to HTML on the server, then hydrated). In plain React (Vite) the same code works with no directive.

## [168. App Router vs Pages Router](../08-nextjs/168-app-router-vs-pages-router.md)

**Q1. What are the key differences between App Router and Pages Router?**

**A.** App Router: `app/` folder, Server Components by default, nested layouts, `loading.js`/`error.js`, streaming, async components for data, Server Actions, Route Handlers. Pages Router: `pages/` folder, every page is a client-hydrated component, data via `getServerSideProps`/`getStaticProps`, `_app.js` for layout, `pages/api` for APIs.

**Q2. What are the special files in the App Router?**

**A.** `layout.js` (shared UI), `page.js` (route UI, makes it public), `loading.js` (Suspense fallback), `error.js` (error boundary, client component), `not-found.js`, `template.js` (re-mounts on navigation), `route.js` (API handler) and `default.js` (parallel routes fallback).

**Q3. What is the difference between `layout.js` and `template.js`?**

**A.** A layout persists across navigations and keeps its state. A template creates a new instance on each navigation (state resets, effects re-run). Use a template for enter animations or per-page logging.

**Q4. Can Pages Router and App Router coexist?**

**A.** Yes, as long as no URL is defined in both. This allows gradual migration. Shared things like `_app.js` do not apply to `app/` routes, and `next/router` does not work in `app/`.

**Q5. Should new projects use App Router?**

**A.** Generally yes, because new features target it and the official docs recommend it. Pages Router is still supported and fine for existing apps, or when a library you depend on does not yet support Server Components.

**Q6. Tricky interview question**

```jsx
// Both app/page.js and pages/index.js exist in the same Next.js project.
// Which one is shown at "/"?
```

**A.** Next.js reports a **build/dev error because of the conflicting routes** (both resolve to `/`). The docs state that a route in `app/` and one in `pages/` must not resolve to the same URL path. So during a migration you move a route one at a time: delete the `pages/` file when you add the `app/` equivalent. Different URLs can live happily in the two folders at once (for example `pages/old-checkout.js` and `app/products/page.js`). (Behavior around conflicts is version-dependent, but treat it as an error in practice.)

## [169. File-based Routing](../08-nextjs/169-file-based-routing.md)

**Q1. How does file-based routing work in the App Router?**

**A.** Each folder in `app/` is a URL segment. A `page.js` file makes the segment a public route and `layout.js` wraps it. Dynamic parts use `[param]` folders, and `params` are passed as a prop to the page.

**Q2. What is the difference between `[id]`, `[...slug]` and `[[...slug]]`?**

**A.** `[id]` matches exactly one segment. `[...slug]` matches one or more segments (value is an array). `[[...slug]]` is optional catch-all: it also matches the route with no segment (value is `undefined`).

**Q3. What are route groups and private folders?**

**A.** A folder named `(group)` organizes routes and lets them share a layout without adding to the URL. A folder prefixed with an underscore, `_components`, is private and opted out of routing.

**Q4. How do you navigate programmatically?**

**A.** In Client Components use `useRouter` from `next/navigation` (`push`, `replace`, `back`, `refresh`). In Server Components or Server Actions use `redirect()` from `next/navigation`. Use `<Link>` for normal links.

**Q5. What are parallel and intercepting routes?**

**A.** Parallel routes (`@slot` folders) render several pages in the same layout at once (for example a dashboard with separate panels). Intercepting routes (`(.)photo`) show another route inside the current layout, such as an Instagram-style photo modal on click that becomes a full page on refresh.

**Q6. Tricky interview question**

```jsx
// Files in the project:
// app/blog/[slug]/page.js
// app/blog/new/page.js
// Which file handles /blog/new ?  And what does /blog/hello handle?
```

**A.** `/blog/new` is handled by `app/blog/new/page.js`, because **static segments have higher priority than dynamic segments**. `/blog/hello` falls to `app/blog/[slug]/page.js` with `slug = "hello"`. Priority order is: static, then dynamic `[x]`, then catch-all `[...x]`, then optional catch-all `[[...x]]`. This is why you can create a special `new` page without it being treated as a slug.

## [170. Server Components in Next.js](../08-nextjs/170-server-components-in-nextjs.md)

**Q1. What is a Server Component and what are its benefits?**

**A.** A component rendered only on the server. Benefits: zero client JS for it, direct access to databases and secrets, `async/await` data fetching, smaller bundles (heavy libraries stay on the server) and better first load.

**Q2. What can a Server Component not do?**

**A.** It cannot use state or effect hooks, event handlers, browser-only APIs, or React context consumers. These need a Client Component.

**Q3. Can a Client Component import a Server Component?**

**A.** Not directly: importing makes it part of the client bundle. But a Server Component can pass another Server Component as `children` or a prop to a Client Component, and it renders on the server.

**Q4. What does `'use client'` actually do?**

**A.** It marks a module boundary. This file and everything it imports become part of the client bundle. It does not mean "client-only": Client Components are still pre-rendered to HTML on the server and then hydrated.

**Q5. What is streaming and how do Suspense and `loading.js` relate?**

**A.** The server sends the page in chunks. Parts wrapped in `<Suspense>` show a fallback and are replaced when their async data is ready. `loading.js` is an automatic Suspense boundary around the route segment.

**Q6. Tricky interview question**

```jsx
// app/page.js (Server Component)
import Counter from './Counter';          // Counter.js starts with 'use client'
export default function Page() {
  console.log('Page rendered');
  return <Counter />;
}
// Counter.js
'use client';
import { useState } from 'react';
export default function Counter() {
  const [n, setN] = useState(0);
  console.log('Counter rendered', n);
  return <button onClick={() => setN(n + 1)}>{n}</button>;
}
```

**A.** `Page rendered` is logged **only in the server terminal**, once per request (or build), never in the browser. `Counter rendered 0` is logged on the **server** (during HTML pre-rendering) and again in the **browser** (hydration). After each click, only `Counter rendered 1`, `2`... appear in the browser console. `Page` never re-renders on the client because Server Components do not run there. (In dev, Next.js may also show server logs inside the browser console with a "Server" label; version-dependent.)

## [171. Client Components in Next.js](../08-nextjs/171-client-components-in-nextjs.md)

**Q1. What does `'use client'` do and where do you put it?**

**A.** It declares a client boundary. It must be at the top of the file, before imports. The file and every module it imports become part of the client bundle. Components that need state, effects, handlers or browser APIs need it.

**Q2. Are Client Components rendered only in the browser?**

**A.** No. In the App Router they are pre-rendered on the server to HTML and then hydrated. That is why browser-only code must be inside effects or loaded with `ssr: false`.

**Q3. How do you keep the client bundle small?**

**A.** Keep components as Server Components by default, put `'use client'` on small leaf components, pass Server Components as `children` through client wrappers, and lazy-load heavy client code with `next/dynamic`.

**Q4. How do you use context providers in the App Router?**

**A.** Create a Client Component that renders the provider and accepts `children`, then wrap `children` with it in the Server layout. Server Components inside `children` remain on the server.

**Q5. What is a hydration mismatch and how do you fix it?**

**A.** When the HTML rendered on the server differs from what the client renders first (for example `Date.now()`, `Math.random()` or `window` checks), React warns and may re-render. Fix by rendering the same initial output on both and changing it in `useEffect`, or use `suppressHydrationWarning` for unavoidable text like timestamps.

**Q6. Tricky interview question**

```jsx
// app/page.js (Server Component)
import Counter from './Counter';
export default function Page() {
  return <Counter initial={new Date()} onDone={() => console.log('done')} />;
}
// Counter.js has 'use client'
```

**A.** The `Date` prop is fine (React can serialize Dates across the boundary), but the **`onDone` function prop is an error**: functions cannot be passed from a Server Component to a Client Component because they cannot be serialized. Next.js reports "Functions cannot be passed directly to Client Components unless you explicitly expose it by marking it with 'use server'". Fix: define `onDone` inside the Client Component, or make it a Server Action (`'use server'`) if it should run on the server.

## [172. getServerSideProps (Pages)](../08-nextjs/172-getserversideprops-pages.md)

**Q1. What is `getServerSideProps` and when does it run?**

**A.** A Pages Router function exported from a page file. It runs on the server for every request (and for client-side navigations as a JSON request to the server). It never runs in the browser and is removed from the client bundle. Its returned `props` are passed to the page component.

**Q2. What can `getServerSideProps` return?**

**A.** Exactly one of three shapes: `{ props: {...} }` to render, `{ notFound: true }` to show the 404 page, or `{ redirect: { destination, permanent } }` to redirect. The props must be JSON-serialisable.

**Q3. What is in the `context` argument?**

**A.** `params` (dynamic route values), `query` (query string), `req` and `res` (Node.js request and response, so you can read cookies and set headers), `resolvedUrl`, `locale`/`locales`/`defaultLocale`, `preview`/`previewData` (draft mode data) and, in newer versions, `draftMode`.

**Q4. What are the trade-offs of SSR with `getServerSideProps`?**

**A.** Pros: always fresh and personalised data, good SEO, access to cookies and headers. Cons: slower TTFB because the page waits for your data; every request uses server compute; it cannot be fully cached on a CDN; the whole page is blocked if the fetch is slow. If data does not change per request, prefer static generation with ISR.

**Q5. How does this differ from the App Router?**

**A.** The App Router has no `getServerSideProps`. Server Components are `async` and fetch data inline. A route becomes dynamic (rendered per request) when it uses `cookies()`, `headers()`, `searchParams`, or `dynamic = 'force-dynamic'`/`fetch(..., { cache: 'no-store' })`. Redirect and 404 are done with `redirect()` and `notFound()`.

**Q6. Tricky interview question**

```jsx
// pages/counter.js
let hits = 0;                                    // module-level variable on the SERVER

export async function getServerSideProps() {
  hits += 1;                                     // runs on the server per request
  console.log('server hits:', hits);
  return { props: { hits } };
}

export default function Counter({ hits }) {
  console.log('component render, hits:', hits);  // where does this log appear?
  return <p>{hits}</p>;
}
// User A opens /counter, then User B opens /counter. What do they see?
```

**A.** User A sees `1`, User B sees `2`. The terminal prints `server hits: 1`, then `server hits: 2` (and `component render` also prints on the server for the HTML render, and again in the browser console when hydrating). Module-level variables live as long as the Node.js process, so they are **shared between users**. This works in `next dev` or a single server, but on serverless platforms (Vercel) each function instance has its own memory, so the number can reset or differ. Lesson: never store per-user data in module-level variables, and never rely on them for counters; use a database.

## [173. getStaticProps (Pages)](../08-nextjs/173-getstaticprops-pages.md)

**Q1. When does `getStaticProps` run?**

**A.** At build time on the server, and, if `revalidate` is set, again in the background after the interval passes and a request arrives. In `next dev` it runs on every request. It never runs in the browser and is excluded from the client bundle.

**Q2. What does `revalidate` do?**

**A.** It is the number of seconds after which a cached static page may be regenerated. It enables ISR: serve the cached page instantly, and rebuild it in the background when it is older than the interval. Without it the page is fixed until the next build (unless you use on-demand revalidation).

**Q3. What can `getStaticProps` return?**

**A.** `{ props }` (JSON-serialisable), `{ notFound: true }`, or `{ redirect }`. Each can also include `revalidate`. It receives `params`, `preview`, `previewData`, `locale`, `locales` and `defaultLocale`, but no `req`/`res`.

**Q4. `getStaticProps` vs `getServerSideProps`?**

**A.** `getStaticProps` runs once per build/revalidation and serves a cached file (fast, cheap, same for everyone). `getServerSideProps` runs on every request (fresh, personalised, slower). Choose static whenever the page can be pre-rendered ahead of the user's request.

**Q5. How do you update a static page immediately when content changes?**

**A.** Use on-demand revalidation. In the Pages Router, call `res.revalidate('/path')` inside an API route (for example from a CMS webhook, protected by a secret). In the App Router use `revalidatePath` or `revalidateTag`. This avoids waiting for the time-based interval.

**Q6. Tricky interview question**

```jsx
// pages/time.js  (production build, revalidate: 10)
export async function getStaticProps() {
  return { props: { t: new Date().toLocaleTimeString() }, revalidate: 10 };
}
export default function Time({ t }) {
  return <p>{t}</p>;
}
// Build at 10:00:00. A visitor arrives at 10:00:05, another at 10:00:15,
// another at 10:00:16. What time does each one see?
```

**A.** Visitor 1 (10:00:05) sees `10:00:00` because the page is still within the 10-second window. Visitor 2 (10:00:15) arrives after the window, so Next.js serves the **stale** `10:00:00` page immediately and triggers regeneration in the background. Visitor 3 (10:00:16) sees the newly generated page, with a time around `10:00:15`. So the user who triggers regeneration does not get the fresh page; the next one does (stale-while-revalidate). If regeneration throws an error, the old page keeps being served and Next.js retries on a later request.

## [174. getStaticPaths (Pages)](../08-nextjs/174-getstaticpaths-pages.md)

**Q1. Why is `getStaticPaths` needed?**

**A.** For dynamic routes using `getStaticProps`, Next.js must know at build time which parameter values to pre-render. `getStaticPaths` returns that list. Without it, the build fails for that route.

**Q2. Explain the three `fallback` values.**

**A.** `false`: only the listed paths exist, others give 404. `true`: unlisted paths show a fallback version immediately (`router.isFallback` is true), the page is generated in the background, and then props arrive. `'blocking'`: unlisted paths are server-rendered on the first request (user waits, no loading state) and then cached.

**Q3. When would you choose `blocking` over `true`?**

**A.** `blocking` is simpler and better for SEO because crawlers receive complete HTML, and you do not have to write a loading state. Use `true` when generation is slow and you prefer to show a skeleton quickly.

**Q4. Can `getStaticPaths` be used with `getServerSideProps`?**

**A.** No. It works only with `getStaticProps`. Pages that use `getServerSideProps` render per request and do not need a path list.

**Q5. What replaces `getStaticPaths` in the App Router?**

**A.** `generateStaticParams` returns the list of params, and the `dynamicParams` route segment config replaces `fallback` (true means unknown params are rendered on demand, false means 404). Data fetching happens directly in the async Server Component.

**Q6. Tricky interview question**

```jsx
// pages/items/[id].js
export async function getStaticPaths() {
  return { paths: [{ params: { id: '1' } }], fallback: 'blocking' };
}
export async function getStaticProps({ params }) {
  console.log('building', params.id);
  return { props: { id: params.id } };                           // no revalidate
}
export default function Item({ id }) { return <p>Item {id}</p>; }
// Production. Three users open /items/1, /items/2, /items/2 in that order. How many
// times is "building" printed, and what happens for /items/2 the second time?
```

**A.** `building 1` is printed once during `next build`. When the first user opens `/items/2` (not pre-built), `fallback: 'blocking'` makes the server run `getStaticProps` and render the HTML while the user waits, printing `building 2` once, and then **caches** the result like a normal static page. The third request is served from the cache with no log. So the total is 2 logs. With `fallback: false`, `/items/2` would be a 404. With `fallback: true`, the first user would see the shell (`isFallback`) then the data. Without `revalidate`, the cached page is never rebuilt until the next deploy.

## [175. SSR vs SSG vs ISR vs CSR](../08-nextjs/175-ssr-vs-ssg-vs-isr-vs-csr.md)

**Q1. What is the difference between SSR and SSG?**

**A.** SSR renders HTML on the server for every request, so data is always fresh and can be personalised, but each hit costs server time. SSG renders HTML once at build time and serves a static file from a CDN: fastest and cheapest, but data is frozen until the next build.

**Q2. What is ISR and why use it?**

**A.** Incremental Static Regeneration serves a static page but regenerates it in the background after a `revalidate` interval or when you call on-demand revalidation. You get static speed with bounded staleness, and you can generate new pages without rebuilding the entire site.

**Q3. Why is CSR bad for SEO and first load, and when is it still the right choice?**

**A.** The browser first receives almost empty HTML, then downloads JavaScript, fetches data and renders, so first contentful paint is later and crawlers may see little content. It is still a good choice for private, interactive areas behind login (dashboards, cart, chat) where SEO does not matter and data is user-specific.

**Q4. How would you choose a strategy for a news site?**

**A.** Home page and category pages: ISR with a short `revalidate` or on-demand revalidation when editors publish. Article pages: ISR/SSG with `getStaticPaths` (or `generateStaticParams`). Comments and live scores: CSR. Subscriber-only personalised pages: SSR. Mix them per route.

**Q5. How are these represented in the App Router?**

**A.** There are no named functions. Static rendering is the default for routes without dynamic APIs; using `cookies()`, `headers()`, `searchParams` or uncached fetch makes it dynamic (SSR); `revalidate` gives ISR; Client Components that fetch in the browser give CSR; Suspense and streaming mix them within one page.

**Q6. Tricky interview question**

```jsx
// app/dashboard/page.jsx (App Router, Next.js 14/15)
import { cookies } from 'next/headers';

export const revalidate = 60;                      // ISR setting on the route

export default async function Dashboard() {
  const theme = (await cookies()).get('theme')?.value ?? 'light'; // reads the request cookie
  return <p>Theme: {theme}</p>;
}
// Question: is this page ISR (static, refreshed every 60s) or SSR? What does the build output show?
```

**A.** It is **SSR (dynamic)**. Calling `cookies()` is a dynamic API: the value exists only per request, so Next.js cannot pre-render the route, and it opts the whole route into dynamic rendering at request time. In this case the `revalidate = 60` setting has no practical effect for the HTML, because a dynamic route has no cached page to revalidate. The build output marks the route as `ƒ (Dynamic)` instead of `○ (Static)`. Fix: if you want a static page, move the cookie-dependent part into a Client Component (read it on the client) or wrap only that part in a Suspense boundary so the rest stays cheap. Lesson: in the App Router, one dynamic API call decides the rendering mode of the route (in Next.js 15 `cookies()` is async; in 14 it is sync, version-dependent).

## [176. API Routes in Next.js](../08-nextjs/176-api-routes-in-nextjs.md)

**Q1. What are Route Handlers in Next.js?**

**A.** Functions in a `route.js` file inside `app/` that handle HTTP methods (`GET`, `POST`, etc.) using the Web `Request` and `Response` APIs. They are the App Router replacement for `pages/api`.

**Q2. What is the difference between API Routes in the Pages Router and Route Handlers?**

**A.** Pages Router uses a default-exported `handler(req, res)` in `pages/api` with Node-style `req` and `res`. Route Handlers use named exports per method with the Web standard `Request` and `Response`, support Edge and Node runtimes, and live in `app/`.

**Q3. Should a Server Component call your own Route Handler?**

**A.** Usually no. Server Components run on the server already, so they should call the database or a shared function directly. Calling your own API adds an extra network request and no benefit. Route Handlers are for clients, webhooks and third parties.

**Q4. How do you read the body, query and params?**

**A.** Body with `await request.json()` (or `formData()`, `text()`), query with `request.nextUrl.searchParams`, dynamic params from the second argument `{ params }` (a Promise in Next.js 15+), headers with `request.headers` or `headers()`.

**Q5. Are Route Handlers cached?**

**A.** In Next.js 14, `GET` handlers that did not use `Request` or dynamic functions were cached by default. In Next.js 15 this default changed to uncached. You can opt in with `export const dynamic = 'force-static'` or `revalidate` (version-dependent).

**Q6. Tricky interview question**

```jsx
// app/api/hello/route.js
export async function GET() {
  return Response.json({ time: Date.now() });
}

// app/api/hello/page.js  (also exists)
export default function Page() { return <p>hi</p>; }
```

**A.** Next.js reports a build/dev error: a `route.js` and a `page.js` cannot exist at the same route segment, because both claim the same URL and one would answer HTML while the other answers an API response. The fix is to put the API under a different path (for example `app/api/hello/route.js` and a page at `app/hello/page.js`). A related gotcha: in Next.js 14 a plain `GET` like the one above could be statically cached at build time, so `time` would never change in production. In Next.js 15 it is dynamic by default (version-dependent).

## [177. Middleware in Next.js](../08-nextjs/177-middleware-in-nextjs.md)

**Q1. What is Middleware in Next.js and when does it run?**

**A.** A function in `middleware.js` at the project root that runs on the server (Edge runtime by default) before a matched request is completed, before rendering and before the cache is checked.

**Q2. What can middleware do?**

**A.** Redirect, rewrite, set or read cookies and headers, return a response directly (for example 401 JSON), and continue with `NextResponse.next()`.

**Q3. What is the difference between redirect and rewrite?**

**A.** A redirect tells the browser to go to a new URL (the address bar changes). A rewrite serves content from a different path while the address bar keeps the original URL (used for A/B tests, locales, proxies).

**Q4. How do you limit which routes use middleware?**

**A.** With `export const config = { matcher: [...] }`, which accepts path patterns and regex, or with manual `pathname` checks inside the function.

**Q5. Is middleware enough to secure a page?**

**A.** No. Use it as a fast first filter. Always verify authorization again in the data layer, Route Handler or Server Action, because middleware can be bypassed through bugs or misconfiguration (see CVE-2025-29927).

**Q6. Tricky interview question**

```jsx
// middleware.js
import { NextResponse } from 'next/server';
export function middleware(request) {
  if (request.nextUrl.pathname === '/login') {
    return NextResponse.redirect(new URL('/login', request.url));
  }
  return NextResponse.next();
}
// no config.matcher
```

**A.** This creates an infinite redirect loop. A request to `/login` is redirected to `/login`, which hits the middleware again, and so on; the browser stops with "too many redirects" (ERR_TOO_MANY_REDIRECTS). The fix is to redirect only when a condition is false (for example "no token") and to exclude the target path, either by checking `pathname` or with a `matcher`. Also, because there is no matcher, it would run on static assets too.

## [178. Next.js Image Optimization](../08-nextjs/178-nextjs-image-optimization.md)

**Q1. What does `next/image` do that `<img>` does not?**

**A.** It resizes and converts images on demand to WebP/AVIF, creates responsive `srcset`, lazy-loads by default, reserves space to avoid layout shift and caches the optimized result.

**Q2. What is the `priority` prop for?**

**A.** It disables lazy loading and adds a preload for the image, so use it for the Largest Contentful Paint image above the fold. In newer versions (Next.js 16) `priority` is being replaced by `preload` (version-dependent).

**Q3. What does `sizes` do?**

**A.** It tells the browser how wide the image will be displayed at each breakpoint, so the browser picks the smallest suitable file from `srcset`. Without it, `fill` images may download an unnecessarily large file.

**Q4. Why must remote hosts be configured?**

**A.** Optimization runs on your server. Without an allowlist (`remotePatterns`), anyone could use your server to resize arbitrary images, which costs money and is an abuse risk.

**Q5. How does `next/image` improve Core Web Vitals?**

**A.** Smaller formats and sizes improve LCP, fixed aspect ratio prevents CLS, and lazy-loading reduces initial bytes so the main thread and network are free for important work.

**Q6. Tricky interview question**

```jsx
import Image from 'next/image';
export default function Page() {
  return <Image src="https://cdn.shop.com/a.jpg" alt="x" />;
}
```

**A.** It throws an error. A remote image needs `width` and `height` (or `fill`), because Next.js cannot read the size of a remote file at build time. Even after adding the size, it will still fail with "hostname is not configured under images in next.config.js" until `cdn.shop.com` is added to `images.remotePatterns`. Two separate rules: size is for layout stability, `remotePatterns` is a security allowlist that prevents others from using your server as a free image resizer.

## [179. Next.js Font Optimization](../08-nextjs/179-nextjs-font-optimization.md)

**Q1. What problems does `next/font` solve?**

**A.** Extra network requests to font providers, flash of invisible/unstyled text, and layout shift. It self-hosts fonts at build time and adjusts the fallback font to match metrics (`size-adjust`).

**Q2. What does the `display` option control?**

**A.** The `font-display` behavior. `swap` shows the fallback immediately and swaps when loaded; `block`, `fallback`, `optional` choose other trade-offs. Default is `swap`.

**Q3. How do you use more than one font?**

**A.** Create each font with a `variable` name, put all variables on `<html>`, and use `var(--font-x)` in CSS or Tailwind config.

**Q4. Are Google Fonts requested by the browser at runtime?**

**A.** No. They are downloaded at build time and served from your own domain, so the visitor's browser makes no request to Google.

**Q5. Does it work with variable fonts?**

**A.** Yes. For variable fonts you do not need to list `weight`; Next.js recommends variable fonts for flexibility and smaller total size.

**Q6. Tricky interview question**

```jsx
// app/page.jsx
import { Inter } from 'next/font/google';
export default function Page() {
  return <p style={{ fontFamily: 'Inter' }}>Hello</p>;
}
```

**A.** The text will NOT use the downloaded Inter font (unless Inter is installed on the user's device). `next/font` generates a unique, hashed `font-family` name (like `__Inter_a1b2c3`) so names never clash. Writing `fontFamily: 'Inter'` refers to a global family that was never registered. You must use `inter.className`, `inter.style.fontFamily`, or the `variable` CSS custom property. Also, here the font function is imported but never called, which is why nothing is loaded at all.

## [180. Next.js Metadata + SEO](../08-nextjs/180-nextjs-metadata-seo.md)

**Q1. How do you set page metadata in the App Router?**

**A.** Export a `metadata` object (static) or an async `generateMetadata` function (dynamic) from `layout.js` or `page.js` in a Server Component.

**Q2. Why is this better for SEO than `react-helmet` in a SPA?**

**A.** The tags are in the first server-rendered HTML, so crawlers and link-preview bots see them without running JavaScript.

**Q3. What does `title.template` do?**

**A.** It formats child titles: with `template: '%s | MyShop'` and a page title `Shoes`, the final title is `Shoes | MyShop`.

**Q4. Will `generateMetadata` and the page fetch the same data twice?**

**A.** No for `fetch` (identical requests are deduplicated in a render pass). For database calls, wrap the function in React `cache()` to share the result.

**Q5. How do you help search engines discover pages?**

**A.** Provide `app/sitemap.js` and `app/robots.js`, set `alternates.canonical`, and use structured data (JSON-LD) for rich results.

**Q6. Tricky interview question**

```jsx
// app/layout.jsx
export const metadata = { title: 'Shop' };

// app/products/page.jsx
export const metadata = { openGraph: { title: 'All Products' } };
```

**A.** The `<title>` on `/products` is still `Shop`. Metadata is merged shallowly by top-level key: the page defines only `openGraph`, so the parent's `title` stays. But if the page had defined `openGraph: { title: 'All Products' }` and the layout also had `openGraph: { images: [...] }`, the layout's `openGraph.images` would be lost, because the whole `openGraph` key is replaced, not deeply merged. Also, `title` and `openGraph.title` are independent: the browser tab shows `title`, while the social card uses `openGraph.title`.

## [181. Next.js Loading + Error Pages](../08-nextjs/181-nextjs-loading-error-pages.md)

**Q1. What does `loading.js` do under the hood?**

**A.** It makes Next.js wrap the segment's `page.js` (and children) in a React `<Suspense fallback={<Loading/>}>`, so the fallback shows while the async Server Component streams.

**Q2. Why must `error.js` be a Client Component?**

**A.** It is a React Error Boundary, which relies on client-side state to catch errors and support `reset()`.

**Q3. What does `reset()` do?**

**A.** It asks Next.js to re-render the error segment's content. If the problem was temporary, the UI recovers without a full page reload.

**Q4. How do you show a 404 for a specific resource?**

**A.** Call `notFound()` from `next/navigation` in a Server Component. Next.js renders the nearest `not-found.js` and sends a 404 status (with streaming, the status may already be sent as 200 in some cases; version-dependent).

**Q5. Are server error messages shown to users in production?**

**A.** No. For security, errors from Server Components are replaced with a generic message and an `error.digest` hash that you can search in your server logs.

**Q6. Tricky interview question**

```jsx
// app/shop/layout.jsx
export default async function Layout({ children }) {
  throw new Error('layout broke');
}

// app/shop/error.jsx
'use client';
export default function Error() { return <p>Oops</p>; }
```

**A.** The user will NOT see "Oops". `app/shop/error.jsx` wraps `page.jsx` and its children inside `layout.jsx`; the layout renders outside that boundary. The error bubbles up to the nearest error boundary above, such as `app/error.jsx`, and if none exists (or the root layout itself throws) to `global-error.jsx` (in production) or the default Next.js error page. To handle layout errors, place `error.jsx` in the parent segment.

## [182. Next.js Parallel Routes](../08-nextjs/182-nextjs-parallel-routes.md)

**Q1. What are Parallel Routes?**

**A.** A way to render multiple pages in one layout simultaneously using `@slot` folders. The layout gets each slot as a prop and decides where to show it.

**Q2. Do `@slot` names appear in the URL?**

**A.** No. `@analytics` is not a URL segment; `app/dashboard/@analytics/page.js` is served at `/dashboard`.

**Q3. What is `default.js` for?**

**A.** It is the fallback for a slot (or `children`) when Next.js cannot match the current URL for that slot, mainly on hard navigation or refresh. Without it you may get a 404.

**Q4. What are the benefits for loading and errors?**

**A.** Each slot can have its own `loading.js` and `error.js`, so panels stream and fail independently without blocking the rest of the page.

**Q5. Where are parallel routes commonly used?**

**A.** Dashboards with independent panels, role-based views (admin vs user), and modals with intercepting routes (login modal, photo preview).

**Q6. Tricky interview question**

```
app/
├── layout.jsx          (receives children, team)
├── page.jsx
└── @team/
    ├── page.jsx
    └── settings/page.jsx
```
The user clicks `<Link href="/settings">` from the home page, then refreshes the browser. What happens?

**A.** On the soft navigation (click), the `@team` slot matches `/settings` and shows `@team/settings/page.jsx`, while `children` (no `settings` folder in the main route) keeps showing its previous active page. After the hard refresh, Next.js has no previous state to keep, and `children` has no match for `/settings`, so it needs `app/default.jsx`; without it the result is a 404. This shows that parallel routes keep the active state of unmatched slots during soft navigation, but need `default.js` for hard loads.

## [183. Next.js Intercepting Routes](../08-nextjs/183-nextjs-intercepting-routes.md)

**Q1. What problem do intercepting routes solve?**

**A.** They let you show a route inside the current context (a modal) with a real URL, so it is shareable, works with the back button, and falls back to a full page on direct access.

**Q2. What do `(.)`, `(..)` and `(...)` mean?**

**A.** `(.)` matches the same route segment level, `(..)` one level above, `(..)(..)` two levels above, and `(...)` matches from the root `app` directory. They refer to route segments, not file-system folders.

**Q3. Why are intercepting routes usually combined with parallel routes?**

**A.** The modal needs its own slot (`@modal`) next to `children`, so the feed stays rendered behind the modal. The slot also lets the layout render nothing when no modal is active.

**Q4. What happens on refresh when a modal is open?**

**A.** The real full-page route renders, because interception works only on soft navigation.

**Q5. How should the modal be closed?**

**A.** With `router.back()`, so history, URL and the previous scroll position are restored.

**Q6. Tricky interview question**

A user is on the feed `/`, clicks a photo link to `/photo/5` (modal opens), then presses the browser Refresh button. What is shown, and why?

**A.** The full photo page from `app/photo/[id]/page.jsx` is shown, not the modal. Interception only applies to soft (client-side) navigation, because it depends on the previous layout state staying alive in the browser. A refresh is a hard navigation: the server renders `/photo/5` from scratch and matches the real route. In addition, the `@modal` slot needs a `default.jsx` returning `null` so that on this hard load the modal slot has something to render. This is also why the full page should be good SEO content: crawlers always see the real route.

## [184. Server Actions in Next.js](../08-nextjs/184-server-actions-in-nextjs.md)

**Q1. What is a Server Action?**

**A.** An async function with `'use server'` that executes on the server and can be invoked from forms or client code. Next.js generates the POST endpoint and handles serialization.

**Q2. How do Server Actions differ from Route Handlers?**

**A.** Server Actions are meant for mutations triggered by your own UI, integrate with forms and cache revalidation, and are called as functions. Route Handlers are generic HTTP endpoints for external clients and webhooks, and also serve GET.

**Q3. Are Server Actions secure by default?**

**A.** No. They are public HTTP endpoints. Next.js adds CSRF protection (origin checks) and encrypted closure variables, but you must still authenticate, authorize and validate inputs.

**Q4. What do `useActionState`, `useFormStatus` and `useOptimistic` do?**

**A.** `useActionState` stores the action's returned state (errors, success). `useFormStatus` gives the pending status of the parent form. `useOptimistic` shows an immediate optimistic UI before the server confirms. (`useActionState` is React 19; older canaries named it `useFormState`.)

**Q5. How does the UI update after an action?**

**A.** Call `revalidatePath` or `revalidateTag` (or `redirect`) in the action; Next.js re-renders the affected Server Components and sends the new UI in the same response.

**Q6. Tricky interview question**

```jsx
// app/page.jsx (Server Component)
export default function Page() {
  async function save(formData) {
    'use server';
    console.log('saved', formData.get('name'));
  }
  const secret = process.env.API_KEY;
  return <form action={save}><input name="name" /><button>Save</button></form>;
}
```

**A.** This works. An inline Server Action inside a Server Component is allowed with the directive inside the function body. Two traps: (1) the action is a public endpoint, so it must validate and authorize; (2) variables from the enclosing scope that the action closes over (such as `secret` if used inside) are serialized and encrypted by Next.js, but you should still not rely on closures for sensitive data; read secrets from `process.env` inside the action. Inline actions are not allowed in Client Components; there you must import the action from a separate `'use server'` file.

## [185. Next.js + Prisma + PostgreSQL](../08-nextjs/185-nextjs-prisma-postgresql.md)

**Q1. What is Prisma and why use it?**

**A.** A type-safe ORM with a schema file, migrations and a generated client. It reduces SQL mistakes, gives autocomplete and types, and parameterizes queries to prevent SQL injection.

**Q2. Where can you call Prisma in Next.js?**

**A.** In server code only: Server Components, Server Actions, Route Handlers and middleware on Node (not Edge, unless using a driver adapter; version-dependent). Never in Client Components.

**Q3. What is the difference between `migrate dev` and `migrate deploy`?**

**A.** `migrate dev` creates new migrations from schema changes and applies them in development (it may reset data). `migrate deploy` only applies existing migrations in production and never creates or resets.

**Q4. How do you avoid N+1 queries?**

**A.** Use `include` or `select` with relations so Prisma loads related rows together, instead of querying inside a loop.

**Q5. How do you do multiple writes atomically?**

**A.** With `prisma.$transaction([...])` or an interactive `$transaction(async tx => {...})`, so all succeed or all roll back.

**Q6. Tricky interview question**

```jsx
// lib/db.js
import { PrismaClient } from '@prisma/client';
export const prisma = new PrismaClient();
```
In development, after saving files many times, the terminal shows "Too many connections". Why, and what is the fix?

**A.** Next.js hot reloading re-evaluates modules on every change, so `new PrismaClient()` runs again each time, and each client opens its own connection pool while old ones are not closed. After many saves the database hits its connection limit. The fix is the singleton pattern: store the client on `globalThis` in development so reloads reuse it (shown in `lib/prisma.js` above). In production, modules load once per instance, but on serverless you may still need a pooled connection URL, because each function instance can open its own connections.

## [186. Next.js Authentication (NextAuth)](../08-nextjs/186-nextjs-authentication-nextauth.md)

**Q1. What is NextAuth/Auth.js and what does it provide?**

**A.** An authentication library for Next.js (and other frameworks) with OAuth and credentials providers, secure session handling, CSRF protection, callbacks and database adapters.

**Q2. JWT sessions vs database sessions?**

**A.** JWT sessions store the session in an encrypted cookie, need no DB lookup per request and work on the Edge, but cannot be revoked instantly. Database sessions store a session id in the cookie and the data in the DB, so you can revoke immediately but need a DB call and an adapter.

**Q3. How do you protect routes?**

**A.** Use middleware with the `authorized` callback for a fast first check, and call `auth()` in Server Components, Route Handlers and Server Actions for the real authorization.

**Q4. Why is `AUTH_SECRET` important?**

**A.** It signs and encrypts session tokens and cookies. If it leaks or is weak, attackers can forge sessions. Use a random long value and keep it only in environment variables.

**Q5. How do you add roles?**

**A.** Store the role in the database, copy it into the token in the `jwt` callback at sign-in, copy it from the token to the session in the `session` callback, and check it on the server for every protected action.

**Q6. Tricky interview question**

```jsx
callbacks: {
  session({ session, token }) {
    session.user.role = token.role;
    return session;
  },
}
// (no jwt callback)
```
A user logs in as admin, but `session.user.role` is always `undefined`. Why?

**A.** The `session` callback only reads from `token`, but nothing ever put `role` into the token. With JWT sessions, data must flow `authorize()/user` → `jwt` callback (copy `user.role` to `token.role` on sign-in) → `session` callback (copy `token.role` to `session.user.role`). Without the `jwt` callback step, `token.role` is `undefined`. Also remember that role changes made after login do not appear until the token is refreshed, because the JWT is not re-read from the database on every request.

## [187. Next.js Performance](../08-nextjs/187-nextjs-performance.md)

**Q1. What are the Core Web Vitals?**

**A.** LCP (Largest Contentful Paint, loading, good under 2.5 s), INP (Interaction to Next Paint, responsiveness, good under 200 ms; replaced FID in 2024) and CLS (Cumulative Layout Shift, stability, good under 0.1).

**Q2. How do Server Components improve performance?**

**A.** Their code and dependencies are never sent to the browser, data is fetched close to the database, and HTML arrives already filled with content, so less JavaScript to download, parse and run.

**Q3. How do you reduce JavaScript bundle size?**

**A.** Prefer Server Components, import only what you need, replace heavy libraries (moment with date-fns or Intl), lazy-load with `next/dynamic` or `React.lazy`, remove unused dependencies, and inspect with `@next/bundle-analyzer`.

**Q4. How does Next.js help with third-party scripts?**

**A.** `next/script` with strategies: `beforeInteractive`, `afterInteractive` (default), `lazyOnload`, `worker` (experimental). Analytics and chat widgets should usually use `afterInteractive` or `lazyOnload`.

**Q5. What caching layers exist?**

**A.** Browser cache, CDN/full-route static output, data cache for `fetch` (`revalidate`, tags), request memoization of identical `fetch` calls within a render, and the client-side router cache. Defaults changed between Next.js 14 and 15, so check the version (version-dependent).

**Q6. Tricky interview question**

```jsx
// app/layout.jsx
import { cookies } from 'next/headers';
export default async function Layout({ children }) {
  const theme = (await cookies()).get('theme')?.value;
  return <html data-theme={theme}><body>{children}</body></html>;
}
```
Your marketing pages were static and fast. After adding this layout, they become slow. Why?

**A.** Calling `cookies()` (or `headers()`, `searchParams`) is a dynamic API. Using it in the root layout opts every route under it out of static rendering, so all pages are rendered on the server per request instead of being served from the CDN. TTFB rises and caching is lost. Fixes: read the cookie only in a small Client Component or a component wrapped in `<Suspense>`, apply the theme with a tiny inline script/CSS, or use Partial Prerendering (experimental, version-dependent) so the static shell stays static while the dynamic part streams in.

## [188. Next.js Deployment (Vercel/AWS)](../08-nextjs/188-nextjs-deployment.md)

**Q1. How do you deploy a Next.js app to Vercel?**

**A.** Push the code to GitHub, import the repo in Vercel, set environment variables and click deploy. Vercel detects Next.js, runs `next build`, puts static assets on its CDN and runs dynamic routes as serverless or edge functions. Every Pull Request gets a preview URL and every merge to the main branch gets a production deployment.

**Q2. What is the difference between `next start`, `output: 'standalone'` and `output: 'export'`?**

**A.** `next start` runs the production server using the full `node_modules`. `standalone` copies only the files needed into `.next/standalone` with a small `server.js`, which makes Docker images small. `export` produces only static HTML/CSS/JS with no server, so server features (Server Actions, middleware, ISR, cookies) are unavailable.

**Q3. What changes when self-hosting on AWS compared to Vercel?**

**A.** You own the infrastructure: build the Docker image, run it on ECS/EC2, put an Application Load Balancer and CloudFront in front, handle HTTPS, logs, autoscaling and a shared cache for ISR across instances. On Vercel these are handled for you.

**Q4. What is a preview deployment and why is it useful?**

**A.** A unique deployment created for every branch or Pull Request. Developers, designers and QA can test changes on a real URL before merging, which catches bugs early and makes review easier.

**Q5. How do you roll back a bad release?**

**A.** On Vercel, promote a previous deployment to production in one click, since old deployments are kept immutable. On AWS, redeploy the previous Docker image tag to the ECS service. This is why you should tag images with the Git commit hash and never rely on `latest`.

**Q6. Tricky interview question**

```jsx
// next.config.js
module.exports = { output: 'export' };

// app/page.jsx
export default async function Page() {
  const data = await fetch('https://api.example.com/price', { cache: 'no-store' }).then(r => r.json());
  return <p>{data.price}</p>;
}
```

**A.** With `output: 'export'` the page is rendered once at build time into static HTML. The `fetch` runs during `next build`, not for each visitor, so the price is frozen at the moment of the build. `cache: 'no-store'` would normally make the page dynamic, but a dynamic page cannot be exported, so the build is expected to fail with an error (exact message is version-dependent). If you need fresh prices, either fetch on the client (for example with TanStack Query) or deploy with a server and use dynamic rendering or ISR.

## [189. Next.js Environment Variables](../08-nextjs/189-nextjs-environment-variables.md)

**Q1. Which environment variables are available in the browser in Next.js?**

**A.** Only those whose names start with `NEXT_PUBLIC_`. Next.js replaces them with their string values at build time. All other variables exist only on the server.

**Q2. What is the order of `.env` files?**

**A.** Real environment variables win first. Then `.env.$(NODE_ENV).local`, `.env.local` (skipped when `NODE_ENV` is `test`), `.env.$(NODE_ENV)`, and finally `.env`. The first place a variable is found is used.

**Q3. Why can `NEXT_PUBLIC_` values be wrong after you change them in the dashboard?**

**A.** They are inlined into the JavaScript during `next build`. Changing the dashboard value does not change the already built bundle, so a new build is required.

**Q4. How do you keep secrets safe in a Next.js app?**

**A.** Never use the `NEXT_PUBLIC_` prefix for them, read them only in Server Components, route handlers or Server Actions, store them in the hosting platform's secret store, do not commit `.env.local`, and import `server-only` in modules that handle secrets so a client import fails the build.

**Q5. How do you use different settings for staging and production?**

**A.** Set different values for the same variable names in each environment (Vercel has Development, Preview and Production scopes), or use `.env.production` for non-secret defaults. The code stays identical.

**Q6. Tricky interview question**

```jsx
// .env.local:  API_KEY=abc123

'use client';
export default function Widget() {
  console.log(process.env.API_KEY);          // what prints?
  return <p>{String(process.env.API_KEY)}</p>;
}
```

**A.** It prints `undefined` in the browser and the page shows `undefined`. `API_KEY` has no `NEXT_PUBLIC_` prefix, so Next.js does not inline it into client JavaScript. This is a safety feature: a secret never leaks by accident. During server-side rendering of this Client Component the value may exist in Node, which can cause confusing differences between server and browser output (a hydration mismatch). The fix is to read the secret in a Server Component or route handler and pass only the needed safe result as props.

## [190. Next.js Caching Strategies](../08-nextjs/190-nextjs-caching-strategies.md)

**Q1. What are the caching layers in the Next.js App Router?**

**A.** Request Memoization (dedupes identical fetches during one render), Data Cache (server-side fetch results across requests), Full Route Cache (rendered HTML and RSC payload for static routes) and Router Cache (client-side route payloads in the browser). They work at different places and have different lifetimes.

**Q2. What is the difference between `revalidate` and `revalidateTag` / `revalidatePath`?**

**A.** `revalidate` is time-based: after N seconds the next request triggers a refresh (stale-while-revalidate). `revalidateTag` and `revalidatePath` are on-demand: you call them after a mutation, so cached data refreshes immediately and you do not wait for the timer.

**Q3. How do you stop Next.js from caching a request?**

**A.** Use `fetch(url, { cache: 'no-store' })`, set `export const dynamic = 'force-dynamic'` on the route, or use dynamic APIs such as `cookies()`, `headers()` and `searchParams`, which make the route render per request.

**Q4. What changed about caching defaults from Next.js 14 to 15?**

**A.** In 14, `fetch` and GET route handlers were cached by default and the client Router Cache kept pages for some time. In 15, `fetch` and GET route handlers are not cached by default and page segments are not reused by default in the Router Cache. You now opt in explicitly. (Later versions introduce `use cache`; version-dependent.)

**Q5. What is stale-while-revalidate in Next.js ISR?**

**A.** When the `revalidate` time has passed, the next visitor still gets the old (stale) page instantly, and Next.js regenerates the page in the background. The following visitor gets the fresh page. Users never wait for the rebuild.

**Q6. Tricky interview question**

```jsx
// app/page.jsx  (Next.js 15)
export default async function Page() {
  const a = await fetch('https://api.example.com/time');                        // call A
  const b = await fetch('https://api.example.com/time', { cache: 'no-store' }); // call B
  const t1 = (await a.json()).now;
  const t2 = (await b.json()).now;
  return <p>{t1} / {t2}</p>;
}
```

**A.** The page is dynamic because call B uses `no-store`, so it renders per request. In Next.js 15, call A has no cache option, so it is also fetched fresh. Both timestamps are close but come from two separate requests, because request memoization only merges calls with identical URL **and** options, and these options differ. In Next.js 14, call A would have been stored in the Data Cache (`force-cache` default) and could return an old timestamp for a long time, while B is always fresh, so `t1` and `t2` would differ a lot. This is exactly why you should set cache behavior explicitly.
