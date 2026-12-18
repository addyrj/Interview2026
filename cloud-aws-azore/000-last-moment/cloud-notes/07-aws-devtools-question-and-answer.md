# Aws Devtools Q&A

## Important scenario Q&A

**Q. A CI project builds successfully but pushes the wrong image. What evidence prevents it?**

**A.** Record the commit, artifact digest and promotion metadata. Verify that the deployment consumes the digest produced by the approved build.

## [151. CodeCommit](../../cloud-notes/07-aws-devtools/151-codecommit.md)

**Q1. [Easy] How does CodeCommit authenticate?**

**A.** IAM (HTTPS credentials, SSH keys, or role-based helper).

**Q2. [Medium] How to trigger CI on push?**

**A.** EventBridge rule on repository state change -> CodePipeline/CodeBuild.

**Q3. [Hard] How do you migrate off it?**

**A.** `git clone --mirror`, push to the new remote, update webhooks and pipeline sources, rotate credentials.

## [152. CodeBuild](../../cloud-notes/07-aws-devtools/152-codebuild.md)

**Q1. [Easy] What file configures CodeBuild?**

**A.** buildspec.yml.

**Q2. [Medium] How to speed builds?**

**A.** Cache dependencies (S3 or local cache), smaller images, Docker layer caching.

**Q3. [Hard] Build inside a VPC to reach private RDS?**

**A.** Configure VPC, subnets and security groups on the project; ensure NAT or VPC endpoints for internet/ECR.

## [153. CodeDeploy](../../cloud-notes/07-aws-devtools/153-codedeploy.md)

**Q1. [Easy] What is appspec?**

**A.** Deployment instructions file (files + lifecycle hooks).

**Q2. [Medium] In-place vs blue/green?**

**A.** In-place updates existing instances; blue/green launches new ones and shifts traffic.

**Q3. [Hard] ECS canary 10% for 5 minutes?**

**A.** Deployment config CodeDeployDefault.ECSCanary10Percent5Minutes with alarms for rollback.

## [154. CodePipeline](../../cloud-notes/07-aws-devtools/154-codepipeline.md)

**Q1. [Easy] What are stages and actions?**

**A.** Stage = group; action = unit of work (build, deploy).

**Q2. [Medium] How to add manual approval?**

**A.** Approval action with SNS notification.

**Q3. [Hard] Cross-account deploy?**

**A.** Artifact bucket + KMS key shared, assume role in the target account.

## [155. CodeArtifact](../../cloud-notes/07-aws-devtools/155-codeartifact.md)

**Q1. [Easy] What is a domain?**

**A.** Grouping of repos sharing encryption and storage.

**Q2. [Medium] What are upstreams?**

**A.** Repos queried in order when a package is missing locally.

**Q3. [Hard] Prevent dependency confusion?**

**A.** Package origin controls blocking publish/upstream for internal package names.

## [156. AWS CDK - Infra as Code](../../cloud-notes/07-aws-devtools/156-aws-cdk-infra-as-code.md)

**Q1. [Easy] What does cdk synth do?**

**A.** Generates the CloudFormation template.

**Q2. [Medium] L1 vs L2 vs L3 constructs?**

**A.** L1 = raw CFN (CfnBucket), L2 = curated defaults, L3 = patterns.

**Q3. [Hard] CDK vs Terraform?**

**A.** CDK ties to CloudFormation (state managed by AWS); Terraform is multi-cloud with its own state.

## [157. CloudFormation Basics](../../cloud-notes/07-aws-devtools/157-cloudformation-basics.md)

**Q1. [Easy] Stack?**

**A.** A deployed collection of resources from one template.

**Q2. [Medium] What is a change set?**

**A.** Preview of what an update will add/modify/replace.

**Q3. [Hard] Stack stuck in UPDATE_ROLLBACK_FAILED?**

**A.** Fix the blocking resource, then continue-update-rollback (optionally skipping resources).

## [158. SAM - Serverless App Model](../../cloud-notes/07-aws-devtools/158-sam-serverless-app-model.md)

**Q1. [Easy] What is the Transform line?**

**A.** Tells CloudFormation to expand SAM resources.

**Q2. [Medium] SAM vs CDK?**

**A.** SAM is a serverless-focused template syntax; CDK is general-purpose code.

**Q3. [Hard] Gradual Lambda deployment?**

**A.** AutoPublishAlias + DeploymentPreference (Canary/Linear) using CodeDeploy.

## [159. X-Ray - Distributed Tracing](../../cloud-notes/07-aws-devtools/159-x-ray-distributed-tracing.md)

**Q1. [Easy] Segment vs subsegment?**

**A.** Segment = a service's work; subsegment = downstream call or code block.

**Q2. [Medium] How does a trace cross services?**

**A.** Propagated via X-Amzn-Trace-Id header.

**Q3. [Hard] How to reduce cost?**

**A.** Sampling rules (e.g. 5% + first request per second), filter noisy health checks.

## [160. AWS SDK (Node.js + Python)](../../cloud-notes/07-aws-devtools/160-aws-sdk-nodejs-python.md)

**Q1. [Easy] Where do SDK credentials come from?**

**A.** The default provider chain (env, profile, role).

**Q2. [Medium] JS v2 vs v3?**

**A.** v3 is modular, uses `client.send(Command)`, and is the maintained line; v2 is end-of-support.

**Q3. [Hard] Handling throttling?**

**A.** SDK retries with exponential backoff and jitter; tune max attempts and make calls idempotent.

## [161. GitHub Actions + AWS](../../cloud-notes/07-aws-devtools/161-github-actions-aws.md)

**Q1. [Easy] What triggers a workflow?**

**A.** Events in `on:` such as push, pull_request, schedule, workflow_dispatch.

**Q2. [Medium] How do you share artifacts between jobs?**

**A.** `actions/upload-artifact` and `download-artifact`, or push to ECR/S3; jobs run on separate machines.

**Q3. [Hard] How do you secure deploys to production?**

**A.** OIDC role with trust condition on repo and branch, GitHub Environments with required reviewers, pinned action versions (SHA), minimal `permissions:`.

## [162. OIDC Auth for GitHub Actions](../../cloud-notes/07-aws-devtools/162-oidc-auth-github-actions.md)

**Q1. [Easy] Why OIDC over access keys?**

**A.** Short-lived, no secrets to store or rotate.

**Q2. [Medium] Which claims should the trust policy check?**

**A.** `aud` = sts.amazonaws.com and `sub` restricted to repo and ref or environment.

**Q3. [Hard] How do you give prod deploy only to approved runs?**

**A.** Use a GitHub Environment `production` with reviewers and set `sub` to `repo:ORG/REPO:environment:production`.

## [163. Deploying Node.js to ECS](../../cloud-notes/07-aws-devtools/163-deploying-nodejs-to-ecs.md)

**Q1. [Easy] What is a task definition?**

**A.** A JSON blueprint: image, CPU/memory, ports, env, logging, roles.

**Q2. [Medium] Execution role vs task role?**

**A.** Execution role lets ECS pull from ECR/write logs/read secrets at start; task role is what your app code uses for AWS APIs.

**Q3. [Hard] How do you get zero-downtime and auto rollback?**

**A.** Rolling update with min healthy 100%, max 200%, deployment circuit breaker with rollback enabled, ALB health checks; or CodeDeploy blue/green.

## [164. Deploying FastAPI to ECS](../../cloud-notes/07-aws-devtools/164-deploying-fastapi-to-ecs.md)

**Q1. [Easy] Why `awsvpc` network mode?**

**A.** Each task gets its own ENI and security group; required for Fargate.

**Q2. [Medium] How do you scale FastAPI tasks?**

**A.** Application Auto Scaling target tracking on CPU or ALBRequestCountPerTarget.

**Q3. [Hard] Gunicorn workers vs more tasks?**

**A.** Prefer one uvicorn process per small task and scale tasks horizontally; use `gunicorn -k uvicorn.workers.UvicornWorker` only if you need multiple workers per larger task.

## [165. Deploying React to S3+CloudFront](../../cloud-notes/07-aws-devtools/165-deploying-react-to-s3-cloudfront.md)

**Q1. [Easy] Why CloudFront in front of S3?**

**A.** HTTPS with custom domain, caching, lower latency, bucket stays private.

**Q2. [Medium] How does client-side routing work?**

**A.** Custom error responses map 403/404 to `/index.html` with status 200.

**Q3. [Hard] Invalidate or version files?**

**A.** Version (hash in filename) for assets, invalidate only index.html; invalidations beyond the free monthly allowance cost money.
