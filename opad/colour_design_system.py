from __future__ import annotations

import os
import shutil
import sys
import time

# ═══════════════════════════════════════════════════════════════
# TERMINAL COLOR / STYLE SYSTEM
# ═══════════════════════════════════════════════════════════════


class C:
    RED     = "\033[91m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    CYAN    = "\033[96m"
    WHITE   = "\033[97m"
    BOLD    = "\033[1m"
    RESET   = "\033[0m"
    MAGENTA = "\033[95m"
    BLUE    = "\033[94m"
    DIM     = "\033[2m"
    ORANGE  = "\033[38;5;208m"
    PURPLE  = "\033[38;5;135m"
    TEAL    = "\033[38;5;51m"
    GREY    = "\033[38;5;245m"
    ITALIC  = "\033[3m"
    UNDER   = "\033[4m"
    BG_RED  = "\033[41m"
    BG_GRN  = "\033[42m"

_NO_COLOR = os.environ.get("NO_COLOR") or not sys.stdout.isatty()

def color(text: str, *clrs: str) -> str:
    if _NO_COLOR:
        return str(text)
    return "".join(clrs) + str(text) + C.RESET

def clear() -> None:
    os.system("cls" if os.name == "nt" else "clear")

def pause() -> None:
    input(color("\n  [↩] Press Enter to continue…", C.YELLOW + C.DIM))

def _term_width() -> int:
    try:
        return shutil.get_terminal_size().columns
    except Exception:
        return 80

W = min(_term_width(), 76)

SEP   = color("─" * W, C.CYAN + C.DIM)
SEP2  = color("═" * W, C.GREEN + C.DIM)
SEP_Y = color("─" * W, C.YELLOW + C.DIM)

def _ok(msg: str)   -> None: print(f"  {color('[✔]', C.GREEN + C.BOLD)}  {color(msg, C.WHITE)}")
def _warn(msg: str) -> None: print(f"  {color('[!]', C.YELLOW + C.BOLD)}  {color(msg, C.YELLOW)}")
def _err(msg: str)  -> None: print(f"  {color('[✘]', C.RED + C.BOLD)}  {color(msg, C.RED)}")
def _info(msg: str) -> None: print(f"  {color('[·]', C.CYAN)}  {color(msg, C.GREY)}")
def _sec(msg: str)  -> None: print(f"  {color('[🔒]', C.MAGENTA)}  {color(msg, C.MAGENTA)}")

def _hit(label: str, value, col: str = C.WHITE) -> None:
    label_s = color(f"  {label:<26}", C.DIM)
    value_s = color(str(value), col) if col else str(value)
    print(label_s + value_s)

def _title(text: str) -> None:
    print(color(f"  ┌─ {text}", C.YELLOW + C.BOLD))
    print()

def _spinner(msg: str, seconds: float = 0.4) -> None:
    frames = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]
    end_t  = time.time() + seconds
    i      = 0
    while time.time() < end_t:
        sys.stdout.write(f"\r  {color(frames[i%len(frames)], C.CYAN)}  {color(msg, C.DIM)}")
        sys.stdout.flush()
        time.sleep(0.08)
        i += 1
    sys.stdout.write("\r" + " " * (len(msg) + 8) + "\r")
    sys.stdout.flush()
