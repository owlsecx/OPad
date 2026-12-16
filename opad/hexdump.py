from __future__ import annotations

from .colour_design_system import C, color

# ═══════════════════════════════════════════════════════════════
# HEX DUMP
# ═══════════════════════════════════════════════════════════════


def _hex_dump(data: bytes, label: str = "",
              col: str = C.GREEN, max_bytes: int = 96) -> None:
    if label:
        print(color(f"  ┌─ {label}", C.YELLOW + C.BOLD))
    shown = data[:max_bytes]
    for i in range(0, len(shown), 16):
        chunk = shown[i:i + 16]
        hex_p = " ".join(f"{b:02x}" for b in chunk)
        asc_p = "".join(chr(b) if 0x20 <= b <= 0x7E else "·" for b in chunk)
        off   = color(f"  0x{i:04x}", C.DIM)
        hs    = color(f"  {hex_p:<47}", col)
        ac    = color(f"│ {asc_p}", C.DIM)
        print(f"{off}{hs}  {ac}")
    if len(data) > max_bytes:
        print(color(f"    … +{len(data) - max_bytes} more bytes "
                    f"({len(data)} total)", C.DIM))
    print()
