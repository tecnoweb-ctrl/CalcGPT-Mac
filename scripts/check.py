#!/usr/bin/env python3
"""Run offline checks; no API key, pyserial, or calculator is needed."""
import argparse
from pathlib import Path
import shlex
import os
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def run(args):
    subprocess.run(args, cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sanitize", action="store_true")
    args = parser.parse_args()
    run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"])
    flags = ["-std=c11", "-Wall", "-Wextra", "-Werror"]
    if args.sanitize:
        flags += ["-fsanitize=address,undefined", "-fno-omit-frame-pointer", "-g"]
    compiler = shlex.split(os.environ.get("CC", "cc"))
    with tempfile.TemporaryDirectory(prefix="calcgpt-tests-") as temporary:
        for name, source, includes in [
            ("protocol", ["tests/test_protocol.c", "calculator/src/protocol.c"], []),
            ("shortcuts", ["tests/test_shortcuts.c", "calculator/src/protocol.c", "calculator/src/shortcuts.c"],
             ["-Itests/mock-ti"]),
        ]:
            executable = str(Path(temporary) / name)
            run(compiler + flags + includes + source + ["-o", executable])
            run([executable])
    for launcher in sorted(ROOT.glob("*.command")):
        run(["bash", "-n", str(launcher)])
    run([sys.executable, "scripts/generate_shortcuts.py", "--check"])
    print("All offline checks passed. Physical USB and eZ80 builds require separate validation.")


if __name__ == "__main__":
    main()
