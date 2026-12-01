# 023. A08 — Software + Data Integrity

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

Integrity controls establish that software artifacts and sensitive data came from an approved source and remain trustworthy.

**हिंदी में** · अखंडता नियंत्रण जाँचते हैं कि आर्टिफैक्ट और संवेदनशील डेटा स्वीकृत स्रोत से आए और बदले न गए हों।

## ⚠️ Threat scenario

Deploying an artifact identified only by a mutable tag permits unexpected code to replace the reviewed artifact.

## 🛡️ Prevention checklist

- [ ] Pin immutable identities.
- [ ] Verify provenance and signer policy.
- [ ] Gate promotion on verification.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**What does a digest prove by itself?**

It identifies bytes. Trusted signing and provenance help establish who built them and from what approved inputs.

## 🚨 Red flag

The deployment rebuilds from an unreviewed source or pulls a mutable tag without verification.

## ➡️ Next topic

024 · A09 — Logging + Monitoring Failures

[Reference](https://cheatsheetseries.owasp.org/)
