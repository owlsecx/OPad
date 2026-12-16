# ══════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════════
import sys

from .colour_design_system import C, clear, color
from .identity_constants import DEV, SITE
from .cli_mode import _run_cli
from .main_menu import main_menu


def main() -> None:
    if len(sys.argv) > 1:
        try:
            if _run_cli(sys.argv[1:]):
                sys.exit(0)
        except SystemExit:
            raise
        except Exception as _e:
            print(f"OPad error: {_e}", file=sys.stderr)
            sys.exit(1)
    try:
        main_menu()
    except KeyboardInterrupt:
        clear()
        print(color(
            f"\n  [!] OPad interrupted.  {DEV}  ·  {SITE}\n",
            C.YELLOW))
        sys.exit(0)
