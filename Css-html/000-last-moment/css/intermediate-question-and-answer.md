# Intermediate Q&A

## Important scenario Q&A

**Q. A dashboard card fits three columns on one page and one in a sidebar. What drives its layout?**

**A.** Use the width of its container when that determines the design. Test both slots, intermediate widths and browser zoom.

## [69. Flexbox — Complete Guide](../../css/intermediate/69-flexbox.md)

**Q1. What is the difference between `justify-content` and `align-items`?**

**A.** `justify-content` controls alignment along the **main axis** (horizontal in row direction, vertical in column direction). `align-items` controls alignment along the **cross axis** (perpendicular to main axis). In `flex-direction: row` (default): `justify-content` = horizontal, `align-items` = vertical. In `flex-direction: column`: they swap — `justify-content` = vertical, `align-items` = horizontal.

**Q2. What does `flex: 1` mean?**

**A.** `flex: 1` is shorthand for `flex: 1 1 0` meaning: `flex-grow: 1` (will grow to fill available space), `flex-shrink: 1` (will shrink if needed), `flex-basis: 0` (start from zero size). Multiple items with `flex: 1` share available space equally. One item with `flex: 2` and another with `flex: 1` → first item gets twice the space.

**Q3. What is the difference between `align-items` and `align-self`?**

**A.** `align-items` is set on the flex **container** and affects all flex items. `align-self` is set on an individual flex **item** and overrides `align-items` for just that item. Use `align-self: flex-end` on one item to push it to the bottom while others are centered.

**Q4. How is Flexbox different from CSS Grid?**

**A.** Flexbox is **1-dimensional** — lays items in a row OR column (one direction at a time). Best for: navigation bars, centering, components in a line. Grid is **2-dimensional** — controls both rows AND columns simultaneously. Best for: full page layouts, image galleries, complex 2D arrangements. Rule of thumb: use Flexbox for components/1D layouts, Grid for page-level/2D layouts.

**Q5. What happens when you set `display: flex` on a parent?**

**A.** All **direct children** become flex items (not grandchildren). Default behavior: items lay out in a row (`flex-direction: row`), don't wrap (`flex-wrap: nowrap`), align to stretch full height of container (`align-items: stretch`), don't grow (`flex-grow: 0`) but can shrink (`flex-shrink: 1`). The flex container itself behaves as a block element (takes full width).

## [70. Flexbox Properties (justify-content, align-items, flex-wrap)](../../css/intermediate/70-flexbox-properties.md)

**Q1. Difference between `justify-content` and `align-items`?**

**A.** `justify-content` distributes items along the main axis (horizontal in a row, vertical in a column). `align-items` aligns items along the cross axis, within each line. When `flex-direction` changes, their visual roles swap.

**Q2. What does `flex: 1` mean?**

**A.** It is shorthand for `flex-grow: 1; flex-shrink: 1; flex-basis: 0%`. All items with `flex: 1` share the free space equally, regardless of content width. Items with `flex: 1` and a different one with `flex: 2` get a 1:2 split.

**Q3. `align-items` vs `align-content`?**

**A.** `align-items` aligns items inside each flex line. `align-content` distributes the lines themselves along the cross axis, and only has effect when there are multiple lines (`flex-wrap: wrap`) and spare cross-axis space.

**Q4. Why do my flex items not wrap?**

**A.** The default is `flex-wrap: nowrap`, so items shrink to fit. Set `flex-wrap: wrap` (and give items a `flex-basis` or width) to let them flow onto new lines. Add `gap` for spacing.

**Q5. Why does long text overflow its flex child instead of truncating?**

**A.** A flex item has `min-width: auto`, so it cannot shrink below its content size. Set `min-width: 0` (or `overflow: hidden`) on the item to allow shrinking, then add `text-overflow: ellipsis`.

## [71. CSS Grid — Complete Guide](../../css/intermediate/71-css-grid.md)

**Q1. What is the difference between CSS Grid and Flexbox?**

**A.** Flexbox is 1-dimensional** — it lays items in one direction (row OR column). Best for: navbars, centering, lists of items. **Grid is 2-dimensional** — it controls rows AND columns simultaneously. Best for: page layouts, image galleries, complex 2D designs. They can be used together: Grid for the page layout, Flexbox inside grid cells for component layouts.

**Q2. What is the `fr` unit in CSS Grid?**

**A.** `fr` (fractional unit) represents a fraction of the available space in the grid container. `grid-template-columns: 1fr 2fr 1fr` — total 4 parts; column 1 gets 1/4, column 2 gets 2/4 (double), column 3 gets 1/4. Unlike percentages, `fr` accounts for gap spacing automatically. `repeat(3, 1fr)` is shorthand for `1fr 1fr 1fr`.

**Q3. What does `repeat(auto-fill, minmax(200px, 1fr))` do?**

**A.** Creates as many columns as fit in the container where each column is at least 200px wide. If the container is 800px: 4 columns of 200px. If 650px: 3 columns (each ~217px due to `1fr` stretching). This creates a responsive grid WITHOUT any media queries — as the viewport shrinks, columns automatically reduce. `auto-fill` creates empty columns if items don't fill; `auto-fit` collapses empty columns.

**Q4. How do you place a grid item in a specific position?**

**A.** Use `grid-column` and `grid-row` with line numbers or `span`: `grid-column: 1 / 3` = starts at line 1, ends at line 3 (spans 2 columns). `grid-column: span 2` = spans 2 columns from current position. `grid-area: header` = places in named area (defined in `grid-template-areas` on container). Negative line numbers (-1) count from the end.

**Q5. What is `grid-template-areas` and how do you use it?**

**A.** Named areas define a visual map of your layout using strings. Each row is a string, areas with the same name merge into one. A `.` means empty cell. Example:
```css
grid-template-areas:
  "header header header"  /* 3 columns wide */
  "sidebar main main"     /* sidebar = 1 col, main = 2 cols */
  "footer footer footer";
```
Items reference areas with `grid-area: header`. Makes layouts readable and easy to redesign by changing the template strings.

## [72. Grid Properties (template-columns, rows, gap, areas)](../../css/intermediate/72-grid-properties.md)

**Q1. What is the `fr` unit?**

**A.** A fraction of the available free space in the grid container. `grid-template-columns: 1fr 2fr` gives the second column twice the width of the first after any fixed tracks and gaps are subtracted.

**Q2. Explain `repeat(auto-fit, minmax(200px, 1fr))`.**

**A.** Create as many columns as fit, each at least 200px and growing equally to fill the row. `auto-fit` collapses empty tracks so items stretch; `auto-fill` keeps empty tracks so items stay at their size. It gives a responsive card grid without media queries.

**Q3. `auto-fill` vs `auto-fit`?**

**A.** They differ only when there are fewer items than could fill the row. `auto-fill` keeps the empty columns (items don't grow into them). `auto-fit` collapses them to 0, so the existing items grow to fill the row.

**Q4. What are `grid-template-areas` and how do you use them?**

**A.** A way to name regions of the grid in a string-based diagram. Each string is a row, each word a column, and a repeated name spans cells (must form a rectangle). Items opt in with `grid-area: name`. Use `.` for an empty cell. You can redefine the areas in a media query to rearrange a page.

**Q5. `justify-items` vs `justify-content` in grid?**

**A.** `justify-items` aligns each item inside its own cell (horizontal axis). `justify-content` aligns the whole set of tracks within the container when the grid is narrower than the container. Same pattern for `align-*` on the vertical axis.

## [73. Flexbox vs Grid — When to Use](../../css/intermediate/73-flexbox-vs-grid.md)

**Q1. What is the main difference between Flexbox and Grid?**

**A.** Flexbox is one-dimensional: it lays items along a single axis (row or column) and sizing is content-driven. Grid is two-dimensional: you define rows and columns and place items into them, so it is layout-driven.

**Q2. When would you choose Grid over Flexbox?**

**A.** When aligning in both directions (page layouts, dashboards, image galleries, forms with label/input columns), when items in different rows must line up in columns, when items must overlap, or when you want a responsive card grid via `repeat(auto-fit, minmax())`.

**Q3. When Flexbox over Grid?**

**A.** For one-dimensional component layouts: navbars, toolbars, button groups, tags, centering one thing, vertical stacks (`flex-direction: column`), and when items should grow, shrink or be pushed apart with `margin: auto`.

**Q4. Can you use both together?**

**A.** Yes, and you should. Typical page: Grid for the shell and card list, Flexbox for the navbar and the insides of each card. A grid item can itself be a flex container and the other way around.

**Q5. Why does the last row look different in a wrapped flex layout?**

**A.** Each flex line is laid out independently, so the last line's items grow to fill their line (with `flex-grow`) and do not align with the columns above. Grid has real columns, so every row shares the same track sizes.

## [74. CSS Responsive Design](../../css/intermediate/74-css-responsive-design.md)

**Q1. What is responsive web design?**

**A.** An approach where one codebase adapts to many screen sizes using fluid layouts (relative units, flex, grid), flexible images (`max-width: 100%`) and media queries, plus the viewport meta tag so mobile browsers use the real device width.

**Q2. Why do we need the viewport meta tag?**

**A.** Without it mobile browsers render the page at a virtual ~980px width and scale it down, so your media queries based on small widths never trigger. `width=device-width, initial-scale=1` tells the browser to use the actual device width.

**Q3. Responsive vs adaptive design?**

**A.** Responsive is fluid: the layout continuously stretches/reflows between breakpoints. Adaptive uses a few fixed layouts chosen for specific widths (it snaps). Responsive is the modern standard.

**Q4. How do you make images responsive?**

**A.** `img { max-width: 100%; height: auto; }` for scaling. For performance use `srcset` + `sizes` or `<picture>` to serve different file sizes, set `width`/`height` or `aspect-ratio` to avoid layout shift, and `object-fit: cover` for cropping.

**Q5. How do you decide breakpoints?**

**A.** By content, not devices: shrink the browser until the layout breaks, then add a breakpoint there. In practice teams standardise a small set (e.g. 640/768/1024/1280) and use a mobile-first approach with `min-width`. Prefer intrinsic techniques (auto-fit grid, flex-wrap, clamp) to reduce the number of breakpoints.

## [75. Media Queries](../../css/intermediate/75-media-queries.md)

**Q1. What is a media query and what is its syntax?**

**A.** A CSS conditional rule: `@media (min-width: 768px) { ... }`. The rules inside apply only when the condition is true. Conditions can test width, height, orientation, resolution, hover/pointer capability and user preferences.

**Q2. `min-width` vs `max-width` in media queries?**

**A.** `min-width: 768px` applies at 768px and above (used mobile-first). `max-width: 767px` applies at 767px and below (desktop-first). Mixing both defines a range: `(min-width: 600px) and (max-width: 899px)`.

**Q3. How do you combine multiple conditions?**

**A.** `and` for all conditions, comma for any (OR), `not` to negate: `@media (min-width: 600px) and (orientation: landscape)`, `@media (max-width: 500px), print`. Modern range syntax: `(600px <= width <= 900px)`.

**Q4. How do you support dark mode and reduced motion?**

**A.** `@media (prefers-color-scheme: dark) { :root { --bg: #111; } }` and `@media (prefers-reduced-motion: reduce) { * { animation: none; transition: none; } }`. These respect OS-level user settings.

**Q5. Media query vs container query?**

**A.** A media query responds to the viewport or device; a container query (`@container`) responds to the size of a parent container, so a reusable component adapts wherever it is placed (sidebar vs main). Container queries are supported in all current evergreen browsers (Chrome 105+, Safari 16+, Firefox 110+).

## [76. Mobile First vs Desktop First](../../css/intermediate/76-mobile-first-vs-desktop-first.md)

**Q1. What is mobile-first design?**

**A.** Designing and coding for the smallest screen first, with base CSS for phones and `min-width` media queries that progressively enhance for larger viewports. It prioritises essential content and keeps CSS simple.

**Q2. Why prefer mobile first?**

**A.** Most traffic is mobile; Google indexes the mobile version first; phones get less CSS and fewer overrides, helping performance; layouts grow from a simple base (progressive enhancement) so there is less undoing; and it forces content prioritisation. Tailwind and Bootstrap are built this way.

**Q3. What media query does each approach use?**

**A.** Mobile first uses `min-width` (e.g. `@media (min-width: 768px)`). Desktop first uses `max-width` (e.g. `@media (max-width: 767px)`).

**Q4. Is there any case for desktop first?**

**A.** Yes: existing desktop-only applications (internal admin tools, dense data dashboards, B2B software) where most users sit at desktops. Also a hybrid is fine for a few rules like "hide only on phones". The key is consistency within the codebase.

**Q5. In Tailwind, why does `md:w-full w-1/2` or `lg:hidden` sometimes behave unexpectedly?**

**A.** Because Tailwind is mobile first: unprefixed classes apply to all sizes, and `md:` applies at 768px and **up**. So `lg:hidden` hides at 1024px+ (desktop), not on large only. To hide on mobile use `hidden md:block`; to hide only below md use `max-md:hidden`.

## [77. CSS Variables (Custom Properties)](../../css/intermediate/77-css-variables.md)

**Q1. What are CSS Custom Properties and how do you declare and use them?**

**A.** They are author-defined properties whose names start with `--`. Declare with `--name: value;` (usually in `:root`) and read with `var(--name, fallback)`. They participate in the cascade and inherit, so child elements can read and override them.

**Q2. How are CSS variables different from Sass/Less variables?**

**A.** Sass variables are compile-time: they are replaced by plain values before the browser sees the CSS, so they cannot change at runtime and have no knowledge of the DOM. CSS variables are runtime: they follow the cascade and inheritance, can be scoped to an element, changed by JS (`setProperty`), and changed inside media queries. Sass can still do things CSS cannot (loops, functions), so they are often used together.

**Q3. Why declare variables on `:root`? What is the scope of a custom property?**

**A.** `:root` matches `<html>`, so every element inherits the variable (global scope). Scope is lexical in the DOM: a variable declared on `.card` is only visible to `.card` and its descendants. A closer declaration wins, so you can override a global token locally (like `.promo { --btn-bg: gold }`).

**Q4. How do you implement dark mode with CSS variables?**

**A.** Define colour tokens in `:root` for light theme, override the same names inside `[data-theme="dark"]` (or `@media (prefers-color-scheme: dark)`), and write components using only `var(--bg)`, `var(--text)`. Toggle the attribute with JS and save the choice in localStorage. No component needs a dark-specific rule.

**Q5. Can you use `var()` in media queries? What happens with invalid values or missing variables?**

**A.** No. `@media (min-width: var(--bp))` does not work because variables are resolved on elements, not in the at-rule condition. For a missing variable, the fallback is used if given (`var(--x, 10px)`). If there is no fallback, or the value is invalid for that property, the declaration becomes "invalid at computed-value time", and the property falls back to `inherit` or `initial` depending on whether it inherits naturally.

## [78. CSS Transitions](../../css/intermediate/78-css-transitions.md)

**Q1. What is a CSS transition and what are its four properties?**

**A.** A transition smoothly interpolates a property between two values over time. The four parts are `transition-property` (what), `transition-duration` (how long, required), `transition-timing-function` (speed curve), and `transition-delay` (wait). Shorthand: `transition: opacity 0.3s ease 0.1s`.

**Q2. What is the difference between transition and animation?**

**A.** A transition needs a trigger (hover, class change) and only goes from state A to state B (and back). An animation (`@keyframes`) can run automatically, has multiple steps, can loop, alternate, pause, and does not need a trigger. Use transitions for simple state changes, animations for complex or looping motion.

**Q3. Which properties are good to animate for performance, and why?**

**A.** `transform` and `opacity`. They can be handled on the compositor (GPU) without triggering layout or paint on the main thread. Animating `width`, `height`, `top`, `left`, or `margin` forces layout every frame, which can drop below 60fps. Use `transform: translate/scale` in place of `top/left/width`.

**Q4. Why does my hover transition work only one way, and where should the `transition` property go?**

**A.** The browser uses the transition defined on the element's destination state. If `transition` is only inside `:hover`, the hover-in animates, but un-hover uses the base state (no transition), so it snaps back. Put `transition` on the base selector to animate both directions. You can also deliberately set different values in each state (fast in, slow out).

**Q5. Can you transition `display: none` to `block` or `height: auto`? How do you work around it?**

**A.** Classically no: those values are discrete or non-numeric. Workarounds: animate `opacity` plus `visibility`, animate `max-height` to a large number, or use `grid-template-rows: 0fr` to `1fr` (supported in modern browsers). Newer option: `transition-behavior: allow-discrete` with `@starting-style` (Chrome 117+, Safari 17.4+, Firefox 129+). Always check support before relying on it.

## [79. CSS Animations (@keyframes)](../../css/intermediate/79-css-animations-keyframes.md)

**Q1. What is the difference between CSS transitions and CSS animations?**

**A.** Transitions animate from state A to B when a property changes (needs a trigger), with only two endpoints. Animations use `@keyframes` with any number of steps, can start automatically, loop (`infinite`), alternate, delay, pause, and fill. Choose transitions for hover/focus feedback, animations for loaders, attention effects, and multi-step sequences.

**Q2. Explain `animation-fill-mode`.**

**A.** It controls what styles apply before and after the animation runs. `none`: element returns to its normal style when done. `forwards`: keeps the last keyframe's styles. `backwards`: applies the first keyframe during the delay. `both`: does both. Without `forwards`, an entrance animation snaps back to the original (often invisible) state at the end.

**Q3. How do you make an animation loop and alternate back and forth?**

**A.** `animation-iteration-count: infinite` loops it forever, and `animation-direction: alternate` plays forward then backward each cycle. Example: `animation: pulse 1s ease-in-out infinite alternate`. Note that `alternate` reverses the easing too.

**Q4. How do you keep animations performant and accessible?**

**A.** Animate `transform` and `opacity` only, so work stays on the compositor and avoids layout and paint. Use `will-change` sparingly. For accessibility, wrap decorative motion in `@media (prefers-reduced-motion: reduce)` to disable it, avoid rapid flashing (more than 3 flashes per second), and give users a way to pause long-running motion.

**Q5. Where does `animation-timing-function` apply, and how do you make a spinner look smooth?**

**A.** The timing function applies between each pair of keyframes, not over the whole animation. With the default `ease`, a rotating spinner would slow at each keyframe boundary. Use `linear` for constant motion (spinners, marquees). For bouncy or natural motion use `ease-in-out` or `cubic-bezier`, and you can override per keyframe: `50% { animation-timing-function: ease-out; ... }`.

## [80. CSS Transform (translate, rotate, scale, skew)](../../css/intermediate/80-css-transform.md)

**Q1. What are the main 2D transform functions?**

**A.** `translate(x, y)` moves, `rotate(angle)` turns around the origin, `scale(sx, sy)` resizes visually, `skew(ax, ay)` slants, and `matrix()` combines all. They are combined as a space-separated list in one `transform` declaration, for example `transform: translate(10px, 20px) rotate(10deg) scale(1.1)`.

**Q2. Why is `transform` better than `top`/`left`/`margin` for moving elements?**

**A.** Transforms do not trigger layout; they change only how the element is painted/composited, so surrounding elements do not reflow and the browser can run the effect on the GPU. Changing `top/left` forces layout and paint on each frame, which can cause jank. The old position remains reserved in layout when using transform.

**Q3. Does the order of transform functions matter?**

**A.** Yes. Transforms are applied right-to-left in terms of coordinate systems: each function changes the coordinate space for the next. `translateX(100px) rotate(45deg)` moves along the original x-axis then rotates in place at the new spot. `rotate(45deg) translateX(100px)` rotates the axes first, so the movement goes diagonally.

**Q4. What is `transform-origin`, and what is the default?**

**A.** It is the fixed point around which rotate, scale and skew happen. The default is `50% 50%` (center). Setting `transform-origin: top left` makes a rotation swing around the top-left corner; for a dropdown that grows from its anchor, use `transform-origin: top`.

**Q5. How do you center an absolutely positioned element using transform? And what side effect does `transform` have?**

**A.** Set `position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%);`. The percentages in `translate` refer to the element's own size, so no fixed width/height is needed. Side effects: a transform creates a new stacking context and becomes the containing block for `position: fixed` descendants, and it can blur text if it results in half-pixel positions. Modern alternatives: Flexbox/Grid `place-items: center`, or `inset: 0; margin: auto`.

## [81. CSS Shadows (box-shadow, text-shadow)](../../css/intermediate/81-css-shadows.md)

**Q1. Explain the box-shadow syntax.**

**A.** `box-shadow: [inset] offset-x offset-y blur spread colour`. Offsets move the shadow, `blur` softens the edge (no negatives), `spread` grows or shrinks it, `colour` is its colour, and `inset` draws it inside. Offset-x and offset-y are required. Multiple shadows are separated by commas.

**Q2. How do you add multiple shadows, and which one is on top?**

**A.** Separate them with commas. The first shadow in the list is painted on top. Layering a small, tight shadow with a large, soft one gives a more realistic depth, as in Material Design elevation.

**Q3. What is the difference between `box-shadow` and `filter: drop-shadow()`?**

**A.** `box-shadow` follows the element's rectangular border box (including border-radius) and can use `spread` and `inset`. `drop-shadow()` follows the actual rendered alpha shape, such as a transparent PNG, SVG or text with transparency, so the shadow hugs the shape. `drop-shadow` has no spread or inset. Also, `clip-path` clips box-shadow away, so for clipped shapes apply `drop-shadow` on a parent.

**Q4. How can you create a focus ring or border without shifting layout?**

**A.** Use `box-shadow: 0 0 0 3px colour` (zero offsets and blur, positive spread). Shadows do not take space in the layout, while changing `border-width` would resize the element. Using `outline` with `outline-offset` also avoids layout shift and is better for accessibility because it shows in forced-colors mode; box-shadow rings disappear in Windows high contrast mode, so keep a transparent outline as backup.

**Q5. Are shadows expensive, and how do you animate them efficiently?**

**A.** Yes: shadows with large blur are costly to paint, and animating `box-shadow` forces a repaint every frame. A cheaper pattern is to render the target shadow on a pseudo-element and animate its `opacity` (and `transform` on the element). Also limit the number of heavily shadowed elements on one screen, especially long lists.

## [82. CSS Gradients (linear, radial)](../../css/intermediate/82-css-gradients.md)

**Q1. What types of CSS gradients exist and what are they used for?**

**A.** `linear-gradient` (blends along a line/angle, for banners, buttons), `radial-gradient` (blends outward from a centre, for spotlights and glows), and `conic-gradient` (blends around a centre point, for pie charts and colour wheels). Each also has a `repeating-` variant for stripes and patterns.

**Q2. Is a gradient a colour or an image? What does that imply?**

**A.** It is an `<image>` value, not a `<color>`. It can only be used where images are accepted: `background-image`, `border-image`, `list-style-image`, `mask-image`, `content`. It cannot be used in `background-color` or `color` directly (use `background-clip: text` for text). Because it is an image, it cannot be smoothly transitioned; animate `background-position` or `background-size` instead.

**Q3. How do you create a hard colour line (no blending) in a gradient?**

**A.** Put two colour stops at the same position, for example `linear-gradient(90deg, red 50%, blue 50%)`. Same trick builds stripes, pie slices in `conic-gradient`, and progress bars.

**Q4. How do you put readable text on an image using gradients?**

**A.** Layer a dark gradient over the image as multiple backgrounds: `background: linear-gradient(to top, rgba(0,0,0,.7), transparent), url(photo.jpg) center/cover;` The first listed layer is on top. This keeps the photo visible at the top and darkens the bottom for white text. Always still provide an `alt` or accessible name for meaningful photos.

**Q5. How do you create gradient text and a gradient border?**

**A.** Text: set a gradient `background`, add `background-clip: text` (with `-webkit-` prefix for older Safari/Chrome) and `color: transparent`. Border: use `border: 4px solid transparent` with two backgrounds, `linear-gradient(#fff,#fff) padding-box, linear-gradient(...) border-box`. `border-image` also works but ignores `border-radius`.

## [83. CSS Filters](../../css/intermediate/83-css-filters.md)

**Q1. What is the CSS `filter` property? Name some functions.**

**A.** It applies visual effects to an element and its contents. Functions: `blur`, `brightness`, `contrast`, `grayscale`, `sepia`, `saturate`, `hue-rotate`, `invert`, `opacity`, `drop-shadow`, and `url()` for SVG filters. Multiple functions can be chained with spaces and are applied in order.

**Q2. What is the difference between `filter` and `backdrop-filter`?**

**A.** `filter` processes the element itself, including its children, so `filter: blur(5px)` blurs the text inside too. `backdrop-filter` processes the content painted behind the element, then draws the element on top unblurred. It needs a translucent background to be visible. It is how frosted-glass navbars and modals are made. Support: Chrome 76+, Safari 9+ (prefixed `-webkit-` in older versions), Firefox 103+.

**Q3. What is the difference between `box-shadow` and `filter: drop-shadow()`?**

**A.** `box-shadow` follows the rectangular box (with `border-radius`). `drop-shadow()` follows the pixel alpha of the rendered content, so a transparent PNG, SVG, or clip-path shape gets a hugging shadow. `drop-shadow` has no spread/inset. Since `clip-path` also clips box-shadow, apply `drop-shadow` on a wrapper.

**Q4. Does applying a filter have side effects on layout or stacking?**

**A.** It does not change layout size, but any filter other than `none` creates a new stacking context and becomes the containing block for fixed and absolute descendants, which can unexpectedly break `position: fixed` children (such as a fixed tooltip inside a blurred card). Also `blur` bleeds beyond the element's box visually.

**Q5. What are the performance concerns, and how do you blur only the background of a card but not its text?**

**A.** Large blur radii and backdrop filters are costly (GPU memory and fill rate), especially on mobile or when animated; limit the area and number of elements. Because `filter` applies to all children, blur only a background by putting it in its own layer, such as a `::before` pseudo-element or a sibling absolutely positioned behind the content with `filter: blur()`, and keep the text in a separate unblurred element. Or just use `backdrop-filter` on the card.

## [84. CSS Object-fit + Object-position](../../css/intermediate/84-css-object-fit-position.md)

**Q1. What does `object-fit` do and what are its values?**

**A.** It controls how replaced content (`<img>`, `<video>`) is resized inside its content box. `fill` (default) stretches to the box and may distort; `contain` fits the whole media with preserved ratio and may leave empty bars; `cover` fills the box with preserved ratio and crops the overflow; `none` keeps natural size; `scale-down` picks the smaller of `none` and `contain`.

**Q2. When would you use `cover` versus `contain`?**

**A.** `cover` when the box must be completely filled and some cropping is acceptable, such as hero banners, cards, thumbnails and avatars. `contain` when the full image must stay visible, such as product photos, logos and maps. `contain` can leave empty space, so give the box a background colour.

**Q3. What is `object-position`, and how is it different from `background-position`?**

**A.** `object-position` sets the alignment of the media within its box (default `50% 50%`) and decides what part remains visible when cropped by `cover`/`none`. Syntax is the same as `background-position`, but it applies to the `<img>`/`<video>` element, not to CSS backgrounds. Use `object-position: top` for portrait photos so faces are not cut off.

**Q4. Why use `<img>` with `object-fit` instead of `background-image` with `background-size: cover`?**

**A.** An `<img>` is real content: it supports `alt` text (accessibility), SEO indexing, native lazy loading (`loading="lazy"`), responsive `srcset`/`sizes`, `<picture>`, right-click save, and printing. Background images are for decoration. `object-fit` gives the same visual crop control.

**Q5. Why does `object-fit: cover` do nothing in my layout?**

**A.** Usually the image has no constrained box. `object-fit` only matters when both dimensions are set (or width plus `aspect-ratio`). If you only set `width: 100%` and leave height `auto`, the image keeps its natural ratio and there is nothing to crop. Fix: set `height`, `aspect-ratio`, or make the parent a fixed-size container and give the img `width: 100%; height: 100%`.

## [85. CSS Clip-path](../../css/intermediate/85-css-clip-path.md)

**Q1. What is `clip-path` and which shape functions does it support?**

**A.** `clip-path` defines a visible region for an element; everything outside is hidden. Functions: `circle()`, `ellipse()`, `inset()`, `polygon()`, `path()`, and `url(#svgClipPath)` to reference an SVG clipPath. Percentages are relative to the reference box (border-box by default), so shapes are responsive.

**Q2. How is `clip-path` different from `overflow: hidden` and `border-radius`?**

**A.** `overflow: hidden` clips children to the element's rectangular padding box; it does not clip the element itself. `border-radius` rounds only corners. `clip-path` clips the element and its children to any arbitrary shape, including polygons. Also, clip-path does not affect layout: the element's box still occupies its original rectangle.

**Q3. What happens to clicks and shadows on the clipped-away area?**

**A.** The clipped area does not receive pointer events (hover and click follow the shape). Box-shadows, outlines and borders that fall outside the shape are clipped too. To get a shadow, wrap the element in a parent and apply `filter: drop-shadow()` to the parent.

**Q4. Can you animate `clip-path`? Any limitations?**

**A.** Yes, you can transition or animate it when both states use the same basic shape function with the same number of points (e.g. two 4-point `polygon()`s or two `inset()`s). Different functions or point counts will switch instantly instead. Common uses are reveal animations with `inset()` and morphs between polygons.

**Q5. When would you pick `clip-path` vs `mask-image` vs an SVG?**

**A.** `clip-path`: hard-edged geometric shapes (polygon slants, hexagon, circle), cheap and simple. `mask-image`: soft or partial transparency (gradient fades, image-shaped cutouts); needs `-webkit-` prefix in some browsers. SVG clipPath/inline SVG: complex organic shapes or when you also need strokes and animation control. `path()` in clip-path uses fixed px values, so it will not scale responsively; use SVG with `clipPathUnits="objectBoundingBox"` for scalable curved shapes.

## [86. CSS Float + Clear (legacy)](../../css/intermediate/86-css-float-clear.md)

**Q1. What does `float` do and what are the possible values?**

**A.** `float` removes the element from normal block flow and shifts it to the left or right of its container, letting inline content (text) wrap around it. Values: `left`, `right`, `none` (default), `inline-start`, `inline-end`. The floated element's `display` computes to `block` and its width shrinks to fit the content unless set.

**Q2. What is the collapsed parent problem and how do you fix it (clearfix)?**

**A.** A parent that contains only floated children has zero height because floats are out of flow, so its background and border wrap nothing. Fixes: (1) clearfix pseudo-element: `.clearfix::after { content: ""; display: table; clear: both; }`, (2) `overflow: auto/hidden` on the parent (can clip shadows), (3) modern and best: `display: flow-root` on the parent, which creates a block formatting context with no side effects.

**Q3. What does `clear` do, and what are its values?**

**A.** `clear` prevents a block-level element from sitting beside earlier floats and pushes it below them. Values: `left`, `right`, `both`, `none`. `clear: both` is the most used, for footers below floated columns.

**Q4. Why was float replaced by Flexbox and Grid for layout? When is float still appropriate?**

**A.** Float layouts need clearfix hacks, fragile percentage widths, have no vertical alignment, no equal-height columns, no easy reordering, and no gap. Flexbox/Grid solve all of these. Float is still the right tool for wrapping text around an image or pull quote (and with `shape-outside` for shaped wraps), because Flexbox/Grid cannot wrap text around items.

**Q5. Does `float` work on flex or grid items? And what is `shape-outside`?**

**A.** No. `float` and `clear` are ignored on flex items and grid items (children of a flex/grid container). `shape-outside` defines the shape that inline content wraps around for a floated element, for example `shape-outside: circle(50%)` so text follows a round image's edge. It requires the element to be floated and have dimensions.

## [87. CSS Calc() Function](../../css/intermediate/87-css-calc.md)

**Q1. What is `calc()` and why is it useful?**

**A.** `calc()` evaluates simple math (`+ - * /`) inside CSS values and can mix different units, such as `%` with `px`. It is useful for values that depend on both relative and fixed sizes, such as `width: calc(100% - 250px)` or `height: calc(100vh - 64px)`. The browser resolves it at layout time, so it stays correct on resize without JavaScript.

**Q2. What are the syntax rules for `calc()`?**

**A.** `+` and `-` must have whitespace on both sides (`calc(100% - 20px)`; `calc(100%-20px)` is invalid). For `*`, at least one operand must be a unitless number. For `/`, the right operand must be a unitless number (non-zero). You cannot multiply two lengths. Parentheses and nested `calc()` are allowed, and CSS variables can be used inside.

**Q3. How would you make a section fill the screen height under a fixed header?**

**A.** `height: calc(100vh - var(--header-h))`, with the header height stored in a CSS variable (or `100dvh` on mobile browsers where the URL bar changes the viewport). Alternatives without calc: make the page a flex column with `min-height: 100vh` and let the main area use `flex: 1`, or use Grid with `grid-template-rows: auto 1fr`. These are often more robust.

**Q4. Can you use calc() with CSS variables and percentages? What does the percentage refer to?**

**A.** Yes: `calc(var(--gap) * 2)` and `calc(100% - var(--sidebar-w))` are common. A percentage inside `calc()` resolves exactly like it would on that property alone (for `width`, the parent's width; for `font-size`, the parent's font size; for `top`, the containing block height). A `var()` that holds a unitless number can be multiplied by a unit: `calc(var(--n) * 1px)`.

**Q5. What are alternatives to `calc()` and its limitations?**

**A.** Flexbox (`flex: 1`) or Grid (`1fr`, `minmax()`) can take "the remaining space" without any math, so they are preferred for layout. `min()`, `max()`, `clamp()` (topic 88) handle responsive bounds. Limitations of `calc()`: no multiplying two lengths, no dividing by a length in older browsers, errors invalidate the whole declaration, and `var()` is not allowed in media query conditions. Browser support is universal for basics.

## [88. CSS Functions (min, max, clamp)](../../css/intermediate/88-css-min-max-clamp.md)

**Q1. What do `min()`, `max()` and `clamp()` do?**

**A.** `min(a, b)` returns the smaller value; `max(a, b)` returns the larger; `clamp(MIN, PREFERRED, MAX)` returns the preferred value limited between MIN and MAX; it is shorthand for `max(MIN, min(PREFERRED, MAX))`. All accept mixed units and math expressions and are computed at runtime from the viewport/parent.

**Q2. Why does `min()` act as a maximum and `max()` act as a minimum?**

**A.** Because they pick the smaller or larger result, the effect on the value is the opposite of the name. `width: min(90%, 1200px)` can never exceed 1200px (a cap, like `max-width`), while `width: max(300px, 50%)` can never go below 300px (a floor, like `min-width`). A simple way to remember: "min() = at most", "max() = at least".

**Q3. How do you build fluid typography with `clamp()`?**

**A.** Choose a lower and upper size and a preferred value that scales with the viewport: `font-size: clamp(1rem, 0.8rem + 1vw, 2rem)`. Below a certain width it stays at 1rem, above another it stays at 2rem, and smoothly scales between. Include a `rem` part in the preferred value; using only `vw` ignores the user's font-size preference and prevents text from enlarging on zoom, which is an accessibility failure (WCAG 1.4.4 Resize Text).

**Q4. Do you still need media queries if you use `clamp()`?**

**A.** Fewer, but yes. `clamp()` handles continuous scaling of single properties (font size, spacing, widths). Media queries (or container queries) are still needed for structural changes: switching from 1 to 3 columns, hiding a sidebar, changing the nav layout. A common modern approach is `repeat(auto-fill, minmax(min(100%, 260px), 1fr))` for grids so that many layouts need no breakpoints at all.

**Q5. Are `min`/`max`/`clamp` the same as `calc()`? What are the browser support and fallbacks?**

**A.** They are related math functions: inside them you can use `calc`-style arithmetic without writing `calc()` (spaces around `+`/`-` still required). Unlike `calc()`, they choose between candidates. Support: Chrome 79+, Firefox 75+, Safari 13.1+. For older browsers declare a static fallback line before the `clamp()` line, since browsers ignore declarations they cannot parse.

## [89. CSS Pseudo-class :not()](../../css/intermediate/89-css-not-pseudo-class.md)

**Q1. What does `:not()` do?**

**A.** It is the negation pseudo-class. It matches elements that do **not** match the selector passed inside. `p:not(.intro)` selects all paragraphs without the class `intro`. It removes the need for "style everything, then reset the exception" patterns.

**Q2. What is the specificity of `:not()`?**

**A.** `:not()` itself adds nothing. The specificity equals the **most specific argument** inside. `a:not(.btn)` = (0,1,1). `a:not(#nav)` = (1,0,1). In `:not(.a, #b)` the whole thing counts as the id (1,0,0) even for elements that only fail `.a`. Interviewers like this because `:not(#x)` can accidentally make a rule very strong.

**Q3. Can you put multiple selectors inside `:not()`?**

**A.** Yes in modern browsers (Selectors Level 4): `:not(.a, .b)` means "not `.a` and not `.b`". It is supported in all current browsers. For very old browsers, chain: `:not(.a):not(.b)`. Do not confuse with `:is(.a, .b)` which is the opposite (matches either). Note: `:not(.a, .b)` is **AND of negations**, not "not (a and b)".

**Q4. How would you remove the border from only the last item without a reset rule?**

**A.** `.item:not(:last-child) { border-bottom: 1px solid #ddd; }`. Only items that are not last get the border, so there is nothing to override. Alternative today is `gap` in flex/grid for spacing, but for borders `:not(:last-child)` is the standard answer.

**Q5. Can `:not()` be nested or used with pseudo-elements?**

**A.** Nesting `:not(:not(.a))` is allowed in modern browsers (double negation = `.a`). But you cannot put a **pseudo-element** inside `:not()` — `:not(::before)` is invalid. You can, however, put pseudo-classes inside (`:not(:hover)`, `:not(:disabled)`), and you can attach a pseudo-element after: `a:not(.btn)::after`.

## [90. CSS Attribute Selectors](../../css/intermediate/90-css-attribute-selectors.md)

**Q1. What are attribute selectors and why use them?**

**A.** They match elements by attribute presence or value: `[disabled]`, `[type="email"]`. Useful when you cannot or do not want to add classes: CMS content, third party widgets, form types, and state attributes like `aria-expanded` or `data-state`. They keep the HTML semantic and drive styling from real state.

**Q2. Explain `^=`, `$=`, `*=`, `~=`, `|=`.**

**A.** `^=` value starts with; `$=` value ends with; `*=` value contains substring anywhere; `~=` space-separated list contains the exact word (works like class matching); `|=` value equals the string or starts with it followed by a hyphen (`en`, `en-US`). Example: `a[href$=".pdf"]` PDF links, `[class*="col-"]` any class containing col-.

**Q3. What is the specificity of an attribute selector?**

**A.** Same as a class and pseudo-class: (0,1,0). So `input[type="text"]` is (0,1,1). It is NOT as strong as an id. This means `a[href]` can override `a`, and `.btn` (0,1,0) ties with `[data-x]` (0,1,0) so source order decides.

**Q4. Difference between `[class="btn"]` and `.btn`?**

**A.** `[class="btn"]` needs the whole class attribute to be exactly `btn` — it fails for `class="btn primary"`. `.btn` matches any element whose class list contains `btn`. To match one word inside the attribute string use `[class~="btn"]` (same as `.btn`) or `[class*="btn"]` (substring: also matches `big-btn-x`).

**Q5. How do you match attribute values case-insensitively?**

**A.** Add the `i` flag before the closing bracket: `a[href$=".jpg" i]` matches `.JPG`, `.Jpg`. By default, attribute NAME matching follows the HTML rules, and values are case-sensitive except for some HTML attributes like `type` (case-insensitive in HTML documents). The `s` flag forces case-sensitive.
