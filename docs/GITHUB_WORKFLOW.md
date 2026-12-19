# GitHub workflow (issues → branches → PRs → reviews)

This part is graded on **your process**, so it must happen on GitHub, step by step. Do not push everything in one commit.

## 1. Create the repo and the board

```bash
git init && git add README.md .gitignore && git commit -m "chore: initial commit"
gh repo create task-api --public --source . --push
./scripts/create_issues.sh          # creates the 12 task issues
```

Then create a **GitHub Project** (board view: Todo / In progress / Done) and add the issues to it.

## 2. One issue = one branch = one PR

Suggested order (each line is one PR):

| # | Branch | Files to add | Closes |
|---|---|---|---|
| 1 | `feat/api` | `app/main.py` (without observability), `tests/`, `requirements*.txt` | Backend issue |
| 2 | `ci/tests` | `.github/workflows/ci-cd.yml` (test job only), `.flake8` | CI issue |
| 3 | `feat/docker` | `Dockerfile`, `.dockerignore`, `docker-compose.yml` (api only) | Docker issue |
| 4 | `feat/metrics` | `/metrics`, Prometheus in compose | Metrics issue |
| 5 | `feat/logging` | JSON logger | Logs issue |
| 6 | `feat/tracing` | OpenTelemetry + Jaeger | Tracing issue |
| 7 | `feat/grafana` | `observability/grafana/` | Dashboard issue |
| 8 | `ci/sast` | `sast` job | SAST issue |
| 9 | `ci/docker-push` | `build` job + secrets | CD issue |
| 10 | `feat/k8s` | `k8s/`, `kind-config.yaml`, `deploy-and-dast` job | K8s + DAST issues |
| 11 | `docs/readme-report` | `README.md`, `REPORT.md` | Docs issue |

For each:

```bash
git checkout main && git pull
git checkout -b feat/metrics
# ... add files ...
git add . && git commit -m "feat(metrics): expose Prometheus /metrics endpoint"
git push -u origin feat/metrics
gh pr create --fill --body "Closes #4"
```

Wait for the CI to pass, then merge (Squash and merge). Use [Conventional Commits](https://www.conventionalcommits.org/) (`feat:`, `fix:`, `ci:`, `docs:`, `chore:`).

Protect `main`: Settings → Branches → Add rule → *Require a pull request* + *Require status checks to pass*.

## 3. Peer review (graded on the feedback YOU give)

Add a classmate as collaborator, ask them to review one of your PRs, and review one of theirs.
Good review comments are **specific, justified and kind**, and propose a fix. Examples:

- "In `Dockerfile` line 3, the base image is `python:latest`. Pinning a version (`python:3.12-slim`) would make builds reproducible and the image smaller. What do you think?"
- "The `/tasks` POST handler doesn't validate that `title` is a string, so `{"title": 123}` returns 500. Could you add a check and a test for it?"
- "Nice use of a multi-stage build! Small suggestion: add `USER` so the container doesn't run as root. Trivy/Kubernetes `runAsNonRoot` would flag it."
- "The CI installs dependencies without cache; `actions/setup-python` has `cache: pip`, which would cut the job time."
- "Logs are plain `print()`; switching to JSON would let you filter by status or path in Loki/ELK. Happy to share how I did it."

Avoid: "LGTM" alone, "this is wrong", or comments with no explanation. Use *Request changes* when something is actually broken, *Approve* otherwise.
