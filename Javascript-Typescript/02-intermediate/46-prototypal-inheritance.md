# 46. Prototypal Inheritance

Objects can delegate behavior to a prototype and shadow inherited data with their own properties.

## Try it

```javascript
const base = { name: "base", read() { return this.name; } }; const child = Object.create(base); child.name = "child"; console.log(child.read()); // child
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
