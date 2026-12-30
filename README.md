# cicd-demo

A small CI/CD example: every push to `main` is tested, built into a Docker image, pushed to GitHub Container Registry and deployed to Kubernetes, then checked with a smoke test. If the deploy fails, it rolls back.

The app is deliberately tiny (a Python HTTP service with `/health` and `/version`). The point is the pipeline around it.

## Pipeline

```mermaid
flowchart LR
    A[Push / Pull request] --> B[Test]
    B --> C[Build Docker image]
    C -->|pull request: stop here| X[No push, no deploy]
    C -->|main| D[Push image to GHCR]
    D --> E[Deploy to Kubernetes]
    E --> F{Smoke test}
    F -->|ok| G[Done]
    F -->|fails| H[Rollback]
```

| Stage | What happens |
|---|---|
| Test | Syntax check and unit tests (`python -m unittest`) |
| Build | Docker image built with the commit SHA as version; tagged `:<sha>` and `:latest` |
| Push | Only on `main`. Pull requests build the image but do not push it |
| Deploy | `kubectl apply` of the manifests in `k8s/`, then `kubectl rollout status` |
| Smoke test | Calls `/health` and checks that `/version` returns the SHA that was just deployed |
| Rollback | On failure: `kubectl rollout undo` |

The workflow is in `.github/workflows/ci-cd.yml`.

## Honest note about the deploy target

GitHub Actions has no permanent cluster here. The deploy job creates a throwaway [kind](https://kind.sigs.k8s.io/) cluster inside the runner, deploys to it, tests it and throws it away. The steps are the same as for a real cluster; only the cluster (and its credentials) would differ. `.gitlab-ci.yml` shows how the same flow looks on GitLab CI against a real cluster (untested example).

## Layout

```
app/app.py                  the service
tests/test_app.py           unit tests (also starts a real server on a free port)
Dockerfile                  python:3.12-slim, runs as non-root user
k8s/deployment.yaml         2 replicas, rolling update, health probes, resource requests
k8s/service.yaml            ClusterIP service
.github/workflows/ci-cd.yml GitHub Actions pipeline
.gitlab-ci.yml              the same idea for GitLab CI (example)
docs/deployment-and-rollback.md   deploy and rollback checklist
```

## Run locally

```bash
python -m unittest discover -s tests -v
APP_VERSION=local python -m app.app          # then: curl localhost:8080/health
docker build --build-arg APP_VERSION=local -t cicd-demo .
docker run --rm -p 8080:8080 cicd-demo
```

## Things worth noticing

- Rolling update with `maxUnavailable: 0`: the old pods stay until the new ones are ready.
- Readiness probe: traffic only reaches pods that pass `/health`. Liveness probe restarts a hung container.
- The image version is the commit SHA, so `/version` always tells you what is really running.
- `revisionHistoryLimit: 5` keeps old ReplicaSets, which is what makes `rollout undo` possible.
- The workflow only has the permissions it needs (`contents: read`, `packages: write`) and uses the built-in `GITHUB_TOKEN`; there are no stored secrets.

## Image tags

Every build is tagged with the full commit SHA, plus `:latest` for convenience. Deploy by SHA, never by `:latest`, so a rollback always points to a known build.
