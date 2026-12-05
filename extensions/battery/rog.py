"""Battery of ASUS ROG wireless mice, read straight from the mouse (Linux doesn't report it).

ROG mice answer a vendor HID request (0x12 0x07) on their vendor interface (usage page
0xFF01, 64-byte reports) with the battery in byte 4 – the same request Armoury Crate and
G-Helper send. It only asks; nothing on the mouse is changed. Works over the 2.4 GHz
receiver and the cable. Needs read/write access to /dev/hidraw* (OpenRGB's udev rules
give it; without access the mouse is simply not shown).

Only mice from this list are asked, so no other ASUS device (Aura controllers,
keyboards, laptops) ever receives the request.
"""

from __future__ import annotations

import glob
import os
import re
import select

VENDOR = 0x0B05
MICE = ("SPATHA", "KERIS", "GLADIUS", "CHAKRAM", "HARPE", "PUGIO", "STRIX IMPACT", "STRIX CARRY")
VENDOR_PAGE = bytes.fromhex("0601ff")  # report descriptor starts with Usage Page (0xFF01)


def _candidates():
    for sys_path in sorted(glob.glob("/sys/class/hidraw/hidraw*")):
        try:
            with open(os.path.join(sys_path, "device", "uevent"), encoding="utf-8") as f:
                ev = dict(line.strip().split("=", 1) for line in f if "=" in line)
            with open(os.path.join(sys_path, "device", "report_descriptor"), "rb") as f:
                desc = f.read(3)
        except OSError:
            continue
        m = re.match(r"[0-9A-Fa-f]+:([0-9A-Fa-f]+):([0-9A-Fa-f]+)", ev.get("HID_ID", ""))
        name = ev.get("HID_NAME", "")
        if not m or int(m.group(1), 16) != VENDOR or desc != VENDOR_PAGE:
            continue
        if "ROG" not in name.upper() or not any(k in name.upper() for k in MICE):
            continue
        yield "/dev/" + os.path.basename(sys_path), name, int(m.group(2), 16)


def _ask(dev: str) -> int | None:
    try:
        fd = os.open(dev, os.O_RDWR | os.O_NONBLOCK)
    except OSError:
        return None
    try:
        for _ in range(3):  # other replies (e.g. from OpenRGB) may come first
            os.write(fd, bytes([0x00, 0x12, 0x07]) + bytes(62))
            if not select.select([fd], [], [], 1.0)[0]:
                continue
            data = os.read(fd, 64)
            if data[:2] == b"\x12\x07":
                return data[4]
    except OSError:
        return None
    finally:
        os.close(fd)
    return None


def read() -> list[dict]:
    out = []
    for dev, name, pid in _candidates():
        pct = _ask(dev)
        if not pct or pct > 100:  # 0 = the receiver can't reach the mouse (off or asleep)
            continue
        model = re.sub(r"^ASUSTeK\s+", "", name, flags=re.I).strip()
        out.append({"id": f"rog-{pid:04x}", "name": model, "kind": "Mus", "icon": "mouse",
                    "percent": pct, "state": "", "approx": False})
    return out
