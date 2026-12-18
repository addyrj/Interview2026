# Intermediate Q&A

## Important scenario Q&A

**Q. A screen reader skips a red validation error. What do you do?**

**A.** Associate error text with its input, expose invalid state and focus a useful summary or field. Verify with keyboard and screen reader.

## [21. DOM — Document Object Model](../../html/intermediate/21-dom-document-object-model.md)

**Q1. What is the DOM and how is it different from HTML?**

**A.** HTML is the static source text. The DOM is the browser's live tree of objects created by parsing that HTML, exposed to JavaScript through APIs. The DOM can differ from the source: JS changes it, and the parser fixes mistakes (like adding `<tbody>`). DevTools Elements shows the DOM; View Source shows the original HTML.

**Q2. What is the difference between `innerHTML`, `textContent` and `innerText`?**

**A.** `textContent` gets/sets raw text of the node and its descendants, fast and safe. `innerText` is similar but is aware of CSS (ignores hidden elements, respects line breaks) and triggers layout, so it is slower. `innerHTML` parses a string as HTML, so it can create elements but opens an XSS hole with untrusted input and is slower for big updates.

**Q3. What is event bubbling and event delegation?**

**A.** When an event fires on an element it bubbles up through its ancestors (target, parent, ..., document). Capturing is the opposite direction (down). Event delegation attaches one listener to a common parent and uses `e.target` / `closest()` to detect the child, which saves memory and works for elements added later. `stopPropagation()` stops bubbling; `preventDefault()` stops the default action.

**Q4. `querySelectorAll` vs `getElementsByClassName`: what is the difference?**

**A.** `querySelectorAll` accepts any CSS selector and returns a **static** `NodeList` (a snapshot that does not change later; it supports `forEach`). `getElementsByClassName`/`getElementsByTagName` return a **live** `HTMLCollection` that updates automatically when the DOM changes (no `forEach`; convert with `Array.from`). Live collections can cause surprising infinite loops when you modify the DOM while iterating.

**Q5. What is the Virtual DOM and why does React use it?**

**A.** The Virtual DOM is a lightweight JavaScript representation of the UI tree. On a state change React renders a new virtual tree, diffs it against the previous one (reconciliation) and applies only the minimal changes to the real DOM. This avoids manual DOM manipulation and batches updates, since real DOM operations (especially causing reflow) are comparatively expensive. It is not magic: it is a tradeoff for predictable declarative code.

## [22. HTML Accessibility (ARIA roles, alt text, label)](../../html/intermediate/22-html-accessibility.md)

**Q1. What is web accessibility and why does it matter?**

**A.** Designing and coding sites so everyone, including people with visual, hearing, motor and cognitive disabilities, can perceive, operate and understand them using tools like screen readers, keyboards, switches and zoom. It matters for inclusion, legal compliance (ADA, EAA, RPwD/GIGW), larger audience, and it improves SEO, usability and code quality for everyone.

**Q2. What is the first rule of ARIA?**

**A.** Do not use ARIA if a native HTML element already provides the semantics and behavior. `<button>` beats `<div role="button">` because the native element has keyboard support, focus and the right role built in. ARIA only changes what assistive technology announces; it adds no behavior. Bad ARIA is worse than no ARIA.

**Q3. How do you write good `alt` text? When should `alt` be empty?**

**A.** Describe the purpose of the image in context, short and without "image of". For decorative images (backgrounds, dividers, icons next to text that already says the same thing) use `alt=""` so screen readers skip it. Never leave `alt` out because the file name would be read. For linked images describe the destination; for charts give the key insight plus a longer description nearby.

**Q4. How do you make a form accessible?**

**A.** Each control needs a programmatic label (`<label for>` matching the `id`, or wrapping). Use `fieldset`/`legend` for groups, proper `type` and `autocomplete`, don't rely on placeholder or colour alone, mark required fields, link hints and errors with `aria-describedby`, set `aria-invalid`, announce errors using `role="alert"` and move focus to the first error. Ensure keyboard operation and sufficient contrast.

**Q5. What are `aria-label`, `aria-labelledby` and `aria-describedby`?**

**A.** `aria-label` gives an element a text name directly (good for icon buttons). `aria-labelledby` points to the id(s) of existing visible elements that provide the name (takes priority over `aria-label`). `aria-describedby` points to elements giving extra description (hints, errors) that is read after the name. Native `<label>` and visible text are preferred when possible.

## [23. SEO Basics with HTML](../../html/intermediate/23-seo-basics-with-html.md)

**Q1. Which HTML elements matter most for SEO?**

**A.** `<title>` (strongest on-page signal), one descriptive `<h1>` plus a logical h2-h6 hierarchy, `<meta name="description">` (for snippets and clicks), semantic landmarks, meaningful `<a href>` links with descriptive anchor text, image `alt`, `<link rel="canonical">`, `lang`, the viewport meta and structured data (JSON-LD). Content quality and speed matter as much as markup.

**Q2. What is a canonical URL and why use it?**

**A.** `<link rel="canonical" href="...">` tells search engines which URL is the preferred version when the same or very similar content is reachable at multiple URLs (query params, `http` vs `https`, `www`, trailing slashes, filters/sort). It consolidates ranking signals into one URL and prevents duplicate-content dilution. It is a hint, not a command.

**Q3. Is client-side rendering (React SPA) bad for SEO? How does Next.js help?**

**A.** Google can execute JavaScript, but rendering is deferred and less reliable, and many other crawlers and social scrapers do not run JS, so CSR pages may be indexed late or incompletely and give empty link previews. Next.js offers SSR, SSG and ISR, which send complete HTML (with metadata, headings and content) in the first response, so crawlers and users see content immediately, and it improves Core Web Vitals.

**Q4. What do `noindex`, `nofollow`, `rel="sponsored"` and `robots.txt` do?**

**A.** `noindex` (meta robots) asks search engines not to include the page in results; `nofollow` asks them not to follow the page's links (or one link via `rel`). `rel="sponsored"` marks paid links, `rel="ugc"` marks user-generated links. `robots.txt` controls which paths crawlers may **crawl**, but blocking crawling does not remove an already known URL from the index; to keep a page out use `noindex` (and allow crawling so the tag can be seen).

**Q5. Does `<meta name="keywords">` help? What are common SEO mistakes?**

**A.** No. Google has ignored it for years. Common mistakes: multiple or missing `<h1>`, duplicate titles/descriptions, keyword stuffing, "click here" links, links built only with JS, images without `alt`, slow pages, blocking CSS/JS in `robots.txt`, no canonical, and no mobile-friendly layout. Focus on useful content, clear structure and speed.

## [24. data- Attributes](../../html/intermediate/24-data-attributes.md)

**Q1. What are `data-*` attributes and how do you access them in JavaScript?**

**A.** They are custom attributes for storing extra information on elements, valid in HTML5 when named `data-` plus a lowercase name. In JS use `element.dataset`; kebab-case becomes camelCase (`data-user-id` becomes `dataset.userId`). You can also use `getAttribute('data-user-id')`. Setting `el.dataset.x = 'y'` adds the attribute and `delete el.dataset.x` removes it.

**Q2. What is the type of a `dataset` value?**

**A.** Always a string. `data-price="199"` gives `"199"`, and `data-active="false"` gives the string `"false"`, which is truthy! Convert explicitly: `Number(...)`, `el.dataset.active === 'true'`, `JSON.parse(...)`. Assigning a number stores it as a string.

**Q3. How can CSS use data attributes?**

**A.** Through attribute selectors: `[data-state="open"]`, `[data-theme="dark"]`, `[data-id^="a"]`, plus `content: attr(data-label)` in pseudo-elements to show the value (tooltips, badges). It is a clean way to drive styles from state without long class names, and it is what UI libraries like Radix do (`data-state`).

**Q4. When should you not use `data-*`?**

**A.** Do not store sensitive data (users can read and edit it in DevTools), large data (bloats HTML and slows DOM), or the real application state (keep that in JS/React state or a server). Do not hide content users need to read or that SEO should index. Prefer semantic attributes (`href`, `value`, `aria-*`) when one exists.

**Q5. How is `data-*` used in React and testing?**

**A.** JSX writes `data-*` the same as HTML. With React, handlers normally use closures instead of reading dataset values, so `data-*` is mostly for style hooks driven by state, analytics tags and test ids (`data-testid` with `getByTestId`). Tailwind has `data-[state=open]:` variants and Radix UI exposes state through data attributes.

## [25. iframe Tag + Use Cases](../../html/intermediate/25-iframe-tag-use-cases.md)

**Q1. What is an iframe and why use it?**

**A.** It embeds another HTML document in a nested browsing context with its own DOM, CSS and JS. Use it for third-party widgets (YouTube, Maps, payment, ads) when you want isolation from your page.

**Q2. What is the `sandbox` attribute?**

**A.** It restricts an embedded page. Empty `sandbox` blocks scripts, forms, popups, and treats the page as a unique origin. You then re-enable features with tokens like `allow-scripts`, `allow-forms`. Warning: `allow-scripts` + `allow-same-origin` together on same-origin content lets the child remove its own sandbox.

**Q3. What is clickjacking and how do you stop it?**

**A.** An attacker frames your site invisibly and tricks the user into clicking. Prevent it with `X-Frame-Options: DENY/SAMEORIGIN` or CSP `frame-ancestors`. That is also why some sites refuse to load in your iframe.

**Q4. How do parent and iframe communicate across origins?**

**A.** Same-origin pages can access each other via `contentWindow` / `window.parent`. Cross-origin must use `window.postMessage(data, targetOrigin)`, and the receiver must verify `event.origin`.

**Q5. What are the downsides of iframes?**

**A.** Extra network requests and memory, slower page load, poor SEO attribution (content belongs to the other URL), accessibility problems without `title`, awkward responsive sizing, and cookies/storage partitioning limits. Use `loading="lazy"` and only when isolation is really needed.

## [26. canvas Tag Basics](../../html/intermediate/26-canvas-tag-basics.md)

**Q1. What is canvas and how is it different from SVG?**

**A.** Canvas is a pixel bitmap drawn imperatively with JS (immediate mode); the browser keeps no shape objects. SVG is vector XML in the DOM (retained mode): each shape is an element you can style with CSS and attach events to. Canvas wins for thousands of moving objects; SVG wins for crisp scaling, few elements and accessibility.

**Q2. Why is my canvas drawing blurry?**

**A.** CSS size differs from the width/height attributes so the bitmap is stretched, or it is on a Retina screen. Fix by setting the attribute size to `cssSize * devicePixelRatio` and calling `ctx.scale(dpr, dpr)`.

**Q3. How do you animate on canvas?**

**A.** Use `requestAnimationFrame`: clear with `clearRect`, update positions, redraw. Do not use `setInterval`; rAF syncs with the display refresh and pauses in background tabs.

**Q4. How do you make canvas accessible?**

**A.** It is just pixels, so give `role="img"` + `aria-label`, put fallback content inside the tag, and provide an equivalent data table or text for charts.

**Q5. How do you detect a click on a shape in canvas?**

**A.** Canvas has no shape objects. Listen for `click` on the canvas, compute coordinates with `getBoundingClientRect()`, and do your own hit-testing (math, or `ctx.isPointInPath`).

## [27. SVG in HTML](../../html/intermediate/27-svg-in-html.md)

**Q1. SVG vs PNG: when use which?**

**A.** SVG for logos, icons, illustrations and charts (scales infinitely, tiny, stylable). PNG/JPG/WebP for photos and complex raster images, where SVG would be huge.

**Q2. What does `viewBox` do?**

**A.** It defines the SVG's internal coordinate system (`minX minY width height`). The browser scales it to fit the element's displayed size, keeping the aspect ratio via `preserveAspectRatio`. Without it, the SVG will not scale.

**Q3. How can you change an SVG icon's colour with CSS?**

**A.** The SVG must be inline (or sprite via `<use>`; an `<img>` cannot be styled from outside). Use `fill="currentColor"` and set CSS `color`, or set `fill`/`stroke` directly. Inside `<use>`, CSS custom properties and `currentColor` can pass through.

**Q4. Inline SVG vs `<img src>` SVG?**

**A.** `<img>`: cacheable, simple, but no CSS/JS access to internals and no external CSS. Inline: full control and no request, but increases HTML size and is not cached separately.

**Q5. SVG vs canvas?**

**A.** SVG is retained-mode vector with DOM nodes, events and CSS animation, best for fewer objects. Canvas is immediate-mode raster, best for thousands of fast-changing objects.

## [28. Link Tag (stylesheet, favicon, preload)](../../html/intermediate/28-link-tag-stylesheet-favicon-preload.md)

**Q1. Is `<link rel="stylesheet">` render-blocking? Does it block HTML parsing?**

**A.** It blocks rendering (browser will not paint until CSSOM is ready) but not HTML parsing. It can however block later synchronous scripts, since scripts may query styles.

**Q2. preload vs prefetch vs preconnect?**

**A.** `preload` = high-priority fetch of a resource needed on THIS page soon (needs `as`). `prefetch` = low-priority fetch for a FUTURE navigation. `preconnect` = only open the connection (DNS/TCP/TLS) to an origin, no download.

**Q3. Why must font preload have `crossorigin`?**

**A.** Fonts are fetched in CORS mode. Without `crossorigin` the preloaded request has a different mode and the browser will not reuse it, so the font downloads twice.

**Q4. How do you load non-critical CSS without blocking render?**

**A.** Use `media` queries (`media="print"` or conditional), split CSS per route, inline the critical CSS, and load the rest with the `media="print" onload="this.media='all'"` pattern (or framework tooling).

**Q5. What is `rel="canonical"` for?**

**A.** It tells search engines which URL is the master copy when the same content is reachable via several URLs (query params, http/https, trailing slashes), consolidating SEO ranking.

## [29. Script Tag (defer vs async)](../../html/intermediate/29-script-tag-defer-vs-async.md)

**Q1. Difference between `async` and `defer`?**

**A.** Both download in parallel. `async` executes immediately when downloaded, order not guaranteed, may run before the DOM is ready. `defer` executes after HTML parsing is done, in document order, before `DOMContentLoaded`.

**Q2. Where should script tags go?**

**A.** Today: in `<head>` with `defer` (download starts early, no blocking). Old approach: end of `<body>`. Use `async` for independent third-party scripts.

**Q3. Do module scripts need `defer`?**

**A.** No. `type="module"` is deferred by default. Adding `async` to a module makes it run as soon as its dependencies are ready.

**Q4. What happens if two `async` scripts depend on each other?**

**A.** Race condition: whichever downloads first runs first, so a dependent script can fail with "X is not defined". Use `defer` (ordered) or modules with imports.

**Q5. What does `defer` do on an inline script?**

**A.** Nothing. `defer` and `async` only apply to scripts with `src` (and module scripts for async). Inline classic scripts execute immediately.

## [30. HTML Template Tag](../../html/intermediate/30-html-template-tag.md)

**Q1. What is `<template>` and how is it different from a hidden `div`?**

**A.** `<template>` content is parsed but inert: not rendered, images/scripts/media do not load or run, and it is not in the live DOM or accessibility tree. A `display:none` div is still in the DOM, loads its images, runs its scripts and keeps duplicate ids.

**Q2. How do you use a template in JavaScript?**

**A.** `tpl.content.cloneNode(true)` to deep-clone the fragment, fill data (textContent/attributes), then `parent.append(clone)`.

**Q3. Why `textContent` instead of `innerHTML` when filling?**

**A.** `innerHTML` parses data as HTML, so untrusted input (`<img onerror=...>`) causes XSS. `textContent` treats it as plain text.

**Q4. Where can `<template>` be placed?**

**A.** Almost anywhere: head, body, and in places with restricted content models like `<table>`, `<tbody>`, `<select>`, `<colgroup>`.

**Q5. How is `<template>` related to Web Components?**

**A.** Custom elements often clone a template into their shadow root. `<slot>` inside lets consumers project content. Declarative Shadow DOM (`<template shadowrootmode="open">`) lets SSR output shadow trees without JS.

## [31. Web Storage (localStorage, sessionStorage)](../../html/intermediate/31-web-storage-localstorage-sessionstorage.md)

**Q1. localStorage vs sessionStorage?**

**A.** Both store ~5 MB of strings per origin. localStorage persists until cleared and is shared across all tabs; sessionStorage lasts for one tab's session and is isolated per tab.

**Q2. Can you store objects? Any other types?**

**A.** Only strings. Serialize with `JSON.stringify` and parse with `JSON.parse`. Functions, Dates (become strings), Maps/Sets do not round-trip without custom handling.

**Q3. Is localStorage safe for JWT / auth tokens?**

**A.** Risky. Any JS on the page, including XSS-injected code, can read it. Prefer `HttpOnly; Secure; SameSite` cookies for session tokens. Use localStorage for non-sensitive preferences.

**Q4. Is Web Storage synchronous? What are the consequences?**

**A.** Yes. Reads/writes block the main thread, so avoid large or frequent writes. For large/structured/async data use IndexedDB. It also is not available in Web Workers or on the server.

**Q5. How do you sync state between tabs?**

**A.** Listen to the `storage` window event, which fires in other same-origin tabs when localStorage changes (not in the originating tab). `BroadcastChannel` is an alternative.

## [32. Cookies vs localStorage vs sessionStorage](../../html/intermediate/32-cookies-vs-localstorage-vs-sessionstorage.md)

**Q1. Main differences between cookies, localStorage and sessionStorage?**

**A.** Cookies: ~4 KB, expire by date, sent with every HTTP request, can be HttpOnly, readable on server. localStorage: ~5 MB, never expires, client-only, shared across tabs. sessionStorage: ~5 MB, cleared when the tab closes, per-tab.

**Q2. Where should you store an auth token?**

**A.** In an `HttpOnly; Secure; SameSite` cookie. JS (and XSS) cannot read it. localStorage tokens are stolen by any XSS. Cookie tradeoff: needs CSRF protection (SameSite, tokens).

**Q3. What do `HttpOnly`, `Secure`, `SameSite` do?**

**A.** HttpOnly blocks JS access (XSS mitigation). Secure sends only on HTTPS. SameSite (Strict/Lax/None) restricts cross-site sending (CSRF mitigation); `None` needs `Secure`.

**Q4. How do you delete a cookie?**

**A.** Set it again with the same name, domain and path but an expired date (or `Max-Age=0`). The server does this via `Set-Cookie`.

**Q5. What are third-party cookies and why are they being phased out?**

**A.** Cookies set by a domain other than the one in the address bar (ads, trackers, embedded widgets). Browsers (Safari, Firefox) block them by default for privacy; Chrome has changed its plans several times, so check the current status. Alternatives: first-party cookies, Storage Access API, partitioned cookies (CHIPS).

## [33. HTML Forms — Multipart + File Upload](../../html/intermediate/33-html-forms-multipart-file-upload.md)

**Q1. Why do we need `enctype="multipart/form-data"`?**

**A.** The default urlencoded format cannot carry binary; only the filename would be sent. Multipart splits the body into parts separated by a boundary so raw file bytes and text fields travel together.

**Q2. Can you upload files with GET?**

**A.** No. GET has no body (data would go in the URL). File upload needs POST (or PUT/PATCH with a body).

**Q3. Does `accept="image/*"` secure the upload?**

**A.** No. It only filters the file picker UI. Users can choose "All files" or send a crafted request. Always validate type, size and content on the server.

**Q4. How do you upload with `fetch` and why not set `Content-Type`?**

**A.** `fetch(url, {method:'POST', body: formData})`. The browser sets `multipart/form-data; boundary=...` itself; setting it manually drops the boundary and the server cannot parse the body.

**Q5. How do you show a preview and upload progress?**

**A.** Preview with `URL.createObjectURL(file)` or `FileReader.readAsDataURL`. Progress with `XMLHttpRequest.upload.onprogress` (fetch lacks upload progress). For large files use chunked or pre-signed direct uploads.

## [34. Picture Tag + Responsive Images](../../html/intermediate/34-picture-tag-responsive-images.md)

**Q1. What do `srcset` and `sizes` do?**

**A.** `srcset` lists candidate files with their intrinsic widths (`400w`) or densities (`2x`). `sizes` tells the browser how wide the image will be displayed at different viewports, so it can compute the needed pixels (display width x DPR) and download the smallest adequate file.

**Q2. When use `<picture>` instead of `srcset`?**

**A.** For art direction (different crops via `media`) and for format fallbacks (`type`). With `srcset`/`sizes` the browser decides freely; with `<source media>` it is forced to follow your rule.

**Q3. Why is the `<img>` required inside `<picture>`?**

**A.** It is the element that actually renders. It provides the fallback `src` for old browsers and carries `alt`, `width`, `height`, `loading` and styles; `<source>` elements are only hints.

**Q4. How do you avoid layout shift with images?**

**A.** Set `width` and `height` attributes (browser derives aspect ratio) or use CSS `aspect-ratio`, plus `max-width: 100%; height: auto`.

**Q5. Which image should not be lazy-loaded?**

**A.** The LCP / above-the-fold hero image. Use `fetchpriority="high"` (or `priority` in next/image) and preload it. Lazy-loading it delays Largest Contentful Paint.

## [35. Lazy Loading (loading="lazy")](../../html/intermediate/35-lazy-loading.md)

**Q1. How do you lazy load images natively?**

**A.** Add `loading="lazy"` to `<img>` (and `<iframe>`), together with `width` and `height` so the space is reserved. The browser starts the download only when the element nears the viewport.

**Q2. Which images should you NOT lazy load?**

**A.** Above-the-fold images, especially the LCP/hero image, because lazy loading delays them and hurts LCP. Use `fetchpriority="high"` or `priority` in `next/image` instead.

**Q3. How does IntersectionObserver work and why use it over scroll events?**

**A.** It asynchronously reports when a target crosses the viewport (or a root) by a threshold or `rootMargin`. It is asynchronous and efficient, and avoids the layout thrashing and jank of `scroll` handlers calling `getBoundingClientRect`.

**Q4. Lazy loading vs code splitting vs preloading?**

**A.** Lazy loading defers non-critical resources until needed; code splitting is lazy loading for JS bundles (`import()`, `React.lazy`); preloading does the opposite: fetches critical things earlier. The skill is deciding which resources are critical.

**Q5. What are the downsides of lazy loading?**

**A.** Late-loading content may flash/jump (CLS) if size is not reserved, fast scrolling shows blanks, content may not be crawled if loaded only via JS-dependent patterns, and lazy-loading above-the-fold content worsens LCP.
