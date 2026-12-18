# Advanced Q&A

## Important scenario Q&A

**Q. A tooltip is clipped inside a scrolling card. Why might a higher z-index do nothing?**

**A.** Inspect overflow clipping separately from stacking. Move the overlay outside the clipped container when appropriate and test scrolling and resizing.

## [100. CSS Writing Modes](../../css/advanced/100-css-writing-modes.md)

**Q1. What does `writing-mode` do?**

**A.** It sets the direction lines of text run (horizontal or vertical) and the direction in which blocks stack. `horizontal-tb` is default; `vertical-rl` runs lines top-to-bottom with new lines to the left; `vertical-lr` runs top-to-bottom with new lines to the right. It enables native support for Japanese, Chinese, Mongolian vertical typography and clean vertical labels.

**Q2. Why use `writing-mode` instead of `transform: rotate(-90deg)` for a vertical label?**

**A.** `rotate` is visual only: the element still occupies its original (horizontal) layout box, so it overlaps neighbors and you need to fix widths and `transform-origin`. `writing-mode` changes the actual flow, so the box, wrapping, margins, scrolling, selection and accessibility all follow. For a text that reads bottom-to-top you can combine `writing-mode: vertical-rl` with `rotate(180deg)`.

**Q3. What happens to width/height and flexbox in vertical writing modes?**

**A.** Physical `width`/`height` keep their meaning, but logical `inline-size` becomes the height and `block-size` the width, and `margin-inline-*` maps to top/bottom. Flexbox and Grid are axis-based on the logical flow: `flex-direction: row` runs along the inline axis, which is now vertical. This is why logical properties are recommended.

**Q4. What is `text-orientation` and `text-combine-upright`?**

**A.** `text-orientation` controls glyph orientation in vertical modes: `mixed` (default; Latin rotated sideways, CJK upright), `upright` (every character upright), `sideways` (all rotated). `text-combine-upright: all | digits 2` (tate-chu-yoko) squeezes a short run, such as "12", into one upright cell inside vertical text.

**Q5. How does this relate to `direction: rtl`?**

**A.** `direction` (or better, the HTML `dir` attribute) sets the inline direction (left-to-right vs right-to-left) in horizontal text, used for Arabic/Hebrew. `writing-mode` sets the orientation of lines and blocks. Together they define the inline-start/inline-end and block-start/block-end mapping that logical properties use. Arabic = `horizontal-tb` + `rtl`; traditional Japanese = `vertical-rl` + `ltr`.

## [101. Dark Mode (prefers-color-scheme)](../../css/advanced/101-dark-mode-prefers-color-scheme.md)

**Q1. How do you detect and style dark mode using only CSS?**

**A.** Use the media query `@media (prefers-color-scheme: dark) { ... }`. The best pattern is to put colors in CSS variables on `:root` and override those variables inside the media query, so every component updates automatically.

**Q2. What does `color-scheme` do and why do we need it?**

**A.** `color-scheme: light dark` tells the browser the page supports both schemes. The browser then renders default UI (scrollbars, form controls, default background and text color) in the matching theme. Without it, a dark page can still have a white scrollbar and white input boxes.

**Q3. How do you add a manual toggle that also respects system preference?**

**A.** Store the theme in `data-theme` on `<html>`. On load, read `localStorage`; if nothing is saved, use `matchMedia('(prefers-color-scheme: dark)').matches`. Write CSS for `[data-theme="dark"]`. Save the choice on click. Run the script inline in `<head>` so there is no flash of the wrong theme (FOUC).

**Q4. How do you avoid the flash of wrong theme in Next.js?**

**A.** The server cannot know the theme, so HTML renders with one theme and then JS switches it. Solutions: a blocking inline script in `<head>` (this is what `next-themes` injects), or storing the theme in a cookie and reading it on the server to render the correct class. Also add `suppressHydrationWarning` to `<html>`.

**Q5. Is dark mode just inverting colors? What design things should you consider?**

**A.** No. `filter: invert(1)` breaks images and brand colors. Design a separate palette: avoid pure `#000` and pure `#fff` (use dark grey and off-white), reduce saturation, keep contrast ratio above 4.5:1 (WCAG), use lighter surfaces for elevation instead of shadows, and slightly dim images.

## [102. CSS Print Styles](../../css/advanced/102-css-print-styles.md)

**Q1. How do you apply special styles when a page is printed?**

**A.** Use `@media print { ... }` inside your stylesheet, or `<link rel="stylesheet" href="print.css" media="print">`. These rules apply only in print and PDF output.

**Q2. How do you stop a table row or card from splitting across two pages?**

**A.** `break-inside: avoid;` (legacy: `page-break-inside: avoid`). To force a new page use `break-before: page` / `break-after: page`. Use `break-after: avoid` on headings so they are not stranded at the page bottom.

**Q3. What is `@page` and what can you set with it?**

**A.** `@page` is an at-rule to configure the printed page box: `size` (A4, letter, landscape), `margin`, and pseudo-pages like `:first`. It cannot style content; only the page area. Support is good for size/margin in Chromium; some features (like margin boxes for page numbers) are limited in browsers.

**Q4. Why are background colors missing when I print?**

**A.** Browsers skip backgrounds by default to save ink. Force them with `print-color-adjust: exact` (and `-webkit-print-color-adjust: exact`). Better: design so important info does not depend on background (use borders, text).

**Q5. Which units are best in print CSS and how do you test it?**

**A.** Use physical units: `pt`, `mm`, `cm`, `in` (12pt body text, margins in mm) rather than `px`/`vw`, because paper has fixed size. Test with Print Preview or DevTools -> Rendering -> "Emulate CSS media type: print".

## [103. CSS Subgrid](../../css/advanced/103-css-subgrid.md)

**Q1. What is CSS subgrid and what problem does it solve?**

**A.** Subgrid lets a nested grid use its parent grid's row and/or column tracks. It solves aligning inner parts of sibling components (card titles, descriptions, buttons) across a row without fixed heights or JavaScript.

**Q2. How is subgrid different from a normal nested grid?**

**A.** A normal nested grid creates independent tracks sized only by its own content, so siblings cannot influence each other. A subgrid shares tracks with the parent; the tallest/widest content in any sibling sizes the shared track for all.

**Q3. What are the requirements to use subgrid?**

**A.** The element must be a grid item of a grid container AND be a grid container itself (`display: grid`), and it must span the tracks it wants to share (e.g. `grid-row: span 3`). Then set `grid-template-rows: subgrid` and/or `grid-template-columns: subgrid`.

**Q4. How does gap work in a subgrid?**

**A.** By default it inherits the parent's `gap`. You can override it with `row-gap`/`column-gap` on the subgrid. Padding on the subgrid is also taken into account when sizing the shared tracks.

**Q5. Is it safe to use in production? What about fallback?**

**A.** Yes. It has been available in all major browsers since late 2023 (Firefox 71, Safari 16, Chrome 117). For safety, provide a fallback inside `@supports not (grid-template-rows: subgrid)` using flex column with `margin-top: auto`.

## [104. Container Queries](../../css/advanced/104-container-queries.md)

**Q1. What is the difference between media queries and container queries?**

**A.** Media queries look at the viewport (window, device, user preferences). Container queries look at the size of a specific ancestor container. So a component adapts to the space it is given, which is what matters for reusable components.

**Q2. How do you set up a container query?**

**A.** (1) On the parent set `container-type: inline-size` (and optionally `container-name`). (2) Write `@container (min-width: 400px) { .child { ... } }`. The shorthand is `container: name / inline-size`.

**Q3. Why can't an element query itself?**

**A.** To avoid infinite loops. If an element's size changed because of a query that depends on its own size, the browser could loop. So a container only affects its descendants, and it applies size containment so its inline size does not depend on its children.

**Q4. What are container query units?**

**A.** `cqw`, `cqh`, `cqi`, `cqb`, `cqmin`, `cqmax` are percentage units relative to the container's width, height, inline size, block size etc. Example: `font-size: clamp(1rem, 4cqi, 2rem)` for fluid text inside a component.

**Q5. When should you still use media queries?**

**A.** For page-level concerns: overall layout (sidebar collapsing), user preferences (`prefers-color-scheme`, `prefers-reduced-motion`), print, hover capability. Use container queries for component-level layout. They are often used together.

## [105. CSS Nesting (new feature)](../../css/advanced/105-css-nesting.md)

**Q1. What is native CSS nesting and how is it different from Sass nesting?**

**A.** Native nesting lets browsers parse rules inside rules, no compilation needed. Differences: you use `&` explicitly for same-element selectors (`&:hover`, `&.active`), `&-suffix` string concatenation does not exist, there are no variables/mixins/loops, and nested rules keep the specificity of `:is()` over the parent selector list.

**Q2. What does `&` mean in nested CSS?**

**A.** It represents the parent selector. `&:hover` = parent on hover; `.dark &` = parent inside `.dark`; `& + &` = adjacent same elements. Without `&`, a nested selector is a descendant of the parent.

**Q3. Can you nest media queries?**

**A.** Yes. `.card { @media (min-width: 700px) { padding: 2rem; } }` applies the declarations to `.card` in that condition. Same with `@container`, `@supports`, `@layer`.

**Q4. Are there any specificity gotchas?**

**A.** Nested rules are treated as `:is()` of the parent. If the parent is a selector list like `.a, #b`, the nested rule uses the highest specificity in the list (that of `#b`) for all items. Also, deep nesting makes selectors long and heavy to override; keep it to 2-3 levels.

**Q5. What is the browser support, and how do you handle old browsers?**

**A.** Supported in Chrome/Edge 112+, Safari 16.5+, Firefox 117+ (basic); "relaxed" nesting without leading symbol is Chrome 120+, Safari 17.2+. For older browsers, use PostCSS (`postcss-nesting`) or Lightning CSS to flatten it at build time.

## [106. CSS Layers (@layer)](../../css/advanced/106-css-layers.md)

**Q1. What is `@layer` and why was it introduced?**

**A.** It groups CSS rules into named layers with an explicit priority order. The layer order is decided before specificity, so architects can control which group wins (reset < vendor < components < utilities) without hacking selectors or using `!important`.

**Q2. Which wins: a high-specificity rule in an early layer or a low-specificity rule in a later layer?**

**A.** The later layer wins for normal declarations. Specificity is only compared inside the same layer. And unlayered styles beat all layered styles (normal declarations).

**Q3. How does `!important` behave with layers?**

**A.** The order reverses. For `!important` declarations, the EARLIER layer wins over later layers, and unlayered `!important` is the weakest of the important ones. All important declarations beat normal ones. This lets a reset/vendor layer protect critical rules.

**Q4. How do you put third-party CSS in a layer?**

**A.** `@import url("lib.css") layer(vendor);` or wrap with `@layer vendor { ... }` in a build step. Declare `@layer vendor, app;` first so the order is explicit.

**Q5. Browser support and gotchas?**

**A.** Supported since 2022 in all major browsers (Chrome 99, Firefox 97, Safari 15.4). Gotchas: the first mention of a layer name fixes its order, so declare the order at the top; unlayered CSS silently beats layers (surprising when mixing); anonymous layers can't be reopened; and layers don't change inline-style priority (inline still wins, except against `!important`).

## [107. CSS Houdini Basics](../../css/advanced/107-css-houdini-basics.md)

**Q1. What is CSS Houdini?**

**A.** A collection of APIs exposing parts of the browser's CSS engine to developers: Properties & Values API (`@property`), Typed OM, Paint API, Layout/Animation Worklets, Parser API. The goal is to let developers create CSS features themselves with performance close to native.

**Q2. What does `@property` do and why is it useful?**

**A.** It registers a custom property with a `syntax` (type), `inherits`, and `initial-value`. A typed variable can be interpolated, so you can transition/animate things like gradient angles, colors and numbers that plain `--vars` could not animate (they are strings and swap instantly).

**Q3. What is a worklet?**

**A.** A lightweight script (like a Web Worker) that runs inside the browser's rendering pipeline, outside the main thread's normal JS, and has a limited API. `paintWorklet` registers a `registerPaint()` class called when the browser needs to paint an element.

**Q4. Which Houdini APIs can you use in production today?**

**A.** `@property` (all modern browsers: Chrome 85, Safari 16.4, Firefox 128). Typed OM is partial (not Firefox). The Paint API is Chromium-only, so use it only as progressive enhancement with a normal CSS fallback. Layout/Animation worklets are not production-ready.

**Q5. How do you handle browsers that don't support a Houdini feature?**

**A.** Provide a fallback first (`background: #eee; background: paint(dots);`), feature-detect (`CSS.registerProperty`, `'paintWorklet' in CSS`, `@supports`), and make sure the page still works without the effect.

## [108. Tailwind CSS Basics](../../css/advanced/108-tailwind-css-basics.md)

**Q1. What is utility-first CSS and how is Tailwind different from Bootstrap?**

**A.** Utility-first means building designs by combining small single-purpose classes (`p-4`, `flex`, `text-center`). Bootstrap gives prebuilt components (`.btn`, `.card`) with a fixed look. Tailwind gives no components, only low-level utilities, so every site can look unique and you rarely override anything.

**Q2. Isn't it just inline styles? What are the differences?**

**A.** No. Utilities support what inline styles cannot: media queries (`md:`), pseudo-classes (`hover:`, `focus:`), dark mode, group/peer states, and a constrained design scale for consistency. They are also reusable classes, cached by the browser, and compatible with CSP.

**Q3. How does Tailwind keep CSS small, and why do dynamic class names fail?**

**A.** The compiler scans your source files for class-name strings and generates only those. It does not execute your code. So `` `bg-${color}-500` `` never appears as a complete string and no CSS is produced. Use full class names in a lookup object or a safelist.

**Q4. How does responsive design work in Tailwind?**

**A.** Mobile-first: unprefixed classes apply to all sizes, and prefixed ones (`sm:`, `md:`, `lg:`) apply from that min-width and up. Example: `flex-col md:flex-row` = column on mobile, row from 768px.

**Q5. What are the downsides and how do you manage them?**

**A.** Long class lists, learning the names, harder to read raw HTML. Manage by extracting components (React), using `clsx`/`cva` for variants, Prettier plugin to sort classes, and `@apply` only sparingly. Also be careful with specificity when mixing with other CSS (use `@layer`).

## [109. CSS Modules](../../css/advanced/109-css-modules.md)

**Q1. What are CSS Modules and what problem do they solve?**

**A.** CSS files whose class names are locally scoped by default. The bundler rewrites class names to unique hashed names and exports a mapping object. This removes global name collisions and makes CSS safe to delete with its component, while staying plain CSS.

**Q2. How do CSS Modules differ from CSS-in-JS like styled-components?**

**A.** CSS Modules are static CSS extracted at build time, so there is zero runtime cost, they work great with React Server Components, and you keep real `.css` files. CSS-in-JS generates styles at runtime from JS, makes dynamic props styling easy, but adds runtime overhead and needs extra setup with Server Components.

**Q3. How do you apply multiple classes or conditional classes?**

**A.** Template string (`` `${styles.a} ${styles.b}` ``), array join, or `clsx(styles.a, cond && styles.b)`. `composes` in the CSS file can also combine classes at build time.

**Q4. How do you target a global class or a third-party class from a module?**

**A.** Use `:global(.class-name)`; e.g. `.wrapper :global(.slick-slide) { ... }`. Or `:global { ... }` block. Without it, `.slick-slide` would be renamed and match nothing.

**Q5. What are common pitfalls?**

**A.** Using `styles.main-title` (invalid JS; use `styles['main-title']`), using element-only selectors (global and not allowed as pure in Next.js), expecting CSS variables or `:root` to be scoped, forgetting the `.module.css` extension (then it's global CSS), and dynamic class lookup like `styles[`btn-${type}`]` which works only if the classes exist in the file (the bundler keeps them).

## [110. Styled Components Basics](../../css/advanced/110-styled-components-basics.md)

**Q1. What is styled-components and how does it work?**

**A.** A CSS-in-JS library. `styled.div\`...\`` creates a React component. At runtime it hashes the CSS, generates a unique class name, injects it in a `<style>` tag and applies the class to the element. Styles can use JS interpolations (props, theme).

**Q2. How do you style based on props? What are transient props?**

**A.** Use a function interpolation: `color: ${p => p.$active ? 'red' : 'black'}`. Props prefixed with `$` (transient props) are consumed by styled-components and not forwarded to the DOM element, so you avoid React "unknown prop" warnings and invalid HTML attributes.

**Q3. What are the pros and cons compared with CSS Modules and Tailwind?**

**A.** Pros: co-location, dynamic styling with props, theming, no class naming, dead-style elimination. Cons: runtime cost (JS parses and injects styles), larger bundle, extra SSR setup, not directly usable in React Server Components, and the project is in maintenance mode. CSS Modules/Tailwind generate static CSS at build time.

**Q4. How do you implement theming and global styles?**

**A.** Wrap the app in `<ThemeProvider theme={obj}>` and access `props.theme` in any styled component. Use `createGlobalStyle` for resets and body styles. Switch the theme object to implement dark mode.

**Q5. How do you extend or reuse styles?**

**A.** `styled(BaseComponent)\`...\`` extends; `as` prop changes the tag; `css\`\`` helper creates reusable snippets; `.attrs()` sets default props/attributes; interpolating another styled component (`${Icon} { ... }`) targets it inside a parent's styles.

## [91. CSS Architecture (BEM, OOCSS, SMACSS)](../../css/advanced/91-css-architecture.md)

**Q1. What is BEM and what are its rules?**

**A.** BEM = Block, Element, Modifier: `.block__element--modifier`. Block is a standalone component (`.card`), element is a part of it (`.card__title`), modifier is a variation or state (`.card--featured`). Rules: use only class selectors, keep specificity flat (0,1,0), no deep nesting, no element-of-element names (`.card__body__title` is wrong), and apply the modifier along with the base class. Benefit: no specificity wars, easy to find and delete code.

**Q2. What is OOCSS? What are its two principles?**

**A.** Object Oriented CSS: build small reusable "objects". Principle 1: **separate structure from skin** (layout properties in one class, colors/borders in another). Principle 2: **separate container from content**: a component must look the same wherever it is placed, so avoid `.sidebar .button` overrides. Utility-first CSS like Tailwind follows the same idea.

**Q3. What are the five categories of SMACSS?**

**A.** Base (element defaults), Layout (page structure, `l-` prefix), Module (reusable components), State (`is-active`, `has-error`), and Theme (visual skins). It helps organize files and decide where a new rule belongs.

**Q4. BEM vs CSS Modules vs Tailwind: how do you choose?**

**A.** BEM is a naming **convention** (human discipline) for global CSS. CSS Modules give **automatic scoping** by hashing class names at build time, so no naming convention is needed. Tailwind uses **utility classes** and avoids writing custom CSS. In React/Next.js teams usually pick CSS Modules or Tailwind; BEM is still common in design systems, legacy code, and server-rendered sites. Choose by team size, tooling, and whether you need global CSS.

**Q5. What are the downsides of BEM?**

**A.** Long verbose class names (`.search-form__submit-button--disabled`), HTML gets heavier, naming discipline needs to be enforced (linter like stylelint-selector-bem-pattern), and it does not solve global scope — two blocks with the same name still collide. It also does not tell you how to organize files, which is why people pair it with SMACSS or ITCSS.

## [92. CSS Specificity Wars + !important](../../css/advanced/92-css-specificity-wars-important.md)

**Q1. How is specificity calculated?**

**A.** Score is (ids, classes/attributes/pseudo-classes, elements/pseudo-elements). Inline styles outrank all selectors. Compare columns left to right: one id beats any number of classes. If equal, the later rule wins. `*` and `:where()` count zero; `:is()` and `:not()` take their most specific argument.

**Q2. What does `!important` do and when is it acceptable?**

**A.** It moves a declaration into a higher cascade tier so it beats normal declarations, including inline styles. Acceptable for: utility classes (`.hidden`, `.sr-only`), overriding third-party inline styles you cannot edit, user accessibility styles, and `prefers-reduced-motion`. Avoid in components: it forces others to use more `!important`.

**Q3. How do you override an `!important` rule?**

**A.** Use another `!important` with higher specificity, or equal specificity placed later. Inline `style` with `!important` beats stylesheet `!important`. With `@layer`, important rules in an **earlier** layer win (order reversed). Better: remove the original `!important` at the source.

**Q4. How does `@layer` help prevent specificity wars?**

**A.** Layer order is checked before specificity. Declare `@layer reset, base, components, utilities;` and anything in a later layer wins, even with a weak selector. So third-party CSS can be put in an early layer and your styles always win without heavy selectors. Unlayered styles beat all layers (for normal rules).

**Q5. How do you avoid specificity problems in a large codebase?**

**A.** Single-class selectors, no ids for styling, no deep nesting (3 levels max), a naming method such as BEM or CSS Modules, `:where()` for base styles, `@layer` for ordering, utility-first CSS, a linter (stylelint `selector-max-specificity`, `declaration-no-important`), and use DevTools to see why a rule loses.

## [93. CSS Performance Optimization](../../css/advanced/93-css-performance-optimization.md)

**Q1. Why is CSS called render-blocking and how do you reduce its impact?**

**A.** The browser will not paint until it has built the CSSOM, because painting without styles would show a flash of unstyled content. Reduce impact by shrinking CSS (remove unused, minify, compress), inlining critical CSS, loading non-critical CSS later, using `media` attributes for conditional files, and avoiding `@import`.

**Q2. Which CSS properties are cheapest to animate and why?**

**A.** `transform` and `opacity` (and usually `filter`). They are handled on the compositor thread/GPU on their own layer, so the browser skips layout and often paint. Animating `width`, `height`, `top`, `left`, `margin` triggers layout for the element and often neighbors every frame, causing jank.

**Q3. Does selector complexity matter for performance?**

**A.** Browsers match selectors right to left, so long descendant chains and universal/attribute-heavy selectors cost more, but on modern engines it is rarely the bottleneck. Style recalculation scales mostly with DOM size and the number of elements affected. Practical advice: use flat class selectors (also good for maintainability), and measure with DevTools "Recalculate Style" before optimizing.

**Q4. What is layout thrashing?**

**A.** Alternating DOM reads that need up-to-date layout (`offsetHeight`, `getBoundingClientRect`, `scrollTop`) with style writes inside a loop. Each read forces a synchronous layout. Fix: batch all reads first, then all writes, or use `requestAnimationFrame`, or libraries like FastDOM.

**Q5. How would you find and fix a CSS performance problem?**

**A.** Run Lighthouse for a first view; use DevTools Performance panel to look at Recalculate Style, Layout, Paint; Rendering tab (Paint flashing, Layout Shift regions); Coverage tab for unused CSS. Fixes: remove unused CSS, critical CSS, `content-visibility`, animate only transform/opacity, optimize fonts (`font-display`, preload, subset), set image `width`/`height` or `aspect-ratio` to prevent layout shift (CLS).

## [94. Critical CSS](../../css/advanced/94-critical-css.md)

**Q1. What is Critical CSS and why use it?**

**A.** It is the CSS required to style above-the-fold content, inlined in the HTML `<head>`. Because external CSS is render-blocking, inlining the critical part lets the browser paint immediately without waiting for a network request. It improves First Contentful Paint and Largest Contentful Paint, especially on slow networks.

**Q2. How do you load the rest of the CSS without blocking rendering?**

**A.** `<link rel="stylesheet" href="app.css" media="print" onload="this.media='all'">` with a `<noscript>` fallback, or `<link rel="preload" as="style" onload="this.rel='stylesheet'">`. A stylesheet whose media does not match is non-blocking; once loaded, switching media applies it.

**Q3. What are the drawbacks of Critical CSS?**

**A.** Inline CSS cannot be cached independently and is re-downloaded with each HTML response; it needs build tooling and maintenance when design changes; it duplicates rules; there is a risk of FOUC when something below the fold is not covered; and for small CSS (Tailwind 15 KB) the benefit is minimal.

**Q4. How big should critical CSS be?**

**A.** A common guideline is under about 14 KB compressed (the initial TCP congestion window is about 10 packets, roughly 14 KB), so it arrives in the first round trip along with HTML. It is a rule of thumb, not a hard limit.

**Q5. How is critical CSS different from code splitting CSS?**

**A.** Code splitting breaks CSS into per-route or per-component files loaded as needed (cacheable). Critical CSS extracts the minimum for the first screen of a page and inlines it. They are complementary: split by route, then inline the critical part of the entry route.

## [95. CSS Containment](../../css/advanced/95-css-containment.md)

**Q1. What is CSS containment and why does it improve performance?**

**A.** It lets you declare with `contain` or `content-visibility` that a subtree is independent of the rest of the page (layout, paint, size, style). The browser can then limit style recalculation, layout and painting to that subtree, and skip rendering of off-screen content. Result: faster initial render and cheaper updates on large pages.

**Q2. Explain the values of `contain`.**

**A.** `layout`: inside layout and outside layout do not affect each other; `paint`: descendants are clipped to the box, can be skipped when off-screen; `size`: the element's size ignores its children (you must set size); `style`: counters and quotes scoped; `inline-size`: size containment only in the inline axis. `content` = layout + paint + style; `strict` = content + size.

**Q3. What is `content-visibility: auto` and what is the role of `contain-intrinsic-size`?**

**A.** `auto` makes the browser skip layout and paint of an element while it is off-screen, rendering it when it nears the viewport. While skipped, the element behaves as if it has size containment, so its height would be 0 and the scrollbar jumps. `contain-intrinsic-size: auto 500px` gives a placeholder size (and `auto` remembers the last real size) to keep scroll stable.

**Q4. Side effects of `contain: layout` or `paint`?**

**A.** They make the element a stacking context and a containing block for `position: absolute/fixed` descendants; `paint` clips descendants to the box (dropdowns, tooltips, or shadows that overflow will be cut off); `size` collapses the element unless width/height are set. Test overlays and popovers inside contained elements.

**Q5. `content-visibility: hidden` vs `display: none`?**

**A.** Both stop the content from being displayed. `display: none` throws away the render state, so showing it again needs full re-rendering. `content-visibility: hidden` keeps the render state cached, so toggling back is much faster; it is good for tabs, virtual scrollers and off-screen UI. Unlike `visibility: hidden`, it also skips rendering work.

## [96. CSS Will-change Property](../../css/advanced/96-css-will-change-property.md)

**Q1. What does `will-change` do?**

**A.** It is a hint that tells the browser which properties of an element will change, so it can optimize ahead of time, usually by creating a separate compositing layer. It removes the start-up stutter of animations. It does not make any property cheaper by itself; it only prepares.

**Q2. Why is it dangerous to overuse `will-change`?**

**A.** Each promoted element consumes GPU memory for its texture and adds compositing work. Putting it on many elements (or `*`) can slow the page and crash low-memory devices. It can also create unexpected stacking contexts and containing blocks. MDN says to use it as a last resort for existing problems, not for premature optimization.

**Q3. How and when should you apply and remove it?**

**A.** Apply shortly before the change (parent `:hover`, `pointerdown`, `mouseenter`, or JS right before adding a class) and remove it afterwards (`transitionend` / `animationend`, set `auto`). Permanent usage is acceptable only for elements that animate constantly (a map canvas, marquee, always-moving slider).

**Q4. What side effects does `will-change: transform` have?**

**A.** Like `transform`, it creates a new stacking context (affects `z-index` behavior) and becomes the containing block for `position: fixed` and `absolute` descendants. A fixed header inside such a parent will no longer be fixed to the viewport. Also, text may render differently (grayscale anti-aliasing) on some browsers.

**Q5. `will-change: transform` vs `transform: translateZ(0)` hack?**

**A.** Both historically promote the element to a GPU layer. `translateZ(0)` / `backface-visibility: hidden` were hacks with side effects (it applies a real transform). `will-change` is the standard, intention-revealing way, can be removed without altering visuals, and can target specific properties (`opacity`, `scroll-position`).

## [97. CSS Scroll Behavior + Snap](../../css/advanced/97-css-scroll-behavior-snap.md)

**Q1. How do you make anchor-link scrolling smooth in CSS?**

**A.** `html { scroll-behavior: smooth; }`. It also affects `scrollIntoView()` and `scrollTo()` calls without an explicit behavior. Wrap it in `@media (prefers-reduced-motion: no-preference)` for accessibility. If a sticky header hides the heading, add `scroll-padding-top` on `html` or `scroll-margin-top` on the target.

**Q2. How does CSS scroll snap work?**

**A.** Two parts: the scroll container sets `scroll-snap-type: x|y|both mandatory|proximity` and must be scrollable (`overflow: auto`); each child sets `scroll-snap-align: start|center|end`. After scrolling, the browser settles at a snap point. `mandatory` always snaps; `proximity` only when close. `scroll-snap-stop: always` stops fast swipes from skipping items.

**Q3. `mandatory` vs `proximity`: which to choose?**

**A.** `mandatory` suits carousels where every position must be a slide. `proximity` suits long page sections or content taller than the viewport, since `mandatory` can make parts of tall content unreachable or feel like a scroll trap. Always test on touch devices and with keyboard.

**Q4. What is the difference between `scroll-padding` and `scroll-margin`?**

**A.** `scroll-padding` is set on the **scroll container** and shrinks the "snapport" (like an inset), useful for a sticky header or edge gutters. `scroll-margin` is set on the **child/target** and offsets its own snap area or anchor target. Common use: `html { scroll-padding-top: 70px }` or `h2 { scroll-margin-top: 70px }`.

**Q5. Can CSS scroll snap replace carousel libraries? What does it lack?**

**A.** For simple swipe carousels, yes: native momentum, accessible, no JS, performant. It lacks: built-in prev/next buttons, pagination dots / active slide state, autoplay, infinite loop, and cross-browser consistency of the newest APIs. You add small JS (`scrollBy`, `IntersectionObserver`) or use a light library such as Embla.

## [98. CSS Aspect-ratio](../../css/advanced/98-css-aspect-ratio.md)

**Q1. What does `aspect-ratio` do and why was it introduced?**

**A.** It sets a preferred width-to-height ratio so the browser can compute one dimension from the other. It replaced the `padding-top` percentage hack, makes responsive media boxes easy, and reserves space before images/videos load, which prevents layout shift (CLS).

**Q2. What happens if you set `width`, `height`, and `aspect-ratio` together?**

**A.** Explicit width and height win, and the ratio is ignored, because there is nothing left to compute. The ratio is only used when at least one dimension is `auto`. For stretch layouts (flex `align-items: stretch`, grid) the stretched size can also override it.

**Q3. How do you stop content from breaking the ratio?**

**A.** `aspect-ratio` is a preferred ratio: with `min-height: auto` the box grows if content is taller. Set `min-height: 0` and `overflow: hidden` (or `auto`) to force the ratio, or make the content scale. For images use `object-fit: cover` so they fill without distortion.

**Q4. How do you avoid layout shift with images?**

**A.** Add `width` and `height` attributes in the HTML (browsers use them to compute an intrinsic aspect ratio) with CSS `img { max-width: 100%; height: auto; }`, or set `aspect-ratio` in CSS. With Next.js `<Image>`, provide `width`/`height` or use `fill` in a container with `aspect-ratio`.

**Q5. What does `aspect-ratio: auto 16 / 9` mean?**

**A.** Use the element's natural ratio when it has one (an image once loaded); until then (or for elements with no natural ratio) use 16/9. It is helpful for lazy-loaded images and embeds, because the box has the right shape before the content arrives and then adapts to the real ratio.

## [99. CSS Logical Properties](../../css/advanced/99-css-logical-properties.md)

**Q1. What are CSS logical properties and why use them?**

**A.** They describe spacing, sizing and positioning relative to the writing direction (inline/block, start/end) instead of physical sides (left/right/top/bottom). They make a layout work for LTR and RTL (and vertical writing modes) with one stylesheet, removing duplicated `[dir="rtl"]` overrides.

**Q2. What do "inline" and "block" mean?**

**A.** The inline axis is the direction text runs within a line (horizontal in English and Arabic, vertical in traditional Japanese vertical text). The block axis is the direction new blocks stack (vertical in English). `inline-size` replaces `width` and `block-size` replaces `height` in horizontal writing modes.

**Q3. Convert `margin-left: auto; margin-right: auto; padding-top: 8px; padding-bottom: 8px; text-align: left;` to logical.**

**A.** `margin-inline: auto; padding-block: 8px; text-align: start;`.

**Q4. What does not flip automatically in RTL?**

**A.** Physical-only things: `transform: translateX()`, `background-position: left`, `linear-gradient(to right)`, `box-shadow` x-offsets, rotation direction, and directional icons (arrows, chevrons, back buttons). Handle them with `[dir="rtl"]` selector, `:dir(rtl)` (Chrome 120+, Firefox 49+, Safari 16.4+), or Tailwind `rtl:` variant. Flexbox and grid do follow direction automatically.

**Q5. Browser support and migration strategy?**

**A.** Core logical properties (margin/padding/border `-inline|-block`, `inline-size`, `block-size`, `inset-*`, `text-align: start/end`) work in all modern browsers since 2020-2021. Migrate gradually: new code logical-first, convert components during refactors, enforce with a Stylelint rule. Physical and logical properties can be mixed, but remember source order: they map to the same underlying property, so the last one wins.
