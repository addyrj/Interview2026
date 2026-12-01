# 021. A06 — Vulnerable Components

**Risk level** · High when the affected path exposes sensitive data or privileged actions.

## 🔵 Simple definition

Vulnerable components include direct or transitive packages and base images with applicable security findings.

**हिंदी में** · असुरक्षित निर्भरता सीधे जोड़ी गई लाइब्रेरी, उसकी निर्भरता या बेस इमेज में हो सकती है।

## ⚠️ Threat scenario

A runtime image may still contain a vulnerable package even after the source manifest has been edited.

## 💀 Real-world incident

The FTC’s Equifax settlement summary connects the 2017 breach to a failure to take reasonable security steps. Use the case to discuss how a known weakness and its fix are tracked across installed components. [FTC Equifax settlement](https://www.ftc.gov/enforcement/refunds/equifax-data-breach-settlement)

## 🛡️ Prevention checklist

- [ ] Inventory the shipped artifact.
- [ ] Confirm affected versions.
- [ ] Rebuild and verify the deployed digest after remediation.

## 🟠 Implementation in your stack

For an Express or NestJS service, turn the checklist into a staging acceptance test. Keep enforcement in the API, data layer, or deployment policy that owns the boundary.

## ⚫ Interview question and answer

**Why inspect the deployed image as well as the manifest?**

The image may contain transitive dependencies, OS packages and an older build than the manifest suggests.

## 🚨 Red flag

A finding was closed after a source change without checking the replacement artifact.

## ➡️ Next topic

022 · A07 — Auth Failures

[Reference](https://cheatsheetseries.owasp.org/)
