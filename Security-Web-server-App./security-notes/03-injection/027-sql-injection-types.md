# 027. SQL Injection Types

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

SQL injection is one boundary failure. Classic cases surface database output, while blind cases expose indirect behavioral signals.

**हिंदी में** · SQL इंजेक्शन का मूल कारण डेटा को SQL निर्देश समझना है।

## ⚠️ Threat scenario

Even when an application hides database errors, unsafe query construction leaves behavior dependent on untrusted input.

## 🛡️ Prevention checklist

- [ ] Bind every value.
- [ ] Standardize outward errors.
- [ ] Test that query text stays constant across inputs.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**Do generic errors resolve SQL injection?**

They reduce information disclosure. Parameter binding fixes the instruction boundary.

## 🚨 Red flag

Queries use formatting or concatenation for request values.

## ➡️ Next topic

028 · SQL Injection — How to Prevent

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)
