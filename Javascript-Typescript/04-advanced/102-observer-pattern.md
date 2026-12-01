# 102. Observer Pattern

An observer subscribes to changes and can unsubscribe. Define how a publisher handles failures and reentrant modifications.

## Try it

```javascript
const listeners = new Set(); const receive = value => console.log(value); listeners.add(receive); for (const fn of listeners) fn(3); listeners.delete(receive); // 3
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
