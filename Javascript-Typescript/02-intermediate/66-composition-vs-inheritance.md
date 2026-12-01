# 66. Composition vs Inheritance

Composition assembles capabilities from smaller units. Keep inheritance for relationships with stable substitutability.

## Try it

```javascript
const report = (read, format) => () => format(read()); console.log(report(() => 3, n => "Count " + n)()); // Count 3
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
