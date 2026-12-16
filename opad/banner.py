from __future__ import annotations

from .colour_design_system import C, SEP, clear, color
from .identity_constants import DEV, SITE, VERSION

# ═══════════════════════════════════════════════════════════════
# BANNER
# ═══════════════════════════════════════════════════════════════


def show_banner() -> None:
    clear()
    art = r"""
  ██████╗ ██████╗  █████╗ ██████╗
 ██╔═══██╗██╔══██╗██╔══██╗██╔══██╗
 ██║   ██║██████╔╝███████║██║  ██║
 ██║   ██║██╔═══╝ ██╔══██║██║  ██║
 ╚██████╔╝██║     ██║  ██║██████╔╝
  ╚═════╝ ╚═╝     ╚═╝  ╚═╝╚═════╝"""
    print(color(art, C.GREEN + C.BOLD))
    tag  = color("  One-Time Pad & Vernam Cipher", C.WHITE)
    ver  = color(f"  {VERSION}", C.YELLOW + C.BOLD)
    dev  = color(f"  {DEV}", C.CYAN)
    site = color(f"  ·  {SITE}", C.GREY)
    print(f"{tag}  {ver}")
    print(f"{dev}{site}")
    print(SEP)
