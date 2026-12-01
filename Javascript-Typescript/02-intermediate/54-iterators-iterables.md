# 54. Iterators + Iterables

An iterable supplies an iterator through Symbol.iterator. Iterator next results contain a value and done state.

## Try it

```javascript
const values = [4, 5][Symbol.iterator](); console.log(values.next().value, values.next().value, values.next().done); // 4 5 true
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
