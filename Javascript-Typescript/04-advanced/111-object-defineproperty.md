# 111. Object.defineProperty

Object.defineProperty configures a property's value or accessors and its flags. Omitted descriptor flags default to false on new properties.

## Try it

```javascript
const obj = {}; Object.defineProperty(obj, "id", { value: 7 }); console.log(obj.id, Object.keys(obj).length); // 7 0
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
