# 63. Memory Leaks — How to Avoid

Leaks often come from long-lived references in listeners, timers, and caches. Pair setup with cleanup and compare retained objects across repeated operations.

## Try it

```javascript
const target = new EventTarget(); let calls = 0; const run = () => calls++; target.addEventListener("ping", run); target.removeEventListener("ping", run); target.dispatchEvent(new Event("ping")); console.log(calls); // 0
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
