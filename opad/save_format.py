from __future__ import annotations

from typing import Optional

from .colour_design_system import _err
from .encode_decode import _from_b64, _from_hex, _is_likely_hex
from .input_helpers import _ask, _ask_path, _menu

# ═══════════════════════════════════════════════════════════════
# SAVE / FORMAT HELPER (shared by encrypt + generate)
# ═══════════════════════════════════════════════════════════════


def _pick_fmt(prompt: str = "Output format",
              default: str = "1") -> str:
    opts = [
        ("1", "Hex",         "hexadecimal string"),
        ("2", "Base64",      "base-64 encoded"),
        ("3", "Raw binary",  ".bin file"),
    ]
    ch = _menu(opts, title=prompt, default=default)
    return {"1": "hex", "2": "b64", "3": "bin"}.get(ch, "hex")

def _pick_key_input(allow_generate: bool = True) -> Optional[bytes]:
    """
    Unified key input dialog.
    Returns bytes or None on error/cancel.
    """
    opts = []
    if allow_generate:
        opts.append(("1", "Generate new key", "CSPRNG — auto-sized"))
    opts += [
        ("2", "Paste hex key",     "hexadecimal string"),
        ("3", "Paste Base64 key",  "base-64 encoded"),
        ("4", "Load from file",    ".bin / .hex / .b64"),
    ]
    ch = _menu(opts, title="KEY SOURCE",
               default="1" if allow_generate else "2")

    if ch == "1" and allow_generate:
        return None               # caller handles sizing

    if ch == "2" or (ch == "1" and not allow_generate):
        raw = _ask("Hex key", "")
        try:
            return _from_hex(raw)
        except Exception as e:
            _err(f"Invalid hex: {e}"); return None

    if ch == "3":
        raw = _ask("Base64 key", "")
        try:
            return _from_b64(raw)
        except Exception as e:
            _err(f"Invalid base64: {e}"); return None

    if ch == "4":
        kpath = _ask_path("Key file path", "key.bin")
        try:
            raw_bytes = kpath.read_bytes()
            ext       = kpath.suffix.lower()
            if ext in (".hex", ".txt"):
                raw_text = raw_bytes.decode("utf-8", errors="ignore").strip()
                if _is_likely_hex(raw_text):
                    return _from_hex(raw_text)
                return _from_b64(raw_text)
            elif ext == ".b64":
                return _from_b64(raw_bytes.decode("utf-8").strip())
            else:
                return raw_bytes           # .bin or unknown → raw
        except FileNotFoundError:
            _err(f"File not found: {kpath}")
        except Exception as e:
            _err(f"Cannot read key file: {e}")
        return None

    return None
