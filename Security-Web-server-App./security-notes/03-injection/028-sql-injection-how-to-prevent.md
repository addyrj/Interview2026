# 028. SQL Injection — How to Prevent

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

Parameterization separates SQL structure from values. A fixed allowlist handles structural choices such as supported sort fields.

**हिंदी में** · पैरामीटर से SQL का ढाँचा और मान अलग रखें।

## ⚠️ Threat scenario

A safe equality filter can coexist with an unsafe dynamic sort expression.

## 🛡️ Prevention checklist

- [ ] Use bind variables for values.
- [ ] Map sort choices to trusted constants.
- [ ] Verify the database role cannot perform unrelated writes.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**Can you bind a column name as an ordinary value?**

Usually no. Resolve the user's choice through an allowlist of server-defined identifiers.

## 🚨 Red flag

A query builder accepts raw request strings as SQL fragments.

## ➡️ Next topic

029 · SQL Injection in Node.js

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)
