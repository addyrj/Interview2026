# 37. Hoisting (var, let, const, function)

Function declarations are available before their textual position. A var binding starts as undefined, while let and const begin uninitialized.

## Try it

```javascript
console.log(value, ready()); var value = 2; function ready() { return 1; } // undefined 1
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
