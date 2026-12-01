# 418. Prometheus + Docker Compose

Run Prometheus with persistent storage and a declared scrape configuration. Compose service names work for targets on the shared network.

## Practice check

Start a target with a metrics endpoint and verify its up metric before and after stopping it.

## Example configuration

In `prometheus.yml`, use the target's Compose service name and its container port. Here the application exposes the default `/metrics` path.

```yaml
global:
  scrape_interval: 15s
scrape_configs:
  - job_name: app
    static_configs:
      - targets:
          - app:8080
```
