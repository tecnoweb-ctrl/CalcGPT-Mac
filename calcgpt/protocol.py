"""Bounded, printable ASCII framing shared by both calculator clients."""
from __future__ import annotations

import re
import unicodedata

MAX_PROMPT = 240
MAX_ANSWER = 1440
SUBSTITUTIONS = str.maketrans({
    "−": "-", "×": "*", "÷": "/", "≤": "<=", "≥": ">=", "≠": "!=",
    "π": "pi", "√": "sqrt", "²": "^2", "³": "^3", "°": " deg",
    "–": "-", "—": "-", "’": "'", "“": '"', "”": '"', "μ": "mu",
    "σ": "sigma", "ρ": "rho", "θ": "theta", "∞": "infinity", "→": "->",
})


def display_text(s: str, limit: int = MAX_ANSWER) -> str:
    """Normalize to a single ASCII protocol line; never split a UTF-8 byte."""
    s = unicodedata.normalize("NFKD", s.translate(SUBSTITUTIONS))
    s = s.encode("ascii", "replace").decode("ascii")
    s = "".join(c if 32 <= ord(c) <= 126 else " " for c in s)
    s = re.sub(r"\s+", " ", s).strip()
    if not s:
        s = "No text returned. Try a shorter question."
    return s if len(s) <= limit else s[:limit-15].rstrip() + " [TRUNCATED]"


def frame(kind: str, message: str = "") -> bytes:
    if kind == "R":
        return b"R\n"
    if kind not in {"A", "E"}:
        raise ValueError("Invalid outgoing frame")
    return (kind + ":" + display_text(message) + "\n").encode("ascii")


class Lines:
    """Bounded line parser handles fragmented and coalesced USB packets."""
    def __init__(self):
        self.buffer = bytearray()
        self.discard = False
        self.carriage = False

    def feed(self, data: bytes) -> list[bytes]:
        out = []
        for b in data:
            if b == 10:
                if self.discard:
                    out.append(b"")
                else:
                    out.append(bytes(self.buffer))
                self.buffer.clear()
                self.discard = False
                self.carriage = False
            elif not self.discard:
                if b == 13 and not self.carriage:
                    self.carriage = True
                elif self.carriage or b < 32 or b > 126 or len(self.buffer) >= MAX_PROMPT + 2:
                    self.buffer.clear()
                    self.discard = True
                else:
                    self.buffer.append(b)
        return out


def process_line(line: bytes, answer) -> bytes:
    if line == b"H":
        return frame("R")
    if not line.startswith(b"Q:"):
        return frame("E", "Unexpected input. Use the matching CGPTMAC/CGPTSTAT calculator program.")
    raw = line[2:]
    if not raw or len(raw) > MAX_PROMPT or any(b < 32 or b > 126 for b in raw):
        return frame("E", "Invalid question. Enter 1-240 printable ASCII characters.")
    question = raw.decode("ascii").strip()
    if not question:
        return frame("E", "Enter a question first.")
    try:
        return frame("A", answer(question))
    except RuntimeError as e:
        return frame("E", str(e))
    except Exception:
        return frame("E", "Unexpected API error. See Mac setup and retry.")
