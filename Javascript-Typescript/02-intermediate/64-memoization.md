# 64. Memoization

Memoization reuses a result for an equivalent input. Choose a sound cache key and a bounded retention policy for long-lived services.

## Try it

```javascript
const cache = new Map(); function square(n) { if (!cache.has(n)) cache.set(n, n * n); return cache.get(n); } console.log(square(4), square(4), cache.size); // 16 16 1
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
