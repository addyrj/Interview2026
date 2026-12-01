# 031. SQL Injection in PostgreSQL

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

PostgreSQL positional placeholders let clients bind values independently from statement text.

**हिंदी में** · PostgreSQL के positional placeholders में मान query से अलग भेजें।

## ⚠️ Threat scenario

Dynamic identifiers still need policy even when every filter value is bound.

## 🛡️ Prevention checklist

- [ ] Pass text and values separately.
- [ ] Allowlist structural options.
- [ ] Scope the database role to required tables.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**How should optional filtering work?**

Build fixed permitted clauses and bind each selected value in the resulting parameter list.

## 🚨 Red flag

User-selected columns appear directly in the generated statement.

## ➡️ Next topic

032 · NoSQL Injection (MongoDB)

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)
