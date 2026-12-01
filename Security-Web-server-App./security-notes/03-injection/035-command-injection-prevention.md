# 035. Command Injection Prevention

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

Reduce subprocess authority by separating executable, arguments, working directory, privileges and runtime limits.

**हिंदी में** · Subprocess में program, arguments, permissions और timeout अलग नियंत्रित करें।

## ⚠️ Threat scenario

Even a fixed program can perform unintended work when given unconstrained options or paths.

## 🛡️ Prevention checklist

- [ ] Use a fixed argument model.
- [ ] Run under a restricted identity.
- [ ] Set deadline and output limits.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**What should a subprocess negative test assert?**

Verify an invalid argument is rejected before the process starts and a timeout is reported explicitly.

## 🚨 Red flag

User-controlled options flow directly into the process invocation.

## ➡️ Next topic

036 · LDAP Injection

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.html)
