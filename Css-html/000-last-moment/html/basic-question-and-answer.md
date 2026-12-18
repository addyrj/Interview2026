# Basic Q&A

## Important scenario Q&A

**Q. A div works as a button with the mouse but fails from the keyboard. What changes?**

**A.** Use a native button and test focus, keyboard activation, disabled behavior and accessible name.

## [1. What is HTML + How Browser Renders](../../html/basic/01-what-is-html-how-browser-renders.md)

**Q1. What is HTML? Is it a programming language?**

**A.** HTML is a **markup language**, not a programming language. It has no logic (no loops, variables, conditions). It annotates content with tags so the browser knows what each piece is (heading, link, image, form). Logic comes from JavaScript, looks from CSS.

**Q2. Explain how a browser renders a web page.**

**A.** Download HTML -> parse into **DOM** -> download and parse CSS into **CSSOM** -> combine into the **render tree** (only visible nodes) -> **layout** (compute size/position) -> **paint** (draw pixels) -> **composite** (GPU stacks layers). This is called the Critical Rendering Path. JS can modify DOM/CSSOM and trigger layout and paint again.

**Q3. What is the DOM and how is it different from the HTML source?**

**A.** HTML source is the text file. The DOM is the **live, in-memory tree of objects** the browser builds from it. JS can change the DOM and the page updates without touching the source. The DOM may also differ from source because the browser fixes errors (e.g., adds missing `<tbody>`, closes unclosed tags). "View Source" shows the original; DevTools Elements shows the current DOM.

**Q4. Why does `<script>` placement matter?**

**A.** A normal `<script>` **blocks HTML parsing** while it downloads and runs. Placed in `<head>`, it delays the first paint. Solutions: put it at the end of `<body>`, or use `defer` (download in parallel, run after parsing, in order) or `async` (run as soon as downloaded, any order).

**Q5. What is the difference between a tag, an element and an attribute?**

**A.** Tag** = the markup label, `<p>` and `</p>`. **Element** = opening tag + content + closing tag, `<p>Hi</p>` (void elements like `<img>` have no content or closing tag). **Attribute** = extra info inside the opening tag as name/value, `<a href="/home">`.

## [2. HTML Document Structure (DOCTYPE, head, body)](../../html/basic/02-html-document-structure-doctype-head-body.md)

**Q1. What is `<!DOCTYPE html>` and is it an HTML tag?**

**A.** It is not a tag; it is a **declaration** (instruction) telling the browser to render in **standards mode** using the HTML5 spec. Without it, browsers fall back to **quirks mode** and emulate old, inconsistent behaviour (e.g., different box model in old IE). It must be the first line. It is case-insensitive.

**Q2. What is the difference between `<head>` and `<body>`?**

**A.** `<head>` holds **metadata** about the document (title, charset, viewport, links to CSS/JS, SEO and social tags) and is not displayed. `<body>` holds the **visible content** and interactive elements. Only `<title>` is surfaced (in the tab/bookmark/search result).

**Q3. Why do we need `<meta charset="UTF-8">` and where should it go?**

**A.** It tells the browser how to decode bytes into characters. UTF-8 supports all languages and emoji. Without it Hindi text may show as garbage. Place it as the **first element in `<head>`** (within the first 1024 bytes) so the browser knows the encoding before reading any text.

**Q4. What does `<meta name="viewport" content="width=device-width, initial-scale=1">` do?**

**A.** On mobile, browsers by default pretend the screen is ~980px wide and zoom out. This tag sets the layout viewport width to the real device width, so **media queries and responsive design work**. Without it, your responsive CSS appears to do nothing on phones.

**Q5. Can you have multiple `<h1>`, `<body>` or `<head>` tags? What if you omit `<html>`, `<head>`, `<body>`?**

**A.** Only one `<html>`, `<head>`, `<body>` is allowed. If you omit them, the HTML parser **auto-inserts** them in the DOM, so the page still works, but it is bad practice (attributes like `lang` are lost, validators fail, and tools behave inconsistently). Always write the full skeleton.

## [3. Semantic HTML (header, footer, main, section, article, nav, aside)](../../html/basic/03-semantic-html-header-footer-main-section-article-nav-aside.md)

**Q1. What is semantic HTML and why use it?**

**A.** Using elements that convey meaning (`<nav>`, `<article>`, `<button>`) rather than generic `<div>`/`<span>`. Benefits: **accessibility** (landmarks, roles for screen readers), **SEO** (crawlers identify main content and structure), **maintainability** (readable code), and **free built-in behaviour** (a `<button>` is focusable and keyboard-activatable).

**Q2. Difference between `<section>`, `<article>` and `<div>`?**

**A.** `<article>` is self-contained and independently distributable (blog post, comment, product card). `<section>` is a thematic grouping, usually with a heading (a chapter of a page). `<div>` has no meaning; use it only when you need a styling/JS hook and no semantic tag fits.

**Q3. Can a page have multiple `<header>` and `<footer>`?**

**A.** Yes. `<header>`/`<footer>` can appear inside `<article>` or `<section>` as that section's header/footer. Only the site-level ones (direct child of `<body>`) become the `banner`/`contentinfo` landmarks. But a page may have only **one visible `<main>`**, and `<main>` cannot be inside `<header>`, `<footer>`, `<nav>`, `<aside>` or `<article>`.

**Q4. When use `<nav>`? Should every group of links be a `<nav>`?**

**A.** No. `<nav>` is for **major navigation blocks** (main menu, breadcrumbs, table of contents, pagination). A few links in a footer don't need `<nav>`. If you have more than one `<nav>`, label each with `aria-label` ("Main", "Breadcrumb") so screen readers can distinguish them.

**Q5. Does semantic HTML improve SEO directly?**

**A.** Google does not give a "ranking boost" for the tag names alone, but semantic structure helps crawlers understand hierarchy and main content, improves accessibility signals and user experience (which affect ranking indirectly), and is required for rich results. It is a best practice, not a magic trick.

## [4. Non-Semantic HTML (div, span)](../../html/basic/04-non-semantic-html-div-span.md)

**Q1. What is the difference between `<div>` and `<span>`?**

**A.** `<div>` is a **block-level** container: starts on a new line, takes full available width, respects width/height/margins. `<span>` is **inline**: flows with text, only as wide as its content, ignores width/height and vertical margins. Neither has meaning. `div` groups blocks/sections; `span` groups bits of text.

**Q2. Why are div and span called non-semantic?**

**A.** Their names say nothing about the content's role. A browser, search engine or screen reader cannot tell what a `<div>` represents. Semantic tags (`<nav>`, `<article>`) communicate role and provide accessibility features automatically.

**Q3. Can you put a `<div>` inside a `<span>` or a `<div>` inside a `<p>`?**

**A.** By the HTML content model, **block content should not be inside inline or `<p>` elements**. `<p>` cannot contain a `<div>`; the parser auto-closes the `<p>` when it sees a `<div>`, creating a broken DOM (and React hydration warnings in Next.js: "`<div>` cannot be a descendant of `<p>`"). `<span>` should contain only phrasing content.

**Q4. Can I change `span` to behave like `div`?**

**A.** Yes, with CSS `display: block` (or `inline-block`/`flex`). Visually it then behaves like a block, but semantically it is still a generic span. Rendering behaviour (CSS) is separate from meaning (HTML).

**Q5. When is it correct to use a div?**

**A.** When there is no semantic element for the job: layout wrappers for Flex/Grid, a container for a CSS effect, a mount point (`<div id="root">`), or a JS hook. If you can name the content (navigation, button, article, list), use the semantic element instead.

## [5. Semantic vs Non-Semantic — Why it matters](../../html/basic/05-semantic-vs-non-semantic-why-it-matters.md)

**Q1. Why does semantic HTML matter?**

**A.** Four reasons: (1) **Accessibility**: assistive tech reads roles and landmarks; (2) **SEO**: crawlers understand structure and importance; (3) **Built-in behaviour**: keyboard focus, form submit, validation without extra JS; (4) **Maintainability**: code explains itself. It also improves reader mode, translation and voice tools.

**Q2. How does a screen reader use semantic HTML?**

**A.** It builds an **accessibility tree** from the DOM, mapping elements to roles (button, link, heading, navigation, main). Users can list all headings, jump between landmarks, or tab through links. A div has role "generic", so none of those shortcuts work.

**Q3. Is it OK to use `div` with `role="button"` and `tabindex="0"` instead of `<button>`?**

**A.** It can be made accessible, but you must manually add role, tabindex, Enter + Space key handling, disabled state and focus styles. That is more code and easy to get wrong. The first rule of ARIA: **if a native element exists, use it** instead of re-creating it.

**Q4. Does using semantic tags improve Google ranking?**

**A.** Not as a direct "boost", but it helps crawlers parse content, supports rich results (with structured data), improves Core Web Vitals-adjacent UX and accessibility, and prevents indexing problems. Using real `<a href>` links is essential: Google follows `href` links, not `onclick` handlers.

**Q5. When is non-semantic still the right choice?**

**A.** For pure layout/styling wrappers (flex/grid containers), React mount points, or when no semantic element describes the content. The goal is not zero divs; it is "semantic where meaning exists, div where it does not".

## [6. Headings (h1-h6) — SEO importance](../../html/basic/06-headings-h1-h6-seo-importance.md)

**Q1. How many `<h1>` tags should a page have?**

**A.** Best practice: **one** `<h1>` representing the main topic. HTML5 technically allows several, but the "document outline algorithm" was never implemented by browsers or screen readers, so multiple h1s do not create separate outlines. Google says multiple h1s will not harm, but one clear h1 is simplest for users and assistive tech.

**Q2. Why are headings important for SEO?**

**A.** They help crawlers understand the topic and structure, giving relevance signals (especially h1/h2 text), and enable rich result features like "jump to" links and featured snippets. They also improve readability and dwell time. They don't rank pages alone and keyword-stuffing them hurts.

**Q3. Can I skip heading levels, e.g., h1 then h3?**

**A.** Avoid it. It breaks the outline and confuses screen-reader users who navigate by level. Going back **up** (h3 to h2) is normal. Use CSS to change the look; never pick a heading level for its default size.

**Q4. Difference between `<title>`, `<h1>` and `<header>`?**

**A.** `<title>` (in `<head>`) is the name shown in the tab and search results. `<h1>` is the visible main heading on the page. `<header>` is a **sectioning container** (logo, nav, intro); it is not a heading. They should relate but can differ in wording.

**Q5. How do you make a heading visually hidden but available to screen readers?**

**A.** Use a **visually-hidden/sr-only** CSS utility (absolute position, 1px size, clipped, overflow hidden). Do not use `display: none` or `visibility: hidden`, as they remove it from the accessibility tree. Tailwind provides `sr-only`.

## [7. Paragraphs, Links, Images](../../html/basic/07-paragraphs-links-images.md)

**Q1. Why is the `alt` attribute important?**

**A.** It is the **text alternative** for an image: screen readers read it, it shows when the image fails to load, and search engines use it to understand the image (image SEO). Informative images need a descriptive alt; decorative images get `alt=""` so assistive tech skips them. Never omit the attribute (readers may read the file name).

**Q2. What does `target="_blank"` do and why add `rel="noopener noreferrer"`?**

**A.** It opens the link in a new tab. Without `noopener`, the new page gets a `window.opener` reference and could redirect your page (**reverse tabnabbing**). Modern browsers treat `_blank` as `noopener` by default, but writing it keeps older browsers safe. `noreferrer` also hides the referrer URL.

**Q3. Difference between `<strong>`/`<em>` and `<b>`/`<i>`?**

**A.** `<strong>` = strong importance, `<em>` = stress emphasis; both have meaning for assistive tech. `<b>` and `<i>` are for stylistic offsets (keywords, foreign terms, thoughts) without added importance. All four render bold/italic by default, but you should choose by meaning.

**Q4. How do you make images responsive and avoid layout shift?**

**A.** Set `width` and `height` attributes (browser computes aspect ratio before load), then CSS `max-width: 100%; height: auto`. Use `srcset`/`sizes` or `<picture>` for different resolutions, `loading="lazy"` for off-screen images, and modern formats (WebP/AVIF). In Next.js use `next/image`.

**Q5. Relative vs absolute vs root-relative URL?**

**A.** Absolute**: full URL (`https://site.com/a.png`). **Relative**: from the current file (`../img/a.png`, `a.png`). **Root-relative**: from the domain root (`/img/a.png`). Root-relative is robust for site-internal links; relative is good for portable folders; absolute is needed for external resources.

## [8. Lists (ul, ol, dl)](../../html/basic/08-lists-ul-ol-dl.md)

**Q1. Difference between `<ul>`, `<ol>` and `<dl>`?**

**A.** `<ul>` = unordered, order irrelevant (bullets). `<ol>` = ordered, sequence matters (numbers; supports `start`, `reversed`, `type`). `<dl>` = description list of name-value groups using `<dt>` (term) and `<dd>` (description). Use by meaning, not by looks.

**Q2. Why is a navigation menu usually built with `<ul>`?**

**A.** A menu is semantically a **list of links**. Screen readers announce "list, 5 items", letting users know how long it is and where they are. It also gives easy styling hooks. The standard pattern is `<nav><ul><li><a>`.

**Q3. How do you nest a list correctly?**

**A.** Put the child `<ul>`/`<ol>` **inside an `<li>`** of the parent list, after the item's text. Putting it directly inside the parent `<ul>` is invalid HTML.

**Q4. How do you remove bullets and the left indent? Any accessibility side effect?**

**A.** `list-style: none; margin: 0; padding: 0;`. In Safari/VoiceOver, removing markers with `list-style: none` can drop the list role, so add `role="list"` to the `<ul>` when the list structure matters. Alternatively `list-style-type: ""` keeps semantics in some cases.

**Q5. In React, why does a list need a `key` and what should it be?**

**A.** `key` lets React identify items between renders so it can update/reorder DOM nodes correctly, preserving state. Use a **stable unique id** from your data. Using the array index is fine only for static lists that never reorder, insert or delete; otherwise it causes wrong state and wasteful re-renders.

## [9. Tables (table, tr, td, th, thead, tbody, tfoot)](../../html/basic/09-tables-table-tr-td-th-thead-tbody-tfoot.md)

**Q1. When should you use a table, and when not?**

**A.** Use a table for **tabular data** (information with relationships across rows and columns: schedules, comparisons, reports). Do **not** use tables for page layout: that is rigid, not responsive, and confuses assistive tech. Use Flexbox/Grid for layout.

**Q2. Why use `<thead>`, `<tbody>` and `<tfoot>`?**

**A.** They group rows semantically so browsers/AT understand header, body and summary; the header can repeat on each printed page, tbody can scroll independently, and CSS/JS selectors become simpler. Browsers insert an implicit `<tbody>` if missing, so selectors like `table > tr` do not match.

**Q3. Difference between `<th>` and `<td>`? What is `scope`?**

**A.** `<th>` is a **header cell** (bold and centered by default, announced as a label by screen readers); `<td>` is a **data cell**. `scope="col"` or `scope="row"` states whether the header applies to the column or row below/next to it. For complex tables use `headers` + `id`.

**Q4. How do you make a table responsive?**

**A.** (1) Wrap in `overflow-x: auto` container so it scrolls sideways. (2) Hide less important columns on small screens. (3) Convert rows to stacked cards using media queries (`display: block` on `tr`/`td` and `td::before { content: attr(data-label) }`). (4) Use `table-layout: fixed` and `word-break` for long text.

**Q5. What do `colspan` and `rowspan` do, and what does `border-collapse` do?**

**A.** `colspan` merges a cell across columns and `rowspan` across rows; the covered cells must be omitted from the markup. `border-collapse: collapse` merges adjacent cell borders into one line; the default `separate` leaves gaps controlled by `border-spacing`.

## [10. Forms (form, input, label, button, select, textarea)](../../html/basic/10-forms-form-input-label-button-select-textarea.md)

**Q1. Why use `<label>` and how do you connect it to an input?**

**A.** A label gives the input an **accessible name** (screen readers read it) and enlarges the click target (click label -> focus/toggle input). Connect with `for="id"` matching the input's `id`, or by wrapping the input inside the label. Placeholder text is not a substitute: it disappears when typing and has weak accessibility.

**Q2. What is the difference between `id` and `name` on inputs?**

**A.** `id` is a unique identifier for the DOM (label `for`, CSS, JS, anchors). `name` is the **key** under which the value is sent in the form submission and used to group radio buttons. Fields without `name` are not submitted.

**Q3. What is the default `type` of a `<button>` inside a form?**

**A.** `submit`. So any button in a form submits it unless you write `type="button"`. This is a classic bug when a "Cancel" or "Show password" button reloads the page. In React, also remember `e.preventDefault()` in `onSubmit`.

**Q4. `<input>` vs `<textarea>` vs `<select>`?**

**A.** `<input>` is a void element for single-line values (behaviour depends on `type`). `<textarea>` is for multi-line text (initial value goes between tags, `rows`/`cols`). `<select>` renders a dropdown of `<option>`s; `multiple` allows several selections. Radio/checkbox are inputs; `<datalist>` gives suggestions.

**Q5. Controlled vs uncontrolled forms in React?**

**A.** Controlled**: the input value lives in React state (`value` + `onChange`); easy validation and conditional UI but re-renders on each key. **Uncontrolled**: DOM holds the value; read it via `ref` or `FormData` on submit; fewer re-renders. Libraries like React Hook Form use uncontrolled inputs for performance.

## [11. Form Attributes (action, method, enctype)](../../html/basic/11-form-attributes-action-method-enctype.md)

**Q1. Difference between GET and POST in forms?**

**A.** GET** appends data to the URL query string: visible, bookmarkable, cacheable, size-limited, should be **idempotent/read-only** (search, filters). **POST** sends data in the request body: not in URL/history, larger payloads, used to **create or change** data (login, payments, uploads). Neither is secure without HTTPS; POST just avoids exposing data in the URL.

**Q2. What does `action` do and what if I omit it?**

**A.** `action` is the URL that handles the submission. If omitted, the form submits to the **current page URL** (the same document). In SPAs, you usually keep it empty/absent and handle `onSubmit` with JavaScript.

**Q3. When do you need `enctype="multipart/form-data"`?**

**A.** Whenever the form has `<input type="file">` and uses POST. The default urlencoded format would send only the file *name*, not its contents. Multipart splits the body into parts with a boundary so binary data can be included. It is ignored for GET.

**Q4. What is the default `method` and default `enctype`?**

**A.** Default method is **GET**; default enctype is **`application/x-www-form-urlencoded`**. So a form with neither attribute sends a GET to the current URL with a query string.

**Q5. How do you change the destination of a specific submit button, and how do you send JSON from a form?**

**A.** Use `formaction`, `formmethod`, `formenctype` on that `<button>`/`<input type="submit">`. A native form cannot send JSON; instead intercept `submit`, build the object (`Object.fromEntries(new FormData(form))`) and `fetch` with `Content-Type: application/json`.

## [12. Input Types (text, email, password, checkbox, radio, file, date)](../../html/basic/12-input-types-text-email-password-checkbox-radio-file-date.md)

**Q1. Why use `type="email"` instead of `type="text"`?**

**A.** It gives **built-in format validation** (CSS `:invalid` + blocks submit), the right **mobile keyboard** (@ and .), autofill hints, and `multiple` support. It is only a *client-side* convenience: the server must still validate because anyone can bypass the browser.

**Q2. Difference between checkbox and radio?**

**A.** Radio**: choose exactly **one** of a group; inputs sharing the same `name` are mutually exclusive; once selected, you cannot unselect by clicking again. **Checkbox**: independent on/off; many can be selected; each can be toggled. A checked checkbox submits `name=value`; an unchecked one submits **nothing**.

**Q3. How do you handle file uploads in HTML?**

**A.** Use `<input type="file" name="photo" accept="image/*">` (add `multiple` for several). In a native form set `method="post"` and `enctype="multipart/form-data"`. In JS read `input.files[0]` (a `File` with name, size, type), validate size/type, and send with `FormData`. You cannot preset a value for security reasons.

**Q4. What is the value format of `type="date"` and what are its limitations?**

**A.** `value` is always an ISO string `yyyy-mm-dd`, regardless of how the browser displays it locally. Limitations: picker UI differs by browser/OS, styling is limited, time zones are not included (use `datetime-local` for date+time, no timezone), and for complex needs (ranges, disabled days) teams use a date-picker library. Use `min`/`max` for allowed ranges.

**Q5. Why shouldn't you use `type="number"` for phone numbers, OTPs or card numbers?**

**A.** Number inputs allow only numeric values, drop leading zeros, show spinner arrows, change value on mouse wheel/arrow keys, and accept `e`, `+`, `-`. Identifiers are **strings, not quantities**. Use `type="text"` (or `tel`) with `inputmode="numeric"`, `pattern` and `autocomplete="one-time-code"` for OTPs.

## [13. Form Validation (required, pattern, min, max)](../../html/basic/13-form-validation.md)

**Q1. How do you validate a form without JavaScript?**

**A.** Use HTML5 constraint attributes: `required`, `type="email"/"url"/"number"`, `minlength`, `maxlength`, `min`, `max`, `step` and `pattern`. On submit the browser checks them, blocks the request if something is invalid, focuses the first bad field and shows a message. CSS pseudo-classes `:valid` and `:invalid` let you style the result.

**Q2. Is client-side validation enough? Why or why not?**

**A.** No. It is only for user experience. Anyone can disable it with DevTools, remove `required`, or call your API directly with curl or Postman. The server must always validate and sanitize again. Client-side = fast feedback, server-side = actual security and data integrity.

**Q3. How does `pattern` work? Any gotchas?**

**A.** `pattern` takes a JavaScript-style regular expression and the value must **fully match** it (the browser implicitly wraps it as `^(?:pattern)$`, so you do not add anchors). It works only on text-like inputs (text, tel, email, url, search, password). It is skipped if the field is empty (combine with `required`). Add a `title` attribute to explain the format to users.

**Q4. How do you show a custom error message or disable the default bubbles?**

**A.** For a custom message use `input.setCustomValidity("My message")`; the field then counts as invalid until you call `setCustomValidity("")`. To replace the browser bubbles entirely, add `novalidate` to the `<form>`, listen to the `invalid`/`submit` events, check `input.validity` flags (`valueMissing`, `typeMismatch`, `patternMismatch`, `rangeOverflow`...) and render your own messages with `aria-describedby` and `role="alert"`.

**Q5. What is the difference between `:invalid` and `:user-invalid`?**

**A.** `:invalid` matches as soon as the value breaks a rule, even on page load with an empty `required` field, which makes forms look angry too early. `:user-invalid` matches only after the user has interacted with the field (blurred or tried to submit). It is supported in all current evergreen browsers (since about 2023), so use it for nicer UX, with `:invalid` as a fallback for older browsers.

## [14. HTML Attributes (id, class, name, placeholder, value)](../../html/basic/14-html-attributes.md)

**Q1. What is the difference between `id` and `class`?**

**A.** `id` must be unique in the document and identifies one element; it is used for anchors, `label for`, ARIA relationships and JS lookups. `class` is reusable: many elements share it and one element can have several (`class="btn primary"`). In CSS, `#id` has higher specificity than `.class`, so prefer classes for styling and keep ids for hooks/anchors.

**Q2. What does the `name` attribute do on a form field? What if it is missing?**

**A.** `name` is the key under which the value is sent (`email=a@b.com`) in the query string or body, and what `FormData` uses. A control without `name` is not submitted at all. Radio buttons with the same `name` are one group, so only one can be selected. `id` is not a replacement for `name`.

**Q3. `placeholder` vs `value` vs `label`: what is the difference?**

**A.** `value` is the actual data (initial or current) and is submitted. `placeholder` is a temporary hint that is never submitted and disappears on typing; it has low contrast and vanishes, so it must not replace a `<label>` (accessibility). `<label>` is the permanent accessible name of the field.

**Q4. What are boolean attributes? Does `disabled="false"` enable an element?**

**A.** Boolean attributes (`disabled`, `checked`, `required`, `readonly`, `hidden`, `autofocus`) are true when present and false when absent, regardless of value. So `disabled="false"` is still disabled. To enable it, remove the attribute (`removeAttribute('disabled')` or `el.disabled = false`). In JSX you write `disabled={false}` and React omits it.

**Q5. What is the difference between an attribute and a property?**

**A.** Attributes are what you write in HTML and are stored as strings (`getAttribute`). Properties are live values on the DOM object (`el.value`, `el.checked`). They are often linked but not always: for `<input value="a">` the attribute is the initial value, while `input.value` changes as the user types. Likewise `class` attribute maps to `className`/`classList`.

## [15. Meta Tags (charset, viewport, description, og tags)](../../html/basic/15-meta-tags.md)

**Q1. Why is `<meta charset="UTF-8">` important and where should it go?**

**A.** It tells the browser how to decode bytes into characters. Without it the browser may guess wrong and show garbage for non-English text or special symbols. It must be within the first 1024 bytes, so put it as the first child of `<head>`, before `<title>` or anything with text. UTF-8 covers all languages and emoji.

**Q2. What does the viewport meta tag do and what should you avoid in it?**

**A.** On mobile, browsers by default render pages in a virtual ~980px wide viewport and shrink it down. `width=device-width, initial-scale=1` makes the layout width equal the real device width so responsive CSS and media queries work. Avoid `user-scalable=no` and `maximum-scale=1`, because they stop users from zooming, which harms accessibility.

**Q3. What are Open Graph tags and why do they matter?**

**A.** Open Graph (`og:title`, `og:description`, `og:image`, `og:url`, `og:type`) is a protocol from Facebook that social platforms and chat apps read to build a link preview card. Image should be an absolute URL, around 1200x630. Crawlers do not execute JavaScript, so tags must be in the server-rendered HTML (Next.js `metadata` handles this).

**Q4. Does `<meta name="description">` improve Google ranking?**

**A.** Not directly; Google does not use it as a ranking factor. But Google often shows it as the snippet, so a good unique description improves click-through rate. Google may also ignore it and generate its own snippet from page content. Keep it about 120-160 characters, unique per page.

**Q5. What is the difference between `name`, `property` and `http-equiv` in meta tags?**

**A.** `name` + `content` is the standard way for general metadata (description, viewport, robots, theme-color). `property` + `content` is used by Open Graph (and RDFa) tags like `og:title`. `http-equiv` simulates an HTTP response header (for example `refresh` or `content-security-policy`), though real headers are preferred. `charset` is a standalone attribute.

## [16. HTML Comments](../../html/basic/16-html-comments.md)

**Q1. How do you write a comment in HTML and is it visible to users?**

**A.** `<!-- comment -->`. The browser does not render it, so it is not visible on the page, but it is sent to the browser and appears in View Source and DevTools. So it is not private.

**Q2. Can HTML comments be nested?**

**A.** No. The comment ends at the first `-->`. Anything after it is treated as normal content and can show up as text. To disable a block that already contains a comment, remove the inner comment or use your editor's shortcut (Ctrl+/ or Cmd+/) which handles this correctly for the file type.

**Q3. What is the syntax of comments in CSS and JavaScript, and why not `<!-- -->`?**

**A.** CSS uses `/* ... */`. JavaScript uses `// ...` for a single line and `/* ... */` for blocks. HTML comment syntax is only valid in the HTML parser context; inside `<style>` or `<script>` the content is parsed as CSS or JS, so `<!-- -->` is not the right syntax there. In JSX use `{/* ... */}`.

**Q4. Do comments affect performance or SEO?**

**A.** They add bytes to the HTML download, so thousands of lines of dead commented code slow it slightly; build tools minify HTML and strip comments in production. They do not help SEO because search engines ignore them. Never rely on a comment to hide content from users or to hide secrets.

**Q5. Are comments part of the DOM?**

**A.** Yes. A comment becomes a Comment node (`nodeType === 8`, `node.nodeValue` has the text). It is not in `element.children` (only elements) but is in `childNodes`. Frameworks sometimes use comment nodes as placeholders or markers (for example React hydration markers, or Vue's `<!---->` for `v-if` false).

## [17. HTML Entities (&nbsp; &lt; &gt; &amp;)](../../html/basic/17-html-entities.md)

**Q1. What is an HTML entity and why do we need them?**

**A.** An entity is an `&name;` or `&#number;` sequence that represents a character. We need them for reserved characters (`<`, `>`, `&`, quotes in attributes) that the parser would treat as markup, for characters hard to type, and for special whitespace like `&nbsp;`.

**Q2. What is `&nbsp;` and how is it different from a normal space?**

**A.** `&nbsp;` is a non-breaking space (U+00A0). A normal space can collapse (multiple spaces become one) and the line can wrap at it. A non-breaking space does not collapse and the browser will not break the line there. Use it to keep things like "10 kg" together, but use CSS (`margin`, `padding`, `white-space: nowrap`) for layout.

**Q3. How do you display `<div>` as text on a web page?**

**A.** Write `&lt;div&gt;`. In a code sample also wrap it in `<code>` or `<pre>`. Escape at least `<` and `&`; escaping `>` is good practice.

**Q4. How do entities relate to XSS prevention?**

**A.** Escaping user-provided text (`<` to `&lt;`, `&` to `&amp;`, quotes to `&quot;`) makes the browser treat it as text, not as tags or scripts. React does this by default for `{value}` in JSX. Risky APIs are `innerHTML` and `dangerouslySetInnerHTML`; prefer `textContent` or sanitize with DOMPurify. The escaping needed depends on the context (HTML text, attribute, URL, JS), so use a library or framework instead of ad-hoc regex.

**Q5. Why does `{"&amp;"}` print `&amp;` in React but `&amp;` in JSX text prints `&`?**

**A.** JSX literal text goes through the JSX/HTML entity decoding step at compile time, so `&amp;` becomes `&`. A JavaScript string inside curly braces is a plain string and is not decoded; React then escapes it again for the DOM, so you literally see `&amp;`. Use the real character (`"&"`) or a unicode escape (`" "`).

## [18. Inline vs Block Elements](../../html/basic/18-inline-vs-block-elements.md)

**Q1. What is the difference between block and inline elements?**

**A.** Block elements start on a new line, take full available width by default, and respect `width`, `height`, `margin` and `padding` on all sides (`div`, `p`, `h1`, `section`). Inline elements flow within text, take only content width, ignore `width`/`height` and vertical margins (`span`, `a`, `strong`, `em`).

**Q2. What is `inline-block` and when would you use it?**

**A.** It flows inline (sits next to siblings on a line) but behaves like a block inside, so `width`, `height`, and vertical margin/padding work. Use it for buttons, badges, and small fixed-size items in a row. Today `flex` or `grid` is usually better because it avoids the whitespace gap between inline-blocks.

**Q3. Can you put a block element inside an inline element? What about `<div>` inside `<p>`?**

**A.** Generally no. The HTML content model says inline (phrasing) elements should contain only phrasing content. `<a>` is a special case: it is transparent and can wrap blocks in HTML5. A `<p>` can only contain phrasing content, so a `<div>` inside it makes the parser automatically close the `<p>`, which can cause unexpected DOM and React hydration errors.

**Q4. Do `<img>`, `<input>` and `<button>` count as inline or block?**

**A.** They are inline-level "replaced"/atomic elements: they sit in a line of text, but unlike plain inline elements they accept `width` and `height` (behaving like inline-block). A common side effect is a small gap under an `<img>` because it sits on the text baseline; fix with `display: block` or `vertical-align: middle`.

**Q5. How do you change an element's behaviour and what does `display: none` do?**

**A.** Use the CSS `display` property: `block`, `inline`, `inline-block`, `flex`, `grid`. `display: none` removes the element from the layout completely (no space taken, not accessible to screen readers); `visibility: hidden` hides it but keeps its space. HTML tags only set the default display; CSS can override any of them.

## [19. HTML5 New Elements](../../html/basic/19-html5-new-elements.md)

**Q1. Name some new elements introduced in HTML5 and why they matter.**

**A.** Semantic: `header`, `nav`, `main`, `section`, `article`, `aside`, `footer`; content: `figure`, `figcaption`, `time`, `mark`; interactive: `details`, `summary`, `dialog`; forms: `datalist`, `progress`, `meter`, `output`; media: `audio`, `video`, `canvas`. They add meaning (SEO, accessibility) and built-in behavior (no Flash or heavy JS plugins).

**Q2. What is the difference between `<progress>` and `<meter>`?**

**A.** `<progress>` shows how far a task has advanced toward completion (upload, delivery, loading); it can be indeterminate when `value` is omitted. `<meter>` shows a scalar measurement within a known range (disk usage, battery, rating) and supports `low`, `high`, `optimum` to color it as good/bad.

**Q3. How does `<dialog>` work and what do you get for free?**

**A.** `dialog.showModal()` opens it as a modal in the top layer with a `::backdrop`, traps focus inside, makes the rest of the page inert and closes on Esc. `dialog.show()` opens non-modal. `dialog.close(returnValue)` closes it; a `<form method="dialog">` closes on submit. It is supported in all modern browsers; you still need to label it (`aria-labelledby`) and manage returning focus where needed.

**Q4. Which old elements are obsolete in HTML5 and what replaces them?**

**A.** `<center>`, `<font>`, `<big>`, `<strike>`, `<marquee>`, `<frame>/<frameset>`, `<acronym>`. Styling moved to CSS (`text-align`, `font-*`, `text-decoration`, animations), `<acronym>` became `<abbr>`, and frames were replaced by `<iframe>`/modern layouts.

**Q5. Is `<section>` the same as `<div>`? When use which?**

**A.** No. `<section>` is a thematic grouping that should have a heading and appears in the document outline (and becomes a "region" landmark if it has an accessible name). `<div>` has no meaning and is just a styling/layout wrapper. Use `article` for self-contained content, `section` for chapters of a page, and `div` when you only need a hook for CSS or JS.

## [20. Audio + Video Tags](../../html/basic/20-audio-video-tags.md)

**Q1. Why use multiple `<source>` elements inside `<video>`?**

**A.** Different browsers support different codecs/containers. The browser tests each `<source>` in order (using `type`) and plays the first one it supports, downloading only that file. Listing WebM/AV1 first and MP4/H.264 as the fallback gives smaller files for modern browsers and compatibility for all. Text inside `<video>` is fallback content for browsers without support.

**Q2. Why doesn't my `autoplay` video play? How do you fix it?**

**A.** Browsers block autoplay with sound to avoid annoying users. Autoplay works when the video is `muted` (and on iOS also `playsinline`), or when the user has interacted with the site. Use `<video autoplay muted loop playsinline>`. Also `video.play()` returns a Promise that rejects when blocked, so catch it.

**Q3. What does `preload` do and which value should you pick?**

**A.** It is a hint for how much media to fetch before the user presses play: `none` (nothing, saves bandwidth), `metadata` (duration/dimensions only, a good default), `auto` (browser may download the whole file). On mobile data or pages with many videos use `none` or `metadata`, and a `poster` image so the player does not look empty.

**Q4. How do you add subtitles and make video accessible?**

**A.** Add `<track kind="subtitles" src="en.vtt" srclang="en" label="English" default>` with a WebVTT file; use `kind="captions"` for deaf/hard-of-hearing users (includes sound descriptions). Provide a transcript for audio-only content, keep `controls` available (keyboard accessible), avoid autoplay with sound, and respect `prefers-reduced-motion` for decorative backgrounds.

**Q5. How do you build custom video controls?**

**A.** Remove `controls`, and build your own buttons that call the Media API: `play()`, `pause()`, set `currentTime`, `volume`, `muted`, `playbackRate`, `requestFullscreen()`, and listen to events such as `timeupdate`, `loadedmetadata`, `ended`. Keep the controls keyboard accessible with real `<button>`s and ARIA labels, and handle the promise from `play()`.
