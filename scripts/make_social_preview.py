#!/usr/bin/env python3
"""Render the 1280x640 social preview PNG.

The editable design is `site/assets/img/social-preview.svg`. This script draws a
matching raster for Open Graph and Twitter cards, which do not reliably accept
SVG. It is a development-only tool: the committed PNG is what the site uses, and
the normal build has no third-party dependencies.

Requires Pillow:
    python3 -m pip install --user Pillow
    python3 scripts/make_social_preview.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "assets" / "img" / "social-preview.png"

W, H = 1280, 640
SANS = "/System/Library/Fonts/SFNS.ttf"
MONO = "/System/Library/Fonts/SFNSMono.ttf"

BG = (247, 247, 244)
CARD = (255, 255, 255)
TEXT = (23, 23, 21)
MUTED = (108, 108, 100)
FAINT = (151, 151, 142)
LINE = (231, 231, 224)
ACCENT = (29, 78, 216)
OK = (15, 122, 74)
WARN = (146, 90, 0)
WARN_BG = (253, 245, 230)
BLUE_BG = (238, 242, 255)
SUBTLE = (247, 247, 244)


def font(size: int, weight: str = "Regular") -> ImageFont.FreeTypeFont:
    face = ImageFont.truetype(SANS, size)
    try:
        face.set_variation_by_name(weight)
    except (ValueError, OSError):
        pass
    return face


def mono(size: int, weight: str = "Regular") -> ImageFont.FreeTypeFont:
    face = ImageFont.truetype(MONO, size)
    try:
        face.set_variation_by_name(weight)
    except (ValueError, OSError):
        pass
    return face


def spaced_text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    face: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
    spacing: float,
) -> None:
    x, y = xy
    for char in text:
        draw.text((x, y), char, font=face, fill=fill, anchor="ls")
        x += face.getlength(char) + spacing


def check(draw: ImageDraw.ImageDraw, x: int, y: int, color: tuple[int, int, int]) -> None:
    draw.line([(x, y), (x + 4, y + 4), (x + 12, y - 5)], fill=color, width=2, joint="curve")


def main() -> int:
    image = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(image)

    # Mark: a marked-up document, verified. Matches site/assets/img/logo.svg.
    page = [(81.9, 67.6), (98.7, 67.6), (107.1, 76.0), (107.1, 108.4), (81.9, 108.4)]
    fold = [(98.7, 67.6), (98.7, 76.0), (107.1, 76.0)]
    tick = [(88.5, 88.8), (94.5, 94.8), (104.1, 83.4)]
    draw.polygon(page, fill=ACCENT)
    draw.line(fold, fill=(142, 167, 236), width=2, joint="curve")
    draw.line(tick, fill=(255, 255, 255), width=4, joint="curve")

    wordmark = font(24, "Semibold")
    draw.text((134, 96), "AGENTS.md", font=wordmark, fill=TEXT, anchor="ls")
    x = 134 + wordmark.getlength("AGENTS.md ")
    draw.text((x, 96), "Standard", font=wordmark, fill=FAINT, anchor="ls")

    spaced_text(draw, (72, 190), "OPEN STANDARD · v1.0.0", mono(13, "Semibold"), ACCENT, 2.0)

    draw.text((72, 300), "Make the agent", font=font(68, "Bold"), fill=TEXT, anchor="ls")
    draw.text((72, 376), "prove it.", font=font(84, "Bold"), fill=ACCENT, anchor="ls")
    draw.text(
        (72, 436),
        "Plan in the open. Run the change. Report the gaps.",
        font=font(23, "Regular"),
        fill=MUTED,
        anchor="ls",
    )

    draw.text(
        (72, 586),
        "joey727.github.io/agents-md-standard",
        font=mono(13),
        fill=FAINT,
        anchor="ls",
    )
    draw.text((1000, 586), "MIT + CC BY 4.0", font=mono(12), fill=FAINT, anchor="ls")

    # Report card.
    left, top, right, bottom = 812, 96, 1208, 544
    draw.rounded_rectangle((left, top, right, bottom), radius=16, fill=CARD, outline=LINE, width=1)
    draw.rounded_rectangle((left, top, right, top + 40), radius=16, fill=SUBTLE)
    draw.rectangle((left, top + 24, right, top + 40), fill=SUBTLE)
    draw.line((left, top + 40, right, top + 40), fill=LINE, width=1)
    draw.ellipse((832, 113, 839, 120), fill=OK)
    draw.text((848, 122), "task report", font=mono(11), fill=MUTED, anchor="ls")
    draw.text((right - 28, 122), "Tier 2", font=mono(10), fill=FAINT, anchor="rs")

    draw.text((840, 176), "RATE LIMITING", font=mono(10, "Semibold"), fill=FAINT, anchor="ls")
    draw.text((840, 208), "Add per-user rate limits", font=font(19, "Semibold"), fill=TEXT, anchor="ls")

    rows = [
        "Lint, types, tests, build",
        "Happy path, two edges, one failure",
        "Preview driven end to end",
        "Four negative auth tests",
    ]
    y = 252
    for label in rows:
        check(draw, 840, y, OK)
        draw.text((862, y + 5), label, font=font(13), fill=(62, 62, 57), anchor="ls")
        y += 30

    # Not run.
    draw.rounded_rectangle((838, 376, 1182, 420), radius=7, fill=WARN_BG, outline=(233, 214, 178), width=1)
    draw.text((850, 391), "NOT RUN", font=mono(9, "Semibold"), fill=WARN, anchor="ls")
    draw.text((850, 407), "10x load test — no generator", font=font(12), fill=WARN, anchor="ls")

    # Decision.
    draw.rounded_rectangle((838, 432, 1182, 476), radius=7, fill=BLUE_BG, outline=(206, 216, 247), width=1)
    draw.text((850, 447), "DECISION", font=mono(9, "Semibold"), fill=ACCENT, anchor="ls")
    draw.text((850, 463), "Default limit 60 → 120 req/min?", font=font(12), fill=(23, 62, 176), anchor="ls")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    image.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size} bytes, {W}x{H})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
