# 101. Module Pattern

The module pattern exposes a public interface over private state. ES modules provide file-scoped bindings for the same design goal.

## Try it

```javascript
const counter = (() => { let n = 0; return { increment: () => ++n }; })(); console.log(counter.increment(), counter.n); // 1 undefined
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
