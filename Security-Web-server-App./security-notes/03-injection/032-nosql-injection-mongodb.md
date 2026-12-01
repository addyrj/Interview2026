# 032. NoSQL Injection (MongoDB)

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

NoSQL injection can occur when an application accepts arbitrary query objects rather than a narrow input contract.

**हिंदी में** · NoSQL में अनियंत्रित query object स्वीकार करने से जोखिम आता है।

## ⚠️ Threat scenario

A login handler expecting strings may pass a structured client value directly to a database filter.

## 🛡️ Prevention checklist

- [ ] Require primitive types.
- [ ] Construct the filter on the server.
- [ ] Reject unknown object shapes.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**Will a JSON parser alone enforce a string field?**

No. Parsing checks JSON syntax. A schema or explicit validation must enforce field types.

## 🚨 Red flag

HTTP request objects are passed directly as database filters.

## ➡️ Next topic

033 · NoSQL Injection Prevention

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/NoSQL_Security_Cheat_Sheet.html)
