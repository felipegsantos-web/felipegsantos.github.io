#!/usr/bin/env python3
"""Contrast of every color pair of the design, in light and dark (WCAG 2.2 AA). Colors come from assets/css/tokens.css.

Text needs 4.5:1. Icons, focus rings, drawings and the lines under links need 3:1. --rule (thin lines between rows) is decoration and is not checked.
Also checks that the dark values for visitors without JavaScript (the prefers-color-scheme block) are the same as the others, and that no
other stylesheet has a color of its own.
Usage: python3 scripts/check_contrast.py [--markdown]
"""
import re
import sys
from pathlib import Path

CSS = Path(__file__).resolve().parent.parent / "assets" / "css"
TEXT, SHAPE = 4.5, 3.0
PAIRS = [
    ("text", "--ink", "--bg", TEXT),
    ("funders, notes, venues, labels", "--muted", "--bg", TEXT),
    ("Summary, Full text, links under the pointer", "--open", "--bg", TEXT),
    ("button", "--button-text", "--button", TEXT),
    ("button under the pointer", "--bg", "--ink", TEXT),
    ("focus ring, orange lines and highlighted people", "--accent", "--bg", SHAPE),
    ("thin line under titles", "--quiet", "--bg", SHAPE),
]


def block(css, selector):
    m = re.search(re.escape(selector) + r"\s*\{([^}]*)\}", css)
    if not m:
        sys.exit(f"tokens.css has no block {selector}")
    return dict(re.findall(r"(--[\w-]+)\s*:\s*(#[0-9A-Fa-f]{6})\b", m.group(1)))


def luminance(color):
    rgb = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def main():
    tokens = (CSS / "tokens.css").read_text(encoding="utf-8")
    light = block(tokens, ":root")
    dark = block(tokens, ":root[data-theme='dark']")
    errors, rows = [], []
    if block(tokens, ":root:not([data-theme])") != dark:
        errors.append("the two dark blocks of tokens.css differ")
    for sheet in sorted(CSS.glob("*.css")):
        if sheet.name != "tokens.css":
            own = re.findall(r"#[0-9A-Fa-f]{3,8}\b|\b(?:rgb|hsl|oklch)a?\(", sheet.read_text(encoding="utf-8"))
            if own:
                errors.append(f"{sheet.name} has colors of its own: {sorted(set(own))}")
    for theme, colors in (("light", light), ("dark", {**light, **dark})):
        for use, fg, bg, need in PAIRS:
            r = ratio(colors[fg], colors[bg])
            rows.append(f"| {theme} | {use} | {colors[fg]} ({fg}) | {colors[bg]} ({bg}) | {r:.2f} | {need:g} |")
            if r < need:
                errors.append(f"{theme}: {use}: {fg} on {bg} is {r:.2f}, needs {need:g}")
    if "--markdown" in sys.argv:
        print("| Theme | Use | Color | Background | Ratio | Needs |\n|---|---|---|---|---|---|")
        print("\n".join(rows))
    for e in errors:
        print("ERROR", e)
    print(f"{len(rows)} pairs checked, {len(errors)} problems")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
