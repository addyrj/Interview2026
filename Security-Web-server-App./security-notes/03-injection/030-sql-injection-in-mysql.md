# 030. SQL Injection in MySQL

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

For MySQL, use the driver's prepared statement interface and pass values in placeholder order.

**हिंदी में** · MySQL में prepared statement और उसका मान अलग भेजें।

## ⚠️ Threat scenario

Manual quoting is fragile across types, encodings, and driver behavior.

## 🛡️ Prevention checklist

- [ ] Use the driver's execute API.
- [ ] Map structural options separately.
- [ ] Exercise apostrophes and Unicode as ordinary values.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**How do you verify placeholder ordering?**

Add a fixture where swapping two differently typed values changes the result or fails.

## 🚨 Red flag

The application manually adds quotes around SQL parameters.

## ➡️ Next topic

031 · SQL Injection in PostgreSQL

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)
