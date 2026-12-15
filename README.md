# CalcGPT-Mac

Use a **TI-84 Plus CE as a wired AI study terminal**, with a Mac handling the
internet connection and OpenAI API. Type on the calculator, receive a short
answer with calculation steps, and ask follow-up questions.

**Experimental · macOS · TI-84 Plus CE / CE Python · source release**

## What it does

- Automatically waits for the calculator and reconnects when it returns.
- Keeps the last **6 exchanges in Mac RAM**; type `NEW CHAT` to clear them.
- Includes **62 statistics prompt shortcuts** in the `CGPTSTAT` calculator client.
- Saves your own API key in **macOS Keychain**, with full-length verification.
- Provides a **free USB echo test** before any API use.
- Uses bounded text messages; the calculator never runs returned text as code.

The calculator has no direct internet access. The Mac must stay awake, connected
by a USB **data** cable, and online for AI answers. This is a personal study tool;
exam use requires explicit permission for AI and the external computer connection.

## Start here

You need macOS, Python **3.10+**, a TI-84 Plus CE or CE Python, a USB mini-B data
cable (plus a suitable adapter if needed), TI Connect CE, and the
**CE C/C++ Toolchain and matching runtime libraries**. An OpenAI API key and
API billing are needed only for AI mode; a ChatGPT subscription does not include
API usage.

1. Download this repository with **Code → Download ZIP**, or clone it:

   ```bash
   git clone https://github.com/tecnoweb-ctrl/CalcGPT-Mac.git
   cd CalcGPT-Mac
   chmod +x *.command
   ./setup.command
   ```

2. Follow [calculator installation](docs/SETUP.md), then build:

   ```bash
   ./build-calculator.command
   ```

   Transfer `calculator/bin/CGPTSTAT.8xp` with TI Connect CE **Calculator Explorer**.
   Install the matching CE runtime libraries and launch the program with a
   compatible CE program launcher. Close TI Connect CE before using the bridge.
   OS 5.5+ requires a compatible launcher; running the compiled program directly
   from the normal program menu can produce `ERR:INVALID`.

3. Start `CGPTSTAT` on the calculator, connect the data cable, and run:

   ```bash
   ./test-usb.command
   ```

   Type `HELLO`, press **ENTER**, and look for `USB TEST OK`. This test makes
   **no API calls**. Stop it with **Control-C**.

4. Save your own key, then start AI mode:

   ```bash
   ./save-key.command
   ./start.command
   ```

   Paste the full secret key when prompted; it stays hidden. Saving verifies
   Keychain storage locally, not API permissions. Normal launches reuse that key.

**After setup, only `./start.command` is needed.** Leave it in standby, launch the
calculator client, and connect whenever you want to study.

## Calculator controls

| Key | Action |
| --- | --- |
| **2nd** at the question screen | Open statistics shortcuts |
| **1–7** in a menu | Select the displayed item |
| **Left / Right** in a menu | Previous / next page |
| **MODE** in a menu | Back |
| **ALPHA** | Switch letters / numbers |
| **Left / Right** in the editor | Move cursor |
| **DEL** | Delete before cursor |
| **ENTER** | Send question |
| **Up / Down** on an answer | Scroll pages |
| **2nd / ENTER** on an answer | Start next question |
| **CLEAR** | Exit calculator client |

Example: **2nd → 4 → 4**, then type `10,.4,=3` for a binomial prompt.
The [complete shortcut reference](docs/SHORTCUTS.md) lists all 62 presets,
punctuation keys, conventions, and examples. Presets build prompts; they are not
an offline statistics engine.

## Settings

```bash
./start.command --list
./start.command --history 0
./start.command --model YOUR_MODEL_ID --reasoning auto
./start.command --serial-number YOUR_CALCULATOR_SERIAL
./start.command --port /dev/cu.usbmodemXXXX
./start.command --help
```

The default model is `gpt-6.1-terra` with low reasoning effort. Set `OPENAI_MODEL`
or pass `--model` to change it. Use `--reasoning auto` to omit the reasoning
parameter when a model does not accept it. Availability and pricing depend on
your API project. No API request is automatically retried.

Device detection uses the CE library's USB vendor/product IDs **and calculator
product name**, never a personal serial number. If metadata is unavailable,
inspect `--list` and select the exact port yourself. Multiple calculators require
an explicit selection. The process stays tied to its first connected calculator
so conversation context does not silently move to another device.

## Privacy and costs

Your key stays on the Mac: Keychain, or the process environment/RAM. It is not sent
to the calculator, written into this repository, or printed. An existing
`OPENAI_API_KEY` environment variable takes precedence over Keychain; the launcher
tells you when it is using that variable.

Each question and the retained conversation are sent to OpenAI. Requests use
`store: false`; provider-side retention still follows your API account settings
and OpenAI's policies. This project does not save chat logs. Closing the process
clears its context. Disconnecting the calculator does not clear it.

Standby and echo mode make no API calls. Questions may incur API charges,
including context and reasoning tokens. Responses are AI-generated and may be
wrong. Verify calculations and avoid sending sensitive information.

## Compatibility and status

The earlier basic `CGPTMAC` client was built with CE Toolchain 15.0 and used
successfully on an Apple Silicon Mac with a TI-84 Plus CE Python running OS
5.8.0.0022. This consolidated release keeps that wire protocol, so an existing
`CGPTMAC` installation can use the new Mac bridge without recompiling.

The `CGPTSTAT` client adds shortcut menus. Its protocol, editor and all 62 menu
entries have automated host tests. **This consolidated release still needs a
fresh physical Mac/calculator smoke test.** Host mocks are not USB hardware tests.
No prebuilt calculator binary is included. Intel Macs and other CE variants
have not been verified for this release. Windows, Linux desktop use and iPhone
connections are not supported.

## More

- [Full setup and migration](docs/SETUP.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)
- [Architecture and protocol](docs/PROTOCOL.md)
- [Development and tests](CONTRIBUTING.md)
- [Attribution and dependencies](THIRD_PARTY_NOTICES.md)

Inspired by [novano1d/calcGPT](https://github.com/novano1d/calcGPT). This repository
contains a separately implemented Mac bridge and bounded calculator client;
the original `DEMO.8xp` is not compatible. Not affiliated with Texas Instruments
or OpenAI. Project source is available under the [MIT license](LICENSE).
