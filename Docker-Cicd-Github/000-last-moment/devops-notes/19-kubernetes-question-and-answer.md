# Kubernetes Q&A

## Important scenario Q&A

**Q. Pods are running but the Kubernetes service has no endpoints. What do you inspect?**

**A.** Compare selector and labels, then check readiness and EndpointSlices. Prove traffic reaches a ready pod after fixing the mismatch.

## [436. Kubernetes — What + Why](../../devops-notes/19-kubernetes/436-kubernetes-what-why.md)

**Q. What is the main interview takeaway from Kubernetes — What + Why?**

**A.** Kubernetes manages desired state through controllers and places workloads on available nodes.

**Q. How can you practise or verify this topic?**

**A.** Compare the effect of killing a standalone container with deleting a Pod managed by a Deployment.

[Kubernetes concepts](https://kubernetes.io/docs/concepts/)

## [437. Kubernetes vs Docker Swarm](../../devops-notes/19-kubernetes/437-kubernetes-vs-docker-swarm.md)

**Q. What is the main interview takeaway from Kubernetes vs Docker Swarm?**

**A.** Both orchestrate workloads. Compare operational effort, networking, rollout controls and ecosystem needs using a real workload.

**Q. How can you practise or verify this topic?**

**A.** Design a three-replica service with rollbacks on paper and explain which platform meets its requirements.

[Kubernetes concepts](https://kubernetes.io/docs/concepts/)

## [438. Kubernetes Architecture](../../devops-notes/19-kubernetes/438-kubernetes-architecture.md)

**Q. What is the main interview takeaway from Kubernetes Architecture?**

**A.** The control plane stores and reconciles desired state. Workers run Pods and report status.

**Q. How can you practise or verify this topic?**

**A.** Trace the lifecycle from an API request for a Deployment to scheduled Pods and available replicas.

[Kubernetes concepts](https://kubernetes.io/docs/concepts/)

## [439. Control Plane Components](../../devops-notes/19-kubernetes/439-control-plane-components.md)

**Q. What is the main interview takeaway from Control Plane Components?**

**A.** The API server accepts validated requests, etcd stores state, the scheduler places Pods, and controllers reconcile resources.

**Q. How can you practise or verify this topic?**

**A.** Describe which component first notices an unscheduled Pod and which maintains the replica count.

[Kubernetes concepts](https://kubernetes.io/docs/concepts/)

## [440. Worker Node Components](../../devops-notes/19-kubernetes/440-worker-node-components.md)

**Q. What is the main interview takeaway from Worker Node Components?**

**A.** The kubelet reconciles assigned Pods using the runtime. Service networking depends on the cluster's network implementation.

**Q. How can you practise or verify this topic?**

**A.** On a local cluster, read node status and trace why an assigned Pod is pending image pull.

[Kubernetes concepts](https://kubernetes.io/docs/concepts/)

## [441. Pod — What it is](../../devops-notes/19-kubernetes/441-pod-what-it-is.md)

**Q. What is the main interview takeaway from Pod — What it is?**

**A.** A Pod is the smallest schedulable unit. Its containers share a network namespace and may share volumes.

**Q. How can you practise or verify this topic?**

**A.** Use a local Pod with app and helper containers and explain when separate Pods are preferable.

[Kubernetes concepts](https://kubernetes.io/docs/concepts/)

## [442. Deployment — What it is](../../devops-notes/19-kubernetes/442-deployment-what-it-is.md)

**Q. What is the main interview takeaway from Deployment — What it is?**

**A.** A Deployment reconciles replicas through ReplicaSets and controls rolling updates.

**Q. How can you practise or verify this topic?**

**A.** Change an image in a local Deployment and inspect rollout status, replica sets and revision history.

[Kubernetes concepts](https://kubernetes.io/docs/concepts/)

## [443. Service — What it is](../../devops-notes/19-kubernetes/443-service-what-it-is.md)

**Q. What is the main interview takeaway from Service — What it is?**

**A.** A Service gives workloads an address independent of individual Pods. Selectors and ready endpoints determine where requests go.

**Q. How can you practise or verify this topic?**

**A.** Change a selector in a disposable namespace, inspect EndpointSlices and diagnose missing endpoints.

[Kubernetes concepts](https://kubernetes.io/docs/concepts/)

## [444. Ingress — What it is](../../devops-notes/19-kubernetes/444-ingress-what-it-is.md)

**Q. What is the main interview takeaway from Ingress — What it is?**

**A.** Ingress describes HTTP routing and needs a compatible controller. Gateway API is another routing model to evaluate.

**Q. How can you practise or verify this topic?**

**A.** Route two staging paths to different Services and verify TLS termination and host matching.

[Kubernetes concepts](https://kubernetes.io/docs/concepts/)

## [445. ConfigMap — What it is](../../devops-notes/19-kubernetes/445-configmap-what-it-is.md)

**Q. What is the main interview takeaway from ConfigMap — What it is?**

**A.** ConfigMaps hold nonsecret configuration. Environment variables and mounted files have different refresh behavior.

**Q. How can you practise or verify this topic?**

**A.** Change a mounted config and verify how the app reloads. Contrast it with a value injected at startup.

[Kubernetes concepts](https://kubernetes.io/docs/concepts/)

## [446. Secret — What it is](../../devops-notes/19-kubernetes/446-secret-what-it-is.md)

**Q. What is the main interview takeaway from Secret — What it is?**

**A.** Secrets require access controls, encryption strategy and safe delivery. Base64 encoding provides no confidentiality.

**Q. How can you practise or verify this topic?**

**A.** Check that only the necessary workload identity can use a fixture Secret and keep its values out of logs.

[Kubernetes concepts](https://kubernetes.io/docs/concepts/)

## [447. Namespace — What it is](../../devops-notes/19-kubernetes/447-namespace-what-it-is.md)

**Q. What is the main interview takeaway from Namespace — What it is?**

**A.** Namespaces scope many resources and can support quotas and policies. Tenant isolation also requires authorization and network controls.

**Q. How can you practise or verify this topic?**

**A.** Create two local namespaces and verify resource listings and quota behavior explicitly.

[Kubernetes concepts](https://kubernetes.io/docs/concepts/)

## [448. kubectl — Basic Commands](../../devops-notes/19-kubernetes/448-kubectl-basic-commands.md)

**Q. What is the main interview takeaway from kubectl — Basic Commands?**

**A.** Use explicit contexts and namespaces for commands. Start diagnosis with get, describe, logs and events.

**Q. How can you practise or verify this topic?**

**A.** Find the cause of a local Pod startup issue without mutating the workload.

[Kubernetes concepts](https://kubernetes.io/docs/concepts/)

## [449. Deploying to Kubernetes](../../devops-notes/19-kubernetes/449-deploying-to-kubernetes.md)

**Q. What is the main interview takeaway from Deploying to Kubernetes?**

**A.** A basic release declares resources, image identity, health probes and a Service as needed.

**Q. How can you practise or verify this topic?**

**A.** Apply a local manifest, wait for readiness, and send a smoke request to the application.

[Kubernetes concepts](https://kubernetes.io/docs/concepts/)

## [450. Kubernetes + GitHub Actions](../../devops-notes/19-kubernetes/450-kubernetes-github-actions.md)

**Q. What is the main interview takeaway from Kubernetes + GitHub Actions?**

**A.** Build an immutable image in CI and deploy it with a restricted cluster identity.

**Q. How can you practise or verify this topic?**

**A.** Gate deployment behind tests, wait for rollout status and verify the staging image digest.

[Kubernetes concepts](https://kubernetes.io/docs/concepts/)

## [451. Helm Basics](../../devops-notes/19-kubernetes/451-helm-basics.md)

**Q. What is the main interview takeaway from Helm Basics?**

**A.** Helm packages Kubernetes resources as charts and manages release values and revisions.

**Q. How can you practise or verify this topic?**

**A.** Render a chart with fixture values before installation and review the generated manifests.

[Kubernetes concepts](https://kubernetes.io/docs/concepts/)

## [452. Helm Charts](../../devops-notes/19-kubernetes/452-helm-charts.md)

**Q. What is the main interview takeaway from Helm Charts?**

**A.** A chart combines metadata, templates and values. Treat values as an interface and validate critical fields.

**Q. How can you practise or verify this topic?**

**A.** Render staging and production values and diff replicas, resource requests and ports.

[Kubernetes concepts](https://kubernetes.io/docs/concepts/)

## [453. Helm + GitHub Actions](../../devops-notes/19-kubernetes/453-helm-github-actions.md)

**Q. What is the main interview takeaway from Helm + GitHub Actions?**

**A.** A Helm CI job should lint, render, validate and then deploy only in an authorized environment.

**Q. How can you practise or verify this topic?**

**A.** Simulate invalid values and confirm the package fails before changing staging resources.

[Kubernetes concepts](https://kubernetes.io/docs/concepts/)

## [454. k3s (Lightweight K8s)](../../devops-notes/19-kubernetes/454-k3s-lightweight-k8s.md)

**Q. What is the main interview takeaway from k3s (Lightweight K8s)?**

**A.** k3s packages Kubernetes for lightweight installations. Review datastore and networking choices before selecting it.

**Q. How can you practise or verify this topic?**

**A.** Create a disposable development cluster and check storage and ingress defaults for your target environment.

[Kubernetes concepts](https://kubernetes.io/docs/concepts/)

## [455. Minikube for Local Dev](../../devops-notes/19-kubernetes/455-minikube-for-local-dev.md)

**Q. What is the main interview takeaway from Minikube for Local Dev?**

**A.** Minikube provides a local Kubernetes environment for isolated practice.

**Q. How can you practise or verify this topic?**

**A.** Deploy a small app locally, inspect readiness and expose it through a controlled test connection.

[Kubernetes concepts](https://kubernetes.io/docs/concepts/)
