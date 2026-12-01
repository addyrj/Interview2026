# 38. Temporal Dead Zone (TDZ)

The temporal dead zone lasts from scope entry until a lexical declaration initializes its binding. Even typeof throws when applied to that binding.

## Try it

```javascript
{ try { console.log(typeof value); } catch (error) { console.log(error.name); } let value = 2; } // ReferenceError
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
