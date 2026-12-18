# Dom Questions Q&A

## Important scenario Q&A

**Q. A delegated click handler fails when the user clicks an icon inside the button. How do you fix it?**

**A.** Find the nearest intended control from the event target and verify it belongs to the container. Test clicks on nested elements and outside the control.

## [Q221. Event Delegation Example](../../js-practice/08-dom-questions/221-event-delegation.md)

**Q.**

You have a `<ul>` with many `<li>` items (some added later dynamically).
Attach ONE click listener so that clicking any `<li>` logs its text, without adding a listener on every item.

**A.**

```html
<ul id="list">
  <li data-id="1">Apple</li>
  <li data-id="2">Banana</li>
</ul>
```

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Get the parent element once
// Step 2: Attach a single click listener on the parent
// Step 3: Use event.target.closest() to find the clicked <li>

const list = document.getElementById('list'); // parent container

list.addEventListener('click', (event) => {   // one listener for all children
  const li = event.target.closest('li');      // find nearest li (handles nested tags)
  if (!li || !list.contains(li)) return;      // ignore clicks outside any li
  console.log('Clicked:', li.textContent, 'id =', li.dataset.id); // use the item
});

// Dynamically added items work automatically
const newLi = document.createElement('li');   // create new item
newLi.textContent = 'Cherry';                 // set its text
newLi.dataset.id = '3';                       // set data-id
list.appendChild(newLi);                      // add to DOM (no new listener needed)

// ============================================
// TEST CASES
// ============================================

// Test 1: click "Apple"   -> Expected: Clicked: Apple id = 1
// Test 2: click "Cherry"  -> Expected: Clicked: Cherry id = 3 (works for dynamic item)
// Test 3: click the gap in <ul> outside li -> Expected: nothing logged
// Console check: list.querySelectorAll('li').length // Expected: 3
```

Click on `<li>` bubbles to `<ul>`, where our handler runs. `event.target` tells which child was clicked, and `closest()` handles clicks on inner tags like `<span>`. One listener means less memory and dynamic items work for free.
हिंदी: Bubbling की वजह से parent को child का click मिलता है, और `target` से पता चलता है कि कौन सा child था।

## [Q222. Custom Event Example](../../js-practice/08-dom-questions/222-custom-event.md)

**Q.**

Create and dispatch a custom event `cart:add` carrying data `{ id, qty }`.
Another part of the page should listen and log the data. The event should bubble to `document`.

**A.**

```html
<button id="addBtn">Add to cart</button>
```

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Create a CustomEvent with detail payload
// Step 2: Listen on document for the event name
// Step 3: Dispatch from the button

const btn = document.getElementById('addBtn');        // source element

document.addEventListener('cart:add', (e) => {        // listener on document
  console.log('Cart add:', e.detail.id, e.detail.qty); // read payload from detail
});

btn.addEventListener('click', () => {                 // when button clicked
  const event = new CustomEvent('cart:add', {         // create custom event
    detail: { id: 101, qty: 2 },                      // data to send
    bubbles: true,                                    // let it bubble up to document
    cancelable: true,                                 // allow preventDefault()
  });
  const notCancelled = btn.dispatchEvent(event);      // fire it; returns false if prevented
  console.log('Not cancelled?', notCancelled);        // show result
});

// ============================================
// TEST CASES
// ============================================

// Test 1: btn.click()  -> Expected: Cart add: 101 2  then  Not cancelled? true
// Test 2: with bubbles:false -> Expected: document listener never fires
// Test 3: add listener calling e.preventDefault(), click -> Expected: Not cancelled? false
```

The event is dispatched on the button and, with `bubbles: true`, travels up to `document` where our listener catches it. Data travels inside `detail`. `cancelable` lets listeners veto via `preventDefault()`.
हिंदी: `bubbles: true` से event document तक पहुँचता है, और data `detail` में मिलता है।

## [Q223. Intersection Observer](../../js-practice/08-dom-questions/223-intersection-observer.md)

**Q.**

Use `IntersectionObserver` to add a class `visible` to every `.card` when at least 30% of it enters the viewport.
Stop observing an element once it has become visible.

**A.**

```html
<div class="card">One</div>
<div class="card">Two</div>
<div class="card">Three</div>
```

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Create observer with callback + threshold option
// Step 2: In callback, check isIntersecting
// Step 3: Add class and unobserve to save work
// Step 4: Observe each .card

const observer = new IntersectionObserver(           // create the observer
  (entries, obs) => {                                // callback gets changed entries
    entries.forEach((entry) => {                     // loop each changed element
      if (entry.isIntersecting) {                    // is it in view?
        entry.target.classList.add('visible');       // reveal it
        obs.unobserve(entry.target);                 // stop watching it
      }
    });
  },
  { threshold: 0.3, rootMargin: '0px' }              // fire at 30% visibility
);

document.querySelectorAll('.card').forEach((card) => { // find all cards
  observer.observe(card);                              // start observing each
});

// ============================================
// TEST CASES
// ============================================

// Test 1: scroll until a card is 30% visible
//   -> Expected: card.classList.contains('visible') === true
// Test 2: scroll back up, then down again
//   -> Expected: no repeat callback (already unobserved)
// Test 3: Console: document.querySelectorAll('.card.visible').length
//   -> Expected: number of cards you have scrolled into view
```

The browser computes intersection off the main thread and calls back only on changes. `threshold: 0.3` means fire when 30% is visible. `unobserve` avoids needless future callbacks.
हिंदी: Browser खुद visibility check करता है, इसलिए scroll listener से ज़्यादा fast और हल्का है।

## [Q224. Mutation Observer](../../js-practice/08-dom-questions/224-mutation-observer.md)

**Q.**

Watch a `#container` element and log whenever children are added/removed or its `class` attribute changes.
Show how to stop watching.

**A.**

```html
<div id="container" class="box"></div>
```

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Create observer with a callback receiving mutation records
// Step 2: Call observe(target, options) choosing what to watch
// Step 3: Call disconnect() when done

const container = document.getElementById('container'); // element to watch

const observer = new MutationObserver((mutations) => {  // callback gets list of records
  mutations.forEach((m) => {                             // loop each record
    if (m.type === 'childList') {                        // children changed
      console.log('added:', m.addedNodes.length, 'removed:', m.removedNodes.length);
    } else if (m.type === 'attributes') {                // attribute changed
      console.log('attr', m.attributeName, 'old =', m.oldValue); // which attr + old value
    }
  });
});

observer.observe(container, {                            // start watching
  childList: true,                                       // add/remove children
  attributes: true,                                      // attribute changes
  attributeFilter: ['class'],                            // only the class attribute
  attributeOldValue: true,                               // keep old value
});

// ============================================
// TEST CASES
// ============================================

container.appendChild(document.createElement('p'));      // Expected: added: 1 removed: 0
container.removeChild(container.firstChild);             // Expected: added: 0 removed: 1
container.className = 'box active';                      // Expected: attr class old = box
container.id = 'changed';                                // Expected: nothing (id filtered out)
observer.disconnect();                                   // stop watching
container.className = 'x';                               // Expected: nothing logged
```

The browser batches changes and delivers them as records in a microtask after the current script. Options decide what is tracked, so unrelated changes cost nothing. `disconnect()` releases the observer.
हिंदी: Options से तय होता है क्या देखना है, और `disconnect()` से watching बंद हो जाती है।

## [Q225. Drag and Drop](../../js-practice/08-dom-questions/225-drag-and-drop.md)

**Q.**

Make `.item` elements draggable and allow dropping them into `#dropzone` using the HTML5 Drag and Drop API.

**A.**

```html
<div class="item" id="a" draggable="true">Item A</div>
<div class="item" id="b" draggable="true">Item B</div>
<div id="dropzone" style="min-height:80px;border:2px dashed gray">Drop here</div>
```

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: On dragstart save dragged element id in dataTransfer
// Step 2: On dragover of zone call preventDefault (allow drop)
// Step 3: On drop read id and append the element

const zone = document.getElementById('dropzone');        // drop target

document.querySelectorAll('.item').forEach((item) => {   // each draggable
  item.addEventListener('dragstart', (e) => {            // drag begins
    e.dataTransfer.setData('text/plain', item.id);       // save which element
    e.dataTransfer.effectAllowed = 'move';               // we will move it
  });
});

zone.addEventListener('dragover', (e) => {               // while hovering the zone
  e.preventDefault();                                    // REQUIRED to allow dropping
  zone.classList.add('hover');                           // visual feedback
});

zone.addEventListener('dragleave', () => {              // pointer left the zone
  zone.classList.remove('hover');                        // remove feedback
});

zone.addEventListener('drop', (e) => {                   // item dropped
  e.preventDefault();                                    // stop browser opening/navigating
  const id = e.dataTransfer.getData('text/plain');       // read saved id
  const el = document.getElementById(id);                // find element
  if (el) zone.appendChild(el);                          // move into zone
  zone.classList.remove('hover');                        // clear feedback
  console.log('Dropped:', id);                           // log result
});

// ============================================
// TEST CASES
// ============================================

// Test 1: drag Item A into zone -> Expected: Dropped: a ; zone.children.length === 1
// Test 2: drag Item B into zone -> Expected: Dropped: b ; zone.children.length === 2
// Test 3: remove e.preventDefault() in dragover -> Expected: drop never fires
```

`dataTransfer` carries data between `dragstart` and `drop`. Elements are not drop targets by default; cancelling `dragover` marks the zone as valid. Appending the same node moves it.
हिंदी: `dataTransfer` data ले जाता है, और `dragover` cancel करने से zone valid drop target बनता है।

## [Q226. Infinite Scroll DOM](../../js-practice/08-dom-questions/226-infinite-scroll-dom.md)

**Q.**

Build infinite scroll: when the user reaches the bottom of `#feed`, load the next page of items and append them. Prevent duplicate loads while one is in flight.

**A.**

```html
<div id="feed"></div>
<div id="sentinel">Loading...</div>
```

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Keep page + loading flag
// Step 2: loadMore() fetches data and appends via DocumentFragment
// Step 3: Observer on sentinel triggers loadMore

const feed = document.getElementById('feed');            // list container
const sentinel = document.getElementById('sentinel');    // bottom marker
let page = 0;                                            // current page
let loading = false;                                     // guard against double load
const MAX_PAGES = 5;                                     // stop after 5 pages

function fakeFetch(p) {                                  // simulate API call
  return new Promise((resolve) => {
    setTimeout(() => resolve(Array.from({ length: 10 }, (_, i) => `Item ${p * 10 + i + 1}`)), 300);
  });
}

async function loadMore() {
  if (loading) return;                                   // already loading -> skip
  loading = true;                                        // lock
  const items = await fakeFetch(page);                   // get data
  const frag = document.createDocumentFragment();        // batch DOM writes
  items.forEach((text) => {                              // build each node
    const div = document.createElement('div');           // create row
    div.textContent = text;                              // set text
    frag.appendChild(div);                               // add to fragment
  });
  feed.appendChild(frag);                                // single DOM insertion
  page++;                                                // next page
  loading = false;                                       // unlock
  if (page >= MAX_PAGES) observer.disconnect();          // no more data
}

const observer = new IntersectionObserver((entries) => { // watch sentinel
  if (entries[0].isIntersecting) loadMore();             // visible -> load
}, { rootMargin: '200px' });                             // preload slightly early
observer.observe(sentinel);                              // start

// ============================================
// TEST CASES
// ============================================

// Test 1: open page            -> Expected: first 10 items ("Item 1".."Item 10")
// Test 2: scroll to bottom     -> Expected: feed.children.length becomes 20
// Test 3: after 5 pages        -> Expected: feed.children.length === 50, no more loading
```

The sentinel only intersects at the bottom, so there is no scroll polling. The `loading` flag stops duplicate calls and a fragment gives one reflow per page. After the last page we disconnect.
हिंदी: `loading` flag double-load रोकता है, और fragment से DOM एक ही बार में update होता है।

## [Q227. Virtual Scroll DOM](../../js-practice/08-dom-questions/227-virtual-scroll-dom.md)

**Q.**

Render a list of 100,000 rows in a 300px-high scroll container, but keep only the visible rows (plus a small buffer) in the DOM.

**A.**

```html
<div id="viewport" style="height:300px;overflow:auto;position:relative">
  <div id="spacer"></div>
  <div id="rows" style="position:absolute;top:0;left:0;right:0"></div>
</div>
```

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Set total height = count * rowHeight on spacer
// Step 2: On scroll compute start index and end index
// Step 3: Render only that slice, shift container by translateY

const TOTAL = 100000;                                    // total rows
const ROW_H = 30;                                        // fixed row height in px
const BUFFER = 5;                                        // extra rows above/below
const viewport = document.getElementById('viewport');    // scroll container
const spacer = document.getElementById('spacer');        // gives scroll height
const rows = document.getElementById('rows');            // holds visible rows

spacer.style.height = TOTAL * ROW_H + 'px';              // full virtual height

function render() {
  const scrollTop = viewport.scrollTop;                  // current scroll position
  const visible = Math.ceil(viewport.clientHeight / ROW_H); // rows that fit
  const start = Math.max(0, Math.floor(scrollTop / ROW_H) - BUFFER); // first row
  const end = Math.min(TOTAL, start + visible + BUFFER * 2);         // last row + 1
  const frag = document.createDocumentFragment();        // batch inserts
  for (let i = start; i < end; i++) {                    // only visible slice
    const div = document.createElement('div');           // row element
    div.style.height = ROW_H + 'px';                     // fixed height
    div.textContent = 'Row ' + (i + 1);                  // content
    frag.appendChild(div);                               // add to fragment
  }
  rows.replaceChildren(frag);                            // swap old rows with new
  rows.style.transform = `translateY(${start * ROW_H}px)`; // position slice
}

let ticking = false;                                     // rAF throttle flag
viewport.addEventListener('scroll', () => {              // on scroll
  if (ticking) return;                                   // already scheduled
  ticking = true;                                        // lock
  requestAnimationFrame(() => { render(); ticking = false; }); // render once per frame
});
render();                                                // initial draw

// ============================================
// TEST CASES
// ============================================

// Test 1: rows.children.length         -> Expected: about 20 (10 visible + 10 buffer), not 100000
// Test 2: viewport.scrollTop = 3000; (wait a frame) rows.firstChild.textContent
//         -> Expected: "Row 96" (3000/30 = 100, minus buffer 5 = index 95)
// Test 3: spacer.offsetHeight          -> Expected: 3000000
```

The spacer keeps the scrollbar accurate while DOM stays at ~20 nodes. Index math from `scrollTop` picks the slice and `translateY` places it. `requestAnimationFrame` limits rendering to once per frame.
हिंदी: Spacer से scrollbar सही रहता है, और सिर्फ़ ~20 nodes होने से page fast रहता है।

## [Q228. Lazy Load Images](../../js-practice/08-dom-questions/228-lazy-load-images.md)

**Q.**

Lazy load images: keep the real URL in `data-src` and set `src` only when the image is about to enter the viewport.

**A.**

```html
<img class="lazy" data-src="https://picsum.photos/400/300?1" width="400" height="300" alt="one">
<img class="lazy" data-src="https://picsum.photos/400/300?2" width="400" height="300" alt="two">
```

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Select all images with class lazy
// Step 2: Observer swaps data-src -> src when near viewport
// Step 3: Fallback to loading all when IntersectionObserver is missing

const images = document.querySelectorAll('img.lazy');    // all lazy images

function loadImage(img) {
  img.src = img.dataset.src;                             // start real download
  img.removeAttribute('data-src');                       // cleanup
  img.classList.remove('lazy');                          // mark as loaded
}

if ('IntersectionObserver' in window) {                  // modern browsers
  const observer = new IntersectionObserver((entries, obs) => {
    entries.forEach((entry) => {                         // each changed image
      if (!entry.isIntersecting) return;                 // skip if not near view
      loadImage(entry.target);                           // load it
      obs.unobserve(entry.target);                       // stop watching
    });
  }, { rootMargin: '200px 0px' });                       // start 200px before visible
  images.forEach((img) => observer.observe(img));        // observe all
} else {
  images.forEach(loadImage);                             // fallback: load everything
}

// ============================================
// TEST CASES
// ============================================

// Test 1: on page load, images below fold -> img.getAttribute('src') // Expected: null
// Test 2: scroll near an image -> img.src // Expected: its data-src URL
// Test 3: Network tab -> Expected: request for an image starts only after scroll
// Test 4: document.querySelectorAll('img.lazy').length // Expected: decreases as images load
```

Without a `src` the browser makes no request. The observer sets it just before the image becomes visible, saving bandwidth. `width/height` attributes avoid layout shift.
हिंदी: `src` न हो तो browser download नहीं करता; observer सही समय पर `src` सेट कर देता है।

## [Q229. Smooth Scroll](../../js-practice/08-dom-questions/229-smooth-scroll.md)

**Q.**

Make anchor links (`<a href="#section">`) scroll smoothly to their target. Also add a "Back to top" button that scrolls up smoothly. Respect users who prefer reduced motion.

**A.**

```html
<nav>
  <a href="#about">About</a>
  <a href="#contact">Contact</a>
</nav>
<section id="about" style="height:800px">About</section>
<section id="contact" style="height:800px">Contact</section>
<button id="topBtn">Back to top</button>
```

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Check user motion preference
// Step 2: Intercept clicks on in-page anchors
// Step 3: scrollIntoView smoothly; wire the top button

const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches; // motion pref
const behavior = reduce ? 'auto' : 'smooth';             // pick behavior

document.querySelectorAll('a[href^="#"]').forEach((link) => { // all in-page links
  link.addEventListener('click', (e) => {                // on click
    const id = link.getAttribute('href').slice(1);       // "about"
    const target = document.getElementById(id);          // target section
    if (!target) return;                                 // no match -> default behavior
    e.preventDefault();                                  // stop instant jump
    target.scrollIntoView({ behavior, block: 'start' }); // animate scroll
    history.pushState(null, '', '#' + id);               // keep URL in sync
  });
});

document.getElementById('topBtn').addEventListener('click', () => { // top button
  window.scrollTo({ top: 0, behavior });                 // smooth scroll to top
});

// ============================================
// TEST CASES
// ============================================

// Test 1: click "Contact" link -> Expected: page animates to #contact, URL ends with #contact
// Test 2: click "Back to top"  -> Expected: window.scrollY gradually becomes 0
// Test 3: window.scrollTo({ top: 500, behavior: 'smooth' }) in console
//         -> Expected: animated scroll to 500px
```

The browser handles the animation; we only prevent the default jump and request smooth behavior. `matchMedia` honours accessibility settings. `pushState` keeps the URL shareable.
हिंदी: Default jump रोककर smooth scroll माँगते हैं, और reduced-motion वालों के लिए instant रखते हैं।

## [Q230. Copy to Clipboard](../../js-practice/08-dom-questions/230-copy-to-clipboard.md)

**Q.**

Implement a `copyToClipboard(text)` function that returns a Promise resolving to `true` on success. Use the modern Clipboard API with a fallback for older browsers.

**A.**

```html
<input id="src" value="Hello Clipboard">
<button id="copyBtn">Copy</button>
```

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Try navigator.clipboard (secure context only)
// Step 2: On failure/missing, use hidden textarea fallback
// Step 3: Return true/false

async function copyToClipboard(text) {
  if (navigator.clipboard && window.isSecureContext) {   // modern API available?
    try {
      await navigator.clipboard.writeText(text);         // write text
      return true;                                       // success
    } catch (err) {
      console.warn('Clipboard API failed:', err.name);   // permission denied etc.
    }
  }
  const ta = document.createElement('textarea');         // fallback element
  ta.value = text;                                       // put text inside
  ta.style.position = 'fixed';                           // avoid page scroll jump
  ta.style.opacity = '0';                                // hide it
  document.body.appendChild(ta);                         // must be in DOM
  ta.select();                                           // select the text
  let ok = false;                                        // result flag
  try {
    ok = document.execCommand('copy');                   // legacy copy
  } catch (e) {
    ok = false;                                          // not supported
  }
  document.body.removeChild(ta);                         // cleanup
  return ok;                                             // report result
}

document.getElementById('copyBtn').addEventListener('click', async () => { // user gesture
  const value = document.getElementById('src').value;    // text to copy
  const ok = await copyToClipboard(value);               // copy
  console.log(ok ? 'Copied!' : 'Copy failed');           // feedback
});

// ============================================
// TEST CASES
// ============================================

// Test 1: click Copy, then paste anywhere     -> Expected: "Hello Clipboard"
// Test 2: copyToClipboard('abc') from console -> Expected: may reject/false (needs focus + gesture)
// Test 3: await copyToClipboard('')           -> Expected: true (empty string copied)
// Test 4: await navigator.clipboard.readText() after click -> Expected: "Hello Clipboard" (permission prompt)
```

The Clipboard API is async and permission-gated, so we wrap it in try/catch. If unavailable, a temporary selected textarea lets `execCommand('copy')` work. Returning a boolean lets the UI show feedback.
हिंदी: पहले modern API try करते हैं, fail हो तो textarea fallback; result true/false में मिलता है।

## [Q231. Dark Mode Toggle](../../js-practice/08-dom-questions/231-dark-mode-toggle.md)

**Q.**

Build a dark mode toggle that: uses the system preference by default, remembers the user's choice in `localStorage`, and applies the theme via a `data-theme` attribute on `<html>`.

**A.**

```html
<button id="themeBtn">Toggle theme</button>
<style>
  :root { --bg: #fff; --fg: #111; }
  :root[data-theme="dark"] { --bg: #111; --fg: #eee; }
  body { background: var(--bg); color: var(--fg); }
</style>
```

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Decide initial theme (saved > system)
// Step 2: applyTheme sets attribute + saves
// Step 3: Button toggles; listen to system changes if user has no saved choice

const KEY = 'theme';                                     // storage key
const root = document.documentElement;                   // <html> element
const media = window.matchMedia('(prefers-color-scheme: dark)'); // system pref

function getSaved() {
  try { return localStorage.getItem(KEY); }              // read saved value
  catch (e) { return null; }                             // storage blocked
}

function applyTheme(theme, save = true) {
  root.setAttribute('data-theme', theme);                // trigger CSS variables
  if (save) {
    try { localStorage.setItem(KEY, theme); }            // remember choice
    catch (e) { /* ignore */ }                           // storage blocked
  }
}

applyTheme(getSaved() || (media.matches ? 'dark' : 'light'), false); // initial theme

document.getElementById('themeBtn').addEventListener('click', () => { // toggle
  const next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark'; // flip
  applyTheme(next);                                      // apply + save
});

media.addEventListener('change', (e) => {                // OS theme changed
  if (!getSaved()) applyTheme(e.matches ? 'dark' : 'light', false); // follow only if no saved choice
});

// ============================================
// TEST CASES
// ============================================

// Test 1: first visit, OS dark -> root.dataset.theme // Expected: "dark"
// Test 2: click button         -> root.dataset.theme // Expected: "light", localStorage.theme === "light"
// Test 3: reload page          -> Expected: still "light" (saved choice wins)
// Test 4: localStorage.removeItem('theme'); reload -> Expected: follows OS setting
```

CSS variables re-evaluate when the attribute changes, so one attribute switches the whole page. Saved value overrides system preference. try/catch protects against blocked storage.
हिंदी: एक attribute बदलने से पूरा theme बदल जाता है, और saved choice system preference से ऊपर रहती है।

## [Q232. Debounce Input Search](../../js-practice/08-dom-questions/232-debounce-input-search.md)

**Q.**

Attach a search input so that the search function runs only 400ms after the user stops typing. Ignore empty/unchanged queries.

**A.**

```html
<input id="search" placeholder="Search...">
<ul id="results"></ul>
```

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Write a debounce helper
// Step 2: Write the search function
// Step 3: Attach debounced handler to input event

function debounce(fn, delay) {
  let timer;                                             // holds pending timeout id
  return function (...args) {                            // wrapper returned
    clearTimeout(timer);                                 // cancel previous call
    timer = setTimeout(() => fn.apply(this, args), delay); // schedule new call
  };
}

const input = document.getElementById('search');         // input element
const results = document.getElementById('results');      // output list
let last = '';                                           // last searched query

function search(query) {
  const q = query.trim();                                // remove spaces
  if (!q || q === last) return;                          // skip empty/duplicate
  last = q;                                              // remember
  results.innerHTML = '';                                // clear old results
  const li = document.createElement('li');               // fake result row
  li.textContent = 'Results for: ' + q;                  // textContent avoids XSS
  results.appendChild(li);                               // show
  console.log('search ->', q);                           // log call
}

const debounced = debounce((e) => search(e.target.value), 400); // debounced handler
input.addEventListener('input', debounced);              // on every keystroke

// ============================================
// TEST CASES
// ============================================

// Test 1: type "react" quickly      -> Expected: ONE log "search -> react" after ~400ms
// Test 2: type "re", wait, type "act" -> Expected: two logs: "re" then "react"
// Test 3: type "a", delete it       -> Expected: no log (empty query ignored)
// Test 4: type the same text again  -> Expected: no log (same as last)
```

`clearTimeout` kills the previous scheduled call, so only the last keystroke's timer survives. The closure keeps `timer` between calls. Guarding empty/duplicate queries saves API calls.
हिंदी: Closure में timer बचा रहता है, और पुराना timer clear होने से सिर्फ़ आख़िरी call चलती है।

## [Q233. Autocomplete Input](../../js-practice/08-dom-questions/233-autocomplete-input.md)

**Q.**

Build an autocomplete: show matching suggestions below an input, support Arrow Up/Down + Enter keyboard selection, click selection, and Escape to close.

**A.**

```html
<div style="position:relative;width:240px">
  <input id="ac" autocomplete="off" placeholder="Fruit...">
  <ul id="sug" style="position:absolute;margin:0;padding:0;list-style:none"></ul>
</div>
```

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Data + state
// Step 2: render() builds the list and marks active item
// Step 3: Handle input, keydown, click

const DATA = ['Apple', 'Apricot', 'Banana', 'Blueberry', 'Cherry', 'Grape']; // sample data
const input = document.getElementById('ac');             // text input
const list = document.getElementById('sug');             // suggestion list
let matches = [];                                        // current matches
let active = -1;                                         // highlighted index

function render() {
  list.replaceChildren();                                // clear list
  matches.forEach((text, i) => {                         // build each suggestion
    const li = document.createElement('li');             // item
    li.textContent = text;                               // safe text
    li.dataset.index = i;                                // store index
    li.style.background = i === active ? '#cde' : '';    // highlight active
    list.appendChild(li);                                // add
  });
}

function choose(i) {
  if (i < 0 || i >= matches.length) return;              // invalid index
  input.value = matches[i];                              // fill input
  matches = []; active = -1; render();                   // close list
  console.log('chosen:', input.value);                   // log
}

input.addEventListener('input', () => {                  // typing
  const q = input.value.trim().toLowerCase();            // normalized query
  matches = q ? DATA.filter((d) => d.toLowerCase().startsWith(q)) : []; // filter
  active = -1;                                           // reset highlight
  render();                                              // update UI
});

input.addEventListener('keydown', (e) => {               // keyboard control
  if (e.key === 'ArrowDown') { active = (active + 1) % matches.length; e.preventDefault(); } // next
  else if (e.key === 'ArrowUp') { active = (active - 1 + matches.length) % matches.length; e.preventDefault(); } // prev
  else if (e.key === 'Enter') { choose(active); }        // select
  else if (e.key === 'Escape') { matches = []; active = -1; } // close
  render();                                              // redraw
});

list.addEventListener('click', (e) => {                  // delegated click
  const li = e.target.closest('li');                     // clicked item
  if (li) choose(Number(li.dataset.index));              // select it
});

// ============================================
// TEST CASES
// ============================================

// Test 1: type "ap"          -> Expected: list shows Apple, Apricot
// Test 2: ArrowDown, Enter   -> Expected: input.value === "Apple"; log "chosen: Apple"
// Test 3: type "zzz"         -> Expected: empty list
// Test 4: type "b", Escape   -> Expected: list closes
```

A single `matches` array and `active` index are the state; `render()` always redraws from state. Modulo math wraps navigation. Delegated click handles dynamic items.
हिंदी: State (`matches`, `active`) से UI बनता है, और modulo से up/down wrap हो जाता है।

## [Q234. Form Validation](../../js-practice/08-dom-questions/234-form-validation.md)

**Q.**

Validate a signup form (name, email, password min 8 chars) on submit. Show an error under each invalid field and block submission until all are valid.

**A.**

```html
<form id="signup" novalidate>
  <input name="name" placeholder="Name"><small data-error="name"></small><br>
  <input name="email" placeholder="Email"><small data-error="email"></small><br>
  <input name="password" type="password" placeholder="Password"><small data-error="password"></small><br>
  <button type="submit">Sign up</button>
</form>
```

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Define rules per field (return error string or '')
// Step 2: validateField shows/clears message
// Step 3: On submit validate all, stop if invalid

const form = document.getElementById('signup');          // form element

const rules = {
  name: (v) => (v.trim().length >= 2 ? '' : 'Name must be at least 2 characters'), // name rule
  email: (v) => (/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v) ? '' : 'Enter a valid email'), // email regex
  password: (v) => (v.length >= 8 ? '' : 'Password must be 8+ characters'), // password rule
};

function validateField(name) {
  const input = form.elements[name];                     // field element
  const msg = rules[name](input.value);                  // run rule
  form.querySelector(`[data-error="${name}"]`).textContent = msg; // show or clear message
  input.setAttribute('aria-invalid', msg ? 'true' : 'false');     // accessibility
  return !msg;                                           // true if valid
}

form.addEventListener('submit', (e) => {                 // on submit
  const results = Object.keys(rules).map(validateField); // validate ALL fields (no short-circuit)
  const valid = results.every(Boolean);                  // all must pass
  if (!valid) {
    e.preventDefault();                                  // block submission
    return;                                              // stop
  }
  e.preventDefault();                                    // demo: avoid real navigation
  console.log('Submitted', Object.fromEntries(new FormData(form))); // collect data
});

form.addEventListener('blur', (e) => {                   // live feedback on leaving field
  if (rules[e.target.name]) validateField(e.target.name);
}, true);                                                // capture: blur does not bubble

// ============================================
// TEST CASES
// ============================================

// Test 1: submit empty form -> Expected: 3 error messages shown, no "Submitted" log
// Test 2: name "Al", email "a@b.co", password "12345678" -> Expected: log Submitted {name:"Al",email:"a@b.co",password:"12345678"}
// Test 3: email "abc" -> Expected: "Enter a valid email"
// Test 4: rules.password('1234567') // Expected: "Password must be 8+ characters"
```

Each rule is a small pure function, so validation is easy to test and extend. `map` runs all validators so every error shows at once. `preventDefault` blocks submission when invalid.
हिंदी: हर rule छोटा function है, `map` से सारे errors एक साथ दिखते हैं, और invalid पर submit रुक जाता है।

## [Q235. File Drag + Drop Upload](../../js-practice/08-dom-questions/235-file-drag-drop-upload.md)

**Q.**

Create a drop zone where users can drag image files (or click to browse). Validate type (images only) and size (max 2MB), show previews, and upload via `FormData`.

**A.**

```html
<div id="drop" style="border:2px dashed gray;padding:24px">Drop images here or click</div>
<input id="file" type="file" accept="image/*" multiple hidden>
<div id="previews"></div>
```

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Prevent default drag behaviors (else browser opens file)
// Step 2: handleFiles validates + previews + uploads
// Step 3: Support click-to-browse via hidden input

const drop = document.getElementById('drop');            // drop area
const fileInput = document.getElementById('file');       // hidden input
const previews = document.getElementById('previews');    // preview container
const MAX = 2 * 1024 * 1024;                             // 2MB limit

['dragenter', 'dragover', 'dragleave', 'drop'].forEach((evt) => { // all drag events
  drop.addEventListener(evt, (e) => e.preventDefault()); // stop browser default
});
drop.addEventListener('dragover', () => drop.classList.add('over'));    // highlight
drop.addEventListener('dragleave', () => drop.classList.remove('over')); // unhighlight

drop.addEventListener('drop', (e) => {                   // files dropped
  drop.classList.remove('over');                         // reset style
  handleFiles(e.dataTransfer.files);                     // process
});
drop.addEventListener('click', () => fileInput.click()); // click -> file dialog
fileInput.addEventListener('change', () => handleFiles(fileInput.files)); // browse result

function handleFiles(fileList) {
  const valid = [];                                      // accepted files
  for (const file of fileList) {                         // FileList is iterable
    if (!file.type.startsWith('image/')) { console.warn('Not image:', file.name); continue; } // type check
    if (file.size > MAX) { console.warn('Too big:', file.name); continue; }                  // size check
    valid.push(file);                                    // accept
    const img = document.createElement('img');           // preview element
    img.src = URL.createObjectURL(file);                 // temporary blob URL
    img.width = 80;                                      // small preview
    img.onload = () => URL.revokeObjectURL(img.src);     // free memory
    previews.appendChild(img);                           // show
  }
  if (valid.length) upload(valid);                       // send accepted files
}

async function upload(files) {
  const body = new FormData();                           // multipart body
  files.forEach((f) => body.append('files', f));         // add each file
  const res = await fetch('/upload', { method: 'POST', body }); // do NOT set Content-Type manually
  console.log('upload status', res.status);              // result
}

// ============================================
// TEST CASES
// ============================================

// Test 1: drop a 500KB .png      -> Expected: preview appears, POST /upload sent
// Test 2: drop a .pdf            -> Expected: warn "Not image: file.pdf", no upload
// Test 3: drop a 5MB .jpg        -> Expected: warn "Too big: file.jpg"
// Test 4: drop without preventDefault (remove handlers) -> Expected: browser navigates to the file
```

Cancelling default drag events lets the page handle the drop instead of the browser. File metadata (`type`, `size`) is available before upload, so we validate client-side. `FormData` builds a multipart request automatically.
हिंदी: Default रोकने से browser file नहीं खोलता, और `FormData` multipart body खुद बना देता है।

## [Q236. Canvas Drawing](../../js-practice/08-dom-questions/236-canvas-drawing.md)

**Q.**

Build a simple freehand drawing pad on `<canvas>`: draw while the pointer is down, support a clear button, and make lines crisp on high-DPI screens.

**A.**

```html
<canvas id="pad" style="width:400px;height:250px;border:1px solid #333;touch-action:none"></canvas>
<button id="clear">Clear</button>
```

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Size canvas by devicePixelRatio for sharp lines
// Step 2: pointerdown starts path, pointermove draws, pointerup stops
// Step 3: Clear with clearRect

const canvas = document.getElementById('pad');          // canvas element
const ctx = canvas.getContext('2d');                     // 2D drawing context
const dpr = window.devicePixelRatio || 1;                // screen pixel density
canvas.width = 400 * dpr;                                // real pixel width
canvas.height = 250 * dpr;                               // real pixel height
ctx.scale(dpr, dpr);                                     // keep CSS units in drawing
ctx.lineWidth = 3;                                       // brush size
ctx.lineCap = 'round';                                   // smooth line ends
ctx.strokeStyle = '#2a6df4';                             // brush color

let drawing = false;                                     // is pointer down

function pos(e) {
  const r = canvas.getBoundingClientRect();              // canvas position on page
  return { x: e.clientX - r.left, y: e.clientY - r.top }; // coords inside canvas
}

canvas.addEventListener('pointerdown', (e) => {          // start drawing
  drawing = true;                                        // flag on
  canvas.setPointerCapture(e.pointerId);                 // keep events outside canvas too
  const { x, y } = pos(e);                               // current point
  ctx.beginPath();                                       // new path
  ctx.moveTo(x, y);                                      // start point
});

canvas.addEventListener('pointermove', (e) => {          // moving
  if (!drawing) return;                                  // only when pressed
  const { x, y } = pos(e);                               // current point
  ctx.lineTo(x, y);                                      // line to point
  ctx.stroke();                                          // render line
});

['pointerup', 'pointercancel'].forEach((t) => {          // end events
  canvas.addEventListener(t, () => { drawing = false; }); // stop drawing
});

document.getElementById('clear').addEventListener('click', () => { // clear button
  ctx.clearRect(0, 0, canvas.width, canvas.height);      // wipe the whole canvas
});

// ============================================
// TEST CASES
// ============================================

// Test 1: drag mouse on canvas   -> Expected: blue line follows pointer
// Test 2: release and move       -> Expected: nothing drawn
// Test 3: click Clear            -> Expected: canvas blank; ctx.getImageData(0,0,1,1).data // [0,0,0,0]
// Test 4: canvas.toDataURL().startsWith('data:image/png') // Expected: true (export as image)
```

Canvas is immediate-mode: each `stroke()` paints pixels, nothing is stored as objects. Pointer events unify mouse and touch, and scaling by `devicePixelRatio` avoids blurry lines. `touch-action:none` stops scrolling while drawing.
हिंदी: Canvas पर pixels सीधे बनते हैं; pointer events mouse और touch दोनों सँभालते हैं।

## [Q237. localStorage Wrapper](../../js-practice/08-dom-questions/237-localstorage-wrapper.md)

**Q.**

Write a `storage` wrapper around `localStorage` that: stores/reads JSON safely, supports default values, optional expiry (TTL), a namespace prefix, and never throws.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: Factory with namespace prefix
// Step 2: set stores { value, expires } as JSON
// Step 3: get parses, checks expiry, returns fallback on any problem

function createStorage(namespace = 'app') {
  const k = (key) => `${namespace}:${key}`;              // build prefixed key

  return {
    set(key, value, ttlMs) {
      try {
        const item = {
          value,                                         // actual data
          expires: ttlMs ? Date.now() + ttlMs : null,    // expiry timestamp or null
        };
        localStorage.setItem(k(key), JSON.stringify(item)); // save as string
        return true;                                     // success
      } catch (e) {
        return false;                                    // quota full / blocked
      }
    },
    get(key, fallback = null) {
      try {
        const raw = localStorage.getItem(k(key));        // read string
        if (raw === null) return fallback;               // missing key
        const item = JSON.parse(raw);                    // parse JSON
        if (item.expires && Date.now() > item.expires) { // expired?
          localStorage.removeItem(k(key));               // delete it
          return fallback;                               // return default
        }
        return item.value;                               // valid value
      } catch (e) {
        return fallback;                                 // corrupted JSON / blocked
      }
    },
    remove(key) {
      try { localStorage.removeItem(k(key)); } catch (e) { /* ignore */ } // safe delete
    },
    clear() {
      try {
        Object.keys(localStorage)                        // all keys
          .filter((x) => x.startsWith(namespace + ':'))  // only our namespace
          .forEach((x) => localStorage.removeItem(x));   // remove each
      } catch (e) { /* ignore */ }
    },
  };
}

// ============================================
// TEST CASES
// ============================================

const storage = createStorage('demo');                   // namespaced storage
storage.set('user', { name: 'Aditya', age: 25 });        // store object
console.log(storage.get('user'));                        // Expected: { name: 'Aditya', age: 25 }
console.log(storage.get('missing', 'default'));          // Expected: 'default'
storage.set('token', 'abc', 100);                        // 100ms TTL
setTimeout(() => console.log(storage.get('token')), 200); // Expected: null (expired)
localStorage.setItem('demo:bad', '{oops');               // corrupt JSON manually
console.log(storage.get('bad', 'safe'));                 // Expected: 'safe' (no throw)
storage.clear();                                         // remove only demo:* keys
```

Wrapping each value in `{ value, expires }` allows TTL without extra keys. try/catch handles `QuotaExceededError`, disabled storage and bad JSON. A namespace prevents clashes with other keys.
हिंदी: `{ value, expires }` में रखने से TTL मिलता है, और try/catch से कभी crash नहीं होता।

## [Q238. IndexedDB Wrapper](../../js-practice/08-dom-questions/238-indexeddb-wrapper.md)

**Q.**

Wrap the callback-based IndexedDB API into a small Promise-based class with `set(key, value)`, `get(key)`, `delete(key)`, `getAll()`.

**A.**

```javascript
// ============================================
// SOLUTION
// ============================================

// Step 1: open() creates DB + object store in onupgradeneeded
// Step 2: tx() helper runs an operation in a transaction
// Step 3: Public methods return Promises

class IDB {
  constructor(dbName = 'myDB', storeName = 'kv') {
    this.dbName = dbName;                                // database name
    this.storeName = storeName;                          // object store name
    this.dbPromise = this.open();                        // open once, reuse
  }

  open() {
    return new Promise((resolve, reject) => {
      const req = indexedDB.open(this.dbName, 1);        // open version 1
      req.onupgradeneeded = () => {                      // first time / version bump
        req.result.createObjectStore(this.storeName);    // create store (out-of-line keys)
      };
      req.onsuccess = () => resolve(req.result);         // db ready
      req.onerror = () => reject(req.error);             // failed
    });
  }

  async tx(mode, fn) {
    const db = await this.dbPromise;                     // wait for db
    return new Promise((resolve, reject) => {
      const t = db.transaction(this.storeName, mode);    // start transaction
      const store = t.objectStore(this.storeName);       // get store
      const req = fn(store);                             // run operation -> IDBRequest
      t.oncomplete = () => resolve(req.result);          // resolve after commit
      t.onerror = () => reject(t.error);                 // transaction error
      t.onabort = () => reject(t.error);                 // aborted
    });
  }

  set(key, value) { return this.tx('readwrite', (s) => s.put(value, key)); } // insert/update
  get(key) { return this.tx('readonly', (s) => s.get(key)); }                // read one
  delete(key) { return this.tx('readwrite', (s) => s.delete(key)); }         // remove one
  getAll() { return this.tx('readonly', (s) => s.getAll()); }                // read all values
}

// ============================================
// TEST CASES
// ============================================

(async () => {
  const db = new IDB('testDB', 'items');                 // create wrapper
  await db.set('a', { n: 1 });                           // store object
  await db.set('b', [1, 2, 3]);                          // store array
  console.log(await db.get('a'));                        // Expected: { n: 1 }
  console.log(await db.getAll());                        // Expected: [ { n: 1 }, [1, 2, 3] ]
  await db.delete('a');                                  // remove key a
  console.log(await db.get('a'));                        // Expected: undefined
})();
// Verify in DevTools: Application tab -> IndexedDB -> testDB -> items
```

Each operation runs inside a transaction, and we resolve on `oncomplete` so data is really committed. Caching `dbPromise` avoids reopening the database. IndexedDB stores structured-cloneable objects, files and blobs, unlike localStorage.
हिंदी: Transaction complete होने पर resolve करते हैं, इसलिए data पक्का save होता है।

## [Q239. Service Worker Basics](../../js-practice/08-dom-questions/239-service-worker-basics.md)

**Q.**

Register a service worker that pre-caches the app shell on install, cleans old caches on activate, and serves cached files first (falling back to network) on fetch.

**A.**

```javascript
// ============================================
// SOLUTION — file 1: main.js (runs in the page)
// ============================================

// Step 1: Check support and register on load
if ('serviceWorker' in navigator) {                      // feature detection
  window.addEventListener('load', async () => {          // wait for page load
    try {
      const reg = await navigator.serviceWorker.register('/sw.js'); // register worker
      console.log('SW registered, scope:', reg.scope);   // scope it controls
    } catch (err) {
      console.error('SW failed:', err);                  // needs HTTPS/localhost
    }
  });
}

// ============================================
// SOLUTION — file 2: sw.js (runs in worker, served from site root)
// ============================================

const CACHE = 'app-shell-v1';                            // bump version to update
const ASSETS = ['/', '/index.html', '/styles.css', '/main.js']; // files to pre-cache

// Step 2: install -> cache the app shell
self.addEventListener('install', (event) => {
  event.waitUntil(                                       // keep worker alive until done
    caches.open(CACHE).then((cache) => cache.addAll(ASSETS)) // download + store
  );
  self.skipWaiting();                                    // activate immediately
});

// Step 3: activate -> delete old caches
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>                         // all cache names
      Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))) // drop old ones
    )
  );
  self.clients.claim();                                  // control open pages now
});

// Step 4: fetch -> cache first, then network
self.addEventListener('fetch', (event) => {
  if (event.request.method !== 'GET') return;            // only cache GET
  event.respondWith(
    caches.match(event.request).then((cached) =>         // look in cache
      cached || fetch(event.request)                     // else go to network
    )
  );
});

// ============================================
// TEST CASES
// ============================================

// Test 1: load page on localhost -> Expected console: SW registered, scope: http://localhost/
// Test 2: DevTools > Application > Service Workers -> Expected: status "activated and running"
// Test 3: DevTools > Network > Offline, reload -> Expected: page still loads from cache
// Test 4: change CACHE to 'app-shell-v2', reload -> Expected: old cache 'app-shell-v1' deleted
// Test 5: Console: caches.keys().then(console.log) -> Expected: [ 'app-shell-v1' ]
```

`install` fills the cache once, `activate` removes stale versions, and `fetch` intercepts every request to serve cache first. `waitUntil` keeps the worker alive until async work finishes. Scope is limited by the script's path, so serve it from root.
हिंदी: install में cache भरते हैं, activate में पुराना हटाते हैं, और fetch में cache से जवाब देते हैं।

## [Q240. Web Worker Basics](../../js-practice/08-dom-questions/240-web-worker-basics.md)

**Q.**

Run a heavy computation (sum of primes up to N) in a Web Worker so the UI doesn't freeze. Send N to the worker and receive the result with `postMessage`.

**A.**

```javascript
// ============================================
// SOLUTION — file 1: worker.js
// ============================================

// Step 1: Listen for messages from main thread
// Step 2: Do heavy work
// Step 3: Post result back

self.onmessage = (e) => {                                // message from main thread
  const n = e.data;                                      // the number sent
  let sum = 0;                                           // running total
  for (let i = 2; i <= n; i++) {                         // check each number
    let isPrime = true;                                  // assume prime
    for (let j = 2; j * j <= i; j++) {                   // trial division
      if (i % j === 0) { isPrime = false; break; }       // found divisor
    }
    if (isPrime) sum += i;                               // add prime
  }
  self.postMessage(sum);                                 // send result back
};

// ============================================
// SOLUTION — file 2: main.js
// ============================================

const worker = new Worker('worker.js');                  // start worker thread

worker.onmessage = (e) => {                              // result received
  console.log('Sum of primes:', e.data);                 // show result
};
worker.onerror = (err) => {                              // worker crashed
  console.error('Worker error:', err.message);           // show error
};

console.log('Sending job...');                           // main thread stays free
worker.postMessage(100000);                              // send N to worker
console.log('UI still responsive');                      // prints immediately

// worker.terminate();                                   // call when no longer needed

// ============================================
// TEST CASES
// ============================================

// Test 1: console order -> Expected: "Sending job..." , "UI still responsive", then "Sum of primes: 454396537"
// Test 2: worker.postMessage(10)  -> Expected: "Sum of primes: 17" (2+3+5+7)
// Test 3: while worker runs, click buttons / type in input -> Expected: page stays responsive
// Test 4: inside worker.js try document.title -> Expected: ReferenceError (no DOM in workers)
```

The loop runs on a different thread, so the main thread keeps rendering and handling events. Messages are copied with structured clone, so no shared state or race conditions. `terminate()` frees the thread.
हिंदी: भारी loop दूसरे thread पर चलता है, इसलिए main thread/UI अटकता नहीं।
