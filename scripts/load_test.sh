#!/usr/bin/env bash
# Generates traffic so metrics / dashboards / traces have data. Usage: ./scripts/load_test.sh [base_url] [count]
BASE=${1:-http://localhost:8000}; N=${2:-50}
for i in $(seq 1 "$N"); do
  id=$(curl -s -X POST "$BASE/tasks" -H 'Content-Type: application/json' -d "{\"title\":\"task $i\"}" | python3 -c 'import sys,json;print(json.load(sys.stdin)["id"])')
  curl -s "$BASE/tasks/$id" >/dev/null
  curl -s -X PUT "$BASE/tasks/$id" -H 'Content-Type: application/json' -d '{"done":true}' >/dev/null
  curl -s "$BASE/tasks/does-not-exist" >/dev/null          # 404s for the error panel
  [ $((i % 3)) -eq 0 ] && curl -s -X DELETE "$BASE/tasks/$id" >/dev/null
done
echo "Sent ~$((N*4)) requests to $BASE"
