# Csrf Q&A

## Important scenario Q&A

**Q. An authenticated app changes account settings through cookie-based requests. What must it verify?**

**A.** Require deliberate proof for state-changing requests using an appropriate CSRF control and origin policy. Verify no write occurs when proof is absent.

## [066. CSRF — Cross-Site Request Forgery (Complete Guide)](../../security-notes/05-csrf/066-csrf-complete.md)

**Q. What should you remember about CSRF — Cross-Site Request Forgery (Complete Guide)?**

**A.** For cookie-authenticated writes, use a session-bound CSRF control and deliberate origin policy. Keep safe methods free of state changes.

## [067. CSRF Attack Example](../../security-notes/05-csrf/067-csrf-attack-example.md)

**Q. What should you remember about CSRF Attack Example?**

**A.** Cookie-authenticated writes need a separate signal that the user intended the request from an approved context.

**Q. How would you verify the defense?**

**A.**

- Test that a synthetic write with a valid session and missing CSRF proof is denied.

## [068. CSRF Prevention — Complete Guide](../../security-notes/05-csrf/068-csrf-prevention-complete-guide.md)

**Q. What should you remember about CSRF Prevention — Complete Guide?**

**A.** Protect unsafe methods with tokens or an approved origin policy and use SameSite as an additional layer.

**Q. How would you verify the defense?**

**A.**

- Check unsafe methods and prove GET routes cannot change application state.

## [069. CSRF Tokens — How They Work](../../security-notes/05-csrf/069-csrf-tokens-how-they-work.md)

**Q. What should you remember about CSRF Tokens — How They Work?**

**A.** A synchronizer token is unpredictable and bound to session state. Validate it on writes.

**Q. How would you verify the defense?**

**A.**

- Test missing, mismatched and wrong-session tokens with fixture sessions.

## [070. SameSite Cookie Attribute](../../security-notes/05-csrf/070-samesite-cookie-attribute.md)

**Q. What should you remember about SameSite Cookie Attribute?**

**A.** SameSite controls cookie inclusion across sites. Select Strict, Lax or None based on legitimate flows.

**Q. How would you verify the defense?**

**A.**

- Test login redirects and cross-site requests in the supported browsers.

## [071. SameSite vs CSRF Token](../../security-notes/05-csrf/071-samesite-vs-csrf-token.md)

**Q. What should you remember about SameSite vs CSRF Token?**

**A.** SameSite reduces cross-site cookie use. CSRF tokens explicitly prove possession of required request state.

**Q. How would you verify the defense?**

**A.**

- Explain why a sibling origin can matter even when requests are same-site.

## [072. CSRF in REST APIs](../../security-notes/05-csrf/072-csrf-in-rest-apis.md)

**Q. What should you remember about CSRF in REST APIs?**

**A.** Cookie-authenticated REST writes still need CSRF controls. A deliberately attached bearer header has a different request model.

**Q. How would you verify the defense?**

**A.**

- Check credential mode and reject unsupported content types before dispatch.

## [073. CSRF in SPAs (React/Next.js)](../../security-notes/05-csrf/073-csrf-in-spas-react-next-js.md)

**Q. What should you remember about CSRF in SPAs (React/Next.js)?**

**A.** A SPA must send application CSRF proof on protected writes when browser-managed credentials apply.

**Q. How would you verify the defense?**

**A.**

- Verify the request wrapper attaches the proof and the server rejects requests without it.

## [074. Double Submit Cookie Pattern](../../security-notes/05-csrf/074-double-submit-cookie-pattern.md)

**Q. What should you remember about Double Submit Cookie Pattern?**

**A.** A signed double-submit scheme binds the token to session context and verifies both representations.

**Q. How would you verify the defense?**

**A.**

- Check token replay across two fixture sessions is rejected.

## [075. CSRF in Node.js/Express](../../security-notes/05-csrf/075-csrf-in-node-js-express.md)

**Q. What should you remember about CSRF in Node.js/Express?**

**A.** Install CSRF checks before Express write handlers and align them with cookie/session middleware.

**Q. How would you verify the defense?**

**A.**

- Verify a valid token permits a document update and an absent token prevents storage changes.

## [076. csurf Package (Deprecated)](../../security-notes/05-csrf/076-csurf-package-deprecated.md)

**Q. What should you remember about csurf Package (Deprecated)?**

**A.** Treat csurf as legacy and assess a maintained replacement against the application's credential model.

**Q. How would you verify the defense?**

**A.**

- Migrate a fixture write and confirm existing legitimate form behavior and rejection cases.

## [077. Modern CSRF Protection](../../security-notes/05-csrf/077-modern-csrf-protection.md)

**Q. What should you remember about Modern CSRF Protection?**

**A.** Choose modern protections by credential type, framework support, browser context and trust boundaries.

**Q. How would you verify the defense?**

**A.**

- Document which signals a write requires and add regression tests at the API boundary.

## [078. Origin Header Validation](../../security-notes/05-csrf/078-origin-header-validation.md)

**Q. What should you remember about Origin Header Validation?**

**A.** Compare Origin to an exact allowlist of scheme, hostname and port. Define behavior for absent Origin.

**Q. How would you verify the defense?**

**A.**

- Test permitted, unrelated and null origins without carrying real credentials.

## [079. Referer Header Validation](../../security-notes/05-csrf/079-referer-header-validation.md)

**Q. What should you remember about Referer Header Validation?**

**A.** If using Referer as fallback, parse it and compare its origin against a known configuration.

**Q. How would you verify the defense?**

**A.**

- Verify malformed and absent values follow a deliberate failure policy.

## [080. CSRF + File Upload](../../security-notes/05-csrf/080-csrf-file-upload.md)

**Q. What should you remember about CSRF + File Upload?**

**A.** Multipart endpoints still need CSRF protection when credentials are ambient.

**Q. How would you verify the defense?**

**A.**

- Verify the authorization and proof checks occur before accepting expensive file processing.
