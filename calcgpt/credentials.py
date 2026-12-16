"""macOS Keychain storage without secrets in argv, files, or log messages."""
from __future__ import annotations

import getpass
import hmac
import os
import pwd
import re
import subprocess
import sys
import warnings

SECURITY = "/usr/bin/security"
SERVICE = "CalcGPT-OpenAI"


def valid_key(key):
    # Also protects the security interactive command parser from injected commands.
    return bool(re.fullmatch(r"sk-[A-Za-z0-9_-]{20,500}", key))


def account_name():
    account = pwd.getpwuid(os.getuid()).pw_name
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", account):
        raise RuntimeError("Unsupported Mac account name for Keychain storage.")
    return account


def read_key(*, run=subprocess.run, account=None):
    if sys.platform != "darwin":
        return None
    account = account or account_name()
    try:
        result = run([SECURITY, "find-generic-password", "-a", account,
                      "-s", SERVICE, "-w"], text=True, capture_output=True, check=False)
    except OSError:
        return None
    return result.stdout.strip() if result.returncode == 0 else None


def save_key(key, *, run=subprocess.run, account=None):
    if sys.platform != "darwin":
        raise RuntimeError("Keychain storage requires macOS.")
    account = account or account_name()
    if not valid_key(key) or not re.fullmatch(r"[A-Za-z0-9_.-]+", account):
        raise RuntimeError("Paste the complete OpenAI secret key beginning with sk-. Nothing saved.")
    # security's native password prompt may truncate long project keys.
    # Python reads the full key; a private stdin pipe avoids argv/history exposure.
    command = f"add-generic-password -U -a {account} -s {SERVICE} -w {key}\n"
    try:
        result = run([SECURITY, "-i"], input=command, text=True,
                     capture_output=True, check=False)
        saved = read_key(run=run, account=account)
    except OSError:
        raise RuntimeError("Could not access macOS Keychain. Unlock your login Keychain and retry.") from None
    if result.returncode or saved is None or not hmac.compare_digest(saved, key):
        raise RuntimeError("Keychain save could not be verified. Update CalcGPT-OpenAI in Keychain Access.")


def prompt_key():
    if not sys.stdin.isatty():
        raise RuntimeError("Open Terminal to enter a key, or provide OPENAI_API_KEY in your environment.")
    # Do not fall back to displaying input if echo cannot be disabled.
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        try:
            key = getpass.getpass("OpenAI secret key (hidden): ").strip()
        except getpass.GetPassWarning:
            raise RuntimeError("Cannot hide key input in this terminal. Use macOS Terminal.") from None
    if not valid_key(key):
        raise RuntimeError("Expected a full OpenAI secret key beginning with sk-.")
    return key


def load_key(log=print):
    key = os.environ.get("OPENAI_API_KEY", "").strip()
    if key:
        if not valid_key(key):
            raise RuntimeError("OPENAI_API_KEY is not a complete secret key. Unset it or correct it.")
        log("Using OPENAI_API_KEY from the environment (overrides Keychain).", flush=True)
        return key
    key = read_key()
    if key:
        if not valid_key(key):
            raise RuntimeError("Saved key has an invalid format. Run ./save-key.command.")
        log("API key loaded from macOS Keychain.", flush=True)
        return key
    key = prompt_key()
    log("Key held for this session. Run ./save-key.command to save it for future launches.", flush=True)
    return key
