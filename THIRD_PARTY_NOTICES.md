# Attribution and dependencies

- **Original concept:** [novano1d/calcGPT](https://github.com/novano1d/calcGPT).
  Its source repository does not contain a license file as of this release.
  This package does not redistribute that project's source, icon, or binaries.
  It supplies a separately implemented client/bridge and a different wire protocol.
- **CE C/C++ Toolchain:** [CE-Programming/toolchain](https://github.com/CE-Programming/toolchain).
  The calculator uses its documented TI, USB and serial interfaces. The toolchain
  contains components under their own licenses, including LGPL-3.0. Users obtain
  the compiler and runtime libraries from the upstream project. They are not
  bundled in this source release and are not relicensed by this project's MIT license.
- **pyserial 3.5:** [pyserial](https://github.com/pyserial/pyserial), BSD-3-Clause.
  Installed separately by `setup.command`; no dependency source is vendored.
- **OpenAI:** Uses the hosted Responses API with each user's own API account.
  This repository is not an OpenAI product or a Texas Instruments product.

The simple TI header stubs in `tests/mock-ti/` are testing declarations only;
they are not calculator runtime libraries. No calculator OS, course notes,
API credential, launcher binary, or personal device identifier is included.
