# 105. ES Modules (import/export)

ES module imports and exports are statically declared and imported names can reflect changes to exported bindings.

## Try it

`counter.mjs`

```javascript
export let count = 0;
export function increment() {
  count += 1;
}
```

`main.mjs`

```javascript
import { count, increment } from "./counter.mjs";
increment();
console.log(count); // 1
```

[Node.js package and module documentation](https://nodejs.org/api/packages.html)
