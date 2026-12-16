# Contributing

Use Python 3.10+ and a C11 host compiler. Tests require no API credentials,
network, calculator, or pyserial installation:

```bash
python3 scripts/check.py
```

This runs Python unit/integration tests, C protocol and calculator editor/menu
tests against local stubs, and shell syntax checks. For optional address and
undefined-behavior sanitizers:

```bash
python3 scripts/check.py --sanitize
```

Host tests do not prove that eZ80 compilation or USB hardware works. With the
CE Toolchain installed, additionally run `./build-calculator.command` on macOS
or `make -C calculator` on a supported toolchain host. Keep generated binaries,
virtual environments, logs and local settings out of source control.

Before a hardware release, check on a real Mac and calculator:

1. Fresh setup, correct launcher/libraries, successful target build and transfer.
2. Free echo, long prompts/answers and all shortcut menu pages.
3. Disconnect/reconnect while idle and while waiting for a reply.
4. Restart the bridge; clear context; verify saved-key startup after reopening Terminal.
5. Make one harmless AI request with your own account; never add a CI API key.

Report the Mac architecture, macOS, Python, calculator model/OS, toolchain
version, and whether echo mode works. Redact serial numbers, secrets, and private
questions. Small fixes and reproducible bug reports are welcome.
