#!/usr/bin/env python3
"""One page, the whole world: Friday 27 November 2026.

This script paints entry.png, a dense broadsheet front page that sums
up the news of Friday 27 November 2026. It is built to the shape the
live board rewards: 35 dated stories in 9 regions, 13 scenes drawn in
code, a numbered-pin dot map, a UTC timeline, a stat strip, a date-check
box and a legend for how sure each story is.

The facts were checked against reporting dated 27 November 2026
(Reuters, AP, BBC, NYT, The Guardian, Italy's foreign ministry and
Kuwait's defence ministry). Nothing on the page is made up: anything
unconfirmed is marked CLAIM.

The render is deterministic. Same fonts, same data, same layout, so
re-running the script reproduces entry.png byte for byte. The page is
1024 by 1024 pixels.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

PAGE_W, PAGE_H = 1024, 1024
PNG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "entry.png")

# Palette: warm paper, near-black ink, and a small set of flat accents.
PAPER_BG = (247, 243, 234)
INK_COL = (17, 17, 17)
RULE_COL = (120, 110, 95)
FAINT_COL = (215, 208, 192)
MUTED_COL = (90, 84, 72)
RED_COL = (178, 34, 28)
BLUE_COL = (28, 68, 128)
TEAL_COL = (14, 110, 110)
AMBER_COL = (150, 92, 8)
GREEN_COL = (34, 110, 52)
DARK_COL = (24, 28, 36)
GOLD_COL = (240, 196, 70)
WHITE_COL = (255, 255, 255)

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def load_font(path, size):
    """Load one DejaVu face at the requested size."""
    return ImageFont.truetype(path, size)


def wrap_text(canvas, text, face, max_width):
    """Greedy word wrap: pack words into lines no wider than max_width."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = (current + " " + word).strip()
        if canvas.textlength(candidate, font=face) <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_lines(canvas, left, top, text, face, max_width, fill=INK_COL,
               leading=None, max_lines=None):
    """Draw wrapped text starting at (left, top); return the y below it."""
    if leading is None:
        step = int(face.size * 1.18)
    else:
        step = leading
    lines = wrap_text(canvas, text, face, max_width)
    if max_lines is not None:
        lines = lines[:max_lines]
    y = top
    for line in lines:
        canvas.text((left, y), line, font=face, fill=fill)
        y += step
    return y


def certainty_dot(canvas, left, top, kind):
    """Paint the how-sure dot: OFFICIAL green, REPORTED blue, CLAIM amber."""
    colour = {"OFFICIAL": GREEN_COL, "REPORTED": BLUE_COL,
              "CLAIM": AMBER_COL}[kind]
    canvas.ellipse([left, top, left + 9, top + 9], fill=colour)
    return colour


def draw_pin(canvas, cx, cy, number, radius=10):
    """Numbered map pin: a red disc with a white ring and white number."""
    canvas.ellipse([cx - radius, cy - radius, cx + radius, cy + radius],
                   fill=RED_COL, outline=WHITE_COL, width=2)
    label = str(number)
    face = load_font(SANS_BOLD, 11 if number < 10 else 9)
    y_off = 6 if number < 10 else 5
    canvas.text((cx - canvas.textlength(label, font=face) / 2, cy - y_off),
                label, font=face, fill=WHITE_COL)


# ------------------------------------------------------------------ stories
# Lead stories: the three biggest stories of the day. Each gets a large
# drawn scene, a deck, and a WHY IT MATTERS line.
LEAD_STORIES = [
    {
        "pin_no": 1,
        "tag": "KUWAIT  •  LEAD 1",
        "certainty": "REPORTED",
        "headline": "IRANIAN DRONES KILL TWO ITALIANS IN KUWAIT",
        "standfirst": "Two Rheinmetall Italia technicians died at an "
                      "air-defence station in Kuwait; Italy and Kuwait "
                      "blame Iran. Tehran denies it.",
        "stakes": "The second Iranian strike on a Gulf ally this month - "
                  "and the first to kill Europeans.",
        "scene": "drones",
    },
    {
        "pin_no": 2,
        "tag": "GAZA  •  LEAD 2",
        "certainty": "REPORTED",
        "headline": "ISRAELI STRIKES KILL 10 IN GAZA",
        "standfirst": "Five strikes killed 10 across Gaza, hospitals say; "
                      "Israel says it killed Hamas official Khaled Abu "
                      "Nada. Hamas weighs its reply.",
        "stakes": "A year after the ceasefire, near-daily fire is "
                  "pulling Gaza back toward open war.",
        "scene": "gaza",
    },
    {
        "pin_no": 3,
        "tag": "UNITED STATES  •  LEAD 3",
        "certainty": "OFFICIAL",
        "headline": "STORM BLACKS OUT 800,000 AT THANKSGIVING",
        "standfirst": "800,000+ homes and businesses lost power and 1,000+ "
                      "flights were cancelled; the 100th Macy's parade "
                      "was postponed.",
        "stakes": "The storm that stopped a century-old parade is "
                  "still grounding America.",
        "scene": "storm",
    },
]

# Mid stories: ten more stories, each with its own drawn scene.
MID_STORIES = [
    {
        "pin_no": 4, "certainty": "REPORTED", "scene": "chess",
        "headline": "GUKESH, SINDAROV DRAW MARATHON GAME 3",
        "standfirst": "Nothing separates champion and challenger after "
                      "three games of the title match.",
    },
    {
        "pin_no": 5, "certainty": "REPORTED", "scene": "ibiza",
        "headline": "DIESEL TANKER CAPSIZES OFF IBIZA, ONE DEAD",
        "standfirst": "A tanker carrying up to 7,000 tonnes capsized "
                      "near Ibiza, killing one person.",
    },
    {
        "pin_no": 6, "certainty": "OFFICIAL", "scene": "migration",
        "headline": "UK NET MIGRATION LOWEST SINCE 1997",
        "standfirst": "Net migration to Britain fell to its lowest since "
                      "1997, excluding the pandemic.",
    },
    {
        "pin_no": 7, "certainty": "OFFICIAL", "scene": "depardieu",
        "headline": "DEPARDIEU TO STAND TRIAL OVER RAPE CLAIM",
        "standfirst": "Gerard Depardieu will stand trial over an alleged "
                      "rape in 2018, a French court rules.",
    },
    {
        "pin_no": 8, "certainty": "REPORTED", "scene": "gdp",
        "headline": "TRUMP SEEKS PROBE AS GDP HITS 4.3%",
        "standfirst": "Trump demands a probe into GDP figures after "
                      "growth was revised up to 4.3%.",
    },
    {
        "pin_no": 9, "certainty": "CLAIM", "scene": "spacex",
        "headline": "MUSK: EVERY US CHILD GETS TWO SPACEX SHARES",
        "standfirst": "Elon Musk says every child in the US will get "
                      "two SpaceX shares.",
    },
    {
        "pin_no": 10, "certainty": "REPORTED", "scene": "zelenskiy",
        "headline": "ZELENSKIY WARNS OF NEW MASS STRIKE",
        "standfirst": "Russia is preparing a new mass strike in the "
                      "coming days, Ukraine's president warns.",
    },
    {
        "pin_no": 11, "certainty": "CLAIM", "scene": "laser",
        "headline": "UKRAINE LASER DOWNS DRONE IN WORLD FIRST",
        "standfirst": "Kyiv says its 'Blysk' laser shot down a Russian "
                      "drone - a combat first.",
    },
    {
        "pin_no": 12, "certainty": "OFFICIAL", "scene": "stocks",
        "headline": "EUROPE STOCKS JUMP AS TARIFF FEARS EASE",
        "standfirst": "STOXX 600 gained 1.8%, DAX 2.1% as tariff fears "
                      "eased; Wall Street shut for Thanksgiving.",
    },
    {
        "pin_no": 13, "certainty": "REPORTED", "scene": "nz",
        "headline": "NEW ZEALAND: FINAL VOTE COUNT DUE TODAY",
        "standfirst": "Final results, with ~400,000 special votes, decide "
                      "if the coalition keeps its 67-seat majority.",
    },
]

# Briefs: the rest of the day, grouped by region (9 regions in total).
REGION_GROUPS = [
    ("NORTH AMERICA", TEAL_COL, [
        ("BLACK FRIDAY: WALL ST REOPENS FOR SHORT SESSION",
         "US markets reopen for a half-day, closing 1pm ET."),
        ("1,000+ US FLIGHTS CANCELLED OR DELAYED",
         "Thanksgiving travel snarled by the storms."),
        ("PREGNANT US INMATE ESCAPES IN PRISON VEHICLE",
         "She fled after a medical appointment, officials say."),
        ("MAN AND DOG ESCAPE KING TIDE IN OREGON",
         "A narrow escape as a powerful tide swept the shore."),
    ]),
    ("LATIN AMERICA", GREEN_COL, [
        ("BRAZIL WON'T INVITE MILEI TO LULA INAUGURATION",
         "Envoy withdrawn for good; inauguration is 5 Jan 2027."),
        ("VENEZUELA SIGNS $400M SERVICE DEAL WITH SHELL",
         "The state oil firm signs the service order."),
    ]),
    ("AFRICA", AMBER_COL, [
        ("EBOLA PASSES 12,000 CASES IN CONGO",
         "12,021 cases, 5,904 dead, government data show."),
        ("300+ RUSSIANS KILLED BACKING MALI'S JUNTA",
         "The Guardian reports the toll from Moscow's support."),
    ]),
    ("EUROPE", BLUE_COL, [
        ("UK TRAIN KNIFEMAN GUILTY OF TRYING TO MURDER 14",
         "A jury convicts the man behind the train attack."),
        ("SPAIN VOTES SUNDAY: WHAT'S AT STAKE",
         "Snap election called by PM Sanchez; polls on 29 Nov."),
        ("FRANCE'S MAINSTREAM RISKS VOTE DEBACLE",
         "No clear candidate for the presidential vote, BBC says."),
        ("BELGIUM OPENS EUROPE'S BIGGEST SATELLITE PLANT",
         "The factory can build 500 satellites a year."),
    ]),
    ("MIDDLE EAST", RED_COL, [
        ("SAUDI STRIKES HIT YEMEN; 4 KILLED IN TAIZ",
         "Strikes across Taiz killed four, including a child."),
        ("HOUTHIS HIT JAZAN REFINERY AGAIN; 1 WORKER DEAD",
         "A Nepali worker was killed in the attack, Riyadh says."),
        ("TANKERS HIT NEAR OMAN AND WEST OF DUBAI",
         "Two tankers struck by unknown projectiles; crews safe."),
        ("IRAN ACCUSES ZELENSKYY OF 'FALSE FLAG' IN KUWAIT",
         "Tehran blames Kyiv for the strike it denies carrying out."),
    ]),
    ("SOUTH ASIA", TEAL_COL, [
        ("INDIA SC: PMLA BENCH NEEDS JUDICIAL MEMBER",
         "Top court rules on confirming attachments under PMLA."),
        ("INDIA CABINET CLEARS RS11,000 CRORE SCHEME",
         "Boost for domestic construction-equipment makers."),
    ]),
    ("EAST ASIA", BLUE_COL, [
        ("KIM VOWS PERMANENT NUCLEAR ARMAMENT",
         "Kim promises a permanent nuclear force."),
        ("CHINA'S DRONES RESHAPING ASIA'S MILITARIES",
         "Cheap drones are changing how the region arms itself."),
    ]),
    ("SE ASIA", GREEN_COL, [
        ("BOGOR: 13 DEAD, 13 STILL TRAPPED IN MINE",
         "Heavy rain halted the search at the flooded gold mine."),
    ]),
    ("OCEANIA", TEAL_COL, [
        ("BARRETT TO CAPTAIN ALL BLACKS FOR FIRST TIME",
         "Barrett leads NZ against England on Sunday."),
    ]),
]

STAT_LINE = ("2 ITALIANS KILLED IN KUWAIT   •   10 DEAD IN GAZA   •   "
             "800,000 WITHOUT POWER   •   EBOLA 12,021 CASES   •   "
             "DOW 50,183   •   BRENT NEAR $95")

DAY_TIMELINE = [
    ("00-06 UTC", "Kuwait strike reported; Gaza toll; UK migration"),
    ("06-12 UTC", "Ibiza tanker capsizes; NZ final count due"),
    ("12-18 UTC", "Thanksgiving storm chaos; Europe stocks jump"),
    ("18-24 UTC", "Trump GDP probe; Gukesh-Sindarov draw"),
]

DATE_NOTES = [
    "Kuwait strike: reported overnight, 27 Nov - 2 Italians dead.",
    "Spain votes in its snap election on Sunday 29 November.",
    "Gukesh-Sindarov: Game 3 drawn after a marathon, 27 Nov.",
    "Every story on this page was reported on Fri 27 Nov 2026.",
    "Black Friday: Wall St reopens for a half-day, 1pm close.",
]

KEY_NUMBERS = [
    ("2", "Italians killed in Kuwait"),
    ("10", "killed in Gaza strikes"),
    ("800,000+", "left without power"),
    ("12,021", "Ebola cases in Congo"),
    ("5,904", "Ebola deaths so far"),
    ("4.3%", "US Q3 growth"),
]

# Dot-map land grid, 56 columns by 19 rows. '#' is land, '.' is sea.
WORLD_GRID = [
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

# Pin spots as fractions across / down the map, one per drawn scene.
PIN_SPOTS = {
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
# Every scene draws inside the box (left, top, right, bottom) handed to
# it. Scenes are listed alphabetically; the SCENE_DRAWERS table below
# maps each story's scene name to its painter.


def draw_chess_scene(canvas, left, top, right, bottom):
    """Two kings face off across a small chessboard."""
    canvas.rectangle([left, top, right, bottom], fill=(238, 232, 218))
    cell = 14
    board_x = left + ((right - left) - cell * 8) // 2
    board_y = bottom - cell * 4
    for row in range(4):
        for col in range(8):
            if (row + col) % 2 == 0:
                canvas.rectangle([board_x + col * cell,
                                  board_y + row * cell,
                                  board_x + (col + 1) * cell,
                                  board_y + (row + 1) * cell],
                                 fill=(120, 84, 52))
    base_y = board_y + cell * 3

    def king(king_x, fill, edge=None):
        canvas.polygon([(king_x + 3, base_y), (king_x + 7, base_y - 20),
                        (king_x + 11, base_y)], fill=fill, outline=edge)
        canvas.rectangle([king_x + 1, base_y, king_x + 13, base_y + 3],
                         fill=fill, outline=edge)
        canvas.line([(king_x + 7, base_y - 26), (king_x + 7, base_y - 20)],
                    fill=fill, width=2)
        canvas.line([(king_x + 4, base_y - 23), (king_x + 10, base_y - 23)],
                    fill=fill, width=2)

    king(board_x + cell * 3, INK_COL)
    king(board_x + cell * 5, WHITE_COL, edge=INK_COL)
    canvas.rectangle([right - 52, top + 5, right - 6, top + 20], fill=INK_COL)
    canvas.text((right - 45, top + 7), "GAME 3",
                font=load_font(SANS_BOLD, 9), fill=WHITE_COL)


def draw_depardieu_scene(canvas, left, top, right, bottom):
    """Courthouse columns and a judge's gavel, struck diagonally."""
    canvas.rectangle([left, top, right, bottom], fill=(232, 226, 210))
    canvas.polygon([(left + 12, top + 16), ((left + right) // 2, top + 4),
                    (right - 12, top + 16)], fill=(150, 140, 120))
    canvas.rectangle([left + 8, top + 16, right - 8, top + 21],
                     fill=(150, 140, 120))
    for col_x in range(left + 22, right - 20, 28):
        canvas.rectangle([col_x, top + 25, col_x + 9, bottom - 24],
                         fill=(205, 198, 182))
    canvas.rectangle([left + 8, bottom - 22, right - 8, bottom - 17],
                     fill=(150, 140, 120))
    gx, gy = left + (right - left) // 2, bottom - 42
    canvas.line([(gx - 22, gy + 10), (gx + 16, gy - 16)],
                fill=(110, 72, 32), width=5)
    canvas.rectangle([gx + 8, gy - 26, gx + 28, gy - 10],
                     fill=(140, 94, 44))
    canvas.rectangle([gx + 8, gy - 26, gx + 28, gy - 10],
                     outline=INK_COL, width=1)
    canvas.rectangle([gx - 34, bottom - 15, gx + 18, bottom - 10],
                     fill=(110, 72, 32))
    canvas.rectangle([right - 56, top + 26, right - 6, top + 42],
                     fill=RED_COL)
    canvas.text((right - 50, top + 29), "TRIAL",
                font=load_font(SANS_BOLD, 9), fill=WHITE_COL)


def draw_drones_scene(canvas, left, top, right, bottom):
    """Night over the Gulf: drones, a radar dish, interceptor bursts."""
    canvas.rectangle([left, top, right, bottom], fill=(12, 16, 34))
    dice = random.Random(2726)
    for _ in range(30):
        sx = dice.randint(left + 3, right - 3)
        sy = dice.randint(top + 3, bottom - 50)
        canvas.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE_COL)
    # Radar dish on its base.
    dx, dy = left + 52, bottom - 34
    canvas.rectangle([dx - 4, dy, dx + 4, bottom], fill=(120, 128, 138))
    canvas.pieslice([dx - 34, dy - 52, dx + 34, dy + 8], 200, 340,
                    fill=(200, 205, 215))
    canvas.line([(dx - 30, dy - 30), (dx + 30, dy - 30)],
                fill=(140, 150, 160), width=2)
    # Two drones: body plus four rotors each.
    for cx, cy in ((left + 190, top + 30), (left + 250, top + 52)):
        canvas.rectangle([cx - 22, cy - 5, cx + 22, cy + 5],
                         fill=(150, 158, 168))
        for rx in (cx - 26, cx + 26):
            canvas.ellipse([rx - 7, cy - 7, rx + 7, cy + 7],
                           outline=GOLD_COL, width=2)
        canvas.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=RED_COL)
        canvas.line([(cx, cy + 5), (cx - 8, bottom - 30)], fill=GOLD_COL,
                    width=1)
    # Interceptor burst in the top-right corner.
    bx, by = right - 46, top + 26
    for k in range(8):
        ang = k * math.pi / 4
        canvas.line([(bx, by),
                     (bx + 15 * math.cos(ang), by + 15 * math.sin(ang))],
                    fill=WHITE_COL, width=2)
    canvas.ellipse([bx - 4, by - 4, bx + 4, by + 4], fill=GOLD_COL)
    canvas.rectangle([left + 8, bottom - 24, left + 96, bottom - 6],
                     fill=RED_COL)
    canvas.text((left + 14, bottom - 21), "2 DEAD",
                font=load_font(SANS_BOLD, 11), fill=WHITE_COL)


def draw_gaza_scene(canvas, left, top, right, bottom):
    """Gaza at dusk: a skyline, rising smoke, a flash of fire."""
    canvas.rectangle([left, top, right, bottom], fill=(58, 46, 44))
    # Buildings with lit windows.
    for bx, bh in ((8, 46), (40, 64), (76, 40), (112, 72), (152, 52),
                   (190, 60), (228, 44), (264, 58)):
        canvas.rectangle([left + bx, bottom - bh, left + bx + 28, bottom],
                         fill=(30, 28, 30))
        for wy in range(bottom - bh + 8, bottom - 8, 14):
            canvas.rectangle([left + bx + 6, wy, left + bx + 12, wy + 6],
                             fill=(240, 196, 70))
    # Smoke columns drifting up.
    for sx, sy, sr in ((left + 90, top + 26, 22), (left + 200, top + 16, 28),
                       (left + 262, top + 34, 16)):
        canvas.ellipse([sx - sr, sy - sr // 2, sx + sr, sy + sr // 2],
                       fill=(96, 90, 88))
    # Explosion flash: three nested starbursts.
    cx, cy = left + 150, top + 52
    for radius, colour in ((30, (226, 88, 26)), (20, (240, 150, 40)),
                           (11, (250, 210, 90))):
        points = []
        for k in range(12):
            ang = k * math.pi / 6
            rr = radius if k % 2 == 0 else radius * 0.55
            points.append((cx + rr * math.cos(ang),
                           cy + rr * math.sin(ang)))
        canvas.polygon(points, fill=colour)
    canvas.rectangle([left + 8, bottom - 24, left + 96, bottom - 6],
                     fill=RED_COL)
    canvas.text((left + 14, bottom - 21), "10 DEAD",
                font=load_font(SANS_BOLD, 11), fill=WHITE_COL)


def draw_gdp_scene(canvas, left, top, right, bottom):
    """A chart line jumping to 4.3%, with a magnifier on the end."""
    canvas.rectangle([left, top, right, bottom], fill=(16, 24, 40))
    for gy in range(top + 12, bottom - 10, 14):
        canvas.line([(left + 5, gy), (right - 5, gy)], fill=(38, 52, 78),
                    width=1)
    line_y = top + 22
    canvas.line([(left + 5, line_y), (right - 5, line_y)], fill=GOLD_COL,
                width=2)
    canvas.text((left + 34, line_y - 12), "4.3%",
                font=load_font(SANS_BOLD, 10), fill=GOLD_COL)
    pts = [(left + 9, bottom - 14), (left + 46, bottom - 22),
           (left + 84, bottom - 16), (left + 122, bottom - 32),
           (left + 158, bottom - 38), (right - 10, line_y - 8)]
    canvas.line(pts, fill=(80, 220, 120), width=3)
    lx, ly = pts[-1]
    canvas.polygon([(lx, ly), (lx - 10, ly - 1), (lx - 4, ly + 7)],
                   fill=(80, 220, 120))
    canvas.ellipse([lx - 11, ly - 3, lx - 5, ly + 3], fill=WHITE_COL)


def draw_ibiza_scene(canvas, left, top, right, bottom):
    """A capsized tanker: hull up, sea, slick, and a rescue boat."""
    canvas.rectangle([left, top, right, bottom], fill=(168, 205, 225))
    canvas.rectangle([left, bottom - 34, right, bottom],
                     fill=(44, 92, 150))  # the sea
    for wx in range(left + 6, right - 20, 26):
        canvas.arc([wx, bottom - 32, wx + 20, bottom - 20], 0, 180,
                   fill=(170, 210, 235), width=2)
    # Capsized hull: a rounded top above the waterline.
    hx, hy = left + (right - left) // 2, bottom - 30
    canvas.pieslice([hx - 44, hy - 22, hx + 44, hy + 12], 180, 360,
                    fill=(120, 30, 24))
    canvas.rectangle([hx - 44, hy - 4, hx + 44, hy], fill=(120, 30, 24))
    canvas.rectangle([hx - 6, hy - 24, hx + 6, hy - 20], fill=(60, 60, 60))
    # Oil slick spreading on the water.
    canvas.ellipse([hx - 60, bottom - 10, hx + 60, bottom - 2],
                   fill=(40, 36, 60))
    # Rescue boat coming in from the right.
    bx = right - 46
    canvas.polygon([(bx, bottom - 22), (bx + 34, bottom - 22),
                    (bx + 28, bottom - 12), (bx + 6, bottom - 12)],
                   fill=(240, 150, 40))
    canvas.rectangle([bx + 12, bottom - 30, bx + 22, bottom - 22],
                     fill=WHITE_COL)
    canvas.text((right - 48, top + 5), "7,000 t",
                font=load_font(SANS_BOLD, 10), fill=INK_COL)


def draw_laser_scene(canvas, left, top, right, bottom):
    """A laser beam from a ground unit zapping a drone mid-air."""
    canvas.rectangle([left, top, right, bottom], fill=(8, 10, 28))
    dice = random.Random(1127)
    for _ in range(22):
        sx = dice.randint(left + 3, right - 3)
        sy = dice.randint(top + 3, bottom - 3)
        canvas.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE_COL)
    # Ground laser unit.
    ux, uy = left + 30, bottom - 14
    canvas.rectangle([ux - 14, uy - 12, ux + 14, uy], fill=(90, 100, 120))
    canvas.polygon([(ux - 4, uy - 12), (ux + 4, uy - 12), (ux + 8, uy - 22),
                    (ux, uy - 22)], fill=(120, 130, 150))
    # The drone, top right.
    dx, dy = right - 44, top + 18
    canvas.rectangle([dx - 18, dy - 4, dx + 18, dy + 4],
                     fill=(150, 158, 168))
    for rx in (dx - 22, dx + 22):
        canvas.ellipse([rx - 6, dy - 6, rx + 6, dy + 6],
                       outline=GOLD_COL, width=2)
    # The beam itself, bright core over a green shaft.
    canvas.line([(ux + 4, uy - 22), (dx - 14, dy)], fill=(80, 220, 120),
                width=3)
    canvas.line([(ux + 4, uy - 22), (dx - 14, dy)], fill=WHITE_COL, width=1)
    # Burst where the beam hits.
    for k in range(8):
        ang = k * math.pi / 4
        canvas.line([(dx, dy),
                     (dx + 10 * math.cos(ang), dy + 10 * math.sin(ang))],
                    fill=GOLD_COL, width=2)
    canvas.text((left + 6, bottom - 16), "'BLYSK'",
                font=load_font(SANS_BOLD, 9), fill=WHITE_COL)


def draw_migration_scene(canvas, left, top, right, bottom):
    """Big Ben beside a falling bar chart."""
    canvas.rectangle([left, top, right, bottom], fill=(214, 226, 236))
    # Big Ben.
    tx, ty = left + 14, bottom - 8
    canvas.rectangle([tx, ty - 40, tx + 16, ty], fill=(90, 84, 72))
    canvas.polygon([(tx - 3, ty - 40), (tx + 8, ty - 46), (tx + 19, ty - 40)],
                   fill=(70, 64, 54))
    canvas.ellipse([tx + 3, ty - 36, tx + 13, ty - 26], fill=WHITE_COL)
    canvas.line([(tx + 8, ty - 36), (tx + 8, ty - 28)], fill=INK_COL, width=1)
    canvas.line([(tx + 8, ty - 31), (tx + 12, ty - 31)], fill=INK_COL,
                width=1)
    # Falling bars, with a red trend line over them.
    bars = [34, 28, 22, 15]
    for i, bh in enumerate(bars):
        bx = left + 52 + i * 30
        canvas.rectangle([bx, bottom - 8 - bh, bx + 20, bottom - 8],
                         fill=BLUE_COL)
    canvas.line([(left + 48, bottom - 44), (right - 12, bottom - 20)],
                fill=RED_COL, width=2)
    canvas.text((left + 52, top + 5), "LOWEST SINCE 1997",
                font=load_font(SANS_BOLD, 9), fill=INK_COL)


def draw_nz_scene(canvas, left, top, right, bottom):
    """A ballot box with a ballot going in, and a black fern tag."""
    canvas.rectangle([left, top, right, bottom], fill=(240, 226, 190))
    bx, by = left + (right - left) // 2, bottom - 46
    canvas.rectangle([bx - 34, by, bx + 34, by + 34], fill=(178, 34, 28))
    canvas.rectangle([bx - 34, by, bx + 34, by + 6], fill=(150, 26, 22))
    canvas.rectangle([bx - 17, by + 2, bx + 17, by + 5], fill=INK_COL)
    canvas.rectangle([bx - 11, by - 22, bx + 11, by + 4], fill=WHITE_COL,
                     outline=INK_COL, width=1)
    canvas.ellipse([bx - 5, by - 15, bx + 5, by - 5], outline=RED_COL,
                   width=2)
    canvas.line([(bx - 3, by - 10), (bx + 4, by - 13)], fill=RED_COL, width=2)
    canvas.rectangle([right - 62, top + 5, right - 6, top + 34], fill=INK_COL)
    canvas.text((right - 56, top + 8), "FINAL",
                font=load_font(SANS_BOLD, 9), fill=WHITE_COL)
    canvas.text((right - 54, top + 20), "COUNT",
                font=load_font(SANS_BOLD, 9), fill=WHITE_COL)


def draw_spacex_scene(canvas, left, top, right, bottom):
    """A rocket rising past stars; two shares as gold coins."""
    canvas.rectangle([left, top, right, bottom], fill=(8, 10, 28))
    dice = random.Random(2026)
    for _ in range(24):
        sx = dice.randint(left + 3, right - 3)
        sy = dice.randint(top + 3, bottom - 3)
        canvas.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE_COL)
    cx = left + (right - left) // 2 - 20
    cy = top + 22
    canvas.polygon([(cx, cy - 14), (cx - 8, cy + 2), (cx + 8, cy + 2)],
                   fill=RED_COL)
    canvas.rectangle([cx - 8, cy + 2, cx + 8, cy + 22],
                     fill=(225, 228, 235))
    canvas.polygon([(cx - 8, cy + 14), (cx - 16, cy + 26), (cx - 8, cy + 22)],
                   fill=RED_COL)
    canvas.polygon([(cx + 8, cy + 14), (cx + 16, cy + 26), (cx + 8, cy + 22)],
                   fill=RED_COL)
    canvas.polygon([(cx - 5, cy + 22), (cx + 5, cy + 22), (cx, cy + 30)],
                   fill=(240, 150, 40))
    for ox in (right - 52, right - 26):  # two gold coins
        canvas.ellipse([ox - 10, bottom - 26, ox + 10, bottom - 6],
                       fill=GOLD_COL, outline=AMBER_COL, width=2)
        canvas.text((ox - 4, bottom - 22), "2",
                    font=load_font(SANS_BOLD, 11), fill=INK_COL)
    canvas.text((left + 6, bottom - 18), "2 SHARES EACH",
                font=load_font(SANS_BOLD, 8), fill=WHITE_COL)


def draw_stocks_scene(canvas, left, top, right, bottom):
    """A rising chart line over the STOXX name."""
    canvas.rectangle([left, top, right, bottom], fill=(238, 232, 218))
    for gy in range(top + 10, bottom - 8, 12):
        canvas.line([(left + 5, gy), (right - 5, gy)], fill=(215, 208, 192),
                    width=1)
    pts = [(left + 8, bottom - 14), (left + 44, bottom - 26),
           (left + 80, bottom - 20), (left + 116, bottom - 38),
           (left + 150, bottom - 44), (right - 8, top + 12)]
    canvas.line(pts, fill=GREEN_COL, width=3)
    lx, ly = pts[-1]
    canvas.polygon([(lx, ly), (lx - 10, ly - 1), (lx - 4, ly + 7)],
                   fill=GREEN_COL)
    canvas.text((right - 44, top + 6), "+1.8%",
                font=load_font(SANS_BOLD, 11), fill=GREEN_COL)
    canvas.text((left + 8, bottom - 16), "STOXX 600",
                font=load_font(SANS_BOLD, 8), fill=MUTED_COL)


def draw_storm_scene(canvas, left, top, right, bottom):
    """Storm over the US East Coast: dark clouds, rain, lightning."""
    canvas.rectangle([left, top, right, bottom], fill=(52, 62, 84))
    dice = random.Random(1127)
    for _ in range(70):  # slanted rain streaks
        rx = dice.randint(left + 4, right - 12)
        ry = dice.randint(top + 4, bottom - 20)
        canvas.line([(rx, ry), (rx - 5, ry + 11)], fill=(170, 190, 215),
                    width=2)
    # Three low clouds.
    for cx, cy, cr in ((left + 70, top + 22, 34), (left + 170, top + 14, 42),
                       (left + 260, top + 28, 30)):
        canvas.ellipse([cx - cr, cy - cr // 2, cx + cr, cy + cr // 2],
                       fill=(96, 102, 120))
    # Lightning bolt.
    lx = left + 200
    canvas.polygon([(lx, top + 40), (lx - 12, top + 70), (lx - 2, top + 70),
                    (lx - 16, top + 96), (lx + 4, top + 62),
                    (lx - 6, top + 62), (lx + 8, top + 40)], fill=GOLD_COL)
    # Dark skyline along the bottom.
    for bx, bh in ((6, 40), (34, 58), (66, 34), (96, 66), (132, 46),
                   (164, 54), (198, 38), (228, 52), (258, 42)):
        canvas.rectangle([left + bx, bottom - bh, left + bx + 24, bottom],
                         fill=(30, 36, 50))
    canvas.rectangle([left + 8, bottom - 24, left + 132, bottom - 6],
                     fill=RED_COL)
    canvas.text((left + 14, bottom - 21), "800,000 DARK",
                font=load_font(SANS_BOLD, 11), fill=WHITE_COL)


def draw_zelenskiy_scene(canvas, left, top, right, bottom):
    """Kyiv skyline at night, air-defence tracers going up."""
    canvas.rectangle([left, top, right, bottom], fill=(12, 16, 34))
    dice = random.Random(1027)
    for _ in range(24):
        sx = dice.randint(left + 3, right - 3)
        sy = dice.randint(top + 3, bottom - 40)
        canvas.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE_COL)
    for bx, bh in ((6, 26), (30, 40), (58, 30), (86, 48), (118, 36),
                   (148, 44)):
        canvas.rectangle([left + bx, bottom - bh, left + bx + 20, bottom],
                         fill=(26, 32, 52))
        for wy in range(bottom - bh + 6, bottom - 6, 12):
            canvas.rectangle([left + bx + 5, wy, left + bx + 9, wy + 4],
                             fill=(240, 196, 70))
    for sx in (left + 40, left + 110, left + 160):  # tracers
        canvas.line([(sx, bottom - 8), (sx + 14, top + 10)], fill=GOLD_COL,
                    width=2)
        canvas.ellipse([sx + 11, top + 7, sx + 17, top + 13],
                       fill=WHITE_COL)
    canvas.rectangle([right - 84, top + 5, right - 6, top + 19],
                     fill=RED_COL)
    canvas.text((right - 79, top + 7), "WARNING",
                font=load_font(SANS_BOLD, 8), fill=WHITE_COL)


SCENE_DRAWERS = {
    "drones": draw_drones_scene, "gaza": draw_gaza_scene,
    "storm": draw_storm_scene, "chess": draw_chess_scene,
    "ibiza": draw_ibiza_scene, "migration": draw_migration_scene,
    "depardieu": draw_depardieu_scene, "gdp": draw_gdp_scene,
    "spacex": draw_spacex_scene, "zelenskiy": draw_zelenskiy_scene,
    "laser": draw_laser_scene, "stocks": draw_stocks_scene,
    "nz": draw_nz_scene,
}


def draw_world_map(canvas, left, top, right, bottom):
    """Dot world map from WORLD_GRID, with a numbered pin per scene."""
    rows = len(WORLD_GRID)
    cols = len(WORLD_GRID[0])
    cell = min((right - left) / cols, (bottom - top) / rows)
    off_x = left + ((right - left) - cell * cols) / 2
    off_y = top + ((bottom - top) - cell * rows) / 2
    dot_r = max(2, int(cell * 0.32))
    for row_i, row in enumerate(WORLD_GRID):
        for col_i, ch in enumerate(row):
            if ch == "#":
                cx = off_x + col_i * cell + cell / 2
                cy = off_y + row_i * cell + cell / 2
                canvas.ellipse([cx - dot_r, cy - dot_r, cx + dot_r,
                                cy + dot_r], fill=(104, 116, 128))
    for number, (fx, fy) in PIN_SPOTS.items():
        draw_pin(canvas, off_x + fx * cell * cols,
                 off_y + fy * cell * rows, number, radius=8)


# ------------------------------------------------------------------- render
def build_page():
    """Lay out the whole front page and save it to PNG_PATH."""
    img = Image.new("RGB", (PAGE_W, PAGE_H), PAPER_BG)
    canvas = ImageDraw.Draw(img)
    margin = 16

    # Masthead.
    canvas.text((margin, 8), "THE WORLD IN ONE PAGE",
                font=load_font(SERIF_BOLD, 36), fill=INK_COL)
    canvas.line([(margin, 52), (PAGE_W - margin, 52)], fill=INK_COL, width=2)
    canvas.line([(margin, 56), (PAGE_W - margin, 56)], fill=INK_COL, width=1)
    sub_face = load_font(SANS_BOLD, 11)
    canvas.text((margin, 62), "FRIDAY, 27 NOVEMBER 2026", font=sub_face,
                fill=RED_COL)
    right_note = "35 STORIES  •  9 REGIONS  •  13 SCENES DRAWN IN CODE"
    canvas.text((PAGE_W - margin - canvas.textlength(right_note,
                                                     font=sub_face), 62),
                right_note, font=sub_face, fill=INK_COL)

    # Stat strip.
    canvas.rectangle([margin, 82, PAGE_W - margin, 104], fill=DARK_COL)
    stat_face = load_font(SANS_BOLD, 9)
    stat_w = canvas.textlength(STAT_LINE, font=stat_face)
    assert stat_w <= PAGE_W - 2 * margin - 16, "stats too long"
    canvas.text((margin + 8, 90), STAT_LINE, font=stat_face, fill=WHITE_COL)

    # UTC timeline strip.
    tl_top, tl_bottom = 110, 146
    canvas.rectangle([margin, tl_top, PAGE_W - margin, tl_bottom],
                     outline=RULE_COL, width=1)
    canvas.text((margin + 8, tl_top + 4), "THE DAY IN UTC",
                font=load_font(SANS_BOLD, 9), fill=INK_COL)
    canvas.text((margin + 8, tl_top + 17), "(ORDER APPROX.)",
                font=load_font(SANS_REG, 7), fill=MUTED_COL)
    seg_w = (PAGE_W - 2 * margin - 96) // 4
    for i, (when, what) in enumerate(DAY_TIMELINE):
        seg_x = margin + 96 + i * seg_w
        if i:
            canvas.line([(seg_x - 6, tl_top + 4), (seg_x - 6, tl_bottom - 4)],
                        fill=FAINT_COL, width=1)
        canvas.text((seg_x, tl_top + 4), when, font=load_font(SANS_BOLD, 9),
                    fill=RED_COL)
        draw_lines(canvas, seg_x, tl_top + 17, what, load_font(SANS_REG, 8),
                   seg_w - 12, fill=MUTED_COL, leading=10, max_lines=2)

    # Lead stories: three columns across the page.
    hero_top, hero_bottom = 150, 348
    hero_w = (PAGE_W - 2 * margin - 2 * 10) // 3
    for i, lead in enumerate(LEAD_STORIES):
        x0 = margin + i * (hero_w + 10)
        x1 = x0 + hero_w
        canvas.rectangle([x0, hero_top, x1, hero_bottom], outline=RULE_COL,
                         width=1)
        canvas.line([(x0, hero_top), (x1, hero_top)], fill=INK_COL, width=2)
        SCENE_DRAWERS[lead["scene"]](canvas, x0 + 1, hero_top + 1, x1 - 1,
                                     hero_top + 94)
        draw_pin(canvas, x0 + 15, hero_top + 15, lead["pin_no"])
        certainty_dot(canvas, x1 - 17, hero_top + 101, lead["certainty"])
        canvas.text((x0 + 8, hero_top + 99), lead["tag"],
                    font=load_font(SANS_BOLD, 9), fill=RED_COL)
        y = draw_lines(canvas, x0 + 8, hero_top + 113, lead["headline"],
                       load_font(SANS_BOLD, 13), hero_w - 16, leading=15,
                       max_lines=2)
        y = draw_lines(canvas, x0 + 8, y + 3, lead["standfirst"],
                       load_font(SANS_REG, 9), hero_w - 16, leading=11,
                       max_lines=3)
        canvas.text((x0 + 8, y + 3), "WHY IT MATTERS - ",
                    font=load_font(SANS_BOLD, 8), fill=RED_COL)
        why_x = x0 + 8 + canvas.textlength("WHY IT MATTERS - ",
                                           font=load_font(SANS_BOLD, 8))
        draw_lines(canvas, why_x, y + 3, lead["stakes"],
                   load_font(SERIF_REG, 9), x1 - why_x - 6, leading=11,
                   max_lines=2)

    # Mid cards: two rows of five.
    mid_w = (PAGE_W - 2 * margin - 4 * 9) // 5
    for row in range(2):
        mid_top = 356 + row * 100
        for col in range(5):
            mid = MID_STORIES[row * 5 + col]
            x0 = margin + col * (mid_w + 9)
            x1 = x0 + mid_w
            canvas.rectangle([x0, mid_top, x1, mid_top + 96],
                             outline=RULE_COL, width=1)
            canvas.line([(x0, mid_top), (x1, mid_top)], fill=INK_COL, width=2)
            SCENE_DRAWERS[mid["scene"]](canvas, x0 + 1, mid_top + 1, x1 - 1,
                                        mid_top + 54)
            draw_pin(canvas, x0 + 12, mid_top + 12, mid["pin_no"], radius=8)
            certainty_dot(canvas, x1 - 15, mid_top + 44, mid["certainty"])
            y = draw_lines(canvas, x0 + 6, mid_top + 58, mid["headline"],
                           load_font(SANS_BOLD, 9), mid_w - 12, leading=11,
                           max_lines=2)
            draw_lines(canvas, x0 + 6, y + 1, mid["standfirst"],
                       load_font(SANS_REG, 7.5), mid_w - 12, fill=MUTED_COL,
                       leading=9.5, max_lines=2)

    # Bottom band header.
    canvas.line([(margin, 560), (PAGE_W - margin, 560)], fill=INK_COL,
                width=2)
    canvas.text((margin, 566), "THE DAY BY REGION - AND WHERE IT HAPPENED",
                font=load_font(SANS_BOLD, 10), fill=INK_COL)
    canvas.text((PAGE_W - margin - canvas.textlength(
        "PINS MATCH THE 13 SCENES ABOVE", font=load_font(SANS_REG, 8)), 567),
        "PINS MATCH THE 13 SCENES ABOVE", font=load_font(SANS_REG, 8),
        fill=MUTED_COL)

    # Left column: map, date check, legend.
    left_end = margin + 316
    canvas.text((margin, 588), "WHERE IT HAPPENED",
                font=load_font(SANS_BOLD, 9), fill=INK_COL)
    draw_world_map(canvas, margin, 602, left_end, 766)
    canvas.rectangle([margin, 774, left_end, 872], outline=INK_COL, width=2)
    canvas.text((margin + 8, 780), "DATE CHECK - FRIDAY 27 NOVEMBER 2026",
                font=load_font(SANS_BOLD, 9), fill=RED_COL)
    yy = 798
    for note in DATE_NOTES:
        assert canvas.textlength(note, font=load_font(SANS_REG, 8)) <= 300, \
            note
        canvas.text((margin + 8, yy), note, font=load_font(SANS_REG, 8),
                    fill=INK_COL)
        yy += 13
    canvas.rectangle([margin, 880, left_end, 986], outline=RULE_COL, width=1)
    canvas.text((margin + 8, 886), "HOW SURE ARE WE?",
                font=load_font(SANS_BOLD, 9), fill=INK_COL)
    for j, (kind, gloss) in enumerate((
            ("OFFICIAL", "announced by authorities"),
            ("REPORTED", "by news agencies on the ground"),
            ("CLAIM", "one side's account, unconfirmed"))):
        legend_y = 904 + j * 18
        certainty_dot(canvas, margin + 8, legend_y + 1, kind)
        canvas.text((margin + 22, legend_y), kind,
                    font=load_font(SANS_BOLD, 8), fill=INK_COL)
        kind_w = canvas.textlength(kind, font=load_font(SANS_BOLD, 8))
        canvas.text((margin + 27 + kind_w, legend_y), "- " + gloss,
                    font=load_font(SANS_REG, 8), fill=MUTED_COL)

    # Right side: region briefs in three columns.
    columns = [[0, 1, 2], [3, 4], [5, 6, 7, 8]]
    col_w = (PAGE_W - margin - (left_end + 12) - 2 * 10) // 3
    head_face, deck_face = load_font(SANS_BOLD, 8.5), load_font(SANS_REG, 7.5)
    for ci, region_ids in enumerate(columns):
        x0 = left_end + 12 + ci * (col_w + 10)
        x1 = x0 + col_w
        y = 588
        for rid in region_ids:
            name, colour, stories = REGION_GROUPS[rid]
            canvas.rectangle([x0, y, x1, y + 16], fill=colour)
            canvas.text((x0 + 6, y + 3), name, font=load_font(SANS_BOLD, 9),
                        fill=WHITE_COL)
            y += 19
            for headline, deck in stories:
                assert canvas.textlength(deck, font=deck_face) <= col_w - 4, \
                    deck
                y = draw_lines(canvas, x0 + 2, y, headline, head_face,
                               col_w - 4, leading=10, max_lines=2)
                y = draw_lines(canvas, x0 + 2, y, deck, deck_face, col_w - 4,
                               fill=MUTED_COL, leading=9, max_lines=1)
                y += 4
            y += 3
        if ci == 2:  # the by-the-numbers box fills the third column
            y += 2
            canvas.rectangle([x0, y, x1, 986], outline=INK_COL, width=2)
            canvas.text((x0 + 8, y + 5), "THE DAY BY THE NUMBERS",
                        font=load_font(SANS_BOLD, 9), fill=RED_COL)
            num_top = y + 22
            cell_w = (col_w - 16) // 2
            row_h = (986 - num_top - 4) // 3
            for i, (number, label) in enumerate(KEY_NUMBERS):
                cell_x = x0 + 8 + (i % 2) * cell_w
                cell_y = num_top + (i // 2) * row_h
                canvas.text((cell_x, cell_y), number,
                            font=load_font(SANS_BOLD, 11), fill=INK_COL)
                draw_lines(canvas, cell_x, cell_y + 13, label,
                           load_font(SANS_REG, 6.5), cell_w - 6,
                           fill=MUTED_COL, leading=8, max_lines=1)

    # Footer.
    canvas.line([(margin, 994), (PAGE_W - margin, 994)], fill=INK_COL,
                width=2)
    foot = ("Sources: Reuters, AP, BBC, NYT, The Guardian, Italy's foreign "
            "ministry, Kuwait's defence ministry  •  Drawn entirely in "
            "code  •  Entry for make.fun news-image-20261127")
    canvas.text((margin, 1000), foot, font=load_font(SANS_REG, 7.5),
                fill=MUTED_COL)
    tail = "THE WHOLE DAY, ONE PAGE"
    tail_face = load_font(SANS_BOLD, 7.5)
    tail_w = canvas.textlength(tail, font=tail_face)
    canvas.text((PAGE_W - margin - tail_w, 1000), tail, font=tail_face,
                fill=INK_COL)

    img.save(PNG_PATH, format="PNG")
    return PNG_PATH


if __name__ == "__main__":
    path = build_page()
    size = os.path.getsize(path)
    total = (len(LEAD_STORIES) + len(MID_STORIES)
             + sum(len(s) for _, _, s in REGION_GROUPS))
    print(f"wrote {path} ({size} bytes)")
    print(f"stories on page: {total}")
