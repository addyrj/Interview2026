# Authentication Q&A

## Important scenario Q&A

**Q. A request token is valid but belongs to a different tenant. What still needs to happen?**

**A.** Derive actor scope from validated context and check authorization for the resource and operation. Test a valid token with an unauthorized target.

## [81. JWT Module + Passport in NestJS](../../nestjs/04-authentication/81-jwt-module.md)

**Q1. What is `@nestjs/passport` and why is it used?**

**A.** `@nestjs/passport` is a NestJS wrapper around Passport.js, the Node.js authentication middleware. It provides: (1) `PassportStrategy(Strategy, 'name')` base class for creating strategies, (2) `AuthGuard('name')` to create guards from strategies, (3) NestJS DI integration (strategies can inject services). Passport itself has 500+ authentication strategies (Local, JWT, OAuth, SAML, etc.). NestJS uses it to stay framework-agnostic on auth — swap strategies without changing route handlers.

**Q2. What does `JwtStrategy.validate()` do and when is it called?**

**A.** `validate()` is called by Passport AFTER the JWT signature is verified. Passport: extracts token → verifies signature with `secretOrKey` → decodes payload → calls `validate(payload)`. What you return from `validate()` becomes `req.user`. You can use this to: fetch fresh user data from DB, check if user is active/banned, add permissions. Caveat: if you DB-query on every request, you lose JWT's stateless benefit. Compromise: use short TTL (15 min), skip DB unless needed, add `tokenVersion` to JWT payload and only check DB when version might be stale.

**Q3. How do you set up refresh token rotation in NestJS?**

**A.** (1) Sign refresh token with a DIFFERENT secret (`JWT_REFRESH_SECRET`). (2) Store hash of refresh token in user DB (`bcrypt.hash(refreshToken, 10)` stored in `users.refreshTokenHash`). (3) On `/auth/refresh`: verify refresh token → check hash matches DB → issue new access + refresh tokens → update DB with new refresh token hash (rotation). (4) On reuse detection (token hash doesn't match DB): someone used old token → revoke ALL refresh tokens for user (set `refreshTokenHash = null`) → force re-login. (5) On logout: clear `refreshTokenHash` from DB + clear cookie.

**Q4. How do you make `JwtModule` available across multiple modules?**

**A.** Option 1: Put `JwtModule.registerAsync({...})` in `AuthModule` and `exports: [JwtModule, JwtService]`. Other modules that need to sign/verify tokens: `imports: [AuthModule]`. Option 2: Create a shared `JwtHelperModule` that wraps `JwtModule` with `isGlobal: true` → available everywhere without importing. In `main.ts` or `AppModule`. Best practice: centralize token signing in `AuthService` and only export `AuthService` — other modules shouldn't sign tokens directly.

**Q5. How do you test a NestJS service that uses JwtService?**

**A.**

```typescript
const module = await Test.createTestingModule({
  providers: [
    AuthService,
    {
      provide: JwtService,
      useValue: {
        sign: jest.fn().mockReturnValue('mock.jwt.token'),
        verify: jest.fn().mockReturnValue({ userId: '123', email: 'test@example.com' }),
      },
    },
    { provide: ConfigService, useValue: { get: jest.fn().mockReturnValue('secret') } },
    // ... other mocks
  ],
}).compile();
```
Providing a mock `JwtService` as `useValue` replaces the real JWT signing with a predictable mock. Test can verify that `sign()` was called with correct payload without running actual JWT operations.

**Q. Tricky interview question**

**Q: What is the difference between returning early from `JwtStrategy.validate()` vs throwing `UnauthorizedException`?**

**A.** In `JwtStrategy.validate()`: if you return a user object → it becomes `req.user`. If you throw `UnauthorizedException` → Passport catches it and triggers `handleRequest` in the guard, which then re-throws it as a 401 response. If you return `null` or `false` → Passport also triggers `handleRequest` with an error. The key: `validate()` is called ONLY after Passport successfully verifies the JWT signature. If the JWT is expired, malformed, or has wrong signature → `validate()` is never called (Passport throws before). So `validate()` is for business logic checks (user still exists, account not banned), NOT for signature verification.
