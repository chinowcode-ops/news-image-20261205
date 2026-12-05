#!/usr/bin/env python3
"""Render the 5 December 2026 front page as a 1024x1024 PNG.

Draws "THE WORLD TODAY" as a one-page newspaper: a navy masthead with
the date, five headline rows with icon chips, a two-item bottom strip,
and a source footer. Everything is drawn with Pillow primitives and the
DejaVu fonts shipped with the system, so the output is deterministic:
running this twice produces byte-identical files.

Stories and wording come from RESEARCH-5DEC.md in the parent folder.
Run:  python3 build_image.py [output-path]   (default: news.png)
"""

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1024, 1024

CREAM = (247, 243, 234)
NAVY = (18, 40, 75)
GOLD = (217, 164, 65)
BEIGE = (233, 227, 212)
INK = (30, 30, 30)
GREY = (105, 105, 105)
RULE = (205, 198, 182)
WHITE = (255, 255, 255)

FONT_DIRS = (
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/dejavu",
)


def find_font(name):
    for folder in FONT_DIRS:
        path = os.path.join(folder, name)
        if os.path.isfile(path):
            return path
    raise FileNotFoundError("font not found: %s" % name)


def font(name, size):
    return ImageFont.truetype(find_font(name), size)


SERIF_BOLD = "DejaVuSerif-Bold.ttf"
SANS = "DejaVuSans.ttf"
SANS_BOLD = "DejaVuSans-Bold.ttf"

MASTHEAD = "THE WORLD TODAY"
DATE_LINE = "S A T U R D A Y  —  5  D E C E M B E R  2 0 2 6"
FOOTER = "Compiled from wire reports  •  Saturday 5 December 2026"

# (headline, sub-headline, glyph name)
STORIES = [
    (
        "Blast kills 5 at Russian nuclear centre",
        "Gunpowder charge detonates at Sarov; officials say no radiation risk",
        "burst",
    ),
    (
        "Russian strikes kill 25, hit German embassy",
        "Embassy damaged in Kyiv; Berlin summons envoy, sends air defences",
        "star",
    ),
    (
        "US sheds jobs in November, jobless rate 4%",
        "Payrolls fall 6,000, missing forecasts; 178,000 leave workforce",
        "dollar",
    ),
    (
        "Mystery plane drops leaflets over Havana",
        "Cuba denounces 'flagrant' airspace breach; jet scrambles over city",
        "plane",
    ),
    (
        "Fort Hood execution set for Saturday",
        "Army's first execution in 65 years; Supreme Court weighs a pause",
        "scales",
    ),
]

# (headline, sub-headline) for the bottom strip, left then right.
STRIP = [
    (
        "Kim heads home as China visit ends",
        "First state visit since 1982 over; ties reach a new stage",
    ),
    (
        "Huang faces House intel panel Dec 10",
        "Classified hearing after Senate grilling over China spy affair",
    ),
]

ROW_TOP = 166
ROW_HEIGHT = 142
TEXT_LEFT = 164
TEXT_RIGHT = 1000
STRIP_TOP = 880
STRIP_HEIGHT = 84


def wrap_text(draw, text, face, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=face) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def fit_block(draw, text, font_name, start_size, max_width, max_lines,
              min_size=18):
    """Shrink the font until the wrapped text fits in max_lines.

    Returns (font, lines). The last line gets an ellipsis if a single
    word is still too wide even at the minimum size.
    """
    size = start_size
    while size >= min_size:
        face = font(font_name, size)
        lines = wrap_text(draw, text, face, max_width)
        if len(lines) <= max_lines:
            return face, lines
        size -= 2
    face = font(font_name, min_size)
    lines = wrap_text(draw, text, face, max_width)[:max_lines]
    if lines and draw.textlength(lines[-1], font=face) > max_width:
        trimmed = lines[-1]
        while trimmed and draw.textlength(trimmed + "…", font=face) > max_width:
            trimmed = trimmed[:-1]
        lines[-1] = trimmed + "…"
    return face, lines


def star_points(cx, cy, outer, inner, points, rotation=-90.0):
    """Vertices of a star polygon, alternating outer/inner radius."""
    vertices = []
    step = 180.0 / points
    for i in range(points * 2):
        radius = outer if i % 2 == 0 else inner
        angle = math.radians(rotation + i * step)
        vertices.append(
            (cx + radius * math.cos(angle), cy + radius * math.sin(angle))
        )
    return vertices


def draw_burst(draw, cx, cy, size):
    """Eight-point explosion flash."""
    draw.polygon(star_points(cx, cy, size, size * 0.42, 8), fill=WHITE)


def draw_star(draw, cx, cy, size):
    """Classic five-point star."""
    draw.polygon(star_points(cx, cy, size, size * 0.40, 5), fill=WHITE)


def draw_dollar(draw, cx, cy, size):
    """A bold dollar sign with a small falling arrow beneath it."""
    face = font(SERIF_BOLD, int(size * 1.5))
    draw.text((cx, cy - size * 0.55), "$", font=face, fill=WHITE,
              anchor="mm")
    shaft_top = cy + size * 0.42
    shaft_bottom = cy + size * 0.95
    draw.line([(cx, shaft_top), (cx, shaft_bottom)], fill=WHITE, width=5)
    draw.polygon(
        [
            (cx - 11, shaft_bottom - 12),
            (cx + 11, shaft_bottom - 12),
            (cx, shaft_bottom + 2),
        ],
        fill=WHITE,
    )


def draw_plane(draw, cx, cy, size):
    """Simple paper-plane silhouette, nose pointing up-right."""
    draw.polygon(
        [
            (cx - size * 0.95, cy + size * 0.25),
            (cx + size * 0.95, cy - size * 0.75),
            (cx + size * 0.15, cy + size * 0.35),
            (cx + size * 0.55, cy + size * 0.85),
            (cx + size * 0.05, cy + size * 0.55),
        ],
        fill=WHITE,
    )
    draw.line(
        [(cx - size * 0.55, cy + size * 0.15),
         (cx + size * 0.05, cy + size * 0.55)],
        fill=NAVY,
        width=3,
    )


def draw_scales(draw, cx, cy, size):
    """A balance scale: upright post, crossbeam, two hanging pans."""
    top = cy - size * 0.85
    bottom = cy + size * 0.85
    draw.line([(cx, top), (cx, bottom)], fill=WHITE, width=5)
    draw.line(
        [(cx - size * 0.85, top + 8), (cx + size * 0.85, top + 8)],
        fill=WHITE,
        width=5,
    )
    draw.ellipse(
        [cx - 6, top - 6, cx + 6, top + 6], fill=WHITE
    )
    for sign in (-1, 1):
        pan_x = cx + sign * size * 0.85
        pan_y = top + size * 0.55
        draw.line([(pan_x, top + 8), (pan_x, pan_y)], fill=WHITE, width=3)
        draw.line(
            [(pan_x - size * 0.30, pan_y), (pan_x + size * 0.30, pan_y)],
            fill=WHITE,
            width=4,
        )
        draw.polygon(
            [
                (pan_x - size * 0.30, pan_y),
                (pan_x + size * 0.30, pan_y),
                (pan_x, pan_y + size * 0.28),
            ],
            fill=WHITE,
        )
    draw.line(
        [(cx - size * 0.35, bottom), (cx + size * 0.35, bottom)],
        fill=WHITE,
        width=5,
    )


GLYPHS = {
    "burst": draw_burst,
    "star": draw_star,
    "dollar": draw_dollar,
    "plane": draw_plane,
    "scales": draw_scales,
}


def draw_masthead(draw):
    draw.rectangle([0, 0, WIDTH, 150], fill=NAVY)
    title = font(SERIF_BOLD, 62)
    draw.text((WIDTH // 2, 26), MASTHEAD, font=title, fill=WHITE,
              anchor="ma")
    date_face = font(SANS_BOLD, 27)
    draw.text((WIDTH // 2, 102), DATE_LINE, font=date_face, fill=GOLD,
              anchor="ma")
    draw.rectangle([0, 150, WIDTH, 156], fill=GOLD)


def draw_story_row(draw, index, headline, sub, glyph_name):
    top = ROW_TOP + index * ROW_HEIGHT
    chip = 118
    chip_x, chip_y = 24, top + (ROW_HEIGHT - chip) // 2
    draw.rounded_rectangle(
        [chip_x, chip_y, chip_x + chip, chip_y + chip],
        radius=18,
        fill=NAVY,
    )
    cx, cy = chip_x + chip // 2, chip_y + chip // 2
    GLYPHS[glyph_name](draw, cx, cy, 34)

    max_w = TEXT_RIGHT - TEXT_LEFT
    head_face, head_lines = fit_block(
        draw, headline, SERIF_BOLD, 37, max_w, 2, min_size=30
    )
    head_lh = int(head_face.size * 1.14)
    y = top + 8
    for line in head_lines:
        draw.text((TEXT_LEFT, y), line, font=head_face, fill=INK)
        y += head_lh
    y += 2

    sub_face, sub_lines = fit_block(
        draw, sub, SANS, 23, max_w, 2, min_size=19
    )
    sub_lh = int(sub_face.size * 1.18)
    for line in sub_lines:
        draw.text((TEXT_LEFT, y), line, font=sub_face, fill=GREY)
        y += sub_lh

    if index < len(STORIES) - 1:
        draw.line(
            [(24, top + ROW_HEIGHT - 1), (WIDTH - 24, top + ROW_HEIGHT - 1)],
            fill=RULE,
            width=1,
        )


def draw_strip(draw):
    draw.rectangle(
        [0, STRIP_TOP, WIDTH, STRIP_TOP + STRIP_HEIGHT], fill=BEIGE
    )
    draw.line(
        [(0, STRIP_TOP), (WIDTH, STRIP_TOP)], fill=GOLD, width=3
    )
    half = WIDTH // 2
    for i, (head, sub) in enumerate(STRIP):
        x0 = 28 if i == 0 else half + 28
        x1 = half - 24 if i == 0 else WIDTH - 28
        max_w = x1 - (x0 + 22)
        dot_cx, dot_cy = x0 + 7, STRIP_TOP + 22
        draw.ellipse(
            [dot_cx - 6, dot_cy - 6, dot_cx + 6, dot_cy + 6], fill=NAVY
        )
        # Prefer a single head line: shrink first, wrap only as a last
        # resort, so the sub-headline always has room underneath.
        head_face, head_lines = None, None
        for size in range(25, 18, -1):
            face = font(SANS_BOLD, size)
            lines = wrap_text(draw, head, face, max_w)
            if len(lines) == 1:
                head_face, head_lines = face, lines
                break
        if head_face is None:
            head_face, head_lines = fit_block(
                draw, head, SANS_BOLD, 19, max_w, 2, min_size=19
            )
        head_lh = int(head_face.size * 1.14)
        y = STRIP_TOP + 8
        for line in head_lines:
            draw.text((x0 + 22, y), line, font=head_face, fill=NAVY)
            y += head_lh
        y += 2
        sub_face, sub_lines = fit_block(
            draw, sub, SANS, 20, max_w, 2, min_size=17
        )
        sub_lh = int(sub_face.size * 1.15)
        for line in sub_lines:
            if y + sub_lh > STRIP_TOP + STRIP_HEIGHT - 4:
                break
            draw.text((x0 + 22, y), line, font=sub_face, fill=GREY)
            y += sub_lh


def draw_footer(draw):
    face = font(SANS, 18)
    draw.text((WIDTH // 2, 982), FOOTER, font=face, fill=GREY,
              anchor="ma")


def build(path):
    image = Image.new("RGB", (WIDTH, HEIGHT), CREAM)
    draw = ImageDraw.Draw(image)
    draw_masthead(draw)
    for index, (headline, sub, glyph_name) in enumerate(STORIES):
        draw_story_row(draw, index, headline, sub, glyph_name)
    draw_strip(draw)
    draw_footer(draw)
    image.save(path, format="PNG")
    return path


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "news.png"
    build(out)
    print("wrote %s" % out)
