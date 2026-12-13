#!/usr/bin/env bash
# Creates the project issues on GitHub. Requires the GitHub CLI: `gh auth login` first.
set -euo pipefail
issue() { gh issue create --title "$1" --body "$2" --label task || true; }
gh label create task --color 0E8A16 --description "Project task" 2>/dev/null || true
issue "Backend: Task REST API (CRUD)"        "Flask API with /health and /tasks CRUD, < 150 lines, unit tests."
issue "Containerization: Dockerfile + compose" "Multi-stage non-root Dockerfile, docker-compose with Jaeger/Prometheus/Grafana."
issue "CI: lint + tests on GitHub Actions"   "Run flake8 and pytest with coverage on every PR."
issue "Observability: metrics"               "Expose /metrics (request count, latency histogram) with prometheus_client."
issue "Observability: structured logs"       "JSON logs for every request and errors, with request_id and trace_id."
issue "Observability: tracing"               "OpenTelemetry instrumentation exported to Jaeger via OTLP."
issue "Observability: Grafana dashboard"     "Provision Prometheus datasource + dashboard (rate, p95, errors)."
issue "Security: SAST"                       "Bandit + Semgrep + pip-audit in CI."
issue "Security: DAST"                       "OWASP ZAP API scan against the deployed service."
issue "CD: publish image to Docker Hub"      "Push latest + sha tags on main."
issue "Kubernetes: manifests + kind deploy"  "Namespace, ConfigMap, Deployment, Service, probes, deploy in CI on kind."
issue "Docs: README + final report"          "Setup, local run, Docker, API examples, report (1-2 pages)."
