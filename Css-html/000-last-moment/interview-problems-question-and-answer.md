# Interview Problems Q&A

## Important scenario Q&A

**Q. A modal removes its trigger after submit. Where should focus go?**

**A.** Return focus to the trigger when it exists. Otherwise choose the next logical control or destination heading and test both cases.

**Q. A measurement alarm uses red and green alone. How do you make it understandable?**

**A.** Include status text or an icon with a meaningful accessible name, use sufficient contrast and ensure the alarm is distinguishable without color.

## [111. Build a Responsive Navbar](../interview-problems/111-responsive-navbar/notes.md)

**Q1. How do you build a hamburger menu without JavaScript?**

**A.** Use the checkbox hack: a hidden `<input type="checkbox">`, a `<label for>` as the hamburger, and CSS `:checked ~ .menu` to open it. Drawback: accessibility is weaker (closed links stay focusable and there is no `aria-expanded`), so for production use a `<button>` with `aria-expanded` and a little JS.

**Q2. Why mobile-first, and how do you choose the breakpoint?**

**A.** Write simple mobile CSS as default and add features with `min-width` queries. It ships less override code and performs better on phones. Choose the breakpoint where the content breaks (when links stop fitting), not from a device name; 768px is a common starting point.

**Q3. How do you animate the menu opening, since `height: auto` does not transition?**

**A.** Transition `max-height` from 0 to a safe large value, or use `grid-template-rows: 0fr` to `1fr` with an inner `overflow: hidden` child (smooth, exact height). Newer: `interpolate-size: allow-keywords` (Chromium) lets `height: auto` transition.

**Q4. How do you keep the navbar fixed at the top?**

**A.** `position: sticky; top: 0` keeps it in flow and sticks on scroll (parent must not have `overflow: hidden`). `position: fixed` removes it from flow, so you must add top padding to the body. Always set `z-index`.

**Q5. What accessibility features should a navbar have?**

**A.** `<nav aria-label>`, a skip link, `aria-current="page"` for the active link, button with `aria-expanded` and `aria-controls`, visible `:focus-visible`, keyboard support (Esc to close), tap targets at least 44px, and `prefers-reduced-motion`.

## [112. Build a Card Component](../interview-problems/112-card-component/notes.md)

**Q1. How do you make all cards in a row the same height with buttons aligned at the bottom?**

**A.** Put cards in a Grid (or flex row); items stretch to equal height by default. Make each card a flex column and give the body `flex: 1` (or `margin-top: auto` on the footer). For aligning inner sections across cards (title, text, button), use subgrid.

**Q2. How do you keep image proportions and avoid layout shift?**

**A.** Use `aspect-ratio: 16/9` on the wrapper (or width/height attributes on `<img>`) and `object-fit: cover` so the image fills the box without distortion. Add `loading="lazy"` for below-the-fold images.

**Q3. How do you make the entire card clickable while keeping a button inside?**

**A.** Use the stretched-link pattern: card is `position: relative`, the main link's `::after` is `position: absolute; inset: 0`. Interactive children (button) get `position: relative; z-index: 2`. Avoid nesting an `<a>` inside another `<a>` or a `<button>` inside `<a>` (invalid HTML).

**Q4. How do you truncate text to a fixed number of lines?**

**A.** `display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 3; overflow: hidden;` (with standard `line-clamp: 3` added). Works in all modern browsers. For one line: `white-space: nowrap; overflow: hidden; text-overflow: ellipsis`.

**Q5. How do you create a responsive card grid without media queries?**

**A.** `grid-template-columns: repeat(auto-fill, minmax(280px, 1fr))` (use `auto-fit` to stretch the remaining cards when fewer than a row). Each column is at least 280px and shares leftover space.

## [113. CSS Centering (5 Different Ways)](../interview-problems/113-css-centering/notes.md)

**Q1. How do you center a div horizontally and vertically?**

**A.** Easiest: parent `display:flex; justify-content:center; align-items:center;` or `display:grid; place-items:center`. Parent needs a height (e.g. `min-height:100vh`) for vertical centering to be visible.

**Q2. Why does `translate(-50%, -50%)` work in the absolute method?**

**A.** `top/left:50%` measures from the parent and positions the child's top-left corner at the centre. `translate(-50%,-50%)` percentages are relative to the child's own size, so it shifts the child back by half its width/height. No need to know the size.

**Q3. What is the difference between `justify-content` and `align-items`?**

**A.** `justify-content` aligns along the main axis (row by default, so horizontal); `align-items` aligns along the cross axis (vertical by default). With `flex-direction: column` they swap roles.

**Q4. How do you center horizontally only?**

**A.** Block with a width: `margin: 0 auto`. Inline content: `text-align:center` on the parent. Flex: `justify-content:center`. Grid: `justify-items:center`.

**Q5. When would you still use absolute + transform instead of flex?**

**A.** When the centered element must be taken out of flow (overlay, badge, tooltip, modal over other content), or when you cannot change the parent's `display`. Note: transform can blur text on fractional pixels, and `margin:auto` with `inset:0` is a blur-free alternative if size is fixed.

## [114. Build a Modal/Popup](../interview-problems/114-modal/notes.md)

**Q1. How do you build an accessible modal?**

**A.** Use `<dialog>` + `showModal()`; or `role="dialog" aria-modal="true"` with `aria-labelledby`, trap focus inside, close on Esc, return focus to the opener, make the background `inert`.

**Q2. Why does `<dialog>.showModal()` not need z-index?**

**A.** It is rendered in the browser's top layer, above all stacking contexts, so ancestor `z-index`/`overflow` cannot hide it.

**Q3. How do you stop the background page from scrolling?**

**A.** `body { overflow: hidden }` while open (here via `body:has(dialog[open])`, or a JS class toggle). Also consider `overscroll-behavior: contain` on the modal.

**Q4. `show()` vs `showModal()`?**

**A.** `show()` opens a non-modal dialog (no backdrop, background stays interactive). `showModal()` makes it modal: backdrop, inert background, Esc closes.

**Q5. How do you close when clicking outside?**

**A.** With `<dialog>`, a backdrop click targets the dialog element itself; compare click coordinates with `getBoundingClientRect()`. With a div-based overlay, add an onClick on the overlay and `stopPropagation` on the content.

## [115. Build a Responsive Grid Layout](../interview-problems/115-responsive-grid/notes.md)

**Q1. Explain `repeat(auto-fit, minmax(200px, 1fr))`.**

**A.** Create as many columns as fit, each at least 200px wide, and let them share leftover space equally (`1fr`). The column count changes with container width, so no media queries.

**Q2. `auto-fit` vs `auto-fill`?**

**A.** Both create as many tracks as fit. With few items, `auto-fill` keeps the empty tracks (items stay small), while `auto-fit` collapses empty tracks so items stretch to fill the row.

**Q3. Grid vs Flexbox for this layout?**

**A.** Grid is two-dimensional (rows and columns together), so the last row aligns with the rest. Flex wrap is one-dimensional, so the last row stretches or misaligns. Use Grid for page and card grids, Flex for rows of items.

**Q4. What is `fr`?**

**A.** A fractional unit: a share of the free space after fixed sizes and gaps are taken out. `1fr 2fr` gives 1/3 and 2/3.

**Q5. How do you make a grid mobile first?**

**A.** Write the single column by default, then add `@media (min-width: ...)` blocks to add columns on larger screens.

## [116. CSS Triangle using borders](../interview-problems/116-css-triangle/notes.md)

**Q1. How do you make a triangle with CSS?**

**A.** Zero width/height box with a solid border. Make three borders transparent and one coloured. E.g. up triangle: `border-width: 0 40px 70px; border-color: transparent transparent #000`.

**Q2. Why does this work?**

**A.** Where two borders meet, the browser draws a 45-degree diagonal joint. With a 0x0 content box the four borders become four triangles; transparent ones vanish.

**Q3. How do you control height and width of the triangle?**

**A.** The coloured border's thickness is the height; the two transparent side borders add up to the base width. Make the sides larger for a wider triangle.

**Q4. Other ways to draw a triangle?**

**A.** `clip-path: polygon(50% 0, 100% 100%, 0 100%)`, inline SVG `<polygon>`, a rotated square with `transform: rotate(45deg)` (used for tooltips with a border), or a conic/linear gradient.

**Q5. Border triangle vs clip-path?**

**A.** Border triangles work in every browser and are tiny but cannot have borders or shadows easily. `clip-path` is more flexible (any polygon, gradients) but clips box-shadow and borders too.

## [117. Sticky Header](../interview-problems/117-sticky-header/notes.md)

**Q1. `fixed` vs `sticky`?**

**A.** `fixed` is removed from the flow and positioned against the viewport always. `sticky` stays in the flow and only becomes fixed-like after crossing its `top` offset, limited to its parent.

**Q2. Why is my `position: sticky` not working?**

**A.** Common causes: no `top`/`bottom` offset; an ancestor has `overflow: hidden/auto/scroll`; the parent is as tall as the sticky element (no room to stick); a flex/grid child stretched by `align-items: stretch` (use `align-self: start`).

**Q3. How do you stop anchor links from hiding under a sticky header?**

**A.** `scroll-padding-top` on `html` (or `scroll-margin-top` on targets) equal to the header height.

**Q4. How would you hide the header on scroll down and show it on scroll up?**

**A.** Track the last `scrollY` in a scroll handler; if it increased, add a class with `transform: translateY(-100%)`, otherwise remove it. Transform is cheap (compositor only).

**Q5. Why use a passive scroll listener, or IntersectionObserver?**

**A.** `{ passive: true }` promises not to call `preventDefault`, so the browser can scroll without waiting on JS. IntersectionObserver with a sentinel element avoids scroll events entirely.

## [118. Hamburger Menu Animation](../interview-problems/118-hamburger-menu/notes.md)

**Q1. How do you animate a hamburger icon into an X?**

**A.** Three lines (spans or `::before/::after`); on open, rotate the top by 45deg and the bottom by -45deg after translating them to the middle, and fade the middle one.

**Q2. Why animate `transform` and `opacity` only?**

**A.** They run on the compositor/GPU and do not trigger layout or paint of siblings, so animation stays at 60fps. Animating `top`, `height` or `margin` triggers layout.

**Q3. How do you make it accessible?**

**A.** Use a real `<button>`, an `aria-label`, `aria-expanded` that matches the state, `aria-controls` pointing at the menu, a visible focus ring, and close on Esc. Hide a closed menu with `visibility:hidden`/`display:none` so it is not tabbable.

**Q4. Why `visibility: hidden` on the closed menu instead of just opacity 0?**

**A.** With opacity 0 the links are still focusable and clickable. `visibility: hidden` removes them from interaction and from the accessibility tree, and it can still transition.

**Q5. CSS-only version?**

**A.** Use a hidden checkbox plus label, with `input:checked ~ .menu` and `:checked + label .line` selectors. Works without JS but is weaker for accessibility; `:has()` can also react to state.

## [119. CSS Loading Spinner](../interview-problems/119-loading-spinner/notes.md)

**Q1. How do you make a CSS spinner?**

**A.** A circle with a light border and one coloured side (`border-top-color`), then `@keyframes spin { to { transform: rotate(360deg) } }` with `animation: spin 1s linear infinite`.

**Q2. Why `linear` timing for a spinner?**

**A.** Default `ease` slows at start and end of each loop, which looks like a stutter. `linear` keeps constant speed so loops are seamless.

**Q3. Why animate `transform` and not `left` or `border-width`?**

**A.** `transform` and `opacity` are handled by the compositor without layout or paint, so animation stays smooth even when the main thread is busy.

**Q4. How do you make a spinner accessible?**

**A.** `role="status"` (or `aria-live="polite"`) with visually hidden text "Loading...", and respect `prefers-reduced-motion`. For busy regions set `aria-busy="true"`.

**Q5. Spinner vs skeleton?**

**A.** Spinner for short, indeterminate waits (under ~1-2s) or button actions. Skeletons for page/content loading because they show layout and reduce perceived wait and layout shift.

## [120. Responsive Table](../interview-problems/120-responsive-table/notes.md)

**Q1. How do you make a table responsive?**

**A.** Wrap it in `overflow-x: auto` so it scrolls horizontally, or at a breakpoint switch rows to blocks and show header labels with `td::before { content: attr(data-label) }`.

**Q2. Why not put `overflow-x: auto` directly on `<table>`?**

**A.** A table has `display: table`, and overflow does not apply the way it does on a block box. Put the overflow on a wrapper div.

**Q3. How do you keep accessibility when using `display:block` on table parts?**

**A.** Changing `display` on table elements can drop table semantics in some browsers/screen readers. Add `role="table"`, `role="row"`, `role="cell"` or hide thead with clip (not `display:none`). Prefer the scroll wrapper when semantics matter.

**Q4. How do you keep the first column visible while scrolling?**

**A.** `position: sticky; left: 0; background: #fff; z-index: 1` on the first `th`/`td`, inside the scroll container.

**Q5. When use scroll vs cards?**

**A.** Scroll when users compare many columns (finance, analytics). Cards when each row is an independent entity with few important fields (orders, contacts).

## [121. Image Gallery with Grid](../interview-problems/121-image-gallery/notes.md)

**Q1. How do you make some grid items bigger than others?**

**A.** `grid-column: span 2` and `grid-row: span 2` (or explicit line numbers like `1 / 3`). Combined with `grid-auto-rows` for a fixed row height.

**Q2. What does `grid-auto-flow: dense` do and what is the catch?**

**A.** It lets the auto-placement algorithm back-fill earlier holes with later items. The catch: visual order can differ from DOM order, which hurts keyboard/screen-reader order.

**Q3. `object-fit: cover` vs `contain`?**

**A.** `cover` fills the box and crops overflow; `contain` fits the whole image and leaves empty space. Use `object-position` to choose which part is kept.

**Q4. `auto-fill` vs `auto-fit` here?**

**A.** With many items they behave the same. With few items `auto-fit` stretches tiles; `auto-fill` keeps empty columns so tile sizes stay stable, usually preferred for galleries.

**Q5. How do you avoid layout shift and slow loading?**

**A.** Set `width`/`height` (or `aspect-ratio`), use `loading="lazy"` for below-the-fold images, modern formats (WebP/AVIF), `srcset`/`sizes`, or `next/image`.

## [122. CSS Tooltip](../interview-problems/122-css-tooltip/notes.md)

**Q1. How do you create a tooltip with only CSS?**

**A.** Anchor with `position: relative`, add a pseudo-element `::after` with `content: attr(data-tip)` positioned absolutely, hide it with opacity/visibility, show it on `:hover`/`:focus-visible`.

**Q2. Why `pointer-events: none` on the hidden tooltip?**

**A.** Otherwise an invisible bubble sits over other elements and blocks clicks or causes hover flicker.

**Q3. Why use opacity + visibility instead of display none?**

**A.** `display` cannot transition. `opacity` fades, and `visibility` removes it from interaction/accessibility after the fade (visibility is discretely animatable).

**Q4. What are the accessibility requirements?**

**A.** Show on keyboard focus too, use `role="tooltip"` and `aria-describedby`, keep it visible while the pointer is over it, and let users dismiss with Esc (WCAG 1.4.13: dismissible, hoverable, persistent). Pseudo-element content is not reliably announced, so use a real element for important info.

**Q5. What are the limits of CSS-only tooltips?**

**A.** They can be clipped by parents with `overflow: hidden`, cannot flip near viewport edges, are not announced reliably, and have no touch behaviour. Use Floating UI, Radix, or the Popover API with anchor positioning (newer; check browser support).

## [123. Form Styling](../interview-problems/123-form-styling/notes.md)

**Q1. `:focus` vs `:focus-visible`?**

**A.** `:focus` matches whenever an element has focus, including mouse clicks. `:focus-visible` matches only when the browser decides focus should be shown (keyboard use, or text inputs), so you avoid focus rings on mouse-clicked buttons while keeping them for keyboard users.

**Q2. `:invalid` vs `:user-invalid`?**

**A.** `:invalid` matches immediately, so empty required fields look red on page load. `:user-invalid` matches only after the user interacted or tried to submit. It is supported in all current evergreen browsers; use `:invalid:not(:placeholder-shown)` as a fallback.

**Q3. Why is `<label for>` important?**

**A.** It links the label to the input: clicking the label focuses the input, the click target is larger, and screen readers announce the label. Alternatively wrap the input inside the label.

**Q4. How do you style native checkboxes/radios easily?**

**A.** `accent-color` for colour. For full custom looks use `appearance: none` plus your own pseudo-element styling, keeping the real input in the DOM.

**Q5. Why do inputs not inherit the page font, and how to fix it?**

**A.** Browsers give form controls their own UA font. Use `font: inherit` on `input, select, textarea, button`.

## [124. CSS Button Hover Effects](../interview-problems/124-button-hover-effects/notes.md)

**Q1. Why not `transition: all`?**

**A.** It animates every changing property, including layout ones like width or padding, which hurts performance and causes unexpected animations. List only what you animate.

**Q2. Which properties are cheap to animate?**

**A.** `transform` and `opacity` (compositor only). `box-shadow`, `background-color` and `color` trigger paint but are fine for small elements. Avoid animating `width`, `height`, `margin`, `top/left` (layout).

**Q3. Order of link/button state pseudo-classes?**

**A.** LVHFA: `:link`, `:visited`, `:hover`, `:focus`, `:active`. Because they have equal specificity, later rules win, so `:active` must come after `:hover`.

**Q4. How do you handle hover on touch devices?**

**A.** Touch devices can leave `:hover` stuck after a tap. Wrap hover styles in `@media (hover: hover)`, and make sure the effect is never the only way to discover information.

**Q5. How do you animate a gradient on hover?**

**A.** Gradients (`background-image`) are not interpolated. Make the gradient wider (`background-size: 200%`) and transition `background-position`, or use an overlay `::before` with `opacity`, or register `@property` custom properties for colours (newer, check support).

## [125. Dark Mode Toggle](../interview-problems/125-dark-mode-toggle/notes.md)

**Q1. How do you implement dark mode in CSS?**

**A.** Define colours as CSS custom properties on `:root`, override the same variables under `[data-theme="dark"]` (or inside `@media (prefers-color-scheme: dark)`), and make every component use `var(--name)`. Switching the theme then means changing one attribute, not rewriting rules.

**Q2. What is `prefers-color-scheme` and how is it different from a toggle?**

**A.** It is a media feature that reports the OS/browser theme (`light` or `dark`). It is automatic but the user cannot override it per site. A toggle gives manual control. Best UX: default to `prefers-color-scheme`, let the toggle override, and save the override in `localStorage`.

**Q3. How do you avoid the "flash of wrong theme" (FOUC)?**

**A.** Apply the theme **before first paint**: put a tiny blocking inline script in `<head>` that reads `localStorage` / the media query and sets `data-theme` on `<html>`. If you wait for `DOMContentLoaded` or a React `useEffect`, the page paints in light mode first and flickers. In SSR frameworks, `next-themes` injects that script.

**Q4. What does the `color-scheme` property do?**

**A.** It tells the browser which schemes an element supports, so native UI (scrollbars, form controls, default canvas and text colours) switches too. Without it, a dark page can still have white scrollbars and a light `<input>` background. Set `color-scheme: dark` in the dark theme (or `<meta name="color-scheme" content="light dark">`).

**Q5. How do you make the toggle accessible?**

**A.** Use a real `<button>` (keyboard support free), add an accessible name (`aria-label`), expose state with `aria-pressed` (or use `role="switch"` with `aria-checked`), keep a visible `:focus-visible` outline, make sure both themes pass WCAG contrast (4.5:1 for text), and respect `prefers-reduced-motion` for the transition.
