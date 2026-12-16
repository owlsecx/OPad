from __future__ import annotations

import sys
import time

from .action_decrypt import action_decrypt
from .action_encrypt import action_encrypt
from .action_file_crypt import action_file_ops
from .action_generate import action_generate
from .action_key_analysis import action_analyse
from .action_key_split import action_split
from .banner import show_banner
from .colour_design_system import C, SEP, clear, color
from .help_screen import show_help
from .identity_constants import DEV, SITE, _SESSION
from .output_dir import _select_output_dir
from .session_stats import show_session_stats
from . import identity_constants as idc

# ═══════════════════════════════════════════════════════════════
# MAIN MENU
# ═══════════════════════════════════════════════════════════════


MENU_ITEMS = [
    ("1", "Generate Key",    "CSPRNG — any length"),
    ("2", "Encrypt",         "XOR plaintext with OTP key"),
    ("3", "Decrypt",         "XOR ciphertext → plaintext"),
    ("4", "Key Analysis",    "entropy · chi-squared · histogram"),
    ("5", "Key Split",       "XOR secret sharing — N shares"),
    ("6", "File Ops",        "encrypt / decrypt any file"),
    ("O", "Output Settings", f"currently: {str(idc.OUTPUT_DIR.resolve())[:30]}…"),
    ("S", "Session Stats",   "runtime counters"),
]

def _render_menu() -> None:
    show_banner()
    print(color("  Perfect Secrecy — when used correctly.", C.DIM + C.ITALIC))
    print()
    for key, name, desc in MENU_ITEMS:
        k_c = color(f"[{key}]", C.GREEN + C.BOLD)
        n_c = color(name, C.WHITE + C.BOLD) if key.isdigit() else color(name, C.CYAN)
        d_c = color(f"  —  {desc}", C.DIM)
        print(f"    {k_c}  {n_c:<24}{d_c}")

    print()
    print(f"    {color('[H]', C.YELLOW + C.BOLD)}  "
          f"{color('Help', C.YELLOW):<24}"
          f"{color('  —  full reference & theory', C.DIM)}"
          f"    {color('[X]', C.RED + C.BOLD)}  {color('Exit', C.RED)}")
    print()
    print(SEP)
    print(color(
        f"  Output → {str(idc.OUTPUT_DIR.resolve())}", C.DIM + C.ITALIC))
    print()

def main_menu() -> None:
    global MENU_ITEMS
    while True:
        # Refresh output path label in menu item
        MENU_ITEMS[6] = ("O", "Output Settings",
                         str(idc.OUTPUT_DIR.resolve())[:38])
        _render_menu()

        try:
            choice = input(
                color("  [»] Select: ", C.CYAN + C.BOLD)
            ).strip().upper()
        except (EOFError, KeyboardInterrupt):
            choice = "X"

        if   choice == "1": action_generate()
        elif choice == "2": action_encrypt()
        elif choice == "3": action_decrypt()
        elif choice == "4": action_analyse()
        elif choice == "5": action_split()
        elif choice == "6": action_file_ops()
        elif choice == "O": _select_output_dir()
        elif choice == "S": show_session_stats()
        elif choice == "H": show_help()
        elif choice in ("X", "Q", "0", "EXIT", "QUIT"):
            clear()
            print()
            print(color(f"  ╔{'═'*46}╗", C.CYAN + C.DIM))
            print(color(f"  ║{'  Session Summary':^46}║", C.CYAN + C.BOLD))
            print(color(f"  ╠{'═'*46}╣", C.CYAN + C.DIM))
            print(color(f"  ║  Keys generated :  {_SESSION['keys_generated']:<26}║", C.WHITE))
            print(color(f"  ║  Encryptions    :  {_SESSION['encryptions']:<26}║", C.WHITE))
            print(color(f"  ║  Decryptions    :  {_SESSION['decryptions']:<26}║", C.WHITE))
            print(color(f"  ║  Files saved    :  {_SESSION['files_saved']:<26}║", C.WHITE))
            print(color(f"  ╚{'═'*46}╝", C.CYAN + C.DIM))
            print()
            print(color(f"  Goodbye.  {DEV}  ·  {SITE}", C.CYAN + C.DIM))
            print()
            sys.exit(0)
        else:
            print(color("  [!] Invalid choice — use numbers or letters shown.", C.ORANGE))
            time.sleep(0.5)
