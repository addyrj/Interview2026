# 486. Fix Dockerfile Layer Cache Issue

Layer cache reuse depends on instruction inputs and order. Copy dependency manifests before frequently changing source when suitable.

## Practice brief

Change only source and check that the dependency install layer is reused. Then change the lockfile and check it is rebuilt.

[Related Docker lesson](../../04-dockerfile/091-optimizing-layer-cache.md) · [Docker documentation](https://docs.docker.com/)
