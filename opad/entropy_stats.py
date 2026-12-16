from __future__ import annotations

import math

from .colour_design_system import C, color

# ═══════════════════════════════════════════════════════════════
# ENTROPY & STATISTICS
# ═══════════════════════════════════════════════════════════════


def _shannon_entropy(data: bytes) -> float:
    if not data:
        return 0.0
    freq = [0] * 256
    for b in data:
        freq[b] += 1
    n = len(data)
    return -sum(
        (f / n) * math.log2(f / n)
        for f in freq if f > 0
    )

def _entropy_bar(entropy: float, width: int = 28) -> str:
    pct   = entropy / 8.0
    filled = int(pct * width)
    col   = (C.GREEN  if pct > 0.95 else
             C.YELLOW if pct > 0.75 else
             C.ORANGE if pct > 0.55 else C.RED)
    bar   = color("█" * filled, col) + color("░" * (width - filled), C.DIM)
    label = color(f"{entropy:.4f}", col)
    return f"[{bar}] {label} bits/byte"

def _key_quality(data: bytes) -> tuple[str, str]:
    """Returns (label_colored, raw_label)."""
    e = _shannon_entropy(data)
    if e >= 7.9:
        return color("EXCELLENT", C.GREEN  + C.BOLD), "EXCELLENT"
    elif e >= 7.5:
        return color("GOOD",      C.GREEN),            "GOOD"
    elif e >= 6.5:
        return color("FAIR",      C.YELLOW),           "FAIR"
    else:
        return color("WEAK",      C.RED + C.BOLD),     "WEAK"

def _chi_squared(data: bytes) -> tuple[float, bool]:
    """Chi-squared uniformity test. Returns (statistic, passed)."""
    if len(data) < 10:
        return 0.0, False
    freq = [0] * 256
    for b in data:
        freq[b] += 1
    expected = len(data) / 256.0
    chi_sq   = sum(
        (f - expected) ** 2 / expected
        for f in freq
        if expected > 0
    )
    return chi_sq, chi_sq < 293.2   # 95% confidence, 255 df
