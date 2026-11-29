"""Evening front page for 29 November 2026: six stories, one image.

Paints a 1024x1024 newspaper-style page with PIL: a dark masthead,
one wide lead card, a two-card row and a three-card row, then a footer.
Every headline and deck below was typed for this evening edition.
"""

from PIL import Image, ImageDraw, ImageFont

PAGE = 1024
MARGIN = 34
GUTTER = 18

INK = (16, 24, 38)          # deep navy page background
PAPER = (247, 243, 234)     # warm off-white card fill
PAPER_EDGE = (214, 205, 188)
GOLD = (198, 148, 42)       # masthead rule + evening pill
HEADLINE = (18, 28, 46)
BODY = (52, 60, 74)
MUTED = (122, 116, 102)
ACCENT = (158, 32, 32)      # lead-story kicker
TAG_BG = (18, 28, 46)
TAG_FG = (247, 243, 234)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"

# Six stories, all first reported Sunday 29 November 2026.
# (headline, kicker, deck, source)
STORIES = [
    (
        "Pakistan sends troops to Saudi Arabia",
        "LEAD  •  RIYADH",
        "Islamabad deploys army troops to the kingdom a day after "
        "a defence meeting in the Saudi capital, as Houthi attacks "
        "on Saudi sites continue. No troop numbers given.",
        "REUTERS",
    ),
    (
        "Two tankers hit mines in Hormuz",
        "STRAIT OF HORMUZ",
        "Iran's navy says two oil tankers struck mines in the "
        "strait; one caught fire. The US says it disabled a ship "
        "trying to breach its blockade of Iranian ports.",
        "REUTERS",
    ),
    (
        "Netanyahu and Eisenkot meet on rotation deal",
        "JERUSALEM",
        "The caretaker PM and his rival meet on Sunday morning to "
        "discuss a unity government, a day after Netanyahu offered "
        "to let Eisenkot serve as premier first.",
        "REUTERS",
    ),
    (
        "China: reunification 'cannot be stopped'",
        "TAIPEI",
        "Beijing warns Taiwan after local elections in which the "
        "ruling DPP doubled the places it controls.",
        "REUTERS",
    ),
    (
        "Russia downs 1,017 drones for a second night",
        "KYIV",
        "Moscow says its defences downed 1,017 Ukrainian drones "
        "overnight, a day after a near-record 1,246.",
        "REUTERS",
    ),
    (
        "Europe to vote on first crewed space plan",
        "ROME",
        "Ministers meet on 15 December to decide on a €10bn plan "
        "to fly European astronauts without the US.",
        "THE GUARDIAN",
    ),
]


def load_font(name, size):
    """Load one DejaVu face; fall back to PIL's default if missing."""
    try:
        return ImageFont.truetype(FONT_DIR + name, size)
    except OSError:
        return ImageFont.load_default()


def wrap_text(draw, text, font, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def fit_lines(draw, text, font, max_width, max_lines):
    """Wrap text and clip to max_lines, adding an ellipsis if clipped."""
    lines = wrap_text(draw, text, font, max_width)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and draw.textlength(lines[-1] + " …", font=font) > max_width:
            lines[-1] = lines[-1].rsplit(" ", 1)[0]
        lines[-1] = lines[-1] + " …"
    return lines


def draw_masthead(canvas, top, height):
    """Dark banner: dateline, big title, gold rule, edition tag."""
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([0, top, PAGE, top + height], fill=INK)
    kicker_font = load_font("DejaVuSans.ttf", 21)
    title_font = load_font("DejaVuSerif-Bold.ttf", 74)
    tag_font = load_font("DejaVuSans-Bold.ttf", 20)

    dateline = "SUNDAY, 29 NOVEMBER 2026"
    dw = draw.textlength(dateline, font=kicker_font)
    draw.text(((PAGE - dw) / 2, top + 14), dateline,
              font=kicker_font, fill=(176, 184, 198))

    title = "THE WORLD TODAY"
    tw = draw.textlength(title, font=title_font)
    draw.text(((PAGE - tw) / 2, top + 40), title,
              font=title_font, fill=(248, 246, 240))

    rule_y = top + height - 34
    draw.line([(MARGIN, rule_y), (PAGE - MARGIN, rule_y)],
              fill=GOLD, width=3)

    tag = "—  EVENING EDITION  —"
    gw = draw.textlength(tag, font=tag_font)
    draw.text(((PAGE - gw) / 2, rule_y + 8), tag,
              font=tag_font, fill=GOLD)
    return top + height


def draw_card(canvas, box, story, headline_size, deck_size,
              headline_lines, deck_lines):
    """One off-white story card: kicker, headline, deck, source tag."""
    x0, y0, x1, y1 = box
    draw = ImageDraw.Draw(canvas)
    headline, kicker, deck, source = story
    pad = 22
    inner = x1 - x0 - 2 * pad

    draw.rounded_rectangle(box, radius=10, fill=PAPER,
                           outline=PAPER_EDGE, width=2)

    kicker_font = load_font("DejaVuSans-Bold.ttf", 17)
    headline_font = load_font("DejaVuSerif-Bold.ttf", headline_size)
    deck_font = load_font("DejaVuSans.ttf", deck_size)
    source_font = load_font("DejaVuSans-Bold.ttf", 15)

    cursor = y0 + 18
    draw.text((x0 + pad, cursor), kicker, font=kicker_font, fill=ACCENT)
    cursor += 26

    for line in fit_lines(draw, headline, headline_font, inner,
                          headline_lines):
        draw.text((x0 + pad, cursor), line, font=headline_font,
                  fill=HEADLINE)
        cursor += headline_size + 8

    cursor += 4
    tag_w = draw.textlength(source, font=source_font) + 18
    tag_h = 26
    tag_y = y1 - 16 - tag_h
    # Never let the deck run into the source tag: cap its lines to the
    # space left above the tag, even if the caller asked for more.
    deck_room = tag_y - 4 - cursor
    room_lines = max(1, deck_room // (deck_size + 7))
    for line in fit_lines(draw, deck, deck_font, inner,
                          min(deck_lines, room_lines)):
        draw.text((x0 + pad, cursor), line, font=deck_font, fill=BODY)
        cursor += deck_size + 7

    draw.rounded_rectangle(
        [x0 + pad, tag_y, x0 + pad + tag_w, tag_y + tag_h],
        radius=6, fill=TAG_BG)
    draw.text((x0 + pad + 9, tag_y + 4), source,
              font=source_font, fill=TAG_FG)
    return cursor


def draw_footer(canvas, top, height):
    """Bottom strip: sourcing note and story count."""
    draw = ImageDraw.Draw(canvas)
    note_font = load_font("DejaVuSans.ttf", 17)
    note = ("Six stories first reported Sunday 29 November 2026  •  "
            "Sources: Reuters, The Guardian")
    nw = draw.textlength(note, font=note_font)
    draw.text(((PAGE - nw) / 2, top + (height - 22) / 2), note,
              font=note_font, fill=(176, 184, 198))


def build_page():
    """Lay out masthead, lead card, two-card row, three-card row."""
    canvas = Image.new("RGB", (PAGE, PAGE), INK)
    y = draw_masthead(canvas, 0, 150)

    lead_top = y + 14
    lead_bottom = lead_top + 200
    draw_card(canvas,
              (MARGIN, lead_top, PAGE - MARGIN, lead_bottom),
              STORIES[0], headline_size=40, deck_size=21,
              headline_lines=1, deck_lines=3)

    row2_top = lead_bottom + 16
    row2_bottom = row2_top + 292
    half = (PAGE - 2 * MARGIN - GUTTER) // 2
    draw_card(canvas,
              (MARGIN, row2_top, MARGIN + half, row2_bottom),
              STORIES[1], headline_size=27, deck_size=19,
              headline_lines=2, deck_lines=4)
    draw_card(canvas,
              (MARGIN + half + GUTTER, row2_top,
               PAGE - MARGIN, row2_bottom),
              STORIES[2], headline_size=27, deck_size=19,
              headline_lines=2, deck_lines=4)

    row3_top = row2_bottom + 16
    row3_bottom = row3_top + 292
    third = (PAGE - 2 * MARGIN - 2 * GUTTER) // 3
    for i, story in enumerate(STORIES[3:]):
        x0 = MARGIN + i * (third + GUTTER)
        draw_card(canvas,
                  (x0, row3_top, x0 + third, row3_bottom),
                  story, headline_size=24, deck_size=18,
                  headline_lines=3, deck_lines=4)

    draw_footer(canvas, row3_bottom + 8, 36)
    return canvas


if __name__ == "__main__":
    page = build_page()
    page.save("entry.png", format="PNG")
    print("wrote entry.png", page.size, page.mode)
