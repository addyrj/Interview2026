# 49. new Keyword — How it Works

new creates a receiver, sets its prototype, invokes the constructor, and uses an explicitly returned object if provided.

## Try it

```javascript
function Box() { this.value = 1; return { value: 2 }; } console.log(new Box().value); // 2
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
