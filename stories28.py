#!/usr/bin/env python3
"""Render the news-image-20261128 poster: 'Saturday 28 November 2026 in one front page'.

Adapted from the news-image-20261127 v2 pipeline (draw27.py/stories27.py).
42 stories / 9 regions, all verified first-published 28 Nov 2026 per
~/workspace/makefun/news-research-20261128.md (data to 01:20 UTC — a "day so
far" edition). NO Indonesia theme. Deterministic: no timestamps in the image
(the cut-off is a fixed string), no randomness. Output: 1024x1024 RGB PNG.

Structure (winner pattern from news-image-20261123/25 post-mortems):
3 leads + 10 smalls + 29 ALSO + data strip + UTC strip + DATE CHECK + pinned map
+ region bar + sources/certainty footer. 42 stories, 9 regions.
Legibility rule: no text below 10px; every line width-checked in code.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"
CUTOFF = "data to 01:20 UTC"

INK = (26, 26, 26)
PAPER = (247, 243, 234)
PAPER2 = (255, 252, 245)
RED = (185, 28, 28)
NAVY = (30, 58, 95)
GREY = (110, 105, 95)
LINE = (200, 192, 178)
CHIP = (232, 226, 212)

FONT_DIR = "/usr/share/fonts/truetype/noto/"
F_COND = FONT_DIR + "NotoSans-Condensed.ttf"
F_CONDB = FONT_DIR + "NotoSans-CondensedBold.ttf"
F_CONDEB = FONT_DIR + "NotoSans-CondensedExtraBold.ttf"
F_REG = FONT_DIR + "NotoSans-Regular.ttf"
F_BOLD = FONT_DIR + "NotoSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


WARNINGS = []


def warn(msg):
    WARNINGS.append(msg)
    print("WARN:", msg)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines, warns if a single word is too wide."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            if draw.textlength(w, font=fnt) > max_w:
                warn(f"word too wide: {w!r}")
                lines.append(w)
            else:
                cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_text(draw, text, fnt, max_w, max_lines=None, label=""):
    """Wrap text; warn if it exceeds max_lines or any line is too wide."""
    lines = wrap(draw, text, fnt, max_w)
    if max_lines is not None and len(lines) > max_lines:
        warn(f"{label}: {len(lines)} lines > {max_lines}: {text[:60]!r}")
    return lines


# ---------------------------------------------------------------- stories
# Fields: n, region, pin headline (short), body, source, kind, lat, lon
# kind: lead | small | also. lat/lon for the map pin.
LEADS = [
    dict(n=1, region="EAST ASIA",
         head="TAIWAN VOTES AS CHINA WATCHES",
         body="Voters in 22 cities and counties pick mayors and magistrates in a barometer ahead of the 2028 presidential race; 30 Chinese jets were detected near the island a day earlier.",
         src="Reuters", lat=23.7, lon=121.0),
    dict(n=2, region="OCEANIA",
         head="VICTORIA VOTES \u2014 2.6M ALREADY CAST",
         body="Victorians elect 88 lower-house and 40 upper-house seats; polls tip a historic Coalition win and a One Nation breakthrough as early voting smashes records.",
         src="Victorian Electoral Commission", lat=-37.8, lon=145.0),
    dict(n=3, region="SOUTH ASIA",
         head="INDIA'S PARLIAMENT TO GROW BY HALF",
         body="The Union cabinet clears a bill raising Lok Sabha strength by 50% and expanding state assemblies, while advancing one-third reservation of seats for women.",
         src="Jagran Josh", lat=28.6, lon=77.2),
]

SMALLS = [
    dict(n=4, region="EAST ASIA",
         head="JAPAN UNLOCKS \u2018CELL MEMORY\u2019",
         body="A six-fragment protein shows how DNMT1 guards DNA methylation.",
         src="JAPAN.co.jp", lat=35.7, lon=139.7),
    dict(n=5, region="EAST ASIA",
         head="CHINA VOWS \u2018RESOLUTE\u2019 ACTION IN SOUTH CHINA SEA",
         body="Beijing: sovereignty defence is lawful; countering will continue.",
         src="China Daily / Xinhua", lat=15.0, lon=114.0),
    dict(n=6, region="EAST ASIA",
         head="SEOUL WATCHES FOR KIM TRIP TO CHINA",
         body="Seoul watches Pyongyang\u2013Beijing ties after Dandong emergency order.",
         src="Aju Press", lat=37.6, lon=127.0),
    dict(n=7, region="SOUTH ASIA",
         head="$254M FASHION ORDERS SHIFT TO INDIA",
         body="Brands shift ~$254m of orders from Bangladesh, mostly to India.",
         src="The Hindu", lat=19.1, lon=72.9),
    dict(n=8, region="SOUTHEAST ASIA",
         head="BATANES VOTES IN SPECIAL POLL",
         body="Four vie for one Batanes congress seat after Rep. Gato's death.",
         src="PNA", lat=20.5, lon=122.0),
    dict(n=9, region="SOUTHEAST ASIA",
         head="220 RIDERS STOPPED IN TUAS SWEEP",
         body="Tuas Checkpoint sweep nets 220 riders; fines issued on the spot.",
         src="Little Big Red Dot", lat=1.3, lon=103.6),
    dict(n=10, region="NORTH AMERICA",
         head="SHARKS END VEGAS' PERFECT RUN IN SAN JOSE",
         body="4-3 win ends Vegas' perfect San Jose run (was 16-0-3).",
         src="Reuters", lat=37.3, lon=-121.9),
    dict(n=11, region="NORTH AMERICA",
         head="CHISHOLM JOINS BLUE JAYS, 1 YR, $20M",
         body="Two-time All-Star signs a one-year, $20m deal with Toronto.",
         src="Reuters", lat=43.7, lon=-79.4),
    dict(n=12, region="OCEANIA",
         head="NZ 330/8 AT LUNCH, DAY 2 VS INDIA",
         body="NZ 330/8 at lunch on day two of the Christchurch Test.",
         src="Reuters", lat=-43.5, lon=172.6),
    dict(n=13, region="MIDDLE EAST",
         head="MSF: TWO COLLEAGUES KILLED IN GAZA CLINIC STRIKE",
         body="Two guards killed in a Friday-night strike on its Gaza clinic.",
         src="MSF / Anadolu", lat=31.4, lon=34.4),
]

ALSO = [
    (14, "EAST ASIA", "Japan seeks India test site for Type 25 missile", "Inovatif.eu", 21.0, 78.0),
    (15, "SOUTH ASIA", "Rohit Sharma back as Mumbai Indians captain for IPL 2027", "Observer Voice", 19.1, 72.9),
    (16, "SOUTHEAST ASIA", "Driver at 192 km/h admits guilt over rider's death", "Goody Feed", 1.35, 103.8),
    (17, "SOUTHEAST ASIA", "Malaysia tightens semiconductor trade rules; drug push to bases", "Pocket News", 3.1, 101.7),
    (18, "OCEANIA", "Australia revives Antarctica logistics pact with China", "SCMP / ABC", -35.3, 149.1),
    (19, "OCEANIA", "Boy, 13, killed by ute in Airds; driver charged", "thewest.com.au", -34.0, 150.8),
    (20, "OCEANIA", "Sydney police raid 10 homes in organised-crime operation", "thewest.com.au", -33.9, 151.2),
    (21, "OCEANIA", "Armed men storm Sydney home, shots fired, 1 hurt", "thewest.com.au", -33.9, 151.2),
    (22, "OCEANIA", "Airline staff strike at four major Australian airports", "thewest.com.au", -33.9, 151.2),
    (23, "OCEANIA", "Senate overturns backpacker visa reform inquiry", "thewest.com.au", -35.3, 149.1),
    (24, "OCEANIA", "NSW fire ant infestation \u2018bigger and more complex\u2019", "thewest.com.au", -32.0, 148.0),
    (25, "OCEANIA", "Australian beef shifts: more cattle finished in feedlots", "Mirage News", -27.5, 153.0),
    (26, "OCEANIA", "New charges against \u2018killer cop\u2019 can be revealed", "thewest.com.au", -33.9, 151.2),
    (27, "NORTH AMERICA", "Avalanche rally past Wild 4-3 in shootout", "Reuters", 39.7, -105.0),
    (28, "NORTH AMERICA", "Kings beat Ducks 5-3 in \u2018Freeway Faceoff\u2019", "Reuters", 34.0, -118.2),
    (29, "NORTH AMERICA", "Pope buzzer-beater lifts Texas A&M past Marquette 78-76", "Reuters", 25.1, -77.3),
    (30, "NORTH AMERICA", "No. 12 Kansas beats Villanova 65-50", "Reuters", 38.97, -95.2),
    (31, "NORTH AMERICA", "Gonzalez hits back at Rodgers over \u2018embarrassing\u2019 text", "HITC", 40.4, -80.0),
    (32, "CARIBBEAN", "Jamaica qualify for Women's World Cup 2027 after 3-0 win", "Reuters", 17.9, -76.8),
    (33, "EUROPE", "Ukraine foils Russian encirclement plan in Kharkiv", "112.ua", 49.99, 36.2),
    (34, "EUROPE", "Die Linke attacks German pension subsidy cuts", "OSNA.fm", 52.5, 13.4),
    (35, "EUROPE", "SPD, Greens, Left slam failed EU budget summit", "OSNA.fm", 52.5, 13.4),
    (36, "EUROPE", "Storm warning for parts of Germany, coastal flood risk", "DWD", 53.6, 10.0),
    (37, "EUROPE", "Speculation grows over Aigner as German Federal President", "The Munich Eye", 48.1, 11.6),
    (38, "EUROPE", "Ukraine proposes Black Sea ceasefire, awaits Russia reply", "Wealth Adviser", 46.5, 30.7),
    (39, "AFRICA", "Obasanjo \u2018uncomfortable\u2019 with Tinubu's achievements", "eNews.com.ng", 9.1, 7.5),
    (40, "AFRICA", "Governor Fintiri urges LCCN to uphold interfaith harmony", "eNews / AFP", 9.2, 12.5),
    (41, "AFRICA", "CITAD urges Nigerian youth to challenge social norms", "eNews.com.ng", 12.0, 8.5),
    (42, "AFRICA", "INEC promises free, fair, credible 2027 polls in Nasarawa", "eNews / AFP", 8.5, 8.5),
]

REGIONS = ["EUROPE", "MIDDLE EAST", "NORTH AMERICA", "CARIBBEAN",
           "EAST ASIA", "SOUTH ASIA", "SOUTHEAST ASIA", "AFRICA",
           "OCEANIA"]

DATA_STRIP = [
    ("22", "Taiwan cities\nvoting today"),
    ("2.6M", "early votes cast\nin Victoria"),
    ("50%", "Lok Sabha growth\napproved"),
    ("$254M", "fashion orders\nshift to India"),
    ("220", "riders stopped\nat Tuas"),
    ("330/8", "NZ at lunch\n2nd Test"),
]

UTC_STRIP = [
    ("00:16", "Die Linke hits\npension cuts"),
    ("00:24", "NZ 330/8\nat lunch"),
    ("00:43", "Japan eyes India\nmissile test site"),
    ("00:57", "Kyiv offers Black\nSea ceasefire"),
    ("01:06", "Kharkiv holds\nagainst Russia"),
]

DATE_CHECK = [
    ("NZ election deadlock", "27 Nov"),
    ("Macy\u2019s parade moved", "25\u201327 Nov"),
    ("Black Friday $13bn", "dateline 27 Nov"),
    ("Kuwait drone strike", "first reported 26 Nov"),
    ("EU budget summit fails", "26 Nov"),
    ("Australia gas law", "27 Nov"),
]

SOURCES = ("Sources: Reuters, JAPAN.co.jp, China Daily, Aju Press, Jagran Josh, The Hindu, Observer Voice, "
           "PNA, Little Big Red Dot, Goody Feed, Pocket News, VEC, thewest.com.au, Mirage News, OSNA.fm, "
           "112.ua, Wealth Adviser, The Munich Eye, eNews.com.ng, HITC, SCMP / ABC, MSF / Anadolu. "
           "Claims marked REPORTED are attributed, not verified. Day so far: stories first "
           "reported on 28 Nov 2026 in any time zone.")
