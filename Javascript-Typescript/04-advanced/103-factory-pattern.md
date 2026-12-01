# 103. Factory Pattern

A factory centralizes object creation and can select an implementation from configuration.

## Try it

```javascript
function makeWriter(prefix) { return { format: text => prefix + text }; } console.log(makeWriter("LOG ").format("ready")); // LOG ready
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
