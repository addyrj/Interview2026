# 039. Header Injection

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

Header safety requires fixed names and validated values through libraries that enforce HTTP syntax.

**हिंदी में** · HTTP headers में तय नाम और सत्यापित मान इस्तेमाल करें।

## ⚠️ Threat scenario

A response helper may give a request value authority over HTTP metadata beyond its intended field.

## 🛡️ Prevention checklist

- [ ] Use the framework header API.
- [ ] Reject invalid values.
- [ ] Avoid forwarding arbitrary upstream headers.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**What should a validation test prove?**

An invalid value is rejected and the client receives no unexpected header.

## 🚨 Red flag

HTTP headers are built by concatenating raw response text.

## ➡️ Next topic

040 · Path Traversal Attack

[Reference](https://cheatsheetseries.owasp.org/)
