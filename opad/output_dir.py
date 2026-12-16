from __future__ import annotations

from pathlib import Path
from typing import Optional

from .banner import show_banner
from .colour_design_system import C, _err, _info, _ok, _title, _warn, color, pause
from .identity_constants import _DEFAULT_OUTPUT, _SESSION
from .input_helpers import _ask_path, _menu
from . import identity_constants as idc

# ═══════════════════════════════════════════════════════════════
# OUTPUT DIRECTORY SELECTOR
# ═══════════════════════════════════════════════════════════════


def _select_output_dir() -> Path:
    """
    Interactive output directory selector.
    Returns chosen Path (created if needed).
    """
    show_banner()
    _title("OUTPUT DIRECTORY SETTINGS")

    _info(f"Current directory  →  {color(str(idc.OUTPUT_DIR.resolve()), C.GREEN)}")
    print()

    opts = [
        ("1", "Keep current",            str(idc.OUTPUT_DIR.resolve())),
        ("2", "Default  (opad_output/)", "Restore default"),
        ("3", "Custom path",             "Type any path"),
        ("4", "Home folder",             str(Path.home())),
        ("5", "Current working dir",     str(Path.cwd())),
        ("6", "Desktop",                 str(Path.home() / "Desktop")),
    ]
    ch = _menu(opts, default="1")

    if ch == "1":
        chosen = idc.OUTPUT_DIR
    elif ch == "2":
        chosen = _DEFAULT_OUTPUT
    elif ch == "3":
        chosen = _ask_path("Enter path", str(Path.home() / "opad_output"))
    elif ch == "4":
        chosen = Path.home() / "opad_output"
    elif ch == "5":
        chosen = Path.cwd() / "opad_output"
    elif ch == "6":
        desk = Path.home() / "Desktop"
        chosen = desk / "opad_output"
    else:
        chosen = idc.OUTPUT_DIR

    try:
        chosen.mkdir(parents=True, exist_ok=True)
        idc.OUTPUT_DIR = chosen
        _ok(f"Output directory set to:")
        print(f"    {color(str(idc.OUTPUT_DIR.resolve()), C.TEAL)}")
    except PermissionError:
        _err("Permission denied — keeping previous directory.")
    except Exception as e:
        _err(f"Error: {e}")

    print()
    pause()
    return idc.OUTPUT_DIR


def _save_file(filename: str, data: bytes | str,
               label: str = "File") -> Optional[Path]:
    """Write to idc.OUTPUT_DIR and report. Returns path or None."""
    global _SESSION
    idc.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out = idc.OUTPUT_DIR / filename
    try:
        if isinstance(data, bytes):
            out.write_bytes(data)
        else:
            out.write_text(data, encoding="utf-8")
        _ok(f"{label} saved → {color(str(out), C.TEAL)}")
        _SESSION["files_saved"] += 1
        return out
    except PermissionError:
        _err(f"Permission denied: {out}")
        _warn("Use [O] Output Settings to change the save location.")
    except Exception as e:
        _err(f"Save failed: {e}")
    return None
