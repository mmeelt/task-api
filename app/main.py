"""Task API - a tiny REST service instrumented for DevOps (metrics, logs, traces)."""
import os
import threading
import time
import uuid

from flask import Flask, Response, g, jsonify, request
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from werkzeug.exceptions import HTTPException

from app.observability import LATENCY, REQUESTS, SERVICE_NAME, TASKS_GAUGE, VERSION, log, tracer

# ---------- App + in-memory storage ----------
app = Flask(__name__)
FlaskInstrumentor().instrument_app(app)
TASKS = {}
LOCK = threading.Lock()


@app.before_request
def start_timer():
    g.start = time.perf_counter()
    g.request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))


@app.after_request
def record(response):
    endpoint = request.url_rule.rule if request.url_rule else "unmatched"
    duration = time.perf_counter() - g.get("start", time.perf_counter())
    REQUESTS.labels(request.method, endpoint, response.status_code).inc()
    LATENCY.labels(request.method, endpoint).observe(duration)
    response.headers["X-Request-ID"] = g.get("request_id", "")
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Cache-Control"] = "no-store"
    response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
    if endpoint != "/metrics":
        log.info("request", extra={"fields": {
            "request_id": g.get("request_id"), "method": request.method, "path": request.path,
            "status": response.status_code, "duration_ms": round(duration * 1000, 2)}})
    return response


@app.errorhandler(HTTPException)
def http_error(err):
    return jsonify(error=err.name, detail=err.description), err.code


@app.errorhandler(Exception)
def unhandled_error(err):
    log.exception("unhandled_error", extra={"fields": {"path": request.path}})
    return jsonify(error="Internal Server Error"), 500


def validate(payload, partial=False):
    if not isinstance(payload, dict):
        return "JSON body required"
    if not partial and not str(payload.get("title", "")).strip():
        return "'title' is required"
    if "done" in payload and not isinstance(payload["done"], bool):
        return "'done' must be a boolean"
    return None


@app.get("/health")
def health():
    return jsonify(status="ok", service=SERVICE_NAME, version=VERSION)


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


@app.get("/tasks")
def list_tasks():
    return jsonify(list(TASKS.values()))


@app.post("/tasks")
def create_task():
    payload = request.get_json(silent=True)
    if error := validate(payload):
        return jsonify(error=error), 400
    with tracer.start_as_current_span("store.create"), LOCK:
        task = {"id": str(uuid.uuid4()), "title": payload["title"].strip(), "done": payload.get("done", False)}
        TASKS[task["id"]] = task
        TASKS_GAUGE.set(len(TASKS))
    log.info("task_created", extra={"fields": {"task_id": task["id"]}})
    return jsonify(task), 201


@app.get("/tasks/<task_id>")
def get_task(task_id):
    task = TASKS.get(task_id)
    return (jsonify(task), 200) if task else (jsonify(error="Task not found"), 404)


@app.put("/tasks/<task_id>")
def update_task(task_id):
    payload = request.get_json(silent=True)
    if error := validate(payload, partial=True):
        return jsonify(error=error), 400
    with tracer.start_as_current_span("store.update"), LOCK:
        if task_id not in TASKS:
            return jsonify(error="Task not found"), 404
        TASKS[task_id].update({k: payload[k] for k in ("title", "done") if k in payload})
        return jsonify(TASKS[task_id])


@app.delete("/tasks/<task_id>")
def delete_task(task_id):
    with tracer.start_as_current_span("store.delete"), LOCK:
        if TASKS.pop(task_id, None) is None:
            return jsonify(error="Task not found"), 404
        TASKS_GAUGE.set(len(TASKS))
    return "", 204


if __name__ == "__main__":
    app.run(host=os.getenv("HOST", "127.0.0.1"), port=int(os.getenv("PORT", "8000")))
