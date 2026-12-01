# 44. call, apply, bind

call and apply invoke immediately. bind produces a new function with an assigned receiver and optional leading arguments.

## Try it

```javascript
function sum(a, b) { return this.base + a + b; } const obj = { base: 1 }; console.log(sum.call(obj, 2, 3), sum.apply(obj, [2, 3]), sum.bind(obj, 2)(3)); // 6 6 6
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
