# 60. Logical Assignment Operators (&&=, ||=, ??=)

Logical assignment conditionally evaluates and assigns the right side, evaluating the assignment target only once.

## Try it

```javascript
let a = 0, b = null, c = 2; a ||= 5; b ??= 6; c &&= 7; console.log(a, b, c); // 5 6 7
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
