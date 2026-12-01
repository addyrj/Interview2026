# 61. Short Circuit Evaluation

Logical operators return selected operands. Short-circuiting can skip an expression with side effects.

## Try it

```javascript
let calls = 0; const run = () => ++calls; console.log(false && run(), "ok" || run(), calls); // false ok 0
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
