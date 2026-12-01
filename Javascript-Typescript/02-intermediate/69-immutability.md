# 69. Immutability

An immutable update copies branches that change and can retain unaffected references. Object spread is shallow.

## Try it

```javascript
const before = { user: { name: "A" }, flags: [] }; const after = { ...before, user: { ...before.user, name: "B" } }; console.log(before.user.name, after.user.name, before.flags === after.flags); // A B true
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
