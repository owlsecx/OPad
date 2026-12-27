from __future__ import annotations

from pathlib import Path
import argparse
import hashlib
import json
import sys

from .encode_decode import _from_b64, _from_hex, _to_b64, _to_hex
from .entropy_stats import _chi_squared, _key_quality, _shannon_entropy
from .identity_constants import DEV, SITE, VERSION
from .otp_core import generate_key, vernam_xor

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
    ap.add_argument("--format", choices=["hex", "b64", "raw"], default="hex",
                    help="Key/output encoding for --genkey and --key (default: hex)")
    ap.add_argument("--analyze", metavar="FILE",
                    help="Analyse a key file's entropy/quality and print JSON")
    ap.add_argument("--encrypt", metavar="FILE", help="Vernam-XOR encrypt FILE with --key")
    ap.add_argument("--decrypt", metavar="FILE", help="Vernam-XOR decrypt FILE with --key")
    ap.add_argument("--key", metavar="FILE", help="Key file for --encrypt / --decrypt")
    ap.add_argument("--out", metavar="FILE", help="Write raw output bytes to FILE")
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

    if args.encrypt or args.decrypt:
        src = args.encrypt or args.decrypt
        if not args.key:
            print("[\u2718] --encrypt/--decrypt need --key FILE", file=sys.stderr)
            return True
        kp = Path(args.key).expanduser()
        if args.format == "raw":
            key = kp.read_bytes()
        elif args.format == "b64":
            key = _from_b64(kp.read_text().strip())
        else:
            key = _from_hex(kp.read_text().strip())
        data = Path(src).expanduser().read_bytes()
        try:
            out = vernam_xor(data, key)
        except Exception as exc:
            print(f"[\u2718] {exc}", file=sys.stderr)
            return True
        if args.out:
            Path(args.out).expanduser().write_bytes(out)
            print(f"wrote {len(out)} bytes \u2192 {args.out}")
        else:
            print(_to_hex(out))
        return True

    return False
