# 39. Closures — Complete Guide

A closure retains access to lexical bindings after the function that created it returns. Separate factory calls create separate state.

## Try it

```javascript
function counter() { let count = 0; return () => ++count; } const a = counter(), b = counter(); console.log(a(), a(), b()); // 1 2 1
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
