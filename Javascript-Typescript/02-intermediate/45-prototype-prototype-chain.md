# 45. Prototype + Prototype Chain

Property lookup walks an object's prototype chain when the object has no matching own property.

## Try it

```javascript
const child = Object.create({ kind: "base" }); console.log(child.kind, Object.hasOwn(child, "kind")); // base false
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
