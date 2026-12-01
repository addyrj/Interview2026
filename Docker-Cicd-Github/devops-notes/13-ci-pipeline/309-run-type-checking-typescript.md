# 309. Run Type Checking (TypeScript)

Add the project's type-check script after locked dependency installation. Use the project's tsconfig and make type errors fail the required CI check.

## Practice check

Introduce a type error that tests do not execute and confirm CI fails before packaging.

[GitHub Actions documentation](https://docs.github.com/en/actions)

## Example configuration

Add this step after `npm ci`. The repository must define `typecheck`, for example as `tsc --noEmit`.

```yaml
- name: Type-check TypeScript
  run: npm run typecheck
```
