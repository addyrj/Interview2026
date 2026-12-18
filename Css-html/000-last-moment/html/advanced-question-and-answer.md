# Advanced Q&A

## Important scenario Q&A

**Q. A chart jumps while its neighboring image loads. How do you prove the fix?**

**A.** Record layout shifts during a throttled load. Reserve image geometry and repeat the same recording to check the chart stays put.

## [36. Browser Rendering Process (Critical Rendering Path)](../../html/advanced/36-browser-rendering-process-critical-rendering-path.md)

**Q1. Explain the Critical Rendering Path.**

**A.** After receiving HTML, the browser builds the DOM, builds the CSSOM from CSS, merges them into the render tree (visible nodes with computed styles), performs layout (geometry), paints (pixels per layer), and composites layers via the GPU. Optimising means reducing the blocking resources, bytes and round trips before the first paint.

**Q2. Why is CSS render-blocking and JS parser-blocking?**

**A.** Painting before CSSOM completes would show unstyled content, so the browser waits. A classic script can modify the DOM or `document.write`, so the parser pauses to run it; and a script waits for pending CSS because it might query styles. Fix: `defer`/`async`, inline critical CSS, split CSS by media.

**Q3. What is in the render tree and what is not?**

**A.** Included: visible nodes, `visibility:hidden`, `opacity:0` elements, pseudo-elements. Excluded: `display:none`, `<head>`, `<script>`, `<meta>`. (Elements with display:none cost no layout but still exist in the DOM.)

**Q4. Difference between DOMContentLoaded and load?**

**A.** `DOMContentLoaded` fires when HTML is parsed and deferred/module scripts have run (without waiting for images or iframes). `load` fires when all resources (images, iframes, styles) have finished.

**Q5. Why is `transform` smoother than `left` for animation?**

**A.** `left` changes geometry, triggering layout, paint and composite on the main thread each frame. `transform` and `opacity` on a promoted layer only need compositing, which the GPU handles, even off the main thread, so it stays 60fps even when JS is busy.

## [37. Reflow vs Repaint](../../html/advanced/37-reflow-vs-repaint.md)

**Q1. What is the difference between reflow and repaint?**

**A.** Reflow (layout) recalculates geometry: size and position of elements. Repaint redraws pixels when look changes but geometry does not (color, shadow). Reflow always causes a repaint of the affected area; a repaint does not need a reflow.

**Q2. Which CSS properties trigger reflow, repaint, or neither?**

**A.** Reflow: `width`, `height`, `margin`, `padding`, `top/left`, `font-size`, `display`. Repaint only: `color`, `background-color`, `box-shadow`, `visibility`. Neither (composite only): `transform`, `opacity`. Always check csstriggers-style tables or DevTools Performance panel for the exact result.

**Q3. What is layout thrashing and how do you avoid it?**

**A.** Alternating DOM reads (`offsetHeight`, `getBoundingClientRect`) and writes (`style.x = ...`) in a loop forces the browser to run layout synchronously every iteration. Avoid it by batching all reads, then all writes, or by using `requestAnimationFrame`, or libraries like fastdom.

**Q4. Why is `transform` better than `left/top` for animation?**

**A.** `transform` does not affect layout, so the browser skips Layout and Paint; the element is promoted to its own compositor layer and the GPU moves it. `left/top` changes geometry, forcing layout of the element and possibly its neighbours every frame.

**Q5. Does `display: none` vs `visibility: hidden` differ for reflow?**

**A.** `display: none` removes the element from layout, so toggling it causes reflow. `visibility: hidden` keeps its space, so toggling it only causes a repaint. `opacity: 0` keeps space and is composite-only.

## [38. HTML Performance Optimization](../../html/advanced/38-html-performance-optimization.md)

**Q1. What is the difference between `defer` and `async`?**

**A.** Both download the script in parallel with HTML parsing. `async` executes as soon as downloaded (can interrupt parsing, order not guaranteed) so it suits independent scripts like analytics. `defer` executes after parsing finishes, before `DOMContentLoaded`, and keeps script order. Use `defer` for app code.

**Q2. What are Core Web Vitals?**

**A.** Google's user-centric metrics: LCP (loading, good <= 2.5s), INP (interactivity, good <= 200ms, replaced FID in 2024) and CLS (visual stability, good <= 0.1). They affect search ranking and user experience.

**Q3. How do you prevent layout shift with images?**

**A.** Add `width` and `height` attributes (browser computes aspect ratio before download) or use CSS `aspect-ratio`. Also reserve space for ads/embeds and use `font-display: swap` with size-adjusted fallback fonts.

**Q4. `preload` vs `prefetch` vs `preconnect`?**

**A.** `preload` fetches a resource needed for the current page at high priority. `prefetch` fetches a resource likely needed for a future navigation at low priority. `preconnect` only opens the connection (DNS + TCP + TLS) to an origin early.

**Q5. When should you not use `loading="lazy"`?**

**A.** Never on the LCP/hero image or anything visible above the fold; lazy loading delays it and hurts LCP. Use it for offscreen images and iframes.

## [39. Progressive Enhancement vs Graceful Degradation](../../html/advanced/39-progressive-enhancement-vs-graceful-degradation.md)

**Q1. What is Progressive Enhancement?**

**A.** A strategy that builds a baseline experience with semantic HTML that works everywhere, then layers CSS and JS to enhance it for capable browsers. Content and core tasks never depend on advanced features.

**Q2. How is Graceful Degradation different?**

**A.** GD builds the full modern experience first, then provides fallbacks so it fails softly in older environments. PE starts from the minimum; GD starts from the maximum. PE is generally preferred because the baseline is guaranteed by design.

**Q3. How do you apply it in CSS?**

**A.** Write the fallback declaration first and the newer one after (unsupported values are dropped), use `@supports` feature queries, and use media queries like `prefers-reduced-motion`. Example: `display: block;` then `@supports (display: grid) { display: grid; }`.

**Q4. What is feature detection and why not browser sniffing?**

**A.** Feature detection checks whether an API exists (`'fetch' in window`, `CSS.supports()`), so code adapts to actual capability. User-agent sniffing is fragile, spoofable, and quickly outdated.

**Q5. How does this relate to SSR and hydration?**

**A.** Server-side rendering sends real HTML so content is visible and links/forms work before JS loads; hydration then adds interactivity. This is progressive enhancement at the framework level. A client-only SPA shows a blank page if JS fails.

## [40. Cross-Browser Compatibility](../../html/advanced/40-cross-browser-compatibility.md)

**Q1. What is cross-browser compatibility and how do you ensure it?**

**A.** The site works well across target browsers. Ensure it by defining a browser support matrix, using standards, checking caniuse/MDN, adding fallbacks, `@supports`, Autoprefixer, Babel/polyfills, a CSS reset, and testing on real browsers/devices, especially Safari on iOS.

**Q2. What are vendor prefixes and do we still need them?**

**A.** Prefixes (`-webkit-`, `-moz-`, `-ms-`) were used for experimental features. Today few are needed (e.g. `-webkit-line-clamp`, `-webkit-appearance`, `-webkit-backdrop-filter` on older Safari). Do not write them by hand; Autoprefixer adds what your browserslist needs.

**Q3. Polyfill vs transpiler?**

**A.** A transpiler (Babel) rewrites new syntax (arrow functions, optional chaining) into older syntax. A polyfill adds missing runtime APIs (e.g. `Promise`, `Array.prototype.at`) using JS. Syntax cannot be polyfilled; APIs cannot be transpiled.

**Q4. How do you handle a CSS feature not supported in some browsers?**

**A.** Provide a fallback declaration before the new one, wrap enhancements in `@supports`, or use progressive enhancement so the base layout works without it. Check Baseline status before depending on it.

**Q5. Why does `100vh` break on mobile and what is the fix?**

**A.** On mobile, `100vh` is computed with the browser toolbars hidden, so the element is taller than the visible area. Use `100dvh` (dynamic viewport height), or `100svh` for the small viewport, with `100vh` as a fallback.

## [41. Web Accessibility (WCAG Guidelines)](../../html/advanced/41-web-accessibility-wcag.md)

**Q1. What is WCAG and what are its four principles?**

**A.** WCAG is the W3C standard for web accessibility. Its principles are POUR: Perceivable (users can sense content), Operable (usable with keyboard/other inputs), Understandable (clear, predictable), Robust (works with assistive tech). Conformance levels are A, AA (common legal target), AAA.

**Q2. What colour contrast is required for AA?**

**A.** 4.5:1 for normal text, 3:1 for large text (18pt or 14pt bold) and for UI components and graphical objects. Check with DevTools or a contrast checker.

**Q3. When should you use ARIA?**

**A.** Only when native HTML cannot express the semantics. The first rule of ARIA: prefer native elements (`<button>`, `<nav>`, `<dialog>`). Wrong ARIA is worse than none: `role="button"` on a div still needs tabindex and key handling.

**Q4. How do you make a custom modal accessible?**

**A.** Use `role="dialog"` with `aria-modal="true"` and `aria-labelledby` (or the native `<dialog>` with `showModal()`), move focus inside on open, trap Tab within, close on Esc, and return focus to the trigger on close. Make background inert.

**Q5. How do you test accessibility?**

**A.** Automated (Lighthouse, axe, WAVE) catch roughly a third of issues; then manual: keyboard-only navigation, screen reader (VoiceOver, NVDA), 200% zoom, contrast, and reduced-motion checks. Add jsx-a11y lint and axe in CI.

## [42. Open Graph Meta Tags](../../html/advanced/42-open-graph-meta-tags.md)

**Q1. What is Open Graph and why use it?**

**A.** A protocol (created by Facebook) using `<meta property="og:*">` tags to control how a page appears when shared on social platforms and messengers: title, description, image, URL, type. It improves link previews and click-through.

**Q2. Which OG tags are essential and what image size is recommended?**

**A.** `og:title`, `og:description`, `og:image`, `og:url`, `og:type`. Image should be an absolute https URL, around 1200x630 px (1.91:1), under about 5 MB, with `og:image:alt`.

**Q3. Why does my OG preview not show in a React SPA?**

**A.** Social crawlers generally fetch raw HTML and do not execute JavaScript. If tags are added client-side with JS, crawlers never see them. Render tags on the server using SSR/SSG (Next.js metadata API), or prerender.

**Q4. `meta name="description"` vs `og:description`?**

**A.** The meta description is used by search engines for snippets. `og:description` is used by social platforms. If OG tags are missing, many platforms fall back to the meta description, but explicit tags are better.

**Q5. You changed the OG image but the old one still shows. Why?**

**A.** Platforms cache scraped data. Use Facebook Sharing Debugger ("Scrape Again") or LinkedIn Post Inspector, or change the image URL (cache busting like `?v=2`).

## [43. Structured Data (Schema.org)](../../html/advanced/43-structured-data-schema-org.md)

**Q1. What is structured data and Schema.org?**

**A.** Structured data is explicit, machine-readable markup describing page content. Schema.org is the shared vocabulary of types and properties (Product, Article...) supported by Google, Bing, Yahoo and others. It helps search engines understand content and show rich results.

**Q2. JSON-LD vs Microdata vs RDFa?**

**A.** Microdata and RDFa add attributes inline to HTML elements. JSON-LD is a separate JSON block in a script tag. Google recommends JSON-LD because it is easier to write, maintain, and generate from data, and does not clutter the markup.

**Q3. Does structured data improve rankings?**

**A.** Not directly. It is not a ranking factor by itself, but it makes you eligible for rich results, which raise click-through rate, and helps engines understand the page. Rich results are never guaranteed.

**Q4. What are the rules for valid structured data?**

**A.** Markup must reflect content visible to users, use correct types with required properties, be valid JSON, and not be misleading (fake reviews break guidelines and can cause manual actions). Validate with Rich Results Test and Schema Markup Validator.

**Q5. How do you add it in Next.js safely?**

**A.** Render a `<script type="application/ld+json">` in a Server Component with `JSON.stringify` of an object, escaping `<` to prevent script injection from user data. Use `schema-dts` for typing.

## [44. HTML Security (XSS, Content Security Policy)](../../html/advanced/44-html-security-xss-csp.md)

**Q1. What is XSS and what are its types?**

**A.** Cross-Site Scripting lets an attacker run JavaScript in a victim's browser in the context of your site. Types: Stored (saved on the server, e.g. comments), Reflected (payload in the request, echoed in the response), DOM-based (client JS writes untrusted data into dangerous sinks like `innerHTML`).

**Q2. How do you prevent XSS?**

**A.** Escape/encode output by context, prefer `textContent` over `innerHTML`, sanitize necessary HTML with DOMPurify, avoid `eval` and `javascript:` URLs, use framework auto-escaping, set a strong CSP, use `HttpOnly` cookies, and validate input on the server.

**Q3. What is CSP and how does it help?**

**A.** A response header that whitelists where scripts, styles, images and other resources may load from. It blocks inline scripts and unknown origins, so even if an attacker injects a `<script>`, the browser refuses to run it. Use nonces or hashes instead of `'unsafe-inline'`, and `Report-Only` mode to roll out safely.

**Q4. What is the difference between XSS and CSRF?**

**A.** XSS injects and runs attacker script in your site, abusing the user's trust in the site. CSRF tricks the user's browser into sending an authenticated request to your site from another site, abusing the site's trust in the browser. Defences: escaping/CSP for XSS; SameSite cookies and CSRF tokens for CSRF.

**Q5. Is React safe from XSS? Where are the holes?**

**A.** JSX escapes values by default, so it is safe mostly. Holes: `dangerouslySetInnerHTML`, `href`/`src` with `javascript:` URLs, server-side rendering unsafe strings into scripts (e.g. serialised state: escape `<`), third-party scripts, and DOM manipulation through refs/`innerHTML`.

## [45. Shadow DOM Basics](../../html/advanced/45-shadow-dom-basics.md)

**Q1. What is Shadow DOM and why does it exist?**

**A.** A browser feature that attaches an isolated DOM subtree to an element, giving real encapsulation of markup and CSS. It prevents style and ID/class collisions and lets reusable components work on any page. It is part of Web Components with Custom Elements and `<template>`.

**Q2. Open vs closed shadow root?**

**A.** With `mode: 'open'`, JavaScript can reach the tree through `element.shadowRoot`. With `'closed'`, `shadowRoot` returns `null`. Closed is not a security boundary (can be bypassed), so open is the common choice.

**Q3. How can you style a shadow DOM component from outside?**

**A.** Inherited properties (color, font) pass through; CSS custom properties pass through (theming); `::part()` styles elements the author exposed with the `part` attribute; slotted light-DOM content is styled by the page itself. Normal selectors cannot reach inside.

**Q4. What is a `<slot>`?**

**A.** A placeholder inside a shadow tree where the host's light-DOM children are rendered (composition). Named slots (`slot="name"`) route specific children. Fallback content inside `<slot>` shows when nothing is provided.

**Q5. Do events cross the shadow boundary?**

**A.** Most UI events (click) are composed and cross it, but are retargeted so that `event.target` seen outside is the host. Custom events must set `composed: true` (and `bubbles: true`) to escape.
