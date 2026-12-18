# Dom Browser Q&A

## Interview follow-ups

**Q. How do you send messages safely between a page and an iframe?**

**A.** Use postMessage with an exact target origin when available. On receipt, check the sender origin, expected window and payload schema before acting. Keep sensitive actions subject to application authorization. [postMessage reference](https://developer.mozilla.org/en-US/docs/Web/API/Window/postMessage)

**Q. When should you use cookies, localStorage or sessionStorage, and how do tabs synchronize?**

**A.** Cookies can be sent with matching HTTP requests. Use appropriate flags for server-issued sessions. localStorage persists for the origin across sessions, while sessionStorage is scoped by origin and tab. The storage event notifies other eligible documents, not the one that wrote the value. Keep sensitive credentials out of script-readable storage when the design permits. [Storage event](https://developer.mozilla.org/en-US/docs/Web/API/Window/storage_event)

**Q. When is EventSource preferable to WebSocket?**

**A.** EventSource fits one-way server updates over HTTP with automatic reconnect. Design event IDs, replay and deduplication when updates must survive interruptions. WebSocket fits bidirectional messaging. Choose based on direction, authorization and infrastructure requirements. [EventSource reference](https://developer.mozilla.org/en-US/docs/Web/API/EventSource)

**Q. How does a service worker survive restarts and provide offline behavior?**

**A.** Treat its in-memory state as temporary. Store cacheable responses in Cache Storage and durable structured data in IndexedDB. A service worker has no page DOM. Communicate with clients through messages and test first load, offline navigation and deployment of a new cache version.

**Q. When should a script call requestSubmit instead of submit?**

**A.** requestSubmit behaves like activating a submit button: browser validation runs and a successful submission fires the submit event. Direct submit skips constraint validation and the submit event. Server validation still determines whether the request is accepted.

**Q. How do you safely edit a query parameter without reloading?**

**A.** Parse the current URL with URL, set the value through URLSearchParams, and use history.replaceState for changes such as filter refinements that should not add a Back entry. Use pushState when Back should restore the previous state. Avoid concatenating raw values into a query string.

## Important scenario Q&A

**Q. An observer stops working after client-side navigation. What do you inspect?**

**A.** Check whether the original elements were removed and whether observers were disconnected and attached to replacements. Test repeated route changes for duplicate callbacks.

**Q. An SSE handler gets events in a terminal but nothing reaches the chart. What do you check?**

**A.** Inspect response type, framing, proxy buffering and browser event handling in that order. Compare the same event ID at the server and client.

## [136. DOM — Complete Guide](../05-dom-browser/136-dom-complete-guide.md)

**Q1. What is the DOM?**

**A.** The DOM is a tree of objects (nodes) that the browser creates from an HTML document. JavaScript uses the `document` object to access and change this tree. The DOM is not JavaScript itself; it is a browser API that JavaScript calls.

**Q2. What is the difference between a node and an element?**

**A.** A node is any item in the tree: element, text, comment, or document. An element is one specific type of node that represents a tag such as `<div>`. Every element is a node, but not every node is an element. `nodeType` 1 means element.

**Q3. Why does the DOM need a render tree?**

**A.** The DOM has content and structure but not visual information. The browser combines the DOM with CSS to make the render tree, which contains only visible nodes with their styles. Layout then calculates geometry, and paint draws pixels.

**Q4. What causes reflow and repaint?**

**A.** Reading or changing layout-related properties (width, height, offsetTop, position) can cause reflow, which recalculates geometry. Changing colors or visibility can cause repaint. Reflow is more expensive, so batch DOM writes and avoid reading layout values in the middle of writes.

**Q5. How is the DOM different from the Virtual DOM in React?**

**A.** The real DOM is the browser's live tree. React keeps a lightweight JavaScript copy (Virtual DOM), compares the old and new copies, and applies only the minimal changes to the real DOM. The browser DOM API is still used underneath.

**Q. Tricky interview question**

Run this in the browser console on a page containing:
`<ul id="menu">` newline, two spaces, `<li>A</li>`, newline, two spaces, `<li>B</li>`, newline, `</ul>`

```javascript
const menu = document.getElementById("menu");  // get the list

console.log(menu.childNodes.length);           // ?
console.log(menu.children.length);             // ?
console.log(menu.nodeName, menu.nodeType);     // ?
console.log(document.documentElement.parentNode.nodeName); // ?
console.log(document.documentElement.parentElement);       // ?
```

**A.** The correct output is:
```
5
2
UL 1
#document
null
```
`childNodes` has 5 nodes: text (newline and spaces), `<li>A</li>`, text, `<li>B</li>`, and a final text node before `</ul>`. Whitespace between tags is a real text node in the DOM. `children` returns only element nodes, so it is 2. The `<html>` element's parent is the `document` node, so `parentNode` is `#document`. But `parentElement` returns only an Element, so for `<html>` it is `null`. This is a classic trap: `parentNode` and `parentElement` are different for the root.

## [137. DOM Selectors (getElementById, querySelector etc)](../05-dom-browser/137-dom-selectors-getelementbyid-queryselector-etc.md)

**Q1. What is the difference between `querySelector` and `querySelectorAll`?**

**A.** `querySelector` returns the first matching element or `null`. `querySelectorAll` returns a static NodeList of all matches, or an empty NodeList if none match. Both accept any CSS selector.

**Q2. What is the difference between a live HTMLCollection and a static NodeList?**

**A.** A live collection (from `getElementsByClassName`, `getElementsByTagName`, `children`) updates automatically when the DOM changes. A static NodeList (from `querySelectorAll`) is a fixed snapshot taken at the moment of the call.

**Q3. Which selector is the fastest?**

**A.** `getElementById` is usually the fastest because the browser keeps an index of ids. Class and tag lookups are also quick. Complex CSS selectors take more time, but the difference is small for normal pages. Choose clarity first, and use `getElementById` when you need one known id.

**Q4. What does `closest()` do?**

**A.** `element.closest(selector)` starts at the element itself and walks up through its ancestors, returning the first one that matches the selector, or `null`. It is the standard way to find the card or row that contains a clicked button.

**Q5. Can you scope a query to part of the page?**

**A.** Yes. Call `querySelector` or `querySelectorAll` on an element instead of `document`. For example, `menu.querySelector(".buy")` searches only inside `menu`, which is faster and avoids matching elements elsewhere on the page.

**Q. Tricky interview question**

The page has three elements `<div class="item">` in a row. Run this in the console.

```javascript
const items = document.getElementsByClassName("item"); // live HTMLCollection, length 3

for (let i = 0; i < items.length; i++) {  // i increases, length keeps changing
  items[i].remove();                      // remove the element at index i
}

console.log(items.length);                // ?
console.log(document.querySelectorAll(".item").length); // ?
```

**A.** The output is `1` and then `1`. Here is why. At `i = 0`, the first item is removed, so the live list now has 2 items and the old second item moves to index 0. At `i = 1`, the code removes the old third item (which is now at index 1), so the list has 1 item left. At `i = 2`, the condition `2 < 1` is false and the loop stops. One item remains, which is the old second item. A live HTMLCollection is re-evaluated on each access, so the loop index and the list length get out of sync. A static NodeList from `querySelectorAll` would have removed all three.

## [138. DOM Manipulation (createElement, appendChild, innerHTML)](../05-dom-browser/138-dom-manipulation-createelement-appendchild-innerhtml.md)

**Q1. What is the difference between `appendChild` and `append`?**

**A.** `appendChild` takes exactly one node and returns it. `append` takes several nodes or strings, and it returns nothing. Strings become text nodes automatically with `append`.

**Q2. What is `innerHTML` and why is it risky?**

**A.** `innerHTML` sets or reads the markup inside an element. When you set it, the browser parses the string as HTML and can run scripts or event handler attributes. If the string contains untrusted user input, this causes XSS (cross-site scripting). Use `textContent` for text.

**Q3. What is a DocumentFragment?**

**A.** A lightweight, off-screen container node. You add children to it, then insert it into the page once. Its children move into the target, and the fragment is left empty. It reduces repeated reflows.

**Q4. What is the difference between `remove()` and `removeChild()`?**

**A.** `node.remove()` removes the node from its parent directly. `parent.removeChild(node)` needs the parent reference and is older. Both delete the node from the tree but keep the node object in memory if you still hold a reference.

**Q5. What does `cloneNode(true)` do?**

**A.** It creates a copy of a node. With `true` it also copies all descendants and attributes. With `false` only the node itself is copied. The copy does not keep event listeners added with `addEventListener`.

**Q. Tricky interview question**

Run this in the console on an empty page (`<ul id="list"></ul>`).

```javascript
const list = document.getElementById("list");     // empty ul

const li = document.createElement("li");          // create one li
li.textContent = "A";                             // give it text

list.appendChild(li);                             // insert it
list.appendChild(li);                             // insert the SAME node again
console.log(list.children.length);                // ?

const frag = document.createDocumentFragment();   // make a fragment
frag.append("X", "Y");                            // add two text nodes
list.appendChild(frag);                           // insert the fragment
console.log(list.textContent);                    // ?
console.log(frag.childNodes.length);              // ?
```

**A.** The first output is `1`, because `appendChild` moves a node that is already in the tree, so the second call does not add a second `li`. The second output is `AXY`, because `list` contains the `li` with text "A", then two text nodes "X" and "Y" from the fragment, and `textContent` joins them. The third output is `0`, because inserting a DocumentFragment moves its children into the target and leaves the fragment empty. Many developers expect the fragment to keep its children, but it does not.

## [139. innerHTML vs textContent vs innerText](../05-dom-browser/139-innerhtml-vs-textcontent-vs-innertext.md)

**Q1. What is the difference between `innerHTML` and `textContent`?**

**A.** `innerHTML` reads or writes markup and parses HTML when it is set. `textContent` reads or writes raw text, and it never parses HTML. For user data, `textContent` is the safe choice.

**Q2. What is the difference between `innerText` and `textContent`?**

**A.** `innerText` returns the rendered text. It skips `display: none` content, respects `text-transform`, and uses line breaks for block elements. `textContent` returns all text in the DOM, including hidden text, and ignores CSS.

**Q3. Does `innerText` cause a performance cost?**

**A.** Yes. Reading `innerText` needs style and layout information, so the browser may recalculate layout before returning. `textContent` does not need layout and is faster.

**Q4. Is `innerHTML` always unsafe?**

**A.** Not always, but it is unsafe with untrusted input. It is fine for markup your own code controls. For user input, use `textContent`, create elements with `createElement`, or sanitize with a library like DOMPurify.

**Q5. What does `element.innerHTML = ""` do to event listeners?**

**A.** It removes all child nodes, which means listeners attached to those children are gone with them. Listeners on the element itself stay. Event delegation on the parent avoids this problem.

**Q. Tricky interview question**

Run this on a page that has `<div id="d">Hi<span style="display:none">X</span></div>` and nothing else.

```javascript
const d = document.getElementById("d");    // the div

console.log(d.textContent);                // ?
console.log(d.innerText);                  // ?
console.log(d.innerHTML);                  // ?

d.innerHTML = "&lt;b&gt;bold&lt;/b&gt;";   // assign escaped text as markup
console.log(d.textContent);                // ?
console.log(d.innerHTML);                  // ?
```

**A.** The outputs are, in order:
```
HiX                                  <- textContent: all text, hidden included
Hi                                   <- innerText: only the visible text
Hi<span style="display: none;">X</span>   <- innerHTML: serialized markup
<b>bold</b>                          <- textContent after the setter: entities were decoded
&lt;b&gt;bold&lt;/b&gt;                 <- innerHTML getter re-escapes the text
```
Explanation: the `innerHTML` setter parses the string `&lt;b&gt;bold&lt;/b&gt;`. The entities `&lt;` and `&gt;` become plain text characters `<` and `>`, not tags. So the element now holds one text node with the text `<b>bold</b>`, and `textContent` returns exactly that. When the `innerHTML` getter serializes a text node containing `<` and `>`, it escapes them back to `&lt;` and `&gt;`, so the output looks the same as the original string. The browser may print the span's style attribute with slightly different spacing, but the CSS is the same. The main lesson: `textContent` includes hidden text (`HiX`), `innerText` does not (`Hi`), and `innerHTML` returns serialized markup, not the rendered output.

## [140. DOM Traversal (parentNode, children, siblings)](../05-dom-browser/140-dom-traversal-parentnode-children-siblings.md)

**Q1. What is the difference between `parentNode` and `parentElement`?**

**A.** `parentNode` returns any parent node, which can be the `document` node. `parentElement` returns only an element parent and returns `null` when the parent is not an element, as with `<html>`.

**Q2. What is the difference between `children` and `childNodes`?**

**A.** `children` is a live HTMLCollection of element children only. `childNodes` is a live NodeList of all child nodes, including text and comment nodes such as whitespace.

**Q3. How do you get the next element sibling?**

**A.** Use `element.nextElementSibling`. It skips text and comment nodes. `nextSibling` returns any node, including whitespace text nodes, so it is less reliable for element work.

**Q4. Why is traversal often better than `querySelector` for finding related nodes?**

**A.** Traversal starts from a node you already have and moves along the tree relations, so it is fast and does not depend on ids or class names. It is ideal for event handlers, where `event.target` is the starting point.

**Q5. How would you count the depth of a node in the DOM?**

**A.** Start at the node and repeatedly move to `parentNode` while it exists, counting steps. The loop ends at `document`, which has no parent. Using `parentElement` would stop at `<html>` instead.

**Q. Tricky interview question**

The page is `<ul id="list">` on its own lines, with `<li>A</li>`, then `<li>B</li>`, separated by newlines and indentation.

```javascript
const list = document.getElementById("list");     // the ul

console.log(list.childNodes.length);              // ?
console.log(list.children.length);                // ?
console.log(list.firstChild.nodeType);            // ?
console.log(list.firstElementChild.textContent);  // ?
console.log(list.firstElementChild.nextSibling.nodeType); // ?
console.log(list.firstElementChild.nextElementSibling.textContent); // ?
```

**A.** The outputs are `5`, `2`, `3`, `A`, `3`, and `B`. The `ul` has five child nodes: a whitespace text node, `li A`, a whitespace text node, `li B`, and a whitespace text node before `</ul>`. So `childNodes.length` is 5 and `children.length` is 2. `firstChild` is the first whitespace text node, whose `nodeType` is 3. `firstElementChild` skips whitespace and gives `li A`. Its `nextSibling` is the whitespace text node between the two items, so its type is 3 again. `nextElementSibling` skips that whitespace and gives `li B`. The key idea is that `...Element` properties ignore text nodes and the `non-Element` versions do not.

## [141. Events — Complete Guide](../05-dom-browser/141-events-complete-guide.md)

**Q1. What are the three ways to attach an event handler?**

**A.** Inline HTML attributes (`onclick="..."`), DOM properties (`element.onclick = fn`), and `addEventListener`. `addEventListener` is preferred because it can attach many handlers, supports options like `once` and `passive`, and keeps JavaScript out of HTML.

**Q2. What is the difference between `DOMContentLoaded` and `load`?**

**A.** `DOMContentLoaded` fires when the HTML has been parsed and the DOM is ready, without waiting for images or stylesheets. `load` fires later, after all resources such as images and external resources are loaded.

**Q3. What does `preventDefault()` do, and what does it not do?**

**A.** It cancels the default browser action, such as form submission, link navigation, or scrolling with some events. It does not stop the event from traveling to other listeners. Use `stopPropagation()` for that. It only works when the event is `cancelable`.

**Q4. What is a custom event, and why use one?**

**A.** You create it with `new CustomEvent(name, { detail, bubbles, cancelable })` and send it with `dispatchEvent`. It lets parts of the app communicate without direct references, such as a cart module telling a header to update.

**Q5. Why use `navigator.sendBeacon` for analytics?**

**A.** `sendBeacon` queues a small POST request that the browser sends even when the page is closing or navigating away. A normal `fetch` may be cancelled in that moment. It does not wait for a response, so it does not slow down the page.

**Q. Tricky interview question**

Run this in the console on a page with a `<button id="b">`.

```javascript
const btn = document.getElementById("b");   // the button

btn.onclick = () => console.log("prop 1");  // property handler, first assignment
btn.addEventListener("click", () => console.log("listener"));  // second handler
btn.onclick = () => console.log("prop 2");  // property handler, second assignment

btn.click();                                // simulate a click
```

**A.** The output is:
```
prop 2
listener
```
The property `onclick` is one slot in the browser's listener list. It is registered at the moment you first assign it, which is before the `addEventListener` call. Assigning `onclick` again does not add a new listener; it replaces the function stored in that same slot. So the slot keeps its original position (first) and now holds `prop 2`. `prop 1` is gone entirely. The `addEventListener` listener is a separate entry, so it still runs second. This is why mixing `onclick` with `addEventListener` leads to confusing bugs.

## [142. Event Listeners (addEventListener, removeEventListener)](../05-dom-browser/142-event-listeners-addeventlistener-removeeventlistener.md)

**Q1. What arguments does `addEventListener` take?**

**A.** `type` (the event name, such as "click"), `listener` (the function), and an optional third argument: either a boolean for `capture` or an options object with `capture`, `once`, `passive`, and `signal`.

**Q2. Why does adding the same function twice only register it once?**

**A.** The browser identifies a listener by type, function reference, and capture flag. If all three match an existing entry, the new add is ignored. This prevents duplicate handlers when code runs more than once.

**Q3. How do you remove a listener that was added with an anonymous function?**

**A.** You cannot, because you have no reference to the original function. Store the function in a variable, or use the `signal` option with an `AbortController`, which removes the listener without needing a reference.

**Q4. What does `once: true` do?**

**A.** It makes the listener run at most once. After it runs, the browser removes it automatically. It is useful for one-time setup, like the first user interaction that starts audio.

**Q5. What is the benefit of `AbortController` for listeners?**

**A.** One `controller.abort()` call removes all listeners that were added with its `signal`. This makes cleanup simple when a component, modal, or page section is destroyed.

**Q. Tricky interview question**

Run this in the console on a page with `<button id="b">`.

```javascript
const btn = document.getElementById("b");          // the button

btn.addEventListener("click", () => console.log("A")); // anonymous A
btn.removeEventListener("click", () => console.log("A")); // a different function object

const handler = () => console.log("B");            // named handler B
btn.addEventListener("click", handler);            // add B
btn.addEventListener("click", handler);            // add B again

btn.click();                                       // simulate a click
btn.removeEventListener("click", handler);         // remove B once
btn.click();                                       // simulate another click
```

**A.** The output is:
```
A        <- first click: the anonymous listener A
B        <- first click: handler B (added once, not twice)
A        <- second click: A is still attached
```
Explanation: The first `removeEventListener` receives a new arrow function, which is a different object, so no stored entry matches it. The anonymous `A` stays attached and runs on every click. `handler` is added twice, but the browser stores a function only once for the same type and capture flag, so the second `addEventListener` does nothing. There is one stored `B`. The first click runs `A` and then `B`. After `removeEventListener("click", handler)`, `B` is gone, so the second click prints only `A`.

## [143. Event Object (target, currentTarget, type)](../05-dom-browser/143-event-object-target-currenttarget-type.md)

**Q1. What is the difference between `event.target` and `event.currentTarget`?**

**A.** `target` is the element where the event started (the innermost element clicked). `currentTarget` is the element whose listener is currently running. They are the same only when the listener is on the clicked element itself.

**Q2. What does `event.type` contain?**

**A.** The name of the event as a string, such as "click", "input", "keydown", or "submit". It is the same name you passed to `addEventListener`.

**Q3. Why do we use `closest()` inside a delegated handler?**

**A.** The user may click a child element, such as a `<span>` inside a button. `closest(selector)` walks up from `event.target` and returns the nearest matching ancestor, or `null` if none matches. This makes the handler reliable for nested markup.

**Q4. What is `event.isTrusted`?**

**A.** It is `true` when the browser created the event from a real user action, such as a mouse or keyboard input. It is `false` for events created by code, such as `element.click()` or `new Event("click")`.

**Q5. Can you call `preventDefault()` on the event object?**

**A.** Yes, when the event is `cancelable`. Check `event.cancelable` first. Calling `preventDefault()` stops the default action, such as following a link or submitting a form, and sets `event.defaultPrevented` to `true`.

**Q. Tricky interview question**

What is printed? Save as an HTML page and open it, or paste the script into a page that has these elements.

```html
<div id="outer">                                <!-- outer box with the listener -->
  <button id="inner">Pay</button>               <!-- inner button that will be clicked -->
</div>

<script>
  const outer = document.getElementById("outer");          // the element with the listener
  outer.addEventListener("click", (e) => {                 // handler on outer
    console.log("1", e.target.id, e.currentTarget.id);     // print during dispatch
    setTimeout(() => {                                     // runs after dispatch ends
      console.log("2", e.target.id, e.currentTarget);      // print target and currentTarget later
    }, 0);
  });
  document.getElementById("inner").click();                // synthetic click on the button
</script>
```

**A.** The output is:
```
1 inner outer
2 inner null
```
Explanation: During the click, `event.target` is the button (`inner`), because that is where the click started. `event.currentTarget` is `outer`, because that is the element whose listener is running. The `setTimeout` callback runs after the browser finishes dispatching the event. At that point the browser resets `currentTarget` to `null`, but `target` still points to the button. So the first line is correct and the second line shows `null` for `currentTarget`.

## [144. Event Bubbling](../05-dom-browser/144-event-bubbling.md)

**Q1. What is event bubbling?**

**A.** It is the default way events travel. The event starts at the target element and moves up through its ancestors, until it reaches `document` and `window`. Listeners on each ancestor run in that order.

**Q2. Which events bubble?**

**A.** Most UI events bubble, including `click`, `input`, `change`, `keydown`, `submit`, `focusin`, and `focusout`. Events such as `focus`, `blur`, `mouseenter`, `mouseleave`, and `load` on an image do not bubble.

**Q3. What is the difference between `stopPropagation()` and `preventDefault()`?**

**A.** `stopPropagation()` stops the event from reaching other elements. `preventDefault()` stops the browser's default action, such as following a link or submitting a form. You can call one without the other.

**Q4. How does `bubbles` relate to event delegation?**

**A.** Delegation depends on bubbling. Because a click on a child bubbles to the parent, one parent listener can handle all children, and it uses `event.target` to find which child was clicked.

**Q5. What is `stopImmediatePropagation()`?**

**A.** It stops the event from reaching other elements, and it also stops the remaining listeners on the current element. Use it only when a later listener must never run.

**Q. Tricky interview question**

What is printed when the button is clicked? Paste the script into a page with these elements.

```html
<div id="a">                                              <!-- outer box -->
  <div id="b">                                            <!-- middle box -->
    <button id="c">x</button>                             <!-- innermost button -->
  </div>
</div>

<script>
  const c = document.getElementById("c");                 // the button
  c.addEventListener("click", (e) => {                    // first listener on c
    console.log("c1");                                    // print c1
    e.stopPropagation();                                  // stop going up to b, a, and document
  });
  c.addEventListener("click", () => {                     // second listener on the same element
    console.log("c2");                                    // print c2
  });
  document.getElementById("b").addEventListener("click", () => console.log("b")); // middle listener
  document.addEventListener("click", () => console.log("document"));              // top listener
  c.click();                                              // simulate a click on the button
</script>
```

**A.** The output is:
```
c1
c2
```
Explanation: `stopPropagation()` stops the event from moving to the next element up the path, so `b` and `document` never run. It does not stop other listeners on the same element `c`. The second listener on `c` still runs, because the event is still at `c`. If you want to stop the other listeners on the same element too, use `e.stopImmediatePropagation()`.

## [145. Event Capturing](../05-dom-browser/145-event-capturing.md)

**Q1. What are the three phases of event dispatch, in order?**

**A.** Capturing (from `window` down to the target), target (the element itself), and bubbling (from the target back up to `window`).

**Q2. How do you register a capture listener?**

**A.** Pass `true` as the third argument, or pass `{ capture: true }` in the options object. Remove it with `removeEventListener` using the same capture value, or use an `AbortController` signal.

**Q3. What do the numbers in `event.eventPhase` mean?**

**A.** `1` is CAPTURING_PHASE, `2` is AT_TARGET, and `3` is BUBBLING_PHASE. `0` means NONE, which is the value before dispatch starts or after it finishes.

**Q4. Why would you use capture instead of bubble?**

**A.** Capture lets an ancestor see or block an event before the target handles it. It is also the only way to see non-bubbling events like `focus` on children from a parent.

**Q5. What happens if a capture listener on `document` calls `stopPropagation()`?**

**A.** The event stops moving down the path, so the target and everything below it never receive the event. Bubble listeners on the target and above also do not run. Use this only when blocking is the intent.

**Q. Tricky interview question**

What is printed when the button is clicked? Paste the script into a page with these elements.

```html
<div id="box">                                            <!-- outer box -->
  <button id="btn">Go</button>                            <!-- target button -->
</div>

<script>
  const box = document.getElementById("box");             // the outer element
  const btn = document.getElementById("btn");             // the target
  box.addEventListener("click", () => console.log("box capture"), true);  // capture on box
  btn.addEventListener("click", () => console.log("btn bubble"));         // bubble on btn (added first)
  btn.addEventListener("click", () => console.log("btn capture"), true);  // capture on btn (added second)
  box.addEventListener("click", () => console.log("box bubble"));         // bubble on box
  btn.click();                                            // simulate the click
</script>
```

**A.** The output is:
```
box capture
btn capture
btn bubble
box bubble
```
Explanation: The capture phase runs first and goes from the outer element to the target, so `box capture` prints before anything on the button. At the target, the button has one capture listener and one normal listener. In the current DOM specification and modern browsers, the capture listener on the target runs before the normal one, even though the normal listener was added first. Older browsers ran target listeners in registration order, so the order can differ on very old engines. After the target, the bubble phase goes up, so `box bubble` runs last.

## [146. Event Delegation](../05-dom-browser/146-event-delegation.md)

**Q1. Event delegation क्या है और इसका फ़ायदा क्या है?**

**A.** Parent पर एक listener लगाकर children के events को bubbling से handle करना। फ़ायदा: कम listeners, memory बचती है, और dynamically जुड़े नए elements अपने-आप cover हो जाते हैं।

**Q2. `event.target` और `event.currentTarget` में क्या फ़र्क है?**

**A.** `event.target` वह element है जहाँ event शुरू हुआ (असली click), जबकि `event.currentTarget` वह element है जिस पर listener लगा है। Delegation में दोनों अक्सर अलग होते हैं।

**Q3. `closest()` का use delegation में क्यों होता है?**

**A.** `closest(selector)` खुद से शुरू करके ऊपर की parent chain में matching element ढूँढता है। इससे button के अंदर के icon या text पर click होने पर भी सही button मिलता है।

**Q4. कौन-से events bubble नहीं करते?**

**A.** `focus`, `blur`, `load` (images/scripts पर), `mouseenter`, `mouseleave`, `scroll` (element पर)। इनके लिए `focusin`/`focusout` या `mouseover`/`mouseout` जैसे bubbling versions इस्तेमाल होते हैं।

**Q5. Delegation का listener कैसे हटाया जाए?**

**A.** `addEventListener` के options में `{ signal }` पास करो और बाद में `controller.abort()` call करो। यह सबसे साफ़ तरीका है। `removeEventListener` के लिए वही function reference चाहिए।

**Q. Tricky interview question**

Neeche HTML page hai. Click programmatically karke `span` par trigger kiya gaya hai. Output kya hoga?

```html
<ul id="list">
  <li data-id="7"><span>Pizza</span></li>   <!-- span ke andar text -->
</ul>
<script>
  const list = document.getElementById('list');        // parent ul
  list.addEventListener('click', (e) => {              // ek listener ul par
    console.log(
      e.target.tagName,                                // asli click kis element par hua
      e.currentTarget.tagName,                         // listener kis element par laga
      e.target.closest('li').dataset.id                // row ki id
    );
  });
  list.querySelector('span').click();                  // span par programmatic click
</script>
```

**A.** Output hoga `SPAN UL 7`.
- `e.target` वही element है जिस पर click dispatch हुआ, यानी `SPAN`।
- `e.currentTarget` वह element है जिस पर listener लगा है, यानी `UL`। बहुत लोग यहाँ `SPAN` सोचते हैं, जो गलत है।
- `click()` एक bubbling event बनाता है, इसलिए वह `span` से ऊपर `ul` तक पहुँचता है और वहाँ listener चलता है।
- `closest('li')` parent chain में `li` ढूँढता है और `data-id` "7" देता है।
(इसे jsdom में चलाकर verify किया गया है।)

## [147. Event Propagation + stopPropagation](../05-dom-browser/147-event-propagation-and-stoppropagation.md)

**Q1. Event propagation की तीन phases कौन-सी हैं?**

**A.** Capture (window से target तक नीचे), target (जिस element पर event हुआ), और bubble (target से वापस window तक ऊपर)।

**Q2. `stopPropagation` और `stopImmediatePropagation` में क्या फ़र्क है?**

**A.** `stopPropagation` आगे के elements तक event को रोकता है, पर उसी element के बाकी listeners चलते हैं। `stopImmediatePropagation` उसी element के बाकी listeners भी रोक देता है।

**Q3. `preventDefault` और `stopPropagation` में क्या फ़र्क है?**

**A.** `stopPropagation` event के आगे जाने को रोकता है। `preventDefault` browser की default action (जैसे link navigation या form submit) को रोकता है। दोनों एक-दूसरे की जगह नहीं लेते।

**Q4. `addEventListener` का तीसरा argument (`capture`) क्या करता है?**

**A.** `true` देने पर listener capture phase में चलता है। Default `false` है, यानी bubble phase में चलता है। Options object (`{ capture, once, passive, signal }`) भी दिया जा सकता है।

**Q5. Modal या dropdown में "बाहर click" logic कैसे लिखें बिना bugs के?**

**A.** Document पर click listener लगाओ और `container.contains(e.target)` से check करो। Toggle button पर `stopPropagation` लगाओ ताकि उसी click से dropdown तुरंत बंद न हो। वैकल्पिक तरीका target check ही है।

**Q. Tricky interview question**

नीचे code है। Button पर click करने से कौन-से logs print होंगे, और किस क्रम में?

```html
<div id="outer">
  <button id="btn">Click</button>
</div>
<script>
  const outer = document.getElementById('outer');     // parent div
  const btn = document.getElementById('btn');         // button (target)

  outer.addEventListener('click', () => console.log('outer bubble'));                  // default: bubble
  outer.addEventListener('click', () => console.log('outer capture'), { capture: true }); // capture
  btn.addEventListener('click', (e) => {               // pehla listener button par
    console.log('btn');
    e.stopPropagation();                               // aage bubble nahin hoga
  });
  btn.addEventListener('click', () => console.log('btn second')); // dusra listener, same element
  document.addEventListener('click', () => console.log('document')); // bubble listener upar

  btn.click();                                         // programmatic click
</script>
```

**A.** Output hoga:
```
outer capture
btn
btn second
```
- `outer capture` पहले चलता है क्योंकि capture phase में event ऊपर से नीचे target की ओर जाता है। `outer` पर `capture: true` वाला listener target से पहले चलता है।
- फिर target (`btn`) के listeners चलते हैं। `btn` पहला listener `stopPropagation` call करता है, पर उसी element का दूसरा listener (`btn second`) फिर भी चलता है, क्योंकि `stopPropagation` same element को नहीं रोकता।
- `outer bubble` और `document` नहीं चलते, क्योंकि event bubble phase में ऊपर जाने से पहले ही रुक गया।
(इसे jsdom में चलाकर verify किया गया है।)

## [148. preventDefault](../05-dom-browser/148-preventdefault.md)

**Q1. `preventDefault` और `stopPropagation` में क्या फ़र्क है?**

**A.** `preventDefault` browser की default action (link, submit, context menu) रोकता है। `stopPropagation` event को DOM में आगे के elements तक जाने से रोकता है। दोनों अलग काम हैं और दोनों एक साथ लग सकते हैं।

**Q2. `event.defaultPrevented` किस काम का है?**

**A.** यह `true` दिखाता है कि कोई पहले listener `preventDefault` call कर चुका है। दूसरे code को पता चल जाता है कि default action पहले ही रोका जा चुका है।

**Q3. कौन-से events cancelable नहीं होते, और उन पर `preventDefault` काम क्यों नहीं करता?**

**A.** `scroll`, `load`, `focus`, `blur` जैसे कई events non-cancelable होते हैं। `event.cancelable` से check कर सकते हैं। Non-cancelable events पर `preventDefault` बिना error के ignore हो जाता है।

**Q4. SPA में link click पर `preventDefault` क्यों लगाते हैं?**

**A.** ताकि browser full page reload न करे। Router `history.pushState` से URL बदलता है और view अपडेट करता है। पर Ctrl/Cmd click या middle click को नहीं रोकना चाहिए, क्योंकि वे नए tab में खोलते हैं।

**Q5. Form को JavaScript से submit करने के बाद भी server पर form data क्यों भेजा जा सकता है?**

**A.** Form submit को रोककर `fetch` से data भेजा जा सकता है। इससे page reload नहीं होता और response को JS में handle किया जा सकता है। Server को JSON और form-encoded दोनों संभालने चाहिए ताकि JS बंद होने पर भी काम हो।

**Q. Tricky interview question**

नीचे link है और तीन listeners हैं। Click पर console में क्या आएगा, और `location.hash` क्या होगा?

```html
<a id="a" href="#section">Go</a>
<script>
  const a = document.getElementById('a');                              // link element
  a.addEventListener('click', (e) => {                                  // listener 1
    console.log('listener 1');
    return false;                                                      // yeh kuch nahin karega
  });
  a.addEventListener('click', (e) => {                                  // listener 2
    e.preventDefault();                                                // navigation roko
    console.log('listener 2', e.defaultPrevented);
  });
  a.addEventListener('click', (e) => {                                  // listener 3
    console.log('listener 3', e.defaultPrevented);
  });
  a.click();                                                           // programmatic click
  console.log('hash =', JSON.stringify(location.hash));                 // URL ka hash
</script>
```

**A.** Output hoga:
```
listener 1
listener 2 true
listener 3 true
hash = ""
```
- Sabhi तीनों listeners चलते हैं, क्योंकि `preventDefault` केवल default action रोकता है, दूसरे listeners को नहीं।
- `return false` से कुछ नहीं होता। `addEventListener` के handler में `return false` default को नहीं रोकता; उसका कोई असर नहीं होता। Default रोकने का काम सिर्फ़ listener 2 का `preventDefault` करता है।
- Listener 2 `e.preventDefault()` call करता है, इसलिए `#section` पर navigation नहीं होता और `location.hash` खाली रहता है।
- Listener 3 को `defaultPrevented` `true` दिखता है, क्योंकि event की state पहले से बदल चुकी है।
- अगर listener 2 में `preventDefault` न होता, तो browser `#section` पर navigate कर देता (URL में hash जुड़ जाता)।
(इसे jsdom में चलाकर verify किया गया है।)

## [149. Custom Events](../05-dom-browser/149-custom-events.md)

**Q1. Custom event कैसे बनाते और भेजते हैं?**

**A.** `new CustomEvent(name, { detail, bubbles, cancelable })` से event बनाते हैं और `target.dispatchEvent(event)` से भेजते हैं।

**Q2. `CustomEvent` और `Event` में क्या फ़र्क है?**

**A.** `CustomEvent` में `detail` property होती है जिसमें आप कोई भी data रख सकते हैं। सादा `Event` में `detail` नहीं होता।

**Q3. `dispatchEvent` का return value क्या बताता है?**

**A.** यह `false` तब होता है जब event `cancelable` था और किसी listener ने `preventDefault()` call किया। बाकी मामलों में `true`।

**Q4. Custom events को `on`/`off` जैसे pattern में कैसे सुरक्षित रखते हैं?**

**A.** `addEventListener` का wrapper लिखो जो errors catch करे, और `removeEventListener` के लिए वही reference रखो। `once` या `AbortController` के `signal` से भी listener हटाया जा सकता है।

**Q5. Custom events का नाम कैसा रखना चाहिए?**

**A.** Namespace के साथ, जैसे `cart:add`, `payment:success`। इससे built-in events (click, change) से टकराव नहीं होता और कोड पढ़ने में आसान रहता है।

**Q. Tricky interview question**

नीचे Node.js में `EventTarget` पर दो listeners हैं। दोनों events भेजे गए हैं। Output क्या होगा?

```javascript
const target = new EventTarget();                              // ek event target
target.addEventListener('ping', (e) => {                       // listener A
  console.log('A', e.detail);
});
target.addEventListener('ping', (e) => {                       // listener B
  e.preventDefault();                                          // default rokne ki koshish
  console.log('B', e.detail);
});

// Pehla event: cancelable nahin
const r1 = target.dispatchEvent(new CustomEvent('ping', { detail: 1 }));
// Doosra event: cancelable true
const r2 = target.dispatchEvent(new CustomEvent('ping', { detail: 2, cancelable: true }));

console.log(r1, r2);                                           // dispatchEvent ke return values
```

**A.** Output hoga:
```
A 1
B 1
A 2
B 2
true false
```
- पहला event `cancelable` नहीं था, इसलिए `preventDefault()` का कोई असर नहीं हुआ। इसलिए `dispatchEvent` का return `true` रहा।
- दूसरा event `cancelable: true` था। Listener B ने `preventDefault()` call किया, इसलिए `dispatchEvent` `false` लौटाता है।
- दोनों listeners हर event पर चलते हैं। `preventDefault` दूसरे listeners को नहीं रोकता।
- Custom event का data `detail` में ही मिलता है, जो 1 और 2 है।
(इसे node में चलाकर verify किया गया है।)

## [150. Mouse Events + Keyboard Events](../05-dom-browser/150-mouse-events-and-keyboard-events.md)

**Q1. What is the difference between `event.key` and `event.code`?**

**A.** `event.key` is the character or name produced by the key, and it depends on the keyboard layout and Shift state (for example "a" or "A"). `event.code` is the physical key position, and it does not change with layout (for example "KeyA"). Use `key` for text and shortcuts, and `code` for game controls.

**Q2. What is the order of mouse events for one click?**

**A.** `mousedown`, then `mouseup`, then `click`. A `dblclick` event follows two clicks in quick succession. `contextmenu` is separate and fires on a right-click.

**Q3. Why does `keydown` fire again and again when a key is held?**

**A.** Holding a key causes the operating system to send repeated key presses. Each repeat fires `keydown` again with `e.repeat === true`. Check `e.repeat` if you want to ignore auto-repeat.

**Q4. Why should you prefer `click` over `mousedown` for button actions?**

**A.** `click` fires only when the press and release both happen on the same element, so a user can cancel by moving away before releasing. `click` also fires for keyboard activation, so the same listener covers both input types.

**Q5. How do you read modifier keys on a mouse event?**

**A.** Use the booleans `e.shiftKey`, `e.ctrlKey`, `e.altKey`, and `e.metaKey` (Cmd on macOS). For example, `e.metaKey || e.ctrlKey` detects a shortcut on both Mac and Windows.

**Q. Tricky interview question**

A user focuses a `<button>` with Tab and presses Enter. What is printed?

```html
<button id="save">Save</button>                   <!-- a real button, focusable -->
<script>
  const save = document.getElementById("save");   // the button
  save.addEventListener("keydown", (e) => {       // listener 1: keyboard
    if (e.key === "Enter") {                      // only Enter
      console.log("keydown Enter");               // print first
      e.preventDefault();                         // cancel the browser's default action
    }
  });
  save.addEventListener("click", () => {          // listener 2: click
    console.log("click");                         // print if click fires
  });
  save.focus();                                   // put the button in focus for the demo
</script>
```

**A.** The output is only:
```
keydown Enter
```
Explanation: For a focused `<button>`, pressing Enter makes the browser dispatch a `click` as the default action of the `keydown`. The first listener calls `e.preventDefault()`, which cancels that default action, so the browser never dispatches `click`. The second listener is not run. This is why calling `preventDefault()` on `keydown` can silently break button activation, and it is a common reason for "my button does nothing" bugs.

## [151. Form Events (submit, change, input, focus, blur)](../05-dom-browser/151-form-events-submit-change-input-focus-blur.md)

**Q1. What is the difference between `input` and `change`?**

**A.** `input` fires on every change to the value, including each keystroke and paste. `change` fires only when the user commits the value, which for text fields happens on blur, and for checkboxes and selects happens right away.

**Q2. Why does `submit` fire when the user presses Enter in a text field?**

**A.** Browsers run implicit submission. If a form has a submit button (or only one text field), pressing Enter in a field triggers the form's `submit` event, which is why you should handle `submit` and not the button's `click`.

**Q3. Does `form.submit()` fire the `submit` event?**

**A.** No. `form.submit()` sends the form directly and skips the `submit` event, so validation in your listener is bypassed. Use `form.requestSubmit()` instead, which fires `submit` and respects validation.

**Q4. Why are `focus` and `blur` not delegated, and what should you use instead?**

**A.** They do not bubble, so a parent listener does not see them. Use `focusin` and `focusout`, which bubble, when you need one listener on the form or container.

**Q5. How do you read all values from a form?**

**A.** Create `new FormData(form)` and read entries with `Object.fromEntries(data)`. FormData includes only named fields, so give each field a `name` attribute.

**Q. Tricky interview question**

What is printed by this code? The page has a text input with id `name` and the value "abc". Assume the listeners below are attached first.

```javascript
const field = document.getElementById("name");      // text input, initial value "abc"
field.addEventListener("input", () => console.log("input"));   // listener A
field.addEventListener("change", () => console.log("change")); // listener B
field.value = "xyz";                                 // code changes the value: no event fires
field.dispatchEvent(new Event("input"));             // we fire a fake input event by hand
field.dispatchEvent(new Event("change"));            // we fire a fake change event by hand
```

**A.** The output is:
```
input
change
```
Explanation: Assigning `field.value` in JavaScript fires no `input` or `change` event, because those events describe user actions. The two lines at the end fire events manually with `dispatchEvent`, so only those two prints appear, in the order we dispatched them. The lesson is that events do not follow `.value` changes automatically; code that depends on user typing must use `input`, and code that runs after a user commits the value must use `change`. In a real browser, when the user types "d" and then presses Tab, the order is `input`, then `change` (because the value changed), then `blur`.

## [152. Window Events (load, resize, scroll, DOMContentLoaded)](../05-dom-browser/152-window-events-load-resize-scroll-domcontentloaded.md)

**Q1. What is the difference between `DOMContentLoaded` and `load`?**

**A.** `DOMContentLoaded` fires when the HTML is parsed and the DOM is ready, without waiting for images or stylesheets. `load` fires after all resources (images, iframes, stylesheets) are loaded.

**Q2. Why is `scroll` often used with `passive: true`?**

**A.** A passive listener promises it will not call `preventDefault()`. The browser can then scroll without waiting for the listener, which keeps scrolling smooth on touch and wheel input.

**Q3. How do you avoid running a `resize` handler hundreds of times during a window drag?**

**A.** Debounce it: clear and reset a `setTimeout` on each event so the work runs only after the resizing pauses. Or throttle it with `requestAnimationFrame` if you need updates while resizing.

**Q4. Where should you put `<script>` tags so `DOMContentLoaded` is not needed?**

**A.** Put scripts at the end of `<body>`, or use `defer`. A `defer` script runs after the HTML is parsed and before `DOMContentLoaded`, in order, so the DOM is ready when it runs.

**Q5. How do you detect that the page is being hidden or closed?**

**A.** Use `document.visibilitychange` to pause work when `visibilityState` becomes `"hidden"`, and `pagehide` for the final cleanup. `beforeunload` exists, but it blocks some browser optimizations, so avoid it unless you must warn the user.

**Q. Tricky interview question**

What is printed? The script is at the end of `<body>`, and the page has no slow images.

```html
<script>
  window.addEventListener("load", () => {         // listener 1, added before load fires
    console.log("load handler 1");                // runs once, when load fires
    window.addEventListener("load", () => {       // listener 2, added during load dispatch
      console.log("load handler 2");              // would print if it ever runs
    });
  });
  document.addEventListener("DOMContentLoaded", () => {  // listener 3
    console.log("DOMContentLoaded");              // runs before load
  });
</script>
```

**A.** The output is:
```
DOMContentLoaded
load handler 1
```
Explanation: `DOMContentLoaded` fires first, when the HTML is parsed. `load` fires later, and listener 1 prints. Listener 2 is added while `load` is being dispatched, and `load` never fires again on `window`, so listener 2 never prints. A listener added after an event has finished is never called for that event, even if it is attached on the same target. This is the same reason as Mistake 1, and it is why `document.readyState` checks matter when scripts load late.

## [153. Intersection Observer API](../05-dom-browser/153-intersection-observer-api.md)

**Q1. What does `threshold` mean?**

**A.** It is the fraction of the element that must be visible for the callback to fire. `threshold: 0` fires on the first pixel entering, `threshold: 1` fires only when the whole element is visible, and an array like `[0, 0.5, 1]` fires at each step.

**Q2. What is `rootMargin` used for?**

**A.** It grows or shrinks the root box using CSS margin syntax, such as `"200px 0px"`. A positive value makes the element count as visible before it reaches the screen, which is how lazy-loading starts early.

**Q3. Why is `IntersectionObserver` better than a `scroll` listener?**

**A.** The browser calculates intersections in an optimized way and calls your callback only when visibility crosses a threshold. A `scroll` listener runs on every scroll event and often forces layout, which is slower.

**Q4. What is the difference between `unobserve` and `disconnect`?**

**A.** `unobserve(el)` stops watching one element. `disconnect()` stops watching all elements of that observer. Use `disconnect` when the whole component is destroyed.

**Q5. What is `entry.intersectionRatio`?**

**A.** It is a number from 0 to 1 that gives the share of the target that is inside the root. It is useful for ad viewability (for example, at least 0.5 visible for one second).

**Q. Tricky interview question**

What is printed? The element is `display: none`, so it takes no space on the page.

```html
<div id="ghost" style="display: none">Hidden</div> <!-- not rendered at all -->
<script>
  const io = new IntersectionObserver((entries) => {   // the callback
    entries.forEach((e) => {                           // each entry
      console.log(e.target.id, e.isIntersecting);      // print id and flag
    });
  });
  io.observe(document.getElementById("ghost"));        // watch the hidden element
</script>
```

**A.** The output is:
```
ghost false
```
Explanation: The callback runs once right after `observe()`, even though the element is not on screen. Its `isIntersecting` is `false`, so the code prints `ghost false`. Nothing else prints because the element never becomes visible. Many developers expect no callback until something changes, but the first reading is always delivered. This is why you check `isIntersecting` and do not assume that a callback means "visible".

## [154. Mutation Observer API](../05-dom-browser/154-mutation-observer-api.md)

**Q1. What is a mutation record?**

**A.** It is an object describing one change, with fields like `type` ("childList", "attributes", or "characterData"), `target` (the node that changed), `addedNodes`, `removedNodes`, and `attributeName`.

**Q2. Why is `MutationObserver` better than the old mutation events?**

**A.** Mutation events fired synchronously for every change and slowed the page. `MutationObserver` batches changes and calls your callback as a microtask, so it is much faster.

**Q3. What does `subtree: true` do?**

**A.** It extends the observation from the target's direct children to all of its descendants. Without it, only direct children changes are seen.

**Q4. What is `takeRecords()` used for?**

**A.** It returns the pending records immediately and empties the queue, so you can process changes before the callback runs. It is also useful before calling `disconnect()` if you need the last changes.

**Q5. Can a `MutationObserver` watch a node that is not in the document?**

**A.** Yes. The tricky example above observes a detached `<ul>` and still gets the records. This is useful when you build a subtree before inserting it into the page.

**Q. Tricky interview question**

What is printed? The code runs in one synchronous script with no awaits.

```javascript
const list = document.createElement("ul");      // a detached list (still fine to observe)
const a = document.createElement("li");         // first item
const b = document.createElement("li");         // second item

const mo = new MutationObserver((records) => {  // callback
  console.log("callback got", records.length, "records"); // how many records in this batch
});
mo.observe(list, { childList: true });          // watch the list for added children

list.appendChild(a);                            // change 1
list.appendChild(b);                            // change 2
console.log("sync code done");                  // printed before the callback
```

**A.** The output is:
```
sync code done
callback got 2 records
```
Explanation: The callback is queued as a microtask, so it runs only after the current synchronous code finishes. The line `sync code done` prints first. Both `appendChild` calls happened during the same synchronous block, so the browser delivers them together as one batch with two records. The observer does not call the callback once per change; it groups changes, which is why it is efficient.

## [155. ResizeObserver API](../05-dom-browser/155-resizeobserver-api.md)

**Q1. When does a `ResizeObserver` callback run?**

**A.** Once right after `observe()` with the starting size, and again whenever the observed element's size changes. It runs after layout and before the next paint.

**Q2. Why does a `window.resize` listener miss some changes?**

**A.** `window.resize` fires only when the browser window changes size. A sidebar opening, a flex layout change, or text growing a card does not change the window, so the listener never fires.

**Q3. What is the "ResizeObserver loop" error?**

**A.** It appears when a callback changes the size of an observed element in a way that causes another resize in the same frame. The browser skips those notifications and logs a warning. The fix is to defer the change with `requestAnimationFrame`.

**Q4. What is the difference between `contentRect` and `borderBoxSize`?**

**A.** `contentRect` covers only the content area, without padding and border. `borderBoxSize` covers the full box including padding and border. There is also `contentBoxSize`, which matches `contentRect` but is given as an array with `inlineSize` and `blockSize`.

**Q5. How do you stop observing?**

**A.** Call `observer.unobserve(element)` to stop one element, or `observer.disconnect()` to stop all elements of that observer. Use `disconnect()` when the whole component is removed.

**Q. Tricky interview question**

What is printed? The element has `width: 200px`, `padding: 10px`, and the default `box-sizing: content-box`.

```html
<div id="card" style="width: 200px; padding: 10px;">Hi</div> <!-- content-box by default -->
<script>
  const ro = new ResizeObserver((entries) => {      // the callback
    const e = entries[0];                           // the single entry for the card
    console.log("contentRect width:", e.contentRect.width);        // content area only
    console.log("borderBox width:", e.borderBoxSize[0].inlineSize); // full box with padding
  });
  ro.observe(document.getElementById("card"));      // observe the card
</script>
```

**A.** The output is:
```
contentRect width: 200
borderBox width: 220
```
Explanation: The callback runs once right after `observe()`, with the element's starting size. `contentRect` describes the content area, which is the 200px set by `width`, so padding is not included. `borderBoxSize` is the full box, which is 200px content plus 10px padding on each side, giving 220px. Many developers assume `contentRect` is the full size, which is why Mistake 2 matters.

## [156. Clipboard API](../05-dom-browser/156-clipboard-api.md)

**Q1. Why is `navigator.clipboard` undefined on some pages?**

**A.** It is only available in secure contexts (`https://` or `localhost`). On plain `http://` pages in most browsers, `navigator.clipboard` is missing, so always check `window.isSecureContext` first.

**Q2. Does `readText()` need permission?**

**A.** Yes. Reading the clipboard needs the `clipboard-read` permission, and the browser can show a prompt. `writeText()` is usually allowed after a user gesture without a prompt in modern browsers.

**Q3. Can you copy an image?**

**A.** Yes, with `navigator.clipboard.write([new ClipboardItem({ "image/png": blob })])`. Only supported image types like PNG are allowed in `ClipboardItem`.

**Q4. Why is the Clipboard API better than `execCommand("copy")`?**

**A.** It is async (Promise-based), works with permissions, supports more formats, and `execCommand` is deprecated and unreliable on iOS.

**Q5. Can Node.js access the user's clipboard?**

**A.** Not with the Web API. Node has no `navigator.clipboard`. Desktop tools (for example Electron's `clipboard` module or a native npm package) are needed, and those run in their own process, not in a normal Node server.

**Q. Tricky interview question**

What will be printed, and why? Assume this runs in a browser console on `http://localhost`, with the user clicking the button.

```javascript
// Tricky Clipboard code
async function copyCoupon() {
  try {
    navigator.clipboard.writeText("ZOMATO50");
    // No await: the Promise is created and then ignored
    console.log("copied");
    // Printed right away
  } catch (err) {
    console.log("failed:", err.name);
    // Only reached for synchronous throws
  }
}

copyCoupon();
// Called from a click handler
```

**A.** The output is just `copied`. `writeText` returns a Promise. The function does not wait for it, so `console.log("copied")` runs immediately and the `catch` block never sees an asynchronous rejection. If the browser later refuses the write (for example, the document is not focused), the rejection becomes an **unhandled promise rejection** shown in the console, and the program still prints `copied` first. The fix is `await navigator.clipboard.writeText("ZOMATO50")`.

## [157. Geolocation API](../05-dom-browser/157-geolocation-api.md)

**Q1. What are the three arguments of `getCurrentPosition`?**

**A.** `success` callback, `error` callback (optional but recommended), and an `options` object with `enableHighAccuracy`, `timeout` and `maximumAge`.

**Q2. What do the error codes mean?**

**A.** `1` = PERMISSION_DENIED, `2` = POSITION_UNAVAILABLE (no GPS or network signal), `3` = TIMEOUT.

**Q3. What is the difference between `getCurrentPosition` and `watchPosition`?**

**A.** `getCurrentPosition` asks for one fix. `watchPosition` calls the success callback again and again as the device moves, and returns an id for `clearWatch`.

**Q4. Can you trust the location sent from the browser?**

**A.** Not fully. Users can fake browser coordinates. The server should validate ranges and make sensitive decisions, or verify with other signals.

**Q5. Why does `enableHighAccuracy: true` matter?**

**A.** It asks the device to use GPS instead of Wi-Fi or cell towers. It is more accurate but uses more battery and may take longer.

**Q. Tricky interview question**

What will be printed (in a browser console)? Assume the user allows location.

```javascript
// Tricky Geolocation code
let lat = null;
// Variable to hold the latitude

navigator.geolocation.getCurrentPosition((pos) => {
  // Success callback
  lat = pos.coords.latitude;
  // Store the value when the callback runs
});

console.log("Latitude is:", lat);
// Printed immediately after the call
```

**A.** It prints `Latitude is: null`. `getCurrentPosition` is asynchronous: it returns immediately and the success callback runs later, after the browser has a fix (or after the user answers the prompt). The `console.log` on the last line runs before that, so `lat` is still `null`. To use the value, read it inside the callback or wrap the call in a Promise and `await` it.

## [158. localStorage + sessionStorage](../05-dom-browser/158-localstorage-and-sessionstorage.md)

**Q1. What is the difference between `localStorage` and `sessionStorage`?**

**A.** `localStorage` persists across tabs and browser restarts until removed. `sessionStorage` is per tab and is cleared when that tab closes.

**Q2. What is the storage limit?**

**A.** About 5 MB per origin in most browsers. Exceeding it throws `QuotaExceededError`.

**Q3. Are localStorage values sent to the server?**

**A.** No. Unlike cookies, they are not sent with HTTP requests, which is why they are good for client-only data.

**Q4. Is localStorage secure?**

**A.** No. It is readable by any JavaScript running on the same origin, so XSS can steal it. Never store sensitive tokens there.

**Q5. How does one tab learn about changes in another tab?**

**A.** Listen for the `storage` event on `window`. It fires in other tabs of the same origin when `localStorage` changes, not in the tab that changed it.

**Q. Tricky interview question**

What will be printed in the browser console? Assume `localStorage` is empty before the code runs.

```javascript
// Tricky storage code (run in a browser console)
localStorage.setItem("count", 0);
// Store the number 0

const next = localStorage.getItem("count") + 1;
// Read the value and add 1

console.log(next);
// Print the result
console.log(typeof next);
// Print the type
```

**A.** It prints `01` and then `string`. `getItem` always returns a **string**, so `"0" + 1` is string concatenation, which gives `"01"`, not `1`. A number-typed value was stored, but it came back as the text `"0"`. The fix is `Number(localStorage.getItem("count")) + 1`, which gives `1`. This is why storage code should parse values explicitly.

## [159. Cookies in JavaScript](../05-dom-browser/159-cookies-in-javascript.md)

**Q1. What is the size limit of a cookie?**

**A.** Roughly 4 KB per cookie (name plus value plus attributes), and browsers limit the number of cookies per domain.

**Q2. What does `HttpOnly` do?**

**A.** It hides the cookie from `document.cookie` and JavaScript. The browser still sends it with requests, which protects tokens against XSS theft.

**Q3. What is the difference between `Max-Age` and `Expires`?**

**A.** `Max-Age` is a number of seconds from now and is preferred. `Expires` is an absolute date. If both are present, `Max-Age` wins.

**Q4. What does `SameSite` protect against?**

**A.** It controls whether cookies are sent on cross-site requests. `Strict` and `Lax` reduce CSRF risk. `None` allows cross-site sending but requires `Secure`.

**Q5. How is a cookie different from localStorage?**

**A.** Cookies are sent to the server on every matching request and have expiry and HttpOnly support. localStorage is never sent automatically and is not available to the server.

**Q. Tricky interview question**

What is printed in the browser console? Assume the page starts with no cookies.

```javascript
// Tricky cookie code (run in a browser console on http://localhost)
document.cookie = "theme=dark; Path=/";
// First write: one cookie

document.cookie = "lang=hi; Path=/";
// Second write: another cookie

console.log(document.cookie);
// Print all readable cookies

document.cookie = "theme=; Max-Age=0; Path=/";
// Delete only the theme cookie

console.log(document.cookie);
// Print again
```

**A.** The first log prints `theme=dark; lang=hi`, because each assignment adds or updates one cookie and does not overwrite the whole jar. After the delete, the second log prints `lang=hi`, since only the `theme` cookie was expired. The delete works because it uses the same name and the same `Path=/`. If the page had set a `HttpOnly` cookie, neither log would show it, which is the protection that `HttpOnly` provides.

## [160. History API (pushState, replaceState)](../05-dom-browser/160-history-api-pushstate-replacestate.md)

**Q1. What is the difference between `pushState` and `replaceState`?**

**A.** `pushState` adds a new history entry, so Back returns to the old URL. `replaceState` overwrites the current entry, so no extra Back step is created.

**Q2. When does the `popstate` event fire?**

**A.** On Back, Forward, and `history.go()`. It does not fire for `pushState` or `replaceState`.

**Q3. Why does refreshing a SPA route return 404 on a static server?**

**A.** The server has no file at `/menu`. The fix is a fallback that returns `index.html` for unknown paths (like `app.get("*")` in Express).

**Q4. Can you store an object in history state?**

**A.** Yes, if it is serializable with the structured clone algorithm (plain objects, arrays, Dates, Maps). Functions and DOM nodes cannot be stored.

**Q5. What is `history.scrollRestoration`?**

**A.** A property set to `"auto"` (default) or `"manual"`. Setting it to `"manual"` lets your SPA restore scroll position itself, which matters when content is rendered by JavaScript.

**Q. Tricky interview question**

What is printed? Assume the code runs in a browser on `http://localhost/` with a page that has no other scripts.

```javascript
// Tricky History code (browser console)
window.addEventListener("popstate", () => {
  console.log("popstate fired");
  // Runs only for Back, Forward or history.go
});

history.pushState({ step: 1 }, "", "/step1");
// Adds an entry, no popstate

console.log("path:", location.pathname);
// Prints the new path right away

history.back();
// Goes back to "/" and fires popstate
```

**A.** The output is `path: /step1` followed by `popstate fired`. The first line appears because `pushState` changes `location.pathname` synchronously, so the URL is updated right after the call. `pushState` itself does **not** fire `popstate`, so nothing prints during the push. The `popstate fired` line appears only when `history.back()` moves the user to the previous entry. The rule to remember: popstate is for traversal (Back, Forward, go), not for pushes.

## [161. URL + URLSearchParams](../05-dom-browser/161-url-and-urlsearchparams.md)

**Q1. What is the difference between `url.search` and `url.searchParams`?**

**A.** `url.search` is the raw string (`?a=1`). `url.searchParams` is a live object that parses and encodes the values for you.

**Q2. What does `getAll` do?**

**A.** It returns every value for a repeated key as an array, for example `cuisine=indian&cuisine=chinese`.

**Q3. Are `URL` and `URLSearchParams` available in Node.js?**

**A.** Yes. Since Node 10 they are globals, so you do not need `require("url")`.

**Q4. Why does `new URL("/menu")` throw?**

**A.** Because a relative string has no scheme or host. You must pass a base URL as the second argument.

**Q5. Does `URLSearchParams` encode a space as `%20`?**

**A.** In query strings, spaces are encoded as `+` by `URLSearchParams`. `%20` also works in query strings, but `+` is the form-encoding convention. Path segments use `%20`.

**Q. Tricky interview question**

What is printed? This runs in Node.js (`node tricky-url.js`).

```javascript
// Tricky URL code
const base = "https://shop.example/items/";
// Note the trailing slash in the base path

console.log(new URL("tea", base).href);
// A: relative path with no leading slash
console.log(new URL("/tea", base).href);
// B: path with a leading slash

const p = new URLSearchParams("q=a+b&x=%E2%82%B9");
// Query with "+" and a percent-encoded rupee sign
console.log(p.get("q"), p.get("x"), p.has("y"));
// C: three values
```

**A.** Line A prints `https://shop.example/items/tea`. Without a leading slash, the path is resolved relative to the base directory, which is `/items/`. Line B prints `https://shop.example/tea`, because a leading slash means "from the origin root", which discards `/items/`. Line C prints `a b ₹ false`. In query strings, `+` decodes to a space, `%E2%82%B9` decodes to the rupee sign `₹`, and `has("y")` is `false` because the key does not exist. This is the reason to always use `URL` for resolving links instead of string joins.

## [162. Fetch vs Axios](../05-dom-browser/162-fetch-vs-axios.md)

**Q1. Does `fetch` reject when the server returns a 404?**

**A.** No. `fetch` rejects only for network failures, DNS errors, CORS blocks in browsers, and aborted signals. A 404 or 500 is a valid response, so you must check `res.ok` or `res.status`.

**Q2. What does axios do differently by default?**

**A.** Axios parses JSON bodies automatically, rejects the Promise for non-2xx statuses, and supports interceptors and a `timeout` option. The data is in `response.data`.

**Q3. How do you set a timeout with plain `fetch`?**

**A.** Pass `signal: AbortSignal.timeout(ms)`. When the time passes, the request is aborted and `fetch` rejects with a `TimeoutError`. Before this helper existed, you had to create an `AbortController` and call `setTimeout(() => controller.abort(), ms)` yourself.

**Q4. Why can't you read `res.json()` and then `res.text()` on the same response?**

**A.** The body is a stream. Once it has been read, it is used up. Reading it again throws a `TypeError`. Read it once as text and parse it with `JSON.parse` when you need an object.

**Q5. How do you choose between `fetch` and `axios`?**

**A.** Use `fetch` for small apps or libraries that want zero dependencies. Use `axios` when you need shared interceptors (auth headers, token refresh, logging), uniform error handling, or upload progress in the browser. Both are fine in a team, so choose one and use it everywhere.

**Q. Tricky interview question**

What does this print? Run it with `node tricky-fetch.js`.

```javascript
// tricky-fetch.js — run with: node tricky-fetch.js
const http = require("http");                              // built-in server module
const server = http.createServer((req, res) => {           // tiny server
  res.statusCode = 500;                                    // every answer is a server error
  res.end("boom");                                         // plain text body
});

server.listen(0, async () => {                             // any free port
  const url = `http://localhost:${server.address().port}/`; // URL of the server
  try {                                                    // the catch block below is the trap
    const res = await fetch(url);                          // HTTP 500 is still a response
    console.log("resolved", res.status, res.ok);           // resolved 500 false
    const first = await res.text();                        // reads the body once
    console.log("first read:", first);                     // first read: boom
    await res.text();                                      // reads the same body again
    console.log("second read done");                       // never printed
  } catch (err) {                                          // runs for the second read
    console.log("caught:", err.name);                      // caught: TypeError
  } finally {                                              // always runs
    server.close();                                        // close the demo server
  }
});
```

**A.** The output is:
```
resolved 500 false
first read: boom
caught: TypeError
```
Explanation: `fetch` rejects only for network-level failures. An HTTP 500 is a valid response, so the Promise resolves and the `catch` block is not run for the first call. `res.ok` is `false` because the status is outside 200 to 299. The body is a stream that can be consumed only once. The first `res.text()` reads it. The second call throws a `TypeError` ("Body is unusable"), which goes to `catch`. The line `second read done` never runs.

## [163. WebSockets in JavaScript](../05-dom-browser/163-websockets-in-javascript.md)

**Q1. How is a WebSocket different from HTTP?**

**A.** HTTP is request-response: the client must ask, then the server answers and the exchange ends. A WebSocket starts as an HTTP request, upgrades to a protocol that stays open, and lets both sides send messages at any time.

**Q2. What does the `101 Switching Protocols` response mean?**

**A.** It is the server's agreement to upgrade the connection from HTTP to WebSocket. After this response, the same TCP connection carries WebSocket frames instead of HTTP messages.

**Q3. What are the four `readyState` values?**

**A.** `CONNECTING` (0), `OPEN` (1), `CLOSING` (2), and `CLOSED` (3). Check `readyState === WebSocket.OPEN` before you send.

**Q4. Does a WebSocket reconnect after the network drops?**

**A.** No. The browser API does not reconnect. You listen to `close` and create a new `WebSocket`, usually with exponential backoff, so that many clients do not reconnect at the same moment.

**Q5. When would you choose Server-Sent Events or polling instead?**

**A.** Server-Sent Events are simpler when data flows only from server to client, such as a news ticker, because they use plain HTTP and reconnect automatically. Polling is fine for updates that come rarely, where a socket would be wasted.

**Q. Tricky interview question**

Run this in Node 22+ (`node tricky-ws.js`). Nothing listens on port 1, so the connection fails.

```javascript
// tricky-ws.js — run with: node tricky-ws.js (Node 22+ has global WebSocket)
const ws = new WebSocket("ws://localhost:1");              // connection attempt starts now
console.log(ws.readyState, WebSocket.OPEN);                // 0 and 1
try {                                                       // catch errors from send
  ws.send("hi");                                            // called while CONNECTING
  console.log("sent");                                      // never printed
} catch (e) {
  console.log(e.name);                                      // InvalidStateError
}
ws.onerror = () => console.log("error event");              // fires when the connection fails
ws.onclose = () => console.log("close event");              // fires after the error
```

**A.** The output is:
```
0 1
InvalidStateError
error event
close event
```
Explanation: A new `WebSocket` starts in `CONNECTING` (state 0), not `OPEN` (state 1). Calling `send()` in that state throws an `InvalidStateError` synchronously, so `sent` is never printed. The connection then fails asynchronously, so the `error` event fires first, and the `close` event follows. The failure happens later on the event loop, which is why the handlers are attached without a problem. Browsers report the close code as 1006 (abnormal closure), and Node may report a different code, so do not depend on the number.

## [164. Canvas API Basics](../05-dom-browser/164-canvas-api-basics.md)

**Q1. What does `getContext("2d")` return?**

**A.** A `CanvasRenderingContext2D` object with methods like `fillRect`, `arc`, `drawImage`, and properties like `fillStyle`. It is the object you draw through. The canvas itself only holds the pixel buffer.

**Q2. What is the difference between the `width` attribute and CSS `width`?**

**A.** The `width` attribute (or `canvas.width`) sets the bitmap's pixel count. CSS `width` sets how big the element appears on the page. If they differ, the browser stretches or shrinks the bitmap, which causes blur. Set both, and multiply the bitmap by `devicePixelRatio`.

**Q3. Why does a canvas not keep shapes as objects?**

**A.** It is an immediate-mode API. Once a shape is drawn, only its pixels remain. To move or delete a shape, you redraw the scene from your own data. This is why the sketchpad keeps the `strokes` array.

**Q4. Why use `requestAnimationFrame` instead of `setInterval` for animation?**

**A.** `requestAnimationFrame` runs before each screen refresh, and the browser pauses it in background tabs. `setInterval` runs at a fixed time and can draw out of step with the screen, which causes stutter.

**Q5. How do you export a canvas to the server?**

**A.** Call `canvas.toDataURL("image/png")` for a Base64 string, or `canvas.toBlob()` for a Blob. Send it with `fetch`, then decode and save it on the server, as in the Express example.

**Q. Tricky interview question**

Run this in a browser page that has `<canvas id="c" width="200" height="100"></canvas>`. Paste the script into the DevTools console or place it inside a `<script>` tag.

```javascript
const c = document.getElementById("c");                    // the canvas element
const ctx = c.getContext("2d");                            // its 2D context
ctx.fillStyle = "red";                                     // set the fill colour to red
ctx.fillRect(0, 0, 50, 50);                                // paint a red square
c.width = 200;                                             // assigning width (even the same value)
console.log(ctx.fillStyle);                                // what colour is the context now?
console.log(ctx.getImageData(0, 0, 1, 1).data);            // what is the pixel at the top-left corner?
```

**A.** The output is:
```
#000000
Uint8ClampedArray(4) [0, 0, 0, 0]
```
Explanation: Assigning `canvas.width` (or `height`) resets the whole canvas. It clears the bitmap and sets every context property back to its default. `fillStyle` goes back to black (`#000000`), and the red square is gone, so the pixel at (0, 0) is fully transparent, `[0, 0, 0, 0]`. This trap is common in resize code. If you resize the canvas, you must redraw it afterwards, which is why the advanced example sets `dirty = true` inside `sizeCanvas()`.

## [165. Drag and Drop API](../05-dom-browser/165-drag-and-drop-api.md)

**Q1. Which events does the dragged element fire, and which does the target fire?**

**A.** The dragged element fires `dragstart`, `drag` (repeatedly), and `dragend`. The target fires `dragenter`, `dragover` (repeatedly), `dragleave`, and `drop`.

**Q2. Why must `dragover` call `preventDefault()`?**

**A.** By default, the browser does not allow a drop on any element. Cancelling `dragover` tells it the element accepts the drop, which then fires `drop`.

**Q3. How do you accept a file dropped from the desktop?**

**A.** Listen for `drop`, call `preventDefault()`, and read `e.dataTransfer.files`. Each item is a `File`, which is a `Blob`, so you can send it with `fetch` or read it with `FileReader`.

**Q4. Why does `e.dataTransfer.getData()` return an empty string in `dragover`?**

**A.** For security, browsers hide the data until the drop. `dragover` only exposes the types, so store the state in `dragstart` if you need it earlier.

**Q5. Does drag and drop work on touch screens?**

**A.** Modern browsers support it with pointer and touch, but HTML5 drag and drop is not always reliable on mobile. For a touch-first reorder, many teams use pointer events directly or a library that handles touch.

**Q. Tricky interview question**

This test uses only plain JavaScript, so run it with `node tricky-dnd.js`. The helper looks like it returns a new array, but it does not.

```javascript
// tricky-dnd.js — run with: node tricky-dnd.js
function moveItem(list, from, to) {                        // a helper that moves an item
  const [item] = list.splice(from, 1);                     // removes the item from the ARRAY PASSED IN
  list.splice(to, 0, item);                                // inserts it back into the same array
  return list;                                             // returns the same array object
}

const original = ["A", "B", "C", "D"];                     // the menu before the drop
const result = moveItem(original, 0, 2);                   // move "A" to index 2
console.log(result);                                       // what is printed?
console.log(original);                                     // and what about this one?
console.log(result === original);                          // are they the same object?
```

**A.** The output is:
```
[ 'B', 'C', 'A', 'D' ]
[ 'B', 'C', 'A', 'D' ]
true
```
Explanation: `splice` changes the array in place. `splice(0, 1)` removes "A", leaving `["B", "C", "D"]`. Then `splice(2, 0, "A")` inserts "A" at index 2, giving `["B", "C", "A", "D"]`. The function returns the same array object, so `original` is changed too, and `result === original` is `true`. The advanced example avoids this by calling `list.slice()` first. In React or any state-based UI, mutating state in place is a bug, because the UI may not re-render.
