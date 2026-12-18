# Monitoring Q&A

## Important scenario Q&A

**Q. CPU looks healthy while users see timeouts. Where else do you measure?**

**A.** Check queue age, dependency latency and pool wait. Trace one timed-out request and repeat its workload after the fix.

## [416. Monitoring in CI/CD](../../devops-notes/18-monitoring/416-monitoring-in-ci-cd.md)

**Q. Tricky interview question**

Pipeline is green, the smoke test passed, but 20 minutes later the error rate rises. What do you do and what was missing?

**A.** Roll back first (known-good image tag), then investigate. The smoke test only checks a few routes right after start. Missing: post-deploy observation window using metrics (5xx rate, p95 latency compared with the previous hour), canary or gradual rollout, and alerts tied to deploy annotations. Fix: Alertmanager rules (424/425) plus an automated watch job.

**Q1. What do you monitor in CI/CD?**

**A.** Pipeline: duration, success rate, queue time, flaky tests, minutes used. Release: health after deploy, error rate, latency, rollback count (DORA metrics: deployment frequency, lead time, change failure rate, MTTR).

**Q2. What does `if: failure()` vs `if: always()` do?**

**A.** `failure()` runs only when a previous step failed; `always()` runs regardless (even cancelled), good for cleanup and metrics.

**Q3. Why use `concurrency` in deploy workflows?**

**A.** Prevents two deploys racing on one server; `cancel-in-progress: false` makes the second wait.

**Q4. How can batch jobs report metrics to Prometheus?**

**A.** They are short-lived, so push to Pushgateway; Prometheus scrapes the gateway.

**Q5. Where to see Actions usage?**

**A.** Repository/Org Settings -> Billing/Usage, and the Actions tab run timings.

## [417. Application Monitoring Setup](../../devops-notes/18-monitoring/417-application-monitoring-setup.md)

**Q. Tricky interview question**

Prometheus memory keeps growing after you added a `user_id` label to a counter. Why, and what do you do?

**A.** Each unique label combination is a separate time series. Millions of user IDs create millions of series (high cardinality), so memory and disk explode. Remove the label, aggregate, and put per-user detail in logs or traces. Guideline: label values must come from a small bounded set (method, route template, status class).

**Q1. What are the four metric types?**

**A.** Counter (only increases), Gauge (up/down), Histogram (bucketed observations), Summary (client-side quantiles).

**Q2. RED vs USE method?**

**A.** RED (Rate, Errors, Duration) for services/requests; USE (Utilization, Saturation, Errors) for resources like CPU/disk (420).

**Q3. Pull vs push model?**

**A.** Prometheus pulls (scrapes) targets, which makes target-down detectable (`up == 0`). Push is for short batch jobs via Pushgateway.

**Q4. Why histograms over averages?**

**A.** Averages hide outliers; histograms allow p95/p99 and aggregation across instances.

**Q5. Metrics vs logs vs traces?**

**A.** Metrics = aggregates (what/how much), logs = events (details), traces = request path across services (where time went).

## [418. Prometheus + Docker Compose](../../devops-notes/18-monitoring/418-prometheus-docker-compose.md)

**Q. What is the main interview takeaway from Prometheus + Docker Compose?**

**A.** Run Prometheus with persistent storage and a declared scrape configuration. Compose service names work for targets on the shared network.

**Q. How can you practise or verify this topic?**

**A.** Start a target with a metrics endpoint and verify its up metric before and after stopping it.

## [419. Grafana + Docker Compose](../../devops-notes/18-monitoring/419-grafana-docker-compose.md)

**Q. What is the main interview takeaway from Grafana + Docker Compose?**

**A.** Provision the Prometheus data source and dashboards declaratively. Keep credentials out of checked-in configuration.

**Q. How can you practise or verify this topic?**

**A.** Restart the Grafana container and confirm panels still resolve the data source by a stable identifier.

## [420. Node Exporter](../../devops-notes/18-monitoring/420-node-exporter.md)

**Q. What is the main interview takeaway from Node Exporter?**

**A.** Node Exporter exposes host metrics. A containerized exporter must be configured to observe the intended host resources.

**Q. How can you practise or verify this topic?**

**A.** Compare filesystem and CPU metrics with measurements on a disposable host and verify mount filtering.

## [421. cAdvisor (Container Metrics)](../../devops-notes/18-monitoring/421-cadvisor-container-metrics.md)

**Q. What is the main interview takeaway from cAdvisor (Container Metrics)?**

**A.** cAdvisor exposes container resource metrics. Its runtime access and platform compatibility deserve careful review.

**Q. How can you practise or verify this topic?**

**A.** Apply a small load to a local container and find its CPU and memory signals without exposing the collector publicly.

## [422. Loki (Log Aggregation)](../../devops-notes/18-monitoring/422-loki-log-aggregation.md)

**Q. What is the main interview takeaway from Loki (Log Aggregation)?**

**A.** Loki indexes stream labels and searches log contents. Keep labels stable and low-cardinality, and keep IDs in log fields.

**Q. How can you practise or verify this topic?**

**A.** Query errors by service and environment, then filter by a request ID inside the log line.

## [423. Promtail (Log Shipper)](../../devops-notes/18-monitoring/423-promtail-log-shipper.md)

**Q. What is the main interview takeaway from Promtail (Log Shipper)?**

**A.** Promtail is a legacy Loki log shipper. Use Grafana Alloy for new deployments and validate representative log pipelines during migration.

**Q. How can you practise or verify this topic?**

**A.** Compare parsed timestamps, multiline handling and stream labels before and after moving a sample pipeline to Alloy.

[Grafana Promtail lifecycle and migration](https://grafana.com/docs/loki/latest/send-data/promtail/)

## [424. Alertmanager](../../devops-notes/18-monitoring/424-alertmanager.md)

**Q. What is the main interview takeaway from Alertmanager?**

**A.** Alertmanager groups, routes, silences and inhibits alerts received from Prometheus. Its grouping keys should preserve incident context.

**Q. How can you practise or verify this topic?**

**A.** Send synthetic service and instance alerts and verify grouping, inhibition and recovery behavior.

## [425. Alert Rules Setup](../../devops-notes/18-monitoring/425-alert-rules-setup.md)

**Q. What is the main interview takeaway from Alert Rules Setup?**

**A.** Use an actionable condition and a duration to avoid alerting on a short-lived spike. Specify owner, impact and a runbook.

**Q. How can you practise or verify this topic?**

**A.** Test an error-ratio rule with both brief and sustained failures and require a useful notification.

## [426. Uptime Monitoring](../../devops-notes/18-monitoring/426-uptime-monitoring.md)

**Q. What is the main interview takeaway from Uptime Monitoring?**

**A.** External uptime probes confirm a user-relevant endpoint is reachable and behaving. Separate transport, status and content checks.

**Q. How can you practise or verify this topic?**

**A.** Probe a staging endpoint that returns 200 with an incorrect body and confirm the semantic check fails.

## [427. Deployment Monitoring](../../devops-notes/18-monitoring/427-deployment-monitoring.md)

**Q. What is the main interview takeaway from Deployment Monitoring?**

**A.** Mark releases in telemetry and compare a rollout cohort with a baseline. Include errors, latency and saturation.

**Q. How can you practise or verify this topic?**

**A.** Release a staging variant with slower responses and inspect the signal by version.

## [428. Error Tracking (Sentry)](../../devops-notes/18-monitoring/428-error-tracking-sentry.md)

**Q. What is the main interview takeaway from Error Tracking (Sentry)?**

**A.** Sentry groups exceptions using event context and stack information. Configure release identity, symbol/source maps where relevant, and redaction.

**Q. How can you practise or verify this topic?**

**A.** Trigger a fixture exception and confirm its stack, release and redaction settings.

## [429. Sentry + GitHub Actions](../../devops-notes/18-monitoring/429-sentry-github-actions.md)

**Q. What is the main interview takeaway from Sentry + GitHub Actions?**

**A.** Record the same release ID in the application and CI metadata. Upload authorized source maps from the build job when required.

**Q. How can you practise or verify this topic?**

**A.** Map a minified staging error to its source and check the API token is available only to the intended job.

## [430. Datadog Basics](../../devops-notes/18-monitoring/430-datadog-basics.md)

**Q. What is the main interview takeaway from Datadog Basics?**

**A.** Datadog combines metrics, logs and traces. Keep service, environment and version tags consistent across telemetry.

**Q. How can you practise or verify this topic?**

**A.** Follow a staging trace from a request error to the matching service logs and deployment version.

## [431. New Relic Basics](../../devops-notes/18-monitoring/431-new-relic-basics.md)

**Q. What is the main interview takeaway from New Relic Basics?**

**A.** New Relic APM captures transaction and dependency telemetry. Separate environments and configure collection limits and redaction.

**Q. How can you practise or verify this topic?**

**A.** Generate a slow staging transaction and identify the downstream wait in its trace.

## [432. Health Check Endpoints](../../devops-notes/18-monitoring/432-health-check-endpoints.md)

**Q. What is the main interview takeaway from Health Check Endpoints?**

**A.** Define liveness separately from readiness. Check only required dependencies for readiness and apply short deadlines.

**Q. How can you practise or verify this topic?**

**A.** Disconnect the database and verify the service remains live but is removed from traffic if it requires the database.

## [433. Smoke Tests Post Deploy](../../devops-notes/18-monitoring/433-smoke-tests-post-deploy.md)

**Q. What is the main interview takeaway from Smoke Tests Post Deploy?**

**A.** Smoke tests exercise the smallest critical user path after deployment. Bound retries and verify the deployed revision.

**Q. How can you practise or verify this topic?**

**A.** Check a read-only request and required response fields before shifting more traffic.

## [434. Rollback on Failed Health Check](../../devops-notes/18-monitoring/434-rollback-on-failed-health-check.md)

**Q. What is the main interview takeaway from Rollback on Failed Health Check?**

**A.** A rollback needs a known-good revision, clear triggers and compatibility with data migrations.

**Q. How can you practise or verify this topic?**

**A.** Fail a staging smoke test, restore the prior image digest, then verify the service and data contract.

## [435. Dashboard Setup](../../devops-notes/18-monitoring/435-dashboard-setup.md)

**Q. What is the main interview takeaway from Dashboard Setup?**

**A.** Start a dashboard with user outcomes and add drilldowns for latency, error causes and saturation.

**Q. How can you practise or verify this topic?**

**A.** Put request rate, error ratio and latency next to rollout annotations and test the filters.
