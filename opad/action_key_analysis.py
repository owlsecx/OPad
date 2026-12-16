from __future__ import annotations

from datetime import datetime
import hashlib
import json

from .banner import show_banner
from .colour_design_system import C, SEP2, _err, _hit, _info, _ok, _spinner, _title, color, pause
from .encode_decode import _from_b64, _from_hex, _is_likely_hex
from .entropy_stats import _chi_squared, _entropy_bar, _key_quality, _shannon_entropy
from .identity_constants import TOOL, VERSION, _SESSION
from .input_helpers import _ask, _ask_int, _ask_path, _ask_yn, _menu
from .otp_core import generate_key
from .output_dir import _save_file
from . import identity_constants as idc

# ═══════════════════════════════════════════════════════════════
# ACTION 4 — KEY ANALYSIS
# ═══════════════════════════════════════════════════════════════


def action_analyse() -> None:
    global _SESSION
    show_banner()
    _title("KEY ANALYSIS  —  Randomness & Entropy Audit")
    _info("Analyses Shannon entropy, chi-squared uniformity,")
    _info("byte distribution, and OTP suitability.")
    print()

    opts = [
        ("1", "Paste hex",         "hexadecimal key"),
        ("2", "Paste Base64",      "base-64 key"),
        ("3", "Load from file",    ".bin / .hex / .b64"),
        ("4", "Generate & analyse","instant CSPRNG key"),
    ]
    ic = _menu(opts, default="4")

    key: bytes
    if ic == "4":
        n   = _ask_int("Key length to generate (bytes)", 256, 8, 1_000_000)
        _spinner("Generating…", 0.3)
        key = generate_key(n)
        _ok(f"Generated {n:,}-byte key.")
    elif ic == "3":
        path = _ask_path("File path", "key.bin")
        try:
            ext = path.suffix.lower()
            if ext in (".hex", ".txt"):
                raw = path.read_text(encoding="utf-8").strip()
                key = _from_hex(raw) if _is_likely_hex(raw) else _from_b64(raw)
            elif ext == ".b64":
                key = _from_b64(path.read_text(encoding="utf-8").strip())
            else:
                key = path.read_bytes()
            _ok(f"Loaded {len(key):,} bytes from {path.name}")
        except FileNotFoundError:
            _err(f"File not found: {path}"); pause(); return
        except Exception as e:
            _err(str(e)); pause(); return
    elif ic == "2":
        raw = _ask("Base64", "")
        try:
            key = _from_b64(raw)
        except Exception as e:
            _err(str(e)); pause(); return
    else:
        raw = _ask("Hex", "")
        try:
            key = _from_hex(raw)
        except Exception as e:
            _err(str(e)); pause(); return

    if not key:
        _err("Empty input."); pause(); return

    _spinner("Analysing…", 0.4)

    # ── Compute statistics ────────────────────────────────────────
    entropy           = _shannon_entropy(key)
    quality, qual_raw = _key_quality(key)
    chi_sq, chi_pass  = _chi_squared(key)

    freq     = [0] * 256
    for b in key:
        freq[b] += 1
    unique   = sum(1 for f in freq if f > 0)
    max_freq = max(freq)
    min_freq = min((f for f in freq if f > 0), default=0)
    zeros    = freq[0x00]
    ff_ct    = freq[0xFF]

    # Autocorrelation (lag-1 XOR byte rate — rough measure)
    ac_bytes = sum(key[i] ^ key[i+1] for i in range(min(len(key)-1, 512)))
    ac_ratio = ac_bytes / (255.0 * min(len(key)-1, 512))

    # ── Display ───────────────────────────────────────────────────
    print(SEP2)
    _title("ANALYSIS REPORT")
    _hit("Size",          f"{len(key):,} bytes  ({len(key)*8:,} bits)")
    _hit("Entropy",       _entropy_bar(entropy))
    _hit("Quality",       quality + "  " + color(f"({entropy:.4f} b/B)", C.DIM))
    print()

    _hit("Unique values", f"{unique}/256  ({unique/256*100:.1f}%)",
         C.GREEN if unique > 200 else C.YELLOW)
    _hit("Max byte freq", f"{max_freq}  ({max_freq/len(key)*100:.3f}%)",
         C.GREEN if max_freq/len(key) < 0.02 else C.YELLOW)
    _hit("Min byte freq", f"{min_freq}")
    _hit("0x00 bytes",    f"{zeros}  ({zeros/len(key)*100:.2f}%)")
    _hit("0xFF bytes",    f"{ff_ct}  ({ff_ct/len(key)*100:.2f}%)")
    _hit("AC ratio",      f"{ac_ratio:.4f}  " +
         color("(close to 0.5 = good)", C.DIM))
    print()

    _hit("Chi-squared",   f"{chi_sq:.4f}",
         C.GREEN if chi_pass else C.RED)
    _hit("Uniformity test",
         color("PASS — bytes are well-distributed", C.GREEN + C.BOLD)
         if chi_pass
         else color("FAIL — distribution is non-uniform", C.RED + C.BOLD))
    print()

    # ── Fingerprints ──────────────────────────────────────────────
    _title("KEY FINGERPRINTS")
    _hit("MD5",    hashlib.md5(key).hexdigest(), C.DIM)
    _hit("SHA-1",  hashlib.sha1(key).hexdigest(), C.DIM)
    _hit("SHA-256",hashlib.sha256(key).hexdigest(), C.DIM)
    print()

    # ── Byte frequency histogram (top 16) ─────────────────────────
    _title("BYTE FREQUENCY HISTOGRAM  (top 16)")
    top16 = sorted(enumerate(freq), key=lambda x: -x[1])[:16]
    for bv, cnt in top16:
        bar_n = int(cnt / max(freq) * 24) if max_freq else 0
        bar   = color("█" * bar_n, C.GREEN) + color("░" * (24 - bar_n), C.DIM)
        pct   = cnt / len(key) * 100
        print(f"    {color(f'0x{bv:02X}', C.CYAN)}  [{bar}]  "
              f"{color(f'{cnt:5d}', C.WHITE)}  {color(f'{pct:.2f}%', C.DIM)}")
    print()

    # ── OTP suitability verdict ────────────────────────────────────
    _title("OTP SUITABILITY VERDICT")
    suitable = entropy >= 7.9 and chi_pass and unique > 200
    if suitable:
        print(f"    {color('✔  SUITABLE', C.GREEN + C.BOLD)}  "
              f"{color('— This key meets all OTP requirements.', C.GREEN)}")
    elif entropy >= 7.5 and chi_pass:
        print(f"    {color('⚠  ACCEPTABLE', C.YELLOW + C.BOLD)}  "
              f"{color('— Marginal quality; consider regenerating.', C.YELLOW)}")
    else:
        print(f"    {color('✘  NOT SUITABLE', C.RED + C.BOLD)}  "
              f"{color('— Do NOT use for One-Time Pad encryption.', C.RED)}")
    print()

    # ── Optional: save report ─────────────────────────────────────
    print(SEP2)
    print()
    _info(f"Output directory: {color(str(idc.OUTPUT_DIR.resolve()), C.TEAL)}")
    if _ask_yn("Save analysis report (JSON)?", "n"):
        stamp  = datetime.now().strftime("%Y%m%d_%H%M%S")
        report = {
            "tool":         TOOL,
            "version":      VERSION,
            "timestamp":    stamp,
            "length_bytes": len(key),
            "entropy":      round(entropy, 6),
            "quality":      qual_raw,
            "chi_squared":  round(chi_sq, 4),
            "chi_pass":     chi_pass,
            "unique_bytes": unique,
            "max_freq":     max_freq,
            "min_freq":     min_freq,
            "zeros":        zeros,
            "ff_bytes":     ff_ct,
            "ac_ratio":     round(ac_ratio, 4),
            "md5":          hashlib.md5(key).hexdigest(),
            "sha1":         hashlib.sha1(key).hexdigest(),
            "sha256":       hashlib.sha256(key).hexdigest(),
            "suitable_otp": suitable,
        }
        _save_file(f"opad_analysis_{stamp}.json",
                   json.dumps(report, indent=2), "Report (JSON)")

    _SESSION["analyses"] += 1
    pause()
