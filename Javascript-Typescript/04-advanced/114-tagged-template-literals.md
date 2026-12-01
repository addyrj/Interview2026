# 114. Tagged Template Literals

A tagged template passes literal parts and interpolated values separately. The tag decides how to combine or validate them.

## Try it

```javascript
function tag(parts, value) { return parts[0] + "[" + value + "]" + parts[1]; } console.log(tag`Hi ${5}!`); // Hi [5]!
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
