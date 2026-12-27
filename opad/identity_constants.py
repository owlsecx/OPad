from __future__ import annotations

from datetime import datetime
from pathlib import Path

# ═══════════════════════════════════════════════════════════════
# IDENTITY
# ═══════════════════════════════════════════════════════════════


TOOL    = "OPad"
VERSION = "2.0.0"
DEV     = "khaled.s.haddad"
SITE    = "owlsec.org"
YEAR    = "2026"

# Default output directory (user can override per session)
_DEFAULT_OUTPUT = Path("opad_output")
OUTPUT_DIR      = _DEFAULT_OUTPUT          # mutable per session

# Session statistics
_SESSION = {
    "keys_generated":  0,
    "encryptions":     0,
    "decryptions":     0,
    "analyses":        0,
    "files_saved":     0,
    "bytes_processed": 0,
    "started":         datetime.now().strftime("%H:%M:%S"),
}
