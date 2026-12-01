# 53. Symbols

Symbol creates unique keys, and its description is for debugging. Symbols can still be discovered through reflection.

## Try it

```javascript
const key = Symbol("id"); const item = { [key]: 5 }; console.log(Symbol("id") === key, Object.getOwnPropertySymbols(item).length); // false 1
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
