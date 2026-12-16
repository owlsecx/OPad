from __future__ import annotations

from datetime import datetime
import hashlib
import json

from .banner import show_banner
from .clipboard import _copy_to_clipboard
from .colour_design_system import C, SEP2, _hit, _info, _ok, _spinner, _title, _warn, color, pause
from .encode_decode import _format_output, _to_b64, _to_hex
from .entropy_stats import _chi_squared, _entropy_bar, _key_quality, _shannon_entropy
from .hexdump import _hex_dump
from .identity_constants import TOOL, VERSION, _SESSION
from .input_helpers import _ask_int, _ask_yn
from .otp_core import generate_key
from .output_dir import _save_file
from .save_format import _pick_fmt
from . import identity_constants as idc

# ═══════════════════════════════════════════════════════════════
# ACTION 1 — GENERATE KEY
# ═══════════════════════════════════════════════════════════════


def action_generate() -> None:
    global _SESSION
    show_banner()
    _title("GENERATE ONE-TIME PAD KEY")
    _info("Cryptographically secure key via os.urandom / secrets.")
    _info("Every byte is independently random — CSPRNG guaranteed.")
    print()

    length = _ask_int("Key length (bytes)", 32, 1, 10_000_000)
    fmt    = _pick_fmt("Key output format")

    _spinner("Generating entropy…", 0.35)
    key     = generate_key(length)
    entropy = _shannon_entropy(key)
    quality, quality_raw = _key_quality(key)
    chi_sq, chi_pass     = _chi_squared(key)

    print(SEP2)
    _title("KEY GENERATED")
    _hit("Length",        f"{length:,} bytes  ({length * 8:,} bits)")
    _hit("Entropy",       _entropy_bar(entropy))
    _hit("Quality",       quality + "  " + color(f"({entropy:.4f} b/B)", C.DIM))
    _hit("Chi-squared",   f"{chi_sq:.2f}  " + (
                          color("PASS", C.GREEN + C.BOLD)
                          if chi_pass
                          else color("FAIL", C.RED + C.BOLD)))
    _hit("SHA-256",       hashlib.sha256(key).hexdigest()[:48] + "…", C.DIM)
    print()

    if fmt == "bin":
        _hex_dump(key, "Key Preview (first 96 bytes)", C.GREEN, 96)
    else:
        encoded = _format_output(key, fmt)
        _title("KEY OUTPUT")
        chunk = 64
        for i in range(0, min(len(encoded), 320), chunk):
            print(f"    {color(encoded[i:i+chunk], C.GREEN)}")
        if len(encoded) > 320:
            print(color(f"    … ({len(encoded):,} chars total)", C.DIM))
        print()

    if quality_raw == "WEAK":
        _warn("Key entropy is LOW — do NOT use for OTP encryption.")
    if not chi_pass:
        _warn("Chi-squared test FAILED — key may not be uniform.")

    print(SEP2)

    # ── Save dialog ──────────────────────────────────────────────
    print()
    _info(f"Output directory: {color(str(idc.OUTPUT_DIR.resolve()), C.TEAL)}")
    if _ask_yn("Save key to file?", "y"):
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        if fmt == "bin":
            _save_file(f"opad_key_{stamp}.bin",   key,              "Key (binary)")
        elif fmt == "b64":
            _save_file(f"opad_key_{stamp}.b64",   _to_b64(key),     "Key (base64)")
        else:
            _save_file(f"opad_key_{stamp}.hex",   _to_hex(key),     "Key (hex)")

        # Optional: save JSON metadata
        if _ask_yn("Save key metadata (JSON)?", "n"):
            meta = {
                "tool":       TOOL,
                "version":    VERSION,
                "timestamp":  stamp,
                "length_bytes": length,
                "entropy":    round(entropy, 6),
                "quality":    quality_raw,
                "chi_squared": round(chi_sq, 4),
                "chi_pass":   chi_pass,
                "sha256":     hashlib.sha256(key).hexdigest(),
                "format":     fmt,
            }
            _save_file(f"opad_key_meta_{stamp}.json",
                       json.dumps(meta, indent=2), "Metadata (JSON)")

    # Optional clipboard
    if fmt != "bin":
        encoded = _format_output(key, fmt)
        if _ask_yn("Copy key to clipboard?", "n"):
            if _copy_to_clipboard(encoded):
                _ok("Key copied to clipboard.")
            else:
                _warn("Clipboard not available on this system.")

    _SESSION["keys_generated"] += 1
    pause()
