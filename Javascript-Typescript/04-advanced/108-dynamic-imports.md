# 108. Dynamic Imports

import() returns a promise for a module namespace. Load optional functionality at the point it is needed and handle fetch or evaluation errors.

## Try it

```javascript
Promise.all([import("data:text/javascript,export default 42")]).then(([module]) => console.log(module.default)); // 42 in Node
```

[Node.js package and module documentation](https://nodejs.org/api/packages.html)
