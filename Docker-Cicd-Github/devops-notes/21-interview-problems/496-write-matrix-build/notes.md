# 496. Write Matrix Build

A matrix runs the same checks over supported combinations. Configure failure behavior and cap unnecessary jobs.

## Practice brief

Test two runtimes and two operating systems, excluding one unsupported pair.

[Worked example from the Docker notes](../../12-github-actions-deep/293-matrix-build.md) · [GitHub Actions documentation](https://docs.github.com/en/actions)

## Example configuration

Put this strategy under the test job and use `matrix.os` in `runs-on`. All supported variants still report when another variant fails.

```yaml
strategy:
  fail-fast: false
  matrix:
    os: [ubuntu-latest, windows-latest]
    runtime: ["22", "24"]
    exclude:
      - os: windows-latest
        runtime: "22"
```
