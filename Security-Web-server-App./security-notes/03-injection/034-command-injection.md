# 034. Command Injection

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

Command injection risk appears when user input influences an operating-system command beyond a defined argument policy.

**हिंदी में** · यूज़र इनपुट ऑपरेटिंग सिस्टम कमांड की तय सीमा बदल सके तो जोखिम है।

## ⚠️ Threat scenario

A document service may accept more control over a processing program than its feature requires.

## 🛡️ Prevention checklist

- [ ] Prefer a library API.
- [ ] Use a fixed executable when a subprocess is necessary.
- [ ] Validate every argument against the application contract.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**Does disabling the shell remove all subprocess risks?**

It removes shell parsing. The target executable can still interpret options or file paths, so argument policy is still required.

## 🚨 Red flag

A request controls the command string passed to a subprocess.

## ➡️ Next topic

035 · Command Injection Prevention

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.html)
