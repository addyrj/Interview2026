# 100. Design Patterns in JavaScript

A design pattern gives a recurring collaboration a name. Choose a pattern based on the change or dependency it helps isolate.

## Try it

```javascript
const format = (value, strategy) => strategy(value); console.log(format(4, value => String(value * 2))); // 8
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
