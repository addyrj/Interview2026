# 56. Map + Set

Map uses keys of any type, and Set stores unique values. Objects compare by identity as keys.

## Try it

```javascript
const key = {}; const map = new Map([[key, 1]]); console.log(map.get({}), new Set([1, 1, 2]).size); // undefined 2
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
