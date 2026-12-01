# 020. A05 — Security Misconfiguration

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

Security misconfiguration is an unsafe deployed setting or default, including unnecessary access and features.

**हिंदी में** · गलत डिप्लॉयमेंट सेटिंग, खुली सुविधाएँ या असुरक्षित डिफ़ॉल्ट मिसकॉन्फ़िगरेशन हैं।

## ⚠️ Threat scenario

A production environment can accidentally expose documentation or debug errors intended for development.

## 🛡️ Prevention checklist

- [ ] Declare environment configuration in reviewable form.
- [ ] Disable unused interfaces.
- [ ] Smoke-test the externally reachable deployment.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**Why might a source review miss this issue?**

Live deployment values, proxies and environment overrides can differ from the checked-in defaults.

## 🚨 Red flag

Verbose exception pages appear in a production response.

## ➡️ Next topic

021 · A06 — Vulnerable Components

[Reference](https://cheatsheetseries.owasp.org/)
