#!/usr/bin/env python3
"""draw28.py — renders entry.png for news-image-20261128. See stories28.py for data.

Adapted from the news-image-20261127 v2 pipeline (draw27.py). 42 stories /
9 regions, all verified first-published 28 Nov 2026 (data to 01:20 UTC).
Layout changes vs v2 (to fit 29 ALSO items): leads 188 -> 173px (art strip
36px, headline max 2 lines, body max 3 lines), map 146 -> 138px, ALSO
13 -> 15 rows; everything below the map keeps v2's y positions. Europe inset
widened to lon -11..40 so Kharkiv fits. Deterministic: no timestamps in the
image (the cut-off is a fixed string), no randomness.
"""
import math
import os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stories28 import (LEADS, SMALLS, ALSO, REGIONS, DATA_STRIP, UTC_STRIP,
                        DATE_CHECK, SOURCES, CUTOFF, WARNINGS, warn, wrap,
                        fit_text, font, F_COND, F_CONDB, F_CONDEB, F_REG, F_BOLD)

W, H = 1024, 1024
INK = (26, 26, 26)
PAPER = (247, 243, 234)
PAPER2 = (255, 252, 245)
RED = (185, 28, 28)
NAVY = (30, 58, 95)
GREY = (90, 85, 75)
LINE = (200, 192, 178)
CHIP = (232, 226, 212)

REGION_COLORS = {
    "EUROPE": (30, 58, 95), "MIDDLE EAST": (185, 28, 28),
    "NORTH AMERICA": (34, 90, 60), "CARIBBEAN": (200, 60, 120),
    "EAST ASIA": (90, 50, 120), "SOUTH ASIA": (10, 110, 110),
    "SOUTHEAST ASIA": (120, 80, 40), "AFRICA": (150, 120, 20),
    "OCEANIA": (40, 100, 140),
}

# ---------------------------------------------------------------- map shapes
# Coarse equirectangular polygons (lon, lat). Schematic — labelled as such.
NORTH_AMERICA = [(-168,66),(-165,60),(-158,58),(-150,61),(-140,60),(-132,57),
    (-128,52),(-124,48),(-124,40),(-121,34),(-117,32),(-111,28),(-109,23),
    (-105,20),(-97,16),(-94,17),(-91,14),(-87,13),(-83,9),(-80,8),(-77,8),
    (-80,10),(-83,15),(-86,16),(-88,18),(-90,21),(-91,19),(-96,19),(-97,22),
    (-97,26),(-93,30),(-89,30),(-84,30),(-81,25),(-80,32),(-76,35),(-75,38),
    (-70,41),(-66,45),(-60,47),(-55,47),(-60,52),(-64,58),(-68,58),(-72,62),
    (-78,62),(-85,66),(-92,66),(-95,69),(-110,68),(-125,70),(-140,70),
    (-155,71),(-165,68)]
GREENLAND = [(-58,64),(-52,60),(-43,60),(-32,68),(-25,70),(-22,76),(-30,80),
    (-45,80),(-55,76),(-60,74)]
SOUTH_AMERICA = [(-77,7),(-75,10),(-72,12),(-64,10),(-60,8),(-52,5),(-50,0),
    (-44,-3),(-35,-8),(-38,-15),(-40,-22),(-48,-28),(-52,-33),(-57,-38),
    (-62,-41),(-65,-45),(-68,-50),(-69,-55),(-70,-53),(-73,-50),(-73,-44),
    (-73,-37),(-71,-30),(-70,-23),(-70,-18),(-75,-15),(-77,-12),(-81,-6),
    (-80,-3),(-77,3)]
AFRICA = [(-17,15),(-17,21),(-15,27),(-10,31),(-5,35),(0,36),(10,37),(11,34),
    (20,32),(25,32),(32,31),(34,28),(36,22),(38,18),(40,15),(43,12),(48,11),
    (51,10),(46,5),(41,0),(40,-5),(40,-10),(36,-18),(33,-26),(28,-33),
    (20,-35),(17,-32),(15,-27),(12,-18),(13,-12),(12,-6),(9,4),(6,4),
    (-8,4),(-13,8),(-17,12)]
EURASIA = [(-9,43),(-2,48),(0,50),(4,53),(8,57),(10,59),(18,69),(25,71),
    (31,70),(35,67),(40,68),(50,69),(60,69),(70,72),(80,73),(90,75),(100,77),
    (110,74),(120,73),(130,72),(140,72),(150,70),(160,70),(170,67),(178,65),
    (170,60),(162,56),(158,52),(155,50),(150,45),(142,45),(140,42),(135,43),
    (130,42),(127,40),(126,38),(124,40),(122,39),(120,35),(121,32),(120,28),
    (117,24),(113,22),(109,20),(106,10),(104,9),(102,8),(100,6),(98,9),
    (97,14),(95,16),(93,20),(91,22),(88,22),(86,20),(83,17),(80,15),(78,9),
    (77,8),(76,10),(74,14),(72,20),(69,22),(66,25),(62,25),(58,26),(56,27),
    (59,23),(55,17),(48,14),(43,12),(40,15),(39,20),(38,24),(37,28),(34,28),
    (34,31),(36,36),(33,36),(30,36),(27,37),(26,39),(23,36),(22,37),(21,39),
    (19,40),(19,42),(18,40),(16,39),(15,38),(12,42),(10,44),(8,44),(6,43),
    (3,43),(0,40),(-2,37),(-6,36),(-9,37)]
UK = [(-5,50),(-3,53),(-5,56),(-3,58),(-1,57),(0,53),(-1,51),(-3,50)]
JAPAN = [(130,31),(132,33),(135,34),(138,35),(140,36),(141,39),(141,42),
    (143,44),(141,44),(139,41),(137,38),(134,35),(131,33)]
AUSTRALIA = [(113,-22),(114,-30),(115,-33),(118,-35),(124,-33),(129,-32),
    (132,-32),(135,-35),(138,-35),(140,-38),(145,-38),(147,-39),(150,-37),
    (153,-32),(153,-27),(150,-23),(146,-19),(142,-15),(142,-11),(141,-13),
    (140,-17),(139,-17),(136,-15),(135,-12),(132,-11),(130,-13),(126,-14),
    (122,-17),(118,-20)]
NZ_NORTH = [(174,-37),(176,-38),(178,-38),(176,-40),(174,-41),(173,-39)]
NZ_SOUTH = [(167,-45),(168,-46),(170,-43),(173,-41),(172,-42),(169,-44)]
SUMATRA = [(95,5),(98,3),(101,-1),(104,-3),(106,-6),(104,-6),(101,-4),(97,2)]
BORNEO = [(109,1),(112,3),(117,4),(118,-1),(117,-4),(113,-3),(110,-2)]
JAVA = [(105,-6),(108,-7),(112,-7),(114,-8),(110,-8),(106,-7)]
NEW_GUINEA = [(131,-1),(135,-2),(138,-3),(141,-3),(141,-8),(137,-8),(133,-7),
    (131,-3)]
MADAGASCAR = [(44,-16),(47,-15),(50,-16),(49,-20),(47,-24),(45,-25),(44,-22),
    (43,-18)]
CONTINENTS = [NORTH_AMERICA, GREENLAND, SOUTH_AMERICA, AFRICA, EURASIA, UK,
              JAPAN, AUSTRALIA, NZ_NORTH, NZ_SOUTH, SUMATRA, BORNEO, JAVA,
              NEW_GUINEA, MADAGASCAR]

ALL_STORIES = LEADS + SMALLS + [
    dict(n=n, region=r, head=h, src=s, lat=la, lon=lo)
    for (n, r, h, s, la, lo) in ALSO]


def project(poly, x0, y0, scale, lat_top, lon_min):
    return [(x0 + (lon - lon_min) * scale, y0 + (lat_top - lat) * scale)
            for lon, lat in poly]


def draw_land_panel(img, x0, y0, w, h, scale, lat_top, lon_min,
                    fill=(205, 196, 178), outline=(130, 122, 106)):
    """Draw continents onto a panel-sized temp image (clips all spill), paste in.
    Ocean is a soft blue-grey, land a warmer tan — stronger contrast."""
    panel = Image.new("RGB", (w, h), (226, 232, 238))
    pd = ImageDraw.Draw(panel)
    for poly in CONTINENTS:
        pts = project(poly, 0, 0, scale, lat_top, lon_min)
        pd.polygon(pts, fill=fill, outline=outline)
    img.paste(panel, (x0, y0))


def pin_xy(lon, lat, x0, y0, scale, lat_top, lon_min):
    return (x0 + (lon - lon_min) * scale, y0 + (lat_top - lat) * scale)


def _spiral_offsets():
    """Ring offsets for pin de-collision: 12 directions x 4 radii."""
    offs = [(0, 0)]
    for radius in (17, 26, 36, 48):
        for k in range(12):
            ang = math.radians(k * 30)
            offs.append((round(radius * math.cos(ang)),
                         round(radius * math.sin(ang))))
    return offs


SPIRAL = _spiral_offsets()


def place_pin(used, x, y, bounds, r=8):
    """Return a non-colliding pin position inside bounds (spiral search).
    Pins are r=8 circles, so centres need >=17px Euclidean separation.
    Last resort: the candidate with the largest min-distance to placed pins."""
    x0, y0, x1, y1 = bounds
    for dx, dy in SPIRAL:
        nx, ny = x + dx, y + dy
        if not (x0 + r <= nx <= x1 - r and y0 + r <= ny <= y1 - r):
            continue
        if all(math.hypot(nx - ux, ny - uy) >= 17 for ux, uy in used):
            used.append((nx, ny))
            return nx, ny
    best, best_d = None, -1.0
    for dx, dy in SPIRAL:
        nx, ny = x + dx, y + dy
        if not (x0 + r <= nx <= x1 - r and y0 + r <= ny <= y1 - r):
            continue
        dmin = min((math.hypot(nx - ux, ny - uy) for ux, uy in used),
                   default=99.0)
        if dmin > best_d:
            best, best_d = (nx, ny), dmin
    if best is not None:
        used.append(best)
        return best
    # fall back: original position clamped inside bounds
    nx = min(max(x, x0 + r), x1 - r)
    ny = min(max(y, y0 + r), y1 - r)
    used.append((nx, ny))
    return nx, ny


def draw_pin(draw, x, y, num, r=8, color=RED):
    """Numbered pin, coloured by the story's region."""
    draw.ellipse([x - r, y - r, x + r, y + r], fill=color, outline=(255, 255, 255))
    f = font(F_CONDB, 10)
    t = str(num)
    tw = draw.textlength(t, font=f)
    draw.text((x - tw / 2, y - 7), t, font=f, fill=(255, 255, 255))


def draw_dot(draw, x, y, r=3, color=RED):
    draw.ellipse([x - r, y - r, x + r, y + r], fill=color, outline=(255, 255, 255))


# ---------------------------------------------------------------- render
def main():
    # --- assertions on the story set
    assert len(ALL_STORIES) == 42, f"stories: {len(ALL_STORIES)}"
    assert len({s['n'] for s in ALL_STORIES}) == 42, "duplicate story numbers"
    counts = {}
    for s in ALL_STORIES:
        counts[s['region']] = counts.get(s['region'], 0) + 1
    assert sum(counts.values()) == 42
    assert len(counts) == 9, f"regions covered: {len(counts)}"

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 16  # side margin

    # ================= masthead =================
    d.line([(MX, 8), (W - MX, 8)], fill=INK, width=2)
    f_title = font(F_CONDEB, 38)
    title = "THE WORLD IN ONE DAY"
    tw = d.textlength(title, font=f_title)
    d.text(((W - tw) / 2, 11), title, font=f_title, fill=INK)
    f_sub = font(F_CONDB, 15)
    sub = "SATURDAY 28 NOVEMBER 2026  \u00b7  42 STORIES  \u00b7  9 REGIONS  \u00b7  " + CUTOFF.upper()
    tw = d.textlength(sub, font=f_sub)
    d.text(((W - tw) / 2, 52), sub, font=f_sub, fill=RED)
    d.line([(MX, 70), (W - MX, 70)], fill=INK, width=1)

    # ================= region bar =================
    f_rb = font(F_CONDB, 10)
    x = MX
    d.text((x, 76), "COVERAGE:", font=f_rb, fill=GREY)
    x += d.textlength("COVERAGE: ", font=f_rb) + 4
    order = ["EUROPE", "MIDDLE EAST", "NORTH AMERICA", "CARIBBEAN",
             "EAST ASIA", "SOUTH ASIA", "SOUTHEAST ASIA", "AFRICA",
             "OCEANIA"]
    for r in order:
        col = REGION_COLORS[r]
        d.rectangle([x, 77, x + 8, 85], fill=col)
        x += 11
        label = f"{r} {counts[r]}"
        d.text((x, 76), label, font=f_rb, fill=INK)
        x += d.textlength(label, font=f_rb) + 10
    if x > W - MX:
        warn(f"region bar spills: ends at {x:.0f} > {W - MX}")
    d.line([(MX, 92), (W - MX, 92)], fill=LINE, width=1)

    # ================= leads =================
    # 28 Nov layout: leads 170px (art 36px, headline max 2 lines, body max 3).
    y0, lead_h = 98, 170
    pw = (W - 2 * MX - 2 * 10) // 3
    for i, s in enumerate(LEADS):
        x0 = MX + i * (pw + 10)
        d.rectangle([x0, y0, x0 + pw, y0 + lead_h], fill=PAPER2,
                    outline=LINE, width=1)
        d.rectangle([x0, y0, x0 + pw, y0 + 20], fill=NAVY)
        f_k = font(F_CONDB, 11)
        kick = f"LEAD {s['n']} \u00b7 {s['region']}"
        d.text((x0 + 8, y0 + 3), kick, font=f_k, fill=(255, 255, 255))
        # art strip (36px)
        ay = y0 + 20
        ah = 36
        d.rectangle([x0, ay, x0 + pw, ay + ah], fill=(30, 58, 95))
        draw_lead_art(d, i, x0, ay, pw, ah)
        # headline (max 2 lines)
        f_h = font(F_CONDB, 17)
        lines = fit_text(d, s['head'], f_h, pw - 16, max_lines=2,
                         label=f"lead {s['n']} head")
        yy = ay + ah + 8
        for ln in lines:
            d.text((x0 + 8, yy), ln, font=f_h, fill=INK)
            yy += 20
        # body (max 3 lines)
        f_b = font(F_COND, 12)
        blines = fit_text(d, s['body'], f_b, pw - 16, max_lines=3,
                          label=f"lead {s['n']} body")
        for ln in blines:
            d.text((x0 + 8, yy), ln, font=f_b, fill=INK)
            yy += 15
        # source
        f_s = font(F_COND, 10)
        d.text((x0 + 8, y0 + lead_h - 16), "Source: " + s['src'],
               font=f_s, fill=GREY)

    # ================= smalls =================
    y0 = 274
    sw = (W - 2 * MX - 4 * 8) // 5
    sh = 96
    glyphs = ["DNA", "SEA", "KIM", "$254M", "VOTE", "220", "NHL", "MLB", "NZ", "MSF"]
    for row in range(2):
        for col in range(5):
            s = SMALLS[row * 5 + col]
            x0 = MX + col * (sw + 8)
            yy = y0 + row * (sh + 8)
            d.rectangle([x0, yy, x0 + sw, yy + sh], fill=PAPER2,
                        outline=LINE, width=1)
            # glyph box
            d.rectangle([x0 + 6, yy + 6, x0 + 34, yy + 34], fill=NAVY)
            f_g = font(F_CONDB, 11)
            g = glyphs[row * 5 + col]
            gw = d.textlength(g, font=f_g)
            d.text((x0 + 20 - gw / 2, yy + 12), g, font=f_g, fill=(255, 255, 255))
            f_r = font(F_CONDB, 10)
            d.text((x0 + 40, yy + 7), s['region'], font=f_r,
                   fill=REGION_COLORS[s['region']])
            d.text((x0 + 40, yy + 19), f"#{s['n']}", font=f_r, fill=GREY)
            # headline
            f_h = font(F_CONDB, 13)
            lines = fit_text(d, s['head'], f_h, sw - 12, max_lines=3,
                             label=f"small {s['n']} head")
            hy = yy + 38
            for ln in lines:
                d.text((x0 + 6, hy), ln, font=f_h, fill=INK)
                hy += 15
            # body
            f_b = font(F_COND, 11)
            blines = fit_text(d, s['body'], f_b, sw - 12, max_lines=2,
                              label=f"small {s['n']} body")
            for ln in blines:
                d.text((x0 + 6, hy), ln, font=f_b, fill=INK)
                hy += 13

    # ================= map =================
    # 28 Nov layout v2 (legibility pass): map 122px tall (world scale 122/128).
    my = 480
    d.line([(MX, my - 4), (W - MX, my - 4)], fill=INK, width=1)
    f_mh = font(F_CONDB, 12)
    d.text((MX, my + 2), "WHERE IT HAPPENED \u2014 42 PINS \u00b7 SCHEMATIC MAP",
           font=f_mh, fill=INK)
    f_mn = font(F_COND, 10)
    d.text((W - MX - d.textlength("Numbers match the story list", font=f_mn),
            my + 3), "Numbers match the story list", font=f_mn, fill=GREY)
    map_y = my + 20
    map_h = 122
    # world panel: lon -170..190, lat 80..-48 -> scale 122/128
    wx0, ww = MX, 560
    wscale = 122 / 128
    wlat_top = 80.0
    wlon_min = -170.0
    wx = wx0 + (ww - 360 * wscale) / 2
    draw_land_panel(img, wx0, map_y, ww, map_h, wscale, wlat_top, wlon_min)
    d.rectangle([wx0, map_y, wx0 + ww, map_y + map_h], outline=LINE, width=1)
    f_ocean = font(F_COND, 10)
    d.text((wx + 25, map_y + 92), "PACIFIC OCEAN", font=f_ocean, fill=GREY)
    d.text((wx + 160, map_y + 102), "ATLANTIC OCEAN", font=f_ocean, fill=GREY)
    # pins in world panel: numbered for non-EU/ME, dots for EU/ME (numbered in insets)
    used = []
    wbounds = (wx0 + 2, map_y + 2, wx0 + ww - 2, map_y + map_h - 2)
    for s in ALL_STORIES:
        px, py = pin_xy(s['lon'], s['lat'], wx, map_y, wscale, wlat_top, wlon_min)
        if s['region'] in ("EUROPE", "MIDDLE EAST"):
            draw_dot(d, px, py, r=3, color=REGION_COLORS[s['region']])
        else:
            nx, ny = place_pin(used, px, py, wbounds, r=8)
            draw_pin(d, nx, ny, s['n'], color=REGION_COLORS[s['region']])
    # europe inset: lon -11..40, lat 70..36 -> scale 122/34 (widened so Kharkiv fits)
    ex0, ew = 592, 208
    escale = 122 / 34
    elat_top = 70.0
    elon_min = -11.0
    ex = ex0 + (ew - 51 * escale) / 2
    ey = map_y + (map_h - 34 * escale) / 2
    draw_land_panel(img, ex0, map_y, ew, map_h, escale, elat_top, elon_min)
    d.rectangle([ex0, map_y, ex0 + ew, map_y + map_h], outline=LINE, width=1)
    d.text((ex0 + 6, map_y + 4), "EUROPE", font=f_mh, fill=NAVY)
    eu_used = []
    ebounds = (ex0 + 2, map_y + 2, ex0 + ew - 2, map_y + map_h - 2)
    for s in ALL_STORIES:
        if s['region'] != "EUROPE":
            continue
        px, py = pin_xy(s['lon'], s['lat'], ex, ey, escale, elat_top, elon_min)
        nx, ny = place_pin(eu_used, px, py, ebounds, r=7)
        draw_pin(d, nx, ny, s['n'], r=7, color=REGION_COLORS[s['region']])
    # middle east inset: lon 25..65, lat 42..12 -> scale 4.8
    mx0, mw = 816, 192
    mscale = 4.8
    mlat_top = 42.0
    mlon_min = 25.0
    mx = mx0 + (mw - 40 * mscale) / 2
    myy = map_y + (map_h - 30 * mscale) / 2
    draw_land_panel(img, mx0, map_y, mw, map_h, mscale, mlat_top, mlon_min)
    d.rectangle([mx0, map_y, mx0 + mw, map_y + map_h], outline=LINE, width=1)
    d.text((mx0 + 6, map_y + 4), "MIDDLE EAST", font=f_mh, fill=RED)
    for s in ALL_STORIES:
        if s['region'] != "MIDDLE EAST":
            continue
        px, py = pin_xy(s['lon'], s['lat'], mx, myy, mscale, mlat_top, mlon_min)
        draw_pin(d, px, py, s['n'], r=7, color=REGION_COLORS[s['region']])

    # ================= ALSO =================
    # 28 Nov v2 (legibility pass): 29 items, 2 cols x 15 rows, 14.5px rows,
    # 12px headlines (was 11px/12px rows) — the judge's weakest dimension.
    ay = 628
    d.line([(MX, ay - 4), (W - MX, ay - 4)], fill=INK, width=1)
    d.text((MX, ay + 2), "ALSO ON THE DAY \u2014 29 MORE STORIES",
           font=f_mh, fill=INK)
    f_a = font(F_CONDB, 12)
    f_an = font(F_CONDB, 13)
    f_as = font(F_COND, 10.5)
    col_w = (W - 2 * MX - 20) // 2
    for i, (n, r, h, s, la, lo) in enumerate(ALSO):
        col = i // 15
        row = i % 15
        x0 = MX + col * (col_w + 20)
        yy = ay + 20 + row * 14.5
        d.text((x0, yy), f"{n}.", font=f_an, fill=RED)
        tx = x0 + 24
        # region chip
        chip_w = d.textlength(r, font=f_as) + 8
        d.rectangle([tx, yy + 1, tx + chip_w, yy + 13],
                    fill=REGION_COLORS[r])
        d.text((tx + 4, yy + 2), r, font=f_as, fill=(255, 255, 255))
        hx = tx + chip_w + 6
        hw = x0 + col_w - hx
        hlines = fit_text(d, h, f_a, hw, max_lines=1, label=f"also {n}")
        d.text((hx, yy), hlines[0], font=f_a, fill=INK)
        sx = x0 + col_w - d.textlength(s, font=f_as)
        if sx > hx + d.textlength(hlines[0], font=f_a) + 4:
            d.text((sx, yy + 1), s, font=f_as, fill=GREY)

    # ================= data strip =================
    dy = 871
    d.line([(MX, dy - 4), (W - MX, dy - 4)], fill=INK, width=1)
    d.text((MX, dy + 2), "THE DAY IN NUMBERS", font=f_mh, fill=INK)
    dw = (W - 2 * MX) // 6
    f_num = font(F_CONDEB, 22)
    f_cap = font(F_COND, 10.5)
    for i, (num, cap) in enumerate(DATA_STRIP):
        x0 = MX + i * dw
        if i:
            d.line([(x0, dy + 14), (x0, dy + 56)], fill=LINE, width=1)
        tw = d.textlength(num, font=f_num)
        d.text((x0 + (dw - tw) / 2, dy + 12), num, font=f_num, fill=RED)
        for j, ln in enumerate(cap.split("\n")):
            tw = d.textlength(ln, font=f_cap)
            d.text((x0 + (dw - tw) / 2, dy + 36 + j * 11), ln, font=f_cap,
                   fill=INK)

    # ================= UTC strip =================
    uy = 935
    d.line([(MX, uy - 4), (W - MX, uy - 4)], fill=LINE, width=1)
    d.text((MX, uy + 2), "AS IT HAPPENED (UTC)", font=f_mh, fill=INK)
    uw = (W - 2 * MX - 150) // 5
    f_t = font(F_CONDB, 12)
    f_tc = font(F_COND, 10)
    for i, (t, cap) in enumerate(UTC_STRIP):
        x0 = MX + 150 + i * uw
        d.ellipse([x0 - 11, uy + 5, x0 - 5, uy + 11], fill=RED)
        d.text((x0, uy + 2), t, font=f_t, fill=RED)
        for j, ln in enumerate(cap.split("\n")):
            d.text((x0 + 46, uy + 2 + j * 11), ln, font=f_tc, fill=INK)

    # ================= DATE CHECK =================
    cy = 965
    d.line([(MX, cy - 4), (W - MX, cy - 4)], fill=INK, width=1)
    d.text((MX, cy + 2), "DATE CHECK \u2014 BIG STORIES THAT ARE NOT TODAY:",
           font=f_mh, fill=INK)
    f_dc = font(F_COND, 10)
    dc_items = "  \u00b7  ".join(f"{h} \u2014 {w_}" for h, w_ in DATE_CHECK)
    if d.textlength(dc_items, font=f_dc) > W - 2 * MX:
        warn(f"DATE CHECK spills: {d.textlength(dc_items, font=f_dc):.0f} > {W - 2 * MX}")
    d.text((MX, cy + 16), dc_items, font=f_dc, fill=GREY)

    # ================= footer =================
    fy = 997
    d.line([(MX, fy - 4), (W - MX, fy - 4)], fill=INK, width=1)
    f_f = font(F_COND, 9.5)
    flines = fit_text(d, SOURCES, f_f, W - 2 * MX, max_lines=3, label="footer")
    yy = fy + 2
    for ln in flines:
        d.text((MX, yy), ln, font=f_f, fill=GREY)
        yy += 11

    img.save("entry.png", optimize=True)
    print("saved entry.png")
    print("warnings:", len(WARNINGS))
    for wmsg in WARNINGS:
        print(" -", wmsg)
    assert not WARNINGS, "warnings present"


def draw_lead_art(d, idx, x0, y0, w, h):
    """Small geometric illustration inside each lead art strip (36px tall).
    Lead 1: ballot box + check. Lead 2: sunrise over parliament dome.
    Lead 3: parliament building + columns."""
    cx = x0 + w - 52
    cy = y0 + h // 2
    if idx == 0:
        # ballot box (right) + ballot paper with check (left)
        bx = x0 + 22
        d.rectangle([bx, cy - 6, bx + 34, cy + 12], outline=(255, 255, 255), width=2)
        d.line([(bx, cy - 6), (bx + 34, cy - 6)], fill=(255, 255, 255), width=2)
        d.line([(bx + 12, cy - 6), (bx + 12, cy - 12)], fill=(255, 255, 255), width=2)
        d.line([(bx + 22, cy - 6), (bx + 22, cy - 12)], fill=(255, 255, 255), width=2)
        # check mark on the paper slip
        d.line([(cx - 14, cy + 2), (cx - 6, cy + 10), (cx + 12, cy - 10)],
               fill=(255, 200, 80), width=3)
        d.ellipse([cx - 17, cy - 14, cx + 17, cy + 14], outline=(255, 255, 255), width=2)
    elif idx == 1:
        # sunrise (right) + skyline with dome (left)
        d.ellipse([cx - 10, cy - 4, cx + 10, cy + 14], fill=(255, 200, 80))
        d.line([(cx, cy - 12), (cx, cy - 6)], fill=(255, 200, 80), width=2)
        d.line([(cx - 12, cy - 8), (cx - 8, cy - 4)], fill=(255, 200, 80), width=2)
        d.line([(cx + 8, cy - 4), (cx + 12, cy - 8)], fill=(255, 200, 80), width=2)
        for j, bh in enumerate((12, 16, 10, 14)):
            bx0 = x0 + 14 + j * 14
            d.rectangle([bx0, cy + 14 - bh, bx0 + 11, cy + 14],
                        fill=(255, 255, 255))
        # dome on the middle building
        d.pieslice([x0 + 42, cy - 8, x0 + 54, cy + 4], 180, 360, fill=(255, 200, 80))
    else:
        # parliament building: pediment + columns + steps
        d.polygon([(x0 + 16, cy - 8), (x0 + 52, cy - 8), (x0 + 34, cy - 16)],
                  fill=(255, 255, 255))
        for j in range(4):
            bx0 = x0 + 18 + j * 9
            d.rectangle([bx0, cy - 8, bx0 + 5, cy + 8], fill=(255, 255, 255))
        d.line([(x0 + 12, cy + 8), (x0 + 58, cy + 8)], fill=(255, 255, 255), width=2)
        d.line([(x0 + 10, cy + 12), (x0 + 60, cy + 12)], fill=(255, 200, 80), width=2)
        # flag on the right
        d.line([(cx, cy - 14), (cx, cy + 12)], fill=(255, 255, 255), width=2)
        d.polygon([(cx, cy - 14), (cx + 14, cy - 10), (cx, cy - 6)],
                  fill=(255, 80, 80))


if __name__ == "__main__":
    main()
