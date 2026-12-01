# 107. ES Modules vs CommonJS

ESM and CommonJS expose different loader and interop rules. Make package type or file extensions explicit when crossing the boundary.

## Try it

`answer.cjs`

```javascript
module.exports = { answer: 42 };
```

`main.mjs`

```javascript
import answer from "./answer.cjs";
console.log(answer.answer); // 42
```

[Node.js package and module documentation](https://nodejs.org/api/packages.html)
