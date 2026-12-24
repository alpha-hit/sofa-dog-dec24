"""Verify entry.png is a PNG of exactly 1024x1024."""
import os, struct

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
with open(path, "rb") as f:
    data = f.read()
assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
assert data[12:16] == b"IHDR", "missing IHDR"
w, h = struct.unpack(">II", data[16:24])
assert (w, h) == (1024, 1024), f"expected 1024x1024, got {w}x{h}"
print(f"OK: entry.png is {w}x{h} PNG, {len(data)} bytes")
