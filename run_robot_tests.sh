#!/bin/bash

echo "Running tests"

uv run python src/db_helper.py

echo "DB setup done"

uv run python3 src/index.py &

echo "started Flask server"

deadline=$((SECONDS + 30))
while true; do
  status=$(curl -s -o /dev/null -w '%{http_code}' --max-time 1 http://localhost:5001)
  if [[ "$status" == "200" ]]; then
    break
  fi
  if [[ $SECONDS -ge $deadline ]]; then
    echo "Flask server did not become ready before the timeout" >&2
    kill $(lsof -t -i:5001) 2>/dev/null || true
    exit 1
  fi
  sleep 1
done

echo "Flask server is ready"

uv run robot --variable HEADLESS:true src/story_tests

status=$?

kill $(lsof -t -i:5001)

exit $status