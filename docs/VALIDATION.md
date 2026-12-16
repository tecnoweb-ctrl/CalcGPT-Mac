# Release validation

Checked for the 0.1.0 source package:

- 31 Python tests passed on Python 3.12 in a Linux development workspace.
- Native C protocol tests passed with `-Wall -Wextra -Werror`.
- All 62 shortcut selections, menu paging, editing, display calls and outgoing
  framing passed with test stubs for the calculator APIs.
- C tests passed with address and undefined-behavior sanitizers. Leak detection
  was disabled because the development runner uses ptrace; these C tests do not
  allocate heap memory.
- Bash syntax checks passed for all launchers.
- Generated shortcut documentation matches the source.
- Source package checked for secret-like tokens, personal Mac paths and the
  development calculator's identifier; none were included.

Mocked tests exercise API payloads, sanitized errors, no automatic retries,
long-key storage verification, history limits, split CRLF framing, standby
without requests, reconnect to the same calculator on a changed port, and
disconnection during generation. They make no real API calls.

Still required before claiming a hardware-validated release:

- A fresh eZ80 target build with the CE Toolchain.
- The physical Mac/calculator checklist in CONTRIBUTING.md.
- A live API response using the tester's own account.

GitHub Actions is configured for Python 3.10 and 3.13 on macOS and Linux. Its
actual status is shown by the repository's Tests workflow after publication;
configuration alone is not evidence that those runs have passed.
