# 443. Service — What it is

A Service gives workloads an address independent of individual Pods. Selectors and ready endpoints determine where requests go.

## Practice check

Change a selector in a disposable namespace, inspect EndpointSlices and diagnose missing endpoints.

[Kubernetes concepts](https://kubernetes.io/docs/concepts/)

## Example configuration

This ClusterIP Service selects ready Pods labeled `app: web` and forwards port 80 to port 8080 in those Pods.

```yaml
apiVersion: v1
kind: Service
metadata:
  name: web
spec:
  selector:
    app: web
  ports:
    - name: http
      port: 80
      targetPort: 8080
```
