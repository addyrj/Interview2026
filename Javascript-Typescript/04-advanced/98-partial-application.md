# 98. Partial Application

Partial application fixes some arguments while leaving the remaining arguments for a later call.

## Try it

```javascript
const withPrefix = (prefix, text) => prefix + text; const warn = withPrefix.bind(null, "WARN "); console.log(warn("timeout")); // WARN timeout
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
