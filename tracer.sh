#!/bin/bash

# LLM Observability Tracer
# This script enables transparent monitoring of LLM and HTTP calls

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Set PYTHONPATH to include the script directory so sitecustomize.py is found
export PYTHONPATH="${SCRIPT_DIR}:${PYTHONPATH}"

# Enable LLM observability
export LLM_OBSERVABILITY_ENABLED=1

# Run the Python script with all arguments passed to this script
python "$@"
