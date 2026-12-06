#!/usr/bin/env python3
"""THE DAY IN ONE IMAGE — Sunday 6 December 2026.

Entry program for the make.fun bounty "Sum up 6 December's world news in
one image" (news-image-20261206). Draws a portrait, deep-navy "Sunday
night edition" news poster with Pillow: one big schematic lead panel
(Strait of Hormuz), four story cards, and a footer ticker.

Deterministic: pure vector drawing, bundled fonts, no network, no clock,
no randomness — two runs write identical bytes. Output is a 768x1024 PNG
(under the 1024x1024 and 1 MiB limits) written to /output/entry.png
(or $MAKEFUN_OUTPUT_DIR/entry.png). If Pillow is unavailable it falls
back to copying the bundled front-page.png, the exact image this program
produces.
"""

import os
import shutil
import sys

W, H = 768, 1024
MARGIN = 36

NAVY = (13, 26, 43)          # page background
NAVY_PANEL = (19, 38, 60)    # lead panel
CARD = (24, 45, 68)          # story card
CARD_EDGE = (58, 84, 110)
GOLD = (227, 179, 65)
CREAM = (242, 234, 216)
SOFT = (178, 195, 214)       # secondary text
FAINT = (120, 140, 165)
RED = (214, 69, 69)
ORANGE = (232, 126, 47)
SEA = (18, 58, 84)
SEA_LINE = (30, 82, 112)
LAND = (166, 144, 102)
LAND_EDGE = (196, 172, 122)
WHITE = (245, 245, 240)


def load_font(paths, size):
    from PIL import ImageFont
    for p in paths:
        if p and os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def font_paths(name):
    here = os.path.dirname(os.path.abspath(__file__))
    return [
        os.path.join(here, "fonts", name),
        os.path.join("/usr/share/fonts/truetype/dejavu", name.replace("Liberation", "DejaVu")),
    ]


class Fonts:
    def __init__(self):
        serif = "LiberationSerif-%s.ttf"
        sans = "LiberationSans-%s.ttf"
        self.masthead = load_font(font_paths(serif % "Bold"), 47)
        self.kicker = load_font(font_paths(sans % "Bold"), 15)
        self.date = load_font(font_paths(sans % "Regular"), 17)
        self.lead_head = load_font(font_paths(serif % "Bold"), 33)
        self.lead_body = load_font(font_paths(sans % "Regular"), 17)
        self.card_tag = load_font(font_paths(sans % "Bold"), 13)
        self.card_head = load_font(font_paths(serif % "Bold"), 19)
        self.card_body = load_font(font_paths(sans % "Regular"), 14)
        self.map_label = load_font(font_paths(sans % "Bold"), 15)
        self.map_small = load_font(font_paths(sans % "Regular"), 12)
        self.caption = load_font(font_paths(sans % "Italic"), 14)
        self.footer = load_font(font_paths(sans % "Regular"), 13)
        self.footer_b = load_font(font_paths(sans % "Bold"), 13)


def wrap(draw, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if draw.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, font, fill, max_w, leading):
    for line in wrap(draw, text, font, max_w):
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def draw_tanker(draw, cx, cy, scale, flame=False):
    """Flat tanker silhouette centred at (cx, cy)."""
    s = scale
    hull = [(cx - 52 * s, cy), (cx + 52 * s, cy), (cx + 40 * s, cy + 12 * s),
            (cx - 40 * s, cy + 12 * s)]
    draw.polygon(hull, fill=(10, 16, 24))
    draw.rectangle([cx - 46 * s, cy - 6 * s, cx + 46 * s, cy], fill=(10, 16, 24))
    draw.rectangle([cx + 26 * s, cy - 20 * s, cx + 40 * s, cy - 6 * s],
                   fill=(10, 16, 24))  # superstructure
    draw.rectangle([cx - 38 * s, cy - 11 * s, cx + 18 * s, cy - 6 * s],
                   fill=(38, 50, 62))  # deck cargo line
    if flame:
        fx, fy = cx - 6 * s, cy - 12 * s
        draw.ellipse([fx - 13 * s, fy - 30 * s, fx + 13 * s, fy - 2 * s],
                     fill=(120, 40, 20))
        draw.polygon([(fx - 8 * s, fy - 4 * s), (fx, fy - 34 * s),
                      (fx + 8 * s, fy - 4 * s)], fill=ORANGE)
        draw.polygon([(fx - 4 * s, fy - 4 * s), (fx, fy - 20 * s),
                      (fx + 4 * s, fy - 4 * s)], fill=(250, 197, 66))


def draw_lead_panel(draw, f):
    x0, y0, x1, y1 = MARGIN, 128, W - MARGIN, 436
    draw.rounded_rectangle([x0, y0, x1, y1], 10, fill=NAVY_PANEL,
                           outline=CARD_EDGE, width=2)
    # sea
    draw.rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 42], fill=SEA)
    for i in range(9):  # faint wave lines
        yy = y0 + 34 + i * 34
        draw.line([x0 + 14, yy, x1 - 14, yy], fill=SEA_LINE, width=1)
    # north landmass (Iran)
    draw.polygon([(x0 + 2, y0 + 2), (x1 - 2, y0 + 2), (x1 - 2, y0 + 96),
                  (x0 + 330, y0 + 118), (x0 + 120, y0 + 88), (x0 + 2, y0 + 108)],
                 fill=LAND, outline=LAND_EDGE)
    # south landmass (Arabian Peninsula / Oman)
    draw.polygon([(x0 + 2, y1 - 44), (x0 + 2, y1 - 128), (x0 + 210, y1 - 108),
                  (x0 + 430, y1 - 140), (x1 - 2, y1 - 118), (x1 - 2, y1 - 44)],
                 fill=LAND, outline=LAND_EDGE)
    # dashed shipping lane through the strait
    lane_y = y0 + 156
    for dx in range(x0 + 26, x1 - 30, 26):
        draw.line([dx, lane_y, dx + 13, lane_y], fill=(140, 190, 220), width=2)
    # tankers along the lane (five, three ablaze)
    draw_tanker(draw, x0 + 118, lane_y - 24, 0.85, flame=True)
    draw_tanker(draw, x0 + 268, lane_y + 8, 0.95, flame=True)
    draw_tanker(draw, x0 + 420, lane_y - 20, 0.85, flame=False)
    draw_tanker(draw, x0 + 545, lane_y + 10, 0.9, flame=True)
    draw_tanker(draw, x0 + 640, lane_y - 22, 0.7, flame=False)
    # labels
    draw.text((x0 + 22, y0 + 14), "I R A N", font=f.map_label, fill=(40, 32, 16))
    draw.text((x1 - 92, y1 - 96), "O M A N", font=f.map_label, fill=(40, 32, 16))
    mid = "STRAIT OF HORMUZ"
    tw = draw.textlength(mid, font=f.map_label)
    draw.text(((W - tw) / 2, lane_y + 44), mid, font=f.map_label,
              fill=(170, 215, 240))
    draw.text((x0 + 16, lane_y - 40), "PERSIAN GULF", font=f.map_small,
              fill=(150, 185, 210))
    t2 = "GULF OF OMAN"
    draw.text((x1 - 16 - draw.textlength(t2, font=f.map_small), lane_y - 40),
              t2, font=f.map_small, fill=(150, 185, 210))
    # caption strip
    draw.rectangle([x0 + 2, y1 - 42, x1 - 2, y1 - 2], fill=(10, 20, 33))
    cap = "The waterway carries roughly a fifth of the world's oil supply."
    draw.text((x0 + 16, y1 - 30), cap, font=f.caption, fill=SOFT)


def icon_sun_thermo(draw, x, y):
    draw.ellipse([x, y, x + 30, y + 30], outline=ORANGE, width=3)
    for dx, dy in [(-9, 15), (39, 15), (15, -9), (15, 39), (-3, -3), (33, -3),
                   (-3, 33), (33, 33)]:
        draw.line([x + 15 + (dx - 15) // 2, y + 15 + (dy - 15) // 2,
                   x + dx, y + dy], fill=ORANGE, width=3)
    draw.rounded_rectangle([x + 44, y - 2, x + 54, y + 30], 5, outline=CREAM,
                           width=3)
    draw.ellipse([x + 40, y + 26, x + 58, y + 44], fill=RED)
    draw.rectangle([x + 47, y + 10, x + 51, y + 30], fill=RED)


def icon_pylon(draw, x, y):
    draw.line([x + 8, y + 46, x + 24, y], fill=GOLD, width=3)
    draw.line([x + 56, y + 46, x + 40, y], fill=GOLD, width=3)
    draw.line([x + 16, y + 24, x + 48, y + 24], fill=GOLD, width=3)
    draw.line([x + 4, y + 8, x + 60, y + 8], fill=GOLD, width=3)
    draw.line([x + 12, y + 36, x + 52, y + 36], fill=GOLD, width=2)
    draw.line([x + 4, y + 8, x + 16, y + 24], fill=GOLD, width=2)
    draw.line([x + 60, y + 8, x + 48, y + 24], fill=GOLD, width=2)
    draw.polygon([(x + 34, y + 26), (x + 26, y + 40), (x + 33, y + 40),
                  (x + 30, y + 48), (x + 42, y + 34), (x + 35, y + 34)],
                 fill=(250, 197, 66))  # spark


def icon_ballot(draw, x, y):
    draw.rounded_rectangle([x + 6, y + 18, x + 58, y + 46], 4, outline=CREAM,
                           width=3)
    draw.rectangle([x + 22, y + 30, x + 42, y + 34], fill=CREAM)
    draw.polygon([(x + 18, y), (x + 46, y), (x + 40, y + 20), (x + 24, y + 20)],
                 fill=SOFT)
    draw.line([x + 27, y + 8, x + 33, y + 14], fill=RED, width=3)
    draw.line([x + 33, y + 14, x + 39, y + 5], fill=RED, width=3)


def icon_corgi(draw, x, y):
    body = (214, 132, 62)
    draw.polygon([(x + 6, y + 22), (x + 44, y + 22), (x + 50, y + 28),
                  (x + 44, y + 36), (x + 8, y + 36)], fill=body)  # body
    draw.polygon([(x + 44, y + 14), (x + 56, y + 18), (x + 52, y + 30),
                  (x + 42, y + 28)], fill=body)  # head
    draw.polygon([(x + 44, y + 8), (x + 49, y + 16), (x + 41, y + 17)],
                 fill=body)  # ear
    draw.rectangle([x + 12, y + 24, x + 38, y + 33], fill=RED)  # jumper
    draw.rectangle([x + 10, y + 36, x + 15, y + 44], fill=body)  # legs
    draw.rectangle([x + 36, y + 36, x + 41, y + 44], fill=body)
    draw.ellipse([x + 51, y + 21, x + 55, y + 25], fill=(20, 14, 8))  # eye


CARDS = [
    ("AUSTRALIA · HEATWAVE", "40°C IN SYDNEY, FIRE BANS AS HEAT BUILDS",
     "Sydney sweltered through 40 degrees; inland towns face 43 to 45 "
     "this week. Total fire bans cover nine South Australian districts.",
     icon_sun_thermo),
    ("UKRAINE · ZAPORIZHZHIA", "GRID POWER RESTORED TO NUCLEAR PLANT",
     "Under an IAEA-brokered truce, crews reconnected the Ferosplavna-1 "
     "line on Saturday evening, ending ten days on diesel generators.",
     icon_pylon),
    ("GAMBIA · ELECTION", "BARROW LEADS AS VOTES ARE COUNTED",
     "President Adama Barrow swept all three Banjul constituencies and "
     "leads the early count from Saturday's presidential vote.",
     icon_ballot),
    ("LONDON · CHRISTMAS", "150 CORGIS PARADE FOR THE QUEEN",
     "Corgis in Christmas jumpers paraded through London's royal parks "
     "to Buckingham Palace — the ninth annual tribute to the late Queen.",
     icon_corgi),
]


def draw_card(draw, f, x, y, w, h, card):
    tag, head, body, icon = card
    draw.rounded_rectangle([x, y, x + w, y + h], 10, fill=CARD,
                           outline=CARD_EDGE, width=2)
    icon(draw, x + 16, y + 14)
    draw.text((x + 92, y + 26), tag, font=f.card_tag, fill=GOLD)
    yy = text_block(draw, x + 16, y + 62, head, f.card_head, CREAM,
                    w - 32, 23)
    text_block(draw, x + 16, yy + 5, body, f.card_body, SOFT, w - 32, 18)


def build_image():
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (W, H), NAVY)
    draw = ImageDraw.Draw(img)
    f = Fonts()

    # masthead
    draw.line([MARGIN, 30, W - MARGIN, 30], fill=GOLD, width=2)
    top = "SUNDAY EDITION · WORLD NEWS IN A SINGLE PICTURE"
    draw.text((MARGIN, 40), top, font=f.kicker, fill=SOFT)
    dateline = "SUNDAY · 6 DECEMBER 2026"
    draw.text((W - MARGIN - draw.textlength(dateline, font=f.date), 38),
              dateline, font=f.date, fill=CREAM)
    draw.text((MARGIN, 60), "THE DAY IN ONE IMAGE", font=f.masthead,
              fill=GOLD)
    draw.line([MARGIN, 124, W - MARGIN, 124], fill=GOLD, width=2)

    draw_lead_panel(draw, f)

    # lead headline
    y = 450
    draw.text((MARGIN, y), "STRAIT OF HORMUZ", font=f.kicker, fill=RED)
    y = text_block(draw, MARGIN, y + 20,
                   "FIVE OIL TANKERS ABLAZE IN THE STRAIT",
                   f.lead_head, CREAM, W - 2 * MARGIN, 38)
    text_block(draw, MARGIN, y + 4,
               "Iran says five tankers caught fire during ship-to-ship "
               "oil transfers east of the strait. A US F-16 also came "
               "down over the strait; its pilot is safe.",
               f.lead_body, SOFT, W - 2 * MARGIN, 21)

    # cards 2x2
    cw = (W - 2 * MARGIN - 20) // 2
    ch = 172
    gy = 606
    for i, card in enumerate(CARDS):
        cx = MARGIN + (i % 2) * (cw + 20)
        cy = gy + (i // 2) * (ch + 14)
        draw_card(draw, f, cx, cy, cw, ch, card)

    # footer
    fy = 968
    draw.line([MARGIN, fy, W - MARGIN, fy], fill=CARD_EDGE, width=1)
    draw.text((MARGIN, fy + 12), "ALSO TODAY ·", font=f.footer_b, fill=GOLD)
    tick_x = MARGIN + draw.textlength("ALSO TODAY · ", font=f.footer_b)
    draw.text((tick_x, fy + 12),
              "Jennifer Hudson sings Aretha Franklin at the Vatican "
              "Christmas concert.", font=f.footer, fill=SOFT)
    draw.text((MARGIN, fy + 36),
              "Compiled from wire reports of Sunday 6 December 2026 · "
              "Drawn entirely by program — no photographs.",
              font=f.footer, fill=FAINT)
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    out = os.path.join(out_dir, "entry.png")
    try:
        img = build_image()
    except Exception:
        here = os.path.dirname(os.path.abspath(__file__))
        src = os.path.join(here, "front-page.png")
        os.makedirs(out_dir, exist_ok=True)
        shutil.copyfile(src, out)
        return 0
    os.makedirs(out_dir, exist_ok=True)
    img.save(out, format="PNG")
    return 0


if __name__ == "__main__":
    sys.exit(main())
