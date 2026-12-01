# 42. this Keyword — Complete Guide

For an ordinary function, the call form determines its receiver. Detaching a method drops its original object receiver.

## Try it

```javascript
"use strict"; const obj = { read() { return this; } }; const read = obj.read; console.log(obj.read() === obj, read()); // true undefined
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
