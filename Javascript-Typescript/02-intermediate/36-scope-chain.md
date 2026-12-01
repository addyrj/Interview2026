# 36. Scope Chain

Identifier lookup follows lexical parents until it finds a binding; a caller's local scope is outside that chain.

## Try it

```javascript
const x = 1; function read() { return x; } function caller() { const x = 2; return read(); } console.log(caller()); // 1
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
