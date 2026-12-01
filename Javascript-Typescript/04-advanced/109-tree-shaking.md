# 109. Tree Shaking

Tree shaking removes unused code when the bundler can establish that removal preserves behavior. Top-level effects can keep code reachable.

## Try it

Bundle a module with two named exports and measure whether an unused pure export disappears while a required initialization remains.

[MDN JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
