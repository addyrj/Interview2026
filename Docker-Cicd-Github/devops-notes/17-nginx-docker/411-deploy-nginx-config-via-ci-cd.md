# 411. Deploy Nginx Config via CI/CD

Validate Nginx configuration before deploying it. Keep the active config and deployed revision identifiable so failure is reversible.

## Practice check

Stage a corrected config, run nginx -t in the target runtime, reload, then verify the expected response.
