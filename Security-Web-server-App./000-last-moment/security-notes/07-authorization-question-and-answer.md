# Authorization Q&A

## Important scenario Q&A

**Q. A user can read their own projects but also tries another project's ID. What test should exist?**

**A.** Check server-side ownership and action permission for detail, list and mutation routes. Use two fixture users and verify no unrelated fields are returned.

## [118. Broken Access Control — Deep Dive](../../security-notes/07-authorization/118-broken-access-control-deep-dive.md)

**Q. What should you remember about Broken Access Control — Deep Dive?**

**A.** Enforce authorization on each action and resource under a server-derived principal.

**Q. How would you verify the defense?**

**A.**

- Use an actor/action/resource test matrix including denial across tenant boundaries.

## [119. IDOR — Insecure Direct Object Reference](../../security-notes/07-authorization/119-idor-insecure-direct-object-reference.md)

**Q. What should you remember about IDOR — Insecure Direct Object Reference?**

**A.** An object identifier is a locator. Authorization determines whether the caller may use it.

**Q. How would you verify the defense?**

**A.**

- Verify a known fixture ID owned by another tenant yields no data.

## [120. IDOR Prevention](../../security-notes/07-authorization/120-idor-prevention.md)

**Q. What should you remember about IDOR Prevention?**

**A.** Implement ownership and permission checks server-side and scope repository queries.

**Q. How would you verify the defense?**

**A.**

- Test list, detail, update and export consistently for multiple tenants.

## [121. Horizontal Privilege Escalation](../../security-notes/07-authorization/121-horizontal-privilege-escalation.md)

**Q. What should you remember about Horizontal Privilege Escalation?**

**A.** Horizontal privilege violations cross between principals at comparable privilege levels.

**Q. How would you verify the defense?**

**A.**

- Test peer access in the same tenant when records are individually owned.

## [122. Vertical Privilege Escalation](../../security-notes/07-authorization/122-vertical-privilege-escalation.md)

**Q. What should you remember about Vertical Privilege Escalation?**

**A.** Vertical privilege violations reach capabilities reserved for a higher role.

**Q. How would you verify the defense?**

**A.**

- Confirm a normal fixture user cannot reach administrative operations directly.

## [123. RBAC Security Best Practices](../../security-notes/07-authorization/123-rbac-security-best-practices.md)

**Q. What should you remember about RBAC Security Best Practices?**

**A.** RBAC maps roles to permissions. Use narrow roles and review inherited or combined grants.

**Q. How would you verify the defense?**

**A.**

- Test that removing a role revokes every sensitive action expected to depend on it.

## [124. ABAC Security Best Practices](../../security-notes/07-authorization/124-abac-security-best-practices.md)

**Q. What should you remember about ABAC Security Best Practices?**

**A.** ABAC evaluates policy using trusted attributes of actor, resource and context.

**Q. How would you verify the defense?**

**A.**

- Check missing or stale classification and identity attributes fail safely.

## [125. JWT Claims Validation](../../security-notes/07-authorization/125-jwt-claims-validation.md)

**Q. What should you remember about JWT Claims Validation?**

**A.** JWT claims are authorization inputs only after cryptographic verification and validation.

**Q. How would you verify the defense?**

**A.**

- Require the expected issuer, audience and time claims, then interpret supported permissions explicitly.

## [126. API Authorization Best Practices](../../security-notes/07-authorization/126-api-authorization-best-practices.md)

**Q. What should you remember about API Authorization Best Practices?**

**A.** Use consistent default-deny policy across endpoints and methods.

**Q. How would you verify the defense?**

**A.**

- Exercise direct route access, method changes and tenant isolation.

## [127. Resource Level Authorization](../../security-notes/07-authorization/127-resource-level-authorization.md)

**Q. What should you remember about Resource Level Authorization?**

**A.** Resource-level policy evaluates the specific object rather than only the endpoint role.

**Q. How would you verify the defense?**

**A.**

- Confirm list and detail queries apply the same ownership rule.

## [128. Field Level Authorization](../../security-notes/07-authorization/128-field-level-authorization.md)

**Q. What should you remember about Field Level Authorization?**

**A.** Field authorization determines which properties can be read or changed.

**Q. How would you verify the defense?**

**A.**

- Verify public responses exclude private fields and writes reject protected fields.

## [129. Row Level Security (Database)](../../security-notes/07-authorization/129-row-level-security-database.md)

**Q. What should you remember about Row Level Security (Database)?**

**A.** Database row policies can provide an independent tenant boundary. Review roles that can bypass it.

**Q. How would you verify the defense?**

**A.**

- Run a controlled cross-tenant query under the actual application role.

## [130. Function Level Access Control](../../security-notes/07-authorization/130-function-level-access-control.md)

**Q. What should you remember about Function Level Access Control?**

**A.** Check permissions at the sensitive function, including internal callers that bypass a route.

**Q. How would you verify the defense?**

**A.**

- Trace both a background job and HTTP route into the same policy check.
