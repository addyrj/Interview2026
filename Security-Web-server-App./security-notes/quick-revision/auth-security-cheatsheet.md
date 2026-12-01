# Authentication and authorization quick revision

Use these checks to explain the control, its boundary, and how you would verify it in an interview.

- Store passwords with an adaptive, salted password KDF. Keep a compatible path for updating older verifiers. [Topic 081](../06-authentication/081-secure-password-storage.md)
- Rotate sessions on login, set expiration and invalidate the server-side session on logout. [Topic 093](../06-authentication/093-secure-session-management.md)
- Pin JWT verification to the intended issuer, key and algorithm. Check claims such as audience and expiration. [Topic 098](../06-authentication/098-jwt-common-vulnerabilities.md)
- Rotate refresh tokens atomically and define what happens on reuse. [Topic 104](../06-authentication/104-refresh-token-rotation.md)
- Bind WebAuthn verification to the intended challenge, relying party, origin and account. [Topic 108](../06-authentication/108-passkeys-webauthn.md)
- Use server-derived identity for object authorization and test separate tenant and owner boundaries. [Topic 120](../07-authorization/120-idor-prevention.md)
