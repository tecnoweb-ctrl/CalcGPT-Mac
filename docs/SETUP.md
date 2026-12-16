# Setup and migration

## 1. Prepare the Mac

Install Python 3.10 or newer from https://www.python.org/downloads/macos/.
Download/extract the repository. In Terminal, type `cd `, drag the extracted
folder into the window, and press Enter. This avoids guessing the ZIP folder name.

```bash
chmod +x *.command
./setup.command
```

Setup creates `.venv` and installs the pinned `pyserial` dependency from PyPI.
It does not install global packages or ask for an API key.

If Python HTTPS later reports certificate problems, follow the certificate
installation instructions bundled with your Python.org macOS installation.
Do not disable TLS verification.

## 2. Prepare the calculator

Back up calculator files using [TI Connect CE](https://education.ti.com/ticonnectce).
Check the model and OS in **2nd → + (MEM) → About**. This is for color eZ80 CE
calculators, not the monochrome TI-84 Plus or TI-84 Plus C Silver Edition.

Install the appropriate macOS release of the
[CE C/C++ Toolchain](https://github.com/CE-Programming/toolchain/releases)
and follow its [getting-started guide](https://ce-programming.github.io/toolchain/static/getting-started.html).
The prior working hardware setup used **15.0**; use its matching runtime libraries.
Make `CEdev/bin` available on your PATH. For example, if you placed CEdev in Downloads:

```bash
export PATH="$HOME/Downloads/CEdev/bin:$PATH"
cedev-config --makefile
./build-calculator.command
```

Use the actual installation path if yours differs. The build produces
`calculator/bin/CGPTSTAT.8xp`; it must finish successfully before transfer.

In **TI Connect CE Calculator Explorer**, send the program and the matching
runtime library bundle (commonly `clibs.8xg`) from the toolchain release. A
compiled `.8xp` is not TI-BASIC source; do not open it in the Program Editor.

You need a calculator environment capable of launching compiled CE programs.
OS 5.5 and later removed the normal assembly launch facility. A compatible
community launcher such as [arTIfiCE](https://yvantt.github.io/arTIfiCE/) is needed
on affected OS versions; follow that launcher's current instructions and
compatibility information. The prior tested setup used arTIfiCE 2.1 and its
`A` entry. This project does not include a launcher or change the calculator OS.

At the time of this release, arTIfiCE v2 supports CE OS through 5.8.4, while v3
supports CE OS 5.8.5 only. Choose the version matching your OS, using the linked
upstream compatibility guide; do not assume the newest download matches every OS.

Exit TI Connect CE on the Mac before starting USB communication. Launch `CGPTSTAT`
through your compatible launcher, connect a USB mini-B **data** cable, and run
`./test-usb.command`. Charging alone does not verify USB data works.

## 3. Enable AI after the free test

Create your own secret key in the [OpenAI API dashboard](https://platform.openai.com/api-keys).
API usage is billed separately from ChatGPT. Review your project's model access,
billing and usage limits before sending paid requests.

```bash
./save-key.command
./start.command
```

The key prompt is hidden. Save once; normal starts read the `CalcGPT-OpenAI`
item in your login Keychain. macOS may ask you to unlock or allow Keychain access.
The full stored key is compared with the submitted key to detect truncation.
No API call is made by the save command.

For session-only use, run `./start.command` without a saved key and enter it
when prompted. To use an existing `OPENAI_API_KEY`, keep it in your environment;
never commit it, paste it into an issue, or place it in a launcher's source.

## Daily use

1. In the project folder, run `./start.command`.
2. Start `CGPTSTAT` or the earlier `CGPTMAC` on the calculator and connect USB.
3. Type and press ENTER. Disconnecting returns the Mac to indefinite standby.
4. Control-C stops the Mac process; CLEAR exits the calculator program.

Keep the Mac awake. Terminal can be minimized. Sleep pauses the bridge;
closing the lid may put the Mac to sleep. This program does not prevent sleep
or implement closed-lid operation. Internet is needed for AI replies.

## Upgrade from the earlier downloads

Extract this release into a **new folder** so the working setup is available
until the new one has passed the echo test. Run setup in the new folder to
create its own `.venv`. Do not copy the old `bridge.py`, context patch, or
Keychain-fix script over these files.

This version combines `CalcGPT-Context.py`, the standby loop, and the full-key
fix into `calcgpt/`. Use **`./start.command`**, not the old launcher. Existing
`CalcGPT-OpenAI` Keychain entries are reused; run `./save-key.command` if needed.
Chat history in the old process is not migrated. Stop the old bridge before
launching the new one because only one process can own the USB port.

An installed `CGPTMAC` works with the new bridge. Only build and transfer
`CGPTSTAT` if you want its shortcut menus; no recompile is required for a
Mac-only upgrade. Transfer the shortcut client under its separate name and
keep the earlier client available until the new one works on your device.
