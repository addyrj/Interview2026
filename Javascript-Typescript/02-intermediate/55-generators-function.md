# 55. Generators (function*)

A generator executes up to each yield, preserving its suspended state until iteration continues.

## Try it

```javascript
function* steps() { yield 1; yield 2; } console.log([...steps()].join(",")); // 1,2
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
