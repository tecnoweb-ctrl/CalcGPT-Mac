#!/bin/bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
if [[ "$(uname -s)" != Darwin ]]; then
    echo "Run setup.command on macOS. See CONTRIBUTING.md for Linux test commands."
    exit 2
fi
if ! command -v python3 >/dev/null 2>&1; then
    echo "Install Python 3.10+ from https://www.python.org/downloads/macos/ and try again."
    exit 2
fi
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3,10) else "Python 3.10+ is required.")'
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
chmod +x start.command test-usb.command save-key.command build-calculator.command
echo "Mac setup complete. Build/install the calculator client, then run ./test-usb.command."
echo "After the free USB test works: ./save-key.command, then ./start.command."
