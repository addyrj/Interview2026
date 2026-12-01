# 43. this in Arrow vs Regular Function

An arrow function has lexical this. An ordinary nested function uses the receiver supplied by its own call.

## Try it

```javascript
const obj = { value: 3, make() { return () => this.value; } }; console.log(obj.make().call({ value: 9 })); // 3
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
