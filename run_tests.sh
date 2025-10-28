#!/bin/bash

# Ensure we're in the project root
PROJECT_ROOT="$(cd "$(dirname "$0")" && pwd)"
export PYTHONPATH="$PROJECT_ROOT"

echo "Running tests with PYTHONPATH=$PYTHONPATH"
pytest "$@"

