# 122. Stack Overflow

Deep recursion can exceed the engine's stack limit. An iterative algorithm can keep work in an explicit data structure.

## Try it

```javascript
const stack = [3]; let count = 0; while (stack.length) { const n = stack.pop(); count++; if (n > 0) stack.push(n - 1); } console.log(count); // 4
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
