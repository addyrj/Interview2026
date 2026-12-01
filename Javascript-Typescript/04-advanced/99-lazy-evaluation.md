# 99. Lazy Evaluation

Lazy evaluation postpones work until consumption. Generators let callers stop early.

## Try it

```javascript
function* numbers() { yield 1; throw Error("second step"); } console.log(numbers().next().value); // 1
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
