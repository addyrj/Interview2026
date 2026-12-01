# 47. Class Syntax (ES6)

Classes describe construction and prototype methods. A method declared in the class body is shared by instances.

## Try it

```javascript
class Box { constructor(value) { this.value = value; } read() { return this.value; } } console.log(new Box(5).read(), new Box(1).read === new Box(2).read); // 5 true
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
