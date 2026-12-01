# 93. Variable Environment + Lexical Environment

Lexical resolution tracks block bindings and their enclosing scopes. var targets its applicable function or script environment rather than an ordinary block.

## Try it

```javascript
function run() { { var a = 1; let b = 2; } return [a, typeof b]; } console.log(run().join(",")); // 1,undefined
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
