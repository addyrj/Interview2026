# 412. Zero Downtime with Nginx

A graceful reload can preserve established connections while workers switch configuration. Application rollout still needs readiness and compatible upstreams.

## Practice check

Send requests during a staging reload and measure transport errors, latency and backend health.
