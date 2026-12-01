# 94. Closure + Execution Context Together

A returned function can retain lexical state after its creator's call returns. The original call frame need not remain on the synchronous stack.

## Try it

```javascript
function make() { let n = 1; return () => ++n; } const next = make(); console.log(next(), next()); // 2 3
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
