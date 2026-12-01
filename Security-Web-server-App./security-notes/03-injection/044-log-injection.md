# 044. Log Injection

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

Log injection can make user-controlled text look like a separate event or misleading metadata.

**हिंदी में** · यूज़र का टेक्स्ट असली लॉग घटना जैसा दिखे तो उसे log injection का जोखिम कहते हैं।

## ⚠️ Threat scenario

A line-oriented log made from concatenated text can blur the event boundary.

## 🛡️ Prevention checklist

- [ ] Use structured events and controlled field names.
- [ ] Encode message values.
- [ ] Redact sensitive details.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**What should a log format test assert?**

One request produces one correctly parsed event with the expected fields.

## 🚨 Red flag

Raw user text controls the entire audit line.

## ➡️ Next topic

045 · Email Injection

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
