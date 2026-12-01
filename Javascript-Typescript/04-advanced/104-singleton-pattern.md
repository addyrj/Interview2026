# 104. Singleton Pattern

A singleton shares one instance in a specific runtime scope. Avoid assuming that a module instance is shared across workers or processes.

## Try it

```javascript
const getCounter = (() => { const state = { count: 0 }; return () => state; })(); console.log(getCounter() === getCounter()); // true
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
