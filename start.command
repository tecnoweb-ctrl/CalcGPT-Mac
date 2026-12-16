#!/bin/bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
if [[ ! -x .venv/bin/python ]]; then
    echo "Run ./setup.command first."
    exit 2
fi
exec .venv/bin/python -m calcgpt "$@"
