from __future__ import annotations

from datetime import datetime
import hashlib
import json

from .banner import show_banner
from .clipboard import _copy_to_clipboard
from .colour_design_system import C, SEP2, _err, _hit, _info, _ok, _spinner, _title, _warn, color, pause
from .encode_decode import _format_output, _from_hex, _to_hex
from .entropy_stats import _entropy_bar, _key_quality, _shannon_entropy
from .hexdump import _hex_dump
from .identity_constants import TOOL, VERSION, _SESSION
from .input_helpers import _ask, _ask_multiline, _ask_path, _ask_yn, _menu
from .otp_core import _make_integrity_tag, generate_key, vernam_xor
from .output_dir import _save_file
from .save_format import _pick_fmt, _pick_key_input
from . import identity_constants as idc

# ═══════════════════════════════════════════════════════════════
# ACTION 2 — ENCRYPT
# ═══════════════════════════════════════════════════════════════


def action_encrypt() -> None:
    global _SESSION
    show_banner()
    _title("ENCRYPT  —  Vernam XOR Cipher")
    _info("C = P ⊕ K  (XOR plaintext with key byte-by-byte)")
    _info("Key length must be ≥ plaintext length for true OTP.")
    print()

    # ── Plaintext input ──────────────────────────────────────────
    opts_pt = [
        ("1", "Type / paste text", "UTF-8 multi-line"),
        ("2", "Hex bytes",         "raw hex input"),
        ("3", "Load from file",    "any file type"),
    ]
    ic = _menu(opts_pt, title="PLAINTEXT INPUT")

    plaintext: bytes
    if ic == "3":
        path = _ask_path("File path", "plaintext.txt")
        try:
            plaintext = path.read_bytes()
            _ok(f"Loaded {len(plaintext):,} bytes from {path.name}")
        except FileNotFoundError:
            _err(f"File not found: {path}"); pause(); return
        except Exception as e:
            _err(f"Cannot read file: {e}"); pause(); return
    elif ic == "2":
        raw = _ask("Hex plaintext", "")
        try:
            plaintext = _from_hex(raw)
        except Exception as e:
            _err(f"Invalid hex: {e}"); pause(); return
    else:
        text      = _ask_multiline("Plaintext")
        plaintext = text.encode("utf-8")

    if not plaintext:
        _err("Empty plaintext — nothing to encrypt."); pause(); return

    _info(f"Plaintext size: {len(plaintext):,} bytes")
    print()

    # ── Key input ────────────────────────────────────────────────
    key_result = _pick_key_input(allow_generate=True)
    generated_new = False

    if key_result is None:
        # User chose auto-generate
        _spinner("Generating OTP key…", 0.3)
        key           = generate_key(len(plaintext))
        generated_new = True
        _ok(f"Generated {len(key):,}-byte OTP key.")
    else:
        key = key_result

    if len(key) < len(plaintext):
        _err(f"Key too short: {len(key):,} < {len(plaintext):,} bytes.")
        _warn("OTP requires key length ≥ message length.")
        pause(); return

    if not generated_new:
        print()
        _warn("You supplied an existing key.")
        _warn("NEVER reuse a One-Time Pad key — it destroys secrecy.")

    # ── Optional integrity tag ───────────────────────────────────
    add_tag = _ask_yn("Add HMAC-SHA256 integrity tag?", "y")

    # ── Encrypt ──────────────────────────────────────────────────
    _spinner("Encrypting…", 0.25)
    try:
        ciphertext = vernam_xor(plaintext, key)
    except Exception as e:
        _err(str(e)); pause(); return

    hmac_tag = _make_integrity_tag(ciphertext, key) if add_tag else None

    # ── Output format ─────────────────────────────────────────────
    print()
    fmt    = _pick_fmt("Ciphertext output format")
    ct_str = _format_output(ciphertext, fmt) if fmt != "bin" else None
    k_str  = _format_output(key[:len(plaintext)], fmt) if fmt != "bin" else None

    # ── Results ───────────────────────────────────────────────────
    entropy = _shannon_entropy(key)
    quality, quality_raw = _key_quality(key)

    print()
    print(SEP2)
    _title("ENCRYPTION RESULT")
    _hit("Plaintext size",  f"{len(plaintext):,} bytes")
    _hit("Key size",        f"{len(key):,} bytes  (used: {len(plaintext):,})")
    _hit("Ciphertext size", f"{len(ciphertext):,} bytes")
    _hit("Key entropy",     _entropy_bar(entropy))
    _hit("Key quality",     quality)
    if hmac_tag:
        _hit("HMAC-SHA256 tag", color(_to_hex(hmac_tag)[:40] + "…", C.PURPLE))
    print()

    _hex_dump(ciphertext, "Ciphertext Preview", C.ORANGE, 64)

    if fmt != "bin" and ct_str:
        _title("CIPHERTEXT")
        for i in range(0, min(len(ct_str), 192), 64):
            print(f"    {color(ct_str[i:i+64], C.ORANGE)}")
        if len(ct_str) > 192:
            print(color(f"    … ({len(ct_str):,} chars total)", C.DIM))
        print()

    print(SEP2)

    # ── Save dialog ───────────────────────────────────────────────
    print()
    _info(f"Output directory: {color(str(idc.OUTPUT_DIR.resolve()), C.TEAL)}")
    if _ask_yn("Save output files?", "y"):
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        ext   = "hex" if fmt == "hex" else ("b64" if fmt == "b64" else "bin")

        if fmt == "bin":
            _save_file(f"opad_ciphertext_{stamp}.bin",  ciphertext,  "Ciphertext")
            if generated_new:
                _save_file(f"opad_key_{stamp}.bin",     key[:len(plaintext)], "Key")
        else:
            _save_file(f"opad_ciphertext_{stamp}.{ext}", ct_str,     "Ciphertext")
            if generated_new:
                _save_file(f"opad_key_{stamp}.{ext}",    k_str,      "Key")

        if hmac_tag:
            _save_file(f"opad_hmac_{stamp}.hex",
                       _to_hex(hmac_tag), "HMAC tag")

        # Bundle JSON package
        if _ask_yn("Save full encryption package (JSON)?", "n"):
            bundle = {
                "tool":        TOOL,
                "version":     VERSION,
                "timestamp":   stamp,
                "format":      fmt,
                "plaintext_size": len(plaintext),
                "key_size":    len(key),
                "ciphertext":  ct_str or _to_hex(ciphertext),
                "key":         k_str  or _to_hex(key[:len(plaintext)]),
                "hmac_tag":    _to_hex(hmac_tag) if hmac_tag else None,
                "key_entropy": round(entropy, 6),
                "key_quality": quality_raw,
                "sha256_key":  hashlib.sha256(key).hexdigest(),
            }
            _save_file(f"opad_bundle_{stamp}.json",
                       json.dumps(bundle, indent=2), "Bundle (JSON)")
            _warn("Bundle contains plaintext key — store securely!")

        if generated_new:
            _warn("Store the key separately from the ciphertext!")
            _warn("Losing the key = permanent data loss.")

    # Clipboard
    if fmt != "bin" and ct_str:
        if _ask_yn("Copy ciphertext to clipboard?", "n"):
            if _copy_to_clipboard(ct_str):
                _ok("Ciphertext copied to clipboard.")
            else:
                _warn("Clipboard not available.")

    _SESSION["encryptions"]     += 1
    _SESSION["bytes_processed"] += len(plaintext)
    pause()
