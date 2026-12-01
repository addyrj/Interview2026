# 043. OS Command Injection

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

Operating-system execution needs explicit control of the program interface and its environment.

**हिंदी में** · OS program चलाते समय interface, environment और permissions तय रखें।

## ⚠️ Threat scenario

A processing worker may inherit production credentials even though its task only needs a temporary directory.

## 🛡️ Prevention checklist

- [ ] Run a fixed program under a scoped identity.
- [ ] Pass only required environment values.
- [ ] Contain file and network access.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**Why review the subprocess environment?**

Inherited credentials and search paths can expand the effects beyond intended input and output.

## 🚨 Red flag

Workers inherit secrets unrelated to their task.

## ➡️ Next topic

044 · Log Injection

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.html)
