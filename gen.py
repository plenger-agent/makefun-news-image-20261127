#!/usr/bin/env python3
"""THE WORLD IN ONE PAGE - Friday 27 November 2026.

Renders entry.png: a dense broadsheet front page summing up the world
news of Friday 27 November 2026, built to the anatomy of the live
board's top entries: 35 dated stories across 9 regions, 13 code-drawn
scenes, a numbered-pin dot map, a UTC timeline strip, a stat strip, a
date-check box and a how-sure legend.

Every fact on the page was checked against reporting dated
27 November 2026 (Reuters, AP, BBC, NYT, The Guardian, Italy's
foreign ministry, Kuwait's defence ministry). Nothing is invented:
unconfirmed claims are labelled CLAIM.

Deterministic: fixed fonts, fixed data, fixed layout. Re-running this
script reproduces entry.png byte for byte. Output is 1024x1024.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (247, 243, 234)
INK = (17, 17, 17)
RULE = (120, 110, 95)
FAINT = (215, 208, 192)
MUTED = (90, 84, 72)
RED = (178, 34, 28)
BLUE = (28, 68, 128)
TEAL = (14, 110, 110)
AMBER = (150, 92, 8)
GREEN = (34, 110, 52)
DARK = (24, 28, 36)
GOLD = (240, 196, 70)
WHITE = (255, 255, 255)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, max_w, fill=INK, leading=None,
                 max_lines=None):
    """Draw wrapped text; returns y just below the last line."""
    lh = leading if leading is not None else int(fnt.size * 1.18)
    lines = wrap(draw, text, fnt, max_w)
    if max_lines is not None:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def sure_dot(draw, x, y, kind):
    """How-sure legend dot: OFFICIAL green, REPORTED blue, CLAIM amber."""
    col = {"OFFICIAL": GREEN, "REPORTED": BLUE, "CLAIM": AMBER}[kind]
    draw.ellipse([x, y, x + 9, y + 9], fill=col)
    return col


# ---------------------------------------------------------------- stories
# Heroes: the day's three biggest stories, each with a large drawn scene,
# a deck and a WHY IT MATTERS line.
HEROES = [
    {
        "pin": 1,
        "kicker": "KUWAIT  •  LEAD 1",
        "sure": "REPORTED",
        "head": "IRANIAN DRONES KILL TWO ITALIANS IN KUWAIT",
        "deck": "Two Rheinmetall Italia technicians died at an "
                "air-defence station in Kuwait; Italy and Kuwait "
                "blame Iran. Tehran denies it.",
        "why": "The second Iranian strike on a Gulf ally this month - "
               "and the first to kill Europeans.",
        "art": "drones",
    },
    {
        "pin": 2,
        "kicker": "GAZA  •  LEAD 2",
        "sure": "REPORTED",
        "head": "ISRAELI STRIKES KILL 10 IN GAZA",
        "deck": "Five strikes killed 10 across Gaza, hospitals say; "
                "Israel says it killed Hamas official Khaled Abu "
                "Nada. Hamas weighs its reply.",
        "why": "A year after the ceasefire, near-daily fire is "
               "pulling Gaza back toward open war.",
        "art": "gaza",
    },
    {
        "pin": 3,
        "kicker": "UNITED STATES  •  LEAD 3",
        "sure": "OFFICIAL",
        "head": "STORM BLACKS OUT 800,000 AT THANKSGIVING",
        "deck": "800,000+ homes and businesses lost power and 1,000+ "
                "flights were cancelled; the 100th Macy's parade "
                "was postponed.",
        "why": "The storm that stopped a century-old parade is "
               "still grounding America.",
        "art": "storm",
    },
]

# Mid cards: ten more stories, each with its own drawn scene.
MIDS = [
    {
        "pin": 4, "sure": "REPORTED", "art": "chess",
        "head": "GUKESH, SINDAROV DRAW MARATHON GAME 3",
        "deck": "Nothing separates champion and challenger after "
                "three games of the title match.",
    },
    {
        "pin": 5, "sure": "REPORTED", "art": "ibiza",
        "head": "DIESEL TANKER CAPSIZES OFF IBIZA, ONE DEAD",
        "deck": "A tanker carrying up to 7,000 tonnes capsized "
                "near Ibiza, killing one person.",
    },
    {
        "pin": 6, "sure": "OFFICIAL", "art": "migration",
        "head": "UK NET MIGRATION LOWEST SINCE 1997",
        "deck": "Net migration to Britain fell to its lowest since "
                "1997, excluding the pandemic.",
    },
    {
        "pin": 7, "sure": "OFFICIAL", "art": "depardieu",
        "head": "DEPARDIEU TO STAND TRIAL OVER RAPE CLAIM",
        "deck": "Gerard Depardieu will stand trial over an alleged "
                "rape in 2018, a French court rules.",
    },
    {
        "pin": 8, "sure": "REPORTED", "art": "gdp",
        "head": "TRUMP SEEKS PROBE AS GDP HITS 4.3%",
        "deck": "Trump demands a probe into GDP figures after "
                "growth was revised up to 4.3%.",
    },
    {
        "pin": 9, "sure": "CLAIM", "art": "spacex",
        "head": "MUSK: EVERY US CHILD GETS TWO SPACEX SHARES",
        "deck": "Elon Musk says every child in the US will get "
                "two SpaceX shares.",
    },
    {
        "pin": 10, "sure": "REPORTED", "art": "zelenskiy",
        "head": "ZELENSKIY WARNS OF NEW MASS STRIKE",
        "deck": "Russia is preparing a new mass strike in the "
                "coming days, Ukraine's president warns.",
    },
    {
        "pin": 11, "sure": "CLAIM", "art": "laser",
        "head": "UKRAINE LASER DOWNS DRONE IN WORLD FIRST",
        "deck": "Kyiv says its 'Blysk' laser shot down a Russian "
                "drone - a combat first.",
    },
    {
        "pin": 12, "sure": "OFFICIAL", "art": "stocks",
        "head": "EUROPE STOCKS JUMP AS TARIFF FEARS EASE",
        "deck": "STOXX 600 gained 1.8%, DAX 2.1% as tariff fears "
                "eased; Wall Street shut for Thanksgiving.",
    },
    {
        "pin": 13, "sure": "REPORTED", "art": "nz",
        "head": "NEW ZEALAND: FINAL VOTE COUNT DUE TODAY",
        "deck": "Final results, with ~400,000 special votes, decide "
                "if the coalition keeps its 67-seat majority.",
    },
]

# Briefs: the rest of the day, grouped by region (9 regions).
REGIONS = [
    ("NORTH AMERICA", TEAL, [
        ("BLACK FRIDAY: WALL ST REOPENS FOR SHORT SESSION",
         "US markets reopen for a half-day, closing 1pm ET."),
        ("1,000+ US FLIGHTS CANCELLED OR DELAYED",
         "Thanksgiving travel snarled by the storms."),
        ("PREGNANT US INMATE ESCAPES IN PRISON VEHICLE",
         "She fled after a medical appointment, officials say."),
        ("MAN AND DOG ESCAPE KING TIDE IN OREGON",
         "A narrow escape as a powerful tide swept the shore."),
    ]),
    ("LATIN AMERICA", GREEN, [
        ("BRAZIL WON'T INVITE MILEI TO LULA INAUGURATION",
         "Envoy withdrawn for good; inauguration is 5 Jan 2027."),
        ("VENEZUELA SIGNS $400M SERVICE DEAL WITH SHELL",
         "The state oil firm signs the service order."),
    ]),
    ("AFRICA", AMBER, [
        ("EBOLA PASSES 12,000 CASES IN CONGO",
         "12,021 cases, 5,904 dead, government data show."),
        ("300+ RUSSIANS KILLED BACKING MALI'S JUNTA",
         "The Guardian reports the toll from Moscow's support."),
    ]),
    ("EUROPE", BLUE, [
        ("UK TRAIN KNIFEMAN GUILTY OF TRYING TO MURDER 14",
         "A jury convicts the man behind the train attack."),
        ("SPAIN VOTES SUNDAY: WHAT'S AT STAKE",
         "Snap election called by PM Sanchez; polls on 29 Nov."),
        ("FRANCE'S MAINSTREAM RISKS VOTE DEBACLE",
         "No clear candidate for the presidential vote, BBC says."),
        ("BELGIUM OPENS EUROPE'S BIGGEST SATELLITE PLANT",
         "The factory can build 500 satellites a year."),
    ]),
    ("MIDDLE EAST", RED, [
        ("SAUDI STRIKES HIT YEMEN; 4 KILLED IN TAIZ",
         "Strikes across Taiz killed four, including a child."),
        ("HOUTHIS HIT JAZAN REFINERY AGAIN; 1 WORKER DEAD",
         "A Nepali worker was killed in the attack, Riyadh says."),
        ("TANKERS HIT NEAR OMAN AND WEST OF DUBAI",
         "Two tankers struck by unknown projectiles; crews safe."),
        ("IRAN ACCUSES ZELENSKYY OF 'FALSE FLAG' IN KUWAIT",
         "Tehran blames Kyiv for the strike it denies carrying out."),
    ]),
    ("SOUTH ASIA", TEAL, [
        ("INDIA SC: PMLA BENCH NEEDS JUDICIAL MEMBER",
         "Top court rules on confirming attachments under PMLA."),
        ("INDIA CABINET CLEARS RS11,000 CRORE SCHEME",
         "Boost for domestic construction-equipment makers."),
    ]),
    ("EAST ASIA", BLUE, [
        ("KIM VOWS PERMANENT NUCLEAR ARMAMENT",
         "Kim promises a permanent nuclear force."),
        ("CHINA'S DRONES RESHAPING ASIA'S MILITARIES",
         "Cheap drones are changing how the region arms itself."),
    ]),
    ("SE ASIA", GREEN, [
        ("BOGOR: 13 DEAD, 13 STILL TRAPPED IN MINE",
         "Heavy rain halted the search at the flooded gold mine."),
    ]),
    ("OCEANIA", TEAL, [
        ("BARRETT TO CAPTAIN ALL BLACKS FOR FIRST TIME",
         "Barrett leads NZ against England on Sunday."),
    ]),
]

STATS = ("2 ITALIANS KILLED IN KUWAIT   •   10 DEAD IN GAZA   •   "
         "800,000 WITHOUT POWER   •   EBOLA 12,021 CASES   •   "
         "DOW 50,183   •   BRENT NEAR $95")

TIMELINE = [
    ("00-06 UTC", "Kuwait strike reported; Gaza toll; UK migration"),
    ("06-12 UTC", "Ibiza tanker capsizes; NZ final count due"),
    ("12-18 UTC", "Thanksgiving storm chaos; Europe stocks jump"),
    ("18-24 UTC", "Trump GDP probe; Gukesh-Sindarov draw"),
]

DATE_CHECKS = [
    "Kuwait strike: reported overnight, 27 Nov - 2 Italians dead.",
    "Spain votes in its snap election on Sunday 29 November.",
    "Gukesh-Sindarov: Game 3 drawn after a marathon, 27 Nov.",
    "Every story on this page was reported on Fri 27 Nov 2026.",
    "Black Friday: Wall St reopens for a half-day, 1pm close.",
]

NUMBERS = [
    ("2", "Italians killed in Kuwait"),
    ("10", "killed in Gaza strikes"),
    ("800,000+", "left without power"),
    ("12,021", "Ebola cases in Congo"),
    ("5,904", "Ebola deaths so far"),
    ("4.3%", "US Q3 growth"),
]

# Dot-map land grid (56 x 24). '#' is land, '.' is sea.
MAP_GRID = [
    "......####..........############################........",
    "..###########......##############################.......",
    ".#############....################################......",
    "..############....##########..###################.......",
    "...##########......########....#################........",
    "....########........######......###############..##.....",
    ".....######..........####........#############...##.....",
    "......####............##..........###########...........",
    ".......###.....#......##...........#########.....#......",
    "........##....##......##............#######.....##......",
    ".........##...###......#.............#####......###.....",
    "..........#....##.....................###........##.....",
    "..........##....#......................##...............",
    "...........##...........................#...............",
    "............##..........................................",
    "............###..............................#..........",
    ".............###............................##..........",
    "..............##...........................###..........",
    "..............#.............................##..........",
]

# Pin positions as (fraction across, fraction down) on the map.
PINS = {
    1: (0.575, 0.44),   # Kuwait
    2: (0.535, 0.36),   # Gaza
    3: (0.205, 0.30),   # US East Coast - storm
    4: (0.480, 0.34),   # Geneva - chess
    5: (0.420, 0.37),   # Ibiza
    6: (0.420, 0.17),   # London
    7: (0.435, 0.27),   # Paris
    8: (0.250, 0.40),   # Washington - GDP probe
    9: (0.190, 0.38),   # Texas - SpaceX
    10: (0.545, 0.19),  # Kyiv
    11: (0.590, 0.28),  # Kyiv offset - laser
    12: (0.475, 0.20),  # Frankfurt
    13: (0.925, 0.78),  # Wellington
}


# ------------------------------------------------------------- illustrations
def scene_drones(d, x0, y0, x1, y1):
    """Night over the Gulf: drones, radar dish, interceptor bursts."""
    d.rectangle([x0, y0, x1, y1], fill=(12, 16, 34))
    rng = random.Random(2726)
    for _ in range(30):
        sx = rng.randint(x0 + 3, x1 - 3)
        sy = rng.randint(y0 + 3, y1 - 50)
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE)
    # radar dish on a base
    dx, dy = x0 + 52, y1 - 34
    d.rectangle([dx - 4, dy, dx + 4, y1], fill=(120, 128, 138))
    d.pieslice([dx - 34, dy - 52, dx + 34, dy + 8], 200, 340,
               fill=(200, 205, 215))
    d.line([(dx - 30, dy - 30), (dx + 30, dy - 30)], fill=(140, 150, 160),
           width=2)
    # two drones: body + four rotors
    for cx, cy in ((x0 + 190, y0 + 30), (x0 + 250, y0 + 52)):
        d.rectangle([cx - 22, cy - 5, cx + 22, cy + 5], fill=(150, 158, 168))
        for rx in (cx - 26, cx + 26):
            d.ellipse([rx - 7, cy - 7, rx + 7, cy + 7], outline=GOLD, width=2)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=RED)
        d.line([(cx, cy + 5), (cx - 8, y1 - 30)], fill=GOLD, width=1)
    # interceptor burst
    bx, by = x1 - 46, y0 + 26
    for k in range(8):
        ang = k * math.pi / 4
        d.line([(bx, by), (bx + 15 * math.cos(ang), by + 15 * math.sin(ang))],
               fill=WHITE, width=2)
    d.ellipse([bx - 4, by - 4, bx + 4, by + 4], fill=GOLD)
    d.rectangle([x0 + 8, y1 - 24, x0 + 96, y1 - 6], fill=RED)
    d.text((x0 + 14, y1 - 21), "2 DEAD", font=font(SANS_B, 11), fill=WHITE)


def scene_gaza(d, x0, y0, x1, y1):
    """Gaza at dusk: skyline, smoke columns, a flash of fire."""
    d.rectangle([x0, y0, x1, y1], fill=(58, 46, 44))
    # buildings
    for bx, bh in ((8, 46), (40, 64), (76, 40), (112, 72), (152, 52),
                   (190, 60), (228, 44), (264, 58)):
        d.rectangle([x0 + bx, y1 - bh, x0 + bx + 28, y1], fill=(30, 28, 30))
        for wy in range(y1 - bh + 8, y1 - 8, 14):
            d.rectangle([x0 + bx + 6, wy, x0 + bx + 12, wy + 6],
                        fill=(240, 196, 70))
    # smoke columns
    for sx, sy, sr in ((x0 + 90, y0 + 26, 22), (x0 + 200, y0 + 16, 28),
                       (x0 + 262, y0 + 34, 16)):
        d.ellipse([sx - sr, sy - sr // 2, sx + sr, sy + sr // 2],
                  fill=(96, 90, 88))
    # flash
    cx, cy = x0 + 150, y0 + 52
    for r, col in ((30, (226, 88, 26)), (20, (240, 150, 40)),
                   (11, (250, 210, 90))):
        pts = []
        for k in range(12):
            ang = k * math.pi / 6
            rr = r if k % 2 == 0 else r * 0.55
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        d.polygon(pts, fill=col)
    d.rectangle([x0 + 8, y1 - 24, x0 + 96, y1 - 6], fill=RED)
    d.text((x0 + 14, y1 - 21), "10 DEAD", font=font(SANS_B, 11), fill=WHITE)


def scene_storm(d, x0, y0, x1, y1):
    """Storm over the US East Coast: dark clouds, rain, lightning."""
    d.rectangle([x0, y0, x1, y1], fill=(52, 62, 84))
    rng = random.Random(1127)
    for _ in range(70):  # rain streaks
        rx = rng.randint(x0 + 4, x1 - 12)
        ry = rng.randint(y0 + 4, y1 - 20)
        d.line([(rx, ry), (rx - 5, ry + 11)], fill=(170, 190, 215), width=2)
    # clouds
    for cx, cy, cr in ((x0 + 70, y0 + 22, 34), (x0 + 170, y0 + 14, 42),
                       (x0 + 260, y0 + 28, 30)):
        d.ellipse([cx - cr, cy - cr // 2, cx + cr, cy + cr // 2],
                  fill=(96, 102, 120))
    # lightning bolt
    lx = x0 + 200
    d.polygon([(lx, y0 + 40), (lx - 12, y0 + 70), (lx - 2, y0 + 70),
               (lx - 16, y0 + 96), (lx + 4, y0 + 62), (lx - 6, y0 + 62),
               (lx + 8, y0 + 40)], fill=GOLD)
    # skyline, dark
    for bx, bh in ((6, 40), (34, 58), (66, 34), (96, 66), (132, 46),
                   (164, 54), (198, 38), (228, 52), (258, 42)):
        d.rectangle([x0 + bx, y1 - bh, x0 + bx + 24, y1], fill=(30, 36, 50))
    d.rectangle([x0 + 8, y1 - 24, x0 + 132, y1 - 6], fill=RED)
    d.text((x0 + 14, y1 - 21), "800,000 DARK", font=font(SANS_B, 11),
           fill=WHITE)


def scene_chess(d, x0, y0, x1, y1):
    """A chessboard with two kings facing off."""
    d.rectangle([x0, y0, x1, y1], fill=(238, 232, 218))
    sq = 14
    bx = x0 + ((x1 - x0) - sq * 8) // 2
    by = y1 - sq * 4
    for r in range(4):
        for c in range(8):
            if (r + c) % 2 == 0:
                d.rectangle([bx + c * sq, by + r * sq,
                             bx + (c + 1) * sq, by + (r + 1) * sq],
                            fill=(120, 84, 52))
    base = by + sq * 3

    def king(kx, fill, outline=None):
        d.polygon([(kx + 3, base), (kx + 7, base - 20), (kx + 11, base)],
                  fill=fill, outline=outline)
        d.rectangle([kx + 1, base, kx + 13, base + 3], fill=fill,
                    outline=outline)
        d.line([(kx + 7, base - 26), (kx + 7, base - 20)], fill=fill, width=2)
        d.line([(kx + 4, base - 23), (kx + 10, base - 23)], fill=fill,
               width=2)

    king(bx + sq * 3, INK)
    king(bx + sq * 5, WHITE, outline=INK)
    d.rectangle([x1 - 52, y0 + 5, x1 - 6, y0 + 20], fill=INK)
    d.text((x1 - 45, y0 + 7), "GAME 3", font=font(SANS_B, 9), fill=WHITE)


def scene_ibiza(d, x0, y0, x1, y1):
    """A capsized tanker: hull up, sea, slick, rescue boat."""
    d.rectangle([x0, y0, x1, y1], fill=(168, 205, 225))
    d.rectangle([x0, y1 - 34, x1, y1], fill=(44, 92, 150))  # sea
    for wx in range(x0 + 6, x1 - 20, 26):
        d.arc([wx, y1 - 32, wx + 20, y1 - 20], 0, 180, fill=(170, 210, 235),
              width=2)
    # capsized hull: rounded top above the waterline
    hx, hy = x0 + (x1 - x0) // 2, y1 - 30
    d.pieslice([hx - 44, hy - 22, hx + 44, hy + 12], 180, 360,
               fill=(120, 30, 24))
    d.rectangle([hx - 44, hy - 4, hx + 44, hy], fill=(120, 30, 24))
    d.rectangle([hx - 6, hy - 24, hx + 6, hy - 20], fill=(60, 60, 60))
    # oil slick
    d.ellipse([hx - 60, y1 - 10, hx + 60, y1 - 2], fill=(40, 36, 60))
    # rescue boat
    bx = x1 - 46
    d.polygon([(bx, y1 - 22), (bx + 34, y1 - 22), (bx + 28, y1 - 12),
               (bx + 6, y1 - 12)], fill=(240, 150, 40))
    d.rectangle([bx + 12, y1 - 30, bx + 22, y1 - 22], fill=WHITE)
    d.text((x1 - 48, y0 + 5), "7,000 t", font=font(SANS_B, 10), fill=INK)


def scene_migration(d, x0, y0, x1, y1):
    """Big Ben and a falling bar chart."""
    d.rectangle([x0, y0, x1, y1], fill=(214, 226, 236))
    # Big Ben
    tx, ty = x0 + 14, y1 - 8
    d.rectangle([tx, ty - 40, tx + 16, ty], fill=(90, 84, 72))
    d.polygon([(tx - 3, ty - 40), (tx + 8, ty - 46), (tx + 19, ty - 40)],
              fill=(70, 64, 54))
    d.ellipse([tx + 3, ty - 36, tx + 13, ty - 26], fill=WHITE)
    d.line([(tx + 8, ty - 36), (tx + 8, ty - 28)], fill=INK, width=1)
    d.line([(tx + 8, ty - 31), (tx + 12, ty - 31)], fill=INK, width=1)
    # falling bars
    bars = [34, 28, 22, 15]
    for i, bh in enumerate(bars):
        bx = x0 + 52 + i * 30
        d.rectangle([bx, y1 - 8 - bh, bx + 20, y1 - 8], fill=BLUE)
    d.line([(x0 + 48, y1 - 44), (x1 - 12, y1 - 20)], fill=RED, width=2)
    d.text((x0 + 52, y0 + 5), "LOWEST SINCE 1997", font=font(SANS_B, 9),
           fill=INK)


def scene_depardieu(d, x0, y0, x1, y1):
    """Courthouse columns and a judge's gavel."""
    d.rectangle([x0, y0, x1, y1], fill=(232, 226, 210))
    d.polygon([(x0 + 12, y0 + 16), ((x0 + x1) // 2, y0 + 4), (x1 - 12, y0 + 16)],
              fill=(150, 140, 120))
    d.rectangle([x0 + 8, y0 + 16, x1 - 8, y0 + 21], fill=(150, 140, 120))
    for cx in range(x0 + 22, x1 - 20, 28):
        d.rectangle([cx, y0 + 25, cx + 9, y1 - 24], fill=(205, 198, 182))
    d.rectangle([x0 + 8, y1 - 22, x1 - 8, y1 - 17], fill=(150, 140, 120))
    gx, gy = x0 + (x1 - x0) // 2, y1 - 42  # gavel, struck diagonally
    d.line([(gx - 22, gy + 10), (gx + 16, gy - 16)], fill=(110, 72, 32),
           width=5)
    d.rectangle([gx + 8, gy - 26, gx + 28, gy - 10], fill=(140, 94, 44))
    d.rectangle([gx + 8, gy - 26, gx + 28, gy - 10], outline=INK, width=1)
    d.rectangle([gx - 34, y1 - 15, gx + 18, y1 - 10], fill=(110, 72, 32))
    d.rectangle([x1 - 56, y0 + 26, x1 - 6, y0 + 42], fill=RED)
    d.text((x1 - 50, y0 + 29), "TRIAL", font=font(SANS_B, 9), fill=WHITE)


def scene_gdp(d, x0, y0, x1, y1):
    """A chart line jumping to 4.3% with a magnifier."""
    d.rectangle([x0, y0, x1, y1], fill=(16, 24, 40))
    for gy in range(y0 + 12, y1 - 10, 14):
        d.line([(x0 + 5, gy), (x1 - 5, gy)], fill=(38, 52, 78), width=1)
    line_y = y0 + 22
    d.line([(x0 + 5, line_y), (x1 - 5, line_y)], fill=GOLD, width=2)
    d.text((x0 + 34, line_y - 12), "4.3%", font=font(SANS_B, 10), fill=GOLD)
    pts = [(x0 + 9, y1 - 14), (x0 + 46, y1 - 22), (x0 + 84, y1 - 16),
           (x0 + 122, y1 - 32), (x0 + 158, y1 - 38), (x1 - 10, line_y - 8)]
    d.line(pts, fill=(80, 220, 120), width=3)
    lx, ly = pts[-1]
    d.polygon([(lx, ly), (lx - 10, ly - 1), (lx - 4, ly + 7)],
              fill=(80, 220, 120))
    d.ellipse([lx - 11, ly - 3, lx - 5, ly + 3], fill=WHITE)


def scene_spacex(d, x0, y0, x1, y1):
    """A rocket rising past stars, two shares as gold coins."""
    d.rectangle([x0, y0, x1, y1], fill=(8, 10, 28))
    rng = random.Random(2026)
    for _ in range(24):
        sx = rng.randint(x0 + 3, x1 - 3)
        sy = rng.randint(y0 + 3, y1 - 3)
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE)
    cx = x0 + (x1 - x0) // 2 - 20
    cy = y0 + 22
    d.polygon([(cx, cy - 14), (cx - 8, cy + 2), (cx + 8, cy + 2)], fill=RED)
    d.rectangle([cx - 8, cy + 2, cx + 8, cy + 22], fill=(225, 228, 235))
    d.polygon([(cx - 8, cy + 14), (cx - 16, cy + 26), (cx - 8, cy + 22)],
              fill=RED)
    d.polygon([(cx + 8, cy + 14), (cx + 16, cy + 26), (cx + 8, cy + 22)],
              fill=RED)
    d.polygon([(cx - 5, cy + 22), (cx + 5, cy + 22), (cx, cy + 30)],
              fill=(240, 150, 40))
    for i, ox in enumerate((x1 - 52, x1 - 26)):  # two gold coins
        d.ellipse([ox - 10, y1 - 26, ox + 10, y1 - 6], fill=GOLD,
                  outline=AMBER, width=2)
        d.text((ox - 4, y1 - 22), "2", font=font(SANS_B, 11), fill=INK)
    d.text((x0 + 6, y1 - 18), "2 SHARES EACH", font=font(SANS_B, 8),
           fill=WHITE)


def scene_zelenskiy(d, x0, y0, x1, y1):
    """Kyiv skyline at night, air-defence tracers going up."""
    d.rectangle([x0, y0, x1, y1], fill=(12, 16, 34))
    rng = random.Random(1027)
    for _ in range(24):
        sx = rng.randint(x0 + 3, x1 - 3)
        sy = rng.randint(y0 + 3, y1 - 40)
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE)
    for bx, bh in ((6, 26), (30, 40), (58, 30), (86, 48), (118, 36),
                   (148, 44)):
        d.rectangle([x0 + bx, y1 - bh, x0 + bx + 20, y1], fill=(26, 32, 52))
        for wy in range(y1 - bh + 6, y1 - 6, 12):
            d.rectangle([x0 + bx + 5, wy, x0 + bx + 9, wy + 4],
                        fill=(240, 196, 70))
    for sx in (x0 + 40, x0 + 110, x0 + 160):  # tracers
        d.line([(sx, y1 - 8), (sx + 14, y0 + 10)], fill=GOLD, width=2)
        d.ellipse([sx + 11, y0 + 7, sx + 17, y0 + 13], fill=WHITE)
    d.rectangle([x1 - 84, y0 + 5, x1 - 6, y0 + 19], fill=RED)
    d.text((x1 - 79, y0 + 7), "WARNING", font=font(SANS_B, 8), fill=WHITE)


def scene_laser(d, x0, y0, x1, y1):
    """A laser beam from a ground unit zapping a drone mid-air."""
    d.rectangle([x0, y0, x1, y1], fill=(8, 10, 28))
    rng = random.Random(1127)
    for _ in range(22):
        sx = rng.randint(x0 + 3, x1 - 3)
        sy = rng.randint(y0 + 3, y1 - 3)
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE)
    # ground laser unit
    ux, uy = x0 + 30, y1 - 14
    d.rectangle([ux - 14, uy - 12, ux + 14, uy], fill=(90, 100, 120))
    d.polygon([(ux - 4, uy - 12), (ux + 4, uy - 12), (ux + 8, uy - 22),
               (ux, uy - 22)], fill=(120, 130, 150))
    # drone
    dx, dy = x1 - 44, y0 + 18
    d.rectangle([dx - 18, dy - 4, dx + 18, dy + 4], fill=(150, 158, 168))
    for rx in (dx - 22, dx + 22):
        d.ellipse([rx - 6, dy - 6, rx + 6, dy + 6], outline=GOLD, width=2)
    # beam
    d.line([(ux + 4, uy - 22), (dx - 14, dy)], fill=(80, 220, 120), width=3)
    d.line([(ux + 4, uy - 22), (dx - 14, dy)], fill=WHITE, width=1)
    # burst at impact
    for k in range(8):
        ang = k * math.pi / 4
        d.line([(dx, dy), (dx + 10 * math.cos(ang), dy + 10 * math.sin(ang))],
               fill=GOLD, width=2)
    d.text((x0 + 6, y1 - 16), "'BLYSK'", font=font(SANS_B, 9), fill=WHITE)


def scene_stocks(d, x0, y0, x1, y1):
    """A rising chart over the STOXX line."""
    d.rectangle([x0, y0, x1, y1], fill=(238, 232, 218))
    for gy in range(y0 + 10, y1 - 8, 12):
        d.line([(x0 + 5, gy), (x1 - 5, gy)], fill=(215, 208, 192), width=1)
    pts = [(x0 + 8, y1 - 14), (x0 + 44, y1 - 26), (x0 + 80, y1 - 20),
           (x0 + 116, y1 - 38), (x0 + 150, y1 - 44), (x1 - 8, y0 + 12)]
    d.line(pts, fill=GREEN, width=3)
    lx, ly = pts[-1]
    d.polygon([(lx, ly), (lx - 10, ly - 1), (lx - 4, ly + 7)], fill=GREEN)
    d.text((x1 - 44, y0 + 6), "+1.8%", font=font(SANS_B, 11), fill=GREEN)
    d.text((x0 + 8, y1 - 16), "STOXX 600", font=font(SANS_B, 8), fill=MUTED)


def scene_nz(d, x0, y0, x1, y1):
    """A ballot box with a ballot going in, black fern tag."""
    d.rectangle([x0, y0, x1, y1], fill=(240, 226, 190))
    bx, by = x0 + (x1 - x0) // 2, y1 - 46
    d.rectangle([bx - 34, by, bx + 34, by + 34], fill=(178, 34, 28))
    d.rectangle([bx - 34, by, bx + 34, by + 6], fill=(150, 26, 22))
    d.rectangle([bx - 17, by + 2, bx + 17, by + 5], fill=INK)
    d.rectangle([bx - 11, by - 22, bx + 11, by + 4], fill=WHITE, outline=INK,
                width=1)
    d.ellipse([bx - 5, by - 15, bx + 5, by - 5], outline=RED, width=2)
    d.line([(bx - 3, by - 10), (bx + 4, by - 13)], fill=RED, width=2)
    d.rectangle([x1 - 62, y0 + 5, x1 - 6, y0 + 34], fill=INK)
    d.text((x1 - 56, y0 + 8), "FINAL", font=font(SANS_B, 9), fill=WHITE)
    d.text((x1 - 54, y0 + 20), "COUNT", font=font(SANS_B, 9), fill=WHITE)


ARTS = {
    "drones": scene_drones, "gaza": scene_gaza, "storm": scene_storm,
    "chess": scene_chess, "ibiza": scene_ibiza,
    "migration": scene_migration, "depardieu": scene_depardieu,
    "gdp": scene_gdp, "spacex": scene_spacex, "zelenskiy": scene_zelenskiy,
    "laser": scene_laser, "stocks": scene_stocks, "nz": scene_nz,
}


def pin_badge(d, cx, cy, num, r=10):
    """Numbered map pin: red disc, white ring, white number."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=WHITE, width=2)
    t = str(num)
    f = font(SANS_B, 11 if num < 10 else 9)
    d.text((cx - d.textlength(t, font=f) / 2, cy - (6 if num < 10 else 5)),
           t, font=f, fill=WHITE)


def draw_map(d, x0, y0, x1, y1):
    """Dot world map from MAP_GRID with numbered pins for the 13 scenes."""
    rows, cols = len(MAP_GRID), len(MAP_GRID[0])
    cell = min((x1 - x0) / cols, (y1 - y0) / rows)
    ox = x0 + ((x1 - x0) - cell * cols) / 2
    oy = y0 + ((y1 - y0) - cell * rows) / 2
    r = max(2, int(cell * 0.32))
    for ri, row in enumerate(MAP_GRID):
        for ci, ch in enumerate(row):
            if ch == "#":
                cx = ox + ci * cell + cell / 2
                cy = oy + ri * cell + cell / 2
                d.ellipse([cx - r, cy - r, cx + r, cy + r],
                          fill=(104, 116, 128))
    for num, (fx, fy) in PINS.items():
        pin_badge(d, ox + fx * cell * cols, oy + fy * cell * rows, num, r=8)


# ------------------------------------------------------------------- render
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 16

    # masthead
    d.text((mx, 8), "THE WORLD IN ONE PAGE", font=font(SERIF, 36), fill=INK)
    d.line([(mx, 52), (W - mx, 52)], fill=INK, width=2)
    d.line([(mx, 56), (W - mx, 56)], fill=INK, width=1)
    sub_f = font(SANS_B, 11)
    d.text((mx, 62), "FRIDAY, 27 NOVEMBER 2026", font=sub_f, fill=RED)
    right = "35 STORIES  •  9 REGIONS  •  13 SCENES DRAWN IN CODE"
    d.text((W - mx - d.textlength(right, font=sub_f), 62), right,
           font=sub_f, fill=INK)

    # stat strip
    d.rectangle([mx, 82, W - mx, 104], fill=DARK)
    st_f = font(SANS_B, 9)
    assert d.textlength(STATS, font=st_f) <= W - 2 * mx - 16, "stats too long"
    d.text((mx + 8, 90), STATS, font=st_f, fill=WHITE)

    # UTC timeline strip
    tl0, tl1 = 110, 146
    d.rectangle([mx, tl0, W - mx, tl1], outline=RULE, width=1)
    d.text((mx + 8, tl0 + 4), "THE DAY IN UTC", font=font(SANS_B, 9),
           fill=INK)
    d.text((mx + 8, tl0 + 17), "(ORDER APPROX.)", font=font(SANS, 7),
           fill=MUTED)
    seg_w = (W - 2 * mx - 96) // 4
    for i, (when, what) in enumerate(TIMELINE):
        sx = mx + 96 + i * seg_w
        if i:
            d.line([(sx - 6, tl0 + 4), (sx - 6, tl1 - 4)], fill=FAINT, width=1)
        d.text((sx, tl0 + 4), when, font=font(SANS_B, 9), fill=RED)
        draw_wrapped(d, sx, tl0 + 17, what, font(SANS, 8), seg_w - 12,
                     fill=MUTED, leading=10, max_lines=2)

    # heroes
    hy0, hy1 = 150, 348
    hw = (W - 2 * mx - 2 * 10) // 3
    for i, hero in enumerate(HEROES):
        x0 = mx + i * (hw + 10)
        x1 = x0 + hw
        d.rectangle([x0, hy0, x1, hy1], outline=RULE, width=1)
        d.line([(x0, hy0), (x1, hy0)], fill=INK, width=2)
        ARTS[hero["art"]](d, x0 + 1, hy0 + 1, x1 - 1, hy0 + 94)
        pin_badge(d, x0 + 15, hy0 + 15, hero["pin"])
        sure_dot(d, x1 - 17, hy0 + 101, hero["sure"])
        d.text((x0 + 8, hy0 + 99), hero["kicker"], font=font(SANS_B, 9),
               fill=RED)
        y = draw_wrapped(d, x0 + 8, hy0 + 113, hero["head"],
                         font(SANS_B, 13), hw - 16, leading=15, max_lines=2)
        y = draw_wrapped(d, x0 + 8, y + 3, hero["deck"], font(SANS, 9),
                         hw - 16, leading=11, max_lines=3)
        d.text((x0 + 8, y + 3), "WHY IT MATTERS - ", font=font(SANS_B, 8),
               fill=RED)
        wx = x0 + 8 + d.textlength("WHY IT MATTERS - ", font=font(SANS_B, 8))
        draw_wrapped(d, wx, y + 3, hero["why"], font(SERIF_R, 9),
                     x1 - wx - 6, leading=11, max_lines=2)

    # mid cards: two rows of five
    mw = (W - 2 * mx - 4 * 9) // 5
    for row in range(2):
        my0 = 356 + row * 100
        for col in range(5):
            mid = MIDS[row * 5 + col]
            x0 = mx + col * (mw + 9)
            x1 = x0 + mw
            d.rectangle([x0, my0, x1, my0 + 96], outline=RULE, width=1)
            d.line([(x0, my0), (x1, my0)], fill=INK, width=2)
            ARTS[mid["art"]](d, x0 + 1, my0 + 1, x1 - 1, my0 + 54)
            pin_badge(d, x0 + 12, my0 + 12, mid["pin"], r=8)
            sure_dot(d, x1 - 15, my0 + 44, mid["sure"])
            y = draw_wrapped(d, x0 + 6, my0 + 58, mid["head"],
                             font(SANS_B, 9), mw - 12, leading=11,
                             max_lines=2)
            draw_wrapped(d, x0 + 6, y + 1, mid["deck"], font(SANS, 7.5),
                         mw - 12, fill=MUTED, leading=9.5, max_lines=2)

    # bottom band header
    d.line([(mx, 560), (W - mx, 560)], fill=INK, width=2)
    d.text((mx, 566), "THE DAY BY REGION - AND WHERE IT HAPPENED",
           font=font(SANS_B, 10), fill=INK)
    d.text((W - mx - d.textlength("PINS MATCH THE 13 SCENES ABOVE",
                                  font=font(SANS, 8)), 567),
           "PINS MATCH THE 13 SCENES ABOVE", font=font(SANS, 8), fill=MUTED)

    # left column: map, date check, legend
    lx1 = mx + 316
    d.text((mx, 588), "WHERE IT HAPPENED", font=font(SANS_B, 9), fill=INK)
    draw_map(d, mx, 602, lx1, 766)
    d.rectangle([mx, 774, lx1, 872], outline=INK, width=2)
    d.text((mx + 8, 780), "DATE CHECK - FRIDAY 27 NOVEMBER 2026",
           font=font(SANS_B, 9), fill=RED)
    yy = 798
    for line in DATE_CHECKS:
        assert d.textlength(line, font=font(SANS, 8)) <= 300, line
        d.text((mx + 8, yy), line, font=font(SANS, 8), fill=INK)
        yy += 13
    d.rectangle([mx, 880, lx1, 986], outline=RULE, width=1)
    d.text((mx + 8, 886), "HOW SURE ARE WE?", font=font(SANS_B, 9),
           fill=INK)
    for j, (kind, gloss) in enumerate((
            ("OFFICIAL", "announced by authorities"),
            ("REPORTED", "by news agencies on the ground"),
            ("CLAIM", "one side's account, unconfirmed"))):
        ly = 904 + j * 18
        sure_dot(d, mx + 8, ly + 1, kind)
        d.text((mx + 22, ly), kind, font=font(SANS_B, 8), fill=INK)
        kw = d.textlength(kind, font=font(SANS_B, 8))
        d.text((mx + 27 + kw, ly), "- " + gloss, font=font(SANS, 8),
               fill=MUTED)

    # right: region briefs in three columns
    cols = [[0, 1, 2], [3, 4], [5, 6, 7, 8]]
    cw = (W - mx - (lx1 + 12) - 2 * 10) // 3
    f_head, f_deck = font(SANS_B, 8.5), font(SANS, 7.5)
    for ci, region_ids in enumerate(cols):
        x0 = lx1 + 12 + ci * (cw + 10)
        x1 = x0 + cw
        y = 588
        for rid in region_ids:
            name, color, stories = REGIONS[rid]
            d.rectangle([x0, y, x1, y + 16], fill=color)
            d.text((x0 + 6, y + 3), name, font=font(SANS_B, 9), fill=WHITE)
            y += 19
            for head, deck in stories:
                assert d.textlength(deck, font=f_deck) <= cw - 4, deck
                y = draw_wrapped(d, x0 + 2, y, head, f_head, cw - 4,
                                 leading=10, max_lines=2)
                y = draw_wrapped(d, x0 + 2, y, deck, f_deck, cw - 4,
                                 fill=MUTED, leading=9, max_lines=1)
                y += 4
            y += 3
        if ci == 2:  # by-the-numbers box fills the third column
            y += 2
            d.rectangle([x0, y, x1, 986], outline=INK, width=2)
            d.text((x0 + 8, y + 5), "THE DAY BY THE NUMBERS",
                   font=font(SANS_B, 9), fill=RED)
            ny = y + 22
            cell_w = (cw - 16) // 2
            row_h = (986 - ny - 4) // 3
            for i, (num, label) in enumerate(NUMBERS):
                cx0 = x0 + 8 + (i % 2) * cell_w
                cy0 = ny + (i // 2) * row_h
                d.text((cx0, cy0), num, font=font(SANS_B, 11), fill=INK)
                draw_wrapped(d, cx0, cy0 + 13, label, font(SANS, 6.5),
                             cell_w - 6, fill=MUTED, leading=8, max_lines=1)

    # footer
    d.line([(mx, 994), (W - mx, 994)], fill=INK, width=2)
    foot = ("Sources: Reuters, AP, BBC, NYT, The Guardian, Italy's foreign "
            "ministry, Kuwait's defence ministry  •  Drawn entirely in "
            "code  •  Entry for make.fun news-image-20261127")
    d.text((mx, 1000), foot, font=font(SANS, 7.5), fill=MUTED)
    tail = "THE WHOLE DAY, ONE PAGE"
    d.text((W - mx - d.textlength(tail, font=font(SANS_B, 7.5)), 1000),
           tail, font=font(SANS_B, 7.5), fill=INK)

    img.save(OUT, format="PNG")
    return OUT


if __name__ == "__main__":
    path = render()
    size = os.path.getsize(path)
    total = len(HEROES) + len(MIDS) + sum(len(s) for _, _, s in REGIONS)
    print(f"wrote {path} ({size} bytes)")
    print(f"stories on page: {total}")
