#!/bin/bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
if ! command -v cedev-config >/dev/null 2>&1; then
    echo "CE C/C++ Toolchain not found. Follow docs/SETUP.md and add CEdev/bin to PATH."
    exit 2
fi
make -C calculator "$@"
echo "Built calculator/bin/CGPTSTAT.8xp. Transfer it using TI Connect CE Calculator Explorer."
