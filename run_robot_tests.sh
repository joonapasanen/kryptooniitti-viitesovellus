#!/bin/bash

echo "Running tests"

uv run python src/db_helper.py

echo "DB setup done"

uv run python3 src/index.py &

echo "started Flask server"

attempt=0
while [[ "$(curl -s -o /dev/null -w '%{http_code}' --max-time 1 http://localhost:5001)" != "200" ]]; do
  if [[ $attempt -ge 30 ]]; then
    echo "Flask server did not become ready within 30 seconds" >&2
    kill $(lsof -t -i:5001) 2>/dev/null || true
    exit 1
  fi
  sleep 1
  attempt=$((attempt + 1))
done

echo "Flask server is ready"

uv run robot --variable HEADLESS:true src/story_tests

status=$?

kill $(lsof -t -i:5001)

exit $status