IMAGE ?= $(DOCKERHUB_USER)/task-api

.PHONY: install test lint sast run up down k8s-up k8s-deploy k8s-down

install:      ## Install dependencies
	pip install -r requirements.txt -r requirements-dev.txt
test:         ## Unit tests with coverage
	pytest --cov=app
lint:
	flake8 app tests
sast:         ## Static security scan
	bandit -r app -ll && pip-audit -r requirements.txt
run:          ## Run API locally (dev server)
	python -m app.main
up:           ## Full stack: API + Jaeger + Prometheus + Grafana
	docker compose up -d --build
down:
	docker compose down
k8s-up:       ## Create local kind cluster
	kind create cluster --name devops --config kind-config.yaml
k8s-deploy:   ## Build, load into kind and deploy
	docker build -t task-api:local .
	kind load docker-image task-api:local --name devops
	kubectl apply -f k8s/
	kubectl -n task-api set image deployment/task-api task-api=task-api:local
	kubectl -n task-api rollout status deployment/task-api
k8s-down:
	kind delete cluster --name devops
