# 92. Creation Phase vs Execution Phase

Entering a scope establishes bindings before statements run. Declaration kinds differ in when initialization occurs.

## Try it

```javascript
console.log(typeof a); var a = 1; try { console.log(typeof b); } catch (e) { console.log(e.name); } let b = 2; // undefined; ReferenceError
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
