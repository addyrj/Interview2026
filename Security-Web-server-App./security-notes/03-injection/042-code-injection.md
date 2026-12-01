# 042. Code Injection

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

Code injection occurs when an application evaluates untrusted input as program code.

**हिंदी में** · अनजान इनपुट को program code की तरह evaluate करना code injection का जोखिम है।

## ⚠️ Threat scenario

A configurable calculator can grant more authority than intended if it passes expressions to a general evaluator.

## 🛡️ Prevention checklist

- [ ] Use a parser for the supported grammar.
- [ ] Enforce size and operation limits.
- [ ] Reject constructs outside the contract.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**What would you use for configurable arithmetic?**

Use a narrow expression grammar without arbitrary executable code or ambient authority.

## 🚨 Red flag

A user-facing field is sent directly to eval.

## ➡️ Next topic

043 · OS Command Injection

[Reference](https://cheatsheetseries.owasp.org/)
