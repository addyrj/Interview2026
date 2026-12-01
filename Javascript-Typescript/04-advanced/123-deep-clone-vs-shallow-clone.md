# 123. Deep Clone vs Shallow Clone

A shallow clone duplicates the outer container and shares nested references. A deep clone must define supported values, graphs, and identity semantics.

## Try it

```javascript
const a = { nested: { n: 1 } }; const b = { ...a }; b.nested.n = 2; console.log(a.nested.n); // 2
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
