# 50. Inheritance with Classes (extends, super)

A derived constructor calls super before using this. super.method invokes the parent method with the current receiver.

## Try it

```javascript
class Base { read() { return 2; } } class Derived extends Base { read() { return super.read() + 1; } } console.log(new Derived().read()); // 3
```

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
