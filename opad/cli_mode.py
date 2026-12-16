from __future__ import annotations

from pathlib import Path
import argparse
import hashlib
import json

from .encode_decode import _to_b64, _to_hex
from .entropy_stats import _chi_squared, _key_quality, _shannon_entropy
from .identity_constants import DEV, SITE, VERSION
from .otp_core import generate_key

# ═══════════════════════════════════════════════════════════════
# CLI MODE  (non-interactive)
# ═══════════════════════════════════════════════════════════════


def _run_cli(argv) -> bool:
    import argparse
    ap = argparse.ArgumentParser(
        prog="OPad",
        description=f"OPad {VERSION} — One-Time Pad & Vernam Cipher",
        epilog=f"{DEV} \u00b7 {SITE}",
    )
    ap.add_argument("--version", action="version", version=f"OPad {VERSION}")
    ap.add_argument("--genkey", type=int, metavar="N",
                    help="Generate N cryptographically random bytes and print them")
    ap.add_argument("--format", choices=["hex", "b64"], default="hex",
                    help="Output encoding for --genkey (default: hex)")
    ap.add_argument("--analyze", metavar="FILE",
                    help="Analyse a key file's entropy/quality and print JSON")
    args = ap.parse_args(argv)

    if args.genkey is not None:
        key = generate_key(max(1, args.genkey))
        print(_to_b64(key) if args.format == "b64" else _to_hex(key))
        return True

    if args.analyze:
        data = Path(args.analyze).expanduser().read_bytes()
        e = _shannon_entropy(data)
        chi, chi_pass = _chi_squared(data)
        _, qual = _key_quality(data)
        print(json.dumps({
            "file": args.analyze,
            "bytes": len(data),
            "entropy": round(e, 6),
            "quality": qual,
            "chi_squared": round(chi, 4),
            "chi_pass": chi_pass,
            "sha256": hashlib.sha256(data).hexdigest(),
        }, indent=2))
        return True

    return False
