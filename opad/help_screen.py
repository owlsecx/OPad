from __future__ import annotations

from .banner import show_banner
from .colour_design_system import C, W, _hit, color, pause
from .identity_constants import DEV, SITE, VERSION

# ═══════════════════════════════════════════════════════════════
# HELP — FULL REFERENCE
# ═══════════════════════════════════════════════════════════════


def show_help() -> None:
    show_banner()

    sections = [
        ("WHAT IS ONE-TIME PAD?", [
            "The One-Time Pad (OTP) is the only cipher with PROVEN information-",
            "theoretic security. Given a perfectly random key used only once,",
            "ciphertext reveals ZERO information about the plaintext — even",
            "to an attacker with unlimited computing power.",
            "",
            "Requirements for perfect secrecy:",
            "  1. Key MUST be truly random (guaranteed by CSPRNG here)",
            "  2. Key length MUST be ≥ message length (enforced by OPad)",
            "  3. Key MUST NEVER be reused (your responsibility)",
            "  4. Key MUST be kept completely secret (your responsibility)",
        ]),
        ("HOW VERNAM XOR WORKS", [
            "  Encrypt:  C = P ⊕ K   (XOR each plaintext byte with key byte)",
            "  Decrypt:  P = C ⊕ K   (XOR is its own inverse)",
            "",
            "  Example:",
            "    Plaintext  :  0x48  0x65  0x6C  0x6C  (\"Hell\")",
            "    Key        :  0xA3  0x1F  0xC7  0x2B",
            "    Ciphertext :  0xEB  0x7A  0xAB  0x47  (unreadable)",
            "    Decrypt    :  0xEB ⊕ 0xA3 = 0x48  ('H')  ✔",
        ]),
        ("MODULES", [
            "  [1] Generate Key   — CSPRNG key of any byte length",
            "  [2] Encrypt        — XOR plaintext (text/hex/file) with key",
            "  [3] Decrypt        — XOR ciphertext back to plaintext",
            "  [4] Key Analysis   — Shannon entropy, chi-squared, histogram",
            "  [5] Key Split      — XOR secret sharing into N shares",
            "  [6] File Ops       — Encrypt / decrypt arbitrary files",
            "  [O] Output Dir     — Choose where files are saved",
            "  [S] Session Stats  — Runtime counters and diagnostics",
        ]),
        ("KEY QUALITY THRESHOLDS", [
            "  EXCELLENT  ≥ 7.9 bits/byte  Chi-sq PASS  Unique > 200",
            "  GOOD       ≥ 7.5 bits/byte  generally safe",
            "  FAIR       ≥ 6.5 bits/byte  marginal — regenerate",
            "  WEAK       < 6.5 bits/byte  DO NOT USE for OTP",
            "",
            "  Theoretical maximum entropy for random bytes: 8.0 bits/byte",
            "  A CSPRNG typically produces ≥ 7.99 bits/byte.",
        ]),
        ("XOR SECRET SHARING", [
            "  A key K is split into N random shares:",
            "    share_1 ⊕ share_2 ⊕ … ⊕ share_N = K",
            "  Each share alone is uniformly random — reveals nothing.",
            "  ALL N shares are required to reconstruct K.",
            "  Distribution: give each share to a different trusted party.",
        ]),
        ("INTEGRITY (HMAC-SHA256)", [
            "  OPad can attach an HMAC-SHA256 tag to ciphertext:",
            "    tag = HMAC-SHA256( key, ciphertext )",
            "  On decryption, the tag is re-computed and compared.",
            "  A mismatch means the ciphertext or key was tampered with.",
            "  This provides authentication and tamper detection.",
        ]),
        ("SUPPORTED FORMATS", [
            "  Input/Output  :  Hex  ·  Base64  ·  Raw binary (.bin)",
            "  Key files     :  .hex  ·  .b64  ·  .bin",
            "  Metadata      :  .json  (entropy, fingerprints, HMAC)",
            "  Encrypted     :  .opad  (raw binary ciphertext)",
            "  Reports       :  .json  (analysis results)",
        ]),
        ("OUTPUT DIRECTORY", [
            "  Press [O] from the main menu to change where files are saved.",
            "  Options: current dir, home folder, Desktop, custom path.",
            "  Default: opad_output/  (relative to working directory)",
        ]),
        ("SECURITY NOTES", [
            "  ✔  This tool uses secrets.token_bytes() — a CSPRNG.",
            "  ✔  Keys generated here are suitable for OTP use.",
            "  ✘  Never reuse an OTP key — ever.",
            "  ✘  Never transmit key and ciphertext through same channel.",
            "  ✘  Consider physical media for key distribution.",
            "  ✘  Shred key files after use (e.g. shred -zu key.bin).",
        ]),
    ]

    for title, lines in sections:
        w_inner = W - 4
        top = color("  ╔" + "═" * w_inner + "╗", C.CYAN + C.DIM)
        hdr = color(f"  ║  {title:<{w_inner-2}}║", C.CYAN + C.BOLD)
        mid = color("  ╠" + "═" * w_inner + "╣", C.CYAN + C.DIM)
        bot = color("  ╚" + "═" * w_inner + "╝", C.CYAN + C.DIM)

        print(top)
        print(hdr)
        print(mid)
        for line in lines:
            padded = f"  ║  {line:<{w_inner-2}}║"
            print(color(padded, C.WHITE))
        print(bot)
        print()

    _hit("Developer", DEV,  C.CYAN)
    _hit("Website",   SITE, C.TEAL)
    _hit("Version",   VERSION, C.YELLOW)
    print()
    pause()
