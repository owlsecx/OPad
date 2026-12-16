from __future__ import annotations

import hashlib
import hmac
import secrets

# ═══════════════════════════════════════════════════════════════
# OTP CORE ENGINE
# ═══════════════════════════════════════════════════════════════


def generate_key(length: int) -> bytes:
    """Cryptographically secure random key via secrets.token_bytes."""
    return secrets.token_bytes(length)

def vernam_xor(data: bytes, key: bytes) -> bytes:
    """XOR each data byte with corresponding key byte (Vernam cipher)."""
    if len(key) < len(data):
        raise ValueError(
            f"Key too short: key={len(key)} bytes, data={len(data)} bytes.\n"
            "  OTP requires key length ≥ plaintext length."
        )
    return bytes(d ^ k for d, k in zip(data, key))

def _make_integrity_tag(data: bytes, key: bytes) -> bytes:
    """HMAC-SHA256 tag over data using key. 32 bytes."""
    return hmac.new(key, data, hashlib.sha256).digest()

def _verify_integrity(data: bytes, key: bytes,
                      tag: bytes) -> bool:
    expected = _make_integrity_tag(data, key)
    return hmac.compare_digest(expected, tag)


# ── Key splitting (XOR secret sharing) ────────────────────────────

def _split_key(key: bytes, n_shares: int) -> list[bytes]:
    """
    Split key into n shares via XOR secret sharing.
    share_1 XOR share_2 XOR … XOR share_n = key.
    ALL shares are required for reconstruction.
    """
    if n_shares < 2:
        raise ValueError("Need at least 2 shares.")
    shares = [secrets.token_bytes(len(key)) for _ in range(n_shares - 1)]
    last   = key
    for s in shares:
        last = vernam_xor(last, s)
    shares.append(last)
    return shares

def _reconstruct_key(shares: list[bytes]) -> bytes:
    if not shares:
        raise ValueError("No shares provided.")
    result = shares[0]
    for s in shares[1:]:
        result = vernam_xor(result, s)
    return result
