# 68. Side Effects

A side effect is an observable interaction beyond returning a value, such as mutation or I/O. Isolate effects from calculations where practical.

## Try it

```javascript
const save = (record, write) => write(record.id); const writes = []; save({ id: 7 }, id => writes.push(id)); console.log(writes.join(",")); // 7
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
