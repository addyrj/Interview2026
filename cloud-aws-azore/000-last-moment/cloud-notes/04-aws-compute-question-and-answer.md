# Aws Compute Q&A

## Important scenario Q&A

**Q. An AWS autoscaling fleet never catches up to a burst. What signal should drive it?**

**A.** Compare demand with backlog age and per-instance capacity. Account for startup delay, configure bounded scaling and retest representative spikes.

## [85. Lambda — Complete Guide](../../cloud-notes/04-aws-compute/085-lambda-complete-guide.md)

**Q1. [Easy] What is serverless?**

**A.** You do not manage servers; the provider provisions, scales and bills per execution.

**Q2. [Medium] What is the handler and context?**

**A.** Handler is the entry function; event is the input payload; context gives request ID, remaining time, etc.

**Q3. [Hard] Lambda vs ECS Fargate vs VPS?**

**A.** Lambda for event-driven, spiky, short jobs; Fargate for long-running containers with steady traffic; VPS for cheapest steady low-scale load with full control.

## [86. Lambda Function Setup](../../cloud-notes/04-aws-compute/086-lambda-function-setup.md)

**Q1. [Easy] What is an execution role?**

**A.** IAM role Lambda assumes to call other AWS services and write logs.

**Q2. [Medium] Zip vs container image?**

**A.** Zip is simpler and small (up to 250 MB unzipped); container image allows up to 10 GB and custom runtimes/dependencies.

**Q3. [Hard] How to deploy safely?**

**A.** Publish immutable versions, point an alias, shift traffic gradually (weighted alias / CodeDeploy), and roll back by moving the alias.

## [87. Lambda Triggers](../../cloud-notes/04-aws-compute/087-lambda-triggers.md)

**Q1. [Easy] Name 3 Lambda triggers.**

**A.** API Gateway, S3, SQS (also EventBridge, SNS, DynamoDB Streams).

**Q2. [Medium] Sync vs async invocation?**

**A.** Sync returns the result to the caller; async queues the event and Lambda retries (default 2 retries) with optional DLQ/destinations.

**Q3. [Hard] How to avoid one bad SQS message failing the whole batch?**

**A.** Enable ReportBatchItemFailures and return the failed messageIds; add a DLQ with maxReceiveCount on the queue.

## [88. Lambda Layers](../../cloud-notes/04-aws-compute/088-lambda-layers.md)

**Q1. [Easy] What is a layer?**

**A.** A versioned zip with libs/code mounted at /opt for functions.

**Q2. [Medium] Do layers bypass the size limit?**

**A.** No, function plus layers must stay within the unzipped limit; use container images for bigger.

**Q3. [Hard] Layers vs container images?**

**A.** Layers: quick sharing of small deps across functions. Containers: bigger deps, full control, same Docker workflow as the rest of your stack, but heavier builds.

## [89. Lambda Environment Variables](../../cloud-notes/04-aws-compute/089-lambda-environment-variables.md)

**Q1. [Easy] How do you read an env var in Node.js Lambda?**

**A.** `process.env.TABLE_NAME`.

**Q2. [Medium] Does changing an env var restart anything?**

**A.** It updates the function configuration and new execution environments pick it up; old warm ones are replaced.

**Q3. [Hard] Best way to handle secrets with rotation?**

**A.** Secrets Manager with rotation, fetch with TTL cache (or the Parameters and Secrets Lambda extension) so rotation is picked up without redeploy.

## [90. Lambda Concurrency](../../cloud-notes/04-aws-compute/090-lambda-concurrency.md)

**Q1. [Easy] What happens on throttling?**

**A.** Sync callers get 429; async and stream/queue sources retry.

**Q2. [Medium] Reserved vs provisioned?**

**A.** Reserved = capacity guarantee and cap (free). Provisioned = warm environments to avoid cold starts (paid).

**Q3. [Hard] 200 req/s, 300 ms each. What concurrency?**

**A.** 200 × 0.3 = 60 concurrent, so reserve above ~60 plus headroom and check the account limit.

## [91. Lambda Cold Start](../../cloud-notes/04-aws-compute/091-lambda-cold-start.md)

**Q1. [Easy] What is a cold start?**

**A.** Latency from creating a new execution environment before the handler runs.

**Q2. [Medium] How do you measure it?**

**A.** `Init Duration` in the CloudWatch REPORT line, or X-Ray's Initialization segment.

**Q3. [Hard] An API needs p99 < 200 ms with spiky traffic. What do you do?**

**A.** Bundle small, arm64, init outside handler, tune memory, provisioned concurrency (or autoscaled) for the baseline; or move to Fargate if traffic is steady.

## [92. Lambda Pricing](../../cloud-notes/04-aws-compute/092-lambda-pricing.md)

**Q1. [Easy] What are the two cost components?**

**A.** Request count and duration × memory (GB-seconds).

**Q2. [Medium] How does memory affect cost and speed?**

**A.** CPU scales with memory; doubling memory may halve duration, giving similar or lower cost.

**Q3. [Hard] When is a VPS/Fargate cheaper than Lambda?**

**A.** Steady, high, constant traffic keeping compute busy 24/7; Lambda wins for spiky or low-volume workloads.

## [93. Lambda + API Gateway](../../cloud-notes/04-aws-compute/093-lambda-api-gateway.md)

**Q1. [Easy] Why API Gateway in front of Lambda?**

**A.** Public endpoint plus routing, auth, throttling, TLS.

**Q2. [Medium] What is proxy integration?**

**A.** Gateway passes the whole request as event to Lambda and returns Lambda's response as-is.

**Q3. [Hard] Can you run a NestJS/Express app on Lambda?**

**A.** Yes, with an adapter (e.g. serverless-http / @vendia/serverless-express) mapping events to the HTTP app; mind cold start and the 29-30 s API timeout.

## [94. API Gateway — Complete Guide](../../cloud-notes/04-aws-compute/094-api-gateway-complete-guide.md)

**Q1. [Easy] What does API Gateway do?**

**A.** Receives API calls and routes them to backends with auth, throttling and monitoring.

**Q2. [Medium] What is VPC Link?**

**A.** Lets API Gateway reach private resources (internal ALB/NLB) inside a VPC.

**Q3. [Hard] Design a secure public API for a private ECS service.**

**A.** API Gateway (custom domain, JWT authorizer, throttling, WAF) -> VPC Link -> internal ALB -> ECS tasks in private subnets.

## [95. API Gateway REST vs HTTP vs WebSocket](../../cloud-notes/04-aws-compute/095-api-gateway-rest-vs-http-vs-websocket.md)

**Q1. [Easy] Cheapest option for a Lambda proxy?**

**A.** HTTP API.

**Q2. [Medium] Which features does only REST API have?**

**A.** API keys + usage plans, request/response mapping, request validation, caching, WAF integration, private endpoints (as of my knowledge; verify docs).

**Q3. [Hard] Design live notifications for 10k users.**

**A.** WebSocket API with connections table in DynamoDB; backend publishes via PostToConnection (or use SNS/EventBridge fan-out Lambda); handle stale connections; consider IoT Core / AppSync for scale.

## [96. API Gateway Stages](../../cloud-notes/04-aws-compute/096-api-gateway-stages.md)

**Q1. [Easy] What is a stage?**

**A.** A named deployment of an API such as dev or prod with its own URL.

**Q2. [Medium] How does a Lambda alias combine with stage variables?**

**A.** Use `${stageVariables.alias}` in the integration so dev stage calls `dev` alias and prod calls `live`.

**Q3. [Hard] How to do a safe prod release?**

**A.** Canary on REST stage (small traffic % to new deployment) or weighted Lambda alias; watch alarms; promote or roll back.

## [97. API Gateway Auth](../../cloud-notes/04-aws-compute/097-api-gateway-auth.md)

**Q1. [Easy] Name API Gateway auth options.**

**A.** IAM, Cognito/JWT authorizer, Lambda authorizer, API keys (REST), mTLS.

**Q2. [Medium] JWT authorizer vs Lambda authorizer?**

**A.** JWT: built-in, no code, validates standard claims. Lambda: custom logic (DB lookups, legacy tokens) at extra latency and cost.

**Q3. [Hard] Implement multi-tenant authorization.**

**A.** JWT carries tenant claim; authorizer or backend checks scopes/tenant per route; pass tenantId in context; enforce data isolation in the backend (never trust the client).

## [98. ECS — Elastic Container Service](../../cloud-notes/04-aws-compute/098-ecs-elastic-container-service.md)

**Q1. [Easy] Fargate vs EC2 launch type?**

**A.** Fargate = serverless, no instances to manage; EC2 = you manage instances, cheaper at sustained scale and more control (GPUs, daemon).

**Q2. [Medium] ECS vs EKS?**

**A.** ECS is simpler and AWS-specific; EKS is managed Kubernetes, portable but more operational overhead.

**Q3. [Hard] Zero-downtime deploys?**

**A.** Rolling update with minimumHealthyPercent/maximumPercent plus ALB health checks and deployment circuit breaker; or CodeDeploy blue/green.

## [99. ECS Clusters + Services + Tasks](../../cloud-notes/04-aws-compute/099-ecs-clusters-services-tasks.md)

**Q1. [Easy] Task vs service?**

**A.** Task is a running instance; service maintains a desired count of tasks.

**Q2. [Medium] Why `awsvpc` networking?**

**A.** Each task gets its own ENI and security group, required for Fargate.

**Q3. [Hard] Tasks keep restarting. Debug?**

**A.** Check stopped task reason in console/`describe-tasks`, CloudWatch logs, image pull permissions (execution role/NAT or VPC endpoints), health check path/port, memory OOM, and security group to the DB.

## [100. ECS Task Definition](../../cloud-notes/04-aws-compute/100-ecs-task-definition.md)

**Q1. [Easy] What does a task definition contain?**

**A.** Containers, image, CPU/memory, ports, env/secrets, logging, roles, network mode.

**Q2. [Medium] Execution role vs task role?**

**A.** Execution role lets ECS pull images/fetch secrets/send logs; task role is what your code assumes at runtime.

**Q3. [Hard] How do secrets get in safely?**

**A.** `secrets` with valueFrom (Secrets Manager/SSM); injected as env at start; execution role needs read permission; rotate then force a new deployment.

## [101. ECS Fargate vs EC2](../../cloud-notes/04-aws-compute/101-ecs-fargate-vs-ec2.md)

**Q1. [Easy] What is the difference between Fargate and EC2 launch type?**

**A.** Fargate is serverless (no instances to manage); EC2 means you manage the cluster instances.

**Q2. [Medium] When pick EC2 over Fargate?**

**A.** GPUs, privileged/daemon workloads, very large tasks, or cheaper steady-state utilisation with bin-packing.

**Q3. [Hard] How do you mix both?**

**A.** Capacity providers: a service can use FARGATE, FARGATE_SPOT and EC2 ASG providers with base/weight strategy.

## [102. ECS with ALB](../../cloud-notes/04-aws-compute/102-ecs-with-alb.md)

**Q1. [Easy] Why an ALB for ECS?**

**A.** Stable endpoint, health checks, load balancing across tasks.

**Q2. [Medium] How are tasks registered?**

**A.** ECS service registers each task's ENI IP into the target group and deregisters on stop.

**Q3. [Hard] Deploys drop requests - why?**

**A.** Deregistration delay too short/long, no graceful SIGTERM handling, or minimumHealthyPercent too low. Handle SIGTERM and tune the delay.

## [103. ECS Auto Scaling](../../cloud-notes/04-aws-compute/103-ecs-auto-scaling.md)

**Q1. [Easy] What does ECS autoscaling change?**

**A.** The service DesiredCount.

**Q2. [Medium] Target tracking vs step scaling?**

**A.** Target tracking keeps a metric near a value automatically; step scaling uses explicit alarm thresholds and step sizes.

**Q3. [Hard] Tasks scale but stay PENDING on EC2 - why?**

**A.** No instance capacity. Use a capacity provider with managed scaling so the ASG grows too; Fargate avoids this.

## [104. ECS + ECR](../../cloud-notes/04-aws-compute/104-ecs-ecr.md)

**Q1. [Easy] Where does ECS pull images from?**

**A.** ECR (or any registry); auth via the task execution role.

**Q2. [Medium] Why OIDC instead of access keys in GitHub?**

**A.** Short-lived credentials, no secret to rotate or leak.

**Q3. [Hard] Task fails with CannotPullContainerError in private subnet?**

**A.** No route to ECR: add VPC endpoints (ecr.api, ecr.dkr, S3 gateway) or NAT, and check the execution role.

## [105. ECR - Container Registry](../../cloud-notes/04-aws-compute/105-ecr-container-registry.md)

**Q1. [Easy] How do you authenticate Docker to ECR?**

**A.** `aws ecr get-login-password` piped to `docker login`.

**Q2. [Medium] How do you stop deploying tampered tags?**

**A.** Immutable tag setting plus deploy by digest.

**Q3. [Hard] Share images across accounts?**

**A.** Repository policy granting the other account pull actions, plus IAM permission in that account; or cross-account replication.

## [106. EKS - Kubernetes Service](../../cloud-notes/04-aws-compute/106-eks-kubernetes-service.md)

**Q1. [Easy] What does AWS manage in EKS?**

**A.** The control plane; you manage nodes (unless Fargate/Auto Mode).

**Q2. [Medium] How do pods get AWS permissions?**

**A.** IRSA (OIDC-based service account roles) or EKS Pod Identity.

**Q3. [Hard] Pods can't get IPs - why?**

**A.** VPC CNI assigns VPC IPs from subnets/ENIs; subnet or instance ENI/IP limits exhausted. Use prefix delegation or bigger subnets.

## [107. EKS vs ECS](../../cloud-notes/04-aws-compute/107-eks-vs-ecs.md)

**Q1. [Easy] Which is simpler?**

**A.** ECS.

**Q2. [Medium] Why pick EKS?**

**A.** Kubernetes ecosystem, portability, custom controllers, existing K8s skills.

**Q3. [Hard] Cost differences?**

**A.** EKS adds a control-plane fee and more ops effort; compute cost (Fargate/EC2) is similar. ECS often cheaper in total cost of ownership for small teams.

## [108. Elastic Beanstalk](../../cloud-notes/04-aws-compute/108-elastic-beanstalk.md)

**Q1. [Easy] What is Beanstalk?**

**A.** PaaS orchestrating EC2, ALB and ASG for your app.

**Q2. [Medium] Rolling vs immutable deploy?**

**A.** Rolling updates instances in batches in place; immutable launches a fresh ASG, then swaps - safer rollback.

**Q3. [Hard] When avoid Beanstalk?**

**A.** Microservices needing fine control, containers at scale, or modern IaC pipelines - prefer ECS/App Runner.

## [109. App Runner](../../cloud-notes/04-aws-compute/109-app-runner.md)

**Q1. [Easy] What is App Runner for?**

**A.** Simple managed web apps/APIs from image or source.

**Q2. [Medium] How does it scale?**

**A.** Based on concurrent requests per instance between min and max sizes.

**Q3. [Hard] App Runner vs ECS Fargate?**

**A.** App Runner trades control (networking, sidecars, non-HTTP) for simplicity; Fargate offers full ECS features.

## [110. Batch Processing](../../cloud-notes/04-aws-compute/110-batch-processing.md)

**Q1. [Easy] What is AWS Batch?**

**A.** Managed batch job scheduler and compute.

**Q2. [Medium] Why jobs stay RUNNABLE?**

**A.** No capacity or can't launch compute (limits, network, wrong role).

**Q3. [Hard] Batch vs Lambda vs ECS tasks?**

**A.** Lambda has time limit (15 min); Batch handles long, heavy, queued/dependent jobs with Spot; plain ECS tasks lack queueing and priority.
