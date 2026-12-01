# 91. Execution Context

An execution context is the runtime setting for evaluating code. Synchronous calls push frames and returning removes them.

## Try it

```javascript
function outer() { return inner() + 1; } function inner() { return 4; } console.log(outer()); // 5
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
