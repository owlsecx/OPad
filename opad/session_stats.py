from __future__ import annotations

import platform
import sys

from .banner import show_banner
from .colour_design_system import C, SEP2, _hit, _title, pause
from .identity_constants import _SESSION
from . import identity_constants as idc

# ═══════════════════════════════════════════════════════════════
# SESSION STATS
# ═══════════════════════════════════════════════════════════════


def show_session_stats() -> None:
    show_banner()
    _title("SESSION STATISTICS")
    _hit("Started at",       _SESSION["started"])
    _hit("Keys generated",   str(_SESSION["keys_generated"]),   C.GREEN)
    _hit("Encryptions",      str(_SESSION["encryptions"]),      C.ORANGE)
    _hit("Decryptions",      str(_SESSION["decryptions"]),      C.CYAN)
    _hit("Analyses run",     str(_SESSION["analyses"]),         C.YELLOW)
    _hit("Files saved",      str(_SESSION["files_saved"]),      C.MAGENTA)
    _hit("Bytes processed",  f"{_SESSION['bytes_processed']:,}", C.WHITE)
    print()
    _hit("Output directory", str(idc.OUTPUT_DIR.resolve()),         C.TEAL)
    _hit("Platform",         platform.platform(terse=True),     C.DIM)
    _hit("Python",           sys.version.split()[0],            C.DIM)
    print()
    print(SEP2)
    pause()
