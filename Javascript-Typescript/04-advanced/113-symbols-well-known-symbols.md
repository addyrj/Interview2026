# 113. Symbols + Well-Known Symbols

Well-known symbols provide hooks used by language operations. Symbol.iterator supplies iteration behavior.

## Try it

```javascript
const obj = { *[Symbol.iterator]() { yield "a"; } }; console.log([...obj].join(",")); // a
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
