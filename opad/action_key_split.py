from __future__ import annotations

from datetime import datetime
import hashlib
import json

from .banner import show_banner
from .colour_design_system import C, SEP2, _err, _hit, _info, _ok, _sec, _spinner, _title, _warn, color, pause
from .encode_decode import _from_b64, _from_hex, _is_likely_hex, _to_b64, _to_hex
from .entropy_stats import _entropy_bar, _key_quality, _shannon_entropy
from .hexdump import _hex_dump
from .identity_constants import TOOL, VERSION, _SESSION
from .input_helpers import _ask, _ask_int, _ask_path, _ask_yn, _menu
from .otp_core import _reconstruct_key, _split_key, generate_key
from .output_dir import _save_file
from .save_format import _pick_fmt
from . import identity_constants as idc

# ═══════════════════════════════════════════════════════════════
# ACTION 5 — KEY SPLIT / RECONSTRUCT
# ═══════════════════════════════════════════════════════════════


def action_split() -> None:
    global _SESSION
    show_banner()
    _title("KEY SPLIT  —  XOR Secret Sharing")
    _info("Split a key into N shares using XOR secret sharing.")
    _info("ALL shares are required for reconstruction.")
    _info("Losing one share = the key is permanently unrecoverable.")
    print()

    opts = [
        ("1", "Split a key",          "→ produce N shares"),
        ("2", "Reconstruct from shares", "→ recover original key"),
    ]
    sc = _menu(opts)

    if sc == "2":
        # ── Reconstruct ───────────────────────────────────────────
        print()
        n = _ask_int("Number of shares", 3, 2, 20)
        shares: list[bytes] = []
        for i in range(n):
            raw = _ask(f"Share {i+1} of {n} (hex)", "")
            try:
                shares.append(_from_hex(raw))
            except Exception as e:
                _err(f"Share {i+1} invalid hex: {e}")
                pause(); return

        if len(set(len(s) for s in shares)) != 1:
            _err("All shares must be the same length.")
            pause(); return

        _spinner("Reconstructing key…", 0.3)
        key = _reconstruct_key(shares)
        entropy = _shannon_entropy(key)
        quality, _ = _key_quality(key)

        print(SEP2)
        _title("KEY RECONSTRUCTED")
        _hit("Size",    f"{len(key):,} bytes")
        _hit("Entropy", _entropy_bar(entropy))
        _hit("Quality", quality)
        print()
        _hex_dump(key, "Reconstructed Key", C.GREEN, 64)
        _hit("Hex (first 48)", color(_to_hex(key)[:48] + "…", C.GREEN))
        print(SEP2)

        _info(f"Output directory: {color(str(idc.OUTPUT_DIR.resolve()), C.TEAL)}")
        if _ask_yn("Save reconstructed key to file?", "y"):
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            fmt   = _pick_fmt("Key format")
            if fmt == "bin":
                _save_file(f"opad_key_reconstructed_{stamp}.bin", key, "Key")
            elif fmt == "b64":
                _save_file(f"opad_key_reconstructed_{stamp}.b64", _to_b64(key), "Key")
            else:
                _save_file(f"opad_key_reconstructed_{stamp}.hex", _to_hex(key), "Key")

        pause()
        return

    # ── Split mode ────────────────────────────────────────────────
    print()
    opts_k = [
        ("1", "Generate new key to split", "CSPRNG"),
        ("2", "Split existing key (hex)",  "paste hex"),
        ("3", "Split existing key (file)", "load from disk"),
    ]
    kc = _menu(opts_k, title="KEY SOURCE")

    key: bytes
    if kc == "2":
        raw = _ask("Key (hex)", "")
        try:
            key = _from_hex(raw)
        except Exception as e:
            _err(str(e)); pause(); return
    elif kc == "3":
        path = _ask_path("Key file", "key.bin")
        try:
            ext = path.suffix.lower()
            if ext in (".hex", ".txt"):
                raw = path.read_text(encoding="utf-8").strip()
                key = _from_hex(raw) if _is_likely_hex(raw) else _from_b64(raw)
            elif ext == ".b64":
                key = _from_b64(path.read_text(encoding="utf-8").strip())
            else:
                key = path.read_bytes()
        except Exception as e:
            _err(str(e)); pause(); return
    else:
        klen = _ask_int("Key length (bytes)", 32, 1, 1_000_000)
        _spinner("Generating key…", 0.3)
        key = generate_key(klen)
        _ok(f"Generated {len(key):,}-byte key.")

    n = _ask_int("Number of shares (2–20)", 3, 2, 20)
    _spinner(f"Splitting into {n} shares…", 0.35)
    shares = _split_key(key, n)

    print(SEP2)
    _title(f"{n} SHARES GENERATED")
    _hit("Key size",  f"{len(key):,} bytes")
    _hit("Shares",    str(n), C.MAGENTA + C.BOLD)
    print()
    _warn("Store each share with a DIFFERENT trusted party.")
    _warn("ALL shares are required to reconstruct the key.")
    _sec("Losing any single share = key is permanently lost.")
    print()

    for i, share in enumerate(shares, 1):
        hex_s = _to_hex(share)
        print(color(f"  Share {i}/{n}:", C.YELLOW + C.BOLD))
        for j in range(0, min(len(hex_s), 128), 64):
            print(f"    {color(hex_s[j:j+64], C.GREEN)}")
        print()

    # Verify XOR reconstruction is correct
    reconstructed = _reconstruct_key(shares)
    assert reconstructed == key, "Share verification failed!"
    _ok("Shares verified — XOR of all shares = original key.")
    print(SEP2)

    _info(f"Output directory: {color(str(idc.OUTPUT_DIR.resolve()), C.TEAL)}")
    if _ask_yn("Save shares to individual files?", "y"):
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        for i, share in enumerate(shares, 1):
            _save_file(f"opad_share{i}of{n}_{stamp}.hex",
                       _to_hex(share),
                       f"Share {i}/{n}")

        if kc == "1":  # new key was generated — also save it
            if _ask_yn("Save the original key as well?", "y"):
                fmt_k = _pick_fmt("Key format")
                if fmt_k == "bin":
                    _save_file(f"opad_key_original_{stamp}.bin", key, "Original key")
                elif fmt_k == "b64":
                    _save_file(f"opad_key_original_{stamp}.b64", _to_b64(key), "Original key")
                else:
                    _save_file(f"opad_key_original_{stamp}.hex", _to_hex(key), "Original key")

        # Save shares manifest
        manifest = {
            "tool":       TOOL,
            "version":    VERSION,
            "timestamp":  stamp,
            "n_shares":   n,
            "key_size":   len(key),
            "sha256_key": hashlib.sha256(key).hexdigest(),
            "shares": {
                f"share_{i}": {
                    "file":   f"opad_share{i}of{n}_{stamp}.hex",
                    "sha256": hashlib.sha256(s).hexdigest(),
                }
                for i, s in enumerate(shares, 1)
            }
        }
        _save_file(f"opad_shares_manifest_{stamp}.json",
                   json.dumps(manifest, indent=2), "Manifest (JSON)")

    _SESSION["keys_generated"] += 1
    pause()
