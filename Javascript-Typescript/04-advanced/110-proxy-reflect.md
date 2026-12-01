# 110. Proxy + Reflect

Proxy intercepts object operations. Reflect can delegate to the default operation while preserving the receiver and respecting invariants.

## Try it

```javascript
const obj = new Proxy({ x: 1 }, { get(target, key, receiver) { return Reflect.get(target, key, receiver); } }); console.log(obj.x); // 1
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
