from __future__ import annotations

import base64
import binascii

# ═══════════════════════════════════════════════════════════════
# ENCODE / DECODE
# ═══════════════════════════════════════════════════════════════


def _to_hex(data: bytes) -> str:
    return binascii.hexlify(data).decode()

def _from_hex(s: str) -> bytes:
    s = s.strip().replace(" ", "").replace("\n", "")
    if len(s) % 2:
        raise ValueError("Hex string has odd length.")
    return binascii.unhexlify(s)

def _to_b64(data: bytes) -> str:
    return base64.b64encode(data).decode()

def _from_b64(s: str) -> bytes:
    s = s.strip()
    # pad if needed
    padding = (4 - len(s) % 4) % 4
    return base64.b64decode(s + "=" * padding)

def _is_likely_hex(s: str) -> bool:
    clean = s.strip().replace(" ", "").replace("\n", "")
    return bool(clean) and all(c in "0123456789abcdefABCDEF" for c in clean)

def _format_output(data: bytes, fmt: str) -> str:
    if fmt == "hex":   return _to_hex(data)
    if fmt == "b64":   return _to_b64(data)
    if fmt == "text":  return data.decode("utf-8", errors="replace")
    return _to_hex(data)

def _parse_input(raw: str, fmt: str) -> bytes:
    if fmt == "hex":  return _from_hex(raw)
    if fmt == "b64":  return _from_b64(raw)
    return raw.encode("utf-8")
