#!/bin/bash

set -o errexit
set -o nounset
set -o pipefail

echo "Starting FastAPI application..."
echo "Current directory: $(pwd)"
echo "Python version: $(python --version)"
echo "Contents of app/:"
ls -la app/ || echo "No app directory found"

# Start the FastAPI application
exec uvicorn app.main:app \
  --host 0.0.0.0 \
  --port 8000 \
  --reload