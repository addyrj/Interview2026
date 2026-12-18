# Authentication Q&A

## Important scenario Q&A

**Q. A password reset completes but earlier sessions remain active. How do you reason about it?**

**A.** Define revocation policy for existing sessions and refresh credentials. Test reset, concurrent session use and recovery without exposing account existence.

## [081. Secure Password Storage](../../security-notes/06-authentication/081-secure-password-storage.md)

**Q. What should you remember about Secure Password Storage?**

**A.** Use a salted adaptive password KDF and store the encoded verifier with parameters.

**Q. How would you verify the defense?**

**A.**

- Confirm existing verifier formats can be upgraded on successful authentication.

## [082. bcrypt — Complete Guide](../../security-notes/06-authentication/082-bcrypt-complete-guide.md)

**Q. What should you remember about bcrypt — Complete Guide?**

**A.** bcrypt uses an adjustable work factor and has an input-length limit to account for.

**Q. How would you verify the defense?**

**A.**

- Benchmark verification in production-like hardware and define long-password handling.

## [083. argon2 — Complete Guide](../../security-notes/06-authentication/083-argon2-complete-guide.md)

**Q. What should you remember about argon2 — Complete Guide?**

**A.** Argon2id supports configurable memory and time cost for password verification.

**Q. How would you verify the defense?**

**A.**

- Benchmark concurrency and memory consumption as well as individual latency.

## [084. bcrypt vs argon2 vs scrypt](../../security-notes/06-authentication/084-bcrypt-vs-argon2-vs-scrypt.md)

**Q. What should you remember about bcrypt vs argon2 vs scrypt?**

**A.** Compare memory cost, work factor, operational support and input contracts when selecting a KDF.

**Q. How would you verify the defense?**

**A.**

- Explain what would justify migrating existing bcrypt records to Argon2id.

## [085. Password Hashing Best Practices](../../security-notes/06-authentication/085-password-hashing-best-practices.md)

**Q. What should you remember about Password Hashing Best Practices?**

**A.** Use a supported KDF, random per-password salts, tuned parameters and a migration path.

**Q. How would you verify the defense?**

**A.**

- Verify equal fixture passwords produce different encoded verifiers.

## [086. Salting — What + Why](../../security-notes/06-authentication/086-salting-what-why.md)

**Q. What should you remember about Salting — What + Why?**

**A.** Salts are public per-record values that prevent shared precomputation across equal passwords.

**Q. How would you verify the defense?**

**A.**

- Generate two verifiers through the library and compare the stored salts.

## [087. Rainbow Table Attack](../../security-notes/06-authentication/087-rainbow-table-attack.md)

**Q. What should you remember about Rainbow Table Attack?**

**A.** Precomputed password tables lose reuse when salts are unique. Adaptive KDFs make guesses more expensive.

**Q. How would you verify the defense?**

**A.**

- Explain why a random salt complements a strong KDF.

## [088. Brute Force Attack](../../security-notes/06-authentication/088-brute-force-attack.md)

**Q. What should you remember about Brute Force Attack?**

**A.** Repeated password guesses are a risk when accounts accept unlimited authentication attempts.

**Q. How would you verify the defense?**

**A.**

- Review metrics and make failure handling uniform independent of the account's existence.

## [089. Brute Force Prevention](../../security-notes/06-authentication/089-brute-force-prevention.md)

**Q. What should you remember about Brute Force Prevention?**

**A.** Combine rate limits, adaptive checks and MFA while preserving legitimate recovery.

**Q. How would you verify the defense?**

**A.**

- Simulate repeated policy failures through an in-process test and assert throttling.

## [090. Account Lockout Strategy](../../security-notes/06-authentication/090-account-lockout-strategy.md)

**Q. What should you remember about Account Lockout Strategy?**

**A.** Lockout should balance guessing resistance with preventing outsiders from disabling legitimate accounts.

**Q. How would you verify the defense?**

**A.**

- Test progressive delays, reset behavior and protected recovery.

## [091. CAPTCHA Implementation](../../security-notes/06-authentication/091-captcha-implementation.md)

**Q. What should you remember about CAPTCHA Implementation?**

**A.** Validate a CAPTCHA response server-side and consider accessibility and trusted alternatives.

**Q. How would you verify the defense?**

**A.**

- Check expired, reused and absent fixture responses.

## [092. Rate Limiting Login Attempts](../../security-notes/06-authentication/092-rate-limiting-login-attempts.md)

**Q. What should you remember about Rate Limiting Login Attempts?**

**A.** Use shared counters and account- and source-aware throttles. Keep account existence private.

**Q. How would you verify the defense?**

**A.**

- Verify independent accounts retain capacity when one fixture account hits a limit.

## [093. Secure Session Management](../../security-notes/06-authentication/093-secure-session-management.md)

**Q. What should you remember about Secure Session Management?**

**A.** Use unpredictable session IDs, expiration and secure cookies, and rotate sessions at privilege changes.

**Q. How would you verify the defense?**

**A.**

- Verify login reissues the cookie and invalidates its prior value.

## [094. Session Fixation Attack](../../security-notes/06-authentication/094-session-fixation-attack.md)

**Q. What should you remember about Session Fixation Attack?**

**A.** Session fixation is prevented by changing the session identifier at login and other trust transitions.

**Q. How would you verify the defense?**

**A.**

- Starting with an anonymous fixture session, confirm its ID cannot access the authenticated session.

## [095. Session Hijacking](../../security-notes/06-authentication/095-session-hijacking.md)

**Q. What should you remember about Session Hijacking?**

**A.** Limit session theft impact with protected transport, safe storage, short lifetimes and revocation.

**Q. How would you verify the defense?**

**A.**

- Verify a revoked fixture session cannot be reused after logout.

## [096. Session Security Best Practices](../../security-notes/06-authentication/096-session-security-best-practices.md)

**Q. What should you remember about Session Security Best Practices?**

**A.** Define idle and absolute expiry, rotation and server-side invalidation behavior.

**Q. How would you verify the defense?**

**A.**

- Exercise logout, password change and expiry across concurrent sessions.

## [097. JWT Security — Vulnerabilities + Best Practices](../../security-notes/06-authentication/097-jwt-security.md)

**Q. What should you remember about JWT Security — Vulnerabilities + Best Practices?**

**A.** Verify the signature, approved algorithm, issuer, audience and time claims. Give tokens short lifetimes and plan key rotation.

## [098. JWT Common Vulnerabilities](../../security-notes/06-authentication/098-jwt-common-vulnerabilities.md)

**Q. What should you remember about JWT Common Vulnerabilities?**

**A.** JWT acceptance depends on signature, trusted keys, algorithm and claim policy.

**Q. How would you verify the defense?**

**A.**

- Include rejected fixtures for invalid signature, expired token and incorrect audience.

## [099. JWT Algorithm Confusion (alg:none)](../../security-notes/06-authentication/099-jwt-algorithm-confusion-alg-none.md)

**Q. What should you remember about JWT Algorithm Confusion (alg:none)?**

**A.** Pin accepted algorithms and keys to issuer policy. Token headers do not choose the verification policy.

**Q. How would you verify the defense?**

**A.**

- Confirm unsigned and unsupported-algorithm tokens are rejected by the verifier.

## [100. JWT Secret Key Best Practices](../../security-notes/06-authentication/100-jwt-secret-key-best-practices.md)

**Q. What should you remember about JWT Secret Key Best Practices?**

**A.** Keep signing keys in managed storage with restricted access and an overlap plan for rotation.

**Q. How would you verify the defense?**

**A.**

- Validate old and new signing keys during a staged transition and retire the old key afterward.

## [101. JWT Expiry + Refresh Strategy](../../security-notes/06-authentication/101-jwt-expiry-refresh-strategy.md)

**Q. What should you remember about JWT Expiry + Refresh Strategy?**

**A.** Use bounded access-token lifetimes and define how a refresh is authorized, rotated and rejected.

**Q. How would you verify the defense?**

**A.**

- Test expiry and ensure a refresh cannot widen privileges.

## [102. JWT Revocation Strategies](../../security-notes/06-authentication/102-jwt-revocation-strategies.md)

**Q. What should you remember about JWT Revocation Strategies?**

**A.** Revocation options trade off shared lookup with time until expiry.

**Q. How would you verify the defense?**

**A.**

- Explain how short expiry and server-side session versioning handle a password reset.

## [103. Token Storage Security — localStorage vs httpOnly Cookie vs Memory](../../security-notes/06-authentication/103-token-storage.md)

**Q. What should you remember about Token Storage Security — localStorage vs httpOnly Cookie vs Memory?**

**A.** Choose storage based on the client and threat model. HttpOnly cookies reduce direct script access and require CSRF treatment when used for authenticated writes.

## [104. Refresh Token Rotation](../../security-notes/06-authentication/104-refresh-token-rotation.md)

**Q. What should you remember about Refresh Token Rotation?**

**A.** Replace refresh tokens atomically and define a replay response for a consumed token family.

**Q. How would you verify the defense?**

**A.**

- Simulate simultaneous redemption and verify only one request can succeed.

## [105. Multi-Factor Authentication (MFA)](../../security-notes/06-authentication/105-multi-factor-authentication-mfa.md)

**Q. What should you remember about Multi-Factor Authentication (MFA)?**

**A.** MFA combines independent factors. Recovery and enrollment are equally sensitive parts of the flow.

**Q. How would you verify the defense?**

**A.**

- Verify step-up is required for changing MFA settings and that backup codes are one-time.

## [106. TOTP — How it Works (Google Auth)](../../security-notes/06-authentication/106-totp-how-it-works-google-auth.md)

**Q. What should you remember about TOTP — How it Works (Google Auth)?**

**A.** TOTP derives a short-lived code from a shared secret and time step.

**Q. How would you verify the defense?**

**A.**

- Check clock tolerance, attempt limits and replay within a permitted step.

## [107. SMS OTP Security Issues](../../security-notes/06-authentication/107-sms-otp-security-issues.md)

**Q. What should you remember about SMS OTP Security Issues?**

**A.** SMS is exposed to number takeover and delivery risk. Prefer stronger factors for high-impact actions.

**Q. How would you verify the defense?**

**A.**

- Document which actions require a phishing-resistant factor and how recovery remains available.

## [108. Passkeys + WebAuthn](../../security-notes/06-authentication/108-passkeys-webauthn.md)

**Q. What should you remember about Passkeys + WebAuthn?**

**A.** WebAuthn uses public-key assertions bound to a relying party and origin.

**Q. How would you verify the defense?**

**A.**

- Verify challenge freshness, expected origin and binding to the intended account.

## [109. OAuth 2.0 Security](../../security-notes/06-authentication/109-oauth-2-0-security.md)

**Q. What should you remember about OAuth 2.0 Security?**

**A.** OAuth delegates access. Use the applicable authorization flow, scoped tokens and redirect protections.

**Q. How would you verify the defense?**

**A.**

- Review PKCE, redirect URI matching and request correlation in a test provider.

## [110. OAuth Common Vulnerabilities](../../security-notes/06-authentication/110-oauth-common-vulnerabilities.md)

**Q. What should you remember about OAuth Common Vulnerabilities?**

**A.** OAuth integrations can fail through weak callback validation, broad grants or token leakage.

**Q. How would you verify the defense?**

**A.**

- Test that an unexpected state, issuer or redirect destination is rejected.

## [111. OpenID Connect Security](../../security-notes/06-authentication/111-openid-connect-security.md)

**Q. What should you remember about OpenID Connect Security?**

**A.** OIDC adds identity claims to OAuth flows. Validate the ID token and correlate it to the login request.

**Q. How would you verify the defense?**

**A.**

- Check issuer, audience, expiry and the expected nonce when required.

## [112. SSO Security Considerations](../../security-notes/06-authentication/112-sso-security-considerations.md)

**Q. What should you remember about SSO Security Considerations?**

**A.** SSO concentrates identity trust. Define tenant mapping, provisioning and session termination.

**Q. How would you verify the defense?**

**A.**

- Simulate user removal at the identity provider and verify app-side access ends as designed.

## [113. API Key Security](../../security-notes/06-authentication/113-api-key-security.md)

**Q. What should you remember about API Key Security?**

**A.** API keys identify or authorize callers according to policy. Scope, rotate and redact them.

**Q. How would you verify the defense?**

**A.**

- Verify a disabled key is refused and audit events use a key identifier only.

## [114. API Key vs JWT](../../security-notes/06-authentication/114-api-key-vs-jwt.md)

**Q. What should you remember about API Key vs JWT?**

**A.** An API key is often an opaque credential. A JWT has signed claims that need explicit verification.

**Q. How would you verify the defense?**

**A.**

- Compare revocation, scope and exposure risk for a machine client.

## [115. Credential Stuffing Attack](../../security-notes/06-authentication/115-credential-stuffing-attack.md)

**Q. What should you remember about Credential Stuffing Attack?**

**A.** Credential stuffing reuses credentials exposed elsewhere.

**Q. How would you verify the defense?**

**A.**

- Combine strong MFA, rate limits and checks for compromised passwords while avoiding enumeration.

## [116. Password Spray Attack](../../security-notes/06-authentication/116-password-spray-attack.md)

**Q. What should you remember about Password Spray Attack?**

**A.** Password spraying distributes guesses across accounts, so per-account controls alone are insufficient.

**Q. How would you verify the defense?**

**A.**

- Review aggregate failure patterns across sources and accounts through synthetic events.

## [117. Dictionary Attack](../../security-notes/06-authentication/117-dictionary-attack.md)

**Q. What should you remember about Dictionary Attack?**

**A.** Dictionary guessing targets likely choices. Use strong password selection rules and work factors.

**Q. How would you verify the defense?**

**A.**

- Check the enrollment flow rejects disallowed common passwords and still accepts long valid inputs.
