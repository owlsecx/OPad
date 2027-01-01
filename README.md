<h1 align="center">🦉 OPad</h1>

<p align="center"><b>One-Time Pad &amp; Vernam Cipher</b><br/>
secure OTP key generation · Vernam XOR encrypt/decrypt · entropy analysis · key splitting · multi-format I/O</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000" alt="Platform Linux"/>
  <img src="https://img.shields.io/badge/Category-OCipher-0a0a0a?style=flat-square&labelColor=b30000" alt="Category OCipher"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000" alt="License GPL-3.0-only"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000" alt="Python 3.8+"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000" alt="OwlSec Toolkit"/>
  <img src="https://img.shields.io/badge/Version-2.0.0-0a0a0a?style=flat-square&labelColor=b30000" alt="Version 2.0.0"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/OPad/releases/tag/v2.0.0"><b>⬇️ Download v2.0.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

---

> ⚠️ **A one-time pad is only secure if the key is truly random, as long as the
> message, kept secret, and used once.** Reusing a pad or using a non-random key
> breaks the cipher completely. Treat generated keys as top secret.

> ⚠️ **AUTHORISED USE ONLY** — Use only on systems and data you own or have
> explicit written permission to assess. Unauthorised use is illegal.

## 📌 Overview

> 🔓 Fully open source (GNU GPL-3.0) · pure Python standard library · no runtime dependencies.

OPad is a **one-time pad** toolkit. It generates cryptographically secure OTP
keys (via `secrets`), encrypts and decrypts text and files with the **Vernam XOR
cipher**, and analyses key quality — Shannon **entropy**, chi-squared test and a
quality verdict. It also does **key splitting / reconstruction**, multi-format
I/O (hex / base64 / raw), a **hex dump** viewer, session statistics,
output-directory selection and clipboard support. Runs as an interactive menu or
a non-interactive CLI.

## 💭 Why I built this

The one-time pad is the only provably unbreakable cipher — and the easiest to get
wrong. I wanted a tool that makes the right thing easy: generate a genuinely
random key with `secrets`, prove its quality with entropy and chi-squared, XOR
exactly once, and keep text and file workflows and key-splitting all in one
place — with loud reminders about the rules that make a pad secure.

## ✨ Features

- **Key generation** — cryptographically secure (`secrets`), any length
- **Vernam XOR** encrypt / decrypt for **text and files**
- **Key analysis** — Shannon entropy, chi-squared, quality verdict
- **Key splitting / reconstruction**
- **Multi-format I/O** — hex / base64 / raw; **hex dump** viewer
- Output-directory selection, clipboard support, session stats
- Interactive menu TUI and a non-interactive CLI (`--genkey`, `--analyze`)
- **Scriptable Vernam crypt** — `--encrypt FILE --key FILE` / `--decrypt FILE --key FILE`
  (with `--out` and `--format hex|b64|raw`) to XOR files against a one-time pad

## ⚙️ Requirements

- **OS:** Linux (Debian / Owl OS / Ubuntu / Kali / Arch)
- **Python:** 3.8+
- **Dependencies:** Python standard library only (no external pip packages required)

## 📥 Install

```bash
git clone https://github.com/owlsecx/OPad.git
cd OPad
pip install .          # installs the `OPad` command
# or: python3 -m opad
```

## 🚀 Usage

```bash
OPad                                   # interactive menu
OPad --genkey 256 --format hex          # generate 256 random bytes (hex)
OPad --genkey 64 --format b64           # base64 output
OPad --analyze key.bin                  # entropy / quality as JSON
```

## 🗂️ Project layout

A Python package (`opad/`): `colour_design_system`, `identity_constants`,
`input_helpers`, `output_dir`, `banner`, `entropy_stats`, `otp_core`,
`encode_decode`, `hexdump`, `clipboard`, `save_format`, the action modules
(`action_generate`, `action_encrypt`, `action_decrypt`, `action_key_analysis`,
`action_key_split`, `action_file_crypt`), `session_stats`, `help_screen`,
`main_menu`, `cli_mode` and `entry_point`.

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/OPad/issues).

See [TRUST.md](https://github.com/owlsecx/owl-os/blob/main/TRUST.md) for release verification and licensing information.

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC — [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).
