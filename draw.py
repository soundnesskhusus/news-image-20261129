#!/usr/bin/env python3
"""Front page for THE WORLD TODAY - Sunday 29 November 2026.

Renders a six-story newspaper front page at 1024x1024 and saves it as
entry.png next to this file. Everything is drawn with Pillow; no network
access, no external assets, only the DejaVu fonts shipped with the OS.
"""

from PIL import Image, ImageDraw, ImageFont

PAGE_W = 1024
PAGE_H = 1024
MARGIN = 36
GUTTER = 16

# Ink and paper for the Sunday edition.
PAPER = (247, 243, 234)
INK = (18, 18, 18)
NAVY = (16, 32, 64)
CRIMSON = (178, 34, 34)
MUTED = (96, 96, 96)
CARD = (255, 255, 255)
RULE = (210, 203, 188)
GOLD = (198, 142, 34)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"


def load(size, bold=False, serif=False):
    """Pick a DejaVu face at the requested point size."""
    name = "DejaVuSerif-Bold.ttf" if serif and bold else \
        "DejaVuSerif.ttf" if serif else \
        "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(FONT_DIR + name, size)


def wrap(draw, text, font, width):
    """Greedy word wrap returning a list of lines that fit `width`."""
    lines, current = [], ""
    for word in text.split():
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=font) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_wrapped(draw, x, y, text, font, fill, width, leading):
    """Draw wrapped text starting at (x, y); return the y after the block."""
    for line in wrap(draw, text, font, width):
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def kicker(draw, x, y, label, accent=CRIMSON):
    """Small caps label with a short accent bar on its left."""
    font = load(15, bold=True)
    draw.rectangle([x, y + 2, x + 5, y + 17], fill=accent)
    draw.text((x + 12, y), label.upper(), font=font, fill=accent)
    return y + 24


def masthead(draw):
    """Navy nameplate band with the paper name, dateline and gold rule."""
    draw.rectangle([0, 0, PAGE_W, 148], fill=NAVY)
    title = load(64, bold=True, serif=True)
    draw.text((MARGIN, 26), "THE WORLD TODAY", font=title, fill=(250, 248, 240))
    draw.rectangle([MARGIN, 108, PAGE_W - MARGIN, 111], fill=GOLD)
    left = load(17, bold=True)
    right = load(17)
    draw.text((MARGIN, 120), "SUNDAY 29 NOVEMBER 2026", font=left,
              fill=(214, 196, 130))
    tail = "SUNDAY EDITION  •  SIX STORIES  •  FREE"
    tw = draw.textlength(tail, font=right)
    draw.text((PAGE_W - MARGIN - tw, 120), tail, font=right,
              fill=(190, 200, 220))
    return 148


def lead_card(draw, box):
    """Full-width lead story: Spain's snap general election."""
    x, y, w, h = box
    draw.rounded_rectangle([x, y, x + w, y + h], radius=10,
                           fill=CARD, outline=RULE, width=1)
    pad = 24
    inner = x + pad
    top = kicker(draw, inner, y + 18, "Spain decides  •  Snap election")
    head_font = load(44, bold=True, serif=True)
    top = draw_wrapped(draw, inner, top,
                       "Spain votes in snap general election",
                       head_font, INK, w - 2 * pad, 54)
    top += 6
    dek_font = load(19)
    top = draw_wrapped(
        draw, inner, top,
        "Voters head to the polls in a snap contest that will decide the "
        "country's next government and its direction in Europe.",
        dek_font, (64, 64, 64), w - 2 * pad, 26)
    top += 14
    draw.line([inner, top, x + w - pad, top], fill=RULE, width=1)
    top += 12
    draw_wrapped(
        draw, inner, top,
        "INSIDE — Swiss arms vote  •  Bondi honour  •  Mike Love, 85  •  "
        "Houthi missiles  •  Hong Kong checks",
        load(15, bold=True), NAVY, w - 2 * pad, 20)
    draw.text((inner, y + h - 34), "REUTERS  •  MADRID",
              font=load(14, bold=True), fill=MUTED)
    return top


def story_card(draw, box, tag, headline, dek, source, size=27):
    """A compact card with kicker, headline, one-line dek and source."""
    x, y, w, h = box
    draw.rounded_rectangle([x, y, x + w, y + h], radius=10,
                           fill=CARD, outline=RULE, width=1)
    pad = 18
    inner = x + pad
    top = kicker(draw, inner, y + 14, tag)
    top = draw_wrapped(draw, inner, top, headline,
                       load(size, bold=True, serif=True), INK,
                       w - 2 * pad, size + 7)
    top += 4
    draw_wrapped(draw, inner, top, dek, load(16),
                 (64, 64, 64), w - 2 * pad, 21)
    draw.text((inner, y + h - 30), source,
              font=load(13, bold=True), fill=MUTED)


def footer(draw, y):
    """Thin rule, sources line and a closing line for the page."""
    draw.line([MARGIN, y, PAGE_W - MARGIN, y], fill=RULE, width=2)
    note = ("Sources: Reuters, AP, NPR  •  All six stories first reported "
            "Sunday 29 November 2026  •  Front page rendered from code")
    draw.text((MARGIN, y + 12), note, font=load(14), fill=MUTED)
    tail = "THE WORLD TODAY — 29 NOV 2026"
    tw = draw.textlength(tail, font=load(14, bold=True))
    draw.text((PAGE_W - MARGIN - tw, y + 36), tail,
              font=load(14, bold=True), fill=NAVY)


def build():
    """Compose the page and save entry.png beside this file."""
    page = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(page)
    masthead(draw)

    content_w = PAGE_W - 2 * MARGIN
    lead_card(draw, (MARGIN, 168, content_w, 252))

    row2_y, row2_h = 440, 216
    half = (content_w - GUTTER) // 2
    story_card(draw, (MARGIN, row2_y, half, row2_h),
               "Switzerland  •  Referendum",
               "Swiss vote on easing arms exports",
               "Voters decide whether to loosen curbs on weapons sales.",
               "REUTERS  •  BERN", size=28)
    story_card(draw, (MARGIN + half + GUTTER, row2_y, half, row2_h),
               "Australia  •  Bondi",
               "Bondi hero wins Cross of Valour",
               "Ahmed Al-Ahmed honoured for confronting the gunman.",
               "REUTERS  •  SYDNEY", size=28)

    row3_y, row3_h = 676, 248
    third = (content_w - 2 * GUTTER) // 3
    story_card(draw, (MARGIN, row3_y, third, row3_h),
               "Obituary  •  Music",
               "Beach Boys' Mike Love dies at 85",
               "The singer and co-founder of the Beach Boys is dead at 85.",
               "AP / NPR", size=25)
    story_card(draw, (MARGIN + third + GUTTER, row3_y, third, row3_h),
               "Middle East",
               "Saudis intercept 3 Houthi missiles",
               "Saudi defences shoot down three missiles fired from Yemen.",
               "REPORTED 29 NOV", size=25)
    story_card(draw, (MARGIN + 2 * (third + GUTTER), row3_y, third, row3_h),
               "Hong Kong",
               "Citywide checks after scaffold fire",
               "Inspectors sweep the city after the deadly scaffold blaze.",
               "ANNOUNCED 29 NOV", size=25)

    footer(draw, 948)
    page.save("entry.png")
    print("saved entry.png", page.size)


if __name__ == "__main__":
    build()


