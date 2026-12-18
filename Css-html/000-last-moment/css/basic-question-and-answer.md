# Basic Q&A

## Important scenario Q&A

**Q. A long identifier overflows a flex row. What do you check?**

**A.** Inspect the child's minimum size. Allow it to shrink where appropriate and consciously choose wrapping or truncation. Verify the full value remains accessible. [MDN Flexbox sizing](https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Flexible_box_layout/Controlling_flex_item_ratios)

**Q. A fixed header hides the focused field when keyboard users navigate. How do you fix it?**

**A.** Reserve space for the header or set a suitable scroll offset on targets. Test tabbing, fragment navigation and zoom on a narrow viewport.

## [46. What is CSS + How it Works](../../css/basic/46-what-is-css-how-it-works.md)

**Q1. What is CSS and why is it separate from HTML?**

**A.** CSS (Cascading Style Sheets) describes presentation of HTML documents. Separating it keeps content and design independent: one stylesheet can style many pages, designs change without touching markup, caching improves speed, and the same HTML can adapt to devices.

**Q2. What does "cascading" mean?**

**A.** When multiple rules target the same property of an element, the browser picks the winner by (1) origin and `!important`, (2) specificity, (3) source order. Values for inheritable properties also flow down from parents.

**Q3. How does the browser apply CSS to a page?**

**A.** It parses HTML into the DOM and CSS into the CSSOM, combines them into the render tree (visible nodes with computed styles), runs layout to compute geometry, paints pixels, then composites layers on the GPU.

**Q4. Why is CSS render-blocking?**

**A.** The browser needs the complete CSSOM before painting to avoid showing unstyled content that then jumps. So large or slow CSS delays first paint. Fix: minify, inline critical CSS, split by media (`media="print"`), remove unused CSS.

**Q5. What is the difference between the DOM and the CSSOM?**

**A.** DOM is the tree of HTML elements; CSSOM is the tree of CSS rules and computed styles. They are separate structures merged into the render tree. JavaScript can read/modify both (`element.style`, `getComputedStyle`).

## [47. CSS Syntax (selector, property, value)](../../css/basic/47-css-syntax-selector-property-value.md)

**Q1. Explain the syntax of a CSS rule.**

**A.** A rule = selector + declaration block. The selector picks elements; inside `{ }` are declarations, each `property: value;`. Example: `.btn { color: white; padding: 8px 16px; }`. Several selectors can share a rule separated by commas.

**Q2. What is the difference between a property and a value? What are shorthand properties?**

**A.** The property is what to change (`margin`), the value is what to set it to (`10px`). Shorthand sets several related longhand properties at once: `margin: 10px 20px` sets all four margins; `border: 1px solid red` sets width, style and color. Omitted shorthand values reset to initial.

**Q3. What are at-rules?**

**A.** Instructions beginning with `@` that are not simple style rules: `@media` (conditions), `@font-face` (fonts), `@keyframes` (animation), `@supports` (feature queries), `@import`, `@layer`, `@container`, `@charset`.

**Q4. What happens if one declaration is invalid?**

**A.** The browser drops only that declaration and continues with the rest. If the selector list contains an invalid selector, the whole rule is ignored (unless using `:is()`/`:where()` which are forgiving). CSS does not throw errors, so use DevTools (struck-through/warning icon) to find issues.

**Q5. Are CSS property names and values case-sensitive? How do you write comments?**

**A.** Property names and keywords are case-insensitive (convention: lowercase). Class names, IDs and custom property names (`--Main`) are case-sensitive. Comments are `/* ... */` only; `//` is not valid and can break the following rule.

## [48. Ways to Add CSS (inline, internal, external)](../../css/basic/48-ways-to-add-css.md)

**Q1. What are the three ways to add CSS and which is best?**

**A.** Inline (`style` attribute), Internal (`<style>` in the head) and External (`<link rel="stylesheet">`). External is best for most sites: reusable across pages, cached by the browser, easy to maintain and keeps HTML clean.

**Q2. Which has the highest priority: inline, internal or external?**

**A.** Inline styles beat selector-based rules regardless of where those rules live (specificity). Internal vs external have no inherent priority; with equal specificity, whichever appears later in the document wins. `!important` in a stylesheet beats a normal inline style.

**Q3. What are the drawbacks of inline CSS?**

**A.** No reuse, no pseudo-classes/pseudo-elements/media queries, hard to override (needs `!important`), larger HTML, harder maintenance, and blocked by a strict Content Security Policy unless allowed. Still fine for dynamic values and HTML emails.

**Q4. `<link>` vs `@import`?**

**A.** `<link>` lets the browser fetch stylesheets in parallel. `@import` inside CSS is discovered only after the parent CSS is downloaded, causing sequential loading and a slower page. Prefer `<link>` or a bundler.

**Q5. Why is external CSS considered render-blocking and how do you reduce its impact?**

**A.** The browser will not paint until it builds the CSSOM, so it waits for linked stylesheets. Reduce impact by minifying, compressing and caching, inlining critical CSS, splitting non-critical CSS (`media` attribute or preload swap), and removing unused rules.

## [49. CSS Selectors (element, class, id, universal)](../../css/basic/49-css-selectors.md)

**Q1. Difference between class and id selectors?**

**A.** A **class** (`.card`) is reusable: many elements can share it and one element can have many classes. An **id** (`#header`) must be unique in the page and has much higher specificity (100 vs 10). Use classes for styling, ids for fragment links (`#section`), label `for`, and JS hooks.

**Q2. What does the universal selector `*` do and is it bad for performance?**

**A.** It matches every element. It has specificity 0, so anything overrides it. Used for resets like `* { box-sizing: border-box }`. Modern browsers handle it fine; it's only a concern if combined with heavy descendant chains (`.a * * *`). It does not match pseudo-elements unless you write `*::before`.

**Q3. What is the difference between `p.intro` and `p .intro`?**

**A.** `p.intro` (no space) = a `<p>` that itself has class intro. `p .intro` (space) = any element with class intro that is a descendant of a `<p>`. One space changes the meaning completely.

**Q4. What does `h1, h2, h3 { }` mean?**

**A.** A comma creates a selector list: the same declarations apply to each selector separately. Note: in older browsers one invalid selector in the list invalidated the whole rule; `:is()` and `:where()` are forgiving.

**Q5. Can an element have multiple classes? How is it used?**

**A.** Yes: `class="btn btn-primary large"`. The element matches `.btn`, `.btn-primary` and `.large`. You can also require several: `.btn.large` matches only elements having both. This is how component variants (Bootstrap, Tailwind, BEM modifiers) work.

## [50. CSS Combinators (descendant, child, sibling)](../../css/basic/50-css-combinators.md)

**Q1. Difference between `div p` and `div > p`?**

**A.** `div p` matches every `<p>` at any depth inside a div. `div > p` matches only `<p>` that are direct children. A paragraph inside `div > section > p` matches the first but not the second.

**Q2. Difference between `+` and `~`?**

**A.** `A + B` selects only the one `B` that comes immediately after `A`. `A ~ B` selects all `B` siblings that come after `A` (same parent), whether directly next or later. Both need a shared parent.

**Q3. Can CSS select a previous sibling or parent?**

**A.** Not with combinators. Modern CSS has `:has()` (Chrome 105+, Safari 15.4+, Firefox 121+): `.card:has(img)` selects a parent that contains an image, `h2:has(+ p)` an h2 followed by a p. Always check support for older targets.

**Q4. Is descendant selector bad for performance?**

**A.** Browsers match selectors right to left, so `.menu li` first finds all `li` then checks ancestors. It is fine in practice. The real cost is maintainability: deep chains like `.a .b .c .d span` have high specificity and are hard to override. Keep chains short (2-3 levels) or use BEM classes.

**Q5. What does `.stack > * + *` do?**

**A.** Called the "lobotomized owl". It selects every direct child that has a previous sibling, so every child except the first. Used to add spacing between items without leaving extra margin at the top. Today you can also use `display:flex; gap` or Tailwind `space-y-*`.

## [51. Pseudo-classes (:hover, :focus, :nth-child, :first-child)](../../css/basic/51-css-pseudo-classes.md)

**Q1. Difference between pseudo-class and pseudo-element?**

**A.** A pseudo-class (`:hover`, one colon) selects an existing element in a state or position. A pseudo-element (`::before`, two colons) styles a part of an element or creates a virtual one. See topic 52.

**Q2. Difference between `:focus`, `:focus-visible` and `:focus-within`?**

**A.** `:focus` matches whenever the element is focused (including mouse click). `:focus-visible` matches only when the browser decides focus indicator should show (usually keyboard), so mouse clicks on buttons don't show an ugly ring. `:focus-within` matches a parent when any descendant has focus (good for search bars/forms).

**Q3. What does `:nth-child(2n+1)` mean? Difference from `:nth-of-type`?**

**A.** `2n+1` goes n=0,1,2... giving 1,3,5: the odd children. `:nth-child` counts all siblings regardless of tag, and the element must also match the selector. `:nth-of-type` counts only siblings with the same tag. In `<h2><p><p>`, `p:nth-child(2)` matches the first p (it is 2nd child), `p:nth-of-type(2)` matches the second p.

**Q4. Why does `a:hover` sometimes not work? (LVHA)**

**A.** Because of ordering/specificity. If `a:hover` is written before `a:visited`, the visited rule (same specificity) comes later and wins. Write in order: `:link`, `:visited`, `:hover`, `:active`.

**Q5. How do you handle hover on touch devices?**

**A.** Touch screens have no real hover; the style may "stick" after a tap. Wrap hover styles in `@media (hover: hover) and (pointer: fine) { ... }` and never hide essential info behind hover only. Use `:focus-visible` / `:active` for feedback.

## [52. Pseudo-elements (::before, ::after, ::placeholder)](../../css/basic/52-css-pseudo-elements.md)

**Q1. Pseudo-class vs pseudo-element?**

**A.** Pseudo-class (`:hover`) selects an existing element in a state. Pseudo-element (`::before`) selects/creates a part of an element. Pseudo-elements use `::` (CSS3), pseudo-classes use `:`. Pseudo-element specificity is element-level (0,0,1), pseudo-class is class-level (0,1,0).

**Q2. Why is my `::before` not showing?**

**A.** Usually missing `content` property. Without `content` (even `""`), nothing is generated. Other causes: it's on an `<img>`/`<input>` (replaced elements don't have children), zero size because it's inline with empty content, or hidden by `z-index`/overflow.

**Q3. Can JS select ::before/::after? Are they accessible?**

**A.** No, they are not in the DOM; `querySelector` can't find them. You can read computed style via `getComputedStyle(el, '::before').content`. Screen readers may or may not read generated content, so never place essential text in them.

**Q4. How do you style the placeholder?**

**A.** `input::placeholder { color: #999; }`. Legacy prefixes (`::-webkit-input-placeholder`) are no longer needed in modern browsers. Don't use placeholder instead of a label: it disappears on typing and has low contrast.

**Q5. How do you build a tooltip with pure CSS?**

**A.** Put text in `data-tip`, then `.tip { position: relative } .tip::after { content: attr(data-tip); position:absolute; opacity:0 } .tip:hover::after { opacity:1 }`. For keyboard access add `:focus-visible` too, and for complex content prefer a real element with `role="tooltip"`.

## [53. CSS Specificity](../../css/basic/53-css-specificity.md)

**Q1. What is CSS specificity and how is it calculated?**

**A.** Specificity determines which CSS rule applies when multiple rules target the same element. Calculated as a 4-column value `(A, B, C, D)`: A = inline styles, B = ID selectors, C = classes/attributes/pseudo-classes, D = elements/pseudo-elements. Higher column value wins, comparing left to right. Example: `#nav .menu li` = (0,1,1,1). The selector with higher specificity always wins, regardless of order in the stylesheet (unless specificity is equal).

**Q2. When does `!important` override specificity?**

**A.** `!important` overrides ALL specificity, including inline styles. It's outside the normal specificity calculation. Multiple `!important` rules on the same property compete with each other using normal specificity rules. Anti-pattern: using `!important` to "fix" specificity issues creates unmaintainable code. Legitimate uses: overriding third-party library styles, utility classes that must always apply (accessibility, print styles).

**Q3. What selector has higher specificity: `#nav p.text` or `div#nav p.text`?**

**A.** `div#nav p.text` has higher specificity. Breakdown: `#nav p.text` = (0,1,1,1) and `div#nav p.text` = (0,1,1,2) — the extra `div` element adds 1 to column D. Compare: `(0,1,1,1)` vs `(0,1,1,2)` — all tied until column D where 1 < 2, so `div#nav p.text` wins.

**Q4. Does the order in the HTML matter for specificity?**

**A.** Order of classes in HTML doesn't matter for specificity. `class="a b"` and `class="b a"` — the CSS specificity depends on the STYLESHEET order, not the HTML class order. If `.a` and `.b` have equal specificity, whichever CSS rule comes LATER in the stylesheet wins. HTML class order is irrelevant.

**Q5. What is the `*` (universal) selector's specificity?**

**A.** The universal selector `*` has specificity `(0,0,0,0)` — zero, the lowest possible. It matches everything but loses to ANY specific selector. Combinators (`+`, `>`, `~`, ` `) also have zero specificity. The `:not()` pseudo-class adds zero specificity itself, but the argument inside it contributes its normal specificity value.

## [54. CSS Cascade + Inheritance](../../css/basic/54-css-cascade-inheritance.md)

**Q1. What is the cascade? In what order are conflicts resolved?**

**A.** The cascade picks the winning declaration by: (1) origin and `!important`, (2) cascade layers, (3) specificity, (4) source order (last wins). Only if all earlier steps tie does the next one decide.

**Q2. Which CSS properties are inherited by default? Name some that aren't.**

**A.** Inherited: `color`, `font-family`, `font-size`, `font-weight`, `line-height`, `text-align`, `letter-spacing`, `visibility`, `cursor`, `list-style`. Not inherited: `margin`, `padding`, `border`, `background`, `width`, `height`, `display`, `position`, `overflow`, `opacity`. Rule of thumb: text properties inherit, box/layout properties don't.

**Q3. Difference between `inherit`, `initial`, `unset`, `revert`?**

**A.** `inherit` takes the parent's computed value. `initial` uses the CSS spec default (e.g. `display: inline`). `unset` = `inherit` for inherited properties, else `initial`. `revert` rolls back to the browser's default stylesheet (e.g. `div` becomes `display: block`, not `inline`).

**Q4. Why is my style not applying even though the selector looks right?**

**A.** Typical causes: a higher-specificity rule wins (check DevTools for struck-through lines), a later rule overrides, `!important` elsewhere, an `@layer` ordering issue, a typo/invalid value (dropped by browser), the stylesheet loads before another one, or the property isn't inherited and you set it on the parent.

**Q5. Why don't buttons and inputs use my body font?**

**A.** The browser's default stylesheet sets `font` on form controls (`font: -webkit-small-control` etc.), which beats inheritance. Fix with `button, input, select, textarea { font: inherit; }`. It's included in Tailwind's Preflight and most resets.

## [55. CSS Box Model](../../css/basic/55-css-box-model.md)

**Q1. What is the CSS Box Model? What are its four parts?**

**A.** The CSS Box Model describes how every HTML element renders as a rectangular box with 4 layers from inside out: **Content** (text/images, sized by `width`/`height`), **Padding** (space between content and border, shows element background), **Border** (visible line around the padding), **Margin** (space between this element and others, always transparent). Together they determine how much space an element takes on the page.

**Q2. What is the difference between `box-sizing: content-box` and `box-sizing: border-box`?**

**A.** `content-box` (default): `width`/`height` applies to CONTENT only. Actual rendered width = width + padding + border. So `width: 200px; padding: 20px; border: 5px` renders at 250px. `border-box`: `width`/`height` includes padding AND border. Same values render at exactly 200px. `border-box` is strongly preferred in modern CSS because width is predictable. Add `* { box-sizing: border-box }` as a reset.

**Q3. What is margin collapse and when does it happen?**

**A.** Margin collapse: when two block elements have adjacent margins, they merge into the **larger** of the two (not add up). Happens when: (1) adjacent siblings — bottom margin of one + top margin of next → larger value; (2) parent and first/last child — if no border/padding separates them, parent's margin and child's margin collapse; (3) empty element — its own top and bottom margins collapse. Does NOT happen in: Flexbox containers, Grid containers, floated elements, absolutely positioned elements.

**Q4. What is the difference between padding and margin?**

**A.** Padding** = space INSIDE the element between content and border. Shows the element's own background. Contributes to element's total size. Clickable area. **Margin** = space OUTSIDE the element. Always transparent (shows parent's background). Creates spacing between elements. Can be negative. Can collapse vertically. Bottom line: use padding for inner spacing (buttons, cards), margin for outer spacing (between components).

**Q5. How do you center a block element horizontally?**

**A.** `margin: 0 auto` — this sets top/bottom margin to 0 and left/right auto. Auto margins divide available space equally. Requires the element to have a fixed `width` (not 100%). Example: `.container { width: 1200px; margin: 0 auto; }`. For modern layouts, Flexbox (`justify-content: center`) or Grid (`justify-items: center`) are often more flexible. `margin: auto` also works in Flexbox to push items to opposite sides.

## [56. box-sizing (content-box vs border-box)](../../css/basic/56-css-box-sizing.md)

**Q1. What is the difference between `content-box` and `border-box`?**

**A.** In `content-box` (default) `width`/`height` apply to the content only; padding and border are added outside, so `width:200px; padding:20px; border:5px` renders 250px. In `border-box` they include padding and border, so it renders exactly 200px and the content shrinks to 150px.

**Q2. Does `box-sizing` include margin?**

**A.** No. Margin is never part of the element's width in either mode. Only `content`, `padding` and `border` are affected.

**Q3. Why do most projects set `* { box-sizing: border-box }`?**

**A.** It makes sizing predictable: the width you write is the width you get. Percent layouts, grids and 100%-wide inputs don't overflow when padding or border changes. Tailwind, Bootstrap and most resets do this.

**Q4. What is the `html { box-sizing: border-box } *, *::before, *::after { box-sizing: inherit }` pattern for?**

**A.** It lets individual components switch to `content-box` and have all their descendants follow (via inherit), which is handy for third-party widgets written for content-box. `box-sizing` isn't inherited by default, which is why inherit is explicit.

**Q5. How do `min-width`/`max-width` interact with box-sizing?**

**A.** They use the same box. Under `border-box`, `max-width: 600px` caps the border-box (including padding and border) at 600px; under `content-box` it caps only the content, so the full box can be larger. Same for `min-height`.

## [57. CSS Colors (hex, rgb, rgba, hsl, variables)](../../css/basic/57-css-colors.md)

**Q1. Difference between hex, rgb and hsl? Which would you use?**

**A.** All describe sRGB colours. Hex `#e23744` is compact (RR GG BB); `rgb()` uses decimal channels and supports alpha; `hsl()` uses hue/saturation/lightness, which is intuitive for making shades (change only L). Use hex from design handoff, rgb for alpha, hsl for theme scales. Modern CSS also has `oklch()` for perceptually even colours.

**Q2. How do you make a colour semi-transparent? Difference between `opacity` and `rgba`?**

**A.** `rgb(0 0 0 / 0.5)` or `rgba(0,0,0,.5)` or 8-digit hex `#00000080` makes only that colour transparent. `opacity: 0.5` makes the whole element and all its children transparent, including text. Use alpha colours for backgrounds so text stays solid (topic 68).

**Q3. What are CSS variables and how are they different from Sass variables?**

**A.** CSS custom properties (`--x`) are runtime values: they follow the cascade and inheritance, can be scoped to elements, changed via JS/media queries, and are readable with `getComputedStyle`. Sass variables are compile-time and replaced by static values, so they can't change at runtime (no live theming).

**Q4. What is `currentColor`?**

**A.** A keyword equal to the element's computed `color`. Used for borders, SVG fills, box-shadows, so icons and borders automatically match the text colour on hover/themes. Example: `svg { fill: currentColor }`.

**Q5. How do you implement dark mode with variables?**

**A.** Define colours as variables on `:root`, then override them under `[data-theme="dark"]` or `@media (prefers-color-scheme: dark)`. Components only use `var(--bg)` etc, so no component code changes. Persist the user's choice in localStorage and set the attribute early to avoid a flash.

## [58. CSS Units (px, em, rem, %, vh, vw)](../../css/basic/58-css-units.md)

**Q1. Difference between `em` and `rem`?**

**A.** `rem` is relative to the root `<html>` font-size (usually 16px), so it never compounds. `em` is relative to the element's own font size (or the parent's when used on `font-size`), so nested elements compound: `1.2em` inside `1.2em` becomes 1.44x. Use `rem` for font sizes and global spacing; `em` for components whose padding should scale with their text, like buttons.

**Q2. Why is `rem` preferred over `px` for font sizes?**

**A.** Accessibility. Users can change the default browser font size; `rem` respects it while `px` does not. WCAG recommends text can be resized to 200%. Also makes scaling the whole UI easy by changing the root size.

**Q3. What is the difference between `vh` and `%` for height? Why does `100vh` break on mobile?**

**A.** `%` height needs the parent to have a defined height; `vh` is the viewport height, independent of parents. On mobile browsers `100vh` is the tall viewport (address bar hidden), so content gets cut when the bar is visible. Use `100dvh` (dynamic viewport) or `svh`/`lvh` as needed.

**Q4. Is `padding: 10%` relative to height or width?**

**A.** Relative to the **width** of the containing block, for all four sides (including top/bottom). This is the basis of the old "padding-top: 56.25%" 16:9 trick; today use `aspect-ratio: 16 / 9`.

**Q5. When should I still use `px`?**

**A.** For things that shouldn't scale with text: 1px borders, box shadows, outlines, thin dividers, and sometimes media query breakpoints. Everything about typography and spacing is better in `rem`/`em`.

## [59. Typography (font-family, size, weight, line-height)](../../css/basic/59-css-typography.md)

**Q1. What is a font stack and why does the last value matter?**

**A.** `font-family` accepts a comma-separated list; the browser uses the first font that is available. The last should be a generic family (`sans-serif`, `serif`, `monospace`, `system-ui`) so some reasonable font is always used. Font names with spaces must be quoted.

**Q2. Should `line-height` have a unit?**

**A.** Prefer unitless (`1.6`). A unitless number is inherited as a ratio and recalculated per element from its own font size. With units (`1.6rem`, `150%`) the computed pixel value is inherited, so child elements with larger font sizes get the same fixed line height and lines can overlap or look cramped.

**Q3. How do you load a custom font and avoid layout shift or invisible text?**

**A.** Use `@font-face` (or Google Fonts / `next/font`) with `font-display: swap` so fallback text shows immediately. Preload critical fonts (`<link rel="preload" as="font" crossorigin>`), use WOFF2, subset the font, and choose a fallback with similar metrics (`size-adjust`) to reduce CLS.

**Q4. What do font-weight numbers mean? Why does `700` sometimes look the same as `600`?**

**A.** 100-900 scale (400 normal, 700 bold). A weight only changes visually if the font family provides it (a file for that weight, or a variable font). Otherwise the browser picks the nearest available weight or fakes bold. Import only weights you need.

**Q5. What are good typography practices for readability?**

**A.** Body 16px+ (1rem), line-height 1.5-1.7, line length 45-75 characters (`max-width: 65ch`), clear hierarchy through size/weight, good contrast (4.5:1), fewer than 2-3 font families, use `rem` so users can scale text.

## [60. Text Properties (align, transform, decoration, spacing)](../../css/basic/60-css-text-properties.md)

**Q1. How do you center text vs center a block element?**

**A.** `text-align: center` on the **parent** centres inline content (text, inline-block, images) inside it. A block element is centred with `margin: 0 auto` (needs a width) or by making the parent flex/grid. `text-align` doesn't move the block itself.

**Q2. How do you truncate text with an ellipsis (one line and multiple lines)?**

**A.** One line: `white-space: nowrap; overflow: hidden; text-overflow: ellipsis;` plus a constrained width. Multi-line: `display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 3; overflow: hidden;` (Tailwind `line-clamp-3`). In a flex child also add `min-width: 0`.

**Q3. What is the difference between `text-transform` and typing uppercase text?**

**A.** `text-transform` is presentation only: the DOM/text content, copy-paste, SEO and screen-reader text remain unchanged, and it respects language rules. Typing caps changes the data itself and can read letter by letter in some screen readers.

**Q4. How do you remove the underline from links and add it back on hover? Any accessibility concern?**

**A.** `a { text-decoration: none } a:hover { text-decoration: underline }`. Concern: colour alone must not be the only cue for links inside paragraphs (WCAG 1.4.1); keep underlines on in-text links or ensure 3:1 contrast with surrounding text plus another indicator.

**Q5. Difference between `word-break`, `overflow-wrap` and `white-space`?**

**A.** `white-space` controls whether text wraps/collapses spaces (`nowrap`, `pre-wrap`). `overflow-wrap: break-word/anywhere` breaks a long word only when it would overflow. `word-break: break-all` breaks words at any character even when not needed (aggressive, ugly for Latin). Use `overflow-wrap` for URLs.

## [61. Background Properties](../../css/basic/61-css-background-properties.md)

**Q1. `background-size: cover` vs `contain`?**

**A.** `cover` scales the image to completely fill the box, keeping aspect ratio and cropping overflow, so there are no empty gaps. `contain` scales to fit the whole image inside, so the entire image shows but empty bands may remain. Hero banners use `cover`; logos use `contain`.

**Q2. How do you overlay a dark layer on a background image for readable text?**

**A.** Stack a semi-transparent gradient on top as the first background layer: `background: linear-gradient(rgb(0 0 0 / .5), rgb(0 0 0 / .5)), url(img.jpg) center / cover;`. Alternatively an `::before` overlay element. Don't use `opacity` on the container (it fades the text).

**Q3. Background image vs `<img>` - when to use which?**

**A.** `<img>` for meaningful content (product photos, article images): it has `alt` (accessibility/SEO), `srcset`, native lazy loading and is discoverable by crawlers and LCP. CSS background for decorative visuals, patterns and gradients where content layering matters.

**Q4. What does the `background` shorthand reset, and how are multiple backgrounds ordered?**

**A.** The shorthand resets all omitted sub-properties (size, repeat, position...) to defaults, which can erase earlier longhand rules. With several layers separated by commas, the first listed layer sits on top and the colour may only be in the final layer. Position and size are written `position / size`.

**Q5. How do you make gradient text?**

**A.** Set a gradient as `background`, apply `background-clip: text` (plus `-webkit-background-clip: text` for broader support) and set `color: transparent`. Tailwind: `bg-clip-text text-transparent bg-gradient-to-r ...`.

## [62. Border + Border-radius](../../css/basic/62-css-border-radius.md)

**Q1. Why is my `border: 2px red` not showing?**

**A.** The `border-style` is missing. Its default is `none`, so width and colour are ignored. Use `border: 2px solid red`. (Tailwind and many resets set `border-style: solid` globally so only the width is needed.)

**Q2. How do you make a perfect circle and a pill?**

**A.** Circle: a square element (`width = height`) with `border-radius: 50%`. Pill: any rectangle with a very large radius like `border-radius: 999px` (or `9999px`); the browser clamps the radius so corners never overlap. `50%` on a non-square box gives an ellipse.

**Q3. Border vs outline vs box-shadow: when would you use each?**

**A.** `border` is part of the box model and takes space. `outline` is drawn outside the border, takes no space, ideal for focus rings (use `outline-offset`). `box-shadow: 0 0 0 2px colour` creates a ring that follows radius and doesn't change layout - great for hover/focus effects without layout shift or for multiple stacked rings.

**Q4. Why does `border-radius` not clip the image inside my card?**

**A.** Child content paints over the parent's rounded corners. Add `overflow: hidden` to the parent (or put the radius on the image itself). With `position`/`transform` children, `overflow: hidden` plus the radius still clips in modern browsers.

**Q5. How do you create a CSS triangle, and how is a gradient border made?**

**A.** Triangle: zero-size box where one side's border is coloured and the adjacent sides are `transparent`, e.g. `border-left/right: 20px solid transparent; border-bottom: 34px solid red`. Gradient border (radius-friendly): `border: 3px solid transparent; background: linear-gradient(#fff,#fff) padding-box, linear-gradient(...) border-box;`. `border-image` doesn't follow `border-radius`.

## [63. CSS Display (block, inline, inline-block, none)](../../css/basic/63-css-display.md)

**Q1. What is the difference between block, inline and inline-block?**

**A.** block** starts on a new line, takes full available width, accepts width/height/margin/padding. **inline** stays in the text flow, takes only content width, ignores width/height and vertical margins. **inline-block** stays in the flow like inline but accepts width, height and all margins/padding like block.

**Q2. Why does `width` not work on a `<span>` or `<a>`?**

**A.** Because they are `display: inline` by default and inline elements ignore width and height. Change them to `inline-block` or `block` (or make the parent flex).

**Q3. What is the small gap between inline-block elements and how to remove it?**

**A.** Whitespace/newline in the HTML between inline-block tags is rendered as a space character. Fix: use `display: flex` with `gap` (best), or set `font-size: 0` on the parent, or remove whitespace in HTML. Flex is the modern answer.

**Q4. What does `display: none` do to the layout and accessibility?**

**A.** The element generates no box: no space, not painted, not focusable, and screen readers skip it. Descendants are also gone. Images may still be downloaded, but animations/transitions cannot run from `none` to a value (it is not animatable in the classic way; newer browsers support `transition-behavior: allow-discrete`).

**Q5. What is `display: contents`?**

**A.** The element's own box is removed but its children are laid out as if they were children of the grandparent. Useful for wrapper elements inside grid/flex. Caveat: older browsers had accessibility bugs with it on buttons and semantic elements, so test with a screen reader.

## [64. CSS Visibility vs Display None](../../css/basic/64-css-visibility-vs-display-none.md)

**Q1. What is the difference between `display: none` and `visibility: hidden`?**

**A.** `display: none` removes the element from layout: no space is reserved and the page reflows. `visibility: hidden` hides it but keeps its box and space. Neither is clickable or read by screen readers.

**Q2. How is `opacity: 0` different from `visibility: hidden`?**

**A.** With `opacity: 0` the element is fully there: it keeps its space, receives clicks, hover and keyboard focus, and screen readers still read it. With `visibility: hidden` it cannot be interacted with. `opacity` is smoothly animatable and GPU-composited.

**Q3. Which one is better for performance?**

**A.** Toggling `display` triggers reflow plus repaint (expensive on big trees). `visibility` triggers repaint only. `opacity` often only needs compositing, the cheapest. For frequent show/hide animations prefer opacity (and transform) with visibility to block interaction.

**Q4. How do you animate a hide/show with CSS?**

**A.** Transition `opacity` and `visibility` together: `transition: opacity .2s, visibility .2s`. `display` cannot be transitioned the classic way. Newer browsers support `transition-behavior: allow-discrete` and `@starting-style` to animate `display`, but check support before relying on it.

**Q5. Can a child be visible if its parent has `visibility: hidden`?**

**A.** Yes. `visibility` is inherited but a child may set `visibility: visible` and it will show. With `display: none` on the parent, children can never show.

## [65. CSS Position (static, relative, absolute, fixed, sticky)](../../css/basic/65-css-position.md)

**Q1. Explain all five position values.**

**A.** `static` default, normal flow, offsets ignored. `relative` stays in flow, offsets from own spot, creates a reference for children. `absolute` out of flow, offsets from nearest non-static ancestor. `fixed` out of flow, offsets from viewport. `sticky` in flow until scroll reaches the threshold, then behaves fixed within its parent.

**Q2. Absolute is positioned relative to what?**

**A.** The nearest ancestor whose `position` is not `static` (relative, absolute, fixed, sticky). If none, the initial containing block (about the viewport size at the top of the page). Also, an ancestor with `transform`, `filter` or `will-change: transform` becomes the containing block for absolute and fixed children.

**Q3. Why is my `position: sticky` not working?**

**A.** Common causes: no `top/bottom/left/right` threshold; an ancestor has `overflow: hidden/auto/scroll` (it becomes the scroll container); the parent is too short, so there is no room to stick; or the element is inside a flex/grid container with `align-items: stretch` making its height equal to the parent (use `align-self: flex-start`).

**Q4. Difference between fixed and sticky?**

**A.** `fixed` is always pinned to the viewport and removed from flow (leaves a gap, you must add padding). `sticky` keeps its flow space, stays inside its parent, and only pins after reaching the threshold.

**Q5. Does `position: relative` with `top: 10px` affect other elements?**

**A.** No. The element moves visually but its original space stays reserved, so siblings do not shift. It is commonly used just to become a reference for absolute children.

## [66. Z-index + Stacking Context](../../css/basic/66-z-index-stacking-context.md)

**Q1. What is a stacking context?**

**A.** An isolated 3D layering group created by an element. Inside it, children are stacked by their own z-index; the whole group is then treated as one unit against its siblings. Creators include the root, `position` + `z-index`, fixed/sticky, `opacity < 1`, `transform`, `filter`, `isolation: isolate`.

**Q2. Why does `z-index: 9999` not work?**

**A.** Usually because the element is inside a lower stacking context, so it can never beat elements in a higher parent context. Or the element is `position: static` (z-index ignored, except flex/grid items). Find the ancestor that creates the context and fix its z-index.

**Q3. Which elements does z-index apply to?**

**A.** Positioned elements (relative, absolute, fixed, sticky) and flex/grid items. Not plain static blocks.

**Q4. If two elements have the same z-index, who wins?**

**A.** The one later in the DOM order is painted on top.

**Q5. How do you manage z-index in a large project?**

**A.** Define a scale with CSS variables or Tailwind tokens (dropdown, sticky, modal, toast), use portals for overlays, use `isolation: isolate` on components to contain their internal z-indexes, and avoid arbitrary huge numbers.

## [67. CSS Overflow](../../css/basic/67-css-overflow.md)

**Q1. What are the values of `overflow`?**

**A.** `visible` (default, spills), `hidden` (clips), `scroll` (always scrollbars), `auto` (scrollbars if needed), and `clip` (clips without creating a scroll container). Use `overflow-x`/`overflow-y` for separate axes.

**Q2. How do you make single-line text end with "..."?**

**A.** Three properties together: `white-space: nowrap; overflow: hidden; text-overflow: ellipsis;` and the element needs a constrained width. In a flex child also add `min-width: 0`.

**Q3. Why does `position: sticky` or an absolute dropdown break inside an overflow container?**

**A.** Any `overflow` other than `visible` makes the element a scroll container and clips descendants. Sticky then sticks relative to that container (not the page), and absolutely positioned dropdowns inside get clipped. Fix: remove overflow, or render the dropdown with a portal.

**Q4. What is the difference between `overflow: hidden` and `overflow: clip`?**

**A.** Both clip. `hidden` creates a scroll container (programmatic scroll still works, creates a BFC). `clip` does not create a scroll container or BFC and cannot be scrolled at all; it also allows `overflow-clip-margin`. Supported in all modern browsers.

**Q5. How do you remove horizontal scroll on mobile?**

**A.** First find the culprit (a wide element, `100vw` with scrollbar, long unbroken text, fixed-width image) using DevTools, then fix it: `max-width: 100%`, `overflow-wrap: anywhere`, `box-sizing: border-box`. Avoid hiding it with `body { overflow-x: hidden }` as a first fix because it masks the bug and can break sticky.

## [68. CSS Opacity vs RGBA](../../css/basic/68-css-opacity-vs-rgba.md)

**Q1. What is the difference between `opacity` and `rgba()`?**

**A.** `opacity` makes the whole element and all its children transparent as one unit. `rgba()` only makes one colour value (background, border, text colour) transparent, so children stay fully opaque.

**Q2. How do you make a semi-transparent background but keep the text solid?**

**A.** Use `background-color: rgba(0,0,0,.5)` (or `rgb(0 0 0 / .5)`, `#00000080`) on the parent. Do not use `opacity` on the parent; a child cannot become more opaque than its parent.

**Q3. Does `opacity: 0` remove the element?**

**A.** No. It stays in layout, receives pointer events and focus, and is read by screen readers. Use `visibility: hidden` or `display: none` to stop interaction, or `pointer-events: none` for clicks only.

**Q4. Does `opacity` affect stacking?**

**A.** Yes. Any `opacity` value below 1 creates a new stacking context, which can unexpectedly trap children's z-index values and make fixed children relative to it in some cases.

**Q5. What is the alpha channel and how do you write it in hex?**

**A.** Alpha is the 4th channel (0 to 1, or 0% to 100%). In hex use 8 digits `#RRGGBBAA`, e.g. `#00000080` is about 50% black. Also `hsla()`, `hsl(h s l / a)`, and `color-mix()` can do it.
