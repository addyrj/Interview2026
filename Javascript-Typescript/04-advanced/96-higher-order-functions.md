# 96. Higher Order Functions

A higher-order function accepts or returns a function. This lets callers supply behavior without copying traversal logic.

## Try it

```javascript
const transform = (values, fn) => values.map(fn); console.log(transform([2, 3], n => n * n).join(",")); // 4,9
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
