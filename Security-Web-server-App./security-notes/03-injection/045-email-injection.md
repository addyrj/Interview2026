# 045. Email Injection

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

An email service should separate message bodies from the envelope and header metadata.

**हिंदी में** · ईमेल body, recipient और headers की सीमाएँ अलग रखें।

## ⚠️ Threat scenario

A contact form can give callers unintended control of recipients or message metadata.

## 🛡️ Prevention checklist

- [ ] Use a structured mail API.
- [ ] Fix destination and sender policy on the server.
- [ ] Validate any reply address and test recorded recipients.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**How do you test the feature offline?**

Use a capture transport and assert recipient and sender metadata for honest and invalid fixture inputs.

## 🚨 Red flag

The client supplies arbitrary mail headers or envelope recipients.

## ➡️ Next topic

046 · XSS — What + How it Works

[Reference](https://cheatsheetseries.owasp.org/)
