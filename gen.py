#!/usr/bin/env python3
"""Draw the world news of Friday 27 November 2026 as one broadsheet page.

Run:  python3 gen.py            -> writes entry.png next to this file
The entry program (main.py) only copies that PNG; it draws nothing itself.
Everything here is plain Pillow drawing: flat shapes, wrapped text, no fonts
beyond the DejaVu faces shipped with the system.
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (24, 24, 22)
SOFT = (88, 84, 76)
RULE = (180, 172, 152)
RED = (163, 22, 33)
BLUE = (29, 78, 137)
GOLD = (176, 132, 30)
GREEN = (46, 110, 62)
SKY = (214, 228, 238)
PANEL = (255, 255, 255)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


F_TITLE = font(SERIF, 46)
F_SUB = font(SANS_B, 13)
F_KICK = font(SANS_B, 11)
F_HEAD = font(SERIF, 16)
F_MID_HEAD = font(SERIF, 12)
F_BODY = font(SANS, 11)
F_SMALL = font(SANS, 10)
F_TINY = font(SANS, 9)
F_TINY_B = font(SANS_B, 9)
F_NUM = font(SERIF, 13)


# ---------------------------------------------------------------- text flow
def wrap(d, text, f, width):
    """Greedy word wrap returning a list of lines that fit `width`."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=f) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(d, x, y, width, text, f, fill=INK, gap=2, max_lines=None):
    lines = wrap(d, text, f, width)
    if max_lines:
        lines = lines[:max_lines]
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += f.size + gap
    return y


def rule(d, x0, y, x1, weight=1):
    d.line([(x0, y), (x1, y)], fill=RULE, width=weight)


def tag(d, x, y, label, fill):
    """A small filled confidence tag; returns its right edge."""
    w = d.textlength(label, font=F_TINY_B) + 10
    d.rounded_rectangle([x, y, x + w, y + 15], radius=3, fill=fill)
    d.text((x + 5, y + 2), label, font=F_TINY_B, fill=(255, 255, 255))
    return x + w


# ------------------------------------------------------------------- scenes
def scene(d, x, y, w, h, kind):
    """One generic drawn scene. `kind` picks palette + a few flat shapes."""
    x, y, w, h = int(x), int(y), int(w), int(h)
    d.rectangle([x, y, x + w, y + h], outline=RULE, width=1)
    skies = {
        "drone": (232, 214, 178), "rubble": (203, 196, 184),
        "storm": (96, 116, 138), "parliament": (206, 220, 232),
        "tanker": (178, 205, 224), "court": (224, 216, 200),
        "desert": (238, 214, 160), "market": (214, 226, 214),
        "city": (190, 198, 210), "flag": (206, 220, 232),
        "scales": (226, 218, 202), "chip": (30, 42, 58),
        "chess": (226, 214, 188),
    }
    d.rectangle([x + 1, y + 1, x + w - 1, y + h - 1], fill=skies[kind])
    cx, cy = x + w // 2, y + h // 2

    if h <= 60:
        # Compact strip for the mid-story boxes: sky, ground band, one
        # emblem per kind, all positioned as fractions of the box.
        grounds = {"drone": (150, 118, 74), "rubble": (96, 88, 78),
                   "storm": (52, 66, 84), "parliament": (120, 130, 120),
                   "tanker": (46, 92, 128), "court": (110, 100, 84),
                   "desert": (214, 178, 116), "market": (90, 110, 90),
                   "city": (70, 78, 90), "flag": (240, 210, 60),
                   "scales": (120, 104, 78), "chip": (30, 42, 58),
                   "chess": (226, 214, 188)}
        d.rectangle([x + 1, y + h - 10, x + w - 1, y + h - 1],
                    fill=grounds[kind])
        if kind in ("drone", "storm"):
            d.ellipse([cx - 16, cy - 12, cx + 16, cy + 2], fill=(52, 52, 52))
            d.line([(cx - 28, cy - 8), (cx + 28, cy - 8)], fill=(52, 52, 52),
                   width=2)
            if kind == "storm":
                for i in range(3):
                    rx = x + w // 4 + i * w // 4
                    d.line([(rx, cy + 6), (rx - 4, cy + 16)],
                           fill=(180, 200, 220), width=2)
        elif kind in ("rubble", "city"):
            for bx, bh in ((0.08, 0.55), (0.38, 0.75), (0.68, 0.5)):
                px = x + int(bx * w)
                d.rectangle([px, y + h - 10 - int(bh * h), px + int(0.2 * w),
                             y + h - 10], fill=(110, 100, 88))
        elif kind == "tanker":
            d.rectangle([x + int(0.15 * w), y + h - 26, x + int(0.85 * w),
                         y + h - 10], fill=(150, 40, 40))
            d.rectangle([x + int(0.68 * w), y + h - 36, x + int(0.8 * w),
                         y + h - 26], fill=(240, 240, 240))
        elif kind in ("parliament", "court"):
            for i in range(4):
                px = x + int(0.14 * w) + i * int(0.2 * w)
                d.rectangle([px, y + 8, px + 8, y + h - 10],
                            fill=(240, 236, 224))
        elif kind == "desert":
            d.ellipse([x + w - 26, y + 4, x + w - 8, y + 22],
                      fill=(250, 200, 90))
            d.polygon([(x + 1, y + h - 10), (x + w // 3, y + h // 3),
                       (x + 2 * w // 3, y + h - 10)], fill=(196, 158, 96))
        elif kind == "market":
            for i, bh in enumerate((0.5, 0.8, 0.4, 0.9, 0.6)):
                px = x + int(0.12 * w) + i * int(0.16 * w)
                col = GREEN if i % 2 == 0 else RED
                d.rectangle([px, y + h - 10 - int(bh * (h - 14)),
                             px + 10, y + h - 10], fill=col)
        elif kind == "flag":
            d.rectangle([x + 1, y + 1, x + w - 1, y + h // 2],
                        fill=(70, 120, 190))
        elif kind == "scales":
            d.line([(cx, y + 6), (cx, y + h - 10)], fill=(80, 64, 40), width=2)
            d.line([(cx - 20, y + 10), (cx + 20, y + 10)], fill=(80, 64, 40),
                   width=2)
            d.arc([cx - 28, y + 12, cx - 12, y + 28], 0, 180,
                  fill=(150, 120, 60), width=2)
            d.arc([cx + 12, y + 12, cx + 28, y + 28], 0, 180,
                  fill=(150, 120, 60), width=2)
        elif kind == "chip":
            d.rectangle([cx - 18, cy - 12, cx + 18, cy + 12],
                        fill=(70, 90, 120), outline=(180, 200, 220), width=2)
            d.rectangle([cx - 8, cy - 5, cx + 8, cy + 5], fill=(30, 42, 58))
        elif kind == "chess":
            for r in range(2):
                for c in range(8):
                    if (r + c) % 2 == 0:
                        d.rectangle([x + 6 + c * 12, y + 6 + r * 12,
                                     x + 18 + c * 12, y + 18 + r * 12],
                                    fill=(120, 90, 60))
            d.ellipse([x + 14, y + h - 20, x + 30, y + h - 10],
                      fill=(40, 40, 40))
        return

    if kind == "drone":
        d.ellipse([x + w - 52, y + 10, x + w - 22, y + 40], fill=(250, 214, 110))
        d.rectangle([x + 8, y + h - 26, x + w - 8, y + h - 1], fill=(150, 118, 74))
        for bx in range(x + 14, x + w - 20, 26):
            d.rectangle([bx, y + h - 44, bx + 16, y + h - 26], fill=(120, 96, 62))
        d.ellipse([cx - 26, cy - 26, cx + 26, cy + 6], fill=(52, 52, 52))
        d.line([(cx - 44, cy - 12), (cx - 26, cy - 12)], fill=(52, 52, 52), width=3)
        d.line([(cx + 26, cy - 12), (cx + 44, cy - 12)], fill=(52, 52, 52), width=3)
        d.ellipse([cx - 52, cy - 16, cx - 38, cy - 8], fill=(30, 30, 30))
        d.ellipse([cx + 38, cy - 16, cx + 52, cy - 8], fill=(30, 30, 30))
        d.line([(cx - 8, cy + 6), (cx - 8, cy + 22)], fill=(52, 52, 52), width=2)
    elif kind == "rubble":
        d.rectangle([x + 1, y + h - 22, x + w - 1, y + h - 1], fill=(96, 88, 78))
        for bx, bh in ((12, 52), (58, 34), (104, 62)):
            d.rectangle([x + bx, y + h - 22 - bh, x + bx + 34, y + h - 22],
                        fill=(140, 130, 118))
            d.rectangle([x + bx + 6, y + h - 22 - bh + 8, x + bx + 14,
                         y + h - 22 - bh + 18], fill=(60, 54, 46))
        d.polygon([(x + w - 70, y + h - 22), (x + w - 30, y + h - 60),
                   (x + w - 6, y + h - 22)], fill=(110, 100, 88))
        d.line([(x + 10, y + 14), (x + w - 10, y + 30)], fill=(120, 112, 100),
               width=2)
    elif kind == "storm":
        d.ellipse([x + 14, y + 8, x + 84, y + 44], fill=(70, 84, 100))
        d.ellipse([x + 60, y + 20, x + 140, y + 56], fill=(58, 70, 86))
        d.ellipse([x + w - 90, y + 6, x + w - 16, y + 38], fill=(70, 84, 100))
        for i in range(5):
            rx = x + 20 + i * 34
            d.line([(rx, y + 62), (rx - 8, y + 92)], fill=(180, 200, 220), width=2)
        d.rectangle([x + 1, y + h - 18, x + w - 1, y + h - 1], fill=(52, 66, 84))
        d.ellipse([cx - 14, cy - 34, cx + 14, cy - 6], fill=(250, 214, 110))
    elif kind == "parliament":
        d.rectangle([x + 1, y + h - 30, x + w - 1, y + h - 1], fill=(120, 130, 120))
        d.rectangle([cx - 46, y + 26, cx + 46, y + h - 30], fill=(168, 152, 120))
        d.polygon([(cx - 56, y + 26), (cx, y + 6), (cx + 56, y + 26)],
                  fill=(140, 122, 92))
        for i in range(4):
            px = cx - 38 + i * 22
            d.rectangle([px, y + 40, px + 8, y + h - 30], fill=(240, 236, 224))
        d.ellipse([cx - 6, cy - 8, cx + 6, cy + 4], fill=(163, 22, 33))
    elif kind == "tanker":
        d.rectangle([x + 1, y + h - 34, x + w - 1, y + h - 1], fill=(46, 92, 128))
        for i in range(4):
            wx = x + 12 + i * 40
            d.arc([wx, y + h - 44, wx + 34, y + h - 22], 180, 360,
                  fill=(220, 235, 245), width=2)
        d.rectangle([x + 22, y + h - 66, x + w - 30, y + h - 34], fill=(150, 40, 40))
        d.rectangle([x + w - 52, y + h - 88, x + w - 30, y + h - 66],
                    fill=(240, 240, 240))
        d.line([(x + w - 41, y + h - 88), (x + w - 41, y + h - 104)],
               fill=(60, 60, 60), width=3)
        d.ellipse([x + 16, y + 12, x + 40, y + 36], fill=(250, 214, 110))
    elif kind == "court":
        d.rectangle([x + 1, y + h - 24, x + w - 1, y + h - 1], fill=(110, 100, 84))
        for i in range(5):
            px = x + 16 + i * 30
            d.rectangle([px, y + 22, px + 12, y + h - 24], fill=(232, 226, 210))
        d.rectangle([x + 8, y + 12, x + w - 8, y + 24], fill=(180, 164, 132))
        d.ellipse([cx - 10, cy - 30, cx + 10, cy - 10], fill=(250, 214, 110))
    elif kind == "desert":
        d.ellipse([x + w - 48, y + 8, x + w - 18, y + 38], fill=(250, 200, 90))
        d.polygon([(x + 1, y + h - 1), (x + 60, y + 34), (x + 130, y + h - 1)],
                  fill=(196, 158, 96))
        d.polygon([(x + 90, y + h - 1), (x + 150, y + 48), (x + w - 1, y + h - 1)],
                  fill=(176, 138, 82))
        d.rectangle([x + 1, y + h - 16, x + w - 1, y + h - 1], fill=(214, 178, 116))
        d.line([(cx - 30, y + h - 16), (cx + 30, y + h - 16)], fill=(120, 88, 50),
               width=2)
    elif kind == "market":
        d.rectangle([x + 1, y + h - 20, x + w - 1, y + h - 1], fill=(90, 110, 90))
        bars = [34, 52, 28, 62, 44, 70, 38]
        for i, bh in enumerate(bars):
            bx = x + 16 + i * 20
            col = GREEN if i % 2 == 0 else RED
            d.rectangle([bx, y + h - 20 - bh, bx + 12, y + h - 20], fill=col)
        d.line([(x + 10, y + 18), (x + w - 10, y + 18)], fill=(60, 60, 60), width=2)
        d.text((x + 12, y + 22), "4.3%", font=font(SANS_B, 16), fill=RED)
    elif kind == "city":
        for bx, bh in ((10, 58), (44, 78), (82, 48), (116, 66)):
            d.rectangle([x + bx, y + h - 18 - bh, x + bx + 28, y + h - 18],
                        fill=(90, 100, 116))
            for wy in range(y + h - 18 - bh + 8, y + h - 26, 14):
                d.rectangle([x + bx + 5, wy, x + bx + 11, wy + 6],
                            fill=(250, 220, 130))
        d.rectangle([x + 1, y + h - 18, x + w - 1, y + h - 1], fill=(70, 78, 90))
        d.ellipse([x + w - 42, y + 10, x + w - 16, y + 36], fill=(240, 240, 240))
    elif kind == "flag":
        d.rectangle([x + 1, y + 1, x + w - 1, y + h // 2], fill=(70, 120, 190))
        d.rectangle([x + 1, y + h // 2, x + w - 1, y + h - 1], fill=(240, 210, 60))
        d.line([(x + 12, y + 8), (x + 12, y + h - 8)], fill=(90, 70, 40), width=3)
        d.ellipse([cx - 18, cy - 26, cx + 18, cy + 10], fill=(250, 250, 250))
    elif kind == "scales":
        d.line([(cx, y + 16), (cx, y + h - 22)], fill=(80, 64, 40), width=3)
        d.line([(cx - 34, y + 22), (cx + 34, y + 22)], fill=(80, 64, 40), width=3)
        for s in (-1, 1):
            d.line([(cx + s * 34, y + 22), (cx + s * 22, y + 52)],
                   fill=(80, 64, 40), width=2)
            d.line([(cx + s * 34, y + 22), (cx + s * 46, y + 52)],
                   fill=(80, 64, 40), width=2)
            d.arc([cx + s * 34 - 12, y + 44, cx + s * 34 + 12, y + 66], 0, 180,
                  fill=(150, 120, 60), width=3)
        d.rectangle([x + 1, y + h - 18, x + w - 1, y + h - 1], fill=(120, 104, 78))
    elif kind == "chip":
        d.rectangle([cx - 34, cy - 26, cx + 34, cy + 26], fill=(70, 90, 120),
                    outline=(180, 200, 220), width=2)
        d.rectangle([cx - 16, cy - 12, cx + 16, cy + 12], fill=(30, 42, 58))
        for i in range(4):
            px = cx - 26 + i * 18
            d.line([(px, cy - 26), (px, cy - 38)], fill=(180, 200, 220), width=2)
            d.line([(px, cy + 26), (px, cy + 38)], fill=(180, 200, 220), width=2)
        for i in range(3):
            py = cy - 16 + i * 16
            d.line([(cx - 34, py), (cx - 46, py)], fill=(180, 200, 220), width=2)
            d.line([(cx + 34, py), (cx + 46, py)], fill=(180, 200, 220), width=2)
    elif kind == "chess":
        for r in range(4):
            for c in range(8):
                if (r + c) % 2 == 0:
                    d.rectangle([x + 8 + c * 18, y + 10 + r * 18,
                                 x + 26 + c * 18, y + 28 + r * 18],
                                fill=(120, 90, 60))
        d.ellipse([x + 30, y + h - 34, x + 54, y + h - 10], fill=(40, 40, 40))
        d.rectangle([x + 34, y + h - 52, x + 50, y + h - 34], fill=(40, 40, 40))
        d.ellipse([x + 96, y + h - 34, x + 120, y + h - 10], fill=(240, 236, 224),
                  outline=(120, 110, 96))
        d.rectangle([x + 100, y + h - 52, x + 116, y + h - 34],
                    fill=(240, 236, 224), outline=(120, 110, 96))


# --------------------------------------------------------------------- data
HEROES = [
    dict(pin=1, kind="drone", kicker="KUWAIT  ·  MIDDLE EAST", conf="OFFICIAL",
         head="Two Italians killed as drones hit Kuwait base",
         body=("Drones struck an air-defence station in Kuwait on Thursday, "
               "killing two Italian technicians and wounding two more. Italy "
               "and Kuwait blame Iran; Tehran denies any role."),
         why="First foreign deaths in the Gulf drone campaign — a test of "
             "how far the shadow war spreads."),
    dict(pin=2, kind="rubble", kicker="GAZA  ·  MIDDLE EAST", conf="REPORTED",
         head="Nine killed in Gaza as ceasefire frays",
         body=("Overnight strikes killed at least nine people, medics said, "
               "including Gaza's deputy education minister and his wife — "
               "the third straight night of attacks."),
         why="Each night of strikes pulls the year-old ceasefire closer to "
             "collapse — and Hamas is weighing its answer."),
    dict(pin=3, kind="storm", kicker="UNITED STATES  ·  THANKSGIVING", conf="OFFICIAL",
         head="Storm blacks out 900,000 on Thanksgiving",
         body=("A coastal storm cut power to about 900,000 homes, delayed "
               "2,100 flights and forced New York to postpone the Macy's "
               "parade for the first time in its 100-year history."),
         why="Eighty million Americans were travelling for the holiday when "
             "the storm hit — the worst day to lose power."),
]

MIDS = [
    dict(pin=4, kind="parliament", kicker="BRITAIN",
         head="UK net migration falls to lowest since 1997",
         body="Official figures show the sharpest drop in decades, outside the pandemic years.",
         conf="OFFICIAL"),
    dict(pin=5, kind="tanker", kicker="SPAIN",
         head="Tanker capsizes off Ibiza; one dead",
         body="A diesel tanker carrying up to 7,000 tonnes went down near the island.",
         conf="REPORTED"),
    dict(pin=6, kind="court", kicker="FRANCE",
         head="Depardieu to stand trial over 2018 rape claim",
         body="A Paris court ordered the actor to face trial; he denies the allegation.",
         conf="OFFICIAL"),
    dict(pin=7, kind="desert", kicker="MALI",
         head="300 Russians killed backing Mali's junta",
         body="Moscow's losses in the Sahel keep mounting, the Guardian reports.",
         conf="REPORTED"),
    dict(pin=8, kind="market", kicker="UNITED STATES",
         head="Trump demands probe into 'fake' GDP figures",
         body="Growth was revised up to 4.3%; the president calls the numbers rigged.",
         conf="REPORTED"),
    dict(pin=9, kind="city", kicker="BRITAIN",
         head="UK releases Mandelson files tied to Epstein",
         body="Papers on the former ambassador were published after months of pressure.",
         conf="OFFICIAL"),
    dict(pin=10, kind="flag", kicker="UKRAINE",
         head="Zelensky: US too focused on Middle East",
         body="Kyiv says Washington is not pushing Russia hard enough on the war.",
         conf="REPORTED"),
    dict(pin=11, kind="scales", kicker="INDIA",
         head="Top court quashes early release of ex-MP",
         body="India's Supreme Court called Bihar's move illegal and sent Anand Mohan back.",
         conf="OFFICIAL"),
    dict(pin=12, kind="chip", kicker="SOUTH-EAST ASIA",
         head="Nvidia halts AI server shipments to region",
         body="Servers bound for Singapore, Malaysia, Thailand and Indonesia are stopped.",
         conf="REPORTED"),
    dict(pin=13, kind="chess", kicker="WORLD CHESS",
         head="Gukesh and Sindarov draw marathon Game 3",
         body="Nothing separates the two after three games of the world title match.",
         conf="OFFICIAL"),
]

# (region, text) — 22 briefs, 9 regions
BRIEFS = [
    ("MIDDLE EAST", "Hamas weighs its response after the overnight strikes in Gaza."),
    ("MIDDLE EAST", "Yemen: agencies warn of catastrophic civilian suffering as donors look away."),
    ("MIDDLE EAST", "Iraq blocks two border crossings with Syria and Iran in Kurdistan."),
    ("NORTH AMERICA", "Musk says every child in the US will get two SpaceX shares."),
    ("NORTH AMERICA", "Mother and daughter killed in a grizzly bear attack in British Columbia."),
    ("EUROPE", "France's mainstream faces a presidential race with no clear candidate."),
    ("EUROPE", "UK to pay a 'participation' fee to unlock its EU deals."),
    ("EUROPE", "EU leaders discuss more financial aid for Ukraine."),
    ("EUROPE", "Lithuania asks for Russia's GRU to be named a terrorist group."),
    ("SOUTH ASIA", "India marks Constitution Day, 77 years after adoption in 1949."),
    ("SOUTH ASIA", "Court: a judicial member must sit to confirm a PMLA attachment."),
    ("SOUTH ASIA", "Pakistan plans to send an astronaut to China's space station."),
    ("EAST ASIA", "China threatens retaliation over Trump's trade tariffs."),
    ("EAST ASIA", "North Korea halts military support for Russia, Kyiv's intelligence says."),
    ("EAST ASIA", "China's drones are reshaping Asia's militaries, analysts warn."),
    ("SOUTH-EAST ASIA", "Indonesia warns it may cut gas exports to neighbours."),
    ("SOUTH-EAST ASIA", "Bali braced for heavy rain from 27 to 30 November, forecasters say."),
    ("AFRICA", "UK moved a Sri Lankan refugee to Eswatini in a secret deal, the BBC reports."),
    ("OCEANIA", "New Zealand's final results give the coalition 67 of 131 seats."),
    ("OCEANIA", "Geordie Barrett to captain the All Blacks for the first time on Sunday."),
    ("LATIN AMERICA", "Heavy rains kill at least eight in southern Brazil."),
    ("LATIN AMERICA", "Venezuela reveals public debt of $237.5 billion."),
]

STATS = [
    ("900,000", "homes without power in the US storm"),
    ("2", "Italians killed in the Kuwait drone strike"),
    ("9", "killed overnight in Gaza, medics say"),
    ("4.3%", "US growth — revised up, then disputed"),
    ("80m", "Americans travelling for Thanksgiving"),
    ("7,000 t", "of diesel on the tanker lost off Ibiza"),
]

TIMELINE = [
    ("OVERNIGHT", "Israeli strikes kill nine in Gaza; Hamas weighs reply"),
    ("EARLY", "Kuwait confirms the two Italian technicians have died"),
    ("MORNING", "UK migration falls to its lowest since 1997"),
    ("MIDDAY", "Storm peaks: 900,000 without power across the US"),
    ("AFTERNOON", "Macy's parade moved to Saturday — a first in 100 years"),
    ("EVENING", "Gukesh–Sindarov Game 3 ends in a marathon draw"),
]

# Rough continent blobs on the map panel (x, y fractions of the panel).
LAND = [
    [(0.03, 0.28), (0.10, 0.14), (0.20, 0.12), (0.26, 0.22), (0.22, 0.38),
     (0.16, 0.48), (0.10, 0.44), (0.05, 0.38)],          # North America
    [(0.24, 0.60), (0.30, 0.56), (0.33, 0.66), (0.29, 0.80), (0.25, 0.72)],
    [(0.46, 0.18), (0.52, 0.14), (0.55, 0.24), (0.50, 0.30), (0.46, 0.26)],
    [(0.48, 0.34), (0.56, 0.32), (0.60, 0.44), (0.58, 0.62), (0.52, 0.66),
     (0.49, 0.50)],                                        # Africa
    [(0.58, 0.14), (0.72, 0.10), (0.86, 0.14), (0.92, 0.26), (0.84, 0.34),
     (0.76, 0.44), (0.68, 0.40), (0.62, 0.28)],          # Asia
    [(0.86, 0.66), (0.92, 0.64), (0.94, 0.72), (0.88, 0.74)],  # Oceania
]
PINS = [  # (pin no, fx, fy) — must match the 13 scenes
    (1, 0.61, 0.34), (2, 0.57, 0.27), (3, 0.15, 0.26),
    (4, 0.46, 0.16), (5, 0.47, 0.30), (6, 0.50, 0.22),
    (7, 0.50, 0.46), (8, 0.11, 0.32), (9, 0.50, 0.15),
    (10, 0.55, 0.18), (11, 0.70, 0.30), (12, 0.83, 0.30),
    (13, 0.74, 0.38),
]


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(196, 216, 232), outline=RULE)
    for poly in LAND:
        pts = [(x + fx * w, y + fy * h) for fx, fy in poly]
        d.polygon(pts, fill=(232, 222, 196), outline=(150, 140, 110))
    for num, fx, fy in PINS:
        px, py = x + fx * w, y + fy * h
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        t = str(num)
        tw = d.textlength(t, font=F_TINY_B)
        d.text((px - tw / 2, py - 5), t, font=F_TINY_B, fill=(255, 255, 255))
    d.text((x + 8, y + 6), "WHERE IT HAPPENED — 13 SCENES PINNED",
           font=F_TINY_B, fill=(40, 60, 90))


# ------------------------------------------------------------------- build
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 16  # margin

    # Masthead
    d.text((M, 8), "THE WORLD IN ONE PAGE", font=F_TITLE, fill=INK)
    d.text((W - M - d.textlength("FRIDAY 27 NOVEMBER 2026", font=F_SUB),
            22), "FRIDAY 27 NOVEMBER 2026", font=F_SUB, fill=RED)
    d.text((M, 58), "35 stories  ·  9 regions  ·  13 scenes  ·  every fact checked today",
           font=F_SMALL, fill=SOFT)
    rule(d, M, 76, W - M, 2)

    # Stat strip
    y = 84
    col_w = (W - 2 * M) / 6
    for i, (num, lab) in enumerate(STATS):
        cx = M + i * col_w
        d.text((cx + 4, y), num, font=font(SERIF, 20), fill=RED)
        para(d, cx + 4, y + 26, col_w - 10, lab, F_TINY, fill=SOFT, max_lines=2)
    rule(d, M, 132, W - M)

    # Heroes
    y = 142
    hw = (W - 2 * M - 16) / 3
    for i, s in enumerate(HEROES):
        hx = M + i * (hw + 8)
        d.text((hx, y), s["kicker"], font=F_KICK, fill=RED)
        conf = s["conf"]
        cfill = RED if conf == "OFFICIAL" else (BLUE if conf == "REPORTED" else GOLD)
        cw = d.textlength(conf, font=F_TINY_B) + 10
        tag(d, hx + hw - cw, y - 1, conf, cfill)
        scene(d, hx, y + 18, hw, 80, s["kind"])
        d.text((hx + 6, y + 22), str(s["pin"]), font=font(SERIF, 13),
               fill=(255, 255, 255),
               stroke_width=2, stroke_fill=RED)
        yy = para(d, hx, y + 102, hw, s["head"], F_HEAD, max_lines=2)
        yy = para(d, hx, yy + 2, hw, s["body"], F_BODY, max_lines=3)
        d.text((hx, yy + 4), "WHY IT MATTERS", font=F_TINY_B, fill=BLUE)
        para(d, hx, yy + 18, hw, s["why"], F_SMALL, fill=SOFT, max_lines=2)
    rule(d, M, 368, W - M)

    # Map + timeline
    y = 378
    map_w = 480
    draw_map(d, M, y, map_w, 110)
    tx = M + map_w + 16
    d.text((tx, y), "THE DAY IN ORDER", font=F_KICK, fill=RED)
    ty = y + 18
    for lab, txt in TIMELINE:
        d.text((tx, ty), lab, font=F_TINY_B, fill=BLUE)
        para(d, tx + 78, ty, W - M - tx - 78, txt, F_SMALL, max_lines=1)
        ty += 16
    rule(d, M, 498, W - M)

    # Mid stories: two rows of five
    d.text((M, 506), "TEN MORE STORIES", font=F_KICK, fill=RED)
    mw = (W - 2 * M - 32) / 5
    for row in range(2):
        ry = 524 + row * 114
        for col in range(5):
            s = MIDS[row * 5 + col]
            mx = M + col * (mw + 8)
            scene(d, mx, ry, mw, 44, s["kind"])
            d.text((mx + 4, ry + 3), str(s["pin"]), font=font(SERIF, 11),
                   fill=(255, 255, 255), stroke_width=2, stroke_fill=RED)
            d.text((mx, ry + 47), s["kicker"], font=F_TINY_B, fill=RED)
            yy = para(d, mx, ry + 58, mw, s["head"], F_MID_HEAD, max_lines=2)
            para(d, mx, yy + 1, mw, s["body"], F_TINY, fill=SOFT, max_lines=2)
    rule(d, M, 756, W - M)

    # Briefs: four columns, region tag in bold
    d.text((M, 764), "THE REST OF THE WORLD — 22 BRIEFS BY REGION",
           font=F_KICK, fill=RED)
    bw = (W - 2 * M - 24) / 4
    rows = 6
    for i, (region, txt) in enumerate(BRIEFS):
        col, r = divmod(i, rows)
        bx = M + col * (bw + 8)
        by = 780 + r * 32
        d.text((bx, by), region, font=F_TINY_B, fill=RED)
        para(d, bx, by + 11, bw, txt, F_TINY, max_lines=2)
    rule(d, M, 968, W - M)

    # Footer: date check + legend
    d.text((M, 976), "DATE CHECK", font=F_TINY_B, fill=RED)
    para(d, M + 78, 976, 470,
         "This page sums up Friday 27 Nov 2026. The Kuwait attack and the "
         "Gaza strikes began on 26 Nov and were confirmed overnight into "
         "27 Nov. Nothing here is from before 13 Nov 2026.",
         F_TINY, fill=SOFT, max_lines=2)
    d.text((620, 976), "HOW SURE ARE WE?", font=F_TINY_B, fill=RED)
    lx = 620
    for label, col in (("OFFICIAL", RED), ("REPORTED", BLUE), ("CLAIM", GOLD)):
        lx = tag(d, lx, 992, label, col) + 8
    img.save("entry.png", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    build()
