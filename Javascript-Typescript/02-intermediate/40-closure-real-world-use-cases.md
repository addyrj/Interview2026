# 40. Closure — Real World Use Cases

Closures let a callback retain configuration or private state. An attached callback can also retain large objects for as long as it stays registered.

## Try it

```javascript
const makeFormatter = prefix => value => prefix + value; console.log(makeFormatter("ID-")(7)); // ID-7
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
