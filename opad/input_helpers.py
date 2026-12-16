from __future__ import annotations

from pathlib import Path

from .colour_design_system import C, _title, _warn, color

# ═══════════════════════════════════════════════════════════════
# INPUT HELPERS
# ═══════════════════════════════════════════════════════════════


def _ask(prompt: str, default: str = "") -> str:
    suffix = color(f" [{default}]", C.DIM) if default else ""
    try:
        raw = input(
            color(f"  [»] ", C.CYAN)
            + color(prompt, C.WHITE)
            + suffix
            + color(": ", C.CYAN)
        ).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return default
    return raw if raw else default

def _ask_path(prompt: str, default: str = "") -> Path:
    raw = _ask(prompt, default)
    p   = Path(raw).expanduser()
    return p

def _ask_int(prompt: str, default: int,
             lo: int = 1, hi: int = 10_000_000) -> int:
    raw = _ask(prompt, str(default))
    try:
        val = int(raw)
        return max(lo, min(val, hi))
    except ValueError:
        _warn(f"Invalid number — using {default}.")
        return default

def _ask_yn(prompt: str, default: str = "y") -> bool:
    raw = _ask(prompt + " (y/n)", default).lower()
    return raw.startswith("y")

def _ask_multiline(prompt: str) -> str:
    print(color(f"  [»] {prompt}", C.CYAN))
    print(color("      (type END on a new line to finish)", C.DIM))
    lines: list[str] = []
    while True:
        try:
            line = input("      ")
        except EOFError:
            break
        if line.strip().upper() == "END":
            break
        lines.append(line)
    return "\n".join(lines)

def _menu(options: list[tuple[str,str,str]],
          title: str = "", default: str = "1") -> str:
    """
    Render a numbered menu.
    options = [(key, label, description), …]
    Returns user choice string.
    """
    if title:
        _title(title)
    for key, label, desc in options:
        k  = color(f"[{key}]", C.GREEN + C.BOLD)
        lb = color(f"{label}", C.WHITE)
        d  = color(f"— {desc}", C.DIM) if desc else ""
        print(f"  {k}  {lb:<26} {d}")
    print()
    return _ask("Choose", default)
