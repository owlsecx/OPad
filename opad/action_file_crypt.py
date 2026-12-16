from __future__ import annotations

from datetime import datetime
import hashlib
import json

from .banner import show_banner
from .colour_design_system import C, SEP2, _err, _hit, _info, _ok, _spinner, _title, _warn, color, pause
from .encode_decode import _from_hex, _to_hex
from .entropy_stats import _entropy_bar, _key_quality, _shannon_entropy
from .identity_constants import TOOL, VERSION, _SESSION
from .input_helpers import _ask, _ask_path, _ask_yn, _menu
from .otp_core import _make_integrity_tag, _verify_integrity, generate_key, vernam_xor
from .output_dir import _save_file
from .save_format import _pick_key_input
from . import identity_constants as idc

# ═══════════════════════════════════════════════════════════════
# ACTION 6 — FILE ENCRYPT / DECRYPT
# ═══════════════════════════════════════════════════════════════


def action_file_ops() -> None:
    global _SESSION
    show_banner()
    _title("FILE OPERATIONS  —  Batch Encrypt / Decrypt Files")
    _info("Encrypt or decrypt any file type using OTP XOR.")
    _info("Supports binary, text, images, archives — any format.")
    print()

    opts = [
        ("1", "Encrypt a file", "→ .opad encrypted output"),
        ("2", "Decrypt a file", "→ restore original file"),
    ]
    op = _menu(opts)

    if op == "1":
        # ── File encrypt ──────────────────────────────────────────
        src_path = _ask_path("Source file path", "")
        if not src_path.name:
            _err("No file specified."); pause(); return
        try:
            plaintext = src_path.read_bytes()
        except FileNotFoundError:
            _err(f"File not found: {src_path}"); pause(); return
        except Exception as e:
            _err(f"Cannot read: {e}"); pause(); return

        _ok(f"Loaded  {src_path.name}  ({len(plaintext):,} bytes)")
        print()

        key_result = _pick_key_input(allow_generate=True)
        if key_result is None:
            _spinner("Generating OTP key…", 0.3)
            key           = generate_key(len(plaintext))
            generated_new = True
            _ok(f"Generated {len(key):,}-byte key.")
        else:
            key           = key_result
            generated_new = False
            if len(key) < len(plaintext):
                _err(f"Key too short: {len(key):,} < {len(plaintext):,}.")
                pause(); return

        _spinner("Encrypting file…", 0.4)
        ciphertext = vernam_xor(plaintext, key)
        hmac_tag   = _make_integrity_tag(ciphertext, key)
        entropy    = _shannon_entropy(key)
        quality, _ = _key_quality(key)

        print(SEP2)
        _title("FILE ENCRYPTION RESULT")
        _hit("Source",       src_path.name)
        _hit("Size",         f"{len(plaintext):,} bytes")
        _hit("Key entropy",  _entropy_bar(entropy))
        _hit("Key quality",  quality)
        _hit("HMAC-SHA256",  color(_to_hex(hmac_tag), C.PURPLE))
        print(SEP2)

        _info(f"Output directory: {color(str(idc.OUTPUT_DIR.resolve()), C.TEAL)}")
        stamp    = datetime.now().strftime("%Y%m%d_%H%M%S")
        out_name = f"{src_path.stem}_{stamp}.opad"
        key_name = f"{src_path.stem}_{stamp}.key"

        _save_file(out_name, ciphertext, "Encrypted file")
        if generated_new:
            _save_file(key_name, key, "OTP key (binary)")
            _warn("Keep the key file SECRET and separate from the .opad file.")

        # Save metadata
        meta = {
            "tool":          TOOL,
            "version":       VERSION,
            "timestamp":     stamp,
            "original_name": src_path.name,
            "original_size": len(plaintext),
            "key_file":      key_name if generated_new else "(user provided)",
            "hmac_tag":      _to_hex(hmac_tag),
            "sha256_plain":  hashlib.sha256(plaintext).hexdigest(),
            "sha256_cipher": hashlib.sha256(ciphertext).hexdigest(),
        }
        _save_file(f"{src_path.stem}_{stamp}.meta.json",
                   json.dumps(meta, indent=2), "Metadata")

        _SESSION["encryptions"]     += 1
        _SESSION["bytes_processed"] += len(plaintext)

    else:
        # ── File decrypt ──────────────────────────────────────────
        src_path = _ask_path("Encrypted file (.opad or any)", "file.opad")
        try:
            ciphertext = src_path.read_bytes()
        except FileNotFoundError:
            _err(f"File not found: {src_path}"); pause(); return
        except Exception as e:
            _err(f"Cannot read: {e}"); pause(); return

        _ok(f"Loaded  {src_path.name}  ({len(ciphertext):,} bytes)")

        # Try to load metadata
        meta_path = src_path.with_suffix(".meta.json")
        if meta_path.exists():
            try:
                meta      = json.loads(meta_path.read_text())
                hmac_tag  = _from_hex(meta.get("hmac_tag", ""))
                orig_name = meta.get("original_name", "output.bin")
                _ok(f"Metadata loaded — original: {orig_name}")
            except Exception:
                hmac_tag  = None
                orig_name = "decrypted_output.bin"
        else:
            hmac_tag  = None
            orig_name = _ask("Output filename", "decrypted_output.bin")

        print()
        key = _pick_key_input(allow_generate=False)
        if key is None:
            _err("No key provided."); pause(); return

        # HMAC check
        if hmac_tag:
            _spinner("Verifying integrity…", 0.2)
            if _verify_integrity(ciphertext, key, hmac_tag):
                _ok("Integrity verified — file is authentic.")
            else:
                _err("HMAC verification FAILED — file may be corrupted.")
                if not _ask_yn("Continue decryption anyway?", "n"):
                    pause(); return

        _spinner("Decrypting file…", 0.4)
        try:
            plaintext = vernam_xor(ciphertext, key)
        except Exception as e:
            _err(str(e)); pause(); return

        print(SEP2)
        _title("FILE DECRYPTION RESULT")
        _hit("Decrypted size", f"{len(plaintext):,} bytes")
        _hit("SHA-256",        hashlib.sha256(plaintext).hexdigest()[:48] + "…", C.DIM)
        print(SEP2)

        _info(f"Output directory: {color(str(idc.OUTPUT_DIR.resolve()), C.TEAL)}")
        _save_file(orig_name, plaintext, "Decrypted file")

        _SESSION["decryptions"]     += 1
        _SESSION["bytes_processed"] += len(ciphertext)

    pause()
