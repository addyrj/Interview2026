# Frontend System Design Q&A

## Important scenario Q&A

**Q. A dashboard streams rapidly but operator actions become sluggish. What would you redesign?**

**A.** Separate acquisition from render cadence, coalesce chart updates and reserve responsiveness for commands and alarms. Profile real interaction latency.

## [F01. Frontend System Design Framework (RADIO)](../07-Frontend-System-Design/F01-Frontend-System-Design-Framework-RADIO.md)

**Q1. How do you approach a frontend system design interview?**

**A.** Follow a structure like RADIO. Clarify requirements (functional flows, platforms, scale, performance and accessibility targets, SEO, offline and real-time needs, out-of-scope items). Sketch the architecture (network layer, data/cache layer, controllers/hooks, view components, cross-cutting concerns, rendering strategy). Define the client data model and state categories, then the interfaces (APIs, real-time channels, component contracts). Spend most of the time on the deep dives that matter for this product (performance, network resilience, UX states, a11y, i18n, security, offline, observability), discussing trade-offs.

**Q2. What's different between frontend and backend system design?**

**A.** Backend design focuses on scalability, data storage, consistency and distributed systems for many users at once. Frontend design focuses on one user's device: rendering performance, network efficiency on unreliable connections, state management and caching on the client, UX states (loading, error, empty, optimistic), accessibility, internationalization, browser and device constraints (low-end phones, memory), security in the browser (XSS), and how the client contract shapes the API. Both need good API design and trade-off reasoning.

**Q3. What non-functional requirements would you ask about for a news feed?**

**A.** Target devices and networks (low-end Android, 3G or 4G), performance budgets (LCP, INP, scroll at 60 fps, bundle size), expected item volume and update frequency (real-time?), SEO needs, offline or flaky network support, accessibility level (WCAG AA, screen readers, keyboard), supported locales and RTL, browser support, privacy and security constraints, analytics and experimentation needs, and whether it runs on web, native or both.

**Q4. How do you decide what to deep dive into?**

**A.** Pick the areas with the highest risk or impact for that product, and mention the rest briefly. Feeds and tables: virtualization, pagination, image loading, optimistic updates. Autocomplete: debouncing, caching, race conditions, keyboard a11y. Chat: real-time transport, ordering, offline queue. Editors: conflict resolution (OT/CRDT), performance of large documents. Checkout: correctness, security, validation, payment SDK integration. Ask the interviewer which areas interest them.

**Q5. How do you show "senior" thinking in a frontend design round?**

**A.** Drive the conversation with clarifying questions and explicit assumptions. Separate concerns cleanly (network, cache, state, view). Reason about data flow and state ownership, quantify performance budgets, and consider real users (slow devices, networks, screen readers, Indian languages). Design APIs that serve the UI (pagination, batching, error formats), address failure modes (retries, offline, partial data), security (XSS, CSP, token storage), observability (RUM, error tracking) and testing, and articulate trade-offs and alternatives.

## [F02. How the Browser Renders a Page (Critical Rendering Path)](../07-Frontend-System-Design/F02-How-Browser-Renders-Critical-Rendering-Path.md)

**Q1. Explain the critical rendering path.**

**A.** The browser parses HTML into the DOM and CSS into the CSSOM, and executes JavaScript, which may block parsing and modify both. It combines the visible DOM and computed styles into the render tree, runs layout to compute geometry, paints pixels into layers, and composites the layers on the GPU to display the frame. CSS is render-blocking and classic scripts are parser-blocking, so optimizing means minimizing, deferring or inlining critical resources so meaningful content paints quickly.

**Q2. What's the difference between async and defer on script tags?**

**A.** Both download in parallel without blocking HTML parsing. `defer` executes after parsing completes, in document order, before DOMContentLoaded, so it's ideal for app scripts that need the DOM and ordering. `async` executes as soon as the script downloads, possibly mid-parse and in any order, so it suits independent third-party scripts like analytics. Module scripts are deferred by default. Plain scripts block parsing.

**Q3. What is a reflow (layout) vs repaint, and how do you minimize them?**

**A.** Reflow recalculates element geometry when layout-affecting properties change (size, position, fonts, DOM structure). It's expensive and can cascade to descendants and siblings. Repaint redraws pixels when visual properties change without affecting layout (color, background). Minimize both by batching DOM reads and writes (avoid layout thrashing), animating `transform` and `opacity` (compositor-only), avoiding inline style changes in loops, reducing DOM size, using `content-visibility`, and reserving space for dynamic content.

**Q4. How do you improve time to first paint for a content site?**

**A.** Server-render or statically generate HTML so content arrives in the first response. Inline critical CSS and load the rest asynchronously. Defer non-critical JavaScript and reduce bundle size. Preconnect to required origins and preload the LCP image and key fonts. Use a CDN with HTTP/2 or HTTP/3 and compression. Optimize images (correct dimensions, modern formats, priority hint for the hero) and use `font-display: swap` with subsetted fonts.

**Q5. Why does a long JavaScript task hurt user experience?**

**A.** The browser's main thread handles JavaScript, style, layout, paint and input events. A task longer than about 50 ms blocks the thread, so taps, clicks and scrolls wait, which makes the page feel unresponsive (poor INP) and drops frames below 60 fps (jank). Split long work into smaller chunks that yield to the event loop, move heavy computation to Web Workers, defer non-urgent work (requestIdleCallback), reduce hydration cost (server components, partial hydration), and virtualize big lists.

## [F03. Rendering Patterns — CSR vs SSR vs SSG vs ISR](../07-Frontend-System-Design/F03-Rendering-Patterns-CSR-SSR-SSG-ISR.md)

**Q1. Compare CSR, SSR, SSG and ISR.**

**A.** CSR renders in the browser after downloading JS. It's cheap to host and highly interactive, but has a slow first paint and weaker SEO, so it fits authenticated apps and dashboards. SSR renders HTML per request on the server, giving fast content and SEO for dynamic or personalized pages, at the cost of server load and a hydration delay. SSG pre-renders at build time and serves from a CDN, the fastest and cheapest option, but data is only as fresh as the last build, so it fits docs and marketing. ISR is static pages regenerated periodically or on demand in the background, which gives static speed with fresh-enough data for large catalogs.

**Q2. What is hydration and what problems does it cause?**

**A.** After server-rendered HTML is displayed, the client downloads the JavaScript for the same components, re-executes them to rebuild the virtual tree and attaches event handlers, which makes the page interactive. Problems: a delay between visible and interactive (heavy JS, poor INP or TTI), duplicated work (render twice), and hydration mismatch bugs when server and client output differ. Mitigations: ship less JS (Server Components, islands), selective or streaming hydration, code splitting, and deterministic rendering.

**Q3. Which rendering strategy would you choose for an e-commerce site?**

**A.** Mix per route. The home page and product and category pages use SSG or ISR (with on-demand revalidation when prices or stock change) for SEO and fast loads, with personalized and volatile bits (recommendations, live stock, cart count) fetched client-side or streamed. Search results use SSR or ISR for SEO landing pages and CSR for interactive filtering. Cart, checkout and account pages are dynamic SSR or CSR, never publicly cached. Admin uses a CSR SPA.

**Q4. How does ISR work under the hood?**

**A.** A page is generated at build time or on first request and cached (CDN or server). For requests after the revalidation window, the cached stale page is served immediately while a background regeneration fetches fresh data and re-renders. Once done, the cache is replaced and later visitors see the new version (stale-while-revalidate for HTML). On-demand revalidation (`revalidateTag`/`revalidatePath`) invalidates specific pages when data changes, typically triggered by a webhook from the CMS or backend.

**Q5. When is SSR a bad idea?**

**A.** For highly interactive apps behind login where SEO doesn't matter (dashboards, editors), where SSR adds server cost and complexity without much benefit. For pages whose data is slow to fetch, where SSR delays TTFB unless you stream. Under extreme traffic for content that could be static or cached (use SSG/ISR plus a CDN). And when the team can't handle server infrastructure and hydration pitfalls. Also, edge SSR far from the database can increase latency.

## [F04. React Server Components + Streaming (Next.js App Router)](../07-Frontend-System-Design/F04-React-Server-Components-Streaming.md)

**Q1. What are React Server Components and how do they differ from SSR?**

**A.** RSCs are components that execute only on the server and never ship their code to the client. Their output is serialized into an RSC payload that the client merges into the tree. SSR is about producing HTML on the server for the first load, but with classic SSR every component's JS still ships and hydrates. With RSC, server components contribute zero client JS, and only Client Components hydrate. They're complementary: Next.js SSRs both kinds to HTML for the first paint, and RSC reduces the bundle and hydration cost and also powers client navigations via payload fetches.

**Q2. How do you decide what should be a Server vs a Client Component?**

**A.** Default to Server Components for anything non-interactive: data fetching, layout, text, lists, markdown, anything using secrets or heavy libraries. Use Client Components only where you need state, effects, event handlers, browser APIs or client-only libraries (carousels, forms with live validation, maps). Push the `'use client'` boundary down to the smallest leaf components, and pass Server Components as children into client wrappers when needed.

**Q3. How does streaming SSR improve performance?**

**A.** Instead of waiting for all data before sending any HTML, the server immediately flushes the shell and fast sections, then streams HTML for each `<Suspense>` boundary as its data resolves, replacing the fallback in place. This improves TTFB, FCP and often LCP, because users see and can interact with the page while slow parts load. Selective hydration lets React prioritize hydrating the parts the user interacts with.

**Q4. What are Server Actions and what are their risks?**

**A.** Functions marked `'use server'` that the client can invoke (via form actions or calls). The framework handles the HTTP request and serialization, and they can revalidate cached data so the UI refreshes. They reduce API boilerplate and support progressive enhancement for forms. Risks: they're publicly reachable endpoints, so you must authenticate, authorize and validate inputs, and handle idempotency and rate limiting. They also couple the frontend to the server code, so a separate public API may still be needed for mobile apps.

**Q5. What pitfalls exist with RSC?**

**A.** Marking high-level components `'use client'` accidentally pulls large trees into the bundle. Sequential awaits create server-side waterfalls. Non-serializable props cause errors. Leaking server-only code is a risk (use `server-only`). Caching semantics are confusing and changed across Next.js versions (stale data or unexpected dynamic rendering). Third-party libraries that assume a browser need client wrappers. There's also a mental-model shift for teams, and debugging spans both server and client.

## [F05. Core Web Vitals (LCP, INP, CLS)](../07-Frontend-System-Design/F05-Core-Web-Vitals-LCP-INP-CLS.md)

**Q1. What are Core Web Vitals and their thresholds?**

**A.** LCP measures loading: time to render the largest visible content element, good ≤ 2.5 s. INP measures responsiveness: latency from user interactions to the next paint across the visit, good ≤ 200 ms (it replaced FID in 2024). CLS measures visual stability: the largest burst of unexpected layout shifts, good ≤ 0.1. They're assessed at the 75th percentile of real-user page loads, separately for mobile and desktop.

**Q2. How would you improve a poor LCP?**

**A.** Break LCP into TTFB, load delay, load time and render delay, then fix the biggest piece. TTFB: CDN, caching (SSG/ISR), faster backend. Load delay: make the LCP image discoverable in HTML, preload it with `fetchpriority=high`, and don't lazy-load it. Load time: right-sized responsive images in AVIF/WebP from a CDN. Render delay: remove render-blocking CSS and JS, server-render the hero instead of client-rendering it, and handle fonts with swap and preload.

**Q3. What causes poor INP and how do you fix it?**

**A.** Long main-thread tasks (heavy hydration, third-party scripts, large re-renders, expensive event handlers, big DOM updates) delay processing and painting after input. Fixes: break up long tasks and yield to the main thread, make handlers do minimal work and give instant visual feedback, defer non-urgent updates with `startTransition`/`useDeferredValue`, memoize and colocate state to shrink re-renders, virtualize long lists, move compute to Web Workers, reduce JS and hydration (RSC, code splitting), and audit third-party scripts.

**Q4. How do you prevent layout shifts?**

**A.** Always reserve space for media and embeds with width/height attributes or `aspect-ratio`. Reserve fixed slots for ads and late content. Never insert content above existing content unless in response to user interaction (use overlays or append below). Use `transform` animations instead of animating layout properties. Handle web fonts with preload, `font-display`, and metric-compatible fallbacks (`size-adjust`) so text doesn't reflow.

**Q5. What's the difference between lab and field data, and which do you trust?**

**A.** Lab data (Lighthouse, WebPageTest) runs synthetic tests in a controlled environment. It's reproducible and great for debugging and CI budgets, but it simulates one device and network and can't truly measure INP (it uses TBT as a proxy). Field data (RUM, CrUX) comes from real users across devices, networks and interactions, and reflects actual experience, including in Search ranking. Use lab data to diagnose and prevent regressions, and field data to set priorities and confirm improvements.

## [F06. Bundling, Code Splitting + Lazy Loading](../07-Frontend-System-Design/F06-Bundling-Code-Splitting-Lazy-Loading.md)

**Q1. What is code splitting and how would you apply it?**

**A.** Code splitting breaks the application bundle into smaller chunks loaded on demand, so users download only what the current view needs. Apply it per route first (the biggest win), then to heavy or rarely used components (charts, editors, maps, modals), interaction-triggered features (load on click) and below-the-fold sections (load on visibility). Keep stable vendor chunks for caching. Combine with prefetching on hover, idle or in-viewport links so navigation stays instant, and show skeletons with reserved space.

**Q2. What is tree shaking and why might it not work?**

**A.** Tree shaking is dead-code elimination based on static ES module imports and exports: unused exports are dropped from the bundle. It fails with CommonJS modules (dynamic `require`), libraries with side effects not marked `sideEffects: false`, importing whole namespaces or default-exported objects, some barrel-file re-export patterns, and code with dynamic property access. Prefer ESM libraries with per-function imports and verify with a bundle analyzer.

**Q3. Lazy loading can make interactions slower. How do you avoid that?**

**A.** Prefetch likely-needed chunks during idle time, on hover, touchstart or focus, or when links enter the viewport. Preload critical resources for the current page. Keep chunks reasonably sized (not hundreds of tiny ones). Show immediate feedback (skeletons, optimistic UI). Cache chunks with immutable hashed URLs (plus a service worker for repeat visits). Don't lazy-load above-the-fold content or the LCP element.

**Q4. How do you investigate a large bundle?**

**A.** Run a bundle analyzer (webpack-bundle-analyzer, @next/bundle-analyzer, rollup-plugin-visualizer, source-map-explorer) to see what's in each chunk. Look for duplicate libraries and versions, large dependencies (moment, lodash, chart libraries, icon packs imported wholesale), polyfills for modern browsers, and code that should be split by route or lazily loaded. Replace or trim heavy dependencies, enforce budgets in CI, and check bundle cost before adding packages.

**Q5. How do caching and hashing work for bundles, and what breaks after a deploy?**

**A.** Output files get content hashes in their names, so they can be served with long-lived `immutable` caching, while the HTML (or manifest) that references them is revalidated on each load. Only changed chunks get new hashes, so users re-download just those. After a deploy, a user with old HTML may request an old chunk that no longer exists, producing a ChunkLoadError. Mitigate by keeping previous assets available for a while (immutable asset storage on a CDN), and by catching the error to reload or retry.

## [F07. Browser Caching (Cache-Control, ETag)](../07-Frontend-System-Design/F07-Browser-Caching-Cache-Control-ETag.md)

**Q1. What's the difference between `no-cache` and `no-store`?**

**A.** `no-cache` allows caches to store the response but requires revalidation with the origin (using ETag or Last-Modified) before every reuse, which often yields a cheap 304. `no-store` forbids storing the response anywhere, so it must be fetched fully every time. Use `no-cache` for HTML and personalized data that changes, and `no-store` for sensitive data like banking, payments or PII.

**Q2. How would you cache a React/Next.js app's assets and HTML?**

**A.** Hashed static assets (JS chunks, CSS, fonts, versioned images) get `public, max-age=31536000, immutable`, because a new build produces new filenames. The HTML gets `no-cache` (revalidate with ETag) or a short CDN `s-maxage` with `stale-while-revalidate` for public pages, so users get new deploys immediately. Personalized pages and APIs get `private`. Keep old hashed assets available after deploys to avoid chunk-load errors.

**Q3. How do ETags work?**

**A.** The server sends an `ETag` header, an opaque identifier for that version of the resource (often a hash or version). When the cached copy goes stale, the browser sends `If-None-Match` with that ETag. If the resource is unchanged, the server responds `304 Not Modified` with no body, saving bandwidth and parsing, and the cached copy is reused. Otherwise it returns 200 with the new body and ETag. ETags must be consistent across servers. They're also used with `If-Match` for optimistic concurrency on updates.

**Q4. What is `stale-while-revalidate` and when is it useful?**

**A.** It allows a cache to serve a stale response immediately for a window after expiry while fetching a fresh one in the background, so the next request gets updated data. It gives users instant responses with eventual freshness. It's ideal for public catalog data, CDN-served HTML for content pages, avatars, and configs where a few seconds or minutes of staleness is acceptable. React Query and SWR apply the same idea on the client.

**Q5. What caching mistakes can cause bugs or security issues?**

**A.** Long-caching non-hashed URLs (users stuck on old JS or HTML). Caching HTML too long after deploys. Caching personalized or authenticated responses as `public` on a CDN, which leaks data to other users. Forgetting `Vary` for content negotiation (wrong language or encoding served). Inconsistent ETags across servers (no 304s). Using `no-store` everywhere (slow, no bfcache). Not invalidating CDN entries for changed non-hashed resources.

## [F08. Service Workers + PWA + Offline](../07-Frontend-System-Design/F08-Service-Workers-PWA-Offline.md)

**Q1. What is a service worker and what can it do?**

**A.** It's a background script, separate from the page, that acts as a programmable network proxy for its scope. It intercepts fetch requests and can respond from Cache Storage, the network or a combination, which enables offline support, instant app-shell loads and custom caching strategies. It also handles push notifications, background sync and messages from pages. It has no DOM access, can be terminated when idle (so state goes in IndexedDB or caches), and requires HTTPS.

**Q2. Which caching strategy would you use for different resources?**

**A.** Hashed static assets and fonts: cache-first or precache. HTML navigations and fresh data such as order status: network-first with a timeout and an offline fallback. Semi-static API data (menus, catalog, avatars): stale-while-revalidate. Payments, auth and other sensitive or non-idempotent requests: network-only, with failed POSTs optionally queued via background sync and idempotency keys. Add expiration limits to runtime caches.

**Q3. How do you handle service worker updates safely?**

**A.** Serve `sw.js` with no-cache so the browser detects new versions. Version cache names and clean up old caches in `activate`. Let the new worker wait, notify the user that a new version is available, and on confirmation send SKIP_WAITING and reload, which avoids mixing old pages with new assets. Avoid calling `skipWaiting` blindly. Have a kill-switch plan (deploy a no-op SW that unregisters) for bad releases.

**Q4. How would you make a chat or ordering web app work offline?**

**A.** Precache the app shell. Cache recent conversations or menus in IndexedDB and render them instantly. Treat writes optimistically: put them in an IndexedDB outbox with client-generated IDs and show a pending state. Retry via background sync or the online event, using idempotency keys so retries don't duplicate. Reconcile with server responses (ordering, conflicts). Show clear offline and online indicators, and make sure payment flows need connectivity.

**Q5. PWA vs native app — when would you choose each?**

**A.** A PWA fits broad reach without installs, small size, instant updates, SEO and shareable URLs, and users on low-storage devices or occasional use (e.g., a lite version for emerging markets). Native fits deep device integration (background location, Bluetooth, advanced camera), best performance and smooth animations, reliable background processing and push on all platforms, app-store presence, and payments or wallet integrations. Many companies run both: a native app for power users and a PWA or lite web app for the long tail.

## [F09. State Management (Local vs Global vs Server State)](../07-Frontend-System-Design/F09-State-Management-Local-Global-Server.md)

**Q1. How do you decide where state should live?**

**A.** Classify it. Server-owned data goes in a server-state cache like React Query, not a global store. Shareable or bookmarkable view state (filters, search, pagination) goes in the URL. Form inputs go in a form library or local state. State used by one component, or a small subtree, stays local and is lifted to the nearest common parent. Truly app-wide client state (auth user, theme, cart UI, toasts) goes in Context (if it rarely changes) or a store like Zustand or Redux (if it changes often). Persist only what must survive restarts, and derive computed values instead of storing them.

**Q2. Why shouldn't you put API data in Redux by default?**

**A.** Server data needs caching, deduplication, background refetching, staleness rules, pagination, retries, invalidation after mutations, optimistic updates and race-condition handling. Writing that manually in reducers and thunks is a lot of error-prone boilerplate. Server-state libraries (React Query, SWR, Apollo, RTK Query) solve it declaratively. Redux or Zustand then hold only true client state, which keeps the store small and simple.

**Q3. What are the performance pitfalls of React Context?**

**A.** When a provider's value changes (including a new object identity on every render), every component consuming that context re-renders, even if it only uses an unrelated field. A single big context with frequently changing data can re-render the whole app. Mitigate by splitting contexts by concern and update frequency, memoizing provider values, keeping fast-changing state in stores with selector-based subscriptions (Zustand, Redux, `useSyncExternalStore`), and colocating state lower in the tree.

**Q4. How do you avoid inconsistent duplicated state?**

**A.** Keep a single source of truth for each piece of data. Derive values (totals, counts, filtered lists) with selectors or `useMemo` instead of storing copies. Normalize entities by ID so an update is reflected everywhere. Read server data from the shared query cache (the same query key) rather than copying it into local state. Synchronize to the URL rather than mirroring it in state. After mutations, invalidate or update the cache instead of patching multiple stores.

**Q5. When would you use a state machine?**

**A.** For flows with many states, transitions and edge cases where boolean flags create impossible combinations: checkout and payment, multi-step onboarding, file upload with pause, resume and retry, video calls, and auth flows. Modeling explicit states and allowed transitions (XState or a reducer with a discriminated union) makes behaviour predictable and testable, and makes it easy to render the correct UI for each state.

## [F10. Data Fetching + Server State (React Query / SWR)](../07-Frontend-System-Design/F10-Data-Fetching-Server-State-React-Query.md)

**Q1. What's the difference between server state and client state?**

**A.** Client (UI) state is owned by the app: modal open, form input, selected tab. It's synchronous and fully controlled. Server state is owned by the backend and the client holds a cached snapshot. It's async, shared, can be changed by other users or processes, and becomes stale. It needs fetching, caching, deduplication, refetching, pagination, invalidation and error handling, which is why dedicated libraries like React Query or SWR handle it rather than Redux or Context.

**Q2. Explain staleTime vs gcTime in React Query.**

**A.** `staleTime` is how long fetched data counts as fresh. During that window, new mounts or focus events don't refetch. After it, data is stale: still shown, but refetched in the background on triggers. `gcTime` (formerly cacheTime) is how long an unused query (no subscribed components) stays in memory before being garbage-collected. Tune `staleTime` per data type: high for catalogs, low or polling for live data.

**Q3. How do optimistic updates work and when shouldn't you use them?**

**A.** Before the server responds, cancel in-flight fetches for the affected key, snapshot the current cached data and write the expected new state into the cache so the UI updates instantly. On error, roll back to the snapshot and notify the user. On settle, invalidate to resync with the server. Use them for frequent, low-risk, likely-to-succeed actions (likes, toggles, cart quantity, reordering). Avoid them, or show a pending state instead, for high-stakes or likely-to-fail operations like payments, placing orders and irreversible actions.

**Q4. How do you prevent race conditions in data fetching?**

**A.** Tie each request to a unique key (all params in the query key) so components render only data for the current key. Pass AbortSignal to cancel outdated requests. With manual code, use an `ignore` flag or AbortController in the effect cleanup and compare request IDs before setting state. Debounce rapid inputs like search. Libraries like React Query handle most of this by default.

**Q5. How do you keep cached data in sync after a mutation?**

**A.** Options, in order of simplicity: invalidate the affected queries (`invalidateQueries` by key prefix) to refetch the server truth; directly update the cache with the mutation response (`setQueryData`) to avoid an extra request; use optimistic updates with rollback for instant feedback; or use a normalized cache (Apollo/Relay) where returning the updated entity updates every view. For real-time collaboration, push events (WebSocket/SSE) that update or invalidate the cache.

## [F11. API Layer for Frontend (REST vs GraphQL vs BFF)](../07-Frontend-System-Design/F11-API-Layer-Frontend-REST-GraphQL-BFF.md)

**Q1. REST vs GraphQL for a frontend — how do you choose?**

**A.** REST suits simple, resource-oriented, cache-friendly APIs (CDN, ETag), public APIs and teams wanting minimal infrastructure. Its downsides are over-fetching, under-fetching and multiple round trips for complex screens. GraphQL suits complex nested UIs with many clients and rapid UI iteration: the client requests exactly what it needs in one round trip, with a strongly typed schema and codegen. The costs are server complexity (resolvers, N+1 with DataLoader, query cost limits, auth per field) and harder HTTP caching (persisted queries help). A BFF is a middle path: tailored REST endpoints per screen or client.

**Q2. What is a BFF and why use one?**

**A.** A Backend-for-Frontend is a thin server owned by the frontend team for a specific client (web, iOS/Android, TV). It aggregates and transforms data from many microservices into screen-shaped responses, runs calls in parallel with timeouts and fallbacks, handles client-specific concerns (auth/session, image sizing, feature flags, versioning for old app versions) and hides internal service changes. It cuts round trips on high-latency mobile networks and lets each client evolve independently. The costs are another service to run and possible duplicated logic across BFFs.

**Q3. What should a client-side API layer handle?**

**A.** A single configured HTTP client with base URL and timeouts, auth header injection and token refresh with single-flight on 401s, retries with exponential backoff and jitter for idempotent requests only, error normalization into a consistent shape, request IDs for tracing, cancellation via AbortSignal, typed request and response models (OpenAPI or GraphQL codegen, with runtime validation at critical boundaries), and app-version headers for compatibility. Components never call fetch directly; they use hooks built on this layer.

**Q4. How do you design APIs so old mobile app versions don't break?**

**A.** Make additive, backward-compatible changes only: add optional fields, never remove or rename fields or change types in place. Version breaking changes (`/v2` or a GraphQL deprecation lifecycle) and keep old versions until usage drops. Clients should ignore unknown fields and widget types, and the server should provide defaults for missing request fields. Send an app version header so the server can tailor responses or require upgrades (426 or a force-update config). Use contract tests between client and server.

**Q5. How do you reduce the number of requests a screen makes?**

**A.** Aggregate with a BFF or GraphQL so one request returns all screen data. Batch endpoints for many IDs. Include related resources (expand/include). Prefetch likely-next data (on hover or in-viewport) and cache aggressively on the client (React Query staleTime) and HTTP layer. Deduplicate identical requests. Use HTTP/2 multiplexing when multiple requests are unavoidable. Lazy-load below-the-fold widget data.

## [F12. Pagination, Infinite Scroll + Virtualization](../07-Frontend-System-Design/F12-Pagination-Infinite-Scroll-Virtualization.md)

**Q1. Infinite scroll vs pagination — how do you choose?**

**A.** Infinite scroll suits continuous, discovery-style consumption (social feeds, reels, image galleries) where users rarely need a specific position. Pagination suits goal-oriented tasks where users compare, return to or jump to positions (search results, admin tables, SEO listings), and it keeps footers reachable and URLs shareable. "Load more" is a good middle ground. Whichever you choose, use cursor-based API pagination for live data, preserve scroll position on back, and provide accessible controls.

**Q2. What is list virtualization and how does it work?**

**A.** Virtualization renders only items in or near the viewport instead of the whole list. A container with the full computed height preserves the scrollbar. On scroll, the library computes the visible index range from the scroll offset and item sizes (fixed or measured), renders those items absolutely positioned (translateY), and recycles or unmounts the rest, with an overscan buffer to avoid blank flashes. This keeps DOM size, memory and render cost constant regardless of list length.

**Q3. Why use cursor pagination for feeds?**

**A.** With offset pagination, inserting new items at the top shifts all offsets, so the next page returns duplicates and deletions cause skipped items. Deep offsets are also slow (the DB scans and discards rows). Cursor or keyset pagination uses the last seen sort key (e.g., `created_at, id`) to fetch the next items with an indexed range query, which stays stable under concurrent writes and is fast at any depth. The downside: you can't jump to an arbitrary page number.

**Q4. How do you implement infinite scroll robustly?**

**A.** Use an IntersectionObserver on a sentinel near the end with a generous `rootMargin` so the next page is prefetched. Guard against duplicate fetches (in-flight flag) and stop when there's no next cursor. Show skeletons while loading and an inline retry on errors. Dedupe items by ID. Virtualize when lists grow long. Cache pages and restore the scroll position on back navigation. Provide crawlable paginated URLs for SEO and a "Load more" fallback for accessibility. Handle new items arriving at the top with a "new posts" indicator rather than shifting content.

**Q5. What are the downsides of virtualization?**

**A.** Off-screen items aren't in the DOM, so browser find-in-page, some screen-reader navigation and SEO can't see them. Variable-height items need measurement, which can cause scroll jumps if estimates are off. Scroll restoration and anchoring (chat apps that load older messages) are trickier. Complex layouts (sticky headers, grids, drag and drop) need extra work. It adds complexity that isn't needed for lists under a few hundred items.

## [F13. Real-Time on Frontend (Polling vs SSE vs WebSocket)](../07-Frontend-System-Design/F13-Real-Time-Frontend-Polling-SSE-WebSocket.md)

**Q1. Compare polling, long polling, SSE and WebSockets.**

**A.** Short polling repeatedly requests at intervals. It's simplest and works everywhere, but latency is bounded by the interval and most requests are wasted. Long polling holds the request until data is available, which gives near real-time over plain HTTP at the cost of held connections and reconnect logic. SSE is a one-way server-to-client stream over HTTP with built-in reconnection and `Last-Event-ID`, ideal for notifications, feeds, status and LLM streaming. WebSockets are full-duplex persistent connections with the lowest latency for bidirectional high-frequency messaging (chat, games, collaboration), but you must handle heartbeats, reconnects and scaling yourself.

**Q2. How do you handle WebSocket disconnections on mobile networks?**

**A.** Detect dead connections with application-level heartbeats. Reconnect with exponential backoff plus jitter. Re-authenticate with a short-lived ticket. Resume by sending the last received sequence or event ID so the server replays missed events, or refetch current state via REST after reconnecting. Queue outgoing messages while offline with client IDs for idempotent retries. Pause the connection when the app is backgrounded and rely on push notifications. Show connection status in the UI.

**Q3. When would you choose SSE over WebSockets?**

**A.** When updates flow only from server to client (notifications, live scores, order tracking, dashboards, AI token streaming). SSE runs over standard HTTP (works with existing auth cookies, proxies, HTTP/2 multiplexing and load balancers), has automatic reconnection and resume via `Last-Event-ID`, and is simpler to implement. Client-to-server actions can use normal HTTP requests. Choose WebSockets for bidirectional, high-frequency or binary messaging.

**Q4. How do real-time updates integrate with client-side caching?**

**A.** Treat socket or SSE events as cache updates. Write them into the server-state cache (`setQueryData` or Apollo cache writes) keyed like the REST queries, using sequence numbers or timestamps to ignore stale or duplicate events, or invalidate queries to refetch. This keeps a single source of truth so every component showing that entity updates consistently. After reconnecting, refetch or replay to fill gaps.

**Q5. Live cricket score for 50 million users — WebSocket or polling?**

**A.** Score updates are infrequent (every few seconds or per ball) and identical for everyone. Short polling a CDN-cached endpoint (`max-age` of a few seconds) is very cost-effective and resilient, because the CDN absorbs the load and the origin sees only a few requests per edge. Millions of persistent WebSockets need large connection-gateway fleets and fan-out infrastructure. SSE or WebSocket is worth it for lower latency or personalized streams (ball-by-ball commentary with interactions), often using pub/sub plus edge fan-out. A hybrid is common.

## [F14. Frontend Security (XSS, CSRF, CSP)](../07-Frontend-System-Design/F14-Frontend-Security-XSS-CSRF-CSP.md)

**Q1. What is XSS and how do you prevent it in a React app?**

**A.** XSS is injection of attacker-controlled script into pages viewed by others. It can be stored, reflected or DOM-based. React escapes values interpolated in JSX by default, which prevents most cases. Risks remain with `dangerouslySetInnerHTML`, `javascript:` URLs, direct DOM APIs (innerHTML), eval-like functions, third-party libraries and SSR data embedding. Prevent it by never rendering untrusted HTML without sanitization (DOMPurify with an allow-list), validating URL schemes, avoiding dangerous sinks, escaping embedded JSON, and adding a strict CSP (nonces, `strict-dynamic`), Trusted Types and HttpOnly cookies to limit the damage if a bug slips through.

**Q2. Explain CSRF and modern defences.**

**A.** CSRF tricks a logged-in user's browser into sending a state-changing request to your site from another site, relying on automatic cookie attachment. Defences: SameSite cookies (Lax by default blocks cross-site subresource and POST requests; Strict blocks more), anti-CSRF tokens (synchronizer or double-submit) that attackers can't read, verifying `Origin` or `Sec-Fetch-Site`, never using GET for mutations, and re-authentication for critical actions. Bearer tokens in headers aren't vulnerable to CSRF but must be protected from XSS.

**Q3. What is CSP and how would you roll it out?**

**A.** Content Security Policy is a response header that restricts where the page can load scripts, styles, images, frames and connections from, and whether inline scripts or eval are allowed. A strict nonce-based policy (`script-src 'nonce-…' 'strict-dynamic'`, `object-src 'none'`, `base-uri 'self'`, `frame-ancestors`) blocks injected scripts even if XSS exists. Roll it out with `Content-Security-Policy-Report-Only` first, collect violation reports, fix legitimate violations (inline scripts, third parties), then enforce and keep monitoring reports.

**Q4. Where should a web app store auth tokens, from a security perspective?**

**A.** The safest common pattern keeps the refresh token in an HttpOnly, Secure, SameSite cookie, scoped to the refresh path, so JavaScript and XSS can't read it. The short-lived access token is kept in memory (not localStorage) and refreshed silently, with CSRF protections on cookie-authenticated endpoints. Alternatively, a BFF holds tokens server-side and uses a session cookie. localStorage is readable by any script on the origin, so XSS can steal long-lived tokens from it. (Details in F16.)

**Q5. How do you secure third-party scripts on a checkout page?**

**A.** Minimize them: no marketing tags or chat widgets on payment pages. Self-host or pin versions with Subresource Integrity hashes. Restrict with CSP (`script-src`, `connect-src` allow-lists so skimmers can't exfiltrate). Isolate payment input in the provider's iframe (Razorpay, Stripe Elements) so your page never touches card data. Monitor for script changes and CSP reports. Audit vendors and dependencies regularly (npm audit, lockfiles, Dependabot).

## [F15. CORS (Cross-Origin Resource Sharing)](../07-Frontend-System-Design/F15-CORS.md)

**Q1. What is CORS and why does it exist?**

**A.** Browsers enforce the same-origin policy: scripts can't read responses from a different scheme, host or port. That stops malicious sites from reading data from other sites using the victim's cookies. CORS is the mechanism by which a server explicitly allows specific other origins to read its responses, via `Access-Control-Allow-*` headers. It's enforced by the browser to protect users. It doesn't protect the server from non-browser clients, so authentication and authorization are still required.

**Q2. What is a preflight request and when does it happen?**

**A.** It's an automatic `OPTIONS` request the browser sends before a "non-simple" cross-origin request: methods other than GET, HEAD or POST, non-safelisted headers like `Authorization` or custom headers, or a `Content-Type` such as `application/json`. It carries `Access-Control-Request-Method` and `-Headers`. The server must answer with matching `Allow-Methods`, `Allow-Headers` and `Allow-Origin` before the browser sends the real request. `Access-Control-Max-Age` caches the result to avoid an extra round trip on each call.

**Q3. How do you make cross-origin requests with cookies work?**

**A.** The client sets `credentials: 'include'` (fetch) or `withCredentials` (axios). The server responds with `Access-Control-Allow-Origin` set to the exact requesting origin (not `*`), `Access-Control-Allow-Credentials: true` and `Vary: Origin`. The cookies need appropriate SameSite attributes: `SameSite=None; Secure` if the sites are cross-site, while `Lax` works for subdomains of the same site. Validate the origin against an allow-list, never reflect arbitrary origins.

**Q4. Your frontend shows a CORS error. How do you debug it?**

**A.** Open DevTools Network and check whether a preflight `OPTIONS` was sent and what it returned (status and `Access-Control-*` headers). Common causes: the origin isn't in the allow-list (watch for ports, protocol, trailing slashes), the preflight is rejected by auth middleware or gets 404/405, a missing `Allow-Headers` for a custom header, a wildcard origin with credentials, or error responses (500/401) lacking CORS headers (the real error hides behind a CORS message). Also check for a CDN serving cached headers without `Vary: Origin`. The server logs usually show the request arrived.

**Q5. Is CORS a security feature for your API?**

**A.** Not for the API itself. CORS only controls whether browser JavaScript from other origins can read responses, so it protects users' data in their browsers. Attackers can call your API directly with curl or scripts, ignoring CORS. Your API needs proper authentication, authorization, CSRF protection for cookie-based auth, rate limiting and input validation. Misconfigured CORS (reflecting any origin with credentials) can, however, create a vulnerability by letting malicious sites read authenticated responses.

## [F16. Auth on Frontend (Token Storage + Refresh Flow)](../07-Frontend-System-Design/F16-Auth-Frontend-Token-Storage-Refresh.md)

**Q1. Where should a web SPA store JWTs?**

**A.** Avoid localStorage for long-lived tokens, because any XSS or compromised script can read and exfiltrate them. A strong pattern keeps the short-lived access token in memory and the refresh token in an HttpOnly, Secure, SameSite cookie scoped to the refresh endpoint, with rotation and reuse detection. The app silently refreshes on load and on 401. Even better for many apps, a BFF or server session keeps tokens server-side and the browser only holds an HttpOnly session cookie. Cookie-based approaches need CSRF protection.

**Q2. Explain refresh token rotation and reuse detection.**

**A.** Each time a refresh token is used, the server issues a new refresh token and invalidates the old one, tracking them in a family. If an already-used refresh token is presented again, it means two parties hold it (likely theft), so the server revokes the whole family and forces re-login. This limits the window in which a stolen refresh token is useful and detects compromise. Store only hashes of refresh tokens server-side.

**Q3. How do you avoid multiple simultaneous refresh calls?**

**A.** Use single-flight: the first request that hits 401 starts the refresh and stores the promise, and all other failing requests await that same promise, then retry with the new token. Across tabs, coordinate with the Web Locks API or BroadcastChannel so only one tab refreshes and the others receive the result. Refreshing proactively shortly before expiry also reduces bursts of 401s. Without this, rotation can invalidate tokens mid-flight and cause random logouts.

**Q4. How should route protection work in a Next.js app?**

**A.** The authoritative checks happen on the server. Middleware or edge redirects unauthenticated users before rendering, Server Components or route handlers verify the session and permissions for data, and the backend API authorizes every request. Client-side guards and hiding UI elements are only for UX. This avoids flashing protected content and prevents bypass by calling APIs directly. Preserve the destination with a `next` parameter, and validate it to prevent open redirects.

**Q5. How do you implement "log out from all devices"?**

**A.** Server-side, revoke all refresh tokens or sessions for the user (or bump a token-version claim checked on refresh), so no device can get new access tokens. Existing short-lived access tokens expire within minutes, or are immediately rejected if you maintain a denylist or check token versions. Clear cookies on the current device and broadcast logout to other tabs. Offer a session management UI listing devices, and trigger it automatically on password change or suspected compromise.

## [F17. Image + Asset Optimization](../07-Frontend-System-Design/F17-Image-Asset-Optimization.md)

**Q1. How would you optimize images on an e-commerce product listing page?**

**A.** Serve images through an image CDN that resizes and converts on the fly (AVIF/WebP with fallback) with immutable long-cache URLs. Use responsive `srcset`/`sizes` matched to the grid slot and capped DPR. Lazy-load below-the-fold items while giving the first-row or LCP image high priority. Reserve space with dimensions or aspect-ratio and show BlurHash or dominant-colour placeholders. Compress at sensible quality and strip metadata. Virtualize long grids. Precompute dimensions and placeholders at upload time.

**Q2. Why shouldn't you lazy-load the LCP image?**

**A.** Lazy loading delays the request until layout determines the image is in the viewport, and lazy images get low priority, so the largest above-the-fold element loads late and LCP worsens. The LCP image should be in the initial HTML, eagerly loaded with `fetchpriority="high"` (or preloaded if referenced from CSS or JS), properly sized and served from a fast CDN.

**Q3. How do `srcset` and `sizes` work?**

**A.** `srcset` lists candidate image URLs with their intrinsic widths (`400w, 800w, …`). `sizes` tells the browser how wide the image will be displayed at different viewport widths (`(max-width: 600px) 100vw, 400px`) before layout is known. The browser multiplies the slot width by the device pixel ratio and picks the most appropriate candidate, so small screens download small files. `<picture>` with `<source type>` adds format selection or art direction.

**Q4. How do you prevent layout shift from images and fonts?**

**A.** For images, always provide width and height attributes (browsers derive the aspect ratio) or CSS `aspect-ratio`, reserve containers for ads and embeds, and use placeholders. For fonts, use `font-display: swap` or `optional`, preload critical fonts, subset them, and use fallback fonts with metric overrides (`size-adjust`, ascent and descent overrides; `next/font` automates this) so swapping doesn't reflow text.

**Q5. Design the image pipeline for user uploads (e.g., restaurant menu photos).**

**A.** The client uploads directly to object storage using a presigned URL, after client-side resizing to limit size. A storage event triggers a worker that validates file type and size, strips EXIF (privacy), auto-orients, generates multiple widths in AVIF and WebP (or relies on an on-the-fly image CDN), computes BlurHash and dimensions, and stores metadata in the DB. Images are served through a CDN with immutable URLs and long caching. Optionally add moderation (NSFW detection) and a deduplication hash.

## [F18. Accessibility (a11y)](../07-Frontend-System-Design/F18-Accessibility-a11y.md)

**Q1. How do you make a custom dropdown/combobox accessible?**

**A.** Prefer a native `<select>` or a proven accessible library (React Aria, Radix, Headless UI). If building one, follow the WAI-ARIA combobox pattern: the input has `role="combobox"`, `aria-expanded`, `aria-controls` pointing at the listbox and `aria-activedescendant` for the highlighted option; the listbox has `role="listbox"` and options have `role="option"` with `aria-selected`. Support the keyboard (arrows to move, Enter to select, Esc to close, typing to filter, Tab to leave), keep focus on the input, announce result counts with a live region, and ensure contrast and visible focus.

**Q2. What's your a11y checklist for a new feature?**

**A.** Semantic HTML and a heading structure. Accessible names for all controls (labels, alt text, aria-label for icon buttons). Full keyboard operability with visible focus and logical order. Focus management for dialogs and route changes. Colour contrast meeting AA, and no colour-only meaning. Labeled forms with associated, announced errors. Live regions for dynamic updates. Respect for reduced motion. Support for zoom and reflow plus adequate touch targets. Then testing with axe/Lighthouse, keyboard-only use and a real screen reader.

**Q3. When should you use ARIA?**

**A.** Only when native HTML can't express the semantics or state: custom widgets (tabs, comboboxes, tree views), live regions, describing relationships (`aria-describedby`, `aria-controls`) and states (`aria-expanded`, `aria-pressed`, `aria-current`). The first rule of ARIA is to use a native element if one exists, because ARIA doesn't add keyboard behaviour or focusability, and incorrect ARIA can make things worse than none. Follow the WAI-ARIA Authoring Practices patterns.

**Q4. How do you handle accessibility in an infinite scroll feed or SPA?**

**A.** Use `role="feed"` with article items, `aria-busy` while loading, and polite announcements for new content without moving focus. Provide a "Load more" alternative and keyboard paths to skip past the feed (to the footer). Keep focus stable when content is inserted, and restore position on back navigation. In SPAs, on route change update the document title and move focus to the main heading (or announce the new page) so screen-reader users know navigation happened.

**Q5. How do you test accessibility at scale?**

**A.** Combine automated checks (eslint-plugin-jsx-a11y in the editor, jest-axe in unit tests, axe-core in Playwright E2E and Lighthouse CI on PRs) with manual testing (keyboard-only, VoiceOver, NVDA, TalkBack, zoom, contrast tools) on critical flows. Build accessible components into the design system so teams inherit them, add a11y acceptance criteria to tickets, train engineers and designers, run periodic audits, and include users with disabilities in research.

## [F19. Internationalization (i18n)](../07-Frontend-System-Design/F19-Internationalization-i18n.md)

**Q1. What's the difference between i18n and l10n?**

**A.** Internationalization is the engineering work that makes an app adaptable to any locale without code changes: externalized strings, ICU messages for plurals and variables, locale-aware formatting via Intl, flexible layouts, RTL support, Unicode and fonts, locale routing and detection. Localization is producing the locale-specific adaptations: translations, currency, date conventions, imagery, legal text and cultural tweaks for, e.g., `hi-IN` or `ta-IN`. i18n is done once, l10n per locale.

**Q2. How do you handle plurals and variables correctly?**

**A.** Use ICU MessageFormat (or the library's plural syntax), which applies CLDR plural rules per language: `{count, plural, one {# item} other {# items}}`. Languages differ: Arabic has six forms, Russian three, Hindi typically one and other. Never concatenate translated fragments or build sentences in code, because word order and grammar vary. Pass variables into a whole message and give translators context and screenshots.

**Q3. How do you load translations efficiently?**

**A.** Split message catalogs by locale and namespace (route or feature), and load only the active locale's namespaces needed for the current page via dynamic import or HTTP with long-cache hashed URLs. For SSR, render with server-side messages for that page only to avoid a flash of untranslated content. Preload on locale switch. On mobile, bundle the default locale and fetch or OTA-update others. Load script-specific font subsets only for that locale.

**Q4. How would you support RTL languages?**

**A.** Set `dir="rtl"` and `lang` on the document (or a subtree). Use CSS logical properties (`margin-inline-start`, `inset-inline-end`, `text-align: start`) rather than left and right. Rely on flexbox and grid direction. Mirror directional icons and layouts (back arrows, progress, carousels) but not universal symbols. Handle bidirectional text with proper isolation (`<bdi>`, `dir="auto"` for user content). Test with real RTL content. In React Native, use `I18nManager` and start/end styles.

**Q5. How do you design the backend for multilingual content?**

**A.** Store user-facing content with per-locale fields (JSONB maps, translation tables, or CMS locales) and fall back to a default locale. APIs accept the locale via `Accept-Language`, a user profile or a query param, and return localized fields plus locale-aware formatting hints. Templates for notifications, emails and SMS exist per locale. Search indexes per language with analyzers and transliteration (Hinglish "paneer" ↔ "पनीर"). Store times in UTC and money as integer minor units with a currency code. Keep slugs and SEO pages per locale.

## [F20. Design Systems + Component Libraries](../07-Frontend-System-Design/F20-Design-Systems-Component-Libraries.md)

**Q1. What is a design system and what does it contain?**

**A.** It's a shared source of truth for building UI consistently across products. It contains design tokens (colour, type, spacing, radius, elevation, motion), a component library with documented APIs, variants and states, accessibility built in, usage guidelines and patterns (forms, errors, empty states, content style), Figma libraries synced with code, and tooling and governance (Storybook docs, tests, versioning, contribution process, adoption tracking). It speeds up delivery, ensures consistency and quality, and makes theming and rebranding cheap.

**Q2. What are design tokens and why use semantic tokens?**

**A.** Tokens are named, platform-agnostic design values stored in a source format (JSON or Figma Variables) and transformed into CSS variables, TS constants and native themes. Global tokens hold raw values (`orange.500`). Semantic tokens express intent (`color.action.primary`, `color.bg.surface`) and reference global ones. Components use semantic tokens, so themes like dark mode, high contrast or sub-brands are just different mappings of semantic to raw values, with no component changes.

**Q3. How do you design a good component API?**

**A.** Keep a consistent, minimal prop vocabulary across components (variant, size, tone, isDisabled, isLoading). Make the accessible path the default and enforce required labels with TypeScript. Prefer composition (compound components or slots) over many boolean props. Support controlled and uncontrolled usage, forward refs and pass through native attributes. Allow polymorphism (`as`/`asChild`) carefully. Avoid hard-coded text (i18n) and directional CSS (RTL). Keep components tree-shakable and lightweight, and document with examples and do's and don'ts.

**Q4. How do you roll out breaking changes to a design system used by 20 teams?**

**A.** Use semantic versioning and changelogs. Deprecate first with console warnings and docs, providing the replacement. Ship codemods (jscodeshift) to automate migrations. Support old and new versions in parallel for a period, use adoption dashboards to track who's on which version, communicate via release notes and office hours, and batch breaking changes into planned majors. Visual regression tests in consumer apps catch unintended changes.

**Q5. How would you share a design system between React web and React Native?**

**A.** Share the token source (generated into CSS variables for web and a TS theme for RN), shared TypeScript types and prop contracts, and headless logic hooks (state, formatting, validation), while implementing platform-specific renderers (DOM elements with CSS versus RN primitives with StyleSheet) for native look, performance and accessibility. Alternatives: React Native Web or universal libraries (Tamagui, NativeWind, Razorpay Blade's approach) for higher code reuse, trading some platform fidelity.

## [F21. Micro-Frontends + Monorepo](../07-Frontend-System-Design/F21-Micro-Frontends-Monorepo.md)

**Q1. What are micro-frontends and when would you use them?**

**A.** Micro-frontends split a frontend into independently built and deployed parts owned by different teams, composed into one experience via route-level splits, runtime composition (Module Federation, single-spa), build-time packages, iframes or server/edge composition. Use them when many teams work on a large product and need autonomy and independent releases, when domains are clearly separable, or for incremental migration from a legacy app. Avoid them for small teams or performance-sensitive apps where a modular monolith is simpler and faster.

**Q2. What are the main challenges of micro-frontends?**

**A.** Duplicate dependencies and bigger bundles (multiple React copies) if sharing isn't configured. Inconsistent UX without a shared design system. Cross-app communication and shared state. Auth and session sharing. Routing and navigation between apps. Version contracts and runtime failures when a remote breaks. Testing the integrated whole. Observability per team. The operational overhead of more pipelines. You need a platform team owning the shell, shared deps, standards and fallbacks.

**Q3. Monorepo vs polyrepo — trade-offs?**

**A.** A monorepo enables atomic cross-project changes, easy code sharing (design system, types, configs), consistent tooling and dependency versions, a single CI view and simpler refactoring. It needs build tooling (Turborepo, Nx, Bazel) for affected-only builds and caching, careful access control (CODEOWNERS) and can strain Git at huge scale. A polyrepo gives strong isolation and independent tooling and permissions, but causes version drift, duplicated config and painful multi-repo changes. A monorepo doesn't force a single deploy: apps can still deploy independently.

**Q4. How does Module Federation share dependencies safely?**

**A.** Each federated build declares `shared` modules with version requirements. At runtime the host and remotes negotiate one instance of shared singletons (react, react-dom, design system) when versions are compatible, preventing duplicates and the bugs of multiple React copies (hooks errors). Mismatched versions either load a separate copy or fail per configuration. Teams must coordinate major upgrades of shared singletons and keep exposed module contracts typed and backward-compatible, with fallbacks if a remote fails to load.

**Q5. How do micro-frontends communicate?**

**A.** Prefer loose coupling: the URL (route and query params) as shared state, browser CustomEvents or a minimal pub/sub bus for notifications (cart updated), shared backend APIs as the source of truth (each MFE fetches what it needs, possibly via a shared query cache), and props or contracts at composition points for embedded widgets. Avoid a shared global store across MFEs because it recreates coupling. Keep cross-app messages versioned and documented.

## [F22. Frontend Observability + Feature Flags + A/B Testing](../07-Frontend-System-Design/F22-Frontend-Observability-Feature-Flags-AB-Testing.md)

**Q1. How do you monitor a frontend in production?**

**A.** Capture errors (global handlers, unhandled rejections, error boundaries, native crashes) with release tags and privately uploaded source maps. Collect RUM: Web Vitals, route and screen load times, API latency and errors from the client, segmented by device, network, region and version. Record breadcrumbs and context, sampled session replays with PII masking, and propagate trace context to the backend for end-to-end traces. Build dashboards and alerts on error spikes, crash-free rate and vitals regressions per release, and route issues to owning teams.

**Q2. What are feature flags and their risks?**

**A.** Runtime switches that control code paths per user, segment or percentage without deploying. They enable trunk-based development, safe gradual rollouts, instant kill switches, beta programs and experiments. Risks: flag debt (stale flags and dead code paths), combinatorial complexity in testing, flicker or inconsistent UX if evaluated late on the client, security mistakes if permissions rely only on client flags, and outages if the flag service is down (use cached values and safe defaults). Manage flags with owners, expiry dates and cleanup tasks.

**Q3. How do you roll out a risky new checkout flow?**

**A.** Build it behind a flag and test internally in production (employees, allowlist). Roll out gradually (1% → 5% → 25% → 100%), possibly city by city, while monitoring guardrails: JS errors and crashes, API error rates, latency, payment success rate, conversion and support contacts. Use deterministic bucketing so users have a consistent experience. Keep a kill switch to revert instantly, and on mobile ensure old app versions and offline defaults are safe. Once stable, remove the flag and the old code.

**Q4. What can go wrong with A/B tests?**

**A.** An underpowered test (too small a sample or too short) gives inconclusive or false results. Peeking and stopping early inflates false positives. Sample ratio mismatch points to assignment or logging bugs. Randomizing by session instead of user gives inconsistent experiences. Novelty or primacy effects distort results. Network effects and interference matter in marketplaces (riders shared between groups). Testing many metrics without correction finds spurious wins, and ignoring guardrails ships changes that hurt other metrics. Client-side assignment flicker biases results. Mitigate with power analysis, pre-registered metrics, SRM checks, A/A tests and proper statistics.

**Q5. Why use source maps and how do you keep them secure?**

**A.** Production JS is minified and bundled, so stack traces point to unreadable locations. Source maps translate them back to original files and lines, making errors actionable. Generate them in CI per release, upload them privately to the error-tracking service tied to the release identifier, and don't serve them publicly (delete them from the deploy artifacts or restrict access), since they expose source code. For React Native, also upload Hermes bytecode maps, dSYMs (iOS) and ProGuard/R8 mappings (Android).
