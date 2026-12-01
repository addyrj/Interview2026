# 106. CommonJS (require/module.exports)

CommonJS exports through module.exports and consumers load with require. Reassigning the local exports alias alone leaves module.exports unchanged.

## Try it

`answer.cjs`

```javascript
module.exports = { answer: 42 };
```

`main.cjs`

```javascript
const { answer } = require("./answer.cjs");
console.log(answer); // 42
```

[Node.js package and module documentation](https://nodejs.org/api/packages.html)
