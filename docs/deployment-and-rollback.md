# Deployment and rollback checklist

A generic checklist for a Kubernetes deployment. Adjust names to your own environment.

## Before the deploy

- [ ] Tests are green on the commit that will be deployed
- [ ] The image exists in the registry with the commit SHA as its tag
- [ ] No other deploy is running on the same environment
- [ ] You know the previous good version (`kubectl rollout history deployment/<name>`)
- [ ] Config and secrets the new version needs already exist in the cluster
- [ ] Someone knows the deploy is happening (team channel)

## Deploy

```bash
# set the new image and wait for the rollout
kubectl set image deployment/<name> app=<registry>/<image>:<sha>
kubectl rollout status deployment/<name> --timeout=120s
```

In this repo the pipeline does the same with `kubectl apply` on the manifests.

## Verify

```bash
kubectl get pods -l app=<name>                    # all Running and READY
kubectl logs deployment/<name> --tail=50          # no errors at startup
kubectl get deployment <name> -o jsonpath='{.spec.template.spec.containers[0].image}'
curl -fsS http://<service>/health
curl -fsS http://<service>/version                # shows the SHA that is running
```

Also check the dashboards for a few minutes: error rate, latency, restarts.

## Rollback

Roll back first, investigate after.

```bash
kubectl rollout undo deployment/<name>                       # previous revision
kubectl rollout undo deployment/<name> --to-revision=<n>     # a specific one
kubectl rollout status deployment/<name>
```

Or redeploy the previous image SHA through the pipeline. After a rollback, repeat the Verify step.

## What to write down afterwards

- What was deployed (SHA), when, by whom
- What went wrong and how it was noticed
- What will prevent it next time

## Tip

If a rollback does not help, check whether a config or secret changed together with the image.
