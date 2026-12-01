# 41. IIFE (Immediately Invoked Function Expression)

An immediately invoked function expression runs once at its definition site and can isolate setup bindings.

## Try it

```javascript
const value = (() => { const base = 2; return base ** 3; })(); console.log(value); // 8
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
