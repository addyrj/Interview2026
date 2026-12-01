# 52. Getters + Setters

Accessors run code on property read or assignment. Keep a different backing key to avoid recursive access.

## Try it

```javascript
const item = { raw: 0, get amount() { return this.raw; }, set amount(x) { this.raw = Math.max(0, x); } }; item.amount = -2; console.log(item.amount); // 0
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
