# 58. Optional Chaining (?.)

Optional chaining short-circuits at a nullish receiver. It leaves false, zero, and empty strings intact.

## Try it

```javascript
const item = { quantity: 0 }; console.log(item?.quantity, item.missing?.length); // 0 undefined
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
