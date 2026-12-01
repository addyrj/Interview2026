# 112. Property Descriptors

Data descriptors describe value and writability. Accessor descriptors describe getters and setters. Both can specify configurability and enumerability.

## Try it

```javascript
const d = Object.getOwnPropertyDescriptor({ value: 1 }, "value"); console.log(d.writable, d.enumerable, d.configurable); // true true true
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
