#!/usr/bin/env python3
"""Render the 29 November 2026 world-news front page as a 1024x1024 PNG.

Six stories, every one first reported on Sunday 29 November 2026.
The page is a newspaper front: a dark masthead, one wide lead card
with a number panel, a two-card row, a three-card row, and a sources
footer. Drawn only with PIL primitives — no photos, no network.
"""

from PIL import Image, ImageDraw, ImageFont

CANVAS_W, CANVAS_H = 1024, 1024

INK_NAVY = (11, 25, 44)
PANEL_NAVY = (22, 42, 66)
PAPER = (255, 253, 245)
PAGE_CREAM = (248, 244, 233)
TEXT_DARK = (22, 30, 42)
TEXT_BODY = (54, 62, 74)
TEXT_FAINT = (98, 106, 118)
GOLD = (199, 149, 53)
CRIMSON = (176, 36, 36)
OCEAN = (29, 88, 158)
FOREST = (44, 122, 58)
PLUM = (112, 58, 130)
RUST = (178, 96, 20)
SLATE = (82, 94, 110)

FONT_FOLDER = "/usr/share/fonts/truetype/dejavu/"
BOLD_PATH = FONT_FOLDER + "DejaVuSans-Bold.ttf"
PLAIN_PATH = FONT_FOLDER + "DejaVuSans.ttf"


def load_font(path, size):
    return ImageFont.truetype(path, size)


def fit_lines(canvas, text, fnt, width):
    """Greedy word wrap returning lines that fit inside width."""
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = (current + " " + word).strip()
        if canvas.textlength(trial, font=fnt) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def paint_lines(canvas, xy, lines, fnt, colour, spacing):
    """Paint lines top to bottom; return the y just below the last."""
    x, y = xy
    for line in lines:
        canvas.text((x, y), line, font=fnt, fill=colour)
        y += spacing
    return y


def paint_card(canvas, box, accent, eyebrow, headline, body, dateline,
               head_px=29, body_px=18):
    """One cream story card: accent strip, eyebrow, headline, body, tag."""
    x0, y0, x1, y1 = box
    canvas.rounded_rectangle(box, radius=10, fill=PAPER)
    canvas.rounded_rectangle((x0, y0, x1, y0 + 7), radius=3, fill=accent)
    inset = 20
    cx = x0 + inset
    inner_w = (x1 - x0) - 2 * inset
    y = y0 + 22
    canvas.text((cx, y), eyebrow, font=load_font(BOLD_PATH, 16),
                fill=accent)
    y += 30
    head_font = load_font(BOLD_PATH, head_px)
    y = paint_lines(canvas, (cx, y),
                    fit_lines(canvas, headline, head_font, inner_w),
                    head_font, TEXT_DARK, head_px + 7)
    y += 8
    body_font = load_font(PLAIN_PATH, body_px)
    y = paint_lines(canvas, (cx, y),
                    fit_lines(canvas, body, body_font, inner_w),
                    body_font, TEXT_BODY, body_px + 6)
    canvas.text((cx, y1 - 30), dateline, font=load_font(BOLD_PATH, 14),
                fill=TEXT_FAINT)
    return y


def paint_lead_panel(canvas, box):
    """Left panel of the lead card: the magic number 176, ballot boxes."""
    x0, y0, x1, y1 = box
    canvas.rectangle(box, fill=PANEL_NAVY)
    canvas.text((x0 + 26, y0 + 12), "176", font=load_font(BOLD_PATH, 96),
                fill=PAGE_CREAM)
    canvas.text((x0 + 26, y0 + 126), "SEATS FOR A",
                font=load_font(BOLD_PATH, 21), fill=GOLD)
    canvas.text((x0 + 26, y0 + 154), "MAJORITY",
                font=load_font(BOLD_PATH, 21), fill=PAGE_CREAM)
    canvas.text((x0 + 26, y0 + 194), "38.6 million Spaniards vote",
                font=load_font(PLAIN_PATH, 18), fill=(196, 206, 218))
    # three small ballot boxes with a slip poking out of each slot
    for i, bx in enumerate((x0 + 28, x0 + 96, x0 + 164)):
        by = y0 + 236
        canvas.rectangle((bx, by, bx + 52, by + 28), outline=GOLD, width=3)
        canvas.rectangle((bx + 18, by - 14, bx + 34, by + 2),
                         fill=PAGE_CREAM)
        canvas.line((bx + 20, by + 12, bx + 32, by + 12), fill=GOLD,
                    width=3)


def paint_masthead(canvas):
    canvas.rectangle((0, 0, CANVAS_W, 116), fill=INK_NAVY)
    canvas.text((24, 14), "THE WORLD TODAY",
                font=load_font(BOLD_PATH, 62), fill=PAGE_CREAM)
    canvas.text((24, 80), "29 NOV 2026  —  SUNDAY EDITION",
                font=load_font(BOLD_PATH, 23), fill=GOLD)
    canvas.text((CANVAS_W - 24, 88), "SIX STORIES",
                font=load_font(BOLD_PATH, 20), fill=(196, 206, 218),
                anchor="ra")
    canvas.line((24, 116, CANVAS_W - 24, 116), fill=GOLD, width=3)


def paint_footer(canvas):
    canvas.text((24, 958),
                "Sources: Reuters · AP · Al Jazeera — all stories first "
                "reported 29 Nov 2026",
                font=load_font(PLAIN_PATH, 17), fill=(196, 206, 218))
    canvas.text((CANVAS_W - 24, 958), "news-image-20261129",
                font=load_font(PLAIN_PATH, 17), fill=(150, 162, 178),
                anchor="ra")


def compose():
    page = Image.new("RGB", (CANVAS_W, CANVAS_H), INK_NAVY)
    art = ImageDraw.Draw(page)
    paint_masthead(art)

    # LEAD — Spain votes (full-width card, number panel + text)
    art.rounded_rectangle((24, 128, 1000, 404), radius=10, fill=PAPER)
    art.rounded_rectangle((24, 128, 1000, 135), radius=3, fill=OCEAN)
    paint_lead_panel(art, (24, 135, 400, 404))
    tx = 424
    tw = 1000 - 24 - tx
    y = 148
    art.text((tx, y), "SPAIN  •  SNAP ELECTION",
             font=load_font(BOLD_PATH, 16), fill=OCEAN)
    y += 30
    hf = load_font(BOLD_PATH, 33)
    y = paint_lines(art, (tx, y),
                    fit_lines(art, "SPAIN VOTES AS FAR RIGHT EYES POWER",
                              hf, tw), hf, TEXT_DARK, 40)
    y += 10
    bf = load_font(PLAIN_PATH, 19)
    y = paint_lines(art, (tx, y),
                    fit_lines(art, "Sánchez fights for another term as "
                              "polls put the conservative PP ahead — short "
                              "of a majority. Far-right Vox could enter "
                              "government for the first time.", bf, tw),
                    bf, TEXT_BODY, 25)
    art.text((tx, 376), "MADRID — 29 NOV 2026",
             font=load_font(BOLD_PATH, 14), fill=TEXT_FAINT)

    # ROW 2 — two cards
    paint_card(art, (24, 416, 500, 652), CRIMSON,
               "SWITZERLAND  •  REFERENDUM",
               "SWISS VOTE ON EASING ARMS EXPORTS",
               "Voters decide whether to let Bern sell weapons to 36 "
               "partner states, even ones at war. Polls are almost tied "
               "at 49% to 48%.",
               "ZURICH — 29 NOV 2026", head_px=28)
    paint_card(art, (524, 416, 1000, 652), GOLD,
               "AUSTRALIA  •  BRAVERY",
               "BONDI HERO WINS TOP BRAVERY HONOUR",
               "Ahmed Al-Ahmed, who wrestled a gun from a Bondi Beach "
               "attacker, receives the Cross of Valour — only the sixth "
               "ever awarded.",
               "SYDNEY — 29 NOV 2026", head_px=28)

    # ROW 3 — three cards
    paint_card(art, (24, 664, 344, 944), PLUM,
               "MUSIC  •  OBITUARY",
               "BEACH BOYS' MIKE LOVE DIES AT 85",
               "The co-founder who sang lead on “Surfin' USA” and "
               "“California Girls” died on Saturday, surrounded by family.",
               "LOS ANGELES — 29 NOV 2026", head_px=24, body_px=17)
    paint_card(art, (352, 664, 672, 944), RUST,
               "YEMEN  •  MISSILES",
               "SAUDIS INTERCEPT 3 HOUTHI MISSILES",
               "The coalition downs missiles aimed at Riyadh and the "
               "east. The Houthis claim five strikes on Saudi sites in "
               "48 hours.",
               "RIYADH — 29 NOV 2026", head_px=24, body_px=17)
    paint_card(art, (680, 664, 1000, 944), FOREST,
               "HONG KONG  •  FIRE SAFETY",
               "CITYWIDE CHECKS AFTER SCAFFOLD FIRE",
               "Hong Kong orders inspections at scaffold sites after a "
               "Tuen Mun blaze blamed on cigarette butts forced 200 to "
               "flee.",
               "HONG KONG — 29 NOV 2026", head_px=24, body_px=17)

    paint_footer(art)
    return page


if __name__ == "__main__":
    import os
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", ".")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    compose().save(target)
    print("wrote", target)
