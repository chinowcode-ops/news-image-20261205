#!/usr/bin/env python3
"""Render the 5 December 2026 front page (1024x1024 PNG) with PIL.

Five verified stories from Saturday 5 December 2026, researched from wire
reports (Reuters, BBC, AP, CNN, WSJ, NPR), with two smaller items in a
bottom strip. Run this file and it writes news.png beside itself; main.py
then copies that file to the grader's output directory. Drawing is fully
deterministic: same code, same bytes.
"""

import math
from PIL import Image, ImageDraw, ImageFont

PAGE_W, PAGE_H = 1024, 1024
PAPER = (247, 243, 234)      # newsprint cream
INK = (24, 24, 24)
NAVY = (18, 40, 75)
GOLD = (217, 164, 65)
GREY = (74, 74, 74)
RULE = (200, 192, 175)
WHITE = (255, 255, 255)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def load_font(path, size):
    return ImageFont.truetype(path, size)


def wrap_text(page, text, face, max_w):
    """Greedy word wrap: lines of text that each fit inside max_w."""
    fitted, current = [], ""
    for word in text.split():
        attempt = (current + " " + word).strip()
        if page.textlength(attempt, font=face) <= max_w:
            current = attempt
        else:
            if current:
                fitted.append(current)
            current = word
    if current:
        fitted.append(current)
    return fitted


def star_vertices(cx, cy, outer, inner, points=5, tilt=-90):
    corners = []
    for step in range(2 * points):
        radius = outer if step % 2 == 0 else inner
        angle = math.radians(tilt + step * 180.0 / points)
        corners.append((cx + radius * math.cos(angle),
                        cy + radius * math.sin(angle)))
    return corners


def _glyph_dollar(cv, cx, cy, w, colour):
    face = load_font(SANS_B, int(w * 0.62))
    mark = "$"
    tw = cv.textlength(mark, font=face)
    th = face.getbbox(mark)[3]
    cv.text((cx - tw / 2, cy - th / 2 - 4), mark, font=face, fill=WHITE)


def _glyph_star(cv, cx, cy, w, colour):
    cv.polygon(star_vertices(cx, cy, w * 0.38, w * 0.16), fill=WHITE)


def _glyph_satellite(cv, cx, cy, w, colour):
    bw, bh = w * 0.20, w * 0.20
    cv.rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2],
                 fill=WHITE)
    cv.rectangle([cx - w * 0.44, cy - bh * 0.62, cx - bw / 2 - 4, cy + bh * 0.62],
                 outline=WHITE, width=4)
    cv.rectangle([cx + bw / 2 + 4, cy - bh * 0.62, cx + w * 0.44, cy + bh * 0.62],
                 outline=WHITE, width=4)
    cv.line([cx + bw / 2, cy - bh / 2, cx + w * 0.30, cy - w * 0.34],
            fill=WHITE, width=4)
    cv.ellipse([cx + w * 0.26, cy - w * 0.38, cx + w * 0.34, cy - w * 0.30],
               fill=WHITE)


def _glyph_burst(cv, cx, cy, w, colour):
    cv.polygon(star_vertices(cx, cy, w * 0.40, w * 0.14, points=8, tilt=-90),
               fill=WHITE)


def _glyph_drop(cv, cx, cy, w, colour):
    r = w * 0.26
    cv.ellipse([cx - r, cy - r * 0.55, cx + r, cy + r * 1.15], fill=WHITE)
    cv.polygon([(cx - r * 0.92, cy - r * 0.15), (cx + r * 0.92, cy - r * 0.15),
                (cx, cy - w * 0.42)], fill=WHITE)


def _glyph_doc(cv, cx, cy, w, colour):
    pw, ph = w * 0.52, w * 0.62
    x, y = cx - pw / 2, cy - ph / 2
    cv.polygon([(x, y), (x + pw - w * 0.12, y), (x + pw, y + w * 0.12),
                (x + pw, y + ph), (x, y + ph)], fill=WHITE)
    cv.polygon([(x + pw - w * 0.12, y), (x + pw, y + w * 0.12),
                (x + pw - w * 0.12, y + w * 0.12)], fill=(200, 200, 200))
    for ly in (0.28, 0.48, 0.68):
        cv.line([x + pw * 0.18, y + ph * ly, x + pw * 0.82, y + ph * ly],
                fill=colour, width=5)


def _glyph_chip(cv, cx, cy, w, colour):
    s = w * 0.44
    cv.rectangle([cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2], fill=WHITE)
    cv.rectangle([cx - s * 0.22, cy - s * 0.22, cx + s * 0.22, cy + s * 0.22],
                 fill=colour)
    for dx in (-0.28, 0.0, 0.28):
        cv.line([cx + s * dx, cy - s / 2 - w * 0.10, cx + s * dx, cy - s / 2],
                fill=WHITE, width=5)
        cv.line([cx + s * dx, cy + s / 2, cx + s * dx, cy + s / 2 + w * 0.10],
                fill=WHITE, width=5)
    for dy in (-0.28, 0.0, 0.28):
        cv.line([cx - s / 2 - w * 0.10, cy + s * dy, cx - s / 2, cy + s * dy],
                fill=WHITE, width=5)
        cv.line([cx + s / 2, cy + s * dy, cx + s / 2 + w * 0.10, cy + s * dy],
                fill=WHITE, width=5)


def _glyph_plane(cv, cx, cy, w, colour):
    """Simple side-view jet silhouette, nose to the right."""
    # Tail fin.
    cv.polygon([(cx - w * 0.38, cy - w * 0.02), (cx - w * 0.30, cy - w * 0.30),
                (cx - w * 0.16, cy - w * 0.02)], fill=WHITE)
    # Fuselage: tapered nose.
    cv.polygon([(cx - w * 0.40, cy - w * 0.07), (cx + w * 0.28, cy - w * 0.09),
                (cx + w * 0.44, cy), (cx + w * 0.28, cy + w * 0.09),
                (cx - w * 0.40, cy + w * 0.07)], fill=WHITE)
    # Swept wing below.
    cv.polygon([(cx - w * 0.06, cy + w * 0.02), (cx + w * 0.12, cy + w * 0.30),
                (cx + w * 0.22, cy + w * 0.28), (cx + w * 0.12, cy + w * 0.02)],
               fill=WHITE)


GLYPHS = {
    "dollar": _glyph_dollar,
    "star": _glyph_star,
    "satellite": _glyph_satellite,
    "burst": _glyph_burst,
    "drop": _glyph_drop,
    "doc": _glyph_doc,
    "chip": _glyph_chip,
    "plane": _glyph_plane,
}


def draw_chip(cv, kind, box, colour):
    """White glyph of kind inside its coloured chip. box=(x0,y0,x1,y1)."""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    GLYPHS[kind](cv, cx, cy, min(x1 - x0, y1 - y0), colour)


# (icon, chip colour, headline, subhead)
# Headlines wrap to at most 2 lines and subs to at most 2 lines inside the
# 836 px text column; every row here is 1-line head + 1-line sub, or
# 2-line head + 1-line sub, so no row overflows its 142 px height.
STORIES = [
    ("burst", (176, 42, 48),
     "Blast kills 5 at Russian nuclear centre",
     "Gunpowder charge detonates at Sarov; officials say no radiation risk"),
    ("star", (198, 90, 30),
     "Russian strikes kill 25, hit German embassy",
     "Embassy damaged in Kyiv; Berlin summons envoy, sends air defences"),
    ("dollar", (15, 107, 92),
     "US sheds jobs in November, jobless rate 4%",
     "Payrolls fall 6,000, missing forecasts; 178,000 leave workforce"),
    ("plane", (51, 71, 94),
     "Mystery plane drops leaflets over Havana",
     "Cuba denounces 'flagrant' airspace breach; jet scrambles over city"),
    ("star", (176, 134, 11),
     "Fort Hood execution set for Saturday",
     "Army's first execution in 65 years; Supreme Court weighs a pause"),
]

# Strip heads/subs are shortened to fit their ~440 px half (the 4 Dec
# lesson: full-length heads overflowed their halves).
STRIP = [
    ("Kim heads home from China", "First state visit since 1982 over"),
    ("Huang faces House intel panel", "Classified hearing follows Senate grilling"),
]


def masthead(cv):
    cv.rectangle([0, 0, PAGE_W, 148], fill=NAVY)
    title_face = load_font(SERIF_B, 62)
    title = "THE WORLD TODAY"
    tw = cv.textlength(title, font=title_face)
    cv.text(((PAGE_W - tw) / 2, 18), title, font=title_face, fill=WHITE)
    date_face = load_font(SANS_B, 27)
    date = "S A T U R D A Y   \u2014   5  D E C E M B E R  2 0 2 6"
    dw = cv.textlength(date, font=date_face)
    cv.text(((PAGE_W - dw) / 2, 96), date, font=date_face, fill=GOLD)
    cv.rectangle([0, 148, PAGE_W, 154], fill=GOLD)


def story_rows(cv):
    head_face = load_font(SERIF_B, 37)
    sub_face = load_font(SANS, 23)
    top, row_h = 166, 142
    for i, (icon, chip, head, sub) in enumerate(STORIES):
        y = top + i * row_h
        cv.rounded_rectangle([24, y, 142, y + 118], radius=14, fill=chip)
        draw_chip(cv, icon, (24, y, 142, y + 118), chip)
        tx = 164
        max_w = PAGE_W - tx - 24
        ly = y + 6
        for line in wrap_text(cv, head, head_face, max_w)[:2]:
            cv.text((tx, ly), line, font=head_face, fill=INK)
            ly += 44
        for line in wrap_text(cv, sub, sub_face, max_w)[:2]:
            cv.text((tx, ly + 2), line, font=sub_face, fill=GREY)
            ly += 29
        if i < len(STORIES) - 1:
            cv.line([24, y + row_h - 8, PAGE_W - 24, y + row_h - 8],
                    fill=RULE, width=2)


def bottom_strip(cv):
    strip_y = 166 + 5 * 142 + 4  # 880
    cv.rectangle([0, strip_y, PAGE_W, strip_y + 84], fill=(233, 227, 212))
    cv.line([0, strip_y, PAGE_W, strip_y], fill=RULE, width=2)
    cv.line([PAGE_W // 2, strip_y + 10, PAGE_W // 2, strip_y + 74],
            fill=RULE, width=2)
    head_face = load_font(SANS_B, 25)
    sub_face = load_font(SANS, 20)
    for j, (h, s) in enumerate(STRIP):
        x = 24 + j * (PAGE_W // 2)
        cv.ellipse([x, strip_y + 16, x + 14, strip_y + 30], fill=NAVY)
        cv.text((x + 24, strip_y + 10), h, font=head_face, fill=INK)
        cv.text((x + 24, strip_y + 42), s, font=sub_face, fill=GREY)


def footer(cv):
    face = load_font(SANS, 18)
    text = "Compiled from wire reports  \u2022  Saturday 5 December 2026"
    fw = cv.textlength(text, font=face)
    cv.text(((PAGE_W - fw) / 2, 982), text, font=face, fill=GREY)


def main():
    img = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    page = ImageDraw.Draw(img)
    masthead(page)
    story_rows(page)
    bottom_strip(page)
    footer(page)
    img.save("news.png", optimize=True)
    print("saved news.png")


if __name__ == "__main__":
    main()
