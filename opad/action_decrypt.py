from __future__ import annotations

from datetime import datetime
from typing import Optional
import json
import textwrap

from .banner import show_banner
from .clipboard import _copy_to_clipboard
from .colour_design_system import C, SEP2, W, _err, _hit, _info, _ok, _spinner, _title, _warn, color, pause
from .encode_decode import _from_b64, _from_hex, _is_likely_hex, _to_b64, _to_hex
from .hexdump import _hex_dump
from .identity_constants import _SESSION
from .input_helpers import _ask, _ask_path, _ask_yn, _menu
from .otp_core import _verify_integrity, vernam_xor
from .output_dir import _save_file
from .save_format import _pick_fmt, _pick_key_input
from . import identity_constants as idc

# ═══════════════════════════════════════════════════════════════
# ACTION 3 — DECRYPT
# ═══════════════════════════════════════════════════════════════


def action_decrypt() -> None:
    global _SESSION
    show_banner()
    _title("DECRYPT  —  Vernam XOR Cipher")
    _info("P = C ⊕ K  (XOR is symmetric — same operation as encrypt)")
    _info("Provide the EXACT key used during encryption.")
    print()

    # ── Ciphertext input ─────────────────────────────────────────
    opts_ct = [
        ("1", "Paste hex",    "hexadecimal string"),
        ("2", "Paste Base64", "base-64 encoded"),
        ("3", "From file",    ".bin / .hex / .b64 / JSON bundle"),
    ]
    ic = _menu(opts_ct, title="CIPHERTEXT INPUT")

    ciphertext: bytes
    bundle_hmac: Optional[bytes] = None

    if ic == "3":
        path = _ask_path("File path", "ciphertext.hex")
        try:
            ext = path.suffix.lower()
            if ext == ".json":
                raw_text = path.read_text(encoding="utf-8")
                data     = json.loads(raw_text)
                ct_raw   = data.get("ciphertext", "")
                fmt_hint = data.get("format", "hex")
                ciphertext = _from_hex(ct_raw) if fmt_hint != "b64" else _from_b64(ct_raw)
                if data.get("hmac_tag"):
                    bundle_hmac = _from_hex(data["hmac_tag"])
                _ok("Loaded ciphertext from JSON bundle.")
                if bundle_hmac:
                    _info("HMAC integrity tag found in bundle.")
            elif ext == ".bin":
                ciphertext = path.read_bytes()
            else:
                raw_text = path.read_text(encoding="utf-8").strip()
                ciphertext = _from_hex(raw_text) if _is_likely_hex(raw_text) else _from_b64(raw_text)
            _ok(f"Loaded {len(ciphertext):,} bytes from {path.name}")
        except FileNotFoundError:
            _err(f"File not found: {path}"); pause(); return
        except json.JSONDecodeError:
            _err("Invalid JSON file."); pause(); return
        except Exception as e:
            _err(f"Cannot read: {e}"); pause(); return
    elif ic == "2":
        raw = _ask("Base64 ciphertext", "")
        try:
            ciphertext = _from_b64(raw)
        except Exception as e:
            _err(f"Invalid base64: {e}"); pause(); return
    else:
        raw = _ask("Hex ciphertext", "")
        try:
            ciphertext = _from_hex(raw)
        except Exception as e:
            _err(f"Invalid hex: {e}"); pause(); return

    if not ciphertext:
        _err("Empty ciphertext."); pause(); return

    _info(f"Ciphertext size: {len(ciphertext):,} bytes")
    print()

    # ── Key input ────────────────────────────────────────────────
    key = _pick_key_input(allow_generate=False)
    if key is None:
        _err("No key provided."); pause(); return

    if len(key) < len(ciphertext):
        _err(f"Key too short: {len(key):,} < {len(ciphertext):,} bytes.")
        pause(); return

    # ── HMAC integrity check ──────────────────────────────────────
    if bundle_hmac:
        _spinner("Verifying integrity tag…", 0.2)
        if _verify_integrity(ciphertext, key, bundle_hmac):
            _ok("HMAC-SHA256 integrity verified — ciphertext is authentic.")
        else:
            _err("HMAC verification FAILED!")
            _warn("The ciphertext, key, or tag may have been tampered with.")
            if not _ask_yn("Continue decryption anyway?", "n"):
                pause(); return
        print()
    elif _ask_yn("Paste HMAC-SHA256 tag to verify? (optional)", "n"):
        tag_hex = _ask("HMAC tag (hex)", "")
        try:
            tag = _from_hex(tag_hex)
            _spinner("Verifying…", 0.2)
            if _verify_integrity(ciphertext, key, tag):
                _ok("Integrity verified — ciphertext is authentic.")
            else:
                _err("HMAC mismatch — data may be corrupted or tampered.")
                if not _ask_yn("Continue anyway?", "n"):
                    pause(); return
        except Exception as e:
            _warn(f"Could not verify HMAC: {e}")
        print()

    # ── Decrypt ───────────────────────────────────────────────────
    _spinner("Decrypting…", 0.25)
    try:
        plaintext = vernam_xor(ciphertext, key)
    except Exception as e:
        _err(str(e)); pause(); return

    # Detect text vs binary
    try:
        decoded_text = plaintext.decode("utf-8")
        is_text      = True
    except UnicodeDecodeError:
        decoded_text = ""
        is_text      = False

    # ── Results ───────────────────────────────────────────────────
    print(SEP2)
    _title("DECRYPTION RESULT")
    _hit("Ciphertext size", f"{len(ciphertext):,} bytes")
    _hit("Plaintext size",  f"{len(plaintext):,} bytes")
    _hit("Content type",
         color("Text (UTF-8)", C.GREEN) if is_text
         else color("Binary data", C.YELLOW))
    print()

    if is_text:
        lines = decoded_text.splitlines()
        _title("PLAINTEXT")
        for line in lines[:30]:
            wrapped = textwrap.wrap(line, width=W - 8) or [""]
            for wl in wrapped:
                print(f"    {color(wl, C.WHITE)}")
        if len(lines) > 30:
            print(color(f"    … +{len(lines)-30} more lines ({len(lines)} total)", C.DIM))
        print()
    else:
        _hex_dump(plaintext, "Plaintext (binary)", C.WHITE, 96)

    print(SEP2)

    # ── Save dialog ───────────────────────────────────────────────
    print()
    _info(f"Output directory: {color(str(idc.OUTPUT_DIR.resolve()), C.TEAL)}")
    if _ask_yn("Save decrypted output?", "y"):
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        if is_text:
            _save_file(f"opad_plaintext_{stamp}.txt",
                       decoded_text, "Plaintext (text)")
        else:
            fmt_out = _pick_fmt("Save binary as", "3")
            if fmt_out == "bin":
                _save_file(f"opad_plaintext_{stamp}.bin",
                           plaintext, "Plaintext (binary)")
            elif fmt_out == "b64":
                _save_file(f"opad_plaintext_{stamp}.b64",
                           _to_b64(plaintext), "Plaintext (base64)")
            else:
                _save_file(f"opad_plaintext_{stamp}.hex",
                           _to_hex(plaintext), "Plaintext (hex)")

    # Clipboard
    if is_text and _ask_yn("Copy plaintext to clipboard?", "n"):
        if _copy_to_clipboard(decoded_text):
            _ok("Plaintext copied to clipboard.")
        else:
            _warn("Clipboard not available.")

    _SESSION["decryptions"]     += 1
    _SESSION["bytes_processed"] += len(ciphertext)
    pause()
