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

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "assets" / "img" / "social-preview.png"

W, H = 1280, 640
SANS = "/System/Library/Fonts/SFNS.ttf"
MONO = "/System/Library/Fonts/SFNSMono.ttf"

BG_TOP = (7, 11, 22)
BG_BOTTOM = (11, 18, 36)
GRID = (26, 36, 56)
TEXT = (232, 238, 251)
MUTED = (154, 168, 194)
ACCENT = (165, 180, 252)
CYAN = (34, 211, 238)
PURPLE = (192, 132, 252)
CHIP_BG = (13, 20, 36)
CHIP_BORDER = (42, 58, 90)
CARD_BG = (10, 16, 32)
CARD_BORDER = (34, 48, 73)
GREEN = (52, 211, 153)
BODY = (195, 206, 226)
DIM = (100, 116, 139)
AMBER = (251, 191, 36)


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


def mix(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(size: tuple[int, int], stops: list[tuple[float, tuple[int, int, int]]]) -> Image.Image:
    """Horizontal linear gradient with stops in [0, 1]."""
    width, height = size
    image = Image.new("RGB", size)
    pixels = image.load()
    for x in range(width):
        t = x / max(1, width - 1)
        left = stops[0]
        right = stops[-1]
        for i in range(len(stops) - 1):
            if stops[i][0] <= t <= stops[i + 1][0]:
                left, right = stops[i], stops[i + 1]
                break
        span = max(1e-6, right[0] - left[0])
        color = mix(left[1], right[1], (t - left[0]) / span)
        for y in range(height):
            pixels[x, y] = color
    return image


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


def glow(base: Image.Image, center: tuple[int, int], radii: tuple[int, int], color: tuple[int, int, int], alpha: int, blur: int) -> None:
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    x, y = center
    rx, ry = radii
    draw.ellipse((x - rx, y - ry, x + rx, y + ry), fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(layer)


def main() -> int:
    base = Image.new("RGB", (W, H))
    pixels = base.load()
    for y in range(H):
        for x in range(W):
            pixels[x, y] = mix(BG_TOP, BG_BOTTOM, (x + y) / (W + H))

    image = base.convert("RGBA")
    glow(image, (250, 180), (620, 420), (79, 70, 229), 95, 110)
    glow(image, (1040, 520), (520, 380), (34, 211, 238), 55, 100)

    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grid_draw = ImageDraw.Draw(grid)
    for x in range(0, W, 64):
        grid_draw.line((x, 0, x, H), fill=GRID + (140,), width=1)
    for y in range(0, H, 64):
        grid_draw.line((0, y, W, y), fill=GRID + (140,), width=1)
    image.alpha_composite(grid)

    draw = ImageDraw.Draw(image)

    # Mark: rounded gradient square with a check.
    mark = gradient((64, 64), [(0.0, (99, 102, 241)), (1.0, (34, 211, 238))])
    mask = Image.new("L", (64, 64), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 63, 63), radius=18, fill=255)
    image.paste(mark, (80, 76), mask)
    draw.line([(98, 109), (108, 119), (130, 96)], fill=(255, 255, 255), width=5, joint="curve")
    for point in ((98, 109), (130, 96)):
        draw.ellipse((point[0] - 2.5, point[1] - 2.5, point[0] + 2.5, point[1] + 2.5), fill=(255, 255, 255))

    wordmark = font(26, "Semibold")
    draw.text((162, 120), "AGENTS.md ", font=wordmark, fill=TEXT, anchor="ls")
    x = 162 + wordmark.getlength("AGENTS.md ")
    draw.text((x, 120), "Standard", font=wordmark, fill=ACCENT, anchor="ls")

    spaced_text(draw, (80, 232), "OPEN STANDARD · v1.0.0", mono(15, "Semibold"), CYAN, 2.4)

    draw.text((80, 320), "Make the agent", font=font(64, "Bold"), fill=TEXT, anchor="ls")
    headline = "prove it."
    headline_font = font(78, "Bold")
    text_mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(text_mask).text((80, 396), headline, font=headline_font, fill=255, anchor="ls")
    headline_gradient = gradient(
        (W, H),
        [(0.0, ACCENT), (0.55, CYAN), (1.0, PURPLE)],
    )
    image.paste(headline_gradient, (0, 0), text_mask)

    draw.text(
        (80, 458),
        "Plan in the open. Run the change. Report the gaps.",
        font=font(24, "Regular"),
        fill=MUTED,
        anchor="ls",
    )

    # Chips.
    chip_font = font(14, "Semibold")
    chips = [
        ("Tiered workflow", 80, 164),
        ("Verification gate", 256, 176),
        ("Live preview", 444, 150),
        ("Required report", 606, 168),
    ]
    for label, x, width in chips:
        draw.rounded_rectangle((x, 496, x + width, 534), radius=19, fill=CHIP_BG, outline=CHIP_BORDER, width=1)
        draw.text((x + width / 2, 520), label, font=chip_font, fill=(199, 211, 234), anchor="ms")

    spaced_text(
        draw,
        (80, 588),
        "joey727.github.io/agents-md-standard",
        mono(14, "Regular"),
        DIM,
        0.4,
    )

    # Proof card.
    draw.rounded_rectangle((890, 150, 1200, 490), radius=20, fill=CARD_BG, outline=CARD_BORDER, width=1)
    draw.rounded_rectangle((890, 150, 1200, 158), radius=4, fill=GREEN)

    draw.text((918, 188), "TASK REPORT", font=mono(11, "Semibold"), fill=(124, 138, 168), anchor="ls")
    draw.text((918, 214), "Add per-user rate limiting", font=font(16, "Semibold"), fill=(238, 243, 255), anchor="ls")
    draw.text((918, 236), "tier 2 · 3 files · +186 −12", font=mono(10), fill=(147, 161, 187), anchor="ls")

    checks = [
        (264, "lint, types, tests, build"),
        (290, "happy + 2 edges + failure"),
        (316, "preview driven end-to-end"),
        (342, "negative auth tests"),
    ]
    for y, label in checks:
        draw.line([(920, y + 1), (924, y + 5), (931, y - 3)], fill=GREEN, width=2, joint="curve")
        for point in ((920, y + 1), (931, y - 3)):
            draw.ellipse((point[0] - 1, point[1] - 1, point[0] + 1, point[1] + 1), fill=GREEN)
        draw.text((940, y + 5), label, font=font(12), fill=BODY, anchor="ls")

    draw.rounded_rectangle((918, 366, 1172, 412), radius=9, fill=(5, 8, 15), outline=(28, 41, 66), width=1)
    draw.text((932, 386), "$ make check", font=mono(10), fill=DIM, anchor="ls")
    draw.text((932, 402), "all checks passed · 0 not run", font=mono(10), fill=(74, 222, 128), anchor="ls")

    decision = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    decision_draw = ImageDraw.Draw(decision)
    decision_draw.rounded_rectangle((918, 428, 1172, 462), radius=8, fill=AMBER + (20,), outline=AMBER + (255,), width=1)
    image.alpha_composite(decision)
    draw.text((932, 449), "NEEDS YOUR DECISION", font=mono(10, "Semibold"), fill=AMBER, anchor="ls")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    image.convert("RGB").save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size} bytes, {W}x{H})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
