# 022. A07 — Auth Failures

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

Identification and authentication failures permit identity misuse through weak sign-in, session handling or recovery.

**हिंदी में** · कमज़ोर लॉगिन, सत्र या रिकवरी से किसी और की पहचान का गलत इस्तेमाल हो सकता है।

## ⚠️ Threat scenario

An account reset flow can become the weakest entry point when it issues reusable or overly long-lived links.

## 🛡️ Prevention checklist

- [ ] Use strong verification.
- [ ] Expire and consume reset tokens once.
- [ ] Test recovery and account state changes.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**Why cover recovery in the authentication threat model?**

Recovery can grant the same account access as sign-in and often depends on a different proof of identity.

## 🚨 Red flag

A used password reset link still works.

## ➡️ Next topic

023 · A08 — Software + Data Integrity

[Reference](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
