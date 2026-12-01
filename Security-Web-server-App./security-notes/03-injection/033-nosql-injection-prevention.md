# 033. NoSQL Injection Prevention

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

Construct MongoDB filters from typed primitives and fixed field names, under a scoped database role.

**हिंदी में** · MongoDB फ़िल्टर केवल सत्यापित मान और तय फ़ील्ड से बनाएँ।

## ⚠️ Threat scenario

A top-level schema can still allow nested objects in fields that were intended as strings.

## 🛡️ Prevention checklist

- [ ] Validate nested types.
- [ ] Assemble filters explicitly.
- [ ] Add negative fixtures for arrays, objects, and unknown fields.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**What should a search endpoint return for an invalid filter shape?**

Return a controlled validation error before invoking the database.

## 🚨 Red flag

The client can choose arbitrary filter structure.

## ➡️ Next topic

034 · Command Injection

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/NoSQL_Security_Cheat_Sheet.html)
