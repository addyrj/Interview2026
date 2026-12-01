# 115. Regular Expressions (RegEx)

Regular expressions match patterns. Global or sticky regexes maintain lastIndex, so reusing them can change the next result.

## Try it

```javascript
const re = /a/g; console.log(re.test("a"), re.test("a")); // true false
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
