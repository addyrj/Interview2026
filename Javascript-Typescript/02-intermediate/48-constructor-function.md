# 48. Constructor Function

A constructor function initializes the receiver created by new. Use its prototype for methods shared among instances.

## Try it

```javascript
function Box(value) { this.value = value; } Box.prototype.read = function () { return this.value; }; console.log(new Box(5).read()); // 5
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
