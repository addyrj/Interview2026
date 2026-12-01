# 51. Static Methods + Properties

Static members belong to the class constructor. A factory for parsing input often fits as a static method.

## Try it

```javascript
class Box { static from(text) { return new Box(Number(text)); } constructor(value) { this.value = value; } } console.log(Box.from("8").value); // 8
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
