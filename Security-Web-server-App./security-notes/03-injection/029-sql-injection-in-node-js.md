# 029. SQL Injection in Node.js

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

A Node.js database driver can pass SQL text and parameters separately.

**हिंदी में** · Node.js ड्राइवर को SQL टेक्स्ट और पैरामीटर अलग दें।

## ⚠️ Threat scenario

Express validation can succeed while a later repository interpolates the validated string into SQL.

## 🛡️ Prevention checklist

- [ ] Validate the route DTO.
- [ ] Bind values in the repository.
- [ ] Test the query object passed to the driver.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**Where should tenant ID come from?**

Use the verified principal or authorized context, then bind it along with the resource ID.

## 🚨 Red flag

The repository interpolates controller input into SQL.

## ➡️ Next topic

030 · SQL Injection in MySQL

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)
