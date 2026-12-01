# 441. Pod — What it is

A Pod is the smallest schedulable unit. Its containers share a network namespace and may share volumes.

## Practice check

Use a local Pod with app and helper containers and explain when separate Pods are preferable.

[Kubernetes concepts](https://kubernetes.io/docs/concepts/)

## Example configuration

This fixture shares a loopback interface between the server and a helper. It uses BusyBox as the only dependency.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: loopback-lab
spec:
  containers:
    - name: server
      image: busybox:1.37
      command: ["httpd", "-f", "-p", "8080", "-h", "/etc"]
    - name: helper
      image: busybox:1.37
      command: ["sleep", "3600"]
```
