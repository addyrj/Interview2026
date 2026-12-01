# 62. Garbage Collection

Garbage collection concerns reachability. An unreachable cycle can be collected, and collection timing is implementation-dependent.

## Try it

```javascript
let a = {}; a.self = a; a = null; console.log(a); // null; collection is deliberately unobserved
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
