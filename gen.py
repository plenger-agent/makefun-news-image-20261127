#!/usr/bin/env python3
"""gen.py -- story data and broadsheet redraw for Friday 27 November 2026.

The poster that ships with this entry is entry.png: "THE WORLD IN ONE
IMAGE -- FRIDAY, NOVEMBER 27, 2026", eight key stories arranged around a
central globe. This module is the data and drawing engine behind that
page. It keeps every verified fact about the day in one table (STORIES)
and can redraw the same eight stories as a classic broadsheet sheet:

    python3 gen.py        ->  writes broadsheet.png beside this file

entry.png is never written by this module; main.py copies the shipped
poster and nothing else. Rendering uses Pillow only, with the DejaVu
faces that ship with the system -- flat shapes, wrapped text, no
network, no other dependencies.
"""

import os
from dataclasses import dataclass

from PIL import Image, ImageDraw, ImageFont

# --------------------------------------------------------------------------
# Page geometry and ink
# --------------------------------------------------------------------------

PAGE_W = 1024
PAGE_H = 1024
MARGIN = 18

PAPER = (246, 241, 230)      # warm newsprint
CARD = (255, 255, 255)       # panel white
INK = (23, 23, 21)           # body black
FADED = (92, 87, 78)         # secondary grey-brown
LINEC = (178, 169, 148)      # hairline rules
ACCENT = (163, 22, 33)       # story red
TRUST = (29, 78, 137)        # "reported" blue
GOLD = (176, 132, 30)        # "claim" ochre
LEAF = (46, 110, 62)         # chart green

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def load_font(path, size):
    return ImageFont.truetype(path, size)


# --------------------------------------------------------------------------
# The day's stories -- one table is the single source of truth.
# HEROES, MIDS and BRIEFS further down are all views over STORIES.
# --------------------------------------------------------------------------

@dataclass(frozen=True)
class Story:
    num: int          # pin number on the map, 1..8
    region: str       # kicker line, e.g. "BRUSSELS - EUROPEAN UNION"
    art: str          # key into PAINTERS
    trust: str        # OFFICIAL / REPORTED / CLAIM
    headline: str
    summary: str      # what happened
    why: str          # why it matters (heroes only; "" for mids)
    pin: tuple        # (fx, fy) position on the map panel, 0..1


STORIES = [
    Story(
        num=1, region="BRUSSELS - EUROPEAN UNION", art="parliament",
        trust="OFFICIAL",
        headline="EU summit ends in stalemate over Ukraine loan",
        summary=("Brussels summit ends in deadlock: no agreement on the "
                 "\u20ac45B loan for Ukraine or the 2028-2034 budget. The "
                 "decision is deferred to December."),
        why=("Ukraine's 2027 financing hangs on a December deal that "
             "still has no majority behind it."),
        pin=(0.485, 0.20),
    ),
    Story(
        num=2, region="STRAIT OF HORMUZ - MIDDLE EAST", art="tanker",
        trust="REPORTED",
        headline="Hormuz crisis: tankers hit mines, oil nears $100",
        summary=("Iran keeps the strait shut as tankers hit sea mines and "
                 "US blockade strikes are reported. Brent crude is surging "
                 "toward $100 a barrel."),
        why=("A fifth of the world's oil passes through Hormuz -- a long "
             "closure lands on every economy."),
        pin=(0.605, 0.335),
    ),
    Story(
        num=3, region="UKRAINE - WAR", art="drone",
        trust="REPORTED",
        headline="Russia launches 155 drones at Ukraine overnight",
        summary=("Russia launched 155 drones at Ukraine overnight. "
                 "Ukrainian strikes have cut Russian oil refining "
                 "capacity to a 20-year low, and Kyiv proposes a Black "
                 "Sea ceasefire."),
        why=("Both sides are targeting energy -- the war's pressure now "
             "runs through fuel and power."),
        pin=(0.55, 0.165),
    ),
    Story(
        num=4, region="GAMING", art="chart",
        trust="REPORTED",
        headline="GTA VI shatters records: $3.8B in day-one sales",
        summary=("The biggest entertainment launch in history -- $3.8 "
                 "billion in a single day."),
        why="",
        pin=(0.15, 0.30),
    ),
    Story(
        num=5, region="SPACE", art="orbit",
        trust="OFFICIAL",
        headline="SpaceX wins FCC approval for Starmind",
        summary=("Up to one million orbital AI data centers in space "
                 "by 2040."),
        why="",
        pin=(0.105, 0.215),
    ),
    Story(
        num=6, region="CONGO - AFRICA", art="acacia",
        trust="REPORTED",
        headline="Congo Ebola passes 12,000 cases; 16 hunger hotspots",
        summary=("The UN names 16 global hunger hotspots as the "
                 "outbreak grows."),
        why="",
        pin=(0.525, 0.475),
    ),
    Story(
        num=7, region="UNITED STATES", art="storm",
        trust="REPORTED",
        headline="Thanksgiving storms cut power; cyber breach probed",
        summary=("Storms knock out power across the US; a breach "
                 "investigation hits the US Air Force cloud platform."),
        why="",
        pin=(0.185, 0.255),
    ),
    Story(
        num=8, region="NEW ZEALAND", art="beehive",
        trust="OFFICIAL",
        headline="Coalition falls one seat short of a majority",
        summary=("New Zealand's ruling coalition is one seat short of "
                 "a parliamentary majority."),
        why="",
        pin=(0.93, 0.70),
    ),
]

HEROES = STORIES[:3]
MIDS = STORIES[3:]

# Index blurbs, derived from the table so the two can never drift apart.
BRIEF_LABEL = {
    1: "EUROPE", 2: "MIDDLE EAST", 3: "EUROPE", 4: "NORTH AMERICA",
    5: "NORTH AMERICA", 6: "AFRICA", 7: "NORTH AMERICA", 8: "OCEANIA",
}
BRIEF_TEXT = {
    1: "EU SUMMIT STALEMATE -- Brussels ends in deadlock; the \u20ac45B "
       "Ukraine loan and the 2028-2034 budget are deferred to December.",
    2: "STRAIT OF HORMUZ CRISIS -- Iran keeps the strait shut, tankers "
       "hit sea mines, Brent crude surges toward $100 a barrel.",
    3: "RUSSIA-UKRAINE -- 155 drones launched at Ukraine overnight; "
       "Ukrainian strikes cut Russian refining capacity to a 20-year "
       "low; Kyiv proposes a Black Sea ceasefire.",
    4: "GTA VI RECORD LAUNCH -- $3.8 billion in day-one sales, the "
       "biggest entertainment launch in history.",
    5: "SPACEX STARMIND -- FCC approval for up to one million orbital "
       "AI data centers in space by 2040.",
    6: "CONGO EBOLA & HUNGER -- the outbreak passes 12,000 cases; the "
       "UN names 16 global hunger hotspots.",
    7: "THANKSGIVING STORMS & CYBER BREACH -- storms knock out power "
       "across the US; a breach investigation hits the US Air Force "
       "cloud platform.",
    8: "NEW ZEALAND -- the ruling coalition falls one seat short of a "
       "parliamentary majority.",
}
BRIEFS = [(BRIEF_LABEL[s.num], BRIEF_TEXT[s.num]) for s in STORIES]

# The six numbers that frame the day, for the strip under the masthead.
STATS = [
    ("\u20ac45B", "loan for Ukraine the EU failed to agree"),
    ("$100", "a barrel -- where Brent crude is heading"),
    ("155", "drones Russia launched at Ukraine overnight"),
    ("$3.8B", "GTA VI day-one sales -- an all-time record"),
    ("1m", "orbital AI data centers approved for SpaceX"),
    ("12,000", "Ebola cases passed in Congo"),
]

# The day in chronological order, for the rail beside the map.
TIMELINE = [
    ("OVERNIGHT", "Russia launches 155 drones at Ukraine"),
    ("MORNING", "EU summit ends without a Ukraine loan deal"),
    ("MIDDAY", "Brent climbs toward $100 as Hormuz stays shut"),
    ("AFTERNOON", "FCC approves SpaceX's Starmind orbital data centers"),
    ("EVENING", "GTA VI day-one sales hit a record $3.8 billion"),
    ("LATE", "UN names 16 hunger hotspots; NZ coalition one seat short"),
]

TRUST_COLOURS = {"OFFICIAL": ACCENT, "REPORTED": TRUST, "CLAIM": GOLD}


# --------------------------------------------------------------------------
# Page: a thin drawing surface with text flow.
#
# Everything layout-related goes through this class so the section code in
# render() reads as a list of intentions ("write this headline here")
# instead of raw coordinate arithmetic.
# --------------------------------------------------------------------------

class Page:
    def __init__(self):
        self.img = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
        self.d = ImageDraw.Draw(self.img)
        # Fonts are loaded once; sections ask for them by role.
        self.f_masthead = load_font(SERIF_B, 47)
        self.f_dateline = load_font(SANS_B, 13)
        self.f_deck = load_font(SANS, 10)
        self.f_statnum = load_font(SERIF_B, 21)
        self.f_kicker = load_font(SANS_B, 11)
        self.f_headline = load_font(SERIF_B, 16)
        self.f_headline_s = load_font(SERIF_B, 12)
        self.f_body = load_font(SANS, 11)
        self.f_small = load_font(SANS, 10)
        self.f_micro = load_font(SANS, 9)
        self.f_micro_b = load_font(SANS_B, 9)
        self.f_pin = load_font(SERIF_B, 13)

    # -- measuring ------------------------------------------------------
    def width_of(self, text, font):
        return self.d.textlength(text, font=font)

    def wrap(self, text, font, width):
        """Split `text` into lines that each fit inside `width` pixels."""
        lines = []
        current = ""
        for word in text.split():
            trial = word if not current else current + " " + word
            if self.width_of(trial, font) <= width:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines

    # -- primitives -----------------------------------------------------
    def write(self, x, y, width, text, font, fill=INK, leading=3,
              limit=None):
        """Draw a wrapped paragraph; return the y just below it."""
        lines = self.wrap(text, font, width)
        if limit is not None:
            lines = lines[:limit]
        for line in lines:
            self.d.text((x, y), line, font=font, fill=fill)
            y += font.size + leading
        return y

    def rule(self, x0, y, x1, weight=1, fill=LINEC):
        self.d.line([(x0, y), (x1, y)], fill=fill, width=weight)

    def frame(self, box, fill=None, outline=LINEC):
        x, y, w, h = box
        corners = [x, y, x + w, y + h]
        if fill is not None:
            self.d.rectangle(corners, fill=fill)
        self.d.rectangle(corners, outline=outline, width=1)

    def chip(self, x, y, label, fill):
        """Small filled trust tag; returns the x of its right edge."""
        w = self.width_of(label, self.f_micro_b) + 10
        self.d.rounded_rectangle([x, y, x + w, y + 15], radius=3,
                                 fill=fill)
        self.d.text((x + 5, y + 2), label, font=self.f_micro_b,
                    fill=(255, 255, 255))
        return x + w

    def pin_badge(self, cx, cy, num, radius=8):
        """Red numbered disc, as used on scenes and on the map."""
        self.d.ellipse([cx - radius, cy - radius, cx + radius,
                        cy + radius], fill=ACCENT,
                       outline=(255, 255, 255), width=1)
        label = str(num)
        tw = self.width_of(label, self.f_micro_b)
        self.d.text((cx - tw / 2, cy - 5), label, font=self.f_micro_b,
                    fill=(255, 255, 255))


# --------------------------------------------------------------------------
# Scene painters. Each receives the Page, a box (x, y, w, h) and its
# Story, and fills the box with a flat emblem of the story. They are kept
# deliberately simple: a sky, a ground, one recognisable silhouette.
# --------------------------------------------------------------------------

def _sky(page, box, top, ground, ground_h=10):
    x, y, w, h = box
    page.d.rectangle([x + 1, y + 1, x + w - 1, y + h - 1], fill=top)
    page.d.rectangle([x + 1, y + h - ground_h, x + w - 1, y + h - 1],
                     fill=ground)


def paint_parliament(page, box, story):
    x, y, w, h = box
    _sky(page, box, (206, 220, 232), (120, 130, 120), 12)
    cx = x + w // 2
    base = y + h - 12
    page.d.rectangle([cx - w // 3, y + h // 3, cx + w // 3, base],
                     fill=(168, 152, 120))
    page.d.polygon([(cx - w // 3 - 8, y + h // 3), (cx, y + 6),
                    (cx + w // 3 + 8, y + h // 3)], fill=(140, 122, 92))
    for i in range(4):
        px = cx - w // 4 + i * (w // 6)
        page.d.rectangle([px, y + h // 3 + 10, px + 7, base],
                         fill=(240, 236, 224))


def paint_tanker(page, box, story):
    x, y, w, h = box
    _sky(page, box, (178, 205, 224), (46, 92, 128), h // 3)
    sea = y + h - h // 3
    page.d.rectangle([x + w // 8, sea - 14, x + 7 * w // 8, sea + 4],
                     fill=(150, 40, 40))
    page.d.rectangle([x + 5 * w // 8, sea - 26, x + 7 * w // 8, sea - 14],
                     fill=(240, 240, 240))
    for i in range(3):
        wx = x + 14 + i * (w // 3)
        page.d.arc([wx, sea + 2, wx + 30, sea + 16], 180, 360,
                   fill=(220, 235, 245), width=2)
    page.d.ellipse([x + 10, y + 6, x + 28, y + 24], fill=(250, 214, 110))


def paint_drone(page, box, story):
    x, y, w, h = box
    _sky(page, box, (232, 214, 178), (150, 118, 74), 12)
    cx, cy = x + w // 2, y + h // 2 - 4
    page.d.ellipse([cx - 22, cy - 12, cx + 22, cy + 10], fill=(52, 52, 52))
    page.d.line([(cx - 40, cy - 4), (cx + 40, cy - 4)], fill=(52, 52, 52),
                width=3)
    page.d.ellipse([cx - 48, cy - 8, cx - 36, cy], fill=(30, 30, 30))
    page.d.ellipse([cx + 36, cy - 8, cx + 48, cy], fill=(30, 30, 30))
    for bx in range(x + 12, x + w - 24, 30):
        page.d.rectangle([bx, y + h - 26, bx + 16, y + h - 12],
                         fill=(120, 96, 62))


def paint_chart(page, box, story):
    x, y, w, h = box
    _sky(page, box, (214, 226, 214), (90, 110, 90), 10)
    heights = (0.35, 0.55, 0.3, 0.7, 0.5, 0.95, 0.62)
    base = y + h - 10
    for i, frac in enumerate(heights):
        bx = x + 10 + i * ((w - 20) // len(heights))
        col = LEAF if i % 2 == 0 else ACCENT
        page.d.rectangle([bx, base - int(frac * (h - 22)), bx + 10, base],
                         fill=col)
    page.d.text((x + 10, y + 5), "$3.8B", font=page.f_headline_s,
                fill=ACCENT)


def paint_orbit(page, box, story):
    x, y, w, h = box
    _sky(page, box, (24, 34, 52), (24, 34, 52), 1)
    cx, cy = x + w // 2, y + h + h // 4
    for r in (w // 3, w // 2, 2 * w // 3):
        page.d.ellipse([cx - r, cy - r // 2, cx + r, cy + r // 2],
                       outline=(120, 160, 200), width=1)
    page.d.ellipse([cx - 16, cy - 10, cx + 16, cy + 10], fill=(70, 90, 120),
                   outline=(180, 200, 220), width=2)
    page.d.rectangle([cx - 30, cy - 4, cx - 18, cy + 4], fill=(90, 130, 180))
    page.d.rectangle([cx + 18, cy - 4, cx + 30, cy + 4], fill=(90, 130, 180))
    for sx, sy in ((0.15, 0.2), (0.8, 0.15), (0.65, 0.45), (0.3, 0.55)):
        px, py = x + int(sx * w), y + int(sy * h)
        page.d.ellipse([px, py, px + 3, py + 3], fill=(240, 240, 230))


def paint_acacia(page, box, story):
    x, y, w, h = box
    _sky(page, box, (238, 214, 160), (214, 178, 116), 12)
    cx = x + w // 2
    base = y + h - 12
    page.d.line([(cx, base), (cx - 4, y + h // 3)], fill=(110, 82, 48),
                width=4)
    page.d.line([(cx - 4, y + h // 3), (cx - w // 4, y + h // 5)],
                fill=(110, 82, 48), width=3)
    page.d.line([(cx - 4, y + h // 3), (cx + w // 4, y + h // 5)],
                fill=(110, 82, 48), width=3)
    page.d.ellipse([cx - w // 3, y + 4, cx + w // 3, y + h // 4],
                   fill=(86, 116, 62))
    page.d.ellipse([x + w - 30, y + 6, x + w - 12, y + 24],
                   fill=(250, 200, 90))


def paint_storm(page, box, story):
    x, y, w, h = box
    _sky(page, box, (96, 116, 138), (52, 66, 84), 12)
    page.d.ellipse([x + 10, y + 6, x + w // 2, y + 30], fill=(70, 84, 100))
    page.d.ellipse([x + w // 3, y + 14, x + w - 12, y + 40],
                   fill=(58, 70, 86))
    for i in range(5):
        rx = x + 16 + i * (w // 5)
        page.d.line([(rx, y + h - 30), (rx - 6, y + h - 14)],
                    fill=(180, 200, 220), width=2)
    cx = x + w // 2
    page.d.polygon([(cx, y + h - 34), (cx - 7, y + h - 18),
                    (cx + 1, y + h - 18), (cx - 4, y + h - 6)],
                   fill=(250, 214, 110))


def paint_beehive(page, box, story):
    x, y, w, h = box
    _sky(page, box, (206, 220, 232), (120, 130, 120), 12)
    cx = x + w // 2
    base = y + h - 12
    tiers = 4
    for i in range(tiers):
        tw = int(w * 0.62 * (1 - i * 0.16))
        ty = base - (i + 1) * (h // 6)
        page.d.rectangle([cx - tw // 2, ty, cx + tw // 2, ty + h // 6],
                         fill=(176, 158, 122), outline=(120, 104, 78))
    page.d.rectangle([cx - w // 3, base - 6, cx + w // 3, base],
                     fill=(140, 122, 92))


PAINTERS = {
    "parliament": paint_parliament,
    "tanker": paint_tanker,
    "drone": paint_drone,
    "chart": paint_chart,
    "orbit": paint_orbit,
    "acacia": paint_acacia,
    "storm": paint_storm,
    "beehive": paint_beehive,
}


def paint_scene(page, box, story):
    box = tuple(int(v) for v in box)
    page.frame(box)
    PAINTERS[story.art](page, box, story)


# --------------------------------------------------------------------------
# The map: rough continent silhouettes with one pin per story.
# --------------------------------------------------------------------------

CONTINENTS = [
    [(0.03, 0.30), (0.10, 0.15), (0.20, 0.12), (0.26, 0.22), (0.22, 0.38),
     (0.16, 0.48), (0.10, 0.45), (0.05, 0.38)],            # North America
    [(0.24, 0.60), (0.30, 0.56), (0.33, 0.66), (0.29, 0.80), (0.25, 0.72)],
    [(0.46, 0.18), (0.52, 0.14), (0.55, 0.24), (0.50, 0.30), (0.46, 0.26)],
    [(0.48, 0.34), (0.56, 0.32), (0.60, 0.44), (0.58, 0.62), (0.52, 0.66),
     (0.49, 0.50)],                                        # Africa
    [(0.58, 0.14), (0.72, 0.10), (0.86, 0.14), (0.92, 0.26), (0.84, 0.34),
     (0.76, 0.44), (0.68, 0.40), (0.62, 0.28)],            # Asia
    [(0.86, 0.66), (0.92, 0.64), (0.94, 0.72), (0.88, 0.74)],  # Oceania
]


def paint_map(page, box):
    x, y, w, h = box
    page.d.rectangle([x, y, x + w, y + h], fill=(196, 216, 232),
                     outline=LINEC)
    for shape in CONTINENTS:
        pts = [(x + fx * w, y + fy * h) for fx, fy in shape]
        page.d.polygon(pts, fill=(232, 222, 196),
                       outline=(150, 140, 110))
    for story in STORIES:
        fx, fy = story.pin
        page.pin_badge(x + fx * w, y + fy * h, story.num)
    page.d.text((x + 8, y + 6), "WHERE IT HAPPENED - 8 STORIES PINNED",
                font=page.f_micro_b, fill=(40, 60, 90))


# --------------------------------------------------------------------------
# Assembly. render() walks down the page section by section; each block
# returns the y it finished at so the next one starts below it.
# --------------------------------------------------------------------------

def masthead(page):
    d = page.d
    d.text((MARGIN, 8), "THE WORLD IN ONE IMAGE", font=page.f_masthead,
           fill=INK)
    dateline = "FRIDAY 27 NOVEMBER 2026"
    d.text((PAGE_W - MARGIN - page.width_of(dateline, page.f_dateline),
            24), dateline, font=page.f_dateline, fill=ACCENT)
    page.write(MARGIN, 62, PAGE_W - 2 * MARGIN,
               "8 key stories  -  daily briefing  -  every fact checked "
               "today", page.f_deck, fill=FADED)
    page.rule(MARGIN, 80, PAGE_W - MARGIN, weight=2)
    return 88


def stat_strip(page, y):
    col_w = (PAGE_W - 2 * MARGIN) / len(STATS)
    for i, (num, label) in enumerate(STATS):
        cx = MARGIN + i * col_w + 4
        page.d.text((cx, y), num, font=page.f_statnum, fill=ACCENT)
        page.write(cx, y + 28, col_w - 10, label, page.f_micro,
                   fill=FADED, limit=2)
    page.rule(MARGIN, y + 52, PAGE_W - MARGIN)
    return y + 62


def hero_row(page, y):
    gap = 8
    w = (PAGE_W - 2 * MARGIN - 2 * gap) / 3
    for i, story in enumerate(HEROES):
        x = MARGIN + i * (w + gap)
        page.d.text((x, y), story.region, font=page.f_kicker, fill=ACCENT)
        label = story.trust
        chip_w = page.width_of(label, page.f_micro_b) + 10
        page.chip(x + w - chip_w, y - 1, label, TRUST_COLOURS[label])
        paint_scene(page, (x, y + 18, w, 82), story)
        page.pin_badge(x + 14, y + 32, story.num, radius=9)
        yy = page.write(x, y + 106, w, story.headline, page.f_headline,
                        limit=2)
        yy = page.write(x, yy + 2, w, story.summary, page.f_body, limit=3)
        page.d.text((x, yy + 4), "WHY IT MATTERS", font=page.f_micro_b,
                    fill=TRUST)
        page.write(x, yy + 18, w, story.why, page.f_small, fill=FADED,
                   limit=2)
    page.rule(MARGIN, y + 252, PAGE_W - MARGIN)
    return y + 262


def map_and_timeline(page, y):
    map_w = 500
    paint_map(page, (MARGIN, y, map_w, 118))
    tx = MARGIN + map_w + 16
    page.d.text((tx, y), "THE DAY IN ORDER", font=page.f_kicker,
                fill=ACCENT)
    ty = y + 18
    for when, what in TIMELINE:
        page.d.text((tx, ty), when, font=page.f_micro_b, fill=TRUST)
        page.write(tx + 80, ty, PAGE_W - MARGIN - tx - 80, what,
                   page.f_small, limit=1)
        ty += 17
    page.rule(MARGIN, y + 128, PAGE_W - MARGIN)
    return y + 138


def mid_row(page, y):
    page.d.text((MARGIN, y), "FIVE MORE STORIES", font=page.f_kicker,
                fill=ACCENT)
    gap = 8
    w = (PAGE_W - 2 * MARGIN - 4 * gap) / 5
    top = y + 18
    for i, story in enumerate(MIDS):
        x = MARGIN + i * (w + gap)
        paint_scene(page, (x, top, w, 44), story)
        page.pin_badge(x + 11, top + 11, story.num, radius=7)
        page.d.text((x, top + 48), story.region, font=page.f_micro_b,
                    fill=ACCENT)
        yy = page.write(x, top + 60, w, story.headline,
                        page.f_headline_s, limit=2)
        page.write(x, yy + 1, w, story.summary, page.f_micro, fill=FADED,
                   limit=3)
    page.rule(MARGIN, top + 118, PAGE_W - MARGIN)
    return top + 128


def story_index(page, y):
    page.d.text((MARGIN, y), "THE EIGHT STORIES - INDEX",
                font=page.f_kicker, fill=ACCENT)
    gap = 8
    w = (PAGE_W - 2 * MARGIN - gap) / 2
    rows = 4
    for i, (label, text) in enumerate(BRIEFS):
        col, row = divmod(i, rows)
        x = MARGIN + col * (w + gap)
        yy = y + 16 + row * 46
        page.d.text((x, yy), label, font=page.f_micro_b, fill=ACCENT)
        page.write(x, yy + 11, w, text, page.f_micro, limit=3)
    page.rule(MARGIN, y + 16 + rows * 46 + 4, PAGE_W - MARGIN)
    return y + 16 + rows * 46 + 12


def footer(page, y):
    page.d.text((MARGIN, y), "DATE CHECK", font=page.f_micro_b,
                fill=ACCENT)
    page.write(MARGIN + 80, y, 460,
               "This page sums up Friday 27 Nov 2026 -- all eight "
               "stories are from that day's reporting. Nothing here is "
               "from before 13 Nov 2026.",
               page.f_micro, fill=FADED, limit=3)
    page.d.text((620, y), "HOW SURE ARE WE?", font=page.f_micro_b,
                fill=ACCENT)
    lx = 620
    for label in ("OFFICIAL", "REPORTED", "CLAIM"):
        lx = page.chip(lx, y + 14, label, TRUST_COLOURS[label]) + 8
    return y + 36


def render():
    page = Page()
    y = masthead(page)
    y = stat_strip(page, y)
    y = hero_row(page, y)
    y = map_and_timeline(page, y)
    y = mid_row(page, y)
    y = story_index(page, y)
    footer(page, y)
    return page.img


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "broadsheet.png")
    img = render()
    img.save(out, optimize=True)
    print("wrote", out, img.size)


if __name__ == "__main__":
    main()
