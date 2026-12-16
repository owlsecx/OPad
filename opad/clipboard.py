from __future__ import annotations

import subprocess
import sys

# ═══════════════════════════════════════════════════════════════
# CLIPBOARD (best-effort)
# ═══════════════════════════════════════════════════════════════


def _copy_to_clipboard(text: str) -> bool:
    """Try to copy text to clipboard. Returns True on success."""
    try:
        import subprocess
        if sys.platform == "darwin":
            subprocess.run(["pbcopy"], input=text.encode(), check=True)
            return True
        elif sys.platform.startswith("linux"):
            for cmd in (["xclip","-selection","clipboard"],
                        ["xsel","--clipboard","--input"],
                        ["wl-copy"]):
                try:
                    subprocess.run(cmd, input=text.encode(),
                                   check=True, capture_output=True)
                    return True
                except FileNotFoundError:
                    continue
        elif sys.platform == "win32":
            subprocess.run(["clip"], input=text.encode(), check=True)
            return True
    except Exception:
        pass
    return False
