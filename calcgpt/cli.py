"""User-facing commands for setup, credentials, and the standby bridge."""
from __future__ import annotations

import argparse
import math
import os
import sys

from . import __version__
from .api import DEFAULT_MODEL, ask_openai
from .connection import discover_ports, watch
from .credentials import load_key, prompt_key, save_key
from .memory import ChatMemory


def parser():
    result = argparse.ArgumentParser(description="CalcGPT-Mac: TI CE USB study bridge with automatic reconnect.")
    result.add_argument("--version", action="version", version=__version__)
    actions = result.add_mutually_exclusive_group()
    actions.add_argument("--echo", action="store_true", help="Free USB test; no key or network required")
    actions.add_argument("--list", action="store_true", help="List USB modem ports without opening them")
    actions.add_argument("--save-key", action="store_true", help="Save and verify a key in macOS Keychain; no API call")
    target = result.add_mutually_exclusive_group()
    target.add_argument("--port", help="Explicit /dev/cu.usbmodem... port (overrides metadata detection)")
    target.add_argument("--serial-number", help="Choose a calculator by its USB serial number")
    result.add_argument("--model", default=os.environ.get("OPENAI_MODEL") or DEFAULT_MODEL)
    result.add_argument("--reasoning", choices=["auto", "none", "low", "medium", "high"], default="low",
                        help="Default low; auto omits the parameter for other model families")
    result.add_argument("--history", type=int, default=6, help="Previous exchanges retained in Mac RAM (0-12)")
    result.add_argument("--poll", type=float, default=1.0, help="Seconds between discovery checks (0.3-10)")
    result.add_argument("--timeout", type=float, default=65.0, help="API network timeout in seconds (5-180)")
    result.add_argument("--max-output-tokens", type=int, default=1000, help="Output token cap, including reasoning (128-4096)")
    return result


def main(argv=None):
    ap = parser()
    args = ap.parse_args(argv)
    if not 0 <= args.history <= 12:
        ap.error("--history must be between 0 and 12")
    if not math.isfinite(args.poll) or not 0.3 <= args.poll <= 10:
        ap.error("--poll must be between 0.3 and 10")
    if not math.isfinite(args.timeout) or not 5 <= args.timeout <= 180:
        ap.error("--timeout must be between 5 and 180")
    if not 128 <= args.max_output_tokens <= 4096:
        ap.error("--max-output-tokens must be between 128 and 4096")
    if args.port and (not args.port.startswith("/dev/cu.usbmodem") or
                      not args.port[len("/dev/cu.usbmodem"):].isalnum()):
        ap.error("--port must be an exact /dev/cu.usbmodem... device from --list")
    if not args.model.strip():
        ap.error("--model cannot be empty")
    if sys.platform != "darwin":
        print("This release supports macOS. Unit tests can run on Linux.", file=sys.stderr)
        return 2
    try:
        if args.save_key:
            save_key(prompt_key())
            print("Full key saved and verified in Keychain. API access will be checked on your next question.")
            if os.environ.get("OPENAI_API_KEY"):
                print("OPENAI_API_KEY is set and overrides Keychain. Unset it to use the saved key.")
            return 0
        try:
            import serial
        except ImportError:
            print("Missing pyserial. Run ./setup.command first.", file=sys.stderr)
            return 2
        if args.list:
            devices = discover_ports()
            for device in devices:
                marker = "TI CE CDC" if device.supported else "unrecognized; explicit --port required"
                print(f"{device.port} | {device.product or 'Unknown product'} | {marker} | serial={device.serial or 'unknown'}")
            if not devices:
                print("No USB modem ports. Start the calculator client and connect a data cable.")
            return 0
        if args.echo:
            def backend(messages):
                return f"USB TEST OK. Prior exchanges: {(len(messages)-1)//2}. Received: " + messages[-1]["content"]
            print("Free echo mode: no API calls or key required.", flush=True)
        else:
            key = load_key()
            def backend(messages):
                return ask_openai(messages, args.model.strip(), key, timeout=args.timeout,
                                  max_output_tokens=args.max_output_tokens, reasoning=args.reasoning)
            print(f"Paid API mode: {args.model}. Questions and history may incur charges.", flush=True)
        chat = ChatMemory(backend, args.history)
        print(f"Context: {args.history} exchanges in Mac RAM. Type NEW CHAT to clear.", flush=True)
        print("Auto-reconnect active. Keep the Mac awake; Control-C stops. Standby makes no API calls.", flush=True)

        def connect(port):
            return serial.Serial(port, 9600, timeout=0.25, write_timeout=8, exclusive=True)

        watch(discover=discover_ports, connect=connect, answer=chat.answer,
              exact=args.port, serial_number=args.serial_number, poll=args.poll)
    except (KeyboardInterrupt, EOFError):
        print("\nStopped.")
        return 0
    except RuntimeError as error:
        print(str(error), file=sys.stderr)
        return 1
    except OSError:
        print("Mac system operation failed. Check Keychain/USB access and retry.", file=sys.stderr)
        return 1
    return 0
