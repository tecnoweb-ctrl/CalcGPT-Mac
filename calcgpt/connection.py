"""USB discovery and reconnect loop. No API requests while disconnected."""
from __future__ import annotations

from dataclasses import dataclass
import os
import time

from .protocol import Lines, frame, process_line

# CE srldrvce's CDC descriptor uses a shared VID/PID, so check product text too.
# Source: CE-Programming/toolchain/src/srldrvce/srldrvce.s
CDC_ID = (0x16C0, 0x05E1)


@dataclass(frozen=True)
class Device:
    port: str
    vid: int | None = None
    pid: int | None = None
    serial: str | None = None
    product: str = ""

    @property
    def supported(self):
        return (self.vid, self.pid) == CDC_ID and self.product.startswith(
            ("TI-84 Plus CE", "TI-83 Premium CE"))

    @property
    def identity(self):
        return ("serial", self.serial) if self.serial else ("port", self.port)


def discover_ports():
    from serial.tools import list_ports
    return sorted([
        Device(p.device, p.vid, p.pid, p.serial_number, p.product or "")
        for p in list_ports.comports()
        if p.device.startswith("/dev/cu.usbmodem")
    ], key=lambda p: p.port)


def choose_device(devices, *, exact=None, serial_number=None, pinned=None):
    candidates = [d for d in devices if (d.port == exact if exact else d.supported)]
    if serial_number:
        candidates = [d for d in candidates if d.serial == serial_number]
    if pinned:
        candidates = [d for d in candidates if d.identity == pinned]
    if len(candidates) == 1:
        return candidates[0], ""
    if not candidates:
        return None, "Standby: waiting for your TI-84. Start CGPTMAC/CGPTSTAT; use --list to inspect ports."
    return None, "Multiple calculators detected. Restart with --serial-number or --port to select one."


def write_all(ser, data):
    offset = 0
    while offset < len(data):
        block = data[offset:offset + 64]
        count = ser.write(block)
        if count is None or not 0 < count <= len(block):
            raise RuntimeError("USB write failed.")
        offset += count
    ser.flush()


def serve_link(ser, port, answer, *, present=os.path.exists, log=print):
    parser = Lines()
    if not present(port):
        return
    write_all(ser, frame("R"))
    log(f"Connected: {port}. Ready for questions.", flush=True)
    while present(port):
        data = ser.read(128)
        if not present(port):
            return
        for line in parser.feed(data):
            if not present(port):
                return
            if line.startswith(b"Q:"):
                log("Question received; generating answer...", flush=True)
            result = process_line(line, answer)
            # A disconnection during an API request must not replay it on reconnect.
            if not present(port):
                return
            write_all(ser, result)


def watch(*, discover, connect, answer, exact=None, serial_number=None,
          poll=1.0, sleep=time.sleep, present=os.path.exists, log=print):
    last_status = None
    pinned = None

    def status(message):
        nonlocal last_status
        if message != last_status:
            log(message, flush=True)
            last_status = message

    while True:
        try:
            device, reason = choose_device(discover(), exact=exact,
                                           serial_number=serial_number, pinned=pinned)
        except OSError:
            device, reason = None, "Standby: USB discovery temporarily unavailable."
        if device is None:
            status(reason)
            sleep(poll)
            continue
        established = False
        try:
            with connect(device.port) as ser:
                # Keep this session's conversation tied to the first connected device.
                pinned = device.identity
                established = True
                last_status = None
                serve_link(ser, device.port, answer, present=present, log=log)
        except (OSError, RuntimeError):
            if not established:
                status("USB port unavailable. Close TI Connect CE or another bridge; retrying.")
        if established:
            status("Disconnected: returning to standby.")
        sleep(poll)
