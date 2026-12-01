# 97. Function Composition

Composition feeds the output of one function into another. Make the order and value contract explicit.

## Try it

```javascript
const compose = (f, g) => x => f(g(x)); console.log(compose(n => n + 1, n => n * 2)(3)); // 7
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
