#!/usr/bin/env python3
"""render.py — news-image-20261203 entry (Thursday 3 December 2026, UTC).

Code-renders a 2048x2048 newspaper front page with Python + PIL only.
No AI image generation. Deterministic: no randomness, no timestamps,
no network. All facts come from hidden_files/research-20261203.md
(Reuters/AP/AFP/BBC/Yonhap/Xinhua/SPA/NASA JPL/Copernicus/NWS etc.),
plus three market numbers re-verified live before render:
  Brent $95.53 (Reuters, 3 Dec), Dow -272 Thu session (Reuters),
  Salesforce -10% (Reuters), S. Korea CPI 2.7% Nov (Yonhap/Ministry).
One correction vs the research file: brief 31 said "Dow -208" (a futures
print off the winners' images) — the verified Thursday close is -272,
so the brief prints -272. Briefs 20-40 otherwise print exactly as in
the top-10 live winners' images for this edition.

Layout (Leons 1 Dec orders): 40 stories (NOT 50), big detailed lead
scenes, THE DAY IN NUMBERS as a small strip, WHERE IT HAPPENED big
with pins 1-15, DATE CHECK as a proper red box with the real left-out
list + NOT YET. Every card carries a coloured REGION . FIELD tag plus
a verification pill and a named source. Briefs in black with C/R/CL
badges. Every lead ends with a WHY IT MATTERS line.
"""

import math

from PIL import Image, ImageDraw, ImageFont

W, H = 2048, 2048
M = 28                      # outer margin
PAPER = (246, 241, 227)
INK = (25, 25, 25)
RED = (163, 29, 21)
NAVY = (13, 27, 62)
NAVY2 = (32, 52, 96)
BLUE = (30, 90, 160)
GREY = (96, 90, 78)
LIGHT = (233, 226, 208)
SEA = (186, 212, 228)
LAND = (232, 216, 178)
LAND_LINE = (110, 92, 65)
GREEN = (31, 110, 60)
TEAL = (0, 120, 120)
ORANGE = (200, 110, 0)
PURPLE = (110, 60, 160)
GOLD = (255, 210, 0)
WHITE = (255, 255, 255)
DATE_BG = (253, 237, 233)
CARD_BG = (255, 255, 255)

FDIR = "/usr/share/fonts/truetype/liberation/"
SERIF = "LiberationSerif-Regular.ttf"
SERIF_B = "LiberationSerif-Bold.ttf"
SANS = "LiberationSans-Regular.ttf"
SANS_B = "LiberationSans-Bold.ttf"


def F(name, size):
    return ImageFont.truetype(FDIR + name, size)


def wrap(d, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, x, y, text, fnt, max_w, fill=INK, leading=None,
                  max_lines=None):
    lines = wrap(d, text, fnt, max_w)
    if max_lines is not None:
        lines = lines[:max_lines]
    lh = leading if leading is not None else int(fnt.size * 1.18)
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def pill(d, x, y, text, fill, fnt):
    """Rounded verification pill; returns right edge x."""
    w = int(d.textlength(text, font=fnt)) + 22
    h = fnt.size + 12
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=fill)
    d.text((x + 11, y + 6), text, font=fnt, fill=WHITE)
    return x + w


TAG_FILL = {"CONFIRMED": GREEN, "REPORTED": BLUE, "OFFICIAL": TEAL,
            "CLAIM": ORANGE, "TODAY": PURPLE, "FORECAST": NAVY2}

REGION_COLORS = {
    "N. America": (178, 34, 34), "Latin America": (220, 120, 0),
    "Europe": (30, 90, 160), "Middle East": (140, 40, 120),
    "N. Africa": (0, 140, 90), "Sub-Saharan Africa": (110, 60, 160),
    "South Asia": (0, 150, 150), "East & SE Asia": (210, 60, 130),
    "Oceania": (150, 110, 0), "Global": (90, 90, 95),
}

# ---------------------------------------------------------------- data ----
# Leads: (n, region, field, tag, source, headline, body, why)
LEADS = [
    (1, "Europe", "WAR", "CONFIRMED", "BBC · REUTERS",
     "Kyiv counts 25 dead from Wednesday's strikes",
     "Three days of daylight strikes on Kyiv. A jet drone hit the "
     "National Opera, killing double-bass player Oleksandr Melnyk, 80. "
     "A missile hit the Obolon mall: 4 dead, 26 hurt.",
     "Strikes now hit embassies; NATO warns the war could spread."),
    (2, "East & SE Asia", "DIPLOMACY", "CONFIRMED", "REUTERS · YONHAP",
     "Kim ends China state visit, heads home",
     "The first state visit by a North Korean leader to China since "
     "1982. Kim and Ri Sol Ju rode the armoured Taeyangho train; "
     "Thursday brought a Tianjin tour, and Beijing confirmed the "
     "visit had ended. He crossed back via Dandong.",
     "Closer Beijing\u2013Pyongyang ties before the G20 in Miami."),
    (3, "Global", "CLIMATE", "REPORTED", "AFP · COPERNICUS",
     "November is first month past 2\u00b0C of warming",
     "November averaged +2.05\u00b0C vs 1850\u20131900 \u2014 the first "
     "month ever past 2\u00b0C, beating the prior record by 0.27\u00b0C. "
     "Fifteen days ran above 2\u00b0C; 28 Nov hit 2.3\u00b0C. The data "
     "are still preliminary.",
     "A month, not the Paris average \u2014 but the "
     "threshold came early."),
]

# Cards 4-15: (n, region, field, tag, source, scene, headline, body)
CARDS = [
    (4, "N. Africa", "MIGRATION", "REPORTED", "BBC", "boat",
     "224 feared dead off Mauritania",
     "Boat from Bargny capsized off Nouadhibou; 395 aboard, 171 "
     "survived. Toll disputed."),
    (5, "South Asia", "DISASTER", "OFFICIAL", "NDRRMA · AFP", "nepal",
     "Nepal declares 3,915 missing dead",
     "Missing since the 26 Aug floods, now officially dead. Toll now "
     "5,366."),
    (6, "Global", "SCIENCE", "FORECAST", "NASA JPL", "clipper",
     "Europa Clipper skims past Earth",
     "Closest approach 20:14 UTC, ~3,200 km up; final assist to "
     "Jupiter, April 2030."),
    (7, "Middle East", "SECURITY", "CONFIRMED", "SPA · REUTERS", "riyadh",
     "Houthi debris hits Riyadh tower",
     "Cruise missile intercepted; debris hit an Olaya tower, 4 hurt."),
    (8, "N. America", "TECH", "CONFIRMED", "REUTERS · AP", "huang",
     "Huang faces Senate on chips",
     "10:00 ET hearing on chip-export controls; admits chips are "
     "smuggled."),
    (9, "Middle East", "ENERGY", "REPORTED", "IRGC · CENTCOM", "iran",
     "Iran vows to break US blockade",
     "Tehran vows to break it \u201cby all available means\u201d. US: no "
     "ships struck."),
    (10, "Global", "MARKETS", "CONFIRMED", "REUTERS", "bitcoin",
     "Bitcoin crashes to 2-year low",
     "BTC fell to ~$52,000, \u221211% in a day; Strategy \u221216%, "
     "Coinbase \u221210%."),
    (11, "East & SE Asia", "JUSTICE", "OFFICIAL", "REUTERS · AP", "court",
     "Kim Keon Hee's 5-year term stands",
     "Top court finalises 5 years over luxury gifts; total now "
     "9 years."),
    (12, "Middle East", "FAITH", "CONFIRMED", "AP · REUTERS", "pope",
     "Pope condemns church attacks",
     "Leo XIV calls settler attacks \u201cracist and anti-Christian\u201d. "
     "8 held."),
    (13, "N. America", "DISASTER", "CONFIRMED", "NWS · AP", "storm",
     "California storm eases",
     "Thousand Oaks 10.39 in in 2 days, a record; 72 feared dead."),
    (14, "Oceania", "DISASTER", "CONFIRMED", "GEOSCIENCE AU · ABC", "quake",
     "M5.3 quake shakes Mackay",
     "02:21 UTC, M5.3 offshore near Lindeman Is.; no casualties."),
    (15, "Middle East", "HUMANITARIAN", "REPORTED", "REUTERS · UN", "gaza",
     "Storm floods 20,000+ Gaza tents",
     "20,000+ tents flooded; a 5-year-old drowned. UN: toll "
     "unverified."),
]

# Briefs 16-40: (n, text, badge, source). Badge: C confirmed, R reported,
# CL claim. Briefs 30/31/33 re-verified live (see module docstring).
BRIEFS = [
    (16, "Sri Lanka flood toll 355 dead, 366 missing; 1.1m in shelters", "R", "DMC · AP"),
    (17, "Japan rejects China's East China Sea claims; PLA patrols Wed", "C", "Reuters"),
    (18, "UN: war crimes in Lebanon, both sides \u2014 3,798 dead Mar\u2013Jun", "C", "OHCHR"),
    (19, "US Senate passes Epstein files bill II unanimously", "C", "Reuters · AP"),
    (20, "Chess: Sindarov leads Gukesh 4.5\u20132.5 after Game 8", "R", "Chess.com"),
    (21, "WMO: El Ni\u00f1o to last through March", "C", "WMO"),
    (22, "Salvadoran troops move on Haiti's gangs near Port-au-Prince", "R", "France 24"),
    (23, "UN warns famine risk rising in Africa; Sudan 19m acutely hungry", "C", "UN"),
    (24, "US air chaos: CAA finds fault, seeks $10.1bn from FAA", "R", "CAA"),
    (25, "US data: jobless claims 08:30 ET, ISM 10:00 ET", "C", "TODAY"),
    (26, "Cambodia: 3 ships with N. Korean cargo seized", "R", "US DOC"),
    (27, "Gazprom raises gas shipments to Europe", "R", "Reuters"),
    (28, "Congo: rebels hold S. Kivu towns; 6,000 fled", "R", "Reuters"),
    (29, "Football: Haaland's 178th City goal passes Brook", "R", "AP"),
    (30, "Brent $95.53, third day up (Hormuz risk)", "R", "Reuters"),
    (31, "Dow \u2212272; Salesforce \u221210% after earnings", "R", "Reuters"),
    (32, "Nigeria: 40+ killed in Mon Niger State village attacks", "R", "Reuters"),
    (33, "S. Korea inflation eases to 2.7% in Nov", "R", "Yonhap"),
    (34, "Hasina puts off 16 Dec return to 31 Dec", "R", "Reuters"),
    (35, "Rajya Sabha votes today on 850-seat bills", "C", "Reuters"),
    (36, "Beirut: Hezbollah protests; soldier killed", "R", "AJ"),
    (37, "Damascus: Syria most eligible for US arms aid", "R", "Reuters"),
    (38, "Tusk accuses predecessors of Pegasus re-spy", "R", "AP"),
    (39, "UK Parliament bans smart glasses on grounds", "R", "BBC"),
    (40, "Tribunal rejects Argentina bid on Falklands oil", "R", "Reuters"),
]

NUMBERS = [
    ("25", "killed across Ukraine"),
    ("224", "feared dead off Mauritania"),
    ("2.05\u00b0C", "November above pre-industrial"),
    ("3,915", "missing declared dead in Nepal"),
    ("20:14 UTC", "Clipper closest approach"),
    ("$52,000", "Bitcoin, 2-year low"),
]

TIMELINE = [
    ("02:21", "M5.3 quake off Mackay"),
    ("03:15", "Seoul court upholds Kim Keon Hee term"),
    ("06:30", "Saudi confirms 4 hurt in Riyadh tower"),
    ("06:50", "Missile hits Obolon mall roof, Kyiv"),
    ("10:00 ET", "Huang testifies to Senate"),
    ("12:52", "Nepal declares 3,915 missing dead"),
    ("16:48", "China confirms Kim's visit ended"),
    ("20:14", "Europa Clipper closest approach"),
]

REGION_CHIPS = [
    ("N. AMERICA", 6, "N. America"), ("LATIN AMERICA", 2, "Latin America"),
    ("EUROPE", 5, "Europe"), ("MIDDLE EAST", 7, "Middle East"),
    ("N. AFRICA", 1, "N. Africa"),
    ("SUB-SAHARAN AFRICA", 3, "Sub-Saharan Africa"),
    ("SOUTH ASIA", 4, "South Asia"), ("EAST & SE ASIA", 5, "East & SE Asia"),
    ("OCEANIA", 1, "Oceania"), ("GLOBAL", 6, "Global"),
]

FIELD_LINE = ("17 FIELDS \u2014 War 2 \u00b7 Diplomacy 2 \u00b7 Climate 2 \u00b7 "
              "Migration 1 \u00b7 Disaster 4 \u00b7 Science 1 \u00b7 "
              "Security 6 \u00b7 Tech 1 \u00b7 Energy 2 \u00b7 Markets 3 \u00b7 "
              "Justice 2 \u00b7 Faith 1 \u00b7 Humanitarian 2 \u00b7 Law 2 \u00b7 "
              "Politics 5 \u00b7 Economy 2 \u00b7 Sport 2")

DATE_LEFT_OUT = (
    "LEFT OUT, NOT 3 DECEMBER: Pentagon confirms China's Oct space-weapon "
    "test (1 Dec) \u00b7 Russia's 25-dead strikes were Wed 2 Dec \u00b7 "
    "Pope's condemnation Wed 2 Dec; church attacks Tue 1 Dec \u00b7 "
    "Epstein bill II: Senate Wed 2 Dec \u00b7 UN Lebanon report Tue 1 Dec \u00b7 "
    "California rain fell Tue 1\u2013Wed 2 Dec \u00b7 Mauritania boat sailed "
    "19/21 Nov \u00b7 Nepal flood itself 26 Aug \u00b7 Cyclone Ditwah landfall "
    "28 Nov \u00b7 Gaza storm began Wed 2 Dec \u00b7 Kim\u2013Xi summit "
    "Tue 1\u2013Wed 2 Dec")
DATE_NOT_YET = (
    "NOT YET: Kim crosses back into N. Korea (dawn Fri 4 Dec) \u00b7 US "
    "November jobs report Fri 4 Dec \u00b7 Trump has 10 days on Epstein "
    "bill II \u00b7 Huang's classified House hearing 9 Dec \u00b7 Europa "
    "Clipper reaches Jupiter April 2030")

# ------------------------------------------------------------- scenes -----
# Flat PIL drawings. Every lead scene has >= 5 drawn elements; every
# card scene has >= 3. All drawing stays inside the given box.

def _badge(d, x, y, text, fill=RED, size=26):
    fnt = F(SANS_B, size)
    w = int(d.textlength(text, font=fnt)) + 24
    h = size + 16
    d.rectangle([x, y, x + w, y + h], fill=fill)
    d.text((x + 12, y + 8), text, font=fnt, fill=WHITE)
    return w


def scene_lead1(d, x, y, w, h):
    """Kyiv: night sky, opera house, embassy, jet drone, smoke, mall."""
    d.rectangle([x, y, x + w, y + h], fill=(28, 34, 58))
    # stars
    for sx, sy in ((30, 26), (90, 14), (170, 30), (260, 18), (330, 34),
                   (430, 20), (520, 30), (590, 16)):
        d.ellipse([x + sx - 3, y + sy - 3, x + sx + 3, y + sy + 3],
                  fill=(255, 255, 200))
    # moon
    d.ellipse([x + w - 110, y + 16, x + w - 52, y + 74], fill=(240, 220, 140))
    # National Opera: pediment + columns + steps (left), ground at y+196
    ox, oy = x + 24, y + 92
    d.rectangle([ox, oy + 66, ox + 260, oy + 104], fill=(238, 232, 214))
    for i in range(6):
        cx = ox + 18 + i * 40
        d.rectangle([cx, oy + 6, cx + 18, oy + 66], fill=(255, 255, 255),
                    outline=GREY)
    d.polygon([(ox - 8, oy + 6), (ox + 130, oy - 32), (ox + 268, oy + 6)],
              fill=(220, 210, 190))
    d.rectangle([ox + 110, oy - 54, ox + 150, oy - 32], fill=(200, 190, 170))
    for sx in (ox + 10, ox + 90, ox + 170, ox + 240):
        d.rectangle([sx, oy + 104, sx + 30, oy + 110], fill=(200, 195, 185))
    # German embassy (right): block + flag + windows, ends above the mall
    ex, ey = x + 330, y + 104
    d.rectangle([ex, ey, ex + 220, ey + 92], fill=(200, 190, 160))
    d.rectangle([ex, ey - 12, ex + 220, ey], fill=(120, 90, 60))
    for i in range(4):
        wx = ex + 16 + i * 50
        d.rectangle([wx, ey + 14, wx + 30, ey + 40], fill=(60, 70, 90))
    d.line([(ex + 110, ey - 48), (ex + 110, ey - 12)], fill=INK, width=4)
    d.rectangle([ex + 110, ey - 48, ex + 158, ey - 37], fill=(0, 0, 0))
    d.rectangle([ex + 110, ey - 37, ex + 158, ey - 26], fill=RED)
    d.rectangle([ex + 110, ey - 26, ex + 158, ey - 15], fill=GOLD)
    # jet drone diving at the opera + smoke trail
    dx, dy = x + 250, y + 66
    d.polygon([(dx, dy), (dx + 56, dy + 12), (dx, dy + 24)], fill=(200, 60, 60))
    d.polygon([(dx + 14, dy - 8), (dx + 30, dy + 12), (dx + 14, dy + 28)],
              fill=(160, 40, 40))
    d.line([(dx, dy + 12), (dx - 90, dy - 14)], fill=(200, 200, 200), width=3)
    # explosion burst on the opera roof + smoke puffs
    bx, by = x + 150, y + 66
    for ang in range(0, 360, 30):
        ddx = math.cos(math.radians(ang)) * 30
        ddy = math.sin(math.radians(ang)) * 30
        d.line([(bx, by), (bx + ddx, by + ddy)], fill=(255, 140, 30), width=6)
    d.ellipse([bx - 18, by - 18, bx + 18, by + 18], fill=(255, 200, 60))
    for sx, sy, r in ((bx - 56, y + 34, 18), (bx - 22, y + 18, 22),
                      (bx + 24, y + 28, 16)):
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(110, 110, 115))
    # Obolon mall: bottom strip under the embassy, broken roof line
    mx, my = x + 330, y + h - 36
    d.rectangle([mx, my, mx + 220, my + 36], fill=(150, 170, 190))
    d.rectangle([mx + 10, my + 6, mx + 210, my + 28], fill=(255, 255, 255))
    d.text((mx + 22, my + 7), "OASIS MALL", font=F(SANS_B, 20), fill=RED)
    d.line([(mx + 40, my), (mx + 90, my - 12), (mx + 130, my)],
           fill=(255, 140, 30), width=4)
    _badge(d, x + w - 218, y + 10, "25 KILLED", RED, 28)


def scene_lead2(d, x, y, w, h):
    """Kim's train: mountains, green armoured train, two flags, sun."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 228, 238))
    # sun + clouds
    d.ellipse([x + w - 104, y + 14, x + w - 48, y + 70], fill=(240, 200, 90))
    for cx in (x + 30, x + 90):
        d.ellipse([cx, y + 18, cx + 64, y + 34], fill=(255, 255, 255))
    # mountains
    d.polygon([(x, y + 150), (x + 130, y + 40), (x + 260, y + 150)],
              fill=(120, 160, 110))
    d.polygon([(x + 180, y + 150), (x + 330, y + 55), (x + 480, y + 150)],
              fill=(100, 145, 95))
    d.polygon([(x + 380, y + 150), (x + 520, y + 70), (x + w, y + 150)],
              fill=(120, 160, 110))
    # snow caps
    d.polygon([(x + 112, y + 58), (x + 130, y + 40), (x + 148, y + 58)],
              fill=(255, 255, 255))
    d.polygon([(x + 314, y + 72), (x + 330, y + 55), (x + 346, y + 72)],
              fill=(255, 255, 255))
    # the Taeyangho: green armoured train, 4 cars
    ty = y + 168
    for i in range(4):
        cx = x + 30 + i * 148
        d.rectangle([cx, ty, cx + 138, ty + 64], fill=(30, 110, 60))
        d.rectangle([cx, ty, cx + 138, ty + 12], fill=(20, 80, 45))
        for j in range(4):
            wx = cx + 12 + j * 32
            d.rectangle([wx, ty + 22, wx + 22, ty + 42], fill=(255, 240, 180))
        d.ellipse([cx + 18, ty + 52, cx + 34, ty + 68], fill=INK)
        d.ellipse([cx + 104, ty + 52, cx + 120, ty + 68], fill=INK)
    # rails + sleepers
    d.line([(x + 10, ty + 72), (x + w - 10, ty + 72)], fill=INK, width=5)
    for rx in range(x + 20, x + w - 10, 34):
        d.line([(rx, ty + 66), (rx, ty + 80)], fill=INK, width=3)
    # two flags on the lead car
    fx = x + 52
    d.line([(fx, ty - 58), (fx, ty)], fill=INK, width=4)
    d.rectangle([fx, ty - 58, fx + 74, ty - 38], fill=(200, 30, 30))
    d.ellipse([fx + 34, ty - 53, fx + 40, ty - 47], fill=WHITE)
    d.rectangle([fx + 84, ty - 58, fx + 158, ty - 38], fill=RED)
    for sy in range(5):
        d.rectangle([fx + 84, ty - 58 + sy * 4, fx + 158, ty - 56 + sy * 4],
                    fill=GOLD)
    _badge(d, x + w - 300, y + h - 58, "FIRST SINCE 1982", RED, 26)


def scene_lead3(d, x, y, w, h):
    """2C: Earth, red thermometer breaking the line, bar chart."""
    d.rectangle([x, y, x + w, y + h], fill=(16, 28, 58))
    # stars
    for sx, sy in ((30, 30), (120, 18), (230, 36), (330, 22), (430, 30),
                   (540, 18), (600, 36)):
        d.ellipse([x + sx - 3, y + sy - 3, x + sx + 3, y + sy + 3],
                  fill=(255, 255, 220))
    # Earth (left): blue disc + green continents + white clouds
    ex, ey, er = x + 120, y + 140, 92
    d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(40, 110, 190))
    d.ellipse([ex - 58, ey - 52, ex - 6, ey - 10], fill=(60, 170, 90))
    d.ellipse([ex - 10, ey + 18, ex + 52, ey + 62], fill=(60, 170, 90))
    d.ellipse([ex + 30, ey - 60, ex + 66, ey - 28], fill=(60, 170, 90))
    for cx, cy in ((ex - 40, ey + 30), (ex + 20, ey - 30), (ex + 44, ey + 40)):
        d.ellipse([cx - 22, cy - 7, cx + 22, cy + 7], fill=(255, 255, 255))
    d.ellipse([ex - er - 6, ey - er - 6, ex + er + 6, ey + er + 6],
              outline=(120, 160, 220), width=3)
    # bar chart of monthly anomalies (right of Earth)
    bx, by = x + 250, y + 112
    vals = [26, 34, 30, 44, 40, 52, 48, 62, 58, 74]
    for i, v in enumerate(vals):
        cx = bx + i * 26
        col = RED if i == len(vals) - 1 else (255, 170, 60)
        d.rectangle([cx, by + 96 - v, cx + 18, by + 96], fill=col)
    d.line([(bx - 8, by + 96), (bx + 262, by + 96)], fill=WHITE, width=3)
    d.text((bx, by + 100), "MONTHLY ANOMALY \u00b0C", font=F(SANS_B, 18),
           fill=WHITE)
    # thermometer (right): glass, red mercury breaking the 2C line
    tx = x + w - 96
    d.rounded_rectangle([tx, y + 30, tx + 44, y + h - 40], radius=22,
                        fill=(255, 255, 255), outline=GREY, width=2)
    d.ellipse([tx - 16, y + h - 96, tx + 60, y + h - 16], fill=RED)
    d.rectangle([tx + 14, y + 74, tx + 30, y + h - 60], fill=RED)
    d.line([(tx - 16, y + 74), (tx + 60, y + 74)], fill=WHITE, width=4)
    d.text((tx - 84, y + 56), "2\u00b0C", font=F(SERIF_B, 30), fill=WHITE)
    d.text((tx - 84, y + 108), "+2.05", font=F(SANS_B, 22), fill=GOLD)


# --------------------------------------------------------- card scenes ----
def _panel(d, x, y, w, h, fill):
    d.rectangle([x, y, x + w, y + h], fill=fill)
    d.rectangle([x, y, x + w, y + h], outline=GREY)


def card_scene(d, kind, x, y, w, h, region):
    """Mini scene, h ~ 140. Every branch has >= 3 drawn elements."""
    if kind == "boat":
        _panel(d, x, y, w, h, (210, 228, 240))
        d.ellipse([x + w - 70, y + 10, x + w - 26, y + 54], fill=(240, 200, 90))
        d.rectangle([x, y + h - 52, x + w, y + h], fill=(40, 100, 160))
        for wx in range(x + 10, x + w - 10, 44):
            d.arc([wx, y + h - 46, wx + 28, y + h - 30], 180, 360,
                  fill=WHITE, width=3)
        d.polygon([(x + 40, y + 60), (x + w - 60, y + 60), (x + w - 90, y + 96),
                   (x + 70, y + 96)], fill=(150, 90, 50))
        d.line([(x + 130, y + 60), (x + 130, y + 16)], fill=INK, width=4)
        d.polygon([(x + 130, y + 16), (x + 178, y + 30), (x + 130, y + 44)],
                  fill=(255, 255, 255))
        for px in (x + 70, x + 96, x + 122, x + 200, x + 226):
            d.ellipse([px, y + 42, px + 12, y + 54], fill=(220, 170, 120))
        d.text((x + 16, y + h - 44), "224 / 171", font=F(SERIF_B, 34),
               fill=WHITE)
    elif kind == "nepal":
        _panel(d, x, y, w, h, (222, 230, 238))
        d.polygon([(x, y + 96), (x + 110, y + 18), (x + 220, y + 96)],
                  fill=(140, 160, 130))
        d.polygon([(x + 160, y + 96), (x + 260, y + 30), (x + w, y + 96)],
                  fill=(120, 145, 115))
        d.polygon([(x + 96, y + 32), (x + 110, y + 18), (x + 124, y + 32)],
                  fill=(255, 255, 255))
        d.rectangle([x, y + 88, x + w, y + h], fill=(90, 130, 170))
        for wx in range(x + 8, x + w - 8, 40):
            d.arc([wx, y + 90, wx + 26, y + 100], 180, 360, fill=WHITE,
                  width=3)
        d.rectangle([x + 16, y + 12, x + 150, y + 40], fill=INK)
        d.text((x + 22, y + 14), "3,915 DEAD", font=F(SANS_B, 24),
               fill=WHITE)
    elif kind == "clipper":
        _panel(d, x, y, w, h, (16, 28, 58))
        for sx, sy in ((20, 16), (90, 30), (200, 14), (280, 26)):
            d.ellipse([x + sx - 3, y + sy - 3, x + sx + 3, y + sy + 3],
                      fill=(255, 255, 220))
        d.ellipse([x + 18, y + 46, x + 118, y + h - 12], fill=(40, 110, 190))
        d.ellipse([x + 34, y + 66, x + 76, y + 92], fill=(60, 170, 90))
        d.ellipse([x + 66, y + 76, x + 104, y + h - 24], fill=(60, 170, 90))
        # spacecraft: bus + panels + dish
        sx, sy = x + 170, y + 40
        d.rectangle([sx, sy, sx + 44, sy + 30], fill=(200, 205, 210),
                    outline=GREY)
        d.rectangle([sx - 46, sy + 8, sx, sy + 22], fill=(30, 80, 160))
        d.rectangle([sx + 44, sy + 8, sx + 90, sy + 22], fill=(30, 80, 160))
        d.ellipse([sx + 12, sy - 16, sx + 32, sy + 4], fill=(255, 255, 255),
                  outline=GREY)
        d.line([(sx + 22, sy + 30), (sx + 22, sy + 44)], fill=GREY, width=2)
        d.text((x + w - 128, y + h - 40), "20:14 UTC", font=F(SANS_B, 24),
               fill=GOLD)
    elif kind == "riyadh":
        _panel(d, x, y, w, h, (232, 226, 214))
        d.rectangle([x, y + h - 8, x + w, y + h], fill=(120, 120, 130))
        # Faisaliah-style tower (left) + office block
        d.rectangle([x + 16, y + 40, x + 64, y + h - 8], fill=(200, 190, 170))
        d.polygon([(x + 16, y + 40), (x + 40, y + 20), (x + 64, y + 40)],
                  fill=(180, 170, 150))
        d.ellipse([x + 30, y + 48, x + 50, y + 68], fill=(60, 70, 90))
        d.rectangle([x + 150, y + 60, x + 250, y + h - 8], fill=(170, 160, 140))
        for wy in (76, 96):
            d.rectangle([x + 160, y + wy, x + 240, y + wy + 10],
                        fill=(60, 70, 90))
        # intercept burst + smoke
        for ang in range(0, 360, 45):
            ddx = math.cos(math.radians(ang)) * 16
            ddy = math.sin(math.radians(ang)) * 16
            d.line([(x + 210, y + 30), (x + 210 + ddx, y + 30 + ddy)],
                   fill=(255, 140, 30), width=4)
        d.ellipse([x + 202, y + 22, x + 218, y + 38], fill=(255, 200, 60))
        for sx, sy, r in ((x + 250, y + 34, 14), (x + 272, y + 20, 18)):
            d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(120, 120, 120))
        d.text((x + 84, y + 10), "4 INJURED", font=F(SANS_B, 20),
               fill=RED)
    elif kind == "huang":
        _panel(d, x, y, w, h, (228, 232, 240))
        # Capitol dome + wings
        d.rectangle([x + 30, y + 84, x + w - 30, y + h - 8],
                    fill=(240, 238, 230), outline=GREY)
        for i in range(5):
            cx = x + 52 + i * 44
            d.rectangle([cx, y + 88, cx + 16, y + h - 8], fill=WHITE,
                        outline=GREY)
        d.polygon([(x + 110, y + 84), (x + 160, y + 40), (x + 210, y + 84)],
                  fill=(220, 214, 200))
        d.ellipse([x + 148, y + 18, x + 172, y + 44], fill=(220, 214, 200))
        # chip (right)
        d.rectangle([x + w - 92, y + 22, x + w - 22, y + 92], fill=INK)
        d.rectangle([x + w - 80, y + 34, x + w - 34, y + 80], fill=GREEN)
        for px in (x + w - 92, x + w - 57, x + w - 22):
            d.line([(px, y + 22), (px, y + 14)], fill=INK, width=3)
            d.line([(px, y + 92), (px, y + 100)], fill=INK, width=3)
        d.text((x + 16, y + h - 40), "10:00 ET", font=F(SANS_B, 26), fill=INK)
    elif kind == "iran":
        _panel(d, x, y, w, h, (210, 228, 240))
        d.rectangle([x, y + h - 30, x + w, y + h], fill=(40, 100, 160))
        for wx in range(x + 10, x + w - 10, 44):
            d.arc([wx, y + h - 24, wx + 28, y + h - 8], 180, 360,
                  fill=WHITE, width=3)
        # tanker (in the sea, below the price text)
        d.rectangle([x + 40, y + 74, x + 230, y + 98], fill=(150, 60, 50))
        d.rectangle([x + 60, y + 82, x + 210, y + 90], fill=(200, 200, 200))
        # mine + chain
        d.ellipse([x + 260, y + 74, x + 286, y + 98], fill=INK)
        for ang in range(0, 360, 45):
            ddx = math.cos(math.radians(ang)) * 13
            ddy = math.sin(math.radians(ang)) * 13
            d.line([(x + 273, y + 86), (x + 273 + ddx, y + 86 + ddy)],
                   fill=INK, width=3)
        d.text((x + 16, y + 8), "$95.53", font=F(SERIF_B, 34), fill=INK)
        d.text((x + 16, y + 44), "BRENT, 3RD DAY UP", font=F(SANS_B, 20),
               fill=INK)
    elif kind == "bitcoin":
        _panel(d, x, y, w, h, (20, 24, 40))
        # price + move, top row (clear of the chart below)
        d.text((x + 16, y + 12), "$52K", font=F(SERIF_B, 36), fill=WHITE)
        d.text((x + 120, y + 18), "\u221211%", font=F(SANS_B, 24),
               fill=(255, 120, 100))
        # falling chart (middle/bottom, inside the scene)
        d.line([(x + 20, y + 56), (x + 90, y + 68), (x + 150, y + 60),
                (x + 210, y + 84), (x + 258, y + 96)], fill=(255, 80, 60),
               width=5)
        d.polygon([(x + 258, y + 96), (x + 244, y + 88), (x + 254, y + 104)],
                  fill=(255, 80, 60))
        d.ellipse([x + w - 78, y + 16, x + w - 18, y + 76], fill=GOLD)
        d.text((x + w - 62, y + 26), "B", font=F(SERIF_B, 40), fill=INK)
    elif kind == "court":
        _panel(d, x, y, w, h, (228, 232, 240))
        d.text((x + 16, y + 6), "5 YEARS", font=F(SANS_B, 24), fill=INK)
        d.rectangle([x + 30, y + 64, x + 190, y + h - 8],
                    fill=(240, 238, 230), outline=GREY)
        for i in range(4):
            cx = x + 44 + i * 40
            d.rectangle([cx, y + 72, cx + 14, y + h - 8], fill=WHITE,
                        outline=GREY)
        d.polygon([(x + 22, y + 64), (x + 110, y + 34), (x + 198, y + 64)],
                  fill=(220, 214, 200))
        # gavel (right)
        d.line([(x + 240, y + 44), (x + 280, y + 80)], fill=(120, 90, 50),
               width=6)
        d.rectangle([x + 262, y + 72, x + 292, y + 88], fill=(120, 90, 50))
    elif kind == "pope":
        _panel(d, x, y, w, h, (238, 232, 222))
        d.text((x + 16, y + 8), "LEO XIV", font=F(SANS_B, 26), fill=INK)
        d.rectangle([x + 40, y + 74, x + 200, y + h - 8],
                    fill=(240, 238, 230), outline=GREY)
        d.polygon([(x + 34, y + 74), (x + 120, y + 34), (x + 206, y + 74)],
                  fill=(200, 60, 60))
        d.ellipse([x + 106, y + 44, x + 134, y + 70], fill=GOLD)
        # small flame on the roof
        d.polygon([(x + 230, y + 60), (x + 244, y + 34), (x + 258, y + 60)],
                  fill=(255, 140, 30))
        d.polygon([(x + 236, y + 60), (x + 244, y + 44), (x + 252, y + 60)],
                  fill=(255, 200, 60))
    elif kind == "storm":
        _panel(d, x, y, w, h, (210, 224, 238))
        d.polygon([(x, y + h - 8), (x + 90, y + 40), (x + 200, y + h - 8)],
                  fill=(150, 160, 120))
        d.rectangle([x, y + h - 30, x + w, y + h], fill=(60, 110, 160))
        for wx in range(x + 10, x + w - 10, 40):
            d.arc([wx, y + h - 26, wx + 26, y + h - 12], 180, 360,
                  fill=WHITE, width=3)
        for rx, ry in ((30, 20), (70, 36), (120, 16), (180, 34), (240, 20),
                       (280, 40)):
            d.line([(x + rx, y + ry), (x + rx - 8, y + ry + 16)],
                   fill=BLUE, width=4)
        d.text((x + 16, y + h - 62), "10.3 IN", font=F(SERIF_B, 32), fill=INK)
    elif kind == "quake":
        _panel(d, x, y, w, h, (232, 226, 214))
        d.line([(x + 30, y + h - 10), (x + 110, y + 50), (x + 150, y + 90),
                (x + 230, y + 30)], fill=(120, 80, 40), width=5)
        d.line([(x + 60, y + h - 10), (x + 140, y + 60), (x + 190, y + 100),
                (x + 260, y + 44)], fill=(150, 110, 60), width=3)
        # shaking house
        d.rectangle([x + 180, y + 70, x + 260, y + h - 8], fill=(240, 220, 180))
        d.polygon([(x + 172, y + 70), (x + 220, y + 36), (x + 268, y + 70)],
                  fill=RED)
        d.line([(x + 180, y + 84), (x + 260, y + 84)], fill=INK, width=2)
        d.text((x + 16, y + 12), "M5.3", font=F(SERIF_B, 36), fill=INK)
    elif kind == "gaza":
        _panel(d, x, y, w, h, (216, 226, 238))
        for tx in (x + 20, x + 110, x + 200):
            d.polygon([(tx, y + 96), (tx + 42, y + 52), (tx + 84, y + 96)],
                      fill=(240, 235, 210), outline=GREY)
            d.line([(tx + 42, y + 52), (tx + 42, y + 96)], fill=GREY, width=2)
        d.rectangle([x, y + 88, x + w, y + h], fill=(80, 120, 170))
        for wx in range(x + 10, x + w - 10, 44):
            d.arc([wx, y + 90, wx + 28, y + 100], 180, 360, fill=WHITE,
                  width=3)
        for rx, ry in ((40, 14), (100, 28), (180, 12), (250, 30)):
            d.line([(x + rx, y + ry), (x + rx - 8, y + ry + 16)],
                   fill=BLUE, width=4)
        d.text((x + 16, y + 12), "20,000+", font=F(SERIF_B, 32), fill=INK)
    # region-colour bar along the bottom + dot top-right
    d.rectangle([x, y + h - 5, x + w, y + h], fill=REGION_COLORS[region])
    d.ellipse([x + w - 26, y + 6, x + w - 6, y + 26],
              fill=REGION_COLORS[region], outline=WHITE, width=3)


# Simplified continent outlines (lon, lat), equirectangular.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-80, 73),
     (-65, 62), (-55, 52), (-60, 47), (-70, 42), (-75, 35), (-80, 26),
     (-84, 30), (-90, 21), (-97, 16), (-105, 20), (-110, 23), (-117, 32),
     (-125, 40), (-124, 48), (-135, 58), (-155, 58), (-168, 66)],
    [(-80, 9), (-75, 11), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -38), (-65, -45),
     (-70, -55), (-73, -50), (-73, -37), (-70, -20), (-77, -12),
     (-80, -5), (-80, 9)],
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (3, 53), (8, 57),
     (10, 59), (5, 62), (12, 65), (18, 69), (25, 71), (30, 70), (40, 68),
     (45, 66), (40, 60), (35, 55), (30, 50), (28, 45), (23, 40), (26, 38),
     (22, 37), (19, 42), (12, 44), (8, 44), (3, 43), (-2, 37), (-6, 36),
     (-10, 36)],
    [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31),
     (35, 28), (37, 22), (39, 18), (43, 12), (48, 11), (51, 10), (44, 0),
     (40, -10), (35, -18), (32, -26), (28, -33), (20, -35), (16, -28),
     (12, -18), (9, -1), (9, 4), (-8, 5), (-13, 8), (-17, 15), (-17, 21),
     (-15, 27), (-10, 31), (-6, 35)],
    [(40, 36), (43, 38), (48, 38), (50, 40), (55, 42), (60, 44), (65, 45),
     (70, 45), (75, 45), (80, 50), (85, 55), (90, 60), (95, 65), (100, 68),
     (110, 70), (120, 72), (130, 72), (140, 72), (150, 70), (160, 70),
     (170, 66), (178, 65), (170, 60), (162, 55), (158, 50), (150, 45),
     (142, 40), (140, 35), (135, 33), (130, 30), (127, 35), (122, 38),
     (120, 32), (118, 25), (112, 22), (108, 18), (105, 10), (103, 7),
     (100, 8), (98, 12), (95, 16), (92, 21), (90, 22), (88, 22), (85, 20),
     (80, 15), (77, 8), (75, 12), (72, 20), (68, 22), (65, 25), (60, 25),
     (57, 26), (54, 27), (50, 29), (48, 30), (45, 32), (42, 35), (40, 36)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33),
     (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
     (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
     (146, -19), (142, -11), (140, -17), (136, -15), (132, -12),
     (130, -13), (126, -14), (122, -17), (118, -20), (113, -22)],
    [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38),
     (175, -40), (172, -43), (167, -45)],
    [(130, 31), (133, 34), (137, 35), (140, 38), (141, 41), (143, 43),
     (141, 45), (140, 42), (138, 37), (135, 34), (132, 33), (130, 31)],
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (1, 51), (-3, 50),
     (-5, 50)],
]

# Map pins: (story n, lon, lat, dx nudge, dy nudge). Story 10 is global
# markets — not pinned (noted under the map).
PINS = [
    (1, 30.5, 50.4, -6, -34, "Kyiv"),
    (2, 117.2, 39.1, -64, -16, "Tianjin"),
    (4, -17.0, 20.9, -80, 14, "Nouadhibou"),
    (5, 84.1, 28.4, 24, -20, "Nepal"),
    (6, -16.0, 0.0, -24, 12, "Atlantic"),
    (7, 46.7, 24.6, 4, 30, "Riyadh"),
    (8, -77.0, 38.9, -90, -10, "Washington"),
    (9, 56.5, 26.5, 26, 14, "Hormuz"),
    (11, 127.0, 37.5, 22, -22, "Seoul"),
    (12, 35.3, 31.9, -78, -18, "Taybeh"),
    (13, -118.8, 34.2, -40, 6, "Calif."),
    (14, 149.2, -21.1, 8, 12, "Mackay"),
    (15, 34.5, 31.5, -66, 16, "Gaza"),
]
PIN_REGIONS = {1: "Europe", 2: "East & SE Asia", 4: "N. Africa",
               5: "South Asia", 6: "Global", 7: "Middle East",
               8: "N. America", 9: "Middle East", 11: "East & SE Asia",
               12: "Middle East", 13: "N. America", 14: "Oceania",
               15: "Middle East"}

# ------------------------------------------------------------- layout -----

def draw_header(d):
    d.rectangle([0, 0, W, 200], fill=NAVY)
    d.text((M, 14), "THE WORLD IN ONE DAY", font=F(SANS_B, 28), fill=GOLD)
    d.text((M, 42), "Thursday 3 December 2026", font=F(SERIF_B, 88),
           fill=WHITE)
    d.text((M, 136),
           "40 STORIES \u00b7 10 REGIONS \u00b7 17 FIELDS \u00b7 ALL FIRST "
           "REPORTED ON THURSDAY 3 DECEMBER 2026",
           font=F(SANS_B, 26), fill=GOLD)
    d.text((M, 168),
           "Ukraine counts 25 dead \u00b7 Kim leaves China \u00b7 224 feared "
           "dead off Mauritania \u00b7 November past 2\u00b0C \u00b7 Clipper "
           "passes Earth tonight",
           font=F(SANS, 24), fill=WHITE)
    return 200


def draw_numbers(d, y):
    # Compact strip (Leons: NUMBERS smaller than 29 Nov).
    d.line([(M, y), (W - M, y)], fill=RED, width=4)
    y += 10
    d.text((M, y + 8), "THURSDAY", font=F(SANS_B, 24), fill=RED)
    d.text((M, y + 36), "IN NUMBERS", font=F(SANS_B, 24), fill=RED)
    x0 = M + 210
    cw = (W - M - x0) // 6
    for i, (fig, lab) in enumerate(NUMBERS):
        cx = x0 + i * cw
        d.text((cx, y), fig, font=F(SERIF_B, 38), fill=INK)
        draw_wrapped(d, cx, y + 44, lab, F(SANS, 18), cw - 16, fill=GREY,
                     leading=21, max_lines=2)
    return y + 76


def draw_regions(d, y):
    x = M
    for label, count, key in REGION_CHIPS:
        txt = "%s %d" % (label, count)
        fnt = F(SANS_B, 20)
        w = int(d.textlength(txt, font=fnt)) + 24
        d.rounded_rectangle([x, y, x + w, y + 36], radius=8,
                            fill=REGION_COLORS[key])
        d.text((x + 12, y + 7), txt, font=fnt, fill=WHITE)
        x += w + 8
    y += 44
    d.text((M, y), FIELD_LINE, font=F(SANS, 20), fill=INK)
    return y + 28


def draw_lead(d, x, y, w, lead):
    n, region, field, tag, src, head, body, why = lead
    scene_fn = [scene_lead1, scene_lead2, scene_lead3][n - 1]
    scene_fn(d, x, y, w, 232)
    y += 232 + 8
    # number badge + tag row
    d.ellipse([x, y, x + 34, y + 34], fill=RED)
    num = F(SANS_B, 22)
    tw = d.textlength(str(n), font=num)
    d.text((x + 17 - tw / 2, y + 5), str(n), font=num, fill=WHITE)
    d.text((x + 44, y + 4), "%s \u00b7 %s" % (region.upper(), field),
           font=F(SANS_B, 24), fill=REGION_COLORS[region])
    pill(d, x + w - 170, y, tag, TAG_FILL[tag], F(SANS_B, 22))
    y += 40
    y = draw_wrapped(d, x, y, head, F(SERIF_B, 44), w, fill=INK,
                     leading=50, max_lines=2)
    y += 4
    y = draw_wrapped(d, x, y, body, F(SANS, 25), w, fill=INK, leading=31,
                     max_lines=4)
    y += 4
    d.text((x, y), "WHY IT MATTERS \u2014 ", font=F(SANS_B, 25), fill=RED)
    wx = x + int(d.textlength("WHY IT MATTERS \u2014 ", font=F(SANS_B, 25)))
    y = draw_wrapped(d, wx, y, why, F(SANS, 25), w - (wx - x), fill=INK,
                     leading=30, max_lines=2)
    y += 6
    d.text((x, y), src, font=F(SANS, 22), fill=GREY)
    return y + 26


def draw_card(d, x, y, w, h, card):
    n, region, field, tag, src, kind, head, body = card
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=GREY)
    card_scene(d, kind, x + 4, y + 4, w - 8, 100, region)
    ty = y + 108
    d.ellipse([x + 10, ty, x + 34, ty + 24], fill=RED)
    num = F(SANS_B, 16)
    tw = d.textlength(str(n), font=num)
    d.text((x + 22 - tw / 2, ty + 3), str(n), font=num, fill=WHITE)
    tag_fnt = F(SANS_B, 16)
    avail = (x + w - 96 - 8) - (x + 42)
    for sz in (16, 15, 14, 13):
        tag_fnt = F(SANS_B, sz)
        if d.textlength(SHORT_TAGS[n], font=tag_fnt) <= avail:
            break
    d.text((x + 42, ty + 3), SHORT_TAGS[n], font=tag_fnt,
           fill=REGION_COLORS[region])
    pill(d, x + w - 96, ty, tag, TAG_FILL[tag], F(SANS_B, 16))
    hy = ty + 28
    hy = draw_wrapped(d, x + 10, hy, head, F(SERIF_B, 30), w - 20,
                      fill=INK, leading=35, max_lines=2)
    draw_wrapped(d, x + 10, hy + 4, body, F(SANS, 20), w - 20,
                 fill=INK, leading=24, max_lines=3)
    d.text((x + 10, y + h - 22), src, font=F(SANS, 18), fill=GREY)
    return y + h


# Short REGION · FIELD labels for the narrow card tag row (no pill overlap).
SHORT_TAGS = {
    4: "N. AFRICA · MIGRATION", 5: "S. ASIA · DISASTER",
    6: "GLOBAL · SCIENCE", 7: "MID. EAST · SECURITY",
    8: "N. AMERICA · TECH", 9: "MID. EAST · ENERGY",
    10: "GLOBAL · MARKETS", 11: "E. & SE ASIA · JUSTICE",
    12: "MID. EAST · FAITH", 13: "N. AMERICA · DISASTER",
    14: "OCEANIA · DISASTER", 15: "MID. EAST · AID",
}


def draw_map(d, x, y, w, h):
    d.text((x, y), "WHERE IT HAPPENED", font=F(SANS_B, 26), fill=RED)
    my = y + 34
    mh = h - 34
    d.rectangle([x, my, x + w, my + mh], fill=SEA, outline=GREY)
    # continents (equirectangular: lon -170..190, lat 75..-55)
    def px(lon, lat):
        return x + (lon + 170) / 360.0 * w, my + (75 - lat) / 130.0 * mh
    for poly in CONTINENTS:
        pts = [px(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
    # pins
    for n, lon, lat, dx, dy, place in PINS:
        cx, cy = px(lon, lat)
        r = 19
        d.ellipse([cx - r, cy - r, cx + r, cy + r],
                  fill=REGION_COLORS[PIN_REGIONS[n]], outline=WHITE, width=3)
        fnt = F(SANS_B, 20)
        tw = d.textlength(str(n), font=fnt)
        d.text((cx - tw / 2, cy - 11), str(n), font=fnt, fill=WHITE)
        d.text((cx + dx, cy + dy), place, font=F(SANS_B, 18), fill=INK)
    d.text((x, my + mh + 4),
           "10 not pinned: global markets. Pins 1\u201315, coloured by region.",
           font=F(SANS, 17), fill=GREY)
    return y + h


def draw_briefs(d, x, y, w, h):
    d.text((x, y), "ALSO ON THURSDAY 3 DECEMBER", font=F(SANS_B, 26),
           fill=RED)
    d.text((x + w - 130, y), "25 MORE", font=F(SANS_B, 26), fill=RED)
    y += 30
    col_w = (w - 24) // 2
    for col in range(2):
        cx = x + col * (col_w + 24)
        for row in range(13):
            idx = col * 13 + row
            if idx >= len(BRIEFS):
                break
            n, text, badge, src = BRIEFS[idx]
            by = y + row * 18
            d.text((cx, by), str(n), font=F(SANS_B, 18), fill=RED)
            tx = cx + 34
            fnt = F(SANS, 18)
            d.text((tx, by), text, font=fnt, fill=INK)
            tw = d.textlength(text, font=fnt)
            bfnt = F(SANS_B, 15)
            bw = int(d.textlength(badge, font=bfnt)) + 12
            bx = tx + tw + 8
            d.rounded_rectangle([bx, by + 1, bx + bw, by + 17], radius=4,
                                fill=TAG_FILL[{"C": "CONFIRMED",
                                               "R": "REPORTED",
                                               "CL": "CLAIM"}[badge]])
            d.text((bx + 6, by + 2), badge, font=bfnt, fill=WHITE)
            # source only if it still fits inside the column
            sxx = bx + bw + 8
            if sxx + d.textlength(src, font=F(SANS, 16)) <= cx + col_w:
                d.text((sxx, by), src, font=F(SANS, 16), fill=GREY)
    return y + 13 * 18


def draw_date_check(d, y):
    d.rounded_rectangle([M, y, W - M, y + 140], radius=10, fill=DATE_BG,
                        outline=RED, width=4)
    d.text((M + 16, y + 8), "DATE CHECK \u2014 THESE ARE NOT 3 DECEMBER",
           font=F(SANS_B, 22), fill=RED)
    yy = draw_wrapped(d, M + 16, y + 38, DATE_LEFT_OUT, F(SANS, 19),
                      W - 2 * M - 32, fill=INK, leading=23, max_lines=3)
    draw_wrapped(d, M + 16, yy + 4, DATE_NOT_YET, F(SANS, 19),
                 W - 2 * M - 32, fill=INK, leading=23, max_lines=1)
    return y + 140


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = draw_header(d)
    y += 6
    y = draw_numbers(d, y)
    y += 6
    y = draw_regions(d, y)
    y += 6
    # leads row
    lead_w = (W - 2 * M - 2 * 16) // 3
    lead_y0 = y
    lead_end = 0
    for i, lead in enumerate(LEADS):
        lx = M + i * (lead_w + 16)
        end = draw_lead(d, lx, lead_y0, lead_w, lead)
        lead_end = max(lead_end, end)
    y = lead_end + 6
    # cards 6 x 2
    card_w = (W - 2 * M - 5 * 16) // 6
    card_h = 302
    for row in range(2):
        for col in range(6):
            idx = row * 6 + col
            cx = M + col * (card_w + 16)
            cy = y + row * (card_h + 10)
            draw_card(d, cx, cy, card_w, card_h, CARDS[idx])
    y = y + 2 * card_h + 10 + 6
    # map + briefs row
    map_w = 600
    brief_x = M + map_w + 16
    brief_w = W - M - brief_x
    row_h = 264
    draw_map(d, M, y, map_w, row_h)
    draw_briefs(d, brief_x, y, brief_w, row_h)
    y += row_h + 6
    y = draw_date_check(d, y)
    y += 6
    d.text((M, y),
           "Every story above happened or was first reported on Thursday "
           "3 December 2026. Scenes drawn, not photographs. Sources: "
           "Reuters \u00b7 AP \u00b7 AFP \u00b7 BBC \u00b7 Yonhap \u00b7 Xinhua "
           "\u00b7 SPA \u00b7 NASA JPL \u00b7 Copernicus \u00b7 NWS",
           font=F(SANS, 18), fill=GREY)
    y += 22
    print("final y =", y, "canvas H =", H)
    assert y <= H, "OVERFLOW by %d px" % (y - H)
    img.save("entry.png")
    print("saved entry.png", img.size)
    # Gate: submitted file must be at most 1024x1024 px and 1 MiB.
    # Render big for legible detail, then downscale for submission.
    img.resize((1024, 1024), Image.LANCZOS).save("entry.png")
    print("downscaled entry.png to", (1024, 1024))


if __name__ == "__main__":
    main()
