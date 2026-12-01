# 57. WeakMap + WeakSet

Weak collections are suitable for metadata that should follow an object's lifetime. Their entries cannot be enumerated.

## Try it

```javascript
const item = {}; const info = new WeakMap([[item, "seen"]]); console.log(info.get(item)); // seen
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
