#!/usr/bin/env python3
"""THE WORLD ON ONE PAGE — news-image-20261203.

A single 1024x1024 newspaper page for Thursday 3 December 2026.
Every fact, figure and date is taken from STORY-LOCK.md: 47 stories
across 26 regions, graded OFFICIAL / CONFIRMED / REPORTED / CLAIM.
Drawn entirely with PIL from code; no photographs or outside assets.
The Kyiv mall strike is the hero; panels, the world map, the numbers
strip and the ALSO list carry the rest of the day, and a DATE CHECK
box names the stories that are NOT 3 December news.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (247, 242, 228)
NAVY = (22, 41, 77)
DNAVY = (12, 25, 50)
RED = (176, 42, 32)
INK = (28, 28, 28)
GREY = (112, 108, 98)
WHITE = (255, 255, 255)
YELLOW = (255, 214, 90)
OCEAN = (205, 226, 238)
LAND = (233, 221, 193)
COAST = (140, 124, 90)
HAIR = (190, 182, 160)

FDIR = "/usr/share/fonts/truetype/dejavu"
_fonts = {}


def font(kind, size):
    """Cached DejaVu font lookup; falls back to the PIL default."""
    key = (kind, size)
    if key in _fonts:
        return _fonts[key]
    cands = {
        "serif": ["DejaVuSerif.ttf"],
        "serifB": ["DejaVuSerif-Bold.ttf"],
        "serifI": ["DejaVuSerif-Italic.ttf", "DejaVuSerif.ttf"],
        "sans": ["DejaVuSans.ttf"],
        "sansB": ["DejaVuSans-Bold.ttf"],
        "sansI": ["DejaVuSans-Oblique.ttf", "DejaVuSans.ttf"],
    }[kind]
    for c in cands:
        p = os.path.join(FDIR, c)
        if os.path.exists(p):
            _fonts[key] = ImageFont.truetype(p, size)
            break
    else:
        _fonts[key] = ImageFont.load_default()
    return _fonts[key]


def wrap(d, text, f, maxw):
    """Greedy word wrap of `text` to lines no wider than `maxw` pixels."""
    lines, cur = [], ""
    for w in text.split(" "):
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(d, x, y, lines, f, fill, lh):
    """Draw lines top to bottom at line height `lh`; return the next y."""
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += lh
    return y


def rrect(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def chip(d, x, y, s, fill, fg, f, pad=4, h=15):
    """Small rounded label; returns its width."""
    w = int(d.textlength(s, font=f)) + pad * 2
    rrect(d, [x, y, x + w, y + h], 3, fill=fill)
    d.text((x + pad, y + (h - f.size) // 2 - 1), s, font=f, fill=fg)
    return w


def disc(d, cx, cy, r, num, f):
    """Numbered navy disc with a white ring, centred on (cx, cy)."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=DNAVY, outline=WHITE, width=1)
    s = str(num)
    tw = d.textlength(s, font=f)
    d.text((cx - tw / 2, cy - f.size / 2 - 1), s, font=f, fill=WHITE)


GRADE_FILL = {
    "OFFICIAL": ((31, 95, 168), WHITE),
    "CONFIRMED": ((46, 125, 50), WHITE),
    "REPORTED": ((201, 138, 27), (58, 42, 0)),
    "CLAIM": (RED, WHITE),
}


def grade_chip(d, x, y, grade):
    fill, fg = GRADE_FILL[grade]
    return chip(d, x, y, grade, fill, fg, font("sansB", 8))


def badge(d, x, y, s, maxw):
    """Navy badge whose right edge is `x`; returns its left edge."""
    f = font("sansB", 9)
    w = int(d.textlength(s, font=f)) + 12
    w = min(w, maxw)
    rrect(d, [x - w, y, x, y + 17], 3, fill=DNAVY)
    d.text((x - w / 2 - d.textlength(s, font=f) / 2, y + 3), s, font=f, fill=WHITE)
    return x - w


# ---------------------------------------------------------------- data
# Panels are stories 2..13. kicker = place + region, badge = hardest fact.
PANELS = [
    dict(num=2, kicker="INDIA \u00b7 PARLIAMENT", grade="CONFIRMED", badge="177\u201365",
         head="RAJYA SABHA PASSES DELIMITATION",
         fact="Lok Sabha grows 543 \u2192 850 seats; women's quota 33% after the redraw.",
         scene="parliament"),
    dict(num=3, kicker="CLIMATE \u00b7 WORLD", grade="OFFICIAL", badge="2.05\u00b0C",
         head="THE FIRST MONTH OVER 2\u00b0C",
         fact="November averaged 2.05\u00b0C above pre-industrial \u2014 the first whole month past 2\u00b0C.",
         scene="climate"),
    dict(num=4, kicker="STRAIT OF HORMUZ", grade="CLAIM", badge="MINE HIT",
         head="IRGC CLAIMS TANKER HIT A MINE",
         fact="Tanker explodes and burns on the southern route; vessel unnamed; Reuters cannot verify.",
         scene="tanker_hormuz"),
    dict(num=5, kicker="WASHINGTON \u00b7 USA", grade="CONFIRMED", badge="SMUGGLED",
         head="HUANG ADMITS CHIP SMUGGLING",
         fact="Nvidia chief tells the Senate panel after a 3-hour grilling: chips are being smuggled.",
         scene="capitol"),
    dict(num=6, kicker="GAZA", grade="CONFIRMED", badge="500 IN 60 DAYS",
         head="500 TROOPS TO GAZA IN 60 DAYS",
         fact="Gen. Jeffers: ISF contingent from Morocco, Kosovo, Albania; base at Rafah; no US troops.",
         scene="gaza_force"),
    dict(num=7, kicker="PARIS \u00b7 EUROPE", grade="CONFIRMED", badge="NUCLEAR PACT",
         head="DENMARK\u2013FRANCE NUCLEAR PACT",
         fact="Paris declaration of intent on nuclear deterrence; no weapons on Danish soil.",
         scene="paris_pact"),
    dict(num=8, kicker="BERLIN \u00b7 GERMANY", grade="CONFIRMED", badge="ENVOY SUMMONED",
         head="BERLIN SUMMONS RUSSIAN ENVOY",
         fact="After a drone damaged the German embassy in Kyiv; more IRIS-T missiles pledged.",
         scene="embassy"),
    dict(num=9, kicker="RIYADH \u00b7 SAUDI ARABIA", grade="CONFIRMED", badge="4 HURT",
         head="MISSILE DEBRIS HITS RIYADH TOWER",
         fact="Houthi cruise missile intercepted; debris falls on an Olaya office tower; 4 hurt.",
         scene="riyadh_tower"),
    dict(num=10, kicker="ZHUHAI \u00b7 CHINA", grade="REPORTED", badge="MACH 1.5",
         head="CHINA SHOWS LIGHT STEALTH FIGHTER",
         fact="AVIC unveils a Light Dual-Mode Fighter at Zhuhai: single-engine, Mach 1.5.",
         scene="jet"),
    dict(num=11, kicker="OHIO \u00b7 USA", grade="CONFIRMED", badge="2,567 BALLOTS",
         head="OHIO RECOUNT BEGINS",
         fact="Lucas County, District 44; 2,567 early ballots found uncounted; certified R +40 \u2192 D +312.",
         scene="ohio"),
    dict(num=12, kicker="CANADA", grade="CONFIRMED", badge="MISS 2030",
         head="CANADA TO MISS 2030 TARGET",
         fact="PM Carney admits about a 25% cut vs the 40\u201345% goal; Net-Zero Action Agenda.",
         scene="canada"),
    dict(num=13, kicker="GAZA", grade="REPORTED", badge="20,000 TENTS",
         head="20,000 TENTS FLOODED IN GAZA",
         fact="Storm wrecks 67 displacement sites; 4,902 families hit; a boy, 5, drowns.",
         scene="tents"),
]

# ALSO items: (number, text, tag, claim?) — tag shown grey in parens.
ALSO = [
    (14, "UN: 33 killed in 3 days of Russian strikes", "UN HRMMU \u00b7 OFFICIAL", False),
    (15, "Trump cheers Nobel chair ouster on Truth Social", "TRUTH SOCIAL \u00b7 REPORTED", False),
    (16, "Sensex falls a third straight day, \u2212263", "BSE \u00b7 REPORTED", False),
    (17, "Salesforce sinks ~10% after a soft forecast", "MARKETS \u00b7 REPORTED", False),
    (18, "El Ni\u00f1o strongest on record, UN weather agency says", "WMO \u00b7 OFFICIAL", False),
    (19, "Gonz\u00e1lez returns to Venezuela after 2 years in exile", "AP \u00b7 CONFIRMED", False),
    (20, "Ethiopia: Abiy to become president next April", "PARLIAMENT \u00b7 REPORTED", False),
    (21, "Le Pen vows to revoke Palestine recognition if elected", "FRANCE \u00b7 REPORTED", False),
    (22, "Russia summons UK and French envoys over fake call", "REUTERS \u00b7 CONFIRMED", False),
    (23, "Ukraine fires hundreds of drones; Russia claims 918 down", "DAILY SUMMARY \u00b7 REPORTED", False),
    (24, "Nepal declares 3,915 missing flood victims dead", "NEPAL \u00b7 CONFIRMED", False),
    (25, "Spain: PP and Vox begin coalition talks, 186 of 350", "SPAIN \u00b7 CONFIRMED", False),
    (26, "Russia strikes two cargo ships in the Black Sea", "BLACK SEA \u00b7 REPORTED", False),
    (27, "Kushner and Witkoff meet Putin in Moscow", "US ENVOYS \u00b7 CONFIRMED", False),
    (28, "Papua unrest: at least 17 killed, early reports say", "INDONESIA \u00b7 REPORTED", False),
    (29, "Pentagon: China tested a weapon in orbit", "PENTAGON \u00b7 REPORTED", False),
    (30, "Fitzpatrick leads Hero World Challenge at \u22127; Woods +5", "GOLF \u00b7 CONFIRMED", False),
    (31, "Six Bennett MPs break away to join Eisenkot talks", "ISRAEL \u00b7 CONFIRMED", False),
    (32, "Five killed in fire at Russia's Sarov nuclear centre", "BBC \u00b7 REPORTED", False),
    (33, "Berkshire rises 0.39% the day after Buffett's death", "MARKETS \u00b7 REPORTED", False),
    (34, "Boy, 5, drowns as Gaza storm floods 67 sites", "GAZA \u00b7 REPORTED", False),
    (35, "Four Syrian soldiers killed in Saudi incident", "AP \u00b7 CONFIRMED", False),
    (36, "Bolivia ex-army chief gets 15 years over 2024 uprising", "LA PAZ \u00b7 CONFIRMED", False),
    (37, "Lebanon refers Hezbollah explosives case to top court", "BEIRUT \u00b7 CONFIRMED", False),
    (38, "Vatican report: nuns and friars abused by superiors", "VATICAN \u00b7 REPORTED", False),
    (39, "Hasina: return could be delayed, extradition demanded", "DHAKA \u00b7 REPORTED", False),
    (40, "UAE withdraws from Quad mediating Sudan's war", "ABU DHABI \u00b7 CONFIRMED", False),
    (41, "South Korea upholds ex-first lady's 5-year sentence", "SEOUL \u00b7 CONFIRMED", False),
    (42, "Kim ends first state visit to China with Tianjin tour", "BEIJING \u00b7 CONFIRMED", False),
    (43, "Trump clears Syria for US defence aid", "WASHINGTON \u00b7 REPORTED", False),
    (44, "Haiti, Salvadoran troops push to retake Carrefour", "PORT-AU-PRINCE \u00b7 CONFIRMED", False),
    (45, "Four children killed in Houthi drone strike on Yemen tent", "YEMEN \u00b7 REPORTED", False),
    (46, "Judge tosses Trump case against Maine trans athletes", "MAINE \u00b7 CONFIRMED", False),
    (47, "Court allows execution of Fort Hood shooter Nidal Hasan", "US APPEALS \u00b7 CONFIRMED", False),
]

UTC_ENTRIES = [
    ("06:50 UTC", "Kyiv mall hit (08:50 Kyiv)"),
    ("10:41 UTC", "Rajya Sabha passes bills, New Delhi"),
    ("13:44 UTC", "Four Syrian soldiers killed, Saudi base"),
    ("15:00 UTC", "Huang testifies to Senate (10:00 ET)"),
    ("17:25 UTC", "Jeffers: 500 troops to Gaza (60 days)"),
]

NUMBERS = [
    ("4", "killed in the Kyiv mall strike", "KYIV \u00b7 3 DEC"),
    ("177", "Rajya Sabha votes for delimitation", "NEW DELHI \u00b7 3 DEC"),
    ("2.05\u00b0C", "November above pre-industrial", "COPERNICUS \u00b7 A FIRST"),
    ("\u221214%", "Bitcoin falls to about $52,000", "CRYPTO \u00b7 24H"),
    ("20,000", "tents flooded in Gaza", "GAZA \u00b7 STORM"),
    ("500", "ISF troops to Gaza in 60 days", "GAZA \u00b7 FORCE"),
]

MAP_PINS = [  # (number, label, lon, lat, label dx, dy)
    (1, "Kyiv, Ukraine", 30.5, 50.5, 10, 6),
    (2, "New Delhi", 77.2, 28.6, 0, -12),
    (3, "Strait of Hormuz", 56.5, 26.5, 16, 10),
    (4, "Washington, DC", -77.0, 38.9, 16, -14),
    (5, "Rafah, Gaza", 34.25, 31.25, 12, 10),
    (6, "Paris", 2.35, 48.85, -6, -16),
    (7, "Berlin", 13.4, 52.5, 12, -12),
    (8, "Riyadh", 46.7, 24.6, -14, 10),
    (9, "Zhuhai, China", 113.5, 22.2, 10, -12),
    (10, "Toledo, Ohio", -83.5, 41.7, -14, -12),
]

MAP_LIST = [
    ("1", "Kyiv, Ukraine \u2014 hero"),
    ("2", "New Delhi"),
    ("3", "Strait of Hormuz"),
    ("4", "Washington, DC"),
    ("5", "Rafah, Gaza"),
    ("6", "Paris"),
    ("7", "Berlin"),
    ("8", "Riyadh"),
    ("9", "Zhuhai, China"),
    ("10", "Toledo, Ohio"),
    ("\u2014", "WORLD \u2014 Nov +2.05\u00b0C, no pin"),
]

# ---------------------------------------------------------------- scenes
# Each scene is a flat, detailed drawing for its own story.
# (x, y, w, h) is the scene box; every scene draws inside it.

def scene_hero(d, x, y, w, h):
    # Night sky: deep navy at the top, easing lighter toward the lawn.
    for i in range(h):
        t = i / max(h - 1, 1)
        d.line([(x, y + i), (x + w, y + i)],
               fill=(int(10 + 16 * t), int(22 + 26 * t), int(48 + 44 * t)))
    rnd = random.Random(7)
    for _ in range(52):
        sx, sy = x + rnd.randint(2, w - 3), y + rnd.randint(2, int(h * 0.5))
        r = rnd.choice([1, 1, 2])
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 244, 200))
    # Moon with a crater shadow.
    d.ellipse([x + w - 48, y + 8, x + w - 18, y + 38], fill=(246, 239, 206))
    d.ellipse([x + w - 41, y + 15, x + w - 31, y + 25], fill=(226, 216, 176))
    gy = y + h - 24  # ground line
    cx = x + w // 2
    # Lawn and the walk up to the porch steps.
    d.rectangle([x, gy, x + w, y + h], fill=(15, 50, 33))
    d.rectangle([x, gy, x + w, gy + 3], fill=(27, 76, 47))
    d.polygon([(cx - 20, gy), (cx + 20, gy), (cx + 34, y + h), (cx - 34, y + h)],
              fill=(216, 198, 152))
    sand = (203, 170, 108)
    sand_hi = (232, 202, 142)
    sand_lo = (172, 140, 86)
    lit = (255, 216, 112)
    half = (206, 158, 84)
    dark = (74, 66, 54)
    win = random.Random(3)
    # Side wings: two storeys, colonnade strips, windows lit one by one.
    for wx0, wx1 in ((x + 10, cx - 62), (cx + 62, x + w - 10)):
        d.rectangle([wx0, gy - 62, wx1, gy], fill=sand_lo)
        d.rectangle([wx0, gy - 62, wx1, gy - 57], fill=sand_hi)
        # A string course between the two storeys and a plinth at the foot.
        d.rectangle([wx0, gy - 36, wx1, gy - 33], fill=sand)
        d.rectangle([wx0, gy - 3, wx1, gy], fill=(140, 112, 66))
        span = wx1 - wx0
        for i in range(4):
            cxx = wx0 + 9 + i * (span - 18) / 3
            d.rectangle([cxx - 2, gy - 57, cxx + 2, gy], fill=sand_hi)
        for row, hh in ((gy - 49, 10), (gy - 29, 8)):
            n = max(2, int(span / 15))
            for i in range(n):
                cxx = wx0 + 10 + i * (span - 20) / max(n - 1, 1)
                r = win.random()
                fill = lit if r < 0.55 else (half if r < 0.82 else dark)
                ww = 5 if (hh == 10 and i == 2) else 3
                d.rectangle([cxx - ww, row, cxx + ww, row + hh], fill=fill)
    # Central block, a full storey taller than the wings.
    d.rectangle([cx - 62, gy - 84, cx + 62, gy], fill=sand)
    d.rectangle([cx - 62, gy - 84, cx + 62, gy - 79], fill=sand_hi)
    # Drum with arched lit windows, rising behind the pediment: cornice
    # bands top and bottom, a lit step on the left face and a shaded step
    # on the right so the drum reads as a cylinder, and windows that are
    # not all lit the same way — warm, half-dim, one dark.
    d.rectangle([cx - 30, gy - 122, cx + 30, gy - 98], fill=sand)
    d.rectangle([cx - 30, gy - 122, cx - 25, gy - 98], fill=(222, 186, 122))
    d.rectangle([cx + 19, gy - 122, cx + 30, gy - 98], fill=(190, 156, 94))
    d.rectangle([cx - 33, gy - 124, cx + 33, gy - 122], fill=sand_hi)
    d.rectangle([cx - 33, gy - 100, cx + 33, gy - 98], fill=sand_lo)
    drum_fill = (lit, half, lit, dark, lit)
    for i in range(5):
        wx = cx - 24 + i * 12
        d.rectangle([wx - 1, gy - 118, wx + 7, gy - 116], fill=sand_hi)
        d.rectangle([wx, gy - 116, wx + 6, gy - 104], fill=drum_fill[i])
    # The great dome, ribbed with a base band.
    d.pieslice([cx - 46, gy - 158, cx + 46, gy - 96], 180, 360, fill=sand_hi)
    d.rectangle([cx - 46, gy - 130, cx + 46, gy - 127], fill=sand_lo)
    # A shaded facet on the dome's right flank and rib arcs that narrow
    # as they climb, all meeting at the lantern foot — the dome is a
    # ribbed shell now, not a plain hemisphere.
    d.pieslice([cx - 46, gy - 158, cx + 46, gy - 96], 300, 360, fill=(210, 172, 110))
    for k in (0.64, 0.34):
        d.arc([cx - 46 * k, gy - 158, cx + 46 * k, gy - 96], 180, 360,
              fill=sand_lo, width=1)
    d.line([(cx, gy - 156), (cx, gy - 130)], fill=sand_lo, width=1)
    # Lantern, flagpole and the tricolour: the pole is planted in the
    # lantern (the dome's finial) and the whole cloth hangs below the
    # scene's top edge with clear sky above it — three dusk-toned bands
    # in a gentle wave (middle hoist lifted, fly end shaded a step
    # darker) and a tiny navy chakra in the white band.
    d.rectangle([cx - 8, gy - 158, cx + 8, gy - 155], fill=sand_lo)
    d.rectangle([cx - 5, gy - 166, cx + 5, gy - 156], fill=sand)
    d.rectangle([cx - 3, gy - 164, cx - 1, gy - 159], fill=lit)
    d.rectangle([cx + 1, gy - 164, cx + 3, gy - 159], fill=lit)
    d.line([(cx, gy - 164), (cx, gy - 178)], fill=(216, 204, 168), width=2)
    bands = ((238, 138, 54), (240, 236, 224), (22, 118, 44))
    lift = (0, -1, -1, 0)
    for bi, bcol in enumerate(bands):
        by0 = gy - 177 + bi * 4
        for seg in range(3):
            sx0 = cx + 1 + seg * 8
            shade = (1.06, 1.0, 0.84)[seg]
            col = tuple(min(255, int(c * shade)) for c in bcol)
            d.polygon([(sx0, by0 + lift[seg]), (sx0 + 8, by0 + lift[seg + 1]),
                       (sx0 + 8, by0 + 4 + lift[seg + 1]), (sx0, by0 + 4 + lift[seg])],
                      fill=col)
    d.ellipse([cx + 12, gy - 173, cx + 15, gy - 170], outline=(32, 52, 120), width=1)
    d.point((cx + 13, gy - 171), fill=(32, 52, 120))
    d.ellipse([cx - 2, gy - 180, cx + 3, gy - 176], fill=(232, 202, 142))
    # Pediment with a round medallion.
    d.polygon([(cx - 62, gy - 84), (cx + 62, gy - 84), (cx, gy - 100)], fill=sand_hi)
    d.ellipse([cx - 6, gy - 97, cx + 6, gy - 85], fill=sand_lo)
    # A two-step architrave under the pediment, so the portico carries a
    # layered entablature instead of sitting straight on the columns.
    d.rectangle([cx - 58, gy - 80, cx + 58, gy - 78], fill=(188, 156, 96))
    d.rectangle([cx - 58, gy - 78, cx + 58, gy - 76], fill=sand_lo)
    # Portico: a shadowed recess behind six columns, each column carrying a
    # dark shadow strip on its right edge so it reads against the cream facade.
    d.rectangle([cx - 56, gy - 76, cx + 56, gy - 12], fill=(182, 148, 90))
    for i in range(6):
        cxx = cx - 45 + i * 18
        d.rectangle([cxx - 3, gy - 72, cxx + 3, gy - 16], fill=(240, 214, 152))
        d.rectangle([cxx + 1, gy - 72, cxx + 3, gy - 16], fill=(166, 132, 78))
        d.rectangle([cxx - 3, gy - 72, cxx - 2, gy - 16], fill=(252, 232, 178))
        d.rectangle([cxx - 5, gy - 75, cxx + 5, gy - 72], fill=sand_hi)
        d.rectangle([cxx - 6, gy - 76, cxx + 6, gy - 75], fill=(172, 140, 86))
        d.rectangle([cxx - 5, gy - 71, cxx + 5, gy - 70], fill=(166, 132, 78))
        d.rectangle([cxx - 5, gy - 16, cxx + 5, gy - 13], fill=sand_lo)
    # Dark doorway and two lit windows behind the columns.
    d.rectangle([cx - 8, gy - 50, cx + 8, gy - 16], fill=(52, 40, 26))
    for wx in (cx - 35, cx + 28):
        d.rectangle([wx, gy - 64, wx + 7, gy - 52], fill=lit)
    for s in range(3):
        d.rectangle([cx - 54 + s * 6, gy - 15 + s * 5, cx + 54 - s * 6, gy - 11 + s * 5],
                    fill=sand_hi if s % 2 == 0 else sand)
    # Trees flanking the lawn: tapered trunks planted on the ground line
    # with a branch fork, and canopies built from three layered tones —
    # the two crowns lean opposite ways, so they are not twin blobs.
    for tx, th, fl in ((x + 18, 30, 1), (x + w - 26, 26, -1)):
        d.polygon([(tx - 3, gy), (tx - 1, gy - th), (tx + 1, gy - th),
                   (tx + 3, gy)], fill=(60, 40, 20))
        d.polygon([(tx - 3, gy), (tx, gy - th + 6), (tx + 3, gy)],
                  fill=(74, 50, 26))
        d.ellipse([tx - 15, gy - th - 14, tx + 12, gy - th + 5], fill=(13, 54, 32))
        d.ellipse([tx - 7 - 4 * fl, gy - th - 21, tx + 13, gy - th - 2],
                  fill=(19, 72, 40))
        d.ellipse([tx - 11, gy - th - 25, tx + 3 + 3 * fl, gy - th - 11],
                  fill=(30, 98, 52))
    # Floodlight glow pooled at the foot of the steps.
    d.ellipse([cx - 58, gy - 6, cx + 58, gy + 8], fill=(255, 220, 130))


def scene_alaska(d, x, y, w, h):
    # Cold northern sea under a steel-blue sky.
    d.rectangle([x, y, x + w, y + h], fill=(18, 44, 76))
    d.rectangle([x, y, x + w, y + int(h * 0.45)], fill=(28, 62, 100))
    # Snow-capped range behind the town.
    d.polygon([(x, y + 40), (x + 34, y + 14), (x + 72, y + 40)], fill=(56, 82, 118))
    d.polygon([(x + 52, y + 40), (x + 96, y + 8), (x + 138, y + 40)], fill=(46, 70, 104))
    for px, py in ((x + 34, y + 14), (x + 96, y + 8)):
        d.polygon([(px - 7, py + 9), (px, py), (px + 7, py + 9), (px + 2, py + 6),
                   (px, py + 10), (px - 3, py + 6)], fill=(236, 242, 246))
    gy = y + h - 6
    # Rocky shore the town stands on.
    d.polygon([(x, y + 38), (x + 128, y + 38), (x + 118, gy), (x, gy)], fill=(38, 34, 30))
    # Three harbour houses: walls, pitched roofs, chimneys, doors, lit windows.
    for hx, wall, roof, smoke in ((30, (128, 94, 62), (74, 46, 30), False),
                                  (60, (104, 96, 88), (52, 52, 60), False),
                                  (90, (140, 104, 66), (84, 40, 34), True)):
        hy = y + h - 26
        d.rectangle([x + hx, hy, x + hx + 24, gy], fill=wall)
        d.polygon([(x + hx - 3, hy), (x + hx + 12, hy - 10), (x + hx + 27, hy)], fill=roof)
        d.rectangle([x + hx + 17, hy - 13, x + hx + 21, hy - 6], fill=(60, 50, 44))
        if smoke:
            d.ellipse([x + hx + 15, hy - 20, x + hx + 24, hy - 13], fill=(212, 216, 220))
            d.ellipse([x + hx + 20, hy - 24, x + hx + 27, hy - 18], fill=(198, 204, 210))
        d.rectangle([x + hx + 4, hy + 6, x + hx + 10, hy + 13], fill=(255, 214, 110))
        d.rectangle([x + hx + 15, hy + 7, x + hx + 21, gy], fill=(52, 38, 26))
    # The wave wall rearing over the harbour, two tones deep.
    d.polygon([(x + 128, gy), (x + 132, y + 22), (x + 150, y + 10), (x + 178, y + 8),
               (x + 205, y + 16), (x + w, y + 12), (x + w, gy)], fill=(34, 104, 146))
    d.polygon([(x + 140, gy), (x + 146, y + 26), (x + 164, y + 16), (x + 190, y + 16),
               (x + 210, y + 24), (x + w, y + 20), (x + w, gy)], fill=(66, 140, 178))
    # Foam scallops riding the wave crest, and spray bursting off the top.
    for fx, fy, fr in ((x + 140, y + 19, 5), (x + 152, y + 12, 6), (x + 166, y + 9, 6),
                       (x + 182, y + 9, 6), (x + 198, y + 13, 5), (x + 214, y + 11, 5),
                       (x + 230, y + 13, 4)):
        d.ellipse([fx - fr, fy - fr + 2, fx + fr, fy + fr - 1], fill=(238, 247, 250))
    for sx, sy, sr in ((x + 198, y + 10, 4), (x + 211, y + 7, 3), (x + 223, y + 12, 3),
                       (x + 187, y + 5, 3)):
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(238, 247, 250))
    for fy in (gy - 8, gy - 3):
        d.line([(x + 118, fy), (x + w, fy)], fill=(150, 205, 225), width=2)
    # Lighthouse on the point: tapered tower, red band, lamp room, twin beams.
    lx = x + w - 30
    d.polygon([(lx, gy), (lx + 4, y + 18), (lx + 12, y + 18), (lx + 16, gy)],
              fill=(232, 228, 220))
    d.polygon([(lx + 2, y + 36), (lx + 14, y + 36), (lx + 15, y + 44), (lx + 1, y + 44)],
              fill=(198, 44, 32))
    d.rectangle([lx + 3, y + 12, lx + 13, y + 18], fill=(52, 48, 44))
    d.rectangle([lx + 5, y + 13, lx + 11, y + 17], fill=(255, 222, 96))
    d.polygon([(lx + 1, y + 12), (lx + 15, y + 12), (lx + 8, y + 6)], fill=(52, 48, 44))
    # No free-floating beam streaks: the lit lamp room alone carries the
    # lighthouse (the old twin beam lines read as stray yellow scratches
    # pasted across the sky and the wave).

def scene_climate(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(13, 19, 36))
    rnd = random.Random(11)
    for _ in range(40):
        sx, sy = x + rnd.randint(2, w - 3), y + rnd.randint(2, h - 3)
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(220, 225, 240))
    # The bottom band, drawn first so the planet sits in front of it:
    # open sea under the living half, a smoking city under the scorched half.
    d.rectangle([x, y + 45, x + 94, y + h], fill=(22, 58, 94))
    d.arc([x + 6, y + 41, x + 34, y + 51], 0, 180, fill=(130, 185, 225), width=2)
    d.arc([x + 30, y + 43, x + 54, y + 52], 0, 180, fill=(130, 185, 225), width=2)
    city = (33, 29, 43)
    for bx, bw, top in ((110, 14, 40), (124, 12, 45), (136, 16, 37), (158, 13, 43),
                        (171, 12, 39), (190, 14, 47), (204, 16, 48), (220, 13, 47),
                        (233, 14, 48)):
        d.rectangle([x + bx, y + top, x + bx + bw, y + h], fill=city)
        if top <= 42:
            d.rectangle([x + bx + 3, y + top + 4, x + bx + 5, y + top + 7],
                        fill=(255, 190, 90))
            d.rectangle([x + bx + bw - 5, y + top + 9, x + bx + bw - 3, y + top + 12],
                        fill=(255, 190, 90))
    # Two smokestacks with plumes, kept clear of the thermometer and badge.
    d.rectangle([x + 146, y + 24, x + 153, y + h], fill=city)
    d.rectangle([x + 145, y + 24, x + 154, y + 27], fill=(52, 44, 54))
    for ex, ey, ew, eh in ((143, 17, 154, 24), (148, 11, 161, 18), (156, 6, 172, 13)):
        d.ellipse([x + ex, y + ey, x + ew, y + eh], fill=(108, 105, 118))
    d.rectangle([x + 181, y + 30, x + 187, y + h], fill=city)
    d.rectangle([x + 180, y + 30, x + 188, y + 33], fill=(52, 44, 54))
    for ex, ey, ew, eh in ((170, 23, 182, 30), (162, 18, 176, 24)):
        d.ellipse([x + ex, y + ey, x + ew, y + eh], fill=(108, 105, 118))
    cx, cy, r = x + 88, y + 27, 27
    # The planet: living blue on the left, scorched dry earth on the
    # right, split by one clean vertical terminator (the pieslice's
    # straight diameter edge) — nothing breaks the rim.
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(46, 104, 164))
    d.pieslice([cx - r, cy - r, cx + r, cy + r], -90, 90, fill=(176, 104, 54))
    # Dry patches inside the scorched half, kept well within the rim.
    d.ellipse([cx + 7, cy - 15, cx + 16, cy - 9], fill=(160, 88, 44))
    d.ellipse([cx + 6, cy + 3, cx + 18, cy + 10], fill=(160, 88, 44))
    # Continents on the blue half: bigger, more shaped landmasses + an island,
    # with ice caps sized to stay inside the rim.
    d.polygon([(cx - 23, cy - 11), (cx - 15, cy - 18), (cx - 7, cy - 15), (cx - 4, cy - 7),
               (cx - 9, cy - 2), (cx - 17, cy - 1), (cx - 23, cy - 5)], fill=(84, 148, 88))
    d.polygon([(cx - 20, cy + 4), (cx - 11, cy + 2), (cx - 6, cy + 9), (cx - 9, cy + 16),
               (cx - 14, cy + 20), (cx - 20, cy + 13)], fill=(84, 148, 88))
    d.polygon([(cx - 6, cy + 10), (cx - 2, cy + 13), (cx - 5, cy + 17), (cx - 8, cy + 14)],
              fill=(84, 148, 88))
    d.ellipse([cx - 18, cy - 22, cx - 4, cy - 16], fill=(238, 244, 248))
    d.ellipse([cx - 15, cy + 17, cx - 1, cy + 23], fill=(238, 244, 248))
    # A few fine cracks in the dry earth, hairline weight, all inside
    # the rim — no flames, nothing stands off the circle.
    d.line([(cx + 5, cy - 13), (cx + 9, cy - 5), (cx + 6, cy + 3), (cx + 11, cy + 11)],
           fill=(116, 66, 32), width=1)
    d.line([(cx + 14, cy - 17), (cx + 17, cy - 9), (cx + 15, cy - 2)],
           fill=(116, 66, 32), width=1)
    # A pale atmosphere rim along the living edge.
    d.arc([cx - r, cy - r, cx + r, cy + r], 100, 260, fill=(110, 170, 225), width=2)
    # Thermometer, one big plain object: tube, column, bulb, tick marks.
    tx = x + w - 40
    d.rounded_rectangle([tx - 8, y + 20, tx + 8, y + h - 15], radius=8, fill=(242, 242, 236),
                        outline=(170, 170, 164), width=1)
    d.rectangle([tx - 3, y + 24, tx + 3, y + h - 20], fill=(206, 52, 26))
    d.ellipse([tx - 11, y + h - 25, tx + 11, y + h - 3], fill=(206, 52, 26))
    d.ellipse([tx - 11, y + h - 25, tx + 11, y + h - 3], outline=(146, 36, 20), width=2)
    for ly in (y + 26, y + 33, y + 40):
        d.line([(tx + 8, ly), (tx + 14, ly)], fill=(96, 96, 96), width=2)


def scene_capitol(d, x, y, w, h):
    # Dusk sky, deepened to a blue-slate so the white Capitol stands off
    # it — the old ember wash sat too close to the pale stone in value.
    for i in range(h):
        t = i / max(h - 1, 1)
        d.line([(x, y + i), (x + w, y + i)],
               fill=(int(76 - 34 * t), int(84 - 36 * t), int(110 - 46 * t)))
    gy = y + h - 7
    d.rectangle([x, gy, x + w, y + h], fill=(50, 66, 50))
    cx = x + w // 2
    stone = (233, 227, 211)
    shade = (194, 186, 166)
    deep = (168, 158, 138)
    # The Capitol, bigger: a long shaded front, two wings and a columned centre.
    d.rectangle([cx - 88, y + 24, cx + 88, gy], fill=stone)
    d.rectangle([cx - 88, y + 24, cx + 88, y + 27], fill=shade)
    d.rectangle([cx - 88, gy - 3, cx + 88, gy], fill=deep)
    d.rectangle([cx - 88, y + 38, cx + 88, y + 40], fill=shade)
    # Wing windows in two rows, a few lit, kept clear of the central portico.
    for row in (y + 30, y + 42):
        for i in range(14):
            wx = cx - 82 + i * 12
            if cx - 24 < wx < cx + 18:
                continue
            lit = (i * 7 + (3 if row == y + 42 else 0)) % 5 == 0
            d.rectangle([wx, row, wx + 6, row + 5],
                        fill=(255, 200, 110) if lit else (102, 98, 90))
    # Portico: entablature band, then white columns with a shadowed right edge.
    d.rectangle([cx - 37, y + 24, cx + 37, y + 28], fill=deep)
    for i in range(7):
        cxx = cx - 30 + i * 10
        d.rectangle([cxx - 3, y + 28, cxx + 2, gy - 3], fill=(250, 248, 240))
        d.rectangle([cxx + 2, y + 28, cxx + 4, gy - 3], fill=(172, 164, 148))
    # Drum with arched windows, then a ribbed dome big enough to name the building.
    d.rectangle([cx - 18, y + 14, cx + 18, y + 24], fill=stone)
    d.rectangle([cx - 18, y + 14, cx + 18, y + 16], fill=shade)
    for i in range(4):
        wx = cx - 13 + i * 7
        d.rectangle([wx, y + 18, wx + 3, y + 23], fill=(102, 98, 90))
    d.pieslice([cx - 27, y + 0, cx + 27, y + 20], 180, 360, fill=(250, 248, 240))
    for rx in (-18, -9, 9, 18):
        d.line([(cx, y + 1), (cx + rx, y + 15)], fill=(198, 190, 172), width=1)
    d.line([(cx - 25, y + 10), (cx + 25, y + 10)], fill=(198, 190, 172), width=1)
    d.rectangle([cx - 27, y + 18, cx + 27, y + 21], fill=shade)
    # Steps up to the centre doors.
    d.rectangle([cx - 16, gy - 3, cx + 16, gy], fill=deep)
    # The Stars and Stripes, small on a pole planted at the dome's apex:
    # blue canton over red and white stripes.
    d.rectangle([cx - 1, y + 0, cx + 1, y + 8], fill=(52, 52, 56))
    for i, col in enumerate(((178, 34, 34), (255, 255, 255), (178, 34, 34),
                             (255, 255, 255), (178, 34, 34), (255, 255, 255))):
        d.rectangle([cx + 1, y + i, cx + 13, y + i + 1], fill=col)
    d.rectangle([cx + 1, y + 0, cx + 6, y + 3], fill=(40, 60, 140))
    # Two fighter jets: the panel's top-left sky is covered by the number disc
    # and grade chip, so one jet makes a low flypast across the left wing
    # (dark on pale stone) and the second crosses the open sky right of the
    # dome — long fuselage, swept wing, tail fin, contrail on both.
    for jx, jy, trail in ((x + 62, y + 33, (198, 192, 178)), (x + 176, y + 9, (255, 255, 255))):
        d.line([(jx - 26, jy + 3), (jx - 11, jy + 1)], fill=trail, width=1)
        d.polygon([(jx - 10, jy), (jx + 8, jy - 1), (jx + 12, jy + 1), (jx + 8, jy + 3),
                   (jx - 8, jy + 3)], fill=(10, 10, 16))
        d.polygon([(jx - 9, jy), (jx - 12, jy - 4), (jx - 5, jy)], fill=(10, 10, 16))
        d.polygon([(jx - 2, jy + 3), (jx + 2, jy + 7), (jx + 6, jy + 3)], fill=(10, 10, 16))

def scene_lebanon(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(212, 225, 238))
    gy = y + h - 6
    d.rectangle([x, gy, x + w, y + h], fill=(168, 178, 168))
    # A second, paler sheet behind the report, showing as a blue-grey
    # edge above and left of it — the old dark UN flag block sat sliced
    # behind the document, its globe cut in half at the page's top edge,
    # and read as a stray black flag shape.
    d.rectangle([x + 16, y + 14, x + 120, y + 42], fill=(203, 218, 232),
                outline=(168, 184, 200))
    d.line([(x + 24, y + 19), (x + 112, y + 19)], fill=(170, 185, 200), width=1)
    # A faint olive sprig on the open right side, kept soft against the sky.
    d.line([(x + 216, y + 46), (x + 224, y + 36)], fill=(140, 152, 110), width=2)
    d.line([(x + 224, y + 36), (x + 231, y + 26)], fill=(140, 152, 110), width=2)
    for lx2, ly2 in ((211, 38), (220, 41), (217, 30), (227, 33), (226, 24)):
        d.ellipse([x + lx2, y + ly2, x + lx2 + 8, y + ly2 + 3], fill=(158, 168, 128))
    # Cedar of Lebanon, drawn before the report so the document stays on top:
    # three flat canopy slabs with upturned tips and dark undersides — the
    # level, tiered silhouette of a real cedar, not a pointed pine.
    tx = x + 166
    d.rectangle([tx - 3, y + 34, tx + 3, gy], fill=(92, 62, 32))
    d.line([(tx, y + 36), (tx - 15, y + 27)], fill=(92, 62, 32), width=2)
    d.line([(tx, y + 36), (tx + 13, y + 28)], fill=(92, 62, 32), width=2)
    for ly, lx0, lx1, col in ((y + 13, tx - 24, tx + 6, (20, 106, 58)),
                              (y + 22, tx - 30, tx + 28, (24, 116, 62)),
                              (y + 29, tx - 36, tx + 34, (18, 98, 54))):
        d.polygon([(lx0, ly + 5), (lx0 + 5, ly), (lx1 - 5, ly), (lx1, ly + 5),
                   (lx1 - 8, ly + 7), (lx0 + 8, ly + 7)], fill=col)
        d.line([(lx0 + 8, ly + 7), (lx1 - 8, ly + 7)], fill=(12, 74, 40), width=1)
    # The report: a document with a folded corner, ruled lines, red UN stamp —
    # shifted right and down so no corner slides under the grade chip.
    dx0, dy0 = x + 28, y + 23
    d.rectangle([dx0, dy0, dx0 + 104, dy0 + 28], fill=(255, 255, 250), outline=(148, 138, 118))
    d.polygon([(dx0 + 92, dy0), (dx0 + 104, dy0 + 12), (dx0 + 92, dy0 + 12)],
              fill=(226, 220, 204))
    for i in range(3):
        d.line([(dx0 + 8, dy0 + 7 + i * 7), (dx0 + 70, dy0 + 7 + i * 7)],
               fill=(96, 96, 96), width=1)
    d.ellipse([dx0 + 76, dy0 + 12, dx0 + 100, dy0 + 26], outline=RED, width=2)
    d.text((dx0 + 82, dy0 + 15), "UN", font=font("sansB", 8), fill=RED)


def scene_ukraine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(28, 32, 46))
    gy = y + h - 9
    d.rectangle([x, gy, x + w, y + h], fill=(16, 16, 22))
    # Apartment block: roof line, windows lit and dark, feet on the ground.
    bx, bw = x + 14, 82
    d.rectangle([bx, y + 18, bx + bw, gy], fill=(66, 60, 54))
    d.rectangle([bx, y + 18, bx + bw, y + 21], fill=(44, 40, 36))
    # A cornice line under the roofline, soot halos where the flames
    # stand and scorch streaks running down the facade from each flame.
    d.rectangle([bx, y + 21, bx + bw, y + 23], fill=(96, 88, 78))
    for fx in (bx + 12, bx + 38, bx + 64):
        d.ellipse([fx - 13, y + 12, fx + 13, y + 21], fill=(30, 26, 24))
        d.rectangle([fx - 6, y + 21, fx + 6, y + 27], fill=(47, 41, 37))
    # A roof vent box at the clear right end of the roofline.
    d.rectangle([bx + 79, y + 14, bx + 89, y + 18], fill=(80, 74, 66))
    d.line([(bx + 81, y + 16), (bx + 87, y + 16)], fill=(40, 37, 33), width=1)
    for r in range(2):
        for c in range(4):
            wx, wy = bx + 9 + c * 19, y + 26 + r * 13
            if (r, c) == (0, 3):
                # One window smashed dark, its panes cracked across.
                d.rectangle([wx, wy, wx + 11, wy + 8], fill=(24, 22, 22),
                            outline=(120, 112, 100))
                d.line([(wx + 1, wy + 1), (wx + 10, wy + 7)],
                       fill=(168, 164, 150), width=1)
                d.line([(wx + 10, wy + 1), (wx + 4, wy + 8)],
                       fill=(168, 164, 150), width=1)
                continue
            lit = (r * 4 + c) % 3 != 2
            fill = (255, 172, 62) if lit else (38, 36, 34)
            if (r, c) == (1, 1):
                fill = (198, 118, 44)  # half-lit: one lamp still on inside
            d.rectangle([wx, wy, wx + 11, wy + 8], fill=fill,
                        outline=(30, 27, 24))
    # Smoke first, in two layered banks of puffs climbing off the roof.
    for sx, sy, sr in ((bx + 14, y + 10, 6), (bx + 32, y + 7, 8), (bx + 54, y + 8, 7),
                       (bx + 74, y + 11, 6), (bx + 90, y + 14, 5)):
        d.ellipse([sx - sr, sy - sr + 2, sx + sr, sy + sr + 2], fill=(120, 120, 128))
    for sx, sy, sr in ((bx + 22, y + 6, 5), (bx + 44, y + 4, 6), (bx + 64, y + 5, 5),
                       (bx + 84, y + 8, 5)):
        d.ellipse([sx - sr, sy - sr + 2, sx + sr, sy + sr + 2], fill=(172, 172, 178))
    # Flames with white-hot cores standing tall off the roof.
    for fx, fh in ((bx + 12, 15), (bx + 38, 20), (bx + 64, 13)):
        d.polygon([(fx - 10, y + 19), (fx, y + 19 - fh), (fx + 10, y + 19),
                   (fx + 4, y + 25), (fx - 4, y + 25)], fill=(255, 122, 10))
        d.polygon([(fx - 5, y + 19), (fx, y + 19 - fh + 6), (fx + 5, y + 19)],
                  fill=(255, 214, 64))
        d.polygon([(fx - 2, y + 19), (fx, y + 19 - fh + 11), (fx + 2, y + 19)],
                  fill=(255, 244, 190))
    # A faint searchlight cone from the drone down toward the block,
    # pooling on the ground at the building's right foot — drawn first
    # so the drone sits on top of its own beam.
    qx, qy = x + 156, y + 22
    d.polygon([(qx - 3, qy + 10), (qx + 3, qy + 10), (x + 128, gy), (x + 100, gy)],
              fill=(56, 62, 78))
    d.ellipse([x + 102, gy - 3, x + 126, gy + 1], fill=(74, 80, 96))
    # Quadcopter drone: four rotor discs on arms, body, gimbal eye —
    # shifted left and down so no rotor tip slides under the badge;
    # the body is lifted a step off the sky so it reads as a machine,
    # not a dark blob.
    for ex, ey in ((-13, -5), (13, -5), (-13, 5), (13, 5)):
        d.line([(qx, qy), (qx + ex, qy + ey)], fill=(140, 140, 146), width=2)
        d.ellipse([qx + ex - 7, qy + ey - 3, qx + ex + 7, qy + ey + 1],
                  fill=(172, 172, 178))
    d.rectangle([qx - 9, qy - 4, qx + 9, qy + 4], fill=(110, 110, 118))
    d.ellipse([qx - 4, qy + 4, qx + 4, qy + 11], fill=(148, 148, 156))
    d.ellipse([qx - 2, qy + 6, qx + 2, qy + 10], fill=(30, 30, 36))
    # The embassy flag, its pole planted on the ground line.
    gx = x + w - 44
    d.line([(gx, gy), (gx, gy - 26)], fill=(130, 130, 130), width=2)
    d.rectangle([gx, gy - 26, gx + 38, gy - 21], fill=(18, 18, 18))
    d.rectangle([gx, gy - 21, gx + 38, gy - 16], fill=(204, 22, 22))
    d.rectangle([gx, gy - 16, gx + 38, gy - 11], fill=(255, 210, 0))


def scene_mexico(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 214, 170))
    d.rectangle([x, y, x + w, y + 20], fill=(146, 186, 218))
    d.ellipse([x + 186, y + 3, x + 204, y + 21], fill=(255, 220, 120))
    gy = y + h - 12
    d.rectangle([x, gy, x + w, y + h], fill=(120, 100, 78))
    # The leaning block, tall: roof band, tilted window pairs, door.
    d.polygon([(x + 10, y + 16), (x + 92, y + 11), (x + 97, gy), (x + 6, gy)],
              fill=(216, 172, 118))
    d.polygon([(x + 10, y + 16), (x + 92, y + 11), (x + 93, y + 18), (x + 11, y + 23)],
              fill=(178, 124, 82))
    for wx, wy in ((x + 22, y + 27), (x + 66, y + 24), (x + 24, y + 36), (x + 68, y + 33)):
        d.polygon([(wx, wy), (wx + 12, wy - 2), (wx + 12, wy + 6), (wx, wy + 8)],
                  fill=(88, 128, 158))
    d.rectangle([x + 22, gy - 11, x + 34, gy], fill=(96, 64, 40))
    # A slab of the roof band's lower edge, slipped and tilted where
    # the split begins — the crack grows out of this broken edge.
    d.polygon([(x + 49, y + 17), (x + 63, y + 16), (x + 61, y + 21), (x + 50, y + 22)],
              fill=(150, 100, 64))
    # The crack: a fine dark branching split running the full height of
    # the block, out of the broken roof edge down to the rubble.
    d.line([(x + 56, y + 19), (x + 48, y + 25), (x + 58, y + 31), (x + 49, y + 38),
            (x + 52, gy)], fill=(43, 22, 12), width=2)
    d.line([(x + 48, y + 25), (x + 36, y + 28)], fill=(43, 22, 12), width=1)
    d.line([(x + 58, y + 31), (x + 71, y + 35)], fill=(43, 22, 12), width=1)
    d.line([(x + 49, y + 38), (x + 38, y + 41)], fill=(43, 22, 12), width=1)
    # Small debris dropped right at the foot of the crack line.
    d.rectangle([x + 43, gy - 2, x + 48, gy], fill=(140, 104, 70))
    d.rectangle([x + 59, gy - 3, x + 65, gy], fill=(140, 104, 70))
    # Rubble piled at the foot of the crack.
    d.polygon([(x + 38, gy), (x + 52, gy - 7), (x + 66, gy)], fill=(168, 128, 88))
    d.polygon([(x + 58, gy), (x + 68, gy - 5), (x + 78, gy)], fill=(150, 112, 76))
    d.rectangle([x + 82, gy - 4, x + 90, gy], fill=(150, 112, 76))
    d.ellipse([x + 30, gy - 3, x + 38, gy], fill=(158, 120, 82))
    # The upright block: cornice, a full grid of windows, a door.
    d.rectangle([x + 116, y + 15, x + 238, gy], fill=(196, 148, 104))
    d.rectangle([x + 116, y + 15, x + 238, y + 19], fill=(164, 116, 74))
    for wy in (y + 23, y + 32):
        for wx in (x + 124, x + 150, x + 176, x + 202):
            d.rectangle([wx, wy, wx + 14, wy + 6], fill=(88, 128, 158))
    d.rectangle([x + 216, gy - 12, x + 228, gy], fill=(96, 64, 40))
    # A crack torn across the street in front of both buildings.
    d.line([(x + 4, gy + 6), (x + 40, gy + 3), (x + 74, gy + 7), (x + 110, gy + 4),
            (x + 146, gy + 8), (x + 182, gy + 4), (x + 216, gy + 7), (x + 243, gy + 5)],
           fill=(50, 36, 24), width=3)
    d.line([(x + 74, gy + 7), (x + 82, gy + 11)], fill=(50, 36, 24), width=2)
    d.line([(x + 182, gy + 4), (x + 176, gy + 10)], fill=(50, 36, 24), width=2)
    # People on the street by the rubble, small against the buildings.
    for px, shirt in ((x + 104, (200, 60, 40)), (x + 128, (40, 110, 160)),
                      (x + 146, (60, 140, 60))):
        d.ellipse([px - 3, gy - 15, px + 3, gy - 9], fill=(222, 180, 140))
        d.rectangle([px - 4, gy - 9, px + 4, gy - 4], fill=shirt)
        d.line([(px - 2, gy - 4), (px - 3, gy)], fill=(52, 44, 38), width=2)
        d.line([(px + 2, gy - 4), (px + 3, gy)], fill=(52, 44, 38), width=2)
    # Dust hanging at street level.
    for dx, dy, dr in ((x + 40, gy - 5, 8), (x + 104, gy - 4, 9), (x + 214, gy - 5, 7)):
        d.ellipse([dx - dr, dy - dr // 2, dx + dr, dy + dr // 2], fill=(228, 204, 164))

def scene_caliquake(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(120, 130, 150))
    # Storm clouds.
    for cx, cy, cr in ((x + 40, y + 10, 16), (x + 90, y + 7, 20), (x + 150, y + 11, 16),
                       (x + 200, y + 8, 14)):
        d.ellipse([cx - cr, cy - cr // 2, cx + cr, cy + cr // 2], fill=(70, 76, 92))
    # A broken elevated freeway in the background: the left span still
    # stands on its pillars, the right span's broken end has dropped toward
    # the road while its far end stays up on its pillar, rebar sticking out.
    d.rectangle([x, y + 25, x + 118, y + 28], fill=(96, 96, 102))
    d.line([(x, y + 23), (x + 118, y + 23)], fill=(150, 150, 158), width=1)
    d.rectangle([x + 28, y + 28, x + 32, y + 37], fill=(80, 80, 86))
    d.rectangle([x + 84, y + 28, x + 88, y + 37], fill=(80, 80, 86))
    d.polygon([(x + 144, y + 30), (x + w, y + 24), (x + w, y + 27), (x + 148, y + 31),
               (x + 144, y + 33)], fill=(96, 96, 102))
    d.rectangle([x + 222, y + 27, x + 226, y + 36], fill=(80, 80, 86))
    for ry in (30, 31, 32):
        d.line([(x + 145, y + ry), (x + 139, y + ry + 2)], fill=(45, 45, 50), width=1)
    # Rain diagonals, denser than before.
    for i in range(26):
        rx = x + 5 + i * 9 + (i % 3)
        ln = 13 if i % 4 == 0 else 10
        d.line([(rx, y + 33 - ln), (rx - 5, y + 33)], fill=(200, 210, 225), width=1)
    # Freeway, cracked (road band y+30..44, flood below it).
    gy = y + 44
    d.polygon([(x, y + 32), (x + w, y + 30), (x + w, gy), (x, gy)], fill=(88, 88, 92))
    d.line([(x, y + 38), (x + w, y + 36)], fill=(255, 220, 80), width=2)
    for i in range(5):
        lx = x + 12 + i * 46
        d.line([(lx, y + 40), (lx + 18, y + 39)], fill=(240, 240, 240), width=2)
    # Cracks.
    d.line([(x + 60, y + 30), (x + 66, y + 38), (x + 58, gy)], fill=(30, 30, 34), width=2)
    d.line([(x + 160, y + 30), (x + 152, y + 38), (x + 158, gy)], fill=(30, 30, 34), width=2)
    # The span section that fell, lying across the road under the break.
    d.polygon([(x + 126, y + 35), (x + 145, y + 34), (x + 147, y + 38), (x + 128, y + 39)],
              fill=(88, 88, 94))
    d.line([(x + 129, y + 36), (x + 144, y + 35)], fill=(150, 150, 158), width=1)
    # Palms.
    for px in (x + 26, x + w - 30):
        d.line([(px, gy), (px + 4, y + 32)], fill=(90, 70, 40), width=3)
        for ang in (-3, -1, 1, 3):
            d.arc([px - 16 + ang * 4, y + 22, px + 20 + ang * 4, y + 38], 180, 360,
                  fill=(40, 120, 60), width=3)
    # Freeway sign, storm-blown askew on its two posts, white shield.
    d.line([(x + 168, y + 31), (x + 169, y + 19)], fill=(70, 70, 74), width=2)
    d.line([(x + 187, y + 31), (x + 188, y + 22)], fill=(70, 70, 74), width=2)
    d.polygon([(x + 159, y + 7), (x + 195, y + 10), (x + 195, y + 22), (x + 159, y + 19)],
              fill=(24, 96, 52))
    d.ellipse([x + 171, y + 9, x + 183, y + 18], outline=(255, 255, 255), width=2)
    # Flood water at bottom.
    d.rectangle([x, gy, x + w, y + h], fill=(52, 110, 150))
    d.arc([x + 6, gy - 2, x + 60, gy + 10], 0, 180, fill=(180, 220, 240), width=2)
    d.arc([x + 150, gy - 2, x + 210, gy + 10], 0, 180, fill=(180, 220, 240), width=2)
    # Two cars in the flood: whole silhouettes, water at their wheel hubs.
    for cx0, col in ((x + 92, (200, 60, 40)), (x + 148, (38, 92, 150))):
        d.rectangle([cx0, gy - 1, cx0 + 42, gy + 7], fill=col)
        d.polygon([(cx0 + 8, gy - 1), (cx0 + 14, gy - 7), (cx0 + 30, gy - 7),
                   (cx0 + 36, gy - 1)], fill=col)
        d.rectangle([cx0 + 15, gy - 6, cx0 + 21, gy - 2], fill=(196, 222, 234))
        d.rectangle([cx0 + 23, gy - 6, cx0 + 29, gy - 2], fill=(196, 222, 234))
        for wx in (cx0 + 8, cx0 + 32):
            d.ellipse([wx - 4, gy + 3, wx + 4, gy + 11], fill=(24, 24, 28))
    # A third car, mustard, nosing into the flood on the right.
    cx0, col = x + 198, (216, 164, 44)
    d.rectangle([cx0, gy - 1, cx0 + 40, gy + 7], fill=col)
    d.polygon([(cx0 + 7, gy - 1), (cx0 + 13, gy - 7), (cx0 + 28, gy - 7),
               (cx0 + 34, gy - 1)], fill=col)
    d.rectangle([cx0 + 14, gy - 6, cx0 + 20, gy - 2], fill=(196, 222, 234))
    d.rectangle([cx0 + 22, gy - 6, cx0 + 27, gy - 2], fill=(196, 222, 234))
    for wx in (cx0 + 7, cx0 + 30):
        d.ellipse([wx - 4, gy + 3, wx + 4, gy + 11], fill=(24, 24, 28))


def scene_slopaganda(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(58, 48, 78))
    # One real Oxford tower, moved left and grown: a broad tapering shaft
    # standing behind the dictionary's right page, clear of the robot's
    # shoulder — spire, pinnacles, and lit windows on the parts of the
    # tower that clear the book.
    tx = x + 140
    tower = (90, 78, 114)
    d.polygon([(tx - 12, y + 50), (tx - 8, y + 19), (tx + 8, y + 19), (tx + 12, y + 50)],
              fill=tower)
    d.polygon([(tx - 9, y + 19), (tx, y + 8), (tx + 9, y + 19)], fill=tower)
    d.polygon([(tx - 2, y + 9), (tx, y + 4), (tx + 2, y + 9)], fill=tower)
    d.ellipse([tx - 2, y + 3, tx + 2, y + 6], fill=(255, 214, 110))
    d.polygon([(tx - 13, y + 22), (tx - 10, y + 14), (tx - 7, y + 22)], fill=tower)
    d.polygon([(tx + 7, y + 22), (tx + 10, y + 14), (tx + 13, y + 22)], fill=tower)
    d.rectangle([tx - 2, y + 12, tx + 2, y + 17], fill=(255, 214, 110))
    # A column of lit windows down the shaft's right face, clear of the
    # book's right edge — the tower read as a rocket/pencil while its
    # windows hid behind the page.
    d.rectangle([tx + 5, y + 27, tx + 11, y + 33], fill=(255, 214, 110))
    d.rectangle([tx + 5, y + 36, tx + 11, y + 41], fill=(255, 214, 110))
    d.rectangle([tx + 5, y + 44, tx + 11, y + 48], fill=(255, 214, 110))
    # The open dictionary, headword on the left page.
    bx, by = x + 10, y + 24
    d.polygon([(bx, by), (bx + 66, by - 4), (bx + 66, by + 22), (bx, by + 26)],
              fill=(250, 244, 224))
    d.polygon([(bx + 66, by - 4), (bx + 134, by), (bx + 134, by + 26), (bx + 66, by + 22)],
              fill=(242, 234, 208))
    d.text((bx + 6, by + 2), "slopaganda", font=font("sansB", 9), fill=RED)
    for i in range(2):
        d.line([(bx + 7, by + 13 + i * 6), (bx + 58, by + 10 + i * 6)],
               fill=(120, 110, 90), width=1)
        d.line([(bx + 74, by + 10 + i * 6), (bx + 126, by + 13 + i * 6)],
               fill=(120, 110, 90), width=1)
    # The robot, a full bust: head, jaw grille, neck, torso — shifted left and
    # down so its antenna stays clear of the badge zone at the top right.
    rx, ry = x + 160, y + 25
    d.rectangle([rx - 4, ry + 24, rx + 36, y + h], fill=(128, 133, 145))
    d.rectangle([rx + 6, ry + 26, rx + 26, y + h - 2], fill=(104, 109, 122))
    for bx2 in (rx + 10, rx + 17, rx + 24):
        d.ellipse([bx2, y + h - 8, bx2 + 4, y + h - 4], fill=(255, 96, 60))
    d.rectangle([rx + 11, ry + 20, rx + 21, ry + 25], fill=(104, 109, 122))
    d.rectangle([rx, ry, rx + 32, ry + 21], fill=(152, 157, 167), outline=(88, 88, 98), width=2)
    d.rectangle([rx + 6, ry + 6, rx + 12, ry + 12], fill=(255, 60, 40))
    d.rectangle([rx + 20, ry + 6, rx + 26, ry + 12], fill=(255, 60, 40))
    for gx2 in range(4):
        d.line([(rx + 8 + gx2 * 5, ry + 16), (rx + 8 + gx2 * 5, ry + 19)],
               fill=(70, 70, 78), width=2)
    d.ellipse([rx - 5, ry + 8, rx - 1, ry + 14], fill=(255, 220, 90))
    d.ellipse([rx + 33, ry + 8, rx + 37, ry + 14], fill=(255, 220, 90))
    d.line([(rx + 3, ry), (rx - 6, ry - 8)], fill=(152, 157, 167), width=2)
    d.ellipse([rx - 10, ry - 12, rx - 4, ry - 6], fill=(255, 220, 90))
    # Slop dripping from the jaw onto the dictionary's right page.
    d.line([(rx + 4, ry + 21), (rx + 2, ry + 28)], fill=(120, 170, 60), width=3)
    for sx, sy, sr, col in ((x + 128, y + 44, 6, (120, 170, 60)),
                            (x + 142, y + 47, 5, (200, 120, 40)),
                            (x + 160, y + 50, 4, (90, 140, 190))):
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=col)


def scene_bbc(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(228, 222, 206))
    gy = y + h - 8
    d.rectangle([x, gy, x + w, y + h], fill=(122, 112, 94))
    # The low wing first, on the left, its roofline below the disc and chip.
    d.rectangle([x + 8, y + 30, x + 78, gy], fill=(232, 222, 198),
                outline=(158, 146, 118))
    d.rectangle([x + 8, y + 30, x + 78, y + 33], fill=(198, 186, 148))
    for wx, ww, fill in ((x + 16, 12, (92, 112, 142)),
                         (x + 37, 10, (255, 196, 92)),
                         (x + 57, 12, (60, 74, 96))):
        d.rectangle([wx, y + 35, wx + ww, gy - 4], fill=fill,
                    outline=(158, 146, 118))
        d.line([(wx, y + 40), (wx + ww, y + 40)], fill=(228, 222, 206),
               width=1)
    # Broadcasting House tower, moved right so it starts clear of the chip
    # zone: pediment, clock face with hands only, side windows, door.
    tx = x + 78
    d.rectangle([tx, y + 12, tx + 40, gy], fill=(240, 232, 212), outline=(158, 146, 118))
    d.polygon([(tx - 2, y + 12), (tx + 20, y + 3), (tx + 42, y + 12)], fill=(198, 186, 148))
    d.rectangle([tx, y + 12, tx + 40, y + 14], fill=(206, 196, 160))
    d.ellipse([tx + 12, y + 20, tx + 28, y + 36], fill=(252, 252, 246),
              outline=(88, 88, 88), width=1)
    d.line([(tx + 20, y + 28), (tx + 20, y + 23)], fill=INK, width=2)
    d.line([(tx + 20, y + 28), (tx + 24, y + 30)], fill=INK, width=2)
    winfills = ((92, 112, 142), (255, 196, 92), (60, 74, 96), (92, 112, 142))
    wi = 0
    for wy in (y + 22, y + 32):
        for wx in (tx + 4, tx + 29):
            d.rectangle([wx, wy, wx + 7, wy + 6], fill=winfills[wi],
                        outline=(158, 146, 118))
            wi += 1
    d.rectangle([tx + 13, gy - 9, tx + 27, gy], fill=(96, 74, 48))
    # The open review booklet, narrowed: two pages, ruled lines, no words.
    bx, by = x + 124, y + 15
    d.polygon([(bx, by + 4), (bx + 21, by), (bx + 21, by + 26), (bx, by + 30)],
              fill=(255, 255, 250), outline=(150, 140, 120))
    d.polygon([(bx + 21, by), (bx + 42, by + 4), (bx + 42, by + 30), (bx + 21, by + 26)],
              fill=(246, 240, 224), outline=(150, 140, 120))
    for i in range(3):
        d.line([(bx + 4, by + 8 + i * 6), (bx + 17, by + 5 + i * 6)],
               fill=(170, 164, 148), width=1)
        d.line([(bx + 25, by + 5 + i * 6), (bx + 38, by + 8 + i * 6)],
               fill=(170, 164, 148), width=1)
    # The reviewer's stamp: an empty red ring on the right page.
    d.ellipse([bx + 26, by + 17, bx + 40, by + 29], outline=RED, width=2)
    # Magnifying glass over the booklet — placed so its ring never touches
    # the badge: the ring's top-right arc stays left of the badge's left edge.
    mx, my, mr = x + 156, y + 29, 14
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], outline=DNAVY, width=4)
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], outline=(255, 255, 255), width=1)
    d.line([(mx + mr - 5, my + mr - 5), (mx + mr + 6, my + mr + 6)], fill=DNAVY, width=5)

def scene_ecoduct(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(168, 205, 235))
    # Sun in the clear sky gap right of the stag's head (it used to sit
    # directly behind the head and read as a pasted halo), hills below.
    d.ellipse([x + 131, y + 2, x + 145, y + 16], fill=(255, 240, 180))
    d.polygon([(x, y + 34), (x + 64, y + 24), (x + 128, y + 34)], fill=(120, 170, 100))
    d.polygon([(x + 118, y + 34), (x + 186, y + 25), (x + w, y + 34)], fill=(100, 155, 90))
    # Freeway along the very bottom.
    fy = y + h - 10
    d.rectangle([x, fy, x + w, y + h], fill=(90, 90, 94))
    for i in range(6):
        lx = x + 6 + i * 40
        d.line([(lx, fy + 5), (lx + 20, fy + 5)], fill=(255, 220, 80), width=2)
    # Cars passing underneath: body, cabin, window, wheels down on the road.
    for cx, col in ((x + 52, (200, 60, 40)), (x + 148, (40, 110, 180)),
                    (x + 214, (240, 240, 240))):
        d.rectangle([cx, fy - 3, cx + 24, fy + 5], fill=col)
        d.polygon([(cx + 5, fy - 3), (cx + 9, fy - 8), (cx + 16, fy - 8), (cx + 20, fy - 3)],
                  fill=col)
        d.rectangle([cx + 10, fy - 7, cx + 15, fy - 4], fill=(190, 216, 230))
        for wx in (cx + 6, cx + 18):
            d.ellipse([wx - 3, fy + 3, wx + 3, fy + 9], fill=(22, 22, 26))
    # The crossing: two piers, a soil deck, a grass top at y+26.
    for px in (x + 34, x + w - 48):
        d.rectangle([px, y + 36, px + 10, fy], fill=(110, 96, 80))
    d.rectangle([x, y + 30, x + w, y + 36], fill=(96, 74, 48))
    d.rectangle([x, y + 26, x + w, y + 30], fill=(74, 140, 74))
    # Fence posts and a rail running along the back of the deck.
    for fx in range(x + 8, x + w - 4, 22):
        d.line([(fx, y + 22), (fx, y + 26)], fill=(90, 64, 36), width=2)
    d.line([(x + 4, y + 22), (x + w - 4, y + 22)], fill=(90, 64, 36), width=1)
    # Shrubs rooted in the grass at both ends of the deck.
    for tx in (x + 30, x + w - 38):
        d.rectangle([tx - 1, y + 23, tx + 2, y + 26], fill=(90, 60, 30))
        d.ellipse([tx - 10, y + 18, tx + 12, y + 26], fill=(40, 110, 60))
    # The stag in the clear middle: legs on the grass, neck up, branched antlers.
    dx, dy = x + 90, y + 26
    for lx in (dx + 3, dx + 8, dx + 19, dx + 24):
        d.line([(lx, dy - 6), (lx, dy)], fill=(120, 82, 44), width=2)
    d.ellipse([dx, dy - 13, dx + 27, dy - 5], fill=(150, 105, 60))
    d.polygon([(dx + 20, dy - 11), (dx + 27, dy - 17), (dx + 31, dy - 14),
               (dx + 25, dy - 7)], fill=(150, 105, 60))
    d.ellipse([dx + 26, dy - 19, dx + 35, dy - 13], fill=(150, 105, 60))
    d.ellipse([dx + 32, dy - 16, dx + 35, dy - 13], fill=(60, 40, 24))
    d.line([(dx + 29, dy - 18), (dx + 27, dy - 24)], fill=(110, 76, 40), width=2)
    d.line([(dx + 27, dy - 24), (dx + 23, dy - 25)], fill=(110, 76, 40), width=1)
    d.line([(dx + 27, dy - 24), (dx + 28, dy - 27)], fill=(110, 76, 40), width=1)
    d.line([(dx + 29, dy - 18), (dx + 33, dy - 23)], fill=(110, 76, 40), width=2)
    d.line([(dx + 33, dy - 23), (dx + 36, dy - 23)], fill=(110, 76, 40), width=1)
    d.polygon([(dx, dy - 11), (dx - 4, dy - 8), (dx, dy - 6)], fill=(120, 82, 44))


def scene_kalshi(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(203, 207, 218))
    gy = y + h - 10
    d.rectangle([x, gy, x + w, y + h], fill=(138, 132, 118))
    # Courthouse in blue-grey stone: pediment, outlined columns, dark steps —
    # shaded stone against a deeper sky, no more cream on cream.
    cx = x + 92
    d.polygon([(cx - 56, y + 22), (cx, y + 6), (cx + 56, y + 22)], fill=(176, 184, 198),
              outline=(88, 98, 114))
    d.ellipse([cx - 5, y + 13, cx + 5, y + 21], fill=(96, 106, 122))
    d.rectangle([cx - 56, y + 22, cx + 56, y + 30], fill=(148, 158, 174))
    # The entablature casts a shadow strip, and the portico gains a back
    # wall a step darker than the sky, so the columns stand in a real
    # shaded porch instead of floating on the background.
    d.rectangle([cx - 56, y + 28, cx + 56, y + 30], fill=(110, 120, 136))
    d.rectangle([cx - 52, y + 30, cx + 52, gy - 4], fill=(166, 175, 189))
    for i in range(4):
        cxx = cx - 45 + i * 30
        d.rectangle([cxx - 5, y + 30, cxx + 5, gy], fill=(238, 242, 246),
                    outline=(88, 98, 114))
        d.rectangle([cxx - 7, y + 28, cxx + 7, y + 30], fill=(190, 198, 210),
                    outline=(88, 98, 114))
    d.rectangle([cx - 56, gy - 4, cx + 56, gy], fill=(148, 158, 174))
    # Framed windows in the two open bays beside the door — one lit
    # warm from inside, one dark — each split by a centre mullion.
    for wx, fill in ((cx - 35, (255, 196, 92)), (cx + 25, (52, 60, 74))):
        d.rectangle([wx, y + 32, wx + 10, y + 39], fill=fill,
                    outline=(88, 98, 114))
        d.line([(wx + 5, y + 32), (wx + 5, y + 39)], fill=(88, 98, 114),
               width=1)
    d.rectangle([cx - 7, gy - 16, cx + 7, gy - 4], fill=(84, 64, 38))
    # Two entrance steps in front of the door, widening as they come down.
    d.rectangle([cx - 15, gy - 4, cx + 15, gy - 2], fill=(160, 170, 184))
    d.rectangle([cx - 19, gy - 2, cx + 19, gy], fill=(128, 138, 152))
    d.rectangle([cx - 62, gy, cx + 62, gy + 3], fill=(128, 138, 152))
    # The gavel mid-swing: banded head, handle, sound block, motion arcs.
    gx, gyv = x + 138, y + 12
    d.rectangle([gx, gyv, gx + 32, gyv + 12], fill=(122, 74, 30))
    d.rectangle([gx + 3, gyv, gx + 7, gyv + 12], fill=(212, 168, 84))
    d.rectangle([gx + 25, gyv, gx + 29, gyv + 12], fill=(212, 168, 84))
    d.arc([gx - 10, gyv - 4, gx + 8, gyv + 16], 200, 320, fill=(122, 74, 30), width=2)
    d.line([(gx + 28, gyv + 11), (gx + 44, gyv + 25)], fill=(122, 74, 30), width=5)
    # The sound block planted on the ground line under the handle's
    # end: ground shadow, a short cylinder body, a lit top face the
    # handle tip lands on, and short impact ticks at the contact point.
    d.ellipse([gx + 26, gyv + 31, gx + 60, gyv + 34], fill=(122, 116, 102))
    d.rectangle([gx + 29, gyv + 27, gx + 57, gyv + 32], fill=(146, 108, 66))
    d.ellipse([gx + 29, gyv + 25, gx + 57, gyv + 30], fill=(176, 134, 88))
    for tx2, ty2 in ((gx + 36, gyv + 17), (gx + 45, gyv + 15), (gx + 54, gyv + 18)):
        d.line([(gx + 44, gyv + 23), (tx2, ty2)], fill=(110, 66, 26), width=2)
    # The phone with its betting slip: stake line, two odds rows, PLACE button.
    px, py = x + 204, y + 20
    d.rounded_rectangle([px, py, px + 38, py + 32], radius=4, fill=(30, 30, 36))
    d.rectangle([px + 3, py + 3, px + 35, py + 29], fill=(255, 255, 255))
    d.text((px + 6, py + 4), "BET $", font=font("sansB", 8), fill=INK)
    for r in range(2):
        d.rectangle([px + 6, py + 14 + r * 5, px + 20, py + 17 + r * 5], fill=(196, 200, 206))
        d.rectangle([px + 24, py + 14 + r * 5, px + 32, py + 17 + r * 5], fill=(240, 190, 90))
    d.rectangle([px + 6, py + 24, px + 32, py + 28], fill=(46, 125, 50))


def scene_ohio(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(210, 220, 232))
    gy = y + h - 8
    d.rectangle([x, gy, x + w, y + h], fill=(140, 130, 110))
    # Ballot box: side handles, a ballot halfway into the slot, a wax seal.
    bx, by = x + 16, y + 18
    d.rectangle([bx, by, bx + 66, by + 40], fill=(22, 41, 77))
    d.polygon([(bx - 4, by), (bx + 33, by - 10), (bx + 70, by)], fill=(16, 30, 58))
    d.rectangle([bx + 18, by - 9, bx + 48, by - 5], fill=(10, 18, 36))
    # A cast ballot leaning at the box's top-left face — the lid and slot sit
    # under the number disc and grade chip by layout, so the visible ballot
    # lives here, fully clear of both.
    d.polygon([(bx + 6, by + 1), (bx + 20, by), (bx + 22, by + 12), (bx + 8, by + 13)],
              fill=(255, 255, 250), outline=(150, 140, 120))
    d.line([(bx + 10, by + 6), (bx + 13, by + 9), (bx + 18, by + 3)],
           fill=(46, 125, 50), width=2)
    d.rectangle([bx - 6, by + 14, bx, by + 26], fill=(16, 30, 58))
    d.rectangle([bx + 66, by + 14, bx + 72, by + 26], fill=(16, 30, 58))
    d.text((bx + 14, by + 12), "VOTE", font=font("sansB", 12), fill=WHITE)
    d.text((bx + 12, by + 26), "DISTRICT 44", font=font("sansB", 7), fill=YELLOW)
    d.line([(bx + 40, by + 4), (bx + 58, by + 14)], fill=RED, width=2)
    d.ellipse([bx + 56, by + 12, bx + 66, by + 22], fill=RED)
    d.ellipse([bx + 59, by + 15, bx + 63, by + 19], fill=(216, 92, 74))
    # Ballots fanned (kept inside the scene).
    for i, (ox, oy, rot) in enumerate(((96, 14, -8), (112, 8, 0), (128, 14, 8))):
        d.rectangle([x + ox, y + oy, x + ox + 30, y + oy + 40], fill=(255, 255, 250),
                    outline=(150, 140, 120))
        d.line([(x + ox + 5, y + oy + 8), (x + ox + 25, y + oy + 8)], fill=(90, 90, 90), width=1)
        d.line([(x + ox + 5, y + oy + 16), (x + ox + 25, y + oy + 16)], fill=(90, 90, 90), width=1)
        d.rectangle([x + ox + 5, y + oy + 24, x + ox + 13, y + oy + 32], outline=(46, 125, 50), width=2)
        d.line([(x + ox + 6, y + oy + 28), (x + ox + 9, y + oy + 31), (x + ox + 12, y + oy + 25)],
               fill=(46, 125, 50), width=2)
    # Magnifying glass over ballots: ring and handle sit fully inside
    # the scene (the old placement ran the handle off the bottom edge).
    mx, my, mr = x + 166, y + 23, 16
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], outline=DNAVY, width=4)
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], outline=WHITE, width=1)
    d.line([(mx + mr - 5, my + mr - 5), (mx + mr + 6, my + mr + 6)], fill=DNAVY, width=5)
    # Scattered ballots on the ground, right of the box, clear of its text.
    for sx in (x + 92, x + 140, x + 198):
        d.rectangle([sx, gy - 10, sx + 34, gy + 1], fill=(255, 255, 250), outline=(150, 140, 120))
        d.line([(sx + 5, gy - 5), (sx + 29, gy - 5)], fill=(90, 90, 90), width=1)

def scene_hero_mall(d, x, y, w, h):
    # Night over Obolon: deep navy sky, a glass mall burning on its roof.
    for i in range(h):
        t = i / max(h - 1, 1)
        d.line([(x, y + i), (x + w, y + i)],
               fill=(int(10 + 18 * t), int(18 + 24 * t), int(40 + 36 * t)))
    rnd = random.Random(7)
    for _ in range(40):
        sx, sy = x + rnd.randint(2, w - 3), y + rnd.randint(2, int(h * 0.45))
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 244, 200))
    # Moon, clear of the drone.
    d.ellipse([x + w - 52, y + 10, x + w - 24, y + 38], fill=(246, 239, 206))
    d.ellipse([x + w - 45, y + 17, x + w - 35, y + 27], fill=(226, 216, 176))
    gy = y + h - 16  # street line
    # Neighbour block on the right, dark windows.
    d.rectangle([x + w - 62, gy - 58, x + w - 8, gy], fill=(24, 26, 38))
    for r in range(3):
        for c in range(3):
            wx, wy = x + w - 56 + c * 16, gy - 52 + r * 16
            d.rectangle([wx, wy, wx + 9, wy + 8],
                        fill=(255, 200, 110) if (r * 3 + c) % 3 == 0 else (40, 44, 56))
    # The Oasis mall: glass box, floor bands, windows lit one by one.
    mx0, mx1, top = x + 14, x + w - 70, gy - 96
    d.rectangle([mx0, top, mx1, gy], fill=(28, 32, 44))
    d.rectangle([mx0, top, mx1, top + 12], fill=(16, 20, 32))
    d.text((mx0 + (mx1 - mx0) // 2 - 16, top + 1), "OASIS", font=font("sansB", 10),
           fill=WHITE)
    win = random.Random(5)
    for r in range(4):
        for c in range(10):
            wx = mx0 + 6 + c * 17
            wy = top + 18 + r * 19
            rr = win.random()
            fill = (255, 200, 110) if rr < 0.55 else ((200, 150, 80) if rr < 0.8 else (40, 44, 56))
            d.rectangle([wx, wy, wx + 11, wy + 10], fill=fill)
    for fy in (top + 16, top + 35, top + 54, top + 73):
        d.line([(mx0, fy), (mx1, fy)], fill=(60, 66, 80), width=1)
    # Entrance canopy and warm door glow.
    d.rectangle([mx0 + 88, gy - 14, mx0 + 148, gy - 8], fill=(70, 76, 90))
    d.rectangle([mx0 + 102, gy - 8, mx0 + 134, gy], fill=(255, 200, 110))
    # Roof parapet, then fire: three tongues with white-hot cores.
    d.rectangle([mx0, top - 4, mx1, top], fill=(20, 24, 34))
    for fx, fh in ((mx0 + 30, 18), (mx0 + 70, 24), (mx0 + 110, 15)):
        d.ellipse([fx - 14, top - 6, fx + 14, top + 2], fill=(16, 14, 12))
        d.polygon([(fx - 10, top - 2), (fx, top - 2 - fh), (fx + 10, top - 2),
                   (fx + 4, top + 2), (fx - 4, top + 2)], fill=(255, 122, 10))
        d.polygon([(fx - 5, top - 2), (fx, top - 2 - fh + 6), (fx + 5, top - 2)],
                  fill=(255, 214, 64))
        d.polygon([(fx - 2, top - 2), (fx, top - 2 - fh + 11), (fx + 2, top - 2)],
                  fill=(255, 244, 190))
    # Smoke in two banks, climbing off the roof toward the top edge.
    for sx, sy, sr in ((mx0 + 34, top - 28, 8), (mx0 + 56, top - 36, 10),
                       (mx0 + 82, top - 30, 9), (mx0 + 106, top - 26, 7)):
        d.ellipse([sx - sr, sy - sr + 2, sx + sr, sy + sr + 2], fill=(120, 120, 128))
    for sx, sy, sr in ((mx0 + 44, top - 44, 7), (mx0 + 70, top - 48, 8),
                       (mx0 + 94, top - 42, 6)):
        d.ellipse([sx - sr, sy - sr + 2, sx + sr, sy + sr + 2], fill=(172, 172, 178))
    # Quadcopter drone, upper right, clear of the moon.
    qx, qy = x + w - 100, y + 46
    for ex, ey in ((-13, -5), (13, -5), (-13, 5), (13, 5)):
        d.line([(qx, qy), (qx + ex, qy + ey)], fill=(140, 140, 146), width=2)
        d.ellipse([qx + ex - 7, qy + ey - 3, qx + ex + 7, qy + ey + 1],
                  fill=(172, 172, 178))
    d.rectangle([qx - 9, qy - 4, qx + 9, qy + 4], fill=(110, 110, 118))
    d.ellipse([qx - 4, qy + 4, qx + 4, qy + 11], fill=(148, 148, 156))
    d.ellipse([qx - 2, qy + 6, qx + 2, qy + 10], fill=(30, 30, 36))
    # Street, warm glow at the entrance, metro sign in front of the mall.
    d.rectangle([x, gy, x + w, y + h], fill=(18, 18, 24))
    d.ellipse([mx0 + 88, gy - 3, mx0 + 148, gy + 6], fill=(255, 200, 110))
    d.line([(x + 22, gy - 20), (x + 22, gy + 2)], fill=(130, 130, 130), width=2)
    d.rectangle([x + 14, gy - 20, x + 30, gy - 4], fill=(30, 90, 180))
    d.text((x + 17, gy - 19), "M", font=font("sansB", 11), fill=WHITE)
    d.rectangle([x + 40, gy + 2, x + 78, gy + 13], fill=(10, 10, 14))
    d.line([(x + 42, gy + 5), (x + 76, gy + 5)], fill=(70, 70, 80), width=1)
    d.line([(x + 42, gy + 9), (x + 76, gy + 9)], fill=(70, 70, 80), width=1)


def scene_parliament(d, x, y, w, h):
    # Night over New Delhi: domed parliament, wings lit window by window.
    for i in range(h):
        t = i / max(h - 1, 1)
        d.line([(x, y + i), (x + w, y + i)],
               fill=(int(16 + 20 * t), int(26 + 24 * t), int(52 + 30 * t)))
    rnd = random.Random(9)
    for _ in range(14):
        sx, sy = x + rnd.randint(2, w - 3), y + rnd.randint(2, int(h * 0.4))
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 244, 200))
    gy = y + h - 6
    cx = x + w // 2
    sand = (203, 170, 108)
    sand_hi = (232, 202, 142)
    sand_lo = (172, 140, 86)
    lit = (255, 216, 112)
    dark = (74, 66, 54)
    d.rectangle([x, gy, x + w, y + h], fill=(18, 52, 36))
    # Wings with two rows of windows, lit in a fixed pattern.
    for wx0, wx1 in ((x + 8, cx - 34), (cx + 34, x + w - 8)):
        d.rectangle([wx0, y + 30, wx1, gy], fill=sand_lo)
        d.rectangle([wx0, y + 30, wx1, y + 33], fill=sand_hi)
        for r, wy in enumerate((y + 36, y + 43)):
            for i in range(4):
                cxx = wx0 + 6 + i * 12
                d.rectangle([cxx, wy, cxx + 5, wy + 4],
                            fill=lit if (i + r) % 3 != 2 else dark)
    # Central block, drum, ribbed dome.
    d.rectangle([cx - 34, y + 22, cx + 34, gy], fill=sand)
    d.rectangle([cx - 34, y + 22, cx + 34, y + 25], fill=sand_hi)
    d.rectangle([cx - 13, y + 12, cx + 13, y + 20], fill=sand)
    for i, fill in enumerate((lit, dark, lit)):
        wx = cx - 9 + i * 7
        d.rectangle([wx, y + 14, wx + 4, y + 19], fill=fill)
    d.pieslice([cx - 18, y + 0, cx + 18, y + 14], 180, 360, fill=sand_hi)
    d.line([(cx, y + 1), (cx, y + 12)], fill=sand_lo, width=1)
    d.line([(cx - 12, y + 8), (cx + 12, y + 8)], fill=sand_lo, width=1)
    # Pediment and five columns with a shadowed right edge.
    d.polygon([(cx - 34, y + 22), (cx + 34, y + 22), (cx, y + 16)], fill=sand_hi)
    for i in range(5):
        cxx = cx - 24 + i * 12
        d.rectangle([cxx - 2, y + 24, cxx + 2, gy - 4], fill=(240, 214, 152))
        d.rectangle([cxx + 1, y + 24, cxx + 2, gy - 4], fill=(166, 132, 78))
    d.rectangle([cx - 5, gy - 12, cx + 5, gy - 4], fill=(52, 40, 26))
    d.rectangle([cx - 12, gy - 4, cx + 12, gy - 2], fill=sand_hi)
    d.rectangle([cx - 16, gy - 2, cx + 16, gy], fill=sand_lo)
    # Small tricolour on a pole in front of the right wing.
    d.line([(cx + 44, gy), (cx + 44, gy - 14)], fill=(216, 204, 168), width=2)
    for bi, bcol in enumerate(((238, 138, 54), (240, 236, 224), (22, 118, 44))):
        d.rectangle([cx + 45, gy - 14 + bi * 2, cx + 57, gy - 12 + bi * 2], fill=bcol)


def scene_tanker_hormuz(d, x, y, w, h):
    # Dusk in the Strait: a tanker burning midship, a mine in the water.
    d.rectangle([x, y, x + w, y + 32], fill=(198, 150, 110))
    d.rectangle([x, y + 28, x + w, y + 32], fill=(150, 104, 84))
    d.rectangle([x, y + 32, x + w, y + h], fill=(22, 54, 88))
    for fy in (y + 38, y + 44):
        d.arc([x + 6, fy - 4, x + 60, fy + 6], 0, 180, fill=(130, 185, 225), width=2)
        d.arc([x + 150, fy - 4, x + 210, fy + 6], 0, 180, fill=(130, 185, 225), width=2)
    gy = y + h - 6
    # Hull: long, raked bow right, black waterline band.
    d.polygon([(x + 10, gy - 14), (x + 200, gy - 14), (x + 228, gy - 6),
               (x + 224, gy - 2), (x + 14, gy - 2)], fill=(178, 52, 44))
    d.polygon([(x + 12, gy - 6), (x + 226, gy - 6), (x + 224, gy - 2),
               (x + 14, gy - 2)], fill=(30, 34, 44))
    d.rectangle([x + 14, gy - 18, x + 26, gy - 14], fill=(120, 40, 36))
    d.rectangle([x + 30, gy - 17, x + 150, gy - 15], fill=(196, 188, 176))
    for px in (x + 60, x + 100, x + 140):
        d.rectangle([px, gy - 21, px + 2, gy - 15], fill=(150, 142, 130))
    # Aft superstructure: white block, bridge windows, funnel with smoke.
    d.rectangle([x + 16, gy - 30, x + 44, gy - 14], fill=(238, 234, 226))
    for i in range(3):
        d.rectangle([x + 20 + i * 8, gy - 27, x + 25 + i * 8, gy - 23],
                    fill=(52, 60, 74))
    d.rectangle([x + 20, gy - 38, x + 30, gy - 30], fill=(52, 56, 66))
    d.rectangle([x + 20, gy - 38, x + 30, gy - 35], fill=(196, 60, 48))
    d.ellipse([x + 12, gy - 44, x + 22, gy - 38], fill=(120, 120, 128))
    d.ellipse([x + 6, gy - 48, x + 15, gy - 42], fill=(172, 172, 178))
    # Fire midship: orange tongue, yellow heart, white core.
    fx = x + 120
    d.polygon([(fx - 9, gy - 14), (fx, gy - 32), (fx + 9, gy - 14),
               (fx + 4, gy - 10), (fx - 4, gy - 10)], fill=(255, 122, 10))
    d.polygon([(fx - 5, gy - 14), (fx, gy - 27), (fx + 5, gy - 14)],
              fill=(255, 214, 64))
    d.polygon([(fx - 2, gy - 14), (fx, gy - 22), (fx + 2, gy - 14)],
              fill=(255, 244, 190))
    # Smoke drifting left off the fire, clear of the badge and the chip.
    d.ellipse([fx - 18, gy - 34, fx - 6, gy - 24], fill=(120, 120, 128))
    d.ellipse([fx - 30, gy - 40, fx - 18, gy - 30], fill=(172, 172, 178))
    # The mine: spiked sphere half-submerged off the bow.
    mx, my = x + 205, gy - 2
    for ang in range(0, 360, 45):
        r1, r2 = 4, 7
        a = math.radians(ang)
        d.line([(mx + r1 * math.cos(a), my + r1 * math.sin(a)),
                (mx + r2 * math.cos(a), my + r2 * math.sin(a))],
               fill=(20, 20, 24), width=1)
    d.ellipse([mx - 4, my - 4, mx + 4, my + 4], fill=(20, 20, 24))
    d.arc([mx - 12, my - 2, mx + 12, my + 4], 0, 180, fill=(180, 220, 240), width=1)

def scene_gaza_force(d, x, y, w, h):
    # Dusty Rafah: watchtower, olive convoy truck, sandbags, distant tents.
    d.rectangle([x, y, x + w, y + h], fill=(226, 206, 170))
    d.rectangle([x, y + 42, x + w, y + h], fill=(198, 170, 120))
    gy = y + h - 6
    # Distant tents on the right horizon.
    for tx in (x + 186, x + 206, x + 226):
        d.polygon([(tx, gy - 6), (tx + 8, gy - 14), (tx + 16, gy - 6)],
                  fill=(232, 230, 222))
    # Watchtower: four legs, cabin with slit windows, roof.
    tx0 = x + 92
    for lx in (tx0, tx0 + 24):
        d.line([(lx, gy - 6), (lx + 4, y + 30)], fill=(90, 70, 44), width=2)
        d.line([(lx + 4, gy - 6), (lx, y + 30)], fill=(90, 70, 44), width=2)
    d.rectangle([tx0 - 2, y + 18, tx0 + 26, y + 30], fill=(120, 100, 70))
    d.polygon([(tx0 - 4, y + 18), (tx0 + 28, y + 18), (tx0 + 12, y + 12)],
              fill=(96, 80, 54))
    d.rectangle([tx0 + 2, y + 22, tx0 + 10, y + 26], fill=(52, 60, 74))
    d.rectangle([tx0 + 14, y + 22, tx0 + 22, y + 26], fill=(52, 60, 74))
    # Convoy truck: canvas-covered cargo bed, cab, windshield, wheels on the ground.
    d.rectangle([x + 150, y + 26, x + 205, y + 40], fill=(96, 108, 66))
    d.pieslice([x + 150, y + 18, x + 205, y + 30], 180, 360, fill=(120, 130, 84))
    d.rectangle([x + 205, y + 30, x + 228, y + 40], fill=(88, 100, 60))
    d.rectangle([x + 214, y + 32, x + 224, y + 37], fill=(180, 210, 225))
    for wx in (x + 160, x + 190, x + 216):
        d.ellipse([wx - 4, y + 38, wx + 4, y + 46], fill=(24, 24, 28))
        d.ellipse([wx - 1, y + 41, wx + 1, y + 43], fill=(120, 120, 120))
    # Sandbag line along the ground.
    for sx in range(x + 8, x + w - 6, 14):
        d.ellipse([sx, gy - 4, sx + 12, gy + 2], fill=(160, 132, 88))


def scene_paris_pact(d, x, y, w, h):
    # Dusk over Paris: the Eiffel Tower between the French and Danish flags.
    for i in range(h):
        t = i / max(h - 1, 1)
        d.line([(x, y + i), (x + w, y + i)],
               fill=(int(70 + 60 * t), int(70 + 40 * t), int(120 + 20 * t)))
    gy = y + h - 6
    d.rectangle([x, gy, x + w, y + h], fill=(60, 52, 60))
    # Rooftop silhouettes with a few lit windows.
    for rx, rw, rh in ((x + 8, 42, 8), (x + 150, 44, 10), (x + 214, 26, 7)):
        d.rectangle([rx, gy - rh, rx + rw, gy], fill=(44, 38, 48))
        d.rectangle([rx + 6, gy - rh + 2, rx + 10, gy - rh + 5], fill=(255, 200, 110))
    # The tower: two tapering legs, two platforms, shaft, spire.
    tx = x + 110
    iron = (48, 44, 58)
    d.polygon([(tx - 24, gy), (tx - 8, y + 20), (tx - 4, y + 20), (tx - 14, gy)],
              fill=iron)
    d.polygon([(tx + 14, gy), (tx + 4, y + 20), (tx + 8, y + 20), (tx + 24, gy)],
              fill=iron)
    d.line([(tx - 18, gy - 8), (tx + 18, gy - 8)], fill=(30, 28, 38), width=1)
    d.line([(tx - 12, gy - 16), (tx + 12, gy - 16)], fill=(30, 28, 38), width=1)
    d.rectangle([tx - 14, y + 30, tx + 14, y + 33], fill=iron)
    d.rectangle([tx - 9, y + 18, tx + 9, y + 21], fill=iron)
    d.polygon([(tx - 6, y + 18), (tx + 6, y + 18), (tx + 2, y + 6), (tx - 2, y + 6)],
              fill=iron)
    d.line([(tx, y + 6), (tx, y + 2)], fill=iron, width=2)
    for dx, dy in ((-10, 31), (10, 31), (0, 19)):
        d.ellipse([tx + dx - 1, y + dy - 1, tx + dx + 1, y + dy + 1],
                  fill=(255, 214, 110))
    # French flag: blue-white-red vertical bands.
    d.line([(x + 170, gy), (x + 170, y + 22)], fill=(200, 200, 200), width=2)
    for i, col in enumerate(((0, 85, 164), (255, 255, 255), (239, 65, 53))):
        d.rectangle([x + 171 + i * 4, y + 22, x + 174 + i * 4, y + 29], fill=col)
    # Danish flag: red field, white cross.
    d.line([(x + 196, gy), (x + 196, y + 22)], fill=(200, 200, 200), width=2)
    d.rectangle([x + 197, y + 22, x + 209, y + 29], fill=(200, 16, 46))
    d.rectangle([x + 201, y + 22, x + 203, y + 29], fill=(255, 255, 255))
    d.rectangle([x + 197, y + 24, x + 209, y + 26], fill=(255, 255, 255))


def scene_embassy(d, x, y, w, h):
    # The German embassy in Kyiv: stone facade, columns, black-red-gold flag,
    # a scorched wall and a cracked window where the drone struck.
    d.rectangle([x, y, x + w, y + h], fill=(216, 222, 230))
    gy = y + h - 6
    d.rectangle([x, gy, x + w, y + h], fill=(140, 132, 118))
    # Facade, cornice, pediment.
    d.rectangle([x + 40, y + 18, x + 200, gy], fill=(232, 222, 198))
    d.rectangle([x + 40, y + 18, x + 200, y + 21], fill=(198, 186, 148))
    d.polygon([(x + 92, y + 18), (x + 148, y + 18), (x + 120, y + 8)],
              fill=(198, 186, 148))
    # Scorch smudge on the left wall and a cracked window beneath it.
    d.ellipse([x + 48, y + 26, x + 72, y + 36], fill=(52, 46, 40))
    d.rectangle([x + 54, y + 30, x + 64, y + 38], fill=(24, 22, 22),
                outline=(120, 112, 100))
    d.line([(x + 55, y + 31), (x + 63, y + 37)], fill=(168, 164, 150), width=1)
    d.line([(x + 63, y + 31), (x + 57, y + 38)], fill=(168, 164, 150), width=1)
    # Windows on the two wings, a few lit.
    for wx in (x + 78, x + 158, x + 176):
        d.rectangle([wx, y + 26, wx + 8, y + 32],
                    fill=(255, 200, 110) if wx == x + 158 else (88, 108, 138))
    for wx in (x + 78, x + 158, x + 176):
        d.rectangle([wx, y + 38, wx + 8, y + 44], fill=(88, 108, 138))
    # Four columns, dark doorway, steps.
    for i in range(4):
        cxx = x + 98 + i * 14
        d.rectangle([cxx - 3, y + 24, cxx + 3, gy - 4], fill=(250, 246, 236))
        d.rectangle([cxx + 2, y + 24, cxx + 3, gy - 4], fill=(172, 164, 148))
    d.rectangle([x + 114, gy - 12, x + 126, gy - 4], fill=(52, 40, 26))
    d.rectangle([x + 108, gy - 4, x + 132, gy - 2], fill=(198, 186, 148))
    d.rectangle([x + 104, gy - 2, x + 136, gy], fill=(172, 164, 148))
    # German flag on a pole at the right, below the badge zone.
    d.line([(x + 212, gy), (x + 212, y + 24)], fill=(130, 130, 130), width=2)
    for bi, bcol in enumerate(((0, 0, 0), (221, 0, 0), (255, 206, 0))):
        d.rectangle([x + 213, y + 24 + bi * 2, x + 229, y + 25 + bi * 2], fill=bcol)


def scene_riyadh_tower(d, x, y, w, h):
    # Night over Riyadh: glass tower, debris streak falling to its crown.
    for i in range(h):
        t = i / max(h - 1, 1)
        d.line([(x, y + i), (x + w, y + i)],
               fill=(int(16 + 14 * t), int(20 + 16 * t), int(38 + 22 * t)))
    rnd = random.Random(13)
    for _ in range(16):
        sx, sy = x + rnd.randint(2, w - 3), y + rnd.randint(2, int(h * 0.4))
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 244, 200))
    gy = y + h - 6
    d.rectangle([x, gy, x + w, y + h], fill=(22, 22, 30))
    # Shorter tower on the left.
    d.rectangle([x + 24, y + 18, x + 56, gy], fill=(44, 52, 74))
    for r in range(3):
        for c in range(3):
            wx, wy = x + 28 + c * 9, y + 22 + r * 8
            d.rectangle([wx, wy, wx + 5, wy + 4],
                        fill=(255, 200, 110) if (r + c) % 3 == 0 else (30, 36, 52))
    # The Olaya tower: glass slab, window grid, lit crown.
    d.rectangle([x + 120, y + 6, x + 168, gy], fill=(52, 62, 86))
    win = random.Random(17)
    for r in range(6):
        for c in range(5):
            wx, wy = x + 124 + c * 9, y + 12 + r * 6
            rr = win.random()
            d.rectangle([wx, wy, wx + 6, wy + 4],
                        fill=(255, 200, 110) if rr < 0.5 else (30, 36, 52))
    for i in range(3):
        d.rectangle([x + 128 + i * 12, y + 6, x + 136 + i * 12, y + 9],
                    fill=(255, 214, 110))
    # Fire glow at the tower's top corner.
    d.ellipse([x + 156, y + 8, x + 170, y + 16], fill=(255, 122, 10))
    d.polygon([(x + 159, y + 12), (x + 163, y + 4), (x + 167, y + 12)],
              fill=(255, 214, 64))
    # Debris streak: glowing dots falling from the upper right to the crown.
    for i, (dx, dy) in enumerate(((200, 26), (192, 23), (184, 20), (176, 17), (168, 14))):
        d.ellipse([x + dx - 2, y + dy - 2, x + dx + 2, y + dy + 2],
                  fill=(255, 214, 64) if i % 2 == 0 else (255, 122, 10))
    d.line([(x + 200, y + 26), (x + 168, y + 14)], fill=(150, 140, 130), width=1)
    # Warm street glow at the tower's foot.
    d.ellipse([x + 110, gy - 3, x + 178, gy + 4], fill=(255, 200, 110))


def scene_jet(d, x, y, w, h):
    # Zhuhai sky: a light stealth fighter on afterburner over a ridge.
    for i in range(h):
        t = i / max(h - 1, 1)
        d.line([(x, y + i), (x + w, y + i)],
               fill=(int(140 + 60 * t), int(180 + 40 * t), int(220 + 20 * t)))
    # Clouds, kept left and centre so the badge zone stays clean sky.
    for cx, cy, cr in ((x + 30, y + 8, 12), (x + 110, y + 6, 10), (x + 60, y + 40, 9)):
        d.ellipse([cx - cr, cy - cr // 2, cx + cr, cy + cr // 2],
                  fill=(240, 244, 248))
    # Ridge along the bottom, grounding the sky.
    d.polygon([(x, y + 46), (x + 60, y + 38), (x + 130, y + 46), (x + 190, y + 40),
               (x + w, y + 46), (x + w, y + h), (x, y + h)], fill=(70, 90, 120))
    gy = y + h - 6
    # The fighter, nose right: fuselage, bubble canopy, delta wing, twin fins.
    jx, jy = x + 120, y + 22
    body = (148, 160, 176)
    dark = (96, 108, 126)
    d.line([(jx - 84, jy + 1), (x + 8, jy + 5)], fill=(255, 255, 255), width=1)
    d.polygon([(jx - 84, jy), (jx - 70, jy - 2), (jx - 70, jy + 3)],
              fill=(255, 150, 60))
    d.polygon([(jx - 80, jy), (jx - 70, jy - 1), (jx - 70, jy + 2)],
              fill=(255, 214, 120))
    d.ellipse([jx - 72, jy - 2, jx - 66, jy + 3], fill=(40, 46, 58))
    d.polygon([(jx - 70, jy + 2), (jx - 58, jy - 4), (jx - 20, jy - 6),
               (jx + 30, jy - 4), (jx + 62, jy), (jx + 30, jy + 4),
               (jx - 20, jy + 6), (jx - 58, jy + 4)], fill=body)
    d.ellipse([jx + 18, jy - 6, jx + 38, jy + 0], fill=(52, 84, 110))
    d.line([(jx + 22, jy - 4), (jx + 34, jy - 1)], fill=(210, 228, 240), width=1)
    d.polygon([(jx - 10, jy + 4), (jx + 8, jy + 18), (jx + 22, jy + 18),
               (jx + 6, jy + 4)], fill=dark)
    d.polygon([(jx + 38, jy - 4), (jx + 46, jy - 14), (jx + 52, jy - 14),
               (jx + 50, jy - 2)], fill=dark)
    d.polygon([(jx + 44, jy + 2), (jx + 56, jy + 10), (jx + 60, jy + 10),
               (jx + 52, jy + 2)], fill=dark)

def scene_canada(d, x, y, w, h):
    # Ottawa in snow: the Peace Tower, a maple flag, two pines.
    d.rectangle([x, y, x + w, y + h], fill=(200, 214, 228))
    d.rectangle([x, y + 40, x + w, y + h], fill=(240, 244, 248))
    gy = y + h - 6
    # Pines flanking the tower.
    for px in (x + 30, x + 205):
        d.rectangle([px - 2, gy - 8, px + 2, gy], fill=(90, 60, 30))
        for ty, tw in ((gy - 26, 22), (gy - 20, 18), (gy - 14, 13)):
            d.polygon([(px - tw // 2, ty + 8), (px, ty), (px + tw // 2, ty + 8)],
                      fill=(30, 90, 50))
    # Peace Tower: shaft, clock face with hands, spire.
    tx = x + 120
    d.rectangle([tx - 12, y + 12, tx + 12, gy], fill=(196, 178, 148))
    d.rectangle([tx - 12, y + 12, tx + 12, y + 15], fill=(168, 150, 116))
    d.polygon([(tx - 13, y + 12), (tx + 13, y + 12), (tx, y + 0)], fill=(52, 62, 86))
    d.ellipse([tx - 1, y - 1, tx + 1, y + 1], fill=(255, 214, 110))
    d.ellipse([tx - 8, y + 16, tx + 8, y + 32], fill=(246, 240, 220),
              outline=(88, 88, 88), width=1)
    d.line([(tx, y + 24), (tx, y + 19)], fill=INK, width=2)
    d.line([(tx, y + 24), (tx + 4, y + 26)], fill=INK, width=2)
    for wy in (y + 36, y + 42):
        d.rectangle([tx - 3, wy, tx + 3, wy + 4], fill=(74, 66, 54))
    d.rectangle([tx - 5, gy - 8, tx + 5, gy], fill=(80, 62, 48))
    # Canadian flag on a pole beside the tower.
    d.line([(tx + 22, gy), (tx + 22, y + 26)], fill=(130, 130, 130), width=2)
    d.rectangle([tx + 23, y + 26, tx + 27, y + 33], fill=(200, 16, 46))
    d.rectangle([tx + 27, y + 26, tx + 35, y + 33], fill=(255, 255, 255))
    d.rectangle([tx + 35, y + 26, tx + 39, y + 33], fill=(200, 16, 46))
    d.polygon([(tx + 31, y + 27), (tx + 29, y + 30), (tx + 30, y + 32),
               (tx + 31, y + 30), (tx + 32, y + 32), (tx + 33, y + 30)],
              fill=(200, 16, 46))
    # Snowflakes drifting.
    for sx, sy in ((x + 60, y + 10), (x + 170, y + 14), (x + 90, y + 6), (x + 220, y + 30)):
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 255, 255))


def scene_tents(d, x, y, w, h):
    # Gaza storm: rows of tents in mud, one collapsed, flood water rising.
    d.rectangle([x, y, x + w, y + h], fill=(150, 156, 168))
    for i in range(14):
        rx = x + 6 + i * 17
        d.line([(rx, y + 4), (rx - 4, y + 18)], fill=(200, 210, 225), width=1)
    gy = y + h - 6
    d.rectangle([x, y + 38, x + w, y + h], fill=(120, 100, 74))
    d.rectangle([x, y + 46, x + w, y + h], fill=(70, 110, 140))
    d.arc([x + 10, y + 44, x + 60, y + 52], 0, 180, fill=(180, 220, 240), width=2)
    d.arc([x + 150, y + 44, x + 210, y + 52], 0, 180, fill=(180, 220, 240), width=2)
    # Back row of A-frame tents.
    for tx in (x + 30, x + 110, x + 190):
        d.polygon([(tx, y + 38), (tx + 17, y + 22), (tx + 34, y + 38)],
                  fill=(232, 230, 222))
        d.polygon([(tx + 17, y + 22), (tx + 34, y + 38), (tx + 17, y + 38)],
                  fill=(200, 196, 186))
        d.polygon([(tx + 13, y + 38), (tx + 17, y + 30), (tx + 21, y + 38)],
                  fill=(120, 110, 96))
    # Front row, bigger.
    for tx in (x + 70, x + 150):
        d.polygon([(tx, y + 46), (tx + 20, y + 28), (tx + 40, y + 46)],
                  fill=(240, 238, 230))
        d.polygon([(tx + 20, y + 28), (tx + 40, y + 46), (tx + 20, y + 46)],
                  fill=(206, 202, 192))
        d.polygon([(tx + 15, y + 46), (tx + 20, y + 36), (tx + 25, y + 46)],
                  fill=(120, 110, 96))
    # One collapsed tent, sagging low on the right.
    d.polygon([(x + 200, y + 46), (x + 208, y + 40), (x + 216, y + 44),
               (x + 226, y + 41), (x + 235, y + 46)], fill=(200, 196, 186))
    d.line([(x + 216, y + 44), (x + 222, y + 34)], fill=(120, 110, 96), width=2)
    # Puddles on the mud.
    d.ellipse([x + 96, y + 42, x + 116, y + 46], fill=(150, 190, 220))
    d.ellipse([x + 180, y + 42, x + 196, y + 45], fill=(150, 190, 220))


SCENES = {
    "hero": scene_hero, "alaska": scene_alaska, "climate": scene_climate,
    "capitol": scene_capitol, "lebanon": scene_lebanon, "ukraine": scene_ukraine,
    "mexico": scene_mexico, "caliquake": scene_caliquake,
    "slopaganda": scene_slopaganda, "bbc": scene_bbc, "ecoduct": scene_ecoduct,
    "kalshi": scene_kalshi, "ohio": scene_ohio,
    "hero_mall": scene_hero_mall, "parliament": scene_parliament,
    "tanker_hormuz": scene_tanker_hormuz, "gaza_force": scene_gaza_force,
    "paris_pact": scene_paris_pact, "embassy": scene_embassy,
    "riyadh_tower": scene_riyadh_tower, "jet": scene_jet,
    "canada": scene_canada, "tents": scene_tents,
}

# ---------------------------------------------------------------- map
# Rough continent outlines as (lon, lat) point lists.
NA = [(-168, 66), (-145, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66), (-78, 71),
      (-68, 58), (-55, 52), (-60, 46), (-70, 44), (-76, 36), (-81, 31), (-84, 30),
      (-90, 21), (-97, 16), (-92, 14), (-86, 12), (-83, 9), (-79, 9), (-90, 14),
      (-97, 16), (-105, 20), (-110, 23), (-114, 29), (-120, 34), (-124, 40),
      (-124, 48), (-135, 58), (-150, 60), (-162, 58), (-168, 66)]
SA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-70, -18), (-70, -23),
      (-70, -30), (-72, -37), (-73, -44), (-74, -52), (-68, -55), (-65, -45),
      (-62, -38), (-58, -34), (-52, -32), (-48, -27), (-41, -22), (-38, -15),
      (-35, -8), (-40, -3), (-44, -2), (-50, 0), (-53, 4), (-60, 8), (-68, 11),
      (-75, 11), (-79, 9)]
AF = [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11), (-12, 8),
      (-8, 4), (-4, 5), (2, 6), (6, 4), (9, 4), (9, -1), (12, -5), (13, -10),
      (12, -17), (15, -27), (19, -34), (26, -34), (32, -28), (35, -24), (40, -15),
      (40, -10), (42, -4), (46, -1), (51, 2), (51, 10), (44, 11), (40, 15),
      (38, 18), (37, 22), (34, 27), (32, 31), (25, 32), (19, 33), (11, 34),
      (10, 37), (0, 36), (-6, 35)]
EA = [(-10, 36), (-9, 43), (-4, 48), (1, 51), (7, 54), (10, 59), (6, 62), (14, 67),
      (22, 70), (30, 71), (40, 68), (50, 69), (60, 69), (70, 72), (82, 73),
      (95, 76), (110, 74), (125, 73), (140, 72), (155, 70), (168, 66), (178, 65),
      (178, 60), (166, 60), (158, 52), (150, 59), (142, 54), (140, 45), (132, 43),
      (127, 39), (122, 37), (118, 32), (112, 28), (108, 21), (104, 14), (100, 8),
      (98, 4), (100, -1), (104, -5), (95, 5), (92, 10), (89, 15), (86, 19),
      (82, 16), (80, 10), (77, 8), (75, 12), (72, 20), (68, 22), (64, 25),
      (61, 25), (58, 24), (55, 20), (52, 17), (50, 20), (48, 26), (46, 29),
      (43, 30), (40, 31), (36, 36), (33, 36), (30, 36), (27, 37), (23, 36),
      (20, 38), (18, 40), (15, 40), (12, 42), (10, 44), (8, 44), (5, 43),
      (2, 42), (0, 39), (-2, 37), (-6, 36), (-10, 36)]
AU = [(113, -22), (114, -30), (115, -34), (118, -35), (124, -33), (129, -32),
      (132, -32), (135, -35), (138, -35), (140, -38), (144, -38), (147, -39),
      (150, -37), (153, -32), (153, -27), (150, -22), (146, -19), (142, -15),
      (142, -11), (137, -12), (135, -15), (132, -12), (130, -13), (126, -14),
      (122, -17), (118, -20), (114, -22), (113, -22)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51), (-2, 50), (-5, 50)]


def draw_map(d, mx, my, mw, mh):
    d.rectangle([mx, my, mx + mw, my + mh], fill=OCEAN)
    # Graticule.
    for lon in range(-150, 181, 30):
        gx = mx + (lon + 170) / 360 * mw
        d.line([(gx, my), (gx, my + mh)], fill=(185, 210, 224), width=1)
    for lat in (-30, 0, 30, 60):
        gy = my + (75 - lat) / 130 * mh
        d.line([(mx, gy), (mx + mw, gy)], fill=(185, 210, 224), width=1)

    def proj(lon, lat):
        return (mx + (lon + 170) / 360 * mw, my + (75 - lat) / 130 * mh)

    for poly in (NA, SA, AF, EA, AU, UK):
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=COAST)
    # Pins.
    fnum = font("sansB", 8)
    for num, label, lon, lat, dx, dy in MAP_PINS:
        px, py = proj(lon, lat)
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=DNAVY)
        cx, cy = px + dx, py + dy
        d.line([(px, py), (cx, cy)], fill=DNAVY, width=1)
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=DNAVY, outline=WHITE, width=1)
        s = str(num)
        tw = d.textlength(s, font=fnum)
        d.text((cx - tw / 2, cy - 5), s, font=fnum, fill=WHITE)

# ---------------------------------------------------------------- layout
def draw_topbar(d):
    d.rectangle([0, 0, W, 24], fill=NAVY)
    d.text((12, 6), "THE WORLD ON ONE PAGE", font=font("sansB", 12), fill=WHITE)
    s = "47 STORIES \u00b7 26 REGIONS \u00b7 3 DECEMBER 2026"
    d.text((W - 12 - d.textlength(s, font=font("sansB", 11)), 6), s,
           font=font("sansB", 11), fill=WHITE)


def draw_masthead(d):
    d.text((12, 28), "THURSDAY 3 DECEMBER 2026", font=font("serifB", 32), fill=NAVY)
    d.text((12, 62), "A strike hits a Kyiv mall \u00b7 India redraws its parliament \u00b7 the planet\u2019s first month past 2\u00b0C",
           font=font("serifI", 14), fill=RED)


def draw_utc(d):
    y0, y1 = 78, 114
    d.rectangle([0, y0, W, y1], fill=DNAVY)
    cw = W / 5
    ft, f1, f2 = font("sansB", 12), font("sans", 9), font("sans", 8)
    labels = [
        ("Kyiv mall hit", "(08:50 Kyiv)"),
        ("Rajya Sabha passes bills", "(New Delhi)"),
        ("Syrian soldiers killed in Saudi", "(naval base)"),
        ("Huang testifies to Senate", "(10:00 ET)"),
        ("Jeffers: 500 troops to Gaza", "(60 days)"),
    ]
    for i, ((t, _), (l1, l2)) in enumerate(zip(UTC_ENTRIES, labels)):
        x = 12 + i * cw
        d.text((x, y0 + 3), t, font=ft, fill=YELLOW)
        d.text((x, y0 + 17), l1, font=f1, fill=WHITE)
        d.text((x, y0 + 26), l2, font=f2, fill=(200, 205, 220))
        if i:
            d.line([(x - 6, y0 + 4), (x - 6, y1 - 4)], fill=(60, 75, 110), width=1)


def draw_numbers(d):
    y0, y1 = 116, 158
    cw = (W - 24) / 6
    for i, (num, cap, src) in enumerate(NUMBERS):
        x = 12 + i * cw
        d.text((x + 4, y0 + 1), num, font=font("sansB", 20), fill=NAVY)
        lines = wrap(d, cap, font("sans", 8), cw - 10)
        yy = para(d, x + 4, y0 + 23, lines[:2], font("sans", 8), INK, 9)
        d.text((x + 4, y1 - 9), src, font=font("sansB", 7), fill=GREY)
        if i:
            d.line([(x - 2, y0 + 3), (x - 2, y1 - 3)], fill=HAIR, width=1)
    d.line([(0, y1 + 2), (W, y1 + 2)], fill=HAIR, width=1)


def draw_hero(d):
    y0, y1 = 162, 370
    # --- scene (left, darkest block on the page)
    SCENES["hero_mall"](d, 12, y0, 300, y1 - y0)
    disc(d, 12 + 16, y0 + 16, 11, 1, font("sansB", 12))
    # --- middle text
    tx, tw = 322, 352
    d.text((tx, y0 + 2), "KYIV \u00b7 UKRAINE", font=font("sansB", 10), fill=NAVY)
    grade_chip(d, tx + 104, y0 + 2, "CONFIRMED")
    d.text((tx, y0 + 18), "STRIKE HITS KYIV MALL", font=font("serifB", 24), fill=NAVY)
    body = wrap(d, "A Russian strike hit the roof of the Oasis shopping centre in Obolon, Kyiv, at about 08:50 local time.",
                font("sans", 10), tw)
    yy = para(d, tx, y0 + 48, body, font("sans", 10), INK, 11)
    # Data bars: killed 4 and injured 26 share one scale of 26, so the
    # short bar reads as 4 against the full bar of 26 — never as a share
    # of a made-up total.
    bx0 = tx + 88
    bw = tx + tw - bx0
    rows = [("KILLED 4", 4, (176, 42, 32)), ("INJURED 26", 26, (201, 138, 27))]
    by = yy + 3
    for label, v, col in rows:
        d.text((tx, by), label, font=font("sansB", 10), fill=NAVY)
        d.rectangle([bx0, by + 1, bx0 + int(bw * v / 26), by + 8], fill=col)
        by += 11
    d.text((tx, by + 1), "06:50 UTC \u2014 08:50 KYIV TIME \u00b7 HEROIV DNIPRA METRO SHUT",
           font=font("sansB", 9), fill=NAVY)
    yy = by + 14
    d.text((tx, yy), "3RD STRAIGHT DAY OF DAYTIME STRIKES ON THE CAPITAL",
           font=font("sansB", 10), fill=RED)
    yy += 13
    d.text((tx, yy), "WHY IT MATTERS:", font=font("sansB", 9), fill=NAVY)
    yy += 12
    why = wrap(d, "Daytime strikes reach a shopping centre above a metro station \u2014 the war hits Kyiv's daily life.",
               font("sansI", 10), tw)
    yy = para(d, tx, yy, why, font("sansI", 10), INK, 12)
    yy += 3
    d.text((tx, yy), "ALSO: UN COUNTS 33 KILLED IN 3 DAYS OF STRIKES (STORY 14)",
           font=font("sansB", 9), fill=NAVY)
    d.text((tx, y1 - 10), "SOURCES: KYIV INDEPENDENT \u00b7 BBC \u00b7 AP \u00b7 REUTERS",
           font=font("sans", 8), fill=GREY)
    # --- map (right, >=25% of page width)
    mx, mw = 686, 326
    d.text((mx, y0 + 2), "WHERE IT HAPPENED", font=font("sansB", 10), fill=NAVY)
    draw_map(d, mx, y0 + 16, mw, 112)
    fmap = font("sans", 8)
    for col in range(2):
        cx = mx + col * 166
        items = MAP_LIST[0:6] if col == 0 else MAP_LIST[6:]
        yy = y0 + 134
        for num, name in items:
            d.text((cx, yy), num, font=font("sansB", 8), fill=NAVY)
            d.text((cx + 14, yy), name, font=fmap, fill=INK)
            yy += 12


def draw_panel(d, px, py, pw, ph, p):
    # Scene.
    sh = 54
    SCENES[p["scene"]](d, px, py, pw, sh)
    d.rectangle([px, py, px + pw, py + sh], outline=(0, 0, 0, 0))
    disc(d, px + 13, py + 12, 10, p["num"], font("sansB", 11))
    grade_chip(d, px + 27, py + 4, p["grade"])
    badge(d, px + pw - 4, py + 4, p["badge"], 120)
    # Kicker.
    d.text((px, py + sh + 3), p["kicker"], font=font("sansB", 8), fill=NAVY)
    # Headline (max 2 lines).
    hl = wrap(d, p["head"], font("sansB", 11), pw)
    yy = para(d, px, py + sh + 14, hl[:2], font("sansB", 11), INK, 12)
    # Red fact line (max 2 lines).
    fl = wrap(d, p["fact"], font("sans", 9), pw)
    para(d, px, py + sh + 14 + 25, fl[:2], font("sans", 9), RED, 11)


def draw_panels(d):
    y0, ph, gap = 374, 121, 4
    pw = (W - 24 - 3 * gap) // 4
    for i, p in enumerate(PANELS):
        row, col = divmod(i, 4)
        px = 12 + col * (pw + gap)
        py = y0 + row * (ph + gap)
        draw_panel(d, px, py, pw, ph, p)


def draw_also(d):
    y0 = 747
    d.text((12, y0), "ALSO TODAY \u2014 STORIES 14\u201347",
           font=font("sansB", 11), fill=NAVY)
    d.line([(12, y0 + 14), (W - 12, y0 + 14)], fill=NAVY, width=1)
    # Standing rule, strengthened 3 Dec 23:29: the colour lives IN the item
    # text itself — number and headline BOLD in the grade's dark print
    # colour, the grade word closing the line in the same colour; the old
    # end-of-line mini chip was too small to see and is gone. The outlet
    # stays grey. Bold is wider: at sansB 9 eight items overflowed the
    # column, so the list runs at size 8, where a programmatic measure of
    # all 34 items fits one line each (widest 483.8 of 494 px).
    ink = {"OFFICIAL": (18, 70, 135), "CONFIRMED": (27, 94, 32),
           "REPORTED": (198, 110, 0), "CLAIM": (166, 22, 16)}
    fb = font("sansB", 8)
    fg = font("sans", 8)
    row_h = 10
    for i, (num, text, tag, claim) in enumerate(ALSO):
        col, row = divmod(i, 17)
        x = 12 + col * 506
        y = y0 + 17 + row * row_h
        if " \u00b7 " in tag:
            outlet, grade = tag.rsplit(" \u00b7 ", 1)
        else:
            outlet, grade = None, tag
        col_ink = ink[grade]
        head = "%d. " % num
        d.text((x, y), head, font=fb, fill=col_ink)
        tx = x + d.textlength(head, font=fb)
        d.text((tx, y), text, font=fb, fill=col_ink)
        ex = tx + d.textlength(text, font=fb)
        pre = " (%s \u00b7 " % outlet if outlet else " ("
        d.text((ex, y), pre, font=fg, fill=GREY)
        gx = ex + d.textlength(pre, font=fg)
        d.text((gx, y), grade, font=fb, fill=col_ink)
        d.text((gx + d.textlength(grade, font=fb), y), ")", font=fg, fill=GREY)


def draw_datecheck(d):
    y0, y1 = 936, 1003
    d.rectangle([12, y0, W - 12, y1], outline=RED, width=2)
    d.text((20, y0 + 3), "DATE CHECK \u2014 NOT 3 DECEMBER NEWS",
           font=font("sansB", 10), fill=RED)
    f = font("sans", 8)
    lines = [
        "PREVIOUS DAYS: Buffett dies, 96 (1 Dec) \u00b7 Caine dies, 93 (1 Dec) \u00b7 Kim Jong Un in Beijing (1 Dec) \u00b7 Mauritania boat, 224 dead (1 Dec; toll 2 Dec)",
        "Schumer re-elected (1 Dec) \u00b7 Lok Sabha vote 363\u2013166 (1 Dec) \u00b7 Ohio's 2,567-ballot flip found (2 Dec) \u00b7 Alaska M7.5 (29 Nov) \u00b7 Mexico M6.8 (30 Nov) \u00b7 LA M5.0 (28 Nov)",
        "Trump $1.5T ask (2 Dec) \u00b7 UN Lebanon report (1 Dec) \u00b7 Slopaganda (1 Dec) \u00b7 BBC review announced (2 Dec) \u00b7 Wildlife bridge opened (2 Dec) \u00b7 California sues Kalshi (2 Dec)",
        "Nobel chair ousted (2 Dec) \u00b7 Epstein Act II passes Senate (2 Dec) \u00b7 India GDP 7.9% (30 Nov) \u00b7 Sensex \u2212852 (2 Dec) \u00b7 India\u2013NZ Test drawn (1 Dec) \u00b7 MSF clinic killings (27 Nov)",
        "Bad Bunny tops Wrapped (2 Dec) \u00b7 UN famine warning (2 Dec) \u00b7 DR Congo cobalt halt (30 Nov) \u00b7 Eisenkot deal (1 Dec)",
        "NOT YET: Ohio result \u00b7 ISF deployment \u00b7 Epstein signature \u00b7 Eisenkot govt \u00b7 Hasina return (31 Dec) \u00b7 Abiy president (Apr) \u00b7 Spain coalition govt \u00b7 RBI decision (4 Dec) \u00b7 Hasan execution (4 Dec)",
    ]
    yy = y0 + 14
    for ln in lines:
        d.text((20, yy), ln, font=f, fill=INK)
        yy += 9


def draw_legend(d):
    y = 1007
    x = 12
    items = [("OFFICIAL", "authority\u2019s own word", (31, 95, 168), WHITE),
             ("CONFIRMED", "2+ outlets", (46, 125, 50), WHITE),
             ("REPORTED", "1 outlet / monitor", (198, 110, 0), WHITE),
             ("CLAIM", "one side\u2019s word, unverified", (166, 22, 16), WHITE)]
    for name, desc, fill, fg in items:
        w = chip(d, x, y, name, fill, fg, font("sansB", 8), pad=4, h=13)
        d.text((x + w + 3, y + 1), desc, font=font("sans", 9), fill=INK)
        x += w + 3 + int(d.textlength(desc, font=font("sans", 9))) + 12
    s = "All times UTC, 3 December 2026."
    d.text((W - 12 - d.textlength(s, font=font("sans", 8)), y + 2), s,
           font=font("sans", 8), fill=GREY)


def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    draw_topbar(d)
    draw_masthead(d)
    draw_utc(d)
    draw_numbers(d)
    draw_hero(d)
    draw_panels(d)
    draw_also(d)
    draw_datecheck(d)
    draw_legend(d)
    return img


if __name__ == "__main__":
    out = build()
    out.save("entry.png", optimize=True)
    print("saved entry.png", out.size, os.path.getsize("entry.png"), "bytes")
