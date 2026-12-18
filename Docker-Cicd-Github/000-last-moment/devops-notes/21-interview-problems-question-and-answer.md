# Interview Problems Q&A

## Important scenario Q&A

**Q. A deploy script builds on the server from the latest branch head. What would you change?**

**A.** Promote an artifact from a reviewed commit by digest. Retain a compatible prior revision and verify recovery.

## [481. Write Dockerfile for Node.js App](../../devops-notes/21-interview-problems/481-write-dockerfile-for-node-js-app/notes.md)

**Q. What is the main interview takeaway from Write Dockerfile for Node.js App?**

**A.** A Node Dockerfile should install from the lockfile, build if needed, and copy required runtime files into a smaller non-root image.

**Q. How can you practise or verify this topic?**

**A.** Build a sample app and verify its process starts, binds the configured port and responds to a smoke request.

[Worked example from the Docker notes](../../devops-notes/04-dockerfile/094-multi-stage-build-for-nodejs.md) · [Docker documentation](https://docs.docker.com/)

## [482. Write Dockerfile for Python App](../../devops-notes/21-interview-problems/482-write-dockerfile-for-python-app/notes.md)

**Q. What is the main interview takeaway from Write Dockerfile for Python App?**

**A.** A Python Dockerfile should pin dependencies, keep caches out of runtime, and start the application with an explicit process command.

**Q. How can you practise or verify this topic?**

**A.** Build a fixture service and run a request against it without any build-time credentials.

[Worked example from the Docker notes](../../devops-notes/04-dockerfile/095-multi-stage-build-for-python.md) · [Docker documentation](https://docs.docker.com/)

## [483. Write Dockerfile for React App](../../devops-notes/21-interview-problems/483-write-dockerfile-for-react-app/notes.md)

**Q. What is the main interview takeaway from Write Dockerfile for React App?**

**A.** Build static React assets in a build stage and serve the output with a static server configured for the routing model.

**Q. How can you practise or verify this topic?**

**A.** Refresh a nested route and verify the server returns the app shell while missing assets still fail correctly.

[Worked example from the Docker notes](../../devops-notes/04-dockerfile/096-multi-stage-build-for-react.md) · [Docker documentation](https://docs.docker.com/)

## [484. Write Multi-Stage Dockerfile](../../devops-notes/21-interview-problems/484-write-multi-stage-dockerfile/notes.md)

**Q. What is the main interview takeaway from Write Multi-Stage Dockerfile?**

**A.** Use separate stages for tools and runtime. Copy only intended outputs into the final image.

**Q. How can you practise or verify this topic?**

**A.** Inspect final layers and confirm build tools and source-only files are absent.

[Worked example from the Docker notes](../../devops-notes/04-dockerfile/093-multi-stage-build-complete-guide.md) · [Docker documentation](https://docs.docker.com/)

## [485. Write Docker Compose](../../devops-notes/21-interview-problems/485-write-docker-compose/notes.md)

**Q. What is the main interview takeaway from Write Docker Compose?**

**A.** Compose should define service dependencies, health, networks and persistence. Users and containers may need different host names.

**Q. How can you practise or verify this topic?**

**A.** Run a local frontend, API and database; confirm the API resolves the database by service name and that data survives restart.

[Worked example from the Docker notes](../../devops-notes/09-docker-compose/209-react-nodejs-db-compose-example.md) · [Docker documentation](https://docs.docker.com/)

## [486. Fix Dockerfile Layer Cache Issue](../../devops-notes/21-interview-problems/486-fix-dockerfile-layer-cache-issue/notes.md)

**Q. What is the main interview takeaway from Fix Dockerfile Layer Cache Issue?**

**A.** Layer cache reuse depends on instruction inputs and order. Copy dependency manifests before frequently changing source when suitable.

**Q. How can you practise or verify this topic?**

**A.** Change only source and check that the dependency install layer is reused. Then change the lockfile and check it is rebuilt.

[Related Docker lesson](../../devops-notes/04-dockerfile/091-optimizing-layer-cache.md) · [Docker documentation](https://docs.docker.com/)

## [487. Fix Docker Permission Issue](../../devops-notes/21-interview-problems/487-fix-docker-permission-issue/notes.md)

**Q. What is the main interview takeaway from Fix Docker Permission Issue?**

**A.** Align image user, file ownership and volume permissions with the runtime requirements.

**Q. How can you practise or verify this topic?**

**A.** Reproduce a write failure on a local volume, fix ownership for the app user and confirm privileged mode is unnecessary.

[Related Docker lesson](../../devops-notes/07-docker-volumes/162-volume-permissions.md) · [Docker documentation](https://docs.docker.com/)

## [488. Fix Docker Networking Issue](../../devops-notes/21-interview-problems/488-fix-docker-networking-issue/notes.md)

**Q. What is the main interview takeaway from Fix Docker Networking Issue?**

**A.** Containers have separate localhost addresses. On a shared Compose network, reach peers through their service names and container ports.

**Q. How can you practise or verify this topic?**

**A.** Change a local API's database host from localhost to its service name and verify the connection.

[Worked example from the Docker notes](../../devops-notes/09-docker-compose/207-nodejs-postgresql-redis-compose-example.md) · [Docker documentation](https://docs.docker.com/)

## [489. Write CI Pipeline for Node.js](../../devops-notes/21-interview-problems/489-write-ci-pipeline-for-node-js/notes.md)

**Q. What is the main interview takeaway from Write CI Pipeline for Node.js?**

**A.** Run a Node CI workflow with a pinned runtime, reproducible install, lint, tests and an optional build.

**Q. How can you practise or verify this topic?**

**A.** Introduce a failing test and verify no deploy job can start.

[Worked example from the Docker notes](../../devops-notes/13-ci-pipeline/326-ci-pipeline-for-nodejs.md) · [GitHub Actions documentation](https://docs.github.com/en/actions)

## [490. Write CI Pipeline for Python](../../devops-notes/21-interview-problems/490-write-ci-pipeline-for-python/notes.md)

**Q. What is the main interview takeaway from Write CI Pipeline for Python?**

**A.** Use the project's Python version and locked dependencies, then run lint or type checks and tests.

**Q. How can you practise or verify this topic?**

**A.** Add a failing route test and confirm CI reports the failure before packaging.

[Worked example from the Docker notes](../../devops-notes/13-ci-pipeline/327-ci-pipeline-for-python-fastapi.md) · [GitHub Actions documentation](https://docs.github.com/en/actions)

## [491. Write CD Pipeline to VPS](../../devops-notes/21-interview-problems/491-write-cd-pipeline-to-vps/notes.md)

**Q. What is the main interview takeaway from Write CD Pipeline to VPS?**

**A.** A VPS deployment needs scoped access, immutable artifacts and explicit service health and rollback.

**Q. How can you practise or verify this topic?**

**A.** In staging, deploy an image by digest and restore the prior digest after a failed smoke check.

[Worked example from the Docker notes](../../devops-notes/14-cd-pipeline/340-deploy-to-vps-ssh.md) · [GitHub Actions documentation](https://docs.github.com/en/actions)

## [492. Write CD Pipeline to AWS ECS](../../devops-notes/21-interview-problems/492-write-cd-pipeline-to-aws-ecs/notes.md)

**Q. What is the main interview takeaway from Write CD Pipeline to AWS ECS?**

**A.** ECS deployment updates a task definition and service. Keep task roles and rollout verification explicit.

**Q. How can you practise or verify this topic?**

**A.** Register a fixture task revision, wait for service stability and verify the running digest.

[Worked example from the Docker notes](../../devops-notes/16-aws-docker-gha/386-deploy-to-ecs-with-github-actions.md) · [GitHub Actions documentation](https://docs.github.com/en/actions)

## [493. Write CD Pipeline to Vercel](../../devops-notes/21-interview-problems/493-write-cd-pipeline-to-vercel/notes.md)

**Q. What is the main interview takeaway from Write CD Pipeline to Vercel?**

**A.** A Vercel deployment workflow should separate preview and production credentials and use environment-specific configuration.

**Q. How can you practise or verify this topic?**

**A.** Check a preview deploy from an allowed branch and require protected production promotion.

[Worked example from the Docker notes](../../devops-notes/14-cd-pipeline/346-deploy-to-vercel.md) · [GitHub Actions documentation](https://docs.github.com/en/actions)

## [494. Write Complete Pipeline](../../devops-notes/21-interview-problems/494-write-complete-pipeline/notes.md)

**Q. What is the main interview takeaway from Write Complete Pipeline?**

**A.** Gate building and pushing on tests, then pass the resulting artifact digest into deploy and verify it.

**Q. How can you practise or verify this topic?**

**A.** Trace a staging release from commit through test, build, push and smoke result.

[Worked example from the Docker notes](../../devops-notes/15-real-pipelines/361-complete-nodejs-pipeline.md) · [GitHub Actions documentation](https://docs.github.com/en/actions)

## [495. Write Reusable Workflow](../../devops-notes/21-interview-problems/495-write-reusable-workflow/notes.md)

**Q. What is the main interview takeaway from Write Reusable Workflow?**

**A.** A reusable workflow defines typed inputs, output contracts and clearly scoped secrets.

**Q. How can you practise or verify this topic?**

**A.** Call a build workflow from two fixture repositories and verify the expected artifact ID is surfaced.

[Worked example from the Docker notes](../../devops-notes/12-github-actions-deep/298-reusable-workflows.md) · [GitHub Actions documentation](https://docs.github.com/en/actions)

## [496. Write Matrix Build](../../devops-notes/21-interview-problems/496-write-matrix-build/notes.md)

**Q. What is the main interview takeaway from Write Matrix Build?**

**A.** A matrix runs the same checks over supported combinations. Configure failure behavior and cap unnecessary jobs.

**Q. How can you practise or verify this topic?**

**A.** Test two runtimes and two operating systems, excluding one unsupported pair.

[Worked example from the Docker notes](../../devops-notes/12-github-actions-deep/293-matrix-build.md) · [GitHub Actions documentation](https://docs.github.com/en/actions)

## [497. Setup Environment Secrets](../../devops-notes/21-interview-problems/497-setup-environment-secrets/notes.md)

**Q. What is the main interview takeaway from Setup Environment Secrets?**

**A.** Environment secrets belong to the intended deployment job and environment. Keep them out of build artifacts and logs.

**Q. How can you practise or verify this topic?**

**A.** Prove a preview worker cannot access a staging deployment credential.

[Related Docker lesson](../../devops-notes/12-github-actions-deep/280-environment-secrets.md) · [GitHub Actions documentation](https://docs.github.com/en/actions)

## [498. Setup OIDC AWS Authentication](../../devops-notes/21-interview-problems/498-setup-oidc-aws-authentication/notes.md)

**Q. What is the main interview takeaway from Setup OIDC AWS Authentication?**

**A.** Use GitHub's OIDC token with an AWS role that restricts trusted claims and grants minimal permissions.

**Q. How can you practise or verify this topic?**

**A.** In a test account, verify an authorized branch can assume the role and an unauthorized branch cannot.

[Worked example from the Docker notes](../../devops-notes/16-aws-docker-gha/394-oidc-authentication-no-long-lived-keys.md) · [GitHub Actions documentation](https://docs.github.com/en/actions)

## [499. Write Rollback Pipeline](../../devops-notes/21-interview-problems/499-write-rollback-pipeline/notes.md)

**Q. What is the main interview takeaway from Write Rollback Pipeline?**

**A.** An explicit rollback input should identify a known-good immutable artifact and preserve deployment history.

**Q. How can you practise or verify this topic?**

**A.** Roll back a failed staging release and confirm the older service revision passes its post-deploy checks.

[Worked example from the Docker notes](../../devops-notes/14-cd-pipeline/356-rollback-strategy.md) · [GitHub Actions documentation](https://docs.github.com/en/actions)

## [500. Debug Failed Pipeline](../../devops-notes/21-interview-problems/500-debug-failed-pipeline/notes.md)

**Q. What is the main interview takeaway from Debug Failed Pipeline?**

**A.** Diagnose the earliest failing step and compare inputs, environment and logs with a known-good run.

**Q. How can you practise or verify this topic?**

**A.** Reproduce a bad fixture build, classify the failure and show a targeted correction.

[Related Docker lesson](../../devops-notes/13-ci-pipeline/304-setup-nodejs-actions-setup-node.md) · [GitHub Actions documentation](https://docs.github.com/en/actions)

## [501. Optimize Slow Pipeline](../../devops-notes/21-interview-problems/501-optimize-slow-pipeline/notes.md)

**Q. What is the main interview takeaway from Optimize Slow Pipeline?**

**A.** Measure durations and critical path before introducing caching or parallel jobs.

**Q. How can you practise or verify this topic?**

**A.** Improve a fixture pipeline and show the timing difference across cold and warm runs.

[Related Docker lesson](../../devops-notes/13-ci-pipeline/306-cache-dependencies.md) · [GitHub Actions documentation](https://docs.github.com/en/actions)

## [502. Write Monorepo Pipeline](../../devops-notes/21-interview-problems/502-write-monorepo-pipeline/notes.md)

**Q. What is the main interview takeaway from Write Monorepo Pipeline?**

**A.** A monorepo pipeline maps changes to affected projects and shared dependencies. Required checks need stable reporting.

**Q. How can you practise or verify this topic?**

**A.** Modify a shared fixture library and confirm dependent projects rebuild while unrelated jobs are skipped.

[Related Docker lesson](../../devops-notes/13-ci-pipeline/330-monorepo-ci-strategy.md) · [GitHub Actions documentation](https://docs.github.com/en/actions)

## [503. Setup Docker Scout Scanning](../../devops-notes/21-interview-problems/503-setup-docker-scout-scanning/notes.md)

**Q. What is the main interview takeaway from Setup Docker Scout Scanning?**

**A.** Docker Scout analyzes images for dependency and policy information. Scan the deployed digest and record the policy decision.

**Q. How can you practise or verify this topic?**

**A.** Scan a staging image, review an actionable finding and document a safer rebuilt image.

[Worked example from the Docker notes](../../devops-notes/05-docker-images/120-docker-scout.md) · [GitHub Actions documentation](https://docs.github.com/en/actions)

## [504. Write Deployment Notification](../../devops-notes/21-interview-problems/504-write-deployment-notification/notes.md)

**Q. What is the main interview takeaway from Write Deployment Notification?**

**A.** Notifications should report environment, revision, outcome and a link to evidence without sensitive payloads.

**Q. How can you practise or verify this topic?**

**A.** Use a mock receiver to test success, failure and retried deliveries.

[Worked example from the Docker notes](../../devops-notes/14-cd-pipeline/357-deployment-notifications.md) · [GitHub Actions documentation](https://docs.github.com/en/actions)

## [505. Complete DevOps Setup](../../devops-notes/21-interview-problems/505-complete-devops-setup/notes.md)

**Q. What is the main interview takeaway from Complete DevOps Setup?**

**A.** A complete delivery setup joins reproducible builds, isolated credentials, verified releases, monitoring and recovery.

**Q. How can you practise or verify this topic?**

**A.** Draw the pipeline end to end, run a staged failure, and show where change approval, smoke checks and rollback occur.

[Worked example from the Docker notes](../../devops-notes/15-real-pipelines/361-complete-nodejs-pipeline.md)
