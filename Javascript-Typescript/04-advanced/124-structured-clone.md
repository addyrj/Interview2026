# 124. Structured Clone

structuredClone supports many built-in types and cyclic graphs. Functions and some host objects cannot be cloned.

## Try it

```javascript
const a = { date: new Date(0) }; a.self = a; const b = structuredClone(a); console.log(b.self === b, b.date instanceof Date); // true true
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
